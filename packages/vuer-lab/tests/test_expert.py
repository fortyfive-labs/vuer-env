import json

import pytest

from vuer_lab import expert
from vuer_lab.cli import main


def test_episode(tmp_path, monkeypatch):
    path = tmp_path / "demo.json"
    episode = expert.script(path, seed=7)
    assert episode == json.loads(path.read_text())
    assert episode["initial_state"] == 7
    assert [s["state"] for s in episode["steps"]] == [6, 5, 4]
    assert [s["reward"] for s in episode["steps"]] == [0, 0, 1]
    assert [s["terminated"] for s in episode["steps"]] == [False, False, True]
    assert not any(s["truncated"] for s in episode["steps"])
    monkeypatch.setattr(
        expert, "scripted_policy", lambda _: pytest.fail("script called")
    )
    assert expert.replay(path) == episode


def test_replay_nonexpert_actions(tmp_path):
    path = tmp_path / "demo.json"
    episode = expert.script(path)
    # Walk away from the goal and stay at the boundary until timeout.
    episode["steps"] = [
        {
            "action": 1,
            "state": 8,
            "reward": 0.0,
            "terminated": False,
            "truncated": i == 7,
        }
        for i in range(8)
    ]
    path.write_text(json.dumps(episode))
    assert expert.replay(path) == episode


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d.update(format="other"),
        lambda d: d.update(seed=True),
        lambda d: d.update(initial_state=5),
        lambda d: d.update(steps=[]),
        lambda d: d["steps"].pop(),
        lambda d: d["steps"].append(d["steps"][-1]),
        lambda d: d["steps"][0].update(action=True),
        lambda d: d["steps"][0].update(action=2),
        lambda d: d["steps"][0].update(action=1),
        lambda d: d["steps"][0].update(state=5),
        lambda d: d["steps"][0].update(reward=float("nan")),
        lambda d: d["steps"][0].update(reward=1.0),
        lambda d: d["steps"][0].update(terminated=True),
        lambda d: d["steps"][0].update(truncated=0),
        lambda d: d["steps"][0].pop("state"),
    ],
)
def test_bad_demo(tmp_path, change):
    path = tmp_path / "demo.json"
    data = expert.script(path)
    change(data)
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        expert.replay(path)


def test_cli(tmp_path, capsys):
    path = tmp_path / "demo.json"
    main(["expert", "script", "--seed", "1", "--output", str(path)])
    summary = json.loads(capsys.readouterr().out)
    assert summary["seed"] == 1 and summary["action"] == 1
    main(["expert", "replay", str(path)])
    assert json.loads(capsys.readouterr().out) == dict(summary, mode="replay")
    path.write_text("{")
    with pytest.raises(SystemExit) as error:
        main(["expert", "replay", str(path)])
    assert error.value.code == 2
    assert "Traceback" not in capsys.readouterr().err
