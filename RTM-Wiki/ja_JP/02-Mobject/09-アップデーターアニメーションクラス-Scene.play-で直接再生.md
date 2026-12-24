# アップデータアニメーションクラス（`Scene.play` で直接再生）

`Scene.play` に渡せる3つのアップデータアニメーション：始まりと終わりを持つコールバック形式のアニメーション。

## 引数

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 駆動されるオブジェクト（アニメーション中にシーンに表示されます） |
| `update_function` | `Callable[[Mobject], Any]` | — | 毎フレーム `mobject` を受け取る関数 `f(mob)` |
| `suspend_mobject_updating` | `bool` | `False` | アニメーション中にオブジェクトの**既存**のアップデータを一時停止するかどうか |
| `**kwargs` | `Any` | — | `Animation` にそのまま渡されます（`run_time=`、`rate_func=`、…） |

> **戻り値**: `Animation`。`play` の**全期間**にわたって `update_function(mobject)` を繰り返し呼び出します。`add_updater` との違い：これは**有限のアニメーション**であり（`run_time` が終了すると停止します）、アップデータは永続的にマウントされたままです。

#### サンプル：ドットに追従する読み出し表示

黄色いドットが画面を横切ります。2番目の `play` ではドットが戻り、`UpdateFromFunc(lab, follow)` がラベルを**ドットの真上**に保ち、リアルタイムでx座標を表示します。コールバックはアニメーションが終了するとすぐに停止します。

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # 「self」という名前のmanimシーンを「win」というRTMウィンドウにバインド
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # 黄色いドット
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # 読み出しラベル
        lab.to_edge(UP, buff=0.5)   # 最初に上部に配置
        self.add(dot, lab)   # シーンに追加

        def follow(m):   # アニメーション中毎フレーム呼び出される：ラベルをドットの上に固定し、ドットのx座標を表示
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 2.5s

        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：まず黄色いドットが単独で画面を横切ります（ラベルはまだ上部に固定され、動きません）。

2番目の `play` は2つのアニメーションを同時に実行します。ドットが戻る間に、`UpdateFromFunc(lab, follow)` が**1.2秒間全体にわたって**毎フレーム `follow` を呼び出し、ラベルをドットの上に移動させ、x座標を表示します（数値がリアルタイムでスクロールします）。

`run_time` が終了するとコールバックは自動的に停止し、ラベルは最後のフレームで残された場所に留まります。

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> 注意: `add_updater` との使い分け — 「永遠に追従」する場合はアップデータを使用し、「1つのアニメーション中のみ追従」する場合は `UpdateFromFunc` を使用します。
>
> 駆動されるオブジェクトは自動的にシーンに追加されます（最初に `add` する必要はありません）。`suspend_mobject_updating=True` はコールバック中に自身のアップデータを抑制し、競合しないようにします。

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 駆動されるオブジェクト |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | シグネチャは `func(mobject, alpha)` で、`alpha` は `rate_func` 後の0→1の進捗 |
| `suspend_mobject_updating` | `bool` | `False` | アニメーション中にオブジェクトの既存のアップデータを一時停止するかどうか |
| `**kwargs` | `Any` | — | `Animation` にそのまま渡されます |

> **戻り値**: `Animation`。`UpdateFromFunc` のサブクラスで、**進捗に正確に補間**するカスタムアニメーション用です。コールバックは追加の `alpha` を受け取るため、色のグラデーションや位置マッピングなどの**決定的**な変換を行うことができます。

#### サンプル：進捗による補間

青い四角が中心から右へ1秒かけて移動し、その色は `alpha` によって青から赤へ補間されます。進捗自体は `alpha` 引数から来ており、毎フレーム確定した値です。

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # 「self」という名前のmanimシーンを「win」というRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # 青い四角
        self.add(sq)   # シーンに追加
        start = sq.get_center().copy()   # 開始点を記憶

        def morph(m, alpha):   # 進捗で補間：色 青→赤、右へ移動
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # rate_funcの後、alphaは0→1
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：四角の `morph(m, alpha)` が受け取る `alpha` は**`rate_func` 後の進捗**（デフォルトではイーズインアウト、0→1）です。色は `interpolate_color(BLUE, RED, alpha)` で線形に補間され、位置は `start + alpha * RIGHT * 3.0` で線形にマッピングされます。

1秒間のアニメーション中、両者は厳密に同期します：半分の時点で色はちょうど紫への中間になります。これは「1つのコールバックから複数の属性を駆動する」ための最短ルートです。

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> 注意:
>
> - `alpha` は既に `rate_func` を通過しています。一定速度にするには `rate_func=linear` を渡します。
> - コールバックが行うことは**アルファの純粋関数でなければなりません**（同じアルファは同じ状態を与える）。そうでないと、再生が繰り返しフレーム間でジャンプします。
> - 増分的な変換（毎フレーム5°回転など）は `UpdateFromFunc` + `dt` またはアップデータを使用すべきです。

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 相対位置が維持されるオブジェクト |
| `tracked_mobject` | `Mobject` | — | 追跡される参照オブジェクト |
| `**kwargs` | `Any` | — | `Animation` にそのまま渡されます |

> **戻り値**: `Animation`。アニメーション中に `mobject` の位置を `tracked_mobject` に対して相対的に維持します（初期オフセットが記録され、毎フレーム追従します）。

#### サンプル：衛星とその参照

小さな紫の円が最初に緑の四角の上にあります。四角を右にシフトするのと一緒に `MaintainPositionRelativeTo(sat, ref)` を再生すると、オフセットが維持され、円は衛星のように一緒に移動します。

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # 「self」という名前のmanimシーンを「win」というRTMウィンドウにバインド
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # 参照四角
        sat = Circle(color=PURPLE, radius=0.35)   # 衛星
        sat.next_to(ref, UP, buff=0.25)   # 最初に参照の上にスナップ：これが維持される相対位置
        self.add(ref, sat)   # シーンに追加
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # 相対位置が維持され、一緒に動く
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：紫の円は最初に `next_to` を使用して緑の四角の真上に配置されます。その初期オフセットが記憶される「相対位置」です。

同じ `play` の中で四角は右へ7単位移動し、`MaintainPositionRelativeTo(sat, ref)` が毎フレームそのオフセットに合わせて紫の円を同期させるので、衛星が四角と一緒に飛んでいるように見えます。`run_time` が終了するとバインディングは解除され、円はその場所に留まります。

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> 注意: 相対位置は**アニメーション開始時**に記録されます。再生前に位置を設定しておいてください。
>
> アニメーション終了後、バインディングは自動的に解除されます（永続的な追従ではありません）。永続的な追従には `add_updater(lambda m: m.move_to(ref.get_center() + offset))` または `always` を使用してください。

---

関連: [アップデータ](08-Updaters-Mobject-のメソッド.md) | [アップデータユーティリティ](08b-アップデータユーティリティ-モジュールレベル.md) | [ValueTracker](10-ValueTracker-アニメーション可能な数値.md)
