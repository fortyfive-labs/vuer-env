"""Record, replay, train and evaluate the YAM pick-and-place example."""

import argparse
import json
from pathlib import Path

from imitation import run


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    record = commands.add_parser("record", help="record expert demonstrations")
    record.add_argument("--source", choices=["expert"], default="expert")
    replay = commands.add_parser("replay", help="inspect a recorded episode")
    replay.add_argument("--episode", required=True)
    replay.add_argument("--mode", choices=["playback", "resimulate"], default="playback")
    replay.add_argument("--add", choices=["box"])
    train = commands.add_parser("train", help="fit the clone to the demonstrations")
    evaluate = commands.add_parser("evaluate", help="compare the clone with the expert")
    evaluate.add_argument("--compare", choices=["expert"], default="expert")
    evaluate.add_argument("--split", choices=["test"], default="test")
    for command in (record, replay, train, evaluate):
        command.add_argument("config", type=Path)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(run(args), indent=2))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
