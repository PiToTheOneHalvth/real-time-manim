# VMobject 스타일 (2): 불투명도, 광택, 경로 처리

[VMobject 스타일 (1)](07-VMobject-스타일-1-채우기-획-및-전체-객체-스타일.md)에서 이어서: 남은 `VMobject` 스타일 메서드들 — 불투명도, 광택 그라데이션, 경로 평활화/트리밍, 끝선 스타일 등입니다. 각 메서드마다 하나의 예제가 있으며, 각 예제는 해당 메서드의 **채우기 가능한 매개변수**를 한 번씩 변경합니다.

## 매개변수

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `opacity` | `float` | 필수 | 0부터 1까지. 0부터 1 사이의 모든 숫자를 **허용**하며, 채우기와 획을 동시에 변경합니다 (예제에서는 0.25 / 0.6 / 1.0을 비교합니다) |
| `family` | `bool` | `True` | 하위 객체도 변경할지 여부. `True`이면 컨테이너와 하위 객체가 모두 함께 감소하고, `False`이면 컨테이너 자체만 변경되고 하위 객체는 자신의 불투명도를 유지합니다 (예제에서는 두 경우를 나란히 비교합니다) |

#### 예제: 세 가지 불투명도 수준 + `family`의 두 값

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        # —— 세 가지 불투명도 수준: 0.25 / 0.6 / 1.0 (호출하지 않으면 1.0) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # "opacity" 매개변수: 채우기와 획이 함께 변경됩니다
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 하나씩 그리기 + 캡션

        # —— family: 동일한 VGroup에서 True는 하위 객체도 변경하고, False는 컨테이너만 변경합니다 ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # "family=True" 매개변수: 컨테이너와 하위 객체가 함께 감소합니다
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # 두 하위 객체가 페이드아웃됩니다

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # "family=False" 매개변수: 컨테이너만 변경됩니다
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # 하위 객체는 자신의 0.9를 유지합니다
        win.play(Wait(1.6))   # 두 그룹을 비교하기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 2: set_sheen / set_sheen_direction —— 광택 그라데이션 =======
```

이 코드가 하는 일: 첫 번째 줄의 세 사각형은 `opacity`를 0.25 / 0.6 / 1.0으로 가지므로, 오른쪽으로 갈수록 더 불투명해집니다.

아래의 두 `VGroup`(사각형 + 원)은 모두 0.3을 사용하며, 유일한 차이는 `family`입니다: 왼쪽의 `True`는 하위 객체도 함께 페이드시키고, 오른쪽의 `False`는 컨테이너 자체만 변경하여 두 하위 객체는 자신의 0.9를 유지하므로 여전히 불투명해 보입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> 참고: `set_opacity`는 채우기와 획을 **동시에** 변경합니다. 이것이 `set_fill(BLUE, 0.3)`과 구별되는 점입니다. 리프 객체에서는 `family`가 눈에 띄는 차이를 만들지 않으며, 컨테이너(`VGroup`/`Text`)에서만 두 값을 구별할 수 있습니다.

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `factor` | `float` | 필수 | 광택 강도. 0이면 꺼짐(평평한 색상으로 돌아감); 0.2에서 1.5가 일반적인 범위입니다. 예제에서는 0.0 / 0.6 / 1.5를 사용합니다 |
| `direction` | `array-like \| None` | `None` | 그라데이션 방향; 생략하면 객체의 기존 `sheen_direction`을 재사용합니다. 예제에서는 `UP` / `RIGHT`를 각각 한 번씩 사용합니다 |
| `family` | `bool` | `True` | 하위 객체에도 적용할지 여부 |
| `set_sheen_direction(direction, family=True)` | 메서드 | — | 방향만 변경하고, 강도는 마지막 `factor`를 재사용합니다 (예제에서는 먼저 `set_sheen(1.0, UP)`을 호출한 다음 방향을 `DOWN`으로 변경합니다) |

#### 예제: 세 가지 강도 수준 + 두 가지 방향 + 방향만 단독 변경

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        # —— factor의 세 가지 수준 ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # "factor / direction=UP" 매개변수
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0은 꺼짐 / 0.6 / 1.5

        # —— 방향을 RIGHT로 전환하여 광택이 왼쪽에서 오른쪽으로 이동합니다 ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # "direction=RIGHT" 매개변수
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: 방향만 변경하고 강도는 마지막 factor를 재사용합니다 ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # 먼저 UP을 사용합니다
        sq3.set_sheen_direction(DOWN)   # 그 다음 방향만 변경합니다 (family는 기본값 True)
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # 그라데이션 방향을 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 3: make_smooth —— 폴리라인을 부드러운 곡선으로 바꾸기 ======
```

