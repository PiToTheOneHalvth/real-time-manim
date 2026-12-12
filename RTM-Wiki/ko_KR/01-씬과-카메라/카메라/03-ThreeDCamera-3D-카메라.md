# ThreeDCamera (3D 카메라)

3D 카메라는 뷰를 다섯 개의 `ValueTracker`(`phi` / `theta` / `focal_distance` / `gamma` / `zoom`)에 저장하므로, 전체를 `set`/`get`할 수도 있고 트래커를 직접 애니메이션할 수도 있어요. 조명, 셰이딩, 투영 모드도 이 카메라의 책임이에요.

뷰는 보통 `ThreeDScene`의 `set_camera_orientation` / `move_camera`로 설정하며([ThreeDScene](../특수-씬/02-ThreeDScene-3D-씬.md) 참고), 이 페이지에서는 카메라 **자체**의 생성자 매개변수와 메서드를 다뤄요.

## 매개변수

### class ThreeDCamera (생성자 매개변수)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | 초점 거리; **양수라면 모두 받아요**. 클수록 원근이 더 평평해져요. 런타임에는 `set_focal_distance`를 사용하세요. |
| `shading_factor` | `float` | `0.2` | 밝기/어둡기 셰이딩 강도; **전달하지 마세요**: 0.21에서는 저장만 되고 사용되지 않아요(코드베이스 어디에서도 읽지 않아요). 따라서 어떤 값도 화면을 바꾸지 않아요. |
| `default_distance` | `float` | `5.0` | 기본 거리; **전달하지 마세요**: 위와 같이 저장만 되고 사용되지 않아요. |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | 광원 위치; **모든 좌표를 받아요** — 반대편으로 옮기면 큐브의 밝은 면/어두운 면이 뒤집혀요(예제 세그먼트 2). |
| `should_apply_shading` | `bool` | `True` | 3D 객체에 셰이딩을 적용할지 여부; `True`/`False`를 **받아요**. 런타임에 속성을 바꿔도 동작해요(예제 세그먼트 3). |
| `exponential_projection` | `bool` | `False` | 거리에서의 왜곡을 줄이기 위해 지수 투영을 사용할지 여부; `True`/`False`를 **받아요**(예제는 project 섹션 참고). |
| `phi` | `float` | `0` | 초기 극각(Z축과의 각도, 라디안); 라디안을 **받아요**(생성자에서 전달한 대로 유효해요, 예제 세그먼트 1). |
| `theta` | `float` | `-90 * DEGREES` | 초기 방위각(Z축 둘레, 라디안); 위와 같아요. |
| `gamma` | `float` | `0` | 초기 롤 각도(라디안); 위와 같아요. |
| `zoom` | `float` | `1` | 초기 줌 배율; 위와 같아요. |
| `**kwargs` | `Any` | — | `Camera.__init__`으로 전달돼요([Camera](01-Camera-Cairo-기본-카메라.md) 참고). |

**반환**: 없음(인스턴스를 생성해요).

생성자 매개변수를 전달하는 방법: `Scene`의 `camera_class`는 **클래스**만 받고, 렌더러는 인자 없는 `camera_class()` 호출로 카메라를 만들어요. 생성자 매개변수를 넘기려면 `functools.partial(ThreeDCamera, ...)`을 사용하거나 기본값을 재정의한 서브클래스를 써야 해요(예제에서는 `partial`을 사용해요).

또한 구분할 점: `ThreeDScene` 생성자의 "기본 기울어진 카메라 방향" 매개변수(`default_angled_camera_orientation_kwargs`)는 **저장만 되고 사용되지 않아요**(두 엔진 모두 정면 뷰를 렌더링해요. [ThreeDScene](../특수-씬/02-ThreeDScene-3D-씬.md) 페이지 참고). 그러니 `ThreeDCamera` 자체의 `phi`/`theta`와 혼동하지 마세요.

