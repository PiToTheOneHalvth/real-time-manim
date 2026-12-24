# 나머지 호모토피 클래스: Smoothed / Complex / PhaseFlow

매뉴얼의 "7.3 Homotopy"에서 `Homotopy`를 제외한 세 클래스: 평활화된 점별 재매핑, 복소 함수 구동, 그리고 변위를 누적하는 벡터장.

세 클래스 모두 렌더링 가능함이 검증되었으며(시그니처는 매뉴얼에서 복사, 소스 `animation/movement.py`), 세 예제 각각에 별도의 클립이 있습니다. `SmoothedVectorizedHomotopy`는 일반 명령줄 렌더링에서 업스트림 버그 해결 방법이 필요합니다(예제와 참고 참조).

## 매개변수

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

`SmoothedVectorizedHomotopy(Homotopy)`를 상속하며 (**자체 `__init__` 없음**, 시그니처는 전적으로 `Homotopy`에서 상속됨), `animation/movement.py`에서 가져옵니다(문서 문자열 없음; 소스로부터 정리됨). `Homotopy`와 같이 사용되지만, 매 프레임 결과에 `make_smooth()`를 호출하여 곡선을 매끄럽게 유지합니다(`VMobject`에만 유효하며, 그렇지 않으면 `assert` 실패).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | 이전 좌표와 시간을 입력받아 새 좌표를 출력합니다(`Homotopy`와 동일). **임의의 인자 4개 함수를 허용**합니다 |
| `mobject` | `Mobject` | — | 변형되는 객체로, **반드시 `VMobject`**(벡터 객체)여야 합니다 |
| `run_time` | `float` | `3` | 지속 시간(초) |
| `apply_function_kwargs` | `dict \| None` | `None` | `Mobject.apply_function`으로 전달되는 매개변수. 수정됨 (2026-10-16, 테스트 `tests/test_gap_transform_motion.py`): 실제 원인은 업스트림 `VMobject.apply_function`이 `about_point` / `about_edge`를 선언했지만 부모 클래스로 전달하지 않은 것이었습니다(0.19-0.21 전반에 걸쳐 사실). RTM은 내장 복사본의 한 줄 수정과 멱등 런타임 패치로 해결합니다(이미 가져온 외부 manim에도 적용됨) |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수(`rate_func` 등) |

> **반환값**: `Animation` (`play`에 전달하여 재생).

#### 예제: 원이 부드럽게 찌그러졌다가 늘어남

파란 원이 `squash(x, y, z, t)`에 의해 점별로 매핑됩니다: `t`가 진행됨에 따라 x축으로 늘어나고 y축으로 찌그러지며, 윤곽선은 내내 매끄럽게 유지됩니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # 파란 원
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # 라벨과 원 페이드 인

        def squash(x, y, z, t):   # 매개변수 "homotopy": x 늘리고 y 찌그러뜨림
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `squash(x, y, z, t)`는 모든 점을 `(x*(1+0.9t), y*(1-0.45t))`로 매핑합니다. 1.8초 동안 파란 원이 옆으로 1.9배 늘어나면서 높이는 절반으로 찌그러집니다.

`SmoothedVectorizedHomotopy`는 매 프레임 결과에 `make_smooth()`를 호출하므로, 늘어나는 동안 윤곽선이 매끄러운 곡선으로 유지되고 모서리가 생기지 않습니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> 참고: 업스트림 manim 0.21의 `SmoothedVectorizedHomotopy.interpolate_submobject`는 `VMobject`를 가져오지 않고 사용하므로, 일반 manim에서는 첫 보간에서 `NameError`가 발생합니다. `movement.VMobject = VMobject`를 추가하면 해결됩니다(RTM의 `compat.py`에 이미 이 수정이 포함되어 있으며, 예제는 정상적으로 렌더링됩니다).

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

`ComplexHomotopy(Homotopy)`를 상속하며, `animation/movement.py`에서 가져옵니다. 복소 함수 `C × [0,1] -> C`로 변형을 설명합니다: 내부적으로 `(x, y)`를 복소수 `z`로 취급하고, `complex_homotopy(complex(x, y), t)`를 계산한 다음 실수부와 허수부를 취합니다(`z` 좌표는 변경되지 않음).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | 복소수와 시간을 입력받아 새 복소수를 출력합니다. **예를 들어** `lambda z, t: z * np.exp(1j * t * PI / 2)`(복소 평면에서의 회전)를 허용합니다 |
| `mobject` | `Mobject` | — | 변형되는 객체 |
| `**kwargs` | `Any` | — | `Homotopy`의 `run_time=3`, `apply_function_kwargs`, 그리고 `Animation` 공통 매개변수 |

