# .animate 구문과 generate_target() / MoveToTarget

`Mobject.animate`는 "속성을 변경하면 애니메이션이 된다"는 구문적 설탕입니다; RTM의 `win.play` / `AnimationGroup` / `Succession`은 모두 `.animate` 빌더를 명시적으로 인식하여 자동으로 변환하며, `MoveToTarget`도 지원됩니다.

## 매개변수

### `Mobject.animate` (`_AnimationBuilder`)

```python
@property
def animate(self) -> _AnimationBuilder: ...

win.play(sq.animate.shift(RIGHT))                    # 이동
win.play(sq.animate.set_fill(RED).set_opacity(0.5))  # 체이닝: 여러 메서드가 하나의 애니메이션을 만듦
win.play(sq.animate(run_time=2).rotate(PI / 2))      # 애니메이션 매개변수는 .animate(...) 바로 뒤에, 한 번만 전달
win.play(sq.animate(rate_func=there_and_back).shift(RIGHT))
```

`Mobject.animate`는 `_AnimationBuilder`를 반환하는 프로퍼티입니다: 내부적으로 먼저 `generate_target()`을 호출하고, 체인 상의 각 메서드를 리스트에 기록한 다음, `win.play`가 이들을 **하나의** 애니메이션으로 합성합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` (`.animate(...)` 바로 뒤) | `Any` | — | **전달 가능한 것**: 애니메이션 객체에 `setattr`할 수 있는 속성들: `run_time`, `rate_func`, `reverse_rate_function`, … **어떤 메서드에 접근하기 전에 한 번만 전달 가능**; 체인 메서드 뒤에 쓰거나 두 번 전달하면 `ValueError`가 발생합니다. `lag_ratio=...`는 버려지지 않습니다: 빌드 시점에 애니메이션 객체에 `setattr`됩니다 — 서브모브젝트가 있으면 패밀리별로 스태거(stagger)되며 RTM이 정상적으로 렌더링합니다; 자식이 없는 단일 애니메이션의 경우 매개변수는 효과가 없지만, 이제는 조용히 무시되는 대신 명시적으로 `UserWarning`을 발생시킵니다 |
| 체인 메서드 호출 | — | — | 예: `.shift(RIGHT)`, `.set_fill(RED)`, `.rotate(PI/2)`: 자체로 매개변수가 아니라, 모두 리스트에 기록되고 `win.play`에 의해 하나의 애니메이션으로 합성됩니다 |

> **반환값**: `_AnimationBuilder`; `win.play(...)`가 이를 자동으로 애니메이션으로 변환합니다.

### `generate_target` / `MoveToTarget`

```python
def generate_target(self) -> None: ...
MoveToTarget(mobject, **kwargs)
```

`.animate`는 `generate_target()` + `MoveToTarget`의 설탕입니다; **타겟 상태에 복잡한 계산이 필요할 때** (`target`을 먼저 배치하고 정렬한 후 재생), 명시적 형식을 사용하세요: `c.generate_target()`은 `c.target`에 복사본을 만들고, `c.target`을 자유롭게 변경한 후, 마지막으로 `win.play(MoveToTarget(c))`를 호출합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (필수) | 자신의 `target`을 향해 이동하는 객체; 먼저 `generate_target()`을 호출하여 `target`을 가져야 합니다. 이 호출 없이 재생하면: ManimCE 버전은 생성 시 `ValueError`를 발생시키고, RTM 자체 버전은 `begin()`에서 `AttributeError: 'NoneType' object has no attribute 'copy'`를 발생시킵니다 (`Mobject`의 내장 `.target`은 `None`입니다) |
| `**kwargs` | `Any` | — | 일반적인 `Animation` 매개변수 (`run_time`, `rate_func`, `lag_ratio`, …), 추가 매개변수 없음 |

> **반환값**: `generate_target()`은 아무것도 반환하지 않습니다 (복사본을 `mobject.target`에 부착합니다); `MoveToTarget(...)`은 `win.play(...)`에 전달할 애니메이션 인스턴스를 반환합니다.

#### 예제: 세 가지 .animate 형태 + generate_target / MoveToTarget

이 예제는 세 가지 `.animate` 형태와 명시적 `generate_target()` + `MoveToTarget`을 보여줍니다:

- 체인된 `.animate.shift(...)`;
- `.animate(run_time=1.3).set_color(RED).rotate(PI/5)` (`.animate(...)` 직후의 kwargs, 여러 메서드가 하나의 애니메이션으로 합성됨);
- `.animate(rate_func=there_and_back).scale(0.55)`;
- 명시적 `ci.generate_target()` + `MoveToTarget(ci, run_time=1.2)`.

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    RED,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    VGroup,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    MoveToTarget,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_03_animate_Syntax(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w / h / hidden
        win.scene = self                          # 매개변수 win.scene

        title = Text("03-.animate syntax and MoveToTarget", font_size=44, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        sq = Square(side_length=1.4, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.2 + DOWN * 1.9)
        ci = Circle(radius=0.7, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 3.2 + DOWN * 1.9)

        # —— 1단계: sq.animate.shift(...) ——
        l1 = Text("win.play(sq.animate.shift(RIGHT * 1.6))", font_size=30, color=GREY_B)
        l1.to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l1, shift=DOWN), FadeIn(sq), FadeIn(ci), run_time=0.4)
        win.play(sq.animate.shift(RIGHT * 1.6))                  # 매개변수 .animate + 체인 메서드 shift
        win.play(Wait(0.2))

        # —— 2단계: .animate(...) 직후의 kwargs, 여러 체인 메서드 ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("win.play(sq.animate(run_time=1.3)", font_size=30, color=GREY_B)
        l3 = Text("              .set_color(RED).rotate(PI/5))", font_size=30, color=GREY_B)
        sig2 = VGroup(l2, l3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig2, shift=DOWN), run_time=0.4)
        win.play(sq.animate(run_time=1.3)                         # 매개변수 .animate(run_time=…) (한 번만 전달 가능)
                 .set_color(RED)                                  # 체인 메서드 1
                 .rotate(PI / 5))                                 # 체인 메서드 2 (하나의 애니메이션으로 합성됨)
        win.play(Wait(0.2))

        # —— 3단계: .animate(...)에 rate_func 작성 ——
        win.play(FadeOut(sig2), run_time=0.3)
        l4 = Text("win.play(sq.animate(rate_func=there_and_back).scale(0.55))",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(sq.animate(rate_func=there_and_back).scale(0.55))   # 매개변수 rate_func (나갔다 돌아옴)
        win.play(Wait(0.2))

        # —— 4단계: 명시적 generate_target() + MoveToTarget ——
        win.play(FadeOut(l4), run_time=0.3)
        l5 = Text("ci.generate_target();  ci.target.set_fill(RED, 0.4)", font_size=28, color=GREY_B)
        l6 = Text("                 .shift(2 * RIGHT + UP).scale(0.5)", font_size=28, color=GREY_B)
        l7 = Text("win.play(MoveToTarget(ci, run_time=1.2))", font_size=28, color=GREY_B)
        sig4 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        win.play(FadeIn(sig4, shift=DOWN), run_time=0.4)
        ci.generate_target()                                      # 매개변수 generate_target()
        ci.target.set_fill(RED, 0.4).shift(2 * RIGHT + UP).scale(0.5)
        win.play(MoveToTarget(ci, run_time=1.2))                  # 매개변수 MoveToTarget(mobject, run_time)
        win.play(Wait(0.3))

        win.play(FadeOut(VGroup(title, sq, ci, sig4)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_03_animate_Syntax,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "03-animate-Syntax.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 네 단계 —

- ① `sq.animate.shift(RIGHT * 1.6)`, 가장 평범한 "속성을 변경하면 애니메이션이 된다";
- ② `sq.animate(run_time=1.3).set_color(RED).rotate(PI / 5)`, 애니메이션 매개변수를 `.animate(...)` 직후에 두고 두 개의 체인 메서드를 추가하여, 하나의 1.3초 색상 변경 + 회전 애니메이션으로 합성;
- ③ `sq.animate(rate_func=there_and_back).scale(0.55)`, `.animate(...)`에 rate 함수를 작성하여 스케일이 "나갔다 돌아오도록" 함;
- ④ `ci.generate_target()`이 원에 대한 타겟 복사본을 만들고; `ci.target`의 색상/위치/크기를 변경한 후, `MoveToTarget(ci, run_time=1.2)`이 한 번에 그곳으로 이동시킵니다.

<video src="../../../en_US/03-Animations/Common/assets/RTM output/03-animate-Syntax.mp4" controls width="560"></video>

> 참고: 같은 mobject는 하나의 `play` 안에 오직 하나의 `.animate`만 가질 수 있습니다; 여러 단계가 필요하면 체인으로 연결하세요. `.animate`는 "변경 전 점 집합 ↔ 변경 후 점 집합" 사이를 보간하므로, 복잡한 경로를 따라 회전하거나 먼 길을 돌아가는 회전은 호가 아닌 직선으로 이동합니다 — 이러한 요구에는 `Rotate`, `MoveAlongPath` 또는 `ValueTracker + updater`를 사용하세요. 재생 전에 타겟 상태를 계산해야 한다면 `generate_target()` + `MoveToTarget`이 더 직관적입니다.

시연되지 않음: .animate(lag_ratio=...) — 비디오 없음: 조사 결론 — 매개변수는 버려지지 않으며 (빌드 시점에 애니메이션 객체에 `setattr`됨), 서브모브젝트가 있으면 패밀리별로 스태거되고 RTM이 정상적으로 렌더링합니다; 자식이 없는 단일 애니메이션에는 효과가 없지만, 이제 조용히 무시되는 대신 명시적으로 `UserWarning`을 발생시킵니다; `@override_animate` / `@override_animation` — 연결됨 (`Animation.__new__`가 오버라이드 레지스트리 + 네임스페이스 간의 `animation_override_for` 동일 이름 폴백을 참조, `use_override=False`는 원래 클래스를 유지, `.animate`는 `@override_animate` 회귀 잠금을 통과함), 여전히 시연되지 않음: 사용자 정의 Mobject 서브클래스가 필요합니다.

---

관련: [수명주기와 공통 매개변수](01-애니메이션-수명-주기와-공통-생성자-매개변수.md) · [play 및 wait 매개변수](02-Scene.play-wait-pause-wait_until-매개변수.md) · [Create 및 드로잉 패밀리](../생성-및-제거/01-Create와-드로잉-계열-Create-Write-DrawBorderThenFill-ShowPartial.md)