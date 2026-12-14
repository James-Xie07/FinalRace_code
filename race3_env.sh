# source this before running the race3 / ICRA stack: ROS + car drivers + this workspace + python shims
source /opt/ros/jazzy/setup.bash
source ~/f1tenth_ws/install/setup.bash
[ -f ~/race3_ws/install/setup.bash ] && source ~/race3_ws/install/setup.bash
export PYTHONPATH=~/race3_ws/pylib:$PYTHONPATH
export ICRA_SECTORS=${ICRA_SECTORS:-sectors_bodek_v2}
export OPENBLAS_NUM_THREADS=1   # 12-05: numpy BLAS threads busy-wait and ate ~5 of 6 cores; all our matrices are tiny
