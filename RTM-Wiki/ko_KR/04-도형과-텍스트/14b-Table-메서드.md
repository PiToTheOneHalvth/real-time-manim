# Table 메서드

[테이블](14-테이블.md)의 네 가지 인스턴스 메서드입니다. 셀에 하이라이트 블록 추가하기, 셀 꺼내기, "이미 하이라이트된" 배경 블록 가져오기, 테이블 자체의 정렬된 등장 애니메이션입니다. 메서드마다 예제 하나씩.

> **위치 `pos`는 `(row, column)`이며 1부터 시작합니다**: `(1, 1)`은 왼쪽 위 셀입니다. Python 인덱싱(0부터 시작)과 달리, 네 메서드 모두 이 동일한 좌표계를 사용합니다.

## 매개변수

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | 셀 위치 `(row, column)`, 1부터 시작; 예제에서는 `(1, 2)`와 `(2, 1)`에 하나씩 추가합니다 |
| `color` | `ManimColor` | `YELLOW` | 하이라이트 블록 색; 예제에서는 `YELLOW` / `BLUE` 사용 |
| `**kwargs` | `Any` | — | 배경 블록(`BackgroundRectangle`)에 전달됩니다; 예제에서는 `fill_opacity=0.4` 사용 |

테이블에 **배경 하이라이트**를 제자리에서 추가하고 테이블 자신을 반환합니다(체이닝 가능). 그러면 하이라이트 블록이 테이블과 함께 변형됩니다.

#### 예제: 두 셀, 두 색, `fill_opacity` 추가

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만듭니다
        win.scene = self   # 이름이 "self"인 manim 씬을 이름이 "win"인 RTM 창에 바인딩합니다
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 씁니다

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos는 (row, column) (1부터 시작) 로 찾고, color는 하이라이트 블록의 색입니다 ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # "pos / color" 매개변수
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs는 배경 블록에 전달됩니다 (예: fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # "**kwargs" 매개변수
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 멈춥니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 2: get_cell / get_highlighted_cell —— 셀 꺼내기 =====
```

이 코드가 하는 일: 먼저 2×2 테이블을 배치한 다음 `add_highlighted_cell((1, 2), color=YELLOW)`로 오른쪽 위 셀을 하이라이트합니다. 그 다음 `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)`로 왼쪽 아래 셀을 하이라이트하고 반투명하게 만듭니다 — `**kwargs`가 배경 블록에 그대로 전달됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> 참고: 하이라이트 블록은 테이블의 **하위 객체**이므로 나중에 테이블에 `scale`/`shift`/`set_row_colors`를 적용하면 함께 움직입니다. 같은 셀에 반복 호출하면 새로운 배경 블록이 쌓입니다(기존 블록을 대체하지 않습니다).

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | 셀 위치 `(row, column)`, 1부터 시작; 예제에서는 `(1, 2)` 사용 |
| `**kwargs` | `Any` | — | 반환되는 `Polygon`에 전달됩니다 (예: `color=`, `fill_opacity=`) |

셀의 **다각형**(`Polygon`)을 반환하며, 이를 단독으로 색칠하거나 애니메이션할 수 있습니다 — "이 셀의 테두리/채우기만 하이라이트"할 때 좋습니다.

#### 예제: 셀 꺼내서 단독으로 색칠하기

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만듭니다
        win.scene = self   # 이름이 "self"인 manim 씬을 이름이 "win"인 RTM 창에 바인딩합니다
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 씁니다

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: 셀 다각형을 가져와서 단독으로 스타일 변경 ——
        cell = t.get_cell((1, 2))   # "pos" 매개변수
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: "이미 하이라이트된" 배경 블록을 직접 가져오기 ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # "pos / color" 매개변수
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 멈춥니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 3: create —— 테이블의 정렬된 등장 애니메이션 ========
```

