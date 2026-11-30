# 각도와 콜아웃 박스 (1): 각도와 하이라이트 박스

`Angle`/`RightAngle`은 `line.py`에, 콜아웃 박스 클래스는 `shape_matchers.py`에 있습니다. 각 예제는 함수의 **채울 수 있는 매개변수**를 한 번씩 바꾸며 비교를 위해 한 영상에 이어서 담았습니다.

## 매개변수

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `line1` | `Line` | 필수 | 첫 번째 변입니다. `Line`/`Arrow` 등 어떤 것이든 **받습니다** (예제에서는 두 변이 같은 점에서 시작합니다). |
| `line2` | `Line` | 필수 | 두 번째 변입니다. 하나의 객체는 하나의 각도만 표시할 수 있습니다. 두 각도를 표시하려면 복사본을 두 개 전달하세요. |
| `radius` | `float \| None` | `None` | 표시 호의 반지름입니다. 양수라면 무엇이든 **받습니다**. 생략하면 두 변에서 유도됩니다 (예제에서는 세 경우에 0.45에서 1.5까지 사용합니다). |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | 네 사분면 중 하나를 고릅니다: `(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`; 예제에서는 네 개를 모두 그립니다. |
| `other_angle` | `bool` | `False` | 다른 쪽(우각)을 그립니다. 예제에서는 `True`일 때 큰 빨간 호가 그려집니다. |
| `dot` | `bool` | `False` | 호 안에 점을 추가합니다 (각도의 "크기"를 나타내기 위해). |
| `dot_radius` | `float \| None` | `None` | 점의 반지름입니다. 생략하면 호 반지름의 1/10입니다. |
| `dot_distance` | `float` | `0.55` | 상대적인 점 위치: 꼭짓점에서 0, 호 위에서 1입니다. |
| `dot_color` | `ManimColor` | `WHITE` | 점 색상입니다 (예제에서는 노란 점을 사용합니다). |
| `elbow` | `bool` | `False` | 호 대신 직각 꺾쇠를 사용합니다 (직각을 그리는 가장 쉬운 방법입니다). |
| `get_value(degrees=False)` | 메서드 | — | **사용하지 마세요**: ManimCE 0.21의 업스트림 버그 — `Angle`에는 `angle_value` 속성이 없어 두 엔진 모두 충돌합니다. 각도를 읽으려면 두 변의 `get_angle()` 차이를 사용하세요 (예제의 마지막 블록이 정확히 그렇게 합니다). |

#### 예제: 반지름 / 네 사분면 / 우각 / 점 / 직각 꺾쇠

네 개의 `quadrant` 값을 한 줄에, 그 다음 `other_angle=True`, `dot` 계열, 그리고 `elbow=True`를 차례로, 각 셀마다 매개변수 캡션이 붙어 있습니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— 네 사분면 값: 같은 각도, 다른 사분면에 표시 호가 그려짐 ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # "quadrant" 매개변수
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # "line1" 매개변수
            l2 = Line(ORIGIN, UP * 1.6)   # "line2" 매개변수
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # "radius / quadrant" 매개변수
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.5, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=0.5)   # 각도를 하나씩 그리고 사분면 캡션을 표시합니다

        # —— other_angle (우각) + 점 계열: 호 안에 점을 추가하고 반지름/위치/색상을 바꿉니다 ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # "other_angle=True" 매개변수
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.6, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # 우각 + 캡션

        l1b = Line(ORIGIN, RIGHT * 1.6)   # 두 번째 변의 또 다른 복사본 (하나의 객체는 하나의 각도만 표시 가능)
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # "dot / dot_radius / dot_distance / dot_color" 매개변수
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.6, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # 점과 함께 + 캡션

        # —— elbow=True: 호 대신 직각 꺾쇠 사용; get_value()가 각도 값을 읽습니다 ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # "elbow=True" 매개변수
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value()는 ManimCE 0.21의 업스트림 버그로 인해 작동하지 않습니다 (Angle에는 angle_value 속성이 없어서,
        # 두 엔진 모두 충돌합니다). 그래서 여기서는 두 변의 방향 각도 차이에서 같은 값을 읽습니다
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # 두 방향 각도의 차이 = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=0.6)   # 꺾쇠 + 각도 읽기
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창을 닫습니다


# ===== 예제 2: Angle.from_three_points —— 세 점으로 각도 표시 ======
```

이 코드가 하는 일: 첫 번째 줄은 같은 두 변을 가진 네 개의 그룹으로, `quadrant`만 바뀌므로 네 사분면의 표시 호가 차례로 나타납니다. 한눈에 이 매개변수가 "호를 어느 쪽에 그릴지"를 고른다는 것을 알 수 있습니다. 그 다음:

- `other_angle=True`는 빨간 우각을 반대편에 그립니다;
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color`는 호 안에 점을 배치하며 위치, 크기, 색상을 모두 조절할 수 있습니다;
- 마지막으로 `elbow=True`는 호를 직각 꺾쇠로 바꾸고 두 변의 방향 각도 차이에서 `90.0`을 읽어 캡션에 표시합니다 (`get_value()` 자체는 업스트림 버그로 작동하지 않습니다. 매개변수 표 참조).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> 참고: `radius`를 생략하면 두 변에서 유도됩니다. 변이 매우 짧으면 표시 호가 꼭짓점에 달라붙으므로 고정된 크기를 원한다면 명시적으로 전달하세요. `quadrant`와 `other_angle`은 서로 다른 것입니다 — 전자는 사분면을 고르고 후자는 "보각 쪽"을 고릅니다. 둘을 함께 사용하면 네 방향을 그리는 모든 방법을 다룰 수 있습니다.

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | 필수 | 첫 번째 변의 끝점 (꼭짓점 아님) |
| `B` | `Point3DLike` | 필수 | **꼭짓점**: 각도는 B에 표시되며 두 변은 B→A와 B→C입니다 |
| `C` | `Point3DLike` | 필수 | 두 번째 변의 끝점 |
| `**kwargs` | — | — | 나머지 매개변수는 `Angle`과 동일합니다 (예제에서는 `radius=0.7, color=GOLD`를 사용) |

#### 예제: 세 점에서 각도 표시하기

세 개의 흰 점이 A/B/C를 화면에 배치하고 각도는 중간 점 B에 표시됩니다 — 먼저 `Line`을 그릴 필요가 없습니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # "A" 매개변수: 시작점
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # "B" 매개변수: 꼭짓점
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # "C" 매개변수: 끝점
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # 세 꼭짓점을 작은 점으로 표시
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # 세 점으로 각도 표시 (B가 꼭짓점)
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), run_time=0.4)   # 먼저 점들을 표시
        win.play(Create(ang), FadeIn(cap), run_time=0.7)   # 그 다음 각도를 그림
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창을 닫습니다


