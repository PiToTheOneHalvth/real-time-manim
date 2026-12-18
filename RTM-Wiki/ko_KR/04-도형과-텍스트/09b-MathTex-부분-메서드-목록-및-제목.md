# MathTex 부분 메서드, 목록 및 제목

[LaTeX](09-LaTeX.md)에 이어서: 수식 부분의 색상 지정/가져오기/불투명도 메서드와 LaTeX 글머리 기호 목록, 페이지 헤더 제목에 대한 내용입니다. 각 메서드마다 하나의 예제가 있으며, 해당 메서드의 **채울 수 있는 모든 매개변수**를 한 번씩 변경합니다.

> **부분 분할 방식**: `{{ }}` 표시는 **단일 문자열 인수 내에서만** 효과가 있습니다. `MathTex("{{x}}^2+{{y}}^2={{z}}^2")`는 실제로 `x`와 `^2+{{y}}^2={{z}}^2` 두 부분으로만 분할됩니다(테스트 결과 두 엔진 모두 동일). 부분별로 색상을 지정하거나 가져오려면 각 부분을 **별도의 인수**로 작성하세요: `MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`. 아래의 모든 예제는 후자의 형식을 사용합니다.

## 매개변수

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `tex` | `str` | 필수 | 부분 텍스트(해당 부분의 `tex_string`과 **정확히 일치**해야 함, 예: `"x"`); 예제에서는 `x`/`y`/`z`를 차례로 색칠합니다 |
| `color` | `ManimColor` | 필수 | 대상 색상; 같은 부분이라도 다른 수식에서 다르게 색칠할 수 있습니다(예제의 마지막 수식은 `x→ORANGE`, `z→PURPLE`을 두 번 연쇄 호출) |

#### 예제: x / y / z 차례로 색칠 + 두 번 연쇄 호출

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        # —— 같은 수식을 세 번 그리며 각각 하나씩 색칠 (매번 "tex / color" 쌍 하나) ——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # "tex / color" 매개변수
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # "tex = 부분 텍스트 / color = 대상 색상" 매개변수
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # x를 빨강, y를 초록, z를 파랑 순서로 색칠

        # —— 한 부분은 다른 수식에서 다른 색으로 칠할 수 있음 ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # 같은 "x", 이번에는 주황색
        eq2.set_color_by_tex("z", PURPLE)   # 다시 보라색
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # 두 번 연쇄 호출
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: set_color_by_tex_to_color_map —— 여러 부분 한 번에 색칠하기
```

이 코드가 하는 일: 같은 수식 세트를 세 번 그리며, 각각 정확히 한 부분만 색칠합니다(빨간 `x`, 초록 `y`, 파란 `z`). 캡션에는 그때 사용된 `tex`가 표시됩니다. 마지막 수식은 **같은 객체**에 대해 `set_color_by_tex`를 연속 두 번 호출하여 `x`를 주황색, `z`를 보라색으로 바꾸고 `y`는 흰색으로 유지합니다. 즉, 제자리에서 다시 칠하고 연쇄 호출이 가능합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> 참고: `tex`는 해당 부분의 `tex_string`과 **정확히 일치**해야 합니다(부분 문자열 일치 없음, 공백 차이 허용 없음). 색상 변경은 색상만 바꾸고 기하 구조에는 영향을 주지 않으므로 `get_part_by_tex` 조회에는 영향을 미치지 않습니다.

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | 필수 | 부분 → 색상 사전으로, 여러 부분을 한 번에 색칠합니다. `set_color_by_tex`를 반복 호출하는 것과 동일합니다. 생성 시 인수 `MathTex(..., tex_to_color_map={...})`로도 지정할 수 있습니다(예제에서 두 가지 모두 보여줍니다) |

#### 예제: 메서드 형태 + 생성 인수 형태

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        # —— 메서드 형태: 사전 하나를 한 번에 전달 ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # "texs_to_color_map" 매개변수
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # 세 부분 동시에 색칠

        # —— 생성 인수 형태: 완전히 동일하며, MathTex(...)에 바로 작성 ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # "tex_to_color_map" 매개변수
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # 생성될 때 색칠됨
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: get_part_by_tex —— 한 부분 가져오기 =====================
```

이 코드가 하는 일: 위 수식은 메서드 형태로 `{"x": RED, "y": GREEN, "z": BLUE}`를 전달하여 세 부분을 한 번에 색칠합니다. 아래 수식은 같은 사전을 생성 인수 `tex_to_color_map=`에 작성하며, 효과는 완전히 동일합니다. 유일한 차이는 객체를 생성할 때 주는지, 생성 후에 주는지입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> 참고: 사전에 이름이 있지만 수식에 존재하지 않는 부분은 **조용히 무시**됩니다(오류 없음). 따라서 오타가 있는 키는 충돌하지 않지만 아무것도 색칠하지 않습니다. 이후 프레임을 확인하는 것이 가장 안전한 확인 방법입니다.

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `tex` | `str` | 필수 | 부분 텍스트; 일치하는 항목이 없으면 **`None`을 반환**합니다(오류가 발생하지 않습니다. 이후 `part.width`를 사용할 때만 `AttributeError`가 발생하며, 테스트 결과 두 엔진 모두 동일합니다) |

