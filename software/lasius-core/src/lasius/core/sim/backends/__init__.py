"""
Physics Engine Backends (`lasius.core.sim.backends`).

Provides a unified `PhysicsBackend` abstraction allowing `LasiusGymEnv` and
simulation scripts to run identically on PyBullet or MuJoCo CPU (and preparing
the MJCF pipeline for future MuJoCo MJX GPU scaling).
"""

from .base import BasePoseVel, PhysicsBackend
from .mujoco_backend import MuJoCoBackend
from .pybullet_backend import PyBulletBackend

__all__ = [
    "BasePoseVel",
    "MuJoCoBackend",
    "PhysicsBackend",
    "PyBulletBackend",
]
