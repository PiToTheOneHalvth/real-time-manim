# 状態の保存 / その場でのスタイル (Restore, ScaleInPlace)

「いじってから元に戻す」ための `save_state()` + `Restore` のペアと、その意味が最も分かりやすく読めるその場でのスケーリングアニメーション `ScaleInPlace` を紹介します。

## 引数

### Restore

```python
Restore(mobject, **kwargs)
```

オブジェクトを**直近の `save_state()` で保存された状態**（位置、サイズ、色、不透明度など）に復元します。「いじってから元に戻す」ために `.animate` と組み合わせて使われることが多いです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 先に `mobject.save_state()` を呼び出している**必要があります**。そうでない場合はデフォルトの状態に復元されます |
| `**kwargs` | … | — | 共通の `Transform`/`Animation` 引数 |

> **戻り値**: `Restore` インスタンス（`Restore(ApplyMethod)` ← `Transform` のサブクラス）。

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

その場でのスケーリング用のアニメーションラッパー（`ApplyMethod(m.scale, factor)` と同等）。`.animate.scale()` よりも意味が分かりやすく読めます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | スケーリングされるオブジェクト |
| `scale_factor` | `float` | — (必須) | スケール係数 |
| `**kwargs` | … | — | 共通の `Transform`/`Animation` 引数 |

> **戻り値**: `ScaleInPlace` インスタンス（`ScaleInPlace(ApplyMethod)` ← `Transform` のサブクラス）。

## 例

#### サンプル: Restore / ScaleInPlace

ページ固有のサンプル（`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`）: まず `sq.save_state()` を呼び出し、次に `.animate` を使って正方形を紫色にして拡大し、`Restore` に `run_time` / `rate_func` を指定して元に戻します。`ScaleInPlace` は2つの非デフォルトの係数 1.8 / 0.6 を使って、その場での拡大と縮小を示します。

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace は RTM のエクスポートリストに含まれていません。同梱の ManimCE と共に real_time_manim からインポートしてください。テスト済みで動作します。
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w / h / hidden
        win.scene = self                          # 引数 win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate でいじる ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # 引数 save_state() ✓（Restore の前提条件）
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # 引数 .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: 直近の save_state() に戻る ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # 引数 Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: その場でのスケーリング、係数が分かりやすい ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # 引数 scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # 引数 scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # 引数 win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

このコードの動作: まず青い正方形を作成し、まだ「通常」の状態のうちに `save_state()` を呼び出します。次に `.animate` を使って紫色にして 1.8 倍に拡大します（いじり倒す段階）。その後、`Restore(sq)` ひとつで正方形がアーカイブされたサイズ・色・位置に戻ります。3 番目のセグメントでは緑色のテキストに `ScaleInPlace` を使い、まず 1.8 倍に拡大してから 0.6 倍に縮小します。係数が引数に直接書かれているので、目標サイズを自分で計算する必要はありません。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> 注意: `Restore` は**直近の** `save_state()` スナップショットを復元します。`save_state()` は何度でも呼び出すことができ、呼び出すたびに前のものが上書きされます。`save_state()` を呼び忘れて直接 `Restore` を呼び出すと、オブジェクトのデフォルト状態に復元されるため、「何も起こらなかった」ように見えます。
>
> `Restore` / `ScaleInPlace` は RTM のエクスポートリストに含まれていません。`real_time_manim` からインポートするだけで、テストでは問題なく動作します。

デモ未実施: なし — このページの2つのクラスの表示可能なすべての引数が明示的に示されています。

関連: [縮小と再着色](03b-その場でスタイル-ShrinkToCenter-FadeToColor.md) · [メソッド・関数駆動のトランスフォーム](02-メソッド駆動および関数駆動の変形.md) · [トランスフォームの核心](01-Transform-Core-A-を-B-に変える.md)
