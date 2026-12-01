"""
Abstract Physics Backend Interface (`lasius.core.sim.backends.base`).

All coordinates follow a strict shared convention so policies trained on one
engine evaluate identically on the other (Sim-to-Sim parity):
- `pos_com`: World-frame position of `base_link`'s center of mass `(3,)` in meters.
- `rot_matrix`: 3x3 body-to-world rotation matrix (`v_world = R @ v_body`).
- `rpy`: Roll, Pitch, Yaw Euler angles `(3,)` in radians (ZYX intrinsic / XYZ extrinsic).
- `lin_vel_world`, `ang_vel_world`: Linear (m/s) and angular (rad/s) velocity of
  `base_link` CoM expressed in world frame `(3,)`.
- Joint angles & velocities: Canonical 18-DOF ordering (`LF, LM, LR, RF, RM, RR` × `[coxa, femur, tibia]`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

import numpy as np

from lasius.core.sim.terrain import TerrainType


@dataclass(frozen=True)
class BasePoseVel:
    """World-frame pose and velocity snapshot of `base_link` CoM."""
    pos_com: np.ndarray        # (3,) float64 [m]
    rot_matrix: np.ndarray     # (3, 3) float64
    rpy: np.ndarray            # (3,) float64 [rad]
    lin_vel_world: np.ndarray  # (3,) float64 [m/s]
    ang_vel_world: np.ndarray  # (3,) float64 [rad/s]


class PhysicsBackend(ABC):
    """Engine-agnostic rigid-body physics interface for `LasiusGymEnv`."""

    engine_name: str = "abstract"
    joint_indices: Dict[str, int]
    foot_link_indices: List[int]

    @property
    @abstractmethod
    def active_terrain_mode(self) -> TerrainType:
        """Returns the concrete terrain sub-mode active for the current episode."""

    @abstractmethod
    def reset_terrain(
        self,
        difficulty: float,
        rng: np.random.Generator,
        lateral_friction: float,
    ) -> TerrainType:
        """Regenerates terrain elevation and friction for a new episode."""

    @abstractmethod
    def get_terrain_height(self, x: float, y: float) -> float:
        """Returns bilinearly interpolated terrain Z elevation [m] at world (x, y)."""

    @abstractmethod
    def get_terrain_local_max_height(
        self, x: float, y: float, radius_m: float = 0.22
    ) -> float:
        """Returns max terrain Z [m] around (x, y) within `radius_m` for safe spawns."""

    @abstractmethod
    def apply_domain_randomization(
        self, enabled: bool, rng: np.random.Generator
    ) -> float:
        """Applies (or resets) chassis mass and friction randomization; returns ground friction."""

    @abstractmethod
    def reset_robot(
        self,
        pos_com: Sequence[float],
        yaw_rad: float,
        joint_angles: np.ndarray,
    ) -> None:
        """Places the robot base CoM at `pos_com` with yaw `yaw_rad` and zero velocity."""

    @abstractmethod
    def set_joint_targets(
        self,
        target_angles: np.ndarray,
        max_torques: np.ndarray,
        kp: float,
        kd: float,
    ) -> None:
        """Commands position targets & torque limits to all 18 revolute joints."""

    @abstractmethod
    def step_physics(self) -> None:
        """Advances the physics engine by one physics substep (`physics_dt`)."""

    @abstractmethod
    def get_base_pose_and_vel(self) -> BasePoseVel:
        """Reads current `base_link` CoM pose, rotation matrix, RPY, and world velocities."""

    @abstractmethod
    def get_joint_positions(self) -> np.ndarray:
        """Reads true joint angles `(18,)` in URDF/MJCF radians."""

    @abstractmethod
    def get_joint_velocities(self) -> np.ndarray:
        """Reads true joint angular velocities `(18,)` in rad/s."""

    @abstractmethod
    def get_foot_contacts(self, threshold_n: float = 0.4) -> np.ndarray:
        """Returns binary `{0.0, 1.0}` ground contact flags `(6,)` for the 6 Tarsus feet."""

    @abstractmethod
    def apply_push(self, dv_xy: float, push_dir: float, dw_xy: float) -> None:
        """Applies an external lateral + roll/pitch disturbance velocity impulse."""

    @abstractmethod
    def raycast_belly_tof(
        self,
        pos_com: np.ndarray,
        rot_matrix: np.ndarray,
        max_range: float = 0.30,
    ) -> np.ndarray:
        """Simulates the 3x3 belly VL53L5CX ToF distance grid `(9,)` in meters."""

    @abstractmethod
    def render_rgb(self, width: int = 320, height: int = 320) -> Optional[np.ndarray]:
        """Renders an RGB frame `(height, width, 3)` uint8, or None if unavailable."""

    def sync_viewer(self) -> None:
        """Optional hook to sync interactive GUI viewer after a control step."""

    @abstractmethod
    def close(self) -> None:
        """Releases all engine resources cleanly."""
