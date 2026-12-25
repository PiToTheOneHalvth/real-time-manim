#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Portable three-engine benchmark kit: RTM 2.0.14 vs ManimCE 0.21 vs ManimGL 1.7.2.

Usage:
  python run_bench.py --rtm-python <py> --ce-python <py> --mgl-python <py> \
      --output-root <Desktop/RTM-Bench-Results> --tag windows

Outputs an incrementally-saved results.json, surfaces.json, summary.json,
summary.txt, run.log and status.json in the output directory.
"""
from __future__ import annotations
import argparse, datetime, json, os, platform, re, shutil, statistics, subprocess, sys, time

KIT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(KIT, "scripts", "bench")
MGL = os.path.join(KIT, "mgl")
OUT_BENCH = os.path.join(KIT, "out", "bench")
IMAGES_DIR = os.path.join(OUT_BENCH, "images")
LOG_FH = None
START = time.time()

SCENES = ["vector", "heavy", "text", "static"]
IMAGES = ["img", "img_scrim"]
MGL_CLASS = {"vector": "Vector", "heavy": "Heavy", "text": "TextLoad",
             "static": "StaticHeavy", "img": "Img", "img_scrim": "ImgScrim"}


def log(msg=""):
    line = str(msg)
    print(line, flush=True)
    if LOG_FH is not None:
        LOG_FH.write(line + "\n"); LOG_FH.flush()


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def run_cmd(cmd, cwd=KIT, env=None, timeout=3600):
    e = dict(os.environ)
    if env:
        e.update({k: str(v) for k, v in env.items()})
    try:
        p = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, (p.stdout or "") + "\n" + (p.stderr or ""), time.perf_counter()
    except subprocess.TimeoutExpired as ex:
        return 124, "TIMEOUT after %ss\n%s" % (timeout, (ex.stdout or "")), time.perf_counter()


def tail(text, n=1200):
    t = text.strip().splitlines()
    return "\n".join(t[-8:])[:n]


class Bench:
    def __init__(self, args):
        self.a = args
        self.plat = args.platform
        self.font = args.font or ("Cambria" if self.plat == "windows" else "Times New Roman")
        self.errors = []
        self.results = {"seconds": 4.0, "reps": args.reps, "results": {}}
        self.surfaces = {}
        self.t_start = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        self.cfg = [
            ("rtm_default", "rtm", {}),
            ("ce_default", "ce", {"CE_INFLIGHT": "1"}),
            ("mgl_default", "mgl", {}),
            ("rtm_best", "rtm", {"RTM_JOBS": "auto"}),
            ("ce_best", "ce", {"CE_INFLIGHT": "8"}),
            ("mgl_fast", "mgl", {}),
            ("mgl_vf", "mgl", {}),
            ("rtm_jobs4", "rtm", {"RTM_JOBS": "4"}),
        ]
        if self.plat == "mac":
            self.cfg.append(("rtm_mac_pipe", "rtm", {"RTM_MAC_VT": "0"}))
        self.bykey = {k: (e, env) for k, e, env in self.cfg}

    def child_env(self, extra=None):
        env = dict(os.environ)
        for k in ("RTM_JOBS", "RTM_CRF", "CE_INFLIGHT", "RTM_MAC_VT",
                  "RTM_FAST_SURFACE", "MGL_ADD_VERYFAST", "PYTHONPATH",
                  "RTM_VIDEO_ENCODER", "RTM_VIDEO_CRF", "RTM_VIDEO_PRESET",
                  "RTM_VIDEO_BITRATE", "RTM_MSAA", "RTM_PRELOAD",
                  "RTM_FASTSTART", "RTM_SYNC_FFMPEG"):
            env.pop(k, None)
        env["BENCH_FONT"] = self.font
        env["MGL_FONT"] = self.font
        env["PYTHONIOENCODING"] = "utf-8"
        if extra:
            for k, v in extra.items():
                env[k] = str(v)
        return env

    def record_error(self, phase, case, cfg, err):
        msg = "%s/%s/%s: %s" % (phase, case, cfg, str(err)[:800])
        self.errors.append({"phase": phase, "case": case, "cfg": cfg,
                            "error": str(err)[:4000]})
        log("  !! ERROR " + msg)

    # ---------- engine runners ----------
    def _match_seconds(self, out, prefix, name):
        pat = re.compile(r"\[" + prefix + r"\]\s+" + re.escape(name) + r"\s+([0-9.]+)\s*s")
        for line in out.splitlines():
            m = pat.search(line.strip())
            if m:
                return float(m.group(1))
        raise RuntimeError("no %s timing for %s; tail:\n%s" % (prefix, name, tail(out)))

    def run_rtm_scene(self, case, env_extra, seconds):
        env = self.child_env(env_extra); env["BENCH_SECONDS"] = str(seconds)
        t0 = time.perf_counter()
        code, out, _ = run_cmd([self.a.rtm_python, os.path.join(SCRIPTS, "scene_types_rtm.py"), case], env=env)
        if code:
            raise RuntimeError("RTM %s failed (%s):\n%s" % (case, code, tail(out)))
        return self._match_seconds(out, "rtm", case)

    def run_ce_scene(self, case, env_extra, seconds):
        env = self.child_env(env_extra); env["BENCH_SECONDS"] = str(seconds)
        code, out, _ = run_cmd([self.a.ce_python, os.path.join(SCRIPTS, "scene_types_ce.py"), case], env=env)
        if code:
            raise RuntimeError("CE %s failed (%s):\n%s" % (case, code, tail(out)))
        return self._match_seconds(out, "ce", case)

    def run_mgl_scene(self, case, cfg_name, seconds):
        env = self.child_env({"BENCH_ASSET_DIR": IMAGES_DIR,
                              "BENCH_SECONDS": str(seconds),
                              "MGL_FILE": os.path.join(MGL, "mgl_scenes.py"),
                              "MGL_SCENE": MGL_CLASS[case],
                              "MGL_OUT": os.path.join(self.out, "mgl_out"),
                              "MGL_FRAMES": str(int(round(seconds * 60))),
                              "MGL_CFG": os.path.join(MGL, "mgl_config_%s.yml" %
                                                      ("fast" if cfg_name == "fast" else "default"))})
        if cfg_name == "vf":
            env["MGL_ADD_VERYFAST"] = "1"
        os.makedirs(env["MGL_OUT"], exist_ok=True)
        code, out, _ = run_cmd([self.a.mgl_python, os.path.join(MGL, "run_mgl.py")], cwd=MGL, env=env)
        if code:
            raise RuntimeError("MGL %s %s failed (%s):\n%s" % (case, cfg_name, code, tail(out)))
        return self._match_seconds(out, "mgl", MGL_CLASS[case])

    def run_rtm_images(self, env_extra):
        env = self.child_env(env_extra)
        code, out, _ = run_cmd([self.a.rtm_python, os.path.join(SCRIPTS, "images_rtm.py")], env=env)
        if code:
            raise RuntimeError("RTM images failed:\n" + tail(out))
        found = {}
        for case in IMAGES:
            found[case] = self._match_seconds(out, "rtm", case)
        return found

    def run_ce_images(self, env_extra):
        env = self.child_env(env_extra)
        code, out, _ = run_cmd([self.a.ce_python, os.path.join(SCRIPTS, "images_ce.py")], env=env)
        if code:
            raise RuntimeError("CE images failed:\n" + tail(out))
        found = {}
        for case in IMAGES:
            found[case] = self._match_seconds(out, "ce", case)
        return found

    def cfg_seconds(self, cfg_key, case, seconds):
        engine, env_extra = self.bykey[cfg_key]
        if engine == "rtm":
            return self.run_rtm_scene(case, env_extra, seconds)
        if engine == "ce":
            return self.run_ce_scene(case, env_extra, seconds)
        return self.run_mgl_scene(case, "vf" if cfg_key == "mgl_vf" else
                                  ("fast" if cfg_key == "mgl_fast" else "default"), seconds)

    def run_surface_rtm(self, script, env_extra=None):
        env = self.child_env(env_extra)
        code, out, _ = run_cmd([self.a.rtm_python, os.path.join(SCRIPTS, script),
                                "--record"], env=env)
        if code:
            raise RuntimeError("%s failed:\n%s" % (script, tail(out)))
        m = re.findall(r"\[rtm\]\s+surf\s+([0-9.]+)\s*s", out)
        if not m:
            raise RuntimeError("no [rtm] surf timing in %s:\n%s" % (script, tail(out)))
        return float(m[-1])

    def run_surface_mgl(self, cfg_name):
        env = self.child_env({"BENCH_ASSET_DIR": IMAGES_DIR,
                              "MGL_FILE": os.path.join(MGL, "mgl_surface.py"),
                              "MGL_SCENE": "MGLSurf",
                              "MGL_OUT": os.path.join(self.out, "mgl_out"),
                              "MGL_FRAMES": "60",
                              "MGL_CFG": os.path.join(MGL, "mgl_config_%s.yml" %
                                                      ("fast" if cfg_name == "fast" else "default"))})
        if cfg_name == "vf":
            env["MGL_ADD_VERYFAST"] = "1"
        os.makedirs(env["MGL_OUT"], exist_ok=True)
        code, out, _ = run_cmd([self.a.mgl_python, os.path.join(MGL, "run_mgl.py")], cwd=MGL, env=env)
        if code:
            raise RuntimeError("MGL surface %s failed:\n%s" % (cfg_name, tail(out)))
        return self._match_seconds(out, "mgl", "MGLSurf")

    def run_surface_ce(self):
        media = os.path.join(self.out, "ce_media")
        shutil.rmtree(media, ignore_errors=True)
        env = self.child_env({"CE_SURF_MEDIA": media})
        code, out, _ = run_cmd([self.a.ce_python,
                                os.path.join(SCRIPTS, "surface_ce.py")],
                               env=env, timeout=7200)
        if code:
            raise RuntimeError("CE surface failed:\n" + tail(out))
        m = re.findall(r"\[ce\]\s+surf\s+([0-9.]+)\s*s", out)
        if not m:
            raise RuntimeError("no [ce] surf timing:\n" + tail(out))
        return float(m[-1])

    # ---------- metadata ----------
    def python_version(self, exe):
        try:
            p = subprocess.run([exe, "-c", "import sys; print(sys.version.split()[0])"],
                               capture_output=True, text=True, timeout=30)
            return (p.stdout or "").strip() or "?"
        except Exception:
            return "?"

    def pkg_version(self, exe, mod):
        try:
            p = subprocess.run([exe, "-c",
                                "import importlib.metadata as m; print(m.version('%s'))" % mod],
                               capture_output=True, text=True, timeout=30)
            return (p.stdout or "").strip() or "?"
        except Exception:
            return "?"

    def collect_meta(self):
        def sh(cmd):
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
                return (p.stdout or "").strip()
            except Exception:
                return ""
        gpu = ""
        if self.plat == "mac":
            gpu = sh(["system_profiler", "SPDisplaysDataType", "-detailLevel", "mini"])
            cpu = sh(["sysctl", "-n", "machdep.cpu.brand_string"]) or platform.processor()
        elif self.plat == "windows":
            gpu = sh(["powershell", "-NoProfile", "-Command",
                      "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"])
            cpu = os.environ.get("PROCESSOR_IDENTIFIER") or platform.processor()
        else:
            cpu = platform.processor()
        ff = sh(["ffmpeg", "-version"]).splitlines()
        return {
            "platform_tag": self.plat,
            "host": platform.node(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "cpu": cpu,
            "gpu": gpu[:1000],
            "python": self.a.rtm_python and platform.python_version(),
            "rtm_python": self.a.rtm_python,
            "rtm_python_version": self.python_version(self.a.rtm_python),
            "ce_python_version": self.python_version(self.a.ce_python),
            "mgl_python_version": self.python_version(self.a.mgl_python),
            "rtm_version": self.pkg_version(self.a.rtm_python, "real-time-manim"),
            "manimce_version": self.pkg_version(self.a.ce_python, "manim"),
            "manimgl_version": self.pkg_version(self.a.mgl_python, "manimgl"),
            "ffmpeg": ff[0] if ff else "not found",
            "font": self.font,
            "started": self.t_start,
            "kit": KIT,
        }

    # ---------- main ----------
    def prepare_output(self):
        if self.a.output:
            out = os.path.abspath(self.a.output)
        else:
            root = os.path.abspath(self.a.output_root or
                                   os.path.join(os.path.expanduser("~"), "Desktop", "RTM-Bench-Results"))
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            out = os.path.join(root, "%s-%s" % (self.a.tag or self.plat, stamp))
        os.makedirs(out, exist_ok=True)
        return out

    def warm_up_engines(self):
        """One untimed run per config so cold caches don't skew rep 1.

        A fresh Windows venv paid ~22 s on the very first RTM run (Vulkan
        driver/shader cache, hidden-window setup, fonts, ffmpeg binary cache),
        and ManimGL/ManimCE rep 1 were visibly slower too.  Every engine and
        every configuration gets the same untimed 4 s vector run first, so no
        engine gets an RTM-only warm-up advantage.
        """
        log("=== warm-up (untimed, all configs on vector) ===")
        for key, engine, env_extra in self.cfg:
            try:
                val = self.cfg_seconds(key, "vector", 4.0)
                log("  warmup %-11s vector      %8.3f s" % (key, val))
            except Exception as e:
                log("  warmup %s failed: %s" % (key, str(e)[:200]))

    def run(self):
        global LOG_FH
        self.out = self.prepare_output()
        LOG_FH = open(os.path.join(self.out, "run.log"), "w", encoding="utf-8")
        self.results_path = os.path.join(self.out, "results.json")
        self.surfaces_path = os.path.join(self.out, "surfaces.json")
        log("=== RTM 3-engine benchmark ===")
        log("output: " + self.out)
        log("started: " + self.t_start)
        meta = self.collect_meta()
        log(json.dumps(meta, indent=2))
        log("font=%s reps=%s" % (self.font, self.a.reps))
        save_json(self.results_path, self.results)
        save_json(self.surfaces_path, self.surfaces)
        log("")

        # Keyframe for image rows
        try:
            code, out, _ = run_cmd([self.a.rtm_python, os.path.join(SCRIPTS, "make_keyframe.py")],
                                   env=self.child_env())
            if code:
                raise RuntimeError(tail(out))
            log("keyframe ready: " + os.path.join(IMAGES_DIR, "fractal_key.png"))
        except Exception as e:
            self.record_error("prepare", "keyframe", "-", e)

        os.makedirs(os.path.join(self.out, "mgl_out"), exist_ok=True)
        if not self.a.skip_scenes:
            self.warm_up_engines()
        if not self.a.skip_scenes:
            for rep in range(1, self.a.reps + 1):
                log("\n=== scenes rep %d/%d ===" % (rep, self.a.reps))
                order = self.cfg if rep % 2 == 1 else list(reversed(self.cfg))
                for case in SCENES:
                    for key, engine, env_extra in order:
                        if key not in self.bykey:
                            continue
                        try:
                            val = self.cfg_seconds(key, case, 4.0)
                            rec = self.results["results"].setdefault("4s", {}).setdefault(case, {}).setdefault(key, [])
                            rec.append(round(val, 3)); save_json(self.results_path, self.results)
                            log("  %-9s %-11s %8.3f s" % (case, key, val))
                        except Exception as e:
                            self.record_error("4s", case, key, e)
                            save_json(self.results_path, self.results)
                # Images block
                log("=== images rep %d/%d ===" % (rep, self.a.reps))
                for key, engine, env_extra in order:
                    if key not in self.bykey:
                        continue
                    try:
                        if engine == "rtm":
                            found = self.run_rtm_images(env_extra)
                        elif engine == "ce":
                            found = self.run_ce_images(env_extra)
                        else:
                            cfg_name = "vf" if key == "mgl_vf" else ("fast" if key == "mgl_fast" else "default")
                            found = {case: self.run_mgl_scene(case, cfg_name, 4.0) for case in IMAGES}
                        for case in IMAGES:
                            rec = self.results["results"].setdefault("4s", {}).setdefault(case, {}).setdefault(key, [])
                            rec.append(round(found[case], 3))
                            log("  %-9s %-11s %8.3f s" % (case, key, found[case]))
                        save_json(self.results_path, self.results)
                    except Exception as e:
                        self.record_error("4s-images", "img,img_scrim", key, e)
                        save_json(self.results_path, self.results)

        if not self.a.skip_long:
            log("\n=== 20 s heavy (1200 frames), 1 rep ===")
            for key, engine, env_extra in self.cfg:
                try:
                    val = self.cfg_seconds(key, "heavy", 20.0)
                    rec = self.results["results"].setdefault("20s", {}).setdefault("heavy", {}).setdefault(key, [])
                    rec.append(round(val, 3)); save_json(self.results_path, self.results)
                    log("  %-9s %-11s %8.3f s" % ("heavy20", key, val))
                except Exception as e:
                    self.record_error("20s", "heavy", key, e)
                    save_json(self.results_path, self.results)

        if not self.a.skip_surfaces:
            log("\n=== surfaces (full 60-frame clip wall time, all engines) ===")
            sf = {"metric": "full 60-frame clip wall time (module import excluded; "
                            "scene construct + render + encode included)",
                  "rtm": {}, "mgl": {"default": [], "fast": [], "vf": []}, "ce": {}}
            self.surfaces = sf

            def store_rtm_surface(key, label, script, reps, env_extra=None):
                vals = [self.run_surface_rtm(script, env_extra)
                        for _ in range(reps)]
                med = statistics.median(vals)
                sf["rtm"][key] = {
                    "samples_seconds_60f": [round(v, 3) for v in vals],
                    "median_seconds_60f": round(med, 3),
                    "samples_ms_per_frame": [round(v / 60.0 * 1000.0, 2)
                                             for v in vals],
                    "median_ms_per_frame": round(med / 60.0 * 1000.0, 2),
                    "seconds_60f": round(med, 3),
                }
                log("  rtm %-18s %s s" % (label, [round(v, 3) for v in vals]))

            try:
                store_rtm_surface("painter_ms_per_frame", "default (auto GPU)",
                                  "surface_rtm.py", 3)
            except Exception as e:
                self.record_error("surfaces", "rtm-default", "rtm", e)
            save_json(self.surfaces_path, sf)
            try:
                store_rtm_surface("painter_vf_ms_per_frame",
                                  "default (auto GPU; veryfast crf23)",
                                  "surface_rtm.py", 3,
                                  {"RTM_VIDEO_PRESET": "veryfast",
                                   "RTM_VIDEO_CRF": "23"})
            except Exception as e:
                self.record_error("surfaces", "rtm-default-vf", "rtm", e)
            save_json(self.surfaces_path, sf)
            try:
                store_rtm_surface("mesh_ms_per_frame", "MeshBatch",
                                  "surface_mesh_rtm.py", 3)
            except Exception as e:
                self.record_error("surfaces", "rtm-mesh", "rtm", e)
            save_json(self.surfaces_path, sf)
            try:
                store_rtm_surface("mesh_vf_ms_per_frame",
                                  "MeshBatch (veryfast crf23)",
                                  "surface_mesh_rtm.py", 3,
                                  {"RTM_VIDEO_PRESET": "veryfast",
                                   "RTM_VIDEO_CRF": "23"})
            except Exception as e:
                self.record_error("surfaces", "rtm-mesh-vf", "rtm", e)
            save_json(self.surfaces_path, sf)
            try:
                store_rtm_surface("legacy_painter_ms_per_frame",
                                  "legacy painter", "surface_rtm.py", 1,
                                  {"RTM_FAST_SURFACE": "0"})
            except Exception as e:
                self.record_error("surfaces", "rtm-legacy", "rtm", e)
            save_json(self.surfaces_path, sf)
            for rep in range(1, 4):
                log("  mgl surfaces rep %d/3" % rep)
                order = ["default", "fast", "vf"] if rep % 2 else ["vf", "fast", "default"]
                for cfg_name in order:
                    try:
                        val = self.run_surface_mgl(cfg_name)
                        sf["mgl"].setdefault(cfg_name, []).append(round(val, 3))
                        save_json(self.surfaces_path, sf)
                        log("    mgl %-7s %.3f s" % (cfg_name, val))
                    except Exception as e:
                        self.record_error("surfaces", "mgl-surface", cfg_name, e)
            try:
                sf["ce"]["wall_seconds_60f"] = round(self.run_surface_ce(), 3)
                log("  manimce surface: %.3f s" % sf["ce"]["wall_seconds_60f"])
            except Exception as e:
                self.record_error("surfaces", "ce-surface", "ce", e)
            save_json(self.surfaces_path, sf)

        self.finish(meta)

    def finish(self, meta):
        elapsed = round(time.time() - START, 1)
        summary = {"meta": meta, "elapsed_seconds": elapsed,
                   "errors": self.errors, "medians": {}}
        for scope, cases in self.results.get("results", {}).items():
            summary["medians"][scope] = {}
            for case, cfgs in cases.items():
                summary["medians"][scope][case] = {}
                for key, vals in cfgs.items():
                    if vals:
                        summary["medians"][scope][case][key] = {
                            "median_s": round(statistics.median(vals), 3),
                            "samples_s": vals,
                        }
        summary["surfaces"] = self.surfaces
        save_json(os.path.join(self.out, "summary.json"), summary)
        lines = ["RTM 3-engine benchmark summary",
                 "output: " + self.out,
                 "platform: %s / %s" % (meta.get("platform"), meta.get("cpu")),
                 "elapsed: %.1f s" % elapsed,
                 "errors: %d" % len(self.errors), ""]
        for scope in ("4s", "20s"):
            if scope in summary["medians"]:
                lines.append("[%s]" % scope)
                for case, cfgs in summary["medians"][scope].items():
                    vals = ", ".join("%s=%.3f" % (k, v["median_s"]) for k, v in cfgs.items())
                    lines.append("  %-9s %s" % (case, vals))
                lines.append("")
        if self.surfaces:
            lines.append("[surfaces]")
            lines.append(json.dumps(self.surfaces, ensure_ascii=False))
            lines.append("")
        if self.errors:
            lines.append("[errors]")
            for e in self.errors:
                lines.append("  %s/%s/%s: %s" % (e["phase"], e["case"], e["cfg"], e["error"].splitlines()[0][:200]))
        txt = "\n".join(lines) + "\n"
        with open(os.path.join(self.out, "summary.txt"), "w", encoding="utf-8") as f:
            f.write(txt)
        log("\n" + txt)
        status = "DONE_WITH_ERRORS" if self.errors else "DONE_OK"
        with open(os.path.join(self.out, "status.json"), "w", encoding="utf-8") as f:
            json.dump({"status": status, "elapsed_seconds": elapsed,
                       "errors": len(self.errors), "output": self.out,
                       "finished": datetime.datetime.now().astimezone().isoformat(timespec="seconds")},
                      f, indent=2)
        if self.a.output_root or not self.a.output:
            root = os.path.abspath(self.a.output_root or
                                   os.path.join(os.path.expanduser("~"), "Desktop", "RTM-Bench-Results"))
            try:
                os.makedirs(root, exist_ok=True)
                with open(os.path.join(root, "LATEST.txt"), "w", encoding="utf-8") as f:
                    f.write(self.out + "\n")
            except Exception:
                pass
        log("STATUS: " + status)
        log("OUTPUT_DIR: " + self.out)
        LOG_FH.flush()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rtm-python", required=True)
    ap.add_argument("--ce-python", required=True)
    ap.add_argument("--mgl-python", required=True)
    ap.add_argument("--platform", choices=["windows", "mac", "linux"], default="windows")
    ap.add_argument("--font", default=None, help="font for RTM/CE/MGL text (default Cambria on Windows, Times New Roman on mac)")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--output", default=None, help="exact output directory")
    ap.add_argument("--output-root", default=None, help="parent dir; creates <tag>-<timestamp> inside")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--skip-scenes", action="store_true")
    ap.add_argument("--skip-long", action="store_true", help="skip 20 s heavy row")
    ap.add_argument("--skip-surfaces", action="store_true")
    args = ap.parse_args()
    b = Bench(args)
    b.run()
    return 1 if b.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
