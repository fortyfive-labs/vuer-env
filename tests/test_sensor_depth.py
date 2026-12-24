import unittest

import numpy as np

from vuer_env.sensors import CameraCalibration, FisheyeIntrinsics, SensorSuite


def camera(mode="axial_z"):
    lens = FisheyeIntrinsics(3, 1, 1, 1, 1, 0, (1,) * 8)
    return CameraCalibration(mode, "arm", lens, (0,) * 3, (0,) * 3, depth_mode=mode)


class DepthTest(unittest.TestCase):
    def setUp(self):
        self.suite = SensorSuite((camera(), camera("ray_range")))

    def test_plane(self):
        ray_z = [[0.5, 1, 0.5]]
        z, mask = self.suite.depth(
            "axial_z", [[4, 2, 4]], source="ray_range", ray_z=ray_z
        )
        np.testing.assert_array_equal(z, [[2, 2, 2]])
        self.assertTrue(mask.all())
        self.assertEqual(z.dtype, np.float32)
        r, ok = self.suite.depth("ray_range", z, source="axial_z", ray_z=ray_z)
        np.testing.assert_array_equal(r, [[4, 2, 4]])
        self.assertTrue(ok.all())

    def test_borrowed_source_and_invalid_samples(self):
        src = np.array([[1, np.inf, 2]], dtype=np.float32)
        src.flags.writeable = False
        z, valid = self.suite.depth(
            "axial_z", src, source="axial_z", valid=[[True, True, False]]
        )
        np.testing.assert_array_equal(z, [[1, 0, 0]])
        np.testing.assert_array_equal(valid, [[True, False, False]])
        self.assertFalse(np.shares_memory(z, src))
        _, mask = self.suite.depth(
            "ray_range", [[1, 1, 1]], source="axial_z", ray_z=[[0, -1, np.nan]]
        )
        self.assertFalse(mask.any())

    def test_reject_ambiguous_inputs(self):
        with self.assertRaises(ValueError):
            camera("unknown")
        for args in (
            {"source": "ray_range"},
            {"source": "unknown"},
            {"source": "axial_z", "valid": [[True]]},
        ):
            with self.assertRaises(ValueError):
                self.suite.depth("axial_z", [[1, 2, 3]], **args)
