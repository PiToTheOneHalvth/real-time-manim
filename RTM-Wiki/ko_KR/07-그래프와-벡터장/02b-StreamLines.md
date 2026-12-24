# StreamLines

"테스트 입자"를 격자 위에 흩뿌리고, 오일러 방법으로 장을 따라 궤적을 적분한 뒤 흐름 방향을 한눈에 보여주는 매끄러운 곡선으로 그립니다. 색은 기본적으로 장의 세기에 따라 그라디언트에서 샘플링됩니다. **생성 시 각각의 전체 궤적을 시뮬레이션하므로**, `virtual_time`이 클수록 생성이 느려집니다. RTM에는 전용 유선 렌더러가 없고 일반 벡터 폴백을 거칩니다. 테스트에서 한 줄씩 그리기, 연속 흐름, 부드러운 종료가 모두 동작합니다(아래 예제 참고).

## class StreamLines (RTM 일반 벡터 폴백 렌더링)

```python
StreamLines(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, noise_factor: float | None = None, n_repeats = 1, dt = 0.05, virtual_time = 3, max_anchors_per_line = 100, padding = 3, stroke_width = 1, opacity = 1, **kwargs)
```

### 매개변수

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | `Callable` | required | 장 함수 |
| `color` / `color_scheme` / `min_color_scheme_value` / `max_color_scheme_value` / `colors` | `ArrowVectorField`와 동일 | 위와 동일 | 색상 관련 |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | 입자의 **생성 영역**(`[min, max, step]`) |
| `three_dimensions` | `bool` | `False` | 3D 유선 |
| `noise_factor` | `float \| None` | `None` → `step_y / 2` | 생성 지점마다의 무작위 흔들림 진폭(지나치게 규칙적인 모습을 피하기 위함) |
| `n_repeats` | `int` | `1` | 생성 지점마다 몇 개의 입자를 생성할지 |
| `dt` | `float` | `0.05` | 적분 스텝; 작을수록 궤적이 더 정확 |
| `virtual_time` | `float` | `3` | 각 유선의 시뮬레이션 "지속 시간"; 클수록 선이 길어지고 생성이 느려짐 |
| `max_anchors_per_line` | `int` | `100` | 줄당 최대 앵커 수; 초과분은 데시메이션됨(복잡도만 낮추고 길이는 유지) |
| `padding` | `float` | `3` | 입자가 종료되기 전에 생성 상자를 얼마나 벗어날 수 있는지 |
| `stroke_width` | `float` | `1` | 선 너비 |
| `opacity` | `float` | `1` | 불투명도 |
| `**kwargs` | - | - | `VectorField`로 전달됨 |

**반환값** `StreamLines`; 모든 유선은 `stream_lines` 속성에 저장됩니다.

### 애니메이션 메서드

| 시그니처 | 빈도 | 효과 |
| --- | --- | --- |
| `create(lag_ratio=None, run_time=None, **kwargs) -> AnimationGroup` | 🔴 | 유선을 **무작위 순서**로 하나씩 그립니다; `run_time`은 기본값이 `virtual_time`이고, `lag_ratio`는 기본값이 `run_time/2/line count`입니다 |
| `start_animation(warm_up=True, flow_speed=1, time_width=0.3, rate_func=linear, line_animation_class=ShowPassingFlash, **kwargs) -> None` | 🔴 | **연속 흐름** 애니메이션을 시작합니다(updater를 붙이며 반환값 없음); `warm_up=True`이면 먼저 선을 하나씩 밝히고, `time_width`는 각 선에서 한 번에 보이는 비율입니다 |
| `end_animation() -> AnimationGroup` | 🔴 | 연속 애니메이션을 부드럽게 종료합니다(`start_animation`을 호출하지 않았다면 `ValueError` 발생); 재생 가능한 애니메이션을 반환합니다 |

#### 예제: create는 선을 무작위 순서로 하나씩 그립니다

