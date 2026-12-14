"""Opponent detection (LiDAR), tracking (constant-velocity Kalman filter) and Frenet prediction."""
import math

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from race3_common import BODY_CENTER


def detect(points, ego_xy, grid, wall_gap=0.20, max_range=15.0, link=0.30, min_pts=3, max_extent=0.9,
           raceline=None, half_len=0.29, half_wid=0.155):
    """Cluster LiDAR points (map frame) that are not map walls -> body-centre estimates (M, 2).

    The centre is fitted to a car-sized box aligned with the raceline: on each axis, if the ego sees
    that face (it is outside the cluster's extent on that axis), the centre is half a car from the
    face; otherwise it is the middle of the extent.
    """
    if len(points) == 0:
        return np.empty((0, 2))
    rel = points - ego_xy
    r = np.hypot(rel[:, 0], rel[:, 1])
    keep = (r < max_range) & (r > 0.35)
    pts = points[keep]
    if len(pts) == 0:
        return np.empty((0, 2))
    pts = pts[grid.wall_at(pts[:, 0], pts[:, 1]) > wall_gap]
    if len(pts) < min_pts:
        return np.empty((0, 2))
    pairs = cKDTree(pts).query_pairs(link, output_type='ndarray')
    n = len(pts)
    adj = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n)) if len(pairs) else coo_matrix((n, n))
    _, labels = connected_components(adj, directed=False)
    out = []
    for lab in np.unique(labels):
        c = pts[labels == lab]
        if len(c) < min_pts or np.ptp(c, axis=0).max() > max_extent:
            continue
        m = c.mean(0)
        if raceline is None:
            ray = m - ego_xy
            out.append(m + 0.12 * ray / max(np.linalg.norm(ray), 1e-6))
            continue
        s, _ = raceline.locate(m)
        i = raceline.index(s)
        tg, nm = raceline.tangent[i], raceline.normal[i]
        a, b = c @ tg, c @ nm
        ae, be = ego_xy @ tg, ego_xy @ nm
        ca = a.min() + half_len if ae < a.min() else (a.max() - half_len if ae > a.max() else 0.5 * (a.min() + a.max()))
        cb = b.min() + half_wid if be < b.min() else (b.max() - half_wid if be > b.max() else 0.5 * (b.min() + b.max()))
        out.append(ca * tg + cb * nm)
    return np.array(out).reshape(-1, 2)


class Track:
    _next = 0

    def __init__(self, xy, t):
        self.x = np.array([xy[0], xy[1], 0.0, 0.0])
        self.P = np.diag([0.05, 0.05, 4.0, 4.0])
        self.t = t
        self.last_seen = t
        self.hits = 1
        self.id = Track._next
        Track._next += 1

    def predict_to(self, t, q_acc):
        dt = max(t - self.t, 0.0)
        if dt == 0:
            return
        F = np.eye(4)
        F[0, 2] = F[1, 3] = dt
        G = np.array([[0.5 * dt * dt, 0], [0, 0.5 * dt * dt], [dt, 0], [0, dt]])
        self.x = F @ self.x
        self.P = F @ self.P @ F.T + G @ G.T * q_acc ** 2
        self.t = t

    def update(self, z, r_meas):
        Hm = np.array([[1.0, 0, 0, 0], [0, 1.0, 0, 0]])
        S = Hm @ self.P @ Hm.T + np.eye(2) * r_meas ** 2
        K = self.P @ Hm.T @ np.linalg.inv(S)
        self.x = self.x + K @ (z - Hm @ self.x)
        self.P = (np.eye(4) - K @ Hm) @ self.P
        self.hits += 1
        self.last_seen = self.t


