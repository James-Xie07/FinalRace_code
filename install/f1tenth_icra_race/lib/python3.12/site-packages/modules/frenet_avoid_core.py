"""Frenet sampling planner from the team's real-car MPC node (~/f1tenth_ws/src/mpc-node/mpc/scripts/
mpc_node_v3_frenet.py on the car, 2026-11-21), without the MPC / ROS parts: Config, RacePath, WallField,
FrenetPlanner. Used by frenet_avoid.py for the STATIC_AVOID state (parked obstacles).
Only change: plan() also returns the chosen candidate path (path_xy, path_yaw, path_speed, path_arc).
"""
from collections import deque
from dataclasses import dataclass, fields
from pathlib import Path
from threading import RLock
import math
import time

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, map_coordinates, uniform_filter1d
from scipy.sparse import block_diag, csc_matrix
from scipy.spatial import cKDTree



def wrap_angle(angle):
    return np.arctan2(np.sin(angle), np.cos(angle))


# ======================================================================================
# Settings. Every scalar here is also a ROS parameter of the same name, so a value can be
# changed at launch with `-p name:=value` without editing the file.
# ======================================================================================
@dataclass
class Config:
    # ---- MPC (same formulation as the lab MPC: z = [x, y, v, yaw], u = [accel, steer]) ----
    horizon: int = 10              # steps; 10 steps * 0.1 s = 1 s
    dt: float = 0.1                # step length [s]
    wheelbase: float = 0.46        # effective wheelbase [m] (0.33 is the geometric one, used in sim)
    max_steer: float = 0.4189      # steering lock [rad]
    max_steer_rate: float = math.pi  # [rad/s]
    max_speed: float = 6.0         # [m/s]
    max_accel: float = 4.0         # [m/s^2]
    max_brake: float = 2.0         # positive deceleration limit [m/s^2]
    q_xy: float = 13.5             # tracking weight on x and y
    q_speed: float = 5.5           # tracking weight on speed
    q_yaw: float = 13.0            # tracking weight on yaw
    r_accel: float = 0.05          # input cost, acceleration
    r_steer: float = 0.4           # input cost, steering angle (the lab value of 100 under-steers in hairpins)
    rd_accel: float = 1.0         # input-change cost, acceleration
    rd_steer: float = 8.0          # input-change cost, steering angle

    # ---- speed profile along the raceline ----
    v_min: float = 1.5             # never plan slower than this on the raceline [m/s]
    max_lateral_accel: float = 3.00  # corner speed = sqrt(max_lateral_accel / curvature)

    # ---- car footprint ----
    car_length: float = 0.58
    car_half_width: float = 0.155  # the width the raceline was optimised for (0.31 m car)
    body_center_offset: float = 0.1651  # body centre ahead of the rear axle
    lidar_offset_x: float = 0.27   # LiDAR ahead of the rear axle [m]
    lidar_offset_y: float = 0.0
    lidar_yaw: float = 0.0

    # ---- Frenet planner ----
    num_candidates: int = 25       # quintic candidates, evenly spread over +-max_offset
    max_offset: float = 1.0        # largest offset from the raceline [m]
    converge_time: float = 1.0     # a path reaches its offset after this many seconds of travel ...
    converge_min: float = 1.5      # ... but not in less than this [m]
    converge_max: float = 5.0      # ... or more than this [m]; then it continues parallel to the raceline
    plan_time: float = 1.5         # collisions are checked this many seconds ahead ...
    plan_min: float = 3.0          # ... but never less than this [m]
    plan_max: float = 9.0          # ... or more than this [m]
    sample_step: float = 0.15      # spacing of the points checked along a candidate [m]
    n_discs: int = 5               # circles used to cover the car body in the collision check
    wall_margin: float = -0.02     # clearance to map-wall cell centres a candidate must keep [m]; the raceline itself touches walls
    obstacle_margin: float = 0.12  # extra clearance to LiDAR obstacles a candidate must keep [m]
    obstacle_map_distance: float = 0.25  # a return farther than this from every map wall is an obstacle [m]
    obstacle_pref: float = 0.50    # obstacle gaps larger than this cost nothing [m]
    wall_pref: float = 0.15        # wall gaps larger than this cost nothing [m]
    w_obstacle: float = 3.0        # cost weight: obstacle clearance
    w_wall: float = 1.0            # cost weight: wall clearance
    w_dev: float = 2.0             # cost weight: deviation from the raceline
    w_switch: float = 1.0          # cost weight: change of target offset between cycles
    avoid_speed: float = 2.5       # speed cap while passing an obstacle [m/s]
    slow_gap: float = 0.25         # slow down where the gap to an obstacle is below this [m]
    turn_slack: float = 1.5        # a path may need up to this multiple of the steering limit (penalised above 1x)
    w_turn: float = 1.5            # cost weight for the part of the curvature that exceeds the limit
    return_length: float = 2.0     # after the obstacle, a path blends back to the raceline over this length [m]
    return_buffer: float = 0.8     # ... starting this far past the last point of the raceline that an obstacle is near [m]
    return_radius: float = 0.7     # an obstacle point this close to the raceline counts as "near" [m]
    caution_gap: float = 0.3       # slow to avoid_speed as soon as the raceline itself passes an obstacle this closely [m]
    stop_decel: float = 2.0        # braking assumed when every candidate is blocked [m/s^2]
    stop_buffer: float = 0.25      # stop this far before the first collision [m]
    creep_speed: float = 0.3       # crawl speed when pinned right at a wall or obstacle [m/s]
    creep_depth: float = 0.03      # only crawl if overlapping the margin by less than this [m]
    escape_tol: float = 0.0        # already inside the margin: a candidate may get this much closer first [m]
                                   # (12-05 sim: nose-in 7 cm from a parked car every forward path got closer within
                                   # 15 cm, all 25 were blocked and the car never moved again; > 0 lets it steer away)

    # ---- timing and safety (used by the ROS node) ----
    control_period: float = 0.05
    latency: float = 0.25          # command-to-pose delay measured on the car [s]
    latency_dynamic: bool = True   # also add pose age and compute time to the latency
    latency_dynamic_max: float = 0.4
    speed_lead: float = 0.2        # speed command = v + a * lead (accelerating)
    brake_lead: float = 0.2        # same when braking; the VESC brakes gently
    fallback_decel: float = 1.5
    odom_timeout: float = 0.5
    scan_timeout: float = 0.3
    max_raceline_error: float = 3.0
    vesc_timeout: float = 0.3

    def __post_init__(self):
        if self.horizon < 2 or self.num_candidates < 3 or self.n_discs < 1:
            raise ValueError('horizon >= 2, num_candidates >= 3 and n_discs >= 1 are required')
        if self.max_steer > 0.4189:
            raise ValueError('max_steer must not exceed the car limit of 0.4189 rad')
        positive = (self.dt, self.wheelbase, self.max_steer, self.max_steer_rate, self.max_speed,
                    self.max_accel, self.max_brake, self.max_lateral_accel, self.car_length,
                    self.car_half_width, self.max_offset, self.converge_time, self.converge_min,
                    self.converge_max, self.plan_time, self.plan_min, self.return_length,
                    self.plan_max, self.sample_step, self.obstacle_pref, self.wall_pref,
                    self.control_period)
        if not all(np.isfinite(v) and v > 0 for v in positive):
            raise ValueError('limits, lengths and times must be positive and finite')
        if self.control_period > self.dt:
            raise ValueError('control_period must not exceed dt')


