# 스타일과 색상 (Mobject 레벨)

`Mobject` 자체가 제공하는 스타일 진입점입니다. `set_fill` / `set_stroke` / `set_opacity`는 `VMobject`에 정의되어 있어요. [04 도형과 텍스트](../04-도형과-텍스트/07-VMobject-스타일-1-채우기-획-및-전체-객체-스타일.md)를 참고하세요. 아래 모든 메서드는 `self`를 반환해요.

## 매개변수

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | 색상 문자열 / `ManimColor` | `PURE_YELLOW` | **전달할 수 있어요** `"red"`, `"#ff0000"`, `RED`, `ManimColor("#83c167")` |
| `alpha` | 임의 | `None` | `Mobject` 베이스 클래스 시그니처에만 존재해요. `VMobject.set_color`에는 **그런 매개변수가 없어서**, 벡터 객체에 전달하면 즉시 `TypeError`가 발생해요 |
| `family` | `bool` | `True` | `False`는 자신의 속성만 바꾸고 서브모브젝트로 **재귀하지 않아요** |

> **반환값**: self. 기본적으로 모든 서브모브젝트로 재귀하고, `color=`는 `self.color`도 갱신해요(나중에 `to_original_color`가 초기화에 사용해요).

#### 예제: `set_color`의 `family`

큰 파란색 사각형 안에 작은 노란색 사각형(서브모브젝트)이 들어 있어요. 기본적으로 `set_color(ORANGE)`는 서브모브젝트를 포함해 그룹 전체를 바꿔요. `set_color(GREEN, family=False)`는 그룹 자신의 속성만 바꿔요 — 서브모브젝트는 주황색으로 남아요(그룹 자체는 그려지지 않으므로 화면은 변하지 않아요).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   # 파란색 사각형
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   # 작은 노란색 사각형
        g = Group(sq, kid)   # 작은 사각형을 서브모브젝트로 그룹에 넣어요
        self.add(g)   # 씬에 추가해요
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   # 기본 family=True: 서브모브젝트를 포함해 그룹 전체를 바꿔요
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   # family=False: 그룹 자신의 속성만 바꿔요
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   # 서브모브젝트는 주황색으로 남아요: family=False는 아래로 전파되지 않아요
        win.play(Wait(1.6))   # 1.6초 대기해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: “큰 사각형 안에 작은 사각형” 구성에서 첫 번째 `set_color(ORANGE)`은 기본값 `family=True`를 사용해 그룹 전체가 파란색에서 주황색으로 변해요(작은 사각형도요). 두 번째 `set_color(GREEN, family=False)`는 `Group` 자신의 색상 속성만 초록색으로 바꿔요 — 하지만 컨테이너 자체는 그려지지 않으므로 화면의 두 사각형은 움직이지 않고, 콘솔에는 `sq = #FF862F | kid = #FF862F`가 찍혀요. 이는 서브모브젝트가 주황색으로 남았고 `family=False` 변경이 아래로 전파되지 않았음을 증명해요.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> 참고: `alpha` 매개변수는 `Mobject` 베이스 클래스 시그니처에만 존재해요. `VMobject.set_color`에는 **없어요** — 사각형에 `set_color(RED, alpha=0.5)`를 전달하면 즉시 `TypeError`가 발생해요(0.21에서 테스트됨). 불투명도를 바꾸려면 `set_fill(opacity=...)` / `fade_to`를 사용하세요. 컨테이너(`Group`)에 `family=False`를 사용하는 것은 사실상 변화가 없어요 — 바꾼 것은 그리기에 포함되지 않아요.

