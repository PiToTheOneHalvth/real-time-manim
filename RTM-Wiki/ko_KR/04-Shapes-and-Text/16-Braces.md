# 브레이스 주석

"객체 옆에 브레이스를 그리고 캡션을 추가"하는 주석 계열: `mobject/svg/brace.py`에 정의되어 있으며, 매뉴얼 항목은 `BraceText`입니다(`BraceWithText`는 없음). 각 클래스마다 예제 하나씩, 각 예제는 해당 클래스의 **채울 수 있는 매개변수**를 각각 한 번씩 변경합니다.

> **`get_text` / `get_tex`의 kwargs는 `put_at_tip`에만 전달됩니다**: `Brace.get_text(*text, **kwargs)` 내부에서 `**kwargs`는 모두 `put_at_tip(mob, **kwargs)`에 전달되며(결국 `mob.next_to(..., **kwargs)`로 이어짐), 따라서 `get_text("x", font_size=20)` / `get_tex("x", font_size=20)`은 `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'`를 발생시킵니다.
> 글꼴 크기/색상은 **객체를 돌려받은 후에** 설정해야 합니다: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; `buff`와 `aligned_edge` 같은 `next_to` 매개변수만 직접 전달할 수 있습니다.

## 매개변수

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | 필수 | 주석 대상 객체(브레이스가 자동으로 위치와 길이를 가져옴) |
| `direction` | `array-like` | `DOWN` | 브레이스의 방향; 예제는 `DOWN`/`UP`/`LEFT`/`RIGHT` 네 방향을 모두 그림 |
| `buff` | `float` | `0.2` | 객체와의 간격; 예제는 `0.9`를 기본값과 비교 |
| `sharpness` | `float` | `2` | 모서리의 날카로운 정도; 예제는 `6`을 사용(더 뾰족한 끝, 더 가파른 전환) |
| `stroke_width` | `float` | `0` | 획 두께; 예제는 `2`를 사용 |
| `fill_opacity` | `float` | `1.0` | 채우기 불투명도; 예제는 `0.5`를 사용 |
| `background_stroke_width` | `float` | `0` | 배경 획 두께; 예제는 `10`을 사용(더 두꺼운 바깥 링) |
| `background_stroke_color` | `ManimColor` | `BLACK` | 배경 획 색상; 예제는 `RED`를 사용 |

메서드: `get_text(*text, **kwargs)`(끝에 `Tex`를 배치하고 반환), `get_tex(*tex, **kwargs)`(`MathTex`를 사용하는 동일한 기능), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()`(끝점 좌표), `get_direction()`(방향 벡터).

#### 예제: 네 방향 / `buff` + `sharpness` / 획과 채우기 / 다섯 가지 메서드

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— direction: 브레이스가 객체의 어느 쪽에 있는지 ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # "direction" 매개변수
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # "mobject / direction" 매개변수
            lbl = br.get_text(name, buff=0.06)   # "get_text" 메서드: kwargs는 put_at_tip(즉 next_to의 buff)에만 전달됨
            lbl.scale(0.55).set_color(GREY_B)   # Tex의 글꼴 크기/색상은 이후에 설정해야 함(get_text는 해당 kwargs를 받지 않음)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # 네 방향이 차례로 나타남
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: 객체와의 간격, 모서리 날카로움 ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # "buff / sharpness" 매개변수
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # "get_text" 메서드
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # "stroke_width / fill_opacity / background_*" 매개변수
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # "get_text" 메서드 (Tex는 수학 모드: 문자열에 밑줄을 넣지 말 것)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— 메서드: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # "get_tex" 메서드: MathTex 라벨로 전환
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # "get_tip()" 메서드: 끝점 좌표 가져오기
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # "get_direction()" 메서드: 방향 벡터 가져오기
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # 끝점 라벨과 get_tex 라벨이 같은 위치를 공유하므로 먼저 이전 것을 제거
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # "put_at_tip(mob)" 메서드: 객체를 끝점에 배치
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # 결과를 확인하기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: BraceText —— 브레이스 + 일반 텍스트를 한 번에 ==========
```

