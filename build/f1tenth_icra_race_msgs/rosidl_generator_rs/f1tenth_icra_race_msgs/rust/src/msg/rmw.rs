#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "f1tenth_icra_race_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__ObstacleArray() -> *const std::ffi::c_void;
}

#[link(name = "f1tenth_icra_race_msgs__rosidl_generator_c")]
extern "C" {
    fn f1tenth_icra_race_msgs__msg__ObstacleArray__init(msg: *mut ObstacleArray) -> bool;
    fn f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ObstacleArray>, size: usize) -> bool;
    fn f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ObstacleArray>);
    fn f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ObstacleArray>, out_seq: *mut rosidl_runtime_rs::Sequence<ObstacleArray>) -> bool;
}

// Corresponds to f1tenth_icra_race_msgs__msg__ObstacleArray
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ObstacleArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub obstacles: rosidl_runtime_rs::Sequence<super::super::msg::rmw::ObstacleMsg>,

}



impl Default for ObstacleArray {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !f1tenth_icra_race_msgs__msg__ObstacleArray__init(&mut msg as *mut _) {
        panic!("Call to f1tenth_icra_race_msgs__msg__ObstacleArray__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ObstacleArray {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__ObstacleArray__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ObstacleArray {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ObstacleArray where Self: Sized {
  const TYPE_NAME: &'static str = "f1tenth_icra_race_msgs/msg/ObstacleArray";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__ObstacleArray() }
  }
}


#[link(name = "f1tenth_icra_race_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__ObstacleMsg() -> *const std::ffi::c_void;
}

#[link(name = "f1tenth_icra_race_msgs__rosidl_generator_c")]
extern "C" {
    fn f1tenth_icra_race_msgs__msg__ObstacleMsg__init(msg: *mut ObstacleMsg) -> bool;
    fn f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ObstacleMsg>, size: usize) -> bool;
    fn f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ObstacleMsg>);
    fn f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ObstacleMsg>, out_seq: *mut rosidl_runtime_rs::Sequence<ObstacleMsg>) -> bool;
}

// Corresponds to f1tenth_icra_race_msgs__msg__ObstacleMsg
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ObstacleMsg {

    // This member is not documented.
    #[allow(missing_docs)]
    pub id: i32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub s_start: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub s_end: f64,

    /// defined as right bound of the obstacle
    pub d_right: f64,

    /// defined as left bound of the obstacle
    pub d_left: f64,

    /// used by the frenet planner to choose points through which we want to go
    pub is_actually_a_gap: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub s_center: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub d_center: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub size: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub vs: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub vd: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub is_static: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub is_visible: bool,

}



impl Default for ObstacleMsg {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !f1tenth_icra_race_msgs__msg__ObstacleMsg__init(&mut msg as *mut _) {
        panic!("Call to f1tenth_icra_race_msgs__msg__ObstacleMsg__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ObstacleMsg {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__ObstacleMsg__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ObstacleMsg {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ObstacleMsg where Self: Sized {
  const TYPE_NAME: &'static str = "f1tenth_icra_race_msgs/msg/ObstacleMsg";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__ObstacleMsg() }
  }
}


#[link(name = "f1tenth_icra_race_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__OTWpntArray() -> *const std::ffi::c_void;
}

#[link(name = "f1tenth_icra_race_msgs__rosidl_generator_c")]
extern "C" {
    fn f1tenth_icra_race_msgs__msg__OTWpntArray__init(msg: *mut OTWpntArray) -> bool;
    fn f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<OTWpntArray>, size: usize) -> bool;
    fn f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<OTWpntArray>);
    fn f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<OTWpntArray>, out_seq: *mut rosidl_runtime_rs::Sequence<OTWpntArray>) -> bool;
}

// Corresponds to f1tenth_icra_race_msgs__msg__OTWpntArray
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct OTWpntArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub last_switch_time: builtin_interfaces::msg::rmw::Time,


    // This member is not documented.
    #[allow(missing_docs)]
    pub side_switch: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ot_side: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ot_line: rosidl_runtime_rs::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub wpnts: rosidl_runtime_rs::Sequence<super::super::msg::rmw::Wpnt>,

}



