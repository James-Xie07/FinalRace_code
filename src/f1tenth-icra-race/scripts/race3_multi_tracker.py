#!/usr/bin/env python3
"""race3 drop-in replacement for opponent_detection_node_cpp + opponent_tracking.py.

The original tracker follows a single opponent (the detection closest to the raceline), which jumps between
cars when there are three. This node uses race3's LiDAR detector and multi-target constant-velocity Kalman
tracker (race3_perception.py) and publishes every confirmed car as an ObstacleArray in this package's Frenet
frame (the waypoint file), on both /perception/obstacles and /perception/detection/raw_obstacles.

Order of the array: cars ahead in our lane first (nearest first), then the others by forward gap; the
controller's trailing logic uses obstacles[0].
"""
import math
import os
import sys

import numpy as np
import rclpy
from ament_index_python.packages import get_package_prefix
from f1tenth_icra_race_msgs.msg import ObstacleArray, ObstacleMsg
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker, MarkerArray

sys.path.insert(0, os.path.join(get_package_prefix('race3'), 'lib', 'race3'))
from race3_common import Raceline, TrackGrid  # noqa: E402
from race3_perception import OpponentTracker, detect  # noqa: E402

from modules import utils  # noqa: E402
from modules.frenet_conversion import FrenetConverter  # noqa: E402
from modules.scan_align import align_pose  # noqa: E402

HALF_LEN, HALF_WID, BODY_CENTER = 0.29, 0.155, 0.165


