cmake_minimum_required(VERSION 3.8)
project(race3)

find_package(ament_cmake REQUIRED)

# The multi-target tracker imports these helpers from the package prefix.
install(FILES
  scripts/race3_common.py
  scripts/race3_perception.py
  DESTINATION lib/${PROJECT_NAME}
)
install(DIRECTORY maps waypoints DESTINATION share/${PROJECT_NAME})

ament_package()
