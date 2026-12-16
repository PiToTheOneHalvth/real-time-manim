# 그리드와 복소 평면 (NumberPlane / ComplexPlane)

`Axes` 위에 배경 그리드를 깔면 가장 흔한 "캔버스" 좌표계가 됩니다. `NumberPlane`은 모눈종이를 제공하고, `ComplexPlane`은 복소수 버전입니다(y축 라벨에 `i`가 붙습니다). `c2p`/`n2p`/`plot`/`add_coordinates`는 둘 다에서 작동하며, 매개변수는 [2D 좌표계](02-2차원-좌표계-Axes.md)를 참고하세요.

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

기본적으로 눈금 숫자와 화살촉이 없으며, 축 라벨은 오른쪽 아래를 향합니다. `c2p`/`plot`/`add_coordinates`는 모두 `Axes`로부터 상속됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, 간격 1 | `Axes`와 동일; 기본값은 **반올림하지 않은** 프레임 반지름을 사용합니다 |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 데이터 1단위 = 마님(Manim) 1단위(그리드가 화면을 채웁니다) |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | 주 그리드 선의 스타일(`stroke_color`/`stroke_width`/`stroke_opacity` 모두 조절 가능) |
| `faded_line_style` | `dict \| None` | 주 스타일에서 수치를 절반으로 줄인 값 | 흐린 보조선의 스타일 |
| `faded_line_ratio` | `int` | `1` | 보조선 밀도: `2` → 셀당 4분할, `3` → 9분할, `0`이면 흐린 선을 그리지 않음 |
| `make_smooth_after_applying_functions` | `bool` | `True` | 현재는 효과가 없으니 기본값을 유지하세요 |
| `**kwargs` | — | — | `Axes`로 전달됩니다 (`axis_config`, `y_axis_config`, `tips`…) |

> **반환값**: `NumberPlane` 인스턴스. 생성 후 `background_lines`와 `faded_lines`(둘 다 `VGroup`)를 따로 꺼낼 수 있습니다.

#### 예제: `background_line_style` / `faded_line_ratio` 그리드 캔버스

주 그리드 선이 반투명한 두꺼운 청록색 선이 되고(`stroke_opacity=0.6`, `stroke_width=4`), `faded_line_ratio=2`가 각 셀을 다시 2×2의 흐린 선으로 나누어 화면 전체가 고르게 세분화된 모눈종이 한 장이 됩니다.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 써 넣습니다

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # 매개변수 "background_line_style": 주 그리드 선의 스타일
            faded_line_ratio=2,   # 매개변수 "faded_line_ratio": 각 셀을 2x2개의 흐린 선으로 세분화합니다
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 라벨
        win.play(Create(plane), run_time=2.0)   # 주 그리드 + 흐린 보조선을 그립니다
        win.play(FadeIn(lab), run_time=0.8)   # 요약 라벨이 페이드 인합니다
        win.play(Wait(1.6))   # 1.6초 동안 기다립니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 범위를 전달하지 않은 `NumberPlane()`은 "화면을 채우는 기본 모눈종이"입니다. `background_line_style`은 주 그리드의 색/두께/불투명도만 바꾸고, `faded_line_ratio`는 각 셀의 세분화 밀도를 제어합니다(주 그리드만 그리려면 `0`으로 설정). `Create`는 주 그리드와 흐린 선을 순서대로 함께 그립니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> 참고: `NumberPlane`은 기본적으로 `x_length=None`(데이터 1단위 = 마님 1단위)이므로 `x_range`를 바꾸면 그리드 밀도가 직접 바뀝니다. 화면 비율을 고정하려면 `Axes`처럼 `x_length`/`y_length`를 명시적으로 전달하세요.

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

복소수에 맞게 커스터마이즈된 `NumberPlane`입니다. y축 라벨에 자동으로 `i`가 붙고(`1i, 2i, -1i…`), 모든 매개변수는 `NumberPlane`에서 상속됩니다(`x_range`, `y_range`, `background_line_style`…).

