# 숫자와 변수

숫자 표시, 카운터, "변수 = 값" 방정식 조판은 모두 `mobject/text/numbers.py`에 있습니다. 이들은 종종 `ValueTracker`(애니메이션 가능한 숫자, 매뉴얼의 별도 섹션에서 다룸)와 함께 `set_value()` 업데이트를 통해 구동됩니다.

네 개의 클래스, 각각 하나의 예제; 각 예제는 해당 클래스의 **채울 수 있는 매개변수**를 한 번씩 변경합니다.

> **`Integer`와 `DecimalNumber`는 두 가지 다른 기본값을 가진 동일한 매개변수입니다**: `Integer`는 `num_decimal_places=0`을 가진 단축 버전일 뿐이며, 다른 모든 매개변수는 공유됩니다.
> `show_ellipsis=True`는 "숫자가 반올림으로 잘릴 때" `...`을 추가합니다 (예: `3.14159`를 소수점 2자리로 → `3.14...`).
>
> **RTM 전용: `TextDecimalNumber`** (`real_time_manim/animations/text.py`, `class TextDecimalNumber(Text)`) — `Text`로 렌더링되는 동등한 표시 클래스로, TeX에 의존하지 않는 장면을 위해 **LaTeX가 필요하지 않습니다**.
> `DecimalNumber`의 대체품이 **아닙니다**: `unit`/`edge_to_fix` 및 기타 매개변수가 없고, 생성자 매개변수는 `number`/`font_size`/`font`/`num_decimal_places`뿐입니다.
> ManimCE 0.21에는 이 클래스가 **없습니다**; RTM만 제공합니다.

## 매개변수

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | 초기 값 (예제는 `3.14159` / `1234567.89` / `-42` 사용) |
| `num_decimal_places` | `int` | `2` | 소수점 자리수; 예제는 2 / 5 / 0 시도 |
| `mob_class` | `class` | `MathTex` | 숫자를 렌더링하는 클래스; 예제는 `Text`로 변경 (LaTeX 불필요) |
| `include_sign` | `bool` | `False` | 양수에도 `+` 기호를 표시할지 여부 |
| `group_with_commas` | `bool` | `True` | 천 단위 구분 기호 (`1,234,567.89`); 예제는 `True`/`False` 비교 |
| `digit_buff_per_font_unit` | `float` | `0.001` | 숫자 간격 계수 (글꼴 크기에 따라 조정); 예제의 `0.06`은 명확하게 벌어짐 |
| `show_ellipsis` | `bool` | `False` | 반올림으로 잘릴 때 `...` 추가 |
| `unit` | `str \| None` | `None` | 단위 접미사 (문자열이 LaTeX를 거침, 예제는 `r"\pi"` 사용) |
| `unit_buff_per_font_unit` | `float` | `0` | 단위와 숫자 사이 간격; 예제는 `0.02` 사용 |
| `include_background_rectangle` | `bool` | `False` | 자체 배경 사각형 (복잡한 장면에서 가독성 향상) |
| `edge_to_fix` | `array-like` | `LEFT` | 값이 변경될 때 고정할 가장자리 (왼쪽/오른쪽 정렬로 숫자가 "흔들리지" 않음) |
| `font_size` | `float` | `48` | 글꼴 크기 |
| `stroke_width` | `float` | `0` | 획 두께 |
| `fill_opacity` | `float` | `1.0` | 불투명도 |

메서드: `set_value(number)`, `get_value()`, `increment_value(delta_t=1)`; `font_size`는 읽기 및 쓰기 가능한 속성입니다. 일부 참조에 나타나는 `digit_to_depth`와 `show_tractable_zeros`는 현재 소스에 **존재하지 않습니다**.

