# 目盛りとスケーリング

RTMは汎用ベクターフォールバックレンダラーを使用します（2026-10-11の実レンダーで検証済み。フォールバックは正しく描画されます）。`scaling=` パラメータは `_ScaleBase` のサブクラスを受け取り、数直線の目盛りの非線形マッピングを決定します。

## LogBase

`LogBase(base=10, custom_labels=True)`

対数スケールのオブジェクトです。`NumberLine(scaling=...)` または `Axes(y_axis_config={"scaling": LogBase(...)})` に渡すことで、線形ステップを `base**k` の10進目盛りに変換し、`10^2` の形式のLaTeXラベルを生成します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `base` | `float` | `10` | 対数の底 |
| `custom_labels` | `bool` | `True` | `10^k` 形式のカスタムラベルを使用するかどうか（`False` の場合は通常の数値が表示されます） |

3つのコアメソッド（すべてシステムが自動的に呼び出し、手動でも呼び出し可能）:

| メソッド | シグネチャ | 説明 |
| --- | --- | --- |
| `function` | `(value) -> float` | `base ** value`: 「指数」を実数値に変換します |
| `inverse_function` | `(value) -> float` | 実数値 → 指数; **`value <= 0` は `ValueError` を発生させます** |
| `get_custom_labels` | `(val_range, unit_decimal_places=0, **base_config) -> list[Integer]` | `10^k` ラベルを生成します |

## LinearBase

`LinearBase(scale_factor=1.0)`

デフォルトの線形スケール（`function = scale_factor * value`）です。すべての軸のデフォルト `scaling` です。全目盛りに係数を掛けたい場合のみ明示的に渡す必要があります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `scale_factor` | `float` | `1.0` | 傾き; `LogBase` と同じメソッド（`function` / `inverse_function`）を持ち、`custom_labels=False` です |

## _ScaleBase（カスタムスケール拡張ポイント）

```python
class _ScaleBase:
    def __init__(self, custom_labels: bool = False)
    def function(self, value) -> float            # must override
    def inverse_function(self, value) -> float    # must override
    def get_custom_labels(self, val_range, **kw_args) -> Iterable[VMobject]   # optionally override
```

先頭にアンダースコアがありますが、**公開された拡張ポイント**です。任意の `scaling=` パラメータはそのサブクラスを受け入れます（ハンドブックには `SqrtBase` は含まれていません。平方根/二乗スケールを実現するには自分でサブクラス化してください）。

- `function`: 値 → 軸上の「論理位置」（`NumberLine` は内部で `x_range` 全体をこの関数に通します）。
- `inverse_function`: `function` の逆関数。`n2p` / `p2c` は実数値を復元するためにこれを使用します。
- `get_custom_labels(val_range)`: `val_range` と一対一に対応するラベルを返します。`custom_labels=True` と一緒にのみ使用されます。

## サンプル1: `Axes` のy軸を `LogBase` に切り替える

