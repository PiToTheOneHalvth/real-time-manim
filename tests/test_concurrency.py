"""Concurrency: the guards that make several workers safe.

RTM's parallel recorder runs ``N`` processes.  Three things keep them from
stepping on each other, and none of them needs a GPU:

* ``shared_prepare`` -- one builder per key across processes, published
  atomically, everyone else waits and loads;
* ``_private_media_dir`` -- each worker gets its own ManimCE media tree (its
  SVG pipeline writes a temporary file next to the cache, which two workers
  sharing a directory corrupt);
* ``frame_block`` -- the frame ranges are disjoint and cover the clip.

The first two are exercised here with real processes.
"""
import os
import subprocess
import sys
import time

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

CHILD = r"""
import os, sys, time
sys.path.insert(0, %r)
from real_time_manim.prepare import shared_prepare

def build():
    with open(os.environ["RTM_TEST_COUNTER"], "a", encoding="ascii") as fh:
        fh.write("x")
    time.sleep(0.25)               # long enough for a racing child to double-build
    return {"value": 42}

print(shared_prepare("conc-test", build, version=1)["value"])
"""


def test_shared_prepare_builds_once_across_processes(tmp_path, monkeypatch):
    """Four processes ask for the same key; the builder must run exactly once."""
    cache = tmp_path / "prepare"
    counter = tmp_path / "counter.txt"
    cache.mkdir()
    counter.write_text("", encoding="ascii")
    env = dict(os.environ)
    env["RTM_PREPARE_DIR"] = str(cache)
    env["RTM_TEST_COUNTER"] = str(counter)
    env["PYTHONPATH"] = os.pathsep.join([REPO, env.get("PYTHONPATH", "")])

    started = time.perf_counter()
    procs = [subprocess.Popen([sys.executable, "-c", CHILD % REPO],
                              env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True)
             for _ in range(4)]
    outputs = []
    for proc in procs:
        out, err = proc.communicate(timeout=120)
        assert proc.returncode == 0, err[-800:]
        outputs.append(out.strip())
    elapsed = time.perf_counter() - started

    assert outputs == ["42"] * 4, outputs
    assert counter.read_text(encoding="ascii") == "x", (
        "the builder ran %d times, not once" % len(counter.read_text()))
    # One build + three loads; the four imports dominate, so only sanity here.
    assert elapsed < 60.0


def test_private_media_dir_is_unique_per_worker(tmp_path):
    from real_time_manim._record_worker import _private_media_dir

    a = _private_media_dir(str(tmp_path / "seg_000.mp4"))
    b = _private_media_dir(str(tmp_path / "seg_001.mp4"))
    assert a != b
    assert os.path.isdir(a) and os.path.isdir(b)


def test_the_media_dir_sits_next_to_its_segment(tmp_path):
    from real_time_manim._record_worker import _private_media_dir

    out = str(tmp_path / "seg_002.mp4")
    made = _private_media_dir(out)
    assert made == out + ".media"
    # A second call must reuse it rather than fail on an existing directory.
    assert _private_media_dir(out) == made


def test_frame_blocks_never_overlap():
    from real_time_manim._record_worker import frame_block

    for frames in (2, 7, 240, 1080):
        for jobs in (1, 2, 3, 4, 8):
            seen = []
            for index in range(jobs):
                start, end = frame_block(frames, jobs, index)
                seen.extend(range(start, end))
            assert seen == sorted(set(seen)), (frames, jobs, seen)
            assert seen == list(range(frames)), (frames, jobs)
