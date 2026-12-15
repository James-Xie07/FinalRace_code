#!/usr/bin/env python3
"""Pre-drive check for the race3 / f1tenth_race stack. Read-only: subscribes for a few seconds, prints PASS/WARN/FAIL.

  source ~/race3_ws/race3_env.sh
  python3 ~/race3_ws/src/tools/car_check.py [--map MAP.yaml] [--raceline LINE.csv] [--odom /pf/pose/odom] [--secs 4]

Checks
  1. topics alive at a sane rate: odom, /scan (and /perception/obstacles, /drive if the stack is running)
  2. localization: share of LiDAR points that land within 0.15 m of a wall in the map at the current pose
     (a wrong initial pose gives ~10-30 %, a good one 60 %+ even with people / boxes around)
  3. pose sanity: on the drivable map, near the raceline, heading roughly along the raceline (else: wrong direction?)
  4. perception: how many "cars" the tracker reports. With the car alone on the track this should be 0;
     several phantom cars usually mean bad localization (walls not matching the map).
"""
import argparse
import math
import os
import time

import numpy as np
import rclpy
import yaml
from nav_msgs.msg import Odometry
from PIL import Image
from rclpy.node import Node
from scipy import ndimage
from sensor_msgs.msg import LaserScan

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--map', default=f'{ROOT}/race3/maps/bodek_obs.yaml')
ap.add_argument('--raceline', default=f'{ROOT}/race3/waypoints/bodek_strike_9.csv')
ap.add_argument('--odom', default='/pf/pose/odom')
ap.add_argument('--lidar_x', type=float, default=0.27)
ap.add_argument('--secs', type=float, default=4.0)
a = ap.parse_args()

m = yaml.safe_load(open(a.map))
img = np.array(Image.open(os.path.join(os.path.dirname(a.map), m['image'])).convert('L'))[::-1]
res, (ox, oy) = m['resolution'], m['origin'][:2]
wall_dist = ndimage.distance_transform_edt(img > 50) * res        # distance to an occupied (dark) cell
free = img >= 250
line = np.genfromtxt(a.raceline, delimiter=',', comments='#')
line = line[~np.isnan(line).any(axis=1)] if line.ndim == 2 else line

rclpy.init()
node = Node('race3_car_check')
got = {'odom': [], 'scan': [], 'obs': [], 'drive': []}
last = {}


def odom_cb(msg):
    got['odom'].append(time.time())
    q = msg.pose.pose.orientation
    last['pose'] = (msg.pose.pose.position.x, msg.pose.pose.position.y,
                    math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)))


def scan_cb(msg):
    got['scan'].append(time.time())
    last['scan'] = msg


node.create_subscription(Odometry, a.odom, odom_cb, 10)
node.create_subscription(LaserScan, '/scan', scan_cb, 10)
try:
    from f1tenth_race_msgs.msg import ObstacleArray
    from ackermann_msgs.msg import AckermannDriveStamped

    def obs_cb(msg):
        got['obs'].append(time.time())
        last['obs'] = len(msg.obstacles)
    node.create_subscription(ObstacleArray, '/perception/obstacles', obs_cb, 10)
    node.create_subscription(AckermannDriveStamped, '/drive', lambda m_: got['drive'].append(time.time()), 10)
except ImportError:
    pass

t0 = time.time()
while time.time() - t0 < a.secs:
    rclpy.spin_once(node, timeout_sec=0.05)

ok = True


def report(level, text):
    global ok
    ok &= level != 'FAIL'
    print(f'[{level:4s}] {text}')


def rate(k):
    # measured between the first and last message: DDS discovery takes 1-2 s after start, so dividing by the
    # whole window under-reports a healthy 15 Hz topic
    t = got[k]
    return (len(t) - 1) / (t[-1] - t[0]) if len(t) > 2 and t[-1] > t[0] else 0.0


for k, topic, lo in (('odom', a.odom, 8), ('scan', '/scan', 8)):
    r = rate(k)
    report('PASS' if r >= lo else 'FAIL', f'{topic}: {r:.1f} Hz' + ('' if r >= lo else f' (need >= {lo})'))
for k, topic in (('obs', '/perception/obstacles'), ('drive', '/drive')):
    r = rate(k)
    report('PASS' if r > 5 else 'WARN', f'{topic}: {r:.1f} Hz' + ('' if r > 5 else ' (stack not running?)'))

if 'pose' in last and 'scan' in last:
    x, y, th = last['pose']
    s = last['scan']
    r = np.asarray(s.ranges, float)
    ang = s.angle_min + np.arange(len(r)) * s.angle_increment
    good = np.isfinite(r) & (r > s.range_min) & (r < min(s.range_max, 15.0))
    lx, ly = a.lidar_x + r[good] * np.cos(ang[good]), r[good] * np.sin(ang[good])
    px, py = x + math.cos(th) * lx - math.sin(th) * ly, y + math.sin(th) * lx + math.cos(th) * ly
    d = ndimage.map_coordinates(wall_dist, [(py - oy) / res, (px - ox) / res], order=0, mode='nearest')
    match = float((d < 0.15).mean())
    report('PASS' if match >= 0.55 else ('WARN' if match >= 0.4 else 'FAIL'),
           f'localization: {100 * match:.0f} % of LiDAR points on map walls'
           + ('' if match >= 0.55 else ' -> re-set the initial pose (2D Pose Estimate) and drive a few metres'))
    ci, ri = int((x - ox) / res), int((y - oy) / res)
    on_map = 0 <= ri < free.shape[0] and 0 <= ci < free.shape[1] and free[ri, ci]
    i = int(np.argmin(np.hypot(line[:, 0] - x, line[:, 1] - y)))
    off = float(np.hypot(line[i, 0] - x, line[i, 1] - y))
    dyaw = abs(math.degrees(math.atan2(math.sin(th - line[i, 2]), math.cos(th - line[i, 2]))))
    report('PASS' if on_map else 'FAIL', f'pose ({x:.2f}, {y:.2f}) yaw {math.degrees(th):.0f} deg is '
           + ('on the drivable map' if on_map else 'NOT on the drivable map'))
    report('PASS' if off < 1.0 else 'WARN', f'{off:.2f} m from the raceline')
    report('PASS' if dyaw < 60 else 'FAIL', f'heading {dyaw:.0f} deg off the raceline direction'
           + ('' if dyaw < 60 else ' -> car points the wrong way (or wrong pose)'))
else:
    report('FAIL', 'no pose and/or scan received')

if 'obs' in last:
    n = last['obs']
    report('PASS' if n == 0 else 'WARN', f'tracker reports {n} car(s)'
           + ('' if n == 0 else ' - fine if other cars are really there; phantom cars usually mean bad localization'))

print('\nRESULT:', 'READY (hold the deadman to drive)' if ok else 'NOT READY - fix the FAIL lines first')
node.destroy_node()
rclpy.shutdown()