이 코드가 하는 일: 네 개의 섹션.

- 첫 번째 섹션은 네 가지 `direction` 각각에 대해 동일한 사각형에 브레이스를 하나씩 그리고, 각 브레이스에 `get_text`로 방향 이름을 씁니다.
- 두 번째 섹션은 `buff`를 0.9로, `sharpness`를 6으로 올립니다; 브레이스가 확실히 더 멀어지고 끝이 더 뾰족해집니다.
- 세 번째 섹션은 수평선에 브레이스를 추가하고 `stroke_width`(2), `fill_opacity`(0.5), `background_stroke_width`(10), `background_stroke_color`(RED)를 동시에 변경합니다.
- 마지막 섹션은 메서드를 보여줍니다: 공식 라벨을 위한 `get_tex`, 끝점 좌표를 가져와 노란 점을 그리는 `get_tip()`, 방향 벡터를 읽기로 출력하는 `get_direction()`, 그리고 다른 객체를 끝점에 배치하는 `put_at_tip()`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> 참고: `sharpness`가 너무 작으면(예: 1) 끝이 뭉툭해져 호처럼 보입니다; `background_stroke_*`는 브레이스의 **바깥쪽** 링에 두꺼운 테두리를 그리므로(`stroke_width`는 안쪽 링) 두 레이어를 서로 다른 색상으로 지정할 수 있습니다.

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `obj` | `Mobject` | 필수 | 주석 대상 객체 |
| `text` | `str \| Mobject` | 필수 | 주석 텍스트 |
| `label_constructor` | `class` | `Text` | 텍스트 렌더링 클래스; 예제는 비교를 위해 `MathTex`로 전환(`MathTex`는 LaTeX를 거치므로 공식이 더 깔끔하게 보임) |
| `brace_direction` | `array-like` | `DOWN` | 브레이스의 방향; 예제는 `RIGHT` / `UP`을 사용 |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | 라벨 글꼴 크기; 예제는 `24` / `60`을 사용 |
| `buff` | `float` | `0.2` | 브레이스와 객체 사이의 간격; 예제는 `0.7`을 사용 |
| `brace_config` | `dict \| None` | `None` | 내부 `Brace`에 전달되는 스타일; 예제는 `{"color": ORANGE}`을 사용 |

`BraceLabel`의 `Text` 버전입니다: "브레이스 + 일반 텍스트"를 한 번에 구성하며, 텍스트가 자동으로 끝점 바로 바깥에 배치됩니다.

