# 基本図形 (1): 円弧、円、ドット

このセクションでは、ジオメトリにおける最も基本的な図形の一群、すなわち円弧ファミリー (`Arc` / `ArcBetweenPoints` / `TangentialArc`) と、2点間の曲線矢印、そして円と塗りつぶしドットについて扱います。

これらのクラスはすべて `mobject/geometry/arc.py` で定義されており、継承チェーンは `Arc → TipableVMobject → VMobject` です。したがって、すぐに矢印の先端を付けることができ（[矢印の先端](02b-Arrow-Tips.md) 参照）、塗りとストロークのスタイルも利用できます（[VMobject のスタイル](07-VMobject-Styles.md) 参照）。

このページの3つのサンプルはすべて RTM でレンダリングおよび検証済みです。

## 引数

### Arc, ArcBetweenPoints (`01-Basic-Shapes-arc.mp4` 内), TangentialArc (`01-Basic-Shapes-arc.mp4` 内)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | 円弧の半径。任意の正の数。`ArcBetweenPoints` では既定値 `None`（`angle` から導出） |
| `start_angle` | `float` | `0` | (`Arc`) 開始角度（ラジアン）。0 は真右方向で、反時計回りが正 |
| `angle` | `float` | `TAU/4` (90°) | 掃引角度（ラジアン）。負なら時計回り。`ArcBetweenPoints` / `TangentialArc` では曲がる方向と大きさの制御に使用 |
| `num_components` | `int` | `9` | (`Arc`) 円弧のセグメント数。大きいほど滑らか。**変更しないこと**。既定値で十分 |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) 中心座標 |
| `start` / `end` | `Point3DLike` | 必須 | (`ArcBetweenPoints`) 円弧の2つの端点の座標 |
| `line1` / `line2` | `Line` | 必須 | (`TangentialArc`) 交点計算に参加する2つの**ラインオブジェクト**（交点は内部で計算され円弧の中心が決定される）。方向ベクトルではない |
| `radius` | `float` | 必須 | (`TangentialArc`) コーナー円弧の半径。**既定値なし。必ず指定すること** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) `(±1, ±1)` のいずれかを選び、交点の4つの象限のうちどのコーナーを使うかを決定 |

> **戻り値**: 円弧オブジェクト（`Arc` のサブクラス）。一般的な読み取り専用メソッド: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (実際の掃引角度)。

#### サンプル: 3つの円弧を一列に

1つの動画で3つの円弧クラスを描画します。

- `Arc` は `arc_center` で中心を直接固定し、上半円を掃引し、中心位置にドットを打ちます。
- `ArcBetweenPoints` は正/負の `angle` のペアを使って「どちらに曲がるか」を示します。
- `TangentialArc` はまず交差する2本の破線を描き、その交点にコーナー円弧を作ります。

