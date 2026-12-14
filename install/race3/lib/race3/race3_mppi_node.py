#!/usr/bin/env python3
"""race3 ego node: multi-modal MPPI racing among moving opponents.

Inputs : odom (pose + speed), LaserScan, OccupancyGrid map.
         In simulation the opponents' true odometry can be used instead of LiDAR (opponent_source:=gt).
Outputs: AckermannDriveStamped; RViz topics ~/predicted_path, ~/opponents, ~/rollouts, ~/raceline.
"""
import dataclasses
import math
import os
import sys
import time
from collections import Counter, deque
from pathlib import Path
from threading import Lock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# one XLA thread: the solve is ~4 ms and spreading it over busy cores only adds jitter
os.environ.setdefault('XLA_FLAGS', '--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1')

import numpy as np
import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Point, PoseStamped
from nav_msgs.msg import OccupancyGrid, Odometry, Path as PathMsg
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker, MarkerArray

from race3_common import CIRCLE_OFFSETS, CIRCLE_RADIUS, Raceline, TrackGrid
from race3_mppi_core import MPPI, MPPIParams, opponent_circles
from race3_perception import OpponentTracker, detect


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class Race3MPPI(Node):
    def __init__(self):
        super().__init__('race3_mppi')
        share = Path(get_package_share_directory('race3'))
        defaults = dict(
            raceline_file=str(share / 'waypoints' / 'race3_raceline.csv'),
            map_yaml=str(share / 'maps' / 'final_track.yaml'),   # used only if /map does not arrive
            map_wait=3.0,
            odom_topic='/ego_racecar/odom', speed_topic='', scan_topic='/scan', map_topic='/map',
            drive_topic='/drive', global_frame='map',
            opponent_source='lidar',              # 'lidar' | 'gt' (simulation ground truth) | 'none'
            gt_topics=['/ego_racecar/opp_odom', '/ego_racecar/opp_odom2', '/ego_racecar/opp_odom3'],
            a_lat=4.0,                            # raceline speed profile [m/s^2]
            a_acc=4.0, a_brk=4.0,
            speed_cmd_step=2,                     # command the predicted speed this many steps ahead
            lidar_offset_x=0.275,
            stuck_time=1.5, reverse_time=1.2, reverse_speed=-0.8,
            max_raceline_error=3.5,
            scan_period=0.04,                     # process at most one scan per this many s (sim publishes 250 Hz)
            latency=0.03,                         # actuation delay added to the measured compute time [s]
            visualize_rollouts=False,
            log_detection_error=False,            # sim: compare LiDAR tracks with the opponents' true odometry
        )
        for k, v in defaults.items():
            self.declare_parameter(k, v)
        pf = {f.name: f.default for f in dataclasses.fields(MPPIParams)}
        for k, v in pf.items():
            self.declare_parameter('mppi.' + k.lower(), list(v) if isinstance(v, tuple) else v)
        g = lambda k: self.get_parameter(k).value
        kw = {}
        for k, v in pf.items():
            val = g('mppi.' + k.lower())
            kw[k] = tuple(float(x) for x in val) if isinstance(v, tuple) else type(v)(val)
        self.P = MPPIParams(**kw)
        self.cfg = {k: g(k) for k in defaults}
        self.rl = Raceline(self.cfg['raceline_file'], a_lat=self.cfg['a_lat'], v_max=self.P.MAX_SPEED,
                           a_acc=self.cfg['a_acc'], a_brk=self.cfg['a_brk'])
        self.grid = self.mppi = self.tracker = None
        self.map_msg = None
        self.wait_start = None
        self.last_scan = -1.0
        self.compute_ema = 0.02
        self.lock = Lock()
        self.pose = None            # x, y, yaw
        self.speed = 0.0
        self.pose_time = None
        self.scan_pts = None
        self.gt = {}
        self.steer = 0.0
        self.slow_since = None
        self.moved = False
        self.reverse_until = 0.0
        self.reverse_steer = 0.0
        self.stats = deque(maxlen=100)
        self.det_err = deque(maxlen=400)
        self.groups = Counter()
        self.last_log = 0.0

        self.drive_pub = self.create_publisher(AckermannDriveStamped, self.cfg['drive_topic'], 1)
        self.pred_pub = self.create_publisher(PathMsg, '~/predicted_path', 1)
        self.opp_pub = self.create_publisher(MarkerArray, '~/opponents', 1)
        self.roll_pub = self.create_publisher(MarkerArray, '~/rollouts', 1)
        self.rl_pub = self.create_publisher(MarkerArray, '~/raceline', 1)
        sens = MutuallyExclusiveCallbackGroup()
        ctrl = MutuallyExclusiveCallbackGroup()
        best = QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=5, reliability=ReliabilityPolicy.BEST_EFFORT)
        latched = QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=1, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(Odometry, self.cfg['odom_topic'], self.odom_cb, best, callback_group=sens)
        if self.cfg['speed_topic']:
            self.create_subscription(Odometry, self.cfg['speed_topic'], self.speed_cb, best, callback_group=sens)
        self.create_subscription(LaserScan, self.cfg['scan_topic'], self.scan_cb, best, callback_group=sens)
        self.create_subscription(OccupancyGrid, self.cfg['map_topic'], self.map_cb, latched, callback_group=sens)
        if self.cfg['opponent_source'] == 'gt' or self.cfg['log_detection_error']:
            for i, topic in enumerate(self.cfg['gt_topics']):
                self.create_subscription(Odometry, topic, lambda m, i=i: self.gt_cb(m, i), best, callback_group=sens)
        self.create_timer(self.P.DT, self.control, callback_group=ctrl)
        self.create_timer(2.0, self.publish_raceline, callback_group=ctrl)
        self.get_logger().info(f'race3 MPPI: raceline {self.rl.length:.1f} m, {self.mppi_groups()} groups x '
                               f'{self.P.K_GROUP} samples, H {self.P.H} x {self.P.DT} s, opponents from '
                               f"{self.cfg['opponent_source']}; waiting for /map")

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def mppi_groups(self):
        return 2 + len(self.P.GUIDE_OFFSETS) * len(self.P.GUIDE_SPEEDS)

    # ------------------------------------------------------------------ inputs
    def map_cb(self, msg):
        with self.lock:
            self.map_msg = msg        # the (slow) MPPI build happens in the control thread

    def build(self, msg):
        try:
            grid = (TrackGrid.from_occupancy_msg(msg, self.rl) if msg is not None
                    else TrackGrid.from_yaml(self.cfg['map_yaml'], self.rl))
        except ValueError as e:
            self.get_logger().error(str(e))
            return
        t0 = time.monotonic()
        mppi = MPPI(self.P, self.rl, grid)
        z = np.array([*self.rl.xy[0], self.rl.yaw[0], 1.0, 0.0])
        mppi.solve(z, opponent_circles(np.empty((0, self.P.H + 1, 2)), np.empty((0, self.P.H + 1)), 6, self.P.H + 1))
        mppi.reset()
        wall = grid.wall_at(self.rl.xy[:, 0], self.rl.xy[:, 1])
        with self.lock:
            self.grid, self.mppi = grid, mppi
            self.tracker = OpponentTracker(self.rl, grid)
        self.get_logger().info(f'map {grid.W}x{grid.H}: MPPI compiled in {time.monotonic()-t0:.1f} s; '
                               f'raceline wall clearance min {wall.min():.2f} m')

    def odom_cb(self, msg):
        p = msg.pose.pose
        with self.lock:
            self.pose = np.array([p.position.x, p.position.y, yaw_of(p.orientation)])
            if not self.cfg['speed_topic']:
                self.speed = float(msg.twist.twist.linear.x)
            self.pose_time = self.now()

    def speed_cb(self, msg):
        with self.lock:
            self.speed = float(msg.twist.twist.linear.x)

    def gt_cb(self, msg, i):
        p = msg.pose.pose
        self.gt[i] = (p.position.x, p.position.y, yaw_of(p.orientation), float(msg.twist.twist.linear.x),
                      self.now())

    def scan_cb(self, msg):
        with self.lock:
            pose = None if self.pose is None else self.pose.copy()
            tracker, grid = self.tracker, self.grid
        if pose is None or tracker is None or self.cfg['opponent_source'] != 'lidar':
            return
        now = self.now()
        if now - self.last_scan < self.cfg['scan_period']:
            return
        self.last_scan = now
        r = np.asarray(msg.ranges, dtype=float)
        ang = msg.angle_min + np.arange(len(r)) * msg.angle_increment
        ok = np.isfinite(r) & (r > msg.range_min) & (r < msg.range_max - 1e-3)
        lx = self.cfg['lidar_offset_x'] + r[ok] * np.cos(ang[ok])
        ly = r[ok] * np.sin(ang[ok])
        c, s = math.cos(pose[2]), math.sin(pose[2])
        pts = np.column_stack((pose[0] + c * lx - s * ly, pose[1] + s * lx + c * ly))
        dets = detect(pts, pose[:2], grid, raceline=self.rl)
        with self.lock:
            tracker.update(dets, self.now(), ego_pose=pose)

    # ------------------------------------------------------------------ control
    def drive(self, speed, steer):
        m = AckermannDriveStamped()
        m.header.stamp = self.get_clock().now().to_msg()
        m.drive.speed = float(speed)
        m.drive.steering_angle = float(np.clip(steer, -self.P.MAX_STEER, self.P.MAX_STEER))
        self.drive_pub.publish(m)
        self.steer = m.drive.steering_angle

    def control(self):
        t_wall = time.monotonic()
        t0 = self.now()
        with self.lock:
            pose, speed, pose_time = (None if self.pose is None else self.pose.copy()), self.speed, self.pose_time
            mppi, tracker, grid, map_msg = self.mppi, self.tracker, self.grid, self.map_msg
            self.map_msg = None
        if map_msg is not None:
            self.build(map_msg)
            return
        if mppi is None or pose is None:
            if mppi is None:
                self.get_logger().info('waiting for /map', throttle_duration_sec=5.0)
                self.wait_start = self.wait_start or time.monotonic()
                if self.cfg['map_yaml'] and time.monotonic() - self.wait_start > self.cfg['map_wait']:
                    self.get_logger().warning(f"no /map after {self.cfg['map_wait']:.0f} s: loading {self.cfg['map_yaml']}")
                    self.build(None)
            return
        if t0 - pose_time > 0.5:
            self.get_logger().warning('odometry stale; stopping', throttle_duration_sec=2.0)
            self.drive(0.0, self.steer)
            return
        _, d = self.rl.locate(pose[:2])
        if abs(float(d)) > self.cfg['max_raceline_error']:
            self.get_logger().error(f'{float(d):.2f} m off the raceline: check localisation / map origin; stopping',
                                    throttle_duration_sec=2.0)
            self.drive(0.0, self.steer)
            return

        # ---- recovery: reversing out of a jam
        if t0 < self.reverse_until:
            self.drive(self.cfg['reverse_speed'], self.reverse_steer)
            return

        # ---- opponents
        src = self.cfg['opponent_source']
        with self.lock:
            if src == 'gt':
                tracker.set_ground_truth([v[:4] for v in self.gt.values() if t0 - v[4] < 0.5], t0)
            elif src == 'none':
                tracker.tracks = []
            pxy, pyaw = tracker.predict(t0, self.P.H + 1, self.P.DT)
            if src == 'lidar' and self.cfg['log_detection_error'] and len(pxy):
                gts = np.array([(v[0] + 0.165 * math.cos(v[2]), v[1] + 0.165 * math.sin(v[2]))
                                for v in self.gt.values() if t0 - v[4] < 0.2]).reshape(-1, 2)
                if len(gts):
                    est = pxy[:, 0] + 0.165 * np.stack((np.cos(pyaw[:, 0]), np.sin(pyaw[:, 0])), -1)
                    dd = np.hypot(est[:, None, 0] - gts[None, :, 0], est[:, None, 1] - gts[None, :, 1]).min(1)
                    near = np.hypot(est[:, 0] - pose[0], est[:, 1] - pose[1]) < 3.0
                    self.det_err.extend(dd[near & (dd < 1.0)].tolist())
        oc = opponent_circles(pxy, pyaw, mppi.max_opps, self.P.H + 1)

        z0 = np.array([pose[0], pose[1], pose[2], max(speed, 0.0), self.steer])
        tau = float(np.clip(self.compute_ema + self.cfg['latency'], 0.0, 0.15))
        yaw_rate = z0[3] * math.tan(self.steer) / 0.33
        ym = z0[2] + 0.5 * tau * yaw_rate
        z0[0] += tau * z0[3] * math.cos(ym)
        z0[1] += tau * z0[3] * math.sin(ym)
        z0[2] += tau * yaw_rate
        out = mppi.solve(z0, oc)
        Z = out['Z']
        k = min(int(self.cfg['speed_cmd_step']), self.P.H)
        v_cmd, steer_cmd = float(Z[k, 3]), float(Z[1, 4])

        # ---- stuck detection: barely moving although the plan wants to move, or the plan crashes at once
        stuck_now = speed < 0.15 and (self.moved or v_cmd > 0.3 or bool(out['crash'][0]))
        self.moved = self.moved or speed > 0.5
        if stuck_now:
            self.slow_since = self.slow_since or t0
            if t0 - self.slow_since > self.cfg['stuck_time']:
                self.start_reverse(pose, grid, pxy, t0)
                return
        else:
            self.slow_since = None
        if speed < 0.1 and v_cmd < 0.1:
            near = float(np.min(np.hypot(pxy[:, 0, 0] - pose[0], pxy[:, 0, 1] - pose[1]))) if len(pxy) else 9.0
            self.get_logger().warning(
                f'holding still at ({pose[0]:.2f}, {pose[1]:.2f}): plan crash steps {int(out["crash"].sum())}, '
                f'nearest opponent {near:.2f} m, mode {self.group_names()[int(out["group"])]}, '
                f'wall {float(grid.wall_at(pose[:1], pose[1:2])[0]):.2f} m', throttle_duration_sec=2.0)
        self.drive(v_cmd, steer_cmd)

        dt_solve = time.monotonic() - t_wall
        self.compute_ema = 0.8 * self.compute_ema + 0.2 * dt_solve
        self.stats.append(dt_solve)
        self.groups[int(out['group'])] += 1
        self.publish_viz(out, pxy, pyaw)
        if t0 - self.last_log > 5.0:
            self.last_log = t0
            a = np.array(self.stats) * 1e3
            names = self.group_names()
            top = ', '.join(f'{names[g]}:{n}' for g, n in self.groups.most_common(4))
            self.get_logger().info(f'{1/self.P.DT:.1f} Hz loop | solve ms median {np.median(a):.1f} p95 '
                                   f'{np.percentile(a, 95):.1f} | v {speed:.2f} | opponents {len(pxy)} | modes {top}')
            self.groups.clear()
            if len(self.det_err) > 20:
                e = np.array(self.det_err) * 100
                self.get_logger().info(f'LiDAR track error (within 3 m) cm: median {np.median(e):.0f} p90 {np.percentile(e, 90):.0f}')

    def group_names(self):
        names = ['warm']
        for o in self.P.GUIDE_OFFSETS:
            for s in self.P.GUIDE_SPEEDS:
                names.append(f'd{o:+.2f}/v{s:.1f}')
        return names + ['brake']

    def start_reverse(self, pose, grid, pxy, t0):
        """Back out for reverse_time s, swinging the nose away from the nearer obstacle ahead."""
        c, s = math.cos(pose[2]), math.sin(pose[2])
        side = []
        for sgn in (1, -1):        # +1 = front-left probe
            px = pose[0] + 0.6 * c - sgn * 0.25 * s
            py = pose[1] + 0.6 * s + sgn * 0.25 * c
            clear = float(grid.wall_at(np.array([px]), np.array([py]))[0])
            if len(pxy):
                clear = min(clear, float(np.min(np.hypot(pxy[:, 0, 0] - px, pxy[:, 0, 1] - py))) - 0.2)
            side.append(clear)
        # Reversing with the wheels turned left swings the nose right. If the car points away from the
        # raceline direction, swing the nose back toward it (3-point turn); else away from the nearer obstacle.
        s, _ = self.rl.locate(pose[:2])
        err = float(np.arctan2(np.sin(self.rl.yaw[self.rl.index(s)] - pose[2]), np.cos(self.rl.yaw[self.rl.index(s)] - pose[2])))
        if abs(err) > 0.3:
            self.reverse_steer = -0.4 if err > 0 else 0.4
        else:
            self.reverse_steer = 0.35 if side[0] < side[1] else -0.35
        self.reverse_until = t0 + self.cfg['reverse_time']
        self.slow_since = None
        self.mppi.reset()
        self.get_logger().warning(f'stuck: reversing for {self.cfg["reverse_time"]:.1f} s '
                                  f'(clearance left {side[0]:.2f} right {side[1]:.2f}, heading error {err:+.2f} rad, steer {self.reverse_steer:+.2f})')
        self.drive(self.cfg['reverse_speed'], self.reverse_steer)

    # ------------------------------------------------------------------ visualisation
    def publish_raceline(self):
        if self.rl_pub.get_subscription_count() == 0:
            return
        m = Marker()
        m.header.frame_id = self.cfg['global_frame']
        m.ns, m.type = 'raceline', Marker.LINE_STRIP
        m.pose.orientation.w = 1.0
        m.scale.x = 0.03
        m.color.g, m.color.b, m.color.a = 0.8, 1.0, 0.8
        pts = [Point(x=float(x), y=float(y), z=0.02) for x, y in self.rl.xy[::4]]
        m.points = pts + pts[:1]
        self.rl_pub.publish(MarkerArray(markers=[m]))

    def publish_viz(self, out, pxy, pyaw):
        stamp = self.get_clock().now().to_msg()
        frame = self.cfg['global_frame']
        if self.pred_pub.get_subscription_count():
            msg = PathMsg()
            msg.header.stamp, msg.header.frame_id = stamp, frame
            for x, y, yaw, _, _ in out['Z']:
                ps = PoseStamped()
                ps.header = msg.header
                ps.pose.position.x, ps.pose.position.y = float(x), float(y)
                ps.pose.orientation.z, ps.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
                msg.poses.append(ps)
            self.pred_pub.publish(msg)
        if self.opp_pub.get_subscription_count():
            ms = []
            for i in range(6):
                m = Marker()
                m.header.stamp, m.header.frame_id = stamp, frame
                m.ns, m.id = 'opp_pred', i
                if i < len(pxy):
                    m.type, m.action = Marker.LINE_STRIP, Marker.ADD
                    m.pose.orientation.w = 1.0
                    m.scale.x = 2 * CIRCLE_RADIUS
                    m.color.r, m.color.g, m.color.a = 1.0, 0.4, 0.35
                    m.points = [Point(x=float(x + 0.165 * math.cos(w)), y=float(y + 0.165 * math.sin(w)), z=0.01)
                                for (x, y), w in zip(pxy[i], pyaw[i])]
                else:
                    m.action = Marker.DELETE
                ms.append(m)
            self.opp_pub.publish(MarkerArray(markers=ms))
        if self.cfg['visualize_rollouts'] and self.roll_pub.get_subscription_count():
            Zs = out['Zs']
            ms = []
            best = int(out['group'])
            for gi in range(Zs.shape[0]):
                for j in range(Zs.shape[1]):
                    m = Marker()
                    m.header.stamp, m.header.frame_id = stamp, frame
                    m.ns, m.id, m.type = 'rollouts', gi * 100 + j, Marker.LINE_STRIP
                    m.pose.orientation.w = 1.0
                    m.scale.x = 0.01
                    m.color.g = 1.0 if gi == best else 0.3
                    m.color.r = 0.2 if gi == best else 0.6
                    m.color.b, m.color.a = 0.3, 0.6
                    m.lifetime.nanosec = 200_000_000
                    m.points = [Point(x=float(z[0]), y=float(z[1]), z=0.03) for z in Zs[gi, j]]
                    ms.append(m)
            self.roll_pub.publish(MarkerArray(markers=ms))


def main():
    rclpy.init()
    node = Race3MPPI()
    ex = MultiThreadedExecutor(num_threads=2)
    ex.add_node(node)
    try:
        ex.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.drive(0.0, 0.0)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
