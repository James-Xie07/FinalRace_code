// generated from rosidl_generator_c/resource/idl__functions.h.em
// with input from f1tenth_icra_race_msgs:msg/OTWpntArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/ot_wpnt_array.h"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OT_WPNT_ARRAY__FUNCTIONS_H_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OT_WPNT_ARRAY__FUNCTIONS_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stdlib.h>

#include "rosidl_runtime_c/action_type_support_struct.h"
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_runtime_c/service_type_support_struct.h"
#include "rosidl_runtime_c/type_description/type_description__struct.h"
#include "rosidl_runtime_c/type_description/type_source__struct.h"
#include "rosidl_runtime_c/type_hash.h"
#include "rosidl_runtime_c/visibility_control.h"
#include "f1tenth_icra_race_msgs/msg/rosidl_generator_c__visibility_control.h"

#include "f1tenth_icra_race_msgs/msg/detail/ot_wpnt_array__struct.h"

/// Initialize msg/OTWpntArray message.
/**
 * If the init function is called twice for the same message without
 * calling fini inbetween previously allocated memory will be leaked.
 * \param[in,out] msg The previously allocated message pointer.
 * Fields without a default value will not be initialized by this function.
 * You might want to call memset(msg, 0, sizeof(
 * f1tenth_icra_race_msgs__msg__OTWpntArray
 * )) before or use
 * f1tenth_icra_race_msgs__msg__OTWpntArray__create()
 * to allocate and initialize the message.
 * \return true if initialization was successful, otherwise false
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
bool
f1tenth_icra_race_msgs__msg__OTWpntArray__init(f1tenth_icra_race_msgs__msg__OTWpntArray * msg);

/// Finalize msg/OTWpntArray message.
/**
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
void
f1tenth_icra_race_msgs__msg__OTWpntArray__fini(f1tenth_icra_race_msgs__msg__OTWpntArray * msg);

/// Create msg/OTWpntArray message.
/**
 * It allocates the memory for the message, sets the memory to zero, and
 * calls
 * f1tenth_icra_race_msgs__msg__OTWpntArray__init().
 * \return The pointer to the initialized message if successful,
 * otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
f1tenth_icra_race_msgs__msg__OTWpntArray *
f1tenth_icra_race_msgs__msg__OTWpntArray__create(void);

/// Destroy msg/OTWpntArray message.
/**
 * It calls
 * f1tenth_icra_race_msgs__msg__OTWpntArray__fini()
 * and frees the memory of the message.
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
void
f1tenth_icra_race_msgs__msg__OTWpntArray__destroy(f1tenth_icra_race_msgs__msg__OTWpntArray * msg);

/// Check for msg/OTWpntArray message equality.
/**
 * \param[in] lhs The message on the left hand size of the equality operator.
 * \param[in] rhs The message on the right hand size of the equality operator.
 * \return true if messages are equal, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
bool
f1tenth_icra_race_msgs__msg__OTWpntArray__are_equal(const f1tenth_icra_race_msgs__msg__OTWpntArray * lhs, const f1tenth_icra_race_msgs__msg__OTWpntArray * rhs);

/// Copy a msg/OTWpntArray message.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source message pointer.
 * \param[out] output The target message pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer is null
 *   or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
bool
f1tenth_icra_race_msgs__msg__OTWpntArray__copy(
  const f1tenth_icra_race_msgs__msg__OTWpntArray * input,
  f1tenth_icra_race_msgs__msg__OTWpntArray * output);

/// Retrieve pointer to the hash of the description of this type.
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_type_hash_t *
f1tenth_icra_race_msgs__msg__OTWpntArray__get_type_hash(
  const rosidl_message_type_support_t * type_support);

/// Retrieve pointer to the description of this type.
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_runtime_c__type_description__TypeDescription *
f1tenth_icra_race_msgs__msg__OTWpntArray__get_type_description(
  const rosidl_message_type_support_t * type_support);

/// Retrieve pointer to the single raw source text that defined this type.
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_runtime_c__type_description__TypeSource *
f1tenth_icra_race_msgs__msg__OTWpntArray__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support);

/// Retrieve pointer to the recursive raw sources that defined the description of this type.
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
const rosidl_runtime_c__type_description__TypeSource__Sequence *
f1tenth_icra_race_msgs__msg__OTWpntArray__get_type_description_sources(
  const rosidl_message_type_support_t * type_support);

/// Initialize array of msg/OTWpntArray messages.
/**
 * It allocates the memory for the number of elements and calls
 * f1tenth_icra_race_msgs__msg__OTWpntArray__init()
 * for each element of the array.
 * \param[in,out] array The allocated array pointer.
 * \param[in] size The size / capacity of the array.
 * \return true if initialization was successful, otherwise false
 * If the array pointer is valid and the size is zero it is guaranteed
 # to return true.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
bool
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__init(f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * array, size_t size);

/// Finalize array of msg/OTWpntArray messages.
/**
 * It calls
 * f1tenth_icra_race_msgs__msg__OTWpntArray__fini()
 * for each element of the array and frees the memory for the number of
 * elements.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
void
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__fini(f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * array);

/// Create array of msg/OTWpntArray messages.
/**
 * It allocates the memory for the array and calls
 * f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__init().
 * \param[in] size The size / capacity of the array.
 * \return The pointer to the initialized array if successful, otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence *
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__create(size_t size);

/// Destroy array of msg/OTWpntArray messages.
/**
 * It calls
 * f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__fini()
 * on the array,
 * and frees the memory of the array.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
void
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__destroy(f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * array);

/// Check for msg/OTWpntArray message array equality.
/**
 * \param[in] lhs The message array on the left hand size of the equality operator.
 * \param[in] rhs The message array on the right hand size of the equality operator.
 * \return true if message arrays are equal in size and content, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
bool
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__are_equal(const f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * lhs, const f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * rhs);

/// Copy an array of msg/OTWpntArray messages.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source array pointer.
 * \param[out] output The target array pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer
 *   is null or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_f1tenth_icra_race_msgs
bool
f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__copy(
  const f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * input,
  f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence * output);

#ifdef __cplusplus
}
#endif

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OT_WPNT_ARRAY__FUNCTIONS_H_
