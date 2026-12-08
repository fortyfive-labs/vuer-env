"""Simulation operations shared by the WebSocket and shared-memory servers.

Both servers validate requests and run operations here, so a registered
environment answers ``describe``, ``ping``, ``reset`` and ``step`` the same way
whichever transport carries the frames.
"""

from ..interface import describe_env
from ..protocol import ProtocolError
from ..spaces import from_wire


def arguments(frame, request):
    args = frame.get("args")
    if (
        set(frame) != {"v", "id", "op", "args"}
        or type(frame["id"]) is not int
        or frame["id"] != request
        or not isinstance(frame["op"], str)
        or not isinstance(args, dict)
    ):
        raise ProtocolError("Invalid simulation request")
    return args


async def dispatch(env, op, args):
    if op == "describe" and not args:
        return describe_env(env)
    if op == "ping" and not args:
        return {}
    if op == "reset" and args.keys() <= {"seed", "options"}:
        observation, info = await env.reset(**args)
        return {"observation": observation, "info": info}
    if op == "step" and "action" in args and args.keys() <= {"action", "modes", "dt"}:
        args["action"] = from_wire(args["action"], env.action_space)
        observation, reward, terminated, truncated, info = await env.step(**args)
        return {
            "observation": observation,
            "reward": reward,
            "terminated": terminated,
            "truncated": truncated,
            "info": info,
        }
    raise ProtocolError("Unknown simulation operation")
