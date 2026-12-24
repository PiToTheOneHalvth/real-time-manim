# Typst

RTM에는 **Typst** 렌더링 경로가 내장되어 있습니다: LaTeX 설치 없이 수식과 텍스트를 조판할 수 있습니다. 세 가지 예제는 `Typst`(콘텐츠 블록 전체를 조판), `TypstMath`(수식만 작성), 그리고 `MathTex`의 **자동 라우팅**(평소대로 LaTeX를 작성하면 내부적으로 Typst 조판으로 변환)입니다.

> **RTM 전용**: `Typst` / `TypstMath`는 RTM 조판 클래스입니다; ManimCE 0.21에는 `TypstMath`가 **없으므로**, 이 섹션의 세 가지 예제는 모두 **RTM 렌더링 전용**입니다 (ManimCE 대응 항목이 없습니다).
>
> **첫 렌더링은 컴파일러를 기다립니다**: 콜드 캐시 상태에서 Typst(또는 폴백 LaTeX) 컴파일은 수백 밀리초에서 1~2초 정도 걸립니다; 보이는 창이 있으면 RTM이 작은 "수식 컴파일 중" 알림을 표시합니다 (참고: [빠른 시작](../00-시작하기/02-빠른-시작.md)); 멈춤이 아닙니다.

