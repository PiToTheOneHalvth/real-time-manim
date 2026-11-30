# 方向と数学定数

定数は `constants.py` にあり、すべて `from manim import ...` で利用できます。以下の表はエクスポートされる64個の名前をすべて網羅しています。方向定数は `numpy.ndarray` なので、直接スカラー倍したり足したりできます (`2 * UP + 3 * RIGHT`)。

RTM は manim の定数モジュールをそのまま再利用しており、値は上流とビット単位で同一です。

方向の構築と円の分割という2つのサンプルは RTM でレンダリング済みです。サイズ・品質・フォントウェイトなどの純粋な値の定数は単独で表示できる見た目を持たないため、ページ後半の表にまとめています。

## 方向および軸ベクトル (14)

| 定数 | 値 | 意味 |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | 原点 |
| `UP` | `[0, 1, 0]` | +Y 1単位 |
| `DOWN` | `[0, -1, 0]` | −Y 1単位 |
| `RIGHT` | `[1, 0, 0]` | +X 1単位 |
| `LEFT` | `[-1, 0, 0]` | −X 1単位 |
| `IN` | `[0, 0, -1]` | −Z 1単位 (**画面の奥**) |
| `OUT` | `[0, 0, 1]` | +Z 1単位 (**画面の手前**、3D のデフォルト軸) |
| `X_AXIS` | `[1, 0, 0]` | X 基底ベクトル |
| `Y_AXIS` | `[0, 1, 0]` | Y 基底ベクトル |
| `Z_AXIS` | `[0, 0, 1]` | Z 基底ベクトル |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | 左上対角 |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | 右上対角 |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | 左下対角 |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | 右下対角 |

#### サンプル: 8方向と対角線の構築

原点にドットを置き、右→上→左→下の順に4本の基本方位の矢印を描き、その後4本の対角矢印が一度にフェードインします。下部の注記は対角線の作り方と `IN` / `OUT` の Z 軸としての意味を説明します。

```python
from real_time_manim import Scene, Text, VGroup, Dot, Arrow, BLUE, GREEN, RED, \
    ORANGE, PURPLE, YELLOW, GREY_B, WHITE, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    UL, UR, DL, DR, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM ウィンドウを作成
        win.scene = self   #「self」という manim ウィンドウを「win」という RTM ウィンドウにバインド
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   #原点 ORIGIN
        win.play(FadeIn(origin), run_time=0.3)   #最初に原点を表示
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN, buff=0.2)
        win.play(FadeIn(lab0), run_time=0.25)   #原点ラベル

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   #四つの基本方位
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   #右→上→左→下の順に矢印を描く
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   #長さ1単位の方向矢印
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   #矢印の外側に定数名を書く
            win.play(Create(ar), run_time=0.45)   #矢印を描画
            win.play(FadeIn(lb), run_time=0.2)   #その後名前を追加

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   #四つの対角方向
        dgrp = VGroup()
        for nm, d in diags:   #対角 = 2つの基本方位の和、一度にすべて
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=0.5)   #対角矢印のグループ全体がフェードイン
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   #対角の作り方と Z 軸に関する注記
        win.play(FadeIn(note), run_time=0.35)   #注記がフェードイン
        win.play(Wait(0.6))   #0.6秒待機
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 原点に白い点を置き「ORIGIN」とラベルし、右→上→左→下の順にそれぞれ2倍の長さの矢印を1本ずつ描き、定数名を対応する色で矢印の外側に表示します。4つの対角 (`UR` / `UL` / `DL` / `DR`) はグループ化され同時にフェードインし、下部の注記は「対角 = 2つの基本方位の和」であることと、`IN` / `OUT` が Z 軸に沿うことを説明します。

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> 注意: 方向定数は `numpy.ndarray` であり、`IN` / `OUT` 以外のエイリアスは**ありません**。`IN = [0, 0, -1]` は画面の奥を指し、`OUT = [0, 0, 1]` は画面の手前を指します。対角には `UP + RIGHT` と書くこともできます。`UR` はあくまで既製のエイリアスです。

## 数学定数 `PI` / `TAU` / `DEGREES` と `compass_directions`

| 定数 | 値 | 意味 |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | 円周/半径 (1周のラジアン) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | 度→ラジアン係数: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` は `start_vect` を `TAU / n` ずつ ` n ` 回回転させ、円周上に等間隔に並んだ `n` 個の方向ベクトルを返します (`dot[0]` が開始方向)。方位、分割、等角度の矢印に使えます。

