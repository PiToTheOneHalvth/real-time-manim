# Grow: GrowArrow / SpinInFromNothing

Grow ファミリーの2つの特殊化: `GrowArrow` は矢印を開始点から先端に向かって成長させ、`SpinInFromNothing` はオブジェクトを回転させながら成長させます。

## 引数

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

矢印は**開始点から先端に向かって成長します**。これは矢印やベクトルを出現させる標準的な方法です。開始状態では `scale(0)` と `move_to(arrow.get_start)` が実行され、レンダラーの `_grow_scale` / `_grow_point` チャンネルによって処理されるため、先端は常に目標方向に向かって成長します。`GrowArrow(Animation)` を継承します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (必須) | 出現する矢印オブジェクト |
| `point_color` | `ParsableManimColor \| None` | `None` | 開始時の色。`None` の場合、オブジェクト自身の色を維持します。**任意の色を受け付けます** |
| `**kwargs` | `Any` | — | `Animation` の共通パラメータ (`run_time=1.0`, `rate_func`…)。`Transform` のサブクラスではないため、`path_arc`/`path_func` は無視され、何も行いません |

> **戻り値**: `GrowArrow` インスタンス。

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

回転しながら**中心から成長します**。RTM の実装では `_grow_rot = angle * alpha` をレンダラーに書き込み、パス関数を経由しません。`angle` は成長中の追加回転の合計です (`2*PI` = 1回転)。`SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)` (RTM ネイティブの継承チェーン) を継承します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 出現するオブジェクト |
| `angle` | `float` | `PI / 2` | 成長中の追加回転の合計。**任意のラジアン値を受け付けます** (`2*PI` で1回転、`PI/2` で90度のみ) |
| `point_color` | `ParsableManimColor \| None` | `None` | 開始時の色。`None` の場合、オブジェクト自身の色を維持します |
| `**kwargs` | `Any` | — | `Animation` の共通パラメータ。RTM ネイティブ版には **`path_func` パラメータがまったくありません** (回転はパス補間ではなく `_grow_rot` チャンネルで行われるため)。したがって、`path_func=` を渡しても `**kwargs` に飲み込まれ、何も行いません |

> **戻り値**: `SpinInFromNothing` インスタンス。

#### サンプル: 開始点から成長する矢印 / 2つの角度でのスピンイン

`GrowArrow` (`point_color=RED`、矢印は開始点から先端に向かって成長) と `SpinInFromNothing` (`angle=2*PI` で追加1回転 + `point_color=BLUE`、デフォルト `angle=PI/2` の小さな回転と対比)。

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowArrow: 矢印は開始点から先端に向かって成長する ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=1.7)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(
            GrowArrow(arr,                          # 引数 arrow
                      point_color=RED,              # 引数 point_color=RED (開始時は赤みがかり、成長するにつれて金色に戻る)
                      run_time=1.7),                # 引数 **kwargs(run_time)
            run_time=1.7,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=0.5)

        # --- 2. SpinInFromNothing: 回転しながら成長する (angle はデフォルトではなく、追加で1回転) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # 引数 mobject
                star,
                angle=2 * PI,                       # 引数 angle=2*PI (成長中に追加で1回転)
                point_color=BLUE,                   # 引数 point_color=BLUE
                run_time=1.9),                      # 引数 **kwargs(run_time)
            run_time=1.9,
        )
        # 対比: デフォルト角度 PI/2 での小さな回転
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # 引数 mobject
                ci,
                angle=PI / 2,                       # 引数 angle=PI/2 (= デフォルト、90度のみ)
                run_time=1.5),                      # 引数 **kwargs(run_time)
            run_time=1.5,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 3つのセグメントを順番に実行します。

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)` は金色の矢印を左の開始点から右の先端に向かって成長させ、開始時に赤みがかかります。
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)` は紫色の星を、青みがかった色から始めて、追加で1回転しながら成長させます。
- (3) 対照群の `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)` はデフォルトの角度を使用し、90度しか回転しません。回転数の違いは一目瞭然です。

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> 注意:
>
> - `angle` は「成長中にどれだけ回転するか」にのみ影響し、最終的な姿勢には影響しません (終了状態は常にオブジェクト自身の角度です)。
> - **出現経路** (曲線に沿って飛んでくるなど) をカスタマイズする場合、RTM 独自の `SpinInFromNothing` / `GrowArrow` には **`path_func` がありません** (`Transform` サブクラスではないため、無視されます)。代わりに `Transform(path_func=...)` または `MoveAlongPath` を使用してください。

未実演:

- `point_color=None`: 個別のクリップはありません (デフォルト = オブジェクト自身の色を維持します)。
- カスタム `path_func` パス: RTM 独自の `SpinInFromNothing` には **そのようなパラメータがありません** (回転はパス補間ではなく `_grow_rot` によって行われます)。したがって、それを渡しても何も起こりません。CE 版のみが `path_func` を占有するために `spiral_path(angle)` を使用します。

サンプルの docstring にある古い記述は CE 系列に従っています。このページのパラメータ表が正式なものです。

---

関連: [Grow ファミリー (Point / Center / Edge)](01-Grow-Grow-ファミリー-点-中心-辺から.md) · [強調と点滅](../強調とハイライト/01-Indicate-と-Flash-Indicate-Flash-Blink.md) · [Transform コア](../変換/01-Transform-Core-A-を-B-に変える.md)
