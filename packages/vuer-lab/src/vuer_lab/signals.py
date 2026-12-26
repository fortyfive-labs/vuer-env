"""Stable names for numeric signals in recorded trajectories.

A signal names a physical quantity. Its binding describes where this episode
stored the samples. Keep the binding next to the data in metadata["signals"].
"""

from collections.abc import Iterable, Mapping
from typing import Literal

import numpy as np

from .check_signals import validate_signals


def _segment(value: str) -> str:
    if (
        not isinstance(value, str)
        or not value
        or any(c in "./" or c.isspace() for c in value)
    ):
        raise ValueError(f"Expected a single signal name segment, got {value!r}")
    return value


def _path(value: str) -> None:
    if not isinstance(value, str):
        raise TypeError("Expected a dotted signal name")
    for part in value.split("."):
        _segment(part)


def joint_signals(
    owner: str,
    column: str,
    names: Iterable[str],
    *,
    role: Literal["measured", "target"],
    unit: str,
    quantity: str = "position",
) -> dict[str, dict]:
    """Bind a joint vector in its own saved order. Use a separate call per vector.

    Only use a target joint position for a control that represents that quantity.
    A torque or a coupled gripper command cannot supply individual finger angles.
    """
    _path(owner)
    _segment(quantity)
    if role not in ("measured", "target"):
        raise ValueError("Expected measured or target")
    if (
        not isinstance(column, str)
        or not column
        or not isinstance(unit, str)
        or not unit
    ):
        raise ValueError("Specify the source column and joint unit")
    if isinstance(names, str):
        raise TypeError("Pass joint names in column order")
    order = tuple(_segment(name) for name in names)
    if not order or len(set(order)) != len(order):
        raise ValueError("Expected distinct joint names in column order")
    return {
        f"{owner}.joints.{joint}.{quantity}.{role}": {
            "column": column,
            "index": i,
            "width": len(order),
            "unit": unit,
        }
        for i, joint in enumerate(order)
    }


def recording_signals(columns: Mapping[str, np.ndarray], *groups: Mapping) -> dict:
    """Check all numeric columns and combine their bindings before recording.

    Pass each group separately so a repeated signal cannot silently replace an
    earlier one. This check is for new recordings. Use read_signals for partial
    selections and older recordings.
    """
    result = {}
    for group in groups:
        for name, spec in group.items():
            if name in result:
                raise ValueError(f"Duplicate signal {name!r}")
            result[name] = spec
    widths = {}
    for column, values in columns.items():
        if values.ndim != 2:
            raise ValueError(f"Expected [sample, component] for {column!r}")
        widths[column] = values.shape[1]
    validate_signals(result, widths)
    return result


def read_signals(
    columns: Mapping[str, np.ndarray],
    signals: Mapping[str, Mapping],
    prefix: str = "",
) -> dict[str, np.ndarray]:
    """Resolve a complete name or subtree to [sample, component] array views.

    An omitted index selects the whole vector, for example a link pose.
    Missing names, columns and mismatched widths fail instead of falling back
    to the column order of a different episode.
    """
    if prefix != "":
        _path(prefix)
    result = {}
    for name, spec in signals.items():
        _path(name)
        if prefix and name != prefix and not name.startswith(prefix + "."):
            continue
        values = columns[spec["column"]]
        width = spec["width"]
        if (
            type(width) is not int
            or width < 1
            or values.ndim != 2
            or values.shape[1] != width
        ):
            raise ValueError(f"Unexpected column width for {name}")
        if "index" in spec:
            index = spec["index"]
            if type(index) is not int or not 0 <= index < width:
                raise ValueError(f"Invalid component index for {name}")
            values = values[:, index : index + 1]
        result[name] = values
    if not result:
        raise KeyError(prefix)
    return result
