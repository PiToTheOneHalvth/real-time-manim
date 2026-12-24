# 재생과 대기: play / wait 계열

애니메이션 구동의 핵심이에요. RTM에서는 재생을 항상 `win.play(...)`로 작성하고, 대기는 `win.play(Wait(...))`로 작성하는 것이 가장 좋아요. manim의 `self.wait` / `self.pause` / `self.wait_until`도 동작하지만, 먼저 `self.play`를 `win.play`에 연결해야 해요.

## 매개변수

### `Scene.play` (RTM 형식: `win.play(...)`)

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | 재생할 애니메이션들이에요. 여러 개를 허용하며(**병렬로 재생**되고, 전체 지속 시간은 가장 큰 `run_time`이에요); `.animate...` 빌더는 자동으로 해석돼요 |
| `subcaption` | `str \| None` | `None` | 부제 텍스트예요. 이 play의 부제는 "play 시작 시각 + `subcaption_offset`"부터 기록되며, 기록이 끝나면 출력 mp4 옆에 같은 이름의 `.srt`가 자동으로 작성돼요 ([부제와 사운드](04-섹션-부제목-사운드.md) 참고) |
| `subcaption_duration` | `float \| None` | `None` | 부제가 표시되는 시간(초)이에요. 생략하면 이 play의 실제 지속 시간이 돼요 |
| `subcaption_offset` | `float` | `0` | 시작 오프셋(초)이에요. 부제 시계 = play 시작 시각 + 이 오프셋이에요 |
| `**kwargs` | `Any` | — | 딱 두 개만 인식돼요: `run_time=seconds`(이 play 내 각 애니메이션의 지속 시간을 덮어씀), `rate_func=function`(레이트 곡선을 덮어씀); 다른 키워드는 조용히 삼켜지지 않고 경고를 출력해요 |

> **반환**: 없음. RTM에서는 창 메서드가 `win.play(...)`예요. 만약 장면 메서드가 내부적으로 `self.play`를 호출한다면(예: `move_camera`, `Write`의 내부 재생), 먼저 `self.play = win.play`를 작성해 연결해야 해요.

#### 예제: `win.play`의 병렬성 / run_time / rate_func / `.animate`

두 애니메이션을 하나의 `play`에 넣으면 병렬이에요. `rate_func=linear`는 등속이고, 생략하면 기본값은 부드러운 곡선(양 끝이 느리고 중간이 빠름)이에요.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #애니메이션 지속 시간: 1.2로 바꾸면 절반 속도 버전을 볼 수 있어요

    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 생성해요
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        a = Circle(color=RED).shift(LEFT * 2.5)   #왼쪽의 원
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #오른쪽의 사각형
        self.add(a, b)   #두 객체를 화면에 올려요
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #하나의 play에 여러 애니메이션 = 병렬로 재생돼요
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #".animate" 빌더 + 선형 레이트
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #기본 부드러운 레이트: 양 끝이 느리고 중간이 빠름
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #Write 쓰기 애니메이션
        win.play(Wait(0.4))   #0.4초 대기해요
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 원과 사각형을 동시에 `FadeIn`하고(하나의 `play`에 두 애니메이션 = 병렬, 전체 지속 시간은 `RUN_TIME`), 그다음 `.animate`로 원을 등속으로 오른쪽으로 이동시켰다가 기본 부드러운 레이트로 되돌려요 — 같은 변위, 다른 레이트 곡선이에요. 마지막으로 `Write`가 한 줄의 텍스트를 쓰고 0.4초를 대기해 마무리해요.

`RUN_TIME`을 늘리면 네 개의 애니메이션 구간이 모두 함께 느려져요.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> 참고: `run_time` / `rate_func`은 이 play의 공통 매개변수이며 **각** 애니메이션 자체의 설정을 덮어써요. 두 애니메이션에 서로 다른 지속 시간을 주려면 두 개의 `win.play` 호출로 나누어야 해요. 사용 가능한 `rate_func` 곡선은 [레이트 함수](../../08-유틸리티/02-비율-함수.md)를 참고하세요.

### 대기: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
# RTM의 Wait (real_time_manim.vulkan_bind에서 import), manim의 Wait와 같은 매개변수
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

