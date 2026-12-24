# 대기, 속도 및 배속: Wait / ChangeSpeed / Animation

"wait and rate"에 분류된 클래스들:

- `Wait`: 순수 대기.
- `ChangeSpeed`: 시간 백분율로 임의의 애니메이션에 속도 배율을 할당합니다.
- `Animation`: 기본 클래스로, 자리 표시자로 직접 인스턴스화됩니다.

세 가지 모두 렌더링이 측정되었습니다 (`Wait`는 RTM 자체 구현을 사용하고; `ChangeSpeed`는 `window/patches.py`의 `_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter`에 의해 브리지되며 (`compat.py`에는 없음); `Animation`은 타임라인을 통해 렌더링된 manim 기본 클래스입니다). 동일 씬에서 8가지 `rate_func` 비교도 포함되어 있습니다.

## 매개변수

### `Wait`

```python
Wait(run_time=1, stop_condition=None, frozen_frame=None, rate_func=linear, **kwargs)
```

`Wait(Animation)`을 상속합니다. "아무것도 하지 않는" 애니메이션입니다: `run_time`초 동안 순수하게 기다립니다.

`stop_condition`은 매 프레임 평가되는 인자 없는 함수로, 참 값을 반환하면 일찍 종료됩니다; `frozen_frame`은 정지 프레임으로 렌더링할지 여부를 제어합니다 (`None`은 씬이 자동으로 결정하도록 하고, `False`는 업데이터가 계속 실행되도록 합니다). `Wait`을 명시적으로 구성해야 하는 경우는 **`Succession`/`AnimationGroup` 타임라인에 배치**하려는 경우뿐입니다.

관련 API: `Scene.wait(duration=1.0, stop_condition=None, frozen_frame=None)`, `Scene.pause(duration)`, `Scene.wait_until(stop_condition, max_time=60)`.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `run_time` | `float` | `1` | 대기 시간(초) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 매 프레임 평가되는 종료 조건; 참일 때 일찍 종료합니다; **`frozen_frame=True`와 함께 주면 `ValueError`가 발생합니다** (manim과 동일한 오류). RTM 자체 `Wait`도 이를 지원합니다. [재생과 대기](../../01-씬과-카메라/씬/03-재생과-대기-play-wait-계열.md) 참고 |
| `frozen_frame` | `bool \| None` | `None` | 프레임을 정지할지 여부; `None`은 자동으로 결정합니다 (씬에 업데이터가 전혀 없으면 정지하고, 그렇지 않으면 진행합니다); `True`인 동안 업데이터는 절대 구동되지 않고 화면이 정지됩니다 |
| `rate_func` | `Callable` | `linear` | 대기 중 진행 함수 (보통 변경할 필요 없음 — 대기 중에는 화면에 보간할 것이 없습니다) |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수 |

> **반환값**: `Animation` (`play`에 전달하거나 `Succession`/`AnimationGroup` 타임라인에 배치).

#### 예제: 1.7초 run_time 순수 대기

파란 사각형이 `Wait(1.7)`로 1.7초 동안 멈추고, 주위에 `FadeIn`/`FadeOut`으로 씬에 들어오고 나갑니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-Wait", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 표시

        lab = Text("win.play(Wait(1.7))   # run_time=1.7s",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        sq = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).next_to(lab, DOWN, buff=0.6)   # 대기 중 파란 사각형
        txt = Text("waiting...", font_size=30, color=GREY_B).next_to(sq, DOWN, buff=0.4)   # 대기 힌트 텍스트
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), FadeIn(txt), run_time=0.9)   # 라벨과 사각형 페이드 인
        win.play(Wait(1.7))   # 매개변수 "run_time": 아무것도 하지 않고 1.7초 대기
        win.play(FadeOut(VGroup(lab, sq, txt)), run_time=0.9)   # 전체 그룹 페이드 아웃으로 마무리
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 라벨이 페이드 인된 후, `win.play(Wait(1.7))`가 1.7초 동안 정지합니다 — `run_time`이 정지하는 초 수이며, 화면은 정지되고 아무 일도 일어나지 않습니다. 그런 다음 전체 그룹이 페이드 아웃되어 마무리됩니다.

