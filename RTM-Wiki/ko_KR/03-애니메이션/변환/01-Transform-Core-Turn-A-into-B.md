# Transform Core: Turn A into B

하나의 객체를 다른 객체로 보간하는 세 가지 핵심 방법이 있습니다:

- 전체 객체 모프 `Transform`
- 인계 방식 `ReplacementTransform`
- "대상을 먼저 변경한 후 재생"하는 `MoveToTarget`

대상을 직접 작성하지 않는 방법은 [메서드 및 함수 기반 변환](02-메서드-및-함수-기반-변환.md)을 참고하세요.

## 매개변수

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

`mobject`의 점 집합을 `target_mobject`로 **보간**합니다(필요 시 점 개수/서브모브젝트 자동 패딩). 완료되면 `mobject`는 씬에 남아 있으며 이미 대상처럼 보입니다. 기본적으로 `target_mobject`는 씬에 추가되지 않습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 모프될 소스 객체(제자리에서 변경됨) |
| `target_mobject` | `Mobject` | — (**필수, 기본값 없음**) | 모프 대상. RTM 자체 `Transform`은 **반드시 명시적으로 전달**해야 합니다(`=None` 기본값이 없음) |
| `path_func` | `Callable \| None` | `None` | 사용자 정의 경로 함수 `(start_pts, end_pts, alpha) -> pts`, `manim.utils.paths` 참조 |
| `path_arc` | `float` | `0` | 호 각도(라디안); `>0`이면 반시계 방향 |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | 호 회전 축(3D에서 사용); `None`이면 내부적으로 `[0,0,1]`로 처리 |
| `path_arc_centers` | `Point3DLike \| None` | `None` | 호 중심; 주어지고 `path_func`가 없으면 `path_along_circles` 경로가 자동 생성됨 |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`: 완료 시 `mobject`를 `target_mobject`로 교체(대상이 씬에 남음) |
| `**kwargs` | … | — | 공통 `Animation` 매개변수(`run_time`, `rate_func` 등) |

> **반환값**: `Transform` 인스턴스(`Transform(Animation)`의 하위 클래스).

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

`Transform`과 동일한 모프이지만 `replace_mobject_with_target_in_scene`이 `True`로 고정됩니다: **완료되면 소스 객체가 사라지고 대상이 씬을 넘겨받습니다**. 수식 유도/개념 교체에 첫 번째 선택입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 모프 소스 객체 |
| `target_mobject` | `Mobject` | — (필수) | 모프 대상; 완료 시 씬에 남음 |
| `**kwargs` | … | — | 모두 `Transform`으로 전달됩니다(`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — 명시적으로 전달하면 기본 `True`를 재정의 — 그리고 공통 `Animation` 매개변수) |

> **반환값**: `ReplacementTransform` 인스턴스(`ReplacementTransform(Transform)`의 하위 클래스).

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

`mobject`를 `mobject.target`으로 모프합니다 — `generate_target` 후 수동으로 수정한 복사본; `.animate` 문법은 이를 위한 설탕입니다.

**두 버전 모두 `target`이 없으면 실패하지만, 실패 방식이 다릅니다**:

- ManimCE 버전은 생성 시 `ValueError`를 발생시킵니다.
- RTM 자체 버전은 `hasattr(mobject, "target")`을 테스트하며, `Mobject`는 **값이 `None`인 `.target` 속성을 기본으로 가집니다**. `generate_target`을 호출하지 않았다면 `None`을 읽어오므로 생성 시에는 오류가 발생하지 않지만, `begin`에서 `AttributeError: 'NoneType' object has no attribute 'copy'`가 발생합니다.

**재생 전에 `generate_target`을 호출**하면 두 버전 모두 안정적입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 먼저 `generate_target()`을 호출하고 `mobject.target`을 설정해야 함 |
| `**kwargs` | … | — | 공통 `Transform` / `Animation` 매개변수 전달 |

> **반환값**: `MoveToTarget` 인스턴스(`MoveToTarget(Transform)`의 하위 클래스).

## 예제

#### 예제: Transform / ReplacementTransform / MoveToTarget