# ======================================================================================
# Vehicle model
# ======================================================================================
def bicycle_step(state, control, dt, wheelbase):
    """One midpoint step of the kinematic bicycle model. state = [x, y, v, yaw]."""
    x, y, v, yaw = state
    a, delta = control
    v_mid = v + 0.5 * dt * a
    turn = math.tan(delta) / wheelbase
    yaw_mid = yaw + 0.5 * dt * v_mid * turn
    return np.array([x + dt * v_mid * math.cos(yaw_mid),
                     y + dt * v_mid * math.sin(yaw_mid),
                     v + dt * a,
                     yaw + dt * v_mid * turn])


# Entries of the 4x4 A and 4x2 B matrices that are not always zero. The QP keeps this layout fixed
# and only the values change from cycle to cycle, so CVXPY never has to rebuild the problem.
A_PATTERN = [(0, 0), (1, 1), (2, 2), (3, 3), (0, 2), (0, 3), (1, 2), (1, 3), (3, 2)]
B_PATTERN = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (3, 1)]


def model_matrices(state, control, dt, wheelbase):
    """Linearization of bicycle_step around (state, control): z+ = A z + B u + C."""
    _, _, v, yaw = state
    accel, delta = control
    A, B = np.eye(4), np.zeros((4, 2))
    speed = v + 0.5 * dt * accel
    turn = math.tan(delta) / wheelbase
    yaw_mid = yaw + 0.5 * dt * speed * turn
    cosine, sine = math.cos(yaw_mid), math.sin(yaw_mid)
    yaw_v = 0.5 * dt * turn
    yaw_a = 0.25 * dt * dt * turn
    yaw_delta = 0.5 * dt * speed / (wheelbase * math.cos(delta) ** 2)
    A[0, 2], A[0, 3] = dt * (cosine - speed * sine * yaw_v), -dt * speed * sine
    A[1, 2], A[1, 3] = dt * (sine + speed * cosine * yaw_v), dt * speed * cosine
    A[3, 2] = dt * turn
    B[0, 0] = dt * (0.5 * dt * cosine - speed * sine * yaw_a)
    B[1, 0] = dt * (0.5 * dt * sine + speed * cosine * yaw_a)
    B[0, 1], B[1, 1] = -dt * speed * sine * yaw_delta, dt * speed * cosine * yaw_delta
    B[2, 0] = dt
    B[3, 0] = 0.5 * dt * dt * turn
    B[3, 1] = dt * speed / (wheelbase * math.cos(delta) ** 2)
    C = bicycle_step(state, control, dt, wheelbase) - A @ state - B @ control
    return A, B, C