#### サンプル: 円を8分割し、3つの弧長とともに表示

左半分は `compass_directions(8, start_vect=RIGHT)` を使って補助円の上に8個の等間隔な方向ドットを配置します (0番目は開始方向としてマークされます)。右半分は同じ中心に3本の弧を重ね、`TAU` (1周)、`PI` (半周)、`45 * DEGREES` (45°の弧) を描き、下部に3つの値を列挙します。

```python
from real_time_manim import Scene, Text, VGroup, Dot, Circle, Arc, BLUE, GREEN, \
    RED, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES, \
    compass_directions, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM ウィンドウを作成
        win.scene = self   #「self」という manim ウィンドウを「win」という RTM ウィンドウにバインド
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        # —— 左半分: compass_directions が start_vect を n 回回転させる ——
        c = [-3.6, -0.4, 0]   #左図の中心
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   #補助円
        pts = compass_directions(8, start_vect=RIGHT)   #右から始めて TAU/8 ずつ回転し、8方向を得る
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   #インデックス0が start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   #左図のタイトル
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   #青い点が開始方向
        win.play(Create(ring), FadeIn(lab_l), run_time=0.5)   #補助円とタイトル
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=0.5)   #等間隔に並んだ8個の方向ドット
        # —— 右半分: 3つの数学定数 TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   #右図の中心
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   #1周 = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   #半周 = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   #45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   #3行の値、3本の弧と同じ色
        vals.move_to([3.0, -2.4, 0])   #右図の下に配置
        win.play(Create(full), run_time=0.7)   #最初に1周を描く
        win.play(Create(half), run_time=0.45)   #次に半周を重ねる
        win.play(Create(wedge), run_time=0.3)   #最後に45°の弧
        win.play(FadeIn(vals), run_time=0.45)   #3行の値がフェードイン
        win.play(Wait(0.6))   #0.6秒待機
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 左側では補助円が描かれ、`compass_directions(8, start_vect=RIGHT)` が等間隔に並んだ8個の方向ドットを配置します。0番目は「これが開始方向である」ことを示すために意図的に青く色付けされています。

右側では、同じ中心に太さの異なる3本の弧が「1周 → 半周 → 45°」の順に描かれ、その下に同じ色の3行の値が `TAU`、`PI`、`45 * DEGREES` の実際の大きさを示します。度をラジアンに変換するには、`DEGREES` を掛けるだけです。

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> 注意:
>
> - `compass_directions` は**方向ベクトル** (長さ1) を返します。ドットを配置するには自分で半径を掛ける必要があります (サンプルでは `1.6 * p + c`)。`clockwise=True` にすると逆方向に回転します。
> - `Arc(angle=...)` は**ラジアン**を受け取ります — `45` ではなく `45 * DEGREES` と書いてください。

## デフォルトのサイズ、バッファ、タイミング (19)

| 定数 | 値 | 意味 | 定数 | 値 | 意味 |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | 初期キャンバス幅 (px, 内部) | `START_Y` | `20` | 初期キャンバス高さ (px, 内部) |
| `DEFAULT_DOT_RADIUS` | `0.08` | デフォルトの `Dot` / `Dot3D` 半径 | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | より小さいデフォルトのドット半径 |
| `DEFAULT_DASH_LENGTH` | `0.05` | `DashedLine` のデフォルトの線分長 | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | デフォルトの矢尻の長さ |
| `SMALL_BUFF` | `0.1` | 最小の間隔単位 | `MED_SMALL_BUFF` | `0.25` | 小〜中の間隔単位 |
| `MED_LARGE_BUFF` | `0.5` | 中〜大の間隔単位 | `LARGE_BUFF` | `1` | 大の間隔単位 |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | mobject→フレーム端のデフォルト余白 | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | 2つの mobject 間のデフォルト余白 |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | `apply_points_function` 系アニメーションのデフォルト継続時間 (秒) | `DEFAULT_WAIT_TIME` | `1.0` | `self.wait()` のデフォルト継続時間 (秒) |
| `DEFAULT_POINT_DENSITY_2D` | `25` | 2D曲線のサンプリング密度 | `DEFAULT_POINT_DENSITY_1D` | `10` | 1D曲線のサンプリング密度 |
| `DEFAULT_STROKE_WIDTH` | `4` | デフォルトのストローク幅 | `DEFAULT_FONT_SIZE` | `48` | デフォルトのフォントサイズ |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | フォントポイント → スケール係数 | | | |

## レンダリング品質、レンダラー、その他 (10)

| 定数 | 値/型 | 意味 | 定数 | 値/型 | 意味 |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | 品質テーブル: `fourk_quality(3840×2160@60, k)`、`production_quality(2560×1440@60, p)`、`high_quality(1920×1080@60, h)`、`medium_quality(1280×720@30, m)`、`low_quality(854×480@15, l)`、`example_quality(854×480@30, フラグなし)` | `DEFAULT_QUALITY` | `"high_quality"` | デフォルト品質 (`-ql/-qm/-qh` で上書き) |
| `EPILOG` | `str` | レンダリング終了時のクレジットテキスト | `CONTEXT_SETTINGS` | `cloup.Context.settings` | CLIパラメータのグループ化・制約表示設定 |
| `SHIFT_VALUE` | `65505` | キーボードの Shift キーコード (キーバインド用) | `CTRL_VALUE` | `65507` | キーボードの Ctrl キーコード |
| `RESAMPLING_ALGORITHMS` | `dict` | 画像リサイズアルゴリズム名マップ: `nearest/none→NEAREST`、`bilinear/linear→BILINEAR`、`bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (デフォルトの2D/ベクター) と `RendererType.OPENGL`。`config.renderer = "cairo"/"opengl"` がこれに変換されます |
| `LineJointType` | `Enum` | ポリラインの接合スタイル: `AUTO=0`、`ROUND=1`、`BEVEL=2`、`MITER=3` (`joint_type=` で使用) | `CapStyleType` | `Enum` | 線端スタイル: `AUTO=0`、`ROUND=1`、`BUTT=2`、`SQUARE=3` (`cap_style=` で使用) |

