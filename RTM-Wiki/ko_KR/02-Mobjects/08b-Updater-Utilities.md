# 업데이터 유틸리티 (모듈 레벨)

`manim.animation.updaters`가 제공하는 모듈 레벨 편의 함수입니다. 한 줄로 다시 그리기, 일정한 평행 이동/회전, 애니메이션을 업데이터로 바꾸기를 지원합니다.

## 매개변수

### always_redraw

```python
def always_redraw(func: Callable[[], M]) -> M
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | 매개변수 없는 콜러블 | — | 새로운 `Mobject`를 반환하는 팩토리 함수 |

> **반환값**: 업데이터가 이미 부착된 `Mobject`(즉, `func()`의 첫 결과)입니다. 그냥 `self.add(...)` 하면 됩니다. `ValueTracker`가 "현재 값에 의존하는 도형"을 움직이게 하는 표준 방식입니다. 매 프레임 팩토리가 다시 실행되고 그 결과가 `become` 됩니다.

#### 예제: 트랙 위의 점

`ValueTracker`가 트랙을 따라 움직이고, `always_redraw`가 매 프레임 현재 값으로 점을 다시 그립니다. 점의 위치는 숫자를 실시간으로 따라갑니다.

```python
from real_time_manim import Scene, Line, Dot, ValueTracker, \
    RED, GREY, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import always_redraw

class AlwaysRedrawDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        alpha = ValueTracker(0.0)   # 값 추적기
        track = Line(LEFT * 3.0, RIGHT * 3.0, color=GREY)   # 트랙 조각
        self.add(track)   # 씬에 추가합니다
        bead = always_redraw(lambda: Dot(color=RED, radius=0.12).move_to(LEFT * 3.0 + alpha.get_value() * RIGHT))   # 매 프레임 현재 값으로 점을 다시 그립니다
        self.add(bead)   # 씬에 추가합니다 (반환값은 업데이터가 부착된 객체입니다)
        win.play(alpha.animate.set_value(6.0), run_time=1.0)   # 추적기를 움직입니다: 점이 트랙을 따라 일정하게 이동합니다
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 회색 트랙은 `x=-3`에서 `x=+3`까지 이어집니다. `ValueTracker`가 0에서 6으로 애니메이션되는 동안 `always_redraw(lambda: Dot(...))`는 **매 프레임마다** 완전히 새로운 점을 만들고, 그 위치는 `alpha.get_value()`로 계산되어 이전 점에 `become` 됩니다.

효과는 트랙을 따라 일정하게 미끄러지는 빨간 점입니다. 숫자가 변하고 도형이 그 자리에서 항상 계산되어 그려집니다. 이것이 "변하는 값에 의존하는 도형"의 표준 자세입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_redraw.mp4" controls width="560"></video>

> 참고: 팩토리 함수는 **새 객체**를 반환해야 하며 매 프레임 실행되므로, 무거운 작업(매번 `Text` 생성 등)을 넣지 마세요.
>
> `always_redraw`에서 나온 객체는 `play` 애니메이션(예: `TransformFromCopy`)에 바로 넣을 수도 있습니다. 내부적으로는 그냥 `add_updater` + `become`입니다.

### always / f_always (모듈 레벨 함수)

```python
def always(method: Callable, *args, **kwargs) -> Mobject
def f_always(method: Callable[[M], None], *arg_generators, **kwargs) -> M
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `method` | 바운드 메서드 | — | `Mobject` 인스턴스의 메서드여야 하며, 그렇지 않으면 단언이 실패합니다 |
| `*args` | 임의 | — | 고정 매개변수로, 부착 시점에 한 번 평가됩니다 (`always` 전용) |
| `*arg_generators` | 매개변수 없는 콜러블 | — | 매 프레임 한 번 호출되어 대상 메서드에 전달되는 인자 생성기입니다 (`f_always` 전용) |

> **반환값**: 메서드가 속한 `Mobject`입니다. `Mobject.always` 프로퍼티와 이름은 같지만 **다른 것입니다**. `always`의 매개변수는 부착 시점에 한 번 평가되고, `f_always`의 매개변수는 매 프레임 평가됩니다. 이것이 둘의 유일한 차이입니다.

#### 예제: 줄마다 따라다니는 라벨 하나

`always(tag.next_to, sq, UP, ...)`는 노란 라벨을 정사각형 위에 영구적으로 유지합니다. `f_always(tag2.next_to, lambda: sq, lambda: DOWN, ...)`는 인자 생성기를 사용해 초록 라벨을 아래에 유지합니다.

```python
from real_time_manim import Scene, Square, Text, \
    BLUE, YELLOW, GREEN, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import always, f_always

class AlwaysFnDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        sq = Square(color=BLUE, side_length=1.2).shift(LEFT * 3.0)   # 파란 정사각형
        self.add(sq)   # 씬에 추가합니다
        tag = Text("always", font_size=24, color=YELLOW)   # 위쪽 라벨
        always(tag.next_to, sq, UP, buff=0.3)   # always: 매개변수는 부착 시점에 한 번 평가됩니다 (참조는 계속 동작합니다)
        self.add(tag)   # 씬에 추가합니다
        tag2 = Text("f_always", font_size=24, color=GREEN)   # 아래쪽 라벨
        f_always(tag2.next_to, lambda: sq, lambda: DOWN, buff=0.3)   # f_always: 인자 생성기가 매 프레임 다시 평가됩니다
        self.add(tag2)   # 씬에 추가합니다
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=0.8)   # 두 라벨이 위아래에서 계속 따라갑니다
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 파란 정사각형 위의 노란 라벨은 `always(tag.next_to, sq, UP, buff=0.3)`으로 부착됩니다. 매개변수 `sq`는 참조이므로 부착 시점에 한 번 평가해도 충분합니다(매 실행마다 위치를 새로 읽습니다).

아래의 초록 라벨은 `f_always`를 사용하며, 참조는 `lambda: sq`, 방향은 `lambda: DOWN`으로 작성되어 전달되기 전에 매 프레임 한 번씩 호출됩니다.

정사각형이 오른쪽으로 이동하는 0.8초 동안 두 라벨은 위와 아래에서 끝까지 따라갑니다. 일상적으로는 둘 다 잘 동작하지만, "매 프레임 다른 참조/방향"이 필요할 때는 `f_always`만 가능합니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_fn.mp4" controls width="560"></video>

> 참고:
>
> - `always`에 전달하는 것은 **바운드 메서드**여야 합니다 (`Tag.next_to`가 아니라 `tag.next_to`). 잘못 전달하면 `assert_is_mobject_method`가 `AssertionError`를 발생시킵니다.
> - 매개변수는 부착 순간의 값을 유지합니다. 값이 변하는 경우에는 `f_always`를 사용하세요.
> - 이것과 `Mobject.always` 프로퍼티([업데이터](08-Updaters.md) 참조)는 거의 동일한 동작을 하는 별개의 구현입니다.

### always_shift / always_rotate

```python
def always_shift(mobject: M, direction: Vector3DLike = RIGHT, rate: float = 0.1) -> M
def always_rotate(mobject: M, rate: float = 20 * DEGREES, **kwargs) -> M
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 이동/회전되는 객체 |
| `direction` | 벡터 | `RIGHT` | 평행 이동 방향 (정규화되므로 크기는 중요하지 않습니다) |
| `rate` | `float` | `0.1` / `20 * DEGREES` | 초당 이동 거리 / 초당 회전 각도 |
| `**kwargs` | `Any` | — | `always_rotate` 전용: `Mobject.rotate`로 전달됩니다 (예: `about_point=`) |

> **반환값**: 해당 객체입니다. 각각 시간 기반 업데이터를 부착합니다. 객체는 **자신도 모르게** 일정하게 이동/회전하며, `play`되지 않고 씬 시간에 따라 진행됩니다. `clear_updaters()`로 멈춥니다. 예제는 `assert_is_mobject_method`(전달된 것이 바운드 `Mobject` 메서드인지 확인하는 인자 검사 헬퍼이며 `None`을 반환합니다)도 시연합니다.

#### 예제: 동시에 이동하고 회전하기

초록 삼각형은 `always_shift`(초당 오른쪽으로 1 이동)와 `always_rotate`(초당 90°)를 모두 부착하여 1.2초 동안 동시에 이동하고 회전하며, `clear_updaters()`가 둘을 함께 멈춥니다.

```python
from real_time_manim import Scene, Triangle, \
    GREEN, UP, DOWN, LEFT, RIGHT, PI
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import always_shift, always_rotate, assert_is_mobject_method

class AlwaysShiftRotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        tri = Triangle(color=GREEN).set_fill(GREEN, opacity=1).scale(0.8).shift(DOWN * 1.5 + LEFT * 3.0)   # 초록 삼각형
        self.add(tri)   # 씬에 추가합니다
        assert_is_mobject_method(tri.shift)   # 인자 검사 헬퍼: Mobject의 바운드 메서드인지 확인합니다 (None 반환)
        print("assert_is_mobject_method -> None")
        always_shift(tri, direction=RIGHT, rate=1.0)   # 일정한 오른쪽 평행 이동: 초당 1.0 유닛
        always_rotate(tri, rate=PI / 2)   # 일정한 자체 회전: 초당 90도
        win.play(Wait(1.2))   # 동시에 이동하고 회전합니다
        tri.clear_updaters()   # 두 업데이터를 함께 멈춥니다
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 꽉 찬 초록 삼각형은 `always_shift(direction=RIGHT, rate=1.0)`와 `always_rotate(rate=PI / 2)`를 부착합니다. 두 **독립적인** 시간 기반 업데이터가 동시에 구동되므로, 1.2초 동안의 `Wait` 중에 오른쪽으로 1.2유닛 이동하면서 시계 방향으로 약 108° 회전합니다.

