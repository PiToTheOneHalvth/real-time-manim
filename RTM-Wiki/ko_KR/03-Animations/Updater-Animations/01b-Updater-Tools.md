# 업데이터 유틸리티 함수와 자동으로 변하는 객체: 12.1 + changing.py

이 페이지는 두 가지를 다룹니다: 12.1 업데이터 유틸리티 함수(애니메이션 클래스가 아닌 모듈 수준 함수)와 시간에 따라 자동으로 변하는 객체(`changing.py`).

전자는 **업데이터가 부착된 mobject**를 반환하고, 후자는 **자체 업데이터를 지닌 Mobject(Animation이 아님)**입니다. 둘 다 같은 방식으로 사용합니다. 먼저 호출한 다음 `self.add(...)`만 하면 되고 `play`가 필요하지 않습니다.

모두 렌더링 및 검증되었습니다(`override_animation`은 연결되어 있지만 눈에 보이는 매개변수 차이는 없습니다. 페이지 끝 참조). 애니메이션 클래스는 [01-Updater-Animations](01-Updater-Animations.md)를 참조하세요.

## 매개변수

### 12.1 업데이터 유틸리티 함수 (모듈 수준 함수, 애니메이션 클래스 아님)

**목적**: 객체에 업데이터를 편리하게 부착하는 방법입니다. **반환값**: 업데이터가 부착된 mobject(`self.add(...)`만 하면 됩니다).

| 함수 (출처 `mobject_update_utils.py`) | 시그니처 | 목적 |
| --- | --- | --- |
| `always_redraw` | `always_redraw(func) -> Mobject` | 매 프레임마다 `func()`로 객체를 **재생성**합니다(`mob.become(func())`). `ValueTracker`와 함께 사용하여 "매개변수에 따라 변하는 접선/보조원"을 그리는 것이 전형적인 용도입니다. |
| `always` | `always(method, *args, **kwargs) -> Mobject` | 매 프레임마다 `method(*args, **kwargs)`를 호출합니다(`method`는 mobject의 바인딩된 메서드여야 함). 예: `always(sq.set_color, RED)` |
| `f_always` | `f_always(method, *arg_generators, **kwargs) -> Mobject` | `always`와 같지만 인수가 매 프레임마다 재평가되는 **생성자 함수**입니다. 예: `f_always(label.next_to, mob.get_center, UP)` |
| `always_shift` | `always_shift(mobject, direction=RIGHT, rate=0.1) -> Mobject` | 일정한 속도로 초당 `rate` 단위만큼 `direction` 방향으로 이동합니다. |
| `always_rotate` | `always_rotate(mobject, rate=20*DEGREES, **kwargs) -> Mobject` | 초당 `rate` 라디안만큼 회전합니다(`**kwargs`는 `rotate`로 전달됩니다. 예: `about_point`). |
| `turn_animation_into_updater` | `turn_animation_into_updater(animation, cycle=False, delay=0, **kwargs) -> Mobject` | 어떤 애니메이션이든 해당 mobject의 **업데이터로 변환**합니다. `play`가 필요 없고 씬 시간에 따라 자동으로 진행됩니다. `delay`는 초 단위 지연 시간입니다. |
| `cycle_animation` | `cycle_animation(animation, **kwargs) -> Mobject` | `turn_animation_into_updater(animation, cycle=True)`로, 무한 반복입니다. |
| `override_animation` | `override_animation(animation_class) -> decorator` | `Mobject` 하위 클래스의 메서드를 장식하여 해당 mobject에서 주어진 애니메이션 클래스가 **오버라이드**되도록 합니다(출처 `animation/animation.py`). 현재 연결되어 있습니다. RTM의 `Animation.__new__`가 오버라이드 레지스트리를 확인하고, `animation_override_for`는 네임스페이스 간 동일 이름 폴백을 지원하며, `use_override=False`는 원래 클래스를 유지하고 양방향으로 동작합니다. 눈에 보이는 매개변수 차이가 없어 시연하지 않습니다. |

빠른 시작:

