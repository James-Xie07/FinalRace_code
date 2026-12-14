"""Scan-to-map alignment: nudge the localization pose onto the map before the map is used to tell walls from obstacles.

Why (real car 12-05, bodek, 4 m/s bag): the particle filter's heading was 2-3 deg off (p90 6 deg) and its pose
jumped 5-16 cm between scans. At 3-6 m range that puts real walls 0.15-0.3 m away from the map walls, past the
0.2-0.25 m "this is a wall" gap, so wall points were clustered into phantom cars (median 46 off-map points per scan,
2 after aligning; time with a phantom in our lane within 4 m: 9.3 s -> 2.9 s in a 97 s drive).

Gauss-Newton on the map's wall distance field (chamfer matching) with a prior on the input pose, so directions the
walls cannot fix (sliding along a straight corridor) stay where the localization put them. ~1-2 ms for 800 points.
"""
import math

import numpy as np


def align_pose(points_local, pose, distance, step, inlier=0.30, iters=6, prior=(0.5, 0.5, 0.1), max_corr=(0.3, 0.3, 0.12)):
    """points_local: (N, 2) scan points in the car frame; pose: (x, y, yaw) in the map;
    distance(x, y): wall distance [m] for arrays; step: finite-difference step [m] (map resolution);
    prior: std of the input pose (x, y [m], yaw [rad]); max_corr: largest correction returned.
    Returns the corrected pose (the input pose if the scan does not see enough wall)."""
    p0 = np.asarray(pose, dtype=float)
    pl = np.asarray(points_local, dtype=float)
    if len(pl) < 30:
        return p0.copy()
    info_prior = np.diag(1.0 / np.square(np.asarray(prior, dtype=float)))
    sigma2 = 0.05 ** 2                                   # wall-point noise incl. map raster [m^2]
    p = p0.copy()
    for _ in range(iters):
        c, s = math.cos(p[2]), math.sin(p[2])
        mx = p[0] + c * pl[:, 0] - s * pl[:, 1]
        my = p[1] + s * pl[:, 0] + c * pl[:, 1]
        d = distance(mx, my)
        sel = d < inlier                                  # wall returns only; obstacles stay out of the fit
        if sel.sum() < 30:
            return p0.copy()
        mx, my, d = mx[sel], my[sel], d[sel]
        gx = (distance(mx + step, my) - distance(mx - step, my)) / (2 * step)
        gy = (distance(mx, my + step) - distance(mx, my - step)) / (2 * step)
        J = np.column_stack((gx, gy, -(my - p[1]) * gx + (mx - p[0]) * gy))
        w = np.minimum(1.0, 0.1 / np.maximum(d, 1e-6))    # Huber: far points pull less
        H = (J * w[:, None]).T @ J / sigma2 + info_prior
        g = (J * w[:, None]).T @ d / sigma2 + info_prior @ (p - p0)
        delta = -np.linalg.solve(H, g)
        p = p + delta
        if abs(delta[0]) + abs(delta[1]) < 1e-3 and abs(delta[2]) < 1e-3:
            break
    corr = np.clip(p - p0, -np.asarray(max_corr), np.asarray(max_corr))
    return p0 + corr