### set_color_by_gradient / set_submobject_colors_by_gradient / 방사형 그라디언트

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*colors` | 색상들 | — | 선형 그라디언트의 끝 색상이에요. 최소 1개, 보통 2~3개예요 |
| `center` | 점 또는 `None` | `None` | 그라디언트의 중심이에요. `None`이면 자신의 중심을 사용해요(방사형만 해당) |
| `radius` | `float` | `1` | 바깥 색상에 도달하는 거리예요(방사형만 해당) |
| `inner_color` / `outer_color` | 색상들 | `WHITE` / `BLACK` | 방사형 그라디언트의 안쪽/바깥쪽 색상이에요 |

> **반환값**: self. 두 `set_*` 버전 모두 **정점이 있는 자손들**에게 순서나 거리별로 단색을 분배해요 — 색상은 **객체별**이며 단일 도형 내부의 진짜 그라디언트가 아니에요. `set_color_by_gradient`는 내부적으로 `set_submobject_colors_by_gradient`를 호출해요. 방사형 두 메서드도 마찬가지예요.

#### 예제: 선형 및 방사형 그라디언트

작은 도형 네 줄이 각각 하나의 메서드를 보여줘요: 선형 그라디언트(파랑→빨강, 초록→보라)와 방사형 그라디언트(안쪽 흰색/바깥쪽 파랑, 안쪽 노랑/바깥쪽 빨강) — 각 줄은 서브모브젝트의 순서나 중심으로부터의 거리에서 색상을 가져와요.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # 네 개의 사각형이 한 줄로 있어요
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   # 씬에 추가해요
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   # 그룹 전체에 걸친 그라디언트: 네 사각형이 중간 색을 순서대로 가져가요
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # 두 번째 줄
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   # 씬에 추가해요
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   # 서브모브젝트를 하나씩 직접 색칠해요(동등한 구현)
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # 세 번째 줄: 크기가 다른 원들
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   # 씬에 추가해요
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   # 방사형: 중심으로부터의 거리로 색을 가져와요
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # 네 번째 줄
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   # 씬에 추가해요
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   # 위와 동일해요
        win.play(Wait(1.6))   # 1.6초 대기해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 네 줄의 작은 도형이 그라디언트 4종을 보여줘요. 첫 번째 줄의 사각형 네 개는 `set_color_by_gradient(BLUE, RED)`로 왼쪽에서 오른쪽으로 파랑에서 빨강까지 중간 색을 가져가요(측정값 `#58C4DD → #8EA3AF → #C58282 → #FC6255`). 두 번째 줄은 `set_submobject_colors_by_gradient`를 사용해 정확히 같은 결과를 보여줘요 — 전자가 내부적으로 후자를 호출해요. 세 번째 줄의 크기가 다른 원 세 개는 `set_colors_by_radial_gradient`를 사용해 각 서브모브젝트의 **중심으로부터의 거리**에 따라 안쪽 흰색과 바깥쪽 파랑 사이의 색을 가져가요(가운데 원이 가장 희어요). 네 번째 줄은 대응하는 `set_submobject_colors_by_radial_gradient` 버전으로 안쪽 노랑, 바깥쪽 빨강이에요.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> 참고: 이 기능은 **서브모브젝트별**로 단색을 분배해요. 단일 도형 내부의 진짜 그라디언트가 아니에요 — 그룹에 서브모브젝트가 하나뿐이면 단색 하나만 보여요. 도형 하나의 내부에 그라디언트를 만들려면 `set_fill(color1, opacity).set_style(...)`(VMobject의 정점별 색상) 이상의 방법을 쓰거나 텍스처/패턴 채우기로 전환해야 해요. `Mobject` 계층에서는 이런 기능을 제공하지 않아요. `radius` / `center`는 방사형 버전에서만 의미가 있어요.

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | 색상 | — | 대상 색상이에요(`fade_to` 전용) |
| `alpha` | `float` | — | 혼합 비율 0~1이에요(`fade_to` 전용) |
| `darkness` | `float` | `0.5` | 얼마나 어둡게/흐리게 할지예요(`fade` 전용) |
| `family` | `bool` | `True` | 서브모브젝트로 재귀할지 여부예요 |

> **반환값**: self. `fade_to`는 비율 `alpha`만큼 색상을 대상 색상 쪽으로 혼합해요(`alpha=0.7` = 새 색상의 7/10). `fade`의 실제 로직은 `VMobject.fade`에 있어요 — **색상이 아니라 불투명도를 바꿔요** — 벡터 객체에는 동작하지만 순수한 `Mobject`에는 동작하지 않아요.

