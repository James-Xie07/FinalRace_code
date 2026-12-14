#!/usr/bin/env python3
"""Make the gym sim behave like the real car (bodek logs 2026-12-05) so pure pursuit can be tuned in sim.

Measured on the car: steering acts ~0.32 s after the command (servo + localization age); the circle test showed
the steering calibration is fine (steer_scale 1.0), and /pf/pose/odom comes at ~8 Hz.

  controller --drive_topic /car_lag/drive_in-->  [delay act_delay, steer * steer_scale]  --> /drive (gym)
  gym /ego_racecar/odom --> [sample at pose_hz, hold, add pose_delay] --> /car_lag/odom --> controller pose_topic
"""
import collections

import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node


class CarLag(Node):
    def __init__(self):
        super().__init__('car_lag')
        for k, v in dict(act_delay=0.20, pose_delay=0.08, pose_hz=8.0, steer_scale=1.0).items():
            self.declare_parameter(k, v)
        self.g = lambda k: self.get_parameter(k).value
        self.cmds = collections.deque()
        self.poses = collections.deque()
        self.drive_pub = self.create_publisher(AckermannDriveStamped, '/drive', 10)
        self.odom_pub = self.create_publisher(Odometry, '/car_lag/odom', 10)
        self.create_subscription(AckermannDriveStamped, '/car_lag/drive_in', self.cmd_cb, 10)
        self.create_subscription(Odometry, '/ego_racecar/odom', self.odom_cb, 10)
        self.last_sample = -1.0
        self.create_timer(0.005, self.tick)

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def cmd_cb(self, m):
        m.drive.steering_angle *= self.g('steer_scale')
        self.cmds.append((self.now() + self.g('act_delay'), m))

    def odom_cb(self, m):
        t = self.now()
        if t - self.last_sample >= 1.0 / self.g('pose_hz'):
            self.last_sample = t
            self.poses.append((t + self.g('pose_delay'), m))

    def tick(self):
        t = self.now()
        while self.cmds and self.cmds[0][0] <= t:
            self.drive_pub.publish(self.cmds.popleft()[1])
        while self.poses and self.poses[0][0] <= t:
            self.odom_pub.publish(self.poses.popleft()[1])


def main():
    rclpy.init()
    rclpy.spin(CarLag())


if __name__ == '__main__':
    main()
