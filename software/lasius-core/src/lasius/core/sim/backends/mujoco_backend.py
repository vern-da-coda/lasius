"""
MuJoCo Physics Backend (`lasius.core.sim.backends.mujoco_backend`).

Implements the unified `PhysicsBackend` interface on top of MuJoCo (>= 3.0 / 4.0)
for high-speed, smooth rigid-body contact dynamics, procedural `<hfield>` uneven
terrains, `mj_ray` ToF sensing, and optional passive 3D viewer visualization.

Coordinate & Parity Guarantees vs. `PyBulletBackend`:
- `pos_com` uses `data.xipos[base_body_id]` (world-frame CoM of `base_link`), matching
  PyBullet's `getBasePositionAndOrientation()` exactly.
- `reset_robot(pos_com, yaw, q)` subtracts `R_z(yaw) @ model.body_ipos[base_body_id]`
  so the robot spawns at the identical height above ground.
- Procedural heightfields use fixed vertical span `[-0.60 m, +0.60 m]` (`geom pos.z = -0.60`,
  `hfield z_top = 1.20`), enabling zero-reallocation in-place `model.hfield_data` updates
  with sub-millimeter `mj_ray` agreement against `HeightfieldGenerator.get_height()`.
"""

from __future__ import annotations

import math
from pathlib import Path
import time
from typing import Dict, List, Optional, Sequence
import xml.etree.ElementTree as ET

import numpy as np

try:
    import mujoco
except ImportError:
    mujoco = None

from lasius.core.sim.backends.base import BasePoseVel, PhysicsBackend
from lasius.core.sim.terrain import HeightfieldGenerator, TerrainType

# Fixed vertical window for MuJoCo heightfield normalization:
# world Z in [-0.60, +0.60] m maps linearly to hfield_data in [0.0, 1.0].
_HFIELD_Z_OFFSET = -0.60
_HFIELD_Z_SPAN = 1.20
_HFIELD_Z_BASE = 0.10


def _rotmat_to_rpy(rot: np.ndarray) -> np.ndarray:
    """Converts a 3x3 rotation matrix to ZYX intrinsic / XYZ extrinsic `(roll, pitch, yaw)`."""
    sin_p = float(np.clip(-rot[2, 0], -1.0, 1.0))
    pitch = math.asin(sin_p)
    if abs(rot[2, 0]) < 0.999999:
        roll = math.atan2(float(rot[2, 1]), float(rot[2, 2]))
        yaw = math.atan2(float(rot[1, 0]), float(rot[0, 0]))
    else:
        roll = math.atan2(float(-rot[1, 2]), float(rot[1, 1]))
        yaw = 0.0
    return np.array([roll, pitch, yaw], dtype=np.float64)


