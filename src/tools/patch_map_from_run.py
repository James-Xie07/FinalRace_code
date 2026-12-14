#!/usr/bin/env python3
"""Add to the map what the LiDAR sees at the same place on every lap next to a wall, but the map does not have.

Why (real car 12-05, bodek): a 1.5 m stretch of wall/board in the bottom-left corner sits 0.25-0.4 m inside the
mapped wall, about 0.37 m from the raceline. Every lap the tracker made it a parked car and the Frenet planner an
obstacle, so the car braked or stopped in that corner. Writing it into the map used for obstacle checks fixes that;
the particle filter's map is not touched.

A cell is added when, after scan-to-map alignment (modules/scan_align.py), off-map returns land in it on at least
--min-laps different laps and it is within --near-wall m of an existing wall. Things seen on one lap only (people,
a car left on the track) never qualify.

usage: patch_map_from_run.py BAG MAP_YAML RACELINE_CSV OUT_NAME [--min-laps 3] [--near-wall 0.6]
       writes OUT_NAME.pgm / OUT_NAME.yaml next to MAP_YAML and prints what it added.
"""
import argparse
import math
import os
import sys

import numpy as np
import rosbag2_py
import yaml
from PIL import Image
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
from scipy.ndimage import binary_dilation, distance_transform_edt, map_coordinates

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'f1tenth-icra-race'))
from modules.scan_align import align_pose  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('bag'); ap.add_argument('map_yaml'); ap.add_argument('raceline'); ap.add_argument('out_name')
ap.add_argument('--min-laps', type=int, default=3); ap.add_argument('--near-wall', type=float, default=0.6)
ap.add_argument('--off-map', type=float, default=0.20); ap.add_argument('--lidar-x', type=float, default=0.27)
ap.add_argument('--max-range', type=float, default=8.0); ap.add_argument('--min-speed', type=float, default=0.5)
A = ap.parse_args()

meta = yaml.safe_load(open(A.map_yaml))
img = np.array(Image.open(os.path.join(os.path.dirname(A.map_yaml), meta['image'])).convert('L'))
occ_p = img / 255.0 if meta.get('negate', 0) else 1.0 - img / 255.0
occupied = (occ_p > meta.get('free_thresh', 0.196))[::-1]           # row 0 = lowest y; unknown counts as wall
res, (ox, oy) = meta['resolution'], meta['origin'][:2]
wall = distance_transform_edt(~occupied) * res
H, W = occupied.shape
def dist(x, y):
    return map_coordinates(wall, [(np.asarray(y) - oy) / res - 0.5, (np.asarray(x) - ox) / res - 0.5], order=1, mode='constant', cval=0.0)
rl = np.loadtxt(A.raceline, delimiter=',', comments='#', ndmin=2)[:, :2]
seg = np.linalg.norm(np.diff(np.vstack((rl, rl[:1])), axis=0), axis=1); rl_s = np.r_[0, np.cumsum(seg)[:-1]]; L = seg.sum()

r = rosbag2_py.SequentialReader()
r.open(rosbag2_py.StorageOptions(uri=A.bag, storage_id='mcap'), rosbag2_py.ConverterOptions('', ''))
types = {t.name: t.type for t in r.get_all_topics_and_types()}
r.set_filter(rosbag2_py.StorageFilter(topics=['/scan', '/pf/pose/odom']))
Scan, Odom = get_message(types['/scan']), get_message(types['/pf/pose/odom'])
poses, hits = [], {}                                              # pixel -> set of laps
lap, last_s, n_used = 0, None, 0
stamp = lambda h: h.stamp.sec + 1e-9 * h.stamp.nanosec
while r.has_next():
    topic, data, _ = r.read_next()
    if topic == '/pf/pose/odom':
        m = deserialize_message(data, Odom); q = m.pose.pose.orientation
        poses.append((stamp(m.header), m.pose.pose.position.x, m.pose.pose.position.y,
                      math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)), m.twist.twist.linear.x))
        continue
    if len(poses) < 2:
        continue
    m = deserialize_message(data, Scan); t = stamp(m.header)
    p = np.array(poses[-1][1:4]); v = poses[-1][4]
    if len(poses) > 1 and abs(v) < A.min_speed:
        # pf odom may carry no twist: fall back to the pose rate
        (t0, x0, y0, *_), (t1, x1, y1, *_) = poses[-2], poses[-1]
        v = math.hypot(x1 - x0, y1 - y0) / max(t1 - t0, 1e-3)
        if v < A.min_speed:
            continue
    s_now = rl_s[np.argmin(np.hypot(rl[:, 0] - p[0], rl[:, 1] - p[1]))]
    if last_s is not None and last_s > 0.8 * L and s_now < 0.2 * L:
        lap += 1
    last_s = s_now
    rr = np.asarray(m.ranges, float); a = m.angle_min + np.arange(len(rr)) * m.angle_increment
    ok = np.isfinite(rr) & (rr > 0.05) & (rr < A.max_range)
    pl = np.column_stack((A.lidar_x + rr[ok] * np.cos(a[ok]), rr[ok] * np.sin(a[ok])))
    p = align_pose(pl, p, dist, res)
    c, s = math.cos(p[2]), math.sin(p[2])
    mx, my = p[0] + c * pl[:, 0] - s * pl[:, 1], p[1] + s * pl[:, 0] + c * pl[:, 1]
    d = dist(mx, my); sel = (d > A.off_map) & (d < A.near_wall)
    for row, col in zip(((my[sel] - oy) / res).astype(int), ((mx[sel] - ox) / res).astype(int)):
        if 0 <= row < H and 0 <= col < W:
            hits.setdefault((row, col), set()).add(lap)
    n_used += 1
add = np.zeros_like(occupied)
for (row, col), laps in hits.items():
    if len(laps) >= A.min_laps:
        add[row, col] = True
add = binary_dilation(add) & ~occupied                             # close 1-cell gaps between returns
print(f'scans used {n_used}, laps seen {lap + 1}, cells added {int(add.sum())} ({add.sum() * res * res:.2f} m^2)')
from scipy.ndimage import label
lab, n = label(add)
for i in range(1, n + 1):
    rows, cols = np.nonzero(lab == i)
    if len(rows) < 3:
        continue
    xs, ys = ox + (cols + 0.5) * res, oy + (rows + 0.5) * res
    k = np.argmin(np.min(np.hypot(rl[:, 0, None] - xs[None], rl[:, 1, None] - ys[None]), axis=0))
    print(f'  patch {i}: {len(rows)} cells, x {xs.min():.2f}..{xs.max():.2f} y {ys.min():.2f}..{ys.max():.2f}, '
          f'closest to raceline {np.min(np.hypot(rl[:, 0, None] - xs[None], rl[:, 1, None] - ys[None])):.2f} m')
out = img.copy()
out[add[::-1]] = 0
base = os.path.join(os.path.dirname(A.map_yaml), A.out_name)
Image.fromarray(out).save(base + '.pgm')
meta['image'] = A.out_name + '.pgm'
yaml.safe_dump(meta, open(base + '.yaml', 'w'), sort_keys=False)
print('wrote', base + '.yaml')