이 코드가 하는 일: 2×2 테이블을 만든 후 `cell = t.get_cell((1, 2))`로 오른쪽 위 셀의 다각형을 꺼내고, `cell.animate.set_fill(RED, 0.45)`로 그 셀만 빨간색으로 칠합니다. 그 다음 `get_highlighted_cell((2, 2), TEAL)`로 오른쪽 아래 셀의 배경 블록을 직접 가져와 페이드 인합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> 참고: `get_cell`은 **셀 다각형**(보이는 획이 있음)을 반환하며, `get_highlighted_cell`의 **배경 사각형**과는 다릅니다. "배경색이 있는 셀"을 원한다면 후자가 더 쉽습니다(`BackgroundRectangle`의 `buff`/`fill_opacity`를 알아서 처리해 줍니다).

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | 셀 위치 `(row, column)`, 1부터 시작; 예제에서는 `(2, 2)` 사용 |
| `color` | `ManimColor` | `YELLOW` | 배경 블록 색; 예제에서는 `TEAL` 사용 |
| `**kwargs` | `Any` | — | `BackgroundRectangle`에 전달됩니다 (예: `fill_opacity=`, `buff=`) |

**배경 사각형** 객체를 반환합니다(테이블에 자동으로 추가되지 않습니다; `FadeIn`/`add`는 직접 해야 합니다). 먼저 객체를 잡아두고 언제 보여줄지 결정하고 싶을 때 좋습니다.

#### 예제: 배경 블록을 가져와 페이드 인하기

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만듭니다
        win.scene = self   # 이름이 "self"인 manim 씬을 이름이 "win"인 RTM 창에 바인딩합니다
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 씁니다

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: 셀 다각형을 가져와서 단독으로 스타일 변경 ——
        cell = t.get_cell((1, 2))   # "pos" 매개변수
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: "이미 하이라이트된" 배경 블록을 직접 가져오기 ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # "pos / color" 매개변수
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 멈춥니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 3: create —— 테이블의 정렬된 등장 애니메이션 ========
```

이 코드가 하는 일: 이전 항목과 같은 씬의 후반부입니다 — `hl = t.get_highlighted_cell((2, 2), color=TEAL)`로 오른쪽 아래 셀의 배경 블록을 가져온 후 `win.play(FadeIn(hl))`로 나타나게 합니다. 반환되는 것이 일반 mobject이므로 먼저 `hl.set_opacity(0)`을 하고 나중에 애니메이션할 수도 있습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> 참고: 반환되는 객체는 테이블에 **자동으로 추가되지 않습니다** — 하이라이트가 테이블과 함께 변형되도록 하려면 `t.add(hl)`을 수행하세요. 일시적으로만 보여주려면 직접 `FadeIn` 하면 됩니다.

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | 그룹(선 / 라벨 / 셀) 사이의 지연 비율; 예제의 `0.15`는 거의 동시에 나타나게 합니다 |
| `line_animation` | `class` | `Create` | 그리드 선의 등장 애니메이션; 예제에서는 `Write`로 전환합니다 |
| `label_animation` | `class` | `Write` | 행과 열 라벨의 등장 애니메이션 |
| `element_animation` | `class` | `Create` | 셀 내용의 등장 애니메이션 |
| `entry_animation` | `class` | `FadeIn` | 전체 셀 항목에 대한 애니메이션 |
| `**kwargs` | `Any` | — | 내부 `AnimationGroup`에 전달됩니다 (예: `run_time=`) |

`win.play(...)`에 바로 전달할 수 있는 **`AnimationGroup`**을 반환합니다 — `Create(table)`보다 "선 먼저, 그 다음 쓰기"의 계층감을 더 잘 줍니다.

#### 예제: 기본 `create()`와 `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만듭니다
        win.scene = self   # 이름이 "self"인 manim 씬을 이름이 "win"인 RTM 창에 바인딩합니다
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 씁니다

        # —— 기본 create(): 선은 Create, 라벨은 Write, 요소는 Create, 항목은 FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation 교체 가능 ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # "lag_ratio / line_animation" 매개변수
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 첫 번째 테이블은 단순히 `win.play(t1.create())`로 기본 "선 → 라벨 → 셀" 순서를 보여줍니다. 두 번째 테이블은 `t2.create(lag_ratio=0.15, line_animation=Write)`로 전환합니다 — `lag_ratio`를 낮추면 그룹이 거의 동시에 시작하고, 선은 `Write`의 쓰는 느낌을 얻습니다. 둘의 대비가 매우 뚜렷합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> 참고: `create()`는 **애니메이션 그룹**을 반환하며 테이블 자체를 반환하지 않습니다 — 테이블 객체는 먼저 만들어져 있어야 합니다(`win.play` 전에 테이블을 씬에 `add`하지 마세요. 두 번 나타납니다).

---

관련: [테이블](14-테이블.md) · [행렬](13-행렬.md) · [Text](08-Text.md)