생성 격자가 `x∈[-5.4,5.4]`, `y∈[-2.7,0.9]`, 스텝 0.9인 `sx*sin + sy*cos` 장이며, 헤더와 겹치지 않게 전체를 아래로 옮겼습니다. 균일한 틸색, 선 너비 4, `padding=0.45`, 앵커 상한 50, `virtual_time=3.0`으로 더 길고 매끄러운 연속 유선을 만듭니다; `sl.create(run_time=2.3)`가 선을 무작위 순서로 하나씩 그립니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesCreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("02b-StreamLines-create", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 써서 표시
        lab = Text("sl.create(run_time=..., lag_ratio=...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # 시그니처 레이블
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # 레이블이 아래에서 페이드인
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # 장 함수
        sl = StreamLines(
            func,                                   # 매개변수 "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width": thicker lines
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time": longer continuous streamlines
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=2.3), run_time=2.3)   # 선을 무작위 순서로 하나씩 그리기
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 생성 시점에 모든 유선의 전체 궤적이 이미 적분되어 있습니다. `virtual_time=3.0`은 가상 3초를 시뮬레이션해 궤적을 더 길게 만들고, `max_anchors_per_line=50`이 호를 매끄럽게 유지합니다(앵커를 늘리면 생성이 느려짐); `padding=0.45`는 선이 생성 상자 가장자리에서 잘리지 않고 바깥으로 조금 더 뻗게 합니다.

그런 다음 `sl.create(run_time=2.3)`가 이 곡선들을 **무작위 순서**로 하나씩 그립니다 — 기본 `lag_ratio`가 `run_time/2/line count`로 자동 분산되어 전체 구간에 시차를 둔 성장 리듬을 줍니다.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-create.mp4" controls width="560"></video>

> 참고:
>
> - `create()`의 `run_time`은 **기본값이 `virtual_time`**입니다 — 생략하면 3초 대기처럼 보입니다.
> - `virtual_time`이 클수록 생성이 느려집니다(생성 시 전체 궤적을 적분); 큰 장에서는 먼저 이 값을 줄이거나 `max_anchors_per_line`을 줄이세요.

#### 예제: start_animation / end_animation 연속 흐름

같은 유선을 먼저 `create`로 그리고, `start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)`로 연속 흐름을 붙인 뒤, 3.2초 후 `win.play(sl.end_animation(), ...)`로 부드럽게 종료합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, StreamLines,
    YELLOW, GREY_B, TEAL, UP, DOWN, LEFT,
    Write, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StreamLinesFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("02b-StreamLines-flow", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 써서 표시
        lab = Text("start_animation(flow_speed=1.5, time_width=0.5) ... end_animation()",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # 시그니처 레이블
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # 레이블이 아래에서 페이드인
        func = lambda pos: np.sin(pos[0] / 2) * UP + np.cos(pos[1] / 2) * LEFT   # 장 함수
        sl = StreamLines(
            func,                                   # 매개변수 "func"
            x_range=[-5.4, 5.4, 0.9], y_range=[-2.7, 0.9, 0.9],   # spawn grid: lower band, clear of the top caption
            color=TEAL,                             # parameter "color": uniform teal
            stroke_width=4,                         # parameter "stroke_width"
            max_anchors_per_line=50,                # keep more anchors for smooth arcs
            virtual_time=3.0,                       # parameter "virtual_time"
            padding=0.45,                           # allow lines to extend slightly beyond the spawn box
        )
        win.play(sl.create(run_time=1.5), run_time=1.5)   # 유선을 먼저 그리기
        self.add(sl)   # "sl" 자체를 씬에 추가: updater가 sl에 있으므로 add 없이는 장 전체가 검게 됨
        sl.start_animation(warm_up=False, flow_speed=1.5, time_width=0.5)   # 매개변수 "flow_speed" / "time_width"
        win.play(Wait(3.2))   # 빛점이 3.2초 동안 선을 따라 계속 흐름
        win.play(sl.end_animation(), run_time=1.2)   # 연속 애니메이션을 부드럽게 종료
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `start_animation`은 **updater를 직접 붙입니다**(반환값이 없고 단독으로 `play`할 수 없음), 따라서 `win.play(Wait(3.2))` 전에 호출하기만 하면 됩니다.

세 매개변수는 각각 한 가지씩 담당합니다:

- `flow_speed=1.5`는 빛점이 얼마나 빠르게 이동하는지 결정합니다;
- `time_width=0.5`는 각 선에서 한 번에 밝게 보이는 비율을 결정합니다;
- `warm_up=False`는 "한 줄씩 예열" 단계를 건너뛰고 바로 흐르게 합니다.

마지막으로 `end_animation()`이 연속 효과를 부드럽게 빼내는 재생 가능한 애니메이션을 반환합니다.

중간의 `self.add(sl)` 줄은 생략할 수 없습니다: `create`는 **각 개별 선**만 씬에 넣고, `sl` 그룹 자체는 씬에 없지만 updater는 `sl`에 있습니다. 이를 추가하지 않으면 `begin()`이 이미 선을 비워버리고 updater가 실행되지 않아 프레임이 전부 검게 됩니다(두 엔진에서 동일하게 측정됨).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02b-StreamLines-flow.mp4" controls width="560"></video>

> 참고:
>
> - `start_animation`을 **한 번도 호출하지 않은** 경우 `end_animation()`은 `ValueError`를 발생시킵니다; 반대로 종료 없이 `start_animation`만 호출해도 렌더링은 잘 됩니다(프레임이 흐르는 상태로 남을 뿐), 다만 이 API 쌍을 제대로 설명하려면 둘이 함께 나와야 합니다.
> - 연속 애니메이션 동안 빛점이 `Wait` 내내 계속 움직이므로 프레임마다 내용이 다릅니다; 빛점의 위상이 두 엔진 간에 약간 다를 수 있으며 이는 정상입니다.
> - **가장 치명적인 함정은 `self.add(sl)`을 잊는 것**입니다 — 증상은 흐름이 시작되자마자 유선 장 전체가 사라지고 오류도 나지 않는 것입니다.

---

관련: [벡터장과 유선](02-벡터장-ArrowVectorField와-VectorField.md) · [Graph와 DiGraph](01-그래프-이론-Graph와-DiGraph.md) · [Graph 편집과 레이아웃](01b-그래프-편집-및-레이아웃-변환.md)