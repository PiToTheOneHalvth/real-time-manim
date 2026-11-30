# 数直線メソッド（変換、ラベル、目盛り）

`NumberLine` のコンストラクタ引数以外でよく使われるメソッドはすべてここにあります。

- 双方向の値 ⇄ シーン座標変換: `n2p` / `p2n`
- 後から数字や任意のラベルを配置: `add_numbers` / `add_labels`
- 目盛りを追加し、まとめて色を変更: `add_ticks` / `get_tick_marks`
- ある値を中心に回転: `rotate_about_number`

## メソッド

### n2p / p2n（値 ⇄ シーンポイント）

```python
def number_to_point(number: float | np.ndarray) -> np.ndarray:   # 別名 n2p
def point_to_number(point: Point3DLike) -> float:                # 別名 p2n
```

数直線における双方向の「値 ↔ シーン座標」変換であり、任意の要素（`Dot`、`Text`、`next_to`）を配置する唯一の正しい方法です。スケールされた数直線（`LogBase`）では、まず `scaling.inverse_function` を通ります。`number_line @ value` の形式もサポートされています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `number` | `float \| np.ndarray` | 必須 | 数直線上の値。配列を渡して一度に複数を変換することもできます。 |
| `point` | `Point3DLike` | 必須 | シーン座標点 `[x, y, z]`。点の配列を渡すこともできます。 |

> **戻り値**: `n2p` → `np.ndarray` のシーン点、`p2n` → `float`（配列入力の場合は `np.ndarray` を返します）。

#### サンプル: `n2p`/`p2n`/`@` による双方向変換

赤い点は最初に `n2p(1.5)` で配置され、その後軸に沿って移動します。到着すると、`p2n` がシーン座標を読み取って数値テキストに戻します。黄色い点は `number_line @ value` の `@` 形式を示しています。

```python
from real_time_manim import Scene, NumberLine, Dot, Text, \
    YELLOW, RED, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class N2PP2NDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01b-n2p-p2n", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # 0.5刻みの数直線
        line.add_numbers(x_values=[-2, 0, 2])   # -2/0/2 のみラベル付け
        lab = Text("n2p/p2n  value <-> point", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # メソッド説明ラベル
        win.play(Create(line), run_time=0.8)   # 数直線を描画
        win.play(FadeIn(lab), run_time=0.3)   # ラベルがフェードイン

        red = Dot(line.n2p(1.5), color=RED)   # "n2p": 値 1.5 -> シーン点
        readout = Text("p2n=0.00", font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35)
        win.play(FadeIn(red), FadeIn(readout), run_time=0.4)   # 赤い点と読み出しラベルがフェードイン
        win.play(red.animate.move_to(line.n2p(-1.5)), run_time=1.0)   # 赤い点を値 -1.5 に移動
        point = red.get_center()   # 赤い点の現在のシーン座標を取得
        readout.become(Text("p2n=%.2f" % line.p2n(point),   # "p2n": シーン点 -> 値、テキストとして読み戻す
                            font_size=28, color=GREEN).next_to(lab, DOWN, buff=0.35))
        win.play(Wait(0.6))   # 0.6秒停止して読み戻し結果を確認

        yel = Dot(line @ 3, color=YELLOW)   # "@" 形式: n2p(3) と同等
        tag = Text("line @ 3", font_size=28, color=YELLOW).next_to(yel, UP, buff=0.3)
        win.play(FadeIn(yel), FadeIn(tag), run_time=0.4)   # 黄色い点とラベルがフェードイン
        win.play(Wait(0.6))   # 0.6秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 赤い点は `n2p(1.5)`（値 1.5 に対応するシーン点）で生成されます。`-1.5` に移動した後、`p2n(red.get_center())` はそのシーン座標を値に逆変換し、画面下部に `-1.50` が直接表示されます。つまり、この2つのメソッドは互いに逆関数です。黄色い点は `line @ 3` を使用して値 3 の位置に置かれ、`n2p(3)` とまったく同じ効果です。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-n2p_p2n.mp4" controls width="560"></video>

> 注意: `number_line @ value` はスカラー値のみを受け付けます。逆方向の `point @ number_line` はプレーンな `list`/`tuple` のみを取ることができます。`np.ndarray` は numpy に捕捉されて行列積として解釈され、エラーが発生します。安全のためには `p2c`/`p2n` を使用してください。

### add_numbers / add_labels

```python
def add_numbers(self, x_values: Iterable[float] | None = None, excluding: Iterable[float] | None = None,
                font_size: float | None = None, label_constructor: type | None = None,
                **kwargs) -> Self
def add_labels(self, dict_values: dict[float, str | float | VMobject], direction: Point3DLike | None = None,
               buff: float | None = None, font_size: float | None = None,
               label_constructor: type | None = None) -> Self