> **반환값**: `Animation` (`play`에 전달하여 재생).

#### 예제: e^(i*t*PI/2) 곱셈이 복소 평면에서 제자리 90° 회전시킴

빨간 사각형의 모든 점이 복소수로 취급됩니다. 회전 인자를 곱한 후 제자리에서 90° 회전합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # 빨간 사각형
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # 라벨과 사각형 페이드 인
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # 매개변수 "complex_homotopy" (복소 평면에서의 회전)
                                 run_time=2.9))
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `lambda z, t: z * np.exp(1j * t * np.pi / 2)`는 "크기가 1이고 편각이 `t`에 따라 0에서 PI/2까지 증가하는 복소수를 곱하는 것"으로, 기하학적으로는 모든 점을 원점을 중심으로 반시계 방향으로 90° 회전시키는 것과 같습니다.

1.8초 동안 빨간 사각형이 제자리에서 90° 회전을 완료하며, `z` 좌표(페이지에 수직)는 영향을 받지 않습니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

`PhaseFlow(Animation)`를 상속하며, `animation/movement.py`에서 가져옵니다(문서 문자열 없음; 소스로부터 정리됨). 벡터장 `function(point) -> velocity`를 따라 **프레임마다 변위를 누적**합니다(프레임당 변위 `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`), 모양이 위상 흐름을 따라 움직이도록 합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | 벡터장: 점을 입력받아 속도를 출력합니다. **예를 들어** `lambda p: np.array([-p[1], p[0], 0])`(원점을 중심으로 회전하는 장)를 허용합니다 |
| `mobject` | `Mobject` | — | 밀려나는 객체 |
| `virtual_time` | `float` | `1` | 변위 배율 |
| `suspend_mobject_updating` | `bool` | `False` | 업데이터를 일시 중지할지 여부(업데이터가 없는 씬에서는 `True`/`False`가 동일하게 보임) |
| `rate_func` | `Callable` | `linear` | 진행 함수 |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수 |

> **반환값**: `Animation` (`play`에 전달하여 재생).

#### 예제: 벡터장에 밀려 중심 주위로 호를 그리는 점

회색 점이 회전하는 벡터장에 밀려 왼쪽 아래의 중심점 주위로 호를 그립니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # 벡터장에 밀리는 점
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # 벡터장의 회전 중심
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # 라벨과 점들 페이드 인
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # 매개변수 "function" (벡터장)
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # 매개변수 "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 벡터장 `lambda p: [-p[1]-1.3, p[0], 0]`은 "점 `(-1.3, 0)`을 중심으로 한 반시계 방향 회전" 장입니다. `PhaseFlow`는 매 프레임 현재 속도로 작은 단계를 적분하며, 회색 점은 밀려나 아래의 회색 중심점 주위로 호를 그립니다.

`virtual_time=1.2`는 단계 배율(클수록 빠르게 실행)이고, `rate_func=linear`는 전체 실행을 일정한 속도로 유지합니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

시연되지 않음:

- `SmoothedVectorizedHomotopy`의 `apply_function_kwargs` — 수정되어 사용 가능 (2026-10-16, 테스트 `tests/test_gap_transform_motion.py`); 기본값 `None`일 때 그림이 이전 버전과 일치하므로 이 페이지에는 별도의 클립이 없습니다.
- `PhaseFlow`의 `suspend_mobject_updating` — 비디오 없음: 업데이터가 없는 씬에서 `True`/`False`를 전달해도 완전히 동일하게 보입니다 (`PhaseFlow`에는 `apply_function_kwargs` 매개변수가 전혀 없으며, 해당 `**kwargs` 행 참조).

---

관련: [경로 따라가기 및 호모토피](02-경로-따라-이동과-호모토피-MoveAlongPath-Homotopy.md) · [회전 애니메이션](01-회전-애니메이션-Rotate와-Rotating.md)