#### 예제: class ThreeDCamera (생성자 매개변수)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #"camera_class"는 클래스만 받아요(렌더러가 인자 없이 호출해 카메라를 만들어요),
        #생성자 매개변수는 functools.partial로 감싸야 전달할 수 있어요
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   #기준으로 삼을 파란 큐브
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   #상단 캡션
        self.camera.add_fixed_in_frame_mobjects(cap)   #제목이 카메라와 함께 돌지 않도록 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, cube, cap)   #축, 큐브, 제목을 씬에 추가해요
        win.play(FadeIn(cube), run_time=0.5)   #큐브가 페이드 인돼요: 뷰는 이미 기울어져 있어요
        win.play(Wait(1.2))   #1.2초 유지: 생성자 매개변수의 초기 뷰가 바로 적용돼요
        win.close()   #RTM 창을 닫아요


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        #partial로 "light_source_start_point"도 생성자에 전달해요: 빛이 오른쪽 위 앞으로 뒤집혀요
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   #기준으로 삼을 파란 큐브
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   #상단 캡션
        self.camera.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, cube, cap)   #축, 큐브, 제목을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #이전 세그먼트의 각도로 뷰를 명시적으로 되돌려 조명만 비교해요
        win.play(FadeIn(cube), run_time=0.5)   #큐브가 페이드 인돼요: 밝은 면/어두운 면이 이전 세그먼트와 반대예요
        win.play(Wait(1.0))   #1.0초 유지
        win.close()   #RTM 창을 닫아요


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   #기준으로 삼을 파란 큐브
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   #상단 캡션
        self.camera.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, cube, cap)   #축, 큐브, 제목을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #뷰를 명시적으로 설정해요
        win.play(FadeIn(cube), run_time=0.5)   #큐브가 페이드 인돼요: 면마다 밝기가 달라요
        win.play(Wait(0.7))   #0.7초 유지
        self.camera.should_apply_shading = False   #셰이딩을 꺼요: 모든 면이 같은 색이 돼요
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   #그에 맞게 캡션 텍스트를 바꿔요
        win.play(Wait(1.0))   #1.0초 유지하며 단색이 된 모습을 봐요
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 세 가지 대조 세그먼트예요.

- 세그먼트 1은 생성자 매개변수 `partial(ThreeDCamera, phi=70°, theta=-60°)`만으로 기울어진 뷰를 설정해요 — `set_camera_orientation` 호출이 **전혀** 없어도 처음부터 화면이 기울어져 있어, `ThreeDCamera`의 뷰 생성자 매개변수가 실제로 동작함을 보여줘요.
- 세그먼트 2는 광원을 기본 "왼쪽 아래 뒤"에서 "오른쪽 위 앞"(`9*UP + 7*RIGHT + 10*OUT`)으로 뒤집고, 명시적 호출로 뷰를 같은 각도로 되돌린 뒤 조명만 비교해요: 큐브의 밝은 면/어두운 면이 완전히 뒤집혀요.
- 세그먼트 3은 `should_apply_shading`을 보여줘요: 전반부에는 면마다 밝기가 다르고(셰이딩 켜짐), 중간에 끄면 모든 면이 같은 파란색(단색)이 돼요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> 참고:
>
> - 프레임 추출로 검증한 결론: `ThreeDCamera` 자체의 `phi`/`theta`/`gamma`/`zoom` 생성자 매개변수는 RTM과 ManimCE 모두에서 **효과가 있어요**(세그먼트 1). 실제로 "저장만 되고 사용되지 않는" 것은 `ThreeDScene` 쪽의 `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation`이에요.
> - 그렇더라도 실사용에서는 `construct`에서 `self.set_camera_orientation(...)`을 명시적으로 호출하는 게 여전히 가장 좋아요 — 생성자 체인에 의존하지 않고, 가장 직접적이며 바꾸기도 쉬워요.
> - `shading_factor`/`default_distance`는 0.21에서 죽은 매개변수이므로 조정할 필요가 없어요.
> - `MLWindow(1920, 1080)`이 강제로 1920×1080으로 보정되는 것은 정상적인 힌트예요.

### ThreeDCamera 뷰 매개변수 (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| 매개변수 / 반환 | 타입 | 설명 |
| --- | --- | --- |
| `value`(다섯 개의 `set_*`) | `float` | **모든 숫자를 받아요**: `set_phi`/`set_theta`/`set_gamma`는 라디안(보통 `DEGREES`와 함께), `set_zoom`은 배율, `set_focal_distance`는 길이 단위예요. 모두 **즉시** 적용돼요(애니메이션 없음). |
| 다섯 개의 `get_*` | `float` | 현재 뷰를 읽어 와요. `float`를 반환해요. |
| `get_value_trackers()` | `list[ValueTracker]` | 5개의 트래커 `[phi, theta, focal_distance, gamma, zoom]`를 반환해요. 트래커를 `animate`하면 애니메이션된 뷰 변경이 돼요. |

