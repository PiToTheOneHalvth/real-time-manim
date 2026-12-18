# 함수 곡선 그리기 (plot과 매개변수 곡선)

두 종류의 곡선, `y = f(x)`와 매개변수 방정식을 그리는 방법입니다. `ax.plot`은 좌표계 위에서 샘플링하여 그리고(불연속점을 선언하는 `discontinuities`를 지원합니다), `FunctionGraph`는 좌표계 없이 직접 그리며, `plot_parametric_curve`는 리사주 도형 같은 매개변수 곡선을 그립니다. 넓이/리만 직사각형은 [넓이와 리만 직사각형](06-넓이와-리만-직사각형.md)에, plot 레이블은 05b/05c에 있습니다.

> 참고: 소스에는 이전 튜토리얼의 `ax.get_graph(...)`나 `plot_area` 같은 별칭이 **없습니다**. 유일한 진입점은 `ax.plot(...)`입니다.

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

`x_range`를 따라 샘플링하고 `coords_to_point`를 통해 화면 좌표로 변환하여 `ParametricFunction`을 반환합니다. `**kwargs`는 `ParametricFunction`으로 전달되며, 가장 흔히 쓰는 것들은 아래 표의 마지막 5개 행입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | 필수 | 예: `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = x축 전체 | `[x_min, x_max]` 또는 `[x_min, x_max, x_step]`; `x_step`은 **샘플링 간격**(눈금이 아님)이며, 작을수록 더 부드럽고 느립니다 |
| `use_vectorized` | `bool` | `False` | 함수가 배열 입력을 받을 수 있으면 `True`로 설정하면 크게 빨라집니다 |
| `colorscale` | 색상 시퀀스 / `(color, pivot)` 시퀀스 \| `None` | `None` | y 값에 따른 그라데이션 색상; **반드시 `x_range`와 함께 전달**해야 하며, 그렇지 않으면 `TypeError`가 발생합니다 |
| `colorscale_axis` | `int` | `1` | 그라데이션이 따르는 축: `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 곡선 색상 (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | 불연속점의 x 값들, 예: `[-2, 2]`; 없으면 세로선이 가로질러 이어집니다 |
| `dt` | `float` | `1e-8` | 불연속점 주변의 허용 오차, 보통 `0.1`로 씁니다 |
| `use_smoothing` | `bool` | `True` | 스무딩 여부 (점이 적거나 함수가 매우 가파를 때 끄는 것이 더 정확합니다) |
| `stroke_width` | `float` | 상속됨 | 선 굵기 |

> **반환값**: `ParametricFunction`; `graph.underlying_function`(원래 함수), `graph.t_min`/`graph.t_max`(샘플링 구간, `get_area` 등에서 사용됨).

#### 예제: `discontinuities`/`dt`로 불연속점 선언하기

세로 점근선이 있는 같은 함수를 두 번 그립니다. 불연속점을 선언하지 않은 빨간 버전은 `-2`와 `2`에서 세로선으로 “이어져”(잘못된 방식), `discontinuities=[-2, 2], dt=0.1`을 지정한 초록 버전은 불연속점에서 끊깁니다(올바른 방식).

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # 격자가 있는 좌표계
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # -2와 2에서 세로 점근선; 먼저 y를 ±60으로 잘라냅니다: 극 근처에서 부동소수점은 그릴 수 없는 1e14 정도의 거대한 값을 만듭니다
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 레이블
        win.play(Create(ax), run_time=1.3)   # 좌표 격자를 그립니다
        win.play(FadeIn(lab), run_time=0.8)   # 요약 레이블이 페이드 인합니다

        bad = ax.plot(f, color=RED)   # 불연속점을 선언하지 않음: -2와 2에서 세로선이 "이어집니다"
        win.play(Create(bad), run_time=1.7)   # 먼저 잘못된 방식을 봅니다
        win.play(FadeOut(bad), run_time=0.9)   # 잘못된 방식을 제거합니다

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # 매개변수 "discontinuities"/"dt": 불연속점과 허용 오차를 선언합니다
                       color=GREEN, use_smoothing=False)   # 매개변수 "use_smoothing": 가파른 구간에서 스무딩을 끄는 것이 더 정확합니다
        win.play(Create(good), run_time=2.0)   # 이제 올바른 방식을 봅니다
        win.play(Wait(1.6))   # 1.6초 기다립니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 "불연속점을 선언하지 않은" 빨간 버전을 그립니다. 샘플은 점근선 한쪽에서는 양수, 다른 쪽에서는 음수이고, 직선이 이들을 이어 프레임을 가로지르는 세로선이 되어 전형적인 잘못된 방식입니다. `FadeOut`으로 제거한 후 초록 버전을 그립니다. `discontinuities=[-2, 2]`가 두 불연속점을 선언하고 `dt=0.1`이 건너뛰기 허용 오차를 주므로 곡선이 불연속점에서 정말로 끊깁니다. 게다가 가파른 구간에서 `use_smoothing=False`는 베지에 스무딩이 날카로운 모서리를 둥글게 만드는 것을 막습니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> 참고:
>
> - **점근선이 있는 함수는 y 값에 상한을 두어야 합니다**(예제의 `max(-60, min(60, ...))`) — 극 근처에서 부동소수점은 `1e14` 정도의 거대한 값을 만들고, 직접 그리면 항상 문제가 생깁니다.
> - `dt` 기본값 `1e-8`은 너무 작습니다. 실제로는 `0.1`을 쓰세요.

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

