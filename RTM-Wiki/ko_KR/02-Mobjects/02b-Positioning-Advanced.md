# 위치 지정 (고급)

배치, 그리드, 감싸기, 좌표 미세 조정 — `next_to`보다 대량 배치에 더 잘 맞는 도구들입니다. 아래의 모든 메서드는 `self`를 반환합니다.

## 매개변수

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `direction` | 벡터 | — | 가장자리/모서리 방향, **단위 벡터일 필요 없음**. `UP` / `LEFT` 같은 가장자리 방향(모서리로 스냅) 또는 `UL` / `DR` 같은 대각선 방향(모서리로 스냅)을 **허용**합니다 |
| `buff` | `float` | `0.5` | 여백. 실제 이동량은 `buff * direction`을 빼므로, 단위가 아닌 방향 벡터는 성분별로 여백을 스케일링합니다 |

> **반환값**: `self`. 자신의 `direction` 임계점을 `sign(direction) × (frame_x_radius, frame_y_radius)`에 정렬합니다 — `to_edge` / `to_corner` (참고: [02-Positioning](02-Positioning.md))는 이를 감싼 두 개의 래퍼입니다.

#### 예제: `align_on_border`로 가장자리와 모서리에 스냅

빨간 사각형은 위쪽 가장자리에, 파란 사각형은 오른쪽 아래 모서리에 각각 여백 0.4로 스냅됩니다.

```python
from real_time_manim import Scene, Square, \
    RED, BLUE, UP, DR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        a = Square(color=RED, side_length=0.9)   # 위쪽 가장자리의 사각형
        b = Square(color=BLUE, side_length=0.9)   # 오른쪽 아래 모서리의 사각형
        a.align_on_border(UP, buff=0.4)   # 임계점이 위쪽 테두리로 스냅, 여백 0.4
        b.align_on_border(DR, buff=0.4)   # 임계점이 오른쪽 아래 모서리로 스냅
        self.add(a, b)   # 씬에 추가
        win.play(FadeIn(a), FadeIn(b), run_time=0.6)   # 두 사각형 페이드 인
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 같은 크기의 두 사각형이 각각 제자리로 스냅합니다 — 빨간 사각형은 `direction=UP`으로 위쪽 가장자리 중점이 프레임 상단 테두리에서 0.4 안쪽으로 이동하고, 파란 사각형은 `direction=DR`로 오른쪽 아래 모서리가 오른쪽 아래 방향 경계에 스냅됩니다. 내부적으로 `to_edge` / `to_corner`가 하는 일이지만, 여기서는 방향을 한 번에 주어 두 메서드로 나누지 않았습니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> 참고: `buff * direction` 구현 세부 사항 때문에 단위 벡터가 아닌 벡터(예: `UP * 2`)는 여백을 두 배로 만듭니다. 방향 벡터를 부호로만 사용한다면 정규화하세요. 일상적으로는 `to_edge` / `to_corner`로 바로 가는 것이 더 간단합니다.

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | 목표 좌표 (델타가 아닌 절대값) |
| `dim` | `int` | — | **오직** `0`=x, `1`=y, `2`=z (`set_coord` 전용) |
| `direction` | 벡터 | `ORIGIN` | 어느 임계점이 해당 좌표를 향할지: 기본값은 중심; `LEFT`는 "왼쪽 가장자리의 x를 이 값으로 설정"을 의미 |

> **반환값**: `self`. `set_x` / `set_y` / `set_z`는 `set_coord`에 고정 `dim`을 준 것입니다. 한 축만 변하고 나머지는 유지됩니다. 업데이터 작성 시 `get_x`와 함께 쓰면 편리합니다.

#### 예제: `set_x` / `set_y` / `set_coord`로 축별 좌표 설정

세 단계로 사각형은 x를 -3으로, y를 1.5로 설정한 뒤 `set_coord`로 x를 2.5로 설정합니다. 마지막으로 `direction=LEFT`는 왼쪽 가장자리만 적용하고, z 변경은 콘솔에 출력됩니다.

```python
from real_time_manim import Scene, Square, \
    BLUE, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # 파란 사각형
        self.add(sq)   # 씬에 추가
        win.play(sq.animate.set_x(-3.0), run_time=0.5)   # set_x: x를 -3으로, y는 그대로
        win.play(sq.animate.set_y(1.5), run_time=0.5)   # set_y: y를 1.5로, x는 그대로
        win.play(sq.animate.set_coord(2.5, 0), run_time=0.5)   # set_coord: dim=0, 즉 x를 2.5로
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: 왼쪽 가장자리의 x를 0으로 (중심은 0.6에서 멈춤)
        sq.set_z(0.5)   # set_z: z 좌표 변경, 2D 프레임에서는 보이지 않음
        print("get_z =", sq.get_z())   # z가 실제로 0.5가 되었는지 확인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 파란 사각형이 세 단계로 좌표를 "설정"합니다 — `set_x(-3)`은 x만 이동, `set_y(1.5)`는 y만 이동, `set_coord(2.5, 0)`은 `set_x(2.5)`와 동일합니다. 그 다음 `set_x(0.0, direction=LEFT)`는 **왼쪽 가장자리**의 x를 0으로 향하게 하여 사각형의 중심이 0이 아닌 0.6에서 멈춥니다. 마지막으로 `set_z(0.5)`는 z축을 변경합니다 — 2D 프레임에서는 보이지 않으며, 콘솔에 `get_z`를 출력하여 실제로 적용되었는지 확인합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> 참고: 이들은 **절대 좌표**입니다 (`set_x(2)` = x가 2가 됨). `shift`의 상대 이동과 혼동하지 마세요. `direction`으로 가장자리/모서리를 기준으로 설정할 수 있어 "왼쪽 가장자리를 가이드 선에 맞추기" 같은 레이아웃에 유용합니다. 아무것도 전달하지 않으면 중심을 사용합니다.

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `direction` | 벡터 | `RIGHT` | 배치 방향. `RIGHT`(행), `DOWN`(열) 등을 **허용**합니다 |
| `buff` | `float` | `0.25` | 이웃 간 간격 |
| `center` | `bool` | `True` | 배치 후 전체 그룹을 원점으로 이동할지 여부; `False`면 현재 위치 유지 |
| `**kwargs` | `Any` | — | 각 `next_to`에 전달 (예: `aligned_edge=`) |