impl Default for OTWpntArray {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !f1tenth_icra_race_msgs__msg__OTWpntArray__init(&mut msg as *mut _) {
        panic!("Call to f1tenth_icra_race_msgs__msg__OTWpntArray__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for OTWpntArray {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__OTWpntArray__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for OTWpntArray {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for OTWpntArray where Self: Sized {
  const TYPE_NAME: &'static str = "f1tenth_icra_race_msgs/msg/OTWpntArray";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__OTWpntArray() }
  }
}


#[link(name = "f1tenth_icra_race_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__Wpnt() -> *const std::ffi::c_void;
}

#[link(name = "f1tenth_icra_race_msgs__rosidl_generator_c")]
extern "C" {
    fn f1tenth_icra_race_msgs__msg__Wpnt__init(msg: *mut Wpnt) -> bool;
    fn f1tenth_icra_race_msgs__msg__Wpnt__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<Wpnt>, size: usize) -> bool;
    fn f1tenth_icra_race_msgs__msg__Wpnt__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<Wpnt>);
    fn f1tenth_icra_race_msgs__msg__Wpnt__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<Wpnt>, out_seq: *mut rosidl_runtime_rs::Sequence<Wpnt>) -> bool;
}

// Corresponds to f1tenth_icra_race_msgs__msg__Wpnt
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct Wpnt {

    // This member is not documented.
    #[allow(missing_docs)]
    pub id: i32,

    /// frenet coordinates
    pub s_m: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub d_m: f64,

    /// map coordinates
    pub x_m: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub y_m: f64,

    /// track bound distance
    pub d_right: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub d_left: f64,

    /// track information
    pub psi_rad: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub kappa_radpm: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub vx_mps: f64,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ax_mps2: f64,

}



impl Default for Wpnt {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !f1tenth_icra_race_msgs__msg__Wpnt__init(&mut msg as *mut _) {
        panic!("Call to f1tenth_icra_race_msgs__msg__Wpnt__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for Wpnt {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__Wpnt__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__Wpnt__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__Wpnt__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for Wpnt {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for Wpnt where Self: Sized {
  const TYPE_NAME: &'static str = "f1tenth_icra_race_msgs/msg/Wpnt";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__Wpnt() }
  }
}


#[link(name = "f1tenth_icra_race_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__WpntArray() -> *const std::ffi::c_void;
}

#[link(name = "f1tenth_icra_race_msgs__rosidl_generator_c")]
extern "C" {
    fn f1tenth_icra_race_msgs__msg__WpntArray__init(msg: *mut WpntArray) -> bool;
    fn f1tenth_icra_race_msgs__msg__WpntArray__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<WpntArray>, size: usize) -> bool;
    fn f1tenth_icra_race_msgs__msg__WpntArray__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<WpntArray>);
    fn f1tenth_icra_race_msgs__msg__WpntArray__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<WpntArray>, out_seq: *mut rosidl_runtime_rs::Sequence<WpntArray>) -> bool;
}

// Corresponds to f1tenth_icra_race_msgs__msg__WpntArray
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct WpntArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub wpnts: rosidl_runtime_rs::Sequence<super::super::msg::rmw::Wpnt>,

}



impl Default for WpntArray {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !f1tenth_icra_race_msgs__msg__WpntArray__init(&mut msg as *mut _) {
        panic!("Call to f1tenth_icra_race_msgs__msg__WpntArray__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for WpntArray {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__WpntArray__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__WpntArray__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { f1tenth_icra_race_msgs__msg__WpntArray__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for WpntArray {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for WpntArray where Self: Sized {
  const TYPE_NAME: &'static str = "f1tenth_icra_race_msgs/msg/WpntArray";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__f1tenth_icra_race_msgs__msg__WpntArray() }
  }
}


