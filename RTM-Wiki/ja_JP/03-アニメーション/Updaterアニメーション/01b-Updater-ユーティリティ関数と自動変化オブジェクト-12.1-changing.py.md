# Updater ユーティリティ関数と自動変化オブジェクト: 12.1 + changing.py

このページでは2つのことを扱います：12.1 の Updater ユーティリティ関数（モジュールレベル関数、アニメーションクラスではありません）と、時間とともに自動的に変化するオブジェクト（`changing.py`）です。

前者は **updater が取り付けられた mobject** を返します。後者は **自身の updater を持つ Mobject（Animation ではありません）** です。どちらも同じ使い方です：最初に呼び出し、その後 `self.add(...)` します。`play` は必要ありません。

すべてレンダリング・検証済みです（`override_animation` は配線されていますが、目に見えるパラメータの違いはありません。ページ末尾参照）。アニメーションクラスについては [01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち](01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち.md) を参照してください。

## パラメータ

### 12.1 Updater ユーティリティ関数（モジュールレベル関数、アニメーションクラスではありません）

**目的**: オブジェクトに updater を取り付ける便利な方法。**戻り値**: updater を取得した mobject（そのまま `self.add(...)` します）。

| 関数（ソース `mobject_update_utils.py`） | シグネチャ | 目的 |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | 毎フレーム `func()` でオブジェクトを**再生成**します（`mob.become(func())`）。`ValueTracker` と組み合わせて「パラメータに応じて変化する接線・補助円」を描くのが定番の使い方です |
| `always` | `always(method, *args, **kwargs) -> Mobject` | 毎フレーム `method(*args, **kwargs)` を呼び出します（`method` は mobject のバインドされたメソッドでなければなりません）。例：`always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | `always` と同じですが、引数は毎フレーム再評価される**ジェネレータ関数**です。例：`f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | 毎秒 `rate` 単位だけ `direction` 方向に一定速度でシフトします |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | 毎秒 `rate` ラジアン回転します（`**kwargs` は `rotate` に渡されます。例：`about_point`） |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | 任意のアニメーションを**その mobject 上の updater に変換**します：`play` 不要。シーン時間とともに自動的に進行します。`delay` は秒単位の遅延です |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`、無限ループです |
| `override_animation` | `override_animation(animation_class) -> decorator` | `Mobject` サブクラスのメソッドをデコレートして、その mobject 上で特定のアニメーションクラスを**上書き**します（ソース `animation/animation.py`）。現在配線済み：RTM の `Animation.__new__` が上書きレジストリを参照し、`animation_override_for` は名前空間をまたいだ同名フォールバックをサポートし、`use_override=False` で元のクラスを維持し、双方向で動作します。目に見えるパラメータの違いがないためデモはしていません |

クイックスタート:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # play なし。時間とともに自動的に書き込まれます
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**点関数が辿った軌跡を記録し、線として描画します**：毎フレーム `traced_point_func()`（引数なし関数、通常は `dot.get_center`）を呼び出し、新しい点を自身に追加します。`dissipating_time` が指定された場合、トレースはその秒数後に**セグメントごとに消えていき**、残像効果を生み出します。**継承**: `TracedPath(VMobject)`（`metaclass=ConvertToOpenGL`）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | 追跡する点を返す引数なし関数（例：`circ.get_start`, `dot.get_center`） |
| `stroke_width` | `float` | `2` | トレース線の太さ |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | トレースの色 |
| `dissipating_time` | `float \| None` | `None` | 消散時間。`None` は永久に保持 |
| `**kwargs` | … | — | その他の `VMobject` パラメータ（`stroke_opacity=[0,1]` で半透明の軌跡、`fill_opacity` など） |

> **戻り値**: `TracedPath` インスタンス（`VMobject` です。そのまま `self.add(...)` します）。

クイックスタート:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

オブジェクトを**色が変わり続け、行ったり来たり描画される境界線**で包み込み、自動的に循環します。テキストを継続的に目立たせるのに適しています。境界線は2つのアウトラインコピーで構成され、1つは「描画中」、もう1つは「フェードアウト中」です。**継承**: `AnimatedBoundary(VGroup)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | 境界線を描く対象のオブジェクト |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | 循環的に使用される色シーケンス |
| `max_stroke_width` | `float` | `3` | 最大ストローク幅 |
| `cycle_rate` | `float` | `0.5` | サイクル速度倍率 |
| `back_and_forth` | `bool` | `True` | `True` は行ったり来たり描画、`False` は一方向に循環 |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | 描画 / フェードアウトのレート関数 |
| `**kwargs` | … | — | `VGroup` パラメータ |

> **戻り値**: `AnimatedBoundary` インスタンス（`VGroup` です。そのまま `self.add(...)` します）。

