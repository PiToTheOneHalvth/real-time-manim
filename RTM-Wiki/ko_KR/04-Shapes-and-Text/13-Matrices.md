# 행렬

2D 리스트를 괄호가 있는 행렬로 렌더링합니다(`mobject/matrix.py`): 괄호는 LaTeX로, 요소는 기본적으로 `MathTex`로 렌더링됩니다. 함수마다 예제가 하나씩 있고, `Matrix` 예제는 **생성자의 모든 매개변수**를 순환합니다.

> **`font_size`는 행렬 매개변수가 아닙니다**: `Matrix(..., font_size=40)`는 `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'`를 발생시킵니다(`**kwargs`는 결국 `Mobject.__init__`에 도달합니다).
> 요소 글꼴 크기를 조정하려면 `element_to_mobject_config={"font_size": …}`를 사용하세요.
> 요소가 **숫자**일 때 `element_to_mobject`를 `Text`/`MathTex`로 바꾸지 마세요(둘 다 문자열을 요구하며, `Text(1.2)`는 `AttributeError: 'int' object has no attribute 'find'`를 발생시킵니다); 숫자 요소에는 `DecimalNumber`/`Integer`를 사용하세요.

## 매개변수

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 필수 | 2D 데이터; 요소는 문자열(기본적으로 `MathTex`로 렌더링됨) 또는 숫자로 제공됩니다 |
| `v_buff` | `float` | `0.8` | 행 간격; 예제의 `1.6`은 비교를 위해 더 벌립니다 |
| `h_buff` | `float` | `1.3` | 열 간격; 예제에서는 `2.6`을 사용합니다 |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | 괄호와 내용 사이의 **가로** 간격; 예제에서는 `0.8`을 사용합니다 |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | 괄호와 내용 사이의 **세로** 간격; 예제에서는 `0.7`을 사용합니다 |
| `add_background_rectangles_to_entries` | `bool` | `False` | **모든 요소**를 배경 블록으로 채웁니다 |
| `include_background_rectangle` | `bool` | `False` | **행렬 전체**를 배경으로 채웁니다 |
| `element_to_mobject` | `class`/`callable` | `MathTex` | 요소 렌더링 클래스; 행렬 요소가 **숫자**일 때 숫자를 받는 클래스(`DecimalNumber`/`Integer`)를 사용하세요 |
| `element_to_mobject_config` | `dict` | `{}` | 요소 렌더링 클래스에 전달되는 설정(예: `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | 셀 안에서 요소의 정렬 모서리; 예제에서는 `UL`과 기본값 `DR`을 비교합니다 |
| `left_bracket` | `str` | `"["` | 왼쪽 괄호 모양; 예제에서는 `"("`와 `r"\langle"`로 바꿉니다 |
| `right_bracket` | `str` | `"]"` | 오른쪽 괄호 모양; `r"\rangle"`와 짝을 이룹니다 |
| `stretch_brackets` | `bool` | `True` | 괄호가 행렬 높이에 맞춰 늘어나는지 여부; `False`면 키가 크고 얇은 행렬의 괄호가 더 이상 늘어나지 않습니다 |
| `bracket_config` | `dict` | `{}` | 괄호 스타일 설정; 예제에서는 `{"color": ORANGE}`를 사용합니다 |

메서드: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()`는 해당 구조를 반환합니다; `set_row_colors(*colors)` / `set_column_colors(*colors)`는 행/열별로 색을 입힙니다; `add_background_to_entries()`는 나중에 각 셀에 배경을 추가합니다.

#### 예제: 열두 개의 생성자 매개변수와 세 개의 메서드 순환

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        stage = VGroup()   # 이전 단계의 행렬 + 캡션: 다음 단계 전에 페이드아웃하여 겹치지 않게 함
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.25)
            stage = grp

        # —— 기본 매개변수: 2x2 정수 행렬 ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: 행 간격과 열 간격 ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: 괄호와 내용 사이의 간격 ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: 괄호 모양 바꾸기 ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: 괄호가 높이에 맞춰 늘어나지 않음 (키가 크고 얇은 행렬에서 뚜렷함) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: 요소 렌더링 클래스 바꾸기 ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: 셀 안 정렬 모서리 바꾸기 (요소 크기가 다를 때 보임) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: 괄호 스타일만 변경 ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— 메서드: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.25)   # 먼저 이전 단계의 비교를 지움
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=0.5)
        m.set_column_colors(RED, BLUE)   # "set_column_colors(*colors)" 메서드
        win.play(Write(m), run_time=0.3)
        win.play(FadeOut(m), run_time=0.25)
        m2.set_row_colors(GREEN, PURPLE)   # "set_row_colors(*colors)" 메서드
        m2.add_background_to_entries()   # "add_background_to_entries()" 메서드
        win.play(Write(m2), run_time=0.5)   # 행 색상 + 셀별 배경 블록
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.3)   # "get_entries / get_rows / get_columns / get_brackets" 메서드
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== Sample 2: DecimalMatrix —— a decimal matrix ========================
```

이 코드가 하는 일: 같은 2×2 행렬을 섹션마다 하나씩 재구성합니다.

- 먼저 기본 모습, 그다음 한 번에 하나씩: `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket`(둥근 괄호, 각괄호), `stretch_brackets`, 두 종류의 배경 블록, `element_to_mobject`, `element_alignment_corner`, `bracket_config`; 각 섹션 아래에 매개변수 캡션 줄이 있습니다.
- 마지막 섹션은 메서드를 보여줍니다: `set_column_colors`는 열별로 색을 입히고, `set_row_colors`는 행별로 색을 입히며, `add_background_to_entries()`는 나중에 배경을 추가한 다음, `get_entries/get_rows/get_columns/get_brackets`의 길이를 한 줄의 수치로 출력합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> 참고: `**kwargs`는 끝까지 `Mobject.__init__`으로 전달되므로, `font_size`처럼 "존재해야 할 것처럼 보이는" 키는 실제로 `TypeError`를 발생시킵니다. 괄호는 LaTeX로 그려집니다 — `stretch_brackets=False`는 늘어나는 것만 멈출 뿐, 모양은 여전히 LaTeX를 거치므로 괄호 스타일도 `bracket_config`로 색칠할 수 있습니다.

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 필수 | 숫자 데이터(실수) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | 요소 렌더링 클래스. 기본값은 `DecimalNumber`이며, 숫자를 받는 다른 클래스(예: `Integer`)를 넣을 **수 있습니다**; `Text`/`MathTex`를 넣지 마세요 — `Text(1.2)`는 `AttributeError`를 발생시킵니다 |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | 요소 설정; 예제에서는 소수 자릿수를 1 / 3 / 0으로 한 번씩 사용합니다 |

#### 예제: 1자리 / 3자리 / 0자리 + `Integer` 렌더링으로 전환

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 기본값: element_to_mobject=DecimalNumber, 설정의 num_decimal_places=1 ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=0.6)   # 기본 소수 자릿수 1자리

        # —— element_to_mobject_config: 소수 자릿수 3자리로 변경 ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=0.6)   # 3자리 유지

        # —— element_to_mobject_config: 소수 자릿수 0 = 반올림 표시 ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=0.6)   # 0자리 = 반올림 표시

        # —— element_to_mobject: 클래스 전체를 교체 (Integer 렌더링으로 전환, 요소가 정수가 됨) ——
        # Text/MathTex로 바꾸지 마세요: 문자열을 요구하는데 DecimalMatrix의 요소는 실수이므로
        # Text(1.2)는 곧바로 AttributeError를 발생시킵니다(실측됨).
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.8)
        win.play(FadeOut(d3), FadeOut(cap3), run_time=0.25)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=0.6)   # Integer 렌더링으로 전환 (소수점이 사라짐)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== Sample 3: IntegerMatrix —— an integer matrix =======================
```

