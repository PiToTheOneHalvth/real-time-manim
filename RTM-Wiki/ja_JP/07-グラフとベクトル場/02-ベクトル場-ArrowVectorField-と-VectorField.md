# ベクトル場: ArrowVectorField と VectorField

3つとも `VectorField` を継承します。`func(point) -> vector` を与えると、色付けを処理し、可視要素を生成し、モブジェクトを場に沿って動かします。

モジュール定数 `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` はデフォルトの「大きさによるグラデーション」パレットです。トップレベルではエクスポートされないため、`from manim.mobject.vector_field import ...` でインポートしてください。

RTM には専用のベクトル場レンダラーはなく、汎用ベクトルフォールバックを経由します。テストでは、矢印グリッド、RK4 1ステップ、連続アップデータによる流れ、サブモブジェクトの集団ドリフトがすべて動作します（以下のサンプルを参照）。

## ArrowVectorField — 矢印グリッドによるベクトル場の表現

### class ArrowVectorField (RTM generic vector fallback rendering)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

`func` を規則的なグリッド上でサンプリングし、`Vector` 矢印の場全体を描画します。デフォルトでは**矢印の色は大きさに応じて `colors` をグラデーション**します（`color` が指定された場合は場全体が単色になります）。長さは `length_func` で圧縮され、長すぎるのを防ぎます。**戻り値**は `ArrowVectorField`（`VGroup`。`self.add` で直接追加可能）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | required | 場関数: 位置 → ベクトル |
| `color` | `ParsableManimColor \| None` | `None` | 設定した場合、場全体が単色になり、位置ベースの色付けは無効になります |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | ベクトル → スカラーの写像。既定では `np.linalg.norm`（大きさ） |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | グラデーションの最初/最後の色に対応付けるスカラー値の範囲 |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | グラデーション色のリスト |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[min, max, step]`。既定ではフレームの範囲で、ステップの既定は0.5 |
| `three_dimensions` | `bool` | `False` | 3Dサンプリング。`z_range`が指定されると自動的に`True`になります |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | 実際の大きさ → 表示長（既定は飽和圧縮） |
| `opacity` | `float` | `1.0` | 矢印の不透明度 |
| `vector_config` | `dict \| None` | `None` | `Vector`コンストラクタに渡されます（`stroke_width`, `tip_shape`, …） |
| `**kwargs` | - | - | `VectorField`に転送されます |

その他の公開メソッド ⚪: `get_vector(point)` — 場関数と色付けから単一の矢印を構築します（通常は自動的に呼び出されます）。

#### サンプル: ArrowVectorFieldコンストラクタのパラメータ

同じ場を2回描画します。最初のセグメントではデフォルトの色付けとデフォルトの長さ関数を使用し、大きさに応じて青→緑→黄→赤のグラデーションになります。2番目のセグメントでは `color=RED` で単色にし、`length_func=lambda x: x/3` で一定の線形長にし、`vector_config={"stroke_width": 2}` でシャフトを細くします。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # Falseはデフォルトの色付けと長さ関数を使用。Trueは単色+線形長に切り替え

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # 現在のコンストラクタパラメータを表示
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # 場関数: 位置 -> ベクトル
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # 引数 "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # サンプリンググリッド
                color=RED,                              # 引数 "color": 場全体を単色に
                length_func=lambda x: x / 3,            # 引数 "length_func": 一定の線形長
                vector_config={"stroke_width": 2},      # 引数 "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # 引数 "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # サンプリンググリッド
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # 矢印場全体がフェードイン
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `sin/cos`で位置→ベクトルの場関数を構築し、`x∈[-4,4]`、`y∈[-2.5,2.5]`のグリッド上に1単位ごとに1本の矢印をサンプリングします。`vf.shift(DOWN * 0.75)` は場全体を下に移動し、最上段の矢印がヘッダーのキャプションの下に隙間を残すようにします。

最初のセグメントではコンストラクタのデフォルト動作を使用します。矢印は大きさに応じて青→緑→黄→赤のグラデーションになり、長さはシグモイドで圧縮されます。

2番目のセグメントでは3つのパラメータを一度に変更します。

- 場全体が赤になります。
- 長さが線形の`x/3`になり、大きいベクトルの矢印が明らかに長くなります。
- シャフトの幅が2に細くなります。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> 注意:
>
> - `color`と`colors` / `color_scheme`は実質的に排他です。`color`を設定すると場全体が単色になり、位置ベースのグラデーションに戻すには`color`を`None`のままにします。
> - `length_func`は**正規化された大きさ**を受け取り、その戻り値がそのまま矢印の長さとして使われます。等長の矢印を描くには定数関数を渡します。

## VectorField — ベクトル場の基底クラス（何も描画せず、運動規則のみ提供）

### class VectorField (RTM generic vector fallback rendering)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

`ArrowVectorField` と `StreamLines` の共有基底クラスです。それ自体は可視要素を生成しません。「モブジェクトを場に沿って動かす」ためのメソッド一式と位置ベースの色付け機構を提供します。パラメータは上の表と同じです（グリッド関連のパラメータはありません）。

### 公開メソッド

| シグネチャ | 頻度 | 効果 |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | RK4で`mob`を場に沿って1ステップ進めます。`dt`が大きいほど遠くへ移動し、`substeps`が大きいほど正確になります。`pointwise=True`では点ごとに押します（歪みます） |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | アップデータを返します。`mob.add_updater(...)`に渡すと、モブジェクトを場に沿って流し続けます |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | 自身のサブモブジェクトをそれぞれ1ステップ進めます |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | すべてのサブモブジェクトを流し続けるアップデータを取り付けます。再度呼び出すと古いアップデータを置き換えます |
| `stop_submobject_movement() -> VectorField` | 🟡 | 前のアップデータを停止します |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | 静的ヘルパー: `lambda p: func(p - shift_vector)`を返し、場関数の定義域を平行移動します |
| `scale_func(func, scalar) -> Callable` | 🟡 | 静的ヘルパー: `lambda p: func(p * scalar)`を返し、場関数の定義域を拡大縮小します |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | 場のアンカーポイントを与えられた座標系に変換します（**一度だけ呼び出すこと**。その場で変換します） |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | 位置ベースの色付きビットマップを生成します（`StreamLines`は内部で色付けに使用）。単色の場ではエラーが発生します |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | ベクトル化された「スカラー配列 → RGBA配列」グラデーション関数（OpenGLレンダラーで使用） |

### nudge / get_nudge_updater — 1ステップの押し出しと連続的な流れ

`vf.nudge(dot, dt=1, substeps=20)` は RK4 で赤いドットを場に沿って大きく1ステップ進めます（**その場ですぐに着地し、アニメーションは生成しません**。変位を可視化するには `Line` アノテーションと組み合わせてください）。`dot.add_updater(vf.get_nudge_updater(speed=1))` で連続アップデータに切り替えると、赤いドットは場の線に沿って流れ続けます。

#### サンプル: nudge 1ステップと連続アップデータ

半透明の場を背景にし、赤いドットをまず1回のRK4ステップで新しい位置に押し出し（オレンジの線がこのステップの変位を示します）、その後 `get_nudge_updater` を取り付けて場に沿って2秒間流し、最後に `clear_updaters` で停止します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # 2行のシグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # 場関数
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # 背景として半透明の場
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # 場と赤いドットがフェードイン
        start = dot.get_center().copy()   # 開始点を記憶
        vf.nudge(dot, dt=1, substeps=20)   # 引数 "dt" / "substeps": 1回の大きなRK4ステップ（瞬時、アニメーションなし）
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # このステップの変位を描画
        win.play(Create(step), run_time=0.9)   # オレンジの線分が1ステップの変位を示す
        win.play(Wait(0.8))   # 0.8秒待機
        dot.add_updater(vf.get_nudge_updater(speed=1))   # 引数 "speed": 場に沿った連続的な流れに切り替え
        win.play(Wait(2.0))   # 赤いドットが場に沿って2秒間流れる
        dot.clear_updaters()   # アップデータを外す。ドットは停止
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `opacity=0.4` の矢印グリッドを背景にし、`y_range=[-3.3, 0.7, 0.8]` で下にずらして3行のヘッダーの余白を確保します。赤いドットは `[1.5, -2.2]` に置かれ、そこでは矢印が一貫して左上を向いているため流れを追いやすくなっています。

`vf.nudge(dot, dt=1, substeps=20)` は**ワンショット**です。ドットは矢印に沿って新しい左上の位置へ直接ジャンプするため、開始点からこのステップの変位を示すオレンジの線分を手動で描きます。

その後 `add_updater(vf.get_nudge_updater(speed=1))` で連続モードに切り替わります。赤いドットは同じ場の線に沿って左上へ流れ続け（矢印の向きと一致し、フレームの外へは出ません）、`clear_updaters()` を1回呼ぶと停止します。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> 注意:
>
> - `nudge` 自体は**アニメーションを生成しません**（ドットはテレポートします）。プロセスを可視化したい場合は、独自の `Line` アノテーションを追加するか、アップデータに切り替えてください。
> - `substeps=1` では RK4 は単一サンプルに退化します。大きな `dt` は容易にオーバーシュートするため、アニメーションでは通常 `dt=1, substeps=20` という「大きく素早い押し」を使います。
> - 連続アップデータを取り付けると、**フレームがレンダリングされ続ける限りドットは動き続けます**。必ず `clear_updaters()` を覚えておいてください。

### start_submobject_movement / stop_submobject_movement — グループドリフト

`ArrowVectorField` 全体に対して `start_submobject_movement(speed=...)` を呼び出すと（`StreamLines` も同様に動作します）、各矢印が場に沿って個別にドリフトします。`stop_submobject_movement()` で現在位置で停止します。サンプルでは場を下にずらし、`speed=0.6` を使ってドリフトがキャプションの下かつフレーム内に収まるようにしています。

#### サンプル: サブモブジェクトのグループドリフト

やや疎らな緑の矢印グリッド（`y_range=[-2.6, 0.4, 1.0]`、全体を下にずらす）: `start_submobject_movement(speed=0.6)` の後、すべての矢印が場に沿って2秒間一緒にドリフトし、その後 `stop_submobject_movement()` で停止します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # シグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # 場関数
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # やや疎らな緑の矢印グリッド
        win.play(FadeIn(vf), run_time=1.0)   # 矢印場全体がフェードイン
        vf.start_submobject_movement(speed=0.6)   # 引数 "speed": すべての矢印が場に沿って一緒にドリフト
        win.play(Wait(2.0))   # 2秒間ドリフト
        vf.stop_submobject_movement()   # 現在位置で停止
        win.play(Wait(2.8))   # 2.8秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: グリッドステップを1.5に広げ、場全体を緑色にして疎らな矢印の配列を作ります。`start_submobject_movement(speed=0.6)` は**各矢印**に場に沿ったアップデータを取り付け、2秒間にわたって場全体が風に吹かれるように一斉にドリフトします。`stop_submobject_movement()` を1回呼ぶとすべて停止します。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> 注意:
>
> - このメソッドは場オブジェクト自身のサブモブジェクト（各 `Vector`）を動かします。任意のモブジェクトを追従させるものでは**ありません**。他のものを動かすには `nudge` / `get_nudge_updater` を使用してください。
> - 再度呼び出すと古いアップデータを置き換えます。停止できるのは `stop_submobject_movement()` のみで、`clear_updaters()` は効果がありません。

---

関連: [StreamLines](02b-StreamLines.md) · [グラフ理論: Graph と DiGraph](01-グラフ理論-Graph-と-DiGraph.md) · [グラフの編集とレイアウト変換](01b-グラフの編集とレイアウト変換.md)
