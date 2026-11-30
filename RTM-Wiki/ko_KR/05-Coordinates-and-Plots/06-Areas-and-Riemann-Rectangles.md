# 넓이와 리만 직사각형

이 절에서는 곡선 아래 넓이와 적분 근사를 다룹니다:

- `get_area`는 곡선부터 x축까지(또는 다른 곡선까지) 채워진 영역을 생성합니다;
- `get_riemann_rectangles`는 리만 합 직사각형 그룹(왼쪽 / 오른쪽 / 중간점 샘플링)을 생성합니다.

접선과 도함수는 [도함수, 역도함수 및 접선](05c-Derivatives-Antiderivatives-and-Tangents.md)에 있습니다.

> 참고:
>
> - 두 메서드 모두 `graph`가 `ax.plot`의 반환 값이어야 합니다. 내부적으로 샘플링 함수와 `t_min` / `t_max`를 읽습니다.
> - 영역의 부호는 자동으로 처리됩니다. 곡선이 x축 아래에 있을 때 `get_riemann_rectangles`는 음의 영역을 표시하기 위해 색을 반전합니다.

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

`x_range` 내에서 곡선 아래 영역(또는 두 곡선 사이 영역)을 나타내는 `Polygon`을 반환합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 필수 | 대상 곡선 |
| `x_range` | `tuple[float, float] \| None` | `None` → 곡선의 전체 범위 | 영역의 x 구간 |
| `color` | 단일 색상 / 색상 시퀀스 | `(BLUE, GREEN)` | 목록은 x를 따라 그라데이션을 만듭니다 |
| `opacity` | `float` | `0.3` | 채우기 불투명도 |
| `bounded_graph` | `ParametricFunction \| None` | `None` | 위쪽 경계 곡선; 주어지면 영역은 두 곡선 **사이**입니다 |
| `**kwargs` | — | — | `Polygon`에 전달됩니다 |

#### 예제: `get_area`로 곡선 아래 영역

포물선 `0.5x²-0.5`에서 두 종류의 영역이 차례로 시연됩니다:

- 먼저 `[0,2]`부터 x축까지의 녹색 그라데이션 영역;
- 그것을 제거한 후 `y=3` 선이 추가되고 `bounded_graph`의 두 곡선 사이 영역이 시연됩니다.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # 눈금 숫자가 있는 좌표계
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # 포물선
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 라벨
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 라벨이 함께 등장
        win.play(Create(quad), run_time=0.7)   # 포물선을 그립니다

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": 곡선 아래부터 x축까지의 영역
                           color=(GREEN_B, GREEN_D), opacity=1)   # "color"/"opacity" 매개변수: 단일 색상, 그라데이션 목록 및 불투명도
        win.play(FadeIn(area), run_time=0.6)   # 녹색 그라데이션 영역이 페이드 인
        win.play(FadeOut(area), run_time=0.3)   # 두 곡선 사이 데모를 위해 제거

        bound = ax.plot(lambda x: 3, color=RED)   # 두 번째 곡선 y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area"에 "bounded_graph" 추가: 두 곡선 사이 영역
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.4)   # 위쪽 경계선을 그립니다
        win.play(FadeIn(area2), run_time=0.6)   # 두 선 사이 영역이 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일:

- 첫 번째 `get_area`는 `bounded_graph`가 없으므로 영역은 곡선과 x축 사이입니다. 색상 목록 `color=(GREEN_B, GREEN_D)`를 전달하면 x를 따라 그라데이션이 만들어지고 `opacity=1`은 불투명하게 만듭니다.
- 두 번째 것은 먼저 위쪽 경계 `y=3`을 그린 다음 `bounded_graph=bound`가 적분 영역을 두 곡선 사이(아래 곡선, 위 선)로 전환하고 `opacity=0.6`은 약간의 투명도를 유지합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> 참고:
>
> - `bounded_graph`는 `graph` **위**에 있어야 합니다. 그렇지 않으면 영역이 음수가 되고 방향이 뒤집힙니다.
> - `get_area`는 `Polygon`을 반환하며 `FadeIn` / `Transform` 애니메이션으로 감쌀 수 있습니다.

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

