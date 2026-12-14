"""Run the f1tenth-icra-race stack (vaithak, ICRA 2025 5th place) as the ego in the race3 4-car gym sim.

ros2 launch ~/roboracer_ws/src/icra_ref/tools/icra_sim_launch.py [rviz:=true] [monitor_out:=...] [params:=...]
Opponents, scorekeeper and gym come from race3's sim_race3_launch.py (ego:=false).
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

HERE = os.path.dirname(os.path.abspath(__file__))


def setup(context):
    lc = lambda k: LaunchConfiguration(k).perform(context)
    params = lc('params') or os.path.join(HERE, 'r3_final1.params.yaml')
    acts = [SetEnvironmentVariable('ICRA_SECTORS', lc('sectors')),IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('race3'), 'launch', 'sim_race3_launch.py')),
        launch_arguments={'ego': 'false', 'rviz': 'false', 'monitor_out': lc('monitor_out'), 'track': lc('track'),
                          'opp_speed_scales': lc('opp_speed_scales')}.items())]
    perception = ([('race3_multi_tracker.py', 'race3_multi_tracker')] if lc('tracker') == 'race3' else
                  [('opponent_detection_node_cpp', 'opponent_detection'), ('opponent_tracking.py', 'opponent_tracking')])
    for exe, name in [('controller.py', 'controller')] + perception + [('spliner.py', 'spline_node'), ('frenet_avoid.py', 'frenet_avoid'),
                                                                       ('state_machine.py', 'state_machine')]:
        acts.append(Node(package='f1tenth_icra_race', executable=exe, name=name, output='screen', parameters=[params]))
    if lc('car_lag') == 'true':
        # emulate the real car's delays / under-steer (see car_lag.py); the controller then needs
        # pose_topic: /car_lag/odom and drive_topic: /car_lag/drive_in in its params
        import sys
        acts.append(ExecuteProcess(cmd=[sys.executable, os.path.join(HERE, 'car_lag.py'), '--ros-args', '-p', 'use_sim_time:=true'],
                                   output='screen'))
    if lc('rviz') == 'true':
        acts.append(Node(package='rviz2', executable='rviz2', name='rviz2', arguments=['-d', os.path.join(HERE, 'icra.rviz')],
                         parameters=[{'use_sim_time': True}]))
    return acts


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('track', default_value='final_track', description='final_track | levine2'),
        DeclareLaunchArgument('monitor_out', default_value=''),
        DeclareLaunchArgument('opp_speed_scales', default_value='[0.7,0.6,0.8]'),
        DeclareLaunchArgument('params', default_value=''),
        DeclareLaunchArgument('tracker', default_value='race3', description='race3 (multi-target) | original'),
        DeclareLaunchArgument('sectors', default_value='sectors_final1', description='generated sector table module'),
        DeclareLaunchArgument('car_lag', default_value='false', description='emulate real-car delays (car_lag.py)'),
        OpaqueFunction(function=setup),
    ])
