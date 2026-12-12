# .animate 構文

「オブジェクトに対して呼び出す任意のメソッド」を遷移アニメーションに変換するのが、ライブプレビューで最も一般的なパターンです。

## 引数

### .animate (property)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | `.animate(...)` 直後のキーワードは **`Scene.play` のパラメータではありません**。アニメーションオブジェクト構築後に `setattr` で設定されます（`run_time=`、`rate_func=`、`lag_ratio=` など）。**必ず `.animate` の直後、メソッド呼び出しの前に置く必要があります** |

> **戻り値**: `_AnimationBuilder`。`Scene.play` が最終的にアニメーションに変換します。`mob.set_fill(RED)` は即座に変化しますが、`mob.animate.set_fill(RED)` は遷移アニメーションを再生します。複数のメソッドをチェーンして**1つの**アニメーションにできます。

**よくある3つの落とし穴**

1. 同じオブジェクトは1回の `play` 内に1回しか登場できません。2つのアニメーションに分割するのではなく、`m.animate.shift(RIGHT).rotate(PI)` と書きます。
2. `.animate` は**点間の線形補間**であり、パスアニメーションではありません。パスに沿って移動したり、角度で連続回転するには `MoveAlongPath` / `Rotate` / `Rotating` を使用します。
3. `ValueTracker` の連続的な変化に追従するには、`.animate` ではなく updater を使用します。

#### サンプル: シフト、チェーン、playパラメータ、`set`

赤い正方形が単純なシフトを行い、「スケール＋回転」を1つの2ステップアニメーションとしてチェーンし、`animate(run_time=..., rate_func=there_and_back)` でplayパラメータを渡します。

オレンジの長方形が `animate` を使った `set` を示します。

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #manimウィンドウ"self"をRTMウィンドウ"win"にバインド
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #赤い正方形
        self.add(s)   #シーンに追加
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   #最もシンプルな".animate"：シフト
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   #チェーン：2ステップで1つのアニメーション
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   #".animate"直後のplayパラメータ
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   #オレンジの長方形
        self.add(rect)   #シーンに追加
        win.play(rect.animate.set(width=5.0), run_time=0.5)   #animateでのset：目標の寸法にサイズ変更
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 赤い正方形は3つのステップを踏みます。

- `animate.shift`: 最もシンプルな使い方、シフト。
- `animate.scale(1.5).rotate(PI / 6)`: スケールと回転を**まとめて**チェーンし、1つのアニメーションで両方をスムーズに実行します（2つのプレイに分割すると、先に回転してからスケールする — 見た目が全く異なります）。
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: `.animate` 直後のplayパラメータ。正方形が下に行って戻ってきます。

右側のオレンジの長方形は `rect.animate.set(width=5.0)` を示します：**目標の寸法**へのサイズ変更（係数ではなく）を行う遷移アニメーションです。

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> 注意:
>
> - `.animate(...)` の括弧内のパラメータは、アニメーションオブジェクトに `setattr` できる属性（`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function` など）**のみ受け付けます**。メソッドの引数の位置に置くとメソッドの引数になります — `animate.shift(2)` と `animate(run_time=2)` は全く別物です。
> - チェーンされたメソッドは順番に実行され、`run_time` は**チェーン全体**の合計時間です。
> - `lag_ratio=0.3` は**サブモブジェクトがない**オブジェクトには効果がありません。RTMは黙っている代わりに、明示的に `UserWarning` を発するようになりました。

### override_animate (モジュールレベルのデコレータ)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `method` | 非バインドメソッド | — | オーバーライドされるメソッド（`Mobject` サブクラスで定義される） |

> **戻り値**: デコレータ。カスタムメソッドに対して「`.animate` 経由で呼び出されたときにどのアニメーションを再生するか」を指定します。デコレートされたメソッドは `Animation` を返し、`.animate.method(...)` は「直接実行してから補間する」のではなく、それを再生します。**制限**: オーバーライドされたメソッドは同じ `.animate` 内で他のメソッドとチェーンできません。

#### サンプル: 通常呼び出しと `.animate` 呼び出し

`PulseSquare` は通常メソッド `pulse`（直接、即座にスケールする）を定義し、`@override_animate(pulse)` によって `Transform` アニメーションとペアにします。

