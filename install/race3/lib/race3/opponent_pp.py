#!/usr/bin/env python3
"""Simulation opponents: pure pursuit along the raceline, each with its own lateral offset, speed
scale and optional weaving, plus a simple gap keeper so they do not rear-end the car in front.

Drives gym agents 1..N (topics /opp_drive, /opp_drive2, ...; odometry /opp_racecar/odom, /opp_racecar2/odom, ...).
"""
import math
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from race3_common import WHEELBASE, Raceline, TrackGrid


def suffix(i):            # gym naming: opponent 1 -> '', 2 -> '2', ...
    return '' if i == 1 else str(i)


class Opponents(Node):
    def __init__(self):
        super().__init__('race3_opponents')
        share = Path(get_package_share_directory('race3'))
        P = dict(raceline_file=str(share / 'waypoints' / 'race3_raceline.csv'),
                 map_yaml=str(share / 'maps' / 'final_track.yaml'),
                 num_opps=3,
                 speed_scales=[0.70, 0.60, 0.80],    # x raceline speed
                 offsets=[0.0, 0.30, -0.30],         # [m], left > 0
                 weave_amp=[0.0, 0.0, 0.25],         # [m] sinusoidal weaving around the offset
                 weave_period=[6.0, 6.0, 5.0],       # [s]
                 a_lat=3.5, v_max=6.0,
                 gap_time=0.6, min_gap=0.9,          # gap keeper: car-ahead distance target
                 rate=40.0, start_delay=1.0)
        for k, v in P.items():
            self.declare_parameter(k, v)
        self.p = {k: self.get_parameter(k).value for k in P}
        n = int(self.p['num_opps'])
        self.rl = Raceline(self.p['raceline_file'], a_lat=self.p['a_lat'], v_max=self.p['v_max'])
        self.grid = TrackGrid.from_yaml(self.p['map_yaml'], self.rl)
        self.states = {}                       # name -> (x, y, yaw, v)
        self.pubs = []
        self.names = []
        self.create_subscription(Odometry, '/ego_racecar/odom', lambda m: self.odom('ego', m), 5)
        for i in range(1, n + 1):
            name = f'opp_racecar{suffix(i)}'
            self.names.append(name)
            self.create_subscription(Odometry, f'/{name}/odom', lambda m, nm=name: self.odom(nm, m), 5)
            self.pubs.append(self.create_publisher(AckermannDriveStamped, f'/opp_drive{suffix(i)}', 5))
        self.t0 = self.get_clock().now().nanoseconds * 1e-9
        self.create_timer(1.0 / self.p['rate'], self.step)
        self.get_logger().info(f'{n} opponents: speed scales {self.p["speed_scales"][:n]}, offsets {self.p["offsets"][:n]}')

    def odom(self, name, m):
        p = m.pose.pose
        q = p.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        self.states[name] = (p.position.x, p.position.y, yaw, m.twist.twist.linear.x)

    def step(self):
        t = self.get_clock().now().nanoseconds * 1e-9 - self.t0
        if t < self.p['start_delay'] or not all(n in self.states for n in self.names):
            return
        all_names = list(self.states)
        xy = np.array([self.states[n][:2] for n in all_names])
        s_all, d_all = self.rl.locate(xy)
        L = self.rl.length
        for k, name in enumerate(self.names):
            x, y, yaw, v = self.states[name]
            me = all_names.index(name)
            s, d = s_all[me], d_all[me]
            off = self.p['offsets'][k] + self.p['weave_amp'][k] * math.sin(2 * math.pi * t / self.p['weave_period'][k] + k)
            # do not steer into a car that is alongside: hold the current lane instead
            for j in range(len(all_names)):
                if j != me:
                    ds_ = (s_all[j] - s + L / 2) % L - L / 2
                    side = (d_all[j] - d) * np.sign(off - d)
                    if abs(ds_) < 1.2 and 0.0 < side < 1.0:
                        off = d
            ld = float(np.clip(0.6 + 0.25 * v, 0.8, 2.5))
            i = self.rl.index(s + ld)
            off = float(np.clip(off, self.grid.d_right[i] + 0.25, self.grid.d_left[i] - 0.25))
            (tx, ty), _ = self.rl.point(np.array(s + ld), np.array(off))
            alpha = math.atan2(ty - y, tx - x) - yaw
            steer = math.atan(2 * WHEELBASE * math.sin(alpha) / max(math.hypot(tx - x, ty - y), 0.3))
            v_t = self.p['speed_scales'][k] * float(self.rl.speed[self.rl.index(s)])
            # gap keeper: the nearest car ahead in a similar lane
            for j, other in enumerate(all_names):
                if j == me:
                    continue
                gap = (s_all[j] - s) % L
                if 0.45 < gap < 4.0 and abs(d_all[j] - d) < 0.35:   # alongside cars are ignored, as a real driver would
                    v_o = self.states[other][3]
                    want = max(self.p['min_gap'], self.p['gap_time'] * v)
                    v_t = min(v_t, max(0.0, v_o + 1.5 * (gap - 0.4 - want)))
            msg = AckermannDriveStamped()
            msg.drive.speed = float(v_t)
            msg.drive.steering_angle = float(np.clip(steer, -0.4189, 0.4189))
            self.pubs[k].publish(msg)


def main():
    rclpy.init()
    node = Opponents()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