# ===== 예제 3: RightAngle —— 직각 표시의 길이와 색상 =====
```

이 코드가 하는 일: `a`/`b`/`c`는 세 개의 화면 좌표입니다. 먼저 `FadeIn(dots)`가 세 점을 그려서 위치를 확인할 수 있게 하고, 그 다음 `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — **각도는 중간 점 B에 표시**되며 두 변은 B→A와 B→C입니다. `**kwargs`는 `Angle`과 정확히 동일하므로 반지름, 색상, `dot` 등이 모두 그대로 작동합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> 참고: 세 점의 순서는 A(한 변 위의 점) → B(꼭짓점) → C(다른 변 위의 점)이므로 꼭짓점을 가운데에 두세요. 순서를 바꾸면 각도가 다른 점에 표시되며, 그림에서 바로 확인할 수 있습니다.

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `line1` | `Line` | 필수 | 첫 번째 변 |
| `line2` | `Line` | 필수 | 두 번째 변 |
| `length` | `float \| None` | `None` | 작은 사각형 모서리의 한 변 길이. 양수라면 무엇이든 **받습니다**; 생략하면 두 변에서 유도됩니다 (예제에서는 0.25 / 0.6 / 생략을 사용) |
| `**kwargs` | — | — | 색상과 같은 공통 매개변수 (예제에서는 빨강/초록/파랑 사용) |

#### 예제: 0.25 / 0.6 / 기본값의 작은 사각형 모서리

`length`와 색상만 바꾼 세 개의 동일한 직각: `0.25`, `0.6`, 그리고 전달하지 않음(자동).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— 길이를 0.25 / 0.6으로 명시적으로 지정, 다른 색상 사용 ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # "length=0.25" 매개변수
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # 작은 직각 표시 + 캡션

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # "length=0.6" 매개변수
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # 큰 직각 표시 + 캡션

        # —— 길이 생략: 두 변에서 유도됨 ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # length 전달하지 않음 (기본값 None)
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=0.5)   # 자동 길이 + 캡션
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창을 닫습니다


