cmake_minimum_required(VERSION 3.8)
project(f1tenth_race)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(modules)
install(PROGRAMS
  scripts/controller.py
  scripts/race3_multi_tracker.py
  scripts/spliner.py
  scripts/frenet_avoid.py
  scripts/state_machine.py
  DESTINATION lib/${PROJECT_NAME}
)
install(DIRECTORY waypoints DESTINATION share/${PROJECT_NAME})

ament_package()
