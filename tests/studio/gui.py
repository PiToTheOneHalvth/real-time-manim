"""The RTM Test Studio window: pick scenes, tick checks, export a pack.

    python tests/studio/gui.py [pack.json]

Hard black and white, one-pixel rules, monospace -- the same look the scenes
use.  Tkinter is imported inside :func:`main` so this module can be imported (and
its helpers tested) on a machine with no display.
"""
from __future__ import annotations

import ast
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, HERE):
    if path not in sys.path:
        sys.path.insert(0, path)

import manifest as M  # noqa: E402

BG = "#000000"
INK = "#FFFAFB"
DIM = "#828481"
FAINT = "#414240"
FONT = ("Courier New", 11)
FONT_SMALL = ("Courier New", 10)
FONT_TITLE = ("Courier New", 14, "bold")


def discover_scenes():
    """``module:Class`` for every Scene subclass in ``cases/``."""
    found = []
    case_dir = os.path.join(HERE, "cases")
    if not os.path.isdir(case_dir):
        return found
    for name in sorted(os.listdir(case_dir)):
        if not name.endswith(".py") or name.startswith("_"):
            continue
        path = os.path.join(case_dir, name)
        try:
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
        except (OSError, SyntaxError):
            continue
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            for base in node.bases:
                name_of_base = getattr(base, "id", None) or getattr(
                    base, "attr", None)
                if name_of_base == "Scene":
                    found.append("cases.%s:%s" % (name[:-3], node.name))
    return found


