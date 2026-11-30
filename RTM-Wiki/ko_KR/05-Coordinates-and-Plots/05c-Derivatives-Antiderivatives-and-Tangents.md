# 도함수, 역도함수, 접선

이 섹션은 곡선 위의 좌표 변환과 미적분 3종 세트를 다뤄요:

- `input_to_graph_point` / `input_to_graph_coords`는 x 값을 곡선 위의 화면 점 / 데이터 좌표로 바꿔줘요;
- `plot_derivative_graph`는 수치적으로 미분하여 `f'`을 그려줘요;
- `plot_antiderivative_graph`는 수치적으로 적분하여 `F`를 그려줘요;
- `slope_of_tangent` / `angle_of_tangent`는 임의의 점에서 접선의 기울기와 각도를 제공해요.

암시적 곡선과 할선 그룹은 [플롯 레이블과 보조선](05b-Plot-Labels-and-Helper-Lines.md)에 있어요.

> 참고: 이들은 모두 **수치적** 방법이에요 — 도함수는 유한 차분을, 역도함수는 사다리꼴 공식을 사용해요; 기호 미분은 없어요. `graph` 매개변수는 반드시 `ax.plot`의 반환값이어야 해요, 메서드가 내부적으로 샘플링 함수를 읽기 때문이에요.

## Axes.input_to_graph_point (별칭 i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

곡선 위의 x에서 **화면 점**(씬 좌표)을 반환해요; 보통 `Dot`을 배치하거나 거리를 계산하는 데 사용돼요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` | `float` | 필수 | 입력 x 값 |
| `graph` | `ParametricFunction \| VMobject` | 필수 | `ax.plot`의 반환값 |

#### 예제: `i2gp` / `i2gc`로 곡선 위의 점 가져오기

`NumberPlane` 위에 그리드를 포함해 `y=x²`를 그려요:

- `input_to_graph_point(x=PI)`는 화면 점을 가져와 노란 점과 레이블을 배치해요;
- `input_to_graph_coords(x=2.0)`는 데이터 좌표를 가져와 다시 읽고 `(2.0, 4.0)`을 표시해요.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써요

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # 그리드가 있는 좌표계
                         background_line_style={"stroke_opacity": 0.4})   # 그리드 선을 흐리게 해서 주의를 빼앗지 않게 해요
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # 포물선 y=x²
        lab = Text("i2gp(x) -> screen point   i2gc(x) -> data coords",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 요약 레이블
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 레이블이 함께 등장해요
        win.play(Create(curve), run_time=0.8)   # 포물선을 그려요

        pos = ax.input_to_graph_point(x=PI, graph=curve)   # "input_to_graph_point" (별칭 i2gp): x에서의 화면 점
        dot = Dot(pos, color=YELLOW)   # 화면 점을 얻으면 바로 Dot을 배치해요
        tag = Text("i2gp(PI)", font_size=24, color=YELLOW).next_to(dot, UR, buff=0.2)
        win.play(FadeIn(dot), FadeIn(tag), run_time=0.4)   # 노란 점과 레이블이 페이드 인해요

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (별칭 i2gc): x에서의 데이터 좌표
        tag2 = Text("i2gc(2.0)=(%.1f, %.1f)" % coords,   # 다시 읽은 데이터 좌표를 표시해요
                    font_size=24, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.4)   # 다시 읽은 데이터 좌표가 페이드 인해요
        win.play(Wait(0.6))   # 0.6초 기다려요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일:

- `i2gp(PI)`는 곡선 위의 점을 직접 “고정”해요 — 내부적으로 `PI`에서 곡선의 샘플 값을 가져와 `c2p`를 거쳐 화면 좌표를 얻어요; 반환값은 `Dot` / `next_to`에 바로 사용할 수 있어요.
- `i2gc(2.0)`는 반대로 화면 점을 **데이터 좌표** `(2, 4)`로 변환해요; 예제는 `%.1f`로 형식을 지정해 점 옆에 표시하며 `2²=4`를 확인해요.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> 참고: `i2gp`는 씬 좌표를 반환하고 (바로 `Dot(pos)` 할 수 있어요) `i2gc`는 데이터 좌표(`(x, y)` 튜플)를 반환해요; 두 가지를 혼동하지 마세요.

## Axes.input_to_graph_coords (별칭 i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

곡선 위의 x에서 **데이터 좌표** `(x, y)`를 반환해요 (화면 점이 아니에요), 곡선 위의 실제 값을 다시 읽기 위한 거예요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` | `float` | 필수 | 입력 x 값 |
| `graph` | `ParametricFunction` | 필수 | `ax.plot`의 반환값 |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

곡선을 수치적으로 미분하고 도함수 곡선을 반환해요 (원래 곡선과 같은 프레임에 있어요).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 필수 | 미분할 곡선 |
| `color` | `ParsableManimColor` | `GREEN` | 도함수 곡선 색상 |
| `**kwargs` | — | — | `ParametricFunction`에 전달돼요 |

#### 예제: 도함수와 역도함수 곡선

같은 좌표계에 세 개의 선이 그려져요:

- 원래 함수 `x²` (보라색);
- 수치 도함수 `2x` (녹색, 원점을 지나는 직선);
- 수치 역도함수 `x³/3` (주황색, 사다리꼴 공식으로 0에서 x까지 적분, `y_intercept=0`).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써요

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # 세 곡선을 담는 프레임
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # 원래 곡선 y=x²
        lab = Text("f=x^2   f'=2x   F=x^3/3 (y_intercept=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 요약 레이블
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 레이블이 함께 등장해요
        win.play(Create(c1), run_time=0.7)   # 원래 곡선을 그려요

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": 수치 미분, 2x를 그려요
        win.play(Create(c2), run_time=0.7)   # 도함수(원점을 지나는 직선)를 그려요

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": 사다리꼴 공식으로 0에서 x까지 적분
                                           color=ORANGE)   # 매개변수 "y_intercept": 적분 상수 (y축 절편)
        win.play(Create(c3), run_time=0.9)   # 역도함수 x³/3을 그려요
        win.play(Wait(0.6))   # 0.6초 기다려요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일:

- `plot_derivative_graph(c1)`는 `c1`의 샘플 점들에 대해 중앙 차분 `(f(x+h)-f(x-h))/2h`을 수행해요; `x²`의 도함수는 정확히 원점을 지나는 직선 `2x`예요.
- `plot_antiderivative_graph(c1, y_intercept=0)`는 사다리꼴 공식으로 0부터 각 x까지 적분해요. `y_intercept`는 적분 상수예요 — `0.5`로 바꾸면 주황색 선 전체가 평행하게 0.5만큼 위로 이동해요.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> 참고:
>
> - 도함수와 역도함수는 모두 **수치적** 결과예요, 그래서 곡선이 가파르거나 불연속인 곳에서 오차가 있어요.
> - `plot_antiderivative_graph`의 적분은 항상 최소 x에서 시작해요; `y_intercept`는 수직으로만 이동시켜요.

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

사다리꼴 공식으로 곡선을 수치적으로 적분하고 역도함수 곡선을 반환해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 필수 | 적분할 곡선 |
| `y_intercept` | `float` | `0` | 적분 상수 (y축 절편) |
| `samples` | `int` | `50` | 적분 샘플 수; 클수록 더 정확하고 더 느려요 |
| `use_vectorized` | `bool` | `False` | 함수가 배열 입력을 받을 때 속도 향상을 위해 `True`로 설정해요 |
| `**kwargs` | — | — | `ParametricFunction`에 전달돼요 |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

곡선 위의 x에서 접선 기울기를 반환해요 (수치 차분이에요), `Line`에 바로 전달해 접선을 그릴 수 있어요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` | `float` | 필수 | 접점의 x |
| `graph` | `ParametricFunction` | 필수 | 대상 곡선 |
| `**kwargs` | — | — | 기저 차분에 전달돼요 (예: `dx`) |

#### 예제: `slope_of_tangent` + `angle_of_tangent`로 동적 접선 그리기

완만한 포물선 `f=0.25x²+1` 위의 x=-2/0/2에서 세 개의 접선이 그려져요:

- `slope_of_tangent`가 기울기를 제공해요, 두 끝점을 반길이 1.6으로 외삽하고, 이들을 녹색 접선 선분으로 이어요;
- `angle_of_tangent`의 값(라디안 단위)이 접점 옆에 기울기와 함께 표시돼요.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써요

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # 완만한 포물선 프레임
        f = lambda x: 0.25 * x**2 + 1   # 더 완만한 포물선이라 접선이 너무 가파르지 않아요
        curve = ax.plot(f, color=PURPLE_B)   # 원래 곡선
        lab = Text("slope_of_tangent(x) + angle_of_tangent(x)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 요약 레이블
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 레이블이 함께 등장해요
        win.play(Create(curve), run_time=0.8)   # 곡선을 그려요

        for x0, side in ((-2, DL), (0, UP), (2, DR)):   # 세 위치에서 접선을 그려요
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": 접선 기울기, 수치적으로
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": 접선과 x축 사이의 각도 (라디안)
            p = ax.c2p(x0, f(x0))   # 접점
            half = 1.6   # 접선 길이의 절반 (데이터 단위)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # 기울기로부터 두 끝점을 외삽해요
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # 접선 선분
            tag = Text("x=%+d  slope=%.1f  ang=%.2frad" % (x0, s, ang),   # 기울기와 각도를 함께 표시해요
                       font_size=20, color=GREY_B).next_to(p, side, buff=0.25)
            win.play(Create(tline), FadeIn(tag), run_time=0.5)   # 접선과 판독값이 등장해요
        win.play(Wait(0.6))   # 0.6초 기다려요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 접선 선분은 **수동으로 구성돼요**. `slope_of_tangent`가 기울기 `s`를 제공하면, 코드는 접점에서 데이터 좌표로 `half=1.6`만큼 좌우로 외삽하고 (`y = f(x0) + s·Δx`), `c2p`로 화면 점으로 변환한 뒤 `Line`으로 이어요; `angle_of_tangent`는 라디안(`atan(s)`)을 반환하며 기울기와 함께 판독 텍스트에 포함돼요.

x=0에서 기울기는 0이고 접선은 수평이에요; x=±2에서 두 접선은 대칭이고 반대예요.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> 참고:
>
> - `slope_of_tangent`는 **데이터 기울기**(dy/dx)를 반환해요; 데이터 좌표를 외삽하는 데 직접 사용해도 괜찮지만, 화면 기울기로 사용하지 마세요 (x/y 스케일이 다르면 왜곡돼요).
> - `angle_of_tangent`는 라디안 단위예요.

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

곡선 위의 x에서 접선과 x축 사이의 각도(라디안 단위)를 반환해요, `atan(slope_of_tangent(x))`예요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` | `float` | 필수 | 접점의 x |
| `graph` | `ParametricFunction` | 필수 | 대상 곡선 |
| `dx` | `float` | `1e-8` | 차분 스텝 |

---

관련: [함수 그래프](05-Function-Graphs.md) · [플롯 레이블과 보조선](05b-Plot-Labels-and-Helper-Lines.md) · [넓이와 리만 직사각형](06-Areas-and-Riemann-Rectangles.md)