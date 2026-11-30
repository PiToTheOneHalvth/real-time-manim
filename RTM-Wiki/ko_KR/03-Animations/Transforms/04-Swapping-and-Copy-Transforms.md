# 스와핑 / 복사 변환

이 페이지에서는 세 가지 종류의 변환을 다룹니다:

- 원본을 그대로 두는 "복사" 변환 (`TransformFromCopy`)
- `ClockwiseTransform` / `CounterclockwiseTransform`, 두 객체를 호를 따라 맞바꿉니다
- `CyclicReplace` / `Swap`, 여러 객체를 서로의 슬롯으로 회전시킵니다

## 매개변수

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**원본을 제자리에 그대로 둡니다** 그리고 `target_mobject`가 먼저 원본의 모양에 정렬되도록 한 다음, 다시 자신의 모양과 위치로 보간되도록 합니다. 시각적으로는 "원본에서 복사본이 진화해 나오는" 것처럼 보입니다. 씬에 없는 대상 객체는 자동으로 추가됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 소스 객체, **변경되지 않음** |
| `target_mobject` | `Mobject` | — (필수) | 대상 객체; 씬에 추가되고 형태가 변형됩니다. |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `TransformFromCopy` 인스턴스 (`TransformFromCopy(Transform)`의 하위 클래스).

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

점들이 **시계 방향 / 반시계 방향 반원 호**를 따라 대상 위치로 이동하도록 강제합니다(기본 호 각도 `-π` / `+π`). 따라서 두 객체가 직선으로 교차하는 대신 "주위를 돌며 맞바꿉니다". 둘 다 정확히 같은 매개변수를 받으며, `path_arc` 기본값만 다릅니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 소스 객체 |
| `target_mobject` | `Mobject` | — (필수) | 대상 객체 |
| `path_arc` | `float` | 시계 방향 `-np.pi` / 반시계 방향 `+np.pi` | 호 각도; 변경 가능합니다. |
| `**kwargs` | … | — | `Transform` (`path_func`, `path_arc_axis`, `path_arc_centers`, `replace_mobject_with_target_in_scene`) 및 공통 `Animation` 매개변수 |

> **반환값**: 해당 클래스의 인스턴스 (둘 다 `Transform` 하위 클래스입니다).

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

여러 객체가 **서로의 슬롯을 통해 회전**하도록 합니다: 첫 번째는 두 번째의 위치로, 두 번째는 세 번째의 위치로 … 마지막은 다시 첫 번째의 위치로 이동하며, 기본적으로 90° 호를 따릅니다. 객체가 두 개이면 단순히 "맞바꿈"입니다. `Swap`은 자체 생성자가 없으며, 더 단순한 이름으로 같은 것입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Group`/`VGroup` 또는 여러 `Mobject`s | — (필수) | 단일 `Group`이 전달되면 직접 사용되고, 그렇지 않으면 코드가 내부적으로 `Group(*mobjects)`을 만듭니다. |
| `path_arc` | `float` | `90 * DEGREES` | 회전이 따르는 호 각도. |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: 해당 클래스의 인스턴스 (`CyclicReplace(Transform)`, `Swap(CyclicReplace)`).

## 예제

#### 예제: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

페이지 전용 예제 (`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`):

- `Swap`은 기본값이 아닌 `path_arc=180 * DEGREES`를 사용하여 두 글자를 맞바꿉니다;
- `TransformFromCopy`는 MathTex 수식을 사용하여 원본이 제자리에 머무는 것을 보여줍니다;
- `Clockwise` / `Counterclockwise`는 ±π 반원 호를 따라 두 점을 맞바꿉니다;
- `CyclicReplace`는 세 숫자를 서로의 슬롯으로 회전시킵니다.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# 아래 다섯 클래스는 RTM의 내보내기 목록에 없습니다. 번들 ManimCE와 함께 real_time_manim에서 가져오세요. 테스트되어 작동합니다
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. Swap: 두 객체가 호를 따라 자리를 맞바꿉니다 ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=1.2), run_time=1.2)   # 매개변수 *mobjects / path_arc ✓
        # 참고: RTM에서 self.add로 씬에 추가된 객체는 각각 FadeOut 해야 합니다
        #     개별적으로 (VGroup 페이드는 win.play 애니메이션으로 추가된 멤버에만 영향을 미칩니다), 그래서 여기서는 하나씩 페이드아웃합니다.
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=0.5)

        # --- 2. TransformFromCopy: 원본은 그대로 있고, 대상이 진화해 나옵니다 ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Write(eq1), run_time=0.6)
        win.play(TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth), run_time=1.2)   # 매개변수 ✓ (원본은 그대로 유지)
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=0.5)

        # --- 3. ClockwiseTransform: 점이 시계 방향 반원 호를 따라 자리를 맞바꿉니다 ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=1.2), run_time=1.2)   # 매개변수 path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=0.5)

        # --- 4. CounterclockwiseTransform: 반시계 방향 반원 호를 따라 자리를 맞바꿉니다 ((3)과 반대 방향) ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=1.2), run_time=1.2)   # 매개변수 ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=0.5)

        # --- 5. CyclicReplace: 세 객체가 서로의 슬롯으로 회전해 들어갑니다 ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.4)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=1.4), run_time=1.4)   # 매개변수 ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=0.6)
        win.close()                                 # 매개변수 win.close()
```

이 코드가 하는 일: 다섯 가지 "교체 / 복사" 종류를 보여주는 다섯 부분.

- (1) `Swap(a, b, path_arc=180°)`는 A와 B가 반원 호를 따라 자리를 맞바꿉니다.
- (2) `TransformFromCopy`는 원본 `x = 1`에서 "복사"하여 `x^2 = 1`을 진화시켜 나오게 하며, 원본은 왼쪽에 그대로 있습니다.
- (3) (4) 두 점이 시계 방향 / 반시계 방향 반원 호를 따라 서로의 위치로 날아갑니다(반대 방향, 대칭 경로).
- (5) `CyclicReplace`는 1을 2의 위치로, 2를 3의 위치로, 3을 다시 1의 위치로 보내며, 세 개가 동시에 90° 호를 따라 회전합니다.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> 참고: 이 다섯 클래스 중 어느 것도 RTM의 내보내기 목록에 없습니다. `real_time_manim`에서 가져오기만 하면 테스트에서 잘 재생됩니다.
>
> 예제에는 RTM 측 주의사항도 두 가지 있습니다:
>
> - `self.add`로 씬에 추가된 객체는 **각각 `FadeOut` 해야 합니다** (VGroup 페이드는 `win.play` 애니메이션으로 추가된 멤버에만 영향을 미칩니다. `self.add`로 직접 추가된 객체는 하나로 묶어도 페이드되지 않습니다).
> - `Clockwise` / `CounterclockwiseTransform`의 호 방향을 뒤집으려면 `path_arc`만 변경하면 됩니다. 예제에서는 호가 눈에 보이도록 문서화된 기본값 ±π를 명시적으로 전달합니다.

관련: [핵심 Transform](01-Transform-Core.md) · [복사 vs. 페이드-스루 트레이드오프, 페이드-스루 페이지 참조](05-Fade-Through-Transforms.md) · [Grow 패밀리](../Growth/01-The-Grow-Family.md)