// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/obstacle_array.hpp"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_ARRAY__TRAITS_HPP_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_ARRAY__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "f1tenth_icra_race_msgs/msg/detail/obstacle_array__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__traits.hpp"
// Member 'obstacles'
#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__traits.hpp"

namespace f1tenth_icra_race_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const ObstacleArray & msg,
  std::ostream & out)
{
  out << "{";
  // member: header
  {
    out << "header: ";
    to_flow_style_yaml(msg.header, out);
    out << ", ";
  }

  // member: obstacles
  {
    if (msg.obstacles.size() == 0) {
      out << "obstacles: []";
    } else {
      out << "obstacles: [";
      size_t pending_items = msg.obstacles.size();
      for (auto item : msg.obstacles) {
        to_flow_style_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ObstacleArray & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: header
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "header:\n";
    to_block_style_yaml(msg.header, out, indentation + 2);
  }

  // member: obstacles
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.obstacles.size() == 0) {
      out << "obstacles: []\n";
    } else {
      out << "obstacles:\n";
      for (auto item : msg.obstacles) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "-\n";
        to_block_style_yaml(item, out, indentation + 2);
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ObstacleArray & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace f1tenth_icra_race_msgs

namespace rosidl_generator_traits
{

[[deprecated("use f1tenth_icra_race_msgs::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const f1tenth_icra_race_msgs::msg::ObstacleArray & msg,
  std::ostream & out, size_t indentation = 0)
{
  f1tenth_icra_race_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use f1tenth_icra_race_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const f1tenth_icra_race_msgs::msg::ObstacleArray & msg)
{
  return f1tenth_icra_race_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<f1tenth_icra_race_msgs::msg::ObstacleArray>()
{
  return "f1tenth_icra_race_msgs::msg::ObstacleArray";
}

template<>
inline const char * name<f1tenth_icra_race_msgs::msg::ObstacleArray>()
{
  return "f1tenth_icra_race_msgs/msg/ObstacleArray";
}

template<>
struct has_fixed_size<f1tenth_icra_race_msgs::msg::ObstacleArray>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<f1tenth_icra_race_msgs::msg::ObstacleArray>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<f1tenth_icra_race_msgs::msg::ObstacleArray>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_ARRAY__TRAITS_HPP_
