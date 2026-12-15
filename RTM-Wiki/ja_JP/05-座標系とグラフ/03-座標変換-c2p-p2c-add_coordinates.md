# 座標変換 (c2p / p2c / @ / add_coordinates)

座標系で**最もエラーが起こりやすい**話題: データ座標 ⇄ 画面座標。任意の要素(`Dot`、`Text`、`next_to`、`move_to`)の配置はこの一連の変換に依存しており、スケールを手計算するのはエラーの原因になる。

## x_range と x_length の意味

| 形式 | 意味 |
| --- | --- |
| `x_range=[a, b, s]` | **データ範囲** `[x_min, x_max]` と **目盛りステップ** `s`。ステップは描画される目盛り/ラベルの数だけを決定し、スケールは変更しない |
| `x_length=L` | 画面上の軸の **物理的な長さ** (Manim単位) |
| スケール | `x_length / (b - a)`。1データ単位あたりのManim単位の数 |
| 既定値 | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6`; `NumberPlane()` → `x_length=None` (1データ単位 = 1Manim単位) |
| 2要素タプル | `x_range=[0, 5]` は `[0, 5, 1]` と等価 |
| 0を含まない範囲 | 0(または最も近い端点)を自動的に中心へ移動し、`c2p` は依然としてデータ座標から計算する |

## coords_to_point / c2p (データ → 画面)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

別名 `c2p(*coords)`。また `ax @ (x, y)` と書くこともできる。要素を配置する唯一の正しい方法。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | required | 単一の点 `ax.c2p(1, 2)` / `ax.c2p([1, 2])`; バッチ `ax.c2p([x0,x1,...], [y0,y1,...])`; 3Dでは第3引数を追加する |

> **戻り値**: 入力形状と一致する `np.ndarray`(単一点は `(3,)` のシーン座標)。

## point_to_coords / p2c (画面 → データ)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

`c2p` の逆変換。グラフ上の点が何かを調べるのによく使われる。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | required | シーン上の点。点のリスト `[RIGHT, [0,1,0]]` を渡すこともできる |

> **戻り値**: `np.ndarray` (例: `[4.0, 7.0]`)。点のリストを渡すと2次元配列が返る。

## クイック構文リファレンス (@演算子、表のみ)

```python
ax.c2p(2, 1.5)          # 推奨
ax @ (2, 1.5)           # 同じこと (__matmul__)
ax.p2c(point)           # 逆変換、推奨
[1.0, 0.5, 0.0] @ ax    # 逆変換。指定できるのはプレーンな list/tuple のみ。
                        # np.ndarray は numpy に先に取得されエラーになる -- p2c を使う
NumberLine() @ 3        # 数直線版: 値 -> 点 (つまり n2p)
```

極座標版: `CoordinateSystem.polar_to_point(radius, azimuth)`(別名 `pr2pt`)、`point_to_polar(point)`(別名 `pt2pr`)。内部的には `c2p`/`p2c` の三角関数変換であり、詳細は [極座標と3D座標](07-極座標と3D座標.md) を参照。

#### サンプル: `c2p`/`p2c`/`@`/バッチ変換

このサンプルは3つの使い方を示す。

- 緑の点は `c2p` で配置され、その隣に `p2c` の読み戻し結果が表示される。
- 黄色の点は `@` 形式を示し、往復の自己チェックに `assert` を使う。
- 3つの青い点は「2つの配列を渡してバッチを一度に変換する」ことを示す。

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という Manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # 矢印なしの座標系
        ax.add_coordinates()   # 目盛りの数値
        labels = ax.get_axis_labels("x", "y")   # 軸名
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # メソッド説明ラベル
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=1.5)   # 座標系とラベルが一緒に表示される

        p = ax.c2p(2, 1.5)   # "c2p": データ座標 -> 画面座標。要素を配置する唯一の正しい方法
        dot = Dot(p, color=GREEN)   # c2p の結果位置に緑の点
        coords = ax.p2c(p)   # "p2c": 画面座標 -> データ座標 (c2p の逆変換)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # 読み戻し結果を画面に表示
                       font_size=28, color=GREEN).to_corner(UR, buff=0.7)   #top-right corner, clear of the tick numbers
        win.play(FadeIn(dot), FadeIn(readout), run_time=1.0)   # 緑の点と読み戻しテキストがフェードイン
        win.play(Wait(1.2))   # 1.2秒停止して読み戻し結果を確認

        q = ax @ (1, -2)   # "@" 形式: ax.c2p(1, -2) と等価
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # 往復自己チェック: p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # @ の結果位置に黄色の点
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=1.0)   # 黄色の点とラベルがフェードイン

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # バッチ変換: 同じ長さの2つの配列を渡して一度に3点を計算
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # 対角線上に配置された3つの青い点
        win.play(FadeIn(dots3), run_time=0.9)   # 3つの青い点がフェードイン
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

「このコードの動作」: 緑の点は `ax.c2p(2, 1.5)` で配置される。座標系のスケールがどうであれ、`c2p` は正しい画面座標を与える。その後 `ax.p2c(p)` が画面座標を `(2.0, 1.5)` に戻して表示し、この2つが互いに逆変換であることを示す。黄色の点は `ax @ (1, -2)` で配置され、`assert np.allclose(ax.p2c(q), [1, -2])` が往復の自己チェックを行う。最後に `ax.c2p([-3, 0, 3], [-2, 0, 2])` は同じ長さの2つの配列を渡し、対角線上の3点を一度に変換する。多数の点を配置する場合、ループよりはるかに高速である。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> 注意:
>
> - 逆方向の `@` (`point @ ax`) はプレーンな `list`/`tuple` のみを受け付ける。`np.ndarray` は numpy に先に取得され行列積として解釈されてエラーになるため、逆方向には常に `p2c` を使うこと。
> - `c2p` の戻り値は `np.ndarray` であり、`Point` mobject であることを期待しないこと。

## add_coordinates の詳細 (表のみ)

`CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)` のクイック構文リファレンス(全パラメータの詳細とサンプルは [02-二次元座標系-Axes](02-二次元座標系-Axes.md) を参照):

| 形式 | 効果 |
| --- | --- |
| `ax.add_coordinates()` | すべての軸で既定の目盛り数値を使う |
| `ax.add_coordinates(None, [0, 0.5, 1])` | x軸は既定のまま、y軸は指定された値のみを表示する |
| `ax.add_coordinates(range(0, 9, 2), None)` | x軸のみを変更し、y軸は変更しない |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | 辞書マッピング: 値 → 任意のラベル(`str` は自動的に `MathTex` になる) |
| `ax.add_coordinates(..., font_size=24)` | `**kwargs` は `add_numbers`/`add_labels` に転送される |

3軸 (`ThreeDAxes`) 形式: `ax.add_coordinates(x_labels, None, z_labels)`。ラベルは `ax.coordinate_labels` で取得できる。

---

関連: [2次元座標系](02-二次元座標系-Axes.md) · [数直線メソッド](01b-数直線メソッド-変換-ラベル-目盛り.md) · [極座標と3D座標](07-極座標と3D座標.md)
