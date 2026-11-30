# 불리언 연산

이 클래스들은 `mobject/geometry/boolean_ops.py`에 정의되어 있어요. 입력과 출력 모두 `VMobject`이고, 도형의 경로는 닫혀 있고 채울 수 있어야 해요.

네 함수 각각에 예제가 하나씩 있고, 각각 "입력 도형 → 결과"를 나란히 그리면서 중간에 `**kwargs` 스타일을 한 번씩 바꿔요.

> **결과는 새로운 객체예요**: 네 함수 모두 **완전히 새로운** `VMobject`를 반환해요. 즉 합집합 / 차집합 / 교집합 / 대칭차집합의 외곽선이에요. 전달한 원본 객체는 수정되지 않아요 — 각 예제에서는 비교를 위해 원본 `a`/`b`를 그대로 화면에 다시 올려놓아요.
>
> 스타일 `**kwargs`(`color`, `stroke_width`, `.set_fill(...)` 등)는 반환값에 직접 적용돼요.

## 매개변수

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | 필수 | 병합에 참여하는 도형들 (최소 2개); 예제에서는 2개짜리와 3개짜리 경우를 모두 보여줘요 |
| `**kwargs` | — | — | 결과 `VMobject`에 전달되는 스타일; 예제에서는 `color=GOLD, stroke_width=6`에 `.set_fill(GOLD, 0.85)`를 추가로 사용해요 |

Union: 여러 도형을 하나의 외곽선으로 병합하고, 겹치는 부분은 한 겹만 유지해요.

