#!/usr/bin/env python3
"""Smooth speed profile for a raceline (x,y,yaw,v csv): no brake-accelerate-brake between linked corners.

Why (real car 12-05, run 1205_204815): every lap the car did 5 dips of ~1.5 s (3.5 -> 2.0 -> 4 m/s at 3.4-3.7 m/s2) in
the M-bend and right-side corners because the profile itself accelerated between corners 5-6 m apart.
1. corner limit v = sqrt(a_lat / |kappa|) (kappa smoothed over 0.5 m)
2. linked corners: a speed peak between two corner minima less than --link m apart may rise only --bump above the
   higher of the two minima, so the car flows through a corner sequence at a steady speed
3. accelerate / brake within a friction ellipse (less braking while turning), then smooth over --smooth m and re-apply
   all limits so the result never exceeds the corner limit.
usage: smooth_speed.py IN.csv OUT.csv [--a-lat 3.0] [--a-acc 2.5] [--a-brk 3.0] [--link 7] [--bump 0.4]
"""
import argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--a-lat', type=float, default=3.0); ap.add_argument('--a-acc', type=float, default=2.5)
ap.add_argument('--a-brk', type=float, default=3.0); ap.add_argument('--vmax', type=float, default=8.0)
ap.add_argument('--link', type=float, default=7.0); ap.add_argument('--bump', type=float, default=0.4)
ap.add_argument('--smooth', type=float, default=1.0)
A = ap.parse_args()
D = np.loadtxt(A.inp, delimiter=','); P = D[:, :2]; n = len(P)
seg = np.hypot(*np.diff(np.vstack([P, P[:1]]), axis=0).T); s = np.r_[0, np.cumsum(seg)[:-1]]; L = seg.sum(); ds = seg.mean()
def curv(p, w=3):
    a, c = p[(np.arange(n) - w) % n], p[(np.arange(n) + w) % n]
    cr = (p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    return 2 * cr / (np.linalg.norm(p - a, axis=1) * np.linalg.norm(c - p, axis=1) * np.linalg.norm(c - a, axis=1))
def circ_mean(x, w):
    k = max(1, int(round(w / ds / 2))); return np.convolve(np.r_[x[-k:], x, x[:k]], np.ones(2 * k + 1) / (2 * k + 1), 'valid')
kap = np.abs(circ_mean(curv(P), 0.5))
vlim = np.minimum(A.vmax, np.sqrt(A.a_lat / np.maximum(kap, 1e-4)))
v = vlim.copy()
# linked corners
for _ in range(5):
    w3 = int(3.0 / ds)
    # real corner minima only: at least 0.5 m/s below the fastest point within 3 m on each side
    mins = [i for i in range(n) if v[i] <= v[i - 1] and v[i] <= v[(i + 1) % n] and v[i] < A.vmax - 0.5
            and v[np.arange(i - w3, i) % n].max() - v[i] > 0.5 and v[np.arange(i + 1, i + w3 + 1) % n].max() - v[i] > 0.5]
    if len(mins) < 2:
        break
    for a, b in zip(mins, mins[1:] + [mins[0] + n]):
        gap = (s[b % n] - s[a]) % L
        if 0 < gap <= A.link:
            cap = max(v[a], v[b % n]) + A.bump
            idx = np.arange(a, b + 1) % n
            v[idx] = np.minimum(v[idx], cap)
def limits(v):
    for _ in range(3):
        for i in range(n - 1, -1, -1):          # braking, friction ellipse
            j = (i + 1) % n; lat = min((v[j] ** 2 * kap[j]) / (A.a_lat * 1.13), 1.0)
            ab = A.a_brk * np.sqrt(max(1 - lat ** 2, 0.1)); v[i] = min(v[i], np.sqrt(v[j] ** 2 + 2 * ab * seg[i]))
        for i in range(n):                      # acceleration, friction ellipse
            j = (i + 1) % n; lat = min((v[i] ** 2 * kap[i]) / (A.a_lat * 1.13), 1.0)
            aa = A.a_acc * np.sqrt(max(1 - lat ** 2, 0.1)); v[j] = min(v[j], np.sqrt(v[i] ** 2 + 2 * aa * seg[i]))
    return v
v = limits(np.minimum(v, vlim))
for _ in range(3):
    v = limits(np.minimum(circ_mean(v, A.smooth), vlim))
np.savetxt(A.out, np.column_stack((D[:, :3], v)), delimiter=',', fmt='%.4f')
def dips(v):
    mins = [i for i in range(n) if v[i] < v[i - 1] and v[i] <= v[(i + 1) % n]]
    out = 0
    for i in mins:
        w = int(4.0 / ds); seg_v = v[np.arange(i - w, i + w) % n]
        if seg_v[:w].max() - v[i] > 0.6 and seg_v[w:].max() - v[i] > 0.6: out += 1
    return out
lap = lambda v: np.sum(seg / np.maximum(v, 0.3))
cap4 = lambda v: np.minimum(v, 4.0)
print('IN : dips (>0.6 m/s down and up within 4 m) %d | lap %.2f s (cap 4 m/s: %.2f s) | speed min %.2f' % (dips(D[:, 3]), lap(D[:, 3]), lap(cap4(D[:, 3])), D[:, 3].min()))
print('OUT: dips %d | lap %.2f s (cap 4 m/s: %.2f s) | speed min %.2f | never above corner limit: %s' % (dips(v), lap(v), lap(cap4(v)), v.min(), bool(np.all(v <= vlim + 1e-6))))
