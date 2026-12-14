"""Refine a closed raceline by moving its points freely in 2-D (not just along fixed normals).

usage: python3 -I ft_refine.py clean.npz in_waypoints.csv OUT_DIR [clearance=0.30] [k_cap=0.9] [a_lat=3.0] [v_max=6.0]

minimise   sum |k_i|^2                                  (smooth, low curvature)
         + W_CAP  * sum max(0, |k_i| - k_cap)^2         (hard-ish curvature limit)
         + W_WALL * sum max(0, clearance - sd(P_i))^2   (signed wall distance, negative inside walls)
         + W_SP   * sum (|P_i+1 - P_i| - h)^2           (even spacing, so k_i = |P_i+1 - 2P_i + P_i-1| / h^2)
Writes OUT_DIR/final_track_mppi_waypoints.csv (x,y,yaw,velocity,curvature), start.txt, check.png.
Uses the same map frame as ft_build.py (resolution 0.05, origin 0,0).
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev
from scipy.optimize import minimize

RES = 0.05
npz, src, out = sys.argv[1:4]
CLEAR = float(sys.argv[4]) if len(sys.argv) > 4 else 0.30
K_CAP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.9
A_LAT = float(sys.argv[6]) if len(sys.argv) > 6 else 3.0
V_MAX = float(sys.argv[7]) if len(sys.argv) > 7 else 6.0
A_ACC, A_BRK = 3.0, 3.0
H_OPT = 0.2
W_CAP, W_WALL, W_SP = 2000.0, 2e5, 2e3

z = np.load(npz); free = z['free']; hole = z['hole']; Hpx, Wpx = free.shape
sd = (ndi.distance_transform_edt(free) - ndi.distance_transform_edt(~free)) * RES   # signed distance to walls [m]
gr, gc = np.gradient(sd)                                                            # per pixel


def rc(P):
    return Hpx - P[:, 1] / RES, P[:, 0] / RES


def samp(f, P):
    r, c = rc(P)
    return ndi.map_coordinates(f, [r, c], order=1, mode='nearest')


def resample(xy, step):
    q = np.vstack([xy, xy[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = max(int(round(s[-1] / step)), 8)
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.column_stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])])


def spline_loop(xy, step, s=0.0):
    q = resample(xy, 0.05); q = np.vstack([q, q[:1]])
    tck, _ = splprep([q[:, 0], q[:, 1]], s=len(q) * s ** 2, per=True)
    x, y = splev(np.linspace(0, 1, 40001), tck)
    return resample(np.column_stack([x, y])[:-1], step)


P0 = resample(np.loadtxt(src, delimiter=',', skiprows=1)[:, :2], H_OPT)
N = len(P0)
h = np.mean(np.hypot(*np.diff(np.vstack([P0, P0[:1]]), axis=0).T))


def cost(flat):
    P = flat.reshape(N, 2)
    Pn, Pp = np.roll(P, -1, 0), np.roll(P, 1, 0)
    A = (Pn - 2 * P + Pp) / h ** 2                       # curvature vector
    kn = np.linalg.norm(A, axis=1) + 1e-12
    ex = np.maximum(kn - K_CAP, 0)
    f = np.sum(kn ** 2) + W_CAP * np.sum(ex ** 2)
    gA = (2 * kn + 2 * W_CAP * ex)[:, None] * A / kn[:, None]           # dF/dA
    g = (np.roll(gA, 1, 0) - 2 * gA + np.roll(gA, -1, 0)) / h ** 2      # A_i depends on P_i-1, P_i, P_i+1
    # walls
    dist = samp(sd, P)
    v = np.maximum(CLEAR - dist, 0)
    f += W_WALL * np.sum(v ** 2)
    gdr, gdc = samp(gr, P), samp(gc, P)                  # d sd / d row, d sd / d col  (per pixel)
    dsd_dx, dsd_dy = gdc / RES * RES, -gdr / RES * RES   # sd already in metres; 1 px = RES m -> per metre: /RES*RES? see below
    dsd_dx, dsd_dy = gdc / 1.0, -gdr / 1.0               # sd[m] per pixel step; x = c*RES -> d/dx = (d/dc)/RES
    dsd_dx, dsd_dy = dsd_dx / RES, dsd_dy / RES
    g[:, 0] += W_WALL * (-2 * v) * dsd_dx
    g[:, 1] += W_WALL * (-2 * v) * dsd_dy
    # spacing
    e = Pn - P; L = np.linalg.norm(e, axis=1) + 1e-12; dl = L - h
    f += W_SP * np.sum(dl ** 2)
    ge = (2 * W_SP * dl / L)[:, None] * e
    g += np.roll(ge, 1, 0) - ge
    return f, g.ravel()


def report(P, tag):
    A = (np.roll(P, -1, 0) - 2 * P + np.roll(P, 1, 0)) / h ** 2
    k = np.linalg.norm(A, axis=1); d = samp(sd, P)
    print(f'{tag}: |k| max {k.max():.2f} p95 {np.percentile(k,95):.2f}, wall min {d.min():.2f} m, pts over cap {np.sum(k > K_CAP)}')


report(P0, 'start ')
res = minimize(cost, P0.ravel(), jac=True, method='L-BFGS-B', options=dict(maxiter=60000, maxfun=120000))
P = res.x.reshape(N, 2)
print('opt:', res.message, 'iters', res.nit)
report(P, 'refined')

# output at 0.05 m with true (spline) curvature
race = spline_loop(P, 0.05, s=0.01)
q = np.vstack([race, race[:1]])
tck, _ = splprep([q[:, 0], q[:, 1]], s=0, per=True)
u = np.linspace(0, 1, len(race), endpoint=False)
dx, dy = splev(u, tck, der=1); ddx, ddy = splev(u, tck, der=2)
k = (dx * ddy - dy * ddx) / (dx ** 2 + dy ** 2) ** 1.5
yaw = np.arctan2(dy, dx)
wd = samp(sd, race)
M = len(race); ds = np.mean(np.hypot(*np.diff(q, axis=0).T))
v = np.minimum(V_MAX, np.sqrt(A_LAT / np.maximum(np.abs(k), 1e-6)))
for _ in range(2):
    for i in range(1, 2 * M):
        j, p = i % M, (i - 1) % M; v[j] = min(v[j], math.sqrt(v[p] ** 2 + 2 * A_ACC * ds))
    for i in range(2 * M, 0, -1):
        j, nx = i % M, (i + 1) % M; v[j] = min(v[j], math.sqrt(v[nx] ** 2 + 2 * A_BRK * ds))
print(f'output: {M} pts, {M*ds:.1f} m, |k| max {np.abs(k).max():.2f} p95 {np.percentile(np.abs(k),95):.2f}, '
      f'wall min {wd.min():.2f} p5 {np.percentile(wd,5):.2f} m, v {v.min():.2f}..{v.max():.2f}, ideal lap {np.sum(ds/v):.1f} s')

win = int(4.0 / 0.05)
ak = np.abs(k)
sm = np.convolve(np.r_[ak[-win:], ak, ak[:win]], np.ones(win) / win, 'same')[win:-win]
i0 = int(np.argmin(sm))
race, yaw, k, v = (np.roll(a, -i0, 0) for a in (race, yaw, k, v))
with open(f'{out}/final_track_mppi_waypoints.csv', 'w') as f:
    f.write('x,y,yaw,velocity,curvature\n')
    np.savetxt(f, np.column_stack([race, yaw, v, k]), fmt='%.6f', delimiter=',')
with open(f'{out}/start.txt', 'w') as f:
    f.write(f'{race[0,0]:.4f} {race[0,1]:.4f} {yaw[0]:.4f}\n')

vis = Image.fromarray(np.stack([np.where(free, 255, np.where(hole, 200, 70))] * 3, -1).astype(np.uint8)).convert('RGB')
vis = vis.resize((Wpx * 2, Hpx * 2), Image.NEAREST); dr = ImageDraw.Draw(vis)
r0, c0 = rc(P0); dr.line(list(zip(c0 * 2, r0 * 2)) + [(c0[0] * 2, r0[0] * 2)], fill=(80, 120, 255), width=1)
rr, cc = rc(race)
for i in range(len(race)):
    t = (v[i] - v.min()) / max(v.max() - v.min(), 1e-6)
    dr.ellipse([cc[i] * 2 - 2, rr[i] * 2 - 2, cc[i] * 2 + 2, rr[i] * 2 + 2], fill=(int(255 * (1 - t)), int(200 * t), 0))
dr.ellipse([cc[0] * 2 - 7, rr[0] * 2 - 7, cc[0] * 2 + 7, rr[0] * 2 + 7], outline=(0, 0, 0), width=3)
vis.save(f'{out}/check.png')
