# Text

세 가지 텍스트 클래스 `Text` / `MarkupText` / `Paragraph`와 `register_font`(글꼴 파일을 일시적으로 등록)가 있습니다. 네 가지 각각에 대한 예제가 하나씩 있습니다.

> **`remove_invisible_chars`는 사용할 수 없습니다**: 현재 버전은 `real_time_manim`에서 이 함수를 내보내지 않습니다(`from real_time_manim import remove_invisible_chars`는 즉시 `ImportError`를 발생시킵니다). 보이지 않는 문자를 제거해야 한다면 글리프별로 직접 필터링하세요.

## 매개변수

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text` | `str` | 필수 | 텍스트 내용; 줄 바꿈에는 `\n`을 사용합니다. |
| `font` | `str` | `""`(기본 글꼴) | 글꼴 패밀리 이름; 예제에서는 `"Arial"`을 사용합니다. |
| `font_size` | `float` | `48` | 글꼴 크기; 예제에서는 40 / 34를 사용합니다. |
| `weight` | `str` | `"NORMAL"` | 글꼴 두께; 예제에서는 `"BOLD"`를 사용합니다. |
| `slant` | `str` | `"NORMAL"` | 기울임(이탤릭); 예제에서는 `"ITALIC"`을 사용합니다. |
| `color` | `ManimColor \| None` | `None` | 전체 색상; 예제에서는 `TEAL`을 사용합니다. |
| `line_spacing` | `float` | `-1`(자동) | 줄 간격; 예제에서는 `1.2`를 사용합니다. |
| `t2c` | `dict \| None` | `None` | 부분 문자열 → 색상 (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | 부분 문자열 → 글꼴 / 두께 / 기울임 |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | 채우기와 획 |

#### 예제: 글꼴 / 글꼴 크기 / 두께 / 기울임 / 줄 간격 / 부분 문자열별 색상

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다.
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다.
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   #write the title
        cap_line = Text("", font_size=24, color=GREY_B).to_edge(DOWN)   #bottom caption (changes per step)
        self.add(cap_line)
        t1 = Text("Hello RTM").move_to([0, 1.5, 0])   #param "text"
        cap_line.become(Text('Text("Hello RTM")', font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t1), run_time=1.2)

        # —— 기본값: 텍스트 한 줄 ——

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.45, 0])   #param "font / font_size / weight / slant"
        cap_line.become(Text('font="Arial"  weight=BOLD  slant=ITALIC',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t2), run_time=1.3)

        # —— color / line_spacing: 두 줄의 전체 색상과 줄 간격 ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -0.75, 0])   #param "color / line_spacing"
        cap_line.become(Text("color=TEAL,  line_spacing=1.2", font_size=24,
                             color=GREY_B).to_edge(DOWN))
        win.play(Write(t3), run_time=1.3)

        # —— t2c: 특정 부분 문자열에만 색상을 지정 ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -1.95, 0])   #param "t2c"
        cap_line.become(Text('t2c={"red": RED, "green": GREEN, "blue": BLUE}',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t4), run_time=1.3)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # RTM 창을 닫습니다.


# ===== Sample 2: MarkupText —— Pango markup text ==========================
```

이 코드가 하는 일: 네 개의 텍스트 줄 각각이 매개변수 그룹 하나를 보여줍니다.

- 첫 번째 줄은 기본 텍스트입니다.
- 두 번째 줄은 `font="Arial"`, `font_size=40`, `weight="BOLD"`, `slant="ITALIC"`을 동시에 지정합니다.
- 세 번째 줄은 두 줄의 텍스트로, `color=TEAL`과 `line_spacing=1.2`를 사용하여 줄 간격을 보여줍니다.
- 네 번째 줄은 `t2c`를 사용하여 `red`/`green`/`blue` 단어를 각각 빨간색, 초록색, 파란색으로 지정합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> 참고: `t2c`/`t2f`/`t2w`/`t2s`의 키는 **부분 문자열**이며 등장 순서대로 매칭됩니다. `line_spacing=-1`은 "자동"을 의미하므로, 명시적인 양수만 배수로 처리됩니다.

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `text` | `str` | 필수 | Pango 마크업 텍스트; 예제에서는 `<b>` / `<i>`만 사용합니다. |
| `font_size` | `float` | `48` | 글꼴 크기; 예제에서는 36 / 32 / 30을 사용합니다. |
| `color` | `ManimColor \| None` | `None` | 전체 색상; 예제에서는 `TEAL`을 사용합니다. |
| `line_spacing` | `float` | `-1` | 줄 간격; 예제에서는 `1.4`를 사용합니다. |
| `font` / `weight` / `slant` | `str` | 기본값 / `NORMAL` | `Text`와 동일합니다. |
| `justify` | `bool` | `False` | Pango가 여러 줄을 양쪽 정렬합니다. |
| `gradient` | `Iterable[color] \| None` | `None` | 전체 문자열 색상 그라데이션 |
| `height` / `width` | `int \| None` | `None` | 텍스트를 지정된 크기 상자에 맞춥니다(`should_center`가 중앙 정렬을 제어). |
| `tab_width` | `int` | `4` | `\t`당 공백 수 |
| `warn_missing_font` | `bool` | `True` | `font`를 로드할 수 없을 때 경고합니다. |

#### 예제: `<b>`/`<i>` / 전체 색상 / 줄 간격

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다.
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다.
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 작성합니다.

        # —— 마크업 문법: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # "text" 매개변수 (Pango 마크업)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=1.5)

        # —— color / font_size: 전체 색상과 글꼴 크기 (마크업 색상이 우선) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # "color / font_size" 매개변수
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=1.5)

        # —— line_spacing / justify: 여러 줄과 정렬 ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # "line_spacing" 매개변수
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기합니다.
        win.close()   # RTM 창을 닫습니다.


