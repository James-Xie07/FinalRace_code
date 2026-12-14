// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from f1tenth_icra_race_msgs:msg/WpntArray.idl
// generated code does not contain a copyright notice
#include "f1tenth_icra_race_msgs/msg/detail/wpnt_array__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"
// Member `wpnts`
#include "f1tenth_icra_race_msgs/msg/detail/wpnt__functions.h"

bool
f1tenth_icra_race_msgs__msg__WpntArray__init(f1tenth_icra_race_msgs__msg__WpntArray * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    f1tenth_icra_race_msgs__msg__WpntArray__fini(msg);
    return false;
  }
  // wpnts
  if (!f1tenth_icra_race_msgs__msg__Wpnt__Sequence__init(&msg->wpnts, 0)) {
    f1tenth_icra_race_msgs__msg__WpntArray__fini(msg);
    return false;
  }
  return true;
}

void
f1tenth_icra_race_msgs__msg__WpntArray__fini(f1tenth_icra_race_msgs__msg__WpntArray * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // wpnts
  f1tenth_icra_race_msgs__msg__Wpnt__Sequence__fini(&msg->wpnts);
}

bool
f1tenth_icra_race_msgs__msg__WpntArray__are_equal(const f1tenth_icra_race_msgs__msg__WpntArray * lhs, const f1tenth_icra_race_msgs__msg__WpntArray * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__are_equal(
      &(lhs->header), &(rhs->header)))
  {
    return false;
  }
  // wpnts
  if (!f1tenth_icra_race_msgs__msg__Wpnt__Sequence__are_equal(
      &(lhs->wpnts), &(rhs->wpnts)))
  {
    return false;
  }
  return true;
}

bool
f1tenth_icra_race_msgs__msg__WpntArray__copy(
  const f1tenth_icra_race_msgs__msg__WpntArray * input,
  f1tenth_icra_race_msgs__msg__WpntArray * output)
{
  if (!input || !output) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__copy(
      &(input->header), &(output->header)))
  {
    return false;
  }
  // wpnts
  if (!f1tenth_icra_race_msgs__msg__Wpnt__Sequence__copy(
      &(input->wpnts), &(output->wpnts)))
  {
    return false;
  }
  return true;
}

f1tenth_icra_race_msgs__msg__WpntArray *
f1tenth_icra_race_msgs__msg__WpntArray__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  f1tenth_icra_race_msgs__msg__WpntArray * msg = (f1tenth_icra_race_msgs__msg__WpntArray *)allocator.allocate(sizeof(f1tenth_icra_race_msgs__msg__WpntArray), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(f1tenth_icra_race_msgs__msg__WpntArray));
  bool success = f1tenth_icra_race_msgs__msg__WpntArray__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
f1tenth_icra_race_msgs__msg__WpntArray__destroy(f1tenth_icra_race_msgs__msg__WpntArray * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    f1tenth_icra_race_msgs__msg__WpntArray__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
f1tenth_icra_race_msgs__msg__WpntArray__Sequence__init(f1tenth_icra_race_msgs__msg__WpntArray__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  f1tenth_icra_race_msgs__msg__WpntArray * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(f1tenth_icra_race_msgs__msg__WpntArray)) {
      return false;
    }
    data = (f1tenth_icra_race_msgs__msg__WpntArray *)allocator.zero_allocate(size, sizeof(f1tenth_icra_race_msgs__msg__WpntArray), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = f1tenth_icra_race_msgs__msg__WpntArray__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        f1tenth_icra_race_msgs__msg__WpntArray__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
f1tenth_icra_race_msgs__msg__WpntArray__Sequence__fini(f1tenth_icra_race_msgs__msg__WpntArray__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      f1tenth_icra_race_msgs__msg__WpntArray__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

f1tenth_icra_race_msgs__msg__WpntArray__Sequence *
f1tenth_icra_race_msgs__msg__WpntArray__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  f1tenth_icra_race_msgs__msg__WpntArray__Sequence * array = (f1tenth_icra_race_msgs__msg__WpntArray__Sequence *)allocator.allocate(sizeof(f1tenth_icra_race_msgs__msg__WpntArray__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = f1tenth_icra_race_msgs__msg__WpntArray__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
f1tenth_icra_race_msgs__msg__WpntArray__Sequence__destroy(f1tenth_icra_race_msgs__msg__WpntArray__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    f1tenth_icra_race_msgs__msg__WpntArray__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
f1tenth_icra_race_msgs__msg__WpntArray__Sequence__are_equal(const f1tenth_icra_race_msgs__msg__WpntArray__Sequence * lhs, const f1tenth_icra_race_msgs__msg__WpntArray__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!f1tenth_icra_race_msgs__msg__WpntArray__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
f1tenth_icra_race_msgs__msg__WpntArray__Sequence__copy(
  const f1tenth_icra_race_msgs__msg__WpntArray__Sequence * input,
  f1tenth_icra_race_msgs__msg__WpntArray__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(f1tenth_icra_race_msgs__msg__WpntArray)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(f1tenth_icra_race_msgs__msg__WpntArray);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    f1tenth_icra_race_msgs__msg__WpntArray * data =
      (f1tenth_icra_race_msgs__msg__WpntArray *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!f1tenth_icra_race_msgs__msg__WpntArray__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          f1tenth_icra_race_msgs__msg__WpntArray__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!f1tenth_icra_race_msgs__msg__WpntArray__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
