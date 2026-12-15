import os
from importlib import import_module

import numpy as np
from transforms3d.euler import quat2euler


def euler_from_quaternion(q):
    """Convert a ROS quaternion (x, y, z, w) to roll, pitch and yaw."""
    x, y, z, w = q
    return quat2euler((w, x, y, z))


def column_numbers_for_waypoints():
    """
    Returns the column numbers for the waypoints.
    """
    return {
        "x_ref_m": 0,
        "y_ref_m": 1,
        "width_right_m": 2,
        "width_left_m": 3,
        "s_racetraj_m": 5,
        "psi_racetraj_rad": 4,
        "kappa_racetraj_radpm": 6,
        "vx_racetraj_mps": 7,
    }

def convert_psi(psi):
    """
    Converts the psi angle to the range [-pi, pi].
    """
    new_psi = psi + np.pi / 2

    # Bring the angle to the range [-pi, pi] in a vectorized way
    new_psi[new_psi > np.pi] -= 2 * np.pi

    return new_psi

def find_closest_index(sorted_arr, val):
    """
    Find the index of the closest value in a sorted array.
    Args:
        sorted_arr: Sorted array.
        val: Value to find.
    Returns:
        Index of the closest value.
    """
    idx = np.searchsorted(sorted_arr, val)
    if idx == 0:
        return 0
    elif idx == len(sorted_arr):
        return len(sorted_arr) - 1
    else:
        left = sorted_arr[idx - 1]
        right = sorted_arr[idx]
        return idx - 1 if abs(val - left) < abs(val - right) else idx


# car_launch sets this per process, including when only params is supplied.
_sectors = import_module('.' + os.environ.get('RACE_SECTORS', 'sectors_levine2_v1'), __package__)
sector_to_track_lengths_dict = _sectors.sector_to_track_lengths_dict
sector_to_velocity_map = _sectors.sector_to_velocity_map
sector_to_lookahead_map = _sectors.sector_to_lookahead_map
