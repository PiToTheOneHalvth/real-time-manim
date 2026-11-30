# 基本図形 (2): 注釈ドット、環状扇形、自由曲線

[基本図形 (1)](01-Basic-Shapes.md) の円弧と円の系列から続きます。このページでは、強調用/ラベル用のドットと楕円、円グラフ風の環状扇形とリング、手描きの3次ベジェ曲線、さらに「頂点間の辺が円弧になる」多角形という3つのグループのオブジェクトを取り上げます。

**ネイティブ**パスを経由するもの:

- `Ellipse`（`Circle` のサブクラス、コアクラスは既にレンダリング検証済み、2026-10-11）
- `AnnotationDot` / `LabeledDot`（`Dot` のサブクラス、`arc.py:826/846` → ネイティブ `_send_dot`）
- 環状扇形ファミリー `AnnularSector` / `Sector` / `Annulus`（`Arc` / `Circle` のサブクラス → ネイティブ `_send_arc`、専用の `tests/test_arc_fill.py` と `tests/test_passing_flash_and_fill.py` を含む）

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs` は直接の `VMobject` 派生であり、汎用フォールバックを経由しますが、このページのサンプルでは既に正しく描画されます。このページの2つのサンプルはRTMで描画・検証済みです。

## 引数

### AnnotationDot（`01b-Basic-Shapes-Advanced-dots_ellipse.mp4` 内）、LabeledDot（`01b-Basic-Shapes-Advanced-dots_ellipse.mp4` 内）、Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | （`AnnotationDot`）半径 — `Dot` の既定値の1.3倍。任意の正の数を**受け付けます** |
| `stroke_width` | `float` | `5` | （`AnnotationDot`）ストローク幅。`0` にすると白いリングが消えます |
| `stroke_color` | `ManimColor` | `WHITE` | （`AnnotationDot`）ストロークの色 |
| `fill_color` | `ManimColor` | `BLUE` | （`AnnotationDot`）塗りつぶしの色。任意の色文字列 / `ManimColor` を**受け付けます** |
| `label` | `str \| MathTex \| Text \| Tex` | required | （`LabeledDot`）ドットの中心に置くラベル。文字列は自動的に `MathTex` として描画されるため（数式用イタリック）、通常のフォントを使いたい場合は `Text` オブジェクトを直接渡してください |
| `radius` | `float \| None` | `None` | （`LabeledDot`）半径。`None` の場合、ラベルの大きさに合わせて自動調整されます |
| `buff` | `float` | `0.1` | （`LabeledDot`）ラベルとドットの縁の間隔。`radius=None` の場合のみ適用され、自動で調整されます |
| `width` | `float` | `2` | （`Ellipse`）水平軸の長さ |
| `height` | `float` | `1` | （`Ellipse`）垂直軸の長さ |

> **戻り値**: ドット/楕円オブジェクト（`Dot` または `Circle` のサブクラス）。`AnnotationDot` は `Dot` と比べて「白いストローク + 青い塗り + 一回り大きいサイズ」が正確な違いです。`LabeledDot` は `label` をドットの中心に配置し、自動的にスケールします。

#### サンプル: 強調ドット、ラベルドット、および2つの楕円

左から順に、まず `AnnotationDot` と既定の `Dot` を対比します（どちらが「強調ドット」かは一目瞭然です）。中央には、半径がラベルに合わせて変わる `LabeledDot` と、手動の `radius` を指定した `LabeledDot` を1つずつ配置します。右側には、`width` / `height` を使って、扁平な楕円と縦長の楕円を1つずつ描きます。

```python
from real_time_manim import Scene, AnnotationDot, LabeledDot, Ellipse, Dot, Text, \
    PURPLE, TEAL, YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— AnnotationDot: 既定の Dot と対比する白ストローク付き強調ドット ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # 既定: 青い塗り、白いストローク幅5、半径0.104（位置引数はないため、作成後に移動）
        d = Dot([-2.7, 0.6, 0])   # 比較用: 既定の小さな白ドット（半径0.08、ストロークなし）
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # 2つのドットの下にラベルを中央配置
        win.play(FadeIn(ad), FadeIn(d), run_time=0.5)   # 両方のドットを同時にフェードイン
        win.play(FadeIn(l1), run_time=0.3)   # ラベルをフェードイン

        # —— LabeledDot: 中心にラベルを持つドット（文字列は自動的に MathTex として描画） ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # 半径がラベルに合わせて自動調整
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # 半径を手動指定
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # 2つのラベルドットの下にラベルを配置
        win.play(FadeIn(ld1), run_time=0.5)   # 半径が自動調整されるラベルドット
        win.play(FadeIn(ld2), run_time=0.5)   # 半径を手動指定したラベルドット
        win.play(FadeIn(l2), run_time=0.3)   # ラベルをフェードイン

        # —— Ellipse: width / height、2つの軸の長さ ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # 扁平な楕円
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # 縦長の楕円
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # 2つの楕円の下にラベルを配置
        win.play(Create(e1), run_time=0.6)   # 扁平な楕円を描画
        win.play(Create(e2), run_time=0.6)   # 縦長の楕円を描画
        win.play(FadeIn(l3), run_time=0.3)   # ラベルをフェードイン
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: フレームは左から右に3つのブロックに分かれています。