이 코드가 하는 일: 세 개의 소수 행렬은 `element_to_mobject_config` 안의 `num_decimal_places`만 다릅니다 — 1자리(기본값), 3자리(소수점 더 유지), 0자리(반올림 표시). 0자리 행렬은 마지막 `element_to_mobject=Integer` 행렬과 같은 위치에 놓여, 둘이 동일하게 렌더링됨을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> 참고: `element_to_mobject_config`는 기본값과 병합되지 않고 **완전히 대체**되므로, 자릿수를 바꿀 때는 `font_size`도 함께 적어주는 것이 가장 안전합니다(예제에서 그렇게 했습니다).

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 필수 | 숫자 데이터 |
| `element_to_mobject` | `class`/`callable` | `Integer` | 요소 렌더링 클래스; 예제에서는 `DecimalNumber`로 바꿔 요소를 소수로 조판합니다(`Text`/`MathTex`는 숫자 요소에 대해 오류를 발생시킵니다) |
| 기타 | — | — | `Matrix`와 동일합니다(예제에서는 `v_buff` / `h_buff`를 사용합니다) |

#### 예제: 기본값 / `DecimalNumber`로 전환 / 행과 열 간격

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 기본값: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=0.6)

        # —— element_to_mobject: DecimalNumber 렌더링으로 전환 (요소가 소수로 조판됨) ——
        # Text/MathTex로 바꾸지 마세요: 문자열을 요구하는데 행렬 요소는 숫자이므로 Text(1)은
        # AttributeError를 발생시킵니다(두 엔진에서 동일하게 실측됨).
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=0.6)

        # —— 나머지 매개변수는 Matrix와 동일: v_buff / h_buff도 작동 ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== Sample 4: MobjectMatrix —— the elements are arbitrary Mobjects =====
