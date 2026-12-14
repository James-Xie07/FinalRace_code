"""Real car: race3 MPPI ego only. Needs the particle filter running (pose on /pf/pose/odom) and the
race map loaded by map_server (/map). Speed comes from the VESC odometry (/odom).

ros2 launch race3 race3_launch.py
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('race3')
    return LaunchDescription([
        Node(package='race3', executable='race3_mppi_node.py', name='race3_mppi', output='screen',
             parameters=[os.path.join(share, 'config', 'race3_mppi.yaml'),
                         {'odom_topic': '/pf/pose/odom', 'speed_topic': '/odom', 'scan_topic': '/scan',
                          'map_topic': '/map', 'drive_topic': '/drive', 'opponent_source': 'lidar'}]),
    ])
