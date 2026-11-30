# 位置決め

フレーム内の好きな場所にオブジェクトを配置します：移動、整列、端へのスナップ、角へのスナップ。以下のメソッドはすべて `self` を返し、連結して使用できます。

## 引数

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / 座標タプル | — | 変位ベクトル。`RIGHT * 2`、`UP + LEFT` などのベクトル定数の組み合わせを受け付けます。**複数指定可能**で、内部的に合計されて1回の移動になります |

> **戻り値**: `self`。自身とすべての子に作用します（実際に動くのは `family_members_with_points()` の頂点の集合）。これは最も基本的な配置メソッドであり、`next_to` / `to_edge` などは最終的にこれに帰着します。

#### サンプル: 1つのベクトルと複数ベクトルでの `shift`

正方形は最初に1つのベクトルに沿って右へ移動し、次に2つのベクトルを同時に渡され（内部的に合計され、左へ4、上へ1.2移動）、最後に `animate` なしで即座に1ステップ移動します。

```python
from real_time_manim import Scene, Square, \
    BLUE, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # 青い正方形
        self.add(sq)   # シーンに追加
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=0.5)   # 1つのベクトルに沿って移動：右へ2
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=0.6)   # 複数のベクトル：内部的に合計され、左へ4、上へ1.2移動
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # "animate" なしの移動は即座：下へ2.4 + 右へ1.2
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 青い正方形が最初に `RIGHT * 2` に沿って右へスムーズに移動します。次に `shift(UP * 1.2, LEFT * 4.0)` は2つのベクトルを同時に渡し、移動前に内部的に加算します（`LEFT * 4 + UP * 1.2` に相当）。最後のステップでは `.animate` がないため、即座に直接移動します。各ステップは前のステップが終了した場所から開始されます。`shift` は相対移動であるため、繰り返し呼び出すと累積されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> 注意: `shift` は**相対的**な量です。`shift(RIGHT * 2)` は「さらに右へ2」を意味し、「x=2 へ」ではありません。絶対座標には `move_to` または `set_x` / `set_y` を使用してください。複数のベクトル引数は1つのベクトル `a + b` と同等です。読みやすい方を選んでください。

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point_or_mobject` | 座標 / `Mobject` | — | 目標点。`[2, 1, 0]`、`RIGHT * 2` などの座標、または別のオブジェクト（そのクリティカルポイントを使用）を受け付けます |
| `aligned_edge` | ベクトル | `ORIGIN` | どの**自身の**クリティカルポイントを揃えるか。`ORIGIN`=中心、`UR`=右上角、`UP`=上辺中点など |
| `coor_mask` | ベクトル | `[1, 1, 1]` | マスクが1の軸のみが有効になります。`np.array([1, 0, 0])`（xのみ整列）などを受け付けます |

> **戻り値**: `self`。「何かに揃える」ための一般的な入口です。self の `aligned_edge` にあるクリティカルポイントを目標点まで移動し、`coor_mask` で動かしたくない軸を除外します。

#### サンプル: `move_to` による3つの整列方法

正方形は左上の目標点を目指します：最初はデフォルトの中心同士、次に自身の右上角を右上の目標点に揃え、最後に `coor_mask` で x のみを整列し y はそのままにします。