일치하는 부분의 하위 객체를 반환합니다.

#### 예제: 부분을 가져와서 상자로 표시하거나 자체적으로 이동

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        # —— 가져온 하위 객체는 자체적으로 애니메이션될 수 있음 (여기서는 상자로 표시) ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # "tex = 부분 텍스트" 매개변수
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # "y"만 상자로 표시
        win.play(Write(eq), run_time=1.2)   # 수식 먼저 쓰기
        win.play(Create(box), run_time=1.0)   # 가져온 부분에 상자 표시

        # —— 가져온 부분은 자체적으로 이동할 수도 있음 ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # "b"만 위로 들어 올림
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 4: set_opacity_by_tex —— 하나 강조, 나머지 어둡게 =========
```

이 코드가 하는 일: 첫 번째 수식은 `y` 부분을 가져와서 너비와 높이를 기준으로 노란 상자를 만들어 정확히 맞춥니다. 두 번째 수식은 `b` 부분을 가져와서 `.animate.shift(UP * 1.2)`를 사용하여 **자체적으로** 들어 올립니다. 둘 다 실제 하위 객체를 측정하고 별도로 애니메이션할 수 있음을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> 참고: 반환되는 것은 **씬에 있는 하위 객체 자체**(복사본 아님)이므로 변형하면 화면의 수식이 직접 변경됩니다. 일치 항목이 없으면 `None`을 얻으므로 사용하기 전에 null인지 확인하세요.

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `tex` | `str` | 필수 | 불투명도를 설정할 부분 |
| `opacity` | `float` | `0.5` | 해당 부분의 불투명도; 예제에서는 먼저 기본값 0.5를 사용하고, 이후 명시적으로 `1.0`을 지정합니다 |
| `remaining_opacity` | `float \| None` | `None` | 나머지 부분의 불투명도; 생략하면 "이 부분만 변경", 채우면 "하나 강조하고 나머지 어둡게"(예제에서는 `0.25` / `0.3` 사용) |

#### 예제: 기본값 / 명시적 강조 / 초점 변경

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        # —— 불투명도 기본값 0.5; remaining_opacity 없으면 다른 것은 변하지 않음 ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # "tex" 매개변수만: 기본적으로 opacity=0.5
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— 불투명도 명시 + remaining_opacity: 초점은 밝게, 나머지는 어둡게 ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # "opacity / remaining_opacity" 매개변수
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— 같은 수식에 두 번 호출: 다른 부분을 차례로 강조 ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 5: MathTexPart —— 부분 반복 및 tex_string 읽기 =====
```

이 코드가 하는 일:

- 왼쪽 것은 `tex="y"`만 지정하여 `y`는 기본 0.5로 페이드되고 나머지는 그대로 유지됩니다.
- 오른쪽 것은 `opacity=1.0`과 `remaining_opacity=0.25`를 모두 지정하여 `y`가 가장 밝고 다른 모든 것은 어두워집니다(초점 강조).
- 아래쪽은 다른 수식에 같은 사용법을 반복합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> 참고: `remaining_opacity`와 `opacity`는 **서로 독립적인** 값입니다. 전자를 생략하면 다른 부분은 그대로 유지되고, 채우면 변경됩니다. 연속 호출 시 해당 부분에 마지막으로 설정된 값을 덮어씁니다.

### `MathTexPart`

```python
# 직접 생성되지 않음: MathTex가 분할한 후 단일 부분을 나타내는 내부 클래스
```

| 멤버 | 타입 | 설명 |
| --- | --- | --- |
| `.tex_string` | `str` | 해당 부분의 LaTeX 텍스트, 일치/표시에 사용 가능 |
| (직접 생성되지 않음) | — | 인스턴스는 `MathTex` 내부에서 생성됩니다. `MathTex.submobjects` 또는 `.family_members_with_points()`를 반복할 때 만나게 됩니다 |

#### 예제: 부분 반복 및 각 부분의 `tex_string` 나열

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        # —— 하위 객체 반복: 각 MathTexPart는 자체 .tex_string을 보유 ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # 수식 먼저 쓰기

        labels = VGroup()   # 각 부분의 tex_string을 아래에 차례로 출력
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # "tex_string" 속성
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # 부분 텍스트를 하나씩 나열
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 6: BulletedList —— 글머리 기호 목록 =========================
```

이 코드가 하는 일: 수식의 `submobjects`를 하나씩 반복하여 각 `MathTexPart`의 `tex_string`을 읽고 아래에 라벨 목록으로 배치합니다. 화면에서 `0: x`, `1: ^2`, `2: +`...와 같은 쌍을 볼 수 있으며, 이 텍스트가 위 메서드들이 부분을 일치시키는 데 사용하는 텍스트입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> 참고: **`submobjects`의 순서는 LaTeX의 쓰기 순서**입니다(`^2`, `+` 같은 비문자 부분 포함). 인덱스 기반 조회 시 이 순서로 계산하세요.

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*items` | `str...` | 필수 | 항목당 하나의 문자열; 예제에서는 세 개/세 개 항목 사용 |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | 항목 간격; 예제에서는 비교를 위해 `0.6 ×`로 좁힘 |
| `dot_scale_factor` | `float` | `2` | 글머리 점 크기 배율; 예제에서는 4로 확대 |
| `tex_environment` | `str \| None` | `None` | **변경하지 마세요**: 외부 LaTeX 환경. 일반적으로 기본값 유지(변경하면 목록 전체의 조판 환경이 바뀜) |
| `fade_all_but(index_or_string, opacity=0.5)` | method | — | **인덱스만** 지원: 문자열을 전달하면 `Exception: Could not locate part by provided tex string '…'` 발생(`BulletedList` 항목의 `tex_string`은 끝에 `\\` 줄바꿈을 포함하므로 일반 텍스트나 `\item x`와 일치하지 않음; **두 엔진 모두 동일**). 예제에서는 인덱스만 사용 |