## テキストの太さ/傾き (Pango 定数; `Text(weight=, slant=)` に渡す) (14)

| 定数 | 意味 | 定数 | 意味 |
| --- | --- | --- | --- |
| `NORMAL` | 標準 | `BOLD` | 太字 |
| `ITALIC` | イタリック (フォントネイティブ) | `THIN` | 極細 (100) |
| `OBLIQUE` | オブリーク | `ULTRALIGHT` | ウルトラライト (200) |
| `MEDIUM` | 中 (500) | `LIGHT` | ライト (300) |
| `SEMIBOLD` | セミボールド (600) | `SEMILIGHT` | セミライト (250) |
| `ULTRABOLD` | ウルトラボールド (800) | `BOOK` | 本文用ウェイト (400) |
| `HEAVY` | ヘビー (900) | `ULTRAHEAVY` | ウルトラヘビー (950) |

## CLI メッセージ定数 (4)

| 定数 | 意味 | 定数 | 意味 |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — シーン検索失敗プロンプト | `CHOOSE_NUMBER_MESSAGE` | シーン/パラメータを対話的に選ぶときのプロンプト |
| `INVALID_NUMBER_MESSAGE` | 無効なシーン番号の場合のプロンプト | `NO_SCENE_MESSAGE` | スクリプトにシーンがない場合のプロンプト |

未デモ: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` および他の47個の純粋な値またはテキスト定数 — これらはすべてデフォルトやプロンプトであり、画面上では「付随的に使われる」だけで、それ自体では違いを示せません。値は同じ manim ソースに由来し、RTM がビット単位で再利用しているため、上の表にまとめてあります。方向定数と数学定数の見える部分は、2つのサンプルで既にカバーされています。

---

関連: [レート関数](02-Rate-Functions.md) | [ベクトルと幾何学ユーティリティ](04-Vector-and-Geometry-Utilities.md)