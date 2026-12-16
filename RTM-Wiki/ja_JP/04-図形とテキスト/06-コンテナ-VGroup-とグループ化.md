# コンテナ: VGroup とグループ化

これらのクラスはすべて `mobject/types/vectorized_mobject.py` で定義されています。5 つのクラスそれぞれに 1 つのサンプルがあり、各サンプルではそのクラスの**塗りつぶし可能なパラメータ**を一度にすべて変更します。

その中で、`VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects` は以前は「独自のクリップを持たない」ものでしたが、今回はそれらもカバーされています。

> **`VGroup` はベクターオブジェクトのみを保持します**: `VGroup(Circle, ImageMobject("x.png"))` は `TypeError: Only values of type VMobject can be added as submobjects of ...` を発生させます。画像などの非ベクターオブジェクトを図形と一緒に保持するには、汎用コンテナである `Group` を使用します(型を制限しません。下記のサンプル比較を参照)。
> **`VDict` は位置ではなくキーでインデックス付けされます**: `vd["c"]` は動作しますが、`vd[2]` は `KeyError: 2` を発生させます。これは辞書であり、リストではありません。

## パラメータ

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | 空でも可 | パックするベクターオブジェクト(空でもよく、後から `add` できます)。`ImageMobject` などの非 `VMobject` は `TypeError` を発生させるため、その場合は `Group` を使用します |

よく使うメソッド: `add(*vmobjects)`、`remove(*vmobjects)`、`arrange(direction, buff)`、`shift(...)`、位置によるインデックス `vg[i]` (`-1` は最後)、およびグループ全体へのスタイル適用(`set_color_by_gradient` などはすべてのサブモブジェクトに作用します)。

#### サンプル: 構築 / グループ全体の変形 / `add`+`remove` / インデックスによる色付け / グループ全体のグラデーション

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— 構築: 3 つの図形をまとめる ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # "*vmobjects" パラメータ
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # "arrange(direction, buff)" メソッド
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— グループ全体の変形: セット全体が一緒に動く ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # グループ全体を右にずらして拡大

        # —— add / remove: いつでもサブモブジェクトを追加・削除(キャプションはその場で更新、テキストが重ならない) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # "add(*vmobjects)" メソッド
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # "remove(*vmobjects)" メソッド: 正方形を取り出す
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— インデックスと個別の色付け: vg[i] はサブモブジェクト ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # 位置によるインデックス
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— グループ全体のスタイル: 全サブモブジェクトに一度に作用 ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 2: VDict —— 名前付きコンテナ ==========================
```

このコードの動作: まず円、正方形、三角形が `VGroup` にまとめられ、`arrange(RIGHT)` で水平に並べられます。

- 次にグループ全体が `shift`+`scale` され、「グループが 1 つのものとして振る舞う」ことを示します。
- その後 `add(Dot)` でドットを追加し、`remove(vg[1])` で正方形を取り出すため、コンテナの内容はいつでも変更できます。
- 2 番目のグループは 7 つのドットで、`vg2[0]`、`vg2[3]`、`vg2[-1]` でそれぞれ赤/ティール/金に色付けされ、最後にグループ全体に `set_color_by_gradient` を適用して全体の効果を示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> 注意: `arrange` はグループ全体を**再配置**します(追加したものだけではありません)。そのため `add` の後は通常もう一度 `arrange` する必要があります。グループ全体のスタイル変更はスタイルのみを変え、相対位置は変えません。

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | 初期のキーと値のペア: 辞書または `[("key", mob), ...]` リスト(サンプルでは両方使用) |
| `show_keys` | `bool` | `False` | 各サブモブジェクトの横にキーをテキストとして表示するかどうか。サンプルでは `True`/`False` を比較 |

よく使うメソッド: `add(mapping)`、`remove(key)`、`add_key_value_pair(key, value)`、`get_all_submobjects`。サブモブジェクトは**キー**で取得します(`vd["c"]`)。位置インデックスを使うと `KeyError: 2` が発生します。

#### サンプル: 辞書形式 / リスト形式 / キーによる取得 / 3 つの追加・削除メソッド

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— 辞書形式 + show_keys=True: 各サブモブジェクトの横にキーが表示される ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # "mapping_or_iterable / show_keys" パラメータ
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— キーと値のリスト形式 + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # "mapping_or_iterable" パラメータにイテラブルを指定
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— キーによる取得: vd["c"] でそのサブモブジェクトを取得 ——
        vd["c"].set_color(YELLOW)   # インデックス/キーでサブモブジェクトを取得
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: いつでも追加・削除(インデックスではなくキーによることに注意) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # "add(mapping)" メソッド
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # "add_key_value_pair(key, value)" メソッド
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # キーで取得: vd3["s2"]
        vd3.remove("t")   # "remove(key)" メソッド
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: サブモブジェクトをリストし、まとめて動かす ——
        subs = vd3.get_all_submobjects()   # "get_all_submobjects()" メソッド
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 3: DashedVMobject —— 破線化 =================================
```

