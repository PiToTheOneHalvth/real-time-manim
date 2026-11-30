# 안내선과 선 그래프

`Axes`의 "그래프 읽기" 주석 및 "이산 데이터 선 그래프"용 메서드: 곡선/점에 수평·수직 안내선 추가(`get_vertical_line` 등), 그리고 이산 데이터 점으로 선 그래프 그리기(`plot_line_graph`).

## 메서드

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

x축 / y축에서 씬 점까지 안내선을 그립니다(기본값은 `DashedLine`). "그래프 읽기"에서 가장 흔한 주석이며, `get_lines_to_point`는 수평선과 수직선을 한 번에 제공합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | 필수 | 대상 점(보통 `ax.c2p(...)`에서 얻음) |
| `**kwargs` | — | — | `get_line_from_axis_to_point`로 전달됨: `line_func`(예: `Line`), `line_config`(예: `{"dashed_ratio": 0.85}`), `color`, `stroke_width` |

> **반환값**: `Line` / `VGroup`(`play`에 전달하거나 씬에 `add`).

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

위 두 메서드의 일반 버전: 축 번호 `index`에서 `point`까지, 사용자 지정 선 클래스로 선을 그립니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `index` | `int` | 필수 | `0`=x축, `1`=y축 |
| `point` | `Point3DLike` | 필수 | 대상 점 |
| `line_func` | `type[Line]` | `DashedLine` | 선 클래스(예: `Line`, `Arrow`) |
| `line_config` | `dict \| None` | `None` | `line_func`에 전달할 매개변수 |
| `color` | `ParsableManimColor \| None` | mobject의 기본 색상 | 선 색상 |
| `stroke_width` | `float` | `2` | 획 두께 |

> **반환값**: `Line`.

#### 예제: 수직 점선 / 두 선 모두 / 선택한 선 클래스를 사용한 일반 버전

같은 좌표계 위에 세 종류의 안내선을 차례로 그립니다: x축에서 한 점까지 파란색 수직 점선, 회색 수평·수직 선 쌍, 그리고 y축에서 한 점까지 녹색 **실선**(`line_func=Line`을 사용한 일반 버전).