# ======================================================================================
# Raceline in Frenet coordinates
# ======================================================================================
class RacePath:
    """Closed raceline from a CSV (x, y, ...), resampled evenly with a curvature-based speed profile."""

    def __init__(self, filename, cfg, speed_column=-1, spacing=0.05):
        try:
            data = np.loadtxt(filename, delimiter=',', comments='#', ndmin=2)
        except ValueError:  # a text header line without '#'
            data = np.loadtxt(filename, delimiter=',', skiprows=1, ndmin=2)
        if data.shape[1] < 2 or len(data) < 4 or not np.isfinite(data).all():
            raise ValueError('waypoints must contain >= 4 finite x,y rows')
        if speed_column < -1 or speed_column >= data.shape[1]:
            raise ValueError('speed_column is outside the CSV columns')
        keep = np.r_[True, np.linalg.norm(np.diff(data[:, :2], axis=0), axis=1) > 1e-6]
        data = data[keep]
        if np.linalg.norm(data[-1, :2] - data[0, :2]) < 1e-6:  # a repeated copy of the start
            data = data[:-1]
        xy = np.vstack((data[:, :2], data[0, :2]))
        chord = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        spline = CubicSpline(chord, xy, bc_type='periodic')
        # The spline parameter is not exactly arc length: resample by true distance.
        parameter = np.unique(np.r_[chord, np.linspace(0.0, chord[-1], max(5, int(np.ceil(chord[-1] / 0.02)) + 1))])
        dense = spline(parameter)
        dense_arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))]
        self.length = float(dense_arc[-1])
        self.n = max(8, int(round(self.length / spacing)))
        self.ds = self.length / self.n
        self.s = np.arange(self.n) * self.ds
        at = np.interp(self.s, dense_arc, parameter)
        self.xy = spline(at)
        d1, d2 = spline(at, 1), spline(at, 2)
        norm = np.maximum(np.linalg.norm(d1, axis=1), 1e-9)
        self.tangent = d1 / norm[:, None]
        self.normal = np.column_stack((-self.tangent[:, 1], self.tangent[:, 0]))  # points left
        kappa = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / norm ** 3
        window = int(round(0.5 / self.ds)) | 1  # ~0.5 m moving average, closed loop
        pad = window // 2
        ext = np.r_[kappa[-pad:], kappa, kappa[:pad]]
        self.kappa = np.convolve(ext, np.ones(window) / window, mode='valid')
        self.tree = cKDTree(self.xy)

        # Curvature-limited speed, then braking before and accelerating after each corner.
        speed = np.clip(np.sqrt(cfg.max_lateral_accel / np.maximum(np.abs(self.kappa), 1e-6)),
                        cfg.v_min, cfg.max_speed)
        if speed_column >= 0:
            if np.any(data[:, speed_column] <= 0):
                raise ValueError('reference speeds must be positive')
            column = np.interp(at, chord, np.r_[data[:, speed_column], data[0, speed_column]])
            speed = np.minimum(speed, column)
        for _ in range(2):  # twice so the limits wrap around the loop
            for i in range(self.n - 1, -1, -1):
                speed[i] = min(speed[i], math.sqrt(speed[(i + 1) % self.n] ** 2 + 2 * cfg.max_brake * self.ds))
            for i in range(self.n):
                j = (i + 1) % self.n
                speed[j] = min(speed[j], math.sqrt(speed[i] ** 2 + 2 * cfg.max_accel * self.ds))
        self.speed = speed

    def at(self, s):
        """Raceline quantities at arc lengths `s` (any array, wraps around the loop)."""
        u = (np.asarray(s, dtype=float) % self.length) / self.ds
        i0 = np.floor(u).astype(int) % self.n
        f = u - np.floor(u)
        i1 = (i0 + 1) % self.n
        w = f[:, None]
        tangent = (1 - w) * self.tangent[i0] + w * self.tangent[i1]
        tangent /= np.maximum(np.linalg.norm(tangent, axis=1), 1e-9)[:, None]
        return dict(xy=(1 - w) * self.xy[i0] + w * self.xy[i1],
                    tangent=tangent,
                    normal=np.column_stack((-tangent[:, 1], tangent[:, 0])),
                    yaw=np.arctan2(tangent[:, 1], tangent[:, 0]),
                    kappa=(1 - f) * self.kappa[i0] + f * self.kappa[i1],
                    speed=(1 - f) * self.speed[i0] + f * self.speed[i1])

    def locate(self, position):
        """(s, d): arc length of the closest raceline point and signed offset from it (left > 0)."""
        _, i = self.tree.query(position)
        best = None
        for a in ((i - 1) % self.n, i):
            b = (a + 1) % self.n
            seg = self.xy[b] - self.xy[a]
            f = float(np.clip(np.dot(position - self.xy[a], seg) / max(np.dot(seg, seg), 1e-12), 0.0, 1.0))
            foot = self.xy[a] + f * seg
            dist = float(np.linalg.norm(position - foot))
            if best is None or dist < best[0]:
                best = (dist, (a + f) * self.ds, foot)
        _, s, foot = best
        normal = self.at(np.array([s]))['normal'][0]
        return s, float(np.dot(normal, position - foot))