```

이 코드가 하는 일: 왼쪽은 기본값(정수 렌더링)이고 오른쪽은 `element_to_mobject`를 `DecimalNumber`로 바꾸고 `num_decimal_places=1`을 주어 요소에 소수점이 생깁니다; 세 번째 2×3 행렬은 `v_buff`/`h_buff`를 변경하여 나머지 매개변수가 `Matrix`와 완전히 공유됨을 증명합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> 참고: `IntegerMatrix`의 기본 렌더링 클래스는 `Integer`입니다(정수 요소에 가장 자연스러운 선택). 소수를 표시하려면 `IntegerMatrix`를 쓰지 말고, `DecimalMatrix`를 직접 사용하세요.

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | 필수 | 각 셀은 **이미 만들어진 Mobject**입니다(`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | 항등 함수(`lambda m: m`) | 요소 변환 함수; 예제에서는 `lambda m: m.copy().scale(0.5)`를 주어 전부 절반으로 축소합니다 |
| 기타 | — | — | `Matrix`와 동일합니다(예제에서는 `v_buff` / `h_buff`를 사용합니다) |

#### 예제: 기성 객체 배치 / 변환 함수로 축소

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 기본 element_to_mobject는 항등 함수: 기성 객체를 직접 배치 ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=0.9)

        # —— element_to_mobject: 변환 함수를 지정 (여기서는 전부 절반으로 축소) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # "element_to_mobject" 매개변수
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=0.9)
        win.play(Wait(0.5))   # 두 그룹을 비교하기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== Sample 5: get_det_text —— a determinant title ======================
```

이 코드가 하는 일: 위쪽 그룹은 네 개의 기성 객체를 간격만 전달한 채 행렬 요소로 직접 배치합니다. 아래쪽 그룹의 요소는 먼저 더 크게 만든 다음 `element_to_mobject=lambda m: m.copy().scale(0.5)`에 넘깁니다; 화면에서 두 그룹은 같은 크기입니다 — 이는 이 매개변수가 "각 셀 객체의 변환 함수"이며, 균일하게 크기 조정, 색칠, 복사에 사용될 수 있음을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> 참고: 변환 함수 안에서 수정하기 전에 `m.copy()`를 호출하세요; 전달받은 객체를 직접 수정하면 호출자가 들고 있는 객체도 바뀝니다.

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | 필수 | 이미 생성된 행렬 객체(부호와 크기를 읽는 데 사용) |
| `determinant` | `int \| str \| None` | `None` | 행렬식 값; `None`이면 `det(...)`만 쓰고, 값이 주어지면 `det(A) = value`를 씁니다 |
| `background_rect` | `bool` | `False` | 이 텍스트를 배경 사각형으로 채울지 여부 |
| `initial_scale_factor` | `float` | `2` | 초기 배율(예제에서는 1.0 / 1.4를 비교합니다) |

#### 예제: det만 / 값 포함 / 배경과 확대

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=0.5)   # 먼저 행렬 배치

        # —— determinant=None: det(...)만 씀 ——
        d0 = get_det_text(m, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # "matrix / initial_scale_factor" 매개변수
        win.play(FadeIn(d0), run_time=0.4)

        # —— determinant에 값 제공: det(A) = value를 씀 ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # "determinant" 매개변수
        win.play(FadeOut(d0), FadeIn(d1), run_time=0.4)

        # —— background_rect=True: 이 텍스트를 검은 배경으로 채움 ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4).next_to(m, DOWN, buff=0.5)   # "background_rect / initial_scale_factor" 매개변수
        win.play(FadeOut(d1), FadeIn(d2), run_time=0.5)   # 배경이 있는 더 큰 텍스트
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== Sample 6: matrix_to_tex_string —— converting to a LaTeX string =====
```

