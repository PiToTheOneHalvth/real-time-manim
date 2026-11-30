# 配置（応用）

配置、グリッド、囲い込み、座標の微調整 — `next_to` よりも大量の配置に適したツール群。以下のメソッドはすべて `self` を返します。

## 引数

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `direction` | vector | — | 辺/角への方向。**単位ベクトルである必要はありません**。`UP` / `LEFT` のような辺の方向（辺にスナップ）や `UL` / `DR` のような対角線方向（角にスナップ）を受け付けます |
| `buff` | `float` | `0.5` | 余白。実際の変位は `buff * direction` を差し引くため、単位ベクトルでない方向は成分ごとに余白を拡大縮小します |

> **戻り値**: `self`。自身の `direction` 方向の「臨界点」を `sign(direction) × (frame_x_radius, frame_y_radius)` に揃えます — `to_edge` / `to_corner` ([02-配置](02-Positioning.md) 参照) はこれをラップした2つのメソッドです。

#### サンプル: `align_on_border` による辺と角へのスナップ

赤い四角形は上辺に、青い四角形は右下の角にスナップします。どちらも余白は 0.4 です。

```python
from real_time_manim import Scene, Square, \
    RED, BLUE, UP, DR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        a = Square(color=RED, side_length=0.9)   # 上辺にある四角形
        b = Square(color=BLUE, side_length=0.9)   # 右下の角にある四角形
        a.align_on_border(UP, buff=0.4)   # 臨界点が上辺にスナップ、余白0.4
        b.align_on_border(DR, buff=0.4)   # 臨界点が右下の角にスナップ
        self.add(a, b)   # シーンに追加
        win.play(FadeIn(a), FadeIn(b), run_time=0.6)   # 両方の四角形をフェードイン
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 同じ大きさの2つの四角形がそれぞれ自分の場所にスナップします — 赤い四角形は `direction=UP` により上辺の中点がフレーム上辺の内側0.4の位置に移動します。青い四角形は `direction=DR` により右下の角が右下方向の境界にスナップします。これはまさに `to_edge` / `to_corner` が内部で行っていることで、ここでは方向を1回で指定している点が異なります。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> 注意: `buff * direction` という実装の詳細により、単位ベクトルでないベクトル（例: `UP * 2`）は余白を2倍にします。方向ベクトルを符号のためだけに使う場合は正規化することを忘れないでください。日常的には `to_edge` / `to_corner` を直接使う方が手間がありません。

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | 目標座標（相対変位ではなく絶対値） |
| `dim` | `int` | — | **のみ** `0`=x, `1`=y, `2`=z （`set_coord` のみ） |
| `direction` | vector | `ORIGIN` | どの臨界点をその座標に向けるか: デフォルトでは中心。`LEFT` は「左端の x をこの値に設定」を意味します |

> **戻り値**: `self`。`set_x` / `set_y` / `set_z` は `set_coord` の `dim` が固定されたものです。1つの軸のみが変わり、他はそのままです。updaterを書くときに `get_x` と組み合わせると便利です。

#### サンプル: `set_x` / `set_y` / `set_coord` による軸ごとの座標設定

3つのステップで四角形は x を -3 に、y を 1.5 に設定し、その後 `set_coord` で x を 2.5 に設定します。最後に `direction=LEFT` は左端のみを尊重し、z の変更はコンソールに出力されます。

```python
from real_time_manim import Scene, Square, \
    BLUE, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # 青い四角形
        self.add(sq)   # シーンに追加
        win.play(sq.animate.set_x(-3.0), run_time=0.5)   # set_x: xを-3に設定、yは動かさない
        win.play(sq.animate.set_y(1.5), run_time=0.5)   # set_y: yを1.5に設定、xは動かさない
        win.play(sq.animate.set_coord(2.5, 0), run_time=0.5)   # set_coord: dim=0、つまりxを2.5に設定
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: 左端のxを0に設定（中心は0.6で止まる）
        sq.set_z(0.5)   # set_z: z座標を変更、2Dフレームでは見えない
        print("get_z =", sq.get_z())   # zが本当に0.5になったか確認
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 青い四角形の座標が3ステップで「設定」されます — `set_x(-3)` は x のみを動かし、`set_y(1.5)` は y のみを動かし、`set_coord(2.5, 0)` は `set_x(2.5)` と同等です。その後 `set_x(0.0, direction=LEFT)` は **左端** の x を 0 に向けるように変更するため、四角形の中心は 0 ではなく 0.6 で止まります。最後に `set_z(0.5)` は z 軸を変更します — 2D フレームでは見えず、コンソールに `get_z` が出力されて実際に反映されたことを確認します。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> 注意: これらは **絶対座標** です（`set_x(2)` = x が 2 になる）。`shift` の相対変位と混同しないでください。`direction` を使うと辺や角を基準に狙えます。これは「左端をガイドラインに置く」などのレイアウトに便利です。何も渡さない場合は中心を使います。

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `direction` | vector | `RIGHT` | 配置方向。**受け付けます** `RIGHT`（行）, `DOWN`（列）など |
| `buff` | `float` | `0.25` | 隣接要素間の隙間 |
| `center` | `bool` | `True` | その後グループ全体を原点に移動するかどうか。`False` にすると位置を維持します |
| `**kwargs` | `Any` | — | 各 `next_to` に転送されます（例: `aligned_edge=`） |

