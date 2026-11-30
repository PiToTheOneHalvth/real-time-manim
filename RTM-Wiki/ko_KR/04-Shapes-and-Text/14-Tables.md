# 테이블

2D 리스트에서 선이 있는 테이블을 생성합니다. `mobject/table.py`에 정의되어 있습니다. 클래스별로 하나의 예제가 있으며, `Table` 예제는 **모든 생성자 매개변수**를 순환합니다. `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable`은 이전에 "별도로 촬영되지 않음"이었으나 이제 추가되었습니다.

> **셀 렌더링 클래스가 "무엇이 들어갈 수 있는지"를 결정합니다**:
>
> - `Table`은 기본적으로 `Paragraph` (일반 텍스트)
> - `MathTable`은 기본적으로 `MathTex` (LaTeX를 거침)
> - `MobjectTable`은 기본적으로 항등 함수 (준비된 객체를 직접 배치)
> - `IntegerTable`/`DecimalTable`은 기본적으로 `Integer`/`DecimalNumber` (**숫자**)
>
> 요소의 타입이 렌더링 클래스와 일치하지 않으면 오류가 발생합니다 (`Text`/`MathTex`에 숫자 요소를 전달하면 `AttributeError` 발생, [행렬](13-Matrices.md)과 동일한 함정).
>
> **`Table`은 `VGroup`을 상속받습니다**: 따라서 모든 일반적인 `VGroup` 기법(`arrange`, `scale`, 전체 색칠, 첨자 인덱싱)이 작동합니다. 테이블 전용 메서드인 `get_cell` / `add_highlighted_cell` / `create`에 대해서는 [테이블 메서드](14b-Table-Methods.md)를 참조하세요.