```python
from real_time_manim import Scene, Axes, Dot, Line, Text, \
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써 넣습니다

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # 눈금 숫자가 있는 좌표계
        p = ax.c2p(2, 1.5)   # 대상 점: 데이터 좌표 (2, 1.5)
        dot = Dot(p, color=RED)   # 대상 점 도트
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": x축에서 점까지 수직 점선
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": 수평선과 수직선 안내선 모두
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": 선택한 선 클래스를 사용한 일반 버전
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # y축(index=1)에서 점까지 실선을 당깁니다
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 메서드 설명 라벨
        win.play(Create(ax), run_time=0.8)   # 좌표계를 그립니다
        win.play(FadeIn(lab), run_time=0.3)   # 설명 라벨이 페이드 인합니다
        win.play(FadeIn(dot), run_time=0.3)   # 대상 점이 페이드 인합니다
        win.play(Create(vline), run_time=0.6)   # 파란색 수직 점선이 x축에서 점까지 자라납니다
        win.play(Create(both), run_time=0.6)   # 회색 수평·수직 안내선
        win.play(Create(solid), run_time=0.6)   # 녹색 실선이 y축과 점을 연결합니다
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 빨간 점이 데이터 좌표 (2, 1.5)에 고정되고, `get_vertical_line`이 **x축**에서 위로 점선을 내립니다; `get_lines_to_point`는 (-3, -1)에서 수평선과 수직선을 한 번에 제공합니다; 마지막으로 일반 버전 `get_line_from_axis_to_point(1, ...)`이 **y축**(`index=1`)에서 (3, -2)까지 **실선**(`line_func=Line`)을 당깁니다. 세 메서드의 결과물은 모두 `Create`가 직접 그릴 수 있는 일반적인 `Line` 계열 객체입니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> 참고:
>
> - 안내선의 기준점은 데이터 좌표가 아니라 **씬 점**입니다: 먼저 `ax.c2p(...)`를 호출한 다음 전달하세요.
> - `get_vertical_line`은 항상 x축에서 시작합니다. y축에서 시작하려면 `index=1`인 일반 버전을 사용하세요.

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

**이산 데이터 점**들로 선 그래프를 그립니다(함수 샘플링이 아님). 각 점은 `c2p`로 변환된 후 직선 선분으로 연결되며, 기본적으로 모든 꼭짓점에 `Dot`이 배치됩니다. `VDict`을 반환하며, 폴리라인은 `line_graph["line_graph"]`, 점들은 `line_graph["vertex_dots"]`입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | 필수 | x 데이터 |
| `y_values` | `Iterable[float]` | 필수 | y 데이터(반드시 x와 길이가 같아야 함) |
| `z_values` | `Iterable[float] \| None` | `None` (모두 0) | 3D 데이터 |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | 폴리라인 색상 |
| `add_vertex_dots` | `bool` | `True` | 꼭짓점 점을 그릴지 여부 |
| `vertex_dot_radius` | `float` | `0.08` | 점 반지름 |
| `vertex_dot_style` | `dict \| None` | `None` | `Dot`에 전달할 스타일 |
| `**kwargs` | — | — | 폴리라인 `VGroup`에 전달됨(예: `stroke_width=4`) |

> **반환값**: `VDict`(키 `"line_graph"`은 폴리라인, `"vertex_dots"`는 점들).

#### 예제: `plot_line_graph` 이산 선 그래프

네 개의 이산 데이터 점이 금색 폴리라인(획 두께 4)으로 연결된 다음, 꼭짓점 점들이 페이드 인합니다. 두 선분 사이의 "모서리"가 바로 데이터 점입니다.

```python
from real_time_manim import Scene, Axes, Text, \
    YELLOW, GREY_B, UP, DOWN, GOLD_E, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 써 넣습니다

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # 제1사분면 좌표계
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": 이산 데이터 점들을 연결합니다(함수 샘플링이 아님)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # "line_color"/"stroke_width" 매개변수: 폴리라인 색상과 획 두께
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 매개변수 설명 라벨
        win.play(Create(ax), run_time=0.7)   # 좌표계를 그립니다
        win.play(FadeIn(lab), run_time=0.3)   # 설명 라벨이 페이드 인합니다
        win.play(Create(lg["line_graph"]), run_time=1.0)   # 폴리라인 자체(반환된 VDict의 "line_graph" 키)
        win.play(FadeIn(lg["vertex_dots"]), run_time=0.5)   # 꼭짓점 점들("vertex_dots" 키)
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `plot_line_graph`는 네 개의 데이터 점 `(0,1) (1.5,3) (2.8,4) (4,2.5)`을 받아 각각을 `c2p`로 변환하고 직선 선분으로 연결합니다. 즉 **이산 폴리라인**을 그리고 점 사이 보간은 하지 않으므로 "모서리"가 곧 데이터 점입니다. 반환값은 `VDict`입니다. `lg["line_graph"]`에서 폴리라인을, `lg["vertex_dots"]`에서 꼭짓점 점들을 가져오며, 둘을 따로 애니메이션할 수 있습니다(예제에서는 선을 먼저 그린 다음 점들을 켭니다).

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> 참고: `x_values`/`y_values`는 반드시 길이가 같아야 합니다(내부적으로 `zip(strict=True)`이며, 길이가 다르면 `ValueError`가 발생합니다). 부드러운 곡선이 필요하면 [`ax.plot`](05-Function-Graphs.md)을 대신 사용하세요.

---

관련: [2차원 좌표계](02-Axes.md) · [좌표 변환](03-Coordinate-Conversion.md) · [플롯 라벨과 보조선](05b-Plot-Labels-and-Helper-Lines.md)