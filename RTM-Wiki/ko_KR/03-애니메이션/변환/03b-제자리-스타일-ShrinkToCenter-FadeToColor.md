# 제자리 스타일: ShrinkToCenter / FadeToColor

두 가지 "제자리 스타일" 애니메이션 래퍼입니다. `ShrinkToCenter`는 객체를 중심으로 수축시켜 사라질 때까지 줄이고, `FadeToColor`는 색상을 주어진 색상으로 페이드합니다.

## 매개변수

### ShrinkToCenter

```python
ShrinkToCenter(mobject, **kwargs)
```

객체를 0으로 줄입니다(중심으로 붕괴되어 사라질 때까지). **참고**: 제거자가 아닙니다. 끝나면 객체는 여전히 씬에 있습니다(그냥 보이지 않을 뿐). 진짜로 제거하려면 이후에 `self.remove(m)`을 호출하거나 `FadeOut` / `Uncreate`로 전환하세요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 축소되는 객체 |
| `**kwargs` | … | — | 내부적으로 `scale_factor=0`을 고정하고, 나머지는 일반적인 `Transform`/`Animation` 매개변수입니다. |

> **반환값**: `ShrinkToCenter` 인스턴스(하위 클래스: `ShrinkToCenter(ScaleInPlace)` ← `ApplyMethod` ← `Transform`).

### FadeToColor

```python
FadeToColor(mobject, color, **kwargs)
```

객체의 색상을 지정된 색상으로 **페이드**합니다(`ApplyMethod(m.set_color, color)`와 동일).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 색상이 변경되는 객체 |
| `color` | `str \| ManimColor` | — (필수) | 대상 색상 |
| `**kwargs` | … | — | 일반적인 `Transform`/`Animation` 매개변수 |

> **반환값**: `FadeToColor` 인스턴스(하위 클래스: `FadeToColor(ApplyMethod)` ← `Transform`).

## 예제

#### 예제: ShrinkToCenter / FadeToColor

페이지 전용 예제(`../../../en_US/03-Animations/Transforms/assets/RTM code/03b-Shrink-and-Recolor.py`): `ShrinkToCenter`가 객체를 중심으로 붕괴시키면, 곧바로 `self.remove(word)` 줄이 이어집니다(제거자가 아님을 보여줌). `FadeToColor`는 동일한 텍스트를 두 가지 다른 대상 색상(흰색 → 빨간색 → 노란색)으로 페이드합니다.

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
# ShrinkToCenter / FadeToColor는 RTM의 내보내기 목록에 없습니다. 번들된 ManimCE와 함께 real_time_manim에서 임포트하세요. 테스트되어 작동합니다.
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
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("ShrinkToCenter / FadeToColor", font_size=40, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. ShrinkToCenter: 0으로 축소하여 중심으로 붕괴시킵니다 ---
        lab1 = Text("ShrinkToCenter(word, run_time=2.3, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        word = Text("Bye", font_size=48, color=YELLOW).move_to(LEFT * 2.0 + DOWN * 1.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Write(word), run_time=1.5)
        win.play(ShrinkToCenter(word, run_time=2.3, rate_func=smooth), run_time=2.3)   # 매개변수 ShrinkToCenter ✓
        self.remove(word)      # 참고: ShrinkToCenter는 제거자가 아닙니다. 끝나면 객체는 여전히 씬에 있습니다(그냥 보이지 않을 뿐).
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. FadeToColor: 색상을 지정된 색상으로 페이드합니다(두 가지 다른 대상 색상 표시) ---
        lab2 = VGroup(
            Text("FadeToColor(msg, RED, run_time=2.0)", font_size=30, color=GREY_B),
            Text("FadeToColor(msg, YELLOW, run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        msg = Text("Hello World!", font_size=44, color=WHITE).move_to(DOWN * 1.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Write(msg), run_time=1.5)
        win.play(FadeToColor(msg, RED, run_time=2.0, rate_func=smooth), run_time=2.0)      # 매개변수 color=RED ✓
        win.play(FadeToColor(msg, YELLOW, run_time=2.0, rate_func=smooth), run_time=2.0)   # 매개변수 color=YELLOW ✓

        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(title, lab2, msg)), run_time=1.2)
        win.close()                                 # 매개변수 win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03b_Shrink_and_Recolor,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03b-Shrink-and-Recolor.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

이 코드가 하는 일: 첫 번째 구간에서는 `Bye`를 쓰고 `ShrinkToCenter`를 재생합니다. 텍스트가 자신의 중심을 기준으로 0으로 축소되어 사라집니다. 이어지는 `self.remove(word)` 줄은 '제거자가 아님'을 보여줍니다. 이 줄이 없으면 객체는 여전히 씬에 남아 공간을 차지할 것입니다.

두 번째 구간은 `Hello World!`를 가져와 `FadeToColor`로 빨간색으로 페이드한 다음 노란색으로 페이드합니다. 두 변환 모두 부드러운 색상 전환입니다(즉각적인 색상 교체가 아님). 대상 색상은 인자에 직접 작성됩니다.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03b-Shrink-and-Recolor.mp4" controls width="560"></video>

> 참고: `ShrinkToCenter`가 끝나면 객체는 **여전히 씬에 있습니다**(`points`가 0으로 축소되어 보이지 않음). 나중에 애니메이션하거나 전체 씬을 페이드아웃하려면 먼저 `self.remove`를 호출하거나 진짜 제거자(`FadeOut` / `Uncreate`)로 전환해야 합니다.
>
> 이 두 클래스 모두 RTM의 내보내기 목록에 없습니다. `real_time_manim`에서 임포트하면 됩니다.

시연되지 않음: 없음 — 이 페이지에 있는 두 클래스의 모든 가시적 매개변수가 명시적으로 표시됩니다.

관련: [상태 저장 / 제자리 스케일링](03-상태-저장-제자리-스타일-Restore-ScaleInPlace.md) · [페이드아웃 / 페이드인 변환](05-페이드-아웃-페이드-인-변환.md) · [핵심 Transform](01-Transform-Core-Turn-A-into-B.md)