`play`도, 애니메이션 클래스도 없습니다. 모든 것이 매 프레임 렌더 루프에 의해 구동되며 `clear_updaters()`가 둘 다 멈춥니다. `assert_is_mobject_method(tri.shift)`는 이 함수들이 내부적으로 사용하는 인자 검사를 시연합니다(`None` 반환).

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-always_shift_rotate.mp4" controls width="560"></video>

> 참고: 여러 `always_*` 호출은 중첩됩니다(각각이 자체 업데이터입니다). `always_rotate`는 기본적으로 자신의 중심을 기준으로 회전합니다. 다른 곳을 기준으로 회전하려면 `about_point=`를 추가하세요.
>
> "잠시 가다가 잠시 멈추는" 동작이 필요하면 업데이터를 직접 부착/제거하거나 `animate` 애니메이션으로 전환해야 합니다.

### turn_animation_into_updater / cycle_animation

```python
def turn_animation_into_updater(animation: Animation, cycle: bool = False,
                                delay: float = 0, **kwargs) -> Mobject
def cycle_animation(animation: Animation, **kwargs) -> Mobject
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `animation` | `Animation` | — | 업데이터로 바꿀 애니메이션 (**`play`를 거치지 않습니다**) |
| `cycle` | `bool` | `False` | 영원히 반복할지 여부 (`cycle_animation`은 `cycle=True`의 줄임말입니다) |
| `delay` | `float` | `0` | 시작 전 지연 시간(초) |

> **반환값**: 애니메이션이 속한 `Mobject`입니다. `play`를 거치지 않고 씬 시간에 따라 자동으로 진행되며, 끝나면 업데이터를 제거합니다. (`cycle=True`면 손으로 `clear_updaters()` 하기 전까지 계속됩니다.)

#### 예제: 한 바퀴 회전 vs. 영원히 회전

왼쪽 블록의 `turn_animation_into_updater(Rotate(..., angle=TAU), cycle=False)`은 한 바퀴 돌고 스스로 멈춥니다. 오른쪽 블록의 `cycle_animation(...)`은 직접 멈추기 전까지 계속 돕니다.

```python
from real_time_manim import Scene, Square, \
    BLUE, ORANGE, UP, LEFT, RIGHT, TAU, Rotate
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import turn_animation_into_updater, cycle_animation

class AnimUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # manim 창 "self"를 RTM 창 "win"에 바인딩합니다
        sq = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + UP * 1.5)   # 왼쪽: 한 바퀴 돌고 끝납니다
        self.add(sq)   # 씬에 추가합니다
        turn_animation_into_updater(Rotate(sq, angle=TAU), cycle=False, delay=0)   # 애니메이션을 업데이터로 바꿉니다: 씬 시간에 따라 진행됩니다
        win.play(Wait(0.9))   # 스스로 한 바퀴 도는 모습을 지켜봅니다
        sq2 = Square(color=ORANGE, side_length=1.0).shift(RIGHT * 3.5 + UP * 1.5)   # 오른쪽: 영원히 반복합니다
        self.add(sq2)   # 씬에 추가합니다
        cycle_animation(Rotate(sq2, angle=TAU))   # cycle=True의 줄임말: 계속 돌아갑니다
        win.play(Wait(0.9))   # 계속 도는 모습을 지켜봅니다
        sq2.clear_updaters()   # 멈춥니다
        win.play(Wait(0.4))   # 0.4초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 두 정사각형은 각각 "애니메이션을 업데이터로 바꾸는" 한 형태를 사용합니다.

왼쪽 블록의 `Rotate` 애니메이션은 **`play`에 전달되지 않습니다.** 대신 `turn_animation_into_updater(...)`가 이를 업데이터로 바꿉니다. 즉, 씬 시간에 맞춰 스스로 회전하며 한 바퀴(`TAU`) 후 자동으로 끝납니다. 오른쪽 블록은 `cycle_animation(...)`(즉 `cycle=True`)을 사용해 영원히 반복하므로 같은 0.9초 동안 진행할 만큼 진행하고, `clear_updaters()`가 마침내 직접 멈춥니다.

"배경에서 계속 회전/깜빡이기"처럼 `play`를 차지하고 싶지 않은 효과에 좋습니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/08b-Updater-Utilities-anim_updater.mp4" controls width="560"></video>

> 참고: 애니메이션 객체를 일단 전달했으면 **직접 `play`하지 마세요** (그러면 두 번 구동됩니다). `cycle=True`인 애니메이션은 반드시 직접 멈춰야 합니다.
>
> `delay=`를 사용하면 여러 애니메이션 업데이터의 시작 시점을 어긋나게 할 수 있습니다.

---

관련 항목: [업데이터](08-Updaters.md) | [업데이터 애니메이션](09-Updater-Animations.md) | [ValueTracker](10-ValueTracker.md)