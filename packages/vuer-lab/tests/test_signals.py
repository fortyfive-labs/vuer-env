"""Stable field references must not depend on solver or Parquet column order."""

import json

import numpy as np
import pytest
from vuer_lab.signals import joint_signals, read_signals

HAND = "robots.rizon.hand"
Q = "/robots/rizon/hand/joints"
U = "/robots/rizon/hand/ctrl"
POSE = "/robots/rizon/hand/pose"


def test_reopen_a_recording_with_distinct_control_and_joint_orders(tmp_path):
    # A writer can put this mapping in either JSON or YAML metadata.
    signals = {
        **joint_signals(
            HAND, Q, ["left_1", "left_10", "right_1"], role="measured", unit="rad"
        ),
        **joint_signals(HAND, U, ["right_1", "left_1"], role="target", unit="rad"),
        f"{HAND}.links.hand_base.pose.measured": {
            "column": POSE,
            "width": 7,
            "frame": "world",
            "components": ["x", "y", "z", "qx", "qy", "qz", "qw"],
        },
    }
    path = tmp_path / "metadata.json"
    path.write_text(json.dumps({"signals": signals}))
    saved = json.loads(path.read_text())["signals"]
    columns = {
        POSE: np.array([[0, 0, 0, 0, 0, 0, 1], [1, 0, 0, 0, 0, 0, 1]]),
        U: np.array([[0.9, 0.5], [0.7, 0.6]]),
        Q: np.array([[0.4, 0.2, 0.8], [0.5, 0.3, 0.9]]),
    }
    finger = f"{HAND}.joints.left_1"
    pair = read_signals(columns, saved, finger)
    assert set(pair) == {finger + ".position.target", finger + ".position.measured"}
    np.testing.assert_array_equal(pair[finger + ".position.target"], [[0.5], [0.6]])
    np.testing.assert_array_equal(pair[finger + ".position.measured"], [[0.4], [0.5]])
    pose = f"{HAND}.links.hand_base.pose.measured"
    assert read_signals(columns, saved, pose)[pose] is columns[POSE]
    assert len(read_signals(columns, saved)) == 6
    with pytest.raises(KeyError):
        read_signals(columns, saved, f"{HAND}.joints.left_10.position.target")


def test_same_local_joint_on_two_instances_with_a_literal_dot_in_the_column():
    columns = {"left.state": np.array([[1.0]]), "right.state": np.array([[2.0]])}
    signals = {}
    for side in ("left", "right"):
        signals.update(
            joint_signals(
                "robots." + side, side + ".state", ["j1"], role="measured", unit="rad"
            )
        )
    left = read_signals(columns, signals, "robots.left")
    assert list(left) == ["robots.left.joints.j1.position.measured"]
    assert next(iter(left.values())).item() == 1


@pytest.mark.parametrize("names", [[], ["a", "a"], ["hand/a"], ["a.b"], [""]])
def test_invalid_joint_ids(names):
    with pytest.raises(ValueError):
        joint_signals(HAND, Q, names, role="measured", unit="rad")


def test_one_name_still_needs_a_sequence():
    with pytest.raises(TypeError):
        joint_signals(HAND, Q, "left_1", role="measured", unit="rad")


def test_reject_stale_bindings():
    columns = {Q: np.ones((3, 1))}
    key = f"{HAND}.joints.left_1.velocity.measured"
    names = joint_signals(
        HAND, Q, ["left_1"], role="measured", quantity="velocity", unit="rad/s"
    )
    for change in ({"index": -1}, {"index": 1}, {"index": False}, {"width": 2}):
        with pytest.raises(ValueError):
            read_signals(columns, {key: {**names[key], **change}})
    with pytest.raises(KeyError):
        read_signals({}, names)
    with pytest.raises(ValueError):
        read_signals(columns, names, "robots..rizon")
