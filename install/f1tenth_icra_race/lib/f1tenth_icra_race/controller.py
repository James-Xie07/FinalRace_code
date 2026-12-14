#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, QoSDurabilityPolicy, QoSHistoryPolicy

from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from f1tenth_icra_race_msgs.msg import WpntArray, ObstacleArray
from std_msgs.msg import String
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker, MarkerArray
from ackermann_msgs.msg import AckermannDriveStamped

import math
import numpy as np
from modules.pure_pursuit import PP_Controller
from modules import utils
from modules.frenet_conversion import FrenetConverter
from tf_transformations import euler_from_quaternion


class ControllerNode(Node):
    def __init__(self):
        super().__init__('controller')
        self.declare_parameter("waypoint_file", "/home/vaithak/Downloads/UPenn/F1Tenth/sim_ws/src/f1tenth_icra_race/waypoints/levine-practise-lane-optimal.csv")

        # Load local waypoint CSV file for reference track
        waypoint_file = self.get_parameter("waypoint_file").get_parameter_value().string_value
        waypoints = np.genfromtxt(waypoint_file, delimiter=';', skip_header=1)
        waypoint_cols = utils.column_numbers_for_waypoints()
        self.waypoints_x = waypoints[:, waypoint_cols['x_ref_m']]
        self.waypoints_y = waypoints[:, waypoint_cols['y_ref_m']]
        self.waypoints_psi = waypoints[:, waypoint_cols['psi_racetraj_rad']]
        # self.waypoints_psi = utils.convert_psi(self.waypoints_psi)
        self.track_length = float(waypoints[-1, waypoint_cols['s_racetraj_m']])
        self.converter = FrenetConverter(self.waypoints_x, self.waypoints_y, self.waypoints_psi)

        qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
            history=QoSHistoryPolicy.KEEP_LAST,
        )

        # Subscriptions
        self.declare_parameter("is_sim", True)
        self.is_sim = self.get_parameter("is_sim").get_parameter_value().bool_value
        self.declare_parameter('pose_topic', '')   # override (sim car-lag emulation: /car_lag/odom)
        if self.get_parameter('pose_topic').value:
            self.pose_sub = self.create_subscription(
                Odometry, self.get_parameter('pose_topic').value, self.pose_callback, qos)
        elif self.is_sim:
            self.pose_sub = self.create_subscription(
                Odometry,
                '/ego_racecar/odom',
                self.pose_callback,
                qos)
        else:
            self.pose_sub = self.create_subscription(
                Odometry,
                '/pf/pose/odom',
                self.pose_callback,
                qos)
        self.create_subscription(WpntArray, '/state_machine/local_waypoints', self.wpnts_callback, qos)
        self.create_subscription(String, '/state_machine/state', self.state_callback, qos)
        self.create_subscription(ObstacleArray, '/perception/obstacles', self.obstacles_callback, qos)
        # race3 side yield: the tracker follows only ONE opponent (the one nearest the raceline), so cars beside us
        # are taken from the raw detections (all clusters, Frenet s/d of their centres)
        self.raw_obstacles = []
        self.create_subscription(ObstacleArray, '/perception/detection/raw_obstacles',
                                 lambda m: setattr(self, 'raw_obstacles', list(m.obstacles)), qos)
        # race3 recovery: after a contact the car can be pinned (speed ~0 while we command forward). Back out.
        self.declare_parameter('recover', True)
        self.declare_parameter('stuck_time', 0.8)       # [s] commanded > 0.5 m/s but moving < 0.15 m/s
        self.declare_parameter('reverse_time', 1.0)     # [s]
        self.declare_parameter('reverse_speed', -1.0)   # [m/s]
        self.stuck_since = None
        self.reverse_until = None
        self.reverse_steer = 0.0
        self.declare_parameter('static_trailing_gap', 1.5)
        # follow-the-gap fallback behind a parked obstacle (off by default)
        self.declare_parameter('gap_follow', False)
        self.declare_parameter('gap_wait_s', 2.0)        # [s] stopped this long behind a static obstacle -> engage
        self.declare_parameter('gap_trigger_dist', 2.5)  # [m] static obstacle at most this far ahead (s)
        self.declare_parameter('gap_exit_dist', 2.5)     # [m] progress along the raceline before handing back
        self.declare_parameter('gap_max_time', 6.0)      # [s]
        self.declare_parameter('gap_half_width', 0.22)   # [m] obstacle inflation (our half width + margin)
        self.declare_parameter('gap_free_dist', 0.9)     # [m] a direction is free if nothing within this range
        self.declare_parameter('gap_speed', 0.8)         # [m/s]
        self.scan = None
        self.last_l1_point = None
        self.gap_until = None
        self.gap_slow_since = None
        self.gap_s0 = 0.0
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 5)
        self.declare_parameter('static_l1', 0.45)
        self.declare_parameter('static_brake', False)        # experimental: sqrt(2 a d) braking to a parked obstacle            # [m] lookahead on a spline around a stopped obstacle   # [m] trailing gap behind a stopped obstacle
        self.declare_parameter('max_speed', 99.0)       # [m/s] hard cap on the commanded speed (real-car first runs)
        # 12-06 straight drift: pf yaw reads ~0.05 rad left of the course over ground (strike6 + runq2 logs, all speeds);
        # yaw_bias is subtracted from the pf yaw. lat_ki: integral on the frenet d (raceline only, near-straight) that
        # cancels the car's speed-dependent steering bias (pure pursuit alone settled 0.7 m right at 5 m/s). 0 = off.
        self.declare_parameter('yaw_bias', 0.0)         # [rad]
        self.declare_parameter('lat_ki', 0.0)           # [rad/(m s)]
        self.declare_parameter('lat_i_max', 0.10)       # [rad] cap on the integral steering term
        self.declare_parameter('side_yield', True)
        self.declare_parameter('side_ds_min', -0.2)     # [m] other car centre ahead of ours by more than this ...
        self.declare_parameter('side_ds_max', 1.0)      # ... and less than this (overlapping / just ahead)
        self.declare_parameter('side_lat', 0.65)        # [m] centre-to-centre lateral distance that triggers yielding
        self.declare_parameter('side_scale', 0.6)       # speed multiplier while yielding

        # Publisher for commands
        self.declare_parameter('drive_topic', '/drive')
        drive_topic = self.get_parameter('drive_topic').value
        self.drive_pub = self.create_publisher(AckermannDriveStamped, drive_topic, qos)

        # Create parameters for plot and print debugging
        self.declare_parameter('plot_debug', False)
        self.plot_debug = self.get_parameter('plot_debug').value
        self.declare_parameter('print_debug', False)
        self.print_debug = self.get_parameter('print_debug').value

        # Publisher for visualization
        self.lookahead_pub = self.create_publisher(Marker, '/controller/lookahead_point', qos)
        self.l1_pub = self.create_publisher(Point, 'l1_distance', qos)

        # Internal state
        self.current_pose = None  # [x, y, yaw]
        self.current_pose_frenet = None  # [s, d, vs, vd]
        self.current_speed = 0.0
        self.local_waypoints = []  # List of (x, y, v, s)
        self.opponent = None  # ObstacleMsg
        self.state = None  # StateType

        # Timer loop
        self.declare_parameter('rate_hz', 50.0)
        self.rate_hz = self.get_parameter('rate_hz').value
        self.timer = self.create_timer(1.0 / self.rate_hz, self.control_loop)

        # Pure Pursuit Controller
        self.declare_parameter('t_clip_min', 1.0)
        self.declare_parameter('t_clip_max', 7.0)
        self.declare_parameter('q_l1', -0.65)
        self.declare_parameter('m_l1', 0.65)
        self.declare_parameter('speed_lookahead', 0.1)
        self.declare_parameter('lat_err_coeff', 0.25)
        self.declare_parameter('start_scale_speed', 0.5)
        self.declare_parameter('speed_lookahead_for_steer', 0.1)
        # race3: 'waypoints' = speed from the (local) waypoints, i.e. the raceline speed profile or the evasion
        # spline speed; 'sectors' = original per-sector table. la_gain/la_offset: lookahead = offset + gain * v_ref
        # (0 gain = original per-sector lookahead table).
        self.declare_parameter('speed_source', 'sectors')
        self.declare_parameter('la_gain', 0.0)
        self.declare_parameter('la_offset', 0.6)
        self.declare_parameter('la_use_measured', False)   # lookahead from the measured speed instead of the raceline speed
        self.declare_parameter('speed_scale', 1.0)          # multiplies the raceline speed everywhere (live)
        self.declare_parameter('pp_kd', 0.0)                # PP-D damping gain [s] on the pursuit angle (0 = off)
        self.declare_parameter('pp_kd_max', 0.08)           # largest steering the damping term may add [rad]
        # real car: steering acts ~0.3 s late (servo + localization age) and the car turns less than the geometric
        # 0.33 m wheelbase predicts (bodek logs: effective ~0.48 m). steer_delay > 0 predicts the pose that far ahead
        # (with the last command) before pure pursuit; pp_wheelbase is the wheelbase pure pursuit uses for steering.
        self.declare_parameter('steer_delay', 0.0)
        self.declare_parameter('pp_wheelbase', 0.33)
        # split lookahead (off when la_corner_offset < 0): lookahead offset la_offset on straights, la_corner_offset
        # in corners, blended by the max |curvature| [1/m] in the next la_kappa_window m between the two thresholds
        self.declare_parameter('la_corner_offset', -1.0)
        self.declare_parameter('la_kappa_straight', 0.2)
        self.declare_parameter('la_kappa_corner', 1.0)
        self.declare_parameter('la_kappa_window', 1.5)
        self.declare_parameter('trailing_gap', 1.0)
        self.declare_parameter('trailing_p_gain', 0.5)
        self.declare_parameter('trailing_d_gain', 0.5)
        self.pure_pursuit_control = PP_Controller(
            self.get_parameter('t_clip_min').value,
            self.get_parameter('t_clip_max').value,
            self.get_parameter('m_l1').value,
            self.get_parameter('q_l1').value,
            self.get_parameter('speed_lookahead').value,
            self.get_parameter('lat_err_coeff').value,
            # BUG FIX: start_scale_speed used to be passed here although PP_Controller has no such argument, which
            # shifted every later argument by one (trailing gap = 0.1 m, wheelbase = trailing_d_gain = 0.5 m).
            self.get_parameter('speed_lookahead_for_steer').value,
            self.get_parameter('trailing_gap').value,
            self.get_parameter('trailing_p_gain').value,
            self.get_parameter('trailing_d_gain').value
        )
        self.pure_pursuit_control.speed_source = self.get_parameter('speed_source').value
        self.pure_pursuit_control.la_gain = self.get_parameter('la_gain').value
        self.pure_pursuit_control.la_offset = self.get_parameter('la_offset').value
        self.pure_pursuit_control.la_use_measured = self.get_parameter('la_use_measured').value
        self.pure_pursuit_control.pp_kd = self.get_parameter('pp_kd').value
        self.pure_pursuit_control.wheelbase = self.get_parameter('pp_wheelbase').value
        for k in ('la_corner_offset', 'la_kappa_straight', 'la_kappa_corner', 'la_kappa_window'):
            setattr(self.pure_pursuit_control, k, self.get_parameter(k).value)
        self.last_cmd = (0.0, 0.0)
        self.pure_pursuit_control.static_trailing_gap = self.get_parameter('static_trailing_gap').value
        self.pure_pursuit_control.static_l1 = self.get_parameter('static_l1').value
        self.pure_pursuit_control.static_brake = self.get_parameter('static_brake').value


    def pose_callback(self, pose_msg):
        # pp_kd / pp_kd_max can be changed live with ros2 param set
        self.pure_pursuit_control.pp_kd = self.get_parameter('pp_kd').value
        self.pure_pursuit_control.pp_kd_max = self.get_parameter('pp_kd_max').value
        # Get the current x, y position of the vehicle
        pose = pose_msg.pose.pose
        yaw = euler_from_quaternion([
            pose.orientation.x,
            pose.orientation.y,
            pose.orientation.z,
            pose.orientation.w
        ])[2] - self.get_parameter('yaw_bias').value
        if self.print_debug:
            self.get_logger().info(f'Pose: {self.car_global_x}, {self.car_global_y}, {self.car_global_yaw}')

        # Set the current speed
        self.current_speed = pose_msg.twist.twist.linear.x

        # Set the current pose
        self.current_pose = [pose.position.x, pose.position.y, yaw]

        # Convert the global coordinates to Frenet coordinates
        s, d = self.converter.get_frenet(np.array([pose.position.x]), np.array([pose.position.y]))
        vs, vd = self.converter.get_frenet_velocities(np.array([pose_msg.twist.twist.linear.x]), np.array([pose_msg.twist.twist.linear.y]), yaw)
        self.current_pose_frenet = [s[0], d[0], vs[0], vd[0]]

    def wpnts_callback(self, msg: WpntArray):
        if self.local_waypoints is None or len(msg.wpnts) > 0:
            self.local_waypoints = []
        for waypoint in msg.wpnts:
            self.local_waypoints.append([
                waypoint.x_m,
                waypoint.y_m,
                waypoint.vx_mps,
                waypoint.s_m, waypoint.psi_rad, waypoint.ax_mps2])
        self.local_waypoints = np.array(self.local_waypoints)

    def state_callback(self, msg: String):
        self.state = msg.data
        if self.print_debug:
            self.get_logger().info(f'State: {self.state}')

    def obstacles_callback(self, msg: ObstacleArray):
        if msg.obstacles and len(msg.obstacles) > 0:
            obstacle = msg.obstacles[0]
            self.opponent = [obstacle.s_center, obstacle.d_center, obstacle.vs, obstacle.is_visible]
        else:
            self.opponent = None

    def scan_callback(self, msg):
        self.scan = msg

    def gap_follow(self, speed, steer):
        """Fallback for a parked obstacle in a tight spot: when we have been stopped behind a static obstacle for
        gap_wait_s, drive by the LiDAR for a few metres. Among the directions with free space (obstacles inflated by
        our half width), steer toward the one closest to where pure pursuit wants to go; slow."""
        P = lambda k: self.get_parameter(k).value
        if not P('gap_follow') or self.scan is None or self.current_pose_frenet is None:
            return speed, steer
        t = self.now_s()
        L = self.track_length
        s_ego = self.current_pose_frenet[0]
        opp = self.opponent
        static_ahead = (opp is not None and abs(opp[2]) < 0.3 and 0.0 < (opp[0] - s_ego) % L < P('gap_trigger_dist'))
        if self.gap_until is None:
            if static_ahead and abs(self.current_speed) < 0.3:
                self.gap_slow_since = t if self.gap_slow_since is None else self.gap_slow_since
                if t - self.gap_slow_since > P('gap_wait_s'):
                    self.gap_until, self.gap_s0 = t + P('gap_max_time'), s_ego
                    self.get_logger().warn(f'stuck behind a static obstacle at s {s_ego:.1f}: follow-the-gap')
            else:
                self.gap_slow_since = None
            if self.gap_until is None:
                return speed, steer
        # exit: far enough past where we started, or time out
        if (s_ego - self.gap_s0) % L > P('gap_exit_dist') and (s_ego - self.gap_s0) % L < L / 2 or t > self.gap_until:
            self.gap_until, self.gap_slow_since = None, None
            return speed, steer
        sc = self.scan
        r = np.nan_to_num(np.asarray(sc.ranges, float), nan=0.0, posinf=sc.range_max)
        ang = sc.angle_min + np.arange(len(r)) * sc.angle_increment
        keep = np.abs(ang) < math.radians(100)
        r, ang = np.clip(r[keep], 0.0, 3.0), ang[keep]
        r[r < sc.range_min] = 3.0
        infl = r.copy()
        hw = P('gap_half_width')
        for i in np.where(r < 2.5)[0]:                     # inflate every close return by our half width
            w = math.atan2(hw, max(r[i], 0.05))
            sel = np.abs(ang - ang[i]) < w
            infl[sel] = np.minimum(infl[sel], r[i])
        ok = infl > P('gap_free_dist')
        if not np.any(ok):
            return 0.0, steer
        # where pure pursuit wants to go, in the LiDAR frame
        x, y, yaw = self.current_pose
        lp = self.last_l1_point
        tgt = math.atan2(lp[1] - y, lp[0] - x) - yaw if lp is not None else 0.0
        tgt = math.atan2(math.sin(tgt), math.cos(tgt))
        a = float(ang[ok][np.argmin(np.abs(ang[ok] - tgt))])
        steer = float(np.clip(math.atan2(2 * 0.33 * math.sin(a), 1.0), -0.4189, 0.4189))
        return P('gap_speed'), steer

    def now_s(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def recover(self, speed, steer):
        """Reverse out when pinned against a wall or another car. Steering while reversing turns the nose back
        toward the raceline direction (reversing with steer -sign(heading error) rotates the car toward it)."""
        if not self.get_parameter('recover').value:
            return speed, steer
        t = self.now_s()
        if self.reverse_until is not None:
            if t < self.reverse_until:
                return self.get_parameter('reverse_speed').value, self.reverse_steer
            self.reverse_until = None
            self.stuck_since = t + 0.5                  # grace period to get going again
            return speed, steer
        if speed > 0.5 and abs(self.current_speed) < 0.15:
            if self.stuck_since is None:
                self.stuck_since = t
            elif t - self.stuck_since > self.get_parameter('stuck_time').value:
                x, y, yaw = self.current_pose[0], self.current_pose[1], self.current_pose[2]
                i = int(np.argmin(np.hypot(self.waypoints_x - x, self.waypoints_y - y)))
                err = math.atan2(math.sin(yaw - self.waypoints_psi[i]), math.cos(yaw - self.waypoints_psi[i]))
                self.reverse_steer = -math.copysign(0.4, err) if abs(err) > 0.2 else 0.0
                self.reverse_until = t + self.get_parameter('reverse_time').value
                self.get_logger().warn(f'stuck at ({x:.2f}, {y:.2f}), heading error {err:+.2f}: reversing')
                return self.get_parameter('reverse_speed').value, self.reverse_steer
        elif self.stuck_since is not None and t > self.stuck_since:
            self.stuck_since = None
        return speed, steer

    def side_yield(self, speed):
        """Let a car that is alongside and slightly ahead merge: if its centre is within side_lat laterally,
        slow down (not while we are overtaking it on an evasion spline)."""
        if not self.get_parameter('side_yield').value or self.current_pose_frenet is None:
            return speed
        if self.state is not None and 'OVERTAKE' in str(self.state):
            return speed
        s_ego = self.current_pose_frenet[0] + 0.165          # body centre
        d_ego = self.current_pose_frenet[1]
        lo, hi = self.get_parameter('side_ds_min').value, self.get_parameter('side_ds_max').value
        lat = self.get_parameter('side_lat').value
        for o in self.raw_obstacles:
            ds = (o.s_center - s_ego + self.track_length / 2) % self.track_length - self.track_length / 2
            if lo < ds < hi and abs(o.d_center - d_ego) < lat:
                # scale the planned speed (not the measured one, which is 0 at the start), never below 1 m/s
                return min(speed, max(1.0, self.get_parameter('side_scale').value * speed))
        return speed

    def predicted_pose(self):
        dt = self.get_parameter('steer_delay').value
        if dt <= 0 or self.current_pose is None:
            return self.current_pose
        x, y, yaw = self.current_pose
        v = self.current_speed if abs(self.current_speed) > 0.1 else self.last_cmd[0]   # pf twist can be empty
        L = self.get_parameter('pp_wheelbase').value
        n = 5
        for _ in range(n):                                   # kinematic bicycle with the last steering command
            x += v * math.cos(yaw) * dt / n
            y += v * math.sin(yaw) * dt / n
            yaw += v * math.tan(self.last_cmd[1]) / L * dt / n
        return [x, y, yaw]

    def pure_pursuit_control_and_visualize(self):
        speed, steering_angle, L1_point, _, _ = self.pure_pursuit_control.main_loop(
            self.state,
            self.predicted_pose(),
            self.local_waypoints,
            self.current_speed,
            self.opponent,
            self.current_pose_frenet,
            self.track_length
        )

        self.last_l1_point = L1_point
        if self.plot_debug:
            self.set_lookahead_marker(L1_point, 100)
        return speed, steering_angle


    def control_loop(self):
        if self.current_pose is None or self.local_waypoints is None:
            return
        if len(self.local_waypoints) == 0:
            return

        speed, steering_angle = self.pure_pursuit_control_and_visualize()
        ki = self.get_parameter('lat_ki').value
        if ki > 0 and self.current_pose_frenet is not None:
            now = self.get_clock().now().nanoseconds * 1e-9
            dt = min(max(now - getattr(self, '_li_t', now), 0.0), 0.05)
            self._li_t = now
            d = self.current_pose_frenet[1]   # + = left of the raceline
            # learn only on the raceline, near-straight and near the line: corner cutting and avoid splines are not bias;
            # the term is kept (not reset) elsewhere because the bias is the car's own
            if 'GB_TRACK' in str(self.state) and abs(steering_angle) < 0.1 and abs(d) < 1.0 and max(self.current_speed, self.last_cmd[0]) > 2.0:   # pf twist can be empty
                cap = self.get_parameter('lat_i_max').value
                self._li = float(np.clip(getattr(self, '_li', 0.0) - ki * d * dt, -cap, cap))
            steering_angle += getattr(self, '_li', 0.0)
        speed = self.side_yield(speed)
        speed, steering_angle = self.gap_follow(speed, steering_angle)
        speed, steering_angle = self.recover(speed, steering_angle)
        speed *= self.get_parameter('speed_scale').value   # live: scales the whole profile, corners included
        speed = min(speed, self.get_parameter('max_speed').value)

        # Publish the drive command
        drive_msg = AckermannDriveStamped()
        drive_msg.header.stamp = self.get_clock().now().to_msg()
        drive_msg.header.frame_id = 'base_link'
        drive_msg.drive.speed = speed
        drive_msg.drive.steering_angle = steering_angle
        self.drive_pub.publish(drive_msg)
        self.last_cmd = (float(speed), float(steering_angle))

    ### Visualization methods
    def set_lookahead_marker(self, lookahead_point, id):
        lookahead_marker = Marker()
        lookahead_marker.header.frame_id = "map"
        lookahead_marker.header.stamp = self.get_clock().now().to_msg()
        lookahead_marker.type = 2
        lookahead_marker.id = id
        lookahead_marker.scale.x = 0.15
        lookahead_marker.scale.y = 0.15
        lookahead_marker.scale.z = 0.15
        lookahead_marker.color.r = 1.0
        lookahead_marker.color.g = 0.0
        lookahead_marker.color.b = 0.0
        lookahead_marker.color.a = 1.0
        lookahead_marker.pose.position.x = lookahead_point[0]
        lookahead_marker.pose.position.y = lookahead_point[1]
        lookahead_marker.pose.position.z = 0.0
        lookahead_marker.pose.orientation.x = 0.0
        lookahead_marker.pose.orientation.y = 0.0
        lookahead_marker.pose.orientation.z = 0.0
        lookahead_marker.pose.orientation.w = 1.0
        self.lookahead_pub.publish(lookahead_marker)


def main(args=None):
    rclpy.init(args=args)
    print("Controller Node Initialized")
    node = ControllerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
