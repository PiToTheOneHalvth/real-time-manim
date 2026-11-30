# 콘텐츠 표시: 추가 / 제거 및 z 순서

화면에 객체를 올리고, 내리고, 가림 순서를 조정합니다. RTM은 `scene.mobjects`의 순서를 따라 매 프레임을 그리므로, add 순서가 그리기 순서입니다: 먼저 추가된 것은 아래에, 나중에 추가된 것이 덮습니다. 전경 목록(`foreground_mobjects`)은 항상 맨 위에 그려집니다.

## 매개변수

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 화면에 올릴 객체들; 한 번에 여러 개를 전달할 수 있습니다. 어떤 `Mobject`든 **허용**합니다; add 순서대로 배경에서 전경으로 그려지며(먼저 추가된 것이 아래), 체이닝을 위해 `Scene` 자신을 반환합니다. 이미 씬에 있는 객체를 다시 `add`하면 맨 위로 이동합니다 |

#### 예제: `Scene.add`

도형 세 개를 하나씩 추가하여 누가 누구를 덮는지 한눈에 보이게 합니다; 애니메이션으로 새로 추가된 객체(작은 초록 사각형)는 바로 맨 위로 올라갑니다.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Text,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        back = Square(color=BLUE, side_length=2.5)   # 첫 번째로 추가된 사각형
        mid = Circle(color=RED, radius=1.6)   # 두 번째로 추가된 원
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   # 세 번째로 추가된 삼각형
        self.add(back)   # 먼저 추가된 것이 아래에 그려집니다
        self.add(mid, top)   # 나중에 추가된 것이 덮습니다; 한 번에 여러 개 전달 가능
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   # 마지막에 추가된 텍스트가 맨 위
        win.play(Wait(0.5))   # 누가 누구를 덮는지 보기 위해 0.5초 대기
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=0.5)   # 애니메이션으로 새로 추가된 객체는 바로 맨 위로
        win.play(Wait(0.5))   # 0.5초 더 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 파란 사각형, 그 다음 빨간 원, 그 다음 노란 삼각형, 마지막으로 제목 줄을 추가합니다. add 순서대로 아래에서 위로 그려지므로, 원이 사각형을 덮고, 삼각형이 원을 덮고, 제목이 모든 도형을 덮습니다.

그런 다음 `FadeIn`이 작은 초록 사각형을 페이드인합니다; 이것은 "애니메이션으로 새로 추가된 객체"로 간주되어 마찬가지로 바로 맨 위로 올라갑니다. 전체 과정에 z 순서 호출이 전혀 없습니다 — 전적으로 `add` 순서에 의존합니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> 참고: 애니메이션을 통해 객체를 추가하는 것도 이 규칙을 따릅니다: `win.play(FadeIn(x))`의 `x`가 씬에 없다면 등록되어 목록의 끝(맨 위)에 추가됩니다; 이미 씬에 있는 객체(어떤 `Group`의 자식이라도)는 재정렬되지 않고 제자리에 유지됩니다.

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 화면에서 제거할 객체들; 한 번에 여러 개를 전달할 수 있습니다; `Scene` 자신을 반환합니다. 자식 객체도 처리합니다: `Group`에서 자식 하나를 제거하면 그룹이 "해체"되고 나머지 구성원은 최상위 객체로 유지됩니다 |

#### 예제: `Scene.remove`

원이 사각형을 덮고 있습니다; 원을 `remove`하면 아래의 사각형이 드러납니다.

```python
from real_time_manim import Scene, Square, Circle, BLUE, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        back = Square(color=BLUE, side_length=2.5)   # 덮인 사각형
        front = Circle(color=RED, radius=1.6)   # 위에 있는 원
        self.add(back, front)   # 원이 사각형을 덮도록 화면에 올립니다
        win.play(Wait(0.5))   # 먼저 "원이 사각형을 덮는다"는 것을 명확히 봅니다
        self.remove(front)   # 원을 화면에서 제거하여 아래의 사각형을 드러냅니다
        win.play(Wait(0.5))   # 효과를 보기 위해 0.5초 더 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 사각형과 원을 씬에 넣고(원이 나중에 추가되어 사각형을 덮음) 0.5초 기다려 가림을 확인합니다; 그런 다음 `remove`가 원을 화면에서 제거합니다 — 덮여 있던 파란 사각형이 즉시 완전히 드러납니다 — 그리고 마무리를 위해 0.5초 더 기다립니다.

`remove`는 즉시 효과가 있으며 애니메이션이 필요 없습니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> 참고: `remove`에 전달되는 객체는 씬에 있어야 합니다(없으면 아무 일도 일어나지 않습니다). RTM은 내부적으로 같은 항목을 거칩니다: `Uncreate`, `FadeOut`과 같은 "사라짐" 애니메이션은 마무리 단계에서 객체를 화면에서 제거하기 위해 `scene.remove`를 호출합니다.

### `Scene.clear`

```python
def clear(self) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (매개변수 없음) | — | — | 한 번의 키로 화면에서 제거: `mobjects`와 `foreground_mobjects` 목록을 모두 비웁니다. `Scene` 자신을 반환합니다. "페이지 넘김" 스타일의 씬 전환에 자주 사용됩니다 |

