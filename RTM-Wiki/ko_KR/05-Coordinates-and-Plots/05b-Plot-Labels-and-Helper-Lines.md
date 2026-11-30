# 플롯 레이블과 보조선

이 섹션에서는 `ax.plot`으로 그린 곡선에 주석을 달고 보조 요소를 추가하는 방법을 다룹니다:

- `plot_implicit_curve`는 암시적 곡선 `f(x,y)=0`을 그립니다;
- `get_graph_label` / `get_T_label`은 곡선 위에 레이블과 삼각형 마커를 배치합니다;
- `get_vertical_lines_to_graph`는 x축에서 곡선까지 수직 점선을 끌어올립니다;
- `get_secant_slope_group`은 Δx / Δy / 할선 그룹을 만듭니다.

접선과 도함수는 [도함수, 역도함수, 접선](05c-Derivatives-Antiderivatives-and-Tangents.md)에서 다룹니다.

> 참고: 이 메서드들은 모두 `Axes`(그리고 `NumberPlane` 같은 하위 클래스)에 속해 있으므로 좌표계가 먼저 존재해야 합니다. 또한 `graph` 매개변수는 반드시 `ax.plot(...)`의 반환값이어야 합니다. 메서드가 내부적으로 그 샘플링 함수를 읽기 때문입니다.

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

이 메서드는 `f(x, y) = 0`의 등위 곡선을 찾아 `ImplicitFunction`을 반환합니다. 쿼드트리가 샘플링 영역을 재귀적으로 세분화하며, `min_depth`는 최소 재귀 깊이이고 `max_quads`는 세분화 블록의 최대 개수입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | 필수 | 예: `lambda x, y: x**2 + y**2 - 4`, 영위 등위 곡선을 찾습니다 |
| `min_depth` | `int` | `5` | 최소 쿼드트리 깊이; 값이 작을수록 빠르고 거칩니다 |
| `max_quads` | `int` | `1500` | 세분화 블록의 최대 개수, 병적인 함수가 폭발하는 것을 막습니다 |
| `**kwargs` | — | — | 곡선에 전달됩니다 (`color`, `stroke_width`…) |

#### 예제: `plot_implicit_curve`로 암시적 원 그리기