#### 예제: `fade_to` 혼합과 `fade` 흐리기

파란색 사각형 두 개: 왼쪽의 `fade_to(RED, 0.7)`는 빨강 쪽으로 혼합해요. 오른쪽의 `fade(darkness=0.6)`는 흐리게 해요(`get_color`는 여전히 파랑이에요).

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   # 왼쪽: 색을 혼합해요
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   # 오른쪽: 흐리게 해요
        self.add(f1, f2)   # 씬에 추가해요
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   # 빨강 쪽으로 70% 혼합해요
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   # 벡터 객체를 60% 흐리게 해요
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   # 색을 읽어 확인해요
        win.play(Wait(1.6))   # 1.6초 대기해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 동일한 파란색 사각형 두 개가 각각 한 가지 메서드를 사용해요. 왼쪽의 `fade_to(RED, 0.7)`는 색을 70% 빨강 쪽으로 혼합해 `#CA7F7D`를 출력해요(대략 빨강 7, 파랑 3). 오른쪽의 `fade(darkness=0.6)`는 사각형이 눈에 띄게 흐려지지만 `get_color`는 여전히 **파란색** `#58C4DD`를 읽어요 — `VMobject.fade`가 불투명도 채널만 조정하고 색상 속성은 그대로 두기 때문이에요.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> 참고: `fade_to`는 색상을 바꾸고 `fade`는 불투명도를 바꿔요 — 서로 대칭적이지 않으니 헷갈리지 마세요. 페이드아웃 애니메이션에는 `FadeOut`을 직접 사용하세요. `darkness`가 클수록 더 흐려져요(`1.0` = 완전히 사라짐). 채우기/획 색상 개념이 없는 순수한 `Mobject`에서는 `fade`가 아무 동작도 하지 않아요.

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 참조 객체예요(`match_color` 전용) |

> **반환값**: `get_color`는 `ManimColor`를 반환하고 나머지 둘은 self를 반환해요. `match_color`는 `self.color`와 색상 모두를 참조 객체의 것으로 설정해요(**기존 `self.color`도 덮어써져요**). `to_original_color`는 `self.color`를 전체 패밀리에 다시 내려보내요 — 실제 용도는 `Text` 같은 객체의 **서브모브젝트별** 색상을 지우는 거예요.

#### 예제: 서브모브젝트 색상 읽기, 복사, 지우기

빨간 사각형이 `match_color`로 초록 사각형의 색을 가져와요. 흰색 텍스트는 처음 두 글자만 빨간색이고, `to_original_color()`가 글리프 개별 색을 한 번에 지워줘요.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   # 빨간 사각형
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   # 초록 사각형
        self.add(a, b)   # 씬에 추가해요
        print("a =", a.get_color())   # 현재 색을 읽어요
        win.play(a.animate.match_color(b), run_time=1.2)   # a의 색을 b의 색으로 설정해요
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   # 흰색 텍스트: 글리프를 개별적으로 색칠할 수 있어요
        w[0:2].set_color(RED)   # 처음 두 글자만 빨간색으로 칠해요
        self.add(w)   # 씬에 추가해요
        win.play(FadeIn(w), run_time=0.9)   # 텍스트를 페이드 인해요
        win.play(Wait(1.0))   # 처음 두 글자가 빨간색인지 확인해요
        w.to_original_color()   # 전체를 self.color로 초기화해요: 글리프 개별 색이 지워져요
        print("after reset w =", w.get_color())   # 속성은 검은색을 출력해요 (Text의 color 기본값은 검은색이에요)
        win.play(Wait(1.6))   # 모든 글리프가 복원되었는지 확인해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 윗줄에서 빨간 사각형은 먼저 `get_color()`로 자기 색을 빨강(`#FC6255`)으로 읽고, `match_color(b)` 후에는 초록 사각형(`#83C167`)과 일치해요. 이 단계에서 `a`의 `self.color`도 덮어써져서 나중에 `to_original_color()`를 호출해도 다시 빨강으로 돌아가지 않아요.

