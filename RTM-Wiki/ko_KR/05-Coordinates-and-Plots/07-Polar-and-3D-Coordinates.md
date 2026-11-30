# 극좌표와 3D 좌표

이 섹션은 비데카르트 좌표계와 3D에 대한 내용입니다:

- `PolarPlane`, 극평면 (`plot_polar_graph`는 `r=f(θ)`에 대한 선을 그립니다);
- `ThreeDAxes`, 3D 좌표계 (`c2p(x,y,z)` 변환, `move_camera`는 뷰를 회전시킵니다);
- `Axes.plot_surface`, 매개변수 곡면.

세 예제 모두 실제로 렌더링됩니다 (`surface`는 마지막 섹션에서 다룹니다).

> 참고: 3D 씬은 반드시 `ThreeDScene`을 사용해야 하며, `move_camera` 전에 `self.play = win.play`를 연결해야 합니다. `move_camera`는 내부적으로 `self.play`를 호출하므로 연결하지 않으면 오류가 발생하거나 화면이 멈춥니다.

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

극평면: 동심원 = 반지름 눈금, 방사형 선 = 각도 눈금; `add_coordinates()`(반지름 숫자 + 각도 라벨)을 지원합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | 최대 반지름 |
| `size` | `float \| None` | `None` | 평면 지름(주어지면 반지름에서의 자동 스케일링을 무시합니다) |
| `radius_step` | `float` | `1` | 동심원 사이 간격 |
| `azimuth_units` | `str` | `"PI radians"` | 각도 라벨 단위: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | 방사형 선 간격(π 분수 개수) |
| `azimuth_direction` | `str` | `"CCW"` | 양의 각도 방향(`CCW`/`CW`) |
| `azimuth_label_font_size` | `int` | `24` | 각도 라벨 글꼴 크기 |
| `background_line_style` | `dict \| None` | `None` | 동심원과 방사형 선의 스타일(`stroke_color`/`stroke_width`…) |
| `faded_line_ratio` | `int` | `1` | 흐리게 표시된 세분선의 밀도(`0`이면 끕니다) |

#### 예제: `plot_polar_graph`로 다섯 꽃잎 장미 그리기

`PolarPlane(size=6)`은 각도를 π 분수로 라벨링하고, `add_coordinates()`는 눈금 숫자를 추가합니다; `plot_polar_graph(lambda th: 2*sin(5θ))`는 다섯 꽃잎 장미를 그립니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        plane = PolarPlane(size=5,   # 매개변수 "size": 평면 지름
                           azimuth_units="PI radians",   # 매개변수 "azimuth_units": 방위각을 π 분수로 라벨링
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   # 동심원과 방사형 선의 스타일
                           ).add_coordinates()   # "add_coordinates": 반지름 숫자 + 각도 라벨
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   # "plot_polar_graph": r=f(θ)에 대한 극곡선 그리기
                                      theta_range=[0, TAU], color=ORANGE)   # 다섯 꽃잎 장미
        lab = Text("plot_polar_graph(2*sin(5*theta))",
                   font_size=18, color=GREY_B).to_edge(DOWN, buff=0.3)   # 매개변수 캡션 라벨
        win.play(Create(plane), FadeIn(lab), run_time=1.0)   # 극평면(라벨 포함)과 캡션이 함께 나타납니다
        win.play(Create(rose), run_time=1.2)   # 장미 곡선을 그립니다
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: ThreeDAxes 3D 좌표계 ==========================
```

이 코드가 하는 일:

- `PolarPlane`의 동심원과 방사형 선은 `background_line_style`로 균일하게 스타일된 격자입니다.
- `plot_polar_graph`는 스칼라 `r(θ)` 함수(`(x,y)` 벡터가 아님)를 받아 `theta_range=[0, TAU]`에 대해 샘플링하고 연결할 데카르트 점으로 변환합니다; `2*sin(5θ)`는 고전적인 다섯 꽃잎 장미입니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> 참고:
>
> - `plot_polar_graph`에 전달된 함수는 좌표가 아니라 **반지름**(스칼라)을 반환합니다.
> - RTM과 CE는 `Create(PolarPlane)`의 중간 프레임 그리기 순서가 약간 다릅니다(최종 그림은 동일). 프레임별 비교 시 최종 프레임을 기준으로 수용하세요.

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

3D 좌표계(`Axes`의 3D 버전): x/y/z 축 + `c2p(x, y, z)` 3D 변환, `add_coordinates(x, y, z)`는 축별 눈금을 추가합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | 각 축의 데이터 범위와 눈금 간격 |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | 각 축의 화면상 길이 |
| `z_axis_config` | `dict \| None` | `None` | z축 스타일 |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | z축 방향 |
| `gloss` | `float` | `0.5` | **업스트림 매개변수; RTM의 Vulkan 렌더 경로는 이를 읽지 않습니다(시각적 효과 없음)** — manim 자체 OpenGL 셰이더(`manim/renderer/shaders/**/*.glsl`)에만 나타나며; RTM은 그 경로를 거치지 않으므로 이 값을 변경해도 효과가 없습니다 |

#### 예제: `ThreeDAxes` + `move_camera`로 깊이 보기

`ThreeDAxes`에 눈금을 설정한 후, 두 공간 점 `c2p(1,1,2)` / `c2p(-2,2,-3)`을 배치합니다; `move_camera(theta=-0.6, phi=1.1)`는 3D 뷰로 회전하며 두 점 사이의 깊이 차이가 즉시 보이게 됩니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로 먼저 연결합니다
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   # 세 축의 데이터 범위
                        x_length=7, y_length=7, z_length=5)   # 각 축의 화면상 길이
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   # "add_coordinates": x/z에 대해 주어진 눈금, y는 기본값
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   # "c2p": 3D 데이터 좌표 -> 씬 점
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = Text("ThreeDAxes + c2p(1,1,2) / c2p(-2,2,-3)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 캡션 라벨
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   # 3D 축과 캡션이 함께 나타납니다
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.4)   # 두 공간 점이 페이드 인됩니다
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   # "move_camera": 깊이를 보여주기 위해 3D 뷰로 회전
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: Axes.plot_surface 매개변수 곡면 =====================
```