#### 예제: 기본값 / `MathTex`로 전환 / 방향 + 간격 + 스타일 / 큰 글꼴

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 기본값: label_constructor=Text, 브레이스는 아래쪽 ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # "obj / text" 매개변수
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # 텍스트가 자동으로 끝점 바로 바깥에 배치됨

        # —— label_constructor: 라벨을 MathTex로 전환 ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # "label_constructor" 매개변수
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: 방향, 간격, 브레이스 스타일 ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # "brace_direction / buff / brace_config" 매개변수
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— 브레이스는 위쪽, 더 큰 글꼴로 ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # "font_size" 매개변수
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # 결과를 확인하기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: BraceLabel —— 기본 MathTex 라벨 + 네 가지 메서드 =======
```

이 코드가 하는 일: 각각 `BraceText`가 있는 네 개의 사각형.

- 첫 번째는 기본값입니다: `Text` 라벨, 브레이스는 아래쪽.
- 두 번째는 `label_constructor`를 `MathTex`로 전환하고 `a^2`를 지정합니다.
- 세 번째는 `brace_direction=RIGHT`, `buff=0.7`, `brace_config={"color": ORANGE}`으로 전환합니다.
- 네 번째는 `font_size`를 60으로 올리고 브레이스를 위쪽으로 향하게 합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> 참고: `BraceText`의 `**kwargs`는 `BraceLabel`로 전달되므로 `BraceLabel`의 모든 매개변수(`brace_direction`, `font_size`, `buff`, `brace_config`)를 여기서 사용할 수 있습니다.

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `obj` | `Mobject` | 필수 | 주석 대상 객체 |
| `text` | `str \| Mobject` | 필수 | 라벨 내용(문자열이 LaTeX를 거치므로 기본적으로 공식을 직접 작성할 수 있음) |
| `brace_direction` | `array-like` | `DOWN` | 브레이스의 방향; 예제는 `LEFT`를 사용 |
| `label_constructor` | `class` | `MathTex` | 라벨 렌더링 클래스(`BraceText`는 이것을 `Text`로 전환한 것) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | 라벨 글꼴 크기; 예제는 `30`을 사용 |
| `buff` | `float` | `0.2` | 간격 |
| `brace_config` | `dict \| None` | `None` | 브레이스 스타일; 예제는 `{"color": TEAL}`을 사용 |

메서드: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)`(브레이스와 라벨을 함께 가져오는 애니메이션 그룹), `change_label(*text)`(라벨만 변경), `change_brace_label(obj, *text)`(객체 + 라벨 변경), `shift_brace(obj)`(브레이스를 객체에 다시 부착).

#### 예제: 기본값 / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 기본값: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # "obj / text" 매개변수
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # "creation_anim" 메서드

        # —— change_label: 라벨 텍스트 교체 ——
        old_label = bl.label   # 등장 애니메이션이 이전 라벨을 씬에 별도로 추가하므로: 라벨을 변경할 때 함께 제거
        bl.change_label(r"\sqrt{2}")   # "change_label(*text)" 메서드
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: 브레이스를 다른 쪽으로 이동(텍스트가 따라감) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # "brace_direction / font_size / brace_config" 매개변수
        bl.shift_brace(sq)   # "shift_brace(obj)" 메서드: 객체에 다시 부착
        win.play(GrowFromCenter(bl2), run_time=0.6)   # 비교를 위해 왼쪽에 하나 더 추가

        # —— change_brace_label: 객체 + 라벨 변경 ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # "change_brace_label(obj, *text)" 메서드
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # 결과를 확인하기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 4: BraceBetweenPoints —— 두 점 사이의 거리 표시
```

이 코드가 하는 일: 사각형에 기본 `BraceLabel`(`MathTex` 라벨 `2 \times 2`)을 부여하고 `creation_anim()`으로 직접 가져온 다음, 세 가지 메서드를 차례로 보여줍니다.

- `change_label(r"\sqrt{2}")`가 텍스트를 교체합니다.
- 비교를 위해 청록색 브레이스로 왼쪽을 가리키는 다른 인스턴스를 만들고, 그 사이에 `shift_brace(sq)`를 한 번 호출하여 "객체에 다시 부착"을 보여줍니다.
- 마지막으로 `change_brace_label(sq2, "moved")`로 라벨 인스턴스를 다른 초록색 사각형으로 이동합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> 참고: `change_label` / `change_brace_label` / `shift_brace`는 모두 **객체를 즉시 변경**합니다(애니메이션이 아님); 과정을 보려면 `win.play(bl.creation_anim())`으로 이어가거나 `bl.label`에 대해 `Write`/`Transform`을 별도로 수행하세요.

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point_1` | `array-like` | 필수 | 끝점 1 |
| `point_2` | `array-like` | 필수 | 끝점 2 |
| `direction` | `array-like` | `ORIGIN` | 방향(`ORIGIN`이면 연결선에 수직인 방향을 자동으로 선택); 예제는 `DOWN` / `UP` / `LEFT`를 사용 |