#### 예제: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        cam = self.camera   #ThreeDScene에 내장된 ThreeDCamera
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   #기준으로 삼을 파란 큐브
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   #상단 캡션
        cam.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #다섯 뷰 매개변수의 판독값
        cam.add_fixed_in_frame_mobjects(info)   #판독값도 화면에 고정해요
        self.add(axes, cube, cap, info)   #축, 큐브, 제목, 판독값을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #뷰를 명시적으로 설정해요
        win.play(FadeIn(cube), run_time=0.5)   #큐브가 페이드 인돼요
        cam.set_focal_distance(18.0)   #초점 거리를 바꿔요: 즉시 적용돼요
        cam.set_zoom(1.15)   #줌을 바꿔요: 즉시 적용돼요
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   #판독값을 새로 고쳐요
        win.play(Wait(1.2))   #1.2초 유지하며 확대된 화면을 봐요
        win.close()   #RTM 창을 닫아요


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        cam = self.camera   #ThreeDScene에 내장된 ThreeDCamera
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   #기준으로 삼을 파란 큐브
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   #상단 캡션
        cam.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, cube, cap)   #축, 큐브, 제목을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #뷰를 명시적으로 설정해요
        trackers = cam.get_value_trackers()   #5개의 ValueTracker: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   #큐브가 페이드 인돼요
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   #theta 트래커를 애니메이션해요: 카메라가 궤도를 돌아요
        win.play(Wait(0.6))   #0.6초 유지하고 마무리해요
        win.close()   #RTM 창을 닫아요


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        cam = self.camera   #ThreeDScene에 내장된 ThreeDCamera
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   #기준으로 삼을 파란 큐브
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   #상단 캡션
        cam.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, cube, cap)   #축, 큐브, 제목을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #뷰를 명시적으로 설정해요
        win.play(FadeIn(cube), run_time=0.5)   #큐브가 페이드 인돼요
        cam.set_phi(0.6)   #극각을 바꿔요: 즉시 적용돼요, 더 얕은 위에서 내려다보는 느낌이에요
        cam.set_gamma(0.25)   #롤 각도를 바꿔요: 즉시 적용돼요, 화면이 뷰 축을 중심으로 회전해요
        win.play(Wait(1.2))   #1.2초 유지하며 점프 후 뷰를 봐요
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 각 세그먼트가 한 가지 사용법을 보여줘요.

- 세그먼트 1은 다섯 뷰 매개변수를 화면에 읽어 와요. `set_focal_distance(18.0)` + `set_zoom(1.15)` 두 줄이 **즉시** 화면을 더 가깝게 당겨요 — 판독값도 `zoom=1.15 focal=18.0`으로 맞춰 새로 고쳐져요.
- 세그먼트 2는 트래커를 다뤄요: `get_value_trackers()`는 5개의 `ValueTracker`를 `[phi, theta, focal_distance, gamma, zoom]` 순서로 반환해요. 인덱스 1인 theta 트래커를 애니메이션하면 카메라가 씬 주위를 부드럽게 궤도 운동해요.
- 세그먼트 3은 즉각적인 뷰 점프를 보여줘요: `set_phi(0.6)`은 카메라가 더 얕게 내려다보게 하고, `set_gamma(0.25)`는 뷰 축을 중심으로 화면을 회전시켜요. 두 줄 모두 전환 애니메이션 없이 한 번에 적용돼요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> 참고:
>
> - 모든 `set_*`는 즉시 점프예요. 부드러운 전환을 원하면 트래커를 `animate`하거나(세그먼트 2), `ThreeDScene`의 `move_camera`를 사용하세요([ThreeDScene](../특수-씬/02-ThreeDScene-3D-씬.md) 페이지 참고).
> - 트래커는 평범한 `ValueTracker`이며, `AnimationGroup`에 넣어 다른 애니메이션과 함께 재생할 수도 있어요.
> - 각도는 항상 라디안이에요 — `0.6`을 직접 쓰든 `70 * DEGREES`를 쓰든 둘 다 라디안 값이에요.

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 고정할(또는 고정 해제할) 객체들이에요. |
| `use_static_center_func` | `bool` | `False` | `add_fixed_orientation_mobjects` 전용: 회전 중심을 호출 시점의 중심으로 고정해요(프레임마다 `get_center` 계산을 한 번 줄여요). |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | `add_fixed_orientation_mobjects` 전용: 방향 고정을 위한 사용자 지정 회전 중심이에요. |