좌표계의 프레이밍은 반지름 2에 맞춰져 있고 (`x_range=[-3,3]`, `y_range=[-2,2]`), `x²+y²-4=0`의 등위 곡선은 반지름 2인 원입니다.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 만듭니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # 범위는 반지름 2와 일치합니다
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": f(x,y)=0의 등위 곡선
                                        color=TEAL)   # x²+y²=4, 즉 반지름 2인 원
        lab = Text("plot_implicit_curve(x^2+y^2-4=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 레이블
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 레이블이 함께 등장합니다
        win.play(Create(circle), run_time=1.2)   # 암시적 원을 그립니다
        win.play(Wait(0.6))   # 0.6초 대기합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `plot_implicit_curve`는 x 범위가 필요 없습니다. 프레이밍 영역 내부에서 `f(x,y)`에 대해 쿼드트리 세분화를 수행하며, 부호가 바뀌는 블록을 `min_depth`까지 반씩 나눈 뒤 경계점들을 등위 곡선으로 이어 붙입니다. 프레이밍(`x_range` / `y_range`)이 곡선 전체를 감쌀 수 있어야 하며, 그렇지 않으면 보이는 부분만 그려집니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> 참고:
>
> - `plot_implicit_curve`는 좌표계의 프레이밍 영역 내부만 평가하며, 프레이밍 밖의 곡선 부분은 그려지지 않습니다.
> - `ImplicitFunction`을 반환하는데, 이는 `get_area` / `plot_derivative_graph`처럼 해석적 함수를 요구하는 메서드에는 **전달할 수 없습니다**.

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

곡선 위의 주어진 `x_val` 위치에 레이블을 배치하며(기본적으로 `MathTex`로 렌더링됨), 선택적으로 곡선 위에 점을 동시에 추가합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 필수 | `ax.plot`의 반환값 |
| `label` | `float \| str \| VMobject` | `"f(x)"` | 레이블 내용(문자열은 `MathTex`로 렌더링됨) |
| `x_val` | `float \| None` | `None` → 곡선의 중점 | 레이블이 놓일 x 위치 |
| `direction` | `Sequence[float]` | `RIGHT` | 점을 기준으로 한 레이블의 방향, 예: `DL`(왼쪽 아래) |
| `buff` | `float` | `MED_SMALL_BUFF` | 레이블과 점 사이 간격 |
| `color` | `ParsableManimColor \| None` | `None` → 곡선 색상 | 레이블 색상 |
| `dot` | `bool` | `False` | 곡선 위에 점도 추가할지 여부 |
| `dot_config` | `dict \| None` | `None` | 점 설정(`radius`, `color`…) |

#### 예제: `get_graph_label` + `get_T_label`로 곡선 레이블 달기

포물선 `y=x²` 위에서 두 가지 주석 방식을 보여줍니다:

- `get_graph_label(x_val=-2, direction=DL, dot=True)`는 왼쪽 아래에 "x²" 레이블을 놓고 점을 추가합니다;
- `get_T_label(x_val=4, label="x-value")`는 x=4 위치에 삼각형 + 수직선 + 텍스트로 이루어진 마커 그룹을 만듭니다.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 만듭니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = Axes(x_range=[-4, 4, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # 포물선 프레이밍
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # 포물선 y=x²
        lab = Text("get_graph_label(x_val=-2) + get_T_label(x_val=4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 레이블
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 레이블이 함께 등장합니다
        win.play(Create(curve), run_time=0.8)   # 포물선을 그립니다

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": 곡선의 x=-2 지점에 레이블을 놓습니다
                                   direction=DL, dot=True)   # "dot" 매개변수: 곡선 위에 점도 추가합니다
        win.play(FadeIn(label), run_time=0.5)   # 레이블과 점이 페이드 인합니다

        t_label = ax.get_T_label(x_val=4, graph=curve,   # "get_T_label": x=4 위치의 마커 그룹
                                 label="x-value")   # 삼각형 + 수직선 + 텍스트 레이블
        win.play(FadeIn(t_label), run_time=0.5)   # T 마커 그룹이 페이드 인합니다
        win.play(Wait(0.6))   # 0.6초 대기합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 두 주석 모두 "먼저 구성하고 나중에 재생"하는 방식입니다.

- `get_graph_label`은 `MathTex("x^2")`로 레이블을 만든 뒤 곡선 위 x=-2 지점에 `next_to`로 배치합니다. `direction=DL`이 배치 방향을 정하고 `dot=True`가 곡선 위에 점을 고정합니다.
- `get_T_label`은 `VGroup`(삼각형 + x축에서 곡선까지 끌어올린 수직선 + 텍스트)을 반환하며, 한 번의 `FadeIn`으로 그룹 전체가 화면에 나타납니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> 참고:
>
> - `get_graph_label`의 `label`은 `MathTex`를 거칩니다(기본적으로 실제 LaTeX; `real-time-manim[typst]` extra가 설치되어 있고 `RTM_TYPST=0`이 설정되지 않았다면 Typst 백엔드가 컴파일합니다). 따라서 `x²` 대신 `x^2`라고 써야 합니다.
> - `get_T_label`의 삼각형은 x축 위에, 텍스트는 선 옆에 위치합니다. 색상은 서로 분리되어 있으며 `triangle_color` / `label_color`로 제어합니다.

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

"x축 위의 삼각형 + 수직선 + 텍스트 레이블"로 이루어진 전체 마커 그룹을 만듭니다. 보통 x값에 해당하는 곡선 위의 점을 가리킬 때 사용합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_val` | `float` | 필수 | 마커가 놓일 x 위치 |
| `graph` | `ParametricFunction` | 필수 | 수직선이 끌어올려질 대상 곡선 |
| `label` | `float \| str \| Mobject \| None` | `None` → 텍스트 없음 | 텍스트 레이블(문자열은 `MathTex`를 거침) |
| `label_color` | `ParsableManimColor \| None` | `None` | 텍스트 색상 |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | 삼각형 크기 |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | 삼각형 색상 |
| `line_func` | `type[Line]` | `Line` | 수직선 종류; `DashedLine`으로 바꿀 수 있습니다 |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | 수직선 색상 |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

`(x, f(x))` 위치에 Δx 수평 선분 + Δy 수직 선분 + 선택적 텍스트 레이블 + 할선으로 이루어진 그룹을 만듭니다. "할선 기울기 = Δy/Δx"를 설명할 때 바로 사용하세요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x` | `float` | 필수 | 할선의 시작 x 위치 |
| `graph` | `ParametricFunction` | 필수 | 대상 곡선 |
| `dx` | `float \| None` | `None` → x축 길이의 10% | 수평 증가량 |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | Δx 선분 색상 |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → `dx`와 동일 | Δy 선분 색상 |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | 선분 옆의 텍스트 레이블 |
| `include_secant_line` | `bool` | `True` | 할선 자체를 포함할지 여부 |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | 할선 색상 |
| `secant_line_length` | `float` | `10` | 할선 길이(씬 단위) |

#### 예제: `get_vertical_lines_to_graph` + 할선 그룹

먼저 `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)`가 곡선까지 균일하게 배치된 9개의 회색 수직 점선을 끌어올려 샘플링 위치를 표시합니다. 그다음 `FadeOut`으로 점선을 제거하고, 마지막으로 x=2에서 Δx=1인 할선 그룹을 만듭니다.

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 만듭니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        ax = Axes(x_range=[-1, 5, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # 포물선 프레이밍
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # 포물선 y=x²
        lab = Text("get_vertical_lines_to_graph(9) + secant(dx=1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 요약 레이블
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 좌표계와 레이블이 함께 등장합니다
        win.play(Create(curve), run_time=0.8)   # 포물선을 그립니다

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 4],   # "get_vertical_lines_to_graph": 수직 점선을 곡선까지 균일하게 끌어올립니다
                                                num_lines=9, color=GREY)   # "num_lines" 매개변수: 점선의 개수
        win.play(Create(vlines), run_time=0.6)   # 수직 점선 그룹을 그립니다
        win.play(FadeOut(vlines), run_time=0.3)   # 할선 그룹을 위한 공간을 만들기 위해 점선을 제거합니다

        group = ax.get_secant_slope_group(x=2.0, graph=curve, dx=1.0,   # "get_secant_slope_group": Δx 수평선 + Δy 수직선 + 할선을 하나의 그룹으로 묶습니다
                                          dx_label="dx", dy_label="dy",   # "dx_label"/"dy_label" 매개변수: 선 옆의 레이블
                                          secant_line_color=GREEN, secant_line_length=4)   # "secant_line_color"/"secant_line_length" 매개변수: 할선 스타일
        win.play(FadeIn(group), run_time=0.8)   # 할선 그룹이 페이드 인합니다
        win.play(Wait(0.6))   # 0.6초 대기합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일:

- `get_vertical_lines_to_graph`는 `x_range=[0,4]` 안에서 `num_lines=9`개의 선을 균일한 간격으로 만들어 각각 x축에서 곡선까지 수직으로 끌어올립니다(`**kwargs`가 스타일을 전달합니다. 예: `color=GREY`).
- `get_secant_slope_group(x=2.0, dx=1.0)`은 `VGroup`을 만듭니다 — 수평 선분 [2,3], 수직 선분 [f(2),f(3)], "dx"/"dy" 텍스트, 그리고 초록색 할선 — 그런 다음 `FadeIn`이 그룹 전체를 화면에 나타나게 합니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> 참고:
>
> - `get_secant_slope_group`의 `secant_line_length`는 데이터 단위가 아니라 **씬 단위**이므로 화면 밖으로 튀어나가지 않도록 작은 값(예: 4)을 주세요.
> - `dx_label` / `dy_label`은 `MathTex`를 거칩니다.

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

x축에서 곡선까지 수직 점선을 균일하게 끌어올려 샘플링 위치를 표시합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 필수 | 대상 곡선 |
| `x_range` | `Sequence[float] \| None` | `None` → 곡선의 전체 범위 | `[x_min, x_max]`, 선분들이 분포되는 구간 |
| `num_lines` | `int` | `20` | 선의 개수 |
| `**kwargs` | — | — | 각 `DashedLine`에 전달됩니다 (`color`, `stroke_width`…) |

---

관련: [함수 그래프](05-Function-Graphs.md) · [도함수, 역도함수, 접선](05c-Derivatives-Antiderivatives-and-Tangents.md) · [넓이와 리만 직사각형](06-Areas-and-Riemann-Rectangles.md)