このコードの動作: このサンプル群では `VDict` のいくつかの使い方を示します。

- 1 つ目は `{"c": circle, "s": square}` という辞書を `show_keys=True` で使用し、各図形のキーが画面上の横に表示されます。
- 2 つ目は `[("tri", …), ("dot", …)]` を `show_keys=False` で使用します。
- 次に `vd["c"].set_color(YELLOW)` でキーによってサブモブジェクトを取得し、色を変更します。
- 最後に `add({"s2": …})`、`add_key_value_pair("c2", …)`、`remove("t")` で追加と削除を示し、`get_all_submobjects()` のカウントが読み出しとして表示されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> 注意: `show_keys=True` で追加されるキー名テキストもサブモブジェクトであり、他のものと一緒に `arrange` / `shift` されます。アニメーション時にはそれらもグループ内にあることを忘れないでください。`get_all_submobjects()` はキー名テキストもカウントするため、「図形の数」よりも多くなることがあります。

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | 必須 | 破線化するオブジェクト(直線に限らず、円、長方形、曲線すべて可能) |
| `num_dashes` | `int` | `15` | 破線セグメントの数。サンプルでは 10 / 40 を比較 |
| `dashed_ratio` | `float` | `0.5` | 実線部分の割合。`0.1` にすると点線になる |
| `dash_offset` | `float` | `0` | 開始オフセット(パス上のどこから破線が始まるか) |
| `color` | `ManimColor` | `WHITE` | 色 |
| `equal_lengths` | `bool` | `True` | セグメントの長さが等しいかどうか。`False` にすると弧長比例で分割(長いセグメントほど長くなる) |

