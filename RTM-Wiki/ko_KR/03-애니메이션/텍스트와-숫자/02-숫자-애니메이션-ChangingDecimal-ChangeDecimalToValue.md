# 숫자 애니메이션: ChangingDecimal / ChangeDecimalToValue

`DecimalNumber`의 표시 값을 변경하는 두 가지 애니메이션 클래스입니다. 하나는 임의의 함수에서 값을 가져오고, 다른 하나는 현재 값에서 대상 값으로 선형적으로 이동합니다.

## 매개변수

### `ChangingDecimal`

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

제공한 함수 `f(alpha) -> value`에 따라 `DecimalNumber`가 표시하는 숫자를 지속적으로 변경합니다(각 프레임마다 `set_value(f(rate_func(alpha)))`). 따라서 임의의 시간-값 매핑을 수행할 수 있습니다. `DecimalNumber`가 아닌 입력은 `TypeError`를 발생시킵니다. **상속** `ChangingDecimal(Animation)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | 애니메이션되는 숫자 객체 (`DecimalNumber`이어야 함) |
| `number_update_func` | `Callable[[float], float]` | — | 진행률 `alpha`를 받아 표시할 값을 반환합니다 |
| `suspend_mobject_updating` | `bool` | `False` | 업데이터를 일시 중지할지 여부 (기본적으로 중지되지 않으므로 `ValueTracker`와 공존할 수 있습니다) |
| `**kwargs` | … | — | `Animation` 공통 매개변수 (`run_time`, `rate_func`, …) |

> **반환값**: `ChangingDecimal` 인스턴스.

한 줄 예제:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue`

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**`DecimalNumber`을 현재 값에서 대상 값으로 선형 보간합니다** (내부적으로 `lambda a: interpolate(start, target, a)` 사용); 가장 흔한 "카운터가 X로 점프" 관용구입니다. **상속** `ChangeDecimalToValue(ChangingDecimal)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | 애니메이션되는 숫자 객체 |
| `target_number` | `int` | — | 대상 값; 소스에는 `int`로 표기되어 있지만 실제로는 `interpolate`를 거치므로 float을 전달해도 동일하게 작동합니다 |
| `**kwargs` | … | — | `ChangingDecimal`의 `suspend_mobject_updating=False` 및 `Animation` 공통 매개변수 (예: `run_time=3`) |

> **반환값**: `ChangeDecimalToValue` 인스턴스.

한 줄 예제:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> 팁: **장기간**에 걸쳐 값을 표시하는 **`ValueTracker`를 따라가려면** 업데이터가 더 적합합니다: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — 이것이 바로 이 페이지 클립의 세 번째 세그먼트입니다.
>
> 이 설명서의 이 섹션은 위의 두 클래스만 다룹니다. RTM은 `TextDecimalNumber`도 내보내지만 (이미 지원됨, `real_time_manim.animations.text`), 설명서에 시그니처가 문서화되어 있지 않으므로 이 페이지에서는 다루지 않습니다.

#### 예제: ChangingDecimal / ChangeDecimalToValue / ValueTracker 따라가기

페이지 클립은 ChangingDecimal → ChangeDecimalToValue → ValueTracker+업데이터 순서로, 각각 한 세그먼트씩, 모든 매개변수가 화면에 표시된 상태로 보여줍니다.

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  파일 끝의 __main__에서 사용됨


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parameters w=1280 / h=720 / hidden=True
        win.scene = self                          # parameter win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   #title uses ASCII only: font fallback stays reliable in both engines
        win.play(Write(title), run_time=1.5)

        # —— 1단계: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # 매개변수 decimal_mob ✓ (DecimalNumber이어야 함)
                lambda a: 5 * a,                      # 매개변수 number_update_func ✓: f(alpha) -> value
                suspend_mobject_updating=False,       # 매개변수 suspend_mobject_updating=False ✓ (ValueTracker와 공존 가능)
                run_time=3.7,                         # 매개변수 **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # 매개변수 **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— 2단계: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # 매개변수 decimal_mob ✓
                10,                                   # 매개변수 target_number=10 ✓ (소스에는 int로 표기; float도 동일하게 작동)
                run_time=3.7,                         # 매개변수 **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # 매개변수 **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # 매개변수 **kwargs: ChangingDecimal에서 상속됨 ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— 3단계: 이 페이지의 "팁" — 장기간 따라가기를 위해 ValueTracker + 업데이터 사용 ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

이 코드가 하는 일: 세 세그먼트 모두 "숫자가 변하는" 것입니다.

- 세그먼트 1: 파란색 `DecimalNumber`는 `lambda a: 5 * a`를 갖는 `ChangingDecimal`을 사용하여 0.00에서 5.00까지 균일하게 올라갑니다 (`rate_func=linear`, 2.4초).
- 세그먼트 2: 빨간색 숫자는 `ChangeDecimalToValue`를 사용하여 현재 값에서 10.00으로 바로 점프합니다.
- 세그먼트 3은 장기간 따라가기 관용구를 보여줍니다 — `ValueTracker`를 0에서 7.5로 밀고 `num.add_updater(...)`가 매 프레임마다 녹색 숫자가 그 값을 읽도록 합니다 (완료되면 `clear_updaters()`가 바인딩을 해제합니다).

처음 두 세그먼트는 "원샷" 애니메이션이고 세 번째는 "바인딩"이며, 이것이 이 페이지에서 가장 유용한 교훈입니다.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> 참고:
>
> - `ChangingDecimal`/`ChangeDecimalToValue`는 `DecimalNumber`만 허용합니다; 다른 타입을 넣으면 `TypeError`가 발생합니다.
> - 이것들은 **원샷** 애니메이션입니다: 종료되면 숫자가 끝점에서 멈춥니다; 계속 따라갈 것이라고 기대하지 마세요.
> - "항상 어떤 양을 따라가는 숫자"를 원한다면 세 번째 세그먼트의 `add_updater` 관용구를 사용하고, 바인딩 해제 전에 `clear_updaters()`를 호출하는 것을 기억하세요; 그렇지 않으면 `FadeOut`과 같은 이후 연산이 업데이터에 의해 이전 값으로 다시 끌려갈 수 있습니다.

관련: [업데이터 애니메이션](../Updater-애니메이션/01-업데이터-애니메이션과-업데이터-도구-UpdateFromFunc-및-관련-클래스들.md) · [쓰기와 지우기](01-글자-단위-쓰기와-지우기-AddTextLetterByLetter-및-관련-기능들.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-애니메이션-가능한-숫자.md)