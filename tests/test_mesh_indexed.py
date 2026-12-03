# -*- coding: utf-8 -*-
"""Indexed mesh submission and MeshGroup geometry."""
import os
import sys
import warnings

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from real_time_manim.mesh import (  # noqa: E402
    MAX_MESH_VERTS,
    MAX_QUADS,
    MAX_QUADS_LEGACY,
    MeshBatch,
    MeshGroup,
)


def _quads(n, offset=0.0):
    quads = np.zeros((n, 4, 3))
    colors = np.ones((n, 4, 4), dtype=np.float32)
    for i in range(n):
        x = offset + (i % 10) * 0.5
        y = (i // 10) * 0.5
        quads[i] = [[x, y, 0], [x + 0.4, y, 0],
                    [x + 0.4, y + 0.4, 0], [x, y + 0.4, 0]]
        colors[i, :, :3] = [0.2, 0.6, 0.9]
    return quads, colors


def _rows(pointer, n):
    return np.ctypeslib.as_array(pointer, shape=(n, 7))


def test_constants_match_the_native_layout():
    assert MAX_QUADS == MAX_MESH_VERTS // 4
    assert MAX_QUADS_LEGACY == MAX_MESH_VERTS // 6
    assert MeshBatch.MAX_QUADS == MAX_QUADS
    assert MeshBatch.MAX_QUADS_LEGACY == MAX_QUADS_LEGACY


def test_append_build_is_four_vertices_and_sequential_indices():
    batch = MeshBatch()
    batch.append(*_quads(3))
    n, verts, icount, idx = batch.build_indexed_vertices(None, 800, 450)
    assert n == 12 and icount == 18
    assert verts.shape == (12, 7)
    assert idx.dtype == np.uint32
    assert idx[:6].tolist() == [0, 1, 2, 0, 2, 3]
    assert idx[6:12].tolist() == [4, 5, 6, 4, 6, 7]
    assert int(idx.max()) == 11


def test_indexed_build_matches_the_expanded_fallback():
    batch = MeshBatch()
    batch.append(*_quads(4))
    n_idx, indexed, _, idx = batch.build_indexed_vertices(None, 800, 450)
    n_legacy, legacy = batch.build_vertices(None, 800, 450)
    legacy = _rows(legacy, n_legacy)
    rebuilt = indexed[idx]

    def key(rows):
        return rows[np.lexsort(tuple(rows[:, i] for i in range(6, -1, -1)))]
    assert np.array_equal(key(rebuilt), key(legacy))
    assert n_idx == 16 and n_legacy == 24


def test_append_indexed_build_carries_per_quad_corner_colours():
    vertices = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                         [2, 0, 0], [2, 1, 0]], dtype=float)
    quads = np.array([[0, 1, 2, 3], [1, 4, 5, 2]], dtype=int)
    colors = np.ones((2, 4, 4), dtype=np.float32)
    colors[0] = [1.0, 0.0, 0.0, 1.0]
    colors[1] = [0.0, 1.0, 0.0, 1.0]
    batch = MeshBatch().append_indexed(vertices, quads, colors)

    n, out, icount, idx = batch.build_indexed_vertices(None, 800, 450)
    assert n == 8 and icount == 12
    # Vertices 1 and 2 are shared by both quads, but each quad's four output
    # vertices still carry that quad's own corner colours.
    assert np.all(out[:4, 3] == 1.0) and np.all(out[:4, 4] == 0.0)
    assert np.all(out[4:, 3] == 0.0) and np.all(out[4:, 4] == 1.0)


def test_indexed_build_cache_and_dirty_mark():
    quads, colors = _quads(4)
    vertices = quads.reshape(-1, 3)
    indices = np.arange(len(vertices)).reshape(-1, 4)
    batch = MeshBatch().append_indexed(vertices, indices, colors)

    first = batch.build_indexed_vertices(None, 800, 450)
    again = batch.build_indexed_vertices(None, 800, 450)
    assert again[1] is first[1]          # same cached output buffer
    batch.mark_geometry_dirty()
    fresh = batch.build_indexed_vertices(None, 800, 450)
    assert np.array_equal(fresh[1], first[1])


def test_group_concatenates_in_list_order():
    a, b = MeshBatch(), MeshBatch()
    a.append(*_quads(2))
    b.append(*_quads(3, offset=10.0))
    group = MeshGroup(a, b)

    n, verts, icount, idx = group.build_indexed_vertices(None, 800, 450)
    assert n == 20 and icount == 30
    assert idx[12:18].tolist() == [8, 9, 10, 8, 10, 11]
    assert int(idx.max()) == 19

    same = MeshGroup([a, b]).build_indexed_vertices(None, 800, 450)
    assert np.array_equal(same[1], verts)


def test_group_matches_one_batch_of_the_same_quads():
    quads, colors = _quads(6)
    one = MeshBatch()
    one.append(quads, colors)

    left, right = MeshBatch(), MeshBatch()
    left.append(quads[:2], colors[:2])
    right.append(quads[2:], colors[2:])
    group = MeshGroup(left, right)

    _, verts_one, _, idx_one = one.build_indexed_vertices(None, 800, 450)
    _, verts_split, _, idx_split = group.build_indexed_vertices(
        None, 800, 450)
    assert np.array_equal(verts_one[idx_one], verts_split[idx_split])


def test_group_accepts_indexed_batches_and_truncates_whole_quads():
    quads, colors = _quads(5)
    vertices = quads.reshape(-1, 3)
    indices = np.arange(len(vertices)).reshape(-1, 4)
    batch = MeshBatch().append_indexed(vertices, indices, colors)

    group = MeshGroup(batch)
    group.MAX_QUADS = 3
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        n, _, icount, idx = group.build_indexed_vertices(None, 800, 450)
        group.build_indexed_vertices(None, 800, 450)
    assert n == 12 and icount == 18 and int(idx.max()) == 11
    assert len(caught) == 1
    assert "MAX_QUADS_INDEXED" in str(caught[0].message)


def test_append_over_capacity_raises_before_native():
    batch = MeshBatch()
    quads, colors = _quads(2)
    batch.MAX_QUADS = 1
    with pytest.raises(ValueError, match="capacity exceeded"):
        batch.append(quads, colors)


def test_direct_array_growth_truncates_to_whole_quads():
    batch = MeshBatch()
    batch.MAX_QUADS_INDEXED = 5
    batch.quads = np.zeros((7, 4, 3))
    batch.colors = np.ones((7, 4, 4), dtype=np.float32)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        n, _, icount, _ = batch.build_indexed_vertices(None, 800, 450)
    assert n == 20 and icount == 30
    assert any("MAX_QUADS_INDEXED" in str(w.message) for w in caught)
