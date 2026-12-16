# 数値アニメーション: ChangingDecimal / ChangeDecimalToValue

`DecimalNumber` の表示値を変化させる2つのアニメーションクラス — 1つは任意の関数から値を取得し、もう1つは現在値から目標値へ線形にジャンプします。

## 引数

### `ChangingDecimal`

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

指定された関数 `f(alpha) -> value` に従って `DecimalNumber` が表示する数値を連続的に変化させます（各フレームで `set_value(f(rate_func(alpha)))`）。これにより任意の時間-値マッピングが可能です。`DecimalNumber` 以外の入力は `TypeError` を発生させます。**継承**: `ChangingDecimal(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | アニメーション対象の数値オブジェクト（`DecimalNumber` である必要があります） |
| `number_update_func` | `Callable[[float], float]` | — | 進捗 `alpha` を受け取り、表示する値を返します |
| `suspend_mobject_updating` | `bool` | `False` | updater を一時停止するかどうか（既定では停止しないため、`ValueTracker` と共存できます） |
| `**kwargs` | `…` | — | `Animation` の共通引数（`run_time`、`rate_func`、…） |

> **戻り値**: `ChangingDecimal` インスタンス。

ワンライナー:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue`

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**`DecimalNumber` を現在値から目標値へ線形補間します**（内部的には `lambda a: interpolate(start, target, a)`）。これは「カウンターが X にジャンプする」最も一般的なイディオムです。**継承**: `ChangeDecimalToValue(ChangingDecimal)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | アニメーション対象の数値オブジェクト |
| `target_number` | `int` | — | 目標値。ソースでは `int` と注釈されていますが、実際には `interpolate` を通るため、float を渡しても同様に動作します |
| `**kwargs` | `…` | — | `ChangingDecimal` の `suspend_mobject_updating=False` と `Animation` の共通引数（例: `run_time=3`） |

> **戻り値**: `ChangeDecimalToValue` インスタンス。

ワンライナー:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> ヒント: **長期間にわたって**値を表示する **`ValueTracker` を追跡**するには、updater の方が適切です: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — これがこのページのクリップの3番目のセグメントに相当します。
>
> この節では上記2つのクラスのみを扱います。RTM は `TextDecimalNumber` もエクスポートしています（既にサポートされており、`real_time_manim.animations.text` にあります）が、マニュアルはそのシグネチャを文書化していないため、このページでは触れません。

#### サンプル: ChangingDecimal / ChangeDecimalToValue / ValueTracker 追跡

このページのクリップは、ChangingDecimal → ChangeDecimalToValue → ValueTracker+updater の順に、それぞれ1セグメントずつ、画面に各引数をラベル表示して実演します。

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  ファイル末尾の __main__ で使用される


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w=1280 / h=720 / hidden=True
        win.scene = self                          # 引数 win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   # タイトルは ASCII のみ使用: 両エンジンでフォントフォールバックが安定
        win.play(Write(title), run_time=1.5)

        # —— ステップ1: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # 引数 decimal_mob ✓ (DecimalNumber である必要があります)
                lambda a: 5 * a,                      # 引数 number_update_func ✓: f(alpha) -> value
                suspend_mobject_updating=False,       # 引数 suspend_mobject_updating=False ✓ (ValueTracker と共存可能)
                run_time=3.7,                         # 引数 **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # 引数 **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— ステップ2: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # 引数 decimal_mob ✓
                10,                                   # 引数 target_number=10 ✓ (ソースでは int と注釈されていますが、float でも同様に動作します)
                run_time=3.7,                         # 引数 **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # 引数 **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # 引数 **kwargs: ChangingDecimal から継承 ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— ステップ3: ページの「ヒント」— 長期的な追跡には ValueTracker + updater を使用 ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 3つのセグメントはすべて「数値の変化」です。

- セグメント1: 青い `DecimalNumber` は `ChangingDecimal` と `lambda a: 5 * a` を使用して、0.00 から 5.00 まで均一に上昇します（`rate_func=linear`、2.4秒）。
- セグメント2: 赤い数値は `ChangeDecimalToValue` を使用して、現在値から 10.00 へまっすぐジャンプします。
- セグメント3: 長期的な追跡イディオムを実演します — `ValueTracker` が 0 から 7.5 へ動かされ、`num.add_updater(...)` により緑の数値が毎フレームその値を読み取ります（終了時に `clear_updaters()` でバインディングを解除します）。

最初の2つのセグメントは「ワンショット」アニメーションで、3つ目は「バインディング」です。これがこのページで最も役立つ教訓です。

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> 注意:
>
> - `ChangingDecimal`/`ChangeDecimalToValue` は `DecimalNumber` のみを受け付けます。別の型を渡すと `TypeError` が発生します。
> - これらは**ワンショット**アニメーションです。終了すると数値は終点で停止します。追跡し続けることは期待しないでください。
> - 「常に何らかの量に追従する数値」には、3番目のセグメントの `add_updater` イディオムを使用し、バインディング解除前に `clear_updaters()` を呼ぶことを忘れないでください。そうしないと、後続の `FadeOut` などの操作が updater によって古い値に引き戻される可能性があります。

関連: [Updater アニメーション](../Updaterアニメーション/01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち.md) · [書き込みと消去](01-一文字ずつの書き込みと消去-AddTextLetterByLetter-と関連クラス.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-アニメーション可能な数値.md)
