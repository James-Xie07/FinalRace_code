// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from f1tenth_icra_race_msgs:msg/WpntArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/wpnt_array.h"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__WPNT_ARRAY__STRUCT_H_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__WPNT_ARRAY__STRUCT_H_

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
// Member 'wpnts'
#include "f1tenth_icra_race_msgs/msg/detail/wpnt__struct.h"

/// Struct defined in msg/WpntArray in the package f1tenth_icra_race_msgs.
typedef struct f1tenth_icra_race_msgs__msg__WpntArray
{
  std_msgs__msg__Header header;
  f1tenth_icra_race_msgs__msg__Wpnt__Sequence wpnts;
} f1tenth_icra_race_msgs__msg__WpntArray;

// Struct for a sequence of f1tenth_icra_race_msgs__msg__WpntArray.
typedef struct f1tenth_icra_race_msgs__msg__WpntArray__Sequence
{
  f1tenth_icra_race_msgs__msg__WpntArray * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} f1tenth_icra_race_msgs__msg__WpntArray__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__WPNT_ARRAY__STRUCT_H_
