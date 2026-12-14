// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/obstacle_array.h"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_ARRAY__STRUCT_H_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_ARRAY__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.h"
// Member 'obstacles'
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__struct.h"

/// Struct defined in msg/ObstacleArray in the package f1tenth_icra_race_msgs.
typedef struct f1tenth_icra_race_msgs__msg__ObstacleArray
{
  std_msgs__msg__Header header;
  f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence obstacles;
} f1tenth_icra_race_msgs__msg__ObstacleArray;

// Struct for a sequence of f1tenth_icra_race_msgs__msg__ObstacleArray.
typedef struct f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence
{
  f1tenth_icra_race_msgs__msg__ObstacleArray * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_ARRAY__STRUCT_H_
