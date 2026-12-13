# .animate 구문

객체에 대해 호출하는 "어떤 메서드든" 전환 애니메이션으로 만드는 것은 라이브 미리보기에서 가장 흔한 패턴입니다.

## 매개변수

### .animate (속성)

```python
def animate(**play_kwargs) -> _AnimationBuilder
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**play_kwargs` | `Any` | — | `.animate(...)` 바로 뒤에 오는 키워드는 **`Scene.play`의 매개변수가 아니라**, 애니메이션 객체가 생성된 후 그 객체에 `setattr`로 설정됩니다(`run_time=`, `rate_func=`, `lag_ratio=`…). 이 키워드는 **반드시 `.animate` 바로 뒤, 메서드 호출 앞에 와야 합니다**. |

> **반환값**: `Scene.play`가 최종적으로 애니메이션으로 바꾸는 `_AnimationBuilder`입니다. `mob.set_fill(RED)`는 즉시 변경되고, `mob.animate.set_fill(RED)`는 전환 애니메이션을 재생합니다. 여러 메서드를 연결해 **하나의** 애니메이션으로 만들 수 있습니다.

**흔한 함정 세 가지**

1. 같은 객체는 하나의 `play`에 한 번만 등장할 수 있습니다. 두 개의 애니메이션으로 나누지 말고 `m.animate.shift(RIGHT).rotate(PI)`처럼 작성하세요.
2. `.animate`는 경로 애니메이션이 아니라 **점 사이의 선형 보간**입니다. 경로를 따라 이동하거나 각도로 연속 회전하려면 `MoveAlongPath` / `Rotate` / `Rotating`을 사용하세요.
3. `ValueTracker`의 연속적인 변화를 따라가려면 `.animate` 대신 업데이터를 사용하세요.

#### 예제: 이동, 체이닝, play 매개변수, `set`

빨간 사각형이 단순 이동을 하고, "scale + rotate"를 하나의 2단계 애니메이션으로 연결한 다음, `animate(run_time=..., rate_func=there_and_back)`로 play 매개변수를 전달합니다.

주황색 직사각형은 `animate`와 함께 `set`을 보여줍니다.

```python
from real_time_manim import Scene, Square, Rectangle, \
    RED, ORANGE, DOWN, LEFT, RIGHT, PI, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimateBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        s = Square(color=RED, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   # 빨간 사각형
        self.add(s)   # 씬에 추가
        win.play(s.animate.shift(RIGHT * 1.6), run_time=0.5)   # 가장 평범한 ".animate": 이동
        win.play(s.animate.scale(1.5).rotate(PI / 6), run_time=0.6)   # 체이닝: 두 단계가 하나의 애니메이션
        win.play(s.animate(run_time=0.8, rate_func=there_and_back).shift(DOWN), run_time=0.8)   # ".animate" 바로 뒤의 play 매개변수
        rect = Rectangle(width=2.0, height=1.0, color=ORANGE, fill_opacity=0.6).shift(RIGHT * 3.5)   # 주황색 직사각형
        self.add(rect)   # 씬에 추가
        win.play(rect.animate.set(width=5.0), run_time=0.5)   # animate와 함께 set: 목표 크기로 조정
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 빨간 사각형은 세 단계를 거칩니다.

- `animate.shift`: 가장 평범한 사용법인 이동입니다.
- `animate.scale(1.5).rotate(PI / 6)`: 크기 조절과 회전을 **함께** 연결하여 하나의 애니메이션이 둘 다 부드럽게 수행합니다(두 개의 play로 나누면 먼저 회전하고 나중에 크기가 조절되어 완전히 다른 모습이 됩니다).
- `animate(run_time=0.8, rate_func=there_and_back).shift(DOWN)`: `.animate` 바로 뒤에 play 매개변수를 두어 사각형이 내려갔다가 돌아옵니다.

오른쪽의 주황색 직사각형은 `rect.animate.set(width=5.0)`을 보여줍니다. 이는 (배율이 아니라) **목표 크기**로 조정하는 전환 애니메이션입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-animate.mp4" controls width="560"></video>

> 참고:
>
> - `.animate(...)`의 괄호 안 매개변수는 애니메이션 객체에 `setattr`로 설정할 수 있는 속성만 **받습니다**(`run_time` / `rate_func` / `lag_ratio` / `reverse_rate_function`…). 메서드의 인자 위치에 넣으면 메서드 인자가 됩니다. `animate.shift(2)`와 `animate(run_time=2)`는 완전히 다른 것입니다.
> - 체이닝된 메서드는 순서대로 실행되며, `run_time`은 **전체 체인**의 총 지속 시간입니다.
> - `lag_ratio=0.3`은 **하위 객체가 없는** 객체에는 효과가 없습니다. RTM은 이제 조용히 넘어가지 않고 이를 명시적으로 알리는 `UserWarning`을 발생시킵니다.

### override_animate (모듈 수준 데코레이터)

```python
def override_animate(method: types.MethodType) -> Callable[[types.MethodType], types.MethodType]
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `method` | 언바운드 메서드 | — | 재정의되는 메서드입니다(`Mobject` 하위 클래스에 정의됨). |

