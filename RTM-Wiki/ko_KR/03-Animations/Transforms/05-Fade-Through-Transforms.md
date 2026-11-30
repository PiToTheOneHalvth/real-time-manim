# 페이드 아웃 / 페이드 인 변환

소스는 페이드 아웃하고 타깃은 페이드 인하는 "교체" 변환입니다. 도형들이 크게 다르고 `Transform`을 사용하면 엉망이 될 때 좋습니다. 이 페이지는 또한 **두 애니메이션 자체**를 서로 보간하는 `TransformAnimations`도 다룹니다.

## 매개변수

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**소스는 페이드 아웃하고 타깃은 페이드 인합니다**, 그리고 타깃은 소스의 크기로 늘어나거나 축소된 후 원래대로 복원됩니다. 변환이 끝나면 소스는 원래 모양으로 돌아가고 제거되며, 타깃이 씬에 추가됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (required) | 소스 (완료 시 원래 모양으로 복원되고 씬에서 제거됨) |
| `target_mobject` | `Mobject` | — (required) | 타깃 (완료 시 씬에 추가됨) |
| `stretch` | `bool` | `True` | 타깃을 소스 크기로 늘릴지 여부 |
| `dim_to_match` | `int` | `1` | `stretch=False`일 때 사용: `0/1/2`은 각각 x/y/z 축을 따라 길이를 맞춥니다. |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `FadeTransform` 인스턴스 (`FadeTransform(Transform)`의 하위 클래스).

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

`FadeTransform`과 동일하지만 **서브 오브젝트별로 교차 페이드**합니다 (양쪽의 서브 오브젝트들이 일대일로 짝지어집니다), 전체를 교체하는 대신에요 — "전체 구조는 유지되고 각 조각만 교체되는" 경우를 위한 것입니다. 생성 시 먼저 `align_submobjects`를 호출하여 양쪽의 개수를 맞춥니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (required) | 소스 (완료 시 원래 모양으로 복원되고 씬에서 제거됨) |
| `target_mobject` | `Mobject` | — (required) | 타깃 (완료 시 씬에 추가됨) |
| `stretch` | `bool` | `True` | 타깃을 소스 크기로 늘릴지 여부 |
| `dim_to_match` | `int` | `1` | `stretch=False`일 때 사용: `0/1/2`은 각각 x/y/z 축을 따라 길이를 맞춥니다. |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `FadeTransformPieces` 인스턴스. **2026-10-16부터 생성자가 `run_time=`을 지원합니다** (`AnimationGroup`이 `run_time=` / `group=` 매개변수를 얻었습니다), 그래서 `run_time` / `rate_func`는 **생성자** 또는 **플레이 레벨**에 넣을 수 있습니다. 이 페이지의 예제는 플레이 레벨 형식을 유지합니다 (렌더링된 클립이 이 버전과 일치합니다), 코드의 주석이 그 역사를 기록합니다.

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

**두 애니메이션 자체**를 서로 보간합니다 (`start_anim`과 `end_anim`을 동시에 실행하고 두 mobject들의 점 집합을 서로 변환합니다). 소스는 `TODO, this may be deprecated`로 표시되어 있습니다; "애니메이션 간 전환"이 필요할 때는 보통 `AnimationGroup` + `lag_ratio` 또는 `Succession`으로 전환하세요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (required) | 시작 애니메이션 |
| `end_anim` | `Animation` | — (required) | 끝 애니메이션 |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | 진행을 중간으로 압축하는 속도 곡선 |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | 생략 시 두 애니메이션 지속 시간 중 큰 값을 사용 |
| `**kwargs` | … | — | 공통 `Transform`/`Animation` 매개변수 |

> **반환값**: `TransformAnimations` 인스턴스 (`TransformAnimations(Transform)`의 하위 클래스).

## 예제

#### 예제: FadeTransform / FadeTransformPieces / TransformAnimations

