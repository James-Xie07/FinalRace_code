## Race stack for F1Tenth Autonomous Racing

### Origin

This stack builds on the work of [vaithak](https://github.com/vaithak)
and the UPenn team that placed fifth at the 2025 RoboRacer competition.
The [race video](https://youtu.be/EZ4xm3I_c7I?si=HrvqoY1bP3b0-n52) and photo are from that team.
The [original message package](https://api.github.com/repositories/966475311)
is included here under the name `f1tenth_race_msgs`.

![All participants photo](./IMG_2250.jpg)

### Building

Build all three packages from the workspace root with ROS 2 Jazzy and the car workspace sourced.

```bash
colcon build --packages-select f1tenth_race_msgs f1tenth_race race3
source install/setup.bash
```

### Real car

The [car launcher](../tools/car_launch.py) takes a `params` file and an optional `line` name.
For example, `car_bodek_v15_t3.params.yaml` and `line:=bodek_strike_9` select
`bodek_strike_9_waypoints.csv`, `race3/waypoints/bodek_strike_9.csv` and `sectors_bodek_strike_9`.
The launcher's `line` argument overrides the waypoint paths and selects the matching
`RACE_SECTORS` module when available. Source `race3_env.sh` in the workspace root first.
The car parameters assume `/home/nvidia/race3_ws` and require separate drivers and localization.

### Individual subsystems

Set the waypoint path in `config/r3.params.yaml` to the local `race3-manual-fitted.csv` before using the following launch files.

- Launch the object and tracking subsystems
  `ros2 launch f1tenth_race r3.oo.launch.py`
- Launch the spliner and state machine
  `ros2 launch f1tenth_race r3.ss.launch.py`
- Launch the controller
  `ros2 launch f1tenth_race r3.c.launch.py`

### Subsystems and workings
- **Opponent Detection and tracking:**
    <img align="right" width="65" src="images/detect-and-track.png" />
    - It uses a clustering method with an adaptive breakpoint algorithm to create bounding box  
      rectangles for obstacles.
    - Uses a simplified Extended Kalman Filter for Velocity tracking (assumes a single obstacle).
    - Implemented in C++ for realtime performance of 50Hz.
    - Reference: https://github.com/kostaskonkk/datmo
- **Spline-based real-time planner and state machine:**
    <img align="right" width="65" src="images/spliner.png" />
    - Real-time updating of local waypoints if an obstacle is detected in front of the car.
    - Decides which side to overtake from and fits a cubic spline to update the waypoints.
    - State machine to decide when to trail vs when to overtake
    - Reference from ForzaETH: https://arxiv.org/abs/2403.11784
- **Pure Pursuit-based controller:**
    <img align="right" height="75" src="images/pp.png" />
    - Pure Pursuit controller with sector-wise adaptive lookahead and velocity mapping.
  
### Working demo on sim
[working demo](https://github.com/user-attachments/assets/f3f5b1d1-94a5-4357-96eb-fdb824c18d58)