```python
import numpy as np

from real_time_manim import Scene, Square, Dot, \
    RED, YELLOW, UP, DOWN, LEFT, RIGHT, UR
from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        dot = Dot(color=YELLOW, radius=0.12)   # 目標点
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # 目標点を左上に配置
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # 移動する正方形
        self.add(dot, sq)   # 両方をシーンに追加
        win.play(sq.animate.move_to(dot), run_time=0.6)   # デフォルトの中心同士の整列
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=0.6)   # 自身の右上角を目標点に揃える
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=0.6)   # x のみ整列、y はそのまま
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 小さな黄色い点がフレームの左上に目標として配置され、赤い正方形が3つのステップで移動します。最初の `move_to(dot)` は引数を追加しないため、正方形の**中心**が目標点に移動します。2番目の `aligned_edge=UR` では、正方形の**右上角**を右上の目標点に揃えるため、正方形は目標点の左下に配置されます。3番目の `coor_mask=np.array([1, 0, 0])` はy軸をマスクするため、目標点が下にあっても正方形はx方向のみ移動し、高さを維持します。

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> 注意: `aligned_edge` は**自身の**クリティカルポイントを使用します（`UR` = 自身の右上角を目標に置く）。`Mobject` を渡した場合のみ、相手のオブジェクトのクリティカルポイントが使用されます。`coor_mask` は軸ごとの乗算マスクで、`[1, 0, 0]` は「xのみ」を意味し、「xは追従、yはそのまま」のような効果に便利です。

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / 座標 | — | 参照。別のオブジェクトまたは点を受け付けます |
| `direction` | ベクトル | `RIGHT` | 参照のどの側に配置するか。`UP` / `DOWN` / `LEFT` / `RIGHT` および斜め方向を受け付けます |
| `buff` | `float` | `0.25` | 2つの間の間隔 |
| `aligned_edge` | ベクトル | `ORIGIN` | どの自身のクリティカルポイントで接続するか。一致する点は「参照の `aligned_edge+direction` クリティカルポイント」と「自身の `aligned_edge-direction` クリティカルポイント」です。例：`aligned_edge=DOWN` + `direction=RIGHT` は自身の左下角を参照の右下角に合わせます（底辺が揃います） |
| `submobject_to_align` | `Mobject` または `None` | `None` | 整列に使用する**自身の**子の1つを指定します。親は全体として移動します |
| `index_of_submobject_to_align` | `int` または `None` | `None` | インデックスによる「自身のi番目の子」との整列。参照が `Mobject` の場合、そのi番目の子も**同様に**目標として使用されます |
| `coor_mask` | ベクトル | `[1, 1, 1]` | マスクが1の軸のみが有効になります |

> **戻り値**: `self`。ラベルやレイアウトで最も一般的なメソッドです。内部的には「参照のクリティカルポイント - 自身のクリティカルポイント + buff×direction」として変位を計算し、`shift` に渡します。

#### サンプル: `next_to` での方向、間隔、整列

青い正方形が中央にあり、各側面で整列の種類を示します：右隣は `buff=0.3`（垂直中央）、上隣は `direction=UP`（水平中央）、もう一つの右隣は `aligned_edge=DOWN` で底辺整列を示します。左のグループは `submobject_to_align` で2番目の子による接続を示し、下の例では `index_of_submobject_to_align` で両側の同じインデックスの子を使用します。

```python
from real_time_manim import Scene, Square, VGroup, \
    BLUE, RED, GREEN, PURPLE, ORANGE, TEAL, YELLOW, WHITE, \
    UP, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # 参照
        self.add(box)   # シーンに追加
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # direction / buff: 右側で垂直中央揃え
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # direction=UP: 上で水平中央揃え
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: 底辺が揃い、垂直中央ではない
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # 2つの小さな正方形を1つのグループに
        duo.arrange(DOWN, buff=0.2)   # 縦に積む
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # 自身の2番目の子で接続
        self.add(right, up, low, duo)   # 4つの隣接オブジェクトをシーンに追加
        win.play(FadeIn(right), FadeIn(up), run_time=0.5)   # 右と上の隣接オブジェクトをフェードイン
        win.play(FadeIn(low), FadeIn(duo), run_time=0.5)   # 底辺整列のものと左のグループをフェードイン
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # 参照グループ：2つの子
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # 下に配置
        self.add(ref)   # シーンに追加
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # 2部品のマーカー
        tag.arrange(RIGHT, buff=0.1)   # 横一列に並べる
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # 自身と参照の両方が2番目の子で整列
        self.add(tag)   # シーンに追加
        win.play(FadeIn(ref), FadeIn(tag), run_time=0.5)   # 参照グループとマーカーをフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 青い正方形が中央に参照として配置され、`next_to` のパラメータがその周囲でデモンストレーションされます。

- 右の赤い正方形には `direction` と `buff` のみが与えられ、参照と垂直方向に中央揃えされます。
- 上の緑の正方形は `direction=UP` で水平方向に中央揃えされます。
- オレンジの正方形も右にスナップしますが、`aligned_edge=DOWN` が与えられるため、垂直中央ではなく**底辺**が参照に揃えられます。
- 左の2つの小さな正方形のグループは `submobject_to_align=duo[1]` を使用し、**2番目の子**で接続し、グループ全体が左へシフトします。

下部の参照グループには2つの子があり、`index_of_submobject_to_align=1` によりマーカーグループと参照の両方が2番目の子で一致するため、黄白色のマーカーは参照グループの右半分のすぐ上に配置されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> 注意:
>
> - `aligned_edge` は「自身のどの角を接続するか」という単純なものではありません。実際に一致する点は参照の `aligned_edge+direction` と自身の `aligned_edge-direction` であり、方向が関与します。書く前にこの式を確認しないと結果がずれます。
> - `submobject_to_align` は `index_of_submobject_to_align` より優先されます。
> - `index_of_submobject_to_align` は自身と参照の両方で**同じインデックス**を使用するため、子の数が一致しないと誤ったスロットを選びやすくなります。
> - `buff` は `direction` に沿った間隔です。方向が斜めの場合、間隔も斜めに沿って測定されます。

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `edge` | ベクトル | `LEFT` | **`UP` / `DOWN` / `LEFT` / `RIGHT` のみ**受け付けます |
| `corner` | ベクトル | `DL` | **`UL` / `UR` / `DL` / `DR` のみ**受け付けます |
| `buff` | `float` | `0.5` | 端/角からのマージン |

> **戻り値**: `self`。`to_edge` は端の軸の座標のみを変更し、他の軸は変更しません（内部的には `align_on_border` です。詳細は [02b-Positioning-Advanced](02b-Positioning-Advanced.md) を参照）。