class OpponentTracker:
    def __init__(self, raceline, grid, q_acc=4.0, r_meas=0.08, gate=0.9, confirm_hits=3, drop_after=0.5,
                 max_speed=9.0):
        self.rl, self.grid = raceline, grid
        self.q_acc, self.r_meas, self.gate = q_acc, r_meas, gate
        self.confirm_hits, self.drop_after, self.max_speed = confirm_hits, drop_after, max_speed
        self.tracks = []

    def update(self, detections, t, ego_pose=None, fov=math.radians(270), blind_keep=1.5, max_range=15.0):
        """ego_pose (x, y, yaw): tracks predicted inside the LiDAR's rear blind sector (or beyond range) are
        kept for `blind_keep` s instead of `drop_after`, so a car passing from behind is not forgotten."""
        for tr in self.tracks:
            tr.predict_to(t, self.q_acc)
        used = set()
        if len(detections) and self.tracks:
            pos = np.array([tr.x[:2] for tr in self.tracks])
            d = np.hypot(pos[:, None, 0] - detections[None, :, 0], pos[:, None, 1] - detections[None, :, 1])
            for _ in range(min(d.shape)):
                i, j = np.unravel_index(np.argmin(d), d.shape)
                if d[i, j] > self.gate:
                    break
                self.tracks[i].update(detections[j], self.r_meas)
                used.add(j)
                d[i, :] = np.inf
                d[:, j] = np.inf
        for j in range(len(detections)):
            if j not in used:
                self.tracks.append(Track(detections[j], t))
        def keep(tr):
            age = t - tr.last_seen
            if age <= self.drop_after:
                return True
            if ego_pose is None or age > blind_keep:
                return False
            rx, ry = tr.x[0] - ego_pose[0], tr.x[1] - ego_pose[1]
            bearing = abs(math.atan2(math.sin(math.atan2(ry, rx) - ego_pose[2]), math.cos(math.atan2(ry, rx) - ego_pose[2])))
            return bearing > fov / 2 - 0.1 or math.hypot(rx, ry) > max_range
        self.tracks = [tr for tr in self.tracks if keep(tr)]
        for tr in self.tracks:                       # a car cannot be faster than this: tame early estimates
            sp = np.hypot(tr.x[2], tr.x[3])
            if sp > self.max_speed:
                tr.x[2:] *= self.max_speed / sp

    def set_ground_truth(self, states, t):
        """Simulation only: states = list of (x, y, yaw, speed) of opponent rear axles."""
        self.tracks = []
        for x, y, yaw, v in states:
            tr = Track((x + BODY_CENTER * math.cos(yaw), y + BODY_CENTER * math.sin(yaw)), t)
            tr.x[2:] = v * math.cos(yaw), v * math.sin(yaw)
            tr.hits = self.confirm_hits
            self.tracks.append(tr)

    def confirmed(self):
        return [tr for tr in self.tracks if tr.hits >= self.confirm_hits]

    def predict(self, t_now, H1, dt, d_rate_time=0.5):
        """Predicted rear-axle poses of confirmed tracks: xy (N, H1, 2), yaw (N, H1).

        Each opponent keeps its speed along the raceline and drifts sideways for at most
        `d_rate_time` s, staying inside the corridor. Positions follow the raceline's curvature.
        """
        trs = self.confirmed()
        if not trs:
            return np.empty((0, H1, 2)), np.empty((0, H1))
        tt = np.arange(H1) * dt
        xy0 = np.array([tr.x[:2] + tr.x[2:] * (t_now - tr.t) for tr in trs])
        vel = np.array([tr.x[2:] for tr in trs])
        s0, d0 = self.rl.locate(xy0)
        i = self.rl.index(s0)
        vs = np.maximum(np.sum(vel * self.rl.tangent[i], 1), 0.0)
        vd = np.sum(vel * self.rl.normal[i], 1)
        s = s0[:, None] + vs[:, None] * tt
        d = d0[:, None] + vd[:, None] * np.minimum(tt, d_rate_time)
        j = self.rl.index(s)
        d = np.clip(d, np.minimum(self.grid.d_right[j], d0[:, None]), np.maximum(self.grid.d_left[j], d0[:, None]))
        centre, yaw = self.rl.point(s, d)
        rear = centre - BODY_CENTER * np.stack((np.cos(yaw), np.sin(yaw)), -1)
        return rear, yaw
