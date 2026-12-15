# Grow: Grow ファミリー (点 / 中心 / 辺から)

RTM ネイティブ実装では、ファミリー全体が `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)` を継承しており、共通の意味は **指定された点でゼロサイズから成長する** ことです。オプションで開始色を `point_color` に設定できます。3 つのメンバーは「どこから成長するか」だけが異なります: 指定された点、オブジェクト自身の中心、またはバウンディングボックスの 1 つの辺。

## 引数

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

オブジェクトは、**指定された点**からフルサイズまでスケーリングして出現します (開始状態ではオブジェクトに `scale(0)` を適用し、`move_to(point)` を行います)。これはファミリーの汎用形で、`point` には座標または mobject を指定できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 出現するオブジェクト |
| `point` | `Point3DLike` | — (必須) | 成長の起点。座標配列 (例: `ORIGIN`) または mobject (その中心が使われる) を**受け付けます** |
| `point_color` | `ParsableManimColor \| None` | `None` | 開始時の色。`None` の場合はオブジェクト自身の色を維持します (渡さない場合と同じ)。任意の色を**受け付けます** |
| `**kwargs` | `Any` | — | `Animation` 共通パラメータ (`run_time=1.0`, `rate_func` など)。RTM ネイティブの Grow ファミリーは **`Transform` サブクラスではありません**: `path_arc` / `path_func` を渡しても `**kwargs` に飲み込まれ、**何もしません**。出現経路をカスタマイズするには、代わりに `Transform` または `MoveAlongPath` を使用してください (参照: [Transform コア](../変換/01-Transform-Core-A-を-B-に変える.md)) |

> **戻り値**: `GrowFromPoint` インスタンス。

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

オブジェクトの**自身の中心**から成長します。最も頻繁に使われる出現アニメーションの 1 つです (`FadeIn` よりもしっかりした印象になります)。`point` は中心から自動的に供給されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 出現するオブジェクト |
| `point_color` | `ParsableManimColor \| None` | `None` | 開始時の色。`None` の場合はオブジェクト自身の色を維持します |
| `**kwargs` | `Any` | — | `GrowFromPoint` と同じ (`point` は中心から自動的に供給されます) |

> **戻り値**: `GrowFromCenter` インスタンス。

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

オブジェクトのバウンディングボックスの**1 つの辺**から成長します (`edge` 方向の臨界点)。棒グラフや、辺から展開するラベルに適しています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 出現するオブジェクト |
| `edge` | `Vector3DLike` | — (必須) | 成長元の辺の方向。`DOWN`/`RIGHT`/`UR` などの方向ベクトルを**受け付けます** |
| `point_color` | `ParsableManimColor \| None` | `None` | 開始時の色。`None` の場合はオブジェクト自身の色を維持します |
| `**kwargs` | `Any` | — | `GrowFromPoint` と同じ |

> **戻り値**: `GrowFromEdge` インスタンス。

#### サンプル: 3 つの成長原点、Point / Center / Edge

`GrowFromPoint` (2 つの原点: 座標 `point=ORIGIN` と `point=別の mobject` / `point_color=RED` と `BLUE`)、`GrowFromCenter` (`point_color=GREEN`)、`GrowFromEdge` (`edge=RIGHT` / `point_color=ORANGE`)。

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=1.5), run_time=1.5)

        # --- 1. GrowFromPoint: 指定された点から成長 (point は座標または mobject を指定可能) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.9)
        win.play(
            GrowFromPoint(                          # 引数 mobject=sq
                sq,
                ORIGIN,                              # 引数 point=ORIGIN (原点としての座標)
                point_color=RED,                     # 引数 point_color=RED (原点は赤色)
                run_time=2.1,                        # 引数 **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(
            GrowFromPoint(                          # 引数 mobject=tri
                tri,
                anchor,                              # 引数 point=別の mobject (その中心が使われる)
                point_color=BLUE,                    # 引数 point_color=BLUE
                run_time=2.1,                        # 引数 **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=1.0)

        # --- 2. GrowFromCenter: オブジェクト自身の中心から成長 ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=2.1)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromCenter(                         # 引数 mobject
                ci,                                 # (point は自身の中心から自動的に供給される)
                point_color=GREEN,                  # 引数 point_color=GREEN
                run_time=2.1,                       # 引数 **kwargs(run_time)
            ),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=1.0)

        # --- 3. GrowFromEdge: バウンディングボックスの 1 つの辺から成長 ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(
            GrowFromEdge(                           # 引数 mobject
                rect,
                RIGHT,                              # 引数 edge=RIGHT (右端から成長)
                point_color=ORANGE,                 # 引数 point_color=ORANGE
                run_time=2.1,                       # 引数 **kwargs(run_time)
            ),
            run_time=2.1,
        )

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(l3, rect)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 3 つのセグメントを順に実行します。

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)` は青い正方形をフレームの中心 (原点としての座標) から赤いグラデーションで成長させます。次に `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)` は赤い三角形を灰色の点 `anchor` (原点としての mobject、その中心が使われる) から成長させます。
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)` は緑の円を自身の中心から成長させます。
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)` はオレンジのバーをバウンディングボックスの右端から成長させます。

セグメント間では、ラベルとオブジェクトが一緒にフェードアウトし、フレームをきれいに保ちます。

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> 注意:
>
> - `point_color=None` (既定値) は渡さない場合とまったく同じで、どちらもオブジェクト自身の色を維持します。「原点が再着色される」効果がほしい場合は、明示的な色を指定してください。
> - `point` が mobject の場合、その**中心**が使われます。まだ配置されていないものを渡さないでください。

---

関連: [矢印とスピンイン成長](01b-Grow-GrowArrow-SpinInFromNothing.md) · [強調と点滅](../強調とハイライト/01-Indicate-と-Flash-Indicate-Flash-Blink.md) · [Transform コア](../変換/01-Transform-Core-A-を-B-に変える.md)
