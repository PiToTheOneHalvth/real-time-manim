# アップデータユーティリティ（モジュールレベル）

`manim.animation.updaters` が提供するモジュールレベルの便利関数：一行で再描画、一定の移動/回転、そしてアニメーションをアップデータに変換します。

## 引数

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | 引数なしの呼び出し可能オブジェクト | — | 新しい `Mobject` を返すファクトリ関数 |

> **戻り値**: アップデータがすでに取り付けられた `Mobject`（つまり `func()` の最初の結果）。そのまま `self.add(...)` します。`ValueTracker` に「現在の値に依存する図形」を駆動させる標準的な方法です。各フレームでファクトリが再実行され、その結果が `become` されます。

#### サンプル：トラック上のドット

`ValueTracker` がトラックに沿って移動し、`always_redraw` が毎フレーム現在値からドットを再描画します。ドットの位置は数値をリアルタイムで追従します。

```python
from real_time_manim import Scene, Line, Dot, ValueTracker, \
    RED, GREY, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import always_redraw

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        alpha = ValueTracker(0.0)   #値トラッカー
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   #トラックの一部
        self.add(track)   #シーンに追加
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   #毎フレーム現在値からドットを再描画
        self.add(bead)   #シーンに追加（戻り値はアップデータが取り付けられたオブジェクト）
        win.play(alpha.animate.set_value(6.0), run_time=1.0)   #トラッカーを駆動：ドットはトラックに沿って一定速度で移動
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：灰色のトラックは `x=-3` から `x=+3` まで伸びています。`ValueTracker` が 0 から 6 までアニメーションする間、`always_redraw(lambda: Dot(...))` は**毎フレーム**真新しいドットを構築し、その位置は `alpha.get_value()` から計算されて古いドットに `become` されます。

その効果は、赤いドットがトラックに沿って滑らかに移動することです。数値が変化し、図形はその場で常に計算されて描画されます。これは「変化する値に依存する図形」の標準的な姿勢です。

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> 注意：ファクトリ関数は**新しいオブジェクト**を返し、毎フレーム実行されるため、重い処理（毎回 `Text` を構築するなど）は行わないでください。
>
> `always_redraw` からのオブジェクトは `play` アニメーション（`TransformFromCopy` など）にも直接渡せます。内部的には単に `add_updater` + `become` です。

### always / f_always（モジュールレベル関数）

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `method` | バインドされたメソッド | — | `Mobject` インスタンスのメソッドである必要があり、そうでない場合はアサーションが失敗します |
| `*args` | 任意 | — | 固定パラメータ。取り付け時に一度だけ評価されます（`always` のみ） |
| `*arg_generators` | 引数なしの呼び出し可能オブジェクト | — | 毎フレーム一度呼び出され、その後ターゲットメソッドに渡される引数ジェネレータ（`f_always` のみ） |

> **戻り値**: メソッドが属する `Mobject`。`Mobject.always` プロパティと同じ名前ですが**別物**です。`always` のパラメータは取り付け時に一度評価され、`f_always` のパラメータは毎フレーム評価されます。これが両者の唯一の違いです。

#### サンプル：各行に追従するラベル

`always(tag.next_to, sq, UP, ...)` は黄色いラベルを四角形の上に永続的に保ち、`f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)` は引数ジェネレータを使って緑のラベルを下に保ちます。

```python
from real_time_manim import Scene, Square, Text, \
    BLUE, YELLOW, GREEN, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import always, f_always

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   #青い四角形
        self.add(sq)   #シーンに追加
        tag = Text("always", font_size=24, color=YELLOW)   #上のラベル
        always(tag.next_to, sq, UP, buff=0.3)   #always：パラメータは取り付け時に一度評価（参照は機能し続ける）
        self.add(tag)   #シーンに追加
        tag2 = Text("f_always", font_size=24, color=GREEN)   #下のラベル
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   #f_always：引数ジェネレータは毎フレーム再評価
        self.add(tag2)   #シーンに追加
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=0.8)   #上下のラベルがずっと追従
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：青い四角形の上の黄色いラベルは `always(tag.next_to, sq, UP, buff=0.3)` で取り付けられています。パラメータ `sq` は参照なので、取り付け時に一度評価すれば十分です（その位置は毎回の実行で新たに読み取られます）。

下の緑のラベルは `f_always` を使用し、参照を `lambda: sq`、方向を `lambda: DOWN` として渡しています。これらは各フレームで一度呼び出されてから渡されます。

四角形が右に移動する 0.8 秒間、2 つのラベルは常に上下に追従します。日常的にはどちらでも機能しますが、「毎フレーム異なる参照/方向」が必要な場合には `f_always` しかできません。

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> 注意：
>
> - `always` が受け取るのは**バインドされたメソッド**（`tag.next_to` であり、`Tag.next_to` ではない）でなければなりません。間違って渡すと `assert_is_mobject_method` が `AssertionError` を発生させます。
> - パラメータは取り付け時の値を保持します。変化する値には `f_always` を使用してください。
> - これと `Mobject.always` プロパティ（[Updaters](08-Updaters.md) 参照）は、ほぼ同じ動作をする別々の実装です。

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 移動/回転されるオブジェクト |
| `direction` | ベクトル | `RIGHT` | 移動の方向（正規化されるため、大きさは関係ありません） |
| `rate` | `float` | `0.1` / `20 * DEGREES` | 1秒あたりの移動距離 / 1秒あたりの回転角 |
| `**kwargs` | `Any` | — | `always_rotate` のみ：`Mobject.rotate` に渡されます（例：`about_point=`） |