좌표계 없이 `y = f(x)`를 직접 그립니다(기본적으로 화면 전체 너비에 걸침). 축이 없는 씬, 예를 들어 "두 함수 비교"에 적합합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | 필수 | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | 샘플링 구간 (세 번째 항목은 간격) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 곡선 색상 |
| `**kwargs` | — | — | `ParametricFunction`으로 전달됨 (`discontinuities`, `use_smoothing`…) |

#### 예제: 코사인 vs 사인 비교

좌표계를 만들지 않고 두 개의 `FunctionGraph`를 직접 겹칩니다. 파란 `cos(3t)`와 초록 `sin(3t)`이 눈에 띄게 반 격자 칸만큼 위상이 어긋나 보입니다.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # 코사인 곡선
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # 사인 곡선
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # 메서드 요약 레이블
        win.play(Create(g1), run_time=1.6)   # 코사인 곡선을 그립니다
        win.play(Create(g2), run_time=1.6)   # 사인 곡선을 그립니다 (반 격자 칸 위상 차이)
        win.play(FadeIn(lab), run_time=0.9)   # 요약 레이블이 페이드 인합니다
        win.play(Wait(1.6))   # 1.6초 기다립니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `FunctionGraph`는 좌표계가 필요 없습니다. `t`에서 `y`로 가는 함수를 주면 선을 그립니다. `x_range=[-4, 4]`는 샘플링 구간을 제한합니다(없으면 화면 전체 너비를 사용). 두 선은 서로 다른 색으로 차례로 `Create`되고, 반 칸 위상 차이가 한눈에 보입니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> 참고: `FunctionGraph`의 `x_range`는 **샘플링 구간**이지 데이터 좌표가 아닙니다(좌표계에 대해 전혀 모릅니다). 눈금과 격자가 필요하면 `ax.plot`을 사용하세요.

## ParametricFunction (표만)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

매개변수 곡선의 기반 클래스입니다: `function(t) -> (x, y, z)`. 리사주 도형 같은 매개변수 곡선을 단독으로 그릴 수 있으며, `Axes.plot`이 반환하는 것이기도 합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | 필수 | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` 또는 `(t_min, t_max, step)`; 간격이 없으면 `0.01`로 채워집니다 |
| `scaling` | `_ScaleBase` | `LinearBase()` | 매개변수 스케일링 (로그 축은 축 스케일링을 자동으로 상속합니다) |
| `dt` | `float` | `1e-8` | 불연속 허용 오차 |
| `discontinuities` | `Iterable[float] \| None` | `None` | 매개변수 t에 대한 불연속점 |
| `use_smoothing` | `bool` | `True` | 스무딩 여부 |
| `use_vectorized` | `bool` | `False` | 전체 t 배열을 함수에 전달할지 여부 (출력 형태 `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | `VMobject`로 전달됨 (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

좌표계 안에 매개변수 곡선을 그립니다. 함수는 **데이터 좌표**를 반환하고 내부적으로 `c2p`가 적용됩니다. 카디오이드나 리사주 도형 같은 매개변수 방정식에 사용하세요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | 필수 | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | 함수가 벡터화를 지원하는지 여부 |
| `**kwargs` | — | — | `ParametricFunction`으로 전달됨; **`t_range`도 여기로 전달**됩니다 (예: `t_range=[0, 2*PI]`) |

#### 예제: `t_range`로 매개변수 방정식에서 리사주 곡선 그리기

정사각형으로 프레임된 좌표계에서 `np.array([sin(3t), sin(4t), 0])`가 리사주 곡선을 그립니다. `t_range=[0, TAU]`가 `**kwargs`를 통해 전달됩니다.

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # 정사각형 프레임, 리사주 도형이 왜곡되지 않도록
        curve = ax.plot_parametric_curve(   # "plot_parametric_curve": 매개변수 방정식에서 곡선을 그립니다
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # 매개변수 "t_range"가 **kwargs를 통해 전달됩니다
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # 매개변수 요약 레이블
        win.play(Create(ax), run_time=1.2)   # 좌표계를 그립니다
        win.play(Create(curve), run_time=2.3)   # 리사주 곡선을 그립니다
        win.play(FadeIn(lab), run_time=0.9)   # 요약 레이블이 페이드 인합니다
        win.play(Wait(1.6))   # 1.6초 기다립니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `x_length=y_length=6`과 `[-2,2]²` 범위가 x와 y 스케일을 같게 만들어 리사주 도형이 왜곡되지 않게 하는 핵심입니다. 함수는 **데이터 좌표** `np.array([sin(3t), sin(4t), 0])`를 반환하고, `plot_parametric_curve`가 내부적으로 `c2p`를 적용합니다. `t_range=[0, TAU]`는 `**kwargs`를 통해 `ParametricFunction`으로 전달됩니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> 참고:
>
> - `plot_parametric_curve`의 함수는 **데이터 좌표**(세 항목 `np.array`)를 반환합니다. 씬 좌표를 직접 반환하는 `ParametricFunction`과 다릅니다.
> - `t_range`를 함수의 매개변수에 쓰지 말고 `**kwargs`를 통해 전달하세요.

---

관련: [2D 좌표계](02-2차원-좌표계-Axes.md) · [plot 레이블과 보조선](05b-플롯-레이블과-보조선.md) · [도함수, 역도함수와 접선](05c-도함수-역도함수-접선.md) · [넓이와 리만 직사각형](06-넓이와-리만-직사각형.md)