# 나머지 API: 사용 빈도는 낮지만 공개된 것들

비트맵 내보내기, 하위 객체 재정렬, 계열 전체 연산, 경로를 따라 점 취하기 등 남은 세부 항목을 마무리합니다. 렌더링 가능한 세 그룹에는 각각 예제 동영상이 있으며, **렌더링할 수 없는** 두 항목은 그 이유를 본문에 적어 두었고 빈 동영상 슬롯은 없습니다.

## 매개변수

### get_image / show / save_image — 렌더링할 수 없음

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `camera` | `Camera` 또는 `None` | `None` | 사용자 지정 카메라 |
| `name` | `str` 또는 `None` | `None` | 파일 이름(확장자 제외); 기본값은 객체의 이름 |

> **반환값**: `get_image`는 PIL `Image`를 반환하고, `show`는 이미지 뷰어를 띄우고, `save_image(name)`은 현재 `video_dir` 아래에 `name.png`로 저장합니다. 문서에 설계된 대로, 이들은 "이것이 실제로 어떻게 생겼는지" 디버깅에 적합합니다.

**동영상이 없는 이유**: manim 0.21 구현에서 이 세 메서드는 내부적으로 `Camera`를 참조하지만 **임포트하지 않는** (업스트림 버그) 문제가 있어 직접 호출하면 `NameError: name 'Camera' is not defined`가 발생합니다. RTM과 기본 엔진 모두 테스트에서 **동일하게 크래시**하고 렌더링할 그림이 없으므로 이 섹션에는 동영상이 없습니다.

해결 방법: 비트맵이 필요하면 렌더링 파이프라인의 출력(RTM 기록 프레임 / `manim`의 `-s` 저장 프레임)을 직접 사용하거나 점 배열에서 직접 그리세요.

```python
from real_time_manim import Square
Square().get_image()   # NameError: name 'Camera' is not defined (두 엔진에서 동일)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point_to_num_func` | callable | `lambda p: p[0]` | 점에서 정렬 키를 계산합니다 (`sort`) |
| `submob_func` | callable 또는 `None` | `None` | 하위 객체에서 직접 정렬 키를 계산하며, **우선순위를 가집니다** |
| `recursive` | `bool` | `False` | 하위 객체로 재귀할지 여부 |

> **반환값**: 객체 자신. `submobjects` 리스트를 재정렬하며, 이는 그리기 순서와 `arrange`가 사용하는 순서에 직접 영향을 줍니다. `sort`는 기본적으로 중심 x 좌표로 정렬하고, `shuffle`은 무작위화하고, `invert`는 역순으로 뒤집습니다.

#### 예제: 네 번의 재정렬 연속

다섯 개의 흩어진 색상 사각형: `sort` (위치 기준) → `invert` (역순) → 시드 고정 `shuffle` (무작위) → `sort(submob_func=...)` (색상 이름 기준), 각 단계 후 `arrange`로 새 순서를 보여줍니다.

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # 다섯 가지 색상
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # 서로 다른 다섯 개의 흩어진 위치
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # 먼저 흩어 놓기
        self.add(v)   # 씬에 추가
        win.play(Wait(0.9))   # 초기 흩어진 위치를 보기 위해 잠시 멈춤
        v.sort()   # sort: 현재 중심 x 기준 왼쪽에서 오른쪽으로 리스트 재정렬
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # 리스트 순서대로 늘어놓기: 위치 순서대로 색상 정렬
        v.invert(recursive=False)   # invert: 리스트 순서 뒤집기
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # 순서가 완전히 반전됨
        random.seed(7)   # 재현성을 위해 난수 시드 고정
        v.shuffle(recursive=False)   # shuffle: 무작위화
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # 무작위 순서
        v.sort(submob_func=lambda m: str(m.color))   # submob_func가 우선: 색상 이름으로 정렬
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # 색상 이름 A부터 Z까지
        win.play(Wait(1.6))   # 1.6초 멈춤
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 다섯 개의 색상 사각형이 먼저 격자 위에 흩어져 있고, 그 다음 리스트 순서가 연속으로 네 번 바뀝니다.

- `sort()`는 현재 **중심 x** 기준으로 리스트를 재정렬하여 `arrange` 후 왼쪽에서 오른쪽 색상이 위치의 왼쪽에서 오른쪽 순서와 일치합니다.
- `invert()`는 전체 리스트를 뒤집어 다시 줄을 세우면 순서가 거울처럼 반전됩니다.
- `shuffle()`은 무작위화합니다(예제에서는 먼저 `random.seed(7)`로 난수 시퀀스를 고정하여 두 엔진/두 실행이 일치하게 합니다).
- 마지막으로 `sort(submob_func=lambda m: str(m.color))`는 **더 높은 우선순위**의 하위 객체 키를 사용하여 색상 이름 알파벳순으로 BLUE→GREEN→PURPLE→RED→YELLOW로 정렬합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> 참고: 세 메서드는 **리스트 순서**만 변경하며(그리기 순서와 `arrange`에 영향) 좌표는 건드리지 않습니다. 시드 없는 `shuffle`은 매번 다른 결과를 냅니다.
>
> `recursive=True`는 하위 객체 내부의 리스트도 재정렬합니다.

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | **점을 가진** 모든 자손에 대해 한 번씩 호출됨 |

> **반환값**: 객체 자신. 자신과 점을 가진 모든 자손에 대해 `func`를 호출하며, 루프를 쓰는 것보다 편리합니다.

#### 예제: 일괄 스타일 변경