```python
from real_time_manim import Scene, Arc, ArcBetweenPoints, TangentialArc, DashedLine, \
    Dot, Text, BLUE, GREEN, ORANGE, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        # —— Arc: radius / start_angle / angle / arc_center ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # 半径 1.2、真右から反時計回りに 180° 掃引
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # 中心ドット = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # 円弧のラベル
        l1.next_to(arc, DOWN, buff=0.3)   # 円弧のすぐ下に配置
        win.play(Create(arc), FadeIn(cdot), run_time=0.8)   # 円弧を描画し中心にドット
        win.play(FadeIn(l1), run_time=0.3)   # ラベルをフェードイン

        # —— ArcBetweenPoints: angle が曲がる方向と大きさを制御 ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # 正の角度（反時計回り）: 谷のように下へ
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # 負の角度（時計回り）: 丘のように上へ
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=0.7)   # 正の角度の円弧 + 上ラベル
        win.play(Create(ab2), FadeIn(ld), run_time=0.7)   # 負の角度の円弧 + 下ラベル

        # —— TangentialArc: 交差する2本の線に対するコーナー円弧（corner で象限を選択） ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # 交点計算に参加する水平線
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # 交点計算に参加する垂直線
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # 交点のコーナー円弧
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # 補助線と重ならないように水平破線の下に配置
        win.play(Create(ln1), Create(ln2), run_time=0.6)   # まず2本の補助線を描画
        win.play(Create(ta), FadeIn(lt), run_time=0.7)   # 次にコーナー円弧 + ラベル
        win.play(Wait(0.6))   # 0.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: フレーム上に3種類の円弧を順番に描画します。

- 左側では、`Arc` に中心 `arc_center=[-4.6, -1.0, 0]`、半径 1.2、掃引 `PI` を与えて上半円を描き、中心を黄色でドットします。
- 中央では、端点を共有する `ArcBetweenPoints` のペアで、一方は `angle` が正、他方は負です。正の角度は始点から反時計回りに進み、両端が高く中央が低い「谷」になります。負の角度は時計回りに進み、中央が高く両端が低い「丘」になります。
- 右側では、まず交差する2本の灰色の破線を描き、その後 `TangentialArc` が交点に半径 0.9 のコーナー円弧を作ります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> 注意:
>
> - `TangentialArc` は2つの **`Line` オブジェクト**を受け取ります（交点は内部で計算され円弧の中心が決定されます）。方向ベクトルを渡さないでください。`radius` に既定値はなく、忘れると即座に `TypeError` になります。
> - `Arc` を別の場所に描画するには、描画してから `shift` するよりも `arc_center=` を使う方が直感的です。
> - `ArcBetweenPoints` の曲がり方の規則: 2つの端点が同じ高さで左から右に見る場合、正の `angle` は反時計回りに進み「下に谷」を描き、負の `angle` は時計回りに進み「上に丘」を描きます。

### CurvedArrow (`01-Basic-Shapes-curved.mp4` 内), CurvedDoubleArrow (`01-Basic-Shapes-curved.mp4` 内)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | 必須 | 曲線矢印の始点 / 終点 |
| `angle` | `float` | `TAU/4` | (`ArcBetweenPoints` から継承) 曲がり角度。正 = 反時計回りのアーチ、負 = 逆方向に曲がる |
| `radius` | `float \| None` | `None` | (継承) 明示的な半径。`None` なら `angle` から導出 |
| `**kwargs` | — | — | その他すべては円弧と矢印先端に転送: `color`, `stroke_width`, …。先端の形状を変えるには [矢印の先端](02b-Arrow-Tips.md) 参照 |

> **戻り値**: 矢印先端付きの円弧オブジェクト。`CurvedDoubleArrow` は両端に先端があり、それ以外は `CurvedArrow` とまったく同じです。

#### サンプル: 片矢印と両矢印の曲線矢印

3つの曲線矢印を並べます。デフォルトの曲がり（正の `angle`、谷に下がる）、負の `angle` で逆方向に曲がる（丘に上がる）、そして両端に先端を持つ `CurvedDoubleArrow` です。

```python
from real_time_manim import Scene, CurvedArrow, CurvedDoubleArrow, Text, \
    BLUE, RED, GREEN, YELLOW, GREY_B, UP, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # デフォルト angle=TAU/4: 谷に下がる
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # ラベルを矢印の上に配置
        win.play(Create(ca1), FadeIn(l1), run_time=0.8)   # デフォルト曲がりの曲線矢印を描画

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # 負の角度: 曲がりが反転（丘に上がる）
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # ラベルを下に配置（曲線は中央が高く端が低い）
        win.play(Create(ca2), FadeIn(l2), run_time=0.8)   # 逆曲がりの曲線矢印を描画

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # 両端に先端
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # ラベルを谷の内側（凹側、画面内に収まるように）に配置
        win.play(Create(cda), FadeIn(l3), run_time=0.8)   # 両矢印の曲線矢印を描画
        win.play(Wait(0.6))   # 0.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 3つの曲線矢印が上から下へ配置されます。