```

`add_numbers` は指定された値に `DecimalNumber` ラベルを配置します。`x_values=None` の場合、`get_tick_range()` のすべての目盛り値を使用し、作成後は `self.numbers` でアクセスできます。`add_labels` は `{値: ラベル}` の辞書を使用して任意のラベルを指定位置に配置します（`Axes.add_coordinates(dict)` が内部的にこれを呼び出します）。ラベルグループは `self.labels` に保存されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float] \| None` | `None` | ラベルを付ける値。既定ではすべての目盛り。 |
| `excluding` | `Iterable[float] \| None` | `numbers_to_exclude` | 除外する値。 |
| `dict_values` | `dict[float, str \| float \| VMobject]` | 必須 | 例: `{1: "Monday"}`。`str` は `label_constructor` に渡されます。 |
| `direction` | `Point3DLike \| None` | `label_direction` | 数直線に対するラベルの配置方向。 |
| `buff` | `float \| None` | `line_to_number_buff` | 数直線からの距離。 |
| `font_size` | `float \| None` | `font_size` | フォントサイズ（ラベルは `font_size` 属性を持つ必要があり、ない場合は `AttributeError` が発生します）。 |
| `label_constructor` | `type \| None` | 数直線の `label_constructor` | `str` ラベルを描画するために使用されるクラス。 |
| `**kwargs` | — | — | `add_numbers` がこれらを `get_number_mobject` に転送します（例: `num_decimal_places`）。 |

> **戻り値**: `Self`（チェーン可能）。

#### サンプル: 明示的な値による `add_numbers` + 任意の `add_labels`

同じ 0.5 刻みの数直線上で、`add_numbers([-2,0,2], num_decimal_places=1)` は小数点以下1桁で3つの値だけにラベルを付け、`add_labels({0:"start", 3:"end"}, direction=UP)` は軸の上に2つのテキストラベルを配置します。

```python
from real_time_manim import Scene, NumberLine, Text, \
    YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddNumbersLabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01b-add_numbers-labels", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        line = NumberLine(x_range=[-2.5, 3, 0.5], length=10)   # 0.5刻みの数直線
        line.add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)   # "add_numbers": 指定された値のみ、小数点以下1桁でラベル付け
        line.add_labels({0: "start", 3: "end"}, direction=UP, font_size=28)   # "add_labels": 値を任意のテキストラベルに置き換え
        lab = Text("add_numbers([-2,0,2]) + add_labels({0:start,3:end})",
                   font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # メソッド説明ラベル
        win.play(Create(line), run_time=0.8)   # 数直線を描画
        win.play(FadeIn(lab), run_time=0.4)   # ラベルがフェードイン
        win.play(Wait(0.6))   # 0.6秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 数直線には0.5ごとに目盛りがありますが、`add_numbers(x_values=[-2, 0, 2], num_decimal_places=1)` は -2.0、0.0、2.0 にのみ数字を配置します。数字の位置は目盛りと1対1に対応する必要はありません。`num_decimal_places` は `**kwargs` を通じて数値生成器に転送されます。

`add_labels({0: "start", 3: "end"}, direction=UP)` は、辞書のキーが位置を決定し、その値が表示内容そのものとなる2つのカスタムテキストを軸の**上**に配置します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-addnumbers.mp4" controls width="560"></video>

> 注意:
>
> - `add_labels` は既定では `str` 値を `MathTex` で描画します（数式イタリック体）。直立した見た目にするには、値として `Text` オブジェクトを渡すか、`label_constructor=Text` に変更してください。
> - `font_size` はラベルオブジェクトに同名の属性があることを必要とします。`Text`/`MathTex`/`DecimalNumber` はすべて持っていますが、裸の `VMobject` は持っておらず `AttributeError` が発生します。

### 目盛りと回転: get_tick_range / add_ticks / get_tick_marks / rotate_about_number / get_unit_size

```python
def get_tick_range(self) -> np.ndarray                  # x_range から目盛り値の配列を計算
def add_ticks(self) -> None                             # x_range から目盛りを描画
def get_tick(self, x: float, size: float | None = None) -> Line
def get_tick_marks(self) -> VGroup                      # 目盛りグループ全体
def rotate_about_number(self, number: float, angle: float, axis: Vector3D = OUT, **kwargs) -> Self
def get_unit_size(self) -> float                        # 1値単位が何Manim単位かを返す
def get_unit_vector(self) -> Vector3D                   # 単位あたりの有向ステップ
```

`get_tick_range()` は `exclude_origin_tick` と `scaling` を考慮し、`include_numbers`/`add_ticks` の背後で行われる計算です。`get_tick(x)` は単一の目盛りを構築し、`get_tick_marks()` は目盛りグループ全体を取得して、一度に色変更やアニメーションを行うことができます。`rotate_about_number` は、ある値に対応する点を中心に軸全体を回転させます（`ThreeDAxes` は z 軸の配置にもこれを使用します）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` / `number` | `float` | 必須 | 目盛りが置かれる値 / 回転中心となる値。 |
| `size` | `float \| None` | `tick_size` | 単一の目盛りのスケール係数（`get_tick` のみ）。 |
| `angle` | `float` | 必須 | 回転角（ラジアン）。 |
| `axis` | `Vector3D` | `OUT` | 回転軸。 |