> **戻り値**: そのオブジェクト。それぞれ時間ベースのアップデータを取り付けます。オブジェクトは**知らないうちに**一定速度で移動/回転し、`play` されずにシーン時間とともに進みます。停止するには `clear_updaters()` を使用します。サンプルでは `assert_is_mobject_method`（渡されたものがバインドされた `Mobject` メソッドであることを確認する引数チェックヘルパー。`None` を返します）も示しています。

#### サンプル：同時に移動と回転

緑の三角形に `always_shift`（毎秒右へ1移動）と `always_rotate`（毎秒90°回転）の両方を取り付け、1.2秒間同時に移動・回転させ、`clear_updaters()` で両方を一緒に停止します。

```python
from real_time_manim import Scene, Triangle, \
    GREEN, UP, DOWN, LEFT, RIGHT, PI
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import always_shift, always_rotate, assert_is_mobject_method

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   #緑の三角形
        self.add(tri)   #シーンに追加
        assert_is_mobject_method(tri.shift)   #引数チェックヘルパー：Mobjectのバインドされたメソッドであることを確認（Noneを返す）
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   #右への一定移動：毎秒1.0単位
        always_rotate(tri, rate=PI / 2)   #一定の自転：毎秒90°
        win.play(Wait(1.2))   #同時に移動と回転
        tri.clear_updaters()   #両方のアップデータを一緒に停止
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：塗りつぶされた緑の三角形に `always_shift(direction=RIGHT, rate=1.0)` と `always_rotate(rate=PI / 2)` を取り付けます。2つの**独立した**時間ベースのアップデータが同時にそれを駆動し、1.2秒の `Wait` の間に右へ1.2単位移動しながら時計回りに約108°回転します。

`play` もアニメーションクラスもありません。すべてが各フレームのレンダーループによって駆動されます。`clear_updaters()` が両方を停止します。`assert_is_mobject_method(tri.shift)` はこれらの関数が内部で使用する引数チェックを示しています（`None` を返します）。

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> 注意：複数の `always_*` 呼び出しは積み重なります（それぞれが独自のアップデータです）。`always_rotate` はデフォルトで自身の中心を中心に回転します。別の場所を中心に回転させるには `about_point=` を追加してください。
>
> 「しばらく進んで、しばらく止まる」という動作には、自分でアップデータを取り付け/解除するか、`animate` アニメーションに切り替える必要があります。

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | アップデータに変換するアニメーション（**`play` を通りません**） |
| `cycle` | `bool` | `False` | 永遠にループするかどうか（`cycle_animation` は `cycle=True` の省略形です） |
| `delay` | `float` | `0` | 開始までの遅延秒数 |

> **戻り値**: アニメーションが属する `Mobject`。`play` を通らず、シーン時間とともに自動的に進み、終了するとアップデータを削除します（`cycle=True` の場合は手動で `clear_updaters()` するまで永遠に続きます）。

#### サンプル：一回転 vs. 永遠に回転

左のブロックの `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)` は一回転後に自動停止し、右のブロックの `cycle_animation(...)` は手動で停止されるまで回転し続けます。

```python
from real_time_manim import Scene, Square, \
    BLUE, ORANGE, UP, LEFT, RIGHT, TAU, Rotate
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import turn_animation_into_updater, cycle_animation

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   #左：一回転後に終了
        self.add(sq)   #シーンに追加
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   #アニメーションをアップデータに変換：シーン時間とともに進む
        win.play(Wait(0.9))   #自動的に一回転するのを観察
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   #右：永遠にループ
        self.add(sq2)   #シーンに追加
        cycle_animation(Rotate(sq2, angle=TAU))   #cycle=Trueの省略形：永遠に回転し続ける
        win.play(Wait(0.9))   #回転し続けるのを観察
        sq2.clear_updaters()   #停止
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：2つの四角形がそれぞれ「アニメーションをアップデータに変換する」形式を1つずつ受け取ります。

左のブロックの `Rotate` アニメーションは `play` に渡され**ません**。代わりに `turn_animation_into_updater(...)` がそれをアップデータに変換します。シーン時間に合わせて自動的に回転し、一回転（`TAU`）後に自動終了します。右のブロックは `cycle_animation(...)`（つまり `cycle=True`）を使って永遠にループするため、同じ0.9秒の間に進めるところまで進み、最後に `clear_updaters()` で手動停止します。

`play` を占有したくない「バックグラウンドで回転/点滅し続ける」ような効果に適しています。

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> 注意：アニメーションオブジェクトを渡したら、**自分で `play` しないでください**（二重に駆動されます）。`cycle=True` のアニメーションは手動で停止する必要があります。
>
> `delay=` を使うと、複数のアニメーションアップデータの開始をずらすことができます。

---

関連：[Updaters](08-Updaters.md) | [Updater Animations](09-Updater-Animations.md) | [ValueTracker](10-ValueTracker.md)