class MultiTracker(Node):
    def __init__(self):
        super().__init__('race3_multi_tracker')
        from ament_index_python.packages import get_package_share_directory
        share = get_package_share_directory('race3')
        P = dict(waypoint_file='', is_sim=True,
                 race3_raceline=os.path.join(share, 'waypoints', 'race3_raceline.csv'),
                 map_yaml=os.path.join(share, 'maps', 'final_track.yaml'),
                 lidar_offset_x=0.275, scan_period=0.04, rate=40.0, lane_width=0.45, plot_debug=True,
                 # phantom filter (real car 12-05: people beside the track and wall points behind a slightly off
                 # localization were reported as cars and stopped us in the corners). <=0 disables each test.
                 max_track_d=-1.0,      # ignore tracks farther than this from the raceline [m]
                 min_track_wall=-1.0,   # ignore tracks whose body centre is closer than this to a map wall [m]
                 min_track_hits=0,      # ignore tracks with fewer LiDAR hits than this
                 det_wall_gap=0.20,     # LiDAR points closer than this to a map wall are wall, not car [m]
                 scan_align=True,       # fit each scan to the map before the wall test (modules/scan_align.py)
                 # a track not seen in the last coast_visible_age s is only published if it was seen in at least
                 # coast_min_hits scans: a real car hidden for a moment keeps its prediction, a phantom seen 3-7 times
                 # does not glide on along its made-up velocity (12-05 car run: 34% of in-lane obstacles ahead were such
                 # predictions with no LiDAR return there, and they triggered TRAILING / STATIC_AVOID)
                 coast_visible_age=0.15, coast_min_hits=8)
        for k, v in P.items():
            self.declare_parameter(k, v)
        g = lambda k: self.get_parameter(k).value
        wp = np.genfromtxt(g('waypoint_file'), delimiter=';', skip_header=1)
        col = utils.column_numbers_for_waypoints()
        self.wp_s = wp[:, col['s_racetraj_m']]
        self.track_length = float(self.wp_s[-1])
        self.conv = FrenetConverter(wp[:, col['x_ref_m']], wp[:, col['y_ref_m']], wp[:, col['psi_racetraj_rad']])
        self.rl = Raceline(g('race3_raceline'))
        self.grid = TrackGrid.from_yaml(g('map_yaml'), self.rl)
        self.tracker = OpponentTracker(self.rl, self.grid)
        self.pose = None
        self.last_scan = -1.0
        odom = '/ego_racecar/odom' if g('is_sim') else '/pf/pose/odom'
        self.create_subscription(Odometry, odom, self.odom_cb, 5)
        self.create_subscription(LaserScan, '/scan', self.scan_cb, 5)
        self.pubs = [self.create_publisher(ObstacleArray, '/perception/obstacles', 5),
                     self.create_publisher(ObstacleArray, '/perception/detection/raw_obstacles', 5)]
        self.mrk_pub = self.create_publisher(MarkerArray, '/perception/obstacles_markers_new', 5)
        self.create_timer(1.0 / g('rate'), self.publish)
        self.get_logger().info(f'race3 multi-target tracker on {odom} + /scan, map {g("map_yaml")}')

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def odom_cb(self, m):
        q = m.pose.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        self.pose = np.array([m.pose.pose.position.x, m.pose.pose.position.y, yaw])

    def scan_cb(self, msg):
        if self.pose is None:
            return
        t = self.now()
        if t - self.last_scan < self.get_parameter('scan_period').value:
            return
        self.last_scan = t
        pose = self.pose.copy()
        r = np.asarray(msg.ranges, dtype=float)
        ang = msg.angle_min + np.arange(len(r)) * msg.angle_increment
        ok = np.isfinite(r) & (r > msg.range_min) & (r < msg.range_max - 1e-3)
        lx = self.get_parameter('lidar_offset_x').value + r[ok] * np.cos(ang[ok])
        ly = r[ok] * np.sin(ang[ok])
        if self.get_parameter('scan_align').value:
            pose = align_pose(np.column_stack((lx, ly)), pose, self.grid.wall_at, self.grid.res)
        c, s = math.cos(pose[2]), math.sin(pose[2])
        pts = np.column_stack((pose[0] + c * lx - s * ly, pose[1] + s * lx + c * ly))
        self.tracker.update(detect(pts, pose[:2], self.grid, wall_gap=self.get_parameter('det_wall_gap').value, raceline=self.rl), t, ego_pose=pose)

    def publish(self):
        if self.pose is None:
            return
        t = self.now()
        ego_s, _ = self.conv.get_frenet(np.array([self.pose[0]]), np.array([self.pose[1]]))
        ego_s = float(np.ravel(ego_s)[0])
        rows = []
        max_d, min_wall, min_hits = (self.get_parameter(k).value for k in ('max_track_d', 'min_track_wall', 'min_track_hits'))
        coast_age, coast_hits = self.get_parameter('coast_visible_age').value, self.get_parameter('coast_min_hits').value
        for tr in self.tracker.confirmed():
            xy = tr.x[:2] + tr.x[2:] * (t - tr.t)                     # body centre now
            if min_hits > 0 and tr.hits < min_hits:
                continue
            if t - tr.last_seen > coast_age and tr.hits < coast_hits:
                continue
            if min_wall > 0 and float(np.ravel(self.grid.wall_at(np.array([xy[0]]), np.array([xy[1]])))[0]) < min_wall:
                continue
            s, d = self.conv.get_frenet(np.array([xy[0]]), np.array([xy[1]]))
            s, d = float(np.ravel(s)[0]), float(np.ravel(d)[0])
            if max_d > 0 and abs(d) > max_d:
                continue
            s2, d2 = self.conv.get_frenet(np.array([xy[0] + 0.1 * tr.x[2]]), np.array([xy[1] + 0.1 * tr.x[3]]))
            vs = ((float(np.ravel(s2)[0]) - s + self.track_length / 2) % self.track_length - self.track_length / 2) / 0.1
            vd = (float(np.ravel(d2)[0]) - d) / 0.1
            gap = (s - ego_s) % self.track_length
            in_lane = abs(d) < self.get_parameter('lane_width').value
            rows.append(((0 if in_lane else 1, gap), tr, xy, s, d, vs, vd))
        rows.sort(key=lambda r: r[0])
        arr = ObstacleArray()
        arr.header.stamp = self.get_clock().now().to_msg()
        arr.header.frame_id = 'map'
        mk = MarkerArray()
        for _, tr, xy, s, d, vs, vd in rows:
            o = ObstacleMsg()
            o.id = int(tr.id)
            o.s_center, o.d_center = s, d
            o.s_start, o.s_end = (s - HALF_LEN) % self.track_length, (s + HALF_LEN) % self.track_length
            o.d_left, o.d_right = d + HALF_WID, d - HALF_WID
            o.size = 2 * HALF_WID
            o.vs, o.vd = float(vs), float(vd)
            o.is_static = bool(math.hypot(tr.x[2], tr.x[3]) < 0.3)
            o.is_visible = bool(t - tr.last_seen < 0.25)
            o.is_actually_a_gap = False
            arr.obstacles.append(o)
            m = Marker()
            m.header = arr.header
            m.ns, m.id, m.type, m.action = 'race3_tracks', int(tr.id) % 1000, Marker.CYLINDER, Marker.ADD
            m.pose.position.x, m.pose.position.y = float(xy[0]), float(xy[1])
            m.pose.orientation.w = 1.0
            m.scale.x = m.scale.y = 0.45
            m.scale.z = 0.2
            m.color.r, m.color.g, m.color.b, m.color.a = 1.0, 0.3, 0.0, 0.8
            m.lifetime.nanosec = 200_000_000
            mk.markers.append(m)
        for p in self.pubs:
            p.publish(arr)
        if self.get_parameter('plot_debug').value:
            self.mrk_pub.publish(mk)


def main():
    rclpy.init()
    node = MultiTracker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
