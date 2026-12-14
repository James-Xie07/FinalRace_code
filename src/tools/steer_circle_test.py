#!/usr/bin/env python3
"""Steering calibration check: drive slow circles with a fixed steering command, measure the real radius from
the particle filter and compare it with what a correctly calibrated car would do (R = wheelbase / tan(steer)).

  source ~/race3_ws/race3_env.sh
  python3 ~/race3_ws/src/tools/steer_circle_test.py [--steer 0.30] [--speed 1.0] [--secs 12]

Needs: SICK + particle_filter running and localized, NOT our race stack (it would also publish /drive), an open
area of about 4 x 4 m, and the deadman held for the whole test. Drives a LEFT circle, pauses 3 s, then a RIGHT
circle. Releasing the deadman stops the car; Ctrl-C stops the script.
"""
import argparse
import math
import time

import numpy as np
import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node

ap = argparse.ArgumentParser()
ap.add_argument('--steer', type=float, default=0.30, help='steering command [rad]')
ap.add_argument('--speed', type=float, default=1.0, help='[m/s]')
ap.add_argument('--secs', type=float, default=12.0, help='duration of each circle [s]')
ap.add_argument('--wheelbase', type=float, default=0.33)
ap.add_argument('--gain', type=float, default=-0.73, help='current steering_angle_to_servo_gain in vesc.yaml')
ap.add_argument('--offset', type=float, default=0.465, help='current steering_angle_to_servo_offset')
ap.add_argument('--static', action='store_true',
                help='no driving, no map: hold the steering at +steer, -steer and 0 (speed 0) for --hold s each so the '
                     'front-wheel angle can be measured by hand (phone protractor / ruler)')
ap.add_argument('--hold', type=float, default=15.0)
a = ap.parse_args()

rclpy.init()
node = Node('steer_circle_test')
pub = node.create_publisher(AckermannDriveStamped, '/drive', 10)
poses = []
node.create_subscription(Odometry, '/pf/pose/odom',
                         lambda m: poses.append((time.time(), m.pose.pose.position.x, m.pose.pose.position.y)), 10)


def drive(speed, steer, secs):
    t0 = time.time()
    while time.time() - t0 < secs:
        msg = AckermannDriveStamped()
        msg.drive.speed, msg.drive.steering_angle = float(speed), float(steer)
        pub.publish(msg)
        rclpy.spin_once(node, timeout_sec=0.02)


def fit_circle(xy):
    # algebraic least squares: x^2 + y^2 + D x + E y + F = 0
    x, y = xy[:, 0], xy[:, 1]
    A = np.column_stack((x, y, np.ones_like(x)))
    D, E, F = np.linalg.lstsq(A, -(x * x + y * y), rcond=None)[0]
    cx, cy = -D / 2, -E / 2
    r = math.sqrt(max(cx * cx + cy * cy - F, 0.0))
    resid = np.abs(np.hypot(x - cx, y - cy) - r)
    return r, float(np.median(resid))


if a.static:
    try:
        for name, st in (('LEFT', a.steer), ('RIGHT', -a.steer), ('STRAIGHT', 0.0)):
            print(f'{name}: holding steer {st:+.2f} rad = {math.degrees(st):+.1f} deg for {a.hold:.0f} s (hold the deadman) '
                  '- measure the front wheel angle now')
            drive(0.0, st, a.hold)
    finally:
        drive(0.0, 0.0, 0.5)
    print(f'real angle / {math.degrees(a.steer):.1f} deg = fraction f  ->  steering_angle_to_servo_gain = {a.gain} / f')
    node.destroy_node()
    rclpy.shutdown()
    raise SystemExit(0)

results = {}
try:
    drive(0.0, 0.0, 1.0)
    if not poses:
        raise SystemExit('no /pf/pose/odom received: start sick_bringup + particle_filter and set the initial pose')
    for name, sign in (('LEFT', 1.0), ('RIGHT', -1.0)):
        print(f'{name}: steer {sign * a.steer:+.2f} rad at {a.speed} m/s for {a.secs:.0f} s ... (hold the deadman)')
        drive(a.speed, 0.0, 0.5)
        t_start = time.time()
        drive(a.speed, sign * a.steer, a.secs)
        drive(0.0, 0.0, 3.0)
        xy = np.array([(x, y) for t, x, y in poses if t_start + 2.0 < t < t_start + a.secs])   # skip the turn-in
        if len(xy) < 15 or np.ptp(xy, axis=0).max() < 0.8:
            print(f'  not enough motion recorded ({len(xy)} poses) - was the deadman held?')
            continue
        r, res = fit_circle(xy)
        act = math.atan(a.wheelbase / r)
        results[name] = act
        print(f'  radius {r:.2f} m (fit error {res:.02f} m) -> real steering {act:.3f} rad = '
              f'{100 * act / a.steer:.0f} % of the command   (ideal radius {a.wheelbase / math.tan(a.steer):.2f} m)')
finally:
    drive(0.0, 0.0, 0.5)

if len(results) == 2:
    mean = (results['LEFT'] + results['RIGHT']) / 2
    ratio = a.steer / mean
    print(f'\nleft {results["LEFT"]:.3f} rad, right {results["RIGHT"]:.3f} rad, mean {mean:.3f} rad '
          f'({100 / ratio:.0f} % of the command)')
    print(f'suggested steering_angle_to_servo_gain: {a.gain * ratio:.3f}   (now {a.gain})')
    asym = (results['LEFT'] - results['RIGHT']) / 2          # >0: turns more to the left -> servo centre is left
    # servo = gain * angle + offset; a real-angle bias b needs offset - new_gain * b
    print(f'left/right difference {2 * asym:+.3f} rad; suggested steering_angle_to_servo_offset: '
          f'{a.offset - a.gain * ratio * asym:.3f}   (now {a.offset}; check that the car drives straight with steer 0)')
node.destroy_node()
rclpy.shutdown()