아랫줄은 `to_original_color`의 실제 용도를 보여줘요. 흰색 텍스트의 처음 두 글자만 빨간색으로 칠해져 있고(글리프는 자체 색을 가진 서브모브젝트예요), `to_original_color()`가 모든 글리프를 전체 색으로 한 번에 초기화해요 — 화면의 빨간 "co"가 다시 흰색으로 돌아가고 단어 전체가 일관되게 돼요. 콘솔에 출력되는 `self.color`는 `#000000`이에요(`Text`의 `color` 속성 기본값은 검은색이고, 이는 글리프가 흰색으로 그려지는 것과는 다른 문제예요. 글리프의 실제 색은 `Text` 자체의 `font_color`가 관리해요).

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> 참고: `match_color` 후에는 `to_original_color`가 예전 색을 복원해 줄 거라고 기대하지 마세요 — 원본이 덮어써졌으니까요. 복원하려면 먼저 `save_state()`를 사용하세요([복사, 파생, 상태](06-복사-파생-및-상태.md) 참고). `to_original_color`는 "`Text` / `MathTex` 글리프 일부를 색칠했다가 한 번에 되돌리고 싶은" 경우를 위한 거예요.

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | 임의의 숫자예요. 클수록 위에 있어요 |
| `family` | `bool` | `True` | 모든 서브모브젝트를 동시에 설정할지 여부예요 |

> **반환값**: self. **렌더링 순서는 `add` 순서와 무관하게 `z_index`로 결정돼요**(같은 `z_index` 값일 때만 삽입 순서를 따져요). 후자는 `z_index`를 **중심의 z 좌표**로 설정해서 3D 씬에서 멀고 가까운 가림을 처리해요.

#### 예제: `set_z_index`로 겹침 순서 뒤집기

겹쳐진 빨간 사각형과 파란 사각형 두 개: 기본적으로 나중에 추가된 파란색이 위에 있어요. `zA.set_z_index(2)` 후에는 빨간색이 위로 올라서요. 그다음 파란색에 `set_z(3.0)`을 적용하고 `set_z_index_by_z_Point3D()`를 호출하면 z 좌표에서 레벨이 3으로 설정되어 다시 빨간색을 덮어요.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   # 빨간 사각형
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   # 파란 사각형
        self.add(zA, zB)   # 나중에 추가된 파란색이 위에 있어요(같은 레벨이면 삽입 순서를 따라요)
        win.play(Wait(1.0))   # 먼저 기본 겹침 순서를 봐요
        zA.set_z_index(2)   # 빨간 레벨을 2로 설정해요: 즉시 위층으로 올라서요
        win.play(Wait(1.0))   # 빨간색이 파란색을 덮는 걸 보기 위해 잠시 멈춰요
        zB.set_z(3.0)   # 파란색에 z 좌표를 줘요(2D 캔버스에서는 위치 변화 없음)
        zB.set_z_index_by_z_Point3D()   # 파란 레벨 = 중심 z 좌표 = 3: 다시 덮어요
        print("z_index:", zA.z_index, zB.z_index)   #2 3
        win.play(Wait(1.6))   # 파란색이 빨간색을 덮는 걸 보기 위해 잠시 멈춰요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 반투명 사각형 두 개가 어긋나게 겹쳐 있어요. 첫 번째 `Wait`는 기본 규칙을 보여줘요 — 두 `z_index` 모두 0이고, **나중에 추가된 파란색이 위에 있어요**. 그다음 `zA.set_z_index(2)`가 빨간색 레벨을 즉시 2로 올리고, 다음 화면 구간에서는 빨간색이 올라와 파란색을 덮어요. 마지막으로 파란색은 `set_z(3.0)`으로 z 좌표를 받고(2D 캔버스에서는 위치 변화 없음), `set_z_index_by_z_Point3D()`가 `z_index`를 중심 z=3으로 설정해 다시 파란색이 덮어요. 콘솔에는 `z_index: 2 3.0`이 출력돼요.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> 참고:
>
> - `set_z_index`는 레벨을 **즉시** 바꿔요. 전환이 없어요. 점진적인 레벨 변경은 자체 업데이터를 작성하세요.
> - 두 객체가 같은 `z_index`를 가질 때만 `add` 순서가 중요해요. 그래서 "나중에 추가된 것이 위"라는 말은 기본값이 같을 때의 우연일 뿐이에요.
> - `set_z_index_by_z_Point3D`는 3D 씬에서만 의미가 있어요(2D에서는 모든 z가 0이에요).

### add_background_rectangle (그리고 두 재귀 변형)

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | 색상 또는 `None` | `None` | 배경 색상이에요 |
| `opacity` | `float` | `0.75` | 배경 불투명도예요 |
| `**kwargs` | `Any` | — | `BackgroundRectangle`으로 전달돼요(뒤의 두 변형은 이 인자 묶음을 직접 받아요) |

> **반환값**: self. 배경 사각형은 서브모브젝트 목록에 추가되어(아래에 그려져) 복잡한 배경에서 텍스트/도형을 읽기 쉽게 만들어줘요. 세 가지 버전은: 자신을 하나로 받치기 / 각 직접 서브모브젝트를 각자 것으로 받치기 / 정점이 있는 패밀리의 모든 구성원을 각자 것으로 받치기예요.

#### 예제: 텍스트와 도형을 위한 배경

줄무늬 배경 위의 흰색 텍스트: `add_background_rectangle`으로 단어 전체 뒤에 블록 하나를 깔아요. 글자 `A B`는 변형 두 번째로 각자 자기 블록을 받아요. 원 두 개는 변형 세 번째로 각자 자기 블록을 받아요 — 복잡한 배경 위의 모든 요소가 읽기 쉬워요.

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성해요
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   # 색깔 있는 세로 막대 세 개
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   # 흰색 텍스트
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   # 뒤에 반투명 검은 블록을 놓아요
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   # 배경과 텍스트를 함께 페이드 인해요
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   # 각 글자에 자기 블록을 줘요
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   # 정점이 있는 각 구성원에게 자기 블록을 줘요
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   # 두 그룹을 페이드 인해요
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 맨 위 제목이 이 섹션이 세 가지 `add_background_rectangle` 변형에 관한 것임을 알려줍니다; 그다음 빨간색, 파란색, 초록색 세로 막대 세 개를 '복잡한 배경'으로 깔고, 그 위에 흰색 텍스트 `READABLE`을 올려요 — 뒤에 검은 블록(`add_background_rectangle(color=BLACK, opacity=0.95)`)이 있어서 밝은 줄무늬를 지나는 부분도 또렷하게 읽혀요. 가운데 `A B`는 두 번째 변형 `add_background_rectangle_to_submobjects`를 사용해 **각 글자** 뒤에 블록이 있어요. 아래쪽 원 두 개는 세 번째 변형 `add_background_rectangle_to_family_members_with_points`를 사용해 정점이 있는 패밀리의 모든 구성원을 받쳐줘요. 하단의 세 줄 캡션(`1.` / `2.` / `3.`)이 각 호출을 해당 객체에 대응시키며, 배경의 역할은 복잡한 배경 위에서 전경을 돋보이게 하는 것입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> 참고: 배경 사각형은 **객체의 서브모브젝트**라서 함께 움직이고 크기가 조절돼요. 전체 `Text`를 받치면 사각형이 **모든 글리프**를 감싸요. 일부 색칠된 글자만 받치려면 글리프를 슬라이스하고 두 번째 변형을 사용하세요. `opacity` 기본값은 0.75인데, 단색 배경에서는 너무 어둡게 보일 수 있으니 필요에 따라 낮추세요.

---

관련: [구성과 컨테이너](01-구성-컨테이너-추가-제거.md) | [animate 문법](07-animate-구문.md)