"""Fine-tune a hand-made raceline (x,y,yaw,v CSV, e.g. final1.csv) on a map:

1. clearance: points closer than --clear to a wall (unknown cells count as wall) are pushed away from it;
2. smoothness: curvature kinks are removed with a 4th-order (bending) smoother that does not shrink the loop,
   while a weak anchor keeps the original line choice;
3. speed: v = min(v_max, sqrt(a_lat / |kappa|)) followed by forward (accel) / backward (brake) passes.

python3 tune_raceline.py IN.csv MAP.yaml OUT.csv [--clear 0.45] [--v_max 6.0] [--a_lat 4.0] [--a_acc 3.5]
                         [--a_brk 4.0] [--plot out.png]
Output columns: x,y,yaw,v (same as the input), ~0.10 m spacing, closed loop (last point != first).
"""
import argparse

import numpy as np
import yaml
from PIL import Image
from scipy import ndimage
from scipy.interpolate import splev, splprep

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('map_yaml'); ap.add_argument('out')
ap.add_argument('--clear', type=float, default=0.45, help='target distance from a line point to the nearest wall [m]')
ap.add_argument('--v_max', type=float, default=6.0)
ap.add_argument('--a_lat', type=float, default=4.0)
ap.add_argument('--a_acc', type=float, default=3.5)
ap.add_argument('--a_brk', type=float, default=4.0)
ap.add_argument('--k_window', type=float, default=0.5,
                help='speed uses curvature averaged over this length [m] (about one car length), so a one-point kink '
                     'in the line cannot cause a speed dip')
ap.add_argument('--anchor', type=float, default=0.01, help='pull toward the original line per iteration')
ap.add_argument('--iters', type=int, default=600)
ap.add_argument('--plot', default='')
a = ap.parse_args()

m = yaml.safe_load(open(a.map_yaml))
img = np.array(Image.open(a.map_yaml.rsplit('/', 1)[0] + '/' + m['image']).convert('L'))[::-1]
res, (ox, oy) = m['resolution'], m['origin'][:2]
free = img >= 250
dist = ndimage.distance_transform_edt(free) * res
gy, gx = np.gradient(ndimage.gaussian_filter(dist, 1.0))


def sample(field, p):
    return ndimage.map_coordinates(field, [(p[:, 1] - oy) / res, (p[:, 0] - ox) / res], order=1, mode='nearest')


def resample(p, ds=0.10):
    q = np.vstack([p, p[:1]])
    tck, u = splprep([q[:, 0], q[:, 1]], s=0, per=True)
    L = np.sum(np.hypot(*np.diff(q, axis=0).T))
    n = int(round(L / ds))
    x, y = splev(np.linspace(0, 1, n, endpoint=False), tck)
    return np.stack((x, y), -1)


