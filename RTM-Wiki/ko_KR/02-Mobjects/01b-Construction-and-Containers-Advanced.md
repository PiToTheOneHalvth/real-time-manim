# 구성, 컨테이너, 추가/제거 (고급)

가계도 순회, 일괄 속성 설정과 생성 훅 — 커스텀 서브클래스나 유틸리티 함수를 작성할 때만 사용하는 API; 일반 애니메이션 스크립트는 존재만 알면 됩니다.

## 매개변수

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | OpenGL 버전과 시그니처 호환을 위해서만 유지됩니다; 어떤 값이든 동일하게 동작합니다 |
| `(the other two take no arguments)` | — | — | — |

> **반환값**: `get_family`는 **self + 모든 자손**의 평면 리스트를 제공합니다 (깊이 우선, 중복 제거); `family_members_with_points`는 **실제로 정점을 소유하는** 객체만 유지합니다 (컨테이너 자체와 빈 그룹은 제외); `split`은 "self (정점이 있으면) + **직접** 자식"을 제공하며, 인덱싱과 반복의 기반입니다.

#### 예제: 세 가지 가계도 순회

바깥 `Group`은 두 개의 사각형으로 된 `VGroup`, 빈 `Group`, 그리고 독립된 사각형을 담습니다: 세 가지 순회가 무엇을 반환하는지 명확히 보이고, 마지막으로 `family_members_with_points`의 각 객체가 색칠됩니다 — 실제 사각형 세 개만 색칠됩니다.

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # 안쪽 레이어: 사각형 두 개
        inner.arrange(RIGHT, buff=0.4)   # 안쪽 레이어를 한 줄로 배열합니다
        empty = Group()   # 빈 컨테이너: 정점이 하나도 없습니다
        solo = Square(color=GREEN, side_length=1.0)   # 독립된 사각형
        outer = Group(inner, empty, solo)   # 바깥 레이어: 안쪽 그룹, 빈 그룹, 사각형 하나
        inner.shift(LEFT * 2.2)   # 안쪽 그룹을 왼쪽에 배치합니다 (arrange를 사용하지 마세요: 빈 그룹은 너비가 0이라 서로 밀착됩니다)
        solo.shift(RIGHT * 2.2)   # 독립된 사각형을 오른쪽에 배치합니다
        outer.shift(UP * 1.0)   # 전체 트리를 약간 올립니다
        self.add(outer)   # 전체 트리를 씬에 추가합니다
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + 모든 자손
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # 정점을 소유한 객체만
        print("split =", [type(m).__name__ for m in outer.split()])   # self (정점이 있으면) + 직접 자식
        for i, m in enumerate(outer.family_members_with_points()):   # shift/scale이 실제로 작용하는 객체들
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # 하나씩 색칠합니다: 사각형 세 개만 색칠됩니다
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 3단계 객체 트리를 구성하고(바깥 `Group` → 두 사각형의 안쪽 `VGroup` + 빈 `Group` + 독립 사각형), 화면에 나타난 후 세 가지 순회 결과를 출력합니다.

- `get_family`는 전체 트리를 평평하게 만듭니다 (모든 컨테이너 자체 포함).
- `family_members_with_points`는 정점을 소유한 세 개의 사각형만 남깁니다.
- `split`은 한 단계만 봅니다.

마지막으로 세 개의 사각형이 `family_members_with_points` 순서대로 주황색, 노란색, 보라색으로 색칠됩니다 — 화면에서 색이 변하는 객체들은 정확히 "실제로 기하 데이터를 소유한" 세 개입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> 참고: `shift` / `scale` / `rotate` 같은 기하 변환이 실제로 작용하는 객체 집합은 `family_members_with_points()` 입니다. 따라서 빈 컨테이너는 늘어나지 않고, 텍스트는 글리프 점 집합이 따라오면서 전체적으로 움직입니다. `get_family`의 `recurse` 인자는 장식용입니다 (OpenGL 버전에서만 사용). `False`를 전달해도 한 단계만 제공되지 않습니다.

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `(all take no arguments)` | — | — | 빈 컨테이너(새로 만든 `Group`)는 0개의 점을 가집니다; `Square` 같은 기하 객체는 정점을 소유합니다; `Text` 자체는 0개의 점을 가지며 — 그 점들은 모두 글리프 자식들에 있습니다 |

