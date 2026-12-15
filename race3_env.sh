# Source this script in each Bash terminal on the course car.
source /opt/ros/jazzy/setup.bash
source "$HOME/f1tenth_ws/install/setup.bash"
race_ws="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "$race_ws/install/setup.bash" ]]; then
    source "$race_ws/install/setup.bash"
fi
export OPENBLAS_NUM_THREADS=1
unset race_ws