페이지 전용 예제 (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- 두 가지 `FadeTransform` 조합: `stretch=True` 기본값; 그리고 `stretch=False + dim_to_match=0`으로 x축만 길이 맞추기.
- `FadeTransformPieces`는 서브 오브젝트들을 조각별로 짝지어줍니다 (예제는 `run_time` / `rate_func`를 플레이 레벨에서 전달합니다 — 2026-10-16 이후 생성자의 `run_time=`도 지원되므로 두 형식은 동등합니다).
- `TransformAnimations`는 두 네이티브 서브 애니메이션 `MCreate` / `MFadeOut`을 서로 보간합니다 (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`).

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
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations는 네이티브 ManimCE 애니메이션입니다 (RTM이 다시 작성하지 않았고 RTM과 함께 내보내집니다);
# 그리고 네이티브 서브 애니메이션이 필요합니다 (set_run_time / starting_mobject를 호출합니다), 그래서 서브 애니메이션도 네이티브 별칭으로 가져옵니다
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. FadeTransform: 소스는 페이드 아웃하고 타깃은 페이드 인합니다 (그리고 소스 크기로 늘어납니다) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # 먼저 소스 오브젝트를 씬에 추가합니다
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # 매개변수 stretch / dim_to_match ✓
                          run_time=1.2),                               # 매개변수 run_time ✓
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=0.5)

        # --- 2. FadeTransform: dim_to_match는 stretch=False일 때만 효과가 있습니다 (0 = x축을 따라 맞춤) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # 매개변수 stretch=False / dim_to_match=0 ✓
                          run_time=1.2),
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=0.5)

        # --- 3. FadeTransformPieces: 서브 오브젝트들이 하나씩 짝지어지고 교차 페이드됩니다 ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        # 참고: 예제는 이전 형식을 유지합니다 - RTM의 FadeTransformPieces는 AnimationGroup이므로,
        #     run_time / rate_func는 플레이 레벨에서 지정합니다 (2026-10-16부터 생성자도 run_time을 받습니다; 둘 다 동작합니다).
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # 매개변수 stretch / dim_to_match ✓
                 run_time=1.5,                                                    # 매개변수 run_time ✓ (플레이 레벨)
                 rate_func=smooth)                                               # 매개변수 rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=0.5)

        # --- 4. TransformAnimations: 두 애니메이션 자체가 서로 보간됩니다 ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=1.5,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.6)
        win.play(                                   # 두 애니메이션 자체가 서로 보간됩니다
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # 매개변수 start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # 매개변수 rate_func ✓ (기본값 아님)
                                run_time=1.5),                      # 매개변수 run_time ✓ (기본값 아님)
            run_time=1.5,
        )

        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(title, lab4)), run_time=0.6)
        win.close()                                 # 매개변수 win.close()
```

이 코드가 하는 일: 네 부분입니다.

- (1) 파란색 사각형이 초록색 원으로 교차 페이드됩니다 — 소스의 페이드 아웃과 타깃의 페이드 인이 동시에 일어나고, 타깃은 먼저 소스 크기로 늘어난 후 복원됩니다 (`stretch=True`).
- (2) `stretch=False + dim_to_match=0`으로 전환하면, 타깃 삼각형은 x축을 따라 길이만 맞추고 자신의 높이 비율은 유지합니다.
- (3) `FadeTransformPieces`는 "사각형 + 원"을 "원 + 삼각형"으로 조각별로 교체합니다 — 각 서브 오브젝트가 개별적으로 짝지어지고 교차 페이드되며, 전체 그룹을 교체하지 않습니다 (`run_time` / `rate_func`는 `play` 레벨에서 지정, 샘플 주석 참조).
- (4) `TransformAnimations`는 `Create`와 `FadeOut` 애니메이션 자체를 서로 보간합니다: 사각형이 그려지면서 동시에 사라지며, 진행은 `squish_rate_func`에 의해 중간으로 압축됩니다.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> 참고: `FadeTransform` / `FadeTransformPieces`는 `real_time_manim.vulkan_bind`에서 가져옵니다 (RTM 자체 구현; 테스트에서 교차 페이드가 잘 동작합니다).
>
> `TransformAnimations`는 네이티브 ManimCE 애니메이션이며 (RTM이 다시 작성하지 않았고 `real_time_manim`과 함께 내보내집니다), 그 하위 애니메이션들은 네이티브 버전을 사용해야 합니다 (`set_run_time` / `starting_mobject` 필요), 그래서 샘플은 `MCreate` / `MFadeOut`을 별칭으로 가져옵니다.

관련: [핵심 Transform](01-Transform-Core.md) · [교체 / 복사 변환](04-Swapping-and-Copy-Transforms.md) · [제자리 스타일: ShrinkToCenter / FadeToColor](03b-Shrink-and-Recolor.md)