> **반환값**: `has_points` / `has_no_points`는 `bool`을 반환하고, `get_num_points`는 `int`를 반환합니다.

#### 예제: 빈 컨테이너 / 사각형 / 텍스트의 점 개수

세 객체 각각의 점 개수를 조회합니다: 빈 `Group`은 모두 "비어 있고", `Square`는 16개의 정점을 소유하며, `Text` 자체는 0개의 점을 가지며 점들은 글리프 자식들에 분산되어 있습니다.

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        g = Group()   # 빈 컨테이너
        sq = Square(color=BLUE, side_length=1.6)   # 정점을 가진 사각형
        txt = Text("points", font_size=36, color=YELLOW)   # 텍스트: 점들은 글리프 자식들에 있습니다
        sq.shift(LEFT * 3.2)   # 사각형을 왼쪽에 배치합니다
        txt.shift(RIGHT * 2.4)   # 텍스트를 오른쪽에 배치합니다
        self.add(sq, txt)   # 두 객체를 씬에 추가합니다
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # 모두 "비어 있음"
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # 사각형은 정점을 소유합니다
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # 점들은 글리프들에 있습니다
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # 두 객체를 페이드 인합니다
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 빈 `Group`, `Square`, `Text("points")`의 점 개수를 조회하여 콘솔에 출력합니다 — 빈 그룹은 `has_points=False` / `has_no_points=True` / 개수 0; 사각형의 개수는 16 (모양 샘플 점); 텍스트 **자체**는 0개의 점을 가지며, 각 글자의 글리프 자식만 정점을 소유합니다. 사각형과 텍스트가 화면에 페이드 인되므로 콘솔 숫자와 객체를 대응시킬 수 있습니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> 참고: 복잡한 객체의 전체 정점 수를 세려면 `Text`에 `get_num_points`를 직접 호출하는 대신 `get_all_points().shape[0]` (참고: [03-Measurement](03-Measurement.md))을 사용하세요 — 후자는 0만 알려줍니다. 이 세 메서드는 순수 조회이며 상태를 변경하지 않습니다.

### set

```python
def set(**kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` | any | — | "속성 이름=값" 쌍. `mob.foo = v`를 하나씩 쓰는 것과 동일합니다. `width=`, `color=`, `fill_opacity=`처럼 객체에 실제로 존재하는 속성을 **받아들입니다** |

> **반환값**: `self`, 연쇄 가능. 주로 `.animate`와 함께 사용됩니다 (참고: [07-animate-Syntax](07-animate-Syntax.md)): `win.play(rect.animate.set(width=7))`. 레거시 `mob.get_foo()` / `mob.set_foo(v)`는 여전히 작동하지만 `DeprecationWarning`을 발생시킵니다; 속성 접근이나 `set`을 선호하세요.

#### 예제: `.animate`와 함께 사용하는 `set`

