# 상태 저장 / 제자리 스타일 (Restore, ScaleInPlace)

`save_state()` + `Restore` 쌍은 "망쳐 놓은 후 다시 되돌려 놓는" 용도이고, `ScaleInPlace`는 의미가 가장 명확하게 읽히는 제자리 크기 조절 애니메이션이에요.

## 매개변수

### Restore

```python
Restore(mobject, **kwargs)
```

객체를 **가장 최근의 `save_state()` 호출로 저장된 상태** (위치, 크기, 색상, 불투명도 등)로 복원해요. "망쳐 놓은 후 다시 되돌려 놓는" 연출을 위해 `.animate`와 함께 자주 사용해요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 먼저 `mobject.save_state()`를 **반드시 호출했어야** 해요. 그렇지 않으면 기본 상태로 복원돼요 |
| `**kwargs` | … | — | 일반적인 `Transform`/`Animation` 매개변수 |

> **반환값**: `Restore` 인스턴스 (`Restore(ApplyMethod)` ← `Transform`의 하위 클래스)

### ScaleInPlace

```python
ScaleInPlace(mobject, scale_factor, **kwargs)
```

제자리 크기 조절을 위한 애니메이션 래퍼예요 (`ApplyMethod(m.scale, factor)`와 동일). `.animate.scale()`보다 의미가 더 명확하게 읽혀요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 크기가 조절되는 객체 |
| `scale_factor` | `float` | — (필수) | 크기 배율 |
| `**kwargs` | … | — | 일반적인 `Transform`/`Animation` 매개변수 |

> **반환값**: `ScaleInPlace` 인스턴스 (`ScaleInPlace(ApplyMethod)` ← `Transform`의 하위 클래스)

## 예제

#### 예제: Restore / ScaleInPlace

페이지 전용 예제 (`../../../en_US/03-Animations/Transforms/assets/RTM code/03-Saving-State-and-Style-Transform.py`): 먼저 `sq.save_state()`를 호출하고, `.animate`로 사각형을 보라색으로 바꾸고 확대한 다음, `run_time` / `rate_func`을 사용한 `Restore`가 다시 되돌려 놓아요. `ScaleInPlace`는 기본값이 아닌 두 배율 1.8 / 0.6을 사용하여 제자리 확대와 축소를 보여줘요.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    DOWN,
    LEFT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
    Restore, ScaleInPlace,
)
# Restore / ScaleInPlace는 RTM의 내보내기 목록에 없어요. 번들된 ManimCE와 함께 real_time_manim에서 가져와요. 테스트 완료했어요.
from real_time_manim import Restore, ScaleInPlace
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_03_Saving_State_and_Style_Transform(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("Saving state / in-place style", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. save_state() + .animate으로 망쳐 놓기 ---
        lab1 = VGroup(
            Text("sq.save_state()", font_size=30, color=GREY_B),
            Text("sq.animate.set_color(PURPLE).scale(1.8)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        sq.save_state()                            # 매개변수 save_state() ✓ (Restore의 전제 조건)
        win.play(sq.animate.set_color(PURPLE).scale(1.8), run_time=1.8)   # 매개변수 .animate ✓
        win.play(FadeOut(lab1), run_time=1.0)

        # --- 2. Restore: 가장 최근의 save_state()로 돌아가기 ---
        lab2 = Text("Restore(sq, run_time=2.0, rate_func=smooth)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Restore(sq, run_time=2.0, rate_func=smooth), run_time=2.0)   # 매개변수 Restore(mobject) ✓
        win.play(FadeOut(VGroup(lab2, sq)), run_time=1.0)

        # --- 3. ScaleInPlace: 제자리 크기 조절, 배율이 명확하게 읽혀요 ---
        lab3 = VGroup(
            Text("ScaleInPlace(txt, 1.8, run_time=1.7)", font_size=30, color=GREY_B),
            Text("ScaleInPlace(txt, 0.6, run_time=1.7)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("ScaleInPlace", font_size=40, color=GREEN).move_to(DOWN * 1.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(Write(txt), run_time=1.2)
        win.play(ScaleInPlace(txt, 1.8, run_time=1.7, rate_func=smooth), run_time=1.7)   # 매개변수 scale_factor=1.8 ✓
        win.play(ScaleInPlace(txt, 0.6, run_time=1.7, rate_func=smooth), run_time=1.7)   # 매개변수 scale_factor=0.6 ✓

        win.play(Wait(1.0))
        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=1.2)
        win.close()                                 # 매개변수 win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_03_Saving_State_and_Style_Transform,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "03-Saving-State-and-Style-Transform.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

이 코드가 하는 일: 먼저 파란색 사각형을 만들고 아직 "정상"인 상태에서 `save_state()`를 호출해요. 그런 다음 `.animate`를 사용하여 보라색으로 바꾸고 1.8배 확대해요 (망쳐 놓는 단계). 그다음 `Restore(sq)` 한 번으로 사각형을 보관된 크기, 색상, 위치로 되돌려요. 세 번째 부분에서는 녹색 텍스트에 `ScaleInPlace`를 사용하여 먼저 1.8배 확대한 후 0.6배로 축소해요 — 배율이 인자에 직접 적혀 있기 때문에 목표 크기를 직접 계산할 필요가 없어요.

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/03-Saving-State-and-Style-Transform.mp4" controls width="560"></video>

> 참고: `Restore`는 **가장 최근의** `save_state()` 스냅샷을 다시 가져와요. `save_state()`는 여러 번 호출할 수 있고, 각 호출이 마지막 스냅샷을 덮어써요. `save_state()` 호출을 잊고 `Restore`를 직접 호출하면 객체의 기본 상태로 복원되어 "아무 일도 일어나지 않은 것"처럼 보여요.
>
> `Restore` / `ScaleInPlace`는 RTM의 내보내기 목록에 없어요. `real_time_manim`에서 바로 가져오면 돼요 — 테스트에서 잘 재생돼요.

시연되지 않음: 없음 — 이 페이지의 두 클래스에서 보이는 모든 매개변수가 명시적으로 표시돼요.

관련: [축소 및 색상 변경](03b-제자리-스타일-ShrinkToCenter-FadeToColor.md) · [메서드 및 함수 기반 변환](02-메서드-및-함수-기반-변환.md) · [핵심 Transform](01-Transform-Core-Turn-A-into-B.md)