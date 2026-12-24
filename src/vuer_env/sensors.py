"""Reusable configuration for calibrated fisheye sensors."""

from dataclasses import dataclass
from math import isfinite
from typing import Literal

DepthMode = Literal["axial_z", "ray_range"]


@dataclass(frozen=True)
class FisheyeIntrinsics:
    """Monotone spherical fisheye intrinsics on the native pixel raster."""

    width: int
    height: int
    fx: float
    fy: float
    cx: float
    cy: float
    radial_speeds: tuple[float, ...]
    skew: float = 0.0
    decenter: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("The native raster must have positive dimensions")
        if not all(isfinite(value) for value in (self.fx, self.fy, self.cx, self.cy, self.skew)):
            raise ValueError("Fisheye intrinsics must be finite")
        if min(self.fx, self.fy) <= 0:
            raise ValueError("Focal scales must be positive")
        if len(self.radial_speeds) != 8 or not all(
            isfinite(speed) and speed > 0 for speed in self.radial_speeds
        ):
            raise ValueError("Expected eight positive finite radial speeds")
        if len(self.decenter) != 4 or not all(isfinite(value) for value in self.decenter):
            raise ValueError("Expected four finite decenter coefficients")

    def fit_parameters(self) -> dict[str, float | list[float]]:
        """Return the parameter names used by the spherical fisheye projector."""
        return {
            "f": self.fx,
            "fy": self.fy,
            "cx": self.cx,
            "cy": self.cy,
            "radial_speeds": list(self.radial_speeds),
            "skew": self.skew,
            "decenter": list(self.decenter),
        }


@dataclass(frozen=True)
class EllipticalVignette:
    """Ellipse measured on the native raster, with centre and radii in pixels."""

    cx: float
    cy: float
    rx: float
    ry: float


@dataclass(frozen=True)
class CameraCalibration:
    """Optical-to-parent pose and lens for one camera.

    The rotation vector is axis-angle in radians. Translation is in metres.
    The camera optical frame uses right, down, forward axes.
    """

    name: str
    parent_frame: str
    intrinsics: FisheyeIntrinsics
    rotation_vector_rad: tuple[float, float, float]
    translation_m: tuple[float, float, float]
    vignette: EllipticalVignette | None = None
    depth_mode: DepthMode = "axial_z"

    def __post_init__(self) -> None:
        if self.depth_mode not in ("axial_z", "ray_range"):
            raise ValueError("Expected axial_z or ray_range")

    def fit_parameters(self) -> dict[str, float | list[float]]:
        """Return lens and pose values in the fitting interchange format."""
        rx, ry, rz = self.rotation_vector_rad
        tx, ty, tz = self.translation_m
        return dict(self.intrinsics.fit_parameters(), rx=rx, ry=ry, rz=rz, tx=tx, ty=ty, tz=tz)


@dataclass(frozen=True)
class SensorSuite:
    """Named calibrated cameras packaged together for a robot or sensor rig."""

    cameras: tuple[CameraCalibration, ...]

    def __post_init__(self) -> None:
        names = [camera.name for camera in self.cameras]
        if len(set(names)) != len(names):
            raise ValueError("Camera names in a sensor suite must be unique")

    def __getitem__(self, name: str) -> CameraCalibration:
        """Look up a calibrated camera by its stream identifier."""
        for camera in self.cameras:
            if camera.name == name:
                return camera
        raise KeyError(name)

    def depth(self, name: str, metres, *, source: DepthMode, valid=None, ray_z=None):
        """Return owned float32 metres and a boolean validity mask for one camera.

        Supply the calibrated forward component of each unit optical ray for
        conversion. Only forward rays can be converted. Invalid values become
        zero and are always marked false, including on the same-mode path.
        """
        import numpy as np

        camera = self[name]
        if source not in ("axial_z", "ray_range"):
            raise ValueError("Unknown source depth mode")
        shape = (camera.intrinsics.height, camera.intrinsics.width)
        values = np.array(metres, dtype=np.float32, copy=True)
        if values.shape != shape:
            raise ValueError("Expected one depth value per calibrated pixel")
        mask = np.isfinite(values) & (values > 0)
        if valid is not None:
            flags = np.asarray(valid)
            if flags.shape != shape or flags.dtype not in (np.bool_, np.uint8):
                raise ValueError("Expected a boolean or uint8 mask matching depth")
            mask &= flags != 0
        if source != camera.depth_mode:
            z = np.asarray(ray_z, dtype=np.float32)
            if z.shape != shape:
                raise ValueError("Conversion requires a calibrated ray_z raster")
            mask &= np.isfinite(z) & (z > 0) & (z <= 1)
            convert = np.multiply if source == "ray_range" else np.divide
            with np.errstate(over="ignore", under="ignore"):
                convert(values, z, out=values, where=mask)
            mask &= np.isfinite(values) & (values > 0)
        values[~mask] = 0
        return values, mask
