"""clear_tex_cache: the inverse of restore/save_tex_cache."""
import os

from real_time_manim.util import clear_tex_cache


def _mk(path, *names):
    os.makedirs(path, exist_ok=True)
    for n in names:
        with open(os.path.join(path, n), "w", encoding="utf-8") as fh:
            fh.write("x")
    return path


def test_clears_media_tex_and_persistent_cache(tmp_path):
    media = tmp_path / "media"
    tex = _mk(str(media / "Tex"), "a.svg", "a.tex", "b.svg")
    cache = _mk(str(tmp_path / "tex_cache"), "c.svg")

    n = clear_tex_cache(cache_dir=str(cache), media_dir=str(media), verbose=False)

    assert n == 4
    assert not os.path.exists(tex)          # emptied folder is dropped
    assert not os.path.exists(cache)


def test_dry_run_removes_nothing(tmp_path):
    media = tmp_path / "media"
    tex = _mk(str(media / "Tex"), "a.svg")

    n = clear_tex_cache(cache_dir=None, media_dir=str(media),
                        dry_run=True, verbose=False)

    assert n == 1
    assert os.path.exists(os.path.join(tex, "a.svg"))


def test_only_ext_keeps_other_files(tmp_path):
    media = tmp_path / "media"
    tex = _mk(str(media / "Tex"), "a.svg", "a.tex")

    n = clear_tex_cache(cache_dir=None, media_dir=str(media),
                        only_ext=(".svg",), verbose=False)

    assert n == 1
    assert not os.path.exists(os.path.join(tex, "a.svg"))
    assert os.path.exists(os.path.join(tex, "a.tex"))


def test_cache_dir_none_leaves_the_cache_alone(tmp_path):
    media = tmp_path / "media"
    _mk(str(media / "Tex"), "a.svg")
    cache = _mk(str(tmp_path / "tex_cache"), "c.svg")

    clear_tex_cache(cache_dir=None, media_dir=str(media), verbose=False)

    assert os.path.exists(os.path.join(cache, "c.svg"))


def test_idempotent_when_nothing_exists(tmp_path):
    assert clear_tex_cache(cache_dir=str(tmp_path / "tex_cache"),
                           media_dir=str(tmp_path / "media"),
                           verbose=False) == 0
