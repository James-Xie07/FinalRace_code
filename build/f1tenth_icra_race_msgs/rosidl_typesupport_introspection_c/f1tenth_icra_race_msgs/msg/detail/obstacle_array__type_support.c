// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleArray.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_array__rosidl_typesupport_introspection_c.h"
#include "f1tenth_icra_race_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_array__functions.h"
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_array__struct.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/header.h"
// Member `header`
#include "std_msgs/msg/detail/header__rosidl_typesupport_introspection_c.h"
// Member `obstacles`
#include "f1tenth_icra_race_msgs/msg/obstacle_msg.h"
// Member `obstacles`
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  f1tenth_icra_race_msgs__msg__ObstacleArray__init(message_memory);
}

void f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_fini_function(void * message_memory)
{
  f1tenth_icra_race_msgs__msg__ObstacleArray__fini(message_memory);
}

size_t f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__size_function__ObstacleArray__obstacles(
  const void * untyped_member)
{
  const f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence * member =
    (const f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence *)(untyped_member);
  return member->size;
}

const void * f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__get_const_function__ObstacleArray__obstacles(
  const void * untyped_member, size_t index)
{
  const f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence * member =
    (const f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence *)(untyped_member);
  return &member->data[index];
}

void * f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__get_function__ObstacleArray__obstacles(
  void * untyped_member, size_t index)
{
  f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence * member =
    (f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence *)(untyped_member);
  return &member->data[index];
}

void f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__fetch_function__ObstacleArray__obstacles(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const f1tenth_icra_race_msgs__msg__ObstacleMsg * item =
    ((const f1tenth_icra_race_msgs__msg__ObstacleMsg *)
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__get_const_function__ObstacleArray__obstacles(untyped_member, index));
  f1tenth_icra_race_msgs__msg__ObstacleMsg * value =
    (f1tenth_icra_race_msgs__msg__ObstacleMsg *)(untyped_value);
  *value = *item;
}

void f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__assign_function__ObstacleArray__obstacles(
  void * untyped_member, size_t index, const void * untyped_value)
{
  f1tenth_icra_race_msgs__msg__ObstacleMsg * item =
    ((f1tenth_icra_race_msgs__msg__ObstacleMsg *)
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__get_function__ObstacleArray__obstacles(untyped_member, index));
  const f1tenth_icra_race_msgs__msg__ObstacleMsg * value =
    (const f1tenth_icra_race_msgs__msg__ObstacleMsg *)(untyped_value);
  *item = *value;
}

bool f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__resize_function__ObstacleArray__obstacles(
  void * untyped_member, size_t size)
{
  f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence * member =
    (f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence *)(untyped_member);
  f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__fini(member);
  return f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_member_array[2] = {
  {
    "header",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleArray, header),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "obstacles",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__ObstacleArray, obstacles),  // bytes offset in struct
    NULL,  // default value
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__size_function__ObstacleArray__obstacles,  // size() function pointer
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__get_const_function__ObstacleArray__obstacles,  // get_const(index) function pointer
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__get_function__ObstacleArray__obstacles,  // get(index) function pointer
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__fetch_function__ObstacleArray__obstacles,  // fetch(index, &value) function pointer
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__assign_function__ObstacleArray__obstacles,  // assign(index, value) function pointer
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__resize_function__ObstacleArray__obstacles  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_members = {
  "f1tenth_icra_race_msgs__msg",  // message namespace
  "ObstacleArray",  // message name
  2,  // number of fields
  sizeof(f1tenth_icra_race_msgs__msg__ObstacleArray),
  false,  // has_any_key_member_
  f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_member_array,  // message members
  f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_init_function,  // function to initialize message memory (memory has to be allocated)
  f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_type_support_handle = {
  0,
  &f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_members,
  get_message_typesupport_handle_function,
  &f1tenth_icra_race_msgs__msg__ObstacleArray__get_type_hash,
  &f1tenth_icra_race_msgs__msg__ObstacleArray__get_type_description,
  &f1tenth_icra_race_msgs__msg__ObstacleArray__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_f1tenth_icra_race_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, f1tenth_icra_race_msgs, msg, ObstacleArray)() {
  f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, std_msgs, msg, Header)();
  f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_member_array[1].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, f1tenth_icra_race_msgs, msg, ObstacleMsg)();
  if (!f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_type_support_handle.typesupport_identifier) {
    f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &f1tenth_icra_race_msgs__msg__ObstacleArray__rosidl_typesupport_introspection_c__ObstacleArray_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
