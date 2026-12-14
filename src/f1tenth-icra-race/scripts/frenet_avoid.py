#!/usr/bin/env python3
"""STATIC_AVOID planner: the team's Frenet sampling planner (modules/frenet_avoid_core.py, from the car's
mpc_node_v3_frenet.py) running on the ICRA stack's raceline.

Every cycle: LiDAR returns that are not on a map wall are obstacles; 25 quintic candidates d(s) around the
raceline are checked with a 5-disc car body against the wall distance field and the obstacle points; the
cheapest free one (or, if all are blocked, the one that stays free longest, with a stop / creep speed) is
published as local waypoints on /planner/static_avoid/wpnts. The state machine uses them in STATIC_AVOID and
the controller's pure pursuit follows them (no MPC here).
"""
import math
import os
import sys

import numpy as np
import rclpy
import yaml
from f1tenth_icra_race_msgs.msg import Wpnt, WpntArray
from nav_msgs.msg import Odometry
from PIL import Image
from rclpy.node import Node
from scipy.spatial import cKDTree
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker

from modules import frenet_avoid_core as fac
from modules import utils
from modules.frenet_conversion import FrenetConverter
from f1tenth_icra_race_msgs.msg import ObstacleArray
from modules.scan_align import align_pose


class FrenetAvoid(Node):
    def __init__(self):
        super().__init__('frenet_avoid')
        P = dict(is_sim=True, frenet_raceline='', frenet_speed_column=3, map_yaml='', rate=20.0,
                 fa_max_speed=8.0, fa_lat_accel=4.5, fa_max_brake=4.0, fa_max_accel=4.0, fa_wheelbase=0.33,
                 fa_lidar_x=0.275, fa_avoid_speed=2.5, fa_max_offset=1.0, fa_obstacle_margin=0.12,
                 fa_wall_margin=0.03, plot_debug=True,
                 fa_max_obs_d=-1.0,  # ignore LiDAR obstacle points farther than this from the raceline [m]; <=0 off
                 scan_align=True,    # fit each scan to the map before the wall test (modules/scan_align.py)
                 # 12-05 'tier 3' (pass everything with this planner): a moving car also blocks where it will be.
                 # Its tracked position is swept fa_pred_time s ahead with its own speed and added as obstacle points,
                 # so the planner picks a side instead of driving into the space the car is about to occupy.
                 fa_pred_time=0.0, fa_pred_min_speed=0.3, fa_escape_tol=0.0, waypoint_file='')
        for k, v in P.items():
            self.declare_parameter(k, v)
        g = lambda k: self.get_parameter(k).value
        c = fac.Config()
        c.max_speed, c.max_lateral_accel = g('fa_max_speed'), g('fa_lat_accel')
        c.max_brake, c.max_accel, c.wheelbase = g('fa_max_brake'), g('fa_max_accel'), g('fa_wheelbase')
        c.lidar_offset_x, c.avoid_speed, c.max_offset = g('fa_lidar_x'), g('fa_avoid_speed'), g('fa_max_offset')
        c.obstacle_margin, c.wall_margin = g('fa_obstacle_margin'), g('fa_wall_margin')
        c.escape_tol = g('fa_escape_tol')
        self.cfg = c
        self.path = fac.RacePath(g('frenet_raceline'), c, int(g('frenet_speed_column')))
        m = yaml.safe_load(open(g('map_yaml')))
        img = np.array(Image.open(os.path.join(os.path.dirname(g('map_yaml')), m['image'])).convert('L'))[::-1]
        self.walls = fac.WallField(img < 50, m['resolution'], *m['origin'][:2])
        self.planner = fac.FrenetPlanner(self.path, c)
        self.state = None          # x, y, v, yaw (rear axle)
        self.points = None
        self.prev_target = 0.0
        odom = '/ego_racecar/odom' if g('is_sim') else '/pf/pose/odom'
        self.create_subscription(Odometry, odom, self.odom_cb, 5)
        self.create_subscription(LaserScan, '/scan', self.scan_cb, 5)
        self.tracks = []
        self.conv = None
        if g('fa_pred_time') > 0 and g('waypoint_file'):
            wp = np.genfromtxt(g('waypoint_file'), delimiter=';', skip_header=1); col = utils.column_numbers_for_waypoints()
            self.conv = FrenetConverter(wp[:, col['x_ref_m']], wp[:, col['y_ref_m']], wp[:, col['psi_racetraj_rad']])
            self.track_len = float(wp[-1, col['s_racetraj_m']])
            self.create_subscription(ObstacleArray, '/perception/obstacles', lambda m: setattr(self, 'tracks', list(m.obstacles)), 5)
        self.pub = self.create_publisher(WpntArray, '/planner/static_avoid/wpnts', 5)
        self.mrk_pub = self.create_publisher(Marker, '/planner/static_avoid/marker', 5)
        self.create_timer(1.0 / g('rate'), self.step)
        self.get_logger().info(f'Frenet static-avoid planner on {g("frenet_raceline")} ({self.path.length:.1f} m)')

    def odom_cb(self, m):
        q = m.pose.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        self.state = np.array([m.pose.pose.position.x, m.pose.pose.position.y, m.twist.twist.linear.x, yaw])

    def scan_cb(self, msg):
        if self.state is None:
            return
        x, y, _, yaw = self.state
        r = np.asarray(msg.ranges, float)
        a = msg.angle_min + np.arange(len(r)) * msg.angle_increment
        ok = np.isfinite(r) & (r > max(0.05, msg.range_min)) & (r < min(msg.range_max - 1e-3, 12.0))
        lx = self.cfg.lidar_offset_x + r[ok] * np.cos(a[ok])
        ly = r[ok] * np.sin(a[ok])
        if self.get_parameter('scan_align').value:
            x, y, yaw = align_pose(np.column_stack((lx, ly)), (x, y, yaw), self.walls.distance, self.walls.resolution)
        c, s = math.cos(yaw), math.sin(yaw)
        self.points = np.column_stack((x + c * lx - s * ly, y + s * lx + c * ly))

    def predicted_points(self):
        """Points covering where each moving tracked car will be over the next fa_pred_time s (its own speed)."""
        T = self.get_parameter('fa_pred_time').value
        if T <= 0 or self.conv is None or not self.tracks:
            return np.empty((0, 2))
        vmin = self.get_parameter('fa_pred_min_speed').value
        ring = np.array([(0.0, 0.0), (0.29, 0.0), (-0.29, 0.0), (0.0, 0.155), (0.0, -0.155), (0.15, 0.155), (0.15, -0.155), (-0.15, 0.155), (-0.15, -0.155)])
        out = []
        for o in self.tracks:
            if o.is_static or abs(o.vs) < vmin or not o.is_visible:
                continue
            for t in np.arange(0.1, T + 1e-6, 0.1):
                s = (o.s_center + o.vs * t) % self.track_len
                d = o.d_center + float(np.clip(o.vd * min(t, 0.3), -0.3, 0.3))
                xy = np.ravel(np.array(self.conv.get_cartesian(np.array([s]), np.array([d]))))
                s2 = (s + 0.05) % self.track_len
                xy2 = np.ravel(np.array(self.conv.get_cartesian(np.array([s2]), np.array([d]))))
                tg = (xy2 - xy) / max(np.linalg.norm(xy2 - xy), 1e-6); nm = np.array([-tg[1], tg[0]])
                out.append(xy + ring[:, :1] * tg + ring[:, 1:] * nm)
        return np.vstack(out) if out else np.empty((0, 2))

    def step(self):
        if self.state is None or self.points is None:
            return
        c = self.cfg
        pts = self.points
        pts = pts[np.linalg.norm(pts - self.state[:2], axis=1) < c.plan_max + 3.0]
        obs = pts[self.walls.distance(pts[:, 0], pts[:, 1]) > c.obstacle_map_distance] if len(pts) else pts
        max_d = self.get_parameter('fa_max_obs_d').value
        if max_d > 0 and len(obs):    # people / clutter beside the track must not make us swerve (real car 12-05)
            obs = obs[self.path.tree.query(obs)[0] <= max_d]
        pred = self.predicted_points()
        if len(pred):
            obs = np.vstack((obs, pred)) if len(obs) else pred
        if len(obs) > 600:
            obs = obs[:: int(math.ceil(len(obs) / 600))]
        tree = cKDTree(obs) if len(obs) else None
        st = self.state.copy()
        st[2] = max(st[2], 0.0)
        plan = self.planner.plan(st, self.walls, tree, self.prev_target)
        self.prev_target = plan['target']
        arr = WpntArray()
        arr.header.stamp = self.get_clock().now().to_msg()
        arr.header.frame_id = 'map'
        xy, yaw, v, arc = plan['path_xy'], plan['path_yaw'], plan['path_speed'], plan['path_arc']
        for i in range(len(xy)):
            w = Wpnt()
            w.id = i
            w.s_m, w.d_m = float(arc[i]), 0.0
            w.x_m, w.y_m = float(xy[i, 0]), float(xy[i, 1])
            w.psi_rad, w.vx_mps = float(yaw[i]), float(v[i])
            arr.wpnts.append(w)
        self.pub.publish(arr)
        if self.get_parameter('plot_debug').value:
            mk = Marker()
            mk.header = arr.header
            mk.ns, mk.id, mk.type, mk.action = 'static_avoid', 0, Marker.LINE_STRIP, Marker.ADD
            mk.scale.x = 0.06
            mk.color.r, mk.color.g, mk.color.b, mk.color.a = (1.0, 0.2, 0.2, 0.9) if plan['blocked'] else (0.2, 0.6, 1.0, 0.9)
            from geometry_msgs.msg import Point
            mk.points = [Point(x=float(p[0]), y=float(p[1])) for p in xy]
            mk.lifetime.nanosec = 300_000_000
            self.mrk_pub.publish(mk)


def main():
    rclpy.init()
    node = FrenetAvoid()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
