# -*- coding: utf-8 -*-
"""Generate a page's CE twin from its RTM demo, guaranteeing identical bodies.

The spec requires the two demos to be the same class code with only the
imports differing, so build the CE file mechanically:

  * keep the RTM file's class block byte-for-byte;
  * rewrite the header: `from real_time_manim import (...)` -> `from manim
    import (...)`, `from real_time_manim.vulkan_bind import MLWindow, Wait` ->
    `from manimce_shim import MLWindow, render, concat`, drop the
    `fast_record_scene` import and the `Wait` from the manim list becomes
    redundant only if already imported (it is added when missing);
  * append the CE trailer (GROUPS / CONCATS / render+concat) derived from the
    RTM SCENES/PAIRS tables.

Usage: python make_ce_twin.py "<page name>" [--write]
"""
import ast
import io
import os
import re
import shutil
import sys

#: Default wiki tree: the in-repo manual.  Override with ``--wiki``.
WIKI = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    "RTM-Wiki", "zh_CN")
#: Where ``manimce_shim.py`` lives; the twin gets this on ``sys.path``.
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PAGE_DIR = None

#: Importers whose names move into the twin's ``from manim import (...)``.
_SOURCE_MODULES = {"real_time_manim", "real_time_manim.vulkan_bind",
                   "real_time_manim.record",
                   # `TextDecimalNumber` lives in a submodule; the shim puts the
                   # name on `manim`, so it belongs in the CE import list too.
                   "real_time_manim.animations.text"}
#: Names the shim provides, or that the CE file must not import from manim.
_DROP_NAMES = {"MLWindow", "fast_record_scene", "record_scene"}


def rtm_header(src, path):
    """Return ``(names, end_offset)`` for the RTM import block of a page script.

    Tolerant on purpose: the page scripts use single-line, parenthesised and
    backslash-continued imports, with or without ``# noqa`` comments, and some
    omit the ``record`` line entirely -- a regex over those variants misses
    about a third of the wiki, so parse instead of guessing.
    """
    names, end = [], 0
    for node in ast.parse(src).body:
        if isinstance(node, ast.ClassDef):
            break
        if isinstance(node, ast.ImportFrom) and node.module in _SOURCE_MODULES:
            for alias in node.names:
                if alias.name in _DROP_NAMES:
                    continue
                names.append(alias.name if alias.asname is None
                             else "%s as %s" % (alias.name, alias.asname))
            end = max(end, node.end_lineno or 0)
        elif end and isinstance(node, (ast.Assign, ast.Expr)):
            break          # `HERE = ...` and friends end the header
    if not names:
        raise SystemExit("no real_time_manim import block found in " + path)
    offset = 0
    for i, line in enumerate(src.splitlines(keepends=True), 1):
        offset += len(line)
        if i >= end:
            break
    return names, offset


def _frag(page, frag):
    """Fully-prefixed clip name for a SCENES fragment.

    Page scripts are inconsistent: most name their scenes with the short form
    (``basic``), but a few already carry the page prefix
    (``01-Camera-background_1``).  Prefixing unconditionally produced
    ``01-Camera-01-Camera-background_1`` -- the doubled names that made
    ``ManimCE output`` disagree with ``RTM output`` on every such chapter.
    """
    return frag if frag.startswith(page + "-") else page + "-" + frag


def _tuples(text, names):
    """``(out_name, [frag, ...])`` rows from every ``PAIRS``/``OUTPUTS`` table."""
    rows = []
    for table in names:
        m = re.search(r"^%s\s*=\s*\[(.*?)^\]" % table, text, re.M | re.S)
        if not m:
            continue
        rows.extend(re.findall(r'\(\s*"([^"]+)"\s*,\s*\[([^\]]*)\]', m.group(1)))
    return rows