> **반환값**: 데코레이터입니다. 사용자 정의 메서드에 대해 "`.animate`로 호출할 때 어떤 애니메이션을 재생할지"를 지정합니다. 데코레이트된 메서드는 `Animation`을 반환하며, `.animate.method(...)`는 "직접 실행 후 보간" 대신 해당 애니메이션을 재생합니다. **제한 사항**: 재정의된 메서드는 같은 `.animate`에서 다른 메서드와 체이닝될 수 **없습니다**.

#### 예제: 일반 호출 vs. `.animate` 호출

`PulseSquare`는 일반 메서드 `pulse`(직접, 즉시 크기를 조절)를 정의하고 `@override_animate(pulse)`를 통해 `Transform` 애니메이션과 짝을 이룹니다.

왼쪽 블록은 직접 호출되어 즉시 커지고, 오른쪽 블록은 `.animate`를 통해 호출되어 부드럽게 커집니다.

```python
from real_time_manim import Scene, Square, \
    PURPLE, LEFT, RIGHT, Transform, override_animate
from real_time_manim.vulkan_bind import MLWindow, Wait

class PulseSquare(Square):   # 사용자 정의 하위 클래스: 일반 메서드를 전용 애니메이션과 짝지음
    def pulse(self, scale_factor):   # 일반 호출: 직접(즉시) 크기 조절
        self.scale(scale_factor)

    @override_animate(pulse)   # ".animate" 호출 시 "pulse"가 어떤 애니메이션을 재생할지 지정
    def _pulse_animation(self, scale_factor, anim_args=None):   # 매개변수는 원래 메서드와 일치하며 anim_args 추가
        if anim_args is None:
            anim_args = {}
        target = self.copy().scale(scale_factor)   # 목표 모양
        return Transform(self, target, **anim_args)   # 애니메이션 반환: 부드럽게 형태 변환


class OverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        ds = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.5)   # 왼쪽: 직접 호출
        ds2 = PulseSquare(color=PURPLE, side_length=1.2, fill_opacity=0.6).shift(RIGHT * 3.5)   # 오른쪽: animate를 통해 호출
        self.add(ds, ds2)   # 씬에 추가
        ds.pulse(1.4)   # 직접 호출 → 일반 메서드를 통과(즉시 커짐)
        win.play(Wait(0.5))   # 즉시 변경 확인
        win.play(ds2.animate.pulse(1.4), run_time=0.6)   # ".animate" 호출 → 반환된 애니메이션으로 대체(부드러움)
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `PulseSquare.pulse(1.4)`는 보통 '직접 `scale`'일 뿐입니다. 왼쪽 블록은 직접 호출되어 한 프레임 안에 커집니다.

같은 클래스에서 `@override_animate(pulse)`로 데코레이트된 메서드는 '`.animate` 호출 시 무엇을 재생할지'를 정의합니다. 오른쪽 블록의 `ds2.animate.pulse(1.4)`가 이를 실행하고, 크기 조절 후의 스냅샷인 `Transform`을 반환하여 오른쪽 블록이 **부드럽게** 커집니다. 하나의 메서드, 두 가지 호출 스타일, 두 가지 동작 — 이것이 override의 핵심입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-override.mp4" controls width="560"></video>

> 참고:
>
> - 데코레이터 메서드(밑줄로 시작하는 `_xxx_animation`)의 시그니처는 원래 메서드의 매개변수에 `anim_args`(`.animate(...)` 안의 play 매개변수)를 더한 형태입니다. 반환값은 반드시 `Animation`이어야 합니다.
> - 재정의된 메서드는 같은 `.animate` 체인에서 다른 메서드와 섞일 수 **없습니다**(오류가 발생하거나 재정의가 무시됩니다).
> - 직접 호출은 항상 원래 구현을 통과합니다. 이 데코레이터로 두 동작을 구분하여 함께 유지하세요.

### add_animation_override / animation_override_for (클래스 메서드)

```python
def add_animation_override(animation_class: type[Animation],
                           override_func: FunctionOverride) -> None