class MuJoCoBackend(PhysicsBackend):
    """MuJoCo CPU physics backend for Lasius v2 MJCF (`lasius.xml`)."""

    engine_name = "mujoco"

    def __init__(
        self,
        model_path: str | Path,
        joint_names: Sequence[str],
        foot_link_names: Sequence[str],
        physics_dt: float = 1.0 / 250.0,
        terrain_type: TerrainType = TerrainType.FLAT,
        lateral_friction: float = 1.2,
        render_mode: Optional[str] = None,
        grid_size: int = 81,
        cell_size_m: float = 0.04,
    ):
        if mujoco is None:
            raise ImportError(
                "MuJoCo is required for engine='mujoco'. Install via 'uv pip install mujoco'."
            )

        self.model_path = Path(model_path).resolve()
        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"Lasius MJCF model not found at '{self.model_path}'. "
                "Generate it via 'python3 scripts/sim/export_mjcf.py'."
            )

        self.joint_names = list(joint_names)
        self.foot_link_names = list(foot_link_names)
        self.physics_dt = float(physics_dt)
        self.terrain_type = terrain_type
        self.lateral_friction = float(lateral_friction)
        self.render_mode = render_mode

        self.terrain = HeightfieldGenerator(
            terrain_type=terrain_type,
            grid_size=grid_size,
            cell_size_m=cell_size_m,
        )

        self.model = self._load_model()
        self.model.opt.timestep = self.physics_dt
        self.data = mujoco.MjData(self.model)

        # Resolve body, joint, actuator, and geom indices once
        self.base_body_id = int(
            mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "base_link")
        )
        self._nominal_base_mass = float(self.model.body_mass[self.base_body_id])
        self._base_com_local = self.model.body_ipos[self.base_body_id].copy()

        ground_name = "floor" if self.terrain_type == TerrainType.FLAT else "terrain"
        self.ground_geom_id = int(
            mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, ground_name)
        )
        self._has_hfield = self.terrain_type != TerrainType.FLAT

        self.joint_indices: Dict[str, int] = {}
        self.joint_qpos_adrs: np.ndarray
        self.joint_dof_adrs: np.ndarray
        self.actuator_ids: np.ndarray

        qpos_adrs: List[int] = []
        dof_adrs: List[int] = []
        act_ids: List[int] = []
        for name in self.joint_names:
            jid = int(mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name))
            if jid < 0:
                raise KeyError(f"Joint '{name}' not found in MJCF '{self.model_path}'.")
            self.joint_indices[name] = jid
            qpos_adrs.append(int(self.model.jnt_qposadr[jid]))
            dof_adrs.append(int(self.model.jnt_dofadr[jid]))

            aid = int(mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_ACTUATOR, f"act_{name}"))
            if aid < 0:
                raise KeyError(f"Actuator 'act_{name}' not found in MJCF '{self.model_path}'.")
            act_ids.append(aid)

        self.joint_qpos_adrs = np.array(qpos_adrs, dtype=np.int32)
        self.joint_dof_adrs = np.array(dof_adrs, dtype=np.int32)
        self.actuator_ids = np.array(act_ids, dtype=np.int32)

        # Map canonical foot links (`link_lf_foot` -> geom `geom_lf_foot`)
        self.foot_link_indices: List[int] = []
        self._foot_geom_to_leg: Dict[int, int] = {}
        for leg_idx, link_name in enumerate(self.foot_link_names):
            # link_lf_foot -> geom_lf_foot
            geom_name = link_name.replace("link_", "geom_", 1)
            gid = int(mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, geom_name))
            if gid < 0:
                raise KeyError(f"Foot geom '{geom_name}' not found in MJCF '{self.model_path}'.")
            self.foot_link_indices.append(gid)
            self._foot_geom_to_leg[gid] = leg_idx

        # Scratch buffers to avoid per-step allocations
        self._cforce_buf = np.zeros(6, dtype=np.float64)
        self._vel6_buf = np.zeros(6, dtype=np.float64)
        self._ray_geomid = np.zeros(1, dtype=np.int32)
        # Raycast only against group 0 (ground plane / heightfield terrain)
        self._terrain_geomgroup = np.array([1, 0, 0, 0, 0, 0], dtype=np.uint8)

        # Optional viewer / offscreen renderer
        self._viewer = None
        self._renderer = None
        if self.render_mode == "human":
            from mujoco import viewer as mj_viewer

            self._viewer = mj_viewer.launch_passive(self.model, self.data)
            self._viewer.cam.distance = 0.65
            self._viewer.cam.azimuth = 135.0
            self._viewer.cam.elevation = -25.0
            self._viewer.cam.lookat[:] = [0.0, 0.0, 0.08]

        mujoco.mj_forward(self.model, self.data)

    def _load_model(self) -> "mujoco.MjModel":
        """Loads MJCF, patching in an `<hfield>` terrain when `terrain_type != FLAT`."""
        if self.terrain_type == TerrainType.FLAT:
            return mujoco.MjModel.from_xml_path(str(self.model_path))

        tree = ET.parse(self.model_path)
        root = tree.getroot()

        # Resolve `meshdir` to an absolute path so `from_xml_string` finds every STL
        compiler = root.find("compiler")
        if compiler is not None and "meshdir" in compiler.attrib:
            abs_meshdir = (self.model_path.parent / compiler.attrib["meshdir"]).resolve()
            compiler.attrib["meshdir"] = str(abs_meshdir)

        # Add reusable heightfield asset with fixed vertical range [-0.60, +0.60] m
        asset = root.find("asset")
        if asset is None:
            asset = ET.SubElement(root, "asset")
        half = self.terrain.half_extent_m
        ET.SubElement(
            asset,
            "hfield",
            {
                "name": "terrain_hfield",
                "nrow": str(self.terrain.grid_size),
                "ncol": str(self.terrain.grid_size),
                "size": f"{half:.6f} {half:.6f} {_HFIELD_Z_SPAN:.6f} {_HFIELD_Z_BASE:.6f}",
            },
        )

        # Replace flat floor plane with heightfield geom in group 0
        worldbody = root.find("worldbody")
        assert worldbody is not None, "MJCF missing <worldbody>"
        for elem in list(worldbody.findall("geom")):
            if elem.attrib.get("name") == "floor":
                worldbody.remove(elem)
        ET.SubElement(
            worldbody,
            "geom",
            {
                "name": "terrain",
                "type": "hfield",
                "hfield": "terrain_hfield",
                "pos": f"0 0 {_HFIELD_Z_OFFSET:.6f}",
                "material": "terrain_mat",
                "contype": "2",
                "conaffinity": "1",
                "group": "0",
                "condim": "3",
                "friction": f"{self.lateral_friction:.4f} 0.005 0.0001",
            },
        )

        xml_str = ET.tostring(root, encoding="unicode")
        return mujoco.MjModel.from_xml_string(xml_str)

    @property
    def active_terrain_mode(self) -> TerrainType:
        return self.terrain.active_mode

    def reset_terrain(
        self,
        difficulty: float,
        rng: np.random.Generator,
        lateral_friction: float,
    ) -> TerrainType:
        self.lateral_friction = float(lateral_friction)
        self.model.geom_friction[self.ground_geom_id, 0] = self.lateral_friction

        mode = self.terrain.generate(difficulty=difficulty, rng=rng)
        if self._has_hfield:
            norm_h = np.clip(
                (self.terrain.heights - _HFIELD_Z_OFFSET) / _HFIELD_Z_SPAN,
                0.0,
                1.0,
            )
            if self._viewer is not None and self._viewer.is_running():
                with self._viewer.lock():
                    self.model.hfield_data[:] = norm_h.ravel()
                # `update_hfield` acquires the viewer lock internally — call outside `lock()`!
                if hasattr(self._viewer, "update_hfield"):
                    self._viewer.update_hfield(0)
            else:
                self.model.hfield_data[:] = norm_h.ravel()
        return mode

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
            self.model.body_mass[self.base_body_id] = self._nominal_base_mass
            for gid in self.foot_link_indices:
                self.model.geom_friction[gid, 0] = 1.8
            mujoco.mj_setConst(self.model, self.data)
            return self.lateral_friction

        ground_friction = float(rng.uniform(0.7, 1.6))
        foot_friction = float(rng.uniform(1.2, 2.2))
        mass_scale = float(rng.uniform(0.85, 1.15))

        self.model.body_mass[self.base_body_id] = self._nominal_base_mass * mass_scale
        for gid in self.foot_link_indices:
            self.model.geom_friction[gid, 0] = foot_friction
        mujoco.mj_setConst(self.model, self.data)
        return ground_friction

    def reset_robot(
        self,
        pos_com: Sequence[float],
        yaw_rad: float,
        joint_angles: np.ndarray,
    ) -> None:
        mujoco.mj_resetData(self.model, self.data)

        c = math.cos(float(yaw_rad))
        s = math.sin(float(yaw_rad))
        rot_z = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)

        # Convert world CoM target to MuJoCo `base_link` body origin
        origin_pos = np.asarray(pos_com, dtype=np.float64) - rot_z @ self._base_com_local
        self.data.qpos[0:3] = origin_pos
        half_yaw = 0.5 * float(yaw_rad)
        self.data.qpos[3:7] = [math.cos(half_yaw), 0.0, 0.0, math.sin(half_yaw)]

        q_arr = np.asarray(joint_angles, dtype=np.float64)
        self.data.qpos[self.joint_qpos_adrs] = q_arr
        self.data.qvel[:] = 0.0
        self.data.ctrl[self.actuator_ids] = q_arr

        mujoco.mj_forward(self.model, self.data)

    def set_joint_targets(
        self,
        target_angles: np.ndarray,
        max_torques: np.ndarray,
        kp: float,
        kd: float,
    ) -> None:
        # Note: `kp`/`kd` from `ActuatorConfig` are dimensionless PyBullet gains (0.35 / 0.85);
        # MuJoCo position actuators use calibrated physical SI gains in `lasius.xml` (kp=35, kv=0.85)
        # while honoring per-episode randomized `max_torques` [N·m] directly.
        self.data.ctrl[self.actuator_ids] = target_angles
        self.model.actuator_forcerange[self.actuator_ids, 0] = -max_torques
        self.model.actuator_forcerange[self.actuator_ids, 1] = max_torques

    def step_physics(self) -> None:
        mujoco.mj_step(self.model, self.data)

    def get_base_pose_and_vel(self) -> BasePoseVel:
        pos_com = self.data.xipos[self.base_body_id].copy()
        rot_matrix = self.data.xmat[self.base_body_id].reshape(3, 3).copy()
        rpy = _rotmat_to_rpy(rot_matrix)

        # Spatial velocity of `base_link` CoM in world frame: [ang_world(3), lin_world(3)]
        mujoco.mj_objectVelocity(
            self.model,
            self.data,
            mujoco.mjtObj.mjOBJ_BODY,
            self.base_body_id,
            self._vel6_buf,
            0,
        )
        ang_vel_world = self._vel6_buf[0:3].copy()
        lin_vel_world = self._vel6_buf[3:6].copy()

        return BasePoseVel(
            pos_com=pos_com,
            rot_matrix=rot_matrix,
            rpy=rpy,
            lin_vel_world=lin_vel_world,
            ang_vel_world=ang_vel_world,
        )

    def get_joint_positions(self) -> np.ndarray:
        return self.data.qpos[self.joint_qpos_adrs].astype(np.float32, copy=True)

    def get_joint_velocities(self) -> np.ndarray:
        return self.data.qvel[self.joint_dof_adrs].astype(np.float32, copy=True)

    def get_foot_contacts(self, threshold_n: float = 0.4) -> np.ndarray:
        contacts = np.zeros(len(self.foot_link_indices), dtype=np.float32)
        ncon = int(self.data.ncon)
        if ncon == 0:
            return contacts

        ground_gid = self.ground_geom_id
        for i in range(ncon):
            con = self.data.contact[i]
            g1 = int(con.geom1)
            g2 = int(con.geom2)
            leg_idx = -1
            if g1 == ground_gid and g2 in self._foot_geom_to_leg:
                leg_idx = self._foot_geom_to_leg[g2]
            elif g2 == ground_gid and g1 in self._foot_geom_to_leg:
                leg_idx = self._foot_geom_to_leg[g1]

            if leg_idx >= 0 and contacts[leg_idx] == 0.0:
                mujoco.mj_contactForce(self.model, self.data, i, self._cforce_buf)
                if abs(float(self._cforce_buf[0])) > threshold_n:
                    contacts[leg_idx] = 1.0
        return contacts

    def apply_push(self, dv_xy: float, push_dir: float, dw_xy: float) -> None:
        # Freejoint qvel[0:3] is world-frame linear CoM velocity
        self.data.qvel[0] += dv_xy * math.cos(push_dir)
        self.data.qvel[1] += dv_xy * math.sin(push_dir)
        # Freejoint qvel[3:6] is body-local angular velocity -> transform world delta
        rot_matrix = self.data.xmat[self.base_body_id].reshape(3, 3)
        dw_world = np.array([dw_xy, -0.5 * dw_xy, 0.0], dtype=np.float64)
        self.data.qvel[3:6] += rot_matrix.T @ dw_world

    def raycast_belly_tof(
        self,
        pos_com: np.ndarray,
        rot_matrix: np.ndarray,
        max_range: float = 0.30,
    ) -> np.ndarray:
        origin_local = np.array([-0.0585, 0.0, -0.004], dtype=np.float64)
        p0 = np.asarray(pos_com, dtype=np.float64) + rot_matrix @ origin_local
        angles = (-0.28, 0.0, 0.28)
        dists = np.empty(9, dtype=np.float32)

        idx = 0
        for ax in angles:
            for ay in angles:
                d_local = np.array([math.sin(ax), math.sin(ay), -1.0], dtype=np.float64)
                d_local /= np.linalg.norm(d_local)
                d_world = rot_matrix @ d_local
                dist = float(
                    mujoco.mj_ray(
                        self.model,
                        self.data,
                        p0,
                        d_world,
                        self._terrain_geomgroup,
                        1,
                        self.base_body_id,
                        self._ray_geomid,
                    )
                )
                dists[idx] = max_range if (dist < 0.0 or dist > max_range) else dist
                idx += 1
        return dists

    def sync_viewer(self) -> None:
        if self._viewer is not None and self._viewer.is_running():
            pos = self.data.xipos[self.base_body_id]
            self._viewer.cam.lookat[:] = [pos[0], pos[1], max(pos[2], 0.05)]
            self._viewer.sync()

    def render_rgb(self, width: int = 320, height: int = 320) -> Optional[np.ndarray]:
        if self._renderer is None or (
            self._renderer.width != width or self._renderer.height != height
        ):
            if self._renderer is not None:
                self._renderer.close()
            self._renderer = mujoco.Renderer(self.model, height=height, width=width)

        cam = mujoco.MjvCamera()
        pos = self.data.xipos[self.base_body_id]
        cam.lookat[:] = [pos[0], pos[1], pos[2]]
        cam.distance = 0.60
        cam.azimuth = 135.0
        cam.elevation = -30.0
        self._renderer.update_scene(self.data, camera=cam)
        return self._renderer.render().copy()

    def close(self) -> None:
        if self._viewer is not None:
            viewer = self._viewer
            self._viewer = None
            try:
                viewer.close()
                # Wait for MuJoCo's passive GLFW daemon thread to finish teardown
                # before Python interpreter exit frees `model`/`data` C-memory.
                deadline = time.perf_counter() + 2.0
                while viewer.is_running() and time.perf_counter() < deadline:
                    time.sleep(0.02)
                time.sleep(0.10)
            except Exception:
                pass
        if self._renderer is not None:
            try:
                self._renderer.close()
            except Exception:
                pass
            self._renderer = None
