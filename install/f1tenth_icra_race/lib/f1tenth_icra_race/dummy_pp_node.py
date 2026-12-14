#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

import os
import numpy as np
from sensor_msgs.msg import LaserScan
from ackermann_msgs.msg import AckermannDriveStamped, AckermannDrive
from geometry_msgs.msg import PoseStamped, PointStamped
from nav_msgs.msg import Odometry
from visualization_msgs.msg import MarkerArray
from visualization_msgs.msg import Marker
from tf_transformations import euler_from_quaternion
# TODO CHECK: include needed ROS msg type headers and libraries

SIMULATION = True
DEBUG = False

class PurePursuit(Node):
    """ 
    Implement Pure Pursuit on the car
    This is just a template, you are free to implement your own node!
    """
    def __init__(self):
        super().__init__('dummy_pure_pursuit')
        # TODO: create ROS subscribers and publishers
        # subscribe to the /odom topic to get the current pose of the vehicle
        self.pose_sub = None
        if SIMULATION:
            self.declare_parameter('odom_topic', '/opp_racecar/odom')
            odom_topic = self.get_parameter('odom_topic').value
            self.pose_sub = self.create_subscription(Odometry, odom_topic, self.pose_callback, 10)
        else:
            self.pose_sub = self.create_subscription(Odometry, '/pf/pose/odom', self.pose_callback, 10)
        # publish to the /drive topic to send the vehicle commands
        self.declare_parameter('drive_topic', '/opp_drive')
        drive_topic = self.get_parameter('drive_topic').value
        self.drive_pub = self.create_publisher(AckermannDriveStamped, drive_topic, 10)
        # read the waypoint.csv file
        #self.waypoints = np.genfromtxt('./waypoints-race2.csv', delimiter=',')
        self.waypoints = None
        # Create a ros2 parameter to specify the waypoint file
        self.declare_parameter('waypoint_file', '/home/navjot/Desktop/work/sim_ws/src/r3/f1tenth-icra-race/waypoints/race3-manual-fitted.csv')
        waypoint_file = self.get_parameter('waypoint_file').value
        self.waypoints = np.genfromtxt(waypoint_file, delimiter='; ', skip_header=1)
        # look ahead distance
        self.look_ahead_distance = 1.0
        # speed
        self.adaptive_speed = lambda curvature: 4.0 / (1 + 2 * np.abs(curvature))
        # visualize the waypoints
        self.marker_pub = self.create_publisher(MarkerArray, '/visualization_marker_array', 10)
        # Previous curvature
        self.prev_curvature = None
        # PID gains
        self.kp_gain = 0.4
        self.kd_gain = 2.5
        # Create a parameter for speed
        self.declare_parameter('speed', 3.2)
        self.speed = self.get_parameter('speed').value

    def transform_point_to_car_frame(self, point, car_pose):
        # Transform the point to the car's frame
        x = point[0] - car_pose.position.x
        y = point[1] - car_pose.position.y
        # Rotate the point to the car's frame
        yaw = euler_from_quaternion([car_pose.orientation.x,
                                       car_pose.orientation.y,
                                       car_pose.orientation.z,
                                       car_pose.orientation.w])[2]
        x_car = x * np.cos(yaw) + y * np.sin(yaw)
        y_car = -x * np.sin(yaw) + y * np.cos(yaw)
        return np.array([x_car, y_car])


    def transform_point_to_map_frame(self, point, car_pose):
        # Rotate the point to the map frame
        yaw = euler_from_quaternion([car_pose.orientation.x,
                                     car_pose.orientation.y,
                                     car_pose.orientation.z,
                                     car_pose.orientation.w])[2]
        x_map = point[0] * np.cos(yaw) - point[1] * np.sin(yaw) + car_pose.position.x
        y_map = point[0] * np.sin(yaw) + point[1] * np.cos(yaw) + car_pose.position.y
        return np.array([x_map, y_map])
    

    def pose_callback(self, pose_msg: Odometry):
        # Check for NaN values in waypoints
        if np.isnan(self.waypoints).any():

            self.get_logger().error('Waypoints contain NaN values. Please check the CSV file.')
            # the nan value is
            for i in range(len(self.waypoints)):
                if np.isnan(self.waypoints[i]).any():
                    self.get_logger().error(f'Waypoint {i} contains NaN values: {self.waypoints[i]}')
            return

        # Get the current x, y position of the vehicle
        pose = pose_msg.pose.pose
        x = pose.position.x
        y = pose.position.y
        if DEBUG:
            self.get_logger().info(f'Current position: {x}, {y}')

        modified_waypoints = self.waypoints

        # Calculate the distance from the vehicle to each waypoint
        distance = np.sqrt((modified_waypoints[:, 0] - x)**2 + (modified_waypoints[:, 1] - y)**2)

        # Find the closest waypoint
        closest_index = np.argmin(distance)
        closest_waypoint = modified_waypoints[closest_index]
        if np.isnan(closest_waypoint).any():
            self.get_logger().error('Closest waypoint is NaN. Skipping goal point selection.')
            return
        if DEBUG:
            self.get_logger().info(f'Closest waypoint: {closest_waypoint}, Minimum distance: {distance[closest_index]}')

        # Find the waypoint that is look_ahead_distance away from the closest waypoint
        desired_speed = None
        goal_point = None
        for i in range(closest_index, closest_index + len(modified_waypoints)):
            i = i % len(modified_waypoints)
            if np.sqrt((modified_waypoints[i, 0] - x)**2 + (modified_waypoints[i, 1] - y)**2) > self.look_ahead_distance:
                goal_point = modified_waypoints[i, :2]
                if len(modified_waypoints[i]) > 3:
                    desired_speed = modified_waypoints[i, 3]
                break

        # Visualize the goal point
        if DEBUG:
            marker = Marker()
            marker.header.frame_id = 'map'
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.type = marker.SPHERE
            marker.action = marker.ADD
            marker.scale.x = 0.1
            marker.scale.y = 0.1
            marker.scale.z = 0.1
            marker.color.a = 1.0
            marker.color.r = 1.0
            marker.pose.position.x = goal_point[0]
            marker.pose.position.y = goal_point[1]
            marker.pose.position.z = 0.0
            marker.id = 0
            marker_array = MarkerArray()
            marker_array.markers.append(marker)
            self.marker_pub.publish(marker_array)

        goal_point = self.transform_point_to_car_frame(goal_point, pose)

        # Calculate curvature/steering angle
        curvature = 2 * (goal_point[1]) / (self.look_ahead_distance**2)
        if self.prev_curvature is None:
            self.prev_curvature = curvature
        steering_angle = self.kp_gain * curvature + self.kd_gain * (curvature - self.prev_curvature)
        self.prev_curvature = curvature
        if DEBUG:
            self.get_logger().info(f'Steering angle: {steering_angle}')

        # Publish drive message
        drive_msg = AckermannDriveStamped()
        drive_msg.header.stamp = self.get_clock().now().to_msg()
        drive_msg.header.frame_id = 'map'
        drive_msg.drive.steering_angle = steering_angle
        if desired_speed is None:
            desired_speed = self.adaptive_speed(curvature)
        drive_msg.drive.speed = self.speed
        if DEBUG:
            self.get_logger().info(f'Steering angle: {drive_msg.drive.steering_angle}')
            self.get_logger().info(f'Speed: {drive_msg.drive.speed}')
        self.drive_pub.publish(drive_msg)


def main(args=None):
    rclpy.init(args=args)
    print("PurePursuit Initialized")
    pure_pursuit_node = PurePursuit()
    rclpy.spin(pure_pursuit_node)

    pure_pursuit_node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
