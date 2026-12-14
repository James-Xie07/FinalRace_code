// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleArray.idl
// generated code does not contain a copyright notice

#include "f1tenth_icra_race_msgs/msg/detail/obstacle_array__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_type_hash_t *
f1tenth_icra_race_msgs__msg__ObstacleArray__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x3d, 0x0e, 0x0f, 0x4d, 0x69, 0xed, 0x9b, 0xfc,
      0x76, 0x95, 0x73, 0xe6, 0xe9, 0x44, 0xca, 0x34,
      0x73, 0xbb, 0x9c, 0xd1, 0x1d, 0xd3, 0xe3, 0x36,
      0x12, 0xf6, 0xf0, 0x5b, 0xfb, 0x4c, 0x0f, 0x40,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "builtin_interfaces/msg/detail/time__functions.h"
#include "std_msgs/msg/detail/header__functions.h"
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
static const rosidl_type_hash_t builtin_interfaces__msg__Time__EXPECTED_HASH = {1, {
    0xb1, 0x06, 0x23, 0x5e, 0x25, 0xa4, 0xc5, 0xed,
    0x35, 0x09, 0x8a, 0xa0, 0xa6, 0x1a, 0x3e, 0xe9,
    0xc9, 0xb1, 0x8d, 0x19, 0x7f, 0x39, 0x8b, 0x0e,
    0x42, 0x06, 0xce, 0xa9, 0xac, 0xf9, 0xc1, 0x97,
  }};
static const rosidl_type_hash_t f1tenth_icra_race_msgs__msg__ObstacleMsg__EXPECTED_HASH = {1, {
    0xb3, 0x6c, 0xfc, 0x95, 0x09, 0x5d, 0x84, 0xde,
    0x04, 0x6a, 0x62, 0xb0, 0xb7, 0x41, 0x0e, 0x42,
    0x35, 0x28, 0x96, 0x21, 0x65, 0xf2, 0xad, 0x79,
    0x0c, 0x66, 0xcd, 0x78, 0x8d, 0xf0, 0x28, 0x2e,
  }};
static const rosidl_type_hash_t std_msgs__msg__Header__EXPECTED_HASH = {1, {
    0xf4, 0x9f, 0xb3, 0xae, 0x2c, 0xf0, 0x70, 0xf7,
    0x93, 0x64, 0x5f, 0xf7, 0x49, 0x68, 0x3a, 0xc6,
    0xb0, 0x62, 0x03, 0xe4, 0x1c, 0x89, 0x1e, 0x17,
    0x70, 0x1b, 0x1c, 0xb5, 0x97, 0xce, 0x6a, 0x01,
  }};
#endif

static char f1tenth_icra_race_msgs__msg__ObstacleArray__TYPE_NAME[] = "f1tenth_icra_race_msgs/msg/ObstacleArray";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char f1tenth_icra_race_msgs__msg__ObstacleMsg__TYPE_NAME[] = "f1tenth_icra_race_msgs/msg/ObstacleMsg";
static char std_msgs__msg__Header__TYPE_NAME[] = "std_msgs/msg/Header";

// Define type names, field names, and default values
static char f1tenth_icra_race_msgs__msg__ObstacleArray__FIELD_NAME__header[] = "header";
static char f1tenth_icra_race_msgs__msg__ObstacleArray__FIELD_NAME__obstacles[] = "obstacles";

static rosidl_runtime_c__type_description__Field f1tenth_icra_race_msgs__msg__ObstacleArray__FIELDS[] = {
  {
    {f1tenth_icra_race_msgs__msg__ObstacleArray__FIELD_NAME__header, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {std_msgs__msg__Header__TYPE_NAME, 19, 19},
    },
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleArray__FIELD_NAME__obstacles, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {f1tenth_icra_race_msgs__msg__ObstacleMsg__TYPE_NAME, 38, 38},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription f1tenth_icra_race_msgs__msg__ObstacleArray__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {f1tenth_icra_race_msgs__msg__ObstacleMsg__TYPE_NAME, 38, 38},
    {NULL, 0, 0},
  },
  {
    {std_msgs__msg__Header__TYPE_NAME, 19, 19},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
f1tenth_icra_race_msgs__msg__ObstacleArray__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {f1tenth_icra_race_msgs__msg__ObstacleArray__TYPE_NAME, 40, 40},
      {f1tenth_icra_race_msgs__msg__ObstacleArray__FIELDS, 2, 2},
    },
    {f1tenth_icra_race_msgs__msg__ObstacleArray__REFERENCED_TYPE_DESCRIPTIONS, 3, 3},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&f1tenth_icra_race_msgs__msg__ObstacleMsg__EXPECTED_HASH, f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = f1tenth_icra_race_msgs__msg__ObstacleMsg__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__Header__EXPECTED_HASH, std_msgs__msg__Header__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[2].fields = std_msgs__msg__Header__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "std_msgs/Header header\n"
  "ObstacleMsg[] obstacles";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
f1tenth_icra_race_msgs__msg__ObstacleArray__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {f1tenth_icra_race_msgs__msg__ObstacleArray__TYPE_NAME, 40, 40},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 46, 46},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
f1tenth_icra_race_msgs__msg__ObstacleArray__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[4];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 4, 4};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *f1tenth_icra_race_msgs__msg__ObstacleArray__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *f1tenth_icra_race_msgs__msg__ObstacleMsg__get_individual_type_description_source(NULL);
    sources[3] = *std_msgs__msg__Header__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