`rect.animate.set(width=..., color=...)`은 여러 속성을 한 번에 변경하고 전환을 재생합니다; `animate` 없이 `set`을 쓰면 즉시 변경됩니다; 그런 다음 레거시 `set_width`가 `DeprecationWarning`을 보여줍니다.

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # 사각형
        self.add(rect)   # 씬에 추가합니다
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # animate와 함께 "set": 여러 속성을 한 번에 변경
        rect.set(fill_opacity=1.0)   # "animate" 없이는 즉시 변경됩니다
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # 속성을 다시 읽어 확인
        with warnings.catch_warnings(record=True) as w:   # 레거시 get_foo / set_foo는 경고를 발생시킵니다
            warnings.simplefilter("always")
            rect.set_width(4.0)   # 레거시 스타일: 작동하지만 DeprecationWarning 발생
            print("legacy warning =", [str(x.message)[:24] for x in w])   # 경고 텍스트 일부 확인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 반투명 파란 사각형이 화면에 나타납니다. `rect.animate.set(width=5.0, color=ORANGE)`는 "넓어지기"와 "주황색으로 변하기"를 **하나의** 전환 애니메이션으로 결합합니다; 그런 다음 `animate` 없이 `rect.set(fill_opacity=1.0)`는 즉시 적용되는 직접 할당입니다. 콘솔은 변경을 확인하기 위해 읽어온 `width` / `color`를 출력합니다. 마지막으로 레거시 `rect.set_width(4.0)`가 너비를 한 번 변경하고, 발생한 `DeprecationWarning` 텍스트가 캡처되어 출력됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> 참고: `.animate.set(...)`의 속성은 시작 상태와 끝 상태 사이에서 보간 가능해야 합니다 (숫자와 색상은 괜찮습니다); 문자열 속성은 즉시 점프만 가능합니다. `set`은 유효성 검사를 하지 않으므로 철자가 틀린 속성 이름은 그냥 일반 동적 할당이 되어 화면에 반응도 없고 추적할 오류도 없습니다. 속성이 존재하는지 확실하지 않다면 `dir(mob)`을 실행해 확인하세요.

### set_default (클래스 메서드)

```python
def set_default(**kwargs: Any) -> None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` | any | — | 재정의할 `__init__` 키워드 인자, 예: `side_length=1.0` |

> **반환값**: `None`. **해당 클래스**의 이후 생성에 대한 기본값을 변경합니다; 이미 존재하는 객체에는 영향을 주지 않으며, 이후에 생성되는 객체에만 영향을 미칩니다. 인자 없이 호출하면 **원래 기본값으로 복원**됩니다.

#### 예제: 기본 변 길이를 변경하는 `set_default`

사각형 생성 → `Square`의 기본 변 길이를 1로, 색상을 노란색으로 변경 → 새 기본값을 사용하여 다른 사각형 생성 → 인자 없이 호출하여 복원 → 하나 더 생성; 세 사각형이 한 줄로 정렬되어 비교됩니다.

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        before = Square()   # 기본 사각형: 변 길이 2, 흰색
        Square.set_default(side_length=1.0, color=YELLOW)   # "Square"의 기본 변 길이를 1로, 기본 색상을 노란색으로 변경
        after = Square()   # 새 객체는 새 기본값을 사용합니다
        Square.set_default()   # 인자 없이 호출: 원래 기본값으로 복원
        back = Square()   # 하나 더 생성: 기본값으로 돌아감
        trio = VGroup(before, after, back)   # 세 사각형을 하나의 그룹으로
        trio.arrange(RIGHT, buff=0.8)   # 크기 차이가 분명하도록 한 줄로 배열
        self.add(trio)   # 씬에 추가합니다
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # 전체 그룹을 페이드 인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 먼저 기본값으로 흰색 사각형을 만듭니다 (`Square`의 기본 변 길이는 **2**). 그런 다음 `Square.set_default(side_length=1.0, color=YELLOW)`가 `Square`의 생성 기본값을 바꾸고, 바로 뒤에 만들어지는 사각형은 작은 노란색입니다. 인자 없이 `Square.set_default()`를 호출하면 원래 기본값이 한 번에 복원되고, 세 번째 사각형은 다시 큰 흰색입니다. 세 사각형이 한 줄로 배열되어 페이드 인되고, 콘솔은 변 길이 `2.0 1.0 2.0`을 출력합니다 — 이미 만들어진 객체는 영향을 받지 않으며, 이후에 생성된 객체만 새 기본값을 사용합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> 참고:
>
> - `set_default`는 **클래스 수준의 전역 변경**이며 이후 모든 코드에 계속 영향을 미칩니다; `set_default()`로 복원하거나 이전 값을 수동으로 되돌려 놓는 것을 기억하세요.
> - 기존 객체에는 영향을 주지 않습니다; 기존 객체를 일괄 변경하려면 `set`이나 `set_color` 같은 인스턴스 메서드를 사용하세요.
> - `Square`의 기본 변 길이는 1이 아니라 2입니다; 가정된 크기로 레이아웃하지 마세요.

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | `init_colors` 전용: 색상을 가계도 아래로 전파할지 여부 |