> **戻り値**: `self`。各子要素が順番に前の要素の `next_to` になります。一括レイアウトの第一選択肢です。

#### サンプル: `arrange` の行と列、そして `center`

3つの四角形はまず中央揃えの行に並び、その後列にアニメーションし（間隔0.6）、最後に `center=False` でその場で再び行に配置されます。

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, BLUE, GREEN, RIGHT, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # 3つの四角形
        row.arrange(RIGHT, buff=0.35)   # デフォルトcenter=True: 全体を中央に配置
        self.add(row)   # シーンに追加
        win.play(FadeIn(row), run_time=0.5)   # 行をフェードイン
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=0.6)   # 列に変更、間隔0.6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=0.6)   # center=False: 再中央化しない
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 3つの四角形はまずデフォルトのパラメータ（`center=True`、行はフレーム中央に移動）で行に並びます。次に `arrange(DOWN, buff=0.6)` が再生され、3つの四角形は互いに近づきながら列に変わります。最後に `arrange(RIGHT, buff=1.0, center=False)` が再び行に配置します — `center=False` の場合、行は**再中央化されず**、その場で広がり、列があった場所に留まることに注意してください。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> 注意: `arrange` は常に**現在の**子要素の順序に従って配置します — 順序を固定するには、先に `sort` するか、構築時に配置してください（[11b-その他API](11b-Misc-APIs.md) 参照）。`**kwargs` は隣接する各ペアの `next_to` に転送されるため、`aligned_edge=DOWN` などで行全体を下端に揃えることができます。

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` または `None` | `None` | 行数 / 列数。1つだけ指定すると残りは自動的に埋められ、どちらも指定しないとほぼ正方形に推測されます。`rows*cols` が全要素数に満たない場合は `ValueError` を発生させます |
| `buff` | `float` または `(行, 列)` タプル | `0.25` | セル間の間隔。タプル形式では行間と列間を別々に指定します |
| `cell_alignment` | vector | `ORIGIN` | セル内での要素の配置 |
| `row_alignments` | `str` または `None` | `None` | 行ごとの配置: `"u"` 上 / `"c"` 中央 / `"d"` 下 |
| `col_alignments` | `str` または `None` | `None` | 列ごとの配置: `"l"` 左 / `"c"` 中央 / `"r"` 右 |
| `row_heights` | iterable または `None` | `None` | 行ごとの高さ。`None` はその行で最も高い要素を使用 |
| `col_widths` | iterable または `None` | `None` | 列ごとの幅。`None` はその列で最も広い要素を使用 |
| `flow_order` | `str` | `"rd"` | 充填順序。**受け付けます** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=右, l=左, d=下, u=上) |

> **戻り値**: `self`。子要素は「充填順序」に従ってグリッドセルに1つずつ配置されます。色の順序が充填順序です。

#### サンプル: `arrange_in_grid` のグリッドと `flow_order`

6つの異なる色の四角形はまず2×3（行間0.4、列間0.8）に配置され、その後3×2に列優先で充填されるようにアニメーションします — 各色がどこに行くかが `flow_order` の効果です。

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # 6色 = 充填順序
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # 6つの四角形
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2行3列、行間0.4、列間0.8
        self.add(cells)   # シーンに追加
        win.play(FadeIn(cells), run_time=0.6)   # グリッドをフェードイン: 最初の行は赤、オレンジ、黄
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=0.7)   # 3行2列、列優先で充填
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 6つの色付き四角形が「赤、オレンジ、黄、緑、青、紫」の順序でグループに入ります。最初の `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` はデフォルトの `flow_order="rd"` で行優先で充填します — 最初の行は赤、オレンジ、黄です。2番目は `rows=3, cols=2, flow_order="dr"` にアニメーションし、列優先で下向きに充填するため、赤と緑が1列、オレンジと青が1列、黄と紫が1列になります。充填順序を確認するには、各色がどこに落ち着くかを見るのが最も明確です。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> 注意:
>
> - `rows*cols` が全子要素数を収容できる必要があります。できない場合は即座に `ValueError` が発生します。
> - 要素のサイズが異なる場合は、`row_heights` / `col_widths` または `cell_alignment` で微調整してください。そうしないとセルは最大の要素に合わせてサイズ決定されます。
> - `buff` がタプルの場合、「(行間, 列間)」です。`(列, 行)` と推測しないでください。

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 囲む/参照する対象 |
| `dim_to_match` | `int` | `0` | どの次元を合わせるか: `0` 幅, `1` 高さ, `2` 奥行き |
| `stretch` | `bool` | `False` | `False` は均一にスケーリングして合わせます。`True` は幅と高さを独立に伸縮します（歪みます） |
| `buff` | `float` | `0.25` | 囲いの余白（`surround` のみ） |

> **戻り値**: `self`。`surround` は自身がターゲットを囲むようにします（中心は同じで、`dim_to_match` に沿ってターゲット+余白のサイズに合わせます）。`replace` は自身をターゲットと同じサイズと中心にします（裏板パネルとしてよく使われます）。

#### サンプル: `surround` による枠と `replace` による裏板

テキストがまず赤い枠で `surround` で囲まれ、次に青い四角形が `replace` で同サイズの半透明の裏板に引き伸ばされます。

```python
from real_time_manim import Scene, Rectangle, Text, \
    RED, BLUE, YELLOW
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        txt = Text("target", font_size=36, color=YELLOW)   # 囲まれるテキスト
        self.add(txt)   # シーンに追加
        frame = Rectangle(color=RED)   # 空の長方形
        frame.surround(txt, buff=0.25)   # surround: 幅でテキストを囲む、余白0.25
        self.add(frame)   # シーンに追加
        win.play(FadeIn(frame), run_time=0.5)   # 枠をフェードイン
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # 小さな四角形
        panel.replace(txt, stretch=True)   # replace: 中心を一致させ、幅と高さを独立に引き伸ばしてテキストに合わせる
        self.add(panel)   # シーンに追加
        win.play(FadeIn(panel), run_time=0.5)   # 裏板をフェードイン
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 黄色のテキスト `target` が画面に表示された後、空の赤い長方形が `surround(txt, buff=0.25)` でテキストを囲む枠になります（デフォルトでは幅を基準に均一スケーリング）。その後、小さな青い四角形が `replace(txt, stretch=True)` で幅と高さが**別々に**テキストのバウンディングボックスに合わせて引き伸ばされ、中心が一致し、テキストの背後にある半透明の裏板になります。どちらのメソッドも「他人を物差しにして自分を測る」ものです。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> 注意:
>
> - `stretch=False`（デフォルト）の場合、スケーリングは均一なので、幅広の平たいテキストを `surround` するとテキストよりずっと背の高い箱になります。ぴったりフィットさせるには `stretch=True`（箱が歪む）を使うか、`dim_to_match=0` と `buff` を調整してください。
> - `replace` には `buff` がありません。少し大きめの裏板パネルが欲しい場合は、先に `replace` してから `stretch_to_fit_width(width + 2*buff)` してください。

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start` | point | — | 目標の開始座標 |
| `end` | point | — | 目標の終了座標 |

> **戻り値**: `self`。内部では「長さでスケール + 挟角で回転 + 平行移動」の3つを実行して、自身の始点と終点を**正確に**2つの点にピン留めします。閉じたパス（始点=終点、例: `Circle`）の場合は `start` に平行移動するだけで警告を出力します — 合わせる方向がありません。

#### サンプル: `put_start_and_end_on` で両端をピン留め

水平な線の両端が2つの赤い点に正確にピン留めされます（1回の呼び出しでスケール + 回転 + 平行移動）。

```python
from real_time_manim import Scene, Line, Dot, \
    BLUE, RED, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # 初期状態: 長さ4の水平線
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # 目標の開始点
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # 目標の終了点
        self.add(line, p1, p2)   # シーンに追加
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=0.7)   # スケール+回転+平行移動で両端を2点にピン留め
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 長さ4の水平な青い線と、目標の開始と終了を示す2つの赤い点。`put_start_and_end_on(p1, p2)` は1回の呼び出しで3つのことを行います: 「目標の長さ / 現在の長さ」で均一にスケーリングし、始点を中心に目標方向へ回転し、始点が p1 に着地するように平行移動します。アニメーションが終わると線の両端は正確に2つの赤い点の上にあります。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> 注意: 順序は「始点を中心にスケール → 始点を中心に回転 → 平行移動」です。これは**パス状**のオブジェクト（`Line`, `Arrow`, `Arc`）に最も効果的です。`Circle` のような閉じたパスは `get_start()==get_end()` なので、平行移動のみを行い `put_start_and_end_on has been called on a closed loop` という警告を出力します。円のサイズを変更するには `scale` / `surround` を使ってください。

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | 内部の `to_edge` に転送されます（例: `buff=`）。`is_off_screen` は引数を取りません |