페이지별 예제 (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): `Transform`의 `path_arc` 호 경로와 사용자 정의 `path_func`, `ReplacementTransform`의 "소스 사라지고 대상이 넘겨받기", 그리고 `MoveToTarget` `generate_target()` 흐름에 대해 각각 한 세그먼트씩 있습니다. 소스와 대상은 모양/위치/색상이 다르므로 각 단계에서 정확히 무엇이 변하는지 볼 수 있습니다.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    # 사용자 정의 path_func: (start_pts, end_pts, alpha) -> pts; 보간 중 점들이 위로 호를 그리며 이동합니다.
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform: every documented parameter passed explicitly; source and target differ in shape / position / colour ---
        # --- 1. Transform: 모든 문서화된 매개변수를 명시적으로 전달; 소스와 대상은 모양/위치/색상이 다릅니다 ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # point-set interpolation plus an arc path
            # 점 집합 보간 + 호 경로
            Transform(sq, circ,                                     # params mobject / target_mobject ✓
                      # 매개변수 mobject / target_mobject ✓
                      path_func=None,                               # param path_func=None ✓ (the next step swaps in a custom function)
                      # 매개변수 path_func=None ✓ (다음 단계에서 사용자 정의 함수로 교체)
                      path_arc=PI / 2,                              # param path_arc ✓ (non-default 0: follows a 90° arc)
                      # 매개변수 path_arc ✓ (기본값 0이 아닌 값: 90° 호를 따름)
                      path_arc_axis=OUT,                            # param path_arc_axis ✓ (always the z-axis in 2D)
                      # 매개변수 path_arc_axis ✓ (2D에서는 항상 z축)
                      path_arc_centers=None,                        # param path_arc_centers ✓ (see "Not demonstrated")
                      # 매개변수 path_arc_centers ✓ ("시연되지 않음" 참조)
                      replace_mobject_with_target_in_scene=False,   # param ✓ (default; when done the source stays in the scene)
                      # 매개변수 ✓ (기본값; 완료 시 소스가 씬에 남음)
                      run_time=2.4),                                # param run_time / **kwargs ✓
                      # 매개변수 run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. Transform's path_func: a custom interpolation path ---
        # --- 2. Transform의 path_func: 사용자 정의 보간 경로 ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # the interpolated points arc up along the custom path, then come back down
            # 보간된 점들이 사용자 정의 경로를 따라 위로 호를 그린 후 다시 내려옵니다
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform: when done the source disappears and the target takes over the scene ---
        # --- 3. ReplacementTransform: 완료 시 소스가 사라지고 대상이 씬을 넘겨받습니다 ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # put the source object into the scene first
        # 소스 객체를 먼저 씬에 추가합니다
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget: call generate_target() to set up .target first, then play ---
        # --- 4. MoveToTarget: 먼저 generate_target()을 호출하여 .target을 설정한 후 재생합니다 ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # param mobject.target ✓ (set up the target state first)
        # 매개변수 mobject.target ✓ (대상 상태를 먼저 설정합니다)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # param win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
        # 매개변수 win.close()
```

이 코드가 하는 일: 네 개의 세그먼트입니다.

- 첫 번째 세그먼트는 파란색 사각형을 90° 호를 따라 녹색 원으로 모프합니다(`path_arc=PI/2`; 모양/위치/색상이 모두 변경되며, 완료 시 사각형은 원 모양 그대로 제자리에 남습니다).
- 두 번째 세그먼트는 사용자 정의 `path_func=arc_up`으로 교체합니다: 사각형이 삼각형으로 변할 때 보간된 모든 점들이 위로 호를 그린 후 다시 내려옵니다.
- 세 번째 세그먼트는 `ReplacementTransform`을 사용하여 왼쪽의 `left` 텍스트를 오른쪽의 `right` 텍스트로 변환합니다 — 소스는 단순히 사라지고 대상이 넘겨받습니다.
- 네 번째 세그먼트는 `generate_target()`을 호출하여 대상 상태(오른쪽으로 3단위 이동, 1.6배 확대, 녹색 채우기)를 설정한 후 `MoveToTarget`을 한 번에 재생합니다.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> 참고: 예제에서 `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write`는 `real_time_manim.vulkan_bind`에서 가져옵니다 — RTM에는 이 핵심 변환 그룹의 자체 구현이 있습니다. `FadeIn` / `FadeOut` / `Create`와 `Wait`(RTM 버전)도 `vulkan_bind`에서 가져오며, 일반 애니메이션 클래스는 `real_time_manim`에서 가져옵니다.
>
> - `Transform`이 완료되면 소스 객체는 여전히 씬에 있으며, 이제 대상처럼 보입니다.
> - "교체" 효과를 얻으려면 `replace_mobject_with_target_in_scene=True`를 명시적으로 전달하거나 그냥 `ReplacementTransform`을 직접 사용하세요.

관련: [메서드 및 함수 기반 변환](02-메서드-및-함수-기반-변환.md) · [교체/복사 변환](04-스와핑-복사-변환.md) · [페이드아웃/페이드인 변환](05-페이드-아웃-페이드-인-변환.md)