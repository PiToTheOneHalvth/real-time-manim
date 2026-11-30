#!/usr/bin/env python3
"""Verify a translated RTM-Wiki language tree against its en_US source.

Usage: python3 verify_translation.py <lang> [--list-only]

Checks:
1. file parity: every en_US page exists in <lang> (and no extras)
2. manifest.json present and identical to en_US's
3. every markdown link [text](target) resolves
4. every src="..." asset ref resolves to an existing file
5. code fences: same count, and code lines match after stripping comments
   (comments may be translated; code must be byte-identical)
6. heading structure: same number of headings at each level (catches a dropped
   page title or a demoted section heading)
Exit 1 if any check fails.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WIKI = os.path.join(ROOT, "RTM-Wiki")
SRC = os.path.join(WIKI, "en_US")

FENCE_RE = re.compile(r"^```(\w*)\s*$")
MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "path_maps")
HEADING_RE = re.compile(r"^(#{1,6})\s")

# Only fences whose info string names a CODE language are compared byte-wise;
# ```text / ``` blocks are prose (agent prompts) and are translated on purpose.
CODE_LANGS = ("python", "py", "bash", "sh", "powershell", "console", "shell",
              "json", "yaml", "toml", "tex", "typst", "ini", "cmd")


def strip_inline_comment(line):
    """Remove a trailing # comment, respecting 'single' and "double" quotes."""
    in_s = in_d = False
    i = 0
    while i < len(line):
        ch = line[i]
        if in_s:
            if ch == "\\":
                i += 2
                continue
            if ch == "'":
                in_s = False
        elif in_d:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_d = False
        else:
            if ch == "'":
                in_s = True
            elif ch == '"':
                in_d = True
            elif ch == "#":
                return line[:i].rstrip()
        i += 1
    return line.rstrip()


def heading_counts(text):
    """Count headings by level, ignoring headings inside code fences."""
    counts = [0] * 7
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            counts[len(m.group(1))] += 1
    return counts


def code_lines(text):
    """Yield code lines (inside code-language fences), comments stripped."""
    in_fence = False
    keep = False
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if m:
            if not in_fence:
                info = (m.group(1) or "").lower().split()[0] if m.group(1) else ""
                in_fence = True
                keep = info in CODE_LANGS
            else:
                in_fence = False
                keep = False
            continue
        if not in_fence or not keep:
            continue
        s = strip_inline_comment(line)
        if not s.strip():
            continue  # blank or comment-only line: comments are allowed to be re-wrapped
        yield s


def main():
    lang = sys.argv[1]
    tgt = os.path.join(WIKI, lang)
    if not os.path.isdir(tgt):
        sys.exit(f"no tree: {tgt}")
    problems = []
    n_files = 0
    path_map = {}
    map_path = os.path.join(MAPS, lang + ".json")
    if os.path.exists(map_path):
        path_map = json.load(open(map_path, encoding="utf-8"))

    def target_rel(rel):
        return path_map.get(rel, rel)

    # 1. parity
    src_files, tgt_files = set(), set()
    for dp, dn, fns in os.walk(SRC):
        rel_dir = os.path.relpath(dp, SRC)
        if "assets" in rel_dir.split(os.sep):
            continue
        for fn in fns:
            if fn.endswith(".md"):
                src_files.add(os.path.normpath(os.path.join(rel_dir, fn)))
    for dp, dn, fns in os.walk(tgt):
        rel_dir = os.path.relpath(dp, tgt)
        if "assets" in rel_dir.split(os.sep):
            continue
        for fn in fns:
            if fn.endswith(".md"):
                tgt_files.add(os.path.normpath(os.path.join(rel_dir, fn)))
    expected_tgt = {target_rel(f) for f in src_files}
    missing_src = sorted(f for f in src_files if not os.path.exists(os.path.join(tgt, target_rel(f))))
    for f in missing_src:
        problems.append(f"missing page: {f}")
    for f in sorted(tgt_files - expected_tgt):
        problems.append(f"unexpected page: {f}")
    if sys.argv[-1] == "--list-only":
        for f in missing_src:
            print(f)
        sys.exit(1 if missing_src else 0)

    # 2. manifest
    tm = os.path.join(tgt, "manifest.json")
    if not os.path.exists(tm):
        problems.append("manifest.json missing")
    else:
        try:
            tm_files = set(json.load(open(tm, encoding="utf-8"))["files"])
        except Exception as exc:
            problems.append(f"manifest.json unreadable: {exc}")
        else:
            missing = expected_tgt - tm_files
            extra = tm_files - expected_tgt
            if missing or extra:
                problems.append(
                    f"manifest.json mismatch: {len(missing)} missing, {len(extra)} extra")

    # 3+4. links + asset refs
    for rel in sorted(src_files):
        tp = os.path.join(tgt, target_rel(rel))
        sp = os.path.join(SRC, rel)
        if not os.path.exists(tp):
            continue  # already reported as missing page
        n_files += 1
        stxt = open(sp, encoding="utf-8").read()
        ttxt = open(tp, encoding="utf-8").read()
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", ttxt):
            target = m.group(1)
            if target.startswith(("http", "#", "<", "mailto:")):
                continue
            if not os.path.exists(os.path.join(os.path.dirname(tp), target.split("#")[0])):
                problems.append(f"broken link: {rel}: {target}")
        for m in re.finditer(r'src="([^"]+)"', ttxt):
            src = m.group(1)
            if src.startswith(("http", "#")):
                continue
            if not os.path.exists(os.path.join(os.path.dirname(tp), src)):
                problems.append(f"broken asset: {rel}: {src}")
        # 5. fences
        s_fences = sum(1 for l in stxt.splitlines() if FENCE_RE.match(l))
        t_fences = sum(1 for l in ttxt.splitlines() if FENCE_RE.match(l))
        if s_fences != t_fences:
            problems.append(f"fence count: {rel}: en={s_fences} {lang}={t_fences}")
        s_heads = heading_counts(stxt)
        t_heads = heading_counts(ttxt)
        if s_heads != t_heads:
            problems.append(f"heading structure: {rel}: en={s_heads[1:]} {lang}={t_heads[1:]}")
        s_code = list(code_lines(stxt))
        t_code = list(code_lines(ttxt))
        if s_code != t_code:
            # find first mismatch
            for i, (a, b) in enumerate(zip(s_code, t_code)):
                if a != b:
                    problems.append(
                        f"code mismatch: {rel} line {i + 1}:\n    en: {a[:90]}\n    {lang}: {b[:90]}")
                    break
            else:
                problems.append(f"code length mismatch: {rel} (en={len(s_code)} {lang}={len(t_code)})")

    print(f"checked {n_files} pages, {len(problems)} problem(s)")
    for p in problems[:50]:
        print("  ", p)
    if len(problems) > 50:
        print(f"  ... and {len(problems) - 50} more")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
