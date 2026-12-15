#!/bin/bash
# Record one real-car run of the race3 / f1tenth_race stack for offline analysis.
#
#   bash ~/race3_ws/src/tools/record_run.sh [name]        # e.g. bodek_try1 ; Ctrl-C to stop
#
# Start it in its own terminal AFTER localization and the stack are up, BEFORE pressing the deadman.
# Output: ~/race3_ws/runs/<date>_<name>/  (rosbag, both profiles and active controller settings)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
source "$ROOT/race3_env.sh" || exit 1
NAME=${1:-run}
OUT="$ROOT"/runs/$(date +%m%d_%H%M%S)_$NAME
mkdir -p "$OUT"
cp "$ROOT"/src/tools/car_*.params.yaml "$OUT"/ 2>/dev/null
{ date; ros2 param get /controller waypoint_file; ros2 param get /controller max_speed; } > "$OUT/env.txt"

TOPICS=(
  /pf/pose/odom /odom /scan /tf /tf_static /initialpose          # localization + sensors
  /drive /ackermann_cmd /teleop /joy /sensors/core               # commands actually sent, deadman, VESC
  /imu /sensors/imu /sensors/imu/raw /sensors/servo_position_command   # gyro (heading check 12-05), servo command
  /state_machine/state /state_machine/local_waypoints            # our planner
  /perception/obstacles
  /planner/static_avoid/wpnts /planner/avoidance/otwpnts
  /rosout
)
echo "recording to $OUT  (Ctrl-C to stop)"
ros2 bag record -s mcap -o "$OUT/bag" "${TOPICS[@]}"
du -sh "$OUT" | sed 's/^/saved: /'
