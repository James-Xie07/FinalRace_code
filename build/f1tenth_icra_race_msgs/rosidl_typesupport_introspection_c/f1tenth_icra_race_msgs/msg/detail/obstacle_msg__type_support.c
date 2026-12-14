// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleMsg.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__rosidl_typesupport_introspection_c.h"
#include "f1tenth_icra_race_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__functions.h"
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__struct.h"


#ifdef __cplusplus
extern "C"
{
#endif

void f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  f1tenth_icra_race_msgs__msg__ObstacleMsg__init(message_memory);
}

void f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_fini_function(void * message_memory)
{
  f1tenth_icra_race_msgs__msg__ObstacleMsg__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_member_array[13] = {
  {
    "id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT32,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "s_start",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, s_start),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "s_end",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, s_end),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "d_right",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, d_right),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "d_left",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, d_left),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "is_actually_a_gap",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, is_actually_a_gap),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "s_center",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, s_center),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "d_center",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, d_center),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "size",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, size),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "vs",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, vs),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "vd",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, vd),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "is_static",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, is_static),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "is_visible",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleMsg, is_visible),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_members = {
  "f1tenth_icra_race_msgs__msg",  // message namespace
  "ObstacleMsg",  // message name
  13,  // number of fields
  sizeof(f1tenth_icra_race_msgs__msg__ObstacleMsg),
  false,  // has_any_key_member_
  f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_member_array,  // message members
  f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_init_function,  // function to initialize message memory (memory has to be allocated)
  f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_type_support_handle = {
  0,
  &f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_members,
  get_message_typesupport_handle_function,
  &f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_hash,
  &f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_description,
  &f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_f1tenth_icra_race_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, f1tenth_icra_race_msgs, msg, ObstacleMsg)() {
  if (!f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_type_support_handle.typesupport_identifier) {
    f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &f1tenth_icra_race_msgs__msg__ObstacleMsg__rosidl_typesupport_introspection_c__ObstacleMsg_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