```python
alpha = ValueTracker(0)
dot = always_redraw(lambda: Dot(
    [np.cos(alpha.get_value()) * 2, np.sin(alpha.get_value()) * 2, 0], color=BLUE))
self.add(dot)
win.play(alpha.animate.set_value(PI), run_time=2, rate_func=linear)
```

```python
words = Text("Welcome").scale(0.8)
turn_animation_into_updater(Write(words, run_time=0.9))   # no play; writes automatically with time
self.add(words)
```

### `TracedPath`

```python
TracedPath(traced_point_func, stroke_width=2, stroke_color=WHITE, dissipating_time=None, **kwargs)
```

**점 함수가 그린 경로를 기록하고 선으로 그립니다**. 매 프레임마다 `traced_point_func()`(인자가 없는 함수, 보통 `dot.get_center`)를 호출하고 새 점을 자신에게 추가합니다. `dissipating_time`이 주어지면 그 시간(초)이 지난 후 추적이 **구간별로 사라지면서** 꼬리 효과를 냅니다. **상속**: `TracedPath(VMobject)` (`metaclass=ConvertToOpenGL`).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `traced_point_func` | `Callable[[], point]` | — | 추적할 점을 반환하는 인자가 없는 함수(예: `circ.get_start`, `dot.get_center`) |
| `stroke_width` | `float` | `2` | 추적선 두께 |
| `stroke_color` | `ParsableManimColor \| None` | `WHITE` | 추적선 색상 |
| `dissipating_time` | `float \| None` | `None` | 소멸 지속 시간; `None`이면 영구 보존 |
| `**kwargs` | … | — | 기타 `VMobject` 매개변수(예: `stroke_opacity=[0,1]`은 반투명 꼬리, `fill_opacity`, …) |

> **반환값**: `TracedPath` 인스턴스(이는 `VMobject`입니다. 그냥 `self.add(...)` 하세요).

빠른 시작:

```python
circ = Circle(color=RED).shift(4 * LEFT)
dot = Dot(color=RED).move_to(circ.get_start())
group = VGroup(circ, dot)
trace = TracedPath(circ.get_start, dissipating_time=0.5, stroke_opacity=[0, 1])
group.add_updater(lambda m: m.rotate(-0.3))
self.add(trace, group)
win.play(group.animate.shift(8 * RIGHT), run_time=4, rate_func=linear)
```

### `AnimatedBoundary`

```python
AnimatedBoundary(vmobject, colors=[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN], max_stroke_width=3,
                 cycle_rate=0.5, back_and_forth=True, draw_rate_func=smooth,
                 fade_rate_func=smooth, **kwargs)
```