左のブロックは直接呼び出されて即座に大きくなり、右のブロックは `.animate` 経由で呼び出されてスムーズに大きくなります。

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   #カスタムサブクラス：通常メソッドを専用アニメーションとペアにする
    def pulse(self, scale_factor):   #通常呼び出し：直接スケール（即座に）
        self.scale(scale_factor)

    @override_animate(pulse)   #".animate"呼び出し時に再生するアニメーションを"pulse"に指示
    def _pulse_animation(self, scale_factor, anim_args=None):   #元のメソッドのパラメータに加えてanim_args
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   #目標の形状
        return Transform(self, target, **anim_args)   #アニメーションを返す：スムーズにモーフィング


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #manimウィンドウ"self"をRTMウィンドウ"win"にバインド
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   #左：直接呼び出し
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   #右：animate経由で呼び出し
        self.add(ds, ds2)   #シーンに追加
        ds.pulse(1.4)   #直接呼び出し→通常メソッドを通る（即座に大きくなる）
        win.play(Wait(0.5))   #即座の変化を見る
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   #".animate"呼び出し→返されたアニメーションに置き換え（スムーズ）
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: `PulseSquare.pulse(1.4)` は通常は単なる「直接の `scale`」です — 左のブロックは直接呼び出され、1フレーム内で大きくなります。

同じクラスで、`@override_animate(pulse)` でデコレートされたメソッドが「`.animate` 呼び出し時に何を再生するか」を定義します。右のブロックの `ds2.animate.pulse(1.4)` がそれをトリガーし、`Transform`（スケール後のスナップショット）を返し、右のブロックが**スムーズに**大きくなります。1つのメソッド、2つの呼び出しスタイル、2つの動作 — これがオーバーライドのポイントです。

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> 注意:
>
> - デコレータメソッド（アンダースコアで始まる `_xxx_animation`）のシグネチャは、元のメソッドのパラメータに加えて `anim_args`（`.animate(...)` 内のplayパラメータ）です。戻り値は `Animation` である必要があります。
> - オーバーライドされたメソッドは同じ `.animate` チェーン上で他のメソッドと混在できません（エラーになるか、オーバーライドがバイパスされます）。
> - 直接呼び出しは常に元の実装を通ります。このデコレータで区別することで、両方の動作を維持できます。

### add_animation_override / animation_override_for (クラスメソッド)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | 置き換えられるアニメーションクラス（例：`FadeIn`） |
| `override_func` | callable | — | コンストラクタのパラメータを受け取り、新しいアニメーションを返す関数 |

> **戻り値**: 前者は `None`、後者は登録された関数または `None`。「このサブクラスに対するアニメーションクラスの置き換え実装」をプログラム的に登録・照会します。`@override_animate` の下層にあたります。**現在のクラスにのみ適用され**（サブクラスには継承されません）、同じアニメーションクラスを2回登録すると `MultiAnimationOverrideException` が発生します。

#### サンプル: FadeIn → FadeOut の登録

`FlashSquare` に対して「`FadeIn` が `FadeOut` になる」ことを登録します。レジストリの検索結果を出力し、`FadeIn(sq)` を再生すると実際にはフェードアウトが実行され、可視の正方形がその場で消えます。

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   #レジストリのための入れ物クラス
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #manimウィンドウ"self"をRTMウィンドウ"win"にバインド
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   #登録：FadeInがFadeOutになる
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   #検索：登録された関数を取得
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   #未登録：None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   #ティール色の正方形
        self.add(sq)   #シーンに追加
        win.play(FadeIn(sq), run_time=0.6)   #コードではFadeInだが、レジストリがFadeOutに置き換え（可視オブジェクトがその場でフェードアウト）
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 全部で3つのステップです。

- まず `FlashSquare` クラスにルールを登録します — 「このクラスが `FadeIn` に出会ったら、`FadeOut` を返す関数に置き換える」。
- `animation_override_for(FadeIn)` は登録された関数を検索し、`animation_override_for(Transform)` は何も見つからず `None` を返します。
- 次に、**すでに画面に表示されている**ティール色の正方形を `win.play(FadeIn(sq))` で再生します — レジストリが有効になり、実際には `FadeOut` が実行され、正方形はその場でフェードアウトして消えます。

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> 注意: 登録は**クラスレベル**で、**サブクラスには継承されません**。同じアニメーションクラスを2回登録すると `MultiAnimationOverrideException` が発生します（変更する前に古いものを削除してください）。
>
> このAPIは `@override_animate` よりも低レベルです — **アニメーションクラス単位**で置き換えるのに対し、`@override_animate` は**メソッド単位**で置き換えます。日常的なカスタムアニメーションには後者を優先してください。

---

関連: [コピー・派生・状態](06-コピー-派生-状態.md) | [Updater アニメーション](09-アップデーターアニメーションクラス-Scene.play-で直接再生.md)
