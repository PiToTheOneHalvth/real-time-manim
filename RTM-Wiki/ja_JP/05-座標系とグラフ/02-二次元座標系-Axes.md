# 二次元座標系 Axes

`Axes` は2本の `NumberLine` から構成される直交座標系です。`x_range`/`y_range` がデータ範囲を、`x_length`/`y_length` が画面上の長さを設定します。`c2p`/`p2c` が変換を処理し、`plot` が曲線を描画し、`get_area` が面積を計算します（変換については [座標変換](03-座標変換-c2p-p2c-add_coordinates.md)、曲線については [05 関数グラフ](05-関数曲線のプロット-plot-とパラメトリック曲線.md) を参照）。

## 引数

### class Axes

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             axis_config: dict | None = None, x_axis_config: dict | None = None,
             y_axis_config: dict | None = None, tips: bool = True, **kwargs: Any) -> None:
```

`x_range`/`y_range` は**データ範囲と目盛り刻み**を決定し、`x_length`/`y_length` は**画面上の物理長**を決定します。これらが合わさってスケール（= `x_length / (x_max - x_min)`）が決まります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]` です。2要素のタプルには自動で `step=1` が補われます。`step` は目盛り/ラベルの密度にのみ影響し、スケールには影響しません |
| `y_range` | `Sequence[float] \| None` | `None` → `[-4, 4, 1]` | 上記と同じ |
| `x_length` | `float \| None` | `None` → フレーム幅から推測（約12） | x軸の画面上の長さ（Manim単位） |
| `y_length` | `float \| None` | `None` → フレーム高から推測（約6） | y軸の画面上の長さ |
| `axis_config` | `dict \| None` | `{"include_tip": tips, "numbers_to_exclude": [0]}` | **両方の** `NumberLine` に渡される共通引数（`font_size`, `include_numbers`, `scaling`…） |
| `x_axis_config` | `dict \| None` | `{}` | x軸にのみ適用され、`axis_config` とマージされる（後者は優先度が低い） |
| `y_axis_config` | `dict \| None` | `{"rotation": 90*DEGREES, "label_direction": LEFT}` | y軸にのみ適用（デフォルトで90°回転） |
| `tips` | `bool` | `True` | 両軸に矢印を付けるかどうか |
| `**kwargs` | — | — | `VGroup`/`CoordinateSystem` に転送されます（`color`, `stroke_width`…） |

> **戻り値**: `Axes` インスタンス。主な意味論: 0 が `[min, max]` の内側にない場合、座標系は自動的にシフトし、0（または最も近い端点）が画面中央に来ます。この場合も `c2p` は正しいままです。よく使う属性: `x_axis`, `y_axis`, `axes`, `x_range`, `y_range`, `dimension=2`。

#### サンプル: `x_range`/`length`/`tips`/`axis_config` を使った基本構築

