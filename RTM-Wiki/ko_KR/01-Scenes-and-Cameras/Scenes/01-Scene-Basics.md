# 씬 기초

RTM 스크립트 = `Scene`을 상속한 클래스 + 재정의한 `construct()`입니다. `setup()`이 먼저 실행되어 공유 객체를 준비하고, 그다음 `construct()`가 실행되며 모든 애니메이션은 여기에 들어갑니다.

RTM은 이 과정을 record 모듈에서 직접 구동합니다. `manim` 명령줄을 거치지 않고, `Scene.render`도 거치지 않습니다.

## 매개변수

### class Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **전달하지 마세요**: RTM이 창과 녹화를 직접 담당하므로 사용자 지정 렌더러는 의미가 없습니다 |
| `camera_class` | `type[Camera]` | `Camera` | 이 씬이 사용하는 카메라 클래스입니다. 어떤 `Camera` 하위 클래스든 **받습니다**; 특수 씬은 이를 자동으로 교체합니다(예: [MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md)은 `MovingCamera`를 사용). 보통은 직접 전달하지 않습니다 |
| `always_update_mobjects` | `bool` | `False` | **변경을 권장하지 않음**: RTM이 "정적 Wait"(프리즈 또는 프레임 스텝 카운팅)를 결정할 때만 영향을 주며, 측정된 출력에서 차이가 없습니다 |
| `random_seed` | `int \| None` | `None` (`config.seed`를 사용) | 랜덤 시드입니다. 재현성을 위해 숫자를 하드코딩하세요. 정수라면 무엇이든 **받습니다**; 시드에 따라 그림이 달라집니다(예제 참고) |
| `skip_animations` | `bool` | `False` | **변경을 권장하지 않음**: RTM은 manim의 skip 경로를 타지 않고 `animate`는 평소처럼 실행됩니다. 측정된 출력에서 차이가 없습니다 |

> **반환**: 없음(인스턴스를 생성합니다). 자신의 씬에서 `__init__`을 함부로 재정의하지 마세요: 생성자 매개변수(예: `random_seed`)를 전달해야 할 때만 재정의하고 `super().__init__(...)`을 그대로 넘기세요. 그 밖의 준비 작업은 `setup()`에 두세요.

#### 예제: `Scene.__init__` 생성자 매개변수

다섯 매개변수 중 `random_seed`만 눈에 바로 보입니다. 같은 씬에서 그 숫자 하나만 바꾸면 다섯 사각형의 색 배치가 바뀝니다. `camera_class` / `always_update_mobjects` / `skip_animations`의 현재 값도 화면에 출력됩니다.

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #랜덤 시드: 7로 바꿔 다시 실행하면 다섯 사각형의 색 순서가 바뀝니다

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   #"random_seed"를 Scene.__init__에 전달합니다

    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #세 줄의 라벨: 현재 생성자 매개변수 값을 화면에 출력합니다
        order = [0, 1, 2, 3, 4]   #0..4 인덱스 리스트를 준비합니다
        random.shuffle(order)   #섞습니다. 결과는 "random_seed"에 의해서만 결정됩니다
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #다섯 가지 색
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #섞인 인덱스 순서대로 사각형을 생성합니다
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #한 줄로 왼쪽에서 오른쪽으로 배열합니다. 색 순서 = 섞인 순서
        self.add(info, row)   #라벨과 이 사각형 줄을 씬에 추가합니다
        win.play(FadeIn(row), run_time=0.5)   #줄 전체를 페이드인합니다
        win.play(Wait(0.5))   #0.5초 기다립니다
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: `__init__`을 재정의해 `SEED`를 `Scene.__init__`의 `random_seed`로 전달합니다. 그런 다음 `construct`에서 그 시드로 결정되는 난수 시퀀스를 이용해 `[0, 1, 2, 3, 4]`를 섞고, 섞인 순서대로 다섯 개의 색 사각형 줄을 페이드인합니다. 화면 상단에는 현재 `random_seed`, `camera_class` 그리고 나머지 두 불리언 매개변수가 표시됩니다.