# manim의 wait 형식들 (내부적으로 모두 하나의 재생이 되므로 먼저 self.play = win.play로 연결해야 해요)
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | 대기 지속 시간(초)이에요. 0보다 커야 하며, 0이나 음수를 작성하면 manim처럼 즉시 `ValueError`가 발생해요(`validate_run_time` 참고). `win.play(Wait(0.5))`(RTM의 `Wait`)를 권장하며, `self.wait(0.5)`도 동등해요 |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 매 프레임 평가돼요. 각 프레임을 그린 후 조건 함수가 한 번 호출되며, 참이면 대기가 일찍 끝나요(manim과 같은 검사 시점). 참고: 순방향 재생(`play` / `wait`) 중에만 효과가 있어요; 임의 접근 프레임 추출(`FrameServer`)은 여전히 전체 지속 시간을 렌더링해요. 조건 함수가 예외를 던지면 전체 play를 크래시하지 않고 대기가 정상적으로 끝나요. `frozen_frame=True`와는 상호 배타적이며, 둘 다 전달하면 `ValueError`가 발생해요(manim과 같은 오류) |
| `frozen_frame` | `bool \| None` | `None` | 대기 중 화면이 "정지"인지 "진행"인지를 제어해요: `True` = 대기 전체 동안 updater가 구동되지 않고 화면이 정지돼요(`self.pause`가 정확히 이것이에요); `False` = 씬의 updater가 여전히 프레임마다 구동돼요; `None`(기본값)은 자동으로 결정해요 — updater, 씬 수준 업데이트 함수, `stop_condition`이 없으면 정지, 그렇지 않으면 진행이에요. manim과 같은 규칙이에요 |
| `max_time` | `float` | `60` | `wait_until` 전용: 대기 지속 시간의 상한이에요; `stop_condition`이 일찍 참이 되면 이보다 먼저 멈춰요 |

#### 예제: 네 가지 대기 방식

`win.play(Wait(...))`, `self.wait`, `self.pause`는 동일하게 동작해요(화면 정지, 정확한 지속 시간). `self.wait_until`의 조건은 매 프레임 평가되며 참이 되는 즉시 일찍 끝나요 — `lambda: True`는 첫 프레임 이후 참이므로 대기는 한 프레임만 더 렌더링해요.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #대기 형식: 네 가지 flavors, 아래 서브클래스를 참고하세요

    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 생성해요
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #self.wait / self.pause / self.wait_until은 내부적으로 모두 self.play를 호출하므로 먼저 연결해요
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #화면 상단에 현재 형식을 표시해요
        sq = Square(color=BLUE).shift(DOWN)   #정적인 사각형: 대기 중 화면이 정말 움직이지 않음을 명확히 보여줘요
        self.add(tag, sq)   #레이블과 사각형을 씬에 추가해요
        win.play(FadeIn(sq), run_time=0.3)   #먼저 0.3초 동안 페이드인해요
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #RTM 형식: win.play(Wait(초))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #manim 형식: self.play를 통해 전달되며 0.5초 대기해요
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #화면을 정지시키는 일시정지, 0.3초 대기해요
        else:
            self.wait_until(lambda: True, max_time=0.3)   #조건부 대기: 첫 프레임 이후 조건이 참이므로 대기가 즉시 끝나요
        win.close()   #RTM 창을 닫아요






