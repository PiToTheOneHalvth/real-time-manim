# Grow: Grow 계열 (한 점 / 중심 / 모서리에서)

RTM 네이티브 구현에서 전체 계열은 `GrowFromPoint(GrowArrow) ← GrowArrow(Animation)`을 상속하며, 하나의 공통된 의미를 가집니다: **주어진 점에서 크기 0에서 성장**, 선택적으로 시작 색상을 `point_color`로 설정합니다. 세 멤버는 "어디서 성장하는가"만 다릅니다: 주어진 점, 객체 자신의 중심, 또는 경계 상자의 한 모서리.

## 매개변수

### `GrowFromPoint`

```python
GrowFromPoint(mobject, point, point_color=None, **kwargs)
```

객체가 **주어진 점**에서 전체 크기로 확대되며 나타납니다(시작 상태는 객체에 `scale(0)`을 적용하고 `move_to(point)`를 수행합니다). 이것은 이 계열의 일반적인 형태이며, `point`는 좌표 또는 mobject일 수 있습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 나타날 객체 |
| `point` | `Point3DLike` | — (필수) | 성장 기준점. **좌표 배열**(예: `ORIGIN`) 또는 mobject(그 중심이 사용됨)를 **허용** |
| `point_color` | `ParsableManimColor \| None` | `None` | 시작 색상; `None`이면 객체 자신의 색상을 유지합니다(전달하지 않는 것과 동일). 모든 색상을 **허용** |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수(`run_time=1.0`, `rate_func` 등). RTM 네이티브 Grow 계열은 **`Transform` 하위 클래스가 아닙니다**: 전달된 `path_arc` / `path_func`는 `**kwargs`에 흡수되어 **아무 동작도 하지 않습니다** — 등장 경로를 커스터마이즈하려면 `Transform` 또는 `MoveAlongPath`를 사용하세요(관련: [Transform Core](../변환/01-Transform-Core-Turn-A-into-B.md)) |

> **반환**: `GrowFromPoint` 인스턴스.

### `GrowFromCenter`

```python
GrowFromCenter(mobject, point_color=None, **kwargs)
```

객체의 **자기 중심**에서 성장합니다. 가장 자주 사용되는 등장 애니메이션 중 하나입니다(`FadeIn`보다 더 단단하게 읽힙니다). `point`는 중심에서 자동으로 제공됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 나타날 객체 |
| `point_color` | `ParsableManimColor \| None` | `None` | 시작 색상; `None`이면 객체 자신의 색상을 유지합니다 |
| `**kwargs` | `Any` | — | `GrowFromPoint`와 동일(`point`는 중심에서 자동으로 제공됩니다) |

> **반환**: `GrowFromCenter` 인스턴스.

### `GrowFromEdge`

```python
GrowFromEdge(mobject, edge, point_color=None, **kwargs)
```

객체의 경계 상자 **한 모서리**(`edge` 방향의 임계점)에서 시작하여 성장합니다. 막대 그래프와 모서리에서 펼쳐지는 라벨에 좋습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 나타날 객체 |
| `edge` | `Vector3DLike` | — (필수) | 성장할 모서리 방향. `DOWN`/`RIGHT`/`UR` 같은 방향 벡터를 **허용** |
| `point_color` | `ParsableManimColor \| None` | `None` | 시작 색상; `None`이면 객체 자신의 색상을 유지합니다 |
| `**kwargs` | `Any` | — | `GrowFromPoint`와 동일 |

> **반환**: `GrowFromEdge` 인스턴스.

#### 예제: 세 가지 성장 기준점, Point / Center / Edge

`GrowFromPoint`(두 기준점: 좌표 `point=ORIGIN`과 `point=다른 mobject` / `point_color=RED`와 `BLUE`), `GrowFromCenter`(`point_color=GREEN`), `GrowFromEdge`(`edge=RIGHT` / `point_color=ORANGE`).