- 1つ目はデフォルト（`angle=TAU/4`、反時計回り）を使い、2つの端点の間で「谷」に下がります。
- 2つ目は `angle=-TAU/4` を渡します。端点は同じですが曲がりが反転し、「丘」に上がります。
- 3つ目の `CurvedDoubleArrow` は1つ目と同じ形状ですが、両端に追加の矢印先端があり、「双方向の関係」を意味します。そのラベルは谷の凹側に配置されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> 注意: 直線矢印には `Arrow` を使用します（[直線と矢印](02-Lines-and-Arrows.md) 参照）。`CurvedArrow` は「曲率付き」バージョンで、曲がりは `angle` の符号と大きさだけで決まります。曲がりをより明確にするには、`angle` を大きくするか（例 `PI`）、`radius` を直接渡します。

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None`（`1.0` として扱われる） | (`Circle`) 半径。任意の正の数 |
| `color` | `ManimColor` | `RED` | (`Circle`) ストローク色 — 既定値は**赤**であり、既定では**塗りなし**であることに注意 |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) ドットの中心 |
| `radius` | `float` | `0.08` | (`Dot`) 半径。注釈には `0.12` ~ `0.2` が一般的 |
| `stroke_width` | `float` | `0` | (`Dot`) ストローク幅。既定ではストロークなし |
| `fill_opacity` | `float` | `1.0` | (`Dot`) 塗りの不透明度。`<1` で半透明ドット |
| `color` | `ManimColor` | `WHITE` | (`Dot`) 塗り色 |

> **戻り値**: 円 / ドットオブジェクト。`Circle` の一般的なメソッド: `surround(mobject)`（任意のオブジェクトを囲むまでスケール）、`point_at_angle(angle)`（円周上の点を取得）、`Circle.from_three_points(p1, p2, p3)`（3点を通る円）。

#### サンプル: 円の `surround` と円周上の点取得、デフォルトの赤い円、3つのドット

左側では小さな円が `animate.surround()` で正方形を囲み、円周の45°の位置に黄色いドットが打たれます。中央では引数なしの `Circle()` が「デフォルト半径1、赤いストローク」を示します。右側では3つの `Dot` がデフォルトスタイル、拡大して色を変えたもの、半透明のものを示します。

```python
from real_time_manim import Scene, Circle, Dot, Square, Text, GREEN, BLUE, \
    YELLOW, ORANGE, TEAL, GREY_B, UP, DOWN, LEFT, RIGHT, DEGREES, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        # —— Circle.surround(): 任意のオブジェクトを囲むまで円をスケール ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # 囲まれる正方形
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # 最初は囲んでいない小さな円
        l1 = Text("Circle.surround()", font_size=24, color=GREY_B)
        l1.next_to(sq, DOWN, buff=0.5)   # ラベルを正方形の下に配置
        self.add(sq)   # 正方形を先に静的にシーンに追加
        win.play(FadeIn(cir), run_time=0.5)   # まず何も囲まない小さな円を見せる
        win.play(cir.animate.surround(sq), run_time=0.8)   # 円が移動・スケールして正方形をちょうど囲む（1.2倍マージン）
        win.play(FadeIn(l1), run_time=0.3)   # ラベルをフェードイン
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # 円周上の45°の点を取得
        win.play(FadeIn(pdot), run_time=0.3)   # 円周上のその点にドット

        # —— Circle のデフォルト: radius=None は 1 を意味し、color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # デフォルト: 半径1、赤いストローク
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # ラベルを赤い円の下に配置
        win.play(Create(red_c), FadeIn(l2), run_time=0.7)   # デフォルトの赤い円を描画

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # デフォルト: 半径0.08、白で塗りつぶし
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # 大きめのオレンジのドット
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # 半透明のティールのドット
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # ラベルを中央のドットの下に配置（赤い円のラベルと重ならないように）
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=0.5)   # 3つのドットをまとめてフェードイン
        win.play(FadeIn(l3), run_time=0.3)   # ラベルをフェードイン
        win.play(Wait(0.6))   # 0.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: フレームは左から右へ3つのブロックに分かれます。

- 左側では、まず正方形が入り、何も囲まない小さな円が上から現れ、`surround()` が円を移動・スケールして正方形をちょうど囲むまで動かします（既定の1.2倍マージンを残す）。その後 `point_at_angle(45°)` が円周上の点を黄色でドットします。
- 中央の `Circle()` は引数をまったく渡さず、「半径1、赤いストローク、塗りなし」のデフォルトの見た目を示します。
- 右側では、3つのドットが左から右へ並びます。デフォルトの白いドット、拡大してオレンジに変えたドット、半透明のティールのドットです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> 注意:
>
> - `Circle` は既定では**塗りなし**で、ストロークのみです。塗りつぶし円にするには、`.set_fill(colour, opacity)` を自分で呼びます。
> - `Circle` の既定の色は**赤**です。「デフォルトは白」と誤解しないでください。
> - `Dot` の既定の半径はわずか 0.08 で、1080p フレームでは非常に小さいです。端点やノードの注釈には `radius=0.12` から始めましょう。

---

関連: [基本図形 発展](01b-Basic-Shapes-Advanced.md) · [直線と矢印](02-Lines-and-Arrows.md) · [多角形と星形](03-Polygons-and-Stars.md) · [VMobject のスタイル](07-VMobject-Styles.md)