# ===== 예제 4: SurroundingRectangle —— 색상 / 여백 / 모서리 반경 ======
```

이 코드가 하는 일: 세 개의 직각이 나란히 있습니다. `length`가 0.25에서 0.6으로, 그리고 생략으로 이어지면서 작은 사각형 모서리가 매개변수에 따라 커지고 마지막에는 두 변에서 유도된 크기를 갖습니다. 색상은 빨강/초록/파랑으로 `**kwargs`도 평소처럼 작동함을 확인합니다. 이는 `Angle(..., elbow=True)`의 축약형이며, 호 반지름을 수동으로 조정하는 것보다 이렇게 직각을 그리는 것이 더 간편합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> 참고: `length`는 사각형 모서리의 두 짧은 변의 **한 변 길이**입니다 (반지름 아님). 너무 크게 하면 두 변 자체의 길이를 넘어서 각도를 "감싸는" 것처럼 보입니다. 두 변이 특히 짧을 때는 더 작은 값을 명시적으로 전달하세요.

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | 필수 | 프레임을 씌울 객체들. **여러 개를 받습니다**; 여러 객체가 주어지면 **전체 경계 상자**를 사용합니다 (예제에서는 하나와 두 개를 각각 한 번씩 사용). |
| `color` | `ManimColor` | `PURE_YELLOW` | 프레임 색상 (예제에서는 빨강/청록을 각각 한 번씩 사용). |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | 객체로부터의 거리. `(가로, 세로)` 쌍으로도 전달 가능합니다. |
| `corner_radius` | `float` | `0.0` | 모서리 반경. 0이면 날카로운 모서리입니다. |

#### 예제: 단일 객체 / 큰 여백과 둥근 모서리 / 두 객체

왼쪽부터 오른쪽으로: 기본 프레임, `buff=0.45`와 둥근 모서리, 그리고 "두 객체를 함께 프레임" (전체 경계 상자).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— 단일 객체: 기본 밝은 노랑, 여백 0.1, 둥근 모서리 없음 ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # "*mobjects" 매개변수에 객체 하나만 전달
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)   # 먼저 프레임 씌울 객체를 그림
        win.play(Create(f1), FadeIn(cap), run_time=0.5)   # 그 다음 기본 프레임 + 캡션 추가

        # —— 더 큰 여백 + 둥근 모서리 + 다른 색상 ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # "color / buff / corner_radius" 매개변수
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(f2), FadeIn(cap2), run_time=0.5)   # 넓고 둥근 프레임 + 캡션

        # —— 여러 객체: 전체 경계 상자를 사용 ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # "*mobjects" 매개변수에 두 객체: 전체 경계 상자
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.4)
        win.play(Create(f3), FadeIn(cap3), run_time=0.5)   # 전체 경계 상자 + 캡션
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창을 닫습니다


# ===== 예제 5: BackgroundRectangle —— 배경 / 획 / 불투명도 / 여백 ===
```

이 코드가 하는 일: 세 개의 프레임이 차례로 나타납니다.

- 첫 번째는 아무것도 전달하지 않아 기본 밝은 노랑, 여백 0.1, 날카로운 모서리를 얻습니다.
- 두 번째는 `buff`를 0.45로 올리고 `corner_radius`를 0.25로 설정하고 빨강으로 바꿔서 프레임이 객체에서 확실히 멀어지고 둥근 모서리를 갖습니다.
- 세 번째는 두 객체(삼각형 + 점)를 한 번에 전달하고 프레임이 둘 다 감쌉니다 — `*mobjects`가 몇 개를 모으든 그것이 사용하는 전체 경계 상자입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> 참고: `buff`는 `(가로, 세로)` 쌍으로 전달하여 두 방향을 따로 조절할 수도 있습니다. 프레임은 획만 그리므로(채우기 없음) 객체 위에 겹쳐도 내용을 가리지 않습니다. 정말로 가리고 싶다면 `z_index`와 함께 사용하거나 `BackgroundRectangle`로 전환하세요.

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | 필수 | 배경을 깔 객체들. 여러 개 허용 (하나의 경계 상자로 처리). |
| `color` | `ManimColor \| None` | `None` (검정으로 취급) | 배경 색상. 생략하면 검은 배경으로, 어두운 그림 위에서 가독성을 높이는 데 좋습니다. |
| `stroke_width` | `float` | `0` | 배경 블록의 획 두께. 0이면 획 없음. |
| `stroke_opacity` | `float` | `0` | 획 불투명도. |
| `fill_opacity` | `float` | `0.75` | 채우기 불투명도. 0.75 = 배경이 25% 비쳐 보임. |
| `buff` | `float \| tuple[float, float]` | `0` | 객체보다 얼마나 더 큰지. |

#### 예제: 기본 검은 배경 / 획이 있는 색조 배경 / 더 큰 여백