これはページの `Example` の実際にレンダリングされたバージョンです。`Axes` は **y軸のみ** を対数スケールに変更し、`y=x²` を `plot` します。同じ曲線は線形y軸では急速に上昇しますが、対数y軸ではゆるやかに上昇する曲線に押しつぶされます。

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LogBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #「self」というmanimウィンドウを「win」というRTMウィンドウにバインド
        title = Text("10-LogBase", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        ax = Axes(x_range=[0, 10, 1], y_range=[-2, 6, 1], tips=False,   #両軸のデータ範囲
                  axis_config={"include_numbers": True},   #両軸に目盛り数値を表示
                  y_axis_config={"scaling": LogBase(custom_labels=True)})   #パラメータ"scaling"：y軸を対数スケールに変更
        graph = ax.plot(lambda x: x**2,   #y=x^2をプロット：対数y軸上では「押しつぶされて」上昇曲線になる
                        x_range=[0.001, 10],   #x_minは>0である必要がある（LogBaseのinverse_functionは≤0でValueErrorを発生）
                        use_smoothing=False)
        lab = Text("y_axis_config={'scaling': LogBase()}",
                   font_size=24, color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #タイトルの下にキャプションを配置
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   #軸とキャプションが同時に出現
        win.play(Create(graph), run_time=0.8)   #曲線を描画
        win.play(Wait(0.8))   #0.8秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作:

- `scaling=` は軸オブジェクトのパラメータです（`axis_config` / `x_axis_config` / `y_axis_config` 経由で渡せます）。`LogBase(custom_labels=True)` は線形ステップを `base**k` の10進目盛りに変換し、`10^2` 形式のラベルを生成します。
- `plot` の各xはまず `function` を通過して軸上の位置を取得します。
- `LogBase.inverse_function(value<=0)` は `ValueError: log(0) is undefined` を発生させるため、**`plot` / `x_range` の下限は > 0 でなければなりません**。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-logbase.mp4" controls width="560"></video>

> **`NumberLine` で直接 `LogBase` を使用しないでください**:
>
> - `NumberLine(x_range=[0, 6, 1], scaling=LogBase(base=10), include_numbers=True)` はクラッシュします（`x_range` に0が含まれ、log(0)を取るのと同じです）。
> - `x_range=[1, 6, 1]` でも、manimは目盛りを線の外に配置します（`length=9` で測定すると、目盛りは x≈-6.3…-4.9 に位置し、`include_numbers` は0個のラベルを生成します）。
> - 対数スケールをデモするには、`Axes(y_axis_config={"scaling": LogBase(...)})` を使用してください。それが動作するパスです。

## サンプル2: `LinearBase` が全目盛りに係数を掛ける

`LinearBase(scale_factor)` は単に `function(v) = scale_factor * v` です。引数がない場合は `1.0`、つまり全軸のデフォルトスケールです。サンプルでは2つの `NumberLine` を積み重ね、2番目に `1.5` を渡し、目盛り間隔が全体的に変化します。

```python
from real_time_manim import (
    Axes, Create, DOWN, FadeIn, GREY_B, LEFT, LinearBase, LogBase,
    NumberLine, Scene, Text, UP, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinearBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #「self」というmanimウィンドウを「win」というRTMウィンドウにバインド
        title = Text("10-LinearBase", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        base = NumberLine(x_range=[0, 6, 1], length=9,   #デフォルトスケール：LinearBase(scale_factor=1.0)
                          include_numbers=True).shift(UP * 0.9 + LEFT * 0.6)
        wide = NumberLine(x_range=[0, 6, 1], length=9,   #パラメータ"scale_factor"：全目盛りに1.5を掛ける
                          scaling=LinearBase(scale_factor=1.5),
                          include_numbers=True).shift(DOWN * 0.9)
        la = Text("LinearBase(scale_factor=1.0)  # default", font_size=22,
                  color=GREY_B).next_to(base, UP, buff=0.25)
        lb = Text("LinearBase(scale_factor=1.5)", font_size=22,
                  color=GREY_B).next_to(wide, DOWN, buff=0.25)
        win.play(Create(base), Create(wide), FadeIn(la), FadeIn(lb), run_time=0.8)   #2本の数直線が同時に出現
        win.play(Wait(0.8))   #0.8秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: `NumberLine` の目盛り位置 = `scaling.function(value)` を軸にマッピングしたものなので、`scale_factor=1.5` は各目盛りを外側に1.5倍押し出します（0点はそのまま）。ラベルの数値は変わらないため、視覚的には「目盛りが引き伸ばされた」ように見えます。

`inverse_function` はその逆関数で、`n2p` / `p2c` が実数値を復元するために使用します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/10-Ticks-and-Scaling-linearbase.mp4" controls width="560"></video>

> 2本の数直線は **同じ `x_range` で `scaling` のみを変更** しています。`scale_factor ≠ 1` の場合、目盛りは線全体を埋めません（manimは自動的に再正規化しません）。これは上流の挙動であり、両エンジンで同じです。
>
> スケールをカスタマイズするには（例：平方根/二乗軸）、`_ScaleBase` をサブクラス化し、`function` / `inverse_function` をオーバーライドしてください（必要に応じて `get_custom_labels` も）。

関連: [数直線 NumberLine](01-NumberLine.md) · [二次元座標系](02-Axes.md) · [グリッドと複素平面](04-Grids-and-Complex-Plane.md)