> **戻り値**: `shift_onto_screen` は `self`、`is_off_screen` は `bool`。前者は**フレーム外の**辺のみを引き戻します（既に見えている辺は触りません）。後者はオブジェクトが**完全に**フレーム外の場合のみ `True` — 一部でも見えていれば `False` です。

#### サンプル: 画面内への引き戻しとチェック

四角形はまず遠くのフレーム外に移動し（`is_off_screen=True`）、`shift_onto_screen` が左端から内側に引き戻し、チェック結果が再度出力されます。

```python
from real_time_manim import Scene, Square, \
    RED, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        sq = Square(color=RED, side_length=1.2)   # 赤い四角形
        sq.shift(LEFT * 12)   # 遠くのフレーム外へ移動
        print("is_off_screen =", sq.is_off_screen())   # True: 完全にフレーム外
        self.add(sq)   # シーンに追加
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=0.7)   # 画面内へ引き戻す、余白0.5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 赤い四角形はまず `shift(LEFT * 12)` でフレーム外に放り出されます（この時点で `is_off_screen = True` が出力され、画面上には何も見えません）。`shift_onto_screen(buff=0.5)` を再生すると画面内にスライドして戻ります — このメソッドは範囲外の辺のみを動かすため、四角形は中央にジャンプするのではなく左端から余白0.5の位置で止まります。引き戻した後、再び `is_off_screen = False` が出力されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> 注意:
>
> - `shift_onto_screen` は「中央揃え」や「完全に見える」ことを保証しません — **辺の中点**を基準に端から引き戻すため、巨大なオブジェクトは引き戻した後でも4辺すべてがフレーム外の可能性があります。
> - `is_off_screen` も同様に4つのバウンディングボックスの辺に基づきます。
> - これらもフレーム（`config`）を参照し、カメラのビューファインダーではありません。

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | 間隔の倍率: `>1` で広がり、`<1` で詰まります |
| `**kwargs` | `Any` | — | 内部の `scale` に転送されます（例: `about_point=` で広がりのピボットを設定） |

> **戻り値**: `self`。実装は「グループ全体を `factor` でスケール + 各子要素を `1/factor` でスケール」です。子要素の**位置**はスケールアップされますが、**サイズ**は打ち消されるため、サイズは変わらず間隔のみが変わります。

#### サンプル: `space_out_submobjects` による広がりと詰め

ほとんど接触している3つの四角形は、まず1.8倍に広がり（サイズは不変）、その後0.5倍で再び詰められます。

```python
from real_time_manim import Scene, VGroup, Square, \
    BLUE, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というmanimシーンを"win"というRTMウィンドウにバインド
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # 3つの四角形
        g.arrange(RIGHT, buff=0.05)   # ほぼ接触
        self.add(g)   # シーンに追加
        win.play(g.animate.space_out_submobjects(1.8), run_time=0.6)   # factor>1: 間隔のみ広がり、四角形は大きくならない
        win.play(g.animate.space_out_submobjects(0.5), run_time=0.6)   # factor<1: 詰める
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 隣り合う3つの青い四角形はまず `space_out_submobjects(1.8)` を再生します — グループ全体の中心をピボットとして、子要素の**位置**が1.8倍にスケールアップされ、**サイズ**は正確に打ち消されるため、四角形は大きくなることなく間隔が広がります。その後 `factor=0.5` で再び詰められます。広がりのピボットとして角を使うには `about_point=` を渡すと内部の `scale` に転送されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> 注意: 実装はまずグループ全体をスケールアップし、その後各子要素をスケールダウンするため、子要素間の**相対レイアウト**は `factor` で均一にスケールされます — 行を広げると列方向もスケールアップされます。さらに、子要素自身のスケーリングが打ち消されるのは、両方のスケーリングが同じピボットを使う場合のみです。`about_point` 以外のスケール引数を追加する場合は結果に注意してください。

---

関連: [配置](02-Positioning.md) · [拡大縮小、回転、伸縮](04-Scaling-Rotation-and-Stretching.md)