이 코드가 하는 일: 2×2 행렬을 배치한 후 `get_det_text`를 세 번 호출합니다 — 첫 번째는 `determinant`를 전달하지 않고(`det(...)`만 표시), 두 번째는 `-2`를 주어(`det(A) = -2` 표시), 세 번째는 `background_rect=True`와 더 큰 `initial_scale_factor`를 주어 텍스트에 배경과 더 큰 글꼴 크기가 생깁니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> 참고: `VGroup`(텍스트 + 선택적 배경 블록)을 반환하므로 `next_to(matrix, DOWN)`으로 직접 배치할 수 있고, `FadeIn`/`Transform`을 통째로 적용할 수도 있습니다.

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 필수 | 2D 데이터; **괄호 없는** 베어 배열 LaTeX 문자열을 반환합니다 |

#### 예제: 두 배열 크기를 문자열로 변환하여 화면에 출력

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 매개변수는 2D 데이터 하나뿐; str(베어 배열, 괄호 없음)을 반환 ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # "matrix" 매개변수
            lbl = Text(s.replace(" ", ""), font_size=20, color=TEAL).move_to([0, 0.9 - i * 1.8, 0])
            cap = Text("matrix_to_tex_string(%d x %d)" % data.shape,
                       font_size=18, color=GREY_B).next_to(lbl, DOWN, buff=0.25)
            win.play(FadeIn(lbl), FadeIn(cap), run_time=0.5)   # 문자열을 화면에 직접 출력
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== Sample 7: matrix_to_mobject —— converting to a MathTex object ======
```

이 코드가 하는 일: 2×2와 2×3 배열이 각각 LaTeX 문자열로 변환되고, 문자열 자체가 화면에 직접 출력됩니다(캡션은 배열 크기를 표시합니다). 이는 `MathTex(..., tex_to_color_map=...)` 너머로 "LaTeX를 직접 조립하고 싶을 때" 사용할 저수준 함수입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> 참고: 반환된 문자열에는 **괄호가 없습니다**(행렬 객체가 아닙니다). 괄호가 필요하면 `\left[` / `\right]`를 직접 쓰거나, 그냥 `Matrix`를 사용하세요.

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 필수 | 2D 데이터; 바로 화면에 올릴 수 있는 `MathTex`를 반환합니다(역시 괄호 없음) |

#### 예제: 정수 배열과 소수 배열을 객체로 변환

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 매개변수는 2D 데이터 하나뿐; 화면에 바로 올리거나 애니메이션을 적용할 수 있는 MathTex를 반환 ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # "matrix" 매개변수
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=0.7)   # 베어 배열 조판(괄호 없음)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=0.7)   # 소수도 조판됨
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 두 배열이 각각 `MathTex` 객체가 되어 `Write`됩니다 — 정수 배열은 그대로 표시되고 소수 배열은 LaTeX로 조판됩니다. 둘 다 일반 `MathTex`이므로 `set_color_by_tex`, `Transform` 등을 계속 사용할 수 있습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> 참고: `matrix_to_tex_string`과의 유일한 차이는 문자열을 주는지, 바로 쓸 수 있는 객체를 주는지입니다. 둘 다 괄호가 없으므로 괄호가 필요하면 `Matrix`를 사용하세요.

---

관련: [LaTeX](09-LaTeX.md) · [숫자와 변수](12-Numbers-and-Variables.md) · [표](14-Tables.md)