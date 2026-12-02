#!/usr/bin/env python3
"""Mirror the GitHub wiki into github-wiki/.

    python scripts/sync_github_wiki.py

The wiki is a separate git repository; this copies its Markdown into the main
repo so the content survives even if the wiki is lost or edited without review.
Run it after editing the wiki, then commit the result.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import shutil
import subprocess
import tempfile

WIKI = "https://github.com/Team-Axioviva/real-time-manim.wiki.git"
DEST = pathlib.Path(__file__).resolve().parents[1] / "github-wiki"
KEEP = {"README.md", ".wiki-revision"}


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "clone", "--depth", "1", WIKI, tmp],
                       check=True, capture_output=True)
        src = pathlib.Path(tmp)
        rev = subprocess.run(["git", "-C", tmp, "rev-parse", "HEAD"],
                             check=True, capture_output=True, text=True).stdout.strip()
        pages = [p for p in sorted(src.glob("*.md")) if p.name not in KEEP]
        for page in pages:
            shutil.copyfile(page, DEST / page.name)
        (DEST / ".wiki-revision").write_text(
            f"commit {rev}\n"
            f"updated {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"pages {len(pages)}\n",
            encoding="utf-8",
        )
    print(f"mirrored {len(pages)} pages at {rev[:7]} -> {DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
