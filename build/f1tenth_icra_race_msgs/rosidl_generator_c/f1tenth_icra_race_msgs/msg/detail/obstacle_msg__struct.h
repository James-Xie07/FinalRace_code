// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleMsg.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/obstacle_msg.h"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_MSG__STRUCT_H_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_MSG__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Struct defined in msg/ObstacleMsg in the package f1tenth_icra_race_msgs.
typedef struct f1tenth_icra_race_msgs__msg__ObstacleMsg
{
  int32_t id;
  double s_start;
  double s_end;
  /// defined as right bound of the obstacle
  double d_right;
  /// defined as left bound of the obstacle
  double d_left;
  /// used by the frenet planner to choose points through which we want to go
  bool is_actually_a_gap;
  double s_center;
  double d_center;
  double size;
  double vs;
  double vd;
  bool is_static;
  bool is_visible;
} f1tenth_icra_race_msgs__msg__ObstacleMsg;

// Struct for a sequence of f1tenth_icra_race_msgs__msg__ObstacleMsg.
typedef struct f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence
{
  f1tenth_icra_race_msgs__msg__ObstacleMsg * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_MSG__STRUCT_H_
