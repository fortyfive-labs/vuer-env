"""Environment contracts, sensor metadata, and local provider discovery."""

from .._exports import resolve as _resolve

_EXPORTS = {
    "Actions": ".interface:Actions",
    "AsyncEnv": ".interface:AsyncEnv",
    "Camera": ".interface:Camera",
    "Env": ".interface:Env",
    "EnvConfig": ".interface:EnvConfig",
    "EnvSpec": ".interface:EnvSpec",
    "Imu": ".interface:Imu",
    "Lidar": ".interface:Lidar",
    "Observations": ".interface:Observations",
    "Reset": ".interface:Reset",
    "describe_env": ".interface:describe_env",
    "make": ".core._factory:make",
    "register": ".registry:register",
    "registry": ".registry",
    "sensors": ".sensors",
    "spaces": ".spaces",
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    return _resolve(globals(), _EXPORTS, name)


def __dir__():
    return sorted(set(globals()) | _EXPORTS.keys())
