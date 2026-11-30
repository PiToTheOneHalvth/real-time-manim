# Scene.play / wait / pause / wait_until の引数

すべてのアニメーションを駆動するエントリポイント。RTM のシーンは manim のレンダラーを使用せず、再生は一律 `win.play(...)` で記述され、待機には `win.play(Wait(...))` の形式が推奨される。

## 引数

### `Scene.play` (RTM 形式: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*anims` | `Animation` / `.animate` ビルダー | — | **複数のアニメーションオブジェクト**を指定可能 (並列再生、合計時間 = 最大の `run_time`)、または `.animate` ビルダー。**裸のメソッドは受け付けない** (`win.play(sq.shift, RIGHT)` は `TypeError` を送出)、裸の mobject も不可 |
| `subcaption` | `str \| None` | `None` | play レベルのサブキャプション: RTM の `win.play` はサブキャプションテキストをメモリに収集し、`subcaption_duration` とペアにする。録画終了時に `export_srt()` が mp4 の隣に `.srt` を自動的に書き出す (デモは [サブキャプションとサウンド](../../01-Scenes-and-Cameras/Scenes/04-Subcaptions-and-Sound.md) を参照)。`Scene.add_subcaption` を直接呼び出しても同じストアに書き込まれ、`.srt` に反映される (2026-10-19 レビュー済み、`tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | 各サブキャプションの表示秒数 (`subcaption` と併用。このページには動画なし) |
| `subcaption_offset` | `float` | `0` | アニメーション開始時点からのサブキャプションのオフセット秒数 (同上) |
| `**kwargs` | `Any` | — | 有効なキーワード: `run_time=` はこの play 内の**すべての**アニメーションの時間を上書きし、`rate_func=` はレートカーブを上書きする (各アニメーションインスタンスへの setattr)。`path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (2026-10-17 以降。manim の `apply_*` が `play(...)` を通じてアーク角を伝播する)。その他のキーワード (例: play レベルの `lag_ratio=`) は**非対応**で、現在は明示的な警告を出力する (認識されない項目のリスト + 「RTM does not support this parameter」)。黙って無視されていた従来と異なる。スタガリングはアニメーションコンストラクタまたは `AnimationGroup` に記述すること |

> **戻り値**: なし。重要: 1 回の `play` の合計時間 = `max(anim.run_time)`。リスト/ジェネレータを一度に再生できる: `win.play(*[FadeIn(m) for m in mobs])`。

### `Wait` / `Scene.wait`

```python
# RTM の待機アニメーション (real_time_manim.vulkan_bind からインポート)。manim の Wait と同じ引数
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | 待機時間 (秒)。**渡せるもの**: 任意の正の数。推奨形式は `win.play(Wait(1.2))` で、`Scene.wait(1.2)` も同等 (内部的に `Wait` を再生する) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 毎フレーム評価される: 各フレーム描画後に一度呼び出され、真になると待機を早期終了する。`frozen_frame=True` とは相互排他で、両方指定すると `ValueError` を送出する。[Play and wait (Scene 章)](../../01-Scenes-and-Cameras/Scenes/03-Play-and-Wait.md) を参照 |
| `frozen_frame` | `bool \| None` | `None` | `True` = 待機中に updater を一切駆動せず、画像をフリーズする。`False` = 通常どおりフレームごとにステップする。`None` (既定) = 自動判定 — updater がない場合はフリーズし、ある場合はステップする |

> **戻り値**: なし。

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: 強制的な静止フレームのポーズで、その間 updater は駆動されず画像はフリーズする |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | 毎フレーム評価される。条件が真になると待機は即座に終了する (`max_time` に到達しない)。前方再生時にのみ有効で、ランダムアクセスフレーム抽出では依然として全時間をレンダリングする |
| `max_time` | `float` | `60` | 待機の上限時間。`stop_condition` が早期に真になった場合、この時間には到達しない |

> **戻り値**: なし。

#### サンプル: win.play の並列/上書き引数と Wait

1 回の `play` で複数のアニメーションを再生する。play レベルの `run_time=1.6` / `rate_func=linear` が各アニメーションに順に setattr され、その後リストが `win.play(*[FadeIn(m) for m in dots])` でアンパックされる。最後に `win.play(Wait(1.2))` で 1.2 秒間静止する。

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w / h / hidden
        win.scene = self                          # 引数 win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— ステップ 1: 1 回の play で複数アニメーション + play レベル run_time / rate_func ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # 引数 *anims: Create
            FadeIn(ci, scale=0.5),               # 引数 *anims: FadeIn(scale)
            run_time=1.6,                        # 引数 **kwargs: run_time (両アニメーションを 1.6 秒に伸長)
            rate_func=linear,                    # 引数 **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— ステップ 2: リストのアンパック: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # 引数 *anims (リスト/ジェネレータをアンパック)
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— ステップ 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # 引数 duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 3 つのステップ —

- ① 1 回の `win.play` で `Create(sq)` と `FadeIn(ci, scale=0.5)` を同時に実行し、play レベルの `run_time=1.6, rate_func=linear` が両方のアニメーションを一定速度で 1.6 秒に伸長する (各アニメーションへの setattr の効果)。
- ② リストのアンパックで 6 つの色付きドットを一度にフェードインする (`*anims` はジェネレータ/リストを受け付ける)。
- ③ 三角形と「still for 1.2 seconds」ラベルを配置し、`win.play(Wait(1.2))` で画像を一切動かさずに 1.2 秒間待機する。

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> 注意: `win.play(...)` のキーワードのうち、`run_time` / `rate_func` が有効で、`path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` も有効 (2026-10-17 以降。manim の `apply_*` がこれらを使ってアーク角を渡す)。その他のキーワードは明示的な「RTM does not support this parameter」警告を出力する (黙って無視されなくなった)。警告を見た場合、play レベルに誤って書いていないか確認すること。
>
> manim の `Wait` ではなく、`real_time_manim.vulkan_bind` の `Wait` を使用すること。

> **2026-10-16 更新**:
>
> - play レベルの 3 つの `subcaption` 引数が配線された (メモリ内収集 + `export_srt()`。録画終了時に mp4 の隣に `.srt` を書き出す。`Scene.add_subcaption` を直接呼び出しても同じストアに書き込まれる。2026-10-19 レビュー済み)。
> - 認識されない play レベルのキーワードは、黙って無視される代わりに明示的な警告を出力するようになった。
> - `Scene.pause` (= `wait(..., frozen_frame=True)`、真の静止フレーム) と `Scene.wait_until` (条件が毎フレーム評価され、真になると打ち切る) は両方実装済み。

未デモ:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — 3 つの play レベル引数は対応済み (メモリ内収集 + `export_srt`。録画終了時に mp4 の隣に `.srt` を書き出す)。ここではデモなし。[サブキャプションとサウンド](../../01-Scenes-and-Cameras/Scenes/04-Subcaptions-and-Sound.md) を参照。`Scene.add_subcaption` を直接呼び出しても同じストアに書き込まれる (2026-10-19 レビュー済み)。
- `Scene.pause` / `Scene.wait_until` と `Wait` の `stop_condition` / `frozen_frame` — 対応済みだがここではデモなし。[Play and wait (Scene 章)](../../01-Scenes-and-Cameras/Scenes/03-Play-and-Wait.md) を参照。
- play レベルの `lag_ratio` — 動画なし。RTM の `win.play` はキーワード `run_time` / `rate_func` を上書きし (2026-10-17 以降は `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` も)、誤って渡すと「RTM does not support this parameter」警告を出力する (無視されなくなった)。スタガリングはアニメーションコンストラクタまたは `AnimationGroup` に記述すること。

---

関連: [ライフサイクルと共通引数](01-Lifecycle-and-Common-Parameters.md) · [.animate 構文](03-animate-Syntax.md) · [Play and wait (Scene 章)](../../01-Scenes-and-Cameras/Scenes/03-Play-and-Wait.md)