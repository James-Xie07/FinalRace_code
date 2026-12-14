#!/bin/bash
# Start the f1tenth-icra-race stack in the race3 4-car gym sim with RViz (final1_v6 line, opponents at 0.9/0.85/0.95 x).
# Usage: ~/roboracer_ws/src/icra_ref/tools/run_icra_sim.sh [extra launch args]
source $HOME/sim_ws/.venv/bin/activate          # Python with jax, filterpy, pandas, tf_transformations shim
source /opt/ros/jazzy/setup.bash
source $HOME/sim_ws/install/setup.bash          # f1tenth_gym_ros
source $HOME/roboracer_ws/install/setup.bash    # race3, f1tenth_icra_race
exec ros2 launch $HOME/roboracer_ws/src/icra_ref/tools/icra_sim_launch.py rviz:=true \
    params:=$HOME/roboracer_ws/src/icra_ref/tools/r3_final1_v6.params.yaml sectors:=sectors_final1_v6 \
    "opp_speed_scales:=[0.9,0.85,0.95]" "$@"
