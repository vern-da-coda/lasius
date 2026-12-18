"""
Lasius Hexapod v2 Sim-to-Real Gymnasium Environment (`LasiusGymEnv`).

Purpose & Role:
    Standard Gymnasium environment supporting interchangeable **PyBullet** and
    **MuJoCo** rigid-body physics backends (`engine="pybullet" | "mujoco"`) for
    training and cross-engine Sim-to-Sim verification of adaptive locomotion
    policies (PPO / SAC) on the 18-DOF Lasius v2 Hexapod (`body_assembly.FCStd`).

    Engineered for zero-cheat Sim-to-Real transfer:
    - Realistic Reely NR-645 MG BB servo actuator dynamics (tau = 75 ms lag,
      350 deg/s slew limit, ~1.1 N·m stall torque, collision-verified soft limits)
    - Purely real-sensor-faithful proprioceptive observation space (71 dims):
      * BNO085 IMU: projected gravity vector (3) + base angular velocity (3)
      * ADS1115 Servo Potentiometers: joint offsets (18) + finite-diff velocities (18)
      * Tarsus Foot Microswitches (A3): binary ground contacts (6)
      * OmniGait Cycle Phase: [sin(2πφ), cos(2πφ)] (2)
      * Velocity Commands: [cmd_vx, cmd_vy, cmd_wz] (3)
      * Previous Action: a_{t-1} (18)
      (Optional +9 dims for 3x3 belly VL53L5CX ToF grid when `use_tof_grid=True`)
    - Procedural uneven terrain generator (flat, rough, slopes, steps, mixed)
      with relative belly-clearance tracking and curriculum difficulty [0.0, 1.0]
    - Domain randomization (friction, mass, servo dynamics, sensor noise) and
      lateral push perturbations.

Action Space (18 dims):
    Continuous Box([-1.0, 1.0], shape=(18,)) representing scaled residual joint
    offsets (Residual mode, default: ±11.5 deg on top of 50 Hz OmniGait) or
    direct joint angle offsets relative to neutral stance (Direct mode: ±22.9 deg).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import gymnasium as gym
from gymnasium import spaces
import numpy as np

from lasius.core.motion.gait import GaitType, LegIdentifier, OmniGait
from lasius.core.motion.kinematics import calculate_leg_ik
from lasius.core.sim.actuator import ActuatorConfig, ServoActuatorModel
from lasius.core.sim.backends import (
    BasePoseVel,
    MuJoCoBackend,
    PhysicsBackend,
    PyBulletBackend,
)
from lasius.core.sim.terrain import TerrainType


def _find_repo_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / ".git").is_dir() or (parent / "hardware" / "mechanics").is_dir():
            return parent
    return current.parents[6]


DEFAULT_URDF_PATH = (
    _find_repo_root() / "hardware" / "mechanics" / "export" / "urdf" / "lasius.urdf"
)
DEFAULT_MJCF_PATH = (
    _find_repo_root() / "hardware" / "mechanics" / "export" / "mujoco" / "lasius.xml"
)

# Canonical leg ordering (6 legs, 18 revolute joints)
LEG_ORDER: List[Tuple[LegIdentifier, str, str]] = [
    (LegIdentifier.LEFT_FRONT, "left_front", "lf"),
    (LegIdentifier.LEFT_MIDDLE, "left_middle", "lm"),
    (LegIdentifier.LEFT_REAR, "left_rear", "lr"),
    (LegIdentifier.RIGHT_FRONT, "right_front", "rf"),
    (LegIdentifier.RIGHT_MIDDLE, "right_middle", "rm"),
    (LegIdentifier.RIGHT_REAR, "right_rear", "rr"),
]

JOINT_NAMES: List[str] = []
for _, _prefix, _ in LEG_ORDER:
    JOINT_NAMES.extend([f"{_prefix}_coxa", f"{_prefix}_femur", f"{_prefix}_tibia"])

FOOT_LINK_NAMES: List[str] = [f"link_{_short}_foot" for _, _, _short in LEG_ORDER]

# Calibrated kinematic velocity limits for v2 OmniGait (step_length=40 mm, gait_speed=1.0)
MAX_CMD_VX = 0.08   # m/s (+X forward)
MAX_CMD_VY = 0.07   # m/s (+Y left)
MAX_CMD_WZ = 0.28   # rad/s (+Z CCW yaw)

# Nominal standing height of base_link CoM above local ground (v2 bionic ant stance)
TARGET_CLEARANCE_M = 0.093
DROP_TERMINATION_CLEARANCE_M = 0.040
TILT_TERMINATION_RAD = 0.65  # ~37.2 deg


class LasiusGymEnv(gym.Env):
    """
    Sim-to-Real Gymnasium Environment for Lasius v2 Hexapod Locomotion.

    Supports `engine="pybullet"` (default) and `engine="mujoco"` with identical
    observation/action spaces, actuator dynamics, procedural terrains, and rewards.
    """

    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 50}

    def __init__(
        self,
        urdf_path: Optional[str | Path] = None,
        mjcf_path: Optional[str | Path] = None,
        engine: str = "pybullet",
        render_mode: Optional[str] = None,
        action_mode: str = "residual",
        control_freq: float = 50.0,
        physics_freq: float = 250.0,
        max_episode_steps: int = 1000,
        residual_joint_limit: float = 0.20,  # ~11.5 deg max additive offset
        lateral_friction: float = 1.2,
        fixed_command: Optional[Tuple[float, float, float]] = None,
        terrain_type: TerrainType | str = TerrainType.FLAT,
        terrain_difficulty: float = 0.0,
        realistic_servos: bool = True,
        domain_randomization: bool = False,
        enable_pushes: bool = False,
        use_tof_grid: bool = False,
        actuator_config: Optional[ActuatorConfig] = None,
        resample_command_steps: int = 250,
        step_height_mm: float = 30.0,
    ):
        super().__init__()

        engine_norm = engine.strip().lower()
        if engine_norm not in ("pybullet", "mujoco"):
            raise ValueError(
                f"Unsupported physics engine: '{engine}'. Expected 'pybullet' or 'mujoco'."
            )
        if action_mode not in ("residual", "direct"):
            raise ValueError(
                f"Invalid action_mode: '{action_mode}'. Expected 'residual' or 'direct'."
            )

        self.engine = engine_norm
        self.urdf_path = str(urdf_path or DEFAULT_URDF_PATH)
        self.mjcf_path = str(mjcf_path or DEFAULT_MJCF_PATH)
        self.action_mode = action_mode
        self.render_mode = render_mode
        self.control_freq = float(control_freq)
        self.physics_freq = float(physics_freq)
        self.dt = 1.0 / self.control_freq
        self.physics_dt = 1.0 / self.physics_freq
        self.substeps = max(1, int(round(self.physics_freq / self.control_freq)))
        self.max_episode_steps = int(max_episode_steps)
        self.residual_joint_limit = float(residual_joint_limit)
        self.lateral_friction = float(lateral_friction)
        self.fixed_command = fixed_command

        self.terrain_type = (
            TerrainType(terrain_type)
            if isinstance(terrain_type, str)
            else terrain_type
        )
        self.terrain_difficulty = float(np.clip(terrain_difficulty, 0.0, 1.0))
        self.realistic_servos = bool(realistic_servos)
        self.domain_randomization = bool(domain_randomization)
        self.enable_pushes = bool(enable_pushes)
        self.use_tof_grid = bool(use_tof_grid)
        self.resample_command_steps = int(resample_command_steps)
        self.step_height_mm = float(step_height_mm)

        # Step count & episode tracking
        self.step_count = 0
        self.prev_action = np.zeros(18, dtype=np.float32)
        self.current_cmd = np.zeros(3, dtype=np.float32)  # [vx, vy, wz]
        self._next_push_step = 0
        self.nominal_standing_angles = np.zeros(18, dtype=np.float32)

        # Actuator model (Reely NR-645 MG BB)
        self.actuator = ServoActuatorModel(
            joint_names=JOINT_NAMES,
            config=actuator_config,
            realistic_dynamics=self.realistic_servos,
        )

        # Gait Engine (v2 bionic ant stance defaults)
        self.gait = OmniGait(
            gait_type=GaitType.TRIPOD,
            walk_x=0.0,
            walk_y=0.0,
            step_length=40.0,
            step_height=self.step_height_mm,
            gait_speed=1.0,
            smooth_transitions=True,
        )

        # Observation Space:
        # [proj_gravity(3), ang_vel_base(3), q_diff(18), q_dot_est(18),
        #  foot_contacts(6), gait_phase(2), cmd(3), prev_action(18)] = 71 dims
        # Optional +9 dims for 3x3 belly VL53L5CX ToF distance grid
        obs_dim = 3 + 3 + 18 + 18 + 6 + 2 + 3 + 18 + (9 if self.use_tof_grid else 0)
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(obs_dim,), dtype=np.float32
        )

        # Action Space: 18 continuous outputs in [-1.0, 1.0]
        self.action_space = spaces.Box(
            low=-1.0, high=1.0, shape=(18,), dtype=np.float32
        )

        # Instantiate selected physics backend
        self.backend: PhysicsBackend = self._create_backend()
        self.joint_indices = self.backend.joint_indices
        self.foot_link_indices = self.backend.foot_link_indices
        self.terrain = getattr(self.backend, "terrain", None)

        self._compute_standing_posture()

    def _create_backend(self) -> PhysicsBackend:
        if self.engine == "mujoco":
            return MuJoCoBackend(
                model_path=self.mjcf_path,
                joint_names=JOINT_NAMES,
                foot_link_names=FOOT_LINK_NAMES,
                physics_dt=self.physics_dt,
                terrain_type=self.terrain_type,
                lateral_friction=self.lateral_friction,
                render_mode=self.render_mode,
            )
        return PyBulletBackend(
            model_path=self.urdf_path,
            joint_names=JOINT_NAMES,
            foot_link_names=FOOT_LINK_NAMES,
            physics_dt=self.physics_dt,
            terrain_type=self.terrain_type,
            lateral_friction=self.lateral_friction,
            render_mode=self.render_mode,
        )

    @property
    def client_id(self) -> int:
        """PyBullet physics client ID (returns -1 when running on MuJoCo)."""
        return getattr(self.backend, "client_id", -1)

    @property
    def robot_id(self) -> int:
        """PyBullet robot body ID (returns -1 when running on MuJoCo)."""
        return getattr(self.backend, "robot_id", -1)

    def set_difficulty(self, difficulty: float) -> float:
        """
        Updates the curriculum difficulty scalar in `[0.0, 1.0]` for subsequent episodes.
        Designed for `VecEnv.env_method("set_difficulty", value)`.
        """
        self.terrain_difficulty = float(np.clip(difficulty, 0.0, 1.0))
        return self.terrain_difficulty

    def _compute_standing_posture(self) -> None:
        """Computes reference URDF/MJCF joint angles for neutral v2 bionic ant stance."""
        self.gait.set_velocity(0.0, 0.0, 0.0, immediate=True)
        coords = self.gait.tick()
        self.nominal_standing_angles = self._coords_to_urdf_angles(coords)

    @staticmethod
    def _coords_to_urdf_angles(
        coords: Dict[LegIdentifier, Tuple[float, float, float]],
    ) -> np.ndarray:
        """Converts leg-frame Cartesian foot targets (mm) to 18 URDF/MJCF radians."""
        angles = np.zeros(18, dtype=np.float32)
        idx = 0
        for leg_id, _, _ in LEG_ORDER:
            x, y, z = coords[leg_id]
            c_deg, f_deg, t_deg = calculate_leg_ik(
                x, y, z, coxa_len=56.5, femur_len=100.0, tibia_len=152.6
            )
            angles[idx] = math.radians(-c_deg)
            angles[idx + 1] = math.radians(-f_deg)
            angles[idx + 2] = math.radians(t_deg + 90.0)
            idx += 3
        return angles

    def _sample_command(self, immediate: bool = False) -> None:
        """Samples or applies the target velocity command [vx, vy, wz] and configures OmniGait."""
        if self.fixed_command is not None:
            self.current_cmd = np.array(self.fixed_command, dtype=np.float32)
        else:
            # 10% standing balance / disturbance rejection episodes
            if float(self.np_random.random()) < 0.10:
                self.current_cmd = np.zeros(3, dtype=np.float32)
            else:
                self.current_cmd = np.array(
                    [
                        self.np_random.uniform(-0.04, MAX_CMD_VX),
                        self.np_random.uniform(-0.045, 0.045),
                        self.np_random.uniform(-0.22, 0.22),
                    ],
                    dtype=np.float32,
                )

        # Calibrated sign-consistent mapping to OmniGait:
        #   URDF/MJCF +X forward -> OmniGait +walk_y
        #   URDF/MJCF +Y left    -> OmniGait -walk_x (OmniGait +walk_x strafes right!)
        #   URDF/MJCF +Z CCW yaw -> OmniGait +turn_z
        walk_y = float(np.clip(self.current_cmd[0] / MAX_CMD_VX, -1.0, 1.0))
        walk_x = float(np.clip(-self.current_cmd[1] / MAX_CMD_VY, -1.0, 1.0))
        turn_z = float(np.clip(self.current_cmd[2] / MAX_CMD_WZ, -1.0, 1.0))
        self.gait.set_velocity(
            walk_x=walk_x, walk_y=walk_y, turn_z=turn_z, immediate=immediate
        )

    def reset(
        self,
        *,
        seed: Optional[int] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        super().reset(seed=seed)

        if options and "difficulty" in options:
            self.set_difficulty(float(options["difficulty"]))

        self.step_count = 0
        self.prev_action = np.zeros(18, dtype=np.float32)

        # 1. Domain randomization & terrain generation
        ground_friction = self.backend.apply_domain_randomization(
            enabled=self.domain_randomization,
            rng=self.np_random,
        )
        active_terrain = self.backend.reset_terrain(
            difficulty=self.terrain_difficulty,
            rng=self.np_random,
            lateral_friction=ground_friction,
        )

        # 2. Sample velocity command and randomize initial gait phase (when not fixed)
        self.gait.phase = (
            0.0 if self.fixed_command is not None else float(self.np_random.uniform(0.0, 1.0))
        )
        self._sample_command(immediate=True)

        # 3. Reset robot pose cleanly above local terrain surface
        if self.fixed_command is not None and not self.domain_randomization:
            start_x, start_y, yaw_noise = 0.0, 0.0, 0.0
        else:
            pos_noise = self.np_random.uniform(-0.02, 0.02, size=2)
            start_x, start_y = float(pos_noise[0]), float(pos_noise[1])
            yaw_noise = float(self.np_random.uniform(-math.pi, math.pi))

        spawn_ground_z = self.backend.get_terrain_local_max_height(
            start_x, start_y, radius_m=0.22
        )
        start_pos = [start_x, start_y, spawn_ground_z + TARGET_CLEARANCE_M + 0.005]

        # 4. Reset joints & servo actuator lag state
        self.actuator.reset(
            initial_angles=self.nominal_standing_angles,
            rng=self.np_random,
            randomize=self.domain_randomization,
        )
        self.backend.reset_robot(
            pos_com=start_pos,
            yaw_rad=yaw_noise,
            joint_angles=self.nominal_standing_angles,
        )

        # Hold standing posture briefly so feet settle cleanly on terrain
        forces, _, kp, kd = self.actuator.get_motor_params()
        self.backend.set_joint_targets(self.nominal_standing_angles, forces, kp, kd)
        for _ in range(15):
            self.backend.step_physics()

        self.backend.sync_viewer()

        # Re-sync finite-difference potentiometer memory to settled joint angles
        true_q = self.backend.get_joint_positions()
        self.actuator._last_measured_q = true_q.copy()

        # Schedule next push perturbation
        self._next_push_step = int(self.np_random.integers(120, 220))

        pose = self.backend.get_base_pose_and_vel()
        contacts = self.backend.get_foot_contacts()
        obs = self._build_observation(pose, true_q, contacts)
        info = {
            "engine": self.engine,
            "command": self.current_cmd.copy(),
            "terrain_mode": active_terrain.value,
            "difficulty": self.terrain_difficulty,
            **self.actuator.get_summary(),
        }
        return obs, info

    def _maybe_apply_push(self) -> bool:
        """Applies an external lateral disturbance impulse to the chassis for robustness."""
        if not self.enable_pushes:
            return False
        if self.step_count < self._next_push_step:
            return False

        self._next_push_step = self.step_count + int(self.np_random.integers(150, 260))

        strength = 0.35 + 0.65 * self.terrain_difficulty
        push_dir = float(self.np_random.uniform(0.0, 2.0 * math.pi))
        dv_xy = float(self.np_random.uniform(0.05, 0.14)) * strength
        dw_xy = float(self.np_random.uniform(-0.25, 0.25)) * strength

        self.backend.apply_push(dv_xy=dv_xy, push_dir=push_dir, dw_xy=dw_xy)
        return True

    def step(
        self, action: np.ndarray
    ) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        self.step_count += 1
        action = np.clip(action, -1.0, 1.0).astype(np.float32)

        # Optional mid-episode command change during training
        if (
            self.fixed_command is None
            and self.resample_command_steps > 0
            and self.step_count % self.resample_command_steps == 0
        ):
            self._sample_command(immediate=False)

        # 1. Compute target joint angles (URDF/MJCF radians)
        if self.action_mode == "residual":
            coords = self.gait.tick()
            nominal_angles = self._coords_to_urdf_angles(coords)
            target_angles = nominal_angles + action * self.residual_joint_limit
        else:
            self.gait.tick()
            target_angles = self.nominal_standing_angles + action * 0.40

        # 2. Apply optional lateral push disturbance
        pushed = self._maybe_apply_push()

        # 3. Sub-step physics at 250 Hz with realistic servo lag & torque limits
        forces, _, kp, kd = self.actuator.get_motor_params()
        for _ in range(self.substeps):
            filtered_targets = self.actuator.step_substep(
                target_angles, self.physics_dt
            )
            self.backend.set_joint_targets(filtered_targets, forces, kp, kd)
            self.backend.step_physics()

        self.backend.sync_viewer()

        # 4. Read physics snapshot once and construct observation, termination, reward
        pose = self.backend.get_base_pose_and_vel()
        true_q = self.backend.get_joint_positions()
        contacts = self.backend.get_foot_contacts()

        obs = self._build_observation(pose, true_q, contacts)
        terminated, term_info = self._check_termination(pose)
        reward, reward_info = self._compute_reward(
            action, pose=pose, contacts=contacts, terminated=terminated
        )
        truncated = self.step_count >= self.max_episode_steps

        self.prev_action = action.copy()

        info = {
            "engine": self.engine,
            "step": self.step_count,
            "command": self.current_cmd.copy(),
            "terrain_mode": self.backend.active_terrain_mode.value,
            "difficulty": self.terrain_difficulty,
            "pushed": pushed,
            **reward_info,
            **term_info,
        }

        return obs, reward, terminated, truncated, info

    def _build_observation(
        self,
        pose: BasePoseVel,
        true_q: np.ndarray,
        foot_contacts: np.ndarray,
    ) -> np.ndarray:
        """Constructs the real-sensor-faithful observation vector (71 dims, or 80 with ToF)."""
        rot_matrix = pose.rot_matrix

        # 1. BNO085 IMU: projected gravity (3) + angular velocity in base frame (3)
        proj_gravity = (rot_matrix.T @ np.array([0.0, 0.0, -1.0])).astype(np.float32)
        ang_vel_base = (rot_matrix.T @ pose.ang_vel_world).astype(np.float32)

        if self.domain_randomization:
            proj_gravity += self.np_random.normal(0.0, 0.015, size=3).astype(np.float32)
            g_norm = float(np.linalg.norm(proj_gravity))
            if g_norm > 1e-6:
                proj_gravity /= g_norm
            ang_vel_base += self.np_random.normal(0.0, 0.04, size=3).astype(np.float32)

        # 2. ADS1115 Servo Potentiometers: measured joint offsets (18) + estimated velocities (18)
        meas_q, est_q_dot = self.actuator.measure_joints(
            true_positions=true_q,
            dt_control=self.dt,
            rng=self.np_random,
            add_noise=self.domain_randomization,
        )
        joint_pos_diff = meas_q - self.nominal_standing_angles

        # 3. OmniGait Phase Encoding (2)
        phase_rad = 2.0 * math.pi * float(self.gait.phase)
        gait_phase = np.array(
            [math.sin(phase_rad), math.cos(phase_rad)], dtype=np.float32
        )

        parts = [
            proj_gravity,
            ang_vel_base,
            joint_pos_diff,
            est_q_dot,
            foot_contacts,
            gait_phase,
            self.current_cmd.astype(np.float32),
            self.prev_action.astype(np.float32),
        ]
        if self.use_tof_grid:
            dists = self.backend.raycast_belly_tof(pose.pos_com, rot_matrix, max_range=0.30)
            if self.domain_randomization:
                dists = np.clip(
                    dists + self.np_random.normal(0.0, 0.004, size=9).astype(np.float32),
                    0.0,
                    0.30,
                )
            parts.append(dists)

        return np.concatenate(parts).astype(np.float32)

    def _compute_reward(
        self,
        action: np.ndarray,
        pose: BasePoseVel,
        contacts: np.ndarray,
        terminated: bool = False,
    ) -> Tuple[float, Dict[str, float]]:
        """Calculates multi-objective locomotion reward using privileged ground truth."""
        pos = pose.pos_com
        rpy = pose.rpy
        rot_matrix = pose.rot_matrix

        lin_vel_base = rot_matrix.T @ pose.lin_vel_world
        ang_vel_base = rot_matrix.T @ pose.ang_vel_world

        # 1. Linear velocity tracking calibrated to Lasius v2 speed envelope (sigma = 0.05 m/s)
        cmd_vx, cmd_vy, cmd_wz = self.current_cmd
        vel_err_sq = (lin_vel_base[0] - cmd_vx) ** 2 + (lin_vel_base[1] - cmd_vy) ** 2
        r_lin = math.exp(-vel_err_sq / 0.0025)

        # 2. Angular yaw-rate tracking (sigma = 0.20 rad/s)
        ang_err_sq = (ang_vel_base[2] - cmd_wz) ** 2
        r_ang = math.exp(-ang_err_sq / 0.04)

        # 3. Posture & upright stability: penalize roll and pitch (sigma = 0.20 rad ≈ 11.5°)
        tilt_sq = rpy[0] ** 2 + rpy[1] ** 2
        r_upright = math.exp(-tilt_sq / 0.04)

        # 4. Relative height clearance above local terrain surface (target 0.093 m)
        ground_z = self.backend.get_terrain_height(float(pos[0]), float(pos[1]))
        z_rel = float(pos[2]) - ground_z
        z_err_sq = (z_rel - TARGET_CLEARANCE_M) ** 2
        r_height = math.exp(-z_err_sq / 0.001)

        # 5. Stability & Sim-to-Real smoothness penalties
        vz_sq = float(lin_vel_base[2] ** 2)
        rp_rate_sq = float(ang_vel_base[0] ** 2 + ang_vel_base[1] ** 2)
        action_diff_sq = float(np.sum((action - self.prev_action) ** 2))
        action_norm_sq = float(np.sum(action ** 2))
        true_q_dot = self.backend.get_joint_velocities()
        joint_vel_sq = float(np.sum(true_q_dot ** 2))

        total_reward = (
            1.4 * r_lin
            + 0.7 * r_ang
            + 0.5 * r_upright
            + 0.4 * r_height
            - 0.40 * vz_sq
            - 0.05 * rp_rate_sq
            - 0.03 * action_diff_sq
            - 0.005 * action_norm_sq
            - 0.0005 * joint_vel_sq
        )

        if terminated:
            total_reward -= 5.0

        reward_breakdown = {
            "reward_total": float(total_reward),
            "reward_lin": float(r_lin),
            "reward_ang": float(r_ang),
            "reward_upright": float(r_upright),
            "reward_height": float(r_height),
            "penalty_action_diff": action_diff_sq,
            "penalty_joint_vel": joint_vel_sq,
            "vx_base": float(lin_vel_base[0]),
            "vy_base": float(lin_vel_base[1]),
            "wz_base": float(ang_vel_base[2]),
            "z_rel": float(z_rel),
            "max_tilt_deg": float(math.degrees(max(abs(rpy[0]), abs(rpy[1])))),
            "foot_contact_count": int(np.sum(contacts)),
        }
        return float(total_reward), reward_breakdown

    def _check_termination(self, pose: BasePoseVel) -> Tuple[bool, Dict[str, bool]]:
        """Checks whether robot belly collapsed onto local terrain or flipped over."""
        pos = pose.pos_com
        rpy = pose.rpy

        ground_z = self.backend.get_terrain_height(float(pos[0]), float(pos[1]))
        z_rel = float(pos[2]) - ground_z

        chassis_drop = z_rel < DROP_TERMINATION_CLEARANCE_M
        excessive_tilt = (
            abs(rpy[0]) > TILT_TERMINATION_RAD or abs(rpy[1]) > TILT_TERMINATION_RAD
        )

        terminated = bool(chassis_drop or excessive_tilt)
        term_info = {
            "term_chassis_drop": bool(chassis_drop),
            "term_excessive_tilt": bool(excessive_tilt),
        }
        return terminated, term_info

    def render(self):
        """Renders RGB frames when `render_mode='rgb_array'`."""
        if self.render_mode == "rgb_array":
            return self.backend.render_rgb(width=320, height=320)
        return None

    def close(self) -> None:
        """Releases active physics backend resources."""
        if hasattr(self, "backend") and self.backend is not None:
            self.backend.close()
