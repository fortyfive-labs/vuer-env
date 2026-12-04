"""Reusable configuration for calibrated fisheye sensors."""

from dataclasses import dataclass
from math import isfinite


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