대기 전후의 0.9초 페이드 인/아웃이 결과가 안정적으로 보이게 합니다.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-wait.mp4" controls width="560"></video>

### `ChangeSpeed`

```python
ChangeSpeed(anim, speedinfo, rate_func=None, affects_speed_updaters=True, **kwargs)
```

`ChangeSpeed(Animation)`을 상속하며, `animation/speedmodifier.py`에서 가져옵니다; RTM 측에서는 **`window/patches.py`** 에 의해 연결됩니다 (`_sm.prepare_animation = _patched_prepare_animation` + `_RtmAnimationAdapter`가 RTM 자체 하위 애니메이션을 manim의 `ChangeSpeed`로 브리지합니다 — **`compat.py`에는 없음**).

**다른 애니메이션에 속도 변경 추가**: `run_time`의 백분율로 주어진 노드에서 서로 다른 속도 배율을 지정합니다 (`1` = 보통, `0.1` = 슬로 모션, `0` = 정지). 노드 사이는 부드럽게 전환됩니다. 내부적으로 하위 애니메이션의 `rate_func`를 다시 쓰고 새 타임라인에서 총 지속 시간을 다시 계산합니다.

`affects_speed_updaters=True`인 `ChangeSpeed`는 한 번에 하나만 재생할 수 있으며, 그렇지 않으면 `AssertionError`가 발생합니다.

정적 메서드 `ChangeSpeed.add_updater(mobject, update_function, index=None, call_updater=False)`: 이것으로 추가된 업데이터만 속도 변경에 반응합니다 (함수 시그니처가 `dt`를 받을 때, 속도 변경된 `dt`가 주입됩니다).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `anim` | `Animation \| _AnimationBuilder` | — | 속도가 변경될 애니메이션 (`AnimationGroup`은 하위 애니메이션별로 처리되어 그대로 다시 구축됩니다) |
| `speedinfo` | `dict[float, float]` | — | `{시간 백분율: 속도 배율}`. 예: `{0.3:1, 0.6:0.1, 1:1}`; 누락된 `0`은 `1`로, 누락된 `1`은 마지막 배율로 채워집니다 |
| `rate_func` | `Callable \| None` | `None` | 래핑된 애니메이션의 속도 함수를 재정의합니다 (`None`이면 자체 함수 사용) |
| `affects_speed_updaters` | `bool` | `True` | `ChangeSpeed.add_updater`로 추가된 업데이터도 속도 변경을 따를지 여부 |
| `**kwargs` | `Any` | — | `Animation` 공통 매개변수 (`run_time`은 새 타임라인에서 내부적으로 계산됩니다) |

> **반환값**: `Animation` (`play`에 전달).

#### 예제: 백분율 speedinfo, 충돌하는 두 점

두 개의 충돌하는 점이 각각 1초 이동을 실행하고 (`AnimationGroup`이 동시에 시작), `ChangeSpeed`로 감싸 진행 백분율에 따라 속도를 조절합니다: 처음 30%는 보통 속도, 중간은 0.25배 슬로 모션, 끝은 2배 빨리 감기.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ChangeSpeed", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 표시

        lab3 = Text("ChangeSpeed(AnimationGroup(a.shift, b.shift),",
                    font_size=30, color=GREY_B)
        lab4 = Text("  speedinfo={0.3:1, 0.5:0.25, 1:2}, rate_func=linear)",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab3, lab4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄 시그니처 라벨
        a = Dot(radius=0.14, color=RED).move_to(LEFT * 3.2 + DOWN * 1.2)
        b = Dot(radius=0.14, color=BLUE).move_to(RIGHT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(a, b, trk)), run_time=0.9)   # 라벨과 충돌하는 두 점 페이드 인
        win.play(ChangeSpeed(
            AnimationGroup(a.animate(run_time=1.7).shift(RIGHT * 6.4),
                           b.animate(run_time=1.7).shift(LEFT * 6.4)),
            speedinfo={0.3: 1, 0.5: 0.25, 1: 2},   # 매개변수 "speedinfo": 처음 30%는 보통 속도, 중간은 0.25배, 끝은 2배
            rate_func=linear,                      # 매개변수 "rate_func"
            affects_speed_updaters=True))          # 매개변수 "affects_speed_updaters"
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 빨간 점과 파란 점이 서로를 향해 이동하며, `speedinfo={0.3: 1, 0.5: 0.25, 1: 2}`가 진행 백분율에 따라 속도를 조절합니다 — 처음 30%는 보통 속도, 30%에서 50%까지는 0.25배 슬로 모션으로 떨어져 (눈에 띄는 일시 정지), 그 후 50%를 지나 끝까지 2배 빨리 감습니다.