## 매개변수

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `table` | `list[list]` | 필수 | 2D 콘텐츠 (요소는 `element_to_mobject`에 허용되어야 함) |
| `row_labels` | `list[Mobject] \| None` | `None` | 행 라벨 (예제에서는 두 개의 `Text` 제공) |
| `col_labels` | `list[Mobject] \| None` | `None` | 열 라벨 |
| `top_left_entry` | `Mobject \| None` | `None` | 왼쪽 위 셀; **행 라벨과 열 라벨이 모두 주어졌을 때만 사용 가능** |
| `v_buff` | `float` | `0.8` | 행 간격; 예제에서는 `1.6` 사용 |
| `h_buff` | `float` | `1.3` | 열 간격; 예제에서는 `2.6` 사용 |
| `include_outer_lines` | `bool` | `False` | 가장 바깥쪽 프레임 선을 그릴지 여부; 예제에서는 `include_inner_lines`과 조합하여 비교 |
| `include_inner_lines` | `bool` | `True` | 내부 그리드 선을 그릴지 여부 |
| `add_background_rectangles_to_entries` | `bool` | `False` | **모든 셀**에 배경 추가 |
| `entries_background_color` | `ManimColor` | `BLACK` | 셀별 배경 색상; 예제에서는 `TEAL` 사용 |
| `include_background_rectangle` | `bool` | `False` | **테이블 전체**에 배경 하나 추가 |
| `background_rectangle_color` | `ManimColor` | `BLACK` | 테이블 전체 배경 색상; 예제에서는 `GREEN` 사용 |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | 셀 렌더링 클래스; 예제에서는 `Text`로 전환 |
| `element_to_mobject_config` | `dict` | `{}` | 렌더링 클래스에 전달되는 config (예: `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | 그리드 배열 config; 예제에서는 `{"cell_alignment": UP}` 사용 |
| `line_config` | `dict` | `{}` | 선 스타일; 예제에서는 `{"stroke_width": 4, "color": YELLOW}` 사용 |

메서드: `get_rows()` / `get_columns()` / `get_entries()` (하위 구조 반환), `get_horizontal_lines()` / `get_vertical_lines()` (선 객체 반환), `set_row_colors(*colors)` / `set_column_colors(*colors)` (행/열별 색상), `add_background_to_entries(color)` (이후 모든 셀에 배경 추가).

#### 예제: 15개 생성자 매개변수 + 6개 메서드 순환

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 쓰기

        stage = VGroup()   # 현재 섹션의 테이블 + 캡션: 겹치지 않도록 먼저 이전 섹션을 페이드아웃
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— 기본값: 내부 그리드 선만 그려지고 셀은 Paragraph로 렌더링됨 ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # "table" 매개변수
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines: 외부 프레임과 내부 선 ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # "include_outer_lines / include_inner_lines" 매개변수
        show(t2, "outer=True inner=False")

        # —— line_config: 선 스타일 ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # "line_config" 매개변수
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # "row_labels" 매개변수
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # "col_labels" 매개변수
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # "top_left_entry" 매개변수
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # "v_buff / h_buff" 매개변수
                   arrange_in_grid_config={"cell_alignment": UP},   # "arrange_in_grid_config" 매개변수
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— 두 종류의 배경: 셀별 배경 + 전체 테이블 배경 ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # "add_background_rectangles_to_entries / entries_background_color" 매개변수
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # "include_background_rectangle / background_rectangle_color" 매개변수
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.2)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— 메서드: 행/열/셀 읽기, 행과 열 색칠, 프레임과 내부 선분, 이후 배경 추가 ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # "get_rows / get_columns / get_entries" 메서드
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # "get_horizontal_lines / get_vertical_lines" 메서드
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=0.5)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.3)
        t7.set_column_colors(RED, BLUE)   # "set_column_colors(*colors)" 메서드
        win.play(Write(t7), run_time=0.4)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # "set_row_colors(*colors)" 메서드
        win.play(Write(t7), run_time=0.4)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # "add_background_to_entries(color)" 메서드
        win.play(Write(t7), run_time=0.5)
        win.play(Wait(0.4))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: MathTable —— 수식 테이블 =============================
```

이 코드가 하는 일: 한 번에 하나의 매개변수 또는 매개변수 그룹을 바꾸며, 각 섹션마다 캡션 줄이 있습니다.

- 기본값: 내부 그리드 선만, 셀은 `Paragraph`를 거침.
- `include_outer_lines=True` + `include_inner_lines=False`: 외부 프레임만.
- `line_config`를 굵은 노란색 선으로 변경.
- `row_labels`/`col_labels`/`top_left_entry` 함께 제공.
- `v_buff`/`h_buff` 벌리고 `arrange_in_grid_config={"cell_alignment": UP}` 추가.
- "셀별 배경 `TEAL`" 시연.
- "전체 테이블 배경 `GREEN`" 시연.
- 마지막 섹션에서는 메서드 실행: `get_rows/get_columns/get_entries` 및 `get_horizontal_lines/get_vertical_lines`의 개수를 읽기로 출력한 후, `set_column_colors`, `set_row_colors`, `add_background_to_entries(TEAL)`를 차례로 실행.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> 참고: `top_left_entry`는 **행 라벨과 열 라벨이 모두 주어졌을 때만** 표시됩니다 (테이블이 왼쪽 위 모서리에 자리를 남겨야 함). `set_row_colors`/`set_column_colors`는 "행/열별 색상 칠하기"이며, 이후 호출이 같은 셀에서 이전 호출의 색상을 덮어씁니다.

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | 필수 | 셀 텍스트 (LaTeX 수학 모드를 거치므로 `r"\frac{a}{b}"`를 직접 쓸 수 있음) |
| `element_to_mobject` | `class` | `MathTex` | 셀 렌더링 클래스; 예제에서는 `Text`로 전환 (일반 텍스트 조판으로 변경) |
| 기타 | — | — | `Table`과 완전히 동일 (예제에서는 라벨, `line_config`, `v_buff`/`h_buff`, 셀별 배경 사용) |

#### 예제: 수식 셀 / `Text`로 전환 / 라벨 + 선 스타일 + 간격 + 배경

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 쓰기

        # —— 기본값: 셀이 MathTex(LaTeX 수학 모드)로 렌더링됨 ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True)   # "table" 매개변수
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: Text로 전환 (텍스트로 읽을 수 있는 셀에만 의미 있음) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # "element_to_mobject" 매개변수
                        include_outer_lines=True)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=0.7)

        # —— 나머지 매개변수는 Table과 동일: 라벨, 선, 간격, 배경 ——
        self.clear()   # 무대 비우기: 이전 섹션의 테이블과 캡션을 함께 제거
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(0.4))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: MobjectTable —— 셀 안의 도형 =====================
```

이 코드가 하는 일: 세 블록.

- 왼쪽에서는 네 개의 수식이 `MathTex`로 렌더링됩니다 (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), LaTeX 수학 모드의 조판을 보여줍니다.
- 오른쪽에서는 `element_to_mobject`를 `Text`로 전환하여 같은 셀 콘텐츠를 일반 텍스트로 조판합니다.
- 아래쪽은 전체 구성입니다: 행/열 라벨 + `top_left_entry` 모두 `MathTex`로, 두꺼운 주황색 `line_config`, `v_buff`/`h_buff` 벌리고, `BLUE` 셀별 배경.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> 참고: `MathTable`의 셀 문자열은 **유효한 LaTeX여야 합니다** (이스케이프되지 않은 밑줄, `%` 등은 컴파일 실패). 일반 텍스트를 넣으려면 `Text` 또는 `element_to_mobject=Text`를 사용하세요.

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | 필수 | 각 셀이 준비된 Mobject (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | 항등 함수 | 요소 변환 함수; 예제에서는 `lambda m: m.copy().scale(0.5)`를 주어 균일하게 축소 |
| 기타 | — | — | `Table`과 동일 (예제에서는 `v_buff`/`h_buff`/`line_config` 사용) |

#### 예제: 준비된 객체 배치 / 변환 함수로 축소 / 도형과 텍스트 혼합

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 쓰기

        # —— 기본 element_to_mobject는 항등 함수: 준비된 객체를 직접 배치 ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # "table" 매개변수
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=0.9)

        # —— element_to_mobject: 균일 변환 (여기서는 모든 객체를 절반으로 축소) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # "element_to_mobject" 매개변수
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=0.9)

        # —— 도형 + 텍스트 혼합: 한 셀은 객체, 한 셀은 텍스트 ——
        self.clear()   # 무대 비우기: 이전 섹션의 테이블과 캡션을 함께 제거
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(0.4))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기


# ===== 예제 4: IntegerTable —— 정수 테이블 ========================
```

