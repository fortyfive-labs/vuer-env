"""Check the signal bindings for a new recording or a numeric MCAP export.

This file also runs standalone. JSON uses the standard library. Install PyYAML
for composition.yaml and mcap for the optional Vuer Lab numeric MCAP check.
"""

import argparse
import json
from collections.abc import Mapping
from pathlib import Path

_KINDS = {"joints", "links", "frames", "sensors", "actuators"}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _vector(name, spec, width):
    parts = spec.get("components")
    if (
        not isinstance(parts, list)
        or len(parts) != width
        or not all(map(_text, parts))
        or len(set(parts)) != width
    ):
        raise ValueError(f"{name}: specify {width} distinct components in saved order")
    units = spec.get("units")
    if "unit" in spec and "units" in spec:
        raise ValueError(f"{name}: specify unit or units, not both")
    if not _text(spec.get("unit")) and not (
        isinstance(units, list) and len(units) == width and all(map(_text, units))
    ):
        raise ValueError(f"{name}: supply a common unit or one unit per component")


def validate_signals(signals, widths):
    """Require one binding per recorded numeric component, before writing.

    Pass actual widths keyed by the original column or topic. Check the whole
    collection again after opening it. This checks the mapping, not the physics
    or the correctness of the source ordering.
    """
    if not isinstance(signals, Mapping) or not signals:
        raise ValueError("Missing metadata.signals")
    if not isinstance(widths, Mapping) or not widths:
        raise ValueError("Missing numeric columns")
    used = {}
    for column, width in widths.items():
        if not _text(column) or type(width) is not int or width < 1:
            raise ValueError(f"Invalid column or width for {column!r}")
        used[column] = set()
    for name, spec in signals.items():
        path = name.split(".") if isinstance(name, str) else []
        if (
            len(path) < 4
            or path[0] not in ("robots", "entities")
            or (len(path) != 4 and (len(path) < 6 or path[-4] not in _KINDS))
            or path[-1] not in ("measured", "target")
            or any(not p or "/" in p or any(c.isspace() for c in p) for p in path)
        ):
            raise ValueError(
                f"{name!r}: expected a dotted signal such as robots.arm.joints.j1.position.measured"
            )
        if not isinstance(spec, Mapping):
            raise TypeError(f"{name}: expected a binding")
        column, width = spec.get("column"), spec.get("width")
        if not _text(column) or type(width) is not int or widths.get(column) != width:
            raise ValueError(f"{name}: unknown column or wrong width for {column!r}")
        indices = used[column]
        if "frame" in spec and not _text(spec["frame"]):
            raise ValueError(f"{name}: invalid reference frame")
        if path[-2] == "pose" and (
            "index" in spec or not _text(spec.get("frame")) or width < 2
        ):
            raise ValueError(f"{name}: save the complete pose and its reference frame")
        if "index" in spec or width == 1:
            i = spec.get("index", 0)
            if type(i) is not int or not 0 <= i < width:
                raise ValueError(f"{name}: invalid component index")
            if "components" in spec or "units" in spec:
                raise ValueError(f"{name}: use a single unit for a scalar")
            if not _text(spec.get("unit")):
                raise ValueError(f"{name}: missing unit")
            if None in indices or i in indices:
                raise ValueError(f"{name}: duplicate binding for {column}[{i}]")
            indices.add(i)
        else:
            if "unit" in spec and not _text(spec["unit"]):
                raise ValueError(f"{name}: missing unit")
            _vector(name, spec, width)
            if indices:
                raise ValueError(f"{name}: duplicate binding for {column}")
            indices.add(None)
    for column, indices in used.items():
        if None not in indices and len(indices) != widths[column]:
            raise ValueError(
                f"{column}: bound {len(indices)} of {widths[column]} components"
            )


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate key {key!r}")
        result[key] = value
    return result


def _load(path):
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() not in (".yml", ".yaml"):
        return json.loads(text, object_pairs_hook=_unique)
    import yaml

    class Loader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            return _unique(self.construct_pairs(node, deep=deep))

    try:
        return yaml.load(text, Loader=Loader)
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in {path}") from e


def _mcap_widths(path):
    from mcap.reader import make_reader

    with path.open("rb") as f:
        reader = make_reader(f, validate_crcs=True)
        summary = reader.get_summary()
        records = [r for r in reader.iter_metadata() if r.name == "episode_metadata"]
        if not summary or len(records) != 1:
            raise ValueError("Expected an indexed Vuer Lab numeric MCAP")
        episode = json.loads(records[0].metadata["json"], object_pairs_hook=_unique)
        if episode["format"] != "vuer_lab.numeric/1":
            raise ValueError("Unsupported numeric MCAP format")
        widths = {k: v["width"] for k, v in episode["tracks"].items()}
        topics = [c.topic for c in summary.channels.values()]
        if len(topics) != len(widths) or set(topics) != set(widths):
            raise ValueError("MCAP topics disagree with the numeric tracks")
        return widths


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "manifest", type=Path, help="composition.yaml or equivalent JSON"
    )
    parser.add_argument("--mcap", type=Path, help="check the exported numeric topics")
    parser.add_argument(
        "--out", type=Path, help="write a new JSON sidecar for just those topics"
    )
    args = parser.parse_args(argv)
    if args.out and not args.mcap:
        parser.error("--out requires --mcap")
    try:
        manifest = _load(args.manifest)
        widths = {k: v["size"] for k, v in manifest["columns"].items()}
        signals = manifest.get("metadata", {}).get("signals")
        validate_signals(signals, widths)
        if args.mcap:
            widths = _mcap_widths(args.mcap)
            signals = {k: v for k, v in signals.items() if v["column"] in widths}
            validate_signals(signals, widths)
        if args.out:
            fields = (
                "column",
                "width",
                "index",
                "unit",
                "units",
                "frame",
                "components",
            )
            filtered = {
                k: {f: v[f] for f in fields if f in v} for k, v in signals.items()
            }
            sidecar = {
                "columns": {k: {"size": n} for k, n in widths.items()},
                "metadata": {"signals": filtered},
            }
            text = json.dumps(sidecar, indent=2, allow_nan=False)
            with args.out.open("x", encoding="utf-8") as f:
                f.write(text + "\n")
    except (KeyError, ValueError, TypeError, AttributeError, ImportError, OSError) as e:
        parser.error(str(e))
    print(f"Signals checked: {len(signals)}. Numeric columns: {len(widths)}.")


if __name__ == "__main__":
    main()
