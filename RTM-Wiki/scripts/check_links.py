#!/usr/bin/env python3
"""Check every markdown link under a wiki tree resolves to an existing file.

Usage: python3 check-wiki-links.py <dir> [<more dirs>...]
Exit 1 if any [text](target) target is missing; prints them.
"""
import re
import sys
import pathlib


def main():
    roots = [pathlib.Path(a) for a in sys.argv[1:]]
    if not roots:
        print(__doc__)
        sys.exit(2)
    bad = []
    n_files = 0
    for root in roots:
        if not root.is_dir():
            print(f"not a directory: {root}")
            sys.exit(2)
        for f in sorted(root.rglob("*.md")):
            n_files += 1
            txt = f.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", txt):
                target = m.group(1)
                if target.startswith(("http", "#", "<", "mailto:")):
                    continue
                p = (f.parent / target.split("#")[0]).resolve()
                if not p.exists():
                    bad.append(f"{f}: {target}")
    if bad:
        print(f"{len(bad)} broken link(s):")
        for b in bad:
            print("  ", b)
        sys.exit(1)
    print(f"all links resolve ({n_files} md files)")


if __name__ == "__main__":
    main()