씬 전체에 다른 무작위성 원천이 없으므로 이 줄의 색 순서는 오로지 `random_seed`라는 숫자 하나로 결정됩니다. 영상의 전반부는 `SEED = 1`(초록, 노랑, 흰색, 파랑, 빨강), 후반부는 `SEED = 7`(흰색, 파랑, 노랑, 빨강, 초록)입니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> 참고: `random.seed` / `np.random.seed`는 `Scene.__init__` 내부에서 이미 시딩되며, 이후 코드의 어떤 난수 호출이든 그 시드를 소비합니다. 매번 정확히 같은 결과를 얻으려면 `SEED`를 하드코딩하세요.
>
> 기본값은 `camera_class=Camera`이며, 화면에 표시된 `Camera`가 바로 그것입니다. `MovingCamera` 같은 특수 카메라는 [MovingCamera](../Cameras/02-MovingCamera.md)를 참고하세요.

### 씬 생명주기: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| 메서드 | 실행 시점 | RTM 호출 여부 | 설명 |
| --- | --- | --- | --- |
| `setup()` | `construct()` 이전 | 예 | 매개변수도 반환값도 없습니다. 공유 객체 준비(사각형, 플롯, 카메라 설정)를 여기에 두세요. `MovingCameraScene`, `ZoomedScene` 같은 하위 클래스를 초기화하는 곳이기도 합니다 |
| `construct()` | `setup()` 이후 | 예 | 매개변수도 반환값도 없습니다. 모든 애니메이션 코드가 여기에 들어갑니다: `add(...)`로 화면에 올리고, `win.play(...)`로 애니메이션을 재생하고, `remove(...)`로 내립니다 |
| `tear_down()` | 씬이 마무리될 때 | 예 | 매개변수도 반환값도 없습니다. manim은 `Scene.render()` 끝에서 이를 호출합니다. RTM은 record 생명주기(`real_time_manim/record.py`의 `scene_lifecycle`)에서 try/finally로 호출하여 정상 경로와 예외 경로 모두에서 **한 번** 실행됨을 보장하며, 파일 기록기의 두 번째 정리 작업을 트리거하지 않고 여러분의 훅만 실행합니다(pytest `tests/test_gap_wait_timeline.py`로 검증됨). 마무리 정리 작업을 `construct()` 끝(`win.close()` 이후라도)에 둘 수도 있습니다 |

#### 예제: 스크립트 골격(setup → construct)

`setup`에서 준비한 사각형을 `construct`에서 그리므로 `setup`이 실제로 먼저 실행됨을 알 수 있습니다. `tear_down`의 print는 씬이 마무리될 때 나타납니다.

