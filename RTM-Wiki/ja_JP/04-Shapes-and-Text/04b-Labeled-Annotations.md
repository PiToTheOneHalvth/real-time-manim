# 角度・吹き出しボックス(2):ラベル付き注釈

ラベル付き直線/多角形クラスは `mobject/geometry/labeled.py` で定義されており、すべて `Label`(「テキスト+背景ボックス+フレーム」の3層の組み合わせ)に基づいています。各クラスにはサンプルが1つあり、各サンプルはそのクラスの **変更可能なパラメータ** を一度ずつ変更します。

> **設定辞書はラベルが文字列の場合にのみ有効です**: `label_config` / `box_config` / `frame_config` は `label` が `str`(文字列は `MathTex` でレンダリングされます)の場合にのみ使用されます。既製の `Text`/`MathTex` オブジェクトを直接渡すと、3つの辞書は無視され、そのオブジェクト自身のスタイルが優先されます(サンプルの最初のブロックでこれを示しています)。

## 引数

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | ラベルの内容。**文字列**は `MathTex` でレンダリングされ(その場合のみ下の3つの辞書が有効になります)、既製のオブジェクトを直接渡すこともできます。 |
| `label_config` | `dict \| None` | `None` | ラベルに渡される設定(文字列の場合のみ有効。既定値は `color=WHITE`, `font_size=48`)。例: `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | 背景ボックスに渡される設定。例: `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | フレームに渡される設定。例: `{"color": ORANGE, "stroke_width": 6}` |

`VGroup`(フレーム+背景ボックス+テキストの3層)を返し、全体として `.scale()` や `.move_to()` を呼び出せます。

#### サンプル: 既定 / 3つの辞書をそれぞれ一度変更 / 既製オブジェクトを渡す

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 既定: 白テキスト + 既定の背景ボックス ——
        l1 = Label("x")   # "label" 引数: 文字列は MathTex でレンダリングされる
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: 文字列ラベルの場合のみ有効(色 / フォントサイズ)——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # "label_config" 引数
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: 背景ボックスの色と不透明度 ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # "box_config" 引数
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: フレームの色とストローク幅 ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # "frame_config" 引数
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— label が文字列でない場合、*_config は読み込まれない: 既製の mobject をラベルとして使う ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # "label" 引数に Mobject を渡した場合: 設定は無視される
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル2: LabeledLine —— 線上のラベル ===========================
```

このコードの動作: 最初のブロックは既定のスタイルです。次の3つのブロックはそれぞれ1つの辞書だけを変更し、各ブロックの下のキャプションがどの引数を変更したかを示しています。

- `label_config`(赤いテキスト、サイズ72);
- `box_config`(ティール色の半透明の背景);
- `frame_config`(太いオレンジのフレーム)。

最後のブロックではラベルとして直接 `Text` を渡し、さらに `label_config={"color": RED}` を指定していますが、画面上のテキストは依然として `Text` 自身の小さな黄色いテキストのままです。これは、辞書が文字列ラベルの場合にのみ有効であることを示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> 注意: 既製の `Text`/`MathTex` のスタイルを変更するには、そのオブジェクトに対して設定します(`Text("hi", color=YELLOW)`)。`label_config` にそれを期待しないでください。

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | required | 線上のラベル(文字列は `MathTex` でレンダリングされます) |
| `label_position` | `float` | `0.5` | 線に沿ったラベルの位置の比率(0が始点、1が終点)。サンプルでは 0.2 / 0.5 / 0.8 を順に比較します |
| `label_config` | `dict \| None` | `None` | ラベルの設定(文字列ラベルの場合のみ有効) |
| `box_config` | `dict \| None` | `None` | 背景ボックスの設定 |
| `frame_config` | `dict \| None` | `None` | フレームの設定 |
| `*args` / `**kwargs` | — | — | **`start`/`end` はキーワードとして指定する必要があります**(`LabeledLine("3cm", start=..., end=...)`): シグネチャの最初の5つの位置引数は `label` / `label_position` / `label_config` / `box_config` / `frame_config` が占めるため、2番目から6番目の引数を位置で渡すとすべてずれます(manim 上流のバグに当たり、98-Feature-List §5.2 に記載) |

#### サンプル: 3つの `label_position` の値 + 設定トリオ + 既製オブジェクトをラベルとして

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— label_position: 線に沿ったラベルの位置の比率(0が始点、1が終点)——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # "label_position" 引数
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # "start / end はキーワード必須" の引数
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # ラベルが線に沿ってスライドする

        # —— label_config / box_config / frame_config トリオ ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— 同じ線には既製の mobject をラベルとして渡すこともできる ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル3: LabeledArrow —— 矢印バージョン ==========================
```

このコードの動作: 画面は左と右のブロックに分かれます。

