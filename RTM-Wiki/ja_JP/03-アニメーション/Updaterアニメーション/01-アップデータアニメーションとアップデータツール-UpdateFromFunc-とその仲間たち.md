# アップデータアニメーションとアップデータツール：UpdateFromFunc とその仲間たち

3つのアニメーションクラスはすべて、再生中にフレームごとのコールバックでオブジェクトの状態を駆動します。

これらは manim 自身の `animation/updaters/update.py` に由来します。RTM の `vulkan_bind` エクスポートリストには含まれていませんが、RTM のレンダーフックが通常どおり引き継ぎます。レンダリングと検証済みで、2つのエンジンはフレームごとに一致します。

12.1 のアップデータユーティリティ関数と自動的に変化するオブジェクトについては、[01b-アップデータユーティリティ関数と自動変化オブジェクト](01b-Updater-ユーティリティ関数と自動変化オブジェクト-12.1-changing.py.md) を参照してください。

## 引数

### `UpdateFromFunc` 

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

再生中、**毎フレーム `update_function(mobject)` を呼び出して**オブジェクトの状態を駆動します。「あるオブジェクトの状態が移動中の別のオブジェクトに依存する」場合（例えば、移動する2つの点を常に結ぶ線）に適しています。その `rate_func` は関数に渡されません。何をするかは関数自体に依存します。**継承** `UpdateFromFunc(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 駆動されるオブジェクト |
| `update_function` | `Callable[[Mobject], Any]` | — | 毎フレーム呼び出されます。引数はその mobject です。 |
| `suspend_mobject_updating` | `bool` | `False` | 独自のアップデータを一時停止するかどうか（**`False` のままにして**、このアニメーションと共存できるようにする） |
| `**kwargs` | … | — | 共通の `Animation` パラメータ（`run_time` は明示的に指定する必要があります。指定しないと1秒後に呼び出しが停止します） |

> **戻り値**: `UpdateFromFunc` インスタンス。

Quick start:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc` 

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

上記と同様ですが、コールバックは追加の**進捗引数**を受け取ります：`update_function(mobject, rate_func(alpha))`。`alpha` は単調に0から1へ進み、「進捗に応じてある状態へ補間する」場合に適しています。**継承** `UpdateFromAlphaFunc(UpdateFromFunc)` — **独自の `__init__` を持ちません**。補間の方法のみをオーバーライドします。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 駆動されるオブジェクト |
| `update_function` | `Callable[[Mobject, float], Any]` | — | 2番目の引数は `rate_func` 処理後の進捗です |
| `suspend_mobject_updating` | `bool` | `False` | 組み込みアップデータを一時停止するかどうか |
| `**kwargs` | … | — | 共通の `Animation` パラメータ |

> **戻り値**: `UpdateFromAlphaFunc` インスタンス。

Quick start:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo` 

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

再生中、`mobject` と `tracked_mobject` の間の**開始時の相対変位**を維持します。後者が動くと前者が追従します。docstring はありません。ソースからコンパイルされます。**継承** `MaintainPositionRelativeTo(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 追従する側 |
| `tracked_mobject` | `Mobject` | — | 追跡される側 |
| `**kwargs` | … | — | 共通の `Animation` パラメータ |

> **戻り値**: `MaintainPositionRelativeTo` インスタンス。

Quick start:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### サンプル：UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo を項目別に

このページの完成クリップは、UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo の順に各セグメントを1つずつ示し、すべてのパラメータが画面にラベル付けされています。

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  __main__ によってファイル末尾で使用される


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # パラメータ w=1280 / h=720 / hidden=True
        win.scene = self                          # パラメータ win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   # タイトルは ASCII のみを使用：2エンジンのフォントフォールバックがより安定
        win.play(Write(title), run_time=1.5)

        # —— ステップ1: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # パラメータ mobject=dot + 毎フレーム label を駆動
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # パラメータ mobject ✓
                lambda l: l.next_to(dot, UP),        # パラメータ update_function ✓（毎フレーム呼び出される）
                suspend_mobject_updating=False,      # パラメータ suspend_mobject_updating=False ✓
                run_time=3.7,                        # パラメータ **kwargs: run_time=2.4 ✓（明示的に指定する必要がある）
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— ステップ2: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # パラメータ mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # パラメータ update_function ✓（追加の進捗引数を1つ受け取る）
                suspend_mobject_updating=False,       # パラメータ suspend_mobject_updating=False ✓
                run_time=3.2,                         # パラメータ **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— ステップ3: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # パラメータ mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # パラメータ mobject（追従する方）✓
                a,                                   # パラメータ tracked_mobject（追跡される方）✓
                run_time=3.4,                        # パラメータ **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作：3つのセグメントはすべて「フレームごとのコールバック」です。

- セグメント1：赤い点が左から右へ7ユニット移動し、`UpdateFromFunc` が「hi」ラベルを毎フレーム `next_to(dot, UP)` を再実行させて点に張り付かせます — コールバックはオブジェクトのみを受け取り、何をするかはそれ次第です。
- セグメント2：緑の四角形が `UpdateFromAlphaFunc` を使用して、進行度 `a` によって塗りを赤に変えます（`opacity=a` で透明から不透明へフェードインします）。
- セグメント3：緑の点が動き、紫の点が `MaintainPositionRelativeTo` でそれに追従し、初期の相対変位を維持します。

3つのコールバックはすべて `suspend_mobject_updating=False` を使用し、オブジェクトの組み込みアップデータと共存します。

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> 注意:
>
> - `UpdateFromFunc` の `run_time` は**明示的に指定する必要があります**。指定しないと、内部デフォルトの1秒でコールバックの呼び出しが停止し、オブジェクトが途中で止まります。
> - `suspend_mobject_updating` を `False` に保ちます。`True` を渡すとオブジェクト自身のアップデータも一時停止され、「フレームごとの駆動」が壊れます。
> - `UpdateFromAlphaFunc` のコールバックは追加の進捗引数を1つ受け取ります（既に `rate_func` で処理済み）。シグネチャが間違っていると最初のフレームでスローされます。

関連: [アップデータユーティリティ関数と自動変化オブジェクト](01b-Updater-ユーティリティ関数と自動変化オブジェクト-12.1-changing.py.md) · [アップデータ（Mobject メソッド）](../../02-Mobject/08-Updaters-Mobject-のメソッド.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-アニメーション可能な数値.md)