#### 예제: `Scene.clear`

화면을 지운 후 새 제목을 올립니다. 마치 페이지를 넘기는 것과 같습니다.

```python
from real_time_manim import Scene, Square, Circle, Text, BLUE, RED, YELLOW, GREEN, LEFT, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   # 사각형 올리기
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   # 원 올리기
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   # 제목 추가
        win.play(Wait(0.5))   # 먼저 화면에 무엇이 있는지 봅니다
        self.clear()   # 한 키로 지우기: mobjects와 foreground_mobjects 모두 화면에서 제거
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   # 새 제목 올리기
        win.play(Wait(0.5))   # 새 제목만 화면에 남습니다
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 사각형, 원, 노란 제목을 올리고 0.5초 기다려 내용을 확인합니다; 그런 다음 `clear()`가 모든 것을 한 번에 화면에서 제거하고(전경 목록도 비움), 새 초록 제목을 올리고 0.5초 기다립니다 — 화면이 "세 개의 객체"에서 "하나의 제목"으로 바뀌며, 이것이 한 번의 페이지 넘김입니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> 참고: `clear()`는 객체를 씬에서 제거할 뿐 객체 자체를 파괴하지 않습니다; 다시 사용하려면 한 번 더 `add`하면 됩니다. `foreground_mobjects`도 비우므로, 지운 후에는 전경을 다시 등록해야 합니다.

### z 순서 조정: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | z 순서를 조정할 객체들. `bring_to_front`는 다시 `add`하여 맨 위로 올리고; `bring_to_back`은 맨 아래로 이동시킵니다; 둘 다 `Scene` 자신을 반환합니다 |
| `*to_remove` / `mobject` | `Mobject` | — | 전경으로 등록/등록 해제할 객체들. 전경 객체는 항상 맨 위에 그려집니다(다른 객체가 나중에 추가되거나 애니메이션 객체가 오고 가도); 제목, 범례, 돋보기 프레임 테두리에 유용합니다 |

#### 예제: z 순서 조정

사각형이 레이어를 바꾸고 큰 원이 제목을 가로질러 쓸고 지나갑니다: 먼저 `bring_to_front` / `bring_to_back`으로 "누가 위에 있는지"가 바뀌는 것을 보고, 그 다음 제목을 전경으로 등록하면 큰 원을 덮고, 등록 해제하면 다시 큰 원에 덮이는 것을 봅니다.

```python
from real_time_manim import Scene, Square, Circle, Text, BLUE, RED, GREEN, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        self.play = win.play   # on-top 규칙은 win.play 내부에서 객체를 재정렬하므로 먼저 연결합니다
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6)   # 먼저 추가된 파란 사각형
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6)   # 나중에 추가된 빨간 사각형, 파란색을 덮음
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   # 맨 위에 올릴 제목
        self.add(blue, red)   # 빨간색 위, 파란색 아래
        win.play(Wait(0.5))
        self.bring_to_front(blue)   # 파란 사각형을 맨 위로 이동
        win.play(Wait(0.5))
        self.bring_to_back(blue)   # 파란 사각형을 다시 맨 아래로 밀어냄
        win.play(Wait(0.5))
        self.add(title)   # 먼저 제목을 일반 객체로 화면에 올림
        sweep = Circle(color=GREEN, radius=2.8, fill_opacity=1).shift(LEFT * 9 + UP * 3.5)   # 제목을 가로질러 쓸 고체 큰 원
        self.add(sweep)   # 원이 나중에 추가되어 제목을 덮음
        win.play(sweep.animate.shift(RIGHT * 8), run_time=0.8)   # 큰 원이 가로질러 쓸며 제목을 덮음
        self.add_foreground_mobject(title)   # 제목을 전경으로 등록: 바로 맨 위로 떠오름
        win.play(Wait(0.5))   # 0.5초 대기: 제목이 원을 덮음
        self.remove_foreground_mobject(title)   # 전경 등록 해제; 하지만 제목은 add에 의해 이미 목록 끝으로 이동했으므로 여전히 위에 있음
        self.bring_to_back(title)   # 다시 아래로 내리려면 직접 밀어내야 함
        win.play(Wait(0.5))   # 0.5초 대기: 제목이 다시 원에 덮임
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 겹쳐진 두 사각형; `bring_to_front(blue)`는 파란 사각형이 빨간 사각형을 덮게 하고, `bring_to_back(blue)`는 다시 빨간 사각형 아래로 밀어냅니다 — 겹침의 소유권이 그에 따라 뒤집힙니다.