이 코드가 하는 일: 위의 세 파란 사각형은 `factor`만 다릅니다 — 0은 평평한 색상이고, 0.6은 희미한 하이라이트, 1.5는 거의 흰색에서 파란색으로 가는 그라데이션이 됩니다.

아래 두 개는 방향만 따로 보여줍니다: `direction=RIGHT`인 청록색 사각형은 왼쪽에서 오른쪽으로 가는 그라데이션이 되고, 보라색 사각형은 먼저 `set_sheen(1.0, UP)`을 호출한 다음 `set_sheen_direction(DOWN)`으로 방향을 뒤집어 강도를 다시 전달하지 않습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> 참고: 광택은 **채우기**의 그라데이션이며 획은 참여하지 않습니다. `direction`은 그라데이션의 방향을 지정합니다 (하이라이트는 **반대쪽** 끝에 있습니다). 따라서 `UP`은 "위쪽이 밝고 아래쪽으로 갈수록 어두워지는" 모습입니다. 다중 정지점 사용자 정의 그라데이션 색상도 그릴 수 있습니다 (엔진은 첫 번째와 마지막 정지점을 가져와 네이티브 선형 그라데이션을 실행합니다).

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

매개변수 없음; 객체에서 직접 호출합니다. 현재 경로의 모서리 점들을 부드러운 앵커로 바꿉니다 (`change_anchor_mode("smooth")`와 동일). "폴리라인을 곡선으로 바꾸는" 데 사용됩니다.

#### 예제: 동일한 폴리라인, 원본과 평활화된 것을 나란히

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # 폴리라인의 정점들
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # 원본 (모서리가 있음)
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # 평활화될 복사본
        smoothed.make_smooth()   # 모서리 점들을 부드러운 앵커로 바꿉니다: 폴리라인이 곡선이 됩니다
        raw.shift(DOWN * 1.4)   # 위: 원본
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # 먼저 폴리라인을 봅니다
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # 그 다음 평활화된 동일 경로
        win.play(Wait(1.6))   # 비교를 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 4: make_jagged —— 부드러운 곡선을 다시 폴리라인으로 바꾸기 ===
```

이 코드가 하는 일: 같은 정점 집합을 두 번 그립니다 — 회색은 모서리를 유지하고 초록색은 `make_smooth()`를 호출합니다. 두 경로가 차례로 그려지며, 초록색은 각 원래 모서리에서 호로 부풀어 오릅니다: 이것이 "폴리라인을 곡선으로 바꾸는" 것입니다. 정점의 수와 위치는 변하지 않고 앵커 모드만 다릅니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> 참고: `make_smooth()`는 객체를 **제자리에서** 변경합니다 (`self`를 반환하므로 체이닝 가능). 원래 폴리라인을 유지하려면 `poly.copy().make_smooth()`를 사용하세요.

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

매개변수 없음. `make_smooth()`의 역순: 부드러운 앵커를 다시 모서리로 바꿉니다 (`change_anchor_mode("jagged")`와 동일).

#### 예제: 동일한 원, 원본과 "폴리라인 버전"

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # 원은 처음부터 부드럽습니다
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # 부드러운 앵커를 다시 모서리로 바꿉니다: 원이 다각형이 됩니다
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # 먼저 원을 봅니다
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # 그 다음 같은 반지름의 "폴리라인 원"
        win.play(Wait(1.6))   # 비교를 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 5: pointwise_become_partial —— 경로를 따라 일부 구간 잘라내기 ===
```

이 코드가 하는 일: 반지름이 같은 두 원; 오른쪽 원이 `make_jagged()`를 호출하면 윤곽선이 다각형이 됩니다 (점 개수는 변하지 않고 세그먼트가 더 이상 부드럽게 전환되지 않음). 이는 실제로 다각형을 다시 만드는 것이 아니라 동일한 점 집합에서 앵커 모드를 전환한다는 것을 즉시 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> 참고: `make_jagged` 후에도 객체는 여전히 VMobject이며 채울 수 있습니다. 윤곽선만 더 이상 곡선이 아닙니다. 곡선으로 복원하려면 `make_smooth()`를 다시 호출하세요.

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | 필수 | 소스 객체 (경로를 읽습니다) |
| `a` | `float` | 필수 | 시작 비율 0~1 (경로를 따라) |
| `b` | `float` | 필수 | 끝 비율 0~1; `[0, 1]`은 전체 경로입니다 |