def animation_override_for(animation_class: type[Animation]) -> FunctionOverride | None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | 교체될 애니메이션 클래스입니다(예: `FadeIn`). |
| `override_func` | 호출 가능 객체 | — | 생성자의 매개변수를 받아 새 애니메이션을 반환하는 함수입니다. |

> **반환값**: 전자는 `None`, 후자는 등록된 함수 또는 `None`입니다. "이 하위 클래스에 대한 애니메이션 클래스의 교체 구현"을 프로그래밍 방식으로 등록/조회합니다. 이는 `@override_animate` 아래 계층입니다. 이는 **현재 클래스에만 적용**되며(하위 클래스에는 적용되지 않음), 같은 애니메이션 클래스를 두 번 등록하면 `MultiAnimationOverrideException`이 발생합니다.

#### 예제: FadeIn을 FadeOut으로 등록

`FlashSquare`에 대해 '`FadeIn`이 `FadeOut`이 되도록' 등록합니다. 레지스트리 조회 결과를 출력하고, `FadeIn(sq)`을 재생하면 실제로는 페이드아웃이 수행되어 보이던 사각형이 그 자리에서 사라집니다.

```python
from real_time_manim import Scene, Square, \
    TEAL, FadeIn, FadeOut, Transform
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlashSquare(Square):   # 레지스트리를 위한 단순 전달 클래스
    pass


class AddOverrideDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        FlashSquare.add_animation_override(FadeIn, lambda mobject, **kwargs: FadeOut(mobject))   # 등록: FadeIn이 FadeOut이 됨
        print("override_for(FadeIn) =", FlashSquare.animation_override_for(FadeIn))   # 조회: 등록된 함수 가져오기
        print("override_for(Transform) =", FlashSquare.animation_override_for(Transform))   # 등록된 적 없음: None
        sq = FlashSquare(color=TEAL, side_length=1.4, fill_opacity=0.7)   # 청록색 사각형
        self.add(sq)   # 씬에 추가
        win.play(FadeIn(sq), run_time=0.6)   # 코드는 FadeIn이지만 레지스트리가 FadeOut으로 교체(보이는 객체가 그 자리에서 페이드아웃)
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 총 세 단계입니다.

- 먼저 `FlashSquare` 클래스에 규칙을 등록합니다 — "이 클래스가 `FadeIn`을 만나면 `FadeOut`을 반환하는 함수로 교체한다".
- `animation_override_for(FadeIn)`은 방금 등록한 함수를 조회하고, `animation_override_for(Transform)`은 아무것도 찾지 못해 `None`을 반환합니다.
- 그런 다음 **이미 화면에 있는** 청록색 사각형을 `win.play(FadeIn(sq))`으로 재생합니다. 레지스트리가 적용되어 실제로는 `FadeOut`이 실행되고 사각형이 페이드아웃하며 그 자리에서 사라집니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/07-animate-Syntax-add_override.mp4" controls width="560"></video>

> 참고: 등록은 **클래스 수준**이며 **하위 클래스에는 상속되지 않습니다**. 같은 애니메이션 클래스를 두 번 등록하면 `MultiAnimationOverrideException`이 발생합니다(변경 전에 기존 항목을 제거하세요).
>
> 이 API는 `@override_animate`보다 저수준입니다. **애니메이션 클래스별로** 교체하는 반면, `@override_animate`는 **메서드별로** 교체합니다. 일상적인 사용자 정의 애니메이션에는 후자를 권장합니다.

---

관련: [복사, 파생 및 상태](06-복사-파생-및-상태.md) | [업데이터 애니메이션](09-업데이터-애니메이션-클래스-Scene.play로-직접-재생.md)