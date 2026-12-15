import pytest
from vuer_env.playback import playback


class Clip:
    tick_s = 0.002

    def __init__(self):
        self.time = 0.0

    def step(self, action, *, dt_s):
        action.clear()
        self.time += dt_s
        return self.time

    def restore_measured(self, row):
        return row["q_measured"]


def test_clip():
    env = Clip()
    rows = [{"time_s": 42.0, "action": {"q": 2}}, {"time_s": 42.02, "action": {}}]
    assert list(playback(env, rows, end_s=42.03)) == [(rows[0], 0.02), (rows[1], 0.03)]
    assert rows[0]["action"]["q"] == 2
    state = dict(time_s=0.4, q_measured=3, q_commanded=2)
    assert list(playback(env, [state], mode="states")) == [(state, 3)]


@pytest.mark.parametrize("end", [0, 0.001, 0.011, float("nan"), float("inf"), None])
def test_preflight(end):
    env = Clip()
    with pytest.raises(ValueError):
        list(playback(env, [dict(time_s=t, action={}) for t in (0, 0.01)], end_s=end))
    assert env.time == 0