#### 예제: 13개 생성자 매개변수 + 세 메서드 순환

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 마님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 작성
        caps = VGroup()   # 이 섹션의 모든 캡션: 섹션이 바뀔 때 숫자와 함께 페이드 아웃되어 겹치지 않음
        def c(text, mob, buff=0.3):
            m = cap(text, mob, buff)
            caps.add(m)
            return m

        # —— 기본 소수점 2자리 / 더 긴 num_decimal_places / 잘림을 암시하는 show_ellipsis ——
        d1 = DecimalNumber(3.14159).move_to([-5.2, 2.0, 0])   # "number" 매개변수
        d2 = DecimalNumber(3.14159, num_decimal_places=5).move_to([-2.2, 2.0, 0])   # "num_decimal_places" 매개변수
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True).move_to([1.2, 2.0, 0])   # "show_ellipsis" 매개변수
        win.play(Write(d1), FadeIn(c("default 2 places", d1)), run_time=0.5)
        win.play(Write(d2), FadeIn(c("num_decimal_places=5", d2)), run_time=0.5)
        win.play(Write(d3), FadeIn(c("show_ellipsis=True", d3)), run_time=0.5)

        # —— include_sign / group_with_commas: 부호와 천 단위 구분 기호 ——
        d4 = DecimalNumber(3.14, include_sign=True).move_to([-5.2, 0.6, 0])   # "include_sign" 매개변수
        d5 = DecimalNumber(1234567.89, group_with_commas=True).move_to([-2.0, 0.6, 0])   # "group_with_commas=True" 매개변수
        d6 = DecimalNumber(1234567.89, group_with_commas=False).move_to([2.0, 0.6, 0])
        win.play(Write(d4), FadeIn(c("include_sign=True", d4)), run_time=0.5)
        win.play(Write(d5), FadeIn(c("commas=True", d5)), run_time=0.5)
        win.play(Write(d6), FadeIn(c("commas=False", d6)), run_time=0.5)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.06,
                           font_size=60).move_to([-5.0, -1.0, 0])   # "digit_buff_per_font_unit / font_size" 매개변수
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02).move_to([-1.6, -1.0, 0])   # "unit / unit_buff_per_font_unit" 매개변수
        win.play(Write(d7), FadeIn(c("digit_buff=0.06", d7)), run_time=0.5)
        win.play(Write(d8), FadeIn(c("unit=pi", d8)), run_time=0.5)

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text).move_to([2.0, -1.0, 0])   # "mob_class" 매개변수
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6,
                            color=ORANGE).move_to([4.6, -1.0, 0])   # "include_background_rectangle / stroke_width / fill_opacity" 매개변수
        win.play(Write(d9), FadeIn(c("mob_class=Text", d9)), run_time=0.5)
        win.play(Write(d10), FadeIn(c("bg rect + stroke + fill", d10)), run_time=0.5)
        win.play(FadeOut(VGroup(d1, d2, d3, d4, d5, d6, d7, d8, d9, d10)), FadeOut(caps), run_time=0.4)

        # —— edge_to_fix: 값이 변경될 때 고정할 가장자리 (숫자가 "흔들리지" 않음) ——
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-3.2, 1.4, 0])   # "edge_to_fix=LEFT" 매개변수
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([1.6, 1.4, 0]).align_to([1.6, 0, 0], RIGHT)
        win.play(Write(left), Write(right),
                 FadeIn(cap("edge_to_fix=LEFT", left)), FadeIn(cap("edge_to_fix=RIGHT", right)), run_time=0.6)
        left.set_value(100.0)   # "set_value(number)" 메서드
        right.set_value(100.0)
        win.play(Write(left), Write(right), run_time=0.6)   # 어느 가장자리가 움직이지 않았는지 확인

        # —— get_value / increment_value ——
        n = DecimalNumber(5, num_decimal_places=0, font_size=60).move_to([-1.0, -1.6, 0])
        c7 = cap("get_value()=%s" % n.get_value(), n)
        win.play(FadeIn(n), FadeIn(c7), run_time=0.5)   # "get_value()" 메서드
        n.increment_value(3)   # "increment_value(delta_t)" 메서드
        c7.become(cap("increment_value(3) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        n.increment_value(-1)
        c7.become(cap("increment_value(-1) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        win.play(Wait(0.4))   # 결과 확인을 위해 유지
        win.close()   # RTM 창 닫기


# ===== 예제 2: Integer —— 정수 카운터 =============================
```

이 코드가 하는 일: `DecimalNumber`의 매개변수와 메서드를 한 섹션씩 순서대로 살펴봅니다.

- 상단 절반은 먼저 네 개의 숫자를 배치합니다: 기본 2자리, `num_decimal_places=5`, `show_ellipsis=True`, `include_sign=True`.
- 다음 줄은 천 단위 구분 기호를 켜고 끄며, `digit_buff_per_font_unit`과 `unit`+`unit_buff_per_font_unit`을 추가합니다.
- 그런 다음 한 숫자는 `mob_class=Text`로 렌더링되고, 다른 하나는 배경 사각형과 획 및 채우기를 얻습니다.
- 그 후 별도의 블록에서 `edge_to_fix=LEFT`와 `RIGHT`를 비교합니다: 둘 다 `9.99`에서 `100.0`으로 변경되며, 왼쪽 정렬된 것은 왼쪽 가장자리를 유지하고 오른쪽 정렬된 것은 오른쪽 가장자리를 유지하는 것을 볼 수 있습니다.
- 마지막으로 `get_value()`가 읽은 값을 출력하고, `increment_value(3)` / `increment_value(-1)`이 숫자를 연속 두 번 점프시킵니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> 참고:
>
> - `edge_to_fix`는 **값이 길어지거나 짧아질 때**만 효과를 보입니다 (`9.99 → 100.0`); 길이가 변하지 않으면 어느 가장자리도 움직이지 않습니다.
> - `set_value`/`increment_value`는 **객체를 즉시 변경**합니다; 변경을 애니메이션화하려면 `ValueTracker`와 업데이터를 사용하세요 (다음 예제 참조).

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `number` | `int` | `0` | 초기 정수 |
| `num_decimal_places` | `int` | `0` | 소수점 자리수 (정수 버전에서는 0으로 고정; 예제는 `DecimalNumber(5, num_decimal_places=2)`와 나란히 비교) |
| 기타 | — | — | `DecimalNumber`의 모든 매개변수 (예제는 `font_size`, `color`, `include_sign` 사용) |

메서드: `get_value()` (`DecimalNumber`에서 상속).

#### 예제: 기본 / 음수 / `include_sign` / 소수 버전과 비교 / `ValueTracker`로 카운팅

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 마님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 작성

        # —— 기본 num_decimal_places=0: 소수점 없음 ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # "number" 매개변수
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # 다른 매개변수는 DecimalNumber와 공유
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=0.5)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=0.5)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=0.5)

        # —— 정수 버전에서는 num_decimal_places가 0이어야 함 (2를 쓰면 소수점 자리가 생김) ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # "num_decimal_places" 매개변수
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=0.6)

        # —— ValueTracker와 짝지어 "카운트 업": 업데이터 내부에서 set_value ——
        t = ValueTracker(0)   # 애니메이션 가능한 숫자
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # "set_value" 메서드
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=0.6)
        win.play(t.animate.set_value(100), run_time=2.0)   # 숫자가 움직이고 표시가 따라감
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.4)   # "get_value()" 메서드
        win.play(Wait(0.4))   # 결과 확인을 위해 유지
        win.close()   # RTM 창 닫기


# ===== 예제 3: Variable —— "변수 = 값" ============================
```

이 코드가 하는 일: 세 블록이 차례로 시연됩니다.

- 먼저 세 개의 정적 값: `Integer(7)`, `Integer(-42, font_size=60)`, `Integer(2024, include_sign=True)`.
- 그런 다음 `Integer(5)`와 `DecimalNumber(5, num_decimal_places=2)`를 나란히 배치하여 "정수 버전"이 소수점 0자리임을 보여줍니다.
- 마지막으로 `ValueTracker(0)`를 `counter.add_updater(lambda m: m.set_value(int(t.get_value())))`에 연결하여 `t.animate.set_value(100)`이 카운터를 0에서 100까지 카운트 업하고, 마지막에 `get_value()`가 읽은 값으로 출력됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> 참고: `set_value`는 숫자를 기대하므로, 업데이터 내부에서는 표시할 값에 따라 반올림하는 것이 좋습니다 (`int(...)`). 업데이터는 매 프레임 실행되므로, 내부에서 새 객체를 생성하지 마세요. 그렇지 않으면 쓰레기가 계속 쌓입니다.

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `var` | `int \| float` | 필수 | 변수의 초기 값 |
| `label` | `str \| Tex \| Text \| MathTex` | 필수 | 변수 이름; 문자열은 자동으로 `MathTex`로 변환 (예제는 `"v"`와 `r"{a}_{i}"` 제공), `Text`도 직접 전달 가능 |
| `var_type` | `class` | `DecimalNumber` | 값을 렌더링하는 클래스; 예제는 `Integer`로 변경 |
| `num_decimal_places` | `int` | `2` | 소수점 자리수; 예제는 `4` 사용 |

`Variable`( `VGroup`)을 반환; 속성 `variable.label` (라벨), `variable.value` (값 객체), `variable.tracker` (`ValueTracker`), 그리고 `tracker.animate.set_value(x)`가 표시 값을 업데이트합니다.

#### 예제: 기본 / 수식 라벨 + 자리수 / `var_type=Integer` / `tracker` 업데이트 / 세 속성

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 마님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 작성

        # —— 기본: var_type=DecimalNumber, num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.6, 0])   # "var / label" 매개변수
        win.play(Write(v1), FadeIn(cap('Variable(2.5, "v")', v1)), run_time=0.6)

        # —— num_decimal_places + 수식 라벨 ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.6, 0])   # "label (LaTeX) / num_decimal_places" 매개변수
        win.play(Write(v2), FadeIn(cap("num_decimal_places=4", v2)), run_time=0.6)

        # —— var_type: 값을 Integer로 렌더링; 라벨은 Text로 직접 전달 가능 ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.6, 0])   # "var_type" 매개변수
        win.play(Write(v3), FadeIn(cap("var_type=Integer", v3)), run_time=0.6)

        # —— tracker: 표시 값 애니메이션 ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=1.2)   # "tracker" 속성: ValueTracker
        win.play(FadeIn(cap("v1.tracker.animate.set_value(8.75)", v1)), run_time=0.5)

        # —— 세 속성: label / value / tracker ——
        info = VGroup(cap("label=%s" % type(v1.label).__name__, v1, buff=1.0),
                      cap("value=%s" % type(v1.value).__name__, v1, buff=1.5),
                      cap("tracker=%s" % type(v1.tracker).__name__, v1, buff=2.0))
        win.play(FadeIn(info), run_time=0.6)
        win.play(FadeIn(cap("value.get_value()=%s" % v1.value.get_value(), v1, buff=2.5)), run_time=0.5)
        win.play(Wait(0.5))   # 결과 확인을 위해 유지
        win.close()   # RTM 창 닫기


# ===== 예제 4: TextDecimalNumber —— LaTeX 없는 숫자 (RTM 전용) ==
```

이 코드가 하는 일: 먼저 세 개의 "변수 = 값" 조각이 나란히 배치됩니다.

- `Variable(2.5, "v")`: 기본 소수점 2자리, `MathTex` 라벨.
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`: LaTeX 라벨 + 소수점 4자리.
- `Variable(2024, Text("count"), var_type=Integer)`: 라벨을 `Text`로 직접 제공, 값은 정수로 렌더링.

그런 다음 `v1.tracker.animate.set_value(8.75)`가 방정식 내부의 값을 애니메이션하고, 마지막에 세 속성 `v1.label` / `v1.value` / `v1.tracker`의 타입과 `value.get_value()`가 읽은 값으로 출력됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> 참고: 애니메이션할 대상은 **`tracker`**입니다 (`v.tracker.animate.set_value(...)`), `value`가 아닙니다 — `v.value.set_value(...)`를 직접 호출하면 전환 없이 즉시 변경됩니다. 또한 `Variable`의 라벨 문자열은 LaTeX를 거치므로 `"{a}_{i}"`와 같은 것을 직접 작성할 수 있습니다.

### `TextDecimalNumber` RTM 전용

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `number` | `float` | `0` | 초기 값 (`f"{number:.Nf}"`로 포맷되어 `Text`에 전달) |
| `font_size` | `float` | `48` | 글꼴 크기 (캐시 키의 일부) |
| `font` | `str` | `"Times New Roman"` | 글꼴 이름 (Pango를 거침, 예제는 `"Arial"`로 변경) |
| `num_decimal_places` | `int` | `2` | 소수점 자리수; 예제는 2 / 4 / 0을 한 번씩 수행 |
| `**kwargs` | — | — | 나머지는 `Text`에 전달 (예: `color`) |

**ManimCE 0.21에는 이 클래스가 없습니다** (`real_time_manim.animations.text`에만 존재). `Text`의 하위 클래스이며, 메서드 `set_value(number)`는 내부 `_value_cache`의 글리프를 재사용하여 값을 변경해도 재조판하지 않습니다.

필요한 것이 문자열이므로 **숫자만 허용**하며, `DecimalNumber`의 `unit`/`edge_to_fix`/`include_sign` 매개변수가 없습니다.

#### 예제: `number` / `num_decimal_places` / `font_size`+`font` / `tracker`로 구동 / 부모 클래스

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 마님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목 작성

        # —— number / num_decimal_places: 초기 값과 소수점 자리수 ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # "number" 매개변수 (기본 소수점 2자리)
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # "num_decimal_places" 매개변수
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=0.5)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=0.5)

        # —— font_size / font: 글꼴 크기와 글꼴 (둘 다 Text로 렌더링, LaTeX 불필요) ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # "font_size / font" 매개변수
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=0.5)

        # —— 값 변경: set_value는 즉시 변경, ValueTracker와 업데이터만 애니메이션 ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # "set_value" 메서드
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=0.6)
        win.play(tracker.animate.set_value(9.5), run_time=1.6)   # 숫자가 연속적으로 변경

        # —— 실제로 Text임: 모든 Text 속성이 작동 ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([4.4, 1.6, 0])
        win.play(FadeIn(t5), FadeIn(cap("parent = %s" % type(t5).__mro__[1].__name__, t5)), run_time=0.6)
        win.play(FadeIn(cap("accepts only number/font_size/font/num_decimal_places", t5, buff=0.8, size=16)), run_time=0.5)
        win.play(Wait(0.4))   # 결과 확인을 위해 유지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 섹션.