クイックスタート:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### サンプル: 12.1 ユーティリティ / TracedPath / AnimatedBoundary 項目別

このページの完成クリップは、always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary の順に各セグメントを1つずつデモし、すべてのパラメータを画面上にラベル表示します。

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w=1280 / h=720 / hidden=True
        win.scene = self                          # param win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   #title uses ASCII only: two-engine font fallback is more stable
        win.play(Write(title), run_time=1.5)

        # —— Step 1: always_redraw(func) —— regenerate the object from func() every frame ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # param func: regenerated every frame ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=2.5, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.9)

        # —— Step 2: always / f_always —— call a bound method every frame / re-evaluate arguments every frame ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # param method(*args): fixed arguments, called every frame ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # param method(*generator functions): re-evaluated every frame ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.9)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=2.4, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.9)

        # —— Step 3: always_shift / always_rotate —— no play, changes automatically with time ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # param direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # param rate=PI ✓ (default 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.9)
        self.add(tri)
        win.play(Wait(2.4))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.9)

        # —— Step 4: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(3.2))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # param animation ✓
            Write(words, run_time=2.0), cycle=False, delay=0.3)   # param cycle=False / delay=0.3 ✓
        cycle_animation(                                    # param animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.7))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.9)
        self.add(words, wave)
        win.play(Wait(3.2))                                 # the animation itself is not played; the updater advances with time
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.9)

        # —— Step 5: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— record a point's path and draw it as a line ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # param traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # param stroke_width=5 ✓ (default 2)
            stroke_color=YELLOW,                            # param stroke_color=YELLOW ✓ (default WHITE)
            dissipating_time=0.6,                           # param dissipating_time=0.6 ✓ (trail dissipates)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.9)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=3.2, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.9)

        # —— Step 6: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # param vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # param colors ✓ (default [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # param max_stroke_width=4 ✓ (default 3)
            cycle_rate=3,                                   # param cycle_rate=3 ✓ (default 0.5)
            back_and_forth=True,                            # param back_and_forth=True ✓ (draws back and forth)
            draw_rate_func=smooth,                          # param draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # param fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.9)
        self.add(txt, boundary)
        win.play(Wait(2.4))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Updater_Tools,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Updater-Tools.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 「play なしで動く」6つのセグメント。

- セグメント1: `always_redraw` が `ValueTracker` の角度から毎フレーム青いドットを再生成。`alpha` を0からπへ進めると、ドットが弧を描いて走るのが見えます。
- セグメント2: `always` が毎フレームオレンジの四角形を `next_to(赤いドット, DOWN)` に配置。`f_always` はラベルを**再評価される** `dot2.get_center` を使って赤いドットに貼り付けます。赤いドットは右へ5単位移動します。
- セグメント3: `always_shift` + `always_rotate` が三角形を同時に上昇・回転させます。`Wait(1.5)` するだけで時間が自動的に進みます。
- セグメント4: `turn_animation_into_updater(Write(...))` が0.3秒の遅延後に「Welcome」を自動書き込みし、`cycle_animation(ApplyWave(...))` が波を永久にループさせます。`Wait(2.0)` の間は updater だけが動きます。
- セグメント5: `TracedPath` が回転する円の開始点の軌跡を黄色いトレイルとして描画（`dissipating_time=0.6`、描画されると同時に消散）。
- セグメント6: `AnimatedBoundary` が「So shiny!」を赤/緑/青を循環する行ったり来たりの境界線で包みます。

各セグメントはステージをクリアする前に `clear_updaters()` を呼んで、updater が次のセグメントに生き残らないようにしています。

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> 注意:
>
> - これらの「自動変化」オブジェクトは**シーン時間が進む**ことでのみ動きます。RTM では時間を流すために `win.play(Wait(...))`（または他の play）が必要です。`self.add` して待つだけでは何も起こりません。
> - `turn_animation_into_updater` / `cycle_animation` は現在 RTM 独自のアニメーションクラスにブリッジされています（`t = origin + alpha*run_time` 正規化駆動、終了時に削除。manim アニメーションは元の関数を通ります）。両方のソースを投入できます。このページのサンプルは manim のネイティブクラスのままです（デモは再レンダリングしていません）。
> - `always`/`f_always` の `method` は mobject の**バインドされたメソッド**でなければなりません。
> - セグメントを切り替える前に `clear_updaters()` を忘れないでください。さもないとオブジェクトが古い updater に引きずられ続けます。

関連: [アップデータアニメーションとアップデータツール：UpdateFromFunc とその仲間たち](01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち.md) · [Updaters: Mobject のメソッド](../../02-Mobject/08-Updaters-Mobject-のメソッド.md) · [アップデータユーティリティ（モジュールレベル）](../../02-Mobject/08b-アップデータユーティリティ-モジュールレベル.md)