```python
from real_time_manim import Scene, Square, Text, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   #setup은 construct보다 먼저 실행됩니다. 공유 객체 준비에 사용하세요

    def tear_down(self):
        print("tear_down ran")   #(2026-10-16부터 RTM도 이를 호출합니다: record 생명주기의 try/finally가 한 번 실행을 보장)

    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("setup -> construct", font_size=40, color=YELLOW).to_edge(UP)   #화면 상단 제목
        self.add(title)   #제목을 씬에 추가합니다
        win.play(Create(self.square), run_time=0.8)   #setup()에서 준비한 사각형을 그립니다
        win.play(Wait(0.5))   #0.5초 기다립니다
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: `setup()`은 파란 사각형을 만들어 `self.square`에 보관합니다. `construct()`는 RTM 창을 열고, 상단에 제목 줄을 올린 뒤, 그 사각형을 `Create`로 그리고 마지막으로 0.5초 기다려 끝냅니다.

사각형이 그려진다는 사실이 `setup()`이 `construct()`보다 먼저 실행됨을 증명합니다. `tear_down()`은 씬이 마무리될 때 실행되어 콘솔에 `tear_down ran`을 출력합니다. 한 번 실행해 확인해 보세요.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> 참고: `MLWindow(960, 540)`은 강제로 1920×1080으로 보정되며 안내 문구 한 줄을 출력합니다. 오류가 아니며 크기를 바꿀 필요도 없습니다.
>
> 여러 씬이 공유하는 준비 작업은 `setup()`에 두세요. RTM이 이를 위해 전용 생명주기 호출을 추가했으며, `MovingCameraScene`의 뷰파인더 `self.camera.frame`도 `setup()`에서 생성됩니다.

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | `True`이면 렌더링 후 파일 뷰어를 엽니다 |

`bool`을 반환합니다(`True`는 씬을 다시 실행해야 함을 의미).

**RTM은 `Scene.render`를 거치지 않습니다**: record 모듈(`fast_record_scene` / `record_scene`)이 `setup` → `construct` 순서로 씬을 직접 구동하고 녹화를 담당하므로, `render`의 마무리 작업(파일 기록기의 `finish`, "파일 뷰어 열기")은 일어나지 않습니다. 이제 `tear_down`은 마무리 시점에 record 생명주기가 대신 호출합니다(앞 절 참고). 영상은 생성되지 않으므로 출력을 얻으려면 [Recording methods](../../00-Getting-Started/03-Recording-Methods.md)의 `fast_record_scene(...)`을 사용하세요.

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| 속성 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | `camera_class`의 인스턴스 | 바로 읽을 수 있는 속성으로, 현재 씬의 카메라 객체입니다. 팬/줌/틸트는 그저 이 객체의 상태를 바꾸는 일입니다(예: `self.camera.frame`). [Camera](../Cameras/01-Camera.md)를 참고하세요 |
| `self.time` | `float` | 출력된 프레임에 따라 누적됨 | **사용 가능**: 그려진 각 프레임마다 해당 프레임의 `dt`가 더해집니다(manim의 `add_frame` 의미론과 동일하며, 그려지지 않은 프레임은 아무것도 더하지 않습니다). "몇 초가 재생되었는지"를 알려면 직접 읽거나 `run_time`을 스스로 누적하세요 |

#### 예제: `Scene.time`을 프레임마다 읽기

라벨이 매 프레임 갱신되는 동안 사각형이 움직이고 시간이 흐릅니다 — `self.time`이 출력된 프레임에 따라 누적된다는 직접적인 증거입니다.

```python
from real_time_manim import Scene, Square, Text, UP, DOWN, RIGHT, linear
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM 창을 생성합니다
        win.scene = self   #"self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        sq = Square(color=GREEN).shift(DOWN)   #움직이는 사각형: 시간이 실제로 흐름을 보여줍니다
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   #self.time을 보여주는 라벨

        def show_time(m):   #매 프레임 "self.time"을 라벨에 갱신합니다
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #mobject 수준 updater: RTM이 매 프레임 구동합니다
        self.add(sq, label)   #사각형과 라벨을 씬에 추가합니다
        win.play(sq.animate.shift(RIGHT * 4), run_time=0.8, rate_func=linear)   #사각형이 일정 속도로 오른쪽으로 이동합니다
        win.play(Wait(0.4))   #0.4초 기다립니다
        win.close()   #RTM 창을 닫습니다
```

이 코드가 하는 일: 라벨에 mobject 수준 updater를 붙여 매 프레임 `self.time`을 텍스트로 갱신합니다. 그동안 사각형은 0.8초 동안 일정 속도로 오른쪽으로 움직이므로, 시간이 흐르고 라벨도 함께 올라갑니다.

`self.time`은 렌더러의 누적 시계를 읽습니다. Timeline이 그리는 각 프레임마다 해당 프레임의 `dt`가 `renderer.time`에 더해지며(그려지지 않은 프레임은 세지 않음), 이는 manim의 `add_frame`과 같은 의미론입니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> 참고: "지금 몇 초인지"가 필요할 때는 `self.time`을 직접 읽으세요(그려진 프레임마다 한 번 누적되며, 프레임이 그려지지 않으면 진행되지 않습니다). 화면에 표시하려면 예제처럼 updater로 `Text`를 갱신하거나 `ValueTracker`로 시간을 눈에 보이는 값으로 바꾸세요.
>
> `self.camera`는 완전히 사용 가능합니다. 평범한 카메라 객체이며, `frame`을 바꾸거나 `set(width=...)` 같은 작업을 모두 RTM이 인식합니다.
---

관련: [콘텐츠 표시](02-Displaying-Content.md) · [재생과 대기](03-Play-and-Wait.md) · [빠른 시작](../../00-Getting-Started/02-Quickstart.md) · [녹화 방법](../../00-Getting-Started/03-Recording-Methods.md)