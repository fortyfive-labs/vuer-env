"""Writers must bind each numeric component exactly once."""

import json

import numpy as np
import pytest
from vuer_lab import check_signals
from vuer_lab.signals import joint_signals, read_signals, recording_signals

HAND = "robots.rizon.hand"
Q = "/robots/rizon/hand/joints"
U = "/robots/rizon/hand/ctrl"
LEFT = HAND + ".joints.left_1.position"
POSE = HAND + ".links.hand_base.pose.measured"
COLUMNS = {Q: np.array([[0.32, 0.24]]), U: np.array([[0.25, 0.4]])}
MEASURED = joint_signals(HAND, Q, ["left_1", "right_1"], role="measured", unit="rad")
TARGET = joint_signals(HAND, U, ["right_1", "left_1"], role="target", unit="rad")


def test_reordered_target_and_measurement():
    bindings = recording_signals(COLUMNS, MEASURED, TARGET)
    restored = read_signals(COLUMNS, json.loads(json.dumps(bindings)), LEFT)
    assert restored[LEFT + ".measured"].item() == 0.32
    assert restored[LEFT + ".target"].item() == 0.4
    # A measured-only recording must not invent an action.
    assert recording_signals({Q: COLUMNS[Q]}, MEASURED) == MEASURED


def test_coverage():
    with pytest.raises(ValueError, match="Duplicate signal"):
        recording_signals(COLUMNS, MEASURED, TARGET, TARGET)
    with pytest.raises(ValueError, match="duplicate binding"):
        recording_signals(
            COLUMNS, MEASURED, {LEFT + ".target": MEASURED[LEFT + ".measured"]}
        )
    with pytest.raises(ValueError, match="0 of 2"):
        recording_signals(COLUMNS, MEASURED)
    with pytest.raises(ValueError, match="1 of 2"):
        recording_signals(
            COLUMNS, MEASURED, {LEFT + ".target": TARGET[LEFT + ".target"]}
        )
    with pytest.raises(ValueError, match="sample, component"):
        recording_signals({Q: COLUMNS[Q][0]}, MEASURED)
    with pytest.raises(ValueError, match="metadata.signals"):
        recording_signals(COLUMNS)


@pytest.mark.parametrize(
    "change",
    [
        {"index": False},
        {"index": 2},
        {"width": 1},
        {"unit": ""},
        {"column": "robots.rizon.hand.joints"},
    ],
)
def test_bad_binding(change):
    changed = dict(MEASURED)
    changed[LEFT + ".measured"] = {**changed[LEFT + ".measured"], **change}
    with pytest.raises(ValueError):
        recording_signals(COLUMNS, changed, TARGET)


@pytest.mark.parametrize(
    "key",
    [
        "robots..arm.position.target",
        "robots.rizon.hand.joints.position.measured",
        "robots.rizon.hand.joinnts.left_1.position.measured",
        "robots/arm/joints/q.position.target",
        "robots.arm.joints.my joint.position.target",
        "left_1.position.measured",
        "robots.arm.joints.left_1.position",
    ],
)
def test_bad_name(key):
    with pytest.raises(ValueError, match="dotted"):
        check_signals.validate_signals(
            {key: {"column": Q, "unit": "rad", "width": 1}}, {Q: 1}
        )


def test_vectors_and_original_names():
    pose = {
        "column": "base.pose",
        "width": 7,
        "frame": "world",
        "units": ["m"] * 3 + ["1"] * 4,
        "components": ["x", "y", "z", "qw", "qx", "qy", "qz"],
    }
    force = {"column": "force", "width": 3, "components": ["x", "y", "z"], "unit": "N"}
    bindings = {POSE: pose, "robots.rizon.sensors.wrist.force.measured": force}
    check_signals.validate_signals(bindings, {"base.pose": 7, "force": 3})
    for change in (
        {"frame": ""},
        {"index": 0, "unit": "rad"},
        {"components": ["x"] * 7},
        {"units": ["m"]},
    ):
        with pytest.raises(ValueError):
            check_signals.validate_signals({POSE: {**pose, **change}}, {"base.pose": 7})


def test_standalone_rejects_duplicate_keys(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text('{"columns":{},"columns":{}}')
    with pytest.raises(ValueError, match="Duplicate key"):
        check_signals._load(path)


def test_export_only_selected_topics(tmp_path, monkeypatch):
    # The MCAP adapter supplies literal names and widths from the file.
    signals = recording_signals(COLUMNS, MEASURED, TARGET)
    signals[LEFT + ".measured"] = {**signals[LEFT + ".measured"], "extra": "private"}
    path = tmp_path / "run.json"
    path.write_text(
        json.dumps(
            {
                "metadata": {"signals": signals, "notes": "private"},
                "columns": {k: {"size": 2} for k in COLUMNS},
            }
        )
    )
    out = tmp_path / "episode.mcap.signals.json"
    monkeypatch.setattr(check_signals, "_mcap_widths", lambda _: {Q: 2})
    args = [str(path), "--mcap", "trial.mcap", "--out", str(out)]
    check_signals.main(args)
    check_signals.main([str(out)])
    assert json.loads(out.read_text()) == {
        "columns": {Q: {"size": 2}},
        "metadata": {"signals": MEASURED},
    }
    with pytest.raises(SystemExit):
        check_signals.main(args)
    monkeypatch.setattr(check_signals, "_mcap_widths", lambda _: {Q: 1})
    with pytest.raises(SystemExit):
        check_signals.main(args[:3])


def test_standalone_explains_a_missing_map(tmp_path, capsys):
    path = tmp_path / "old.json"
    path.write_text(json.dumps({"columns": {Q: {"size": 2}}}))
    with pytest.raises(SystemExit):
        check_signals.main([str(path)])
    assert "Missing metadata.signals" in capsys.readouterr().err


def test_indexed_mcap_checks_literal_topics(tmp_path):
    writer = pytest.importorskip("mcap.writer")
    path = tmp_path / "angles.mcap"
    with path.open("wb") as stream:
        out = writer.Writer(stream)
        out.start()
        channel = out.register_channel(topic=Q, message_encoding="json", schema_id=0)
        meta = {"format": "vuer_lab.numeric/1", "tracks": {Q: {"width": 2}}}
        out.add_metadata("episode_metadata", {"json": json.dumps(meta)})
        out.add_message(channel, log_time=1, publish_time=1, data=b"[0.32, 0.24]")
        out.finish()
    assert check_signals._mcap_widths(path) == {Q: 2}
