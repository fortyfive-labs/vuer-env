"""Private checks supplied by the host, outside the task provider."""

from math import isclose, isfinite


class _Hold:
    """Time an uninterrupted condition in simulated seconds."""

    def __init__(self, seconds):
        self.seconds = seconds
        self.samples = 0

    def update(self, scene, active):
        self.samples = self.samples + 1 if active else 0
        # Count elapsed intervals since the first qualifying sample.
        elapsed = (self.samples - 1) * scene.config.step_dt
        return elapsed >= self.seconds or isclose(elapsed, self.seconds)


class CubeLiftVerifier:
    """Require a continuous rise from reset height, timed in simulated seconds."""

    def __init__(self, *, rise_m=0.15, hold_s=0.25):
        if not all(isfinite(value) and value > 0 for value in (rise_m, hold_s)):
            raise ValueError("rise_m and hold_s must be positive and finite")
        self.rise_m = rise_m
        self.hold_s = hold_s

    def validate(self, scene):
        self._height(scene)

    @staticmethod
    def _height(scene):
        try:
            height = float(scene.entities["cube"].position_m[2])
        except (AttributeError, TypeError, ValueError, IndexError, KeyError) as exc:
            raise ValueError("The lift verifier requires cube.position_m[2]") from exc
        if not isfinite(height):
            raise ValueError("Cube height must be finite")
        return height

    def reset(self, scene):
        self.threshold = self._height(scene) + self.rise_m
        self.hold = _Hold(self.hold_s)
        self.passed = False

    def check(self, scene):
        high = self._height(scene) >= self.threshold
        self.passed = self.passed or self.hold.update(scene, high)
        return self.passed


class PickPlaceVerifier:
    """Require a grasp, then an uninterrupted release with support from the tray."""

    def __init__(self, *, hold_s=0.25):
        if not (isfinite(hold_s) and hold_s > 0):
            raise ValueError("hold_s must be positive and finite")
        self.hold_s = hold_s

    def validate(self, scene):
        if not hasattr(scene.entities["cube"], "grasped"):
            raise ValueError("The placement verifier requires cube.grasped")
        if not callable(getattr(scene.entities["tray"], "supports", None)):
            raise TypeError("The placement verifier requires tray.supports(cube)")

    def reset(self, scene):
        self.grasped = False
        self.hold = _Hold(self.hold_s)

    def check(self, scene):
        cube = scene.entities["cube"]
        self.grasped = self.grasped or cube.grasped
        placed = (
            self.grasped and not cube.grasped and scene.entities["tray"].supports(cube)
        )
        return self.hold.update(scene, placed)