- 左側では青いドットと白いドットが並びます。`AnnotationDot` は青い塗りと白いストロークを持ち、隣の既定の `Dot` より一回り大きいため、どちらが「強調ドット」かが一目で分かります。
- 中央では、ラベルに合わせて半径が変わる `LabeledDot("x")` が最初に現れ、その後、手動の `radius=0.55` を持つ `LabeledDot("42")` が現れます。
- 右側では、「扁平な」楕円と「縦長の」楕円が順に描かれ、`width` / `height` がそれぞれどの軸を伸ばすのかが直接示されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> 注意:
>
> - `LabeledDot` の文字列ラベルは `MathTex`（数式用イタリック）を経由します。通常のフォント（本文テキストなど）を使う場合は、`Text("label")` オブジェクトを直接渡してください。
> - `AnnotationDot` コンストラクタには**位置引数がありません**。最初の位置引数は `radius` です。`AnnotationDot([-4.2, 0.6, 0])` のように座標を書くと、それが半径として扱われ、原点に巨大な奇妙な円が描画されます（このページのサンプルはテスト中にこれに遭遇しました）。代わりに `.move_to(...)` / `.shift(...)` で移動してください。
> - `AnnotationDot` の既定の青い塗りは、他の青系の図形と衝突する可能性があるため、図に既に支配的な色がある場合は `fill_color=` を変更することを忘れないでください。

### AnnularSector / Sector / Annulus（ネイティブ `_send_arc`、`01b-Basic-Shapes-Advanced-sectors.mp4` 内）、CubicBezier / ArcPolygon / ArcPolygonFromArcs（汎用フォールバック、同じ動画内）

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

環状扇形ファミリー（`Sector` と `Annulus` はどちらも以下のパラメータを `AnnularSector` と共有します）:

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | 内側の半径。`Sector` にはこのパラメータはありません（これは `inner_radius=0` の特殊ケースで、`radius` のみを取ります） |
| `outer_radius` | `float` | `2` | 外側の半径（`Annulus` も同じ）。内側の半径より大きい任意の正の数を**受け付けます** |
| `radius` | `float` | `1` | （`Sector`）扇形の半径 |
| `angle` | `float` | `TAU/4` (90°) | 走査角（ラジアン）。負の値にすると向きが反転します |
| `start_angle` | `float` | `0` | 開始角（ラジアン） |
| `fill_opacity` | `float` | `1` | 塗りの不透明度。既定では均一な不透明色です |
| `stroke_width` | `float` | `0` | ストローク幅。既定では**ストロークなし**です。輪郭が必要な場合は自分で設定してください |
| `color` | `ManimColor` | `WHITE` | 色（既定は白。グラフのシーンでは変更することを忘れないでください） |
| `mark_paths_closed` | `bool` | `False` | （`Annulus`）パスが閉じているかどうかのフラグ。**変更しないでください** |

手描きの曲線と円弧多角形:

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | required | （`CubicBezier`）曲線の始点/終点（アンカーは曲線上にあります） |
| `start_handle` / `end_handle` | `Point3DLike` | required | （`CubicBezier`）始点側/終点側の制御ハンドル（これらの点は曲線上にはなく、曲線を「引っ張る」だけです） |
| `*vertices` | `Point3DLike...` | required | （`ArcPolygon`）頂点座標 — **1パラメータにつき1グループ？いいえ — 各位置引数が1つの頂点です** |
| `angle` | `float` | `TAU/4` | （`ArcPolygon`）すべての辺が共有する曲げ角（ラジアン） |
| `radius` | `float \| None` | `None` | （`ArcPolygon`）固定半径での曲げ。`angle` が指定されると無視されます |
| `arc_config` | `list[dict] \| None` | `None` | （`ArcPolygon`）辺ごとのカスタム曲げ（辺ごとに `{"radius":..., "arc_center":...}` の辞書を1つ）。これと `angle` のどちらかを選んでください |
| `*arcs` | `Arc \| ArcBetweenPoints...` | required | （`ArcPolygonFromArcs`）既に描画された円弧。**端と端が連結**している必要があります（前の `end` == 次の `start`） |