#### 예제: 네 개의 1/4 세그먼트 + 전체 경로

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        # —— 동일한 원, [a, b] 구간을 한 번에 하나씩, 네 번 잘라내기 ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # "a / b" 매개변수
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # 소스 객체
            part = Circle(radius=0.9)   # 잘라낸 결과를 받을 객체
            part.pointwise_become_partial(src, a, b)   # "vmobject / a / b" 매개변수
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # 네 개의 1/4 호

        # —— [0, 1]은 전체 경로 (소스 객체와 동일한 길이) ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: 전체 경로
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 6: get_stroke_width —— 현재 획 너비 읽기 =======
```

이 코드가 하는 일: 같은 반지름의 원이 소스이고, 네 개의 "수신 객체"가 각각 `pointwise_become_partial(src, a, b)`를 호출하여 각각 1/4 호만 얻습니다. 캡션에 각자의 `[a, b]`가 표시됩니다. 마지막 `[0, 1]`은 전체 경로를 얻으며, 호 길이는 소스 객체와 동일합니다 — 이것이 `ShowPassingFlash`와 같은 "구간만 표시" 효과의 기반 메서드입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> 참고: `a > b`는 에러를 발생시키지 않지만 반전된(빈/역방향) 경로를 얻습니다; `a == b`는 점으로 축퇴됩니다. 실제로 스윕 효과를 할 때는 보통 `b - a`를 고정하고 그 창을 따라 슬라이드시킵니다.

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False`는 현재 획 너비를 읽습니다; `True`는 배경 획 너비를 읽습니다 (설정된 적이 없으면 0). |

`float`을 반환합니다.

#### 예제: 획 너비 읽기 → 변경 → 다시 읽기

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # 초기 획 너비는 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # 판독값은 4.0

        ln.set_stroke(width=14)   # 획 너비 변경
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # 선이 두꺼워집니다
        win.play(FadeIn(info), run_time=0.8)   # 판독값이 14.0이 됩니다

        # —— background=True: "배경 획 너비"를 읽습니다 (기본값 0, 설정된 적 없으면 0) ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # "background=True" 매개변수
        win.play(Wait(1.6))   # 판독값을 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 7: set_cap_style —— 세 가지 선 끝선 스타일 ============
```

이 코드가 하는 일: 먼저 `stroke_width=4`로 선을 그리고 `get_stroke_width()` 판독값을 캡션에 넣습니다 (4.0); 그런 다음 `set_stroke(width=14)`로 선을 두껍게 하고 같은 판독값이 14.0이 됩니다. 마지막 줄은 `background=True` 판독값을 보여줍니다 — 이는 "배경 획" 채널로, 이 객체는 설정한 적이 없으므로 0.0입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> 참고: 판독값은 생성 시점이나 `set_stroke`에서 지정한 값과 정확히 일치합니다 (`scale()`에 따라 변하지 않음). 따라서 획 너비를 보정할 때는 스케일 팩터를 직접 곱해야 합니다.

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | 필수 | 선 끝선 스타일. 허용되는 값은 `CapStyleType.ROUND` (둥근), `BUTT` (평평, 끝점에서 정확히 멈춤), `SQUARE` (사각형, 각 끝에서 획 너비의 절반만큼 연장), `AUTO` (획 기본값을 따름) 입니다 |

#### 예제: 세 가지 끝선 스타일, 두꺼운 선에서만 보임

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        from manim import CapStyleType   # 세 가지 끝선 스타일의 열거형
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # "cap_style" 매개변수
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # 두꺼운 선만 끝선이 보입니다
            ln.set_cap_style(style)   # "cap_style=CapStyleType.%s" 매개변수 % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # 세 끝선이 차례로 나타납니다
        win.play(Wait(1.6))   # 비교를 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 8: change_anchor_mode —— 두 가지 모드, smooth / jagged ======
```

