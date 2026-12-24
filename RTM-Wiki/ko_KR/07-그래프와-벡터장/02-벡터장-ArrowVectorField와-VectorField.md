# 벡터장: ArrowVectorField와 VectorField

세 클래스 모두 `VectorField`를 상속합니다: `func(point) -> vector`를 제공하면 색상을 처리하고, 보이는 요소를 생성하고, mobject를 장을 따라 밀어냅니다.

모듈 상수 `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]`는 기본 "크기별 그라데이션" 팔레트입니다; 최상위 레벨에서 내보내지지 않으므로 `from manim.mobject.vector_field import ...`로 가져와야 합니다.

RTM에는 전용 벡터장 렌더러가 없습니다; 일반 벡터 폴백을 통해 처리됩니다. 테스트에서 화살표 그리드, RK4 한 단계, 연속 업데이터 흐름, 서브mobject 그룹 드리프트가 모두 작동합니다(아래 예제 참조).

## ArrowVectorField — 화살표 그리드로 벡터장 표현

### 클래스 ArrowVectorField (RTM 일반 벡터 폴백 렌더링)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

정규 그리드에서 `func`를 샘플링하고 `Vector` 화살표 전체 필드를 그립니다; 기본적으로 **화살표 색상은 `colors`를 따라 크기에 따라 그라데이션**됩니다 (`color`가 주어지면 전체 필드가 단색입니다). 길이는 `length_func`로 압축되어 너무 길어지지 않게 합니다. **반환값**은 `ArrowVectorField` (`VGroup`이며, `self.add` 직접 가능)입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | 필수 | 필드 함수: 위치 → 벡터 |
| `color` | `ParsableManimColor \| None` | `None` | 설정하면 전체 필드가 단색이 되고 위치 기반 색상이 꺼집니다 |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | 벡터 → 스칼라 매핑; 기본값은 `np.linalg.norm` (크기) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | 첫 번째/마지막 그라데이션 색상에 매핑되는 스칼라 범위 |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | 그라데이션 색상 목록 |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[최소, 최대, 간격]`; 기본적으로 프레임 범위를 사용하며 간격은 0.5입니다 |
| `three_dimensions` | `bool` | `False` | 3D 샘플링; `z_range`가 주어지면 자동으로 `True`가 됩니다 |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | 실제 크기 → 표시 길이 (기본 포화 압축) |
| `opacity` | `float` | `1.0` | 화살표 불투명도 |
| `vector_config` | `dict \| None` | `None` | `Vector` 생성자에 전달 (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | `VectorField`로 전달됨 |

다른 공개 메서드 ⚪: `get_vector(point)` — 필드 함수와 색상으로 단일 화살표를 생성합니다 (일반적으로 자동 호출).

#### 예제: ArrowVectorField 생성자 매개변수

같은 필드를 두 번 렌더링합니다. 첫 번째 세그먼트는 기본 색상과 기본 길이 함수를 사용하여 크기에 따라 파랑→초록→노랑→빨강으로 그라데이션합니다; 두 번째는 `color=RED`로 단색, `length_func=lambda x: x/3`로 상수 선형 길이, `vector_config={"stroke_width": 2}`로 얇은 줄기를 사용합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False는 기본 색상과 길이 함수 사용; True는 단색 + 선형 길이로 전환

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # 현재 생성자 매개변수 표시
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # 라벨이 아래에서 페이드 인
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # 필드 함수: 위치 -> 벡터
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # 매개변수 "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # 샘플링 그리드
                color=RED,                              # 매개변수 "color": 전체 필드 단색
                length_func=lambda x: x / 3,            # 매개변수 "length_func": 상수 선형 길이
                vector_config={"stroke_width": 2},      # 매개변수 "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # 매개변수 "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # 샘플링 그리드
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # 전체 화살표 필드 페이드 인
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `sin/cos`으로 위치→벡터 필드 함수를 만들고, `x∈[-4,4]`, `y∈[-2.5,2.5]` 범위에서 1 단위마다 하나의 화살표를 샘플링합니다; `vf.shift(DOWN * 0.75)`는 필드 전체를 아래로 옮겨 맨 위 화살표 줄이 헤더 캡션 아래에 간격을 남기게 합니다.

첫 번째 세그먼트는 생성자의 기본 동작을 사용합니다: 화살표가 크기에 따라 파랑-초록-노랑-빨강으로 그라데이션되고, 길이는 시그모이드로 압축됩니다.

두 번째 세그먼트는 세 가지 매개변수를 동시에 바꿉니다:

- 전체 필드가 빨간색이 됩니다;
- 길이는 선형 `x/3`이 되어 크기가 큰 화살표가 확실히 길어집니다;
- 줄기가 너비 2로 얇아집니다.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> 참고:
>
> - `color`와 `colors` / `color_scheme`은 효과적으로 상호 배타적입니다: `color`가 설정되면 전체 필드가 한 가지 색이 되고, 위치 기반 그라데이션으로 돌아가려면 `color`를 `None`으로 두어야 합니다.
> - `length_func`는 **정규화된 크기**를 받고, 반환값이 화살표 길이로 직접 사용됩니다; 동일한 길이의 화살표를 그리려면 상수 함수를 주면 됩니다.

## VectorField — 벡터장 기본 클래스 (아무것도 그리지 않고 운동 규칙만 제공)

### 클래스 VectorField (RTM 일반 벡터 폴백 렌더링)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

`ArrowVectorField`와 `StreamLines`의 공유 기본 클래스로 자체적으로 보이는 요소를 만들지 않습니다. "mobject를 장을 따라 움직이게 하는" 전체 메서드 세트와 위치 기반 색상 메커니즘을 제공합니다; 매개변수는 위 표와 동일합니다(그리드 관련 매개변수 없음).

### 공개 메서드

| 시그니처 | 빈도 | 효과 |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | RK4로 `mob`을 장을 따라 한 단계 밀어냅니다; `dt`가 클수록 더 멀리, `substeps`가 클수록 더 정확합니다; `pointwise=True`는 점별로 밀어 왜곡됩니다 |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | 업데이터를 반환합니다; `mob.add_updater(...)`에 넘겨 mobject가 장을 따라 계속 흐르게 합니다 |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | 자체 서브mobject 각각을 한 단계 밀어냅니다 |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | 모든 서브mobject가 계속 흐르도록 업데이터를 부착합니다; 다시 호출하면 이전 업데이터를 대체합니다 |
| `stop_submobject_movement() -> VectorField` | 🟡 | 이전 업데이터를 중지합니다 |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | 정적 도우미: `lambda p: func(p - shift_vector)`를 반환하여 필드 함수의 정의역을 평행 이동합니다 |
| `scale_func(func, scalar) -> Callable` | 🟡 | 정적 도우미: `lambda p: func(p * scalar)`를 반환하여 정의역을 스케일링합니다 |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | 필드의 앵커 포인트를 주어진 좌표계로 변환합니다 (**한 번만 호출**; 제자리에서 변환) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | 위치 기반 색상 비트맵을 만듭니다 (`StreamLines`가 내부적으로 색상에 사용); 단색 필드에서는 오류 발생 |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | 벡터화된 "스칼라 배열 → RGBA 배열" 그라데이션 함수 (OpenGL 렌더러에서 사용) |

### nudge / get_nudge_updater — 한 단계 밀기와 연속 흐름

`vf.nudge(dot, dt=1, substeps=20)`는 빨간 점을 RK4로 장을 따라 한 큰 단계 밀어냅니다 (**즉시 제자리에 착지하며 애니메이션을 만들지 않습니다** — 변위를 보이려면 `Line` 주석과 함께 사용); 그 후 `dot.add_updater(vf.get_nudge_updater(speed=1))`로 연속 업데이터로 전환하면 빨간 점이 필드 선을 따라 계속 흐릅니다.

#### 예제: 한 단계 밀기와 연속 업데이터

반투명 필드를 배경으로; 빨간 점은 먼저 RK4 한 단계로 새 위치로 밀려나고(주황색 선이 이 단계 변위를 표시), 그런 다음 `get_nudge_updater`를 부착하여 필드를 따라 2초 동안 흐르고, 마지막에 `clear_updaters`로 정지합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # 두 줄 시그니처 라벨
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # 라벨이 아래에서 페이드 인
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # 필드 함수
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # 반투명 필드를 배경으로
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # 필드와 빨간 점 페이드 인
        start = dot.get_center().copy()   # 시작점 기억
        vf.nudge(dot, dt=1, substeps=20)   # 매개변수 "dt" / "substeps": 큰 RK4 단계 (즉시, 애니메이션 없음)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # 이 단계 변위 그리기
        win.play(Create(step), run_time=0.9)   # 주황색 선분이 한 단계 변위 표시
        win.play(Wait(0.8))   # 0.8초 대기
        dot.add_updater(vf.get_nudge_updater(speed=1))   # 매개변수 "speed": 연속 필드 흐름으로 전환
        win.play(Wait(2.0))   # 빨간 점이 필드를 따라 2.0초간 흐름
        dot.clear_updaters()   # 업데이터 제거; 점 정지
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `opacity=0.4` 화살표 그리드를 배경으로 하고, `y_range=[-3.3, 0.7, 0.8]`로 아래로 옮겨 세 헤더 줄의 여유를 둡니다; 빨간 점은 `[1.5, -2.2]`에 놓이는데, 여기서는 화살표가 일관되게 왼쪽 위를 향하므로 흐름을 따라가기 쉬워요.

`vf.nudge(dot, dt=1, substeps=20)`는 **일회성**입니다: 점이 화살표를 따라 새로운 왼쪽 위 위치로 바로 점프하므로, 시작점에서 주황색 선분을 수동으로 그려 이 단계 변위를 표시합니다.

그런 다음 `add_updater(vf.get_nudge_updater(speed=1))`가 연속 모드로 전환합니다; 빨간 점은 같은 필드 선을 따라 왼쪽 위로 계속 흐르며(화살표 방향과 일치하고 프레임 밖으로 나가지 않음), 단일 `clear_updaters()` 호출로 멈춥니다.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> 참고:
>
> - `nudge` 자체는 **애니메이션을 만들지 않습니다** (점이 순간이동); 과정을 보이게 하려면 직접 `Line` 주석을 추가하거나 업데이터로 전환하세요.
> - `substeps=1`에서 RK4는 단일 샘플로 퇴화합니다; 큰 `dt`는 쉽게 오버슈트하므로 애니메이션에서는 일반적으로 `dt=1, substeps=20`, 즉 "크고 빠른 밀기"를 사용합니다.
> - 연속 업데이터가 부착되면 **프레임이 렌더링되는 동안 점이 계속 움직입니다** — 항상 `clear_updaters()`를 기억하세요.

### start_submobject_movement / stop_submobject_movement — 그룹 드리프트

`ArrowVectorField` 전체에 `start_submobject_movement(speed=...)`를 호출하면 (`StreamLines`도 동일하게 동작) 각 화살표가 개별적으로 필드를 따라 표류합니다; `stop_submobject_movement()`는 현재 위치에서 고정합니다. 예제는 필드를 아래로 옮기고 `speed=0.6`을 사용해 표류가 캡션 아래이면서 프레임 안에 머물게 합니다.

#### 예제: 서브mobject 그룹 드리프트

약간 더 성긴 초록색 화살표 그리드(`y_range=[-2.6, 0.4, 1.0]`, 전체를 아래로 이동): `start_submobject_movement(speed=0.6)` 후 모든 화살표가 2초 동안 함께 필드를 따라 표류하고, 그런 다음 `stop_submobject_movement()`로 고정합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # 시그니처 라벨
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # 라벨이 아래에서 페이드 인
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # 필드 함수
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # 약간 더 성긴 초록색 화살표 그리드
        win.play(FadeIn(vf), run_time=1.0)   # 전체 화살표 필드 페이드 인
        vf.start_submobject_movement(speed=0.6)   # 매개변수 "speed": 모든 화살표가 함께 필드를 따라 표류
        win.play(Wait(2.0))   # 2.0초간 표류
        vf.stop_submobject_movement()   # 현재 위치에서 정지
        win.play(Wait(2.8))   # 2.8초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 그리드 간격을 1.5로 넓히고 전체 필드를 초록색으로 만들어 성긴 화살표 배열을 만듭니다. `start_submobject_movement(speed=0.6)`는 **각 화살표**에 필드를 따르는 업데이터를 부착하여, 2초 동안 전체 필드가 마치 바람에 날리듯 일제히 표류하고, 단일 `stop_submobject_movement()` 호출로 모두 고정됩니다.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> 참고:
>
> - 이 메서드는 필드 객체의 자체 서브mobject(각 `Vector`)를 움직입니다; 임의의 mobject를 따라가게 하지 **않습니다** — 다른 것을 밀려면 `nudge` / `get_nudge_updater`를 사용하세요.
> - 다시 호출하면 이전 업데이터를 대체합니다; `stop_submobject_movement()`로만 멈출 수 있으며, `clear_updaters()`는 효과가 없습니다.

---

관련: [StreamLines](02b-StreamLines.md) · [그래프 이론: Graph와 DiGraph](01-그래프-이론-Graph와-DiGraph.md) · [그래프 편집 및 레이아웃 변환](01b-그래프-편집-및-레이아웃-변환.md)