> **반환값**: 모두 `self`를 반환합니다. 이들은 생성자 내부에서 순서대로 호출되는 세 가지 훅입니다: `points` 지우기 → 모양 생성 → `color`로부터 스타일 초기화. **커스텀 `Mobject` 서브클래스를 작성할 때만 재정의하면 됩니다**; 일반 스크립트에서는 호출하지 않습니다.

#### 예제: 커스텀 서브클래스와 세 가지 훅

커스텀 `WideCircle`은 `generate_points`를 재정의하여 원을 넓은 타원으로 늘립니다; 비교용 일반 원은 "지우기 → 재생성 → 다시 색칠"을 수동으로 거치며 원점에서 사라지고 다시 나타나는 것을 관찰합니다.

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # 커스텀 서브클래스: 생성 훅에서 모양 변경
    def generate_points(self):   # 생성자가 이 메서드를 호출하여 모양을 생성합니다
        super().generate_points()   # 먼저 "Circle"의 기본 모양을 생성
        self.stretch(1.6, 0)   # 그런 다음 수평으로 늘려 "넓은 타원"으로 만듭니다


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        wc = WideCircle(radius=0.9, color=GREEN)   # 커스텀 서브클래스: 생성 후 늘어남
        c = Circle(radius=0.9, color=BLUE)   # 비교용 일반 원
        duo = VGroup(wc, c)   # 두 원을 하나의 그룹으로
        duo.arrange(DOWN, buff=0.6)   # 세로로 쌓습니다
        self.add(duo)   # 씬에 추가합니다
        win.play(FadeIn(duo), run_time=0.5)   # 페이드 인: 넓은 타원이 위에 있습니다
        c.reset_points()   # 모든 정점 지우기: 원이 사라집니다
        win.play(Wait(0.5))   # 사라지는 모습을 보기 위해 0.5초 대기
        c.generate_points()   # 모양 재생성: 기본 원이 원점에 다시 나타납니다
        c.init_colors()   # "color"로부터 스타일 재초기화
        win.play(Wait(0.5))   # 결과를 보기 위해 0.5초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 커스텀 `WideCircle`은 `generate_points`를 재정의하여 기본 원을 먼저 생성한 후 수평으로 1.6배 늘립니다. 따라서 화면 위쪽은 넓은 타원이고 아래쪽 일반 원이 비교 대상입니다. 그런 다음 일반 원에 대해 세 가지 훅을 순서대로 호출합니다:

- `reset_points()`는 정점을 지웁니다 (원이 제자리에서 사라집니다).
- `generate_points()`는 모양을 재생성합니다.
- `init_colors()`는 `color`로부터 다시 색칠합니다.

원은 **원점**에 다시 나타납니다 (`generate_points`는 원점 주위에 모양을 생성하며 이전 위치를 기억하지 않습니다).

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> 참고: `generate_points`는 서브클래스가 **실제로 재정의**한 경우에만 작동합니다: `Circle` / `Arc`는 훅에서 모양을 생성하므로 재정의와 재호출 모두 가능합니다; `Square` / `Triangle` / `Polygon`은 `__init__`에서 직접 점을 설정하며 베이스 클래스의 `generate_points`는 아무것도 하지 않으므로, 이들에 `reset_points()` 후 `generate_points()`를 호출해도 모양이 돌아오지 **않습니다** (0.21에서 측정). 또한 재생성된 모양은 원점에 위치하며 정점 배치가 바뀔 수 있습니다; 위치와 스타일을 유지하려면 직접 `move_to` / `init_colors`를 추가하세요.

---

관련: [구성과 컨테이너](01-Construction-and-Containers.md) · [스타일과 색상](05-Style-and-Color.md)