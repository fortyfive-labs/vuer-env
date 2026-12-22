"""Private checks supplied by the host, outside the task provider."""

from math import isclose, isfinite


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
        self.samples = 0
        self.passed = False

    def check(self, scene):
        height = self._height(scene)
        if not self.passed:
            high = height >= self.threshold
            self.samples = self.samples + 1 if high else 0
            # Count elapsed intervals since the first qualifying sample.
            elapsed = (self.samples - 1) * scene.config.step_dt
            self.passed = elapsed >= self.hold_s or isclose(elapsed, self.hold_s)
        return self.passed


class PickPlaceVerifier:
    """Check that the cube was grasped and now rests on the tray after release."""

    def validate(self, scene):
        if not hasattr(scene.entities["cube"], "grasped"):
            raise ValueError("The placement verifier requires cube.grasped")
        if not callable(getattr(scene.entities["tray"], "supports", None)):
            raise TypeError("The placement verifier requires tray.supports(cube)")

    def reset(self, scene):
        self.grasped = False

    def check(self, scene):
        cube = scene.entities["cube"]
        self.grasped = self.grasped or cube.grasped
        return (
            self.grasped and not cube.grasped and scene.entities["tray"].supports(cube)
        )
