"""Occupancy mapping as an env wrapper: one grid, one geometry convention.

``OccupancyMapWrapper`` wraps any ``Env`` (sim, real or replay) that observes
LiDAR clouds. Each new scan is moved into the map frame with a base pose and
integrated into a tiled log-odds grid. The wrapper adds ``obs["occupancy"]``
(metadata only; the cells are read with ``occupancy_tiles``).

Pose sources (``pose=``):

* ``"slam"``: ``obs["nav"]["pose"]`` of a SLAM wrapper below (lidar-slam).
* ``"odometry"``: the odometry of the observation (``odometry=``).
* a callable ``obs -> (x, y, yaw)``: for example the sim ground truth (tests).

``map_to_odom``: the map pose of the odometry frame, ``pose * inverse(odometry)``
at the same observation. It is computed with the odometry that ``odometry=``
reads, and ``obs["occupancy"]["odometry_topic"]`` names that stream. A renderer
that places the robot with odometry must use this value with that same stream
(two odometries of one robot drift apart).

Grid geometry (``GridGeometry``; the only definition, producer and renderers use it):

* The grid frame is ``origin`` = (x, y, yaw) in ``frame``.
* Tile (tx, ty) covers grid-frame x in [tx S, (tx + 1) S), y in [ty S, (ty + 1) S),
  S = ``tile_cells * resolution_m``.
* Cells are row-major: index = row * tile_cells + col. col grows with +x, row
  with +y; row 0 is the low-y edge. Cell (row, col) has its centre at
  (tx S + (col + 1/2) r, ty S + (row + 1/2) r).
* Values: 255 = unknown, else the occupancy in percent (0 to 100).
* ``rle``: (count, value) byte pairs of the tile_cells^2 values in index order.

Cell sources (``cells=``): ``None`` integrates the scans here (numpy; any
backend, replay and ``VecOccupancyMap``). A callable ``since -> {"resolution_m",
"tile_cells", "revision", "tiles"}`` delegates the cells to a SLAM grid below
that keeps them consistent after loop closures (lidar-slam ``map_tiles``); it
must use this geometry (checked on every read).

``VecOccupancyMap`` keeps one grid per env of a ``VecEnv``.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from copy import deepcopy
from dataclasses import dataclass
from typing import Protocol

import numpy as np

from .wrappers import Wrapper

UNKNOWN = 255
CONVENTION = (
    "row-major; col +x; row +y; row 0 at the low-y edge; "
    "cell centre at (col+0.5, row+0.5)*resolution"
)
Pose2 = tuple[float, float, float]


def compose(a: Pose2, b: Pose2) -> Pose2:
    """a * b for planar poses (x, y, yaw)."""
    c, s = math.cos(a[2]), math.sin(a[2])
    return (a[0] + c * b[0] - s * b[1], a[1] + s * b[0] + c * b[1], _wrap(a[2] + b[2]))


def inverse(a: Pose2) -> Pose2:
    c, s = math.cos(a[2]), math.sin(a[2])
    return (-c * a[0] - s * a[1], s * a[0] - c * a[1], _wrap(-a[2]))


def _wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


@dataclass(frozen=True)
class GridGeometry:
    """Where the cells are (see the module docstring)."""

    frame: str = "map"
    resolution_m: float = 0.05
    tile_cells: int = 64
    origin: Pose2 = (0.0, 0.0, 0.0)

    @property
    def tile_size_m(self) -> float:
        return self.tile_cells * self.resolution_m

    def describe(self) -> dict:
        return {
            "frame": self.frame,
            "resolution_m": self.resolution_m,
            "tile_cells": self.tile_cells,
            "origin": list(self.origin),
            "convention": CONVENTION,
            "unknown": UNKNOWN,
        }

    def to_grid(self, xy: np.ndarray) -> np.ndarray:
        """Frame xy -> grid-frame xy."""
        ox, oy, oyaw = self.origin
        c, s = math.cos(oyaw), math.sin(oyaw)
        d = np.asarray(xy, float) - (ox, oy)
        return np.c_[c * d[:, 0] + s * d[:, 1], -s * d[:, 0] + c * d[:, 1]]

    def to_frame(self, xy: np.ndarray) -> np.ndarray:
        """Grid-frame xy -> frame xy."""
        ox, oy, oyaw = self.origin
        c, s = math.cos(oyaw), math.sin(oyaw)
        xy = np.asarray(xy, float)
        return np.c_[ox + c * xy[:, 0] - s * xy[:, 1], oy + s * xy[:, 0] + c * xy[:, 1]]

    def cell_index(self, xy: np.ndarray) -> np.ndarray:
        """Global (ix, iy) cell indices of frame points."""
        return np.floor(self.to_grid(xy) / self.resolution_m).astype(np.int64)

    def cell_centres(self, tx: int, ty: int, rows, cols) -> np.ndarray:
        """Frame xy of the centres of cells (rows, cols) of tile (tx, ty)."""
        r, size = self.resolution_m, self.tile_size_m
        g = np.c_[
            tx * size + (np.asarray(cols) + 0.5) * r, ty * size + (np.asarray(rows) + 0.5) * r
        ]
        return self.to_frame(g)


def rle_encode(values: np.ndarray) -> bytes:
    v = np.asarray(values, np.uint8).ravel()
    if v.size == 0:
        return b""
    edges = np.flatnonzero(np.diff(v)) + 1
    starts = np.r_[0, edges]
    lengths = np.diff(np.r_[starts, v.size])
    out = bytearray()
    for start, n in zip(starts.tolist(), lengths.tolist(), strict=True):
        value = int(v[start])
        while n > 0:
            k = min(n, 255)
            out += bytes((k, value))
            n -= k
    return bytes(out)


def rle_decode(rle: bytes, cells: int) -> np.ndarray:
    pairs = np.frombuffer(bytes(rle), np.uint8).reshape(-1, 2)
    return np.repeat(pairs[:, 1], pairs[:, 0].astype(int))[: cells * cells].reshape(cells, cells)


class OccupancyGrid:
    """Tiled log-odds occupancy grid (numpy). ``integrate`` one scan at a time."""

    def __init__(
        self,
        geometry: GridGeometry | None = None,
        *,
        hit: float = 0.85,
        miss: float = -0.4,
        clamp: float = 4.0,
        max_rays: int = 4000,
    ):
        self.geometry = geometry or GridGeometry()
        self.hit, self.miss, self.clamp, self.max_rays = hit, miss, clamp, max_rays
        self.revision = 0
        self._logodds: dict[tuple[int, int], np.ndarray] = {}
        self._seen: dict[tuple[int, int], np.ndarray] = {}
        self._revisions: dict[tuple[int, int], int] = {}

    def clear(self) -> None:
        self._logodds.clear()
        self._seen.clear()
        self._revisions.clear()
        self.revision += 1

    def integrate(self, sensor_xy, points_xy: np.ndarray, *, max_range: float = 15.0) -> int:
        """One scan in the grid's frame: rays from ``sensor_xy`` to ``points_xy`` (N, 2).

        Endpoints within ``max_range`` are hits; the cells before them are free.
        Returns the number of rays used.
        """
        g, r = self.geometry, self.geometry.resolution_m
        pts = np.asarray(points_xy, float).reshape(-1, 2)
        pts = pts[np.all(np.isfinite(pts), axis=1)]
        if not len(pts):
            return 0
        sensor = np.asarray(sensor_xy, float).reshape(2)
        delta = pts - sensor
        dist = np.hypot(delta[:, 0], delta[:, 1])
        keep = dist > 1e-3
        pts, delta, dist = pts[keep], delta[keep], dist[keep]
        hit_mask = dist <= max_range
        # One ray per distinct endpoint cell (bounded work per scan).
        cells = g.cell_index(pts)
        _, first = np.unique(cells, axis=0, return_index=True)
        if len(first) > self.max_rays:
            first = np.sort(
                np.random.default_rng(self.revision).choice(first, self.max_rays, replace=False)
            )
        pts, delta, dist, hit_mask, cells = (
            pts[first],
            delta[first],
            dist[first],
            hit_mask[first],
            cells[first],
        )
        reach = np.minimum(dist, max_range)
        steps = np.maximum(1, np.ceil(reach / (0.5 * r)).astype(int))
        n = int(steps.max())
        frac = np.arange(n)[None, :] / steps[:, None]  # [0, 1) along each ray
        valid = frac < 1.0 - 1e-9
        unit = delta / dist[:, None]
        along = (reach[:, None] * frac)[valid]
        ray = np.repeat(np.arange(len(pts)), valid.sum(1))
        free_xy = sensor + unit[ray] * along[:, None]
        free = g.cell_index(free_xy)
        hits = cells[hit_mask]
        free = _setdiff_rows(np.unique(free, axis=0), hits)
        self._apply(free, self.miss)
        self._apply(np.unique(hits, axis=0), self.hit)
        self.revision += 1
        return len(pts)

    def _apply(self, cells: np.ndarray, delta: float) -> None:
        if not len(cells):
            return
        c = self.geometry.tile_cells
        tiles = np.floor_divide(cells, c)
        local = cells - tiles * c
        keys, inverse_ = np.unique(tiles, axis=0, return_inverse=True)
        inverse_ = inverse_.ravel()
        for k, key in enumerate(map(tuple, keys.tolist())):
            sel = inverse_ == k
            lo = self._logodds.get(key)
            if lo is None:
                lo = self._logodds[key] = np.zeros((c, c), np.float32)
                self._seen[key] = np.zeros((c, c), bool)
            rows, cols = local[sel, 1], local[sel, 0]  # row = +y, col = +x
            lo[rows, cols] = np.clip(lo[rows, cols] + delta, -self.clamp, self.clamp)
            self._seen[key][rows, cols] = True
            self._revisions[key] = self.revision + 1

    def values(self, key: tuple[int, int]) -> np.ndarray:
        """Tile values (tile_cells, tile_cells) uint8: 255 unknown, else occupancy %."""
        lo, seen = self._logodds[key], self._seen[key]
        pct = np.rint(100.0 / (1.0 + np.exp(-lo))).astype(np.uint8)
        pct[~seen] = UNKNOWN
        return pct

    def tiles(self, since: int = 0) -> list[dict]:
        """Tiles changed after revision ``since``: ``{"tx", "ty", "revision", "rle"}``."""
        out = []
        for key, rev in sorted(self._revisions.items(), key=lambda kv: (kv[1], kv[0])):
            if rev > since:
                out.append(
                    {
                        "tx": key[0],
                        "ty": key[1],
                        "revision": rev,
                        "rle": rle_encode(self.values(key)),
                    }
                )
        return out

    def occupied(self, threshold: int = 65) -> np.ndarray:
        """Frame xy of the centres of cells with occupancy >= ``threshold`` percent."""
        out = []
        for tx, ty in self._logodds:
            v = self.values((tx, ty))
            rows, cols = np.nonzero((v != UNKNOWN) & (v >= threshold))
            if len(rows):
                out.append(self.geometry.cell_centres(tx, ty, rows, cols))
        return np.concatenate(out) if out else np.zeros((0, 2))


class CellSource(Protocol):
    """Where the occupancy cells come from: ``since -> {"resolution_m", "tile_cells",
    "revision", "tiles": [{"tx", "ty", "revision", "rle"}]}`` in the ``GridGeometry``
    convention. Implementations: ``GridCells`` (scans integrated by the wrapper) and
    the SLAM grid (lidar-slam ``map_tiles``, rebuilt after loop closures). One
    conformance suite runs both (``tests/conformance/test_stack_interfaces.py``)."""

    def __call__(self, since: int = 0) -> dict: ...


class GridCells:
    """``CellSource`` of an ``OccupancyGrid`` that integrates the scans here."""

    def __init__(self, grid: OccupancyGrid):
        self.grid = grid

    def __call__(self, since: int = 0) -> dict:
        g = self.grid.geometry
        return {
            "resolution_m": g.resolution_m,
            "tile_cells": g.tile_cells,
            "revision": self.grid.revision,
            "tiles": self.grid.tiles(since),
        }


def _setdiff_rows(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if not len(a) or not len(b):
        return a
    key = lambda m: m[:, 0].astype(np.int64) * 1_000_003 + m[:, 1]  # noqa: E731
    return a[~np.isin(key(a), key(b))]


def as_matrix(rt) -> np.ndarray:
    """A 4 x 4 transform from a 4 x 4 matrix or (rotation 3 x 3, translation 3)."""
    if isinstance(rt, (tuple, list)) and len(rt) == 2:
        m = np.eye(4)
        m[:3, :3] = np.asarray(rt[0], float).reshape(3, 3)
        m[:3, 3] = np.asarray(rt[1], float).reshape(3)
        return m
    m = np.asarray(rt, float)
    if m.shape != (4, 4):
        raise ValueError(
            f"a transform is a 4 x 4 matrix or (rotation, translation), not shape {m.shape}"
        )
    return m


def _transform(rt, points: np.ndarray) -> np.ndarray:
    m = as_matrix(rt)
    return points @ m[:3, :3].T + m[:3, 3]


def _odometry_pose(obs) -> Pose2 | None:
    odometry = obs.get("odometry") if isinstance(obs, Mapping) else None
    pose = odometry.get("pose") if isinstance(odometry, Mapping) else odometry
    return None if pose is None else tuple(float(v) for v in np.asarray(pose, float)[:3])


def _slam_pose(obs) -> Pose2 | None:
    nav = obs.get("nav") if isinstance(obs, Mapping) else None
    pose = nav.get("pose") if isinstance(nav, Mapping) else None
    if pose is None:
        return None
    p = np.asarray(pose, float)[:3]
    return tuple(float(v) for v in p) if np.all(np.isfinite(p)) else None


class OccupancyMapper:
    """The mapping logic of one env (shared by the wrapper and ``VecOccupancyMap``)."""

    def __init__(
        self,
        cloud_to_base: Mapping[str, object],
        sensor_in_base: Mapping[str, object] | None = None,
        *,
        pose: str | Callable = "slam",
        odometry: Callable | None = None,
        odometry_topic: str | None = None,
        geometry: GridGeometry | None = None,
        z_band: tuple[float, float] = (0.15, 2.0),
        max_range: float = 15.0,
        lidars_key: str = "lidars",
        cells: Callable[[int], dict] | None = None,
    ):
        self.cloud_to_base = {name: as_matrix(rt) for name, rt in cloud_to_base.items()}
        self.cells = cells
        self.sensor_in_base = {}
        for name, v in (sensor_in_base or {}).items():
            flat = np.asarray(v, float) if not isinstance(v, (tuple, list)) or len(v) != 2 else None
            self.sensor_in_base[name] = (
                np.resize(flat, 3)
                if flat is not None and flat.shape in ((3,), (2,))
                else as_matrix(v)[:3, 3]
            )
        if pose == "slam":
            self._pose, self.pose_source = _slam_pose, "slam"
        elif pose == "odometry":
            self._pose, self.pose_source = (odometry or _odometry_pose), "odometry"
        elif callable(pose):
            self._pose, self.pose_source = pose, getattr(pose, "__name__", "custom")
        else:
            raise ValueError(f"pose must be 'slam', 'odometry' or a callable, not {pose!r}")
        self._odometry = odometry or _odometry_pose
        self.odometry_topic = odometry_topic
        self.grid = OccupancyGrid(geometry)
        self.z_band, self.max_range, self.lidars_key = z_band, max_range, lidars_key
        self._stamps: dict[str, object] = {}
        self.scans = 0
        self.last: dict = {}

    def reset(self) -> None:
        self._stamps.clear()

    def update(self, obs) -> dict:
        """Integrate the new scans of ``obs``; return the ``obs["occupancy"]`` metadata."""
        pose = self._pose(obs)
        odometry = self._odometry(obs)
        clouds = obs.get(self.lidars_key) if isinstance(obs, Mapping) else None
        stamps = obs.get("stamps", {}) if isinstance(obs, Mapping) else {}
        if self.cells is None and pose is not None and isinstance(clouds, Mapping):
            for name, cloud in clouds.items():
                if name not in self.cloud_to_base:
                    continue
                stamp = stamps.get(name, id(cloud))
                if self._stamps.get(name) == stamp:
                    continue
                self._stamps[name] = deepcopy(stamp)  # the env may reuse the array
                self._integrate(name, cloud, pose)
        meta = {
            "frame": self.grid.geometry.frame,
            "revision": self.grid.revision if self.cells is None else None,
            "cells": "integrated" if self.cells is None else "delegated",
            "scans": self.scans,
            "pose_source": self.pose_source,
            "pose": list(pose) if pose is not None else None,
            "odometry_topic": self.odometry_topic,
            "odometry": list(odometry) if odometry is not None else None,
            "map_to_odom": list(compose(pose, inverse(odometry)))
            if pose is not None and odometry is not None
            else None,
            "time": float(obs["time"]) if isinstance(obs, Mapping) and "time" in obs else None,
            "geometry": self.grid.geometry.describe(),
        }
        self.last = meta
        return meta

    def tiles(self, since: int = 0) -> dict:
        """``{**geometry, "revision", "tiles"}``: the tiles changed after ``since``."""
        geometry = self.grid.geometry
        # One read path for every CellSource; GridCells when the scans integrate here.
        reply = (self.cells or GridCells(self.grid))(since)
        if (
            abs(float(reply["resolution_m"]) - geometry.resolution_m) > 1e-9
            or int(reply["tile_cells"]) != geometry.tile_cells
        ):
            raise ValueError(
                f"delegated occupancy cells ({reply['resolution_m']} m, "
                f"{reply['tile_cells']} cells) do not match the grid geometry "
                f"({geometry.resolution_m} m, {geometry.tile_cells} cells)"
            )
        return {
            **geometry.describe(),
            "revision": int(reply["revision"]),
            "tiles": list(reply["tiles"]),
        }

    def occupied(self, threshold: int = 65) -> np.ndarray:
        """Frame xy of the occupied cell centres, from the tiles as served (either source)."""
        reply, g = self.tiles(0), self.grid.geometry
        out = []
        for t in reply["tiles"]:
            v = rle_decode(t["rle"], g.tile_cells)
            rows, cols = np.nonzero((v != UNKNOWN) & (v >= threshold))
            if len(rows):
                out.append(g.cell_centres(int(t["tx"]), int(t["ty"]), rows, cols))
        return np.concatenate(out) if out else np.zeros((0, 2))

    def _integrate(self, name, cloud, pose: Pose2) -> None:
        points = cloud.get("points") if isinstance(cloud, Mapping) else cloud
        points = np.asarray(points, float).reshape(-1, 3)
        valid = cloud.get("valid") if isinstance(cloud, Mapping) else None
        if valid is not None:
            points = points[np.asarray(valid, bool).reshape(-1)]
        points = points[np.all(np.isfinite(points), axis=1)]
        base = _transform(self.cloud_to_base[name], points)
        origin = self.sensor_in_base.get(name, np.zeros(3))
        rng = np.linalg.norm(base[:, :2] - origin[:2], axis=1)
        band = (base[:, 2] >= self.z_band[0]) & (base[:, 2] <= self.z_band[1]) & (rng > 0.3)
        base = base[band]
        c, s = math.cos(pose[2]), math.sin(pose[2])
        world = np.c_[
            pose[0] + c * base[:, 0] - s * base[:, 1], pose[1] + s * base[:, 0] + c * base[:, 1]
        ]
        sensor = (pose[0] + c * origin[0] - s * origin[1], pose[1] + s * origin[0] + c * origin[1])
        self.grid.integrate(sensor, world, max_range=self.max_range)
        self.scans += 1


class OccupancyMapWrapper(Wrapper):
    """Adds ``obs["occupancy"]`` and keeps the grid (see the module docstring).

    ``cloud_to_base[name]``: the transform of LiDAR ``name``'s cloud frame into the
    base frame, a 4 x 4 matrix or (rotation 3 x 3, translation 3).
    ``sensor_in_base[name]``: the ray origin in the base frame (xyz or a transform).
    ``methods``: the methods that a remote client may call (the server ``call`` op).
    """

    methods = ("occupancy_tiles", "occupancy")

    def __init__(self, env, cloud_to_base, sensor_in_base=None, **options):
        super().__init__(env)
        self.mapper = OccupancyMapper(cloud_to_base, sensor_in_base, **options)

    @property
    def grid(self) -> OccupancyGrid:
        return self.mapper.grid

    def on_reset(self, observation, info) -> None:
        self.mapper.reset()

    def observation(self, observation):
        if not isinstance(observation, Mapping):
            return observation
        return {**observation, "occupancy": self.mapper.update(observation)}

    def occupancy_tiles(self, since: int = 0) -> dict:
        """``{**geometry, "revision", "tiles"}``: the tiles changed after ``since``."""
        return self.mapper.tiles(since)

    def occupancy(self) -> dict:
        """The newest ``obs["occupancy"]`` metadata."""
        return dict(self.mapper.last)


class VecOccupancyMap:
    """One ``OccupancyMapper`` per env of a ``VecEnv`` (vectorised numpy per scan).

    ``observe(batch)`` takes the per-env observations (a list of dicts, or a dict of
    batched arrays with ``index(batch, i)``) and returns the per-env metadata.
    """

    def __init__(self, num_envs: int, cloud_to_base, sensor_in_base=None, **options):
        self.mappers = [
            OccupancyMapper(cloud_to_base, sensor_in_base, **options) for _ in range(num_envs)
        ]

    def __len__(self) -> int:
        return len(self.mappers)

    def reset(self, env_ids=None) -> None:
        for i in range(len(self.mappers)) if env_ids is None else env_ids:
            self.mappers[i].grid.clear()
            self.mappers[i].reset()

    def observe(self, observations, index: Callable | None = None) -> list[dict]:
        pick = index or (lambda batch, i: batch[i])
        return [m.update(pick(observations, i)) for i, m in enumerate(self.mappers)]

    def grids(self) -> list[OccupancyGrid]:
        return [m.grid for m in self.mappers]
