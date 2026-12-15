# Code blocks

`Code`는 화면에 코드를 표시하기 위해 **구문 강조**(Pygments 기반, 50가지 색 구성표)된 코드 블록으로 소스를 렌더링합니다. 두 함수 각각에 대한 예제입니다.

> **두 가지 생성 방법**: `code_string=`은 소스 문자열을 직접 받고(모든 예제에서 사용), `code_file=`은 파일 경로를 받아 파일을 읽습니다. 둘 중 하나를 선택하세요. `language`를 생략하면 파일 확장자에서 추론되므로 문자열 생성 시 명시적으로 작성하는 것이 좋습니다.

## 매개변수

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | 파일을 소스로 읽음; `code_string`의 대안 |
| `code_string` | `str \| None` | `None` | 소스 문자열을 직접 제공(예제에서 사용; 줄바꿈은 `\n`, 들여쓰기는 `\t`) |
| `language` | `str \| None` | `None` | 구문 강조용 언어 이름(`"python"`, `"javascript"` 등); 생략하면 파일 확장자에서 추론 |
| `formatter_style` | `str \| Style` | `"vim"` | 색 구성표; 예제에서는 `"vim"` / `"monokai"` 사용; 옵션은 `Code.get_styles_list()` 참조 |
| `tab_width` | `int` | `4` | 탭 폭(`\t` 하나가 몇 글자인지); 예제에서는 `8` 사용 |
| `add_line_numbers` | `bool` | `True` | 줄 번호 표시 여부 |
| `line_numbers_from` | `int` | `1` | 첫 줄 번호; 예제에서는 `10`부터 시작 |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | 배경 스타일: `rectangle`은 평평한 색 블록, `window`는 제목 표시줄이 있는 창처럼 보임 |
| `background_config` | `dict \| None` | `None` | 배경 사각형에 전달되는 스타일(예: `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | 내부 `Paragraph`에 전달되는 설정(예: 글꼴) |

`Code`(`VGroup`: 배경과 각 텍스트 줄)를 반환하며, 전체적으로 `scale`/`move_to`하거나 줄별로 서브 객체를 가져와 개별적으로 색상을 지정할 수 있습니다.

#### 예제: 언어 / 줄 번호 / 탭 / 배경 스타일 / 색 구성표 / 두 설정 모두

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— code_string + language: 기본 tab_width=4, 줄 번호 켜짐, 사각형 배경 ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # "code_string / language" 매개변수
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=1.5)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # "tab_width" 매개변수
                  add_line_numbers=True, line_numbers_from=10)   # "add_line_numbers / line_numbers_from" 매개변수
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        cap2 = Text("tab_width=8, numbering from 10", font_size=18, color=GREY_B).next_to(c2, UP, buff=0.3)
        win.play(Write(c2), FadeIn(cap2), run_time=1.3)
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: 창 스타일 배경과 색 구성표 ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # "background" 매개변수
                  formatter_style="monokai")   # "formatter_style" 매개변수
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        cap3 = Text('background="window"', font_size=18, color=GREY_B).next_to(c3, DOWN, buff=0.3)
        win.play(Write(c3), FadeIn(cap3), run_time=1.3)

        # —— background_config / paragraph_config: 스타일 전달 ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # "background_config" 매개변수
                  paragraph_config={"font": "monospace"})   # "paragraph_config" 매개변수
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=1.2)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: Code.get_styles_list —— 사용 가능한 색 구성표 =====
```

이 코드가 하는 일: 네 개의 코드 블록 각각이 매개변수 그룹 하나를 보여줍니다.

- 첫 번째는 가장 평범한 `language="python"`(기본 탭 폭 4, 줄 번호 켜짐, 사각형 배경)입니다.
- 왼쪽 아래는 `tab_width`를 8로 설정하고 줄 번호를 10부터 시작합니다.
- 오른쪽 아래는 `background="window"`와 `formatter_style="monokai"`를 함께 사용하여 창 스타일 베이스와 어두운 구성표를 명확히 보여줍니다.
- 마지막 블록은 `background_config`(청록 획, 채우기 0.3)와 `paragraph_config`(고정폭 글꼴)를 모두 전달합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> 참고: `code_string` 안의 줄은 공백 또는 `\t`로 들여쓰세요. 혼합하면 `tab_width`가 "작동하지 않는" 것처럼 보입니다. `background="window"`는 제목 표시줄을 추가하고 `rectangle`보다 높이가 더 크므로 레이아웃 시 약간의 여유 공간을 남겨두세요.

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (매개변수 없음) | — | — | 사용 가능한 모든 색 구성표 이름을 반환(현재 50개, 예: `vim`, `monokai`, `friendly` 등) |

이것은 **클래스 메서드**입니다. `Code.get_styles_list()`처럼 직접 호출하세요. 반환되는 문자열 리스트는 `formatter_style`이 허용하는 값을 알려줍니다.

#### 예제: 처음 6개 나열 + 동일 코드를 세 가지 색 구성표로

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        styles = Code.get_styles_list()   # "get_styles_list()" 메서드: 사용 가능한 모든 색 구성표 이름 반환
        # —— 처음 여섯 이름을 하나씩 화면에 표시(일반적인 몇 개보다 훨씬 많다는 것을 보여줌) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=1.3)

        # —— 동일한 코드 블록을 세 가지 스타일로, 차이를 한눈에 확인 ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # "formatter_style" 매개변수
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=1.2)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 왼쪽에는 `get_styles_list()`에서 처음 6개의 이름과 총 개수(현재 50)가 열로 배치되고, 오른쪽에는 동일한 Python 코드 조각이 `vim`, `monokai`, `friendly` 세 가지 `formatter_style`로 렌더링되어 색 구성표 차이가 한눈에 보입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> 참고: `get_styles_list()`가 반환하는 리스트는 Pygments 버전에 따라 달라지므로 하드코딩 전에 해당 메서드를 실행하여 이름이 존재하는지 확인하세요. 예제는 화면을 가득 채우지 않도록 처음 6개만 표시합니다.

---

관련: [Text](08-Text.md) · [LaTeX](09-LaTeX.md) · [테이블](14-테이블.md)
