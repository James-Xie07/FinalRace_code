// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from f1tenth_icra_race_msgs:msg/ObstacleMsg.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "f1tenth_icra_race_msgs/msg/obstacle_msg.hpp"


#ifndef F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_MSG__BUILDER_HPP_
#define F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_MSG__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "f1tenth_icra_race_msgs/msg/detail/obstacle_msg__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace f1tenth_icra_race_msgs
{

namespace msg
{

namespace builder
{

class Init_ObstacleMsg_is_visible
{
public:
  explicit Init_ObstacleMsg_is_visible(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg is_visible(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_is_visible_type arg)
  {
    msg_.is_visible = std::move(arg);
    return std::move(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_is_static
{
public:
  explicit Init_ObstacleMsg_is_static(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_is_visible is_static(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_is_static_type arg)
  {
    msg_.is_static = std::move(arg);
    return Init_ObstacleMsg_is_visible(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_vd
{
public:
  explicit Init_ObstacleMsg_vd(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_is_static vd(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_vd_type arg)
  {
    msg_.vd = std::move(arg);
    return Init_ObstacleMsg_is_static(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_vs
{
public:
  explicit Init_ObstacleMsg_vs(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_vd vs(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_vs_type arg)
  {
    msg_.vs = std::move(arg);
    return Init_ObstacleMsg_vd(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_size
{
public:
  explicit Init_ObstacleMsg_size(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_vs size(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_size_type arg)
  {
    msg_.size = std::move(arg);
    return Init_ObstacleMsg_vs(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_d_center
{
public:
  explicit Init_ObstacleMsg_d_center(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_size d_center(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_d_center_type arg)
  {
    msg_.d_center = std::move(arg);
    return Init_ObstacleMsg_size(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_s_center
{
public:
  explicit Init_ObstacleMsg_s_center(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_d_center s_center(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_s_center_type arg)
  {
    msg_.s_center = std::move(arg);
    return Init_ObstacleMsg_d_center(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_is_actually_a_gap
{
public:
  explicit Init_ObstacleMsg_is_actually_a_gap(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_s_center is_actually_a_gap(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_is_actually_a_gap_type arg)
  {
    msg_.is_actually_a_gap = std::move(arg);
    return Init_ObstacleMsg_s_center(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_d_left
{
public:
  explicit Init_ObstacleMsg_d_left(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_is_actually_a_gap d_left(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_d_left_type arg)
  {
    msg_.d_left = std::move(arg);
    return Init_ObstacleMsg_is_actually_a_gap(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_d_right
{
public:
  explicit Init_ObstacleMsg_d_right(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_d_left d_right(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_d_right_type arg)
  {
    msg_.d_right = std::move(arg);
    return Init_ObstacleMsg_d_left(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_s_end
{
public:
  explicit Init_ObstacleMsg_s_end(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_d_right s_end(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_s_end_type arg)
  {
    msg_.s_end = std::move(arg);
    return Init_ObstacleMsg_d_right(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_s_start
{
public:
  explicit Init_ObstacleMsg_s_start(::f1tenth_icra_race_msgs::msg::ObstacleMsg & msg)
  : msg_(msg)
  {}
  Init_ObstacleMsg_s_end s_start(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_s_start_type arg)
  {
    msg_.s_start = std::move(arg);
    return Init_ObstacleMsg_s_end(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

class Init_ObstacleMsg_id
{
public:
  Init_ObstacleMsg_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ObstacleMsg_s_start id(::f1tenth_icra_race_msgs::msg::ObstacleMsg::_id_type arg)
  {
    msg_.id = std::move(arg);
    return Init_ObstacleMsg_s_start(msg_);
  }

private:
  ::f1tenth_icra_race_msgs::msg::ObstacleMsg msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::f1tenth_icra_race_msgs::msg::ObstacleMsg>()
{
  return f1tenth_icra_race_msgs::msg::builder::Init_ObstacleMsg_id();
}

}  // namespace f1tenth_icra_race_msgs

#endif  // F1TENTH_ICRA_RACE_MSGS__MSG__DETAIL__OBSTACLE_MSG__BUILDER_HPP_
