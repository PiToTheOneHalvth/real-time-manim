# 다각형과 별 (2): 직사각형과 특수 다각형

[다각형과 별 (1)](03-Polygons-and-Stars.md)에서 이어집니다: 직사각형 계열, 둥근 모서리, 잘라내기, 볼록 껍질. 각 예제는 함수의 **채울 수 있는 매개변수**를 하나씩 바꾸며, 비교를 위해 하나의 영상에 연속으로 연결됩니다.

## 매개변수

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | 색상. **어떤 색이든 허용**합니다 (`BLUE`, `"#33AADD"`, (r,g,b)); 예제의 첫 번째 직사각형이 이를 바꿉니다 |
| `height` | `float` | `2.0` | 높이. **어떤 양수든 허용**합니다; 예제의 두 번째 직사각형은 `height=1.6`을 사용합니다 |
| `width` | `float` | `4.0` | 너비. **어떤 양수든 허용**합니다; 예제의 두 번째 직사각형은 `width=2.4`를 사용합니다 |
| `grid_xstep` | `float \| None` | `None` | **변경하지 마십시오**: 채우면 직사각형 내부에 그리드 선 하위 객체들이 매달립니다 (`submobjects`에 레이어가 추가되고, 이후 `set_color` / `MoveToTarget` / `Create` 모두 순수 직사각형과 다르게 동작합니다). "그리드가 있는 직사각형"을 더 제어 가능하게 얻으려면 `VGroup(직사각형, 손으로 그린 선)`을 사용하세요; 예제의 세 번째 직사각형은 효과를 보여주기 위해 이를 채웁니다 |
| `grid_ystep` | `float \| None` | `None` | **변경하지 마십시오**: 위와 동일 |
| `mark_paths_closed` | `bool` | `True` | **변경하지 마십시오**: 경로 닫힘 플래그; 변경하면 채우기 테스트에 영향을 줍니다 |
| `close_new_points` | `bool` | `True` | **변경하지 마십시오**: 새 점들이 자동으로 닫히는지 여부 |

#### 예제: 색상 변경 / 너비와 높이 변경 / 내부 그리드 추가

세 개의 직사각형이 나란히 있습니다: 기본 4×2, 명시적인 `width` / `height`, 그리고 `grid_xstep` / `grid_ystep`을 사용한 내부 그리드. 각 캡션에 매개변수 값이 인쇄됩니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        # —— 기본 4x2 ——
        r1 = Rectangle(color=BLUE)   # color 매개변수: 기본값 WHITE
        r1.move_to([-4.4, 1.4, 0])   # 기본 width=4.0 / height=2.0
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=0.6)   # 기본 직사각형 + 캡션 그리기

        # —— width / height를 명시적으로 지정 ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # "width / height" 매개변수
        r2.move_to([0, 1.4, 0])   # 좁고 짧음
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=0.6)   # 사용자 지정 크기 + 캡션 그리기

        # —— grid_xstep / grid_ystep: 직사각형 내부에 그리드 그리기 ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # "grid_xstep / grid_ystep" 매개변수
        r3.move_to([4.4, 1.4, 0])   # 내부가 작은 셀로 잘림
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=0.6)   # 그리드 직사각형 + 캡션 그리기
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: Square —— side_length는 읽고 쓸 수 있음 ============
```

이 코드가 하는 일: 세 직사각형 모두 `Create`로 그려지며, 각각 매개변수 값을 나타내는 캡션 줄이 있습니다. 첫 번째는 `color`만 사용합니다 (크기는 기본 4×2 사용); 두 번째는 `width` / `height`를 명시적으로 2.4/1.6으로 변경하여 "너비와 높이가 정확히 이 두 숫자"임을 한눈에 볼 수 있습니다; 세 번째는 `grid_xstep=0.8`과 `grid_ystep=0.6`을 모두 제공하여 직사각형 내부에 그리드 하위 객체들의 추가 레이어가 생깁니다 (그래서 표에서 변경하지 말라고 한 것입니다). `mark_paths_closed` / `close_new_points`는 기본값을 유지합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> 참고: `width` / `height`는 생성 시 크기일 뿐입니다; 이후 크기를 변경하려면 `scale()` / `stretch()`를 사용하세요; 오직 `grid_*step`만 직사각형 내부에 하위 객체들을 매달며, `get_vertices()`, `Create`, `set_color` 모두 해당 그리드 선에도 작용합니다.

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | 변의 길이. 생성 시 어떤 양수든 전달할 수 있습니다; **읽고 쓸 수 있는 속성이기도 합니다** — 생성 후 `sq.side_length = 2.6`라고 쓰면 (`scale()`을 통해, 객체를 재구성하지 않고) 즉시 새로운 변 길이로 도형이 재조정됩니다. 예제는 두 가지 모두를 보여줍니다 |

#### 예제: 생성 시 `side_length` 전달 / 이후 `side_length` 변경

하나는 기본 2.0, 하나는 생성 시 1.2를 주고, 세 번째는 그려진 후 `side_length = 2.6`을 직접 씁니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # 기본 side_length=2.0
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=0.6)   # 기본 정사각형 + 캡션 그리기

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # "side_length" 매개변수
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=0.6)   # 작은 정사각형 + 캡션 그리기

        # —— side_length는 읽고 쓸 수 있는 속성: 할당하면 도형이 즉시 변경 ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=0.6)   # 먼저 기본 크기로 그리기
        sq3.side_length = 2.6   # 기본 2.0; 할당하면 도형이 즉시 변경 (재구성 없음)
        win.play(Wait(0.5))   # 할당 후 변경이 보이도록 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: RoundedRectangle —— 모서리 반경 (단일 / 네 개 다른 값) ==
```