> **戻り値**: 塗りつぶされたブロック/曲線オブジェクト。`Sector` ≡ `AnnularSector(inner_radius=0)`。`CubicBezier` は `VMobject` を継承し、端点は `get_start()` / `get_end()` で取得できます。

#### サンプル: 3部構成の環状扇形ファミリー、ベジェ曲線、円弧辺の多角形

上段には左から右に3つの塗りつぶし図形があります。内半径と外半径を調整できる `AnnularSector`、円グラフ風の `Sector`、そしてドーナツ型の `Annulus` です。下段には3つの「線」があります。4つの点から引かれたS字型の `CubicBezier`、3つの頂点が `PI/6` だけ曲がった辺で結ばれた `ArcPolygon`、そして端と端を連結した2つの円弧から作られた `ArcPolygonFromArcs` です。

```python
from real_time_manim import Scene, AnnularSector, Sector, Annulus, CubicBezier, \
    ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Text, \
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B, \
    UP, DOWN, LEFT, RIGHT, PI, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 1段目: 塗りつぶしの「環状扇形 / リング」ブロック3つ ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # 環状扇形
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=0.6)   # 環状扇形を描画

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # 中まで塗りつぶされた扇形（円グラフのスライス1枚）
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=0.6)   # 中まで塗りつぶされた扇形を描画

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # リング（ドーナツ）
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=0.6)   # リングを描画

        # —— 2段目: 手描きのベジェ曲線と、頂点間に円弧がある多角形 ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # 2つのアンカー + 2つの制御ハンドル
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=0.6)   # S字型のベジェ曲線を描画

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # 3つの頂点、辺は円弧で連結
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=0.6)   # 円弧辺の三角形を描画

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # 最初の円弧（上に弓なり）
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # 2番目の円弧（下にたわむ）
        apa = ArcPolygonFromArcs(a1, a2)   # 2つの円弧を端と端で連結して1つのオブジェクトにする
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.4)   # 最初の円弧を描画
        win.play(Create(a2), run_time=0.4)   # 次に2番目
        win.play(FadeIn(cap6), run_time=0.3)   # ラベルをフェードイン
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 上段では、それぞれ小さなキャプション付きで、3つの塗りつぶし図形を1つずつ描画します。

- オレンジ色の環状扇形: `inner_radius=0.5` で中心がくり抜かれます。
- 赤い円グラフのスライス: `Sector` で、中心まで塗りつぶされています。
- 緑のリング: 内半径0.4、外半径1.0のドーナツです。

下段では、3つの「線」を1つずつ描画します。最初に4つの点から引かれた紫色のS字型3次ベジェ曲線、次に「3つの頂点を持ち、辺が `angle=PI/6` だけ曲がる」円弧辺の三角形、最後に2つの `ArcBetweenPoints`（1つは上に弓なり、1つは下にたわむ）を `ArcPolygonFromArcs` で連結して1つの連続オブジェクトにしたものです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> 注意:
>
> - `Sector` は「中心まで切り込んだ」扇形です。リングの中心をくり抜くには `AnnularSector` を使う必要があります。環状扇形ファミリーの既定は `fill_opacity=1, stroke_width=0`（均一な色、線なし）なので、ワイヤーフレーム風にしたい場合は `stroke_width=2` を自分で追加してください。
> - `ArcPolygonFromArcs` は隣接する円弧が**厳密に端と端で連結**している必要があります（最初の円弧の `end` が2番目の `start` と同じ点）。少しずれていると隙間ができます。
> - `CubicBezier` の4つの位置引数の順序は「始点アンカー → 始点ハンドル → 終点ハンドル → 終点アンカー」です。アンカーとハンドルを入れ替えないでください。入れ替えると曲線が想定範囲の外に飛び出します。
> - 各 `ArcPolygon` の辺の凹み具合は、**頂点を書いた順序と `angle` の符号**によって決まります。この例では「上 → 左 → 右」の順に点を書いており、内側に凹んだ円弧辺（三つ星のような形）になります。頂点の順序や `angle` の符号を変えると凹み方が反転します。

---

関連: [基本図形](01-Basic-Shapes.md) · [直線と矢印](02-Lines-and-Arrows.md) · [多角形と星](03-Polygons-and-Stars.md) · [長方形と特殊な多角形](03b-Rectangles-and-Special-Polygons.md)