範囲 `[-4,4]×[-3,3]`、画面 `8×5`、軸端の矢印なし、軸上のフォントサイズを小さくし、その後目盛り数値、軸名、放物線を表示します。

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesCtorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("02-Axes", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],   # 引数 "x_range"/"y_range": データ範囲と目盛り刻み
                  x_length=8, y_length=5,                   # 引数 "x_length"/"y_length": 画面上の物理長
                  tips=False, axis_config={"font_size": 24})   # 引数 "tips": 軸端の矢印; "axis_config": 両軸に共通の引数
        ax.add_coordinates()   # 両軸に目盛り数値を付加
        labels = ax.get_axis_labels("x", "y")   # x/y の2つの軸名（自分でシーンに追加する必要がある）
        curve = ax.plot(lambda x: 0.5 * x**2, color=BLUE)   # 放物線を描画（引数は 05 ページ参照）
        lab = Text("x_range=[-4,4,1]  y_range=[-3,3,1]  tips=False",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 引数説明ラベル
        win.play(Create(ax), run_time=1.7)   # 座標系を描画（目盛り数値を含む）
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # 軸名と説明ラベルをフェードイン
        win.play(Create(curve), run_time=1.7)   # 放物線を描画
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず「データ範囲 [-4,4]×[-3,3]、画面 8×5」から座標系を構築し、スケール（x ではデータ1単位あたり 1 Manim 単位、y では約0.83）が決まります。`tips=False` で軸端の矢印がなくなり、`axis_config={"font_size": 24}` で両軸の数値が一度に小さくなります。

`add_coordinates()` は目盛り数値を付加し（デフォルトでは 0 は除外）、`get_axis_labels("x", "y")` は2つの軸名を生成します（戻り値は自分でシーンに追加する必要があります）。最後に `plot` が放物線を描画し、「座標系に直接関数を描く」ことを示します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-ctor.mp4" controls width="560"></video>

> 注意:
>
> - `get_axis_labels(...)` の戻り値は**自動ではシーンに入りません**。`self.add`/`FadeIn` を忘れると何も表示されません。
> - 0 が目盛り数値から除外されるのは、`axis_config` の既定値 `numbers_to_exclude=[0]` によるものです。0 を表示するには、明示的に `axis_config={"numbers_to_exclude": []}` を渡します。

### add_coordinates

```python
def add_coordinates(self, *axes_numbers: Iterable[float] | None | dict, **kwargs) -> Self
```

軸に目盛り数値またはカスタムラベルを追加します。引数は軸の順番に1つずつ指定します。

- 引数なし: すべての軸が既定の数値を使用
- `None`: その軸は既定のまま
- `list`: 指定した値のみ表示
- `dict`: 値を任意のラベルに対応付け

ラベルは `ax.coordinate_labels`（`VGroup`）で取得できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*axes_numbers` | `Iterable[float] \| None \| dict` | すべて `None` | 軸順（x, y, [z]）に1つずつ指定します。`None`=既定の数値、`list`=指定値、`dict`=値→ラベル |
| `**kwargs` | — | — | `NumberLine.add_numbers`/`add_labels` に転送（例: `font_size`） |

> **戻り値**: `Self`（メソッドチェーン可能）。

#### サンプル: `add_coordinates` の list / dict 形式

x軸は dict を使って値 1/2 を "Mon"/"Tue" に対応付け、y軸は list を使って -2/0/2 の3つの数値だけを表示します。引数を与えない軸は既定の数値を維持します。

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AxesAddCoordDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("02-add_coordinates", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1], x_length=9, y_length=5)   # 既定は tips=True（軸端に矢印）
        ax.add_coordinates({1: "Mon", 2: "Tue"}, [-2, 0, 2])   # "add_coordinates": x軸は dict の値→ラベル、y軸は list で指定値のみ表示
        labels = ax.get_axis_labels("x", "y")   # 軸名
        lab = Text("add_coordinates({1:Mon,2:Tue}, [-2,0,2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 引数説明ラベル
        win.play(Create(ax), run_time=1.6)   # 座標系を描画（矢印とカスタムラベルを含む）
        win.play(FadeIn(labels), FadeIn(lab), run_time=0.9)   # 軸名と説明ラベルをフェードイン
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `add_coordinates` は軸の順番に引数を1つずつ受け取ります。x軸には dict を渡すため、値 1/2 は "Mon"/"Tue" と表示され、残りの目盛りにはラベルが付きません。y軸にはリスト `[-2, 0, 2]` を渡し、その3つの目盛りの下にだけ数値が表示されます。すべて既定にするには引数を一切渡さず、ある軸をそのままにするには `None` を渡します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02-Axes-addcoordinates.mp4" controls width="560"></video>

> 注意:
>
> - dict の `str` 値は `MathTex`（数式イタリック）で描画されます。直立した書体にするには `Tex`/`Text` オブジェクトを渡してください。
> - `add_coordinates` はその軸に既にある数値を**上書き**します。再度呼び出す前には、まず `ax.coordinate_labels` を削除してください。そうしないと古いラベルと新しいラベルが重なります。

### 軸ゲッター: get_axis / get_axes / get_x_axis / get_y_axis / get_origin / get_*_unit_size（表のみ）

```python
def get_axis(self, index: int) -> NumberLine
def get_axes(self) -> VGroup
def get_x_axis(self) -> NumberLine
def get_y_axis(self) -> NumberLine
def get_origin(self) -> Point3D
def get_x_unit_size(self) -> float
def get_y_unit_size(self) -> float
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `index` | `int` | 必須 | `0`=x、`1`=y。`get_origin()` は `(0,0)` のシーン上の点を返し、`get_*_unit_size()` はデータ1単位の画面上の長さ（スケール）を返します |

### 軸ラベル: get_axis_labels / get_x_axis_label / get_y_axis_label（表のみ）

```python
def get_axis_labels(self, x_label: float | str | Mobject = "x", y_label: float | str | Mobject = "y") -> VGroup
def get_x_axis_label(self, label, edge=UR, direction=UR, buff=0.1, **kwargs) -> Mobject
def get_y_axis_label(self, label, edge=UR, direction=UP * 0.5 + RIGHT, buff=0.1, **kwargs) -> Mobject
```

x/y ラベルを1回の呼び出しで生成します（`ax.axis_labels` に保存されます）。位置を細かく制御するには個別のメソッドを使用します。**戻り値のラベルは自分で `self.add(...)` する必要があります**（上記サンプルの `FadeIn(labels)` を参照）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_label` / `y_label` / `label` | `float \| str \| Mobject` | `"x"` / `"y"` | `str`/`float` は `MathTex` で描画されます。`Tex`/`Text` を直接渡すこともできます |
| `edge` | `Vector3D` | `UR` | ラベルが沿う軸の端 |
| `direction` | `Vector3D` | シグネチャ参照 | `edge` に対する追加の配置方向 |
| `buff` | `float` | `0.1` | 軸からの距離 |
| `**kwargs` | — | — | 転送されます（`ThreeDAxes` 版では `rotation`, `rotation_axis` もサポート） |

---

関連: [座標変換](03-座標変換-c2p-p2c-add_coordinates.md) · [ガイドラインと折れ線グラフ](02b-ガイド線と折れ線グラフ.md) · [関数曲線のプロット](05-関数曲線のプロット-plot-とパラメトリック曲線.md) · [数直線 NumberLine](01-数直線-NumberLine.md)