객체를 **색이 계속 바뀌고 앞뒤로 그려지는 테두리**로 감싸 자동으로 순환합니다. 텍스트를 계속 눈에 띄게 유지하는 데 좋습니다. 테두리는 두 개의 윤곽 복사본으로 구성되며 하나는 "그리는 중"이고 다른 하나는 "사라지는 중"입니다. **상속**: `AnimatedBoundary(VGroup)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — | 테두리가 둘러싸는 객체 |
| `colors` | `Sequence` | `[BLUE_D, BLUE_B, BLUE_E, GREY_BROWN]` | 주기적으로 사용되는 색상 시퀀스 |
| `max_stroke_width` | `float` | `3` | 최대 획 두께 |
| `cycle_rate` | `float` | `0.5` | 순환 속도 배율 |
| `back_and_forth` | `bool` | `True` | `True`면 앞뒤로 그려지고, `False`면 한 방향으로 순환합니다. |
| `draw_rate_func` / `fade_rate_func` | `RateFunction` | `smooth` | 그리기 / 페이드아웃에 사용되는 rate function |
| `**kwargs` | … | — | `VGroup` 매개변수 |

> **반환값**: `AnimatedBoundary` 인스턴스(`VGroup`입니다. 그냥 `self.add(...)` 하세요).

빠른 시작:

```python
text = Text("So shiny!")
boundary = AnimatedBoundary(text, colors=[RED, GREEN, BLUE], cycle_rate=3)
self.add(text, boundary)
win.play(Wait(2))
```

#### 예제: 12.1 유틸리티 / TracedPath / AnimatedBoundary 항목별

완성된 클립은 이 페이지에서 always_redraw → always/f_always → always_shift/always_rotate → turn_animation_into_updater/cycle_animation → TracedPath → AnimatedBoundary 순서로 각각 한 구간씩 시연하며, 모든 매개변수가 화면에 표시됩니다.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PI,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimatedBoundary,
    ApplyWave,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    TracedPath,
    Triangle,
    ValueTracker,
    VGroup,
    Write,
    always,
    always_redraw,
    always_rotate,
    always_shift,
    cycle_animation,
    f_always,
    linear,
    smooth,
    turn_animation_into_updater,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  파일 끝의 __main__에서 사용됨


class Page_01b_Updater_Tools(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self                          # 매개변수 win.scene

        title = Text("Update utils 12.1 / TracedPath / AnimatedBoundary",
                     font_size=34, color=GREEN).to_edge(UP)   # 제목은 ASCII만 사용: 두 엔진 글꼴 폴백이 더 안정적
        win.play(Write(title), run_time=0.8)

        # —— 1단계: always_redraw(func) —— 매 프레임마다 func()로 객체를 재생성 ——
        s1a = Text("alpha = ValueTracker(0)", font_size=28, color=GREY_B)
        s1b = Text("dot = always_redraw(lambda: Dot([2cos t, 2sin t-1, 0], BLUE))",
                   font_size=26, color=GREY_B)
        s1c = Text("win.play(alpha.animate.set_value(PI), run_time=1.6, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        alpha = ValueTracker(0)
        dot = always_redraw(lambda: Dot(                    # 매개변수 func: 매 프레임마다 재생성됨 ✓
            [np.cos(alpha.get_value()) * 2,
             np.sin(alpha.get_value()) * 2 - 1.2, 0], color=BLUE))
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        self.add(dot)
        win.play(alpha.animate.set_value(PI), run_time=1.6, rate_func=linear)
        win.play(FadeOut(sig1), FadeOut(dot), run_time=0.4)

        # —— 2단계: always / f_always —— 매 프레임마다 바인딩된 메서드 호출 / 매 프레임마다 인수 재평가 ——
        s2a = Text("always(sq.next_to, dot2, DOWN)", font_size=30, color=GREY_B)
        s2b = Text("f_always(lbl.next_to, dot2.get_center, direction=UP)", font_size=28, color=GREY_B)
        s2c = Text("win.play(dot2.animate.shift(RIGHT * 5), run_time=1.5, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot2 = Dot(radius=0.1, color=RED).next_to(sig2, DOWN, buff=0.9).shift(LEFT * 2.5)
        sq = Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.7)
        lbl = Text("f_always", font_size=30, color=ORANGE)
        always(sq.next_to, dot2, DOWN)                      # 매개변수 method(*args): 고정 인수, 매 프레임마다 호출됨 ✓
        f_always(lbl.next_to, dot2.get_center, direction=UP)  # 매개변수 method(*생성자 함수): 매 프레임마다 재평가됨 ✓
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        self.add(dot2, sq, lbl)
        win.play(dot2.animate.shift(RIGHT * 5), run_time=1.5, rate_func=linear)
        sq.clear_updaters()
        lbl.clear_updaters()
        win.play(FadeOut(sig2), FadeOut(dot2), FadeOut(sq), FadeOut(lbl), run_time=0.4)

        # —— 3단계: always_shift / always_rotate —— play 없이 시간에 따라 자동으로 변함 ——
        s3a = Text("always_shift(tri, direction=UP, rate=0.9)", font_size=30, color=GREY_B)
        s3b = Text("always_rotate(tri, rate=PI)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        tri = Triangle().set_fill(GREEN, 0.7).set_stroke(GREEN, width=4)
        tri.next_to(sig3, DOWN, buff=0.8).shift(LEFT * 3 + DOWN * 0.8)
        always_shift(tri, direction=UP, rate=0.9)           # 매개변수 direction=UP / rate=0.9 ✓
        always_rotate(tri, rate=PI)                         # 매개변수 rate=PI ✓ (기본값 20*DEGREES)
        win.play(FadeIn(sig3, shift=DOWN), run_time=0.4)
        self.add(tri)
        win.play(Wait(1.5))
        tri.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(tri), run_time=0.4)

        # —— 4단계: turn_animation_into_updater / cycle_animation ——
        s4a = Text("turn_animation_into_updater(Write(words), cycle=False, delay=0.3)",
                   font_size=24, color=GREY_B)
        s4b = Text("cycle_animation(ApplyWave(wave, amplitude=0.3, ripples=2))",
                   font_size=26, color=GREY_B)
        s4c = Text("win.play(Wait(2.0))", font_size=26, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        words = Text("Welcome", font_size=46, color=YELLOW).next_to(sig4, DOWN, buff=0.9).shift(LEFT * 3)
        wave = Text("wave", font_size=46, color=BLUE).next_to(sig4, DOWN, buff=0.9).shift(RIGHT * 3)
        turn_animation_into_updater(                        # 매개변수 animation ✓
            Write(words, run_time=1.2), cycle=False, delay=0.3)   # 매개변수 cycle=False / delay=0.3 ✓
        cycle_animation(                                    # 매개변수 animation ✓ (= turn_animation_into_updater(cycle=True))
            ApplyWave(wave, amplitude=0.3, ripples=2, run_time=1.0))
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        self.add(words, wave)
        win.play(Wait(2.0))                                 # 애니메이션 자체는 재생되지 않고 업데이터가 시간에 따라 진행됩니다
        wave.clear_updaters()
        win.play(FadeOut(sig4), FadeOut(words), FadeOut(wave), run_time=0.4)

        # —— 5단계: TracedPath(traced_point_func, stroke_width, stroke_color,
        #                      dissipating_time) —— 점의 경로를 기록하고 선으로 그리기 ——
        s5a = Text("trace = TracedPath(circ.get_start, stroke_width=5,", font_size=26, color=GREY_B)
        s5b = Text("                     stroke_color=YELLOW, dissipating_time=0.6)", font_size=24, color=GREY_B)
        s5c = Text("group.add_updater(lambda m: m.rotate(-0.3))", font_size=28, color=GREY_B)
        s5d = Text("win.play(group.animate.shift(RIGHT * 6), run_time=2, rate_func=linear)",
                   font_size=24, color=GREY_B)
        sig5 = VGroup(s5a, s5b, s5c, s5d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        circ = Circle(radius=0.7, color=RED, stroke_width=4).next_to(sig5, DOWN, buff=0.5)
        dot5 = Dot(radius=0.08, color=RED).move_to(circ.get_start())
        group = VGroup(circ, dot5)
        group.add_updater(lambda m: m.rotate(-0.3))
        trace = TracedPath(                                 # 매개변수 traced_point_func ✓
            circ.get_start,
            stroke_width=5,                                 # 매개변수 stroke_width=5 ✓ (기본값 2)
            stroke_color=YELLOW,                            # 매개변수 stroke_color=YELLOW ✓ (기본값 WHITE)
            dissipating_time=0.6,                           # 매개변수 dissipating_time=0.6 ✓ (꼬리가 소멸됨)
        )
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.4)
        self.add(trace, group)
        win.play(group.animate.shift(RIGHT * 6), run_time=2.0, rate_func=linear)
        group.clear_updaters()
        win.play(FadeOut(sig5), FadeOut(trace), FadeOut(group), run_time=0.4)

        # —— 6단계: AnimatedBoundary(vmobject, colors, max_stroke_width, cycle_rate,
        #                             back_and_forth, draw/fade_rate_func) ——
        s6a = Text("AnimatedBoundary(txt, colors=[RED, GREEN, BLUE],", font_size=28, color=GREY_B)
        s6b = Text("    max_stroke_width=4, cycle_rate=3, back_and_forth=True,",
                   font_size=26, color=GREY_B)
        s6c = Text("    draw_rate_func=smooth, fade_rate_func=smooth)",
                   font_size=26, color=GREY_B)
        sig6 = VGroup(s6a, s6b, s6c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        txt = Text("So shiny!", font_size=46, color=GREEN).next_to(sig6, DOWN, buff=1.0)
        boundary = AnimatedBoundary(                        # 매개변수 vmobject ✓
            txt,
            colors=[RED, GREEN, BLUE],                      # 매개변수 colors ✓ (기본값 [BLUE_D, BLUE_B, BLUE_E, GREY_BROWN])
            max_stroke_width=4,                             # 매개변수 max_stroke_width=4 ✓ (기본값 3)
            cycle_rate=3,                                   # 매개변수 cycle_rate=3 ✓ (기본값 0.5)
            back_and_forth=True,                            # 매개변수 back_and_forth=True ✓ (앞뒤로 그림)
            draw_rate_func=smooth,                          # 매개변수 draw_rate_func=smooth ✓
            fade_rate_func=smooth,                          # 매개변수 fade_rate_func=smooth ✓
        )
        win.play(FadeIn(sig6, shift=DOWN), run_time=0.4)
        self.add(txt, boundary)
        win.play(Wait(1.5))
        win.play(FadeOut(sig6), FadeOut(txt), FadeOut(boundary), run_time=0.45)
        win.play(Wait(0.3))

        win.play(FadeOut(title), run_time=0.5)
        win.close()
```

