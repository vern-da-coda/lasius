"""
PyBullet Physics Backend (`lasius.core.sim.backends.pybullet_backend`).

Wraps PyBullet rigid-body physics, `TerrainGenerator`, and URDF loading behind
the unified `PhysicsBackend` interface with 100% behavioral parity to the
original `LasiusGymEnv` implementation.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import numpy as np

try:
    import pybullet as p
    import pybullet_data
except ImportError:
    p = None
    pybullet_data = None

from lasius.core.sim.backends.base import BasePoseVel, PhysicsBackend
from lasius.core.sim.terrain import TerrainGenerator, TerrainType


class PyBulletBackend(PhysicsBackend):
    """PyBullet CPU physics backend for Lasius v2 URDF."""

    engine_name = "pybullet"

    def __init__(
        self,
        model_path: str | Path,
        joint_names: Sequence[str],
        foot_link_names: Sequence[str],
        physics_dt: float = 1.0 / 250.0,
        terrain_type: TerrainType = TerrainType.FLAT,
        lateral_friction: float = 1.2,
        render_mode: Optional[str] = None,
    ):
        if p is None:
            raise ImportError(
                "PyBullet is required for engine='pybullet'. Install via 'pip install pybullet'."
            )

        self.model_path = str(model_path)
        if not Path(self.model_path).is_file():
            raise FileNotFoundError(f"Lasius URDF model not found at '{self.model_path}'.")

        self.joint_names = list(joint_names)
        self.foot_link_names = list(foot_link_names)
        self.physics_dt = float(physics_dt)
        self.terrain_type = terrain_type
        self.lateral_friction = float(lateral_friction)
        self.render_mode = render_mode

        self.client_id: int = -1
        self.robot_id: int = -1
        self.terrain: TerrainGenerator
        self.joint_indices: Dict[str, int] = {}
        self.joint_index_list: List[int] = []
        self.foot_link_indices: List[int] = []
        self._foot_link_to_leg: Dict[int, int] = {}
        self._nominal_base_mass: float = 0.722

        self._init_pybullet()

    def _init_pybullet(self) -> None:
        if self.render_mode == "human":
            self.client_id = p.connect(p.GUI)
            p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0, physicsClientId=self.client_id)
            p.resetDebugVisualizerCamera(
                cameraDistance=0.65,
                cameraYaw=45,
                cameraPitch=-25,
                cameraTargetPosition=[0, 0, 0.10],
                physicsClientId=self.client_id,
            )
        else:
            self.client_id = p.connect(p.DIRECT)

        p.setAdditionalSearchPath(pybullet_data.getDataPath(), physicsClientId=self.client_id)
        p.setGravity(0, 0, -9.81, physicsClientId=self.client_id)
        p.setTimeStep(self.physics_dt, physicsClientId=self.client_id)

        self.terrain = TerrainGenerator(
            client_id=self.client_id,
            terrain_type=self.terrain_type,
            lateral_friction=self.lateral_friction,
        )

        start_pos = [0.0, 0.0, 0.098]
        start_orn = p.getQuaternionFromEuler([0.0, 0.0, 0.0], physicsClientId=self.client_id)
        self.robot_id = p.loadURDF(
            self.model_path,
            start_pos,
            start_orn,
            flags=p.URDF_USE_INERTIA_FROM_FILE,
            physicsClientId=self.client_id,
        )

        base_dyn = p.getDynamicsInfo(self.robot_id, -1, physicsClientId=self.client_id)
        self._nominal_base_mass = float(base_dyn[0])

        foot_map: Dict[str, int] = {}
        num_joints = p.getNumJoints(self.robot_id, physicsClientId=self.client_id)
        for i in range(num_joints):
            info = p.getJointInfo(self.robot_id, i, physicsClientId=self.client_id)
            j_name = info[1].decode("utf-8")
            link_name = info[12].decode("utf-8")
            if j_name in self.joint_names:
                self.joint_indices[j_name] = i
                p.changeDynamics(
                    self.robot_id,
                    i,
                    lateralFriction=self.lateral_friction,
                    physicsClientId=self.client_id,
                )
            if link_name in self.foot_link_names:
                foot_map[link_name] = i
                p.changeDynamics(
                    self.robot_id,
                    i,
                    lateralFriction=1.8,
                    contactStiffness=30000.0,
                    contactDamping=1000.0,
                    physicsClientId=self.client_id,
                )

        self.joint_index_list = [self.joint_indices[name] for name in self.joint_names]
        self.foot_link_indices = [foot_map[name] for name in self.foot_link_names]
        self._foot_link_to_leg = {link_idx: i for i, link_idx in enumerate(self.foot_link_indices)}

    @property
    def active_terrain_mode(self) -> TerrainType:
        return self.terrain.active_mode

    def reset_terrain(
        self,
        difficulty: float,
        rng: np.random.Generator,
        lateral_friction: float,
    ) -> TerrainType:
        return self.terrain.reset(
            difficulty=difficulty,
            rng=rng,
            lateral_friction=lateral_friction,
        )

    def get_terrain_height(self, x: float, y: float) -> float:
        return self.terrain.get_height(x, y)

    def get_terrain_local_max_height(
        self, x: float, y: float, radius_m: float = 0.22
    ) -> float:
        return self.terrain.get_local_max_height(x, y, radius_m=radius_m)

    def apply_domain_randomization(
        self, enabled: bool, rng: np.random.Generator
    ) -> float:
        if not enabled:
            p.changeDynamics(
                self.robot_id,
                -1,
                mass=self._nominal_base_mass,
                physicsClientId=self.client_id,
            )
            for f_idx in self.foot_link_indices:
                p.changeDynamics(
                    self.robot_id,
                    f_idx,
                    lateralFriction=1.8,
                    physicsClientId=self.client_id,
                )
            return self.lateral_friction

        ground_friction = float(rng.uniform(0.7, 1.6))
        foot_friction = float(rng.uniform(1.2, 2.2))
        mass_scale = float(rng.uniform(0.85, 1.15))

        p.changeDynamics(
            self.robot_id,
            -1,
            mass=self._nominal_base_mass * mass_scale,
            physicsClientId=self.client_id,
        )
        for f_idx in self.foot_link_indices:
            p.changeDynamics(
                self.robot_id,
                f_idx,
                lateralFriction=foot_friction,
                physicsClientId=self.client_id,
            )
        return ground_friction

    def reset_robot(
        self,
        pos_com: Sequence[float],
        yaw_rad: float,
        joint_angles: np.ndarray,
    ) -> None:
        start_orn = p.getQuaternionFromEuler(
            [0.0, 0.0, float(yaw_rad)], physicsClientId=self.client_id
        )
        p.resetBasePositionAndOrientation(
            self.robot_id, list(pos_com), start_orn, physicsClientId=self.client_id
        )
        p.resetBaseVelocity(
            self.robot_id, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], physicsClientId=self.client_id
        )
        for idx, j_idx in enumerate(self.joint_index_list):
            p.resetJointState(
                self.robot_id,
                j_idx,
                float(joint_angles[idx]),
                0.0,
                physicsClientId=self.client_id,
            )

    def set_joint_targets(
        self,
        target_angles: np.ndarray,
        max_torques: np.ndarray,
        kp: float,
        kd: float,
    ) -> None:
        n = len(self.joint_index_list)
        p.setJointMotorControlArray(
            self.robot_id,
            self.joint_index_list,
            p.POSITION_CONTROL,
            targetPositions=target_angles.tolist(),
            forces=max_torques.tolist(),
            positionGains=[kp] * n,
            velocityGains=[kd] * n,
            physicsClientId=self.client_id,
        )

    def step_physics(self) -> None:
        p.stepSimulation(physicsClientId=self.client_id)

    def get_base_pose_and_vel(self) -> BasePoseVel:
        pos, orn = p.getBasePositionAndOrientation(
            self.robot_id, physicsClientId=self.client_id
        )
        lin_vel, ang_vel = p.getBaseVelocity(
            self.robot_id, physicsClientId=self.client_id
        )
        rot_matrix = np.array(
            p.getMatrixFromQuaternion(orn), dtype=np.float64
        ).reshape(3, 3)
        rpy = np.array(p.getEulerFromQuaternion(orn), dtype=np.float64)
        return BasePoseVel(
            pos_com=np.array(pos, dtype=np.float64),
            rot_matrix=rot_matrix,
            rpy=rpy,
            lin_vel_world=np.array(lin_vel, dtype=np.float64),
            ang_vel_world=np.array(ang_vel, dtype=np.float64),
        )

    def get_joint_positions(self) -> np.ndarray:
        states = p.getJointStates(
            self.robot_id, self.joint_index_list, physicsClientId=self.client_id
        )
        return np.array([s[0] for s in states], dtype=np.float32)

    def get_joint_velocities(self) -> np.ndarray:
        states = p.getJointStates(
            self.robot_id, self.joint_index_list, physicsClientId=self.client_id
        )
        return np.array([s[1] for s in states], dtype=np.float32)

    def get_foot_contacts(self, threshold_n: float = 0.4) -> np.ndarray:
        contacts = np.zeros(len(self.foot_link_indices), dtype=np.float32)
        pts = p.getContactPoints(
            bodyA=self.robot_id,
            bodyB=self.terrain.body_id,
            physicsClientId=self.client_id,
        )
        if not pts:
            return contacts

        for cp in pts:
            link_a = cp[3]
            normal_force = cp[9]
            if link_a in self._foot_link_to_leg and normal_force > threshold_n:
                contacts[self._foot_link_to_leg[link_a]] = 1.0
        return contacts

    def apply_push(self, dv_xy: float, push_dir: float, dw_xy: float) -> None:
        lin_vel, ang_vel = p.getBaseVelocity(
            self.robot_id, physicsClientId=self.client_id
        )
        new_lin = [
            lin_vel[0] + dv_xy * math.cos(push_dir),
            lin_vel[1] + dv_xy * math.sin(push_dir),
            lin_vel[2],
        ]
        new_ang = [
            ang_vel[0] + dw_xy,
            ang_vel[1] - dw_xy * 0.5,
            ang_vel[2],
        ]
        p.resetBaseVelocity(
            self.robot_id, new_lin, new_ang, physicsClientId=self.client_id
        )

    def raycast_belly_tof(
        self,
        pos_com: np.ndarray,
        rot_matrix: np.ndarray,
        max_range: float = 0.30,
    ) -> np.ndarray:
        origin_local = np.array([-0.0585, 0.0, -0.004], dtype=np.float64)
        base_pos = np.asarray(pos_com, dtype=np.float64)
        ray_from = []
        ray_to = []
        angles = (-0.28, 0.0, 0.28)
        p0 = base_pos + rot_matrix @ origin_local
        p0_list = p0.tolist()
        for ax in angles:
            for ay in angles:
                d_local = np.array([math.sin(ax), math.sin(ay), -1.0], dtype=np.float64)
                d_local /= np.linalg.norm(d_local)
                p1 = p0 + (rot_matrix @ d_local) * max_range
                ray_from.append(p0_list)
                ray_to.append(p1.tolist())

        results = p.rayTestBatch(ray_from, ray_to, physicsClientId=self.client_id)
        return np.array([r[2] * max_range for r in results], dtype=np.float32)

    def render_rgb(self, width: int = 320, height: int = 320) -> Optional[np.ndarray]:
        pos, _ = p.getBasePositionAndOrientation(
            self.robot_id, physicsClientId=self.client_id
        )
        view_matrix = p.computeViewMatrixFromYawPitchRoll(
            cameraTargetPosition=pos,
            distance=0.6,
            yaw=45,
            pitch=-30,
            roll=0,
            upAxisIndex=2,
            physicsClientId=self.client_id,
        )
        proj_matrix = p.computeProjectionMatrixFOV(
            fov=60,
            aspect=float(width) / max(float(height), 1.0),
            nearVal=0.1,
            farVal=2.0,
            physicsClientId=self.client_id,
        )
        (_, _, px, _, _) = p.getCameraImage(
            width=width,
            height=height,
            viewMatrix=view_matrix,
            projectionMatrix=proj_matrix,
            renderer=p.ER_BULLET_HARDWARE_OPENGL,
            physicsClientId=self.client_id,
        )
        return np.array(px, dtype=np.uint8).reshape((height, width, 4))[:, :, :3]

    def close(self) -> None:
        if self.client_id >= 0 and p is not None:
            if p.isConnected(physicsClientId=self.client_id):
                p.disconnect(physicsClientId=self.client_id)
            self.client_id = -1
