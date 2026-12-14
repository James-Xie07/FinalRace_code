# F1TENTH Final Race | Team 7

University of Pennsylvania · ESE 6150 · ROS 2 Jazzy

| Team member | GitHub |
| --- | --- |
| Aniruddah Manikandan | [@SLATG](https://github.com/SLATG) |
| Lubha Churiwala | [@LubhaC](https://github.com/LubhaC) |
| Zhuohan Fang | [@TruAres](https://github.com/TruAres) |
| Zhenbang Xie | [@James-Xie07](https://github.com/James-Xie07) |

## Racing strategy

We tuned the racing line and target speeds together so the car could carry speed through linked turns and leave room to pass. On [Bodek](src/race3/waypoints/bodek_strike_9.csv), we slowed the car before tight turns and let it accelerate as the track opened up. Our [Pure Pursuit controller](src/f1tenth_race/modules/pure_pursuit.py) looks farther ahead as measured speed increases and reduces speed when the car drifts off the line.

## Obstacle avoidance

The [tracker](src/f1tenth_race/scripts/race3_multi_tracker.py) aligns LiDAR scans with the map, removes wall returns and clusters the remaining points. A Kalman filter estimates each opponent's position and velocity.

When a car blocks our line, the [Frenet planner](src/f1tenth_race/modules/frenet_avoid_core.py) samples 25 paths with different lateral offsets. It checks each path against walls, obstacles and predicted opponent positions. Among feasible paths, it favors clearance, gentle steering and a smooth return to the racing line. The [state machine](src/f1tenth_race/modules/state_helpers.py) selects local waypoints for tracking, trailing or passing. If every candidate is blocked, the planner reduces speed based on the remaining free distance.

## Practice and race results

Our strongest sections were the W-shaped turns at the top of the track and the S-bend. The racing line let us link those turns smoothly, and **we completed an overtake there during practice**.

**We did not race well in the final race.** The car slid wide as it exited the hairpin and oscillated slightly from side to side on the straights. Both problems led to frequent wall contact.

During tuning, we adjusted waypoint speeds and lookahead distance. We also added steering damping and predicted the car's pose a short time ahead to account for steering delay. These adjustments did not fully resolve the oscillations.

For the next test, there are multiple choices we can make. For example, we can lower the hairpin entry speed and wait until the steering begins to straighten before accelerating, or lower the acceleration at the is point. On the straights, we would log steering commands and lateral error at several fixed speeds, then tune lookahead and damping one at a time.

## Build and run on the course car

The car configuration assumes the `nvidia` account and the course workspace at `~/f1tenth_ws`. Clone this repository directly into `~/race3_ws`.

```bash
git clone https://github.com/James-Xie07/FinalRace_code.git ~/race3_ws
cd ~/race3_ws
source /opt/ros/jazzy/setup.bash
source ~/f1tenth_ws/install/setup.bash
colcon build --packages-select f1tenth_race_msgs f1tenth_race race3
```

Run `source ~/race3_ws/race3_env.sh` in **each terminal**. Start the drivers and particle filter (PF), then set the initial pose in RViz before launching the controller.

> The [Bodek configuration](src/tools/car_bodek_v15_t3.params.yaml) allows **8.0 m/s**. Lower `max_speed` before the first test. Keep autonomy disengaged until the scan aligns with the map and you have verified the speed limit.

```bash
# Terminal 1
ros2 launch f1tenth_stack sick_bringup_launch.py

# Terminal 2, with the PF configured for bodek_obs
ros2 launch particle_filter localize_launch.py

# Terminal 3
ros2 launch ~/race3_ws/src/tools/car_launch.py \
  params:="$HOME/race3_ws/src/tools/car_bodek_v15_t3.params.yaml" \
  line:=bodek_strike_9
```

## Switch maps

1. Stop the race nodes. Load the new [map YAML and its image](src/race3/maps/) in the course PF. Restart localization and reset the initial pose in RViz.
2. Choose a [car parameter file](src/tools/) whose `map_yaml` points to the same map. Pass its path as `params` and the matching racing line as `line`. Relaunch the [race nodes](src/tools/car_launch.py) with both arguments. Changing `line` alone leaves the planner's map unchanged.

| Track | PF map | `params` filename | `line` |
| --- | --- | --- | --- |
| Bodek | `bodek_obs.yaml` | `car_bodek_v15_t3.params.yaml` | `bodek_strike_9` |
| Levine | `levine2_clean.yaml` | `car_levine2.params.yaml` | `levine2_v1` |

For a new line, provide `src/race3/waypoints/<line>.csv`, `src/f1tenth_race/waypoints/<line>_waypoints.csv` and `src/f1tenth_race/modules/sectors_<line>.py`. Rebuild after adding a sector module.

## Acknowledgments

We built on [vaithak's UPenn race stack](src/f1tenth_race/README.md) and used the course [vehicle system](https://github.com/f1tenth/f1tenth_system) and [particle filter](https://github.com/f1tenth/particle_filter).
