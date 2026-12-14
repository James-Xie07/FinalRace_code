// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from f1tenth_icra_race_msgs:msg/Wpnt.idl
// generated code does not contain a copyright notice

#include "f1tenth_icra_race_msgs/msg/detail/wpnt__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_type_hash_t *
f1tenth_icra_race_msgs__msg__Wpnt__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x14, 0xf5, 0x07, 0x4d, 0x6c, 0xea, 0xae, 0x2a,
      0xbe, 0xb0, 0xe3, 0xd3, 0x68, 0x8f, 0xcf, 0x6b,
      0x8c, 0x0a, 0x5e, 0x7d, 0x4c, 0xfb, 0x60, 0x8c,
      0x68, 0x6e, 0xdd, 0xd6, 0x60, 0xf1, 0x4c, 0x13,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char f1tenth_icra_race_msgs__msg__Wpnt__TYPE_NAME[] = "f1tenth_icra_race_msgs/msg/Wpnt";

// Define type names, field names, and default values
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__id[] = "id";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__s_m[] = "s_m";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__d_m[] = "d_m";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__x_m[] = "x_m";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__y_m[] = "y_m";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__d_right[] = "d_right";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__d_left[] = "d_left";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__psi_rad[] = "psi_rad";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__kappa_radpm[] = "kappa_radpm";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__vx_mps[] = "vx_mps";
static char f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__ax_mps2[] = "ax_mps2";

static rosidl_runtime_c__type_description__Field f1tenth_icra_race_msgs__msg__Wpnt__FIELDS[] = {
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__id, 2, 2},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__s_m, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__d_m, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__x_m, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__y_m, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__d_right, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__d_left, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__psi_rad, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__kappa_radpm, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__vx_mps, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__Wpnt__FIELD_NAME__ax_mps2, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
f1tenth_icra_race_msgs__msg__Wpnt__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {f1tenth_icra_race_msgs__msg__Wpnt__TYPE_NAME, 31, 31},
      {f1tenth_icra_race_msgs__msg__Wpnt__FIELDS, 11, 11},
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
  "# frenet coordinates\n"
  "float64 s_m\n"
  "float64 d_m\n"
  "\n"
  "# map coordinates\n"
  "float64 x_m\n"
  "float64 y_m\n"
  "\n"
  "# track bound distance\n"
  "float64 d_right\n"
  "float64 d_left\n"
  "\n"
  "# track information\n"
  "float64 psi_rad\n"
  "float64 kappa_radpm\n"
  "float64 vx_mps\n"
  "float64 ax_mps2";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
f1tenth_icra_race_msgs__msg__Wpnt__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {f1tenth_icra_race_msgs__msg__Wpnt__TYPE_NAME, 31, 31},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 241, 241},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
f1tenth_icra_race_msgs__msg__Wpnt__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *f1tenth_icra_race_msgs__msg__Wpnt__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
