# -*- coding: utf-8 -*-
"""Estimate what a record will cost before committing to it.

Film work is planned in minutes, and ``fast_record_scene`` gives no hint until
the file is on disk: a dense 4-second clip is ~30 s, a 40-second one is five
minutes.  ``estimate_record`` prepares the scene once (the same probe a
``jobs=N`` split already pays), samples a handful of frames, encodes the
samples, and extrapolates.

    from real_time_manim import estimate_record
    info = estimate_record(MyScene)
    print(info["frames"], "frames,", round(info["seconds"], 1), "s")

The numbers are a model, not a promise: it reports the measured evaluation,
drawing and encoding costs per frame so a caller can see which half dominates,
and it gives the single-pass estimate plus one for ``jobs=N`` (which repeats
the evaluation in every worker -- see ``_record_worker``).
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import time
from typing import Any, Callable, Dict, Optional, Union

__all__ = ["estimate_record"]

#: Frames sampled to measure the per-frame cost.  Five spreads across short and
#: long clips without making the probe itself noticeable.
_SAMPLE = 5

#: Frames drawn and read back for the draw sample (and the encode sample).
_DRAW_SAMPLE = 24

#: Frames encoded in the first of the two encode passes; the second pass uses
#: all of them, and the difference is the per-frame encode cost with ffmpeg's
#: own start-up removed.
_ENCODE_SPLIT = 12


def _encode_ms(frames, width, height, fps, encoder, crf, preset, threads):
    """Wall time per frame of the real ffmpeg pipeline for these frames."""
    from real_time_manim.window.recording import (
        encoder_threads,
        fast_pipe_ffmpeg_args,
        resolve_encoder,
    )

    settings = resolve_encoder(encoder, crf, preset, None, None)
    if not frames:
        return 0.0
    fd, tmp = tempfile.mkstemp(suffix=".mp4")
    os.close(fd)
    try:
        args = fast_pipe_ffmpeg_args(
            width, height, fps, "bgra", tmp,
            threads=threads or encoder_threads(max(1, os.cpu_count() or 2)))
        proc = subprocess.Popen(args, stdin=subprocess.PIPE,
                                stderr=subprocess.DEVNULL)
        t0 = time.perf_counter()
        try:
            with proc.stdin as pipe:
                for data in frames:
                    pipe.write(data)
        except (BrokenPipeError, ValueError):
            pass
        proc.wait()
        return (time.perf_counter() - t0) / len(frames) * 1000.0
    except FileNotFoundError:
        return 0.0
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def estimate_record(scene: Union[type, Any, Callable[[], None]],
                    *, fps: int = 60, workers: int = 4, device: Any = None,
                    encoder: Optional[str] = None, crf: Optional[int] = None,
                    preset: Optional[str] = None) -> Dict[str, Any]:
    """Prepare ``scene`` once and estimate its recording cost.

    Parameters mirror :func:`~real_time_manim.record.fast_record_scene` where
    they matter: ``fps`` changes the frame count, ``workers`` the parallel
    estimate, ``device`` the GPU the probe runs on, and the encoder arguments
    the cost of the encode sample (the defaults are what a plain
    ``fast_record_scene`` uses).

    Returns ``frames``, ``seconds`` (single pass), ``seconds_parallel``
    (``workers`` processes), ``eval_ms`` / ``draw_ms`` / ``encode_ms``
    (measured per frame) and ``construct_s`` (scene build).
    """
    from real_time_manim.frames import FrameServer
    from real_time_manim.record import _device_selection

    with _device_selection(device):
        t0 = time.perf_counter()
        server = FrameServer(scene, hidden=True)
        construct_s = time.perf_counter() - t0
        try:
            times = server.timeline.frame_times(fps)
            n = len(times)
            if n <= 0:
                return {"frames": 0, "seconds": construct_s,
                        "seconds_parallel": construct_s, "eval_ms": 0.0,
                        "draw_ms": 0.0, "encode_ms": 0.0,
                        "construct_s": construct_s, "workers": 1}
            # Sample one contiguous block mid-clip.  Frames picked out of
            # order would each pay a seek (restore baseline + replay earlier
            # entries), which a forward record never does; the first frame of
            # the block pays it too, so the timing starts at the second one.
            block = max(2, _DRAW_SAMPLE)
            base = min(max(1, int(n * 0.55)), max(1, n - block))
            idxs = [i for i in range(base, min(n, base + block))]
            if len(idxs) < 3:                      # very short clip
                idxs = list(range(n))
            # Evaluation alone (no draw/sync/tick): the half every worker of a
            # `jobs=N` record repeats for the frames before its window.
            t0 = time.perf_counter()
            for i in idxs[:_SAMPLE]:
                server.timeline.render_at(times[i], draw=False)
            warm = time.perf_counter() - t0
            t0 = time.perf_counter()
            for i in idxs[1:_SAMPLE + 1]:
                server.timeline.render_at(times[i], draw=False)
            eval_s = (time.perf_counter() - t0) / max(1, len(idxs[1:_SAMPLE + 1]))
            # The same block drawn + read back, keeping the pixels so the
            # encoder can be timed on real content.
            shots = []
            server.grab_pixels(times[idxs[0]])     # pays the seek to the block
            t0 = time.perf_counter()
            for i in idxs[1:]:
                shots.append(server.grab_pixels(times[i]))
            drawn = max(1, len(idxs) - 1)
            draw_s = max((time.perf_counter() - t0) / drawn - eval_s, 0.0)
            del warm
            width, height = server.frame_size
        finally:
            server.close()

    if len(shots) > _ENCODE_SPLIT:
        # Two passes: the second encodes `len(shots)` frames, the first
        # `_ENCODE_SPLIT`; the difference drops ffmpeg's start-up and flush.
        long_ms = _encode_ms(shots, width, height, fps, encoder, crf, preset,
                             None)
        short_ms = _encode_ms(shots[:_ENCODE_SPLIT], width, height, fps,
                              encoder, crf, preset, None)
        tail = len(shots) - _ENCODE_SPLIT
        encode_ms = max((long_ms * len(shots) - short_ms * _ENCODE_SPLIT)
                        / tail, 0.0)
    else:
        encode_ms = _encode_ms(shots, width, height, fps, encoder, crf,
                               preset, None)
    encode_s = encode_ms / 1000.0
    workers = max(1, int(workers))
    # ffmpeg encodes in its own process while the next frame is rendered, so a
    # frame costs the larger of the two halves, not their sum (measured: 5.5 ms
    # evaluate + 24.3 draw + 26.1 encode models a 31.2 ms/frame wall clock).
    render_s = eval_s + draw_s
    per_frame = max(render_s, encode_s)
    # Parallel estimate is a lower bound: every worker repeats the evaluation of
    # the frames before its window, and N processes contend for one GPU.
    parallel = construct_s + eval_s * n + max(draw_s, encode_s) * n / workers
    return {
        "frames": n,
        "seconds": construct_s + per_frame * n,
        "seconds_parallel": parallel,
        "eval_ms": eval_s * 1000.0,
        "draw_ms": draw_s * 1000.0,
        "encode_ms": encode_ms,
        "construct_s": construct_s,
        "workers": workers,
    }