이 코드가 하는 일: 세 블록.

- 왼쪽에서는 네 개의 도형이 직접 배치됩니다 (원, 사각형, 점, 별).
- 오른쪽에서는 요소를 먼저 크게 만든 후 `element_to_mobject=lambda m: m.copy().scale(0.5)`에 전달합니다. 화면에서 두 그룹이 같은 크기이므로, 이 매개변수가 "각 셀 객체에 대한 변환 함수"임을 보여줍니다.
- 아래쪽은 같은 테이블에 텍스트와 도형을 혼합합니다. 한 셀은 텍스트, 한 셀은 도형.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> 참고: 변환 함수 내부에서는 수정 전에 `m.copy()`를 호출하세요. 전달받은 객체를 직접 수정하면 호출자가 보유한 객체도 변경됩니다. 테이블의 선은 **별도의 객체**이며 셀과 함께 스케일되지 않습니다.

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | 필수 | 정수 데이터 |
| `element_to_mobject` | `class` | `Integer` | 셀 렌더링 클래스; 예제에서는 `DecimalNumber`로 전환 (숫자 요소 허용, `num_decimal_places=0` 사용) |
| 기타 | — | — | `Table`과 동일 (예제에서는 행/열 라벨 + `color` 사용) |

#### 예제: 기본값 / `DecimalNumber`로 전환 / 라벨 및 색상 적용

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 쓰기

        # —— 기본값: 셀이 Integer로 렌더링됨 ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # "table" 매개변수
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: DecimalNumber로 전환 (모든 숫자 요소 허용) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # "element_to_mobject / config" 매개변수
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=0.8)

        # —— 나머지 매개변수는 Table과 동일: 행/열 라벨 + 색상 ——
        self.clear()   # 무대 비우기: 이전 섹션의 테이블과 캡션을 함께 제거
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(0.4))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기


# ===== 예제 5: DecimalTable —— 소수 테이블 =========================
```

이 코드가 하는 일: 세 블록.

- 왼쪽에서는 2×3 정수 테이블이 기본 `Integer`로 렌더링됩니다.
- 오른쪽에서는 `element_to_mobject_config={"num_decimal_places": 0}`과 함께 `DecimalNumber`로 전환되어, 정수 버전과 시각적으로 동일함을 보여줍니다. 두 방식이 동등함을 증명합니다.
- 아래쪽은 행/열 라벨을 추가하고 `v_buff`/`h_buff`를 벌리고, 테이블 전체에 `color=TEAL`을 적용합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> 참고: 숫자 요소를 `Text`/`MathTex`로 전환하지 마세요 (문자열을 요구함). 대신 다른 숫자 클래스로 전환하세요. `color`는 셀과 그리드 선에 동시에 작용합니다.

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | 필수 | 소수 데이터 |
| `element_to_mobject` | `class` | `DecimalNumber` | 셀 렌더링 클래스; 예제에서는 `Integer`로 전환 (반올림 표시) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | 셀 config; 예제에서는 소수점 3자리와 `{"font_size": 40}` 사용 |
| 기타 | — | — | `Table`과 동일 |

#### 예제: 기본값 1자리 / 3자리 / `Integer`로 전환

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 쓰기

        # —— 기본 num_decimal_places=1 ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # "table" 매개변수
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config: 소수점 3자리 ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # "element_to_mobject_config" 매개변수
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: Integer로 전환 (모든 숫자 요소 허용; 여기서는 반올림) ——
        self.clear()   # 무대 비우기: 이전 섹션의 테이블과 캡션을 함께 제거
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # "element_to_mobject" 매개변수
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=0.8)
        win.play(Wait(0.4))   # 결과를 보기 위해 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 세 블록.

- 왼쪽에서는 기본 소수점 1자리.
- 오른쪽에서는 `element_to_mobject_config`를 `{"num_decimal_places": 3}`으로 변경하여 데이터가 더 많은 자릿수를 유지합니다.
- 아래쪽에서는 `element_to_mobject`를 `Integer`로 전환하고 `{"font_size": 40}`을 주어 셀이 반올림됩니다 — 이 테이블 클래스가 "숫자가 기본적으로 어떻게 렌더링되는지"만 결정함을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> 참고: `element_to_mobject_config`는 **전체 교체**입니다 (기본값과 병합되지 않음). 따라서 자릿수를 변경할 때는 `font_size`도 함께 쓰는 것이 가장 안전합니다 (예제가 그렇게 하고 있습니다).

---

관련: [테이블 메서드](14b-Table-Methods.md) · [행렬](13-Matrices.md) · [텍스트](08-Text.md)