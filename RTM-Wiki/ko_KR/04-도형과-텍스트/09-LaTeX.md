# LaTeX

이 섹션에서는 세 가지 조판 클래스 `Tex` / `MathTex` / `SingleStringMathTex`를 다룹니다: 본문 텍스트와 수식을 혼합하는 것, (분할 가능한 부분이 있는) 순수 수식, 그리고 가장 가벼운 단일 문자열 수식. 각 클래스마다 하나의 예제가 제공됩니다.

> **RTM과 ManimCE 모두 LaTeX를 거칩니다**: `Tex` / `MathTex`는 기기에 사용 가능한 LaTeX 배포판이 필요합니다; LaTeX를 설치하고 싶지 않다면, [Typst](10-Typst.md) (`Typst` / `TypstMath`, 또는 그냥 `MathTex`를 작성하고 RTM이 자동으로 라우팅하도록 하세요)를 사용하세요.
>
> **첫 렌더링은 컴파일러를 기다립니다**: 콜드 캐시에서는 LaTeX 컴파일이 1~2초 동안 멈출 수 있습니다; 창이 보이는 경우 RTM이 "수식 컴파일 중"이라는 작은 알림을 띄웁니다 ([빠른 시작](../00-시작하기/02-빠른-시작.md) 참조); 이는 멈춤이 아닙니다.

## 매개변수

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | required | 본문 텍스트와 수식을 혼합합니다; 수식은 `$...$` 안에 넣습니다. 예: 예제의 `r"The area is $A = \pi r^2$."` |
| `font_size` | `float` | `48` | 글꼴 크기; 예제에서는 40 / 48 / 36을 사용합니다. |
| `color` | `ManimColor \| None` | `None` | 전체 색상 (본문 텍스트와 수식이 함께 변경됩니다); 예제에서는 `TEAL`을 사용합니다. |
| `tex_environment` | `str` | `"document"` | 외부 LaTeX 환경; 예제에서는 `"align*"`(수학 환경)으로 전환합니다. |

#### 예제: 글꼴 크기 / 색상 / 환경 전환

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 작성합니다

        # —— 기본값: 본문 텍스트 안에 $...$로 수식을 작성합니다; font_size가 전체 크기를 제어합니다 ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # "*tex_strings / font_size" 매개변수
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: 전체 색상 (본문 텍스트와 수식이 함께 변경됩니다) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # "color" 매개변수
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: 수학 환경으로 전환 (기본값은 document) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # "tex_environment" 매개변수
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창을 닫습니다


# ===== 예제 2: MathTex —— 분할 가능한 부분이 있는 순수 수식 ===========
```

이 코드가 하는 일:

- 첫 번째는 혼합 본문 텍스트입니다 (`$A = \pi r^2$`는 인라인 수식, 글꼴 크기 40).
- 두 번째는 단 하나의 수식을 담고 있으며, 전체가 `TEAL`로 색칠됩니다.
- 세 번째는 `tex_environment`를 `"align*"`로 전환하여 동일한 내용이 수학 환경에서 어떻게 배치되는지 확인합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> 참고: `tex_environment="document"`에서는 수동으로 줄 바꿈을 위해 `\\`를 사용하지 **마세요** (테스트 결과 두 엔진 모두에서 컴파일에 실패합니다); 줄 바꿈을 하려면 여러 `Tex` 객체로 분할하거나 `align*`/`gather*`와 같은 환경으로 전환하세요.

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | required | 각 위치 인자는 하나의 부분입니다; `{{ }}`는 하나의 부분을 여러 개로 분할합니다 (참조: [부분 메서드](09b-MathTex-부분-메서드-목록-및-제목.md)) |
| `font_size` | `float` | `48` | 글꼴 크기; 예제에서는 48 / 44를 사용합니다. |
| `color` | `ManimColor \| None` | `None` | 전체 색상; 예제에서는 `ORANGE`을 사용합니다. |

#### 예제: 전체 수식 문자열 / 명시적 부분 색칠 / 전체 스타일

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 작성합니다

        # —— 기본값: 각 위치 인자는 하나의 부분입니다; 단일 문자열에는 여러 $...$가 포함될 수 있습니다 ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # "*tex_strings" 매개변수
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— 명시적 부분: 각 부분은 자체 단위이며, 나중에 하나를 색칠하기에 편리합니다 ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # "{{ }}" 부분 분할
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: 전체 스타일 ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # "color / font_size" 매개변수
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창을 닫습니다


# ===== 예제 3: SingleStringMathTex —— 단일 수식 문자열 ===========
```

이 코드가 하는 일: 첫 번째는 전체 수식 문자열을 직접 작성합니다; 두 번째는 `{{ }}`를 사용하여 `x^2+y^2=z^2`를 다섯 부분으로 분할하고 `x`/`y`/`z` 부분을 빨간색, 초록색, 파란색으로 색칠합니다; 세 번째는 정적분이며, `color=ORANGE`과 글꼴 크기 44가 지정됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> 참고: `MathTex` 안에서는 `$`를 다시 쓰지 않습니다 (이미 수학 모드에 있습니다); 부분별로 가져오려면 명시적으로 분할하세요. 단일 문자열 안의 `{{ }}`는 첫 번째 부분만 분할하기 때문입니다 (테스트 결과 두 엔진 모두에서 일관됨).

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `tex_string` | `str` | required | **하나의** 문자열만 취하며 부분을 분할하지 않습니다; `Text` / `MathTex`의 글리프 리프입니다. |
| `font_size` | `float` | `48` | 글꼴 크기; 예제에서는 44 / 64를 사용합니다. |
| `color` | `ManimColor \| None` | `None` | 전체 색상; 예제에서는 `TEAL`을 사용합니다. |

#### 예제: 합 / 전체 문자열 색칠 / 글꼴 크기 확대

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 작성합니다

        # —— 단일 문자열만 취합니다: 부분 분할 없음, 가장 가벼운 수식 객체 ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # "tex_string" 매개변수
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— MathTex와의 차이: 단일 부분을 가지므로 부분별로 가져올 수 없습니다 ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— 크기 조정을 보기 위해 font_size를 한 번 더 변경합니다 ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일:

- 첫 번째는 합 공식입니다 (크기 44).
- 두 번째는 전체 문자열을 `TEAL`로 색칠합니다.
- 세 번째는 `font_size`를 64로 올려 비례적인 크기 조정을 확인합니다—세 가지 모두 분할할 하위 부분이 없는 단일 부분입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> 참고: `SingleStringMathTex`는 세 가지 중 가장 가볍습니다 (단일 글리프 리프 층) 그리고 수식을 표시만 하고 부분으로 분할할 필요가 없는 경우에 적합합니다; 항별로 색칠하려면 `MathTex`를 사용하고 명시적으로 분할하세요.

---

관련: [부분 문자열과 목록](09b-MathTex-부분-메서드-목록-및-제목.md) · [Typst](10-Typst.md) · [Text](08-Text.md)