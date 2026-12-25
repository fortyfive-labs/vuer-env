"""Copy memo media into the site's public/media folder.

* ``localize_image(url, out_dir)`` downloads a public image and returns its
  file name, or None if the URL does not answer without credentials.
* ``localize_video(url_or_path, out_dir)`` copies a video, re-encodes it to
  H.264 MP4 (yuv420p, faststart, at most 1280 px wide, at most 10 MB) and
  writes a JPEG poster frame. It returns (mp4 name, poster name) or None.

Files are named from the last URL segment (the memo media id), so a second
run reuses them. ffmpeg comes from $FFMPEG, from PATH, or from the
imageio-ffmpeg package (``uv run --with imageio-ffmpeg python ...``).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

MAX_VIDEO_BYTES = 10 * 1024 * 1024
IMAGE_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
    "image/avif": ".avif",
}


def _key(url: str) -> str:
    last = url.split("?")[0].rstrip("/").rsplit("/", 1)[-1]
    stem = re.sub(r"\.[A-Za-z0-9]+$", "", last)
    return re.sub(r"[^A-Za-z0-9_-]+", "-", stem)[:80] or "media"


def _download(url: str) -> tuple[bytes, str] | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "docs-site-sync"})
        with urllib.request.urlopen(req, timeout=120) as r:
            if not 200 <= r.status < 300:
                return None
            return r.read(), r.headers.get_content_type()
    except Exception:
        return None


def ffmpeg_exe() -> str | None:
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def localize_image(url: str, out_dir: Path) -> str | None:
    key = _key(url)
    for ext in IMAGE_TYPES.values():
        if (out_dir / f"{key}{ext}").exists():
            return f"{key}{ext}"
    got = _download(url)
    if not got or got[1] not in IMAGE_TYPES:
        return None
    out_dir.mkdir(parents=True, exist_ok=True)
    name = key + IMAGE_TYPES[got[1]]
    (out_dir / name).write_bytes(got[0])
    return name


def copy_local(path: str, out_dir: Path, key: str) -> str:
    """Copy a local file (an image) into out_dir as <key><ext>; return the name."""
    out_dir.mkdir(parents=True, exist_ok=True)
    name = key + Path(path).suffix.lower()
    shutil.copyfile(path, out_dir / name)
    return name


def localize_video(
    src: str, out_dir: Path, key: str | None = None, start: float = 0.0
) -> tuple[str, str] | None:
    """start: seconds to cut from the beginning.

    For example, to drop a frame that shows a private URL.
    """
    key = key or _key(src)
    mp4, poster = out_dir / f"{key}.mp4", out_dir / f"{key}.jpg"
    fresh = (
        not os.path.exists(src) or os.path.getmtime(src) <= mp4.stat().st_mtime
        if mp4.exists()
        else False
    )
    if fresh and poster.exists():
        return mp4.name, poster.name
    exe = ffmpeg_exe()
    if not exe:
        print(
            f"warning: no ffmpeg; video {src} stays a link (install imageio-ffmpeg or set FFMPEG)"
        )
        return None
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "in"
        if re.match(r"^https?://", src):
            got = _download(src)
            if not got:
                print(f"warning: video {src} is not public; it stays a link")
                return None
            raw.write_bytes(got[0])
        else:
            shutil.copyfile(src, raw)
        out_dir.mkdir(parents=True, exist_ok=True)
        for crf, width in ((23, 1280), (28, 1280), (30, 960), (32, 720)):
            subprocess.run(
                [
                    exe,
                    "-v",
                    "error",
                    "-y",
                    *(["-ss", str(start)] if start else []),
                    "-i",
                    str(raw),
                    "-map",
                    "0:v:0",
                    "-map",
                    "0:a:0?",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "slow",
                    "-crf",
                    str(crf),
                    "-pix_fmt",
                    "yuv420p",
                    "-vf",
                    f"scale='min({width},iw)':-2",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "96k",
                    "-movflags",
                    "+faststart",
                    str(mp4),
                ],
                check=True,
            )
            if mp4.stat().st_size <= MAX_VIDEO_BYTES:
                break
        else:
            print(f"warning: {mp4.name} is still over 10 MB")
        for ss in ("0.5", "0"):
            subprocess.run(
                [
                    exe,
                    "-v",
                    "error",
                    "-y",
                    "-ss",
                    ss,
                    "-i",
                    str(mp4),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "3",
                    str(poster),
                ],
                check=False,
            )
            if poster.exists() and poster.stat().st_size > 0:
                break
    return mp4.name, poster.name
