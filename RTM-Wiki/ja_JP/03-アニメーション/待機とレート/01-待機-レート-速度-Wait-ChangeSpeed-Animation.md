# 待機・レート・速度: Wait / ChangeSpeed / Animation

「待機とレート」の下に分類されるクラス:

- `Wait`: 純粋な待機。
- `ChangeSpeed`: 時間の割合に応じて任意のアニメーションに速度倍率を割り当てる。
- `Animation`: 基底クラス。プレースホルダーとして直接インスタンス化される。

この3つはすべてレンダリングが計測されています（`Wait` はRTM独自の実装を使用。`ChangeSpeed` は `window/patches.py` の `_sm.prepare_animation = _patched_prepare_animation` と `_RtmAnimationAdapter` によってブリッジされます（`compat.py` には含まれない）。`Animation` はmanimの基底クラスでタイムラインを通じてレンダリングされます）。同じシーンで8つの `rate_func` を比較したものも含まれています。

## 引数

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

`Wait(Animation)` を継承します。「何もしない」アニメーションで、`run_time` 秒間の純粋な待機です。

`stop_condition` は引数なしの関数で、毎フレーム評価されます。真の値を返すと早期終了します。`frozen_frame` は静止フレームとしてレンダリングするかどうかを制御します（`None` はシーンが自動的に判断し、`False` でもアップデータは実行されます）。`Wait` を明示的に構築する必要があるのは、**`Succession`/`AnimationGroup` のタイムラインに載せる場合**のみです。

関連API: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | 待機秒数 |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 毎フレーム評価される終了条件。真になると早期終了。**`frozen_frame=True` と同時に指定すると `ValueError` が発生します**（manimと同じエラー）。RTM独自の `Wait` もこれをサポートしています。[Play と wait](../../01-シーンとカメラ/シーン/03-Play-と-wait-play-wait-ファミリー.md) を参照 |
| `frozen_frame` | `bool \| None` | `None` | フレームを凍結するかどうか。`None` は自動判断します（アップデータが全くないシーンでは凍結し、それ以外ではステップします）。`True` の間はアップデータは駆動されず、画像は凍結されます |
| `rate_func` | `Callable` | `linear` | 待機中の進行関数（通常は変更不要 — 待機中に画面上で補間されるものはないため） |
| `**kwargs` | `Any` | — | `Animation` の共通引数 |

> **戻り値**: `Animation`（`play` に渡すか、`Succession`/`AnimationGroup` のタイムラインに載せます）。

#### サンプル: 1.7秒間の `run_time` 純粋待機

青い四角形が `Wait(1.7)` で1.7秒間停止し、周囲の `FadeIn`/`FadeOut` でシーンに出入りします。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # 待機中の青い四角形
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # 待機中のヒントテキスト
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # ラベルと四角形がフェードイン
        win.play(Wait(1.7))   # 引数 "run_time": 何もせず1.7秒待機
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # グループ全体がフェードアウトして終了
        win.play(Wait(1.6))   # 1.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: ラベルがフェードインした後、`win.play(Wait(1.7))` が1.7秒間停止します — `run_time` は停止する秒数で、画像はフリーズして何も起こらず、その後グループ全体がフェードアウトして終了します。

待機前後の0.9秒のフェードインとフェードアウトで、結果が落ち着くようにしています。

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

`ChangeSpeed(Animation)` を継承し、`animation/speedmodifier.py` から来ています。RTM側では **`window/patches.py`** によって配線されています（`_sm.prepare_animation = _patched_prepare_animation` と `_RtmAnimationAdapter` がRTM独自のサブアニメーションをmanimの `ChangeSpeed` にブリッジします — **`compat.py` には含まれません**）。

**別のアニメーションに速度変更を追加する**: `run_time` の割合で与えられるノードで異なる速度倍率を指定します（`1` = 通常、`0.1` = スローモーション、`0` = 停止）。ノード間は滑らかに遷移します。内部的にはサブアニメーションの `rate_func` を書き換え、新しいタイムライン上で合計時間を再計算します。

`affects_speed_updaters=True` の `ChangeSpeed` は一度に1つしか再生できません。そうでない場合は `AssertionError` になります。