`rate_func=linear`는 각 구간 내 속도를 일정하게 유지하여 이징이 없습니다.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed.mp4" controls width="560"></video>

#### 예제: add_updater로 부착된 업데이터가 속도 변경을 따릅니다

노란 점의 변위는 애니메이션으로 재생되지 않고 `ChangeSpeed.add_updater`로 부착된 업데이터가 `dt`에 따라 누적합니다; `ChangeSpeed(Wait(2.5), ...)`로 감싸면 **업데이터조차 속도 변경을 따릅니다** — 0.15배 중간 구간 동안 노란 점이 거의 멈춥니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeSpeedUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ChangeSpeed-updater", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 표시

        lab5 = Text("ChangeSpeed.add_updater(m, fn)  +  ChangeSpeed(",
                    font_size=30, color=GREY_B)
        lab6 = Text("    Wait(2.5), speedinfo={0.3:1, 0.55:0.15, 1:1})",
                    font_size=30, color=GREY_B)
        lab = VGroup(lab5, lab6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄 시그니처 라벨
        m = Dot(radius=0.14, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.2)
        trk = Line(LEFT * 3.2 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.2, stroke_width=2, color=GREY_B)
        trk.set_stroke(opacity=0.4)
        win.play(FadeIn(lab, shift=DOWN), FadeIn(VGroup(m, trk)), run_time=0.9)   # 라벨과 트랙 페이드 인
        ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))   # 매개변수 "ChangeSpeed.add_updater": 속도 변경에 반응하는 업데이터 부착
        win.play(ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1},   # 매개변수 "speedinfo": 중간에 0.15배 슬로 모션
                             affects_speed_updaters=True))
        m.clear_updaters()   # 업데이터 제거
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 노란 점의 변위는 `ChangeSpeed.add_updater(m, lambda mob, dt: mob.shift(RIGHT * 3.4 * dt))`로 부착된 업데이터가 `dt`에 따라 누적하며, `ChangeSpeed(Wait(2.5), speedinfo={0.3: 1, 0.55: 0.15, 1: 1})`로 감쌉니다 — 처음 30%는 보통 속도 활주, 중간에 0.15배로 거의 정지, 그런 다음 다시 보통 속도로 끝까지 갑니다.

재생 후 `clear_updaters`가 업데이터를 제거합니다.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-changespeed_updater.mp4" controls width="560"></video>

> 참고:
>
> - `ChangeSpeed.speedinfo`의 키는 **진행 백분율** (0~1)이며 초가 아닙니다.
> - `affects_speed_updaters=True`는 한 번에 하나만 재생할 수 있으며, 여러 개를 겹치면 `AssertionError`가 발생합니다.
> - 자신의 업데이터가 속도 변경에 반응하려면 `ChangeSpeed.add_updater`로 부착해야 합니다; 일반 `add_updater`의 `dt`는 속도 변경의 영향을 받지 않습니다.

### `Animation` (직접 사용되는 기본 클래스)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth, reverse_rate_function=False,
          name=None, remover=False, suspend_mobject_updating=True, introducer=False, use_override=True)
