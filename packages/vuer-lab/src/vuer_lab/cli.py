"""Command-line entry points for one run, sweeps, and policy evaluation."""

import argparse
import json
from pathlib import Path

from .config import configured, sweep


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
    sweep_parser = commands.add_parser(
        "sweep", help="generate a Cartesian sweep as JSONL"
    )
    sweep_parser.add_argument("config", type=Path)
    sweep_parser.add_argument("axes", type=Path)
    sweep_parser.add_argument(
        "--run", action="store_true", help="train each generated run locally"
    )
    play = commands.add_parser("play", help="evaluate a saved policy")
    play.add_argument("checkpoint", type=Path)
    play.add_argument("--target", help="override the target saved in params.json")
    play.add_argument("--seed", type=int, default=0)
    play.add_argument("--steps", type=int, default=1000)
    commands.add_parser("envs", help="list installed local environments")
    args = parser.parse_args(argv)

    try:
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
        elif args.command == "train":
            from .training import train

            print(train(configured(training_values(args.config))))
        elif args.command == "sweep":
            plan = sweep(training_values(args.config), read_object(args.axes))
            if args.run:
                from .training import train

                for cfg in plan:
                    print(train(cfg))
            else:
                for cfg in plan:
                    print(json.dumps(vars(cfg)))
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