이 코드가 하는 일: 처음 두 정사각형은 `side_length`만 다릅니다 (기본 2.0과 1.2), 나란히 보면 변 길이가 정확히 그 숫자임을 알 수 있습니다. 세 번째는 먼저 기본 크기로 그려진 후, 그리기 후 `sq3.side_length = 2.6`이 쓰여집니다 — 영상에서는 그 자리에서 커지는데, 세터가 내부적으로 `현재 변 길이 / 값`만큼 `scale()`을 수행하기 때문입니다. 따라서 "생성 시 주는 방법"과 "이후 변경하는 방법" 두 경로를 한 영상에서 명확하게 볼 수 있습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> 참고: `side_length`는 **이웃한 두 점 사이의 실제 거리**를 읽으며, 3D 회전 후에도 정확합니다; 쓰는 것은 `scale(새 값 / 이전 값)`과 동일하므로 채우기와 획 너비도 비례하여 조정됩니다.

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | 모서리 반경. **단일 숫자** (네 모서리 모두 같은 반경) 또는 **길이 4의 리스트** (순서: 왼쪽 위 → 오른쪽 위 → 오른쪽 아래 → 왼쪽 아래, 모서리마다 하나씩)를 허용합니다; 예제는 둘 다 보여줍니다 |
| `width` / `height` | `float` | `4.0` / `2.0` | `Rectangle`에서 상속됨; 예제는 명시적으로 3.4×1.6을 줍니다 |

#### 예제: 하나의 반경 / 모서리마다 다른 반경

위쪽은 `corner_radius=0.5` (네 모서리 모두 동일), 아래쪽은 `corner_radius=[0.05, 0.35, 0.65, 1.0]` (왼쪽 위에서 왼쪽 아래로 점점 더 둥글어짐).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # "corner_radius=0.5" 매개변수
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=0.6)   # 네 모서리 모두 같은 반경 + 캡션

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # "corner_radius=[네 값]" 매개변수
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=0.6)   # 각 모서리 다른 반경 + 캡션
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 4: Cutout —— 주 도형에서 구멍 뚫기 ==============
```

이 코드가 하는 일: 같은 3.4×1.6 크기의 두 둥근 직사각형, 유일한 차이는 `corner_radius` 작성 방식입니다. 위쪽은 단일 0.5를 주어 네 모서리 모두 같은 반경으로 둥글어지고; 아래쪽은 네 요소 리스트를 주어 모서리가 0.05에서 1.0까지 점점 더 둥글어지며, 리스트 순서가 왼쪽 위 → 오른쪽 위 → 오른쪽 아래 → 왼쪽 아래임을 한눈에 보여줍니다.

둥근 모서리는 실제 호입니다 (베지어 테셀레이션으로 구축, 모따기가 아님); `Rectangle(..., corner_radius=0.3)` 표기도 이 클래스로 변환됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> 참고: 반경이 너비의 절반 / 높이의 절반보다 크면, 이웃한 두 모서리의 호가 서로 침범하여 도형이 "캡슐"로 변질됩니다; 네 모서리의 차이를 명확히 보려면 `width` / `height`를 키우고 다시 시도하세요.

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | 필수 | 주 도형. **어떤 `VMobject`든 허용**합니다; 예제는 채워진 직사각형을 전달합니다 |
| `*mobjects` | `VMobject...` | 필수 | 잘라낼 도형들; **개수 제한 없이 허용**합니다; 예제는 원형 구멍 + 삼각형 구멍을 뚫습니다 |

#### 예제: 원형 구멍 + 삼각형 구멍

주 직사각형을 먼저 그리고, `Cutout(main, Circle, Triangle)`으로 교체합니다 — 세 도형 각각은 자신의 색상 / 획을 유지합니다 (구멍에는 획만 주어짐).

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # 주 도형 (채우기 포함)
        # "main_shape / *mobjects" 매개변수: 이 뒤의 모든 도형이 주 도형에서 잘려나감
        cut = Cutout(main,
                     Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0]),   # 원형 구멍 뚫기
                     Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0]))   # 삼각형 구멍 뚫기
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=0.5)   # 먼저 주 도형 그리기
        win.play(Create(cut), FadeIn(cap), run_time=0.8)   # 구멍 뚫린 도형으로 교체 + 캡션
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 5: ConvexHull —— 점 집합의 볼록 껍질 =======
```

