# 위치 지정

프레임에서 원하는 위치에 객체를 배치하세요: 이동, 정렬, 가장자리 및 모서리에 스냅. 아래의 모든 메서드는 `self`를 반환하며 체이닝할 수 있습니다.

## 매개변수

### shift

```python
def shift(*vectors: Vector3DLike) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*vectors` | `np.ndarray` / 좌표 튜플 | — | 변위 벡터(들). `RIGHT * 2`, `UP + LEFT`와 같은 벡터 상수의 조합을 **허용**하며, **여러 개를 받아** 내부적으로 합쳐져 하나의 이동으로 처리합니다. |

> **반환값**: `self`. 자신과 모든 자식에 작용합니다(실제로 움직이는 것은 `family_members_with_points()`의 정점 집합입니다). 이것이 가장 기본적인 배치 메서드이며, `next_to` / `to_edge` 등은 궁극적으로 이 메서드를 사용합니다.

#### 예제: 하나의 벡터와 여러 벡터를 사용한 `shift`

The square first moves right along one vector, then is given two vectors at once (summed internally to move left 4 and up 1.2), and finally is translated one step instantly without `animate`.

```python
from real_time_manim import Scene, Square, \
    BLUE, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShiftDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6)   # 파란색 사각형
        self.add(sq)   # 씬에 추가
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=0.5)   # 하나의 벡터를 따라 이동: 오른쪽으로 2
        win.play(sq.animate.shift(UP * 1.2, LEFT * 4.0), run_time=0.6)   # 여러 벡터: 내부적으로 합산, 왼쪽으로 4, 위로 1.2 이동
        sq.shift(DOWN * 2.4, RIGHT * 1.2)   # "animate" 없이 이동은 즉시 실행: 아래로 2.4 + 오른쪽으로 1.2
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 파란색 사각형이 먼저 `RIGHT * 2`를 따라 오른쪽으로 부드럽게 미끄러지며 이동합니다. 그런 다음 `shift(UP * 1.2, LEFT * 4.0)`는 두 벡터를 한 번에 전달하고 이동 전에 내부적으로 합산합니다(`LEFT * 4 + UP * 1.2`와 동일). 마지막 단계는 `.animate`가 없어서 즉시 직접 이동합니다. 각 단계는 이전 단계가 끝난 지점에서 시작합니다. `shift`는 상대적 이동이므로 반복 호출하면 누적됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-shift.mp4" controls width="560"></video>

> 참고: `shift`는 **상대적** 양입니다. `shift(RIGHT * 2)`는 "x=2로"가 아니라 "오른쪽으로 2만큼 더"를 의미합니다. 절대 좌표의 경우 `move_to`나 `set_x` / `set_y`를 사용하세요. 여러 벡터 인자는 하나의 벡터 `a + b`와 동일하므로, 더 읽기 좋은 쪽을 선택하세요.

### move_to

```python
def move_to(point_or_mobject: Point3DLike | Mobject,
            aligned_edge: Vector3DLike = ORIGIN,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point_or_mobject` | point coordinates / `Mobject` | — | 대상 지점. `[2, 1, 0]`, `RIGHT * 2`와 같은 좌표나 다른 객체(해당 객체의 중요 지점 사용)를 **허용**합니다. |
| `aligned_edge` | vector | `ORIGIN` | 어떤 **자신의** 중요 지점을 정렬할지 지정합니다: `ORIGIN`=중앙, `UR`=오른쪽 위 모서리, `UP`=위쪽 가장자리 중점, … |
| `coor_mask` | vector | `[1, 1, 1]` | 마스크가 1인 축만 적용됩니다. `np.array([1, 0, 0])`(x 축만 정렬)과 같은 것을 **허용**합니다. |

> **반환값**: `self`. "무언가에 정렬"하기 위한 일반적인 진입점입니다. 자신의 `aligned_edge`에 있는 중요 지점을 대상 지점으로 이동시킨 다음, `coor_mask`로 움직이고 싶지 않은 축을 걸러냅니다.

#### 예제: `move_to`로 정렬하는 세 가지 방법

The square aims at a target point in the upper left: first the default center-to-center, then aligning its top-right corner to a top-right target point, and finally `coor_mask` aligning only x while y stays put.

```python
import numpy as np

from real_time_manim import Scene, Square, Dot, \
    RED, YELLOW, UP, DOWN, LEFT, RIGHT, UR
from real_time_manim.vulkan_bind import MLWindow, Wait

class MoveToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        dot = Dot(color=YELLOW, radius=0.12)   # 대상 지점
        dot.move_to(LEFT * 3.0 + UP * 1.6)   # 대상 지점을 왼쪽 위에 배치
        sq = Square(color=RED, side_length=1.2, fill_opacity=0.6)   # 이동시킬 사각형
        self.add(dot, sq)   # 둘 다 씬에 추가
        win.play(sq.animate.move_to(dot), run_time=0.6)   # 기본값: 중심 대 중심
        win.play(sq.animate.move_to(RIGHT * 3.0 + UP * 1.6, aligned_edge=UR), run_time=0.6)   # 자신의 오른쪽 위 모서리를 대상 지점에 정렬
        win.play(sq.animate.move_to(RIGHT * 3.0 + DOWN * 1.8, coor_mask=np.array([1, 0, 0])), run_time=0.6)   # x 축만 정렬, y 축은 그대로
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 작은 노란색 점이 프레임의 왼쪽 위에 대상으로 배치되고, 빨간색 사각형이 세 단계로 이동합니다. 첫 번째 `move_to(dot)`는 아무것도 추가하지 않으므로 사각형의 **중심**이 대상 지점으로 이동합니다. 두 번째 `aligned_edge=UR`은 대신 사각형의 **오른쪽 위 모서리**를 오른쪽 위 대상 지점에 정렬하여 사각형이 대상 지점의 왼쪽 아래에 위치하게 됩니다. 세 번째 `coor_mask=np.array([1, 0, 0])`는 y 축을 마스킹하여 대상 지점이 아래에 있더라도 사각형이 x 축으로만 이동하고 높이는 유지됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-move_to.mp4" controls width="560"></video>

> 참고: `aligned_edge`는 **자신의** 중요 지점을 사용합니다(`UR` = 자신의 오른쪽 위 모서리를 대상 위에 배치). `Mobject`가 전달된 경우에만 다른 객체의 중요 지점이 사용됩니다. `coor_mask`는 축별 곱셈 마스크로, `[1, 0, 0]`은 "x만"을 의미하여 "x는 따라가고 y는 그대로"와 같은 효과에 유용합니다.

### next_to

```python
def next_to(mobject_or_point: Mobject | Point3DLike,
            direction: Vector3DLike = RIGHT, buff: float = 0.25,
            aligned_edge: Vector3DLike = ORIGIN,
            submobject_to_align: Mobject | None = None,
            index_of_submobject_to_align: int | None = None,
            coor_mask: Vector3DLike = [1, 1, 1]) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject_or_point` | `Mobject` / point coordinates | — | 기준점. 다른 객체나 점을 **허용**합니다. |
| `direction` | vector | `RIGHT` | 기준점의 어느 쪽에 위치할지 지정합니다. `UP` / `DOWN` / `LEFT` / `RIGHT`와 대각선 방향을 **허용**합니다. |
| `buff` | `float` | `0.25` | 두 객체 사이의 간격입니다. |
| `aligned_edge` | vector | `ORIGIN` | 어떤 자신의 중요 지점을 부착에 사용할지 지정합니다. 일치되는 지점은 "기준점의 `aligned_edge+direction` 중요 지점"과 "자신의 `aligned_edge-direction` 중요 지점"입니다. 예를 들어 `aligned_edge=DOWN` + `direction=RIGHT`는 자신의 왼쪽 아래 모서리를 기준점의 오른쪽 아래 모서리와 맞춥니다(아래 가장자리가 정렬됨). |
| `submobject_to_align` | `Mobject` or `None` | `None` | 정렬할 **자신의** 자식 중 하나를 지정합니다. 부모는 전체로 이동합니다. |
| `index_of_submobject_to_align` | `int` or `None` | `None` | 인덱스로 "자신의 i번째 자식"과 정렬합니다. 기준점이 `Mobject`인 경우, 해당 객체의 i번째 자식도 대상으로 취급합니다. |
| `coor_mask` | vector | `[1, 1, 1]` | 마스크가 1인 축만 적용됩니다. |

> **반환값**: `self`. 라벨과 레이아웃에 가장 흔히 쓰이는 메서드로, 내부적으로 변위를 "기준 중요 지점 - 자신의 중요 지점 + buff×direction"으로 계산하여 `shift`에 전달합니다.

#### 예제: `next_to`를 이용한 방향, 간격, 정렬 데모

A blue square sits in the middle, and each side demonstrates one kind of alignment: the right neighbor gets `buff=0.3` (vertically centered), the top neighbor `direction=UP` (horizontally centered), and another right neighbor uses `aligned_edge=DOWN` to show bottom-edge alignment. The group on the left uses `submobject_to_align` to attach by its second child; the bottom demonstrates `index_of_submobject_to_align`, taking a child on both sides at the same index.

```python
from real_time_manim import Scene, Square, VGroup, \
    BLUE, RED, GREEN, PURPLE, ORANGE, TEAL, YELLOW, WHITE, \
    UP, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class NextToDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        box = Square(color=BLUE, side_length=1.6, fill_opacity=0.6)   # 기준 객체
        self.add(box)   # 씬에 추가
        right = Square(color=RED, side_length=0.8).next_to(box, RIGHT, buff=0.3)   # 방향 / 간격: 오른쪽에서 수직 중앙 정렬
        up = Square(color=GREEN, side_length=0.8).next_to(box, UP, buff=0.2)   # 방향=UP: 위쪽에서 수평 중앙 정렬
        low = Square(color=ORANGE, side_length=0.8).next_to(box, RIGHT, buff=1.2, aligned_edge=DOWN)   # aligned_edge=DOWN: 아래 가장자리 정렬, 수직 중앙 아님
        duo = VGroup(Square(color=PURPLE, side_length=0.5), Square(color=TEAL, side_length=0.5))   # 두 개의 작은 사각형을 하나의 그룹으로
        duo.arrange(DOWN, buff=0.2)   # 세로로 쌓기
        duo.next_to(box, LEFT, buff=0.3, submobject_to_align=duo[1])   # 자신의 두 번째 자식으로 부착
        self.add(right, up, low, duo)   # 네 개의 이웃을 씬에 추가
        win.play(FadeIn(right), FadeIn(up), run_time=0.5)   # 오른쪽과 위쪽 이웃 페이드 인
        win.play(FadeIn(low), FadeIn(duo), run_time=0.5)   # 아래 정렬된 것과 왼쪽 그룹 페이드 인
        ref = VGroup(Square(color=TEAL, side_length=0.6), Square(color=TEAL, side_length=0.6))   # 기준 그룹: 자식 두 개
        ref.arrange(RIGHT, buff=0.2).shift(DOWN * 2.3)   # 아래쪽에 배치
        self.add(ref)   # 씬에 추가
        tag = VGroup(Square(color=YELLOW, side_length=0.3), Square(color=WHITE, side_length=0.3))   # 두 부분으로 된 마커
        tag.arrange(RIGHT, buff=0.1)   # 한 줄로 정렬
        tag.next_to(ref, UP, buff=0.25, index_of_submobject_to_align=1)   # 자신과 기준점 모두 두 번째 자식으로 정렬
        self.add(tag)   # 씬에 추가
        win.play(FadeIn(ref), FadeIn(tag), run_time=0.5)   # 기준 그룹과 마커 페이드 인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 파란색 사각형이 기준으로 중앙에 놓이고, `next_to`의 매개변수들이 그 주변에서 시연됩니다.

- 오른쪽의 빨간 사각형은 `direction`과 `buff`만 주어져 기준점과 수직으로 중앙 정렬됩니다.
- 위쪽의 초록 사각형은 `direction=UP`을 가지며 수평으로 중앙 정렬됩니다.
- 주황 사각형도 오른쪽으로 스냅되지만 `aligned_edge=DOWN`이 주어져 **아래 가장자리**가 기준점과 정렬되며 수직 중앙 정렬이 아닙니다.
- 왼쪽의 두 작은 사각형 그룹은 `submobject_to_align=duo[1]`을 사용하여 **두 번째 자식**으로 부착되고, 전체 그룹이 그와 함께 왼쪽으로 이동합니다.

아래쪽의 기준 그룹에는 자식이 두 개 있고, `index_of_submobject_to_align=1`은 마커 그룹과 기준점 모두 두 번째 자식을 일치에 사용하게 하여 노란색-흰색 마커가 기준 그룹의 오른쪽 절반 바로 위에 놓이게 합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-next_to.mp4" controls width="560"></video>

> 참고:
>
> - `aligned_edge`는 "자신의 어느 모서리가 부착되는가"만큼 단순하지 않습니다. 실제로 일치되는 지점은 기준점의 `aligned_edge+direction`과 자신의 `aligned_edge-direction`이므로 방향이 관여합니다. 작성하기 전에 이 공식을 계산해 보세요. 그렇지 않으면 결과가 어긋납니다.
> - `submobject_to_align`이 `index_of_submobject_to_align`보다 우선합니다.
> - `index_of_submobject_to_align`은 자신과 기준점 모두에 **같은 인덱스**를 사용하므로 자식 개수가 맞지 않으면 잘못된 슬롯을 선택하기 쉽습니다.
> - `buff`는 `direction`을 따른 간격입니다. 방향이 대각선이면 간격도 대각선을 따라 측정됩니다.

### to_edge / to_corner

```python
def to_edge(edge: Vector3DLike = LEFT, buff: float = 0.5) -> Self
def to_corner(corner: Vector3DLike = DL, buff: float = 0.5) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `edge` | vector | `LEFT` | `UP` / `DOWN` / `LEFT` / `RIGHT`만 허용됩니다. |
| `corner` | vector | `DL` | `UL` / `UR` / `DL` / `DR`만 허용됩니다. |
| `buff` | `float` | `0.5` | 가장자리/모서리로부터의 여백입니다. |

> **반환값**: `self`. `to_edge`는 가장자리 축의 좌표만 변경하고 다른 축은 건드리지 않습니다(내부적으로는 `align_on_border`이며, [02b-Positioning-Advanced](02b-Positioning-Advanced.md) 참조).

#### 예제: `to_edge` / `to_corner`를 사용한 가장자리 및 모서리 스냅

Four small squares snap to the top, bottom and left edges and to the top-right corner; the one snapping left is raised 1.2 first, to verify that its y coordinate is not changed.

```python
from real_time_manim import Scene, Square, ScreenRectangle, \
    RED, BLUE, GREEN, YELLOW, GREY, UP, LEFT, DOWN, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgeCornerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        frame = ScreenRectangle(height=6.8, color=GREY)   # 프레임 경계 표시
        self.add(frame)   # 씬에 추가
        top = Square(color=RED, side_length=0.9)   # 위쪽 가장자리의 사각형
        bottom = Square(color=BLUE, side_length=0.9)   # 아래쪽 가장자리의 사각형
        side = Square(color=GREEN, side_length=0.9)   # 왼쪽 가장자리의 사각형
        corner = Square(color=YELLOW, side_length=0.9)   # 오른쪽 위 모서리의 사각형
        top.to_edge(UP, buff=0.3)   # 위쪽 가장자리에 스냅, 여백 0.3
        bottom.to_edge(DOWN, buff=0.3)   # 아래쪽 가장자리에 스냅
        side.shift(UP * 1.2)   # 먼저 약간 위로 올림
        side.to_edge(LEFT, buff=0.3)   # 왼쪽 가장자리에 스냅: y 좌표는 영향 없음
        corner.to_corner(UR, buff=0.5)   # 오른쪽 위 모서리에 스냅, 여백 0.5
        self.add(top, bottom, side, corner)   # 모두 씬에 추가
        win.play(FadeIn(top), FadeIn(bottom), FadeIn(side), FadeIn(corner), run_time=0.6)   # 네 개의 사각형 페이드 인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 회색 `ScreenRectangle`이 프레임 경계를 표시하기 위해 그려집니다(사각형이 실제로 스냅되는 대상은 이 박스가 아니라 전체 프레임의 가장자리입니다). 그런 다음 네 개의 작은 사각형이 각자 위치를 잡습니다. 빨간색은 위쪽 가장자리, 파란색은 아래쪽 가장자리, 노란색은 오른쪽 위 모서리에 있으며 각각 여백만큼 떨어져 있습니다. 초록색은 **먼저 1.2만큼 위로 올린 후** `to_edge(LEFT)`를 실행하며, 왼쪽으로 스냅된 후에도 올라간 높이가 유지되는 것을 볼 수 있습니다. 이는 `to_edge`가 가장자리 축만 이동한다는 것을 증명합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-edge_corner.mp4" controls width="560"></video>

> 참고: 가장자리 스냅은 `config`의 프레임 너비/높이인 **프레임**을 기준으로 하며, `self.camera.frame`과 같은 뷰파인더가 아닙니다. MovingCamera가 촬영을 밀면 가장자리 스냅된 객체는 월드 좌표 화면에 고정되어 카메라가 움직일 때 프레임 밖으로 나갈 수 있습니다. "화면에 고정" 효과를 원한다면 카메라 프레임에 부착해야 합니다([01-MovingCameraScene](../01-Scenes-and-Cameras/Special-Scenes/01-MovingCameraScene.md) 참조).

### center / align_to

```python
def center() -> Self
def align_to(mobject_or_point: Mobject | Point3DLike,
             direction: Vector3DLike = ORIGIN) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (`center` takes no arguments) | — | — | 중심을 원점 `(0, 0, 0)`으로 이동시킵니다. |
| `mobject_or_point` | `Mobject` / point coordinates | — | 정렬 대상입니다. |
| `direction` | vector | `ORIGIN` | 이 방향의 **0이 아닌 성분**에 해당하는 축만 조정됩니다. `UP`/`DOWN`은 y 정렬, `LEFT`/`RIGHT`는 x 정렬, `ORIGIN`은 완전히 일치시킵니다. |

> **반환값**: `self`. `align_to`는 "주어진 방향을 따라 맞춤"입니다. `mob1.align_to(mob2, UP)`은 두 객체의 위쪽 가장자리를 맞추되 y 축만 이동시킵니다.

#### 예제: `center`로 다시 중앙 정렬하고 `align_to`로 맞추기

The blue square returns from the upper left to the origin; the yellow square becomes flush with the big red square's top edge via `align_to(big, UP)`, keeping its x coordinate unchanged.

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class CenterAlignDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # 파란색 사각형
        sq.shift(LEFT * 3.2 + UP * 1.4)   # 먼저 왼쪽 위로 이동
        self.add(sq)   # 씬에 추가
        win.play(sq.animate.center(), run_time=0.6)   # 중앙: 원점 (0, 0, 0)으로 복귀
        big = Square(color=RED, side_length=2.0, fill_opacity=0.4)   # 큰 기준 사각형
        big.shift(RIGHT * 3.2)   # 오른쪽에 배치
        small = Square(color=YELLOW, side_length=1.0)   # 정렬할 작은 사각형
        small.shift(RIGHT * 3.2 + UP * 1.8)   # 먼저 약간 위쪽에 배치
        self.add(big, small)   # 둘 다 씬에 추가
        win.play(small.animate.align_to(big, UP), run_time=0.6)   # align_to: 위쪽 가장자리 맞춤, x 이동 없음
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 파란색 사각형을 왼쪽 위로 이동시킨 다음 `center()`를 재생하여 프레임 중앙으로 되돌려 보냅니다. 어디에 있든 `center`는 한 번에 원점으로 만듭니다. 오른쪽의 큰 빨간 사각형과 작은 노란 사각형은 서로 다른 높이에서 시작하며, `align_to(big, UP)`는 작은 사각형의 y만 조정하여 큰 사각형의 위쪽 가장자리와 맞추고 x는 완전히 건드리지 않습니다. 이것이 `align_to`와 `move_to`의 차이입니다. `align_to`는 `direction`에서 0이 아닌 축만 이동시킵니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/02-Positioning-center_align.mp4" controls width="560"></video>

> 참고: `center()`는 "자신의 중심"이 아니라 **프레임의 중앙**을 의미합니다. 객체 자신의 중심은 항상 자신의 중심이므로 이동할 필요가 없습니다. `align_to`로 여러 축을 정렬하려면 대각선 방향을 전달하세요. 예를 들어 `align_to(other, UR)`은 오른쪽 위 모서리에서 x와 y를 모두 맞춥니다.

---

관련: [고급 위치 지정](02b-Positioning-Advanced.md) · [측정](03-Measurement.md)