> **반환값**: `self`. 각 자식을 순서대로 이전 자식에 `next_to`로 배치합니다. 대량 레이아웃의 첫 번째 선택입니다.

#### 예제: `arrange`로 행과 열 배치, 그리고 `center`

세 사각형이 먼저 가운데 정렬된 행으로 줄을 서고, 이어 열(간격 0.6)로 애니메이션되며, 마지막으로 `center=False`로 제자리에서 다시 행으로 배치됩니다.

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, BLUE, GREEN, RIGHT, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # 세 사각형
        row.arrange(RIGHT, buff=0.35)   # 기본 center=True: 전체를 가운데 정렬
        self.add(row)   # 씬에 추가
        win.play(FadeIn(row), run_time=0.5)   # 행 페이드 인
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=0.6)   # 열로 변경, 간격 0.6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=0.6)   # center=False: 재정렬 안 함
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 세 사각형이 기본 매개변수(`center=True`, 행이 프레임 중앙으로 이동)로 먼저 행을 이룹니다. 그 다음 `arrange(DOWN, buff=0.6)`이 재생되며 세 사각형이 열로 바뀌면서 서로 가까워집니다. 마지막으로 `arrange(RIGHT, buff=1.0, center=False)`가 다시 행으로 배치합니다 — `center=False`이므로 행은 재정렬되지 않고 열이 있던 자리에서 그대로 퍼집니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> 참고: `arrange`는 항상 **현재** 자식 순서대로 배치합니다 — 순서를 고정하려면 먼저 `sort`하거나 생성 시점에 정렬하세요 (참고: [11b-Misc-APIs](11b-Misc-APIs.md)). `**kwargs`는 인접한 모든 쌍의 `next_to`에 전달되므로, `aligned_edge=DOWN` 등으로 행 전체를 아래쪽 가장자리로 정렬할 수 있습니다.

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` 또는 `None` | `None` | 행/열 개수; 하나만 주면 다른 하나는 자동으로 채워지고, 둘 다 주지 않으면 정사각형에 가깝게 추론됩니다; `rows*cols`가 모든 요소를 담지 못하면 `ValueError` 발생 |
| `buff` | `float` 또는 `(행, 열)` 튜플 | `0.25` | 셀 간격; 튜플 형태는 행 간격과 열 간격을 따로 지정 |
| `cell_alignment` | 벡터 | `ORIGIN` | 셀 내 요소의 정렬 |
| `row_alignments` | `str` 또는 `None` | `None` | 행별 정렬: `"u"` 위 / `"c"` 가운데 / `"d"` 아래 |
| `col_alignments` | `str` 또는 `None` | `None` | 열별 정렬: `"l"` 왼쪽 / `"c"` 가운데 / `"r"` 오른쪽 |
| `row_heights` | iterable 또는 `None` | `None` | 행별 높이; `None`이면 해당 행에서 가장 큰 요소 사용 |
| `col_widths` | iterable 또는 `None` | `None` | 열별 너비; `None`이면 해당 열에서 가장 넓은 요소 사용 |
| `flow_order` | `str` | `"rd"` | 채우는 순서. `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul`을 **허용** (r=오른쪽, l=왼쪽, d=아래, u=위) |

> **반환값**: `self`. 자식들은 "채우는 순서"에 따라 하나씩 그리드 셀에 배치됩니다. 색상 순서가 채우는 순서입니다.

#### 예제: `arrange_in_grid` 그리드와 `flow_order`

서로 다른 색의 여섯 사각형이 먼저 2×3(행 간격 0.4, 열 간격 0.8)으로 배치되고, 그 다음 열 기준으로 3×2로 애니메이션됩니다 — 각 색상이 어디에 가는지가 `flow_order`의 효과입니다.

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # 여섯 색 = 채우는 순서
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # 여섯 사각형
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2행 3열, 행 간격 0.4, 열 간격 0.8
        self.add(cells)   # 씬에 추가
        win.play(FadeIn(cells), run_time=0.6)   # 그리드 페이드 인: 첫 행에 빨강, 주황, 노랑
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=0.7)   # 3행 2열, 열 기준 채우기
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 여섯 색 사각형이 "빨강, 주황, 노랑, 초록, 파랑, 보라" 순서로 그룹에 들어옵니다. 첫 번째 `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))`는 기본 `flow_order="rd"`로 행 우선 채우기를 합니다 — 빨강, 주황, 노랑이 첫 행에 옵니다. 두 번째는 `rows=3, cols=2, flow_order="dr"`로 애니메이션되어 열 우선 아래 방향으로 채우므로, 빨강과 초록이 한 열, 주황과 파랑이 다른 열, 노랑과 보라가 또 다른 열이 됩니다. 채우는 순서를 확인하려면 각 색상이 어디에 놓이는지 보는 것이 가장 명확합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> 참고:
>
> - `rows*cols`는 모든 자식을 담을 수 있어야 하며, 그렇지 않으면 즉시 `ValueError`가 발생합니다.
> - 요소 크기가 다를 때는 `row_heights` / `col_widths` 또는 `cell_alignment`로 미세 조정하세요. 그렇지 않으면 셀 크기는 가장 큰 요소에 맞춰집니다.
> - `buff`가 튜플이면 "(행 간격, 열 간격)"입니다. `(열, 행)`으로 추측하지 마세요.

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 감싸거나 참조할 대상 |
| `dim_to_match` | `int` | `0` | 맞출 차원: `0` 너비, `1` 높이, `2` 깊이 |
| `stretch` | `bool` | `False` | `False`이면 균일하게 스케일링하여 맞춤; `True`이면 너비와 높이를 독립적으로 늘림 (왜곡됨) |
| `buff` | `float` | `0.25` | 감싸기 여백 (`surround` 전용) |

> **반환값**: `self`. `surround`는 자신이 대상을 감싸도록 만듭니다 (중심 동일, 대상 크기에 `dim_to_match` 차원을 따라 여백을 더한 크기). `replace`는 자신을 대상과 같은 크기와 중심으로 만듭니다 (종종 배경 패널로 사용).

#### 예제: `surround`로 프레임 감싸기 및 `replace`로 배경 패널

텍스트 조각이 먼저 빨간 프레임으로 `surround`에 의해 감싸지고, 그 다음 파란 사각형이 `replace`로 늘어나 같은 크기의 반투명 배경이 됩니다.

```python
from real_time_manim import Scene, Rectangle, Text, \
    RED, BLUE, YELLOW
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        txt = Text("target", font_size=36, color=YELLOW)   # 감싸질 텍스트
        self.add(txt)   # 씬에 추가
        frame = Rectangle(color=RED)   # 빈 사각형
        frame.surround(txt, buff=0.25)   # surround: 너비 기준으로 텍스트 감싸기, 여백 0.25
        self.add(frame)   # 씬에 추가
        win.play(FadeIn(frame), run_time=0.5)   # 프레임 페이드 인
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # 작은 사각형
        panel.replace(txt, stretch=True)   # replace: 같은 중심, 너비와 높이를 독립적으로 늘려 텍스트에 맞춤
        self.add(panel)   # 씬에 추가
        win.play(FadeIn(panel), run_time=0.5)   # 배경 페이드 인
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 노란 텍스트 `target`이 화면에 등장한 후, 빈 빨간 사각형 `surround(txt, buff=0.25)`가 텍스트를 감싸는 프레임이 됩니다 (너비 기준으로 맞추고 기본 균일 스케일링). 그 다음 작은 파란 사각형 `replace(txt, stretch=True)`는 너비와 높이를 **각각** 텍스트의 경계 상자에 맞게 늘려 중심이 일치하며 텍스트 뒤의 반투명 배경이 됩니다. 두 메서드 모두 "다른 대상을 자로 삼아 자신을 측정"합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> 참고:
>
> - `stretch=False`(기본값)이면 균일 스케일링이므로, 넓고 납작한 텍스트를 `surround`하면 텍스트보다 훨씬 높은 상자가 생깁니다. 꼭 맞게 하려면 `stretch=True`(상자가 왜곡됨)를 사용하거나 `dim_to_match=0`과 `buff`를 조정하세요.
> - `replace`에는 `buff`가 없습니다. 조금 더 큰 배경 패널이 필요하면 먼저 `replace`한 다음 `stretch_to_fit_width(width + 2*buff)`를 사용하세요.

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start` | 점 | — | 목표 시작 좌표 |
| `end` | 점 | — | 목표 끝 좌표 |

> **반환값**: `self`. 내부적으로 "길이로 스케일 + 포함 각도로 회전 + 이동"의 3중 작업을 수행하여 자신의 시작과 끝을 두 점에 **정확히** 고정합니다. 닫힌 경로(시작=끝, 예: `Circle`)의 경우 `start`로만 이동하고 경고를 출력합니다 — 맞출 방향이 없기 때문입니다.

#### 예제: `put_start_and_end_on`으로 양 끝 고정

수평선의 양 끝이 두 빨간 점에 정확히 고정됩니다 (스케일 + 회전 + 이동이 한 번의 호출로).

```python
from real_time_manim import Scene, Line, Dot, \
    BLUE, RED, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # 초기: 길이 4의 수평선
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # 목표 시작점
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # 목표 끝점
        self.add(line, p1, p2)   # 씬에 추가
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=0.7)   # 스케일 + 회전 + 이동으로 양 끝을 두 점에 고정
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 길이 4의 수평 파란 선, 그리고 목표 시작과 끝을 표시하는 두 빨간 점이 있습니다. `put_start_and_end_on(p1, p2)`는 한 번의 호출로 세 가지를 수행합니다: "목표 길이 / 현재 길이" 비율로 균일하게 스케일링하고, 시작점을 중심으로 목표 방향으로 회전한 뒤, 시작점이 p1에 닿도록 이동합니다 — 애니메이션이 끝나면 선의 양 끝이 정확히 두 빨간 점 위에 놓입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> 참고: 순서는 "시작점 기준 스케일 → 시작점 기준 회전 → 이동"입니다. 이는 **경로형** 객체(`Line`, `Arrow`, `Arc`)에 가장 효과적입니다. `Circle`과 같은 닫힌 경로는 `get_start()==get_end()`이므로 이동만 하고 `put_start_and_end_on has been called on a closed loop` 경고를 출력합니다. 원 크기를 조절하려면 `scale` / `surround`를 사용하세요.

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | 내부 `to_edge`에 전달 (예: `buff=`); `is_off_screen`은 인자를 받지 않음 |