def curvature(p, w=3):
    n = len(p)
    A, C = p[(np.arange(n) - w) % n], p[(np.arange(n) + w) % n]
    cr = (p[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (p[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
    return 2 * cr / (np.linalg.norm(p - A, axis=1) * np.linalg.norm(C - p, axis=1) * np.linalg.norm(C - A, axis=1))


def smooth_k(k, seg):
    w = max(1, int(round(a.k_window / max(np.mean(seg), 1e-3) / 2)))   # half width in points
    ker = np.ones(2 * w + 1) / (2 * w + 1)
    return np.convolve(np.r_[k[-w:], k, k[:w]], ker, mode='valid')     # closed loop


def speed(p, k):
    n = len(p)
    seg = np.hypot(*np.diff(np.vstack([p, p[:1]]), axis=0).T)
    k = smooth_k(k, seg)
    v = np.minimum(a.v_max, np.sqrt(a.a_lat / np.maximum(np.abs(k), 1e-4)))
    for _ in range(3):
        for i in range(n, 0, -1):          # braking: v[j] <= sqrt(v[j+1]^2 + 2 a_brk ds)
            j = i % n
            v[j - 1] = min(v[j - 1], np.sqrt(v[j] ** 2 + 2 * a.a_brk * seg[j - 1]))
        for j in range(1, n + 1):          # acceleration
            v[j % n] = min(v[j % n], np.sqrt(v[j - 1] ** 2 + 2 * a.a_acc * seg[j - 1]))
    return v, seg


def report(tag, p, v):
    k = curvature(p)
    _, seg = speed(p, k)
    cl = sample(dist, p)
    print(f'{tag}: length {seg.sum():.2f} m | clearance min {cl.min():.2f} p5 {np.percentile(cl, 5):.2f} | '
          f'|kappa| max {np.abs(k).max():.2f} | max dkappa/ds {np.abs(np.diff(k) / seg[:-1]).max():.1f} | '
          f'v {v.min():.2f}-{v.max():.2f} | a_lat max {(v ** 2 * np.abs(k)).max():.1f} | lap {(seg / v).sum():.2f} s')
    return cl, k


raw = np.loadtxt(a.inp, delimiter=',')
p0 = resample(raw[:, :2])
v_in = np.interp(np.arange(len(p0)) / len(p0), np.arange(len(raw)) / len(raw), raw[:, 3])
cl0, _ = report('input ', p0, v_in)
p = p0.copy()
for it in range(a.iters):
    n = len(p)
    bend = p[(np.arange(n) - 2) % n] - 4 * p[(np.arange(n) - 1) % n] + 6 * p - 4 * p[(np.arange(n) + 1) % n] + p[(np.arange(n) + 2) % n]
    p = p - 0.06 * bend                                   # remove curvature kinks without shrinking
    d = sample(dist, p)
    g = np.stack((sample(gx, p), sample(gy, p)), -1)
    g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
    push = np.clip(a.clear - d, 0, 0.02)[:, None]
    p = p + push * g                                      # walk uphill in wall distance
    p = p + a.anchor * (p0 - p) * (d >= a.clear)[:, None]  # keep the original line where it is already safe
p = resample(p)
k = curvature(p)
v, seg = speed(p, k)
cl, k = report('output', p, v)
low = np.where(cl < a.clear - 0.02)[0]
if len(low):
    print(f'  {len(low)} points still below {a.clear} m (narrow spots), min {cl.min():.2f} at {np.round(p[np.argmin(cl)], 2)}')
d0 = np.hypot(*(p[:, None, :] - resample(raw[:, :2])[None, ::2, :]).transpose(2, 0, 1)).min(1)
print(f'  max shift from the input line {d0.max():.2f} m (median {np.median(d0):.2f})')
nxt = np.roll(p, -1, axis=0)
yaw = np.arctan2(nxt[:, 1] - p[:, 1], nxt[:, 0] - p[:, 0])
# start where the input started
i0 = int(np.argmin(np.hypot(*(p - raw[0, :2]).T)))
p, yaw, v = np.roll(p, -i0, 0), np.roll(yaw, -i0), np.roll(v, -i0)
np.savetxt(a.out, np.column_stack((p, yaw, v)), delimiter=',', fmt=['%.4f', '%.4f', '%.4f', '%.3f'])
print(f'wrote {a.out}: {len(p)} points')

if a.plot:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    H, W = img.shape
    fig, ax = plt.subplots(2, 1, figsize=(18, 14))
    ax[0].imshow(img[::-1], cmap='gray', extent=[ox, ox + W * res, oy, oy + H * res])
    ax[0].plot(raw[:, 0], raw[:, 1], 'r-', lw=1.5, label='input')
    sc = ax[0].scatter(p[:, 0], p[:, 1], c=v, s=4, cmap='viridis', label='tuned (colour = speed)')
    plt.colorbar(sc, ax=ax[0], fraction=0.02)
    ax[0].legend(); ax[0].set_title('tuned raceline')
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s_in = np.r_[0, np.cumsum(np.hypot(*np.diff(raw[:, :2], axis=0).T))]
    ax[1].plot(s_in, raw[:, 3], 'r-', label='input v')
    ax[1].plot(s, v, 'g-', label='tuned v')
    ax[1].plot(s, np.roll(sample(dist, p), 0), 'k:', label='tuned clearance [m]')
    ax[1].axhline(a.clear, color='k', lw=0.5)
    ax[1].legend(); ax[1].set_xlabel('s [m]'); ax[1].grid(alpha=0.3)
    plt.savefig(a.plot, dpi=60, bbox_inches='tight')
