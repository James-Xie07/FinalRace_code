#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import numpy as np
from numpy import linalg as LA
from visualization_msgs.msg import MarkerArray, Marker
from matplotlib import pyplot as plt
from modules.frenet_conversion import FrenetConverter
import modules.utils as utils

class PathPlotter(Node):
    """
    Given a parameter that specifies the path to a CSV file containing waypoints,
    this node reads the waypoints and publishes them as a MarkerArray for visualization.
    The CSV file should have the following format:
    x1, y1, yaw1, (speed1)? - first row, speed may or may not be present, just extract the first 3 values

    For each waypoint, a Marker is create with postion (x, y) and orientation (yaw) as a quaternion.
    """
    def __init__(self):
        super().__init__('path_plotter')

        # Create publisher
        self.publisher = self.create_publisher(MarkerArray, '/visualization_marker_array', 10)

        # Create a ros2 parameter to specify the waypoint file
        self.declare_parameter('waypoint_file', '/home/vaithak/Downloads/UPenn/F1Tenth/sim_ws/src/f1tenth_icra_race/waypoints/levine-practise-lane-optimal.csv')
        waypoint_file = self.get_parameter('waypoint_file').value
        self.waypoints = np.genfromtxt(waypoint_file, delimiter='; ', skip_header=1)
        # self.waypoints = self.waypoints[:, :4]

        # Create a MarkerArray
        self.marker_array = MarkerArray()
        self.marker_array.markers = []

        # Column numbers for the waypoints
        # x_ref_m; y_ref_m; width_right_m; width_left_m; x_normvec_m; y_normvec_m; alpha_m; s_racetraj_m; psi_racetraj_rad; kappa_racetraj_radpm; vx_racetraj_mps; ax_racetraj_mps2
        self.waypoint_cols = utils.column_numbers_for_waypoints()

        # Recompue yaw by fitting a spline to the waypoints
        # self.waypoints[:, 2] = np.arctan2(np.gradient(self.waypoints[:, 1]), np.gradient(self.waypoints[:, 0]))
        yaws = self.waypoints[:, self.waypoint_cols["psi_racetraj_rad"]]
        # yaws = utils.convert_psi(yaws)
        print("Number of waypoints: ", len(self.waypoints))

        # The color of each marker should be a heatmap based on the speed:
        # Speed is the 4th column of the waypoints.
        speed = self.waypoints[:, self.waypoint_cols["vx_racetraj_mps"]]
        min_speed = np.min(speed)
        max_speed = np.max(speed)
        # Normalize the speed to [0, 1]
        norm_speed = (speed - min_speed) / (max_speed - min_speed)
        # Create a colormap
        colormap = plt.get_cmap('viridis')
        # Map the normalized speed to a color
        colors = colormap(norm_speed)

        # Create a Marker for each waypoint
        for i, waypoint in enumerate(self.waypoints):
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.id = i
            if len(self.waypoints) < 50:
                marker.type = marker.ARROW
            else:
                marker.type = marker.ARROW
            marker.action = marker.ADD
            marker.pose.position.x = waypoint[0]
            marker.pose.position.y = waypoint[1]
            marker.pose.position.z = 0.0
            marker.pose.orientation.x = 0.0
            marker.pose.orientation.y = 0.0
            marker.pose.orientation.z = np.sin(np.array([yaws[i]])[0] / 2)
            marker.pose.orientation.w = np.cos(np.array([yaws[i]])[0] / 2)
            if len(self.waypoints) < 50:
                marker.scale.x = 1.0
            else:
                marker.scale.x = 0.15
            marker.scale.y = 0.1
            marker.scale.z = 0.1
            marker.color.a = 1.0
            marker.color.r = colors[i][0]
            marker.color.g = colors[i][1]
            marker.color.b = colors[i][2]

            self.marker_array.markers.append(marker)

        # Plot markers along boundary of the track using the FrenetConverter and width_right_m and width_left_m
        width_right = self.waypoints[:, self.waypoint_cols["width_right_m"]] * 0.7
        width_left = self.waypoints[:, self.waypoint_cols["width_left_m"]] * 0.7
        # Create a FrenetConverter object
        self.frenet_converter = FrenetConverter(self.waypoints[:, 0], self.waypoints[:, 1], yaws)
        s_d_arr = self.frenet_converter.get_frenet(self.waypoints[:, 0], self.waypoints[:, 1])
        s_arr = s_d_arr[0]
        d_arr = s_d_arr[1]
        left_boundary_arr = self.frenet_converter.get_cartesian(s_arr, d_arr + width_left)
        right_boundary_arr = self.frenet_converter.get_cartesian(s_arr, d_arr - width_right)
        # Create a Marker for each boundary point
        for i, waypoint in enumerate(self.waypoints):
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.id = len(self.waypoints) + 2*i
            marker.type = marker.CUBE
            marker.action = marker.ADD
            # Set the position of the marker to the left boundary
            marker.pose.position.x = left_boundary_arr[0][i]
            marker.pose.position.y = left_boundary_arr[1][i]
            marker.pose.position.z = 0.0
            marker.scale.x = 0.1
            marker.scale.y = 0.1
            marker.scale.z = 0.1
            marker.color.a = 1.0
            marker.color.r = 0.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            self.marker_array.markers.append(marker)

            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.id = len(self.waypoints) + 2*i + 1
            marker.type = marker.CUBE
            marker.action = marker.ADD
            # Set the position of the marker to the right boundary
            marker.pose.position.x = right_boundary_arr[0][i]
            marker.pose.position.y = right_boundary_arr[1][i]
            marker.pose.position.z = 0.0
            marker.scale.x = 0.1
            marker.scale.y = 0.1
            marker.scale.z = 0.1
            marker.color.a = 1.0
            marker.color.r = 1.0
            marker.color.g = 0.0
            marker.color.b = 0.0
            self.marker_array.markers.append(marker)
       
        # Publish the MarkerArray
        self.publisher.publish(self.marker_array)

def main(args=None):
    rclpy.init(args=args)
    path_plotter = PathPlotter()
    rclpy.spin(path_plotter)
    path_plotter.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()


