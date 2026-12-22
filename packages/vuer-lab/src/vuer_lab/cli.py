"""Command-line entry points for one run, sweeps, and policy evaluation."""

import argparse
import json
from pathlib import Path

from .config import configured, launch_config, sweep


def read_object(path):
    values = json.loads(path.read_text())
    if not isinstance(values, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return values


def main(argv=None):
    parser = argparse.ArgumentParser(prog="vuer-lab", description=__doc__)
    parser.add_argument(
        "--bundle", type=Path, help="register a locally downloaded task bundle"
    )
    parser.add_argument("--task", help="select a task from the bundle")
    commands = parser.add_subparsers(dest="command", required=True)
    train_parser = commands.add_parser("train", help="train one policy")
    train_parser.add_argument("config", type=Path)
    record = commands.add_parser("record", help="record YAM demonstrations")
    record.add_argument("config", type=Path)
    record.add_argument("--source", choices=["expert"], default="expert")
    replay = commands.add_parser("replay", help="inspect a recorded YAM episode")
    replay.add_argument("config", type=Path)
    replay.add_argument("--episode", required=True)
    replay.add_argument(
        "--mode", choices=["playback", "resimulate"], default="playback"
    )
    replay.add_argument("--add", choices=["box"])
    evaluate_parser = commands.add_parser("evaluate", help="compare YAM policies")
    evaluate_parser.add_argument("config", type=Path)
    evaluate_parser.add_argument("--compare", choices=["expert"], default="expert")
    evaluate_parser.add_argument("--split", choices=["test"], default="test")
    sweep_parser = commands.add_parser(
        "sweep", help="generate a Cartesian sweep as JSONL"
    )
    sweep_parser.add_argument("config", type=Path)
    sweep_parser.add_argument("axes", type=Path)
    sweep_parser.add_argument(
        "--run", action="store_true", help="train each generated run locally"
    )
    launch = commands.add_parser("launch", help="execute a saved, resolved sweep plan")
    launch.add_argument("plan", type=Path)
    play = commands.add_parser("play", help="evaluate a saved policy")
    play.add_argument("checkpoint", type=Path)
    play.add_argument("--target", help="override the target saved in params.json")
    play.add_argument("--seed", type=int, default=0)
    play.add_argument("--steps", type=int, default=1000)
    commands.add_parser("envs", help="list installed local environments")
    serve = commands.add_parser(
        "serve",
        help="serve a simulation to a trainer in another container or on another machine",
    )
    serve.add_argument("target", nargs="?", help="registered environment ID")
    serve.add_argument(
        "--socket",
        help="serve over shared memory on this Unix socket (shm://SOCKET) instead of WebSocket",
    )
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8767)
    serve.add_argument("--max-clients", type=int, default=1)
    serve.add_argument("--cert", help="TLS certificate chain")
    serve.add_argument("--key", help="TLS private key")
    args = parser.parse_args(argv)

    try:
        if args.command in ("record", "replay", "evaluate") or (
            args.command == "train" and args.config.suffix.lower() in (".yaml", ".yml")
        ):
            if args.task or args.bundle:
                raise ValueError(
                    "Specify the task and bundle in the pick-place YAML files"
                )
            try:
                from .imitation import run
            except ModuleNotFoundError as error:
                raise ValueError(
                    "Install vuer-lab[pick-place] for the YAM example"
                ) from error
            print(json.dumps(run(args), indent=2))
            return

        target, bundle_ref = None, ""
        if args.task and not args.bundle:
            raise ValueError("--task requires --bundle")
        if args.bundle:
            from .bundles import register_bundle

            target, bundle_ref = register_bundle(args.bundle, args.task)

        def training_values(path):
            values = read_object(path)
            if target:
                if values.get("target", target) != target:
                    raise ValueError(
                        f"Training target must match the bundle's registered task {target!r}"
                    )
                if bundle_ref and values.get("bundle_ref", bundle_ref) != bundle_ref:
                    raise ValueError(
                        f"Configured bundle_ref must match the downloaded task {bundle_ref!r}"
                    )
                values["target"] = target
                if bundle_ref:
                    values["bundle_ref"] = bundle_ref
            return values

        if args.command == "envs":
            from vuer_env import registry

            print(json.dumps(registry.list(), indent=2))
        elif args.command == "serve":
            if not target and not args.target:
                raise ValueError("Specify an environment ID or use --bundle")
            if target and args.target and target != args.target:
                raise ValueError(
                    f"Service target must match the bundle's task {target!r}"
                )
            if args.socket:
                from vuer_env.transport import shm_server

                if args.cert or args.key:
                    raise ValueError("--cert and --key apply to WebSocket serving only")
                shm_server.run_service(
                    target or args.target, args.socket, max_clients=args.max_clients
                )
            else:
                from vuer_env.transport.server import run_service

                run_service(target or args.target, args)
        elif args.command == "train":
            from .training import train

            print(train(configured(training_values(args.config), source=args.config)))
        elif args.command == "sweep":
            plan = sweep(
                training_values(args.config), read_object(args.axes), source=args.config
            )
            if args.run:
                from .training import train

                for cfg in plan:
                    print(train(cfg))
            else:
                for cfg in plan:
                    print(json.dumps(vars(cfg)))
        elif args.command == "launch":
            from .training import train

            records = [
                json.loads(line)
                for line in args.plan.read_text().splitlines()
                if line.strip()
            ]
            if not records or any(
                not isinstance(row, dict) or not row.get("output") for row in records
            ):
                raise ValueError(
                    "Expected a saved sweep plan with resolved output paths"
                )
            runs = [launch_config(row) for row in records]
            outputs = {cfg.output for cfg in runs}
            dash_paths = [cfg.dash_prefix for cfg in runs if cfg.dash_prefix]
            if len(outputs) != len(runs) or len(set(dash_paths)) != len(dash_paths):
                raise ValueError("Saved sweep plan contains duplicate run paths")
            if target and any(cfg.target != target for cfg in runs):
                raise ValueError(
                    f"Plan targets must match the bundle's registered task {target!r}"
                )
            if bundle_ref and any(cfg.bundle_ref != bundle_ref for cfg in runs):
                raise ValueError(
                    f"Plan bundle_ref must match the downloaded task {bundle_ref!r}"
                )
            for cfg in runs:
                print(train(cfg))
        else:
            from .training import evaluate

            evaluation_target = (
                args.target
                or target
                or read_object(args.checkpoint.parent / "params.json")["target"]
            )
            print(
                json.dumps(
                    evaluate(
                        evaluation_target,
                        args.checkpoint,
                        seed=args.seed,
                        steps=args.steps,
                    )
                )
            )
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
