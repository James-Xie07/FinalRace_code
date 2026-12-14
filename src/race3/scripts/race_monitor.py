#!/usr/bin/env python3
"""Simulation scorekeeper: ego laps / lap times, collisions (wall vs car), overtakes, closest approach.

Prints a summary every 10 s and writes it to `out_file` (JSON) if set.
"""
import json
import math
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import rclpy
from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Bool, Float32, Int32

from race3_common import BODY_CENTER, CIRCLE_OFFSETS, CIRCLE_RADIUS, Raceline, TrackGrid


class Monitor(Node):
    def __init__(self):
        super().__init__('race_monitor')
        share = Path(get_package_share_directory('race3'))
        self.declare_parameter('raceline_file', str(share / 'waypoints' / 'race3_raceline.csv'))
        self.declare_parameter('num_opps', 3)
        self.declare_parameter('out_file', '')
        self.declare_parameter('map_yaml', str(share / 'maps' / 'final_track.yaml'))
        self.rl = Raceline(self.get_parameter('raceline_file').value)
        self.grid = TrackGrid.from_yaml(self.get_parameter('map_yaml').value, self.rl)
        self.yaw = {}
        n = int(self.get_parameter('num_opps').value)
        self.out_file = self.get_parameter('out_file').value
        self.names = ['ego_racecar'] + [f'opp_racecar{"" if i == 1 else i}' for i in range(1, n + 1)]
        self.pose = {}
        self.prog = {}            # unwrapped arc length
        self.last_s = {}
        self.ahead = {}
        self.overtakes = 0
        self.overtaken = 0
        self.min_gap = 9.0
        self.wall_hits = []
        self.car_hits = []
        self.in_collision = False
        self.laps = []
        self.t0 = self.get_clock().now().nanoseconds * 1e-9
        for nm in self.names:
            self.create_subscription(Odometry, f'/{nm}/odom', lambda m, nm=nm: self.odom(nm, m), 10)
        self.create_subscription(Bool, '/ego_racecar/collision', self.collision, 10)
        self.create_subscription(Float32, '/ego_racecar/lap_time', self.lap_time, 10)
        self.create_subscription(Int32, '/ego_racecar/lap_count', self.lap_count, 10)
        self.last_lap_time = 0.0
        self.lap_n = 0
        self.create_timer(10.0, self.report)

    def odom(self, nm, m):
        now = self.get_clock().now().nanoseconds * 1e-9
        self.last_t = getattr(self, 'last_t', {})
        if now - self.last_t.get(nm, -1.0) < 0.02:
            return
        self.last_t[nm] = now
        p = m.pose.pose
        q = p.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        self.speed = getattr(self, 'speed', {}); self.speed[nm] = m.twist.twist.linear.x
        self.yaw[nm] = yaw
        self.pose[nm] = (p.position.x + BODY_CENTER * math.cos(yaw), p.position.y + BODY_CENTER * math.sin(yaw))
        s, _ = self.rl.locate(np.array(self.pose[nm]))
        s = float(s)
        if nm in self.last_s:
            ds = (s - self.last_s[nm] + self.rl.length / 2) % self.rl.length - self.rl.length / 2
            self.prog[nm] += ds
        else:
            self.prog[nm] = s
        self.last_s[nm] = s
        if nm == 'ego_racecar':
            self.compare()
            if self.out_file:
                if not hasattr(self, 'traj'):
                    self.traj = open(self.out_file.replace('.json', '_traj.csv'), 'w')
                    self.traj.write('t,x,y,yaw,v,' + ','.join(f'o{i}x,o{i}y' for i in range(1, len(self.names))) + '\n')
                row = [now, p.position.x, p.position.y, yaw, m.twist.twist.linear.x]
                for n in self.names[1:]:
                    row += list(self.pose.get(n, (0.0, 0.0)))
                self.traj.write(','.join(f'{v:.3f}' for v in row) + '\n')

    def compare(self):
        e = self.prog['ego_racecar']
        ex, ey = self.pose['ego_racecar']
        for nm in self.names[1:]:
            if nm not in self.prog:
                continue
            ox, oy = self.pose[nm]
            self.min_gap = min(self.min_gap, math.hypot(ex - ox, ey - oy))
            diff = self.prog[nm] - e
            # the opponent progress was initialised on its own lap, align it to within half a lap of ego
            if nm not in self.ahead:
                self.prog[nm] -= round(diff / self.rl.length) * self.rl.length
                self.ahead[nm] = self.prog[nm] > e
                continue
            if abs(self.prog[nm] - e) < 0.6:      # side by side: wait until one is clearly ahead
                continue
            now = self.prog[nm] > e
            if self.ahead[nm] and not now:
                self.overtakes += 1
                self.get_logger().info(f'overtook {nm} at ({ex:.1f}, {ey:.1f})')
            elif not self.ahead[nm] and now:
                self.overtaken += 1
                self.get_logger().info(f'overtaken by {nm} at ({ex:.1f}, {ey:.1f})')
            self.ahead[nm] = now

    def circles(self, nm):
        cx, cy = self.pose[nm]                      # body centre
        yaw = self.yaw[nm]
        off = CIRCLE_OFFSETS - BODY_CENTER
        return np.stack((cx + off * math.cos(yaw), cy + off * math.sin(yaw)), -1)

    def collision(self, m):
        if m.data and not self.in_collision and 'ego_racecar' in self.pose:
            ex, ey = self.pose['ego_racecar']
            ce = self.circles('ego_racecar')
            wall_gap = float(self.grid.wall_at(ce[:, 0], ce[:, 1]).min()) - CIRCLE_RADIUS
            car_gap, who = 9.0, ''
            for n in self.names[1:]:
                if n in self.pose:
                    co = self.circles(n)
                    g = float(np.min(np.hypot(ce[:, None, 0] - co[None, :, 0], ce[:, None, 1] - co[None, :, 1]))) - 2 * CIRCLE_RADIUS
                    if g < car_gap:
                        car_gap, who = g, n
            is_car = car_gap < wall_gap
            rec = dict(t=round(self.get_clock().now().nanoseconds * 1e-9 - self.t0, 1), x=round(ex, 2), y=round(ey, 2),
                       wall_gap=round(wall_gap, 3), car_gap=round(car_gap, 3), car=who,
                       v=round(self.speed.get('ego_racecar', 0.0), 2))
            (self.car_hits if is_car else self.wall_hits).append(rec)
            self.get_logger().warning(f"ego collision with {'CAR ' + who if is_car else 'WALL'} at ({ex:.2f}, {ey:.2f}) "
                                      f"wall gap {wall_gap:+.3f} car gap {car_gap:+.3f} v {rec['v']}")
        self.in_collision = bool(m.data)

    def lap_time(self, m):
        self.last_lap_time = float(m.data)

    def lap_count(self, m):
        if m.data > self.lap_n:
            self.lap_n = m.data
            self.laps.append(round(self.last_lap_time, 2))

    def summary(self):
        return dict(elapsed=round(self.get_clock().now().nanoseconds * 1e-9 - self.t0, 1), laps=self.laps, overtakes=self.overtakes,
                    overtaken=self.overtaken, wall_hits=self.wall_hits, car_hits=self.car_hits,
                    min_gap_body_centres=round(self.min_gap, 2))

    def report(self):
        s = self.summary()
        self.get_logger().info(f"SUMMARY t={s['elapsed']}s laps={len(s['laps'])} {s['laps'][-5:]} overtakes={s['overtakes']} "
                               f"overtaken={s['overtaken']} wall_hits={len(s['wall_hits'])} car_hits={len(s['car_hits'])} "
                               f"min_gap={s['min_gap_body_centres']}")
        if 'ego_racecar' in self.pose:
            ex, ey = self.pose['ego_racecar']
            others = ' '.join(f"{n[-1] if n[-1].isdigit() else '1'}:({self.pose[n][0]:.1f},{self.pose[n][1]:.1f})"
                              for n in self.names[1:] if n in self.pose)
            self.get_logger().info(f'  ego ({ex:.1f},{ey:.1f}) v {self.speed.get("ego_racecar", 0):.2f} | opps {others}')
        if self.out_file:
            Path(self.out_file).write_text(json.dumps(s, indent=1))


def main():
    rclpy.init()
    node = Monitor()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.report()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