## 매개변수

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `typst_code` | `str` | 필수 | Typst 소스; 수학은 `$...$` 안에 들어갑니다 (예: `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | 글꼴 크기; 예제에서는 40 / 36을 사용합니다 |
| `typst_preamble` | `str` | `""` | 소스 앞에 **추가되는 정의들** (`#set`, `#let` 등); 예제에서는 텍스트 크기를 설정하는 데 사용합니다 |
| `color` | `ManimColor \| None` | `None` | 전체 색상; 예제에서는 `TEAL`을 사용합니다 |
| `stroke_width` | `float \| None` | `None` | 획 굵기; 예제에서는 `1`을 사용합니다 |
| `font_paths` | `list \| None` | `None` | 추가 글꼴 디렉토리 (사용자 정의 글꼴용) |
| `track_baselines` | `bool` | `False` | 기준선에 맞춰 배치할지 여부 (여러 줄 텍스트에 유용) |
| `should_center` | `bool` | `True` | 결과를 원점에 중앙 정렬할지 여부; 예제에서 `False`는 원래 위치를 유지합니다 |
| `height` | `float \| None` | `None` | 주어진 높이로 크기 조정 (`font_size`의 대안) |

#### 예제: 글꼴 크기 / 색상 및 획 / 프리앰블 / 중앙 정렬 안 함 + 높이

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 기본값: font_size=48, 중앙 정렬; Typst 구문 ($...$ 안에 수학) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # "typst_code / font_size" 매개변수
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: 전체 색상과 획 ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # "color / stroke_width" 매개변수
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: 전체 블록 앞에 정의 추가 (여기서는 색상 정의) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # "typst_preamble" 매개변수
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: 중앙 정렬 안 함, 높이로 크기 조정 ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # "should_center / height" 매개변수
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: TypstMath —— 수식만 작성 =============
```

이 코드가 하는 일: 네 개의 `Typst` 객체가 각각 매개변수 그룹 하나를 보여줍니다.

- 첫 번째는 가장 평범한 Typst 텍스트입니다 (`$pi r^2$`는 수학입니다).
- 두 번째는 `color=TEAL`과 `stroke_width=1`을 추가합니다.
- 세 번째는 `typst_preamble`을 사용하여 먼저 `#set text(size: 12pt)`를 작성하여 본문의 `#text(fill: hot)[hot]`이 적용되게 합니다.
- 오른쪽 위는 `should_center=False`와 `height=1.2`를 설정하여 원점으로 돌아가지 않고 크기 조정된 결과만 표시합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> 참고: Typst 수학은 `$...$`로 감쌉니다 (문자열 안에서 쌍으로 작성해야 하는 LaTeX의 `$`와 다릅니다), 그리고 `#let`으로 정의한 색상 등은 `typst_preamble`에 넣거나 본문 앞에 두어야 합니다; `height`와 `font_size`가 모두 주어지면 `height`가 우선합니다.

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `math_expression` | `str` | 필수 | 수식만 작성합니다 (내부적으로 `$ ... $`로 감쌉니다); 예제에서는 `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)`를 사용합니다 |
| `**kwargs` | `Any` | — | `Typst`으로 전달됩니다 (`font_size` / `color` / `stroke_width` 등); 예제에서는 `color=ORANGE`을 지정합니다 |

#### 예제: 합 / 적분 / 행렬 / 제곱근

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 기본값: 표현식을 직접 작성 (자동으로 $ ... $로 감쌈) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # "math_expression" 매개변수
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— 나머지 매개변수는 Typst로 전달: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # "**kwargs (color)" 매개변수
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— 분수 / 제곱근 / 행렬 ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: 자동 라우팅 —— RTM에서 MathTex가 Typst을 거칩니다 =
```

이 코드가 하는 일:

- 위쪽은 합 공식입니다 (기본 크기 44).
- 중간은 `color=ORANGE`이 적용된 정적분입니다 (매개변수 전달).
- 아래 줄에서는 왼쪽의 `mat(1, 2; 3, 4)`가 행렬을 조판하고, 오른쪽의 `sqrt(2) approx 1.414`는 Typst 수학 함수 구문(`mat` / `sqrt` / `integral` / `approx`)을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> 참고: Typst 수학 구문은 LaTeX와 다릅니다 (`\sqrt{x}` 대신 `sqrt(x)`, 분수는 `a/b`, 행렬은 `mat(...)`); `TypstMath` 안에서는 **`$`를 직접 쓰지 마세요**, 그러면 두 겹으로 중첩됩니다.

### 자동 라우팅: 평소대로 LaTeX를 작성하는 `MathTex`

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # RTM에서는 내부적으로 Typst 조판으로 변환됩니다
```

| 항목 | 설명 |
| --- | --- |
| `MathTex` | LaTeX와 동일하게 작성합니다 (`\frac`, `\sqrt`등), RTM이 내부적으로 **Typst으로 변환**하므로 로컬에 LaTeX 설치가 필요 없습니다 |
| 부분 인터페이스 | `MathTex`의 부분 색칠 / 조회 (`set_color_by_tex`, `get_part_by_tex` 등)는 평소대로 작동합니다; 참고: [부분 메서드](09b-MathTex-부분-메서드-목록-및-제목.md) |
| `TypstMath` 대응 | 동일한 수식을 Typst 구문(`a/b + sqrt(x)`)으로 작성하며 모양과 위치가 동일합니다 |

#### 예제: 동일한 수식에 대한 `MathTex` / `TypstMath` 나란히 비교 / 부분 색칠

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— MathTex는 평소대로 LaTeX를 작성합니다; RTM이 내부적으로 Typst 조판으로 변환합니다 (로컬 LaTeX 불필요) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # "MathTex (자동 라우팅)" 매개변수
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— TypstMath로 작성한 동일한 수식, 모양과 위치 동일 ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— MathTex의 부분 색칠 및 다른 인터페이스도 평소대로 작동 ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 위에서는 `MathTex(r"\frac{a}{b} + \sqrt{x}")`가 LaTeX를 작성합니다; 아래에서는 `TypstMath("a/b + sqrt(x)")`가 동일한 표현식을 작성하며, 두 조판 결과가 거의 동일합니다—즉 RTM에서 LaTeX 구문이 Typst으로 변환됩니다; 마지막으로 `MathTex(r"E = mc^2")`와 `mt2[0].set_color(YELLOW)`는 부분 색칠을 하여 부분 인터페이스가 여전히 작동함을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> 참고: 자동 라우팅은 **일반적인 LaTeX 명령**에 대해 작동하지만, 극히 일부 매크로(사용자 정의 `\newcommand`, 복잡한 `tikz` 스타일 등)에는 대응 항목이 없습니다; 조판이 되지 않는 경우 `TypstMath`로 전환하여 Typst 구문을 직접 작성하세요.

---

관련: [LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [부분 메서드](09b-MathTex-부분-메서드-목록-및-제목.md)