`dx`로 셀로 나뉘고 `input_sample_type`에 따라 샘플링하여 높이가 설정된 리만 합 직사각형 그룹(`VGroup`)을 생성합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 필수 | 근사되는 곡선 |
| `x_range` | `Sequence[float] \| None` | `None` → 곡선의 전체 범위 | 직사각형이 펼쳐지는 구간 |
| `dx` | `float` | `0.1` | 직사각형 너비(데이터 단위) |
| `input_sample_type` | `str` | `"left"` | 샘플 지점: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | 직사각형 획 너비 |
| `stroke_color` | `ParsableManimColor` | `BLACK` | 획 색상 |
| `fill_opacity` | `float` | `1` | 채우기 불투명도 |
| `color` | 색상 / 색상 시퀀스 | `(BLUE, GREEN)` | 단일 색상 또는 그라데이션(위치에 따라 보간됨) |
| `show_signed_area` | `bool` | `True` | 곡선이 x축 아래에 있을 때 음의 영역을 표시하기 위해 색을 반전합니다 |
| `bounded_graph` | `ParametricFunction \| None` | `None` | 두 곡선 사이의 리만 직사각형 |
| `blend` | `bool` | `False` | 인접한 직사각형이 색을 혼합하는지 여부 |
| `width_scale_factor` | `float` | `1.001` | 직사각형 너비 미세 조정 계수(획에서 이음새 제거) |

#### 예제: `get_riemann_rectangles`로 리만 합 근사

동일한 포물선에 대해 두 가지 버전의 직사각형이 그려집니다:

- `dx=0.25` 왼쪽 끝점 샘플링(노란색, 음의 영역 색 자동 반전);
- 제거 후 `dx=0.5` 중간점 샘플링 + `(BLUE, GREEN)` 그라데이션.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # 눈금 숫자가 있는 좌표계
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # 근사되는 포물선
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 라벨
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 라벨이 함께 등장
        win.play(Create(quad), run_time=0.7)   # 포물선을 그립니다

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": 리만 합 직사각형 그룹
                                          dx=0.25,   # "dx" 매개변수: 직사각형 너비
                                          input_sample_type="left",   # "input_sample_type" 매개변수: 왼쪽 끝점 샘플링
                                          color=YELLOW)   # "color" 매개변수: 단일 색상 채우기 (음의 영역 색 자동 반전)
        win.play(FadeIn(rects), run_time=0.6)   # 왼쪽 끝점 직사각형이 페이드 인
        win.play(FadeOut(rects), run_time=0.3)   # 제거하고 중간점 샘플링으로 전환

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # 더 넓어서 직사각형이 더 적습니다
                                           input_sample_type="center",   # 중간점 샘플링
                                           color=(BLUE, GREEN))   # 여러 색상 목록: 그라데이션이 자동으로 만들어집니다
        win.play(FadeIn(rects2), run_time=0.6)   # 중간점 + 그라데이션 직사각형이 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일:

- `dx=0.25`는 `[-2.5, 2.5]` 구간에서 20개의 직사각형을 만듭니다. 왼쪽 끝점 샘플링은 높이가 각 작은 구간의 **왼쪽 끝**에서의 함수 값임을 의미합니다. 곡선이 x축 아래에 있는 곳에서는 높이가 음수이고 `show_signed_area=True`가 색을 자동으로 반전합니다(파랑-초록).
- 두 번째 버전은 `dx=0.5`로 개수가 절반이고 `input_sample_type="center"`는 중간점을 사용합니다(더 나은 근사). `color=(BLUE, GREEN)`은 위치에 따라 직사각형 색이 파랑에서 초록으로 변하게 합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> 참고:
>
> - `dx`가 작을수록 근사는 더 좋지만 직사각형이 많아질수록 느려집니다.
> - `input_sample_type`은 `"left"` / `"right"` / `"center"` 전체로 작성해야 하며 약어는 허용되지 않습니다.
> - 반전된 음의 영역은 `show_signed_area`에 의해 제어됩니다.

---

관련: [함수 그래프](05-Function-Graphs.md) · [플롯 라벨과 보조선](05b-Plot-Labels-and-Helper-Lines.md) · [도함수, 역도함수 및 접선](05c-Derivatives-Antiderivatives-and-Tangents.md)