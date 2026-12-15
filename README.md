# F1TENTH Final Race | Team 7

University of Pennsylvania · ESE 6150

| Team member | GitHub |
| --- | --- |
| Aniruddah Manikandan | [@SLATG](https://github.com/SLATG) |
| Lubha Churiwala | [@LubhaC](https://github.com/LubhaC) |
| Zhuohan Fang | [@TruAres](https://github.com/TruAres) |
| Zhenbang Xie | [@James-Xie07](https://github.com/James-Xie07) |

## Demo video

[Watch Team 7’s F1TENTH demo on YouTube Shorts](https://youtube.com/shorts/EP5B0LYnraI?is=V5O2D8CSPx6bRN8Q)

## Racing strategy

We tuned the racing line and target speeds together so the car could carry speed through linked turns and leave room to pass. On [Bodek](src/race3/waypoints/bodek_strike_9.csv), we slowed the car before tight turns and let it accelerate as the track opened up. Our [Pure Pursuit controller](src/f1tenth_race/modules/pure_pursuit.py) looks farther ahead as measured speed increases and reduces speed when the car drifts off the line. We refined our racing line offline by adjusting corner geometry, wall clearance, and speed profiles. We also experimented with different racing lines and sector-specific lookahead distances.

## Obstacle avoidance

The [tracker](src/f1tenth_race/scripts/race3_multi_tracker.py) aligns LiDAR scans with the map, removes wall returns and clusters the remaining points. A Kalman filter estimates each opponent's position and velocity.

When a car blocks our line, the [Frenet planner](src/f1tenth_race/modules/frenet_avoid_core.py) samples 25 paths with different lateral offsets. It checks each path against walls, obstacles and predicted opponent positions. Among feasible paths, it favors clearance, gentle steering and a smooth return to the racing line. The [state machine](src/f1tenth_race/modules/state_helpers.py) selects local waypoints for tracking, trailing or passing. If every candidate is blocked, the planner reduces speed based on the remaining free distance.

## Practice and race results

Our strongest sections were the W-shaped turns at the top of the track and the S-bend. The racing line let us link those turns smoothly, and **we completed an overtake there during practice**.

**We did not complete an overtake in the final race.** The car slid wide as it exited the hairpin and oscillated slightly from side to side on the straight. Both problems led to frequent wall contact.

During tuning, we adjusted waypoint speeds and lookahead distance. We also added steering damping and predicted the car's pose a short time ahead to account for steering delay. These adjustments did not fully resolve the oscillations.

For our next test, we would reduce hairpin entry speed and delay acceleration until the steering starts to straighten. On the straights, we would log steering commands and lateral error at several fixed speeds, then tune lookahead and damping one at a time.

## Build and run on the course car

Use ROS 2 Jazzy and the course workspace at `~/f1tenth_ws` with the vehicle drivers and particle filter (PF). The Python nodes use NumPy, SciPy, Pillow, PyYAML and transforms3d. Start with a clean workspace so old installed nodes and sector tables cannot interfere.

```bash
git clone https://github.com/James-Xie07/FinalRace_code.git ~/race3_ws
cd ~/race3_ws
source /opt/ros/jazzy/setup.bash
source ~/f1tenth_ws/install/setup.bash
colcon build --packages-select f1tenth_race_msgs race3 f1tenth_race
```

Run `source ~/race3_ws/race3_env.sh` in **each terminal**. For Bodek, configure the course PF to use [bodek_obs.yaml](src/race3/maps/bodek_obs.yaml) and its adjacent image.

> Bodek allows **8.0 m/s**. Lower `max_speed` in the profile before the first test. Keep autonomy disengaged until you verify the speed limit and the LiDAR scan aligns with the map in RViz.

```bash
# Terminal 1
ros2 launch f1tenth_stack sick_bringup_launch.py

# Terminal 2
ros2 launch particle_filter localize_launch.py

# Terminal 3, after setting the initial pose in RViz
ros2 launch ~/race3_ws/src/tools/car_launch.py \
  params:="$HOME/race3_ws/src/tools/car_bodek_v15_t3.params.yaml"
```

## Switch maps

Stop the race nodes and PF. Select the matching [map and image](src/race3/maps/) in the PF, restart localization and reset the pose in RViz. Repeat the Terminal 3 command with the corresponding profile. No rebuild is needed.

| Track | PF map | Profile in `src/tools/` | Racing line | Speed cap |
| --- | --- | --- | --- | --- |
| Bodek | `bodek_obs.yaml` | [car_bodek_v15_t3.params.yaml](src/tools/car_bodek_v15_t3.params.yaml) | `bodek_strike_9` | 8.0 m/s |
| Levine | `levine2_clean.yaml` | [car_levine2.params.yaml](src/tools/car_levine2.params.yaml) | `levine2_v1` | 2.0 m/s |

The [launcher](src/tools/car_launch.py) defaults to Levine. Each profile selects the map, racing line, controller waypoints and sector table together. The optional `line:=` argument must match the selected profile.

## Code layout

- [f1tenth_race](src/f1tenth_race/) contains the five ROS nodes, planning and control modules, sector tables and controller waypoints.
- [race3](src/race3/) provides LiDAR tracking helpers, maps and racing lines.
- [f1tenth_race_msgs](src/f1tenth_race_msgs/msg/) defines obstacle and waypoint messages.
- [tools](src/tools/) contains launch profiles and utilities for checking the car, converting waypoints and recording runs.

## Acknowledgments

We built on [vaithak](https://github.com/vaithak) and the 2025 UPenn RoboRacer team's race stack, including the [original message package](https://api.github.com/repositories/966475311). The original stack cites [DATMO](https://github.com/kostaskonkk/datmo) and [ForzaETH](https://arxiv.org/abs/2403.11784). We used the course [vehicle system](https://github.com/f1tenth/f1tenth_system) and [particle filter](https://github.com/f1tenth/particle_filter).
