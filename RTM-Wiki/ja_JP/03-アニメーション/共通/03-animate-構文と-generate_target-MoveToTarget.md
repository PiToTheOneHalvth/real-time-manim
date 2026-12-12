# .animate 構文と generate_target() / MoveToTarget

`Mobject.animate` は「プロパティを変更するとアニメーションする」ための糖衣構文です。RTM の `win.play` / `AnimationGroup` / `Succession` はすべて `.animate` ビルダーを明示的に認識して自動的に変換し、`MoveToTarget` もサポートされています。

## 引数

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # shift
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # chaining: 複数のメソッドで1つのアニメーションを作成
win.play(sq.animate(run_time=2).rotate(PI / 2))      # アニメーションパラメータは .animate(...) の直後に1回だけ渡す
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate` は `_AnimationBuilder` を返すプロパティです。内部ではまず `generate_target()` を呼び出し、チェーン内の各メソッドをリストに記録し、`win.play` がそれらを**1つの**アニメーションに合成します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` (`.animate(...)` の直後) | `Any` | — | **渡せるもの**: アニメーションオブジェクトに `setattr` できる属性: `run_time`、`rate_func`、`reverse_rate_function`、… **1回だけ、任意のメソッドにアクセスする前に渡せます**。チェーンしたメソッドの後ろに書いたり、2回渡したりすると `ValueError` が発生します。`lag_ratio=...` は破棄されません。ビルド時にアニメーションオブジェクトに `setattr` され、サブモブジェクトがある場合はファミリー単位でスタッガーし、RTM は正常にレンダリングします。子を持たない単一アニメーションでは効果がありませんが、黙って無視されるのではなく明示的に `UserWarning` が発生するようになりました。 |
| チェーンされたメソッド呼び出し | — | — | 例: `.shift(RIGHT)`、`.set_fill(RED)`、`.rotate(PI/2)`: これら自体はパラメータではなく、すべてリストに記録され、`win.play` によって1つのアニメーションに合成されます |

> **戻り値**: `_AnimationBuilder`。`win.play(...)` が自動的にアニメーションへ変換します。

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate` は `generate_target()` + `MoveToTarget` の糖衣構文です。**ターゲット状態に複雑な計算が必要な場合**（先に `target` を配置・整列させてから再生する場合）は、明示的な形式を使用します: `c.generate_target()` で `c.target` にコピーを作成し、`c.target` を自由に変更し、最後に `win.play(MoveToTarget(c))` を実行します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 自身の `target` に向かって動くオブジェクト。`target` を持たせるには事前に `generate_target()` を呼ぶ必要があります。呼ばずに再生すると: ManimCE 版では構築時に `ValueError` が発生し、RTM 独自版では `begin()` 内で `AttributeError: 'NoneType' object has no attribute 'copy'` が発生します（`Mobject` の組み込み `.target` は `None` のため） |
| `**kwargs` | `Any` | — | 共通の `Animation` パラメータ (`run_time`、`rate_func`、`lag_ratio`、…)、追加パラメータなし |

> **戻り値**: `generate_target()` は何も返しません（コピーを `mobject.target` に付加します）。`MoveToTarget(...)` は `win.play(...)` に渡すアニメーションインスタンスを返します。

#### サンプル: .animate の3形式 + generate_target / MoveToTarget

このサンプルでは、3つの `.animate` 形式と、明示的な `generate_target()` + `MoveToTarget` を示します:

- チェーンされた `.animate.shift(...)`;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (`kwargs` は `.animate(...)` の直後、複数のメソッドが1つのアニメーションに合成);
- `.animate(rate_func=there_and_back).scale(0.55)`;
- 明示的な `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)`。

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w / h / hidden
        win.scene = self                          # 引数 win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— Step 1: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.4)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # 引数 .animate + チェーンメソッド shift
        win.play(Wait(0.2))

        # —— Step 2: .animate(...) の直後に kwargs、複数のチェーンメソッド ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("win.play(sq.animate(run_time=1.3)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        win.play(sq.animate(run_time=1.3)                         # 引数 .animate(run_time=…) (1回だけ渡せる)
                 .set_color(RED)                                  # チェーンメソッド 1
                 .rotate(PI / 5))                                 # チェーンメソッド 2 (1つのアニメーションに合成)
        win.play(Wait(0.2))

        # —— Step 3: .animate(...) に rate_func を記述 ——
        win.play(FadeOut(sig2), run_time=0.3)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # 引数 rate_func (行って戻る)
        win.play(Wait(0.2))

        # —— Step 4: 明示的な generate_target() + MoveToTarget ——
        win.play(FadeOut(l4), run_time=0.3)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=1.2))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        ci.generate_target()                                      # 引数 generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=1.2))                  # 引数 MoveToTarget(mobject, run_time)
        win.play(Wait(0.3))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 4つのステップ —

- ① `sq.animate.shift(RIGHT * 1.6)`、最も単純な「プロパティを変更するとアニメーションする」;
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`、アニメーションパラメータを `.animate(...)` の直後に指定し、さらに2つのチェーンメソッドを加えて、1つの1.3秒の色変更+回転アニメーションに合成;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`、レート関数を `.animate(...)` に記述し、スケールが「行って戻る」動きになる;
- ④ `ci.generate_target()` で円のターゲットコピーを作成。`ci.target` の色/位置/サイズを変更後、`MoveToTarget(ci, run_time=1.2)` で一気にそこへ移動。

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> 注意: 同じ mobject は1回の `play` 内で1つの `.animate` しか持てません。複数のステップにはチェーンで繋げてください。`.animate` は「変更前の点集合 ↔ 変更後の点集合」間を補間するため、複雑な経路の回転や遠回りの回転は弧ではなく直線で移動します。そのような場合は `Rotate`、`MoveAlongPath`、または `ValueTracker + updater` を使用してください。ターゲット状態を再生前に計算する必要がある場合は、`generate_target()` + `MoveToTarget` の方が直感的です。

実演されていないもの: .animate(lag_ratio=...) — 動画なし: 調査の結論 — このパラメータは破棄されず（ビルド時にアニメーションオブジェクトに `setattr` されます）、サブモブジェクトがある場合はファミリー単位でスタッガーし、RTM は正常にレンダリングします。子を持たない単一アニメーションでは効果がありませんが、黙って無視されるのではなく明示的に `UserWarning` が発生するようになりました。`@override_animate` / `@override_animation` — 配線済みです（`Animation.__new__` がオーバーライドレジストリと、名前空間をまたいだ同名フォールバック `animation_override_for` を参照し、`use_override=False` で元のクラスを維持します。`.animate` は `@override_animate` 回帰ロックを通ります）。ただし実演はまだです: カスタム Mobject サブクラスが必要です。

---

関連: [ライフサイクルと共通パラメータ](01-アニメーションのライフサイクルと共通コンストラクタ引数.md) · [play と wait のパラメータ](02-Scene.play-wait-pause-wait_until-の引数.md) · [Create と描画ファミリー](../生成と削除/01-Createと描画ファミリー-Create-Write-DrawBorderThenFill-ShowPartial.md)