#### 예제: 기본 간격 / 좁힌 간격 + 확대 점 / `fade_all_but`로 초점 변경

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 쓰기

        # —— buff 기본값, dot_scale_factor 기본값 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # "*items" 매개변수
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # 기본 간격과 점 크기

        # —— buff 좁힘 + dot_scale_factor 확대 ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # "buff" 매개변수: 항목 간격
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # "dot_scale_factor" 매개변수: 점 확대
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but: "인덱스"로 하나를 제외한 모든 항목을 어둡게 ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # "index_or_string=1" 매개변수: 항목 1만 그대로 유지
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # 매개변수를 2로 변경: 이제 항목 0과 1이 어두워짐
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 7: Title —— 페이지 헤더 제목과 밑줄 ==========
```

이 코드가 하는 일:

- 왼쪽은 기본 매개변수의 목록입니다.
- 오른쪽은 `buff`를 0.3배로 좁히고 `dot_scale_factor`를 4로 확대하여 항목이 더 좁고 점이 더 큽니다.
- 아래쪽은 `fade_all_but`의 두 인덱스를 보여줍니다. 먼저 `1`(베타만 밝음), 그다음 `2`(알파와 베타 모두 어두워지고 감마만 남음).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> 참고: `fade_all_but`는 **어두워지는** 항목만 주어진 `opacity`로 변경합니다. 이전에 어두워졌고 이번 호출의 "나머지"에 포함되지 않은 항목은 **자동으로 복원되지 않습니다**(예제의 두 번째 호출 후 `beta`는 여전히 어둡습니다). 각 항목에 직접 `set_opacity`를 호출하여 하나씩 복원하세요.

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | 필수 | 제목 텍스트; 여러 부분으로 나눌 수 있습니다(별도로 색칠 가능). 예제에서는 단일 부분으로 네 가지 변형 제공 |
| `include_underline` | `bool` | `True` | 밑줄을 그릴지 여부; `False`면 줄이 전혀 없음 |
| `match_underline_width_to_text` | `bool` | `False` | 밑줄 너비: `False`면 화면 너비에 걸치고, `True`면 텍스트 너비에 맞춤 |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | 밑줄과 텍스트 사이의 간격; 예제에서는 눈에 띄게 넓은 간격을 위해 `0.55` 사용 |

#### 예제: 네 가지 조합 (기본 / 텍스트 너비 밴드 / 밑줄 없음 / 넓은 간격)

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩

        # —— 기본: 화면 너비만큼의 밑줄과 함께 표시 ——
        t1 = Title("Chapter 1")   # "*text_parts" 매개변수
        win.play(Write(t1), run_time=1.2)   # 기본 밑줄은 화면 너비 전체에 걸침
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text: 밑줄이 텍스트 너비에만 맞춤 ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # "match_underline_width_to_text=True" 매개변수
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False: 밑줄 없음 ——
        t3 = Title("Chapter 3", include_underline=False)   # "include_underline=False" 매개변수
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff: 밑줄과 텍스트 사이의 간격 ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # "underline_buff=0.55" 매개변수 (기본값은 MED_SMALL_BUFF)
        win.play(Write(t4), run_time=1.5)   # 밑줄이 텍스트에서 눈에 띄게 멀리 위치
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 개의 제목이 차례로 나타났다가 사라집니다.

- 첫 번째는 아무것도 전달하지 않아 밑줄이 화면 너비 전체에 걸칩니다.
- 두 번째는 `match_underline_width_to_text=True`를 사용하여 밑줄이 텍스트 너비에 맞춰집니다.
- 세 번째는 `include_underline=False`를 사용하여 밑줄이 없습니다.
- 네 번째는 `underline_buff`를 0.55로 높여 텍스트와의 간격을 눈에 띄게 넓힙니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> 참고: 기본적으로 `Title`은 화면의 **상단 가장자리**에 붙고 전체 너비에 걸치므로 페이지 헤더로 작동합니다. 여러 텍스트 부분(`Title("A", "B")`)은 한 줄로 결합되며 별도로 색칠할 수 있습니다.

---

관련 항목: [LaTeX](09-LaTeX.md) · [텍스트](08-Text.md) · [중괄호](16-브레이스-주석.md)