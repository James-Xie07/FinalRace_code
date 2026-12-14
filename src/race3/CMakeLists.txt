cmake_minimum_required(VERSION 3.5)
project(race3)
find_package(ament_cmake REQUIRED)
install(PROGRAMS
  scripts/race3_mppi_node.py
  scripts/opponent_pp.py
  scripts/race_monitor.py
  scripts/race3_common.py
  scripts/race3_mppi_core.py
  scripts/race3_perception.py
  DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch config maps waypoints DESTINATION share/${PROJECT_NAME})
ament_package()