#### サンプル: `to_edge` / `to_corner` による端と角へのスナップ

4つの小さな正方形が上端、下端、左端、右上角にスナップします。左にスナップするものは最初に1.2上げられ、その後 y 座標が変更されないことを確認します。

```python
from real_time_manim import Scene, Square, ScreenRectangle, \
    RED, BLUE, GREEN, YELLOW, GREY, UP, LEFT, DOWN, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        frame = ScreenRectangle(height=6.8, color=GREY)   # フレーム境界のヒント
        self.add(frame)   # シーンに追加
        top = Square(color=RED, side_length=0.9)   # 上端の正方形
        bottom = Square(color=BLUE, side_length=0.9)   # 下端の正方形
        side = Square(color=GREEN, side_length=0.9)   # 左端の正方形
        corner = Square(color=YELLOW, side_length=0.9)   # 右上角の正方形
        top.to_edge(UP, buff=0.3)   # 上端にスナップ、マージン0.3
        bottom.to_edge(DOWN, buff=0.3)   # 下端にスナップ
        side.shift(UP * 1.2)   # 最初に少し上げる
        side.to_edge(LEFT, buff=0.3)   # 左端にスナップ：y座標は影響を受けない
        corner.to_corner(UR, buff=0.5)   # 右上角にスナップ、マージン0.5
        self.add(top, bottom, side, corner)   # すべてシーンに追加
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner), run_time=0.6)   # 4つの正方形をフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 灰色の `ScreenRectangle` がフレーム境界のヒントとして描画されます（正方形が実際にスナップするのはフレーム全体の端であり、このボックスではありません）。次に4つの小さな正方形が配置されます。赤は上端、青は下端、黄色は右上角にそれぞれマージン分オフセットされます。緑は**最初に1.2上に上げられ**、その後 `to_edge(LEFT)` が実行されます。左にスナップした後も高さが維持されていることが確認でき、`to_edge` が端の軸のみを移動させることが証明されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> 注意: 端へのスナップは、`self.camera.frame` などのビューファインダーではなく、**フレーム**（`config` のフレーム幅/高さ）を指します。MovingCamera がショットを動かすと、端にスナップしたオブジェクトはワールド座標の画面に固定され、カメラの移動とともにフレームから外れる可能性があります。「画面に固定」効果を得るには、カメラフレームに接続する必要があります（[01-MovingCameraScene](../01-Scenes-and-Cameras/Special-Scenes/01-MovingCameraScene.md) 参照）。

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| (`center` は引数を取らない) | — | — | 中心を原点 `(0, 0, 0)` に移動します |
| `mobject_or_point` | `Mobject` / 座標 | — | 整列の目標 |
| `direction` | ベクトル | `ORIGIN` | この方向の**非ゼロ成分**の軸のみが調整されます：`UP`/`DOWN` はyを、`LEFT`/`RIGHT` はxを整列し、`ORIGIN` は完全に一致させます |

> **戻り値**: `self`。`align_to` は「与えられた方向に揃える」です。`mob1.align_to(mob2, UP)` は上端を揃え、y軸のみを移動します。

#### サンプル: `center` での再中央揃えと `align_to` での面揃え

青い正方形が左上から原点に戻ります。黄色い正方形は `align_to(big, UP)` で大きな赤い正方形の上端に揃えられ、x座標は変更されません。

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # 青い正方形
        sq.shift(LEFT * 3.2 + UP * 1.4)   # 最初に左上へ移動
        self.add(sq)   # シーンに追加
        win.play(sq.animate.center(), run_time=0.6)   # center: 原点 (0, 0, 0) に戻る
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # 大きな参照正方形
        big.shift(RIGHT * 3.2)   # 右に配置
        small = Square(color=YELLOW, side_length=1.0)   # 整列する小さな正方形
        small.shift(RIGHT * 3.2 + UP * 1.8)   # 最初に少し上に配置
        self.add(big, small)   # シーンに追加
        win.play(small.animate.align_to(big, UP), run_time=0.6)   # align_to: 上端が揃い、xは動かない
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 最初に青い正方形を左上に移動し、次に `center()` を再生してフレームの中央に戻します。どこにあっても `center` は1ステップで原点に戻します。右側の大きな赤い正方形と小さな黄色い正方形は異なる高さから始まり、`align_to(big, UP)` は小さな正方形のyのみを調整して大きな正方形の上端に揃え、xは完全に変更しません。これが `align_to` と `move_to` の違いです。`direction` で非ゼロの軸のみを移動します。

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> 注意: `center()` は**フレームの中央**を意味し、「自身の中心」ではありません。オブジェクト自身の中心は常に自身の中心であり、移動する必要はありません。`align_to` で複数の軸を整列するには、斜め方向を渡します。例：`align_to(other, UR)` は右上角でxとyの両方を揃えます。

---

関連: [位置決め（上級）](02b-Positioning-Advanced.md) · [測定](03-Measurement.md)