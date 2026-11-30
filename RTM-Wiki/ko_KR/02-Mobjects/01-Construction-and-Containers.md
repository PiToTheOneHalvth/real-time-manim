# 구성, 컨테이너, 추가/제거

`Mobject`은 모든 보이는 객체의 기본 클래스입니다. 이 페이지에서는 그 생성자 매개변수, `Group` 컨테이너, 그리고 자식 추가, 제거, 인덱스 접근을 다룹니다. 애니메이션 스크립트에서 피할 수 없는 네 가지 진입점입니다.

## 매개변수

### class Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | 색상 문자열 / `ManimColor` / 색상 목록 | `WHITE` | 객체 색상. **허용**: `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")`; 색상 목록도 받습니다 (일부 하위 클래스는 목록에서 각 자식을 색칠합니다). 하위 클래스는 `init_colors()`에서 이를 소비하여 획과 채우기를 설정합니다. |
| `name` | `str \| None` | `None` | 객체 이름. **허용** 어떤 문자열; 기본값은 클래스 이름 (예: `Square`); `repr`과 같은 디버그 출력에만 영향을 미치므로 자유롭게 변경하세요. |
| `dim` | `int` | `3` | 정점 좌표의 차원. **변경하지 마세요**: 실제로는 `3`만 작동합니다; 다른 값을 사용하면 점 배열 차원이 일치하지 않습니다. 사용자 정의 하위 클래스의 순수 내부 매개변수입니다. |
| `target` | `Mobject \| None` | `None` | `.target` 캐시 슬롯. **수동으로 설정하지 마세요**: `generate_target()`에 의해 채워집니다 ([06-Copying-Deriving-and-State](06-Copying-Deriving-and-State.md) 참조); 값을 강제로 지정하면 `MoveToTarget`과 쉽게 충돌합니다. |
| `z_index` | `float` | `0` | 렌더링 페인트 순서. **허용** 어떤 숫자, 클수록 위에 있습니다; `add` 순서와 무관합니다 (동일한 `z_index`인 경우에만 추가 순서로 폴백합니다). |

> **반환값**: 없음 (인스턴스를 생성). 이 5개 매개변수는 모든 하위 클래스 (`Square`, `Text`, `Circle`, …)에서 `**kwargs`를 통해 변경 없이 전달되므로, **어떤** 하위 클래스의 생성자에도 작성할 수 있습니다.

#### 예제: `color` / `name` / `z_index` 변경

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 마님 씬을 "win"이라는 이름의 RTM 창에 바인딩
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # 이름 "hero", 레이어 2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # 나머지는 모두 기본값: 이름은 클래스에서 가져오고, z_index=0
        back.shift(RIGHT * 1.2)   # 오른쪽으로 약간 이동시켜 두 사각형이 겹치도록
        self.add(front, back)   # "front"가 "back"보다 먼저 추가되었지만, 더 높은 레이어가 여전히 위에 표시됨
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # 색상, 이름, 정점 좌표 차원
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # 타겟 캐시는 기본적으로 비어 있음
        win.play(FadeIn(front), FadeIn(back), run_time=0.6)   # 두 사각형을 함께 페이드 인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 RTM 창을 열고 씬을 바인딩한 다음, 두 개의 동일한 사각형을 만듭니다. 빨간색은 `hero`라는 이름으로 레이어 2이고, 파란색은 아무것도 전달하지 않아 모든 기본값을 사용합니다. 파란색을 오른쪽으로 1.2 이동시켜 겹치게 한 후, 둘 다 "빨간색 먼저, 파란색 나중" 순서로 씬에 추가됩니다.

콘솔에는 생성자 매개변수 `color` / `name` / `dim` / `target` / `z_index`의 실제 값이 출력됩니다. 프레임에서 파란색이 씬에 나중에 추가되었지만 겹치는 부분에서 빨간색을 덮지 **않는** 것을 볼 수 있습니다. 더 큰 `z_index`가 위에 렌더링되기 때문입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> 참고:
>
> - `Square`은 기본적으로 획만 있고 채우기가 없습니다. 예제에서 `fill_opacity=0.8`을 명시적으로 전달합니다. 그렇지 않으면 두 사각형이 비어 있어 겹치는 부분에서 어느 것이 어느 것을 덮는지 알 수 없습니다.
> - `z_index`는 동일한 경우에만 추가 순서로 폴백하므로, "나중에 `add`된 것이 위에 있다"는 것은 기본 `z_index`가 모두 0이기 때문에 우연히 그렇게 보이는 것입니다.
> - `target`을 수동으로 할당하지 마세요. 그것은 `generate_target()`의 영역입니다.

