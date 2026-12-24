# ValueTracker: 애니메이션 가능한 숫자

`ValueTracker`는 정점 좌표에 값을 인코딩하는 **보이지 않는** "숫자 컨테이너"로, `.animate`로 애니메이션하고 업데이터로 읽을 수 있습니다.

애니메이션에 변화하는 매개변수를 연결하는 허브입니다.

## 매개변수

### ValueTracker 생성자

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `value` | `float` | `0` | 초기값 |
| `**kwargs` | `Any` | — | `Mobject.__init__`으로 전달됨 |

> **반환값**: 새로운 `ValueTracker` 인스턴스.
>
> **사용 참고**: 업데이터로 구동하려면 **반드시 `self.add(tracker)`** 해야 합니다 (그렇지 않으면 씬이 이를 진행시키지 않습니다); 재생을 통해 값을 변경하려면 `win.play(tracker.animate.set_value(...))`를 사용하세요; 애니메이션 없이 즉시 변경하려면 `tracker += 1.5`로 할 수도 있습니다. 자체적으로 아무것도 표시하지 않습니다 — 숫자를 그리려면 `DecimalNumber`와 업데이터 또는 `always_redraw`를 사용하세요.

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `value` | `float` | — | 목표값 (`set_value` 전용) |
| `d_value` | `float` | — | 증가분, 음수 가능 (`increment_value` 전용) |

> **반환값**: `get_value`는 `float`를 반환합니다; 나머지 둘은 객체 자신을 반환하며 연결 호출이 가능합니다. 현재 값을 읽거나 설정하거나 더합니다.

#### 예제: 값 설정, 산술 연산 및 `+=` 함정

상단의 표시기가 트래커의 값을 실시간으로 보여줍니다: 0→5로 애니메이션, -2를 애니메이션, `+= 2`로 즉시 변경; 그런 다음 여러 산술 연산 결과가 출력됩니다 (모두 **새 객체**입니다).

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        tracker = ValueTracker(0.0)   # 초기값 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # 매 프레임 값을 읽어 표시합니다
        self.add(lbl, tracker)   # 트래커는 구동되기 위해 씬에 추가되어야 합니다
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # 애니메이션 값 변경: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # 애니메이션 증가: -2
        tracker += 2.0   # 값을 제자리에서 즉시 변경합니다 (+= 제자리 버전)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → 새 객체, 원본은 변경되지 않음
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #각 산술 연산자 → 새 ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool은 bool(get_value())와 동일합니다
        win.play(Wait(1.6))   # 1.6초 정지
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 표시기 라벨은 매 프레임 `get_value()`를 호출하여 현재 값을 표시하므로 두 애니메이션(0→5, 그 다음 -2)이 스크롤되는 숫자처럼 보입니다; 그런 다음 `tracker += 2.0`이 값을 **제자리에서** 즉시 변경합니다 — 숫자가 한 프레임 내에 3.0에서 5.0으로 점프합니다. 콘솔 출력은 산술 연산을 검증합니다: `tracker * 3`, `tracker - 1`, `/ // % **` 모두 **새** `ValueTracker`를 반환하고 (원본은 여전히 5.0을 유지), `bool(tracker)`는 `bool(get_value())`와 동일합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> 참고: `tracker += 1.5`와 `tracker = tracker + 1.5`는 완전히 다른 의미입니다: 전자는 원본 객체를 **제자리에서** 수정하고(연결된 업데이터가 여전히 이를 참조), 후자는 새 객체로 교체합니다 — 이전 참조는 계속 이전 값을 읽게 되며, 이는 "숫자가 움직이지 않는" 가장 흔한 사고입니다.
>
> 가장 흔한 관용구는 시간 기반 업데이터 내부에서 `tracker += dt`입니다.

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | 시작 / 끝 상태 (보통 임시 `ValueTracker`들) |
| `alpha` | `float` | — | 0 = 시작, 1 = 끝 |
| `path_func` | callable | `straight_path()` | 보간 경로 |

> **반환값**: 객체 자신. `Mobject.interpolate`를 오버라이드하며 **점 배열**만 보간합니다 (`ValueTracker`에는 색상 개념이 없습니다).

#### 예제: 보간된 상태를 즉시 가져오기

