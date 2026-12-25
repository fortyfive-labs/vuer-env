"""Run with python examples/expert.py from the package directory."""

from vuer_lab.expert import replay, script

if __name__ == "__main__":
    demo = script("demo.json", seed=7)
    result = replay("demo.json")
    assert result == demo
    print(result)
