# 경로 따라 이동과 호모토피 (MoveAlongPath / Homotopy)

매뉴얼의 "7.2 경로 따라 이동"과 "7.3 호모토피(점별 함수 구동)"의 두 주요 클래스입니다. 하나는 객체를 벡터 경로를 따라 비례적으로 전진시키고, 다른 하나는 `(x, y, z, t) -> (x', y', z')`로 전체 도형을 점 단위로 다시 매핑합니다.

두 클래스 모두 렌더링 가능함이 확인되었으며(RTM 네이티브 구현을 거칩니다), 두 예제 각각에 자체 클립이 있습니다. 같은 섹션의 나머지 세 클래스는 [추가 호모토피 클래스](02b-나머지-호모토피-클래스-Smoothed-Complex-PhaseFlow.md)에 있습니다.

## 매개변수

### MoveAlongPath

```python
MoveAlongPath(mobject, path, suspend_mobject_updating=False, **kwargs)
```

`animation/movement.py`의 `MoveAlongPath(Animation)`을 상속합니다. 객체를 **다른 VMobject의 경로를 따라 비례적으로** 전진시킵니다(매 프레임 `path.point_from_proportion(rate_func(alpha))`을 가져와 `move_to`를 수행합니다). 이는 "궤적을 따라가는 점"과 "곡선을 따라 움직이는 객체"에 대한 표준적인 해답입니다.

참고: 위치만 이동할 뿐 방향은 변경하지 않습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 이동되는 객체 |
| `path` | `VMobject` | — | 경로. **허용**되는 것은 벡터 객체뿐입니다: `Line`, `Arc`, `Circle`, 사용자 지정 `VMobject`… |
| `suspend_mobject_updating` | `bool` | `False` | 업데이터를 일시 중지할지 여부(경로에 업데이터가 필요하면 `False`로 유지하고, 업데이터가 없는 경로에서는 `True`/`False`가 동일하게 보입니다) |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수(`run_time`, `rate_func`, `lag_ratio`…) |

> **반환값**: `Animation` (`play`에 전달하면 재생됩니다).

#### 예제: 주황색 점이 그려진 원형 경로를 한 바퀴 돕니다

회색 원형 경로가 먼저 그려져(궤적이 보이도록) 주황색 점이 일정한 속도로 그 경로를 따라 한 바퀴 움직입니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait

class MoveAlongPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 이름의 RTM 창에 바인딩합니다.
        title = Text("02-MoveAlongPath", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        sig = Text("MoveAlongPath(dot, path, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        path = Circle(radius=1.9, color=GREY_B).shift(DOWN * 0.9)   # 회색 원형 경로
        dot = Dot(radius=0.14, color=ORANGE).move_to(path.point_from_proportion(0.0))   # 시작점에 있는 주황색 점
        win.play(FadeIn(sig, shift=DOWN), FadeIn(dot), run_time=0.9)   # 라벨과 점을 페이드 인합니다
        win.play(Create(path, run_time=1.5, rate_func=linear))   # 경로를 그립니다(궤적이 보이도록)
        win.play(MoveAlongPath(dot, path, run_time=3.2, rate_func=linear))   # 매개변수 "path / run_time / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 `Create`로 회색 원형 경로 자체를 그린 다음, `MoveAlongPath(dot, path, run_time=2.0, rate_func=linear)`가 매 프레임 `path.point_from_proportion(alpha)`를 취해 주황색 점을 궤적 위로 이동시킵니다. 위치만 이동하고 방향은 변하지 않습니다. `rate_func=linear`가 한 바퀴 전체를 균일하게 만듭니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-movealongpath.mp4" controls width="560"></video>

> 참고:
>
> - `rate_func`는 경로를 따르는 속도 곡선을 직접 결정합니다. `linear`는 일정한 속도이고, `smooth`는 양 끝에서 느리고 중간에서 빠릅니다.
> - 경로의 모양을 바꾸면 다음에 샘플링되는 점도 그에 따라 바뀝니다. 그래서 경로가 보이는 궤적선으로서 의미가 있습니다.

### Homotopy

```python
Homotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

`animation/movement.py`의 `Homotopy(Animation)`을 상속합니다. 주어진 함수 `(x, y, z, t) -> (x', y', z')`를 통해 **전체 도형을 점 단위로 다시 매핑**하며, `t`는 0에서 1로 변합니다.

"블록이 파도 모양으로 눌리는" 또는 "슬라임이 흐르는" 것과 같은 몸 전체의 연속 변형을 만들 수 있습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | 이전 좌표와 시간을 입력받아 새 좌표를 출력합니다. **허용**되는 것은 네 개의 인자를 받는 임의의 함수입니다(예: `lambda x, y, z, t: (x, y + .3*np.sin(x+2*PI*t), z)`) |
| `mobject` | `Mobject` | — | 변형되는 객체(매 프레임 시작 상태의 복사본에서 다시 계산됩니다) |
| `run_time` | `float` | `3` | 지속 시간(초) |
| `apply_function_kwargs` | `dict \| None` | `None` | `Mobject.apply_function`으로 전달되는 매개변수(예: `about_point` / `about_edge`). 이미 허용되고 전달됩니다(2026-10-16 완료, 테스트 `tests/test_gap_transform_motion.py`): 잘못된 키는 생성 시점에 `TypeError`를 발생시킵니다. 전달하지 않으면 이전과 비트 단위로 동일하게 동작합니다 |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수(`rate_func`…) |

> **반환값**: `Animation` (`play`에 전달하면 재생됩니다).

#### 예제: 사각형이 점 단위로 다시 매핑되어 물결 띠가 됩니다

노란 사각형이 2초 동안 `wave(x, y, z, t)`에 의해 프레임마다 다시 매핑되어 출렁이는 물결 띠가 됩니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot, Rectangle,
    GREY_B, ORANGE, YELLOW, UP, DOWN,
    Create, FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, MoveAlongPath, Homotopy, Wait


class HomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 창을 "win"이라는 이름의 RTM 창에 바인딩합니다.
        title = Text("02-Homotopy", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        sig = Text("Homotopy(wave, rect, run_time=3.2, rate_func=linear)",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        rect = Rectangle(width=4.4, height=1.6, color=YELLOW).set_fill(YELLOW, 0.35).shift(DOWN * 1.2)   # 노란 사각형
        win.play(FadeIn(sig, shift=DOWN), FadeIn(rect), run_time=0.9)   # 라벨과 사각형을 페이드 인합니다

        def wave(x, y, z, t):   # 매개변수 "homotopy": (x, y, z, t) -> (x', y', z')
            return (x, y + 0.45 * np.sin(2.2 * x + 2.0 * np.pi * t), z)

        win.play(Homotopy(wave, rect, run_time=3.2, rate_func=linear))   # 매개변수 "homotopy / run_time / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `Homotopy(wave, rect, run_time=2.0, rate_func=linear)`가 2초 동안 `wave(x, y, z, t)`를 통해 사각형의 각 꼭짓점을 프레임마다 다시 매핑합니다. `x`와 시간에 따라 변하는 사인파가 `y` 방향으로 더해져 사각형이 앞뒤로 출렁이는 물결 띠가 됩니다.

`t`는 0에서 1로 변하고 함수가 잔여 변위를 남기지 않으므로, 끝에서 원래 모양으로 돌아옵니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02-Along-Path-and-Homotopy-homotopy.mp4" controls width="560"></video>

> 참고: `Homotopy`는 매 프레임 **시작 상태의 복사본**에서 다시 계산하므로, 종료 시 "중간 상태에서 멈춰 있기"를 기대하지 마세요. 매 프레임 `make_smooth()`를 호출하는 부드러운 버전은 [추가 호모토피 클래스](02b-나머지-호모토피-클래스-Smoothed-Complex-PhaseFlow.md)의 `SmoothedVectorizedHomotopy`를 참조하세요.

---

관련: [회전 애니메이션](01-회전-애니메이션-Rotate와-Rotating.md) · [추가 호모토피 클래스](02b-나머지-호모토피-클래스-Smoothed-Complex-PhaseFlow.md) · [업데이터 애니메이션](../Updater-애니메이션/01-업데이터-애니메이션과-업데이터-도구-UpdateFromFunc-및-관련-클래스들.md)