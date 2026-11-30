# 더 많은 함수 기반 변환 (중심 / 복소 / 행렬)

함수 기반 계열의 고급 항목들: 중심점만 이동하여 재배치, 복소 함수에 의한 등각 사상, 행렬에 의한 선형 변환.

## 매개변수

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

`center -> center` 함수를 **중심점**에만 적용한 다음 전체 객체를 결과로 `move_to`합니다 — 모양을 바꾸지 않고 "규칙에 따라 재배치"하는 애니메이션에 좋습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — (필수) | 중심 -> 새 중심 |
| `mobject` | `Mobject` | — (필수) | 변환되는 객체 |
| `**kwargs` | … | — | `run_time=3.0` 및 공통 `Transform`/`Animation` 매개변수 포함 |

> **반환값**: `ApplyPointwiseFunctionToCenter` 인스턴스 (`ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)`의 하위 클래스).

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

복소 함수 `z -> f(z)`를 객체의 모든 점에 적용합니다 (내부적으로 `mobject.apply_complex_function` 호출); `exp`, 회전, 스케일링과 같은 등각 사상에 좋습니다. 또한 `log(f(1)).imag`로부터 회전 경로 호를 자동 설정합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | — (필수) | 복소 평면에서 복소 평면으로의 사상 |
| `mobject` | `Mobject` | — (필수) | 변환되는 객체 |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `ApplyComplexFunction` 인스턴스 (`ApplyComplexFunction(ApplyMethod)` ← `Transform`의 하위 클래스).

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

객체에 선형 변환 행렬을 적용합니다 (`2x2` 또는 `3x3`; `2x2`는 자동으로 `3x3`으로 패딩되며, 다른 크기는 `ValueError("Matrix has bad dimensions")`를 발생시킵니다); 전단, 늘이기, 거울 반사에 좋습니다. 공식은 `p' = (p - about_point) @ matrix.T + about_point`입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | — (필수) | 2x2 또는 3x3 선형 변환 행렬 |
| `mobject` | `Mobject` | — (필수) | 변환되는 객체 |
| `about_point` | `np.ndarray` | `ORIGIN` | 변환 원점 |
| `**kwargs` | … | — | `run_time=3.0` 및 공통 `Transform`/`Animation` 매개변수 포함 |

> **반환값**: `ApplyMatrix` 인스턴스 (`ApplyMatrix(ApplyPointwiseFunction)`의 하위 클래스).

## 예제

#### 예제: ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

페이지별 예제 (`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`): 각 클래스마다 한 세그먼트, `run_time`은 항상 명시적으로 전달:

- 중심 재배치: `lambda c: c + UP * 2.2`, 모양은 그대로 유지.
- 복소 함수에 의한 등각 사상: `lambda z: np.exp(z)`.
- 2x2 전단 행렬: `[[1, 1], [0, 2 / 3]]` 그리고 기본값이 아닌 앵커 `about_point=DOWN * 2.6`.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
)
# 아래 세 클래스는 RTM의 내보내기 목록에 없습니다; 번들링된 ManimCE와 함께 real_time_manim에서 import하세요; 테스트되었고 작동합니다
# (ApplyPointwiseFunctionToCenter의 __init__는 import 시점에 real_time_manim.compat에 의해 수정됩니다)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. ApplyPointwiseFunctionToCenter: 중심점만 변경되고 모양은 그대로 유지됩니다 ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(d), run_time=0.4)
        win.play(                                   # 중심이 주어진 규칙에 따라 재배치됩니다
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=1.2),   # 매개변수 run_time ✓ (기본값 3.0)
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=0.5)

        # --- 2. ApplyComplexFunction: 복소 함수에 의한 등각 사상 (ORIGIN 기준) ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.5)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # 매개변수 function + mobject ✓
                                      run_time=1.5), run_time=1.5)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=0.5)

        # --- 3. ApplyMatrix: 사용자 지정 앵커 기준의 2x2 선형 변환 ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(Write(txt), run_time=0.6)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # 매개변수 matrix ✓ (2x2는 자동으로 3x3으로 패딩됩니다)
                        about_point=DOWN * 2.6,      # 매개변수 about_point ✓ (기본값 ORIGIN이 아님)
                        run_time=1.4),               # 매개변수 run_time ✓ (기본값 3.0)
            run_time=1.4,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=0.6)
        win.close()                                 # 매개변수 win.close()
```

이 코드가 하는 일: 세 세그먼트, 각각 한 종류의 "함수 기반" 변환입니다.

- (1) 노란 점의 중심이 `c + UP * 2.2` 규칙에 따라 재배치됩니다 — 점 자체는 스케일되거나 왜곡되지 않고, 전체적으로 위로 평행 이동합니다.
- (2) 초록 사각형이 ORIGIN 기준 `exp(z)` 등각 사상을 겪습니다: 직선 가장자리가 호로 휘고 전체가 위와 오른쪽으로 퍼집니다.
- (3) `Hello` 텍스트가 전단 행렬 `[[1, 1], [0, 2/3]]`으로 변환됩니다 — 가로로 오른쪽 전단, 세로로 압축 — 앵커가 프레임 하단(`about_point=DOWN * 2.6`)에 있어서 텍스트가 중심이 아닌 하단을 기준으로 전단됩니다.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> 참고: 이 세 클래스 중 어느 것도 RTM의 내보내기 목록에 없습니다; `real_time_manim`에서 import하기만 하면 됩니다.
>
> **`ApplyPointwiseFunctionToCenter`는 ManimCE 0.21에서 생성자에 업스트림 버그가 있습니다** (`super().__init__`이 `mobject`를 전달하지 않아 직접 사용하면 `TypeError` 발생); RTM은 `real_time_manim.compat`가 import될 때 자동으로 수정합니다 — 그래서 예제 주석에 "real_time_manim.compat에 의해 import 시점에 수정됨"이라고 되어 있습니다.
>
> `ApplyMatrix`는 2x2 / 3x3만 허용; 다른 크기는 `ValueError("Matrix has bad dimensions")`를 발생시킵니다.

시연되지 않음: 없음 — 이 페이지의 세 클래스의 모든 가시 매개변수가 명시적으로 표시되었습니다.

관련: [메서드 및 함수 기반 변환](02-Method-and-Function-Driven.md) · [핵심 Transform](01-Transform-Core.md) · [상태 저장 / 제자리 스타일](03-Saving-State-and-Style-Transform.md)