4로 애니메이션한 후, `interpolate(ValueTracker(0), ValueTracker(2), 0.5)`는 값을 즉시 1.0(0과 2의 중점)으로 설정합니다 — 표시기가 한 프레임에 점프합니다.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        tracker = ValueTracker(0.0)   # 숫자 트래커
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # 매 프레임 값을 읽어 표시합니다
        self.add(lbl, tracker)   # 씬에 추가합니다
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # 먼저 4.0으로 애니메이션합니다
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # 0과 2의 0.5 지점 보간을 직접 가져옵니다 (즉시)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # 1.6초 정지
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 표시기가 애니메이션과 함께 먼저 0에서 4.0으로 스크롤됩니다.

그런 다음 `interpolate`는 두 개의 임시 `ValueTracker`(0과 2)를 사용하여 `alpha=0.5`에서 중점을 계산하고 이 객체의 값을 **즉시** 1.0으로 설정합니다 — 숫자가 한 프레임 내에 4.0에서 1.0으로 점프합니다.

이것은 두 `ValueTracker`를 변환할 때 `Transform`이 내부적으로 하는 일과 정확히 같습니다; 수동으로 호출하는 것은 "중간 값을 직접 설정"하는 경우에 적합합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> 참고: `interpolate`는 즉시 함수입니다; 연속적인 전환을 위해서는 `animate`를 `Transform`에 넘기세요.
>
> 두 임시 객체 `ValueTracker(0)` / `ValueTracker(2)`는 생성 후 버려집니다; 점 배열만 사용됩니다.

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | 초기 복소수 값 |

> **반환값**: 새로운 `ComplexValueTracker`. **복소수** 매개변수를 추적하며 값을 내부적으로 `[실수부, 허수부, 0]`으로 저장하므로 `dot.move_to(ct.points)`가 기하학적 위치로 사용할 수 있습니다. `get_value -> complex`와 `set_value(value) -> Self`를 오버라이드합니다.
>
> 상속된 산술 연산자는 0.21에서 **사용 불가능함이 확인**되었습니다 (`tracker * 1j` / `tracker + 1` 모두 `TypeError: float argument must be a string or a real number, not 'complex'` 발생), 두 엔진 모두에서 업스트림 동작과 일치합니다.

#### 예제: 좌표로서의 복소수

`ComplexValueTracker(-2 + 1j)`에서 시작하여 파란 점이 업데이터로 `ct.points`를 직접 따라갑니다; `animate.set_value(3 + 2j)`는 점을 (-2, 1)에서 (3, 2)로 부드럽게 이동시킵니다.

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        ct = ComplexValueTracker(-2 + 1j)   # 복소수 트래커: 값은 내부적으로 [실수부, 허수부, 0]으로 저장됩니다
        cdot = Dot(color=BLUE, radius=0.12)   # 파란 점
        cdot.add_updater(lambda x: x.move_to(ct.points))   # 점이 내부 좌표를 직접 따라갑니다
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # 따라가기 중지
        print("ct.get_value() =", ct.get_value())   #3+2j
        #시연 불가: ct * 1j / ct + 1 같은 산술 연산
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # 1.6초 정지
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `ComplexValueTracker(-2 + 1j)`는 값을 점 좌표에 `[실수부, 허수부, 0]`으로 저장하고, 파란 점의 업데이터가 `move_to(ct.points)`를 직접 호출합니다 — 복소수가 말 그대로 화면 좌표입니다.

`ct.animate.set_value(3 + 2j)`는 1.7초 동안 실수부를 -2에서 3으로, 허수부를 1에서 2로 끌어당기고, 파란 점이 직선을 따라 오른쪽 위로 부드럽게 날아갑니다; 값 변경이 끝나면 따라가기가 중지되고 `ct.get_value()` (`3+2j`)가 출력됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> 시연 불가: `ComplexValueTracker`의 산술 연산 `ct * 1j` / `ct + 1` / `ct * 2` — **업스트림 동작**: `TypeError: float argument must be a string or a real number, not 'complex'` (실수 점 좌표에 저장된 복소수 스칼라가 float로 다시 읽힙니다).
>
> `set_value` / `get_value` / `.animate`는 모두 정상 작동하며 이 페이지의 다른 모든 매개변수가 렌더링되었습니다; 복소수 산술이 필요하다면 `get_value`를 가져와 직접 계산하고 `set_value`로 되돌리세요.

---

관련: [업데이터](08-업데이터-Mobject의-메서드.md) | [업데이터 유틸리티](08b-업데이터-유틸리티-모듈-레벨.md)