def build(page, assets):
    rtm_path = os.path.join(assets, "RTM code", page + ".py")
    # utf-8-sig: some page scripts carry a BOM, and ast.parse() chokes on it.
    src = io.open(rtm_path, encoding="utf-8-sig").read()

    names, head_end = rtm_header(src, rtm_path)
    if "Wait" not in names:
        names.append("Wait")
    ce_imports = "from manim import (\n    " + ", ".join(names) + ",\n)\n"
    # Carry every plain third-party / stdlib import the class bodies use, from
    # anywhere at module level: a whitelist missed `networkx`, and scanning only
    # the lines above `HERE = ` missed it again because that file imports it
    # further down.
    # `manim` is NOT skipped: one page (01-场景与相机/配置/04-ManimCE命令行速查)
    # imports its shapes straight from `manim` on purpose, and skipping that line
    # left the twin with `Wait` alone -- `NameError: name 'Scene' is not defined`
    # killed the whole page.  Duplicating a name that the rewritten block already
    # imports is harmless.
    skip = {"real_time_manim", "manimce_shim", "__future__"}
    extra, seen_extra = [], set()
    for node in ast.parse(src).body:
        if isinstance(node, ast.ClassDef):
            continue
        mods = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods = [node.module]
        if not mods or any(m.split(".")[0] in skip for m in mods):
            continue
        line = ast.get_source_segment(src, node)
        if line and line not in seen_extra:
            seen_extra.add(line)
            extra.append(line)
    extra_block = "".join(ln + "\n" for ln in extra)
    if extra_block:
        extra_block += "\n"
    trailer_start = src.find("SCENES = ")
    single = None
    if trailer_start < 0:
        # Single-scene form: one class per file, one clip per page, rendered by
        # a bare `fast_record_scene(Page_x, out_path=...<page>.mp4)` at the end.
        single = re.search(r"fast_record_scene\(\s*([A-Za-z_]\w*)\s*,", src[head_end:])
        if not single:
            raise SystemExit("no SCENES table and no single fast_record_scene call in "
                             + rtm_path)
        trailer_start = src.find("if __name__ ==")
        if trailer_start < 0:
            trailer_start = len(src)
    body = src[head_end:trailer_start].rstrip() + "\n"
    # Drop module-level imports of RTM-only modules: they only exist so the
    # RTM-only samples below can run, and the CE file must not fail to import.
    body = "".join(
        ln + "\n" for ln in body.splitlines()
        if not re.match(r"^from real_time_manim\.(?!vulkan_bind|record)\S+ import", ln)
    )
    scenes = re.findall(r'\(\s*"([^"]+)"\s*,\s*([A-Za-z_]\w*)\s*\)',
                        src[trailer_start:])
    pairs = _tuples(src, ("PAIRS", "OUTPUTS", "SAMPLES"))
    # Samples whose SCENES row is marked `# RTM-only` use an API ManimCE does
    # not have (e.g. TextDecimalNumber): they get no CE twin at all, so their
    # class stays in the file as dead code but is never rendered.
    rtm_only = set(re.findall(
        r'\(\s*"([^"]+)"\s*,\s*[A-Za-z_]\w*\s*\)[^\n]*#\s*RTM-only',
        src[trailer_start:]))
    # The shim now maps the RTM-only names onto the closest ManimCE primitive
    # (TypstMath -> Typst, TextDecimalNumber -> DecimalNumber, ShowPartial ->
    # Create, ...), so those samples DO get a comparison twin.  Dropping them
    # left `GROUPS = {}` and the published CE clip silently kept an old file.
    if rtm_only:
        print("  comparison-only samples kept:", ", ".join(sorted(rtm_only)))

    if single is not None:
        group_entries = [("all", "%s-manimce" % page, single.group(1))]
        concat_entries = [(page, "%s-manimce" % page, ["%s-manimce" % page])]
    else:
        group_entries = [(frag, _frag(page, frag) + "-manimce", cls)
                         for frag, cls in scenes]
        concat_entries = []
        for name, frags_raw in pairs:
            fl = [x.strip().strip('"') for x in frags_raw.split(",") if x.strip()]
            concat_entries.append((name, _frag(page, name) + "-manimce",
                                   [_frag(page, f) + "-manimce" for f in fl]))

    out = [
        "# -*- coding: utf-8 -*-\n",
        '"""%s.md 的样例在 **ManimCE** 下的渲染（对比 RTM 用）。\n\n'
        "class 里的代码与页面里的代码块逐字一致，唯一的区别是 MLWindow 来自\n"
        "manimce_shim（它把 win.play 转成 manim 的 self.play）。\n\n"
        "跑法：python %s-manimce.py            # 全部\n"
        "      python %s-manimce.py %s      # 只跑一个\n"
        '"""\n' % (page, page, page, group_entries[0][0] if group_entries else ""),
        "import os\nimport sys\n\n",
        "HERE = os.path.dirname(os.path.abspath(__file__))\n",
        "ASSETS = os.path.dirname(HERE)\n",
        "sys.path.insert(0, HERE)\n\n",
        "sys.path.insert(0, %r)   # manimce_shim.py lives with the tools\n\n" % TOOLS_DIR,
        extra_block,
        # Before `from manim import (...)`: the shim patches the RTM-only names
        # (TypstMath, ApplyPointwiseFunctionToCenter, ...) that CE lacks.
        "from manimce_shim import MLWindow, render, concat\n",
        ce_imports,
        body,
        "\nGROUPS = {\n",
    ]
    for key, out_name, cls in group_entries:
        out.append('    "%s": [("%s", "%s")],\n' % (key, out_name, cls))
    out.append("}\n\nCONCATS = [\n")
    for key, out_name, parts in concat_entries:
        out.append('    ("%s", "%s", [%s]),\n'
                   % (key, out_name, ", ".join('"%s"' % p for p in parts)))
    out.append("]\n\n\n")
    out.append('if __name__ == "__main__":\n')
    out.append("    wanted = sys.argv[1:] or list(GROUPS)\n")
    out.append("    names = []\n")
    out.append("    for key in wanted:\n")
    out.append("        for out_name, cls_name in GROUPS[key]:\n")
    out.append("            names.append((out_name, cls_name, os.path.abspath(__file__)))\n")
    out.append("    render(names)\n\n")
    out.append("    if not sys.argv[1:]:\n")
    out.append('        ce_out = os.path.join(ASSETS, "ManimCE output")\n')
    out.append("        os.makedirs(ce_out, exist_ok=True)\n")
    out.append("        for key, out_name, parts in CONCATS:\n")
    out.append("            concat(parts, os.path.join(ce_out, out_name + \".mp4\"))\n")
    return "".join(out)


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("page", nargs="?", help="page name without .py, e.g. 01-基本形状")
    ap.add_argument("--wiki", default=WIKI, help="wiki tree to search (default: %(default)s)")
    ap.add_argument("--write", action="store_true", help="write the twin instead of printing it")
    ap.add_argument("--all", action="store_true",
                    help="build every page script found under --wiki")
    args = ap.parse_args()

    if args.all:
        built = skipped = 0
        for root, _dirs, files in os.walk(args.wiki):
            if os.path.basename(root) != "RTM code" or \
                    os.path.basename(os.path.dirname(root)) != "assets":
                continue
            assets = os.path.dirname(root)
            for name in sorted(files):
                if not name.endswith(".py") or name.startswith("_"):
                    continue
                page = name[:-3]
                if page == "demo_rtm":
                    # Debug helper, not a page: wiki_render_all.py skips it and
                    # RTM output has no clip for it, so a twin would be an orphan.
                    continue
                src = io.open(os.path.join(root, name), encoding="utf-8-sig").read()
                if "CE_TWIN = False" in src:
                    skipped += 1
                    continue
                try:
                    text = build(page, assets)
                except SystemExit as exc:
                    print("[skip]", page, "-", exc)
                    skipped += 1
                    continue
                ce_dir = os.path.join(assets, "ManimCE code")
                os.makedirs(ce_dir, exist_ok=True)
                dst = os.path.join(ce_dir, page + "-manimce.py")
                io.open(dst, "w", encoding="utf-8", newline="\n").write(text)
                # The class bodies open support files by path relative to HERE
                # (beep.wav, sample_photo.png, sample_icon.svg).  The twin runs
                # from ManimCE code/, so those files must sit next to it too.
                for extra in sorted(os.listdir(root)):
                    src_file = os.path.join(root, extra)
                    if not os.path.isfile(src_file) or extra.endswith(".py"):
                        continue
                    if extra.endswith((".txt", ".log")):
                        continue
                    try:
                        shutil.copyfile(src_file, os.path.join(ce_dir, extra))
                    except shutil.SameFileError:
                        pass
                built += 1
        print("wrote", built, "twins, skipped", skipped, "RTM-only pages")
        return

    if not args.page:
        raise SystemExit("give a page name or --all")

    assets = None
    for root, _dirs, _files in os.walk(args.wiki):
        if os.path.basename(root) == "RTM code" and \
                os.path.basename(os.path.dirname(root)) == "assets":
            if os.path.exists(os.path.join(root, args.page + ".py")):
                assets = os.path.dirname(root)
                break
    if assets is None:
        raise SystemExit("RTM demo not found for " + args.page + " under " + args.wiki)
    text = build(args.page, assets)
    dst = os.path.join(assets, "ManimCE code", args.page + "-manimce.py")
    if args.write:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        io.open(dst, "w", encoding="utf-8", newline="\n").write(text)
        print("wrote", dst, len(text), "bytes")
    else:
        print(text[:1200])


if __name__ == "__main__":
    main()