- 左側では、3本の同一の線が順に `label_position` 0.2 / 0.5 / 0.8 を取得し、ラベルが線に沿って左から右へスライドします。
- 右側では、上の線が `label_config` / `box_config` / `frame_config` を一緒に指定します(赤いテキスト、ティールの背景、オレンジのフレーム)。
- 下の線はラベルとして `Text` を渡し、`label_position` を 0.35 に設定します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> 注意: `label_position=0` / `1` の場合、ラベルは端点に正確に配置されます(線を描く際は端点に余白を残してください)。色やストローク幅など `start`/`end` 以外のパラメータは、引き続き基礎となる `Line` にキーワードとして渡されます。

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # LabeledLine / Arrow に転送; シグネチャは LabeledLine と同じ
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | same as `LabeledLine` | `LabeledLine` とまったく同じパラメータセット |
| `start` / `end` | `array-like` | required | 同様に **キーワードとして指定する必要があります** |
| `**kwargs` | — | — | その他すべては `Arrow` に転送され続けます(サンプルでは `color=GOLD` を指定) |

#### サンプル: 2つの `label_position` の値 + 設定トリオ

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— LabeledLine と同じパラメータセット、形状が矢印なだけ ——
        for i, pos in enumerate([0.2, 0.6]):   # "label_position" 引数
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # 色などは引き続き Arrow に転送される
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— 設定トリオはここでも機能する ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル4: LabeledPolygram —— 多角形内部の位置を見つける ===
```

このコードの動作: 上の2本の金色の矢印は `label_position`(0.2 / 0.6)のみが異なります。下の1本は設定トリオ全体(赤いテキスト、紫の背景、黄色のフレーム)を指定しており、`LabeledLine` と同じ設定インターフェースで形状だけが矢印であることを示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> 注意: 矢じりの幅が線の長さを消費するため、同じ `label_position` でも線バージョンよりラベルがわずかに前方に見えます。正確に制御するには、`label_position` を「割合」として読み、パーセンテージスケールとして読まないでください。

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | required | **各頂点グループは頂点の1つの完全なリングである必要があります**: `LabeledPolygram([v1, v2, v3], label=...)`。3つの点を3つの位置引数として渡すと(`LabeledPolygram(v1, v2, v3, ...)`)、`IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed` が発生します(両エンジンで同一と測定)。開いたリングは自動的に閉じられます |
| `label` | `str \| Mobject` | required | 多角形の「最も内側の点」(到達不能極)に配置されるラベル |
| `precision` | `float` | `0.01` | PolyLabel アルゴリズムの精度。**図のスケールと一致させる必要があります**: 図が数単位の範囲なら既定値で十分ですが、数万単位に及ぶ図では1〜10が必要です(サンプルでは0.5と比較) |
| `label_config` | `dict \| None` | `None` | ラベルの設定 |
| `box_config` | `dict \| None` | `None` | 背景ボックスの設定 |
| `frame_config` | `dict \| None` | `None` | フレームの設定 |

配置されるラベルは **1つだけ** です。複数の頂点グループを一緒に渡すと、PolyLabel はその中で面積が最大のリングを見つけてそこにラベルを置きます。リングごとに1つではありません。

#### サンプル: 単一リング / `precision` / 2つのリング / 設定トリオ

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 1つの頂点グループ(1つの閉じたリング): ラベルは多角形内部の「最も広い」場所に自動的に配置される ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # "*vertex_groups" 引数: 各グループは頂点の1つのリング
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # "label" 引数
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: PolyLabel アルゴリズムの探索精度。図のスケールと一致させる必要がある ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # "precision=0.5" 引数
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— 複数の頂点グループ: 各リングは自動的に閉じ、ラベルは最大のものに配置される ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # 最初のリング: 大きな三角形
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # 2番目のリング: 小さな三角形
                              label="2x", color=ORANGE)   # "*vertex_groups" 引数: 2つのリング
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— ラベル設定トリオ: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 4つのブロックを比較します。

- 左側では、三角形に頂点のリングが1つだけ与えられています(ラベルは内部の最も広い場所に自動的に配置されます)。
- 中央上部の正方形は `precision` を 0.5 に設定しています。
- 右上では、**2つの完全なリング** の頂点を一緒に渡しています(大きな三角形 + 小さな三角形)。ラベルは大きい方に配置されます。
- 左下の4番目の三角形は設定トリオ全体(赤いテキスト、ティールの背景、オレンジのフレーム)を指定しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> 注意: 各頂点グループは「1つのリング」として渡し、異なるリングの座標を同じリストに混在させないでください。`precision` が図のスケールより大きいと探索が粗くなり、ラベルの位置がずれる可能性があります。したがって「precision はスケールに一致させる」というヒントが最も安全な選択です。

---

関連: [角度と呼び出しボックス](04-Angles-and-Callout-Boxes.md) · [多角形と星](03-Polygons-and-Stars.md) · [VMobject スタイル](07-VMobject-Styles.md)