> **반환값**: `shift_onto_screen`은 `self`, `is_off_screen`은 `bool`을 반환합니다. 전자는 **화면 밖** 가장자리만 끌어옵니다 (이미 보이는 면은 건드리지 않음). 후자는 객체가 **완전히** 화면 밖일 때만 `True`입니다 — 어떤 조각이라도 보이면 `False`입니다.

#### 예제: 화면 안으로 끌어오기 및 확인

사각형이 먼저 화면 밖으로 멀리 이동되고(`is_off_screen=True`), `shift_onto_screen`이 왼쪽 가장자리 안으로 끌어오고, 확인 결과가 다시 출력됩니다.

```python
from real_time_manim import Scene, Square, \
    RED, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=RED, side_length=1.2)   # 빨간 사각형
        sq.shift(LEFT * 12)   # 화면 밖 멀리 이동
        print("is_off_screen =", sq.is_off_screen())   # True: 완전히 화면 밖
        self.add(sq)   # 씬에 추가
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=0.7)   # 화면 안으로 끌어오기, 여백 0.5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 빨간 사각형이 먼저 `shift(LEFT * 12)`로 화면 밖으로 던져집니다 (이 시점에 `is_off_screen = True`가 출력되고 화면에는 아무것도 보이지 않습니다). `shift_onto_screen(buff=0.5)`가 재생되면 사각형이 화면 안으로 미끄러져 들어옵니다 — 이 메서드는 경계를 벗어난 가장자리만 이동시키므로, 사각형은 중앙으로 점프하지 않고 왼쪽 가장자리에서 0.5의 여백을 두고 멈춥니다. 다시 끌어온 후에는 `is_off_screen = False`가 다시 출력됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> 참고:
>
> - `shift_onto_screen`은 "가운데 정렬" 또는 "완전히 보임"을 보장하지 않습니다 — **가장자리 중점을 통해** 가장자리별로 끌어오므로, 너무 큰 객체는 끌어온 후에도 네 면이 모두 화면 밖일 수 있습니다.
> - `is_off_screen`도 네 경계 상자 가장자리를 기준으로 합니다.
> - 이들도 카메라 뷰파인더가 아닌 프레임(`config`)을 참조합니다.

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | 간격 배율: `>1`이면 넓히고, `<1`이면 좁힙니다 |
| `**kwargs` | `Any` | — | 내부 `scale`에 전달 (예: `about_point=`이 퍼지는 기준점 설정) |

> **반환값**: `self`. 구현은 "전체 그룹을 `factor`로 스케일 + 각 자식을 `1/factor`로 스케일"입니다: 자식 **위치**는 확대되지만 **크기**는 상쇄되어 간격만 변하고 크기는 변하지 않습니다.

#### 예제: `space_out_submobjects`로 넓히고 좁히기

거의 붙어 있는 세 사각형이 먼저 1.8배로 퍼지고(크기 불변), 그 다음 0.5배로 다시 좁혀집니다.

```python
from real_time_manim import Scene, VGroup, Square, \
    BLUE, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # 세 사각형
        g.arrange(RIGHT, buff=0.05)   # 거의 붙음
        self.add(g)   # 씬에 추가
        win.play(g.animate.space_out_submobjects(1.8), run_time=0.6)   # factor>1: 간격만 퍼지고 사각형은 커지지 않음
        win.play(g.animate.space_out_submobjects(0.5), run_time=0.6)   # factor<1: 좁힘
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 나란히 있는 세 파란 사각형이 먼저 `space_out_submobjects(1.8)`를 재생합니다 — 전체 그룹 중심을 기준으로 자식 **위치**가 1.8배 확대되는 반면 **크기**는 정확히 상쇄되어 사각형이 커지지 않고 간격만 벌어집니다. 그 다음 `factor=0.5`로 다시 좁혀집니다. 퍼지는 기준점으로 모서리를 사용하려면 `about_point=`를 전달하면 내부 `scale`로 전달됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> 참고: 구현은 전체 그룹을 먼저 확대한 다음 각 자식을 다시 축소하므로, 자식 간 **상대 레이아웃**이 `factor`만큼 균일하게 확대됩니다 — 행을 퍼뜨리면 열 방향도 함께 확대됩니다. 또한 자식 자신의 스케일링은 두 스케일링이 같은 기준점을 사용할 때만 상쇄되므로, `about_point` 외에 다른 스케일 인자를 추가하면 결과를 주의해서 보세요.

---

관련: [Positioning](02-Positioning.md) · [Scaling, Rotation and Stretching](04-Scaling-Rotation-and-Stretching.md)