이 코드가 하는 일: 'play 없이 움직인다'는 여섯 구간입니다.

- 1구간: `always_redraw`가 `ValueTracker` 각도에서 매 프레임 파란 점을 재생성합니다. `alpha`를 0에서 π로 움직이면 점이 호를 따라 이동합니다.
- 2구간: `always`가 주황색 정사각형을 매 프레임 `next_to(빨간 점, DOWN)`로 위치시키고, `f_always`는 **재평가된** `dot2.get_center`를 사용해 라벨을 빨간 점에 붙입니다. 빨간 점은 오른쪽으로 5단위 이동합니다.
- 3구간: `always_shift` + `always_rotate`가 삼각형을 동시에 상승시키고 회전시킵니다. `Wait(1.5)`만 하면 시간이 저절로 흐릅니다.
- 4구간: `turn_animation_into_updater(Write(...))`가 0.3초 지연 후 "Welcome"을 자동으로 쓰고, `cycle_animation(ApplyWave(...))`가 파동을 무한 반복합니다. `Wait(2.0)` 동안 업데이터만 움직입니다.
- 5구간: `TracedPath`가 회전하는 원의 시작점 궤적을 노란 꼬리로 그립니다(`dissipating_time=0.6`; 그려지면서 소멸됨).
- 6구간: `AnimatedBoundary`가 "So shiny!"를 빨강/초록/파랑으로 순환하는 앞뒤 테두리로 감쌉니다.