다음으로, 꽉 찬 초록 원이 제목을 가로질러 왼쪽에서 오른쪽으로 쓸고 지나가며 덮습니다; 그 시점에서 `add_foreground_mobject(title)`이 제목을 전경으로 등록하면 제목이 즉시 초록 원 위로 떠오릅니다. 마지막으로 `remove_foreground_mobject(title)`이 전경 등록을 해제하고 `bring_to_back(title)`이 다시 맨 아래로 밀어내면, 제목이 다시 초록 원에 덮입니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> 참고: 두 가지 함정이 있습니다.
>
> ① `add_foreground_mobject`는 내부적으로 객체를 다시 `add`합니다 (`Scene.add`의 전경 규칙이 그 과정에서 객체를 목록의 끝으로 이동시킵니다), 그래서 종종 "우연히" 맨 위로 이동합니다; `remove_foreground_mobject`는 **전경 목록에서만 제거**하며, 객체는 목록의 끝에 남아 여전히 맨 위에 그려집니다 — 실제로 다시 아래로 내리려면 직접 `bring_to_back`을 호출해야 합니다 (예제의 마지막 부분이 정확히 이 단계를 보여줍니다).
>
> ② 모든 `win.play`는 전경 목록에 따라 전경 객체를 다시 맨 위로 끌어올립니다, 그래서 전경 제목은 나중에 추가된 애니메이션 객체에 덮이지 않습니다.

### `Scene.replace` / 씬 조회 유틸리티

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | 교체될 객체; 이미 씬에 있어야 하며, 그렇지 않으면 `ValueError`가 발생합니다. 어떤 `Group`의 자식이라면 그룹 내에서 제자리에서 교체됩니다 |
| `new_mobject` | `Mobject` | — | 그 자리를 차지할 새 객체; 아직 씬에 있으면 안 됩니다. 반환 값 없음; 그리기 순서는 동일하게 유지되고 이 한 슬롯만 교체됩니다 |

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*keys` | `str` | — | 속성 이름들 (`get_attrs` 전용). 세 조회 함수는 각각 속성 값 목록, 최상위 객체 목록, 모든 객체와 그 자식들의 평면화된 목록을 반환합니다 |

#### 예제: `Scene.replace`

삼각형이 옆의 빨간 점은 그대로 둔 채 제자리에서 사각형으로 교체됩니다 — 동일한 그리기 순서, 한 슬롯만 교체.

```python
from real_time_manim import Scene, Square, Triangle, Dot, GREEN, ORANGE, RED, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   # 교체될 삼각형
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   # 옆의 빨간 점, 대조군
        self.add(tri, dot)   # 두 객체를 화면에 올림
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   # 조회 유틸리티 get_top_level_mobjects
        win.play(Wait(0.5))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   # 삼각형을 제자리에서 사각형으로 교체
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   # 개수는 변하지 않음; 제자리 교체만 됨
        win.play(Wait(0.5))
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 왼쪽에 초록 삼각형, 오른쪽에 대조군으로 빨간 점을 놓고, 먼저 `get_top_level_mobjects()`로 최상위 객체 수를 셉니다(2). 0.5초 기다린 후 `replace`로 삼각형을 주황 사각형으로 제자리에서 교체하고 다시 세면 — 여전히 2, add/remove 없이 교체만 되었음을 보여주며, 옆의 빨간 점은 완전히 영향을 받지 않습니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> 참고: `replace` 후에는 이전 객체를 다시 참조하지 않도록 기억하세요 (더 이상 씬에 없습니다).
>
> 셀 때 주의: `self.wait(...)`와 같은 manim의 `Wait`을 통한 대기는 `scene.mobjects`에 빈 `Mobject`를 남겨(업스트림 동작) `len(self.mobjects)`가 1 더 많아집니다; `win.play(Wait(...))`는 그렇지 않습니다 (자세한 내용은 [재생 및 대기](03-Play-and-Wait.md) 참조).

---

관련: [Scene 기초](01-Scene-Basics.md) · [재생 및 대기](03-Play-and-Wait.md) · [빠른 시작](../../00-Getting-Started/02-Quickstart.md) · [animate 구문](../../02-Mobjects/07-animate-Syntax.md)