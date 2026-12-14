// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from f1tenth_icra_race_msgs:msg/OTWpntArray.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "f1tenth_icra_race_msgs/msg/detail/ot_wpnt_array__rosidl_typesupport_introspection_c.h"
#include "f1tenth_icra_race_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "f1tenth_icra_race_msgs/msg/detail/ot_wpnt_array__functions.h"
#include "f1tenth_icra_race_msgs/msg/detail/ot_wpnt_array__struct.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/header.h"
// Member `header`
#include "std_msgs/msg/detail/header__rosidl_typesupport_introspection_c.h"
// Member `last_switch_time`
#include "builtin_interfaces/msg/time.h"
// Member `last_switch_time`
#include "builtin_interfaces/msg/detail/time__rosidl_typesupport_introspection_c.h"
// Member `ot_side`
// Member `ot_line`
#include "rosidl_runtime_c/string_functions.h"
// Member `wpnts`
#include "f1tenth_icra_race_msgs/msg/wpnt.h"
// Member `wpnts`
#include "f1tenth_icra_race_msgs/msg/detail/wpnt__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  f1tenth_icra_race_msgs__msg__OTWpntArray__init(message_memory);
}

void f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_fini_function(void * message_memory)
{
  f1tenth_icra_race_msgs__msg__OTWpntArray__fini(message_memory);
}

size_t f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__size_function__OTWpntArray__wpnts(
  const void * untyped_member)
{
  const f1tenth_icra_race_msgs__msg__Wpnt__Sequence * member =
    (const f1tenth_icra_race_msgs__msg__Wpnt__Sequence *)(untyped_member);
  return member->size;
}

const void * f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__get_const_function__OTWpntArray__wpnts(
  const void * untyped_member, size_t index)
{
  const f1tenth_icra_race_msgs__msg__Wpnt__Sequence * member =
    (const f1tenth_icra_race_msgs__msg__Wpnt__Sequence *)(untyped_member);
  return &member->data[index];
}

void * f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__get_function__OTWpntArray__wpnts(
  void * untyped_member, size_t index)
{
  f1tenth_icra_race_msgs__msg__Wpnt__Sequence * member =
    (f1tenth_icra_race_msgs__msg__Wpnt__Sequence *)(untyped_member);
  return &member->data[index];
}

void f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__fetch_function__OTWpntArray__wpnts(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const f1tenth_icra_race_msgs__msg__Wpnt * item =
    ((const f1tenth_icra_race_msgs__msg__Wpnt *)
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__get_const_function__OTWpntArray__wpnts(untyped_member, index));
  f1tenth_icra_race_msgs__msg__Wpnt * value =
    (f1tenth_icra_race_msgs__msg__Wpnt *)(untyped_value);
  *value = *item;
}

void f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__assign_function__OTWpntArray__wpnts(
  void * untyped_member, size_t index, const void * untyped_value)
{
  f1tenth_icra_race_msgs__msg__Wpnt * item =
    ((f1tenth_icra_race_msgs__msg__Wpnt *)
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__get_function__OTWpntArray__wpnts(untyped_member, index));
  const f1tenth_icra_race_msgs__msg__Wpnt * value =
    (const f1tenth_icra_race_msgs__msg__Wpnt *)(untyped_value);
  *item = *value;
}

bool f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__resize_function__OTWpntArray__wpnts(
  void * untyped_member, size_t size)
{
  f1tenth_icra_race_msgs__msg__Wpnt__Sequence * member =
    (f1tenth_icra_race_msgs__msg__Wpnt__Sequence *)(untyped_member);
  f1tenth_icra_race_msgs__msg__Wpnt__Sequence__fini(member);
  return f1tenth_icra_race_msgs__msg__Wpnt__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_member_array[6] = {
  {
    "header",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__OTWpntArray, header),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "last_switch_time",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__OTWpntArray, last_switch_time),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "side_switch",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__OTWpntArray, side_switch),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "ot_side",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__OTWpntArray, ot_side),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "ot_line",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_STRING,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__OTWpntArray, ot_line),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "wpnts",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(f1tenth_icra_race_msgs__msg__OTWpntArray, wpnts),  // bytes offset in struct
    NULL,  // default value
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__size_function__OTWpntArray__wpnts,  // size() function pointer
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__get_const_function__OTWpntArray__wpnts,  // get_const(index) function pointer
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__get_function__OTWpntArray__wpnts,  // get(index) function pointer
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__fetch_function__OTWpntArray__wpnts,  // fetch(index, &value) function pointer
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__assign_function__OTWpntArray__wpnts,  // assign(index, value) function pointer
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__resize_function__OTWpntArray__wpnts  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_members = {
  "f1tenth_icra_race_msgs__msg",  // message namespace
  "OTWpntArray",  // message name
  6,  // number of fields
  sizeof(f1tenth_icra_race_msgs__msg__OTWpntArray),
  false,  // has_any_key_member_
  f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_member_array,  // message members
  f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_init_function,  // function to initialize message memory (memory has to be allocated)
  f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_type_support_handle = {
  0,
  &f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_members,
  get_message_typesupport_handle_function,
  &f1tenth_icra_race_msgs__msg__OTWpntArray__get_type_hash,
  &f1tenth_icra_race_msgs__msg__OTWpntArray__get_type_description,
  &f1tenth_icra_race_msgs__msg__OTWpntArray__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_f1tenth_icra_race_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, f1tenth_icra_race_msgs, msg, OTWpntArray)() {
  f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, std_msgs, msg, Header)();
  f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_member_array[1].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, builtin_interfaces, msg, Time)();
  f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_member_array[5].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, f1tenth_icra_race_msgs, msg, Wpnt)();
  if (!f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_type_support_handle.typesupport_identifier) {
    f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &f1tenth_icra_race_msgs__msg__OTWpntArray__rosidl_typesupport_introspection_c__OTWpntArray_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
