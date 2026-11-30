# 메서드 및 함수 기반 변환

대상을 직접 작성하는 대신, "어떤 메서드/함수 호출"을 바로 애니메이션으로 바꿉니다: 객체를 복사하고, 복사본에서 호출을 실행한 다음, 원본을 그쪽으로 보간합니다. `Transform`보다 한 단계 적습니다 ("대상을 먼저 설정").

## 매개변수

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

"mobject 메서드 호출"을 애니메이션으로 바꿉니다: 내부적으로 객체를 복사하고, 복사본에서 `method(*args)`를 실행하여 대상을 얻은 다음, 원본을 그쪽으로 보간합니다. **반드시 바운드 메서드를 전달해야 하며, 메서드는 mobject를 반환해야 합니다**; `sq.shift(RIGHT)`(이미 호출됨)를 작성하면 `ValueError`가 발생합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `method` | `Callable` (바운드 메서드) | — (필수) | 예: `sq.shift`, `sq.set_color`, `sq.rotate` |
| `*args` | 임의 | — | 메서드에 전달되는 위치 인자; **마지막 슬롯은 딕셔너리일 수 있으며**, 메서드의 키워드 인자로 처리됩니다 |
| `**kwargs` | … | — | `Transform`/`Animation`으로 전달됩니다 (`run_time`, `rate_func`, `path_arc` 등) |

> **반환값**: `ApplyMethod` 인스턴스 (`ApplyMethod(Transform)`의 하위 클래스).

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

임의의 **순수 함수** `mobject 복사본 -> mobject`를 애니메이션으로 바꿉니다 (`ApplyMethod`보다 더 자유로움); 반환값이 `Mobject`가 아니면 `TypeError`가 발생합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | — (필수) | mobject의 복사본을 받아 새 mobject를 반환합니다 |
| `mobject` | `Mobject` | — (필수) | 변환되는 객체 |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `ApplyFunction` 인스턴스 (`ApplyFunction(Transform)`의 하위 클래스).

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

`점 -> 점` 함수를 **모든 점에** 적용합니다 (내부적으로 `mobject.apply_function`을 호출), 모양을 휘거나 구부리는 데 사용됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (필수) | 좌표 -> 좌표 |
| `mobject` | `Mobject` | — (필수) | 변환되는 객체 |
| `run_time` | `float` | `3.0` | 지속 시간 (상수 `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`) |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `ApplyPointwiseFunction` 인스턴스 (`ApplyPointwiseFunction(ApplyMethod)` ← `Transform`의 하위 클래스).

## 예제

#### 예제: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

페이지별 예제 (`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`)는 네 가지 사용법을 다룹니다:

- `ApplyMethod`, 두 구간: 바운드 메서드 + 위치 인자 + `run_time` / `path_arc` / `rate_func` 전달; 마지막 `*args` 슬롯의 딕셔너리를 메서드의 키워드 인자 `{'about_edge': UP}`로 사용.
- `ApplyPointwiseFunction`, 한 구간: 점 단위로 파도 모양으로 휘게 함, `run_time=1.5`로 기본값 3.0을 오버라이드.
- `ApplyFunction`, 한 구간: 순수 함수, 복사본 -> 새 객체.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction은 RTM의 내보내기 목록에 없습니다;
# real_time_manim(= 번들된 네이티브 ManimCE 버전)에서 직접 임포트하세요; 테스트 결과 win.play로 잘 재생됩니다
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: 바운드 메서드 + 위치 인자 + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.1, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(m), run_time=0.5)
        win.play(                                   # "메서드 호출"을 애니메이션으로 바꿈
            ApplyMethod(m.shift, RIGHT * 4.5,       # 매개변수 method + *args ✓ (바운드 메서드 + 위치 인자)
                        run_time=1.1,               # 매개변수 run_time ✓
                        path_arc=0.6,               # 매개변수 path_arc ✓ (**kwargs가 Transform으로 전달됨)
                        rate_func=smooth),          # 매개변수 rate_func ✓
            run_time=1.1,
        )
        win.play(FadeOut(lab1), run_time=0.45)

        # --- 2. ApplyMethod: 마지막 *args 슬롯의 딕셔너리는 메서드의 키워드 인자로 처리됩니다 ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(                                   # 위쪽 가장자리를 고정한 채 확대 (about_edge=UP은 복사본에만 적용됨)
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.0),
            run_time=1.0,
        )
        win.play(FadeOut(lab2), run_time=0.45)

        # --- 3. ApplyPointwiseFunction: 모든 점이 각자의 길을 갑니다 ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(                                   # 각 점이 자신의 y 좌표에 따라 수평으로 이동 -> 사각형이 파도 모양으로 바뀜
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=1.5),    # 매개변수 run_time ✓ (기본값 3.0)
            run_time=1.5,
        )
        win.play(FadeOut(lab3), run_time=0.45)

        # --- 4. ApplyFunction: 임의의 순수 함수 (복사본 -> 새 객체) ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(                                   # 순수 함수: 복사본을 받아 새 객체를 반환
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.1),
            run_time=1.1,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=0.6)
        win.close()                                 # 매개변수 win.close()
```

이 코드가 하는 일: 같은 파란색 사각형이 네 가지 다른 방식으로 "다른 모양으로 바뀝니다".

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)`는 0.6 라디안 호를 따라 오른쪽으로 이동시킵니다.
- (2) 그다음 `ApplyMethod(m.scale, 1.5, {'about_edge': UP})`는 위쪽 가장자리를 고정한 채 확대합니다 (마지막 딕셔너리는 `scale`에 그대로 전달됩니다).
- (3) `ApplyPointwiseFunction`은 각 점을 자신의 y 좌표만큼 수평으로 이동시켜 사각형을 파도 모양으로 비틉니다.
- (4) 마지막으로, `ApplyFunction`의 순수 함수는 복사본을 0.6배로 축소하고 초록색으로 만듭니다.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> 참고: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction`은 **RTM의 내보내기 목록에 없습니다**; `real_time_manim`에서 직접 임포트하고, 테스트 결과 `win.play(...)`로 잘 재생됩니다.
>
> - `ApplyMethod` 인자를 `sq.shift(RIGHT)`로 작성하지 마세요 — 그것은 이미 호출된 반환값이지 바운드 메서드가 아니며 `ValueError`를 발생시킵니다; `m.shift`(괄호 없이)가 올바른 형태입니다.
> - `ApplyPointwiseFunction`의 기본 `run_time`은 3.0 (`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`)으로 다른 애니메이션보다 눈에 띄게 깁니다; 예제에서는 명시적으로 1.5로 오버라이드합니다.

관련: [Core Transform](01-Transform-Core.md) · [More function-driven transforms](02b-More-Function-Driven.md) · [Saving state / in-place style](03-Saving-State-and-Style-Transform.md)