```python
import os
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    GrowFromEdge,
    GrowFromPoint,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_The_Grow_Family(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow family: Point / Center / Edge", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowFromPoint: 주어진 점에서 성장(point는 좌표 또는 mobject일 수 있음) ---
        l1 = Text("GrowFromPoint(mobject, point, point_color, run_time=1.3)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.4, color=BLUE).next_to(l1, DOWN, buff=0.7).shift(LEFT * 2.6)
        anchor = Dot(radius=0.1, color=GREY_B).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 1.4)
        tri = Triangle(color=RED).scale(0.8).next_to(l1, DOWN, buff=0.7).shift(RIGHT * 3.4)
        win.play(FadeIn(VGroup(l1, anchor), shift=DOWN), run_time=0.4)
        win.play(
            GrowFromPoint(                          # 매개변수 mobject=sq
                sq,
                ORIGIN,                              # 매개변수 point=ORIGIN (기준점으로서의 좌표)
                point_color=RED,                     # 매개변수 point_color=RED (기준점이 빨간색)
                run_time=1.3,                        # 매개변수 **kwargs(run_time)
            ),
            run_time=1.3,
        )
        win.play(
            GrowFromPoint(                          # 매개변수 mobject=tri
                tri,
                anchor,                              # 매개변수 point=다른 mobject (그 중심이 사용됨)
                point_color=BLUE,                    # 매개변수 point_color=BLUE
                run_time=1.3,                        # 매개변수 **kwargs(run_time)
            ),
            run_time=1.3,
        )
        win.play(FadeOut(VGroup(l1, sq, anchor, tri)), run_time=0.5)

        # --- 2. GrowFromCenter: 객체 자신의 중심에서 성장 ---
        l2 = Text("GrowFromCenter(mobject, point_color=GREEN, run_time=1.3)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        ci = Circle(radius=0.85, color=GREEN).next_to(l2, DOWN, buff=0.7)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            GrowFromCenter(                         # 매개변수 mobject
                ci,                                 # (point는 자신의 중심에서 자동으로 제공됨)
                point_color=GREEN,                  # 매개변수 point_color=GREEN
                run_time=1.3,                       # 매개변수 **kwargs(run_time)
            ),
            run_time=1.3,
        )
        win.play(FadeOut(VGroup(l2, ci)), run_time=0.5)

        # --- 3. GrowFromEdge: 경계 상자의 한 모서리에서 성장 ---
        l3 = Text("GrowFromEdge(mobject, edge=RIGHT, point_color=ORANGE)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        rect = (Rectangle(width=3.4, height=1.1, color=ORANGE)
                .next_to(l3, DOWN, buff=0.8))
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(
            GrowFromEdge(                           # 매개변수 mobject
                rect,
                RIGHT,                              # 매개변수 edge=RIGHT (오른쪽 모서리에서 성장)
                point_color=ORANGE,                 # 매개변수 point_color=ORANGE
                run_time=1.3,                       # 매개변수 **kwargs(run_time)
            ),
            run_time=1.3,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(l3, rect)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_The_Grow_Family,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-The-Grow-Family.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 세 구획이 차례로 진행됩니다.

- (1) `GrowFromPoint(sq, ORIGIN, point_color=RED, run_time=1.3)`는 파란 정사각형을 프레임 중앙(기준점으로서의 좌표)에서 빨간 그라데이션과 함께 성장시킵니다. 그런 다음 `GrowFromPoint(tri, anchor, point_color=BLUE, run_time=1.3)`는 빨간 삼각형을 회색 점 `anchor`(기준점으로서의 mobject, 그 중심이 사용됨)에서 성장시킵니다.
- (2) `GrowFromCenter(ci, point_color=GREEN, run_time=1.3)`는 초록 원을 자신의 중심에서 성장시킵니다.
- (3) `GrowFromEdge(rect, RIGHT, point_color=ORANGE, run_time=1.3)`는 주황 막대를 경계 상자의 오른쪽 모서리에서 성장시킵니다.

구획 사이에는 라벨과 객체가 함께 페이드 아웃되어 프레임을 깨끗하게 유지합니다.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01-The-Grow-Family.mp4" controls width="560"></video>

> 참고:
>
> - `point_color=None`(기본값)은 전달하지 않는 것과 정확히 같으며, 둘 다 객체 자신의 색상을 유지합니다. "기준점을 다시 칠하는" 효과를 원한다면 명시적인 색상을 지정하세요.
> - `point`가 mobject인 경우 그 **중심**이 사용되므로, 아직 배치되지 않은 mobject를 전달하지 마세요.

---

관련: [Arrows and Spin-In Growth](01b-Grow-GrowArrow-SpinInFromNothing.md) · [Indicate와 Flash (Indicate, Flash, Blink)](../강조와-하이라이트/01-Indicate와-Flash-Indicate-Flash-Blink.md) · [Transform Core](../변환/01-Transform-Core-Turn-A-into-B.md)