#### サンプル: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / 別の図形

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— num_dashes: 破線セグメントの数 (10 対 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # "vmobject / num_dashes" パラメータ
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: 実線部分の割合 (0.5 対 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # "dashed_ratio" パラメータ
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: 開始オフセット (パス上のどこから破線が始まるか) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # "dash_offset" パラメータ、既定値 0
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: セグメントが不均等 (長いものは弧長比例に従う) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # "equal_lengths" パラメータ
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— 円に限らない: どんなベクターオブジェクトでも破線化できる ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 4: VectorizedPoint —— 見えないアンカー ====================
```

このコードの動作: 同じ弧を使って、複数のパラメータ比較を連続して示します。

- `num_dashes` は 10 と 40 で、破線セグメントの数を示します。
- `dashed_ratio` は 0.5 と 0.1 で、後者は点線になります。
- `dash_offset` は 0 と 0.5 で、破線全体をパスに沿ってずらします。
- `equal_lengths=False` は弧長比例で分割するため、長いセグメントほど長くなります。
- 最後に長方形も破線化し、図形の種類に依存しないことを示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> 注意: `dashed_ratio` は「1 セグメント内の実線部分の割合」なので、`num_dashes=20, dashed_ratio=0.5` はより密に見えます。`equal_lengths=False` は円のような弧長が等しいオブジェクトでは違いが見えず、楕円や曲線パスでのみ差が現れます。

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | 点の位置 |
| `color` | `ManimColor` | `BLACK` | 色(既定は黒なのでほぼ見えない) |
| `fill_opacity` | `float` | `0` | 塗りの不透明度。サンプルでは `1.0` にして小さな可視ドットにする |
| `stroke_width` | `float` | `0` | ストローク幅。サンプルでは `0`(塗りのみ) |
| `artificial_width` | `float` | `0.01` | **報告される幅**(`p.width` や配置計算に影響し、実際に描画されるサイズではない)。サンプルでは `0.8` を使用 |
| `artificial_height` | `float` | `0.01` | 報告される高さ。サンプルでは `0.5` を使用 |

メソッド: `get_location()`、`set_location(new_loc)`。位置決めアンカーや配置基準としてよく使われます。

#### サンプル: 既定では見えない / 報告サイズの拡大 / 可視ドット化 / アンカーとして移動

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— 既定: 完全に見えないが、非常に小さい「報告サイズ」を占める ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # "location" パラメータ
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: 「報告サイズ」を拡大 ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # "artificial_width / artificial_height" パラメータ
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: 小さな可視ドットとして描画も可能 ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # "color / fill_opacity / stroke_width" パラメータ
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: アンカーとして動かす ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # "set_location(new_loc)" メソッド
        win.play(FadeIn(target), run_time=0.9)

        # —— アンカーを使って別のオブジェクトを配置: ボックスを現在の位置に移動 ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # "get_location()" メソッド
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 5: CurvesAsSubmobjects —— セグメントへの分割 ============
```

このコードの動作:

- 最初の点は既定パラメータを使い、画面上には何も表示されませんが、`p.width`/`p.height` から描かれた灰色のボックスがその「報告サイズ」(0.01×0.01)を示します。
- 2 番目の点は `artificial_width`/`artificial_height` を 0.8×0.5 に拡大し、灰色のボックスが明らかに大きくなります。これはこの 2 つのパラメータが**報告サイズ**のみを変え、見た目は変えないことを示しています。
- 3 番目の点で `color=RED, fill_opacity=1` を設定したときだけ、小さな可視ドットとして描画されます。
- 最後に `p.set_location(...)` で最初の点を左下に移動し、`box.animate.move_to(p.get_location())` で灰色のボックスがそれに追従します。これにより「アンカー + `get_location()` による配置」を示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> 注意: 既定では見えず、サイズも 0.01 しかないため、`VGroup` に追加して `arrange` しても間隔は開きません。間隔を開けるには `artificial_width/height` を大きくしてください。

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | 必須 | 分割するオブジェクト。結果のサブモブジェクト数 = そのサブカーブセグメント数(サンプルではセグメント数を表示) |

複合パスオブジェクトの各サブカーブセグメントを個別のサブモブジェクトに分割します。セグメント単位の処理(セグメント単位のアニメーション、セグメント単位の色付け)に便利です。

#### サンプル: 円の分割 + セグメントごとの色付け + セグメントごとの移動 + `Star` でのセグメントごとの色

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— 円は複数のベジェ曲線セグメントで構成される: 分割すると一つずつ数えられる ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # "vmobject" パラメータ
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— セグメントごとの色付け: 各セグメントは個別のサブモブジェクト ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— セグメントごとのアニメーション: 各セグメントを少し離して、独立していることを示す ——

        # —— より複雑なオブジェクトの分割: `Star` の複数セグメントの直線もセグメントごとに色付け可能 ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # "vmobject" パラメータ
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— 分割セグメントへのグラデーション: セグメントごとの色付けがより便利 ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作:

- 円が `CurvesAsSubmobjects` に渡され、キャプションにセグメント数(円の場合は 8 つのベジェ曲線セグメント)が表示されます。
- その後 `cs[i].set_color(...)` で各セグメントを異なる色にし、`cs[i].shift(...)` でそれぞれを少し離して、独立していることを示します。
- 2 番目のグループは `Star`(10 本の直線セグメント)を分割し、同じようにセグメント数を表示し、最後に分割されたセグメントにグループ全体のグラデーションを適用します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> 注意: 分割されたサブモブジェクトは**依然として元のカーブセグメント**です(別オブジェクトとして)。そのため全体を `shift` するとバラバラになります。これは最も一般的な用途でもあります(「セグメントが飛び散る / セグメントごとのハイライト」)。

---

関連: [基本図形](01-基本図形-1-円弧-円-ドット.md) · [多角形と星](03-多角形と星-1-Polygram-ファミリー.md) · [VMobject スタイル](07-VMobject-スタイル-1-塗り-ストローク-オブジェクト全体のスタイル.md)