| 메서드 | 시그니처 | 설명 |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → 씬 점; 복소수가 점을 직접 위치시킵니다 |
| `point_to_number` / `p2n` | `(point) -> complex` | 씬 점 → 복소수 (`n2p`의 역) |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | 기본적으로 x축에는 실수 라벨, y축에는 `1i, 2i…`를 생성합니다 |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | 좌표 라벨을 추가합니다; `[2, 1j, -3, -2j]`를 전달하여 커스터마이즈할 수 있습니다 |

#### 예제: `n2p`로 복소수 점 찍기 + `get_vector`로 벡터 그리기

파란 복소 평면 위에서 노란 점을 `n2p(2+1j)`로 직접 배치하고 `MathTex` 라벨과 짝지으며, 녹색 화살표가 원점에서 `1-2i`까지 `get_vector([1, -2])`로 뻗습니다.

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 써 넣습니다

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # 범위/간격 매개변수는 NumberPlane과 동일합니다
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # 그리드 선을 파란색 계열로 바꿉니다
        ).add_coordinates()   # y축 라벨에 자동으로 i가 붙습니다 (1i, 2i…)
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p": 복소수 2+i를 곧바로 씬 점으로 변환합니다
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # 복소수 라벨
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector": 원점에서 (1,-2)까지의 화살표
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 요약 라벨
        win.play(Create(cplane), run_time=1.7)   # 복소 평면을 그립니다 (i 라벨 포함)
        win.play(FadeIn(lab), run_time=0.8)   # 요약 라벨이 페이드 인합니다
        win.play(FadeIn(d1), Write(label), run_time=1.2)   # 노란 점과 "2+i" 라벨이 등장합니다
        win.play(GrowArrow(vec), run_time=1.2)   # 녹색 화살표가 원점에서 자라납니다
        win.play(Wait(1.6))   # 1.6초 동안 기다립니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `ComplexPlane`은 복소수 의미론을 가진 `NumberPlane`일 뿐입니다. `add_coordinates()` 후 y축 라벨은 `1i/2i`가 됩니다. `n2p(2+1j)`는 복소수를 노란 점의 씬 좌표로 바로 변환합니다. `get_vector([1, -2])`는 원점에서 `1-2i`까지 화살표를 끌어옵니다(좌표는 x/y 순서로 전달됩니다).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> 참고:
>
> - `get_vector`는 복소수가 아니라 **숫자들의 x/y 시퀀스** `[1, -2]`를 받습니다. 복소수인 경우 먼저 `n2p`를 호출한 다음 화살표를 직접 그리세요.
> - y축의 `i` 라벨은 `MathTex`를 거치며, 글꼴은 RTM/CE 조판 엔진에 따라 달라지는 일반적인 차이입니다.

## NumberPlane.get_vector (표만)

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `coords` | 시퀀스 | 필수 | 데이터 좌표 (x, y 순서); **원점**에서 해당 점까지(`buff=0`)의 `Arrow`를 반환합니다 |
| `**kwargs` | — | — | `Arrow`로 전달됩니다 (`color`, `stroke_width`, `max_stroke_width_to_length_ratio`…) |

> **반환값**: `Arrow`; 예제는 위의 ComplexPlane 절을 참고하세요 (`GrowArrow`가 화살표를 자라나게 합니다).

## NumberPlane.prepare_for_nonlinear_transform (표만)

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | 모든 경로에 삽입되는 최소 베지어 세그먼트 수. 나중에 `ApplyFunction` 같은 비선형 애니메이션이 부드럽게 되도록 합니다. 변형 애니메이션 전에 한 번 호출하세요 |

---

관련: [2D 좌표계](02-2차원-좌표계-Axes.md) · [좌표 변환](03-좌표-변환-c2p-p2c-add_coordinates.md) · [극좌표 및 3D 좌표계](07-극좌표와-3D-좌표.md)