이 코드가 하는 일:

- `self.play = win.play`는 manim의 `self.play`를 RTM 창에 연결합니다(`move_camera`가 내부적으로 호출).
- `c2p(1,1,2)`는 3D 데이터 좌표를 씬 점으로 변환하여 바로 `Dot`에 전달합니다.
- `move_camera(theta=-0.6, phi=1.1)`는 카메라를 회전시킵니다 — 초기 뷰에서는 빨간색과 초록색 점의 겹침이 깊이를 숨기지만, 회전 후에는 z축 방향 거리가 즉시 열립니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> 참고:
>
> - `move_camera`가 적용되려면 **순서**가 `win.scene = self` 먼저, 그다음 `self.play = win.play`여야 합니다.
> - `add_coordinates`의 세 인수는 x/y/z 축에 해당합니다(`None` = 기본 눈금).

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)`는 `f(u, v)`를 매개변수 곡면으로 샘플링하고(`resolution=(u 세그먼트, v 세그먼트)`) `Surface`를 반환합니다. 일반 mobject처럼 `FadeIn` / `Create` / 변환할 수 있습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | 필수 | 매개변수 높이 함수 `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | 두 매개변수 구간 |
| `resolution` | `Sequence[int]` | `(32,32)` | u/v를 따라 나눌 세그먼트 수(세그먼트가 적을수록 면이 거칠어짐) |

#### 예제: `plot_surface(sin(u)·cos(v))`로 곡면의 기복 보기

동일한 `ThreeDAxes`에 `sin(u)*cos(v)`를 그립니다; `resolution=(12, 12)`은 면이 명확히 보이도록 유지합니다; 마지막으로 `move_camera`는 기복을 보여주기 위해 3D 뷰로 회전합니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        self.play = win.play   # move_camera는 내부적으로 self.play를 호출하므로 먼저 연결합니다
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   # 세 축의 데이터 범위
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   # "plot_surface": 매개변수 곡면
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   # u/v 범위와 격자 해상도
        lab = Text("plot_surface(sin(u)*cos(v))",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 캡션 라벨
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 축과 캡션이 함께 나타납니다
        win.play(FadeIn(surf), run_time=0.6)   # 곡면이 페이드 인됩니다
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   # 곡면의 기복을 보여주기 위해 3D 뷰로 회전
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `plot_surface`는 먼저 `u_range × v_range`를 `resolution`에 따라 매개변수 격자로 자릅니다; 각 격자 셀에 대해 네 모서리 `c2p(u, v, f(u,v))`를 취해 하나의 면으로 결합한 다음 렌더러에 넘깁니다.

`resolution=(12, 12)`은 총 144개의 면을 만듭니다; `FadeIn` 후 각 면은 자체 법선으로 음영 처리되므로, 뷰를 회전한 후 `sin(u)·cos(v)`의 봉우리와 골짜기를 볼 수 있습니다. 이것은 **매개변수 곡면**입니다 — `u` / `v`는 `c2p`를 거치지 않습니다; `plot_surface` 자체 높이 함수에 직접 전달됩니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> 참고:
>
> - `plot_surface`는 **매개변수 곡면**(`(u,v) → f(u,v)`)이며, `plot`(`x → f(x)`)과 같은 것이 아닙니다.
> - `resolution`은 점이 아니라 **세그먼트**를 셉니다: `(12, 12)`는 12×12 = 144개의 면을 생성합니다; 세그먼트가 너무 적으면 곡면이 다각형처럼 보입니다.
>
> 이 페이지의 RTM 버전은 ManimCE 버전과 프레임별로 정렬되어 있습니다 (198 프레임 / 3.30초, `frames>4.0: 0`, `tests/test_plot_surface.py`에서 다룸).

---

관련: [2차원 좌표계](02-Axes.md) · [격자와 복소평면](04-Grids-and-Complex-Plane.md) · [함수 곡선 그리기](05-Function-Graphs.md)