세 개의 배경: 기본 (75% 검정), 획이 있는 반투명 보라색, 그리고 `buff`가 더 큰 청록색, 텍스트보다 고리만큼 큽니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— 기본값: 흰 텍스트 아래 75% 불투명 검은 배경 ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # 기본 매개변수 값: color=None (검정으로 취급), fill_opacity=0.75, buff=0
        win.play(FadeIn(b1), run_time=0.4)   # 먼저 배경을 깔고
        win.play(FadeIn(t1), run_time=0.4)   # 그 다음 텍스트 추가

        # —— 색상 변경 + 획 추가 + 불투명도 조절 ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # "color / stroke_width / stroke_opacity / fill_opacity" 매개변수
        win.play(FadeIn(b2), run_time=0.4)
        win.play(FadeIn(t2), run_time=0.4)

        # —— 더 큰 여백: 배경이 텍스트보다 고리만큼 큼 ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # "buff=0.35" 매개변수
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.4)
        win.play(FadeIn(t3), run_time=0.4)   # 배경이 텍스트보다 고리만큼 큼
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창을 닫습니다


# ===== 예제 6: Cross / Underline —— 부정하는 두 가지 방법 ====================
```

이 코드가 하는 일: 각 블록은 "먼저 `FadeIn`으로 배경 블록, 그 다음 `FadeIn`으로 텍스트"이며, 그 순서가 쌓이는 순서입니다.

- 첫 번째는 아무것도 전달하지 않아 75% 불투명 검은 배경입니다 (어두운 그림에서는 반드시 보이지는 않지만 더 밝은 색으로 바꾸거나 획을 추가하면 분명해집니다).
- 두 번째는 보라색으로 바꾸고 4px 획을 추가하고 채우기를 0.5로 낮춥니다.
- 세 번째는 `buff`를 0.35로 설정하여 배경 블록이 텍스트보다 사방으로 고리만큼 큽니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> 참고: 배경은 **독립적인 mobject**이므로 이미 씬에 있는 것을 덮으려면 나중에 정렬되도록 해야 합니다 (`add` 순서 또는 `z_index`). 기본 `color=None`은 검정으로 취급되어 순수 검은 배경에서는 거의 보이지 않습니다 — 어두운 그림에서 "가독성 향상" 용도가 바로 그것입니다.

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | 가로지를 객체: 십자의 위치와 크기가 이를 따릅니다. 생략하면 기본 크기의 십자를 얻습니다. |
| `Cross.stroke_color` | `ManimColor` | `RED` | 십자 색상 |
| `Cross.stroke_width` | `float` | `6.0` | 획 두께 |
| `Cross.scale_factor` | `float` | `1.0` | 가로지르는 객체에 대한 상대적 크기 |
| `Underline.mobject` | `Mobject` | 필수 | 밑줄을 그을 객체: 선 길이는 자동으로 그 너비와 같습니다. |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | 객체로부터 세로 거리 |

#### 예제: 십자의 색상 / 너비 / 크기 + 두 개의 밑줄 여백

왼쪽에 두 개의 십자 (기본 vs 두껍고 노란 1.4배 크기), 오른쪽에 두 개의 밑줄 (텍스트에 바짝 vs 멀리).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩합니다
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— Cross: 위치와 크기는 가로지르는 객체에 의해 결정 ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # "mobject=sq" 매개변수: 십자가 사각형 위에 놓이고 크기가 사각형을 따름
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)
        win.play(Create(x1), FadeIn(cap1), run_time=0.5)

        # —— 다른 색상 / 너비 / 크기 ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # "stroke_color / stroke_width / scale_factor" 매개변수
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(x2), FadeIn(cap2), run_time=0.5)

        # —— Underline: 너비와 여백만 제공 (길이는 객체의 너비를 따름) ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # "buff=0.08" 매개변수
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.4)
        win.play(Create(u1), FadeIn(cap3), run_time=0.5)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # "buff=0.5" 매개변수: 텍스트에서 더 멀리
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.4)
        win.play(Create(u2), FadeIn(cap4), run_time=0.5)
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `Cross(sq)`의 십자가 자동으로 사각형을 채웁니다. 두 번째 십자는 노란색으로 바꾸고 획 두께 14, `scale_factor=1.4`로 설정하여 원보다 확실히 크고 두껍습니다. `Underline`은 객체와 `buff`만 받으며 선 길이는 항상 객체의 너비와 같으므로 `buff=0.08`은 텍스트에 바짝 붙고 `buff=0.5`는 멀리 떨어집니다. 나란히 놓으면 `buff` 매개변수를 한눈에 알 수 있습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> 참고: `Cross`의 `scale_factor`는 **가로지르는 객체**의 크기에 대한 상대값이며 절대 길이가 아닙니다. `Underline`의 색상/너비를 바꾸려면 `**kwargs`를 통해 (`color=`, `stroke_width=`) 전달하고 길이는 그대로 두세요.

---

관련: [각도와 콜아웃 박스 (2)](04b-Labeled-Annotations.md) · [선과 화살표](02-Lines-and-Arrows.md) · [VMobject 스타일](07-VMobject-Styles.md)