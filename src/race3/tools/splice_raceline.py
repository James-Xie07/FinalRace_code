"""Splice line B into line A over A's arc-length window [s_in, s_out] (wraps), with linear blends of
`blend` metres on both sides. Both CSVs: x,y,yaw,v. The output (x,y,yaw,v; v = A's, recomputed later by
tune_raceline.py) should be fed through tune_raceline.py for clearance, smoothing and speed.

python3 splice_raceline.py A.csv B.csv OUT.csv S_IN S_OUT [BLEND]
"""
import sys
import numpy as np

A = np.loadtxt(sys.argv[1], delimiter=','); B = np.loadtxt(sys.argv[2], delimiter=',')
s_in, s_out = float(sys.argv[4]), float(sys.argv[5]); blend = float(sys.argv[6]) if len(sys.argv) > 6 else 2.5
xa, xb = A[:, :2], B[:, :2]
sa = np.r_[0, np.cumsum(np.hypot(*np.diff(xa, axis=0).T))]
L = sa[-1] + np.hypot(*(xa[0] - xa[-1]))
nearest = lambda p: int(np.argmin(np.hypot(*(xb - p).T)))
rel = lambda s: (s - s_in) % L                     # arc length after s_in
span = (s_out - s_in) % L
out = []
# 1) A up to the blend-in start, blending toward B's nearest point
for i in range(len(xa)):
    r = rel(sa[i])
    if r > span + blend and r < L - blend:         # pure A
        out.append((r, xa[i]))
    elif r >= L - blend:                            # blend in: A -> B
        w = (r - (L - blend)) / blend
        out.append((r - L, (1 - w) * xa[i] + w * xb[nearest(xa[i])]))
    elif r > span:                                  # blend out: B -> A
        w = (r - span) / blend
        out.append((r, w * xa[i] + (1 - w) * xb[nearest(xa[i])]))
# 2) B's own points inside the window
i0 = nearest(xa[np.argmin(np.abs(((sa - s_in) % L)))]); i1 = nearest(xa[np.argmin(np.abs(((sa - s_out) % L)))])
idx = np.arange(i0, i1 if i1 > i0 else i1 + len(xb)) % len(xb)
sb = np.r_[0, np.cumsum(np.hypot(*np.diff(xb[idx], axis=0).T))]
for j, k in enumerate(idx):
    out.append((span * sb[j] / max(sb[-1], 1e-6), xb[k]))
out.sort(key=lambda t: t[0])
P = np.array([p for _, p in out])
start = int(np.argmin(np.hypot(*(P - xa[0]).T)))
P = np.roll(P, -start, 0)
keep = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 0.02]
P = P[keep]
nxt = np.roll(P, -1, 0)
yaw = np.arctan2(nxt[:, 1] - P[:, 1], nxt[:, 0] - P[:, 0])
v = np.full(len(P), 3.0)
np.savetxt(sys.argv[3], np.column_stack((P, yaw, v)), delimiter=',', fmt='%.4f')
print(f'spliced {len(idx)} B points into A between s {s_in} and {s_out}: {len(P)} points')
