# その場でスタイル: ShrinkToCenter / FadeToColor

2つの「その場でスタイル」アニメーションラッパー: `ShrinkToCenter` はオブジェクトを中心に向かって縮小し消滅させ、`FadeToColor` は指定された色へと色をフェードさせます。

## 引数

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

オブジェクトを0に縮小します（中心へ潰れて消えるまで）。**注意**: リムーバーではありません — 終了時点でもオブジェクトはシーンに残っています（不可視なだけ）。本当に削除するには、後で `self.remove(m)` を呼ぶか、`FadeOut` / `Uncreate` に切り替えてください。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 縮小されるオブジェクト |
| `**kwargs` | … | — | 内部的に `scale_factor=0` を固定。残りは共通の `Transform`/`Animation` 引数 |

> **戻り値**: `ShrinkToCenter` インスタンス（`ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform` のサブクラス）

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

オブジェクトの色を指定された色へ**フェード**します（`ApplyMethod(m.set_color, color)` と同等）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 再着色されるオブジェクト |
| `color` | `str \| ManimColor` | — (必須) | 対象の色 |
| `**kwargs` | … | — | 共通の `Transform`/`Animation` 引数 |

> **戻り値**: `FadeToColor` インスタンス（`FadeToColor(ApplyMethod)` ← `Transform` のサブクラス）

## 例

#### サンプル: ShrinkToCenter / FadeToColor

ページ固有のサンプル（`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`）: `ShrinkToCenter` がオブジェクトを中心へ潰した後、すぐに `self.remove(word)` 行が続きます（リムーバーではないことを示す）。`FadeToColor` は同じテキストを2つの異なる対象色（白 → 赤 → 黄）へフェードさせます。

```python
import os

from real_time_manim import (
    GREY_B,
    ORANGE,
    RED,
    WHITE,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    Scene,
    Text,
    VGroup,
    smooth,
    FadeToColor, ShrinkToCenter,
)
# ShrinkToCenter / FadeToColor は RTM のエクスポートリストにありません。同梱の ManimCE と共に real_time_manim からインポートしてください。テスト済みで動作します
from real_time_manim import FadeToColor, ShrinkToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03b_Shrink_and_Recolor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w / h / hidden
        win.scene = self                          # 引数 win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: 0 に縮小し、中心へ潰れる ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # 引数 ShrinkToCenter ✓
        self.remove(word)      # 注意: ShrinkToCenter はリムーバーではありません。終了時点でもオブジェクトはシーンに残っています（不可視なだけ）
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: 指定された色へ色をフェード（2つの異なる対象色を示す） ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # 引数 color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # 引数 color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # 引数 win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

このコードの動作: 最初のセグメントでは `Bye` を書き、`ShrinkToCenter` を再生します — テキストは自身の中心を基準に0へ縮小して消えます。続く `self.remove(word)` 行は「リムーバーではない」ことを示します。その行がなければ、オブジェクトはシーン内に場所を占めたまま残ります。

2番目のセグメントでは `Hello World!` を `FadeToColor` で赤へフェードし、その後黄へフェードします。どちらも滑らかな色遷移であり（瞬時の色交換ではありません）、対象色が直接引数に書かれています。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> 注意: `ShrinkToCenter` が終了した時点でも、オブジェクトは**まだシーンにあります**（`points` は0に縮小され、不可視）。後でアニメーションさせたりシーン全体をフェードアウトさせたい場合は、先に `self.remove` するか、本物のリムーバー（`FadeOut` / `Uncreate`）に切り替えてください。
>
> これら2つのクラスはRTMのエクスポートリストにありません。`real_time_manim` からインポートするだけです。

未デモ: なし — このページの2つのクラスの可視引数はすべて明示的に示されています。

関連: [状態保存 / その場でのスケーリング](03-状態の保存-その場でのスタイル-Restore-ScaleInPlace.md) · [フェードアウト / フェードイン変換](05-フェードアウト-フェードイン変換.md) · [コア Transform](01-Transform-Core-A-を-B-に変える.md)