세 개의 사각형과 두 개의 원이 각각 한 줄의 `apply_to_family`로 획을 일괄 변경합니다 — `for m in ...` 루프보다 세 줄이 줄어듭니다.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # 세 개의 사각형
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # 씬에 추가
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # 점을 가진 모든 멤버에 대해 한 번씩 호출
        win.play(FadeIn(v), run_time=0.9)   # 두꺼운 획을 가진 사각형들이 페이드 인
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # 두 개의 원
        self.add(g)   # 씬에 추가
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # 원에도 작동
        win.play(FadeIn(g), run_time=0.9)   # 빨간 두꺼운 획을 가진 원들이 페이드 인
        win.play(Wait(1.6))   # 1.6초 멈춤
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 세 개의 사각형 행이 `apply_to_family(lambda m: m.set_stroke(width=6))` 한 번으로 모두 획이 두꺼워지고, 아래의 두 원도 한 줄로 빨간 두꺼운 획을 얻습니다. 콜백은 **점을 가진 멤버에게만** 전달되며(컨테이너 자체에는 전달되지 않음), 이는 `for m in v.family_members_with_points(): f(m)` 수동 루프와 동일합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> 참고: 콜백은 **점을 가진 계열의 모든 멤버**를 받습니다 — 자신도 포함됩니다(점이 있을 때). 새 객체를 반환하지 않고 상태를 제자리에서 수정합니다.
>
> "매 프레임 일괄 변경"에는 updater를 사용하세요.

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | 잘라낼 세그먼트 수 (`get_pieces` 전용) |
| `alpha` | `float` | — | 경로 비율 0~1 (`point_from_proportion` 전용) |
| `point` | point | — | 비율로 역산할 대상 점 (`proportion_from_point` 전용) |

> **반환값**: `get_start` / `get_end`는 **첫 번째 / 마지막 정점**을 반환합니다. `point_from_proportion` / `proportion_from_point`는 "곡선을 따라 점 취하기"의 일반적인 진입점이며, **기본 클래스는 `NotImplementedError`를 발생**시키고 `Line` / `Arc` / `VMobject` 등이 구현합니다. `get_pieces(n)`은 객체를 n개의 세그먼트 그룹으로 자릅니다. 처음 몇 개의 무인자 메서드는 `np.ndarray` / `tuple`을 반환합니다.

#### 예제: 선을 따라 점 취하기와 세그먼트 자르기

선의 첫 번째와 마지막 정점, 25% 지점의 빨간 점, `get_pieces(4)`로 네 개의 그라데이션 색상 세그먼트로 자르기; 원에서는 25% 점을 취하고 `proportion_from_point`로 비율을 역산합니다(`0.25`).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # 선분
        self.add(line)   # 씬에 추가
        print("get_start =", line.get_start().round(2))   # 첫 번째 정점
        print("get_end =", line.get_end().round(2))   # 마지막 정점
        p = line.point_from_proportion(0.25)   # 경로의 25% 지점
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # 점으로 표시
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # 4개의 세그먼트로 자르기
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # 씬에 추가
        win.play(FadeIn(pieces), run_time=1.0)   # 네 개의 그라데이션 세그먼트가 나타남
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # 원: 곡선 위의 점 취하기가 더 직관적
        self.add(c)   # 씬에 추가
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # 비율로 역산
        win.play(FadeIn(c), run_time=0.9)   # 원이 페이드 인
        win.play(Wait(1.6))   # 1.6초 멈춤
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 노란 선의 `get_start` / `get_end`가 첫 번째와 마지막 정점 좌표를 출력합니다. `point_from_proportion(0.25)`는 경로의 25% 지점을 취해 빨간 점으로 표시합니다(선의 왼쪽에서 1/4 지점). `get_pieces(4)`는 선을 네 개의 세그먼트로 자르고 그라데이션으로 색칠한 후 페이드 인시킵니다 — 네 세그먼트는 모두 다른 색입니다.

오른쪽 아래의 원은 곡선 위의 점 취하기와 그 **역산**을 보여줍니다: `point_from_proportion(0.25)`로 점을 취하고 `proportion_from_point(q)`로 비율 `0.25`를 정확히 되돌려 계산합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> 참고: `get_start` / `get_end`는 점이 없는 객체(빈 `Group`)에서 예외를 발생시킵니다. 먼저 `has_points()`를 확인하세요.
>
> `point_from_proportion`은 **누적 호 길이**를 기준으로 점을 취하므로 `Line` / `Arc` / `Circle` 같은 균일한 경로에서 직관과 일치합니다. `proportion_from_point`는 점이 **실제로 경로 위에 있어야** 합니다(`Circle`에서는 측정대로 0.25를 반환하지만 조금이라도 벗어나면 `ValueError: does not lie on this curve` 발생).

### mobject/utils.py 렌더러 기본 클래스 팩토리 — 시각적 자료 없음

```python
def get_mobject_class() -> type           # 현재 렌더러의 Mobject 기본 클래스
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| (매개변수 없음) | — | — | 현재 렌더러에 해당하는 기본 클래스를 반환 |

**동영상이 없는 이유**: 이 세 함수는 **클래스 객체**(`Mobject` / `VMobject` / `PMobject`)를 반환하며 자체적으로 그림을 생성하지 않습니다. 출력 용도로만 유용합니다. Manim 자체 코드와 플러그인 작성자를 위해 존재하며, **일반 애니메이션 스크립트에서는 필요하지도 않고 호출해서도 안 됩니다**:

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
# <class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

관련: [측정](03-측정-크기와-위치-읽기.md) | [화면 프레임과 배너](11-화면-프레임과-브랜드-배너.md)