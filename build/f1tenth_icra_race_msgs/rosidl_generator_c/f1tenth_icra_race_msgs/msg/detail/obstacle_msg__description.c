// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleMsg.idl
// generated code does not contain a copyright notice

#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_type_hash_t *
f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xb3, 0x6c, 0xfc, 0x95, 0x09, 0x5d, 0x84, 0xde,
      0x04, 0x6a, 0x62, 0xb0, 0xb7, 0x41, 0x0e, 0x42,
      0x35, 0x28, 0x96, 0x21, 0x65, 0xf2, 0xad, 0x79,
      0x0c, 0x66, 0xcd, 0x78, 0x8d, 0xf0, 0x28, 0x2e,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char f1tenth_icra_race_msgs__msg__ObstacleMsg__TYPE_NAME[] = "f1tenth_icra_race_msgs/msg/ObstacleMsg";

// Define type names, field names, and default values
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__id[] = "id";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__s_start[] = "s_start";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__s_end[] = "s_end";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__d_right[] = "d_right";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__d_left[] = "d_left";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__is_actually_a_gap[] = "is_actually_a_gap";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__s_center[] = "s_center";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__d_center[] = "d_center";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__size[] = "size";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__vs[] = "vs";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__vd[] = "vd";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__is_static[] = "is_static";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__is_visible[] = "is_visible";

static rosidl_runtime_c__type_description__Field f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELDS[] = {
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__id, 2, 2},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__s_start, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__s_end, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__d_right, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__d_left, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__is_actually_a_gap, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__s_center, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__d_center, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__size, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__vs, 2, 2},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__vd, 2, 2},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__is_static, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELD_NAME__is_visible, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {f1tenth_icra_race_msgs__msg__ObstacleMsg__TYPE_NAME, 38, 38},
      {f1tenth_icra_race_msgs__msg__ObstacleMsg__FIELDS, 13, 13},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "int32 id\n"
  "\n"
  "float64 s_start\n"
  "float64 s_end\n"
  "float64 d_right           # defined as right bound of the obstacle\n"
  "float64 d_left            # defined as left bound of the obstacle\n"
  "bool is_actually_a_gap    # used by the frenet planner to choose points through which we want to go\n"
  "float64 s_center\n"
  "float64 d_center\n"
  "float64 size\n"
  "float64 vs\n"
  "float64 vd\n"
  "bool is_static\n"
  "bool is_visible";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
f1tenth_icra_race_msgs__msg__ObstacleMsg__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__TYPE_NAME, 38, 38},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 372, 372},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *f1tenth_icra_race_msgs__msg__ObstacleMsg__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
