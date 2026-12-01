"""
Lasius Simulation & Reinforcement Learning Subpackage (`lasius.core.sim`).

Provides:
- `LasiusGymEnv`: Sim-to-Real Gymnasium environment supporting PyBullet & MuJoCo backends
- `PhysicsBackend`, `PyBulletBackend`, `MuJoCoBackend`: Interchangeable physics engines
- `ServoActuatorModel` & `ActuatorConfig`: Reely NR-645 MG BB servo dynamics & soft limits
- `HeightfieldGenerator`, `TerrainGenerator` & `TerrainType`: Procedural terrain engine
"""

try:
    from .policy import AdaptiveGateConfig, ResidualPolicyRunner, build_proprioceptive_observation
except ImportError:
    AdaptiveGateConfig = None
    ResidualPolicyRunner = None
    build_proprioceptive_observation = None

try:
    from .actuator import ActuatorConfig, ServoActuatorModel, build_joint_limits_rad
    from .backends import BasePoseVel, MuJoCoBackend, PhysicsBackend, PyBulletBackend
    from .gym_env import LasiusGymEnv
    from .terrain import HeightfieldGenerator, TerrainGenerator, TerrainType
except ImportError:
    ActuatorConfig = None
    BasePoseVel = None
    HeightfieldGenerator = None
    LasiusGymEnv = None
    MuJoCoBackend = None
    PhysicsBackend = None
    PyBulletBackend = None
    ServoActuatorModel = None
    TerrainGenerator = None
    TerrainType = None
    build_joint_limits_rad = None

__all__ = [
    "ActuatorConfig",
    "AdaptiveGateConfig",
    "BasePoseVel",
    "HeightfieldGenerator",
    "LasiusGymEnv",
    "MuJoCoBackend",
    "PhysicsBackend",
    "PyBulletBackend",
    "ResidualPolicyRunner",
    "ServoActuatorModel",
    "TerrainGenerator",
    "TerrainType",
    "build_joint_limits_rad",
    "build_proprioceptive_observation",
]
