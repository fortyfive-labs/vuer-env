"""Host registered simulation environments with the vuer-env WebSocket protocol."""

import argparse
import asyncio
import hmac
import logging
import os
import ssl

from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

from .. import registry
from ..interface import describe_env
from ..protocol import MAX_MESSAGE_BYTES, VERSION, ProtocolError, decode, encode, plain
from ..spaces import from_wire

log = logging.getLogger(__name__)


def serve_simulation(
    env_id, *, token, host="127.0.0.1", port=8767, tls=None, max_clients=1
):
    """Return an async server context. Each authenticated client owns an environment."""
    if registry.get(env_id).kind != "sim":
        raise ValueError(f"{env_id!r} is not registered as a simulator")
    if not token or max_clients < 1:
        raise ValueError("A token and a positive client limit are required")
    if tls is None and host not in ("127.0.0.1", "::1", "localhost"):
        raise ValueError("Supply TLS when listening outside loopback")
    expected_token = token.encode()
    clients = 0

    async def handler(connection):
        nonlocal clients
        env = None
        admitted = False
        sequence = 0

        async def reply(ok, **data):
            await connection.send(
                encode({"v": VERSION, "id": sequence, "ok": ok, **data})
            )

        try:
            frame = decode(await asyncio.wait_for(connection.recv(), 2.0))
            args = _arguments(frame, sequence)
            supplied = args.get("token")
            if (
                frame["op"] != "auth"
                or set(args) != {"token"}
                or not isinstance(supplied, str)
                or not hmac.compare_digest(supplied.encode(), expected_token)
            ):
                await reply(False, error="Authentication rejected")
                return
            if clients >= max_clients:
                await reply(False, error="Simulation server is at capacity")
                return
            clients += 1
            admitted = True
            await reply(
                True,
                result={
                    "backend_kind": "sim",
                    "describe": True,
                    "simulation_startup": True,
                },
            )
            async for payload in connection:
                frame = decode(payload)
                request = frame.get("id")
                if type(request) is not int or not sequence < request < 2**53:
                    raise ProtocolError("Request ids must increase")
                args = _arguments(frame, request)
                sequence = request
                op = frame["op"]
                if op == "close" and not args:
                    closing, env = env, None
                    if closing is not None:
                        await closing.close()
                    await reply(True, result={})
                    return
                try:
                    if env is None:
                        if op != "describe" or args:
                            raise ProtocolError(
                                "Describe the simulation before using it"
                            )
                        env = await registry.make_async(env_id)
                        if env.spec is None or env.spec.backend != "sim":
                            raise ValueError(
                                f"{env_id!r} did not construct a simulator"
                            )
                    result = await _dispatch(env, op, args)
                except (ValueError, TypeError):
                    log.debug("Simulation operation rejected", exc_info=True)
                    await reply(False, error="Simulation operation rejected")
                    return
                try:
                    await reply(True, result=plain(result))
                except ProtocolError:
                    await reply(
                        False,
                        error="Simulation response cannot be represented by the wire protocol",
                    )
                    return
        except (ConnectionClosed, asyncio.TimeoutError):
            pass
        except (ProtocolError, ValueError, TypeError):
            log.debug("Invalid simulation request", exc_info=True)
            await connection.close(code=1008, reason="Invalid simulation request")
        except Exception:
            log.exception("Simulation operation failed")
            if sequence > 0:
                try:
                    await reply(False, error="Simulation operation failed")
                except ConnectionClosed:
                    pass
        finally:
            try:
                if env is not None:
                    await env.close()
            finally:
                if admitted:
                    clients -= 1

    return serve(
        handler,
        host,
        port,
        ssl=tls,
        max_size=MAX_MESSAGE_BYTES,
        max_queue=4,
        compression=None,
        close_timeout=1,
    )


def _arguments(frame, request):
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


async def _dispatch(env, op, args):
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


def add_service_options(parser):
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8767)
    parser.add_argument("--max-clients", type=int, default=1)
    parser.add_argument("--cert", help="TLS certificate chain")
    parser.add_argument("--key", help="TLS private key")


def run_service(env_id, args):
    token = os.environ.get("VUER_ENV_TOKEN")
    if not token:
        raise ValueError("Set VUER_ENV_TOKEN")
    if bool(args.cert) != bool(args.key):
        raise ValueError("Pass both --cert and --key for TLS")

    tls = None
    if args.cert:
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(args.cert, args.key)

    async def run():
        async with serve_simulation(
            env_id,
            token=token,
            host=args.host,
            port=args.port,
            tls=tls,
            max_clients=args.max_clients,
        ):
            await asyncio.Future()

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("env_id")
    add_service_options(parser)
    args = parser.parse_args()
    try:
        run_service(args.env_id, args)
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
