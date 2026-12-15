"""Raceline geometry and map wall distances used by the LiDAR tracker."""
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree

class Raceline:
    """Closed raceline, resampled every `spacing` m."""

    def __init__(self, filename, spacing=0.05):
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
        d1 = spline(t, 1)
        nrm = np.linalg.norm(d1, axis=1)
        self.tangent = d1 / nrm[:, None]
        self.normal = np.column_stack((-self.tangent[:, 1], self.tangent[:, 0]))   # left
        self.tree = cKDTree(self.xy)

    def index(self, s):
        return (np.round(np.asarray(s) / self.ds).astype(int)) % self.n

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
    """Distance to the nearest wall in the map frame."""

    def __init__(self, occupied, resolution, origin_xy):
        self.res = float(resolution)
        self.ox, self.oy = float(origin_xy[0]), float(origin_xy[1])
        self.wall = (distance_transform_edt(~occupied) * self.res).astype(np.float32)

    def rc(self, x, y):
        return (np.asarray(y) - self.oy) / self.res - 0.5, (np.asarray(x) - self.ox) / self.res - 0.5

    def wall_at(self, x, y):
        r, c = self.rc(x, y)
        shape = np.shape(r)
        return map_coordinates(self.wall, [np.ravel(r), np.ravel(c)], order=1, mode='constant', cval=0.0).reshape(shape)

    @staticmethod
    def from_yaml(path):
        path = Path(path)
        meta = yaml.safe_load(path.read_text())
        img = np.asarray(Image.open(path.parent / meta['image']).convert('L'), dtype=float) / 255.0
        occ_p = img if meta.get('negate', 0) else 1.0 - img
        occupied = (occ_p > meta.get('free_thresh', 0.196))[::-1]   # unknown counts as wall
        return TrackGrid(occupied, meta['resolution'], meta['origin'][:2])