- 먼저 `TextDecimalNumber(3.14159)` (기본 2자리)와 `num_decimal_places=4` (두 자리 더).
- 그런 다음 `font_size=72`와 `font="Arial"`이 함께 주어져 글꼴 크기와 글꼴을 변경할 수 있으며 **LaTeX가 필요하지 않음**을 보여줍니다.
- 그런 다음 `ValueTracker(0)`가 `set_value`에 연결되어 숫자가 0에서 9.5까지 연속적으로 굴러갑니다 (내부적으로 LaTeX를 다시 컴파일하지 않고 캐시된 글리프를 교체하므로 매우 가볍습니다).
- 마지막으로 부모 클래스 이름이 화면에 출력되며 "accepts only `number/font_size/font/num_decimal_places`"라는 라벨이 붙습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> 참고: `DecimalNumber`의 대체품이 **아닙니다** — `DecimalNumber`의 숫자는 LaTeX를 거치지만 (수학 글꼴, `unit` 작성 가능, `edge_to_fix` 가능), 이것은 일반 텍스트 조판입니다. TeX 없는 환경에서 숫자를 표시하기에 적합하며, 숫자의 "수학적 느낌"을 원하면 `DecimalNumber`를 사용하세요.

---

관련: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [행렬](13-Matrices.md)