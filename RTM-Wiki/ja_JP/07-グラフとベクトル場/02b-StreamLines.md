# StreamLines

グリッド上に「テスト粒子」を散布し、オイラー法で場に沿った軌跡を積分し、流れの方向を一目で示す滑らかな曲線として描画します。色はデフォルトで場の強さに応じてグラデーションからサンプリングされます。**構築時に各完全な軌跡をシミュレートする**ため、`virtual_time` が大きいと構築が遅くなります。RTM には専用の流線レンダラーがなく、汎用ベクトルフォールバックを経由します。テストでは、行ごとの作成、連続フロー、スムーズな終了がすべて動作します（下のサンプル参照）。

## class StreamLines (RTM 汎用ベクトルフォールバックレンダリング)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### 引数

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | `Callable` | 必須 | 場の関数 |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | `ArrowVectorField` と同じ | 上記と同じ | 色関連 |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | 粒子の**生成領域**（`[min, max, step]`） |
| `three_dimensions` | `bool` | `False` | 3次元流線 |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | 各生成点におけるランダムなジッター振幅（完全に規則的な見た目を避けるため） |
| `n_repeats` | `int` | `1` | 各生成点ごとに生成する粒子数 |
| `dt` | `float` | `0.05` | 積分ステップ。小さいほど軌跡が正確 |
| `virtual_time` | `float` | `3` | 各流線のシミュレート「持続時間」。大きいほど線が長くなり構築が遅くなる |
| `max_anchors_per_line` | `int` | `100` | 各線の最大アンカー数。超過分は間引かれる（複雑さを下げるが長さは変わらない） |
| `padding` | `float` | `3` | 粒子が終了するまでに生成ボックスから出られる距離 |
| `stroke_width` | `float` | `1` | 線の太さ |
| `opacity` | `float` | `1` | 不透明度 |
| `**kwargs` | - | - | `VectorField` に転送 |

**戻り値** は `StreamLines` で、各流線は `stream_lines` 属性に格納されます。

### アニメーションメソッド

| シグネチャ | 頻度 | 効果 |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | **ランダムな順序**で流線を1本ずつ描画します。`run_time` の既定値は `virtual_time`、`lag_ratio` の既定値は `run_time/2/線の数` |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | **連続フロー**アニメーションを開始します（アップデータをアタッチし、戻り値なし）。`warm_up=True` で最初に線を1本ずつ点灯し、`time_width` は各線が同時に表示される割合 |
| `end_animation() -> AnimationGroup` | 🔴 | 連続アニメーションをスムーズに終了します（`start_animation` が呼ばれていない場合は `ValueError` を発生）。再生可能なアニメーションを返す |

#### サンプル: create がランダムな順序で線を1本ずつ描画

`sx*sin + sy*cos` 場、生成グリッド `x∈[-5.4,5.4]`、`y∈[-2.7,0.9]`、ステップ0.9。ヘッダーに重ならないよう全体を下にずらしています。均一なティール色、線の太さ4、`padding=0.45`、アンカー上限50、`virtual_time=3.0` により、より長く滑らかな連続流線になります。`sl.create(run_time=2.3)` でランダムな順序で線を1本ずつ描画します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # シグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # 場の関数
        sl = StreamLines(
            func,                                   # 引数 "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # ランダムな順序で線を1本ずつ描画
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 構築時に各流線の全軌跡がすでに積分されています。`virtual_time=3.0` は仮想時間で3秒をシミュレートして軌跡を長くし、`max_anchors_per_line=50` が弧を滑らかに保ちます（アンカーを増やすと構築は遅くなります）。`padding=0.45` により線は生成ボックスの縁で切られず、少し外まで伸びます。

その後 `sl.create(run_time=2.3)` がこれらの曲線を**ランダムな順序**で1本ずつ描画します。既定の `lag_ratio` は `run_time/2/線の数` として自動的に分散され、全体に段階的な成長リズムを与えます。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> 注意:
>
> - `create()` の `run_time` は**`virtual_time` が既定値**です。省略すると3秒の待機のように見えます。
> - `virtual_time` を大きくすると構築が遅くなります（作成時に全軌跡を積分するため）。大きな場では最初にこれを下げるか、`max_anchors_per_line` を下げてください。

#### サンプル: start_animation / end_animation の連続フロー

同じ流線をまず `create` で描画し、その後 `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)` で連続フローをアタッチし、3.2秒後に `win.play(sl.end_animation(), ...)` でスムーズに終了します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # シグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # 場の関数
        sl = StreamLines(
            func,                                   # 引数 "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # まず流線を描画
        self.add(sl)   # "sl"自体をシーンに追加: アップデータはsl上にあり、追加しないと場全体が真っ黒になる
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # 引数 "flow_speed" / "time_width"
        win.play(Wait(3.2))   # 光点が線に沿って3.2秒間流れ続ける
        win.play(sl.end_animation(), run_time=1.2)   # 連続アニメーションをスムーズに終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `start_animation` は**アップデータを直接アタッチ**します（戻り値がなく、単独では `play` できません）。そのため、`win.play(Wait(3.2))` の前に呼び出すだけです。

3つの引数がそれぞれ1つの役割を担います:

- `flow_speed=1.5` は光点の移動速度を決定します。
- `time_width=0.5` は各線のうち同時に点灯する割合を決定します。
- `warm_up=False` は「線ごとのウォームアップ」をスキップしてすぐに流れます。

最後に `end_animation()` が連続エフェクトをスムーズに減衰させる再生可能なアニメーションを返します。

途中の `self.add(sl)` 行は省略できません: `create` は**各線**をシーンに入れるだけで、`sl` グループ自体はシーンに入っていませんが、アップデータは `sl` に存在します。これがないと `begin()` が線を空にトリムした後アップデータが実行されず、フレームは真っ黒になります（両エンジンで同じ結果を確認済み）。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> 注意:
>
> - `end_animation()` は `start_animation` が**一度も呼ばれていない**場合に `ValueError` を発生させます。逆に、終了せずに `start_animation` だけでもレンダリングは正常です（フレームは流れる状態のまま）。ただし、このAPIペアを正しく説明するために両方を一緒に使うべきです。
> - 連続アニメーション中、光点は `Wait` の間も動き続けるため、フレームごとに内容が異なります。光点の位相は2つのエンジン間でわずかに異なる場合がありますが、これは正常です。
> - **最も危険な落とし穴は `self.add(sl)` を忘れること**です。症状は、フローが始まると流線フィールド全体が消え、エラーも出ないことです。

---

関連: [ベクトル場: ArrowVectorField と VectorField](02-ベクトル場-ArrowVectorField-と-VectorField.md) · [グラフ理論: Graph と DiGraph](01-グラフ理論-Graph-と-DiGraph.md) · [グラフの編集とレイアウト変換](01b-グラフの編集とレイアウト変換.md)
