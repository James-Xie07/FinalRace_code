"""Build a sim map + centerline + min-curvature raceline (with wall clearance) for a SLAM loop map.

usage: python3 -I ft_build.py clean.npz OUT_DIR [clearance=0.35] [a_lat=4.0] [v_max=6.0] [direction=ccw]
Writes OUT_DIR/final_track.png/.yaml, final_track_centerline.csv (gym lap counter),
       final_track_raceline.csv (x,y,yaw,velocity,curvature), start.txt, check.png
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev
from scipy.optimize import lsq_linear
from scipy import sparse as sp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RES = 0.05
ORIGIN = [0.0, 0.0, 0.0]          # placeholder until the real SLAM yaml is known

npz, out = sys.argv[1], sys.argv[2]
CLEAR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35
A_LAT = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
V_MAX = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0
DIRECTION = sys.argv[6] if len(sys.argv) > 6 else 'ccw'
A_ACC, A_BRK = 3.0, 4.0

z = np.load(npz)
free, hole = z['free'], z['hole']
H, W = free.shape
outer = ~free & ~hole
d_hole = ndi.distance_transform_edt(~hole) * RES
d_outer = ndi.distance_transform_edt(~outer) * RES
d_wall = ndi.distance_transform_edt(free) * RES          # distance to anything that is not free


def px2w(c, r):
    return np.column_stack([ORIGIN[0] + c * RES, ORIGIN[1] + (H - r) * RES])


def w2px(xy):
    return (xy[:, 0] - ORIGIN[0]) / RES, H - (xy[:, 1] - ORIGIN[1]) / RES


def sample(field, xy):
    c, r = w2px(xy)
    return ndi.map_coordinates(field, [r, c], order=1, mode='nearest')


def resample(xy, step):
    q = np.vstack([xy, xy[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.arange(0, s[-1], step)
    return np.column_stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])])


def smooth_loop(xy, step, s=0.05):
    q = resample(xy, 0.1)
    q = np.vstack([q, q[:1]])
    tck, _ = splprep([q[:, 0], q[:, 1]], s=len(q) * s ** 2, per=True)
    x, y = splev(np.linspace(0, 1, 40001), tck)
    return resample(np.column_stack([x, y])[:-1], step)


def geometry(xy):
    t = np.roll(xy, -1, 0) - np.roll(xy, 1, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.column_stack([-t[:, 1], t[:, 0]])                   # left normal
    yaw = np.arctan2(t[:, 1], t[:, 0])
    d1 = (np.roll(xy, -1, 0) - np.roll(xy, 1, 0)) / 2
    d2 = np.roll(xy, -1, 0) - 2 * xy + np.roll(xy, 1, 0)
    k = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.maximum(np.hypot(*d1.T) ** 3, 1e-9)
    return n, yaw, k


# 1. centre line: zero level of d_hole - d_outer (equidistant from the island and the outer walls)
cs = plt.contour(d_hole - d_outer, levels=[0.0])
segs = cs.allsegs[0]
plt.close('all')
seg = max(segs, key=len)
center = px2w(seg[:, 0], seg[:, 1])
area = 0.5 * np.sum(center[:, 0] * np.roll(center[:, 1], -1) - np.roll(center[:, 0], -1) * center[:, 1])
if (area < 0) == (DIRECTION == 'ccw'):
    center = center[::-1]
STEP = 0.2                                # optimisation spacing (coarse = well conditioned)
OUT = 0.05                                # output spacing
BASE_S = float(sys.argv[8]) if len(sys.argv) > 8 else 0.05   # heavier smoothing opens hairpins around thin wall tips
base = smooth_loop(center, STEP, s=BASE_S)
N = len(base)
nrm, _, kc = geometry(base)
print(f'centre line: {N} pts, {N*STEP:.1f} m, wall dist min {sample(d_wall, base).min():.2f} m, |k| max {np.abs(kc).max():.2f}')

# 2. corridor: offsets along the normal that keep CLEAR to every wall, contiguous around 0
offs = np.arange(-2.5, 2.5001, 0.02)
lo = np.zeros(N); hi = np.zeros(N)
for i in range(N):
    pts = base[i] + offs[:, None] * nrm[i]
    ok = sample(d_wall, pts) >= CLEAR
    j0 = np.argmin(np.abs(offs))
    if not ok[j0]:                       # smoothed base is too close to (or inside) a wall: use the nearest free interval
        cand = np.where(ok & (np.abs(offs) <= 0.8))[0]
        if not len(cand):
            continue
        j0 = cand[np.argmin(np.abs(offs[cand]))]
    a = j0
    while a > 0 and ok[a - 1]: a -= 1
    b = j0
    while b < len(offs) - 1 and ok[b + 1]: b += 1
    lo[i], hi[i] = offs[a], offs[b]
tight = np.sum(hi - lo < 1e-9)
print(f'corridor (clearance {CLEAR} m): width median {np.median(hi-lo):.2f} m, {tight} pts too tight to move')

# 3. minimum curvature: min ||D (base + N a)||^2 + reg ||a||^2, lo <= a <= hi  (bounded linear least squares), relinearised
#    + w_cap * sum max(0, |k| - K_CAP)^2 so the sharpest points get pulled under the car's steering limit.
from scipy.optimize import minimize
K_CAP = float(sys.argv[7]) if len(sys.argv) > 7 else 1.1      # car limit ~1.35 1/m (0.74 m radius); keep margin
W_CAP, REG = 2000.0, 0.01
D = sp.diags([1, -2, 1], [-1, 0, 1], shape=(N, N), format='lil'); D[0, N - 1] = 1; D[N - 1, 0] = 1
Dk = D.tocsr() / STEP ** 2                                    # second difference -> curvature [1/m]
DkT = Dk.T.tocsr()


def cost(a):
    P = base + a[:, None] * nrm
    kx, ky = Dk @ P[:, 0], Dk @ P[:, 1]
    kn = np.sqrt(kx ** 2 + ky ** 2) + 1e-12
    ex = np.maximum(kn - K_CAP, 0)
    f = np.sum(kn ** 2) + W_CAP * np.sum(ex ** 2) + REG * np.sum(a ** 2)
    g = 2 * (1 + W_CAP * ex / kn)
    gx, gy = DkT @ (g * kx), DkT @ (g * ky)
    return f, nrm[:, 0] * gx + nrm[:, 1] * gy + 2 * REG * a


res = minimize(cost, np.clip(np.zeros(N), lo, hi), jac=True, method='L-BFGS-B', bounds=list(zip(lo, hi)),
               options=dict(maxiter=150000, maxfun=300000, ftol=1e-14, gtol=1e-9))
alpha = res.x
print(f'opt: {res.message}, iters {res.nit}, alpha {alpha.min():.2f}..{alpha.max():.2f}')
path = base + alpha[:, None] * nrm
race = smooth_loop(path, OUT, s=0.02)
_, yaw, k = geometry(race)
k = ndi.uniform_filter1d(k, 9, mode='wrap')
wd = sample(d_wall, race)

# 4. speed profile
v = np.minimum(V_MAX, np.sqrt(A_LAT / np.maximum(np.abs(k), 1e-6)))
ds = OUT
M = len(race)
for _ in range(2):
    for i in range(1, 2 * M):
        j, p = i % M, (i - 1) % M
        v[j] = min(v[j], math.sqrt(v[p] ** 2 + 2 * A_ACC * ds))
    for i in range(2 * M, 0, -1):
        j, nx = i % M, (i + 1) % M
        v[j] = min(v[j], math.sqrt(v[nx] ** 2 + 2 * A_BRK * ds))
lap = np.sum(ds / v)
print(f'raceline: {len(race)} pts, {len(race)*OUT:.1f} m, wall dist min {wd.min():.2f} p5 {np.percentile(wd,5):.2f} median {np.median(wd):.2f} m, '
      f'|k| max {np.abs(k).max():.2f} (car limit ~1.35), v {v.min():.2f}..{v.max():.2f} m/s, ideal lap {lap:.1f} s')

# 5. files
img = np.where(free, 255, 0).astype(np.uint8)
Image.fromarray(img).save(f'{out}/final_track.png')
with open(f'{out}/final_track.yaml', 'w') as f:
    f.write(f'image: final_track.png\nresolution: {RES}\norigin: [{ORIGIN[0]}, {ORIGIN[1]}, 0.0]\nnegate: 0\n'
            'occupied_thresh: 0.65\nfree_thresh: 0.196\ncenterline: final_track_centerline.csv\n')
wc = sample(d_wall, base)
with open(f'{out}/final_track_centerline.csv', 'w') as f:
    f.write(f'# x_m, y_m, w_tr_right_m, w_tr_left_m\n# final_track centre line, {DIRECTION}, widths = wall distance\n')
    np.savetxt(f, np.column_stack([base, wc, wc]), fmt='%.4f', delimiter=', ')
# start on the straightest stretch: roll so index 0 is there (MPPI/gym both treat index 0 as start)
win = int(4.0 / OUT)
sm = np.convolve(np.r_[np.abs(k)[-win:], np.abs(k), np.abs(k)[:win]], np.ones(win) / win, 'same')[win:-win]
i0 = int(np.argmin(sm))
race, yaw, k, v = (np.roll(a, -i0, 0) for a in (race, yaw, k, v))
with open(f'{out}/final_track_mppi_waypoints.csv', 'w') as f:
    f.write('x,y,yaw,velocity,curvature\n')
    np.savetxt(f, np.column_stack([race, yaw, v, k]), fmt='%.6f', delimiter=',')
with open(f'{out}/start.txt', 'w') as f:
    f.write(f'{race[0,0]:.4f} {race[0,1]:.4f} {yaw[0]:.4f}\n')
print(f'start pose: x={race[0,0]:.2f} y={race[0,1]:.2f} yaw={yaw[0]:.2f}')

# 6. picture: map, centre line (blue), raceline coloured by speed (red slow -> green fast), start (black)
vis = Image.fromarray(np.stack([np.where(free, 255, np.where(hole, 200, 70))] * 3, -1).astype(np.uint8)).convert('RGB')
vis = vis.resize((W * 2, H * 2), Image.NEAREST); dr = ImageDraw.Draw(vis)
cb, rb = w2px(base); dr.line(list(zip(cb * 2, rb * 2)) + [(cb[0] * 2, rb[0] * 2)], fill=(80, 120, 255), width=1)
cr, rr = w2px(race)
for i in range(len(race)):
    t = (v[i] - v.min()) / max(v.max() - v.min(), 1e-6)
    dr.ellipse([cr[i] * 2 - 2, rr[i] * 2 - 2, cr[i] * 2 + 2, rr[i] * 2 + 2], fill=(int(255 * (1 - t)), int(200 * t), 0))
dr.ellipse([cr[0] * 2 - 7, rr[0] * 2 - 7, cr[0] * 2 + 7, rr[0] * 2 + 7], outline=(0, 0, 0), width=3)
c2, r2 = cr[0] * 2 + 25 * math.cos(yaw[0]), rr[0] * 2 - 25 * math.sin(yaw[0])
dr.line([cr[0] * 2, rr[0] * 2, c2, r2], fill=(0, 0, 0), width=3)
vis.save(f'{out}/check.png')
