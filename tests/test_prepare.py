# -*- coding: utf-8 -*-
"""Shared scene preparation across recording workers."""
import os
import subprocess
import sys
import textwrap

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.prepare import (  # noqa: E402
    PREPARE_DIR_ENV,
    PREPARE_PATH_ENV,
    prepared,
    scene_prepared,
    shared_prepare,
)


def test_shared_prepare_computes_once(tmp_path, monkeypatch):
    monkeypatch.setenv(PREPARE_DIR_ENV, str(tmp_path))
    calls = []

    def build():
        calls.append(1)
        return {"verts": np.arange(4)}

    first = shared_prepare("terrain", build)
    again = shared_prepare("terrain", build)
    assert len(calls) == 1
    np.testing.assert_array_equal(first["verts"], again["verts"])


def test_version_invalidates_the_cache(tmp_path, monkeypatch):
    monkeypatch.setenv(PREPARE_DIR_ENV, str(tmp_path))
    assert shared_prepare("k", lambda: 1, version=1) == 1
    assert shared_prepare("k", lambda: 2, version=2) == 2
    # The old version is still on disk, uncoupled.
    assert shared_prepare("k", lambda: 3, version=1) == 1


def test_unpicklable_result_names_the_contract(tmp_path, monkeypatch):
    monkeypatch.setenv(PREPARE_DIR_ENV, str(tmp_path))
    with pytest.raises(TypeError, match="cannot be shared with worker"):
        shared_prepare("bad", lambda: (lambda x: x))


def test_scene_prepare_publishes_and_restores(monkeypatch):
    monkeypatch.delenv(PREPARE_PATH_ENV, raising=False)
    monkeypatch.delenv(PREPARE_DIR_ENV, raising=False)
    calls = []

    class S:
        @classmethod
        def prepare(cls):
            calls.append(1)
            return {"value": np.array([1.0, 2.0])}

    with scene_prepared(S):
        assert calls == [1]
        assert os.path.isdir(os.environ[PREPARE_DIR_ENV])
        value = prepared()
        np.testing.assert_array_equal(value["value"], [1.0, 2.0])
    assert prepared() is None
    assert PREPARE_PATH_ENV not in os.environ
    assert PREPARE_DIR_ENV not in os.environ


def test_user_prepare_dir_is_not_removed(tmp_path, monkeypatch):
    monkeypatch.setenv(PREPARE_DIR_ENV, str(tmp_path))
    marker = tmp_path / "keep.txt"
    marker.write_text("keep", encoding="utf-8")

    class S:
        pass

    with scene_prepared(S):
        assert os.environ[PREPARE_DIR_ENV] == str(tmp_path)
    assert marker.read_text(encoding="utf-8") == "keep"
    assert os.environ[PREPARE_DIR_ENV] == str(tmp_path)
    assert not (tmp_path / "scene.prepare").exists()


def test_shared_prepare_is_computed_once_across_processes(tmp_path):
    counter = tmp_path / "count.txt"
    script = tmp_path / "worker.py"
    script.write_text(textwrap.dedent("""
        import os, sys, time
        sys.path.insert(0, %r)
        from real_time_manim.prepare import shared_prepare

        def build():
            with open(os.environ["COUNTER"], "a", encoding="utf-8") as fh:
                fh.write("x")
            time.sleep(0.4)
            return 42

        print(shared_prepare("cross", build))
    """ % REPO), encoding="utf-8")

    env = dict(os.environ)
    env["COUNTER"] = str(counter)
    env[PREPARE_DIR_ENV] = str(tmp_path / "shared")
    procs = [subprocess.Popen([sys.executable, str(script)], env=env,
                              stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
             for _ in range(2)]
    outs = [p.communicate(timeout=120) for p in procs]
    assert all(p.returncode == 0 for p in procs), outs
    assert all(out.strip() == b"42" for out, _ in outs), outs
    assert counter.read_text(encoding="utf-8") == "x"
