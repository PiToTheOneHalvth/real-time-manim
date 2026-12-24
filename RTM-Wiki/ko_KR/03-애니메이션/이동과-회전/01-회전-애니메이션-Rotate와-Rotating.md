# 회전 애니메이션: Rotate와 Rotating

매뉴얼의 "7.1 Rotation"에는 두 가지 클래스가 있습니다: `Rotate`는 객체를 `angle`만큼 **한 번에** 회전시키고(RTM 네이티브 버전은 명시적 피벗 또는 비-z 축이 주어지면 실제 프레임별 회전을 베이크합니다), `Rotating`은 "실제로 프레임마다 회전하는" 연속적인 회전입니다.

두 클래스 모두 렌더링 가능함이 검증되었으며(`Rotate`/`Rotating`은 RTM 네이티브 구현을 통과합니다), 세 예제는 각각 자체 클립을 가지고 있습니다.

## 매개변수

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

`Rotate(Animation)`을 상속받습니다(RTM 네이티브 구현, `real_time_manim/animations/rotate.py`; **`Transform` 하위 클래스가 아닙니다**). 객체를 `angle` 라디안만큼 **한 번에** 회전시킵니다(기본값 `PI`).

RTM은 **프레임별 베이킹**을 사용합니다 — 명시적 `about_point`/`about_edge`(또는 비-z 축)가 주어지면 각 프레임은 포인트 집합의 실제 회전 / 피벗 주위의 궤도를 적용하고 최종 상태는 CE와 포인트 단위로 일치합니다; 객체 자신의 중심을 기준으로 축이 z와 평행하게 회전하는 경우에만 렌더러의 스칼라 드로잉 채널(가장 저렴함)로 폴백합니다.

`about_point`가 주어지지 않으면 객체의 중심이 사용됩니다; `about_edge`는 경계 상자의 가장자리를 회전 중심으로 사용할 수 있게 합니다(예: `about_edge=UP`).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 회전되는 객체 |
| `angle` | `float` | `PI` | 회전 각도(라디안). `PI`, `2*PI/3`, `90 * DEGREES`와 같은 라디안 값을 **받아들입니다** |
| `axis` | `Vector3DLike` | `OUT` | 회전 축(2D에서는 z축입니다). 이미 배선됨(2026-10-16 완료, 테스트 `tests/test_gap_transform_motion.py`): 축이 ±z와 평행하면 스칼라 드로잉 채널을 사용하고 축의 부호에 따라 각도를 반전시킵니다(`axis=IN`은 반대 방향으로 회전하며, 이전에는 아무 효과도 없었습니다); 다른 축은 프레임별 3D Rodrigues 회전을 수행합니다(2D 씬에서는 원근 압축으로 나타나고, 3D 씬에서는 전체 회전으로 나타납니다). **사용 참고**: `axis`는 근본적으로 3D 매개변수이므로 2D에서 변경해도 일반적으로 눈에 띄는 효과가 없습니다(z와 평행하면 거울/반전과 동일합니다) |
| `about_point` | `Point3DLike \| None` | `None` | 회전 중심; `None`은 `mobject.get_center()`를 사용합니다; 좌표 점을 **받아들입니다** |
| `about_edge` | `Vector3DLike \| None` | `None` | `about_point`가 `None`이면 경계 상자 가장자리가 중심을 대체할 수 있습니다(예: `UP`). 이미 배선됨(2026-10-16 완료): 우선순위 `about_point` > `about_edge`(`get_critical_point(about_edge)`를 취함) > 둘 다 주어지지 않으면 기본 자체 중심이 유지됩니다 |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수(`run_time`, `rate_func` 등). RTM 네이티브 `Rotate`는 `Transform` 하위 클래스가 아니므로 `Rotate`에서 `path_arc`/`path_func` 두 kwargs는 여전히 무시됩니다 — 호 경로를 사용하려면 `Transform`을 거쳐야 합니다([Transform Core](../변환/01-Transform-Core-Turn-A-into-B.md) 참조) |

> **반환값**: `Animation` (`play`에 전달하여 재생합니다).

#### 예제: 주황색 고정점을 중심으로 120° 회전

주황색 점이 회전 중심입니다; 파란 사각형이 그 주위를 120° 궤도로 회전합니다; `rate_func=smooth`는 부드럽게 가속/감속합니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 작성합니다

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # 회전 중심
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # 파란 사각형
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # 라벨과 도형을 페이드 인합니다
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # 매개변수 "angle / about_point"
                        run_time=2.5, rate_func=smooth))                        # 매개변수 "run_time / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: RTM 네이티브 `Rotate`는 명시적 `about_point`가 주어지면 **프레임마다 실제 회전을 베이크합니다** — 파란 사각형의 모든 점이 주황색 점 주위를 120° 궤도로 회전합니다; `about_point`가 주어지지 않을 때만 객체 자신의 중심을 기준으로 회전하는 것으로 폴백합니다.

120° 회전은 1.6초가 걸리며, `rate_func=smooth`는 부드럽게 가속/감속합니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> 참고:
>
> - `Rotate`은 **보간된 최종 상태**로 회전합니다; 하지만 RTM 네이티브 버전은 (샘플처럼) 명시적 `about_point`/`about_edge`가 주어지면 **프레임마다 실제 회전/궤도를 베이크하므로** 최종 상태가 CE와 포인트 단위로 일치합니다. 객체 자신의 중심을 기준으로 축이 z와 평행하게 회전할 때만 렌더러의 스칼라 채널을 사용합니다.
> - `axis`/`about_edge`는 RTM 측에서 이미 배선되었습니다(매개변수 표에 표시됨, 테스트 `tests/test_gap_transform_motion.py`). 2D에서 `axis`는 ±z와 평행할 때만 눈에 띄는 효과가 있습니다(`axis=IN`은 반대 방향으로 회전합니다); "매 프레임 실제로 회전"하는 연속 회전은 아래의 두 `Rotating` 예제를 참조하세요.

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