#### 예제: 도형 2개 / 도형 3개 / 스타일 kwargs / 원본은 수정되지 않음

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목을 써요

        # —— 두 도형의 합집합: 겹치는 부분은 외곽선 한 겹만 유지 ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # "*vmobjects" 매개변수
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=0.5)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=0.6)

        # —— 세 도형의 합집합: 여전히 외곽선은 하나 ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.6)

        # —— 스타일 kwargs: 합집합도 평범한 VMobject예요 ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # "**kwargs" 매개변수
        win.play(FadeIn(src2), run_time=0.4)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.6)

        # —— 원본은 영향을 받지 않아요: 비교를 위해 a / b를 원래대로 다시 올려놓아요 ——
        originals = VGroup(a.copy(), b.copy()).move_to([2.7, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 멈춰요
        win.close()   # RTM 창을 닫아요


# ===== 예제 2: Difference —— 차집합 ===============================
```

이 코드가 하는 일: 네 개의 비교 블록이 화면에 배치돼요.

- 왼쪽 위에는 먼저 참여하는 원과 정사각형을 놓고 (비교를 위해 연한 채우기로) 그 오른쪽에 `Union(a, b, color=GREEN)`의 결과가 자리해요.
- 그다음 `Union(c, d, e)`가 세 도형에 적용되고 결과는 여전히 하나의 외곽선만 가져요.
- 왼쪽 아래에서는 `color=GOLD, stroke_width=6`과 `.set_fill(GOLD, 0.85)`을 함께 적용해서 반환값이 평범한 `VMobject`임을 증명해요.
- 마지막으로 원본 `a`/`b`를 다시 화면에 올려서 도형이 완전히 변하지 않았음을 보여줘요.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> 참고:
>
> - 참여하는 도형은 **닫혀 있어야** 해요. `Circle`/`Square`/`Polygon`은 모두 동작하고, `Line`처럼 닫히지 않은 객체는 결과가 신뢰할 수 없어요.
> - 합집합의 외곽선 경로 개수는 "보이는 경계"의 개수와 같아서, 단순한 "도형 쌓기"가 아니에요.

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `subject` | `VMobject` | 필수 | 빼기를 당하는 주 도형 |
| `clip` | `VMobject` | 필수 | 빼는 데 사용되는 도형 (주 도형에서 잘라내요) |
| `**kwargs` | — | — | 결과 스타일; 예제에서는 `color=PURPLE, stroke_width=6`을 사용해요 |

Difference: `subject`에서 `clip`과 겹치는 부분을 빼요. **빼기에는 방향이 있어서** 두 매개변수를 바꾸면 다른 결과가 나와요.

#### 예제: 원 빼기 정사각형 / 정사각형 빼기 원 / 스타일 kwargs / 구멍을 뚫어 링 만들기

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목을 써요

        # —— 주 도형 빼기 클립: 정사각형이 원에서 한 조각을 물어뜯어요 ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # "subject / clip" 매개변수
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=0.7)

        # —— 순서 바꾸기: 정사각형 빼기 원 (빼기에는 방향이 있어요) ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=0.7)

        # —— 스타일 kwargs ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # "**kwargs" 매개변수
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=0.7)

        # —— 컷아웃: 클립이 주 도형 내부에 완전히 들어가면 결과는 "구멍"이 돼요 ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([2.7, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([2.7, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # 안쪽 원이 비어 있는 상태 = 링
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 멈춰요
        win.close()   # RTM 창을 닫아요


# ===== 예제 3: Intersection —— 교집합 ===========================
```

이 코드가 하는 일: 네 예제가 차집합의 핵심 포인트를 차례로 보여줘요.

- 첫 번째는 "정사각형이 원에서 한 조각을 물어뜯는" 것이에요.
- 두 번째는 매개변수를 바꿔서 (정사각형 빼기 원) 결과 도형이 확실히 달라진다는 것을 보여줘서, 순서가 중요하다는 걸 나타내요.
- 세 번째는 `color`/`stroke_width`/`.set_fill`을 적용해요.
- 네 번째는 `clip`을 `subject` 내부에 완전히 넣어서 안쪽 원 크기의 구멍을 뚫어요 — 정확히 링을 그려요.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> 참고:
>
> - `Difference`는 단일 불리언 빼기를 수행하며 자동으로 "구멍을 뚫어 링을 만드는" 것이 아니에요. 링은 "안쪽 원이 완전히 잘려나가는" 자연스러운 결과예요.
> - 여러 개의 구멍을 뚫으려면 반복해서 빼거나, 대칭차집합을 위해 `Exclusion`으로 전환하세요.

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | 필수 | 교집합에 참여하는 도형들 (최소 2개); 예제에서는 2개와 3개를 사용해요 |
| `**kwargs` | — | — | 결과 스타일; 예제에서는 `color=ORANGE, stroke_width=6`을 사용해요 |

Intersection: 모든 도형이 겹치는 공통 영역만 유지해요.

#### 예제: 원 두 개 / 원 세 개 / 스타일 kwargs / 완전히 분리된 빈 결과

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목을 써요

        # —— 두 도형: 공통 영역만 유지 ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # "*vmobjects" 매개변수
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=0.7)

        # —— 세 도형: 공통 영역이 더 작아져요 ——
        c = Circle(radius=0.85, color=TEAL).move_to([2.1, 1.4, 0])
        d = Circle(radius=0.85, color=GREEN).move_to([3.3, 1.4, 0])
        e = Circle(radius=0.85, color=PURPLE).move_to([2.7, 0.4, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8).move_to([2.7, 1.3, 0])
        win.play(FadeIn(three), FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.7)

        # —— 스타일 kwargs ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # "**kwargs" 매개변수
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.7)

        # —— 겹치는 부분이 없으면 교집합은 비어 있어요: 작은 힌트를 줘요 (빈 결과는 아무것도 그리지 않아요) ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=0.5)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=0.5)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 멈춰요
        win.close()   # RTM 창을 닫아요


# ===== 예제 4: Exclusion —— 대칭차집합 ======================
```

이 코드가 하는 일: 네 예제가 각각 하나의 경우를 그려요.

- 왼쪽의 두 원은 가운데에 "렌즈" 영역을 만들어요.
- 오른쪽 위의 세 원은 교집합을 구해서 공통 영역이 더 작아져요.
- 왼쪽 아래는 정사각형과 원으로 바꾸고 스타일을 적용해요.
- 오른쪽 아래는 두 원을 완전히 떨어뜨려 놓아요. 교집합에는 아무것도 없으므로 화면에는 설명 한 줄만 남아요 — 그래서 그림에 새 도형이 안 보이는 것은 **정상적인 결과**이지 렌더링 실패가 아니에요.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> 참고:
>
> - 도형이 전혀 교차하지 않으면 결과는 빈 객체예요: 여전히 `VMobject`를 반환하지만 보이는 점이 없을 뿐이에요.
> - 애니메이션을 작성할 때, `Create`/`Write`를 실행한 후에 "아무것도 없다"는 것을 발견하기 전까지 기다리지 마세요 — 먼저 두 도형이 실제로 겹치는지 확인하세요.

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `subject` | `VMobject` | 필수 | 주 도형 |
| `clip` | `VMobject` | 필수 | 주 도형과 대칭차집합을 구할 도형 |
| `**kwargs` | — | — | 결과 스타일; 예제에서는 `color=PURPLE, stroke_width=6`을 사용해요 |

대칭차집합 (XOR): `subject`와 `clip`에서 겹치지 **않는** 부분만 유지하고 겹치는 부분은 잘라내요.

#### 예제: 원과 정사각형 / 원과 원 (초승달 두 개) / 스타일 kwargs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.4)   # 제목을 써요

        # —— 원과 정사각형: 겹치지 않는 부분만 유지해요 (겹치는 부분은 잘라내요) ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # "subject / clip" 매개변수
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=0.7)

        # —— 두 원: 초승달 두 개를 얻어요 (XOR) ——
        c = Circle(radius=0.85, color=ORANGE).move_to([2.2, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([3.2, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.6, 1.2, 0])
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2),
                 FadeIn(Text("Exclusion(circle, circle) = two crescents", font_size=18, color=GREY_B).next_to(ex2, DOWN, buff=0.25)), run_time=0.7)

        # —— 스타일 kwargs ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # "**kwargs" 매개변수
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 멈춰요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 세 개의 예제예요.

- 첫 번째는 원과 정사각형의 대칭차집합을 구하고, 겹치는 영역이 잘려나가요.
- 두 번째는 교차하는 두 원의 대칭차집합을 구해서 왼쪽과 오른쪽에 초승달 두 개를 만들어요 — 실제로 XOR이 어떻게 보이는지 보여줘요.
- 세 번째는 `color`/`stroke_width`/`.set_fill`을 적용해서, 반환값이 다른 세 함수와 마찬가지로 평범한 `VMobject`임을 보여줘요.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> 참고: `Exclusion(a, b)`와 `Union(a, b)`는 정확히 상호 보완적이에요 — 하나는 겹치지 않는 부분만 유지하고, 다른 하나는 합집합의 외곽선만 유지해요.
>
> 이 쌍은 "컷아웃 강조"에 자주 함께 사용돼요: 먼저 `Union`을 그리고 그 위에 `Exclusion`을 겹치면, 시각적으로 "전체 외곽선 + 교집합이 잘려나간" 효과를 얻어요.

---

관련: [다각형과 별](03-Polygons-and-Stars.md) · [직사각형과 특수 다각형](03b-Rectangles-and-Special-Polygons.md) · [VMobject 스타일](07-VMobject-Styles.md)