# 업데이터 애니메이션과 업데이터 도구: UpdateFromFunc 및 관련 클래스들

세 애니메이션 클래스 모두 재생 중에 프레임마다 콜백을 통해 객체 상태를 구동합니다.

이들은 manim 자체의 `animation/updaters/update.py`에서 비롯됩니다. RTM의 `vulkan_bind` 내보내기 목록에는 없지만, RTM의 렌더 훅이 평소처럼 대신합니다. 렌더링 및 검증되었으며, 두 엔진이 프레임별로 일치합니다.

12.1 업데이터 유틸리티 함수와 자동으로 변경되는 객체에 대해서는 [01b-업데이터-유틸리티-함수와-자동으로-변하는-객체-12.1-changing.py](01b-업데이터-유틸리티-함수와-자동으로-변하는-객체-12.1-changing.py.md)를 참조하세요.

## 매개변수

### `UpdateFromFunc`

```python
UpdateFromFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

재생 중에는 **매 프레임마다 `update_function(mobject)`을 호출**하여 객체의 상태를 구동합니다. “한 객체의 상태가 움직이는 다른 객체에 의존하는” 경우에 적합합니다 (예: 항상 두 움직이는 점을 연결하는 선).

`rate_func`는 함수에 전달되지 않습니다. 함수가 무엇을 할지는 함수 자체에 달려 있습니다. **상속** `UpdateFromFunc(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 구동되는 객체 |
| `update_function` | `Callable[[Mobject], Any]` | — | 매 프레임 호출됩니다. 인자는 해당 mobject입니다. |
| `suspend_mobject_updating` | `bool` | `False` | 자체 업데이터를 일시 중지할지 여부 (이 애니메이션과 공존할 수 있도록 **`False`로 유지**하세요) |
| `**kwargs` | … | — | 공통 `Animation` 매개변수 (`run_time`을 명시적으로 지정해야 합니다. 그렇지 않으면 1초 후 호출을 중지합니다) |

> **반환**: `UpdateFromFunc` 인스턴스.

빠른 시작:

```python
dot = Dot()
label = Text("hi").next_to(dot, UP)
self.add(dot, label)
win.play(dot.animate.shift(RIGHT * 3),
          UpdateFromFunc(label, lambda l: l.next_to(dot, UP), run_time=3),
          rate_func=linear)
```

### `UpdateFromAlphaFunc`

```python
UpdateFromAlphaFunc(mobject, update_function, suspend_mobject_updating=False, **kwargs)
```

위와 동일하지만 콜백이 추가적인 **진행률 인자** 하나를 받습니다: `update_function(mobject, rate_func(alpha))`. `alpha`는 0에서 1로 단조 증가하며, “진행률에 따라 어떤 상태로 보간”하는 데 적합합니다. **상속** `UpdateFromAlphaFunc(UpdateFromFunc)` — **자체 `__init__`이 없습니다**. 보간 방식만 재정의합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 구동되는 객체 |
| `update_function` | `Callable[[Mobject, float], Any]` | — | 두 번째 인자는 `rate_func` 적용 후의 진행률입니다. |
| `suspend_mobject_updating` | `bool` | `False` | 내장 업데이터를 일시 중지할지 여부 |
| `**kwargs` | … | — | 공통 `Animation` 매개변수 |

> **반환**: `UpdateFromAlphaFunc` 인스턴스.

빠른 시작:

```python
sq = Square()
self.add(sq)
win.play(UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a), run_time=2))
```

### `MaintainPositionRelativeTo`

```python
MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs)
```

재생 중에는 `mobject`와 `tracked_mobject` 사이의 **시작 시점 상대 변위**를 유지합니다. 후자가 움직이면 전자가 따라갑니다. 독스트링 없음; 소스에서 컴파일됨. **상속** `MaintainPositionRelativeTo(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 추종자 |
| `tracked_mobject` | `Mobject` | — | 추적 대상 |
| `**kwargs` | … | — | 공통 `Animation` 매개변수 |

> **반환**: `MaintainPositionRelativeTo` 인스턴스.

빠른 시작:

```python
a, b = Dot(LEFT * 2), Dot(RIGHT * 2)
self.add(a, b)
win.play(a.animate.shift(UP * 2), MaintainPositionRelativeTo(b, a, run_time=2))
```

#### 예제: UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo 항목별

이 페이지의 완성된 클립은 UpdateFromFunc → UpdateFromAlphaFunc → MaintainPositionRelativeTo 순서로 각각 한 구간씩 시연하며, 모든 매개변수가 화면에 표시됩니다.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    MaintainPositionRelativeTo,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  파일 끝의 __main__에서 사용됨


class Page_01_Updater_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 매개변수 w=1280 / h=720 / hidden=True
        win.scene = self                          # 매개변수 win.scene

        title = Text("UpdateFromFunc / UpdateFromAlphaFunc / MaintainPositionRelativeTo",
                     font_size=24, color=GREEN).to_edge(UP)   # 제목은 ASCII만 사용: 두 엔진 폰트 폴백이 더 안정적
        win.play(Write(title), run_time=1.5)

        # —— 1단계: UpdateFromFunc(mobject, update_function, suspend..., run_time) ——
        s1a = Text("UpdateFromFunc(label, lambda l: l.next_to(dot, UP),",
                   font_size=28, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=RED).next_to(sig1, DOWN, buff=1.1).shift(LEFT * 3.5)
        label = Text("hi", font_size=40, color=RED).next_to(dot, UP, buff=0.3)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(dot, label)
        win.play(                                    # 매개변수 mobject=dot + 매 프레임 label 구동
            dot.animate.shift(RIGHT * 7),
            UpdateFromFunc(
                label,                               # 매개변수 mobject ✓
                lambda l: l.next_to(dot, UP),        # 매개변수 update_function ✓ (매 프레임 호출됨)
                suspend_mobject_updating=False,      # 매개변수 suspend_mobject_updating=False ✓
                run_time=3.7,                        # 매개변수 **kwargs: run_time=2.4 ✓ (명시적으로 지정해야 함)
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig1), FadeOut(dot), FadeOut(label), run_time=1.0)

        # —— 2단계: UpdateFromAlphaFunc(mobject, update_function, ...) ——
        s2a = Text("UpdateFromAlphaFunc(sq, lambda m, a: m.set_fill(RED, opacity=a),",
                   font_size=26, color=GREY_B)
        s2b = Text("    suspend_mobject_updating=False, run_time=3.2)",
                   font_size=26, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=2.0, color=GREEN).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(sq)
        win.play(
            UpdateFromAlphaFunc(
                sq,                                   # 매개변수 mobject ✓
                lambda m, a: m.set_fill(RED, opacity=a),   # 매개변수 update_function ✓ (추가 진행률 인자 하나를 받음)
                suspend_mobject_updating=False,       # 매개변수 suspend_mobject_updating=False ✓
                run_time=3.2,                         # 매개변수 **kwargs: run_time=2.0 ✓
            ),
        )
        win.play(FadeOut(sig2), FadeOut(sq), run_time=1.0)

        # —— 3단계: MaintainPositionRelativeTo(mobject, tracked_mobject, **kwargs) ——
        s3a = Text("MaintainPositionRelativeTo(b, a, run_time=3.4)",
                   font_size=30, color=GREY_B)
        sig3 = s3a.next_to(title, DOWN, buff=0.4)
        a = Dot(radius=0.14, color=GREEN).next_to(sig3, DOWN, buff=1.1).shift(LEFT * 2)
        b = Dot(radius=0.14, color=PURPLE).next_to(a, RIGHT, buff=1.2)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(a, b)
        win.play(                                    # 매개변수 mobject=b / tracked_mobject=a
            a.animate.shift(RIGHT * 2.5 + DOWN * 0.9),
            MaintainPositionRelativeTo(
                b,                                   # 매개변수 mobject (추종자) ✓
                a,                                   # 매개변수 tracked_mobject (추적 대상) ✓
                run_time=3.4,                        # 매개변수 **kwargs: run_time=2.2 ✓
            ),
            rate_func=linear,
        )
        win.play(FadeOut(sig3), FadeOut(a), FadeOut(b), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Updater_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Updater-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 세 구간 모두 “프레임별 콜백”입니다.

- 구간 1: 빨간 점이 왼쪽에서 오른쪽으로 7단위 이동하고, `UpdateFromFunc`가 “hi” 라벨이 매 프레임 `next_to(dot, UP)`을 다시 실행하도록 하여 점에 붙어 있게 합니다. 콜백은 객체만 받으며, 무엇을 할지는 콜백에 달려 있습니다.
- 구간 2: 초록색 정사각형이 `UpdateFromAlphaFunc`를 사용하여 진행률 `a`에 따라 채우기를 빨간색으로 바꿉니다 (`opacity=a`는 투명에서 불투명으로 페이드 인).
- 구간 3: 초록색 점이 움직이고, 보라색 점이 `MaintainPositionRelativeTo`로 이를 따라가며 초기 상대 변위를 유지합니다.

세 콜백 모두 `suspend_mobject_updating=False`를 사용하여 객체의 내장 업데이터와 공존합니다.

<video src="../../../en_US/03-Animations/Updater-Animations/assets/RTM output/01-Updater-Animations.mp4" controls width="560"></video>

> 참고:
>
> - `UpdateFromFunc`의 `run_time`은 **반드시 명시적으로 지정해야 합니다**. 지정하지 않으면 내부 기본값인 1초 후 콜백 호출이 중지되어 객체가 중간에 멈춥니다.
> - `suspend_mobject_updating`은 `False`로 유지하세요. `True`를 전달하면 객체 자체 업데이터도 일시 중지되어 “프레임별 구동”이 깨집니다.
> - `UpdateFromAlphaFunc`의 콜백은 추가 진행률 인자 하나를 받습니다 (`rate_func`에 의해 이미 처리됨). 잘못된 시그니처는 첫 프레임에서 오류를 발생시킵니다.

관련: [업데이터 유틸리티 함수와 자동 변경 객체](01b-업데이터-유틸리티-함수와-자동으로-변하는-객체-12.1-changing.py.md) · [업데이터 (Mobject 메서드)](../../02-Mobject/08-업데이터-Mobject의-메서드.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-애니메이션-가능한-숫자.md)