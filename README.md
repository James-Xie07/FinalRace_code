# F1TENTH Final Race | Team 7

**University of Pennsylvania · ESE 6150 · ROS 2 Jazzy**

Our car follows a precomputed racing line, tracks opponents with LiDAR, and plans local passes around obstacles. The [real-car launcher](src/tools/car_launch.py) starts five nodes that turn a localized pose and a laser scan into steering and speed commands on `/drive`.

[Build the workspace](#build-the-workspace) · [Run on the course car](#run-on-the-course-car) · [Change the racing line](#change-the-racing-line) · [Troubleshooting](#troubleshooting)

## How the car races

The course particle filter (PF) estimates the car's pose in the map. We describe positions relative to the racing line using Frenet coordinates. **s** measures distance along the line and **d** measures lateral offset. This lets the planner compare a car ahead with one in an adjacent lane, even through a bend.

| Node | What it does | Main output |
| --- | --- | --- |
| [Multi-target tracker](src/f1tenth_race/scripts/race3_multi_tracker.py) | Aligns each scan to the map, filters out wall returns, clusters the remaining points and tracks opponents with constant-velocity Kalman filters. | `/perception/obstacles` |
| [Frenet planner](src/f1tenth_race/scripts/frenet_avoid.py) | Samples local paths around obstacles and predicts where moving opponents may travel. | `/planner/static_avoid/wpnts` |
| [Spline planner](src/f1tenth_race/scripts/spliner.py) | Fits an overtaking path around an opponent and checks its clearance from track boundaries and walls. | `/planner/avoidance/otwpnts` |
| [State machine](src/f1tenth_race/scripts/state_machine.py) | Selects the racing line, trailing behavior or a passing path, then publishes local waypoints. | `/state_machine/state`, `/state_machine/local_waypoints` |
| [Controller](src/f1tenth_race/scripts/controller.py) | Uses Pure Pursuit with speed-dependent lookahead, steering-delay compensation and a waypoint speed profile. It adjusts speed for tracking error and the gap to a leading car. | `/drive` (`ackermann_msgs/msg/AckermannDriveStamped`) |

On an open track, the [state machine](src/f1tenth_race/modules/state_helpers.py) stays in `GB_TRACK`. It can follow another car in `TRAILING` or use the spline in `OVERTAKE`. The Bodek configuration below enables `frenet_all`, so `STATIC_AVOID` can also handle slower moving cars that block the line.

The [Frenet planner](src/f1tenth_race/modules/frenet_avoid_core.py) generates 25 quintic paths to different lateral offsets. It checks curvature and models the car body with five circles to estimate clearance from walls and obstacles. It scores feasible paths by clearance, turning demand, deviation from the racing line and changes in the target offset between cycles. If every candidate is blocked, it favors the longest available clearance and reduces the speed profile.

## Repository layout

| Path | Contents |
| --- | --- |
| [src/f1tenth_race/](src/f1tenth_race/) | ROS nodes in `scripts/`, planning and control algorithms in `modules/`, converted waypoints, and the C++ detector in `include/` and `src/`. |
| [src/f1tenth_race_msgs/](src/f1tenth_race_msgs/msg/) | Custom ROS interfaces for obstacles, waypoints and overtaking paths. |
| [src/race3/](src/race3/) | Maps, racing lines and shared perception code. Also contains a separate model predictive path integral (MPPI) controller and simulation tools. |
| [src/tools/](src/tools/) | Car and simulation launchers, parameter files, waypoint conversion, diagnostics and recording scripts. |
| [race3_env.sh](race3_env.sh) and [pylib/](pylib/) | Workspace setup and quaternion conversion helpers. |

The real-car tracker imports `race3_common` and `race3_perception` from the installed `race3` package. Build all three packages even when using only Pure Pursuit. The five-node launcher runs without JAX or the Gym simulator.

## Build the workspace

Use Bash on the course car. The instructions assume the `nvidia` account, ROS 2 Jazzy in `/opt/ros/jazzy`, and the course drivers and particle filter already built in `~/f1tenth_ws`.

### 1. Get the code

The repository root is the colcon workspace. The car parameter files use absolute paths under `/home/nvidia/race3_ws`. For a fresh installation, clone directly into that directory.

```bash
git clone https://github.com/James-Xie07/FinalRace_code.git ~/race3_ws
cd ~/race3_ws
```

If `~/race3_ws` already contains your team's runs or local edits, preserve them before updating. When upgrading from an earlier package layout, use a clean build so old generated message types do not remain in the environment.

### 2. Check dependencies

Start in a fresh terminal. Source the course workspace before building this one.

```bash
source /opt/ros/jazzy/setup.bash
source ~/f1tenth_ws/install/setup.bash
ros2 pkg prefix f1tenth_stack
ros2 pkg prefix particle_filter
ros2 pkg prefix ackermann_msgs
python3 -c "import numpy, scipy, yaml, PIL, transforms3d"
```

If the course packages are missing, check the course workspace setup first. For missing build tools, ROS interfaces or Python libraries, install the relevant packages from this list.

```bash
sudo apt update
sudo apt install -y build-essential cmake libeigen3-dev python3-colcon-common-extensions \
  ros-jazzy-ackermann-msgs ros-jazzy-tf2-geometry-msgs ros-jazzy-rosidl-default-generators \
  python3-numpy python3-scipy python3-yaml python3-pil python3-transforms3d
```

### 3. Compile and verify

```bash
cd ~/race3_ws
colcon build --packages-select f1tenth_race_msgs f1tenth_race race3
source ~/race3_ws/race3_env.sh
ros2 interface show f1tenth_race_msgs/msg/WpntArray
ros2 pkg executables f1tenth_race
ros2 pkg prefix race3
```

Check that all three packages finished successfully and that the executable list includes `controller.py`, `race3_multi_tracker.py`, `spliner.py`, `frenet_avoid.py` and `state_machine.py`. Rebuild after editing installed Python nodes, C++ sources or message definitions.

## Run on the course car

This example uses the **Bodek** map, [v15 parameters](src/tools/car_bodek_v15_t3.params.yaml) and the **bodek_strike_9** racing line. Use it only on the matching track. Keep the autonomous deadman released during setup. Stop any other controller that publishes to `/drive`, including the separate MPPI launcher. Use the same course-assigned `ROS_DOMAIN_ID` in every terminal, including RViz.

### Terminal 1 · Start the car drivers

For a course car with a SICK LiDAR, start the [SICK bringup](https://github.com/f1tenth/f1tenth_system/blob/jazzy-devel/f1tenth_stack/launch/sick_bringup_launch.py). Skip this step if the drivers are already running.

```bash
source ~/race3_ws/race3_env.sh
ros2 launch f1tenth_stack sick_bringup_launch.py
```

### Terminal 2 · Localize on the Bodek map

Configure the course PF to use [bodek_obs.yaml](src/race3/maps/bodek_obs.yaml) and [bodek_obs.pgm](src/race3/maps/bodek_obs.pgm) together. The race launcher's `map_yaml` setting affects planning and perception only. The PF loads its map independently.

If your car uses the [upstream PF launcher](https://github.com/f1tenth/particle_filter/blob/foxy-devel/launch/localize_launch.py), put both files in the PF package's `maps/` directory, set `map_server.ros__parameters.map` to `bodek_obs` in `config/localize.yaml`, and rebuild the PF workspace after editing its source files. If the course image provides its own launcher or map selector, use the course command instead of the example below.

```bash
source ~/race3_ws/race3_env.sh
ros2 launch particle_filter localize_launch.py
```

In RViz, set the fixed frame to `map`. Use **2D Pose Estimate** to initialize position and heading. Check that the LiDAR returns line up with the walls and the car points along the racing line.

### Terminal 3 · Check the inputs

```bash
source ~/race3_ws/race3_env.sh
cd ~/race3_ws
python3 src/tools/car_check.py \
  --map src/race3/maps/bodek_obs.yaml \
  --raceline src/race3/waypoints/bodek_strike_9.csv
```

The [diagnostic](src/tools/car_check.py) reads `/scan` (`sensor_msgs/msg/LaserScan`) and `/pf/pose/odom` (`nav_msgs/msg/Odometry`). Resolve failures in input rate, map alignment or heading before continuing. Warnings about `/perception/obstacles` and `/drive` are expected before the race nodes start.

### Terminal 4 · Launch the five race nodes

**The supplied v15 file caps speed at 8.0 m/s.** For the first check, the following commands create a temporary copy with a 1.0 m/s cap. The repository file stays unchanged. The controller can publish commands as soon as it receives a pose and local waypoints.

```bash
source ~/race3_ws/race3_env.sh
cd ~/race3_ws
PARAMS="$(mktemp --suffix=.yaml)"
python3 - "$PARAMS" <<'PY'
import sys
from pathlib import Path
import yaml

src = Path("src/tools/car_bodek_v15_t3.params.yaml")
config = yaml.safe_load(src.read_text())
config["/**"]["ros__parameters"]["max_speed"] = 1.0
Path(sys.argv[1]).write_text(yaml.safe_dump(config, sort_keys=False))
PY

test -s "$PARAMS" && \
  ros2 launch "$HOME/race3_ws/src/tools/car_launch.py" \
    params:="$PARAMS" line:=bodek_strike_9
```

Back in **Terminal 3**, verify the active parameters, publisher and state.

```bash
ros2 param get /controller max_speed
ros2 param get /controller waypoint_file
ros2 topic info /drive --verbose
ros2 topic echo /state_machine/state --once
```

Expect `1.0`, a path ending in `bodek_strike_9_waypoints.csv`, and `/controller` as the only publisher on `/drive`. On a clear track, expect `StateType.GB_TRACK`. Run the input check again with the stack active and investigate unexpected obstacles.

Follow the course procedure for enabling autonomy on a clear track. Release the autonomous deadman to disengage, then press **Ctrl+C** in Terminal 4 to stop the race nodes.

## Change the racing line

The `params` argument selects the map and controller settings. The `line` argument overrides all three waypoint paths in the YAML. For `line:=bodek_strike_9`, the launcher uses these files.

| File | Purpose |
| --- | --- |
| [bodek_strike_9_waypoints.csv](src/f1tenth_race/waypoints/bodek_strike_9_waypoints.csv) | Semicolon-separated waypoints with track widths, heading, arc length, curvature and target speed. |
| [bodek_strike_9.csv](src/race3/waypoints/bodek_strike_9.csv) | Comma-separated racing line for tracking and Frenet planning. |
| [sectors_bodek_strike_9.py](src/f1tenth_race/modules/sectors_bodek_strike_9.py) | Sector tables selected through `RACE_SECTORS` for the launched nodes. |

Use a line from the same map. The launcher checks for both CSVs and selects the matching sector module when present. If the module is absent, it inherits the shell setting. Rebuild `f1tenth_race` after adding a sector module.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| A package or Python module is missing | Source `~/race3_ws/race3_env.sh` in that terminal. Confirm that all three packages built and that the Python dependency check passes. |
| The Frenet node reports an empty filename | Pass both `params` and `line` as shown above. The default Levine parameter file omits `frenet_raceline`. |
| The tracker reports cars along an empty wall | Verify the PF map, origin and initial pose against the planner map. Check the scan overlay in RViz. |
| No drive commands appear | Check `/pf/pose/odom`, `/scan` and `/state_machine/local_waypoints`. Verify the ROS domain and inspect the launch terminal for node exits. |

## Acknowledgments

Our stack builds on [vaithak's UPenn race stack](src/f1tenth_race/README.md) and uses the course-provided [F1TENTH vehicle system](https://github.com/f1tenth/f1tenth_system) and [particle filter](https://github.com/f1tenth/particle_filter).