### class Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | 임의의 `Mobject` | — | 그룹에 넣을 객체들; **모든 유형을 허용** (`Text`, `ImageMobject`와 같이 순수 기하학적이 아닌 것도 포함) |
| `**kwargs` | `Any` | — | `Mobject.__init__`으로 전달되므로, [이전 섹션](#class-mobject)의 5개 매개변수 (`color=`, `z_index=` 등)도 여기서 작동합니다. |

> **반환값**: 새로운 `Group`, 자체 메서드는 없습니다 (여전히 `Mobject` 집합을 사용). `VGroup`과의 차이: `VGroup`은 벡터 객체 (`VMobject` 하위 클래스)만 허용하고 다른 것에는 `TypeError`를 발생시키는 반면, `Group`은 모든 것을 허용합니다. 동일한 객체를 그룹에 두 번 추가하는 것은 무시됩니다 (두 개의 복사본을 원하면 먼저 `.copy()`를 호출하세요).

#### 예제: 서로 다른 유형을 혼합하는 `Group`

```python
from real_time_manim import Scene, Mobject, Group, VGroup, Square, Circle, Text, Dot, \
    BLUE, YELLOW, GREEN, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class GroupDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 마님 씬을 "win"이라는 이름의 RTM 창에 바인딩
        sq = Square(color=BLUE, side_length=1.2)   # 사각형
        label = Text("G", font_size=48, color=YELLOW)   # 텍스트: 사각형과 다른 클래스
        dot = Dot(color=GREEN, radius=0.35)   # 점: 또 다른 유형
        g = Group(sq, label, dot, z_index=1)   # "Group"은 모든 유형을 허용; "z_index"는 Mobject로 전달
        g.arrange(RIGHT, buff=0.6)   # 세 자식을 한 줄로 정렬
        self.add(g)   # 전체 그룹을 씬에 추가
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # 세 자식이 모두 있음
        g.add(sq)   # 같은 객체를 다시 추가: 무시되고, 한 복사본만 유지
        print("len(g) after duplicate add =", len(g))   # 여전히 3
        try:
            VGroup(Mobject())   # "VGroup"은 벡터 객체만 허용
        except TypeError as exc:   # 순수 "Mobject"에는 벡터 데이터가 없음
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=0.6)   # 전체 그룹을 페이드 인
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 사각형, 텍스트 `G`, 점 — 세 가지 서로 다른 유형의 객체를 하나의 `Group`에 넣고 `arrange`로 한 줄로 정렬한 다음, 전체 그룹을 씬에 추가하고 하나로 페이드 인합니다. 콘솔에는 그룹이 3개의 자식을 가지며 각각의 유형이 출력됩니다. 그런 다음 사각형을 한 번 더 `add`하는데 — 그룹은 여전히 3개만 유지하며, 중복은 무시됩니다. 마지막으로 순수 `Mobject`를 사용하여 `VGroup`을 생성하면 `TypeError`가 발생하여 `VGroup`이 벡터 객체만 허용함을 증명합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> 참고: `Group.arrange`와 같은 배치 메서드는 각 자식의 경계 상자를 사용하므로 텍스트와 기하학적 객체를 혼합해도 괜찮습니다. 그러나 `Group`을 슬라이싱(`g[1:3]`)해도 `Group`을 반환하며, 절대 `VGroup`을 반환하지 않습니다. 그룹 전체에 `set_fill`과 같은 벡터 스타일 연산을 하려면 `VGroup`이 더 편리합니다.

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 추가/제거할 객체들 (`add` / `remove` / `add_to_back`); `add`는 중복을 무시하고 경고를 출력하며, `remove`는 없는 객체를 조용히 무시합니다 |
| `index` | `int` | — | `insert` 위치; 음수는 파이썬 리스트 규칙을 따릅니다 |
| `mobject` | `Mobject` | — | `insert`가 삽입할 객체 |

> **반환값**: 모두 체이닝을 위해 `self`를 반환합니다. **렌더링 순서 = `submobjects` 리스트 순서**: 리스트의 맨 앞이 먼저 그려지고 (바닥), 맨 뒤가 나중에 그려져 덮습니다.
>
> - `add`는 꼬리에 추가합니다 (위에).
> - `add_to_back`은 머리에 추가합니다 (아래에).
> - `insert`는 정확한 위치를 설정합니다.
>
> 부모가 이미 씬에 있으면 새로 추가된 자식은 자동으로 나타납니다.

#### 예제: `add` / `remove` / `add_to_back` / `insert`

```python
from real_time_manim import Scene, Group, Square, Circle, \
    RED, BLUE, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 마님 씬을 "win"이라는 이름의 RTM 창에 바인딩
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # 빨간 사각형 (채우기 포함)
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # 파란 원반 (채우기 포함)
        g = Group(box)   # 먼저 사각형을 "Group"에 넣기
        g.add(disc)   # add: 원반이 꼬리에 추가되어 사각형 위에 표시됨
        self.add(g)   # 전체 그룹을 씬에 추가
        win.play(FadeIn(g), run_time=0.5)   # 페이드 인: 원반이 사각형의 중앙을 덮음
        g.remove(disc)   # remove: 원반이 그룹에서 떠나고 화면에는 사각형만 남음
        win.play(Wait(0.4))   # 0.4초 대기하여 결과 확인
        g.add_to_back(disc)   # add_to_back: 원반이 머리에 추가되어 사각형 아래에 표시됨
        win.play(Wait(0.4))   # 0.4초 대기하여 결과 확인
        g.remove(disc)   # 먼저 제거: insert는 중복 제거를 하지 않으므로, 기존 객체가 두 번째 참조를 얻음
        g.insert(1, disc)   # insert: 인덱스로 꼬리에 삽입, 원반이 다시 사각형을 덮음
        win.play(Wait(0.4))   # 0.4초 대기하여 결과 확인
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 빨간 사각형과 파란 원반을 `Group`에 넣고, 리스트 순서를 몇 번 변경하여 레이어링이 어떻게 바뀌는지 보여줍니다.

- `add`는 원반을 꼬리에 추가하여 사각형을 덮습니다.
- `remove`는 원반을 제거하여 화면에 사각형만 남깁니다.
- `add_to_back`은 원반을 머리에 추가하여 사각형 아래로 내려갑니다 (중앙이 빨간 사각형에 덮임).
- 마지막으로 먼저 `remove`한 후 `insert(1, disc)`로 인덱스를 통해 꼬리에 삽입하면 원반이 다시 사각형 위에 옵니다.

세 번의 `Wait`는 각각 0.4초씩 멈추어 각 단계의 결과를 볼 수 있게 합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> 참고:
>
> - 이 메서드들은 **즉시** 효과가 발생하며 전환 애니메이션이 없습니다. "추가하는 과정"을 보여주려면 `FadeIn` / `Write` 같은 애니메이션 클래스를 사용하세요.
> - `remove`는 부모-자식 관계만 끊습니다. 객체 자체는 여전히 존재하며 언제든지 다른 곳에 `add`할 수 있습니다.
> - 같은 객체를 두 번 `add`하는 것은 무시되지만, `insert`는 중복 제거를 하지 **않습니다** — 이미 리스트에 있는 객체는 두 번째 참조를 얻으므로, 이동하려면 먼저 `remove`한 후 `insert`하세요.

### 인덱싱, 슬라이싱, 반복

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | 자식 인덱스 또는 슬라이스; 음수 인덱스는 파이썬 리스트 규칙을 따릅니다 |

> **반환값**: `int` 인덱스는 자식 `Mobject`를 반환하고, `slice`는 **같은 유형**의 새 그룹을 반환합니다 (`VGroup`을 슬라이싱해도 여전히 `VGroup`). `len()`은 자식 수를 반환하고, `for` 루프는 순서대로 직접 자식을 생성합니다. 이는 `split()` ("self + 직접 자식")에 기반하며 더 깊은 레벨을 자동으로 확장하지 않습니다.

#### 예제: `mob[i]` / `mob[a:b]` / 반복

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, BLUE, GREEN, YELLOW, PURPLE, ORANGE, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class IndexingDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 마님 씬을 "win"이라는 이름의 RTM 창에 바인딩
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # 다섯 가지 색상
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # 다섯 사각형을 "VGroup"에 넣기
        g.arrange(RIGHT, buff=0.35)   # 한 줄로 정렬
        self.add(g)   # 전체 그룹을 씬에 추가
        print("len(g) =", len(g))   # 자식 수
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # 슬라이스는 같은 유형의 새 그룹을 반환
        win.play(g[2].animate.shift(UP * 1.2), run_time=0.5)   # 인덱스로 뽑은 자식을 직접 애니메이션
        part = g[1:3]   # 가운데 두 사각형을 슬라이스
        win.play(part.animate.set_color(ORANGE), run_time=0.5)   # 이 두 개만 다시 색칠
        print("iteration =", [type(m).__name__ for m in g])   # for 루프는 순서대로 자식을 생성
        win.play(Wait(0.5))   # 0.5초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 다섯 개의 서로 다른 색의 사각형이 한 줄로 정렬되어 화면에 나타납니다. 먼저 `len(g)`로 자식 수를 출력하고, `type(g[1:3])`로 슬라이스가 같은 유형의 새 그룹을 반환하는지 확인합니다. 그런 다음 `g[2]`로 인덱스를 통해 세 번째 사각형을 꺼내 `animate`로 위로 이동시키고, `g[1:3]`로 가운데 두 개를 슬라이스하여 (원본 그룹의 자식에 대한 참조이며 복사본이 아님) 둘 다 주황색으로 다시 칠합니다. 마지막으로 `for` 루프로 전체 그룹을 순회하며 유형을 출력합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> 참고: 슬라이스는 **자식 참조**를 제공하며 복사본이 아니므로, `part.animate.set_color(...)`는 원본 그룹의 정확히 그 두 사각형을 변경합니다. 독립적인 복사본을 원하면 `.copy()`를 사용하세요. 또한 슬라이싱/반복은 "직접 자식" 레벨만 보므로, `VGroup` 안에 중첩된 `VGroup`은 자동으로 확장되지 않으며 그 인덱스는 여전히 하나의 전체로 취급됩니다.

---

관련: [위치 지정](02-Positioning.md) · [복사, 파생 및 상태](06-Copying-Deriving-and-State.md)