```

이 코드가 하는 일: 화면 상단에 어떤 대기 형식이 사용 중인지 표시하고, 사각형이 0.3초 동안 페이드인한 다음, `FLAVOR`에 따라 네 가지 대기 중 하나를 선택하며, 그동안 화면은 완전히 정지돼요.

네 개의 비디오 구간은 순서대로:

- `win.play(Wait(0.5))` (48 프레임 = 18 프레임 페이드인 + 30 프레임 대기)
- `self.wait(0.5)` (48 프레임)
- `self.pause(0.3)` (36 프레임)
- `self.wait_until(lambda: True, max_time=0.3)` (19 프레임 = 18 프레임 페이드인 + 1 프레임 대기)

마지막 구간의 조건은 매 프레임 평가되며 첫 프레임 이후 참이므로, `max_time`이 상당히 남은 상태에서 대기가 끝나요 — 이것이 바로 "어떤 조건까지 대기" 사용법이에요.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> 참고: 세 가지 주의점이 있어요.
>
> - ① `self.wait` / `self.pause` / `self.wait_until`은 모두 내부적으로 `self.play`를 호출해요; `self.play = win.play`를 잊으면 manim 자체의 렌더 경로를 타서 화면이 RTM 창에 나타나지 않아요.
> - ② 대기 계열 중 `win.play(Wait(...))`만 RTM의 `Wait`를 사용해요; `self.wait` 등은 manim의 `Wait`를 사용하며, 이는 빈 `Mobject`를 담고 있어 대기할 때마다 `scene.mobjects`에 빈 객체를 하나씩 밀어 넣어요(화면에는 영향이 없지만 `len(self.mobjects)`가 더 세어져요).
> - ③ `stop_condition`은 순방향 재생 중에만 프레임 단위로 평가돼요: 임의 접근 프레임 추출(`FrameServer` / `render_at`)은 여전히 전체 지속 시간을 렌더링하므로, 임의 접근에 안전한 이벤트 동기화로 사용하면 안 돼요.

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | 프레임 간격 `dt`와 함께 매 프레임 호출되는 씬 수준 업데이트 함수예요; 모든 mobject 수준 updater가 실행된 후에 실행돼요(manim과 같은 순서). `remove_updater`는 목록에서 제거하며, 제거 직후 실행이 멈춰요 |

mobject 수준 updater(`mobject.add_updater`)도 매 프레임 구동돼요, [업데이터](../../02-Mobject/08-업데이터-Mobject의-메서드.md)를 참고하세요; 두 형식을 함께 사용할 수 있어요.

#### 예제: 씬 수준 vs mobject 수준 updater

같은 `wait` 안에서 파란 사각형(mobject 수준 updater)과 빨간 사각형(씬 수준 updater)이 각자의 라벨과 함께 위로 움직여요; updater를 모두 제거하면 두 번째 `wait`에서 사각형과 라벨 모두 멈춰요.

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 생성해요
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로 먼저 연결해요
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #mobject 수준 updater로 구동되는 사각형
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #씬 수준 updater로 구동되는 사각형
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #씬 수준: RTM이 매 프레임 구동해요
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #함수를 씬에 등록해요
        win.play(Wait(0.5))   #0.5초 대기: 파란 사각형과 그 라벨이 위로 움직이고 빨간 사각형과 그 라벨도 움직여요
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 양쪽에 사각형을 하나씩 놓아요; 왼쪽은 mobject 수준 updater가 있고(`shift(UP * 1.8 * dt)`, 초당 1.8 단위 위로 이동), 오른쪽은 같은 로직을 `self.add_updater`로 씬에 등록해요.

첫 0.5초 대기 동안 두 사각형과 각 라벨은 동기화되어 0.9 단위 위로 움직여요 — 속도에 `dt`가 곱해져 있어 프레임 레이트와 무관해요; 두 updater 종류 모두 이제 RTM이 매 프레임 구동하며, 씬 수준 updater는 mobject 수준 updater 이후에 실행돼요(manim과 일치). 씬 수준 updater, 사각형 updater, 왼쪽 라벨 updater를 제거한 후, 두 번째 대기 동안 두 사각형과 두 라벨 모두 정지해 있어요 — 사각형이 멈춘 뒤 왼쪽 라벨이 계속 떠다니지 않아요.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> 참고: mobject 수준 updater의 함수 시그니처는 원하는 대로 정할 수 있어요: `func()`, `func(m)`, `func(m, dt)` 모두 동작해요(매개변수 개수로 디스패치됨); `VGroup`에 중첩된 자식들도 하나씩 구동돼요.
>
> 씬 수준 updater는 항상 `dt` 매개변수 하나를 받으며, updater 안에서 다른 객체를 변경해도 잘 동작해요.

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `run_time` | `float` | — | 검증할 지속 시간(초)이에요; 양수여야 하며, 그렇지 않으면 `ValueError`가 발생해요 |
| `method` | `Callable` | — | 오류 메시지에 표시되는 메서드예요(예: `self.play`) |
| `parameter_name` | `str` | `"run_time"` | 오류 메시지에 표시되는 매개변수 이름이에요 |

검증된 `float`를 반환해요(한 프레임보다 짧으면 경고 후 한 프레임으로 클램프해요).

`win.play`는 이제 **여러분 대신** 이것을 호출해요: `run_time`을 0이나 음수로 작성하면 즉시 `ValueError`가 발생하고(manim의 친절한 오류), 한 프레임보다 짧으면 경고 후 한 프레임으로 클램프돼요; `wait` / `wait_until`도 `play`를 거치므로 같은 방식으로 보호돼요. 지속 시간 검증이 필요한 자체 애니메이션 클래스를 작성할 때 직접 호출할 수도 있어요; 비디오는 없어요.

---

관련: [씬 기초](01-씬-기초.md) · [부제와 사운드](04-섹션-부제목-사운드.md) · [play와 wait 매개변수](../../03-애니메이션/공통/02-Scene.play-wait-pause-wait_until-매개변수.md) · [업데이터: Mobject의 메서드](../../02-Mobject/08-업데이터-Mobject의-메서드.md) · [녹화 방법](../../00-시작하기/03-녹화-방법.md)
