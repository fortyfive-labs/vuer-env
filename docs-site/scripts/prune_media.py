#!/usr/bin/env python3
"""Remove files from public/media that no page references (run after the sync scripts)."""

import os
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
MEDIA = SITE / "public" / "media"

refs: set[str] = set()
for page in (SITE / "pages").rglob("+Page.mdx"):
    refs |= set(re.findall(r"/media/([^\"')\s]+)", page.read_text(encoding="utf-8")))
for f in sorted(os.listdir(MEDIA)) if MEDIA.exists() else []:
    if f not in refs:
        (MEDIA / f).unlink()
        print("removed", f)
