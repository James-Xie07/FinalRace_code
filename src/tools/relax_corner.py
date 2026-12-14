#!/usr/bin/env python3
"""Reshape one stretch of a raceline so the car can actually drive it: no turn tighter than --min-radius,
at least --clearance from the walls, as little extra length as possible. Outside the window the line is unchanged.

Why (real car 12-05): bodek_v2's bottom-left S-bend asks for a 0.64 m radius (s 58.3) and 0.78 m (s 55.6); the car
turns no tighter than 0.74 m (wheelbase 0.33, 0.4189 rad). Every lap the steering sat at its limit, the car ran
0.9-1.3 m wide, touched the wall and twice stopped.

usage: relax_corner.py IN.csv OUT.csv MAP.yaml S0 S1 [--min-radius 0.9] [--clearance 0.40]
IN/OUT: x,y,yaw,v (0.1 m spacing). The speed column is recomputed for the whole loop (a_lat 4.5, accel 3.5,
brake 4.0, v_max 8.0 -- the profile bodek_v2 was made with; the script prints how far it is from IN's speeds
outside the window as a check).
"""
import argparse
import numpy as np
import yaml
from PIL import Image
from scipy import ndimage, optimize
from scipy.interpolate import CubicSpline, splev, splprep

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('map_yaml'); ap.add_argument('s0', type=float); ap.add_argument('s1', type=float)
ap.add_argument('--min-radius', type=float, default=0.9); ap.add_argument('--clearance', type=float, default=0.40)
ap.add_argument('--knots', type=int, default=8)
ap.add_argument('--a-lat', type=float, default=4.5, help='lateral acceleration for the speed profile [m/s2] (12-05 car fit: ~3.4)')
A_ = ap.parse_args()
VMAX, ALAT, AACC, ABRK, KW = 8.0, A_.a_lat, 3.5, 4.0, 0.5

m = yaml.safe_load(open(A_.map_yaml)); img = np.array(Image.open(A_.map_yaml.rsplit('/', 1)[0] + '/' + m['image']).convert('L'))[::-1]
res, (ox, oy) = m['resolution'], m['origin'][:2]
dist = ndimage.distance_transform_edt(img >= 250) * res                      # unknown counts as wall
def clearance(p):
    return ndimage.map_coordinates(dist, [(p[:, 1] - oy) / res - 0.5, (p[:, 0] - ox) / res - 0.5], order=1, mode='constant')

A = np.loadtxt(A_.inp, delimiter=',')
P = A[:, :2]; n = len(P)
seg0 = np.hypot(*np.diff(np.vstack([P, P[:1]]), axis=0).T); s = np.r_[0, np.cumsum(seg0)[:-1]]; L = seg0.sum()
tang = np.gradient(np.vstack([P[-1:], P, P[:1]]), axis=0)[1:-1]; tang /= np.linalg.norm(tang, axis=1)[:, None]
nrm = np.stack((-tang[:, 1], tang[:, 0]), -1)
rel = (s - A_.s0) % L; W = (A_.s1 - A_.s0) % L; inwin = rel <= W
knots = np.linspace(0, W, A_.knots + 2)

def curv(p, w=3):
    k = len(p); a, c = p[(np.arange(k) - w) % k], p[(np.arange(k) + w) % k]
    cr = (p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    return 2 * cr / (np.linalg.norm(p - a, axis=1) * np.linalg.norm(c - p, axis=1) * np.linalg.norm(c - a, axis=1))
def resample(p, ds=0.10):
    q = np.vstack([p, p[:1]]); tck, _ = splprep([q[:, 0], q[:, 1]], s=0, per=True)
    Lq = np.sum(np.hypot(*np.diff(q, axis=0).T)); k = int(round(Lq / ds))
    return np.stack(splev(np.linspace(0, 1, k, endpoint=False), tck), -1)
def speed(p):
    k = len(p); seg = np.hypot(*np.diff(np.vstack([p, p[:1]]), axis=0).T)
    kk = curv(p); w = max(1, int(round(KW / seg.mean() / 2)))
    kk = np.convolve(np.r_[kk[-w:], kk, kk[:w]], np.ones(2 * w + 1) / (2 * w + 1), 'valid')
    v = np.minimum(VMAX, np.sqrt(ALAT / np.maximum(np.abs(kk), 1e-4)))
    for _ in range(3):
        for i in range(k, 0, -1):
            j = i % k; v[j - 1] = min(v[j - 1], np.sqrt(v[j] ** 2 + 2 * ABRK * seg[j - 1]))
        for j in range(1, k + 1):
            v[j % k] = min(v[j % k], np.sqrt(v[j - 1] ** 2 + 2 * AACC * seg[j - 1]))
    return v
def shape(x):
    d = CubicSpline(knots, np.r_[0, x, 0], bc_type='clamped')(np.clip(rel, 0, W)) * inwin
    return P + d[:, None] * nrm, d
kmax = 1.0 / A_.min_radius
def cost(x):
    p, d = shape(x)
    k = np.abs(curv(p)); c = clearance(p)
    seg = np.hypot(*np.diff(np.vstack([p, p[:1]]), axis=0).T)
    return (1e4 * np.sum(np.maximum(k - kmax, 0) ** 2) + 1e4 * np.sum(np.maximum(A_.clearance - c, 0) ** 2)
            + 2.0 * (seg.sum() - L) + 0.05 * np.mean(d ** 2) + 0.5 * np.sum(np.maximum(k - 0.8 * kmax, 0) ** 2))
best = None
for x0 in (np.zeros(A_.knots), 0.1 * np.ones(A_.knots), -0.1 * np.ones(A_.knots)):
    r = optimize.minimize(cost, x0, method='Powell', options=dict(maxiter=20000, xtol=1e-4, ftol=1e-8))
    if best is None or r.fun < best.fun: best = r
p, d = shape(best.x)
q = resample(p)
v = speed(q)
yaw = np.unwrap(np.arctan2(*np.gradient(np.vstack([q[-1:], q, q[:1]]), axis=0)[1:-1][:, ::-1].T))
yaw = (yaw + np.pi) % (2 * np.pi) - np.pi
# start the loop where IN starts
i0 = int(np.argmin(np.hypot(*(q - P[0]).T))); q, v, yaw = np.roll(q, -i0, 0), np.roll(v, -i0), np.roll(yaw, -i0)
np.savetxt(A_.out, np.column_stack((q, yaw, v)), delimiter=',', fmt='%.4f')
kin, kout = np.abs(curv(P)), np.abs(curv(q))
cin, cout = clearance(P), clearance(q)
print('knot offsets [m]:', np.round(best.x, 3))
print('min radius  in %.2f m -> out %.2f m   (target >= %.2f)' % (1 / kin.max(), 1 / kout.max(), A_.min_radius))
print('min wall clearance  in %.2f -> out %.2f m (target >= %.2f)' % (cin.min(), cout.min(), A_.clearance))
print('length %.2f -> %.2f m; max lateral move %.2f m' % (L, np.sum(np.hypot(*np.diff(np.vstack([q, q[:1]]), axis=0).T)), np.abs(d).max()))
vin_re = speed(P)
print('speed check: IN speeds vs this profile recomputed on IN: max diff %.2f m/s (0 = same recipe as IN)' % np.abs(vin_re - A[:, 3]).max())
t_in = np.sum(seg0 / A[:, 3]); segq = np.hypot(*np.diff(np.vstack([q, q[:1]]), axis=0).T); t_out = np.sum(segq / v)
print('estimated lap %.2f -> %.2f s' % (t_in, t_out))