# ======================================================================================
# Map walls as a distance field
# ======================================================================================
class WallField:
    """Distance from any point to the nearest occupied map cell, computed once per map.

    Equivalent to a nearest-neighbour query on the wall cells, but a lookup instead of a
    search, so checking thousands of candidate poses per cycle costs well under a millisecond.
    """

    def __init__(self, occupied, resolution, origin_x, origin_y, origin_yaw=0.0):
        self.distance_map = distance_transform_edt(~occupied) * resolution  # to the nearest cell centre
        self.resolution = float(resolution)
        self.origin = (float(origin_x), float(origin_y))
        self.cosine, self.sine = math.cos(origin_yaw), math.sin(origin_yaw)
        self.shape = occupied.shape

    def distance(self, x, y):
        """Distance [m] to the nearest wall cell; x and y may be scalars or arrays of any shape."""
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        dx, dy = x - self.origin[0], y - self.origin[1]
        local_x = self.cosine * dx + self.sine * dy
        local_y = -self.sine * dx + self.cosine * dy
        col, row = local_x / self.resolution - 0.5, local_y / self.resolution - 0.5
        value = map_coordinates(self.distance_map, [row.ravel(), col.ravel()], order=1, mode='nearest').reshape(x.shape)
        # Far outside the grid the border value is not a distance: report "far".
        outside = (col < -2) | (row < -2) | (col > self.shape[1] + 1) | (row > self.shape[0] + 1)
        return np.where(outside, 10.0, value)