이 코드가 하는 일: 채워진 주 직사각형을 먼저 그리고, 두 번째 단계 `Create(cut)`이 `Cutout(main, circle, triangle)`으로 교체합니다 — `main_shape`는 주 도형이고, 뒤따르는 모든 도형은 **역방향 하위 경로**로 동일한 채우기에 병합됩니다. 영상에서 교체 후 직사각형 내부에 원과 삼각형에 대한 두 세트의 획이 생기는 것을 볼 수 있습니다; `*mobjects`의 개수는 무제한이며, 예제는 두 개를 줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> 참고: 구멍이 "비워지는" 여부는 채우기 규칙에 의해서만 결정되며, "도형이 어디에 배치되는지"와 무관합니다 — 구멍 도형에 획만 주면 (`fill_opacity=0`), 주 도형의 채우기가 구멍 내부를 덮어 "원이 그려진" 것처럼 보일 뿐입니다; 구멍이 실제로 배경을 보여주게 하려면 구멍의 `fill_opacity`도 켜거나, 전체를 `Difference`로 전환하세요 (참조: [불리언 연산](05-Boolean-Operations.md)).

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*points` | `array-like...` | 필수 | 입력 점 집합. **개수 제한 없이 점들을 허용**합니다 (리스트, 배열, `Dot` 모두 섞일 수 있음); 점들의 순서는 상관없으며, 내부 점들은 제거됩니다 |
| `tolerance` | `float` | `1e-05` | **변경하지 마십시오**: 공선성 검사에 대한 허용 오차; 높이면 거의 공선인 점들을 하나의 가장자리로 처리할 수 있습니다 |

#### 예제: 일곱 개의 흩어진 점들의 볼록 껍질

먼저 일곱 개의 점을 노란 점으로 그리고, 그 위에 `ConvexHull(*pts)`에서 나온 최소 볼록 다각형 (녹색, 반투명)을 덮습니다.

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # 일곱 개의 불규칙한 점
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # 먼저 점들 그리기
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # "*points / tolerance" 매개변수
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=0.5)   # 흩어진 점들
        win.play(FadeIn(hull), FadeIn(cap), run_time=0.8)   # 볼록 껍질 + 캡션
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `pts`는 일곱 개의 불규칙하게 흩어진 점들입니다; `FadeIn(dots)`가 점들을 먼저 그리고, `FadeIn(hull)`이 `ConvexHull(*pts)`를 덮습니다 — 녹색 다각형이 모든 점을 정확히 감싸며, 바깥쪽 다섯 점이 꼭지점이 되고 중간의 두 점은 내부로 떨어집니다. 점 집합의 순서는 상관없으며, `tolerance`는 기본값을 유지합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> 참고: 최소 3개의 점을 제공하세요, 더 적으면 선분 / 점으로 퇴화합니다; `tolerance`는 공선성 허용 오차이므로, 점 개수가 아주 많고 수동으로 확인한 경우가 아니라면 건드리지 마십시오.

---

관련: [다각형과 별 (1)](03-Polygons-and-Stars.md) · [불리언 연산](05-Boolean-Operations.md) · [VMobject 스타일](07-VMobject-Styles.md)