```

모든 애니메이션의 기본 클래스이며, `animation/animation.py`에서 가져옵니다. 직접 인스턴스화하면 "**`run_time`초 동안 아무것도 바꾸지 않고 시간을 차지합니다**" (매 프레임 mobject를 자기 자신으로 보간합니다). 주로 `Succession`/`LaggedStartMap`에서 자리 표시자로 사용됩니다.

또한 사용자 정의 애니메이션의 시작점이기도 합니다: 이를 서브클래싱하고 `interpolate_mobject()`를 재정의하여 자신만의 애니메이션을 작성합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 작용할 객체 |
| `lag_ratio` | `float` | `0.0` | 다른 애니메이션과 결합될 때의 지연 비율 |
| `run_time` | `float` | `1.0` | 지속 시간(초) |
| `rate_func` | `Callable` | `smooth` | 진행 함수 |
| `reverse_rate_function` | `bool` | `False` | 진행 함수를 역방향으로 할지 여부 |
| `name` | `str \| None` | `None` | 애니메이션 이름 |
| `remover` | `bool` | `False` | 완료 시 씬에서 제거할지 여부 |
| `suspend_mobject_updating` | `bool` | `True` | 재생 중 mobject 자체 업데이터를 일시 중지할지 여부 |
| `introducer` | `bool` | `False` | 재생 전에 씬에 추가할지 여부 |
| `use_override` | `bool` | `True` | `override_animation` 재작성을 사용할지 여부 |

> **반환값**: `Animation`. 베어 `Animation`은 화면을 변경하지 않습니다; `name` / `lag_ratio` / `suspend_mobject_updating` / `introducer` / `use_override` / `reverse_rate_function`은 가시적 효과가 없습니다 ("시연 불가" 참조).

#### 예제: 2.0초 동안 기본 클래스 자리 표시자

베어 `Animation`은 아무것도 바꾸지 않고 2.0초를 차지합니다 — 초록 사각형은 전혀 움직이지 않으며, 이것이 타임라인에서 자리 표시자로 사용되는 방식입니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AnimationDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-Animation", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 표시

        lab = Text("Animation(sq, run_time=2.0, rate_func=linear)  # placeholder",
                   font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        sq = Square(side_length=1.3, color=GREEN).set_fill(GREEN, 0.5).next_to(lab, DOWN, buff=0.6)   # 자리 표시자로 가만히 있는 초록 사각형
        win.play(FadeIn(lab, shift=DOWN), FadeIn(sq), run_time=0.9)   # 라벨과 사각형 페이드 인
        win.play(Animation(sq, run_time=2.0, rate_func=linear))   # 매개변수 "mobject" / "run_time" / "rate_func": 2.0초 차지
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `Animation(sq, run_time=2.0, rate_func=linear)`가 매 프레임 초록 사각형을 자기 자신으로 보간합니다 — 화면에는 아무 일도 일어나지 않으며, 타임라인은 실제로 2.0초 경과합니다.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-animation.mp4" controls width="560"></video>

## 속도 함수 한눈에 보기

`rate_func`는 모든 애니메이션의 공통 매개변수입니다 (구문 및 기본값은 [공통 매개변수](../공통/01-애니메이션-수명-주기와-공통-생성자-매개변수.md) 참조).

동일한 이동 애니메이션을 가장 일반적으로 사용되는 8가지 속도 함수와 한 번에 비교합니다: 먼저 4가지 스무딩/임펄스 계열이 실행되고, 그런 다음 동일한 점들을 재설정하고 4가지 왕복/오버슈트 계열이 실행됩니다.

#### 예제: 동일한 이동 애니메이션 × 8가지 속도 함수

네 개의 색 점이 동일한 `dot.animate(run_time=1.8, rate_func=F).shift(RIGHT*6.4)`를 실행하며, `rate_func`만 변경합니다: 첫 번째 배치는 `linear` / `smooth` / `rush_into` / `rush_from`이고, 재설정 후 두 번째 배치는 `there_and_back` / `exponential_decay` / `squish(.35,.65)` / `wiggle`입니다.

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Dot, Line,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    Animation, AnimationGroup, ChangeSpeed, FadeIn, FadeOut, Write,
)
from real_time_manim import (
    exponential_decay, linear, rush_from, rush_into, smooth,
    squish_rate_func, there_and_back, wiggle,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-rate_func", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 표시

        cols = [RED, BLUE, GREEN, ORANGE]
        names1 = ["linear", "smooth", "rush_into", "rush_from"]
        funcs1 = [linear, smooth, rush_into, rush_from]
        lab1 = Text("dot.animate(run_time=2.9, rate_func=F).shift(RIGHT*6.4)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        tracks = VGroup()
        labels1 = VGroup()
        dots1 = []
        for i, nm in enumerate(names1):
            y = 0.55 - i * 1.15
            labels1.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * y))
            trk = Line(LEFT * 3.2 + UP * y, RIGHT * 3.2 + UP * y, stroke_width=2, color=GREY_B)
            trk.set_stroke(opacity=0.4)
            tracks.add(trk)
            dots1.append(Dot(radius=0.12, color=cols[i]).move_to(trk.get_start()))
        win.play(FadeIn(labels1), FadeIn(tracks), FadeIn(VGroup(*dots1)), run_time=0.9)   # 네 트랙이 자리 잡음
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs1)])   # 매개변수 "rate_func" x4: 동시에 실행하여 위치가 벌어짐
        win.play(Wait(0.9))   # 결과를 보기 위해 잠시 멈춤
        win.play(FadeOut(lab1), FadeOut(labels1), run_time=0.8)   # 라벨 교체
        for d in dots1:   # 애니메이션 없이 시작 위치로 되돌림: 속성을 직접 변경
            d.move_to(LEFT * 3.2 + UP * d.get_center()[1])
        names2 = ["there_and_back", "exponential_decay", "squish(.35,.65)", "wiggle"]
        funcs2 = [there_and_back, exponential_decay, squish_rate_func(linear, 0.35, 0.65), wiggle]
        labels2 = VGroup()
        for i, nm in enumerate(names2):
            labels2.add(Text(nm, font_size=26, color=cols[i]).move_to(LEFT * 5.6 + UP * (0.55 - i * 1.15)))
        lab2 = Text("reset: 4 more rate_funcs (round-trip / overshoot)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 두 번째 배치 시그니처 라벨
        win.play(FadeIn(lab2, shift=DOWN), FadeIn(labels2), run_time=0.8)   # 두 번째 배치 라벨 페이드 인
        win.play(*[d.animate(run_time=2.9, rate_func=f).shift(RIGHT * 6.4)
                   for d, f in zip(dots1, funcs2)])   # 매개변수 "rate_func" x4: 왕복 / 감쇠 / 스퀴시 / 흔들림
        win.play(Wait(1.6))   # 1.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 개의 색 점이 네 개의 트랙에서 **동일한** 이동 애니메이션을 실행하며, `rate_func`만 바꾸고 동시에 시작하므로 위치가 즉시 벌어집니다:

- `linear` 중간에 일정 속도;
- `smooth` 양 끝에서 느림;
- `rush_into` 느리게 들어가고 빠르게 나옴;
- `rush_from` 빠르게 들어가고 느리게 나옴.

그런 다음 동일한 점들을 애니메이션 없이 시작 위치로 되돌리고 두 번째 배치가 실행됩니다:

- `there_and_back` 시작점으로 돌아감;
- `exponential_decay` 한 번에 끝까지 이동;
- `squish_rate_func(linear, .35, .65)` 중간이 빠르고 양 끝이 느림;
- `wiggle` 오버슈트와 함께 앞뒤로 흔들림.

<video src="../../../en_US/03-Animations/Waiting-and-Rate/assets/RTM output/01-Wait-Rate-and-Speed-ratefunc.mp4" controls width="560"></video>

> 참고:
>
> - `squish_rate_func(linear, 0.35, 0.65)`는 "호출이 함수를 반환"하는 관용구입니다 — 먼저 호출하여 래핑된 함수를 얻은 다음 전달하세요.
> - `rate_func`는 **변위가 있는 애니메이션**용입니다; `Wait`에 사용하면 가시적 효과가 없습니다.

---

관련: [play 및 wait 매개변수](../공통/02-Scene.play-wait-pause-wait_until-매개변수.md) · [Succession](../구성/02-Succession-순차-재생.md) · [업데이터 애니메이션](../Updater-애니메이션/01-업데이터-애니메이션과-업데이터-도구-UpdateFromFunc-및-관련-클래스들.md)