# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target f1tenth_icra_race_msgs::f1tenth_icra_race_msgs
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${f1tenth_icra_race_msgs_TARGETS}.
if(f1tenth_icra_race_msgs_TARGETS AND NOT TARGET f1tenth_icra_race_msgs::f1tenth_icra_race_msgs)
  add_library(f1tenth_icra_race_msgs::f1tenth_icra_race_msgs INTERFACE IMPORTED)
  set_target_properties(f1tenth_icra_race_msgs::f1tenth_icra_race_msgs PROPERTIES
    INTERFACE_LINK_LIBRARIES "${f1tenth_icra_race_msgs_TARGETS}")
endif()
