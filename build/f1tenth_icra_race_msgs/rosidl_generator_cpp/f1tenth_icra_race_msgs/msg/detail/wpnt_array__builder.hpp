// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from f1tenth_icra_race_msgs:msg/WpntArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/wpnt_array.hpp"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__WPNT_ARRAY__BUILDER_HPP_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__WPNT_ARRAY__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "f1tenth_icra_race_msgs/msg/detail/wpnt_array__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace f1tenth_icra_race_msgs
{

namespace msg
{

namespace builder
{

class Init_WpntArray_wpnts
{
public:
  explicit Init_WpntArray_wpnts(::f1tenth_icra_race_msgs::msg::WpntArray & msg)
  : msg_(msg)
  {}
  ::f1tenth_icra_race_msgs::msg::WpntArray wpnts(::f1tenth_icra_race_msgs::msg::WpntArray::_wpnts_type arg)
  {
    msg_.wpnts = std::move(arg);
    return std::move(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::WpntArray msg_;
};

class Init_WpntArray_header
{
public:
  Init_WpntArray_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_WpntArray_wpnts header(::f1tenth_icra_race_msgs::msg::WpntArray::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_WpntArray_wpnts(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::WpntArray msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::f1tenth_icra_race_msgs::msg::WpntArray>()
{
  return f1tenth_icra_race_msgs::msg::builder::Init_WpntArray_header();
}

}  // namespace f1tenth_icra_race_msgs

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__WPNT_ARRAY__BUILDER_HPP_
