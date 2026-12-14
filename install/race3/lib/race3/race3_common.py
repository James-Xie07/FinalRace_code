"""Shared pieces for the race3 nodes: raceline in Frenet coordinates and the track grids.

Coordinates: map frame, metres. A car pose is its rear axle (base_link), as in the gym and on the car.
"""
import math
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree

# Car geometry (F1TENTH): body 0.58 x 0.31 m, centre 0.165 m ahead of the rear axle.
# The body is covered by three circles along its axis.
CAR_HALF_WIDTH = 0.155
CAR_LENGTH = 0.58
BODY_CENTER = 0.165
_SLICE = CAR_LENGTH / 3
CIRCLE_OFFSETS = BODY_CENTER + np.array([-_SLICE, 0.0, _SLICE])
CIRCLE_RADIUS = math.hypot(CAR_HALF_WIDTH, _SLICE / 2)          # ~0.183 m
WHEELBASE = 0.33


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


class Raceline:
    """Closed raceline, resampled every `spacing` m, with a curvature/acceleration-limited speed profile."""

    def __init__(self, filename, spacing=0.05, a_lat=3.0, v_max=6.0, a_acc=4.0, a_brk=4.0):
        data = np.loadtxt(filename, delimiter=',', comments='#', skiprows=1, ndmin=2)
        xy = data[:, :2]
        keep = np.r_[True, np.linalg.norm(np.diff(xy, axis=0), axis=1) > 1e-6]
        xy = xy[keep]
        if np.linalg.norm(xy[-1] - xy[0]) < 1e-6:
            xy = xy[:-1]
        loop = np.vstack((xy, xy[:1]))
        chord = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]
        spline = CubicSpline(chord, loop, bc_type='periodic')
        dense_t = np.linspace(0.0, chord[-1], int(chord[-1] / 0.01) + 1)
        dense = spline(dense_t)
        arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))]
        self.length = float(arc[-1])
        self.n = int(round(self.length / spacing))
        self.ds = self.length / self.n
        self.s = np.arange(self.n) * self.ds
        t = np.interp(self.s, arc, dense_t)
        self.xy = spline(t)
        d1, d2 = spline(t, 1), spline(t, 2)
        nrm = np.linalg.norm(d1, axis=1)
        self.tangent = d1 / nrm[:, None]
        self.normal = np.column_stack((-self.tangent[:, 1], self.tangent[:, 0]))   # left
        self.yaw = np.arctan2(self.tangent[:, 1], self.tangent[:, 0])
        k = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / nrm ** 3
        w = int(round(0.5 / self.ds)) | 1
        self.kappa = np.convolve(np.r_[k[-(w // 2):], k, k[:w // 2]], np.ones(w) / w, 'valid')
        self.tree = cKDTree(self.xy)
        self.speed = self.speed_profile(a_lat, v_max, a_acc, a_brk)

    def speed_profile(self, a_lat, v_max, a_acc, a_brk):
        v = np.minimum(v_max, np.sqrt(a_lat / np.maximum(np.abs(self.kappa), 1e-6)))
        n, ds = self.n, self.ds
        for _ in range(2):
            for i in range(n - 1, -1, -1):
                v[i] = min(v[i], math.sqrt(v[(i + 1) % n] ** 2 + 2 * a_brk * ds))
            for i in range(n):
                j = (i + 1) % n
                v[j] = min(v[j], math.sqrt(v[i] ** 2 + 2 * a_acc * ds))
        return v

    def index(self, s):
        return (np.round(np.asarray(s) / self.ds).astype(int)) % self.n

    def point(self, s, d=0.0):
        """xy of (s, d), and the raceline yaw there (linear interpolation)."""
        u = (np.asarray(s, dtype=float) % self.length) / self.ds
        i0 = np.floor(u).astype(int) % self.n
        i1 = (i0 + 1) % self.n
        f = (u - np.floor(u))[..., None]
        xy = (1 - f) * self.xy[i0] + f * self.xy[i1]
        nrm = (1 - f) * self.normal[i0] + f * self.normal[i1]
        yaw = self.yaw[i0] + f[..., 0] * wrap(self.yaw[i1] - self.yaw[i0])
        return xy + nrm * np.asarray(d, dtype=float)[..., None], yaw

    def locate(self, p):
        """(s, d) of point(s) p (..., 2); d > 0 is left of the raceline."""
        p = np.asarray(p, dtype=float)
        _, i = self.tree.query(p)
        i = np.asarray(i)
        best_d2 = np.full(i.shape, np.inf)
        best_s = np.zeros(i.shape)
        best_d = np.zeros(i.shape)
        for a in ((i - 1) % self.n, i):
            b = (a + 1) % self.n
            seg = self.xy[b] - self.xy[a]
            rel = p - self.xy[a]
            f = np.clip(np.sum(rel * seg, -1) / np.maximum(np.sum(seg * seg, -1), 1e-12), 0, 1)
            foot = self.xy[a] + f[..., None] * seg
            d2 = np.sum((p - foot) ** 2, -1)
            better = d2 < best_d2
            best_d2 = np.where(better, d2, best_d2)
            best_s = np.where(better, (a + f) * self.ds, best_s)
            best_d = np.where(better, np.sum(self.normal[a] * (p - foot), -1), best_d)
        return best_s, best_d


class TrackGrid:
    """Occupancy-derived grids on the map raster: wall distance, raceline s and d of every cell."""

    def __init__(self, occupied, resolution, origin_xy, raceline, corridor_clear=0.30):
        self.res = float(resolution)
        self.ox, self.oy = float(origin_xy[0]), float(origin_xy[1])
        self.occupied = occupied                       # row 0 = lowest y (ROS OccupancyGrid order)
        self.H, self.W = occupied.shape
        self.wall = (distance_transform_edt(~occupied) * self.res).astype(np.float32)
        rows, cols = np.nonzero(self.wall > 0)
        xy = np.column_stack((self.ox + (cols + 0.5) * self.res, self.oy + (rows + 0.5) * self.res))
        s, d = raceline.locate(xy)
        self.s = np.zeros(occupied.shape, np.float32)
        self.d = np.full(occupied.shape, 9.0, np.float32)
        self.s[rows, cols] = s
        self.d[rows, cols] = d
        # Free lateral interval [d_right, d_left] around the raceline where the car centre keeps
        # `corridor_clear` from the walls (used to clamp guide/opponent offsets).
        offs = np.arange(-2.0, 2.0001, 0.05)
        pts = raceline.xy[:, None, :] + offs[None, :, None] * raceline.normal[:, None, :]
        ok = self.wall_at(pts[..., 0], pts[..., 1]) >= corridor_clear
        j0 = len(offs) // 2
        self.d_right = np.zeros(raceline.n)
        self.d_left = np.zeros(raceline.n)
        for i in range(raceline.n):
            a = b = j0
            while a > 0 and ok[i, a - 1]:
                a -= 1
            while b < len(offs) - 1 and ok[i, b + 1]:
                b += 1
            self.d_right[i], self.d_left[i] = offs[a], offs[b]

    def rc(self, x, y):
        return (np.asarray(y) - self.oy) / self.res - 0.5, (np.asarray(x) - self.ox) / self.res - 0.5

    def wall_at(self, x, y):
        r, c = self.rc(x, y)
        shape = np.shape(r)
        return map_coordinates(self.wall, [np.ravel(r), np.ravel(c)], order=1, mode='constant', cval=0.0).reshape(shape)

    @staticmethod
    def from_occupancy_msg(msg, raceline):
        w, h = msg.info.width, msg.info.height
        g = np.asarray(msg.data, dtype=np.int16).reshape(h, w)
        q = msg.info.origin.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        if abs(yaw) > 1e-3:
            raise ValueError('rotated map origins are not supported')
        occupied = (g >= 50) | (g < 0)
        return TrackGrid(occupied, msg.info.resolution, (msg.info.origin.position.x, msg.info.origin.position.y),
                         raceline)

    @staticmethod
    def from_yaml(path, raceline):
        path = Path(path)
        meta = yaml.safe_load(path.read_text())
        img = np.asarray(Image.open(path.parent / meta['image']).convert('L'), dtype=float) / 255.0
        occ_p = img if meta.get('negate', 0) else 1.0 - img
        occupied = (occ_p > meta.get('free_thresh', 0.196))[::-1]   # unknown counts as wall
        return TrackGrid(occupied, meta['resolution'], meta['origin'][:2], raceline)
