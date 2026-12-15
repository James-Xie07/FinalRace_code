"""Launch the real-car stack using a track profile and its matching racing line."""
from pathlib import Path

import yaml
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
NODES = (
    ('controller.py', 'controller'),
    ('race3_multi_tracker.py', 'race3_multi_tracker'),
    ('spliner.py', 'spline_node'),
    ('frenet_avoid.py', 'frenet_avoid'),
    ('state_machine.py', 'state_machine'),
)


def load_profile(filename, line):
    profile = Path(filename).expanduser().resolve()
    params = yaml.safe_load(profile.read_text())['/**']['ros__parameters']
    configured = Path(params['race3_raceline']).stem
    if line and line != configured:
        raise ValueError(f'{profile.name} expects line:={configured}, got {line}')
    for key in ('map_yaml', 'waypoint_file', 'race3_raceline', 'frenet_raceline'):
        path = ROOT / Path(params[key]).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f'{key} in {profile.name} points to {path}')
        params[key] = str(path)
    map_file = Path(params['map_yaml'])
    image = map_file.parent / yaml.safe_load(map_file.read_text())['image']
    sectors = f'sectors_{configured}'
    for path in (image, ROOT / 'src/f1tenth_race/modules' / f'{sectors}.py'):
        if not path.is_file():
            raise FileNotFoundError(path)
    return params, sectors


def setup(context):
    params, sectors = load_profile(LaunchConfiguration('params').perform(context),
                                   LaunchConfiguration('line').perform(context))
    print(f'[car_launch] {params["map_yaml"]}, {params["waypoint_file"]}, {sectors}')
    return [
        Node(package='f1tenth_race', executable=exe, name=name, output='screen',
             parameters=[params], additional_env={'RACE_SECTORS': sectors})
        for exe, name in NODES
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('params', default_value=str(HERE / 'car_levine2.params.yaml')),
        DeclareLaunchArgument('line', default_value='',
                              description='Optional check against the profile raceline name'),
        OpaqueFunction(function=setup),
    ])
