"""Minimal stand-in for ROS tf_transformations (not on PyPI for this platform): quaternions are (x, y, z, w)."""
import numpy as np
from transforms3d.euler import euler2quat, quat2euler


def euler_from_quaternion(q, axes='sxyz'):
    x, y, z, w = q
    return quat2euler((w, x, y, z), axes)


def quaternion_from_euler(ai, aj, ak, axes='sxyz'):
    w, x, y, z = euler2quat(ai, aj, ak, axes)
    return np.array([x, y, z, w])