이 코드가 하는 일: 같은 길이와 두께(`stroke_width=40`)의 세 선이 위에서 아래로 `ROUND` / `BUTT` / `SQUARE`로 설정됩니다: 둥근 캡은 양 끝에서 반원으로 부풀고, 평평한 캡은 끝점에서 정확히 멈추며, 사각형 캡은 획 너비의 절반만큼 각 측면으로 연장되어 가장 길어 보입니다. 얇은 선에서는 이 세 가지가 거의 구별되지 않으므로, 시연을 위해 두꺼운 선이 필요합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> 참고: 이것은 **획** 속성이며 열린 경로의 양 끝에만 영향을 미칩니다. 닫힌 경로(원, 사각형)에는 끝점이 없으므로 설정해도 눈에 띄는 차이가 없습니다.

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mode` | `str` | 필수 | `"smooth"` (부드러운)와 `"jagged"` (모서리) 두 값만 허용합니다. 이는 `make_smooth`/`make_jagged`의 기반이 되는 스위치입니다 |

#### 예제: 동일한 정점 집합을 부드러운 모드와 모서리 모드에서

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # "mode="smooth"" 매개변수
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # "mode="jagged"" 매개변수
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # 부드러운 모드
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # 모서리 모드
        win.play(Wait(1.6))   # 비교를 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다


# ===== 예제 9: apply_function —— 사용자 정의 변형 및 기준점 ===
```

이 코드가 하는 일: 같은 정점 집합을 두 번 그립니다. 하나는 `change_anchor_mode("smooth")`, 다른 하나는 `"jagged"`로, 두 모드를 위아래로 배치합니다 — 초록색은 모서리에서 곡선이고 주황색은 날카로운 모서리입니다; `make_smooth()` / `make_jagged()`는 이 두 값을 감싸는 래퍼일 뿐입니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> 참고: `mode`는 `"smooth"`/`"jagged"` 두 문자열만 허용합니다 (초기 문서에 쓰인 `"corners"`는 잘못되었으며 `ValueError`를 발생시킵니다).

### `VMobject.apply_function` (`about_point` / `about_edge`는 업스트림에서 아무 효과 없음)

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `callable` | 필수 | 점을 받아 새 점을 반환하는 함수; **모든** 점별 매핑을 허용합니다 (예제에서는 파동, 스케일, 스케일+이동, y만 압축 네 가지를 제공합니다) |
| `about_point` | `array-like \| None` | `None` | **의존하지 마세요**: ManimCE 0.21의 `apply_function`은 이 매개변수를 읽지 않습니다 — 전달 여부와 관계없이 정확히 같은 결과를 냅니다 (테스트에서 네 변형 모두 같은 위치에 중앙 정렬됨). 반면 RTM은 기준점에 대해 변환하므로 **두 엔진이 다르게 그립니다**. 그래서 예제에서는 이를 시연하지 않습니다 |
| `about_edge` | `array-like \| None` | `None` | 위와 동일 (업스트림에서도 무시됨) |

#### 예제: 네 가지 점별 매핑

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        # —— 점별 왜곡: x를 바꾸는 사인파 ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # "function" 매개변수: 점별로 x 변경
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # "function" 매개변수
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # 사각형이 물결 모서리로 뒤틀립니다

        # —— 모든 것을 확대: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # "function" 매개변수: 균일 스케일
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # 사각형 전체가 커집니다

        # —— 스케일 + 이동: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # "function" 매개변수: 스케일 후 위로 이동
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # 축소되고 위로 이동

        # —— 하나의 좌표만 변경: y 압축 ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # "function" 매개변수: y만 압축
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # 사각형이 찌그러집니다
        win.play(Wait(1.6))   # 비교를 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 네 개의 사각형 각각에 하나의 `function`이 주어집니다.

- 사인파는 세로 모서리를 파동으로 뒤틀고;
- `p * 1.5`는 모든 것을 확대하고;
- `p * 0.8 + UP * 0.4`는 축소하고 위로 이동하고;
- `p * [1, 0.5, 1]`은 y만 절반으로 압축합니다.

네 가지 모두 새 좌표를 점별로 기록하므로 사각형이 진짜로 변형됩니다 (전체 객체 이동이 아님). `function`은 `[x, y, z]` 세 숫자를 반환해야 합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> 참고: `function`은 **절대 좌표**를 받습니다 (객체 중심 기준의 상대 좌표가 아님). 따라서 `p * 1.5`는 객체를 원점에서 멀어지게 밀어냅니다 — 제자리에서 스케일하려면 `center + (p - center) * 1.5`를 직접 작성해야 합니다 (먼저 `center`를 계산하여 변수에 저장하세요).

---

관련: [VMobject 스타일 (1)](07-VMobject-스타일-1-채우기-획-및-전체-객체-스타일.md) · [기본 도형](01-기본-도형-1-호-원-점들.md) · [선과 화살표](02-선과-화살표-1-선분-점선-화살표.md)