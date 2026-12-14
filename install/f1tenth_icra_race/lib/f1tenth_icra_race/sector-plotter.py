#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import numpy as np
from numpy import linalg as LA
from visualization_msgs.msg import MarkerArray, Marker
from matplotlib import pyplot as plt
import matplotlib.colors as mcolors
from modules.frenet_conversion import FrenetConverter
import modules.utils as utils
import colorsys

class SectorPlotter(Node):
    """
    This node reads waypoints from a CSV file and visualizes different sectors of the track.
    Each sector is color-coded based on the sector_to_track_lengths_dict mapping.
    """
    def __init__(self):
        super().__init__('sector_plotter')

        # Create publisher
        self.publisher = self.create_publisher(MarkerArray, '/visualization_marker_array', 10)

        # Define the sector to track length mapping
        self.sector_to_track_lengths_dict = {
            0: 4.5,
            1: 12.0,
            2: 13.7,
            3: 17.5,
            4: 19.8,
            5: 22.5,
            6: 25.5,
            7: 28.0,
            8: 34.1,
            9: 38.36,
            10: 42.5,
            11: 50.2,
            12: 57.8,
            13: 61.8,
            14: 65.0,
        }

        # Create a ros2 parameter to specify the waypoint file
        self.declare_parameter('waypoint_file', '/home/vaithak/Downloads/UPenn/F1Tenth/sim_ws/src/f1tenth_icra_race/waypoints/race3-manual-fitted.csv')
        waypoint_file = self.get_parameter('waypoint_file').value
        self.waypoints = np.genfromtxt(waypoint_file, delimiter='; ', skip_header=1)

        # Column numbers for the waypoints
        self.waypoint_cols = utils.column_numbers_for_waypoints()
        
        # Track progress column (s_racetraj_m) - track length
        s_column = self.waypoint_cols.get("s_racetraj_m", 5)  # Default to column 5 if not found
        
        # Extract yaws
        yaws = self.waypoints[:, self.waypoint_cols.get("psi_racetraj_rad", 4)]  # Default to column 4 if not found
        
        print(f"Number of waypoints: {len(self.waypoints)}")
        print(f"Track length column: {s_column}")
        print(f"Track length range: {np.min(self.waypoints[:, s_column])} to {np.max(self.waypoints[:, s_column])}")

        # Create a MarkerArray
        self.marker_array = MarkerArray()
        self.marker_array.markers = []

        # Generate distinct colors for sectors
        sector_colors = self.generate_sector_colors(len(self.sector_to_track_lengths_dict))

        # Create track center line markers, colored by sector
        self.create_centerline_markers(s_column, yaws, sector_colors)

        # Create track boundary markers
        # self.create_boundary_markers(s_column, yaws)
        
        # Create sector label markers
        self.create_sector_labels(s_column)

        # Publish the MarkerArray
        self.publisher.publish(self.marker_array)
        self.get_logger().info("Published sector markers")

    def generate_sector_colors(self, num_sectors):
        """Generate visually distinct colors for each sector"""
        # Use HSV color space for distinct colors
        colors = []
        for i in range(num_sectors):
            hue = i / num_sectors
            # Avoid colors that are too light or dark
            saturation = 0.8
            value = 0.9
            r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
            colors.append((r, g, b))
        return colors

    def get_sector_for_track_length(self, track_length):
        """Find which sector a given track length belongs to"""
        sector = 0
        for s, length in self.sector_to_track_lengths_dict.items():
            if track_length <= length:
                return s
            sector = s + 1
        return sector - 1  # Return the last sector if track_length exceeds all defined sectors

    def create_centerline_markers(self, s_column, yaws, sector_colors):
        """Create markers for the track centerline, colored by sector"""
        # Group waypoints by sector
        waypoints_by_sector = {}
        for i, waypoint in enumerate(self.waypoints):
            track_length = waypoint[s_column]
            sector = self.get_sector_for_track_length(track_length)
            if sector not in waypoints_by_sector:
                waypoints_by_sector[sector] = []
            waypoints_by_sector[sector].append((i, waypoint))

        # Create markers for each sector
        marker_id = 0
        for sector, waypoint_list in waypoints_by_sector.items():
            # Get color for this sector
            color = sector_colors[sector % len(sector_colors)]
            for i, (idx, waypoint) in enumerate(waypoint_list):
                marker = Marker()
                marker.header.frame_id = "map"
                marker.header.stamp = self.get_clock().now().to_msg()
                marker.id = marker_id
                marker_id += 1
                marker.type = Marker.ARROW
                marker.action = Marker.ADD
                marker.pose.position.x = waypoint[0]
                marker.pose.position.y = waypoint[1]
                marker.pose.position.z = 0.0
                marker.pose.orientation.x = 0.0
                marker.pose.orientation.y = 0.0
                marker.pose.orientation.z = np.sin(yaws[idx] / 2)
                marker.pose.orientation.w = np.cos(yaws[idx] / 2)
                marker.scale.x = 0.15  # Arrow length
                marker.scale.y = 0.1   # Arrow width
                marker.scale.z = 0.1   # Arrow height
                marker.color.a = 1.0   # Opacity
                marker.color.r = color[0]
                marker.color.g = color[1]
                marker.color.b = color[2]
                self.marker_array.markers.append(marker)

    def create_boundary_markers(self, s_column, yaws):
        """Create markers for the track boundaries"""
        # Extract track width information
        width_right = self.waypoints[:, self.waypoint_cols.get("width_right_m", 3)] * 0.7
        width_left = self.waypoints[:, self.waypoint_cols.get("width_left_m", 2)] * 0.7
        
        # Create a FrenetConverter object to map between Frenet and Cartesian coordinates
        self.frenet_converter = FrenetConverter(self.waypoints[:, 0], self.waypoints[:, 1], yaws)
        s_d_arr = self.frenet_converter.get_frenet(self.waypoints[:, 0], self.waypoints[:, 1])
        s_arr = s_d_arr[0]
        d_arr = s_d_arr[1]
        
        # Calculate boundary points
        left_boundary_arr = self.frenet_converter.get_cartesian(s_arr, d_arr + width_left)
        right_boundary_arr = self.frenet_converter.get_cartesian(s_arr, d_arr - width_right)
        
        # Create boundary markers
        marker_id = len(self.waypoints) * 2
        for i, waypoint in enumerate(self.waypoints):
            # Left boundary marker
            marker_left = Marker()
            marker_left.header.frame_id = "map"
            marker_left.header.stamp = self.get_clock().now().to_msg()
            marker_left.id = marker_id
            marker_id += 1
            marker_left.type = Marker.CUBE
            marker_left.action = Marker.ADD
            marker_left.pose.position.x = left_boundary_arr[0][i]
            marker_left.pose.position.y = left_boundary_arr[1][i]
            marker_left.pose.position.z = 0.0
            marker_left.scale.x = 0.05
            marker_left.scale.y = 0.05
            marker_left.scale.z = 0.05
            marker_left.color.a = 1.0
            marker_left.color.r = 0.0
            marker_left.color.g = 1.0
            marker_left.color.b = 0.0
            self.marker_array.markers.append(marker_left)

            # Right boundary marker
            marker_right = Marker()
            marker_right.header.frame_id = "map"
            marker_right.header.stamp = self.get_clock().now().to_msg()
            marker_right.id = marker_id
            marker_id += 1
            marker_right.type = Marker.CUBE
            marker_right.action = Marker.ADD
            marker_right.pose.position.x = right_boundary_arr[0][i]
            marker_right.pose.position.y = right_boundary_arr[1][i]
            marker_right.pose.position.z = 0.0
            marker_right.scale.x = 0.05
            marker_right.scale.y = 0.05
            marker_right.scale.z = 0.05
            marker_right.color.a = 1.0
            marker_right.color.r = 1.0
            marker_right.color.g = 0.0
            marker_right.color.b = 0.0
            self.marker_array.markers.append(marker_right)

    def create_sector_labels(self, s_column):
        """Create text markers for sector labels at sector boundaries"""
        marker_id = len(self.waypoints) * 4
        
        # Find waypoints closest to each sector boundary
        for sector, track_length in self.sector_to_track_lengths_dict.items():
            # Find waypoint closest to sector boundary
            distances = np.abs(self.waypoints[:, s_column] - track_length)
            closest_idx = np.argmin(distances)
            waypoint = self.waypoints[closest_idx]
            
            # Create text marker for sector boundary
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.id = marker_id
            marker_id += 1
            marker.type = Marker.TEXT_VIEW_FACING
            marker.action = Marker.ADD
            marker.pose.position.x = waypoint[0]
            marker.pose.position.y = waypoint[1]
            marker.pose.position.z = 0.5  # Slightly above the track
            marker.scale.z = 0.4  # Text height
            marker.color.a = 1.0
            marker.color.r = 1.0
            marker.color.g = 1.0
            marker.color.b = 1.0
            marker.text = f"S{sector}"
            self.marker_array.markers.append(marker)

def main(args=None):
    rclpy.init(args=args)
    sector_plotter = SectorPlotter()
    rclpy.spin(sector_plotter)
    sector_plotter.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()