**반환**: 모두 아무것도 반환하지 않아요. `add_fixed_in_frame_mobjects`는 객체를 **화면에 고정해요**(위치와 방향이 모두 잠기며, 카메라가 어떻게 돌아가도 움직이지 않아요. 3D 씬의 제목이나 수식에 좋아요). `add_fixed_orientation_mobjects`는 **방향**만 잠가요(객체는 여전히 3D 공간에 있고 원근을 따르지만, 일반 3D 객체처럼 완전히 뒤집히지는 않아요). `remove_*`는 이를 되돌려요.

#### 예제: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #move_camera가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        cam = self.camera   #ThreeDScene에 내장된 ThreeDCamera
        axes = ThreeDAxes()   #기본 3D 축
        cube = Cube(side_length=1.2).set_color(BLUE)   #기준으로 삼을 파란 큐브
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   #화면 고정을 보여주는 제목
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   #방향 잠금을 보여주는 레이블
        tag.next_to(cube, UP)   #레이블을 큐브 위 3D 공간에 배치해요
        cam.add_fixed_in_frame_mobjects(title)   #제목: 위치와 방향 모두 화면에 고정돼요
        title.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        cam.add_fixed_orientation_mobjects(tag)   #레이블: 방향만 잠기고 위치는 3D 공간에 남아 있어요
        self.add(axes, cube, tag, title)   #네 객체를 씬에 추가해요: 카메라의 add_fixed_*는 그리기 모드만 등록할 뿐, 대신 추가해 주지 않아요
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   #뷰를 명시적으로 설정해요
        win.play(Wait(0.8))   #0.8초 유지하며 두 객체의 위치를 봐요
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   #90° 궤도 운동: 제목은 꿈쩍도 하지 않고, 레이블은 큐브와 함께 화면을 가로질러 움직여요
        win.play(Wait(0.4))   #0.4초 유지
        cam.remove_fixed_in_frame_mobjects(title)   #화면 고정을 해제해요
        cam.remove_fixed_orientation_mobjects(tag)   #방향 잠금을 해제해요
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   #한 번 더 궤도 운동: 두 객체가 일반 3D 객체가 돼요
        win.play(Wait(0.4))   #0.4초 유지하고 마무리해요
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 큐브 위 3D 공간에 초록색 레이블을 두고, 노란색 제목을 화면 상단에 고정한 다음 `move_camera`로 90° 궤도 운동을 해요. 제목은 꿈쩍도 하지 않고, 레이블은 방향을 유지한 채 넘어지지 않으면서 큐브와 함께 화면을 가로질러 움직여요.

그다음 `remove_fixed_*`로 두 잠금을 모두 해제하고 한 번 더 궤도 운동을 해요 — 이번에는 두 텍스트가 일반 3D 객체가 되어 뷰를 따라 기울어져요. 잠금이 있을 때와 없을 때의 차이가 뚜렷해요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> 참고:
>
> - **카메라의 `add_fixed_*`는 그리기 모드만 등록할 뿐, 객체를 대신 씬에 추가하지 않아요** — `self.add`를 잊으면 전혀 나타나지 않아요(예제가 일부러 제목을 `self.add`에도 넣은 이유예요). `ThreeDScene`에도 같은 이름의 씬 메서드가 있는데, 그 버전은 추가까지 해 줘요. 그러니 두 진입점 중 하나만 고르세요.
> - 방향이 잠긴 객체의 위치는 여전히 3D 공간에 있고, 원근 왜곡 때문에 조금 기울어져 보여요. 이는 정상이에요.

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | 투영할 3D 점(단일 좌표 또는 좌표 배열)이에요. |

**반환**: **현재 뷰**에 따라 투영된 화면 좌표예요(`[x, y, z]` 배열이고, `project_points`는 점마다 한 행을 반환해요). 주석을 달기 위해 3D 위치를 화면 좌표로 변환할 때 자주 사용해요.