# ======================================================================================
# Frenet sampling planner
# ======================================================================================
class FrenetPlanner:
    def __init__(self, path, cfg):
        self.path, self.cfg = path, cfg
        seg = cfg.car_length / cfg.n_discs
        self.disc_radius = math.hypot(cfg.car_half_width, seg / 2)  # circle that covers one body slice
        self.disc_offsets = cfg.body_center_offset + (np.arange(cfg.n_discs) - (cfg.n_discs - 1) / 2) * seg
        self.targets = np.linspace(-cfg.max_offset, cfg.max_offset, cfg.num_candidates)
        self.kappa_limit = math.tan(cfg.max_steer) / cfg.wheelbase

    def clearances(self, xy, yaw, walls, obstacle_tree):
        """Gap between the car body and the walls / obstacles at every pose. Arrays shaped like yaw."""
        c = self.cfg
        cx = xy[..., 0, None] + self.disc_offsets * np.cos(yaw)[..., None]
        cy = xy[..., 1, None] + self.disc_offsets * np.sin(yaw)[..., None]
        wall = walls.distance(cx, cy) - self.disc_radius
        wall = wall.min(axis=-1)
        if obstacle_tree is None:
            return wall, np.full(wall.shape, np.inf)
        reach = self.disc_radius + max(c.obstacle_pref, c.obstacle_margin) + 0.05
        dist, _ = obstacle_tree.query(np.column_stack((cx.ravel(), cy.ravel())), distance_upper_bound=reach)
        dist = np.where(np.isfinite(dist), dist, np.inf).reshape(cx.shape) - self.disc_radius
        return wall, dist.min(axis=-1)

    def plan(self, state, walls, obstacle_tree, prev_target=0.0):
        """Choose a path. Returns a dict with the MPC reference and diagnostics."""
        c, path = self.cfg, self.path
        s0, d0 = path.locate(state[:2])
        start = path.at(np.array([s0]))
        theta = float(wrap_angle(state[3] - start['yaw'][0]))
        d0_slope = float(np.clip((1 - start['kappa'][0] * d0) * math.tan(np.clip(theta, -1.2, 1.2)), -1.5, 1.5))

        # --- candidates: d(sigma) from the car's (d, d', d'' = 0) to (target, 0, 0) ---------------
        v = max(float(state[2]), 0.0)
        length = float(np.clip(max(v, 1.0) * c.plan_time, c.plan_min, c.plan_max))   # how far collisions are checked
        n = int(math.ceil(length / c.sample_step)) + 1
        sigma = np.arange(n) * c.sample_step
        length = float(sigma[-1])
        g = path.at(s0 + sigma)
        # The path reaches its offset within L (about one second of travel) and then runs parallel to
        # the raceline. A short convergence keeps the MPC reference close to the raceline, which is
        # what tracks well in hairpins; the long tail is only there for the collision check.
        L = float(np.clip(max(v, 1.0) * c.converge_time, c.converge_min, min(c.converge_max, length)))
        M = np.array([[L ** 3, L ** 4, L ** 5], [3 * L ** 2, 4 * L ** 3, 5 * L ** 4], [6 * L, 12 * L ** 2, 20 * L ** 3]])
        rhs = np.vstack((self.targets - d0 - d0_slope * L, np.full_like(self.targets, -d0_slope),
                         np.zeros_like(self.targets)))
        a3, a4, a5 = np.linalg.solve(M, rhs)
        sg = np.minimum(sigma, L)[None, :]   # past L the polynomial is frozen at its end: offset = target, slope = 0
        d = d0 + d0_slope * sg + a3[:, None] * sg ** 3 + a4[:, None] * sg ** 4 + a5[:, None] * sg ** 5
        dd = d0_slope + 3 * a3[:, None] * sg ** 2 + 4 * a4[:, None] * sg ** 3 + 5 * a5[:, None] * sg ** 4
        # Hold the offset only until the obstacle is passed, then blend back to the raceline. Holding it
        # for the whole window pushes the path into walls that the car would never actually reach.
        release = L
        if obstacle_tree is not None:
            near = np.nonzero(obstacle_tree.query(g['xy'])[0] < c.return_radius)[0]
            if len(near):
                release = max(L, float(sigma[near[-1]]) + c.return_buffer)
        u = np.clip((sigma - release) / c.return_length, 0.0, 1.0)
        blend = 1.0 - u * u * (3.0 - 2.0 * u)
        blend_rate = -6.0 * u * (1.0 - u) / c.return_length * ((sigma > release) & (sigma < release + c.return_length))
        dd = dd * blend[None, :] + d * blend_rate[None, :]
        d = d * blend[None, :]
        scale = 1.0 - g['kappa'][None, :] * d
        xy = g['xy'][None] + d[..., None] * g['normal'][None]
        ref_yaw = np.unwrap(g['yaw'])
        yaw = ref_yaw[None, :] + np.arctan2(dd, np.maximum(scale, 0.2))
        step = np.maximum(np.linalg.norm(np.diff(xy, axis=1), axis=2), 1e-4)
        arc = np.concatenate((np.zeros((len(self.targets), 1)), np.cumsum(step, axis=1)), axis=1)
        curvature = np.diff(yaw, axis=1) / step
        curvature = np.concatenate((curvature[:, :1], curvature), axis=1)
        curvature = uniform_filter1d(curvature, 3, axis=1, mode='nearest')  # smooth along each path

        # --- feasibility ---------------------------------------------------------------------
        # A path may turn no harder than the car can, or than the raceline itself does (the
        # raceline can exceed the steering limit in places; refusing it there would stall the car).
        limit = np.maximum(self.kappa_limit, 1.2 * np.abs(g['kappa']))[None, :]
        ratio = np.max(np.abs(curvature) / limit, axis=1)
        turn_ok = (ratio <= c.turn_slack) & np.all(scale > 0.3, axis=1)
        turn_cost = np.clip((ratio - 1.0) / (c.turn_slack - 1.0), 0.0, 1.0)

        # --- collisions ----------------------------------------------------------------------
        wall_gap, obstacle_gap = self.clearances(xy, yaw, walls, obstacle_tree)
        # A car that is already closer than the margin may stay that close, not closer. Without
        # this rule a car sitting in a tight spot would find every candidate blocked and stop.
        need_wall = min(c.wall_margin, float(wall_gap[0, 0]) - 0.005)
        g0 = float(obstacle_gap[0, 0])
        need_obstacle = min(c.obstacle_margin, g0 - 0.005 - (c.escape_tol if g0 < c.obstacle_margin else 0.0))
        bad = (wall_gap < need_wall) | (obstacle_gap < need_obstacle)
        any_bad = bad.any(axis=1)
        first_bad = np.where(any_bad, bad.argmax(axis=1), n - 1)
        free_arc = arc[np.arange(len(arc)), first_bad]
        valid = turn_ok & ~any_bad

        # --- cost ----------------------------------------------------------------------------
        deviation = np.mean(d ** 2, axis=1) / c.max_offset ** 2
        switching = ((self.targets - prev_target) / c.max_offset) ** 2
        obstacle_cost = 1.0 - np.clip(obstacle_gap.min(axis=1), 0.0, c.obstacle_pref) / c.obstacle_pref
        wall_cost = np.clip((c.wall_pref - wall_gap.min(axis=1)) / c.wall_pref, 0.0, 1.0)
        cost = (c.w_dev * deviation + c.w_switch * switching
                + c.w_obstacle * obstacle_cost + c.w_wall * wall_cost + c.w_turn * turn_cost)

        blocked = not valid.any()
        if blocked:
            # Nothing is free: take the path that stays free the longest and stop before the hit.
            pick = int(np.argmax(np.where(turn_ok, free_arc, -1.0) + 1e-3 * (-cost)))
        else:
            pick = int(np.argmin(np.where(valid, cost, np.inf)))

        # --- speed along the chosen path -----------------------------------------------------
        arc_k, kappa_k = arc[pick], curvature[pick]
        speed = np.minimum(g['speed'], np.sqrt(c.max_lateral_accel / np.maximum(np.abs(kappa_k), 1e-3)))
        speed = np.maximum(speed, c.v_min)
        speed = np.where(obstacle_gap[pick] < c.slow_gap, np.minimum(speed, c.avoid_speed), speed)
        # Obstacle on the raceline: slow down as soon as it is seen, so there is time and room for the
        # lane change. Waiting until the chosen path nearly touches it is too late at racing speed.
        if np.any(obstacle_gap[int(np.argmin(np.abs(self.targets)))] < c.caution_gap):
            speed = np.minimum(speed, c.avoid_speed)
        if blocked:
            room = free_arc[pick] - c.stop_buffer
            depth = max(need_wall - float(wall_gap[pick].min()), need_obstacle - float(obstacle_gap[pick].min()))
            if room <= 0:
                stop = np.full(n, c.creep_speed if depth <= c.creep_depth else 0.0)
            else:
                stop = np.sqrt(2 * c.stop_decel * np.maximum(room - arc_k, 0.0))
                stop = np.maximum(stop, 0.0)
            speed = np.minimum(speed, stop)
        else:
            for j in range(n - 2, -1, -1):  # brake in time for every slow stretch ahead
                speed[j] = min(speed[j], math.sqrt(speed[j + 1] ** 2 + 2 * c.max_brake * (arc_k[j + 1] - arc_k[j])))

        # --- reference for the MPC: advance along the path at an acceleration-limited speed ---
        reference = np.empty((4, c.horizon + 1))
        travelled, now = 0.0, v
        path_yaw = yaw[pick]
        path_yaw = path_yaw + 2 * math.pi * np.round((state[3] - path_yaw[0]) / (2 * math.pi))
        for k in range(c.horizon + 1):
            reference[0, k] = np.interp(travelled, arc_k, xy[pick, :, 0])
            reference[1, k] = np.interp(travelled, arc_k, xy[pick, :, 1])
            target = float(np.interp(travelled, arc_k, speed))
            reference[2, k] = target
            reference[3, k] = np.interp(travelled, arc_k, path_yaw)
            upcoming = now + np.clip(target - now, -c.max_brake * c.dt, c.max_accel * c.dt)
            travelled += 0.5 * (now + upcoming) * c.dt
            now = upcoming
        return dict(path_xy=xy[pick], path_yaw=yaw[pick], path_speed=speed, path_arc=arc_k,
                    reference=reference, target=float(self.targets[pick]), pick=pick, blocked=blocked,
                    valid=int(valid.sum()), turn_ok=int(turn_ok.sum()),
                    wall_gap=float(wall_gap[pick].min()), obstacle_gap=float(obstacle_gap[pick].min()),
                    free_arc=float(free_arc[pick]), s=s0, d=d0, length=length,
                    candidates_xy=xy, candidates_valid=valid)