静的メソッド `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: このメソッドで追加されたアップデータのみが速度変更に応答します（関数シグネチャが `dt` を受け取る場合、速度変更された `dt` が渡されます）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | 速度変更されるアニメーション（`AnimationGroup` はサブアニメーションごとに処理され、そのまま再構築されます） |
| `speedinfo` | `dict[float, float]` | — | `{時間の割合: 速度倍率}`。例: `{0.3:1, 0.6:0.1, 1:1}`。欠落した `0` は `1` で、欠落した `1` は最後の倍率で埋められます |
| `rate_func` | `Callable \| None` | `None` | ラップされるアニメーションのレート関数を上書きします（`None` は元の関数を使用） |
| `affects_speed_updaters` | `bool` | `True` | `ChangeSpeed.add_updater` で追加されたアップデータも速度変更に追従するかどうか |
| `**kwargs` | `Any` | — | `Animation` の共通引数（`run_time` は新しいタイムライン上で内部的に計算されます） |

> **戻り値**: `Animation`（`play` に渡します）。

#### サンプル: 割合による speedinfo、衝突する2つのドット

2つのドットがそれぞれ1秒の平行移動を実行し（`AnimationGroup` が同時に開始）、`ChangeSpeed` でラップして進行割合ごとにペースを変えます: 最初の30%は通常速度、中間は0.25倍のスローモーション、最後は2倍の早送り。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行のシグネチャラベル
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # ラベルと2つの衝突するドットがフェードイン
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # 引数 "speedinfo": 最初の30%は通常速度、中間は0.25倍、最後は2倍
            rate_func=linear,                      # 引数 "rate_func"
            affects_speed_updaters=True))          # 引数 "affects_speed_updaters"
        win.play(Wait(1.6))   # 1.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 赤と青のドットが互いに向かって平行移動し、`speedinfo={0.3: 1, 0.5: 0.25, 1: 2}` が進行割合に応じてペースを変えます — 最初の30%は通常速度、30%から50%は0.25倍のスローモーション（目に見える一時停止）、その後50%以降は2倍の早送りで終了します。

`rate_func=linear` により各セグメント内では速度が一定に保たれ、イージングはありません。

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### サンプル: add_updater で取り付けたアップデータが速度変更に追従する

黄色いドットの変位はアニメーションとして再生されるのではなく、`ChangeSpeed.add_updater` で取り付けられたアップデータによって `dt` に応じて累積されます。`ChangeSpeed(Wait(2.5), ...)` でラップすることで、**アップデータまでもが速度変更に追従します** — 中間の0.15倍セグメント中は黄色いドットがほぼ停止します。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行のシグネチャラベル
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # ラベルとトラックがフェードイン
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # 引数 "ChangeSpeed.add_updater": 速度変更対応アップデータを取り付ける
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # 引数 "speedinfo": 中間で0.15倍のスローモーション
                             affects_speed_updaters=True))
        m.clear_updaters()   # アップデータを取り外す
        win.play(Wait(1.6))   # 1.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 黄色いドットの変位は `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))` で取り付けられたアップデータによって `dt` に応じて累積され、`ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})` でラップされます — 最初の30%は通常速度で滑走し、中間で0.15倍にほぼ停止し、その後再び通常速度に戻って終了します。

再生後、`clear_updaters` で取り外します。

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> 注意:
>
> - `ChangeSpeed.speedinfo` のキーは**進行割合**（0〜1）であり、秒数ではありません。
> - `affects_speed_updaters=True` は一度に1つしか再生できません。複数重ねると `AssertionError` が発生します。
> - 自分のアップデータが速度変更に応答するには、`ChangeSpeed.add_updater` で取り付ける必要があります。通常の `add_updater` の `dt` は速度変更の影響を受けません。

### `Animation`（基底クラスを直接使用する場合）

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

すべてのアニメーションの基底クラスで、`animation/animation.py` から来ています。直接インスタンス化すると「**`run_time` 秒間を何も変更せずに占有します**」（毎フレーム mobject を自分自身に補間します）。通常 `Succession`/`LaggedStartMap` のプレースホルダーとして使用されます。

カスタムアニメーションの出発点でもあります: サブクラス化して `interpolate_mobject()` をオーバーライドすることで独自のアニメーションを書けます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 作用するオブジェクト |
| `lag_ratio` | `float` | `0.0` | 他のアニメーションと組み合わせたときのスタッガー比 |
| `run_time` | `float` | `1.0` | 持続時間（秒） |
| `rate_func` | `Callable` | `smooth` | 進行関数 |
| `reverse_rate_function` | `bool` | `False` | 進行関数を反転するかどうか |
| `name` | `str \| None` | `None` | アニメーション名 |
| `remover` | `bool` | `False` | 終了時にシーンから削除するかどうか |
| `suspend_mobject_updating` | `bool` | `True` | 再生中にそのmobject自身のアップデータを一時停止するかどうか |
| `introducer` | `bool` | `False` | 再生前にシーンに追加するかどうか |
| `use_override` | `bool` | `True` | `override_animation` の書き換えを使用するかどうか |

> **戻り値**: `Animation`。裸の `Animation` は画面を変更しません。`name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function` は目に見える効果がありません（「実証不可能」を参照）。

#### サンプル: 基底クラスのプレースホルダーとして2.0秒

裸の `Animation` は何も変更せずに2.0秒を占有します — 緑の四角形は全く動かず、まさにタイムライン上のプレースホルダーとして使われる方法です。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # プレースホルダーとして静止する緑の四角形
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # ラベルと四角形がフェードイン
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # 引数 "mobject" / "run_time" / "rate_func": 2.0秒を占有
        win.play(Wait(1.6))   # 1.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `Animation(sq, run_time=2.0, rate_func=linear)` は毎フレーム緑の四角形を自分自身に補間します — 画面には何も起こらず、タイムラインは実際に2.0秒経過します。

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## レート関数一覧

`rate_func` はすべてのアニメーションに共通の引数です（構文と既定値については [共通引数](../共通/01-アニメーションのライフサイクルと共通コンストラクタ引数.md) を参照）。

同じ平行移動アニメーションを、最もよく使われる8つのレート関数と一度に比較します: 最初に4つのスムージング/インパルス系が実行され、その後ドットをリセットして4つの往復/オーバーシュート系が実行されます。

#### サンプル: 同じ平行移動アニメーション × 8つのレート関数

4つの色付きドットが同じ `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)` を実行し、`rate_func` のみを変更します: 最初のバッチは `linear` / `smooth` / `rush_into` / `rush_from`、リセット後の2番目のバッチは `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle` です。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # 4つのトラックが所定の位置に
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # 引数 "rate_func" x4: 同時に実行して位置を引き離す
        win.play(Wait(0.9))   # 結果を見るために一時停止
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # ラベルを入れ替える
        for d in dots1:   # アニメーションなしでスタート地点に戻す: 属性を直接変更
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 2番目のバッチのシグネチャラベル
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # 2番目のバッチのラベルがフェードイン
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # 引数 "rate_func" x4: 往復 / 減衰 / スクイッシュ / ウィグル
        win.play(Wait(1.6))   # 1.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 4つの色付きドットが4つのトラック上で**同じ**平行移動アニメーションを実行し、`rate_func` のみを変更して同時に開始するため、位置がすぐに引き離されます:

- `linear` は中間で一定速度。
- `smooth` は両端で遅い。
- `rush_into` は入りが遅く、出が速い。
- `rush_from` は入りが速く、出が遅い。

その後、同じドットをアニメーションなしでスタート地点に戻し、2番目のバッチを実行します:

- `there_and_back` はスタート地点に戻る。
- `exponential_decay` は一気に終点まで飛ぶ。
- `squish_rate_func(linear, .35, .65)` は中間で速く、両端で遅い。
- `wiggle` はオーバーシュートを伴って前後に揺れる。

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> 注意:
>
> - `squish_rate_func(linear, 0.35, 0.65)` は「呼び出しが関数を返す」イディオムです — 最初に呼び出してラップされた関数を取得し、それを渡します。
> - `rate_func` は**変位を持つアニメーション**向けです。`Wait` に使用しても目に見える効果はありません。

---

関連: [play と wait の引数](../共通/02-Scene.play-wait-pause-wait_until-の引数.md) · [Succession](../合成/02-Succession-逐次再生.md) · [アップデータアニメーション](../Updaterアニメーション/01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち.md)