#### 예제: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        cam = self.camera   #ThreeDScene에 내장된 ThreeDCamera
        axes = ThreeDAxes()   #기본 3D 축
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   #상단 캡션
        cam.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, cap)   #축과 제목을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #뷰를 명시적으로 설정해요
        p1 = cam.project_point(ORIGIN)   #원점의 투영 좌표
        pts = cam.project_points([ORIGIN, RIGHT, UP])   #세 점의 투영 좌표
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   #투영 결과를 화면에 올려요
        cam.add_fixed_in_frame_mobjects(info)   #판독값을 화면에 고정해요
        self.add(info)   #판독값을 씬에 추가해요
        win.play(Wait(1.2))   #1.2초 유지하며 투영 값을 봐요
        win.close()   #RTM 창을 닫아요


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 만들어요
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   #씬 메서드가 내부적으로 self.play를 호출하므로, 먼저 창에 연결해요
        cam = self.camera   #ThreeDScene에 내장된 ThreeDCamera
        axes = ThreeDAxes()   #기본 3D 축
        near = Cube(side_length=1.2).set_color(BLUE)   #가까운 큐브
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   #먼 큐브
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   #상단 캡션
        cam.add_fixed_in_frame_mobjects(cap)   #제목을 화면에 고정해요
        cap.to_edge(UP)   #제목을 화면 상단으로 옮겨요
        self.add(axes, near, far, cap)   #축, 두 큐브, 제목을 씬에 추가해요
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   #뷰를 명시적으로 설정해요
        cam.set_focal_distance(6.0)   #초점 거리를 6.0으로 당겨요: 원근이 강해져 두 투영의 차이가 드러나요
        win.play(FadeIn(near, far), run_time=0.5)   #두 큐브가 페이드 인돼요
        win.play(Wait(0.8))   #0.8초 유지하며 일반 투영을 봐요
        cam.exponential_projection = True   #지수 투영으로 전환해요: 먼 객체가 더 이상 과도하게 확대되지 않아요
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   #그에 맞게 캡션 텍스트를 바꿔요
        win.play(Wait(1.0))   #1.0초 유지하며 비교해요
        win.close()   #RTM 창을 닫아요
```

이 코드가 하는 일: 세그먼트 1은 원점과 두 단위 벡터 `RIGHT`, `UP`을 화면 좌표로 투영해 출력해요 — 투영은 **현재 뷰** 기준으로 계산되므로, 기울어진 뷰를 설정한 뒤에 물어봐야 의미가 있어요.

세그먼트 2는 초점 거리를 6.0으로 당겨 원근을 강화해요. 전반부는 일반 투영(선형 원근, 먼 초록색 큐브가 과장되게 커져요)이고, 중간에 `exponential_projection`을 `True`로 바꾸면 먼 객체가 즉시 정상 크기로 줄어들어요 — 이것이 두 투영 공식의 차이예요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> 참고:
>
> - `project_*`는 현재 투영 행렬 아래의 좌표를 반환하며, 뷰가 돌아가면 값도 바로 바뀌어요 — 판독값과 화면은 항상 일치해요.
> - `exponential_projection`은 런타임에 할당하는 즉시 적용되며, 초점 거리가 작을수록(원근이 강할수록) 두 투영의 차이가 더 뚜렷해요. 기본 선형 투영으로도 충분하고, 지수 투영은 초광각 깊은 씬에서만 고려할 만해요.

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | 캡처할 객체들이에요. |
| `**kwargs` | `Any` | — | `get_mobjects_to_display`로 전달돼요. |

**반환**: 없음. 업스트림 의미: 먼저 현재 뷰의 회전 행렬을 새로 고친 뒤, 객체를 카메라의 픽셀 배열로 "쏘아" 넣어요.

**영상 없음**: 이것은 Cairo 픽셀 캡처 파이프라인의 진입점이에요. RTM은 Vulkan 벡터 렌더링을 사용하며 쏘아 넣을 픽셀 배열이 없어요. [Camera](01-Camera-Cairo-기본-카메라.md) 페이지의 `capture_*` 계열과 같아요.

그 밖의 저빈도 메서드 중 `get_rotation_matrix`(현재 3×3 회전 행렬)와 위의 `project_*`는 순수 계산이라 항상 사용할 수 있어요. `add_fixed_*`는 해당 섹션을 참고하세요.

---

관련: [ThreeDScene](../특수-씬/02-ThreeDScene-3D-씬.md), [Camera](01-Camera-Cairo-기본-카메라.md), [MovingCamera](02-MovingCamera-움직일-수-있는-카메라.md), [씬 기초](../씬/01-씬-기초.md)