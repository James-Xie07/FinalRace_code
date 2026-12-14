#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to f1tenth_icra_race_msgs__msg__ObstacleArray

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ObstacleArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub obstacles: Vec<super::msg::ObstacleMsg>,

}



impl Default for ObstacleArray {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ObstacleArray::default())
  }
}

impl rosidl_runtime_rs::Message for ObstacleArray {
  type RmwMsg = super::msg::rmw::ObstacleArray;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        obstacles: msg.obstacles
          .into_iter()
          .map(|elem| super::msg::ObstacleMsg::into_rmw_message(std::borrow::Cow::Owned(elem)).into_owned())
          .collect(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        obstacles: msg.obstacles
          .iter()
          .map(|elem| super::msg::ObstacleMsg::into_rmw_message(std::borrow::Cow::Borrowed(elem)).into_owned())
          .collect(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      obstacles: msg.obstacles
          .into_iter()
          .map(super::msg::ObstacleMsg::from_rmw_message)
          .collect(),
    }
  }
}


// Corresponds to f1tenth_icra_race_msgs__msg__ObstacleMsg

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ObstacleMsg::default())
  }
}

impl rosidl_runtime_rs::Message for ObstacleMsg {
  type RmwMsg = super::msg::rmw::ObstacleMsg;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        id: msg.id,
        s_start: msg.s_start,
        s_end: msg.s_end,
        d_right: msg.d_right,
        d_left: msg.d_left,
        is_actually_a_gap: msg.is_actually_a_gap,
        s_center: msg.s_center,
        d_center: msg.d_center,
        size: msg.size,
        vs: msg.vs,
        vd: msg.vd,
        is_static: msg.is_static,
        is_visible: msg.is_visible,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      id: msg.id,
      s_start: msg.s_start,
      s_end: msg.s_end,
      d_right: msg.d_right,
      d_left: msg.d_left,
      is_actually_a_gap: msg.is_actually_a_gap,
      s_center: msg.s_center,
      d_center: msg.d_center,
      size: msg.size,
      vs: msg.vs,
      vd: msg.vd,
      is_static: msg.is_static,
      is_visible: msg.is_visible,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      id: msg.id,
      s_start: msg.s_start,
      s_end: msg.s_end,
      d_right: msg.d_right,
      d_left: msg.d_left,
      is_actually_a_gap: msg.is_actually_a_gap,
      s_center: msg.s_center,
      d_center: msg.d_center,
      size: msg.size,
      vs: msg.vs,
      vd: msg.vd,
      is_static: msg.is_static,
      is_visible: msg.is_visible,
    }
  }
}


// Corresponds to f1tenth_icra_race_msgs__msg__OTWpntArray

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct OTWpntArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub last_switch_time: builtin_interfaces::msg::Time,


    // This member is not documented.
    #[allow(missing_docs)]
    pub side_switch: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ot_side: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub ot_line: std::string::String,


    // This member is not documented.
    #[allow(missing_docs)]
    pub wpnts: Vec<super::msg::Wpnt>,

}



impl Default for OTWpntArray {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::OTWpntArray::default())
  }
}

impl rosidl_runtime_rs::Message for OTWpntArray {
  type RmwMsg = super::msg::rmw::OTWpntArray;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        last_switch_time: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Owned(msg.last_switch_time)).into_owned(),
        side_switch: msg.side_switch,
        ot_side: msg.ot_side.as_str().into(),
        ot_line: msg.ot_line.as_str().into(),
        wpnts: msg.wpnts
          .into_iter()
          .map(|elem| super::msg::Wpnt::into_rmw_message(std::borrow::Cow::Owned(elem)).into_owned())
          .collect(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        last_switch_time: builtin_interfaces::msg::Time::into_rmw_message(std::borrow::Cow::Borrowed(&msg.last_switch_time)).into_owned(),
      side_switch: msg.side_switch,
        ot_side: msg.ot_side.as_str().into(),
        ot_line: msg.ot_line.as_str().into(),
        wpnts: msg.wpnts
          .iter()
          .map(|elem| super::msg::Wpnt::into_rmw_message(std::borrow::Cow::Borrowed(elem)).into_owned())
          .collect(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      last_switch_time: builtin_interfaces::msg::Time::from_rmw_message(msg.last_switch_time),
      side_switch: msg.side_switch,
      ot_side: msg.ot_side.to_string(),
      ot_line: msg.ot_line.to_string(),
      wpnts: msg.wpnts
          .into_iter()
          .map(super::msg::Wpnt::from_rmw_message)
          .collect(),
    }
  }
}


// Corresponds to f1tenth_icra_race_msgs__msg__Wpnt

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::Wpnt::default())
  }
}

impl rosidl_runtime_rs::Message for Wpnt {
  type RmwMsg = super::msg::rmw::Wpnt;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        id: msg.id,
        s_m: msg.s_m,
        d_m: msg.d_m,
        x_m: msg.x_m,
        y_m: msg.y_m,
        d_right: msg.d_right,
        d_left: msg.d_left,
        psi_rad: msg.psi_rad,
        kappa_radpm: msg.kappa_radpm,
        vx_mps: msg.vx_mps,
        ax_mps2: msg.ax_mps2,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      id: msg.id,
      s_m: msg.s_m,
      d_m: msg.d_m,
      x_m: msg.x_m,
      y_m: msg.y_m,
      d_right: msg.d_right,
      d_left: msg.d_left,
      psi_rad: msg.psi_rad,
      kappa_radpm: msg.kappa_radpm,
      vx_mps: msg.vx_mps,
      ax_mps2: msg.ax_mps2,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      id: msg.id,
      s_m: msg.s_m,
      d_m: msg.d_m,
      x_m: msg.x_m,
      y_m: msg.y_m,
      d_right: msg.d_right,
      d_left: msg.d_left,
      psi_rad: msg.psi_rad,
      kappa_radpm: msg.kappa_radpm,
      vx_mps: msg.vx_mps,
      ax_mps2: msg.ax_mps2,
    }
  }
}


// Corresponds to f1tenth_icra_race_msgs__msg__WpntArray

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct WpntArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub wpnts: Vec<super::msg::Wpnt>,

}



impl Default for WpntArray {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::WpntArray::default())
  }
}

impl rosidl_runtime_rs::Message for WpntArray {
  type RmwMsg = super::msg::rmw::WpntArray;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        wpnts: msg.wpnts
          .into_iter()
          .map(|elem| super::msg::Wpnt::into_rmw_message(std::borrow::Cow::Owned(elem)).into_owned())
          .collect(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        wpnts: msg.wpnts
          .iter()
          .map(|elem| super::msg::Wpnt::into_rmw_message(std::borrow::Cow::Borrowed(elem)).into_owned())
          .collect(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      wpnts: msg.wpnts
          .into_iter()
          .map(super::msg::Wpnt::from_rmw_message)
          .collect(),
    }
  }
}