> **戻り値**: シグネチャを参照してください。`rotate_about_number` は `Self`（チェーン可能）を返します。

#### サンプル: 目盛りの追加と色変更のための `add_ticks`/`get_tick_marks`、ゼロを中心とした `rotate`

最初に目盛りのない数直線を作成し、その後 `add_ticks()` で目盛りを後から追加し、`get_tick_marks()` ですべての目盛りを取得して黄色に色付けします。次に `get_unit_size()` の値が表示され、軸全体が値 0 を中心に 0.5 ラジアン回転します。

```python
from real_time_manim import Scene, NumberLine, Text, VGroup, \
    YELLOW, GREEN, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TicksRotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01b-ticks-rotate", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        line = NumberLine(x_range=[-2, 2, 1], length=6, include_ticks=False)   # 最初は目盛りを描画しない
        line.add_ticks()   # "add_ticks": 後から x_range から目盛りを追加
        line.get_tick_marks().set_color(YELLOW)   # "get_tick_marks": すべての目盛りを取得して一度に色変更
        lab1 = Text("add_ticks() + get_tick_marks().set_color(YELLOW)",
                    font_size=24, color=GREY_B).next_to(line, DOWN, buff=0.6)   # メソッド説明ラベル
        lab2 = Text("unit_size=%.2f" % line.get_unit_size(),   # "get_unit_size": 1値単位の画面上での長さ
                    font_size=26, color=GREEN).next_to(lab1, DOWN, buff=0.3)
        win.play(Create(line), run_time=0.8)   # 数直線を描画（追加された黄色い目盛りを含む）
        win.play(FadeIn(VGroup(lab1, lab2)), run_time=0.4)   # 2行のラベルがフェードイン
        win.play(Wait(0.4))   # 目盛りの色を見るために一時停止
        win.play(line.animate(run_time=1.0).rotate(0.5, about_point=line.n2p(0)))   # 値0に対応する点を中心に軸全体を回転
        win.play(Wait(0.6))   # 0.6秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `include_ticks=False` で裸の軸を作成し、`add_ticks()` が後から `x_range` から目盛りを戻し、`get_tick_marks()` がそれらをまとめて取得して黄色に色付けします（`get_tick(2.0)` で単一の目盛りを構築または編集することもできます）。画面下部には `get_unit_size()` が表示されます。ここではスパン4に対して `length=6` なので、1値単位あたりちょうど1.5 Manim単位です。最後に `rotate(0.5, about_point=line.n2p(0))` が値0のシーン点を中心に軸全体を回転させます。これは `rotate_about_number(0, 0.5)` と同じ効果です。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01b-NumberLine-Methods-ticks.mp4" controls width="560"></video>

### 数値モブジェクト: get_number_mobject / get_number_mobjects / get_labels（表のみ）

```python
def get_number_mobject(self, x: float, direction: Vector3D | None = None, buff: float | None = None,
                       font_size: float | None = None, label_constructor: type | None = None,
                       **number_config) -> VMobject
def get_number_mobjects(self, *numbers: float, **kwargs) -> VGroup
def get_labels(self) -> VGroup
```

位置が配置された数値モブジェクトを生成しますが、すぐには数直線に**追加しません**。これは単一の数字を単独でアニメーションするのに便利です。`get_labels()` は引数なしの `get_number_mobjects()` と同等です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` | `float` | 必須 | ラベルを生成する値。 |
| `direction` | `Vector3D \| None` | `label_direction` | 配置方向。 |
| `buff` | `float \| None` | `line_to_number_buff` | 軸からの距離。 |
| `font_size` | `float \| None` | `font_size` | フォントサイズ。 |
| `label_constructor` | `type \| None` | 数直線の設定 | テキストコンストラクタクラス。 |
| `**number_config` | — | — | `decimal_number_config` にマージされます。例: `num_decimal_places=2`。 |

---

関連: [数直線 NumberLine](01-NumberLine.md) · [座標変換](03-Coordinate-Conversion.md) · [目盛りとスケーリング](10-Ticks-and-Scaling.md)