`Rotating(Animation)`을 상속받습니다(`Rotate`나 `Transform`의 하위 클래스가 **아닙니다**), `real_time_manim/animations/rotating.py`에서. **연속 회전** 애니메이션입니다: 매 프레임 객체를 시작 상태로 재설정한 후 `rate_func(alpha)*angle`만큼 회전시킵니다(명시적 `about_point`/`about_edge` 또는 비-z 축이 있으면 실제 3D / 피벗 중심 회전을 프레임별로 베이크합니다).

따라서 "실제로 회전"하며 보간으로 인한 왜곡이 없습니다. 기본적으로 5초 동안 일정한 속도로 한 바퀴를 회전하며, 기어, 시계 바늘, 3D 객체에 적합합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 회전되는 객체 |
| `angle` | `float` | `TAU` | 총 회전 각도(라디안). `TAU`, `180 * DEGREES`, `PI` 등을 **받아들입니다** |
| `axis` | `Vector3DLike \| None` | **`None`** | RTM 네이티브 시그니처의 기본값은 **`None`**입니다(의미상 `OUT`과 동일: `_is_3d_axis()`는 `None`을 비-3D 축으로 취급하고, `interpolate`는 이를 `OUT`으로 처리합니다); **ManimCE 시그니처의 기본값은 `OUT`으로 표기됩니다** — 둘은 동일하게 동작하며, 기본값 표기만 다릅니다. **받아들입니다** `OUT`(정방향) 및 `IN`(2D 프레임에서 역방향 회전) |
| `about_point` | `Point3DLike \| None` | `None` | 회전 중심; `None`은 객체의 중심을 사용합니다. 명시적 값을 전달하면 프레임별 실제 궤도를 베이크합니다 |
| `about_edge` | `Vector3DLike \| None` | `None` | `about_point`가 `None`이면 경계 상자 가장자리가 피벗 역할을 합니다(예: `UP` = 상단 가장자리를 경첩으로) |
| `run_time` | `float` | `5` | 총 지속 시간(초) |
| `rate_func` | `Callable` | `linear` | 진행 함수. `linear`(일정 속도), `rush_into`, `smooth` 등을 **받아들입니다** |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수. `Transform` 하위 클래스가 아니므로 `path_arc`/`path_func`는 무시되며 아무 효과도 없습니다 |

> **반환값**: `Animation` (`play`에 전달하여 재생합니다).

#### 예제: axis=IN이 2D 프레임에서 회전 방향을 반전시킵니다

금색 화살표가 `Rotating`으로 180° 연속 회전하며, `axis=IN`이 2D 프레임에서 회전 방향을 반전시킵니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 작성합니다

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # 금색 화살표
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # 라벨과 화살표를 페이드 인합니다
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # 매개변수 "angle / axis=IN" (2D 프레임에서 역방향 회전)
                          run_time=2.3, rate_func=linear))       # 매개변수 "run_time / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `Rotating`은 매 프레임 객체를 시작 상태로 재설정한 후 `rate_func(alpha)*angle`만큼 회전시키므로 "실제로 회전"하며 보간으로 인한 왜곡이 없습니다; `linear`는 일정 속도입니다. 동일한 `angle=180*DEGREES`로 기본 `OUT`에서 `IN`으로 `axis`를 전환하면 2D 프레임에서 회전 방향이 반전됩니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### 예제: about_edge가 상단 가장자리를 경첩으로 90° 뒤집습니다

청록색 삼각형이 상단 가장자리를 경첩으로 90° 뒤집습니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 작성합니다

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # 청록색 삼각형
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # 라벨과 삼각형을 페이드 인합니다
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # 매개변수 "about_edge=UP" (상단 가장자리를 경첩으로)
                          run_time=2.5, rate_func=rush_into))       # 매개변수 "run_time / rate_func"
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지합니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `about_point`가 주어지지 않은 상태에서 `about_edge=UP`은 경계 상자의 상단 가장자리를 피벗으로 사용합니다 — 삼각형이 상단 가장자리에 매달린 경첩처럼 넘어갑니다; `rate_func=rush_into`는 처음에는 느리고 나중에 빨라져 깔끔하게 끝납니다.

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

시연되지 않음: `Rotate`의 `axis` / `about_edge` — 이미 배선됨(2026-10-16 완료, 테스트 `tests/test_gap_transform_motion.py`가 `axis=IN` 역방향 회전, `about_edge` 피벗 우선순위, 비-z 3D Rodrigues 경로를 다룹니다), 하지만 이 페이지에는 아직 전용 클립이 없습니다. `Rotating`의 동일한 이름의 매개변수는 위의 두 예제에서 시연됩니다.

---

참고: [경로 따라가기와 호모토피](02-경로-따라-이동과-호모토피-MoveAlongPath-Homotopy.md) · [대기, 속도 및 속도](../대기와-속도/01-대기-속도-및-배속-Wait-ChangeSpeed-Animation.md) · [크기 조정, 회전 및 늘이기(Mobject 메서드)](../../02-Mobject/04-확대-축소-회전-늘이기.md)