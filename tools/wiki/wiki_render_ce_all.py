# -*- coding: utf-8 -*-
"""Render every ManimCE twin under RTM-Wiki and report twin coverage.

The CE side has no ``Scene.render()`` driver of its own: each page ships a
generated ``*-manimce.py`` whose ``__main__`` calls the shim.  Without this
script the cache in ``assets/ManimCE output/`` only ever holds whatever pages
someone happened to run by hand -- which is how the twin folders drifted out of
sync with ``assets/RTM output/`` (see ``tools/wiki/make_ce_twin.py``).

Usage:
    python tools/wiki/wiki_render_ce_all.py [--wiki DIR] [--only SUBSTR]
                                            [--timeout SECONDS] [--dry-run]

Every page logs to ``wiki_render_ce_all.log`` next to the repo.  A page whose
sample uses an RTM-only API still produces the clips ManimCE *can* render; the
shim prints the traceback and skips only that clip.
"""
import argparse
import glob
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def twin_scripts(wiki):
    pats = [os.path.join(wiki, "*", "assets", "ManimCE code", "*-manimce.py"),
            os.path.join(wiki, "*", "*", "assets", "ManimCE code", "*-manimce.py")]
    found = set()
    for pat in pats:
        found.update(glob.glob(pat))
    return sorted(found)


def coverage(wiki):
    """``[(assets dir, rtm clips, missing ce twins)]`` for the final report."""
    rows = []
    for assets in sorted(glob.glob(os.path.join(wiki, "**", "assets"),
                                   recursive=True)):
        rtm_dir = os.path.join(assets, "RTM output")
        if not os.path.isdir(rtm_dir):
            continue
        rtm = {os.path.basename(p)[:-4] for p in
               glob.glob(os.path.join(rtm_dir, "*.mp4"))}
        ce_dir = os.path.join(assets, "ManimCE output")
        ce = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ce_dir, "*.mp4"))}
        missing = {name for name in rtm if name + "-manimce" not in ce}
        rows.append((assets, rtm, missing))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--wiki", default=os.path.join(REPO, "RTM-Wiki", "zh_CN"))
    ap.add_argument("--only", default=None, help="substring filter on the script path")
    ap.add_argument("--timeout", type=int, default=1800, help="per page (default 1800 s)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-check", action="store_true", help="skip the coverage table")
    args = ap.parse_args()

    scripts = twin_scripts(args.wiki)
    if args.only:
        scripts = [s for s in scripts if args.only in s]
    print("CE pages:", len(scripts))
    if args.dry_run:
        for s in scripts:
            print("   ", os.path.relpath(s, args.wiki))
        return 0

    log_path = os.path.join(REPO, "wiki_render_ce_all.log")
    failed = []
    with open(log_path, "w", encoding="utf-8") as log:
        for i, script in enumerate(scripts, 1):
            rel = os.path.relpath(script, args.wiki)
            print("[%d/%d] %s" % (i, len(scripts), rel))
            try:
                proc = subprocess.run(
                    [sys.executable, os.path.basename(script)],
                    cwd=os.path.dirname(script), timeout=args.timeout,
                    capture_output=True, text=True)
            except subprocess.TimeoutExpired:
                failed.append((rel, "timeout"))
                print("    TIMEOUT")
                continue
            log.write("=== %s\n%s%s\n" % (rel, proc.stdout, proc.stderr))
            log.flush()
            skips = [ln for ln in proc.stdout.splitlines() if " SKIPPED" in ln]
            if skips:
                failed.append((rel, "; ".join(s.split("-- ")[-1] for s in skips)))
                print("    skipped %d clip(s)" % len(skips))
    print("log:", log_path)

    if not args.no_check:
        print("%-46s %4s %6s" % ("assets", "RTM", "no twin"))
        total_rtm = total_missing = 0
        for assets, rtm, missing in coverage(args.wiki):
            total_rtm += len(rtm)
            total_missing += len(missing)
            flag = "" if not missing else "  <--"
            print("%-46s %4d %6d%s" % (os.path.relpath(assets, args.wiki),
                                       len(rtm), len(missing), flag))
            if missing:
                print("     ", ", ".join(sorted(missing)[:4]),
                      "..." if len(missing) > 4 else "")
        print("TOTAL RTM=%d no-twin=%d" % (total_rtm, total_missing))

    if failed:
        print("pages with skipped clips or timeouts:", len(failed))
        for rel, why in failed:
            print("   ", rel, "--", why[:120])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