Mobject에 의존하지 않고 두 점 사이에 곧바로 브레이스를 그리며, "두 점 사이의 거리 / 어떤 구간"을 주석 처리하는 데 유용합니다; 마찬가지로 `get_text` / `get_tex`로 라벨을 붙일 수 있습니다.

#### 예제: 수평 `DOWN`/`UP` + 공식 라벨 + 수직 `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— direction=DOWN: 수평인 두 점 아래쪽 ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # "point_1 / point_2 / direction" 매개변수
        lbl = bb.get_text("distance")   # "get_text" 메서드
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: 같은 점 쌍 위쪽 ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # 매개변수를 UP으로 전환
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: 공식을 라벨로 사용; 같은 객체에 라벨을 붙일 수 있음 ——
        lbl2 = bb2.get_tex(r"\Delta x")   # "get_tex" 메서드
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— 수직인 두 점 + LEFT 방향 ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # 결과를 확인하기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 5: ArcBrace —— 곡선 브레이스 ===============================
```

이 코드가 하는 일: 왼쪽과 오른쪽의 두 파란 점 사이에 브레이스를 세 방향 각각에 대해 한 번씩 그립니다.

- 먼저 아래쪽(`direction=DOWN`), `get_text("distance")`로 라벨을 붙임.
- 그다음 같은 점 쌍 위쪽(`direction=UP`)에 하나 더, `get_tex(r"\Delta x")`로 전환.
- 마지막으로 수직으로 배열된 두 점의 왼쪽에 `direction=LEFT`로 하나 더, 라벨은 `dy`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> 참고: `direction`이 `ORIGIN`(기본값)이면 브레이스가 "연결선에 수직인" 방향을 스스로 찾습니다; 하지만 선 자체가 기울어져 있으면 결과가 방향을 지정하는 것보다 덜 직관적일 수 있으므로, 기울어진 선의 경우 `UP`/`DOWN`을 명시적으로 지정하는 것이 좋습니다.

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | 주석 대상 호; `None`이면 **단위원**을 사용(예제의 마지막 섹션에서 이를 보여줌) |
| `direction` | `array-like` | `RIGHT` | 브레이스의 방향(호의 바깥쪽/안쪽); 예제는 `RIGHT` / `LEFT`를 사용 |

호를 따라 그려지는 곡선 브레이스로, 각도/호 구간을 주석 처리하는 데 사용됩니다; 마찬가지로 `get_text`로 라벨을 붙일 수 있습니다.

#### 예제: `RIGHT`/`LEFT` 두 방향 + 사용자 지정 호 + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 호에 브레이스 추가: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # "arc / direction" 매개변수
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: 호의 다른 쪽으로 전환 ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # 매개변수를 LEFT로 전환
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— 자체 호 사용: 더 큰 호 + 라벨 ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # "get_text" 메서드
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: 기본적으로 단위원 ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # "arc=None" 매개변수
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # 결과를 확인하기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 세 개의 블록.

- 왼쪽의 90° 호에 브레이스를 추가(`direction=RIGHT`)하고, 비교를 위해 같은 호에 `direction=LEFT`로 하나 더 추가합니다.
- 오른쪽에 또 다른 90° 호를 그리고 브레이스를 붙인 다음, `get_text("90 deg")`로 각도를 라벨링합니다.
- 마지막으로 `arc`에 아무것도 전달하지 않아 단위원을 감싸는 브레이스가 만들어지고, `arc=None (unit circle)`로 라벨링됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> 참고: `ArcBrace`의 브레이스 반지름은 호를 따르므로 호가 짧을수록 브레이스가 더 평평해집니다; 각도를 주석 처리할 때는 보통 `direction`을 호의 바깥쪽에 두며(기본값 `RIGHT`가 바깥쪽 방향임).

---

관련: [각도와 콜아웃 박스](04-Angles-and-Callout-Boxes.md) · [라벨 주석](04b-Labeled-Annotations.md) · [이미지와 SVG](15-Images-and-SVG.md)