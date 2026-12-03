# Grow: GrowArrow / SpinInFromNothing

Grow 계열의 두 가지 특화: `GrowArrow`는 화살표를 시작점에서 끝점 방향으로 키우고, `SpinInFromNothing`은 객체를 회전시키며 키웁니다.

## 매개변수

### `GrowArrow`

```python
GrowArrow(arrow, point_color=None, **kwargs)
```

화살표는 **시작점에서 끝점 방향으로 자랍니다**; 이것이 화살표와 벡터를 등장시키는 표준 방법입니다. 시작 상태는 `scale(0)`과 `move_to(arrow.get_start)`를 수행하며, 이는 렌더러의 `_grow_scale` / `_grow_point` 채널을 통해 처리되어 팁이 항상 목표 방향으로 자라납니다. `GrowArrow(Animation)`을 상속받습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `arrow` | `Arrow` | — (필수) | 나타나는 화살표 객체 |
| `point_color` | `ParsableManimColor \| None` | `None` | 시작 색상; `None`은 객체 자체의 색상을 유지합니다. **어떤 색상이든 허용**합니다 |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수 (`run_time=1.0`, `rate_func` 등). `Transform` 하위 클래스가 아니므로 `path_arc`/`path_func`는 무시되고 아무 동작도 하지 않습니다 |

> **반환값**: `GrowArrow` 인스턴스.

### `SpinInFromNothing`

```python
SpinInFromNothing(mobject, angle=PI / 2, point_color=None, **kwargs)
```

**중심에서 회전하며 자랍니다**: RTM 구현은 `_grow_rot = angle * alpha`를 렌더러에 기록하며 경로 함수를 거치지 않습니다. `angle`은 성장 중 추가로 회전하는 총량입니다 (`2*PI` = 한 바퀴). `SpinInFromNothing(GrowFromCenter) ← GrowArrow(Animation)`을 상속받습니다 (RTM 네이티브 체인).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 나타나는 객체 |
| `angle` | `float` | `PI / 2` | 성장 중 추가 회전 총량. **어떤 라디안 값이든 허용**합니다 (`2*PI`는 한 바퀴, `PI/2`는 90°만) |
| `point_color` | `ParsableManimColor \| None` | `None` | 시작 색상; `None`은 객체 자체의 색상을 유지합니다 |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수. RTM 네이티브 버전에는 **`path_func` 매개변수가 전혀 없습니다** (회전은 경로 보간이 아닌 `_grow_rot` 채널로 수행되므로, `path_func=`을 넘겨도 `**kwargs`에 의해 무시되고 아무 동작도 하지 않습니다) |

> **반환값**: `SpinInFromNothing` 인스턴스.

#### 예제: 시작점에서 자라는 화살표 / 두 각도에서의 회전 등장

`GrowArrow` (`point_color=RED`, 화살표가 시작점에서 끝점 방향으로 자람) 및 `SpinInFromNothing` (`angle=2*PI` 추가 완전 한 바퀴 + `point_color=BLUE`, 기본값 `angle=PI/2`에서의 작은 회전과 대조).

```python
import os
from real_time_manim import (
    BLUE,
    GOLD,
    GREY_B,
    PURPLE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    PI,
    Arrow,
    Circle,
    Scene,
    Star,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    GrowArrow,
    SpinInFromNothing,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01b_Arrows_and_Spin_In(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self

        title = Text("Grow: GrowArrow / SpinInFromNothing", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title, run_time=0.8), run_time=0.8)

        # --- 1. GrowArrow: 화살표가 시작점에서 끝점 방향으로 자람 ---
        l1 = Text("GrowArrow(arrow, point_color=RED, run_time=1.7)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        arr = Arrow(ORIGIN + LEFT * 3.2 + DOWN * 1.0, ORIGIN + RIGHT * 1.2 + DOWN * 1.0,
                    buff=0, color=GOLD, stroke_width=6).next_to(l1, DOWN, buff=0.9).shift(LEFT * 1.0)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(
            GrowArrow(arr,                          # 매개변수 arrow
                      point_color=RED,              # 매개변수 point_color=RED (시작 부분은 붉은빛, 자라면서 금색으로 돌아감)
                      run_time=1.7),                # 매개변수 **kwargs(run_time)
            run_time=1.7,
        )
        win.play(FadeOut(VGroup(l1, arr)), run_time=0.5)

        # --- 2. SpinInFromNothing: 회전하며 자람 (angle 기본값 아님: 추가 완전 한 바퀴) ---
        l2 = Text("SpinInFromNothing(mobject, angle=2*PI, point_color=BLUE)",
                  font_size=32, color=GREY_B).next_to(title, DOWN, buff=0.5)
        star = Star(n=5, outer_radius=1.0, color=PURPLE).next_to(l2, DOWN, buff=0.8).shift(LEFT * 2.2)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # 매개변수 mobject
                star,
                angle=2 * PI,                       # 매개변수 angle=2*PI (성장 중 추가 완전 한 바퀴)
                point_color=BLUE,                   # 매개변수 point_color=BLUE
                run_time=1.9),                      # 매개변수 **kwargs(run_time)
            run_time=1.9,
        )
        # 대조: 기본 각도 PI/2에서의 작은 회전
        l3 = Text("SpinInFromNothing(mobject, angle=PI/2)   # default angle for comparison",
                  font_size=32, color=GREY_B).next_to(l2, DOWN, buff=1.9).shift(RIGHT * 2.4)
        ci = Circle(radius=0.6, color=GREY_B).next_to(l3, DOWN, buff=0.6)
        win.play(FadeIn(VGroup(l3, ci), shift=DOWN), run_time=0.4)
        win.play(
            SpinInFromNothing(                      # 매개변수 mobject
                ci,
                angle=PI / 2,                       # 매개변수 angle=PI/2 (= 기본값, 90°만)
                run_time=1.5),                      # 매개변수 **kwargs(run_time)
            run_time=1.5,
        )

        win.play(Wait(0.5))
        win.play(FadeOut(VGroup(title, star, l3, ci)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01b_Arrows_and_Spin_In,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Arrows-and-Spin-In.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 세 부분이 순서대로 진행됩니다.

- (1) `GrowArrow(arr, point_color=RED, run_time=1.7)`는 금색 화살표를 왼쪽 시작점에서 오른쪽 끝점 방향으로 자라게 하며, 시작 부분에 붉은빛을 더합니다.
- (2) `SpinInFromNothing(star, angle=2*PI, point_color=BLUE, run_time=1.9)`는 보라색 별이 완전한 추가 한 바퀴를 돌며 자라나게 하고, 시작은 푸른빛을 띱니다.
- (3) 대조군 `SpinInFromNothing(ci, angle=PI/2, run_time=1.5)`는 기본 각도를 사용하여 90°만 회전합니다; 회전 수의 차이가 한눈에 보입니다.

<video src="../../../en_US/03-Animations/Growth/assets/RTM output/01b-Arrows-and-Spin-In.mp4" controls width="560"></video>

> 참고:
>
> - `angle`은 "성장하는 동안 얼마나 회전하는가"에만 영향을 미치며 최종 자세에는 영향을 주지 않습니다 (끝 상태는 항상 객체 자체의 각도입니다).
> - **등장 경로**를 커스터마이즈하려면 (곡선을 따라 날아오는 등), RTM 자체의 `SpinInFromNothing` / `GrowArrow`에는 **`path_func`가 없습니다** (`Transform` 하위 클래스가 아니므로 무시됩니다); 대신 `Transform(path_func=...)` 또는 `MoveAlongPath`를 사용하세요.

시연되지 않은 내용:

- `point_color=None`: 별도 클립 없음 (기본값 = 객체 자체의 색상 유지).
- 커스텀 `path_func` 경로: RTM 자체의 `SpinInFromNothing`에는 **그런 매개변수가 없습니다** (회전은 경로 보간이 아닌 `_grow_rot`으로 수행되므로 전달해도 아무 효과 없음); CE 버전만 `spiral_path(angle)`을 사용하여 `path_func`를 차지합니다.

샘플 docstring의 이전 문구는 CE 라인을 따릅니다; 이 페이지의 매개변수 표가 우선합니다.

---

관련: [Grow: Grow 계열 (한 점 / 중심 / 모서리에서)](01-Grow-Grow-계열-한-점-중심-모서리에서.md) · [Indicate와 Flash (Indicate, Flash, Blink)](../강조와-하이라이트/01-Indicate와-Flash-Indicate-Flash-Blink.md) · [Transform Core](../변환/01-Transform-Core-Turn-A-into-B.md)