class Studio:
    """The whole app in one object (tk is only touched from :meth:`run`)."""

    def __init__(self, tk, pack_path=None):
        self.tk = tk
        self.pack = M.blank_pack()
        self.path = pack_path
        self.scenes = discover_scenes()
        self.current = None
        self.widgets = {}
        self._build()
        if pack_path and os.path.exists(pack_path):
            self._load(pack_path)
        else:
            self._seed()
            self.refresh()

    # -- construction -------------------------------------------------------
    def _build(self):
        tk = self.tk
        root = self.root = tk.Tk()
        root.title("RTM Test Studio")
        root.configure(bg=BG)
        root.geometry("1080x680")

        bar = tk.Frame(root, bg=BG)
        bar.pack(side="top", fill="x", padx=12, pady=(12, 6))
        tk.Label(bar, text="RTM / TEST STUDIO", bg=BG, fg=INK,
                 font=FONT_TITLE).pack(side="left")
        self.status = tk.Label(bar, text="", bg=BG, fg=DIM, font=FONT_SMALL)
        self.status.pack(side="left", padx=16)
        for label, command in (("RUN", self.run_pack), ("SAVE", self.save_pack),
                               ("LOAD", self.load_pack), ("NEW", self.new_pack)):
            tk.Button(bar, text=label, command=command, bg=BG, fg=INK,
                      font=FONT_SMALL, relief="solid", bd=1,
                      highlightbackground=FAINT, activebackground=INK,
                      activeforeground=BG, padx=10).pack(side="right", padx=4)

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=6)

        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="y")
        tk.Label(left, text="CASES", bg=BG, fg=DIM, font=FONT_SMALL).pack(
            anchor="w")
        self.listbox = tk.Listbox(
            left, width=42, height=18, bg=BG, fg=INK, font=FONT_SMALL,
            selectbackground=INK, selectforeground=BG, relief="solid", bd=1,
            highlightthickness=1, highlightbackground=FAINT,
            activestyle="none", exportselection=False)
        self.listbox.pack(fill="y", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self._on_select)
        row = tk.Frame(left, bg=BG)
        row.pack(fill="x", pady=6)
        for label, command in (("+ ADD", self.add_case),
                               ("- DEL", self.del_case),
                               ("COPY", self.dup_case),
                               ("TOGGLE", self.toggle_case)):
            tk.Button(row, text=label, command=command, bg=BG, fg=INK,
                      font=FONT_SMALL, relief="solid", bd=1,
                      highlightbackground=FAINT, activebackground=INK,
                      activeforeground=BG).pack(side="left", padx=(0, 4))

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(16, 0))
        self._field(right, "id", "ID")
        self._field(right, "scene", "SCENE (module:Class)")
        self._field(right, "frames", "FRAMES (comma separated)")
        self._field(right, "time_budget_ms", "TIME BUDGET ms (blank = off)")

        tk.Label(right, text="CHECKS", bg=BG, fg=DIM,
                 font=FONT_SMALL).pack(anchor="w", pady=(10, 2))
        checks = tk.Frame(right, bg=BG)
        checks.pack(anchor="w")
        self.check_vars = {}
        for name in M.CHECKS:
            var = tk.BooleanVar(value=False)
            self.check_vars[name] = var
            tk.Checkbutton(checks, text=name, variable=var, bg=BG, fg=INK,
                           font=FONT_SMALL, selectcolor=BG, activebackground=BG,
                           activeforeground=INK, highlightthickness=0,
                           bd=0).pack(anchor="w")

        tk.Label(right, text="NOTES", bg=BG, fg=DIM,
                 font=FONT_SMALL).pack(anchor="w", pady=(10, 2))
        self.notes = tk.Text(right, height=3, bg=BG, fg=INK, font=FONT_SMALL,
                             relief="solid", bd=1, highlightthickness=1,
                             highlightbackground=FAINT, insertbackground=INK)
        self.notes.pack(fill="x")

        tk.Label(root, text="OUTPUT", bg=BG, fg=DIM,
                 font=FONT_SMALL).pack(anchor="w", padx=12)
        self.output = tk.Text(root, height=10, bg=BG, fg=DIM, font=FONT_SMALL,
                              relief="solid", bd=1, highlightthickness=1,
                              highlightbackground=FAINT, insertbackground=INK)
        self.output.pack(fill="both", expand=False, padx=12, pady=(0, 12))

    def _field(self, parent, key, label):
        tk = self.tk
        tk.Label(parent, text=label, bg=BG, fg=DIM,
                 font=FONT_SMALL).pack(anchor="w", pady=(10, 2))
        entry = tk.Entry(parent, bg=BG, fg=INK, font=FONT_SMALL, relief="solid",
                         bd=1, highlightthickness=1, highlightbackground=FAINT,
                         insertbackground=INK)
        entry.pack(fill="x")
        self.widgets[key] = entry
        if key == "scene" and self.scenes:
            tk.Label(parent, text="known: " + "   ".join(self.scenes[:4]) + " ...",
                     bg=BG, fg=FAINT, font=("Courier New", 9),
                     wraplength=520, justify="left").pack(anchor="w")

    def _seed(self):
        """A first pack built from the discovered scenes, so the tool is not blank."""
        for spec in self.scenes[:4]:
            case = M.blank_case(cid=spec.split(":")[-1].lower(), scene=spec)
            self.pack["cases"].append(case)

    # -- list <-> form ------------------------------------------------------
    def refresh(self):
        self.listbox.delete(0, "end")
        for case in self.pack["cases"]:
            mark = "[x]" if case.get("enabled", True) else "[ ]"
            self.listbox.insert("end", "%s %-22s %s"
                                % (mark, case["id"], case["scene"]))
        if self.pack["cases"]:
            index = 0 if self.current is None else min(self.current,
                                                       len(self.pack["cases"]) - 1)
            self.listbox.selection_clear(0, "end")
            self.listbox.selection_set(index)
            self._show(index)
        self.status.config(text="%d case(s)  %s"
                           % (len(self.pack["cases"]), self.path or "(unsaved)"))

    def _on_select(self, _event=None):
        selection = self.listbox.curselection()
        if selection:
            self._commit()
            self._show(int(selection[0]))

    def _show(self, index):
        case = self.pack["cases"][index]
        self.current = index
        self.widgets["id"].delete(0, "end")
        self.widgets["id"].insert(0, case.get("id", ""))
        self.widgets["scene"].delete(0, "end")
        self.widgets["scene"].insert(0, case.get("scene", ""))
        self.widgets["frames"].delete(0, "end")
        self.widgets["frames"].insert(0, ",".join(str(f) for f in case.get("frames", [])))
        budget = case.get("time_budget_ms")
        self.widgets["time_budget_ms"].delete(0, "end")
        if budget is not None:
            self.widgets["time_budget_ms"].insert(0, str(budget))
        for name, var in self.check_vars.items():
            var.set(name in case.get("checks", []))
        self.notes.delete("1.0", "end")
        self.notes.insert("1.0", case.get("notes", ""))

    def _commit(self):
        """Write the form back into the selected case (best effort)."""
        if self.current is None or self.current >= len(self.pack["cases"]):
            return
        case = self.pack["cases"][self.current]
        case["id"] = self.widgets["id"].get().strip() or case["id"]
        case["scene"] = self.widgets["scene"].get().strip()
        raw = self.widgets["frames"].get().replace(";", ",")
        frames = []
        for part in raw.split(","):
            part = part.strip()
            if part.isdigit():
                frames.append(int(part))
        case["frames"] = frames or case.get("frames") or [0]
        budget = self.widgets["time_budget_ms"].get().strip()
        case["time_budget_ms"] = float(budget) if budget else None
        case["checks"] = [n for n, v in self.check_vars.items() if v.get()]
        case["notes"] = self.notes.get("1.0", "end").strip()

    # -- actions ------------------------------------------------------------
    def add_case(self):
        self._commit()
        spec = self.scenes[0] if self.scenes else ""
        self.pack["cases"].append(
            M.blank_case(cid="case%d" % (len(self.pack["cases"]) + 1), scene=spec))
        self.current = len(self.pack["cases"]) - 1
        self.refresh()

    def del_case(self):
        if self.current is None or not self.pack["cases"]:
            return
        del self.pack["cases"][self.current]
        self.current = None
        self.refresh()

    def dup_case(self):
        self._commit()
        if self.current is None:
            return
        clone = json.loads(json.dumps(self.pack["cases"][self.current]))
        clone["id"] = clone["id"] + "_copy"
        clone["baseline"] = {}
        self.pack["cases"].insert(self.current + 1, clone)
        self.current += 1
        self.refresh()

    def toggle_case(self):
        if self.current is None:
            return
        case = self.pack["cases"][self.current]
        case["enabled"] = not case.get("enabled", True)
        self.refresh()

    def new_pack(self):
        self.pack = M.blank_pack()
        self.path = None
        self.current = None
        self._seed()
        self.refresh()

    def load_pack(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="Open a case pack", initialdir=HERE,
            filetypes=[("JSON", "*.json"), ("All files", "*.*")])
        if path:
            self._load(path)

    def _load(self, path):
        try:
            self.pack = M.load(path)
        except Exception as exc:
            self._log("cannot load %s: %s" % (path, exc))
            return
        self.path = path
        self.current = None
        self.refresh()
        self._log("loaded %s (%d cases)" % (path, len(self.pack["cases"])))

    def save_pack(self):
        from tkinter import filedialog
        self._commit()
        path = self.path or filedialog.asksaveasfilename(
            title="Save the case pack", initialdir=HERE,
            initialfile="pack.json", defaultextension=".json",
            filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            M.save(self.pack, path)
        except M.ManifestError as exc:
            self._log("not saved: %s" % exc)
            return
        self.path = path
        self.refresh()
        self._log("saved %s" % path)

    def run_pack(self):
        self._commit()
        if not self.path:
            self.save_pack()
        if not self.path:
            return
        try:
            M.save(self.pack, self.path)
        except M.ManifestError as exc:
            self._log("cannot run: %s" % exc)
            return
        self._log("$ run %s" % self.path)
        proc = subprocess.run(
            [sys.executable, os.path.join(HERE, "run.py"), self.path],
            cwd=REPO, capture_output=True, text=True)
        self._log(proc.stdout.strip())
        if proc.returncode:
            self._log("exit %d" % proc.returncode)
            if proc.stderr.strip():
                self._log(proc.stderr.strip()[-2000:])
        self.refresh()

    def _log(self, text):
        self.output.insert("end", text.rstrip() + "\n")
        self.output.see("end")

    def run(self):
        self.root.mainloop()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    import tkinter as tk
    Studio(tk, argv[0] if argv else None).run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