각 구간은 무대를 정리하기 전에 `clear_updaters()`로 끝나므로 업데이터가 다음 구간으로 넘어가지 않습니다.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01b-Updater-Tools.mp4" controls width="560"></video>

> 참고:
>
> - 이 "자동 변환" 객체들은 **씬 시간이 진행되어야만** 움직입니다. RTM에서는 시간을 흐르게 하려면 `win.play(Wait(...))`(또는 다른 play)가 필요합니다. `self.add`만 하고 기다리면 아무 일도 일어나지 않습니다.
> - `turn_animation_into_updater` / `cycle_animation`은 이제 RTM 자체 애니메이션 클래스(`t = origin + alpha*run_time` 정규화 구동, 끝에서 제거됨. manim 애니메이션은 여전히 원래 함수를 거침)로 연결되어 있으며 두 소스를 모두 넣을 수 있습니다. 이 페이지의 예제는 manim 네이티브 클래스를 그대로 사용합니다(데모는 다시 렌더링되지 않음).
> - `always`/`f_always`의 `method`는 반드시 mobject의 **바인딩된 메서드**여야 합니다.
> - 구간을 전환하기 전에 `clear_updaters()`를 잊지 마세요. 그렇지 않으면 객체가 이전 업데이터에 계속 끌려다닙니다.

관련: [업데이터 애니메이션](01-Updater-Animations.md) · [업데이터 (Mobject 메서드)](../../02-Mobjects/08-Updaters.md) · [업데이터 유틸리티 함수 (Mobject)](../../02-Mobjects/08b-Updater-Utilities.md)