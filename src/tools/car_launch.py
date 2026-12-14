"""Run the race3 / f1tenth_race stack on the real car (no gym): controller, race3 multi-target tracker, spliner, state machine.
Needs the car drivers (f1tenth_stack bringup) and particle_filter localization running; the car only moves while the
joystick's autonomous deadman button is held (ackermann_mux).

ros2 launch ~/race3_ws/src/tools/car_launch.py params:=~/race3_ws/src/tools/car_bodek_v15_t3.params.yaml line:=bodek_strike_9
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

HERE = os.path.dirname(os.path.abspath(__file__))


def setup(context):
    params = os.path.expanduser(LaunchConfiguration('params').perform(context))
    nodes, env = [params], {}
    line = LaunchConfiguration('line').perform(context)
    if line:   # line:=bodek_strike_4 -> use that raceline instead of the one in the params file
        src = os.path.expanduser('~/race3_ws/src')
        waypoints, r3 = f'{src}/f1tenth_race/waypoints/{line}_waypoints.csv', f'{src}/race3/waypoints/{line}.csv'
        for f in (waypoints, r3):
            if not os.path.isfile(f):
                raise RuntimeError(f'line:={line}: missing {f}')
        nodes.append({'waypoint_file': waypoints, 'race3_raceline': r3, 'frenet_raceline': r3})
        if os.path.isfile(f'{src}/f1tenth_race/modules/sectors_{line}.py'):
            env['RACE_SECTORS'] = f'sectors_{line}'
        print(f'[car_launch] line {line}: {waypoints}, {r3}, sectors {env.get("RACE_SECTORS", "(from shell)")}')
    return [Node(package='f1tenth_race', executable=exe, name=name, output='screen', parameters=nodes, additional_env=env)
            for exe, name in [('controller.py', 'controller'), ('race3_multi_tracker.py', 'race3_multi_tracker'),
                              ('spliner.py', 'spline_node'), ('frenet_avoid.py', 'frenet_avoid'), ('state_machine.py', 'state_machine')]]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('params', default_value=os.path.join(HERE, 'car_levine2.params.yaml')),
        DeclareLaunchArgument('line', default_value='', description='raceline name, e.g. bodek_strike_4 (overrides the params file)'),
        OpaqueFunction(function=setup),
    ])
