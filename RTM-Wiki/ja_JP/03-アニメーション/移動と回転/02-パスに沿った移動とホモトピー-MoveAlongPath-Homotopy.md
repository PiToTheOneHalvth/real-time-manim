# パスに沿った移動とホモトピー (MoveAlongPath / Homotopy)

マニュアルの「7.2 Move along a path」と「7.3 Homotopy (pointwise function driven)」の2つの主要クラスです。一方はオブジェクトをベクトルパスに沿って比例的に進め、もう一方は形状全体を `(x, y, z, t) -> (x', y', z')` によって点ごとに再写像します。

どちらのクラスもレンダリング可能であることが確認されており（RTMネイティブ実装を通ります）、2つのサンプルにはそれぞれ独自のクリップがあります。同じセクションの他の3つのクラスは[残りのホモトピークラス](02b-残りのホモトピークラス-Smoothed-Complex-PhaseFlow.md)にあります。

## 引数

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

`animation/movement.py` の `MoveAlongPath(Animation)` を継承します。オブジェクトを**別のVMobjectのパスに沿って比例的に**進めます（各フレームで `path.point_from_proportion(rate_func(alpha))` を取得して `move_to` します）。これは「点が軌跡をなぞる」や「オブジェクトが曲線に沿って移動する」といった場合の標準的な答えです。

注意: 位置のみを移動し、向きは変えません。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 移動されるオブジェクト |
| `path` | `VMobject` | — | パス。**受け付ける**のはベクトルオブジェクトのみです: `Line`、`Arc`、`Circle`、カスタム `VMobject`… |
| `suspend_mobject_updating` | `bool` | `False` | アップデータを停止するかどうか（パスにアップデータが必要な場合は `False` のままにしてください。アップデータがないパスでは `True`/`False` は同じに見えます） |
| `**kwargs` | `Any` | — | `Animation` 共通の引数（`run_time`、`rate_func`、`lag_ratio`…） |

> **戻り値**: `Animation`（`play` に渡して再生します）。

#### サンプル: オレンジの点が描かれた円形パスを1周する

灰色の円形パスが先に描かれ（軌跡が見えるようになります）、オレンジの点が一定の速度でそのパスを1周します。

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # 灰色の円形パス
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # 開始点にあるオレンジの点
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # ラベルと点をフェードイン
        win.play(Create(path, run_time=1.5, rate_func=linear))   # パスを描く（軌跡が見えるように）
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # 引数 "path / run_time / rate_func"
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず `Create` で灰色の円形パス自体を描き、次に `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)` が各フレームで `path.point_from_proportion(alpha)` を取得してオレンジの点を軌跡上へ移動させます。位置のみが動き、向きは変わりません。`rate_func=linear` により1周が均等になります。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> 注意:
>
> - `rate_func` がパスに沿った速度曲線を直接決めます: `linear` は一定速度、`smooth` は両端で遅く中央で速くなります。
> - パスの形状を変えると、次にサンプリングされる点もそれに応じて変わるため、パスは可視化された軌跡線として意味を持ちます。

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

`animation/movement.py` の `Homotopy(Animation)` を継承します。渡した関数 `(x, y, z, t) -> (x', y', z')` によって**形状全体を点ごとに再写像**します。`t` は0から1まで進みます。

「ブロックが波に押し込まれる」や「スライムが流れる」といった全身の連続的な変形を生み出せます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | 古い座標と時刻を入力し、新しい座標を出力します。**受け付ける**のは任意の4引数関数です（例: `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`） |
| `mobject` | `Mobject` | — | 変形されるオブジェクト（開始状態のコピーから各フレームで再計算されます） |
| `run_time` | `float` | `3` | 継続時間（秒） |
| `apply_function_kwargs` | `dict \| None` | `None` | `Mobject.apply_function` に転送される引数（例: `about_point` / `about_edge`）。すでに受け付けて転送されます（2026-10-16完了、テスト `tests/test_gap_transform_motion.py`）: 不正なキーは構築時に `TypeError` を送出します。渡さない場合の動作は以前とビット単位で同一です |
| `**kwargs` | `Any` | — | `Animation` 共通の引数（`rate_func`…） |

> **戻り値**: `Animation`（`play` に渡して再生します）。

#### サンプル: 長方形が点ごとに波状の帯へ再写像される

黄色い長方形が2秒間にわたって `wave(x, y, z, t)` によってフレームごとに再写像され、うねる波状の帯になります。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # 黄色い長方形
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # ラベルと長方形をフェードイン

        def wave(x, y, z, t):   # 引数 "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # 引数 "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)` が長方形の各頂点を2秒間にわたってフレームごとに `wave(x, y, z, t)` で再写像します。`x` と時間に依存する正弦波が `y` に加わるため、長方形は前後にうねる波状の帯になります。

`t` は0から1まで進み、関数は残留変位を残さないため、最後には元の形に戻ります。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> 注意: `Homotopy` は各フレームを**開始状態のコピー**から再計算するため、終了時に「中間状態で止まる」ことは期待しないでください。スムーズ化されたバージョン（毎フレーム `make_smooth()` を呼ぶ）については、[残りのホモトピークラス](02b-残りのホモトピークラス-Smoothed-Complex-PhaseFlow.md) の `SmoothedVectorizedHomotopy` を参照してください。

---

関連: [回転アニメーション: Rotate と Rotating](01-回転アニメーション-Rotate-と-Rotating.md) · [残りのホモトピークラス: Smoothed / Complex / PhaseFlow](02b-残りのホモトピークラス-Smoothed-Complex-PhaseFlow.md) · [アップデータアニメーションとアップデータツール：UpdateFromFunc とその仲間たち](../Updaterアニメーション/01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち.md)
