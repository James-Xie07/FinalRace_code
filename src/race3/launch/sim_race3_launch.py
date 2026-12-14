"""4-car race3 simulation: gym (ego + 3 opponents), opponent drivers, scorekeeper and the race3 MPPI ego.

ros2 launch race3 sim_race3_launch.py [opponent_source:=lidar|gt|none] [ego:=true] [rviz:=true]
                                      [opp_speed_scales:='[0.7,0.6,0.8]'] [monitor_out:=/path/result.json] [track:=final_track|levine2]
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


# track name -> gym config (start poses), map base name in maps/, opponents' raceline in waypoints/
TRACKS = {'final_track': dict(config='sim_race3.yaml', map='final_track', raceline='race3_raceline.csv'),
          'race3_static': dict(config='sim_race3_static.yaml', map='final_track', raceline='race3_raceline.csv'),
          'levine2': dict(config='sim_levine2.yaml', map='levine2_clean', raceline='levine2_raceline.csv'),
          'levine2_static': dict(config='sim_levine2_static.yaml', map='levine2_clean', raceline='levine2_raceline.csv'),
          'bodek': dict(config='sim_bodek.yaml', map='bodek', raceline='bodek_v1.csv'),
          'bodek_static': dict(config='sim_bodek_static.yaml', map='bodek', raceline='bodek_v1.csv')}


def setup(context):
    share = get_package_share_directory('race3')
    gym = get_package_share_directory('f1tenth_gym_ros')
    lc = lambda k: LaunchConfiguration(k).perform(context)
    scales = [float(x) for x in lc('opp_speed_scales').strip('[] ').split(',')]
    trk = TRACKS[lc('track')]
    track_params = {'raceline_file': os.path.join(share, 'waypoints', trk['raceline']),
                    'map_yaml': os.path.join(share, 'maps', trk['map'] + '.yaml')}
    actions = [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gym, 'launch', 'gym_bridge_launch.py')),
            launch_arguments={'config': os.path.join(share, 'config', trk['config']),
                              'map_path': os.path.join(share, 'maps', trk['map']),
                              'num_agents': '4', 'open_foxglove': 'false'}.items()),
        Node(package='race3', executable='opponent_pp.py', name='race3_opponents', output='screen',
             parameters=[{'speed_scales': scales, 'use_sim_time': True}, track_params]),
        Node(package='race3', executable='race_monitor.py', name='race_monitor', output='screen',
             parameters=[{'out_file': lc('monitor_out'), 'use_sim_time': True}, track_params]),
        Node(package='race3', executable='race3_mppi_node.py', name='race3_mppi', output='screen',
             condition=IfCondition(lc('ego')),
             parameters=[lc('mppi_params') or os.path.join(share, 'config', 'race3_mppi.yaml'),
                         {'opponent_source': lc('opponent_source'), 'use_sim_time': True, 'log_detection_error': True}]),
        Node(package='rviz2', executable='rviz2', name='rviz2', condition=IfCondition(lc('rviz')),
             arguments=['-d', os.path.join(share, 'config', 'race3.rviz')], parameters=[{'use_sim_time': True}]),
    ]
    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('track', default_value='final_track', description='final_track | levine2'),
        DeclareLaunchArgument('opponent_source', default_value='lidar'),
        DeclareLaunchArgument('ego', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('opp_speed_scales', default_value='[0.7,0.6,0.8]'),
        DeclareLaunchArgument('monitor_out', default_value=''),
        DeclareLaunchArgument('mppi_params', default_value='', description='alternative race3_mppi.yaml'),
        OpaqueFunction(function=setup),
    ])