# ===== Sample 3: Paragraph —— multiple text blocks, aligned line by line ===
```

이 코드가 하는 일: 첫 번째 줄은 `<b>`와 `<i>` 태그를 사용하여 굵게와 기울임을 적용합니다. 두 번째 줄은 전체 문자열을 `TEAL`로 지정합니다. 세 번째 줄은 `line_spacing=1.4`로 두 줄을 벌려서 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> 참고: RTM은 Pango→SVG 경로를 통해 마크업을 파싱하며, **`<span foreground=…>`와 같은 속성은 파싱에 실패합니다** (`ElementTree.ParseError: no element found`, 그래서 예제에서는 `<b>`/`<i>`만 사용합니다). 특정 부분만 색상을 지정하려면 전체 문자열에 `color`를 주거나 `Text`의 `t2c`를 사용하세요.

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*text` | `str...` | 필수 | 각 위치 인자는 하나의 블록입니다. 예제에서는 3개 블록 / 2개 블록을 사용합니다. |
| `line_spacing` | `float` | `-1` | 블록 간격; 예제에서는 `0.6`을 사용합니다. |
| `alignment` | `str \| None` | `None` | 전체 블록 정렬 (`left`/`center`/`right`); 예제에서는 `"left"` / `"center"`를 사용합니다. |
| `**kwargs` | `Any` | — | 텍스트에 전달됩니다 (`font_size` / `color` / `font`); 예제에서는 `color=ORANGE, font="Arial"`을 사용합니다. |

#### 예제: 왼쪽 정렬된 세 블록 / 블록 간격 0.6 / 색상과 글꼴 전달

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다.
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다.
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 작성합니다.

        # —— 각 위치 인자는 하나의 블록입니다. alignment가 전체 블록을 제어합니다. ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32,
                       line_spacing=1.0).move_to([-0.6, 0.9, 0])   # "*text / alignment" 매개변수
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=1.5)

        # —— line_spacing: 블록 간 간격 ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # "line_spacing" 매개변수
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=1.5)

        # —— **kwargs 전달: 색상 / 글꼴 ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # "**kwargs (color / font)" 매개변수
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기합니다.
        win.close()   # RTM 창을 닫습니다.


# ===== Sample 4: register_font —— temporarily register a font file ========
```

이 코드가 하는 일: 왼쪽 위에는 `alignment="left"`로 정렬된 세 개의 텍스트 블록이 있습니다. 아래 두 개는 `line_spacing`을 0.6으로 줄이고 중앙 정렬로 전환합니다. 오른쪽 두 번째 블록은 `**kwargs`를 통해 전체 블록에 `color=ORANGE`와 `font="Arial"`을 전달합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> 참고: `alignment`는 **전체 블록**을 정렬하며, 각 블록을 독립적으로 정렬하지 않습니다. 블록 간 간격은 `\n`이 아니라 `line_spacing`으로 제어합니다(`\n`은 같은 블록 내부의 줄 바꿈이 됩니다).

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | 필수 | 글꼴 파일 경로; 예제에서는 `C:\Windows\Fonts\arial.ttf`를 사용합니다. |

**컨텍스트 관리자**: `with register_font(path):` 블록 안에서 등록하면, 그 블록 안에서 생성된 `Text`가 해당 글꼴 패밀리 이름으로 글꼴을 사용할 수 있습니다.

#### 예제: `with` 블록 안에서 등록 + 블록 밖에서 재사용 + 미등록 시 폴백

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다.
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다.
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목을 작성합니다.

        # —— 사용법: with 블록 안에서 글꼴 파일 등록; 블록 안에서 생성된 Text가 해당 패밀리 이름을 사용할 수 있습니다. ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # "font_file" 매개변수: 글꼴 파일 경로
        with register_font(font_file):   # "font_file" 매개변수
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=1.5)

        # —— 블록 밖에서 같은 패밀리 이름: 이미 글꼴 캐시에 있으므로 여전히 레이아웃됩니다. ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=1.5)

        # —— 등록 없이 대조군: 시스템에 없는 패밀리 이름은 경고 후 폴백합니다. ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기합니다.
        win.close()   # RTM 창을 닫습니다.
```

이 코드가 하는 일: `with register_font(r"C:\Windows\Fonts\arial.ttf"):` 안에서 `font="Arial"`로 한 줄을 레이아웃합니다. `with` 블록을 벗어난 후에도 같은 패밀리 이름이 여전히 레이아웃됩니다(글꼴 캐시가 이미 알고 있기 때문). 마지막 줄은 `font`를 생략하고 기본 글꼴을 대조군으로 사용하여, 등록된 것이 패밀리 이름에서 파일로의 매핑임을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> 참고: 등록은 **글꼴 파일 내부의 패밀리 이름**(파일 이름이 아님)으로 적용됩니다. `with` 블록은 등록 시점에만 영향을 미치며 이후 사용에는 영향을 주지 않습니다(같은 프로세스 내에서 캐시됨). 따라서 다른 프로세스에서는 다시 등록해야 합니다. 예제는 Windows 글꼴 경로 `C:\Windows\Fonts\arial.ttf`를 사용합니다; macOS에서는 예를 들어 `/System/Library/Fonts/Supplemental/Arial.ttf`, Linux에서는 설치된 Arial 또는 Liberation Sans 파일(예: `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`)을 지정하세요.

---

관련 항목: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [컨테이너 및 그룹화](06-컨테이너-VGroup과-그룹화.md)