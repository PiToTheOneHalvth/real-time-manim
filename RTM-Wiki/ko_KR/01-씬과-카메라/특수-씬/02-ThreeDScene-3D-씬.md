# ThreeDScene (3D 씬)

3D 뷰 제어 씬이에요. `Scene`을 `ThreeDCamera` 위로 바꿔 얹고, 언제든지 뷰(`phi` / `theta` / `gamma`), 줌(`zoom`), 프레임 중심을 바꿀 수 있게 해줘요. 여기에 더해 주변 회전, 3D 착시 흔들림, 객체를 화면에 고정하는 fixed 계열, 그리고 확장 서브클래스 `SpecialThreeDScene`도 제공해요. 각도는 항상 **라디안**이에요(`70 * DEGREES`는 70°).

RTM에서 이 모든 것이 렌더링되며 동작이 검증되어 있어요. 다만 두 "뷰" 생성자 매개변수는 저장만 될 뿐 그 자체로는 효과가 없다는 점에 유의하세요(예제 1 참고).

## 매개변수

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | 카메라 클래스예요. **전달 가능**: `ThreeDCamera`(기본값). 다른 것으로 바꾸는 것은 **권장하지 않음** — 아래의 모든 `phi`/`theta`/`gamma`/`zoom`이 `ThreeDCamera`의 속성을 기반으로 동작해요 |
| `ambient_camera_rotation` | `dict \| None` | `None` | **저장만 되고 사용되지 않음**: `{"theta": 0.15}` 같은 형태인데, 업스트림에서는 `self.ambient_camera_rotation`에 걸어둘 뿐 라이브러리 어디에서도 읽지 않으며, 테스트에서도 프레임이 꿈쩍하지 않았어요. 회전하려면 `construct`에서 `begin_ambient_camera_rotation()`을 호출하세요(예제 3) |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **저장만 되고 나중에야 사용됨**: 마찬가지로 먼저 저장만 되고, `set_to_default_angled_camera_orientation()`이 호출될 때만 읽혀 적용돼요(예제 1). 각도를 직접 설정하려면 `set_camera_orientation`을 사용하세요 |
| `**kwargs` | `Any` | — | `Scene.__init__`으로 전달돼요(`random_seed` 등, [씬 기초](../씬/01-씬-기초.md) 참고) |

> **반환**: 없음(인스턴스를 생성해요).

짝을 이루는 메서드(`default_angled_camera_orientation_kwargs`를 읽는 유일한 곳)는 다음과 같아요.

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

저장된 앵글 뷰 딕셔너리를 `set_camera_orientation`에 넘겨줘요(`kwargs`로 그 자리에서 덮어쓸 수 있어요. 예: `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`). **반환**: 없음.

#### 예제: 생성자 매개변수 바꾸기

아무것도 넘기지 않으면 시작 뷰는 실제로 **정면**이에요(`phi=0°`, `theta=0°`. 고전적인 사선 각도는 저절로 나타나지 않아요). 두 뷰 생성자 매개변수는 저장만 되고 사용되지 않아요 — `default_angled_camera_orientation_kwargs`는 `set_to_default_angled_camera_orientation()`을 기다렸다가 적용되고, `ambient_camera_rotation`은 업스트림에서 아예 읽는 곳이 없어요.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 교체해요
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # 씬 메서드들은 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = ThreeDAxes()   # 기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   # 기준이 될 파란 큐브
        cap = Text("", font_size=30, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        self.add_fixed_in_frame_mobjects(cap)   # 뷰가 어떻게 돌아가든 시청자를 향하도록 제목을 화면에 고정해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(axes, cube, cap)   # 축, 큐브, 제목을 씬에 추가해요
        say(cap, "default phi=0° theta=0°")   # 아무것도 넘기지 않음: 시작은 정면 뷰
        win.play(FadeIn(cube), run_time=0.5)   # 큐브를 페이드인해요
        win.play(Wait(1.4))   # 기본 뷰를 보기 위해 1.4초 멈춰요
        self.set_to_default_angled_camera_orientation()   # 저장된 기본 앵글 뷰 {phi:70°, theta:-135°}를 적용해요
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # manim의 고전적인 사선 뷰로 점프해요
        win.close()   # RTM 창을 닫아요


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # 생성자 매개변수는 self.default_angled_camera_orientation_kwargs에 저장될 뿐, 저절로 쓰이지는 않아요
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # 씬 메서드들은 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = ThreeDAxes()   # 기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   # 기준이 될 파란 큐브
        cap = Text("", font_size=30, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        self.add_fixed_in_frame_mobjects(cap)   # 제목을 화면에 고정해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(axes, cube, cap)   # 축, 큐브, 제목을 씬에 추가해요
        say(cap, "ctor kwarg stored ... view unchanged")   # 생성자 매개변수를 넘겼지만 아무도 읽지 않아요
        win.play(FadeIn(cube), run_time=0.5)   # 큐브를 페이드인해요
        win.play(Wait(1.4))   # 여전히 정면 뷰: 매개변수만 넘기는 것은 효과가 없어요
        self.set_to_default_angled_camera_orientation()   # 이 메서드를 호출해야만 읽고 적용해요
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # 이번에는 커스텀 phi=60° theta=-45°로 점프해요
        win.close()   # RTM 창을 닫아요


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # 이 생성자 매개변수도 self.ambient_camera_rotation에 저장만 되고, 라이브러리 어디에서도 읽지 않아요(업스트림이 이래요)
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # 씬 메서드들은 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = ThreeDAxes()   # 기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   # 기준이 될 파란 큐브
        cap = Text("", font_size=30, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        self.add_fixed_in_frame_mobjects(cap)   # 제목을 화면에 고정해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(axes, cube, cap)   # 축, 큐브, 제목을 씬에 추가해요
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # 회전하는지 구분할 수 있도록 먼저 사선 뷰를 설정해요
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # 큐브를 페이드인해요
        win.play(Wait(1.5))   # 프레임이 꿈쩍하지 않아요: 아무도 이 매개변수를 읽지 않아요
        self.begin_ambient_camera_rotation(rate=0.15)   # 주변 회전은 메서드를 통해서만 동작해요
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # 이제 돌기 시작해요
        self.stop_ambient_camera_rotation()   # 정지해요
        win.play(Wait(0.3))   # 0.3초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 생성자 매개변수에 관한 세 개의 클립을 연달아 보여줘요.

- 첫 번째는 아무것도 넘기지 않고 정면에서 시작한 뒤, `set_to_default_angled_camera_orientation()`을 호출해 저장된 고전적 사선 뷰(70° / -135°)로 점프해요.
- 두 번째는 생성 시점에 커스텀 `{phi: 60°, theta: -45°}`를 넘기지만 프레임은 **여전히 움직이지 않아요**(매개변수만으로는 사용되지 않음). 같은 메서드를 호출해야 커스텀 각도로 점프해요.
- 세 번째는 `ambient_camera_rotation={"theta": 0.15}`를 넘겨도 프레임이 꿈쩍하지 않다가, `begin_ambient_camera_rotation()`을 호출하는 쪽으로 바꾸면 돌기 시작해요 — 두 매개변수가 모두 "저장만 되고 사용되지 않음"임을 증명하는 대조 실험이에요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> 참고: 생성자 매개변수가 효과가 없는 것은 업스트림 `manim` 0.21의 기존 동작이에요. 커맨드라인 렌더링과 RTM이 완전히 같으니 RTM 문제가 아니에요.
>
> 일상적으로 사선 뷰를 설정하는 가장 직접적인 방법은 `construct`에서 `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)`를 쓰는 것이고, `default_angled_camera_orientation_kwargs`의 의의는 "한 번 미리 저장해 두고 언제든 그 상태로 되돌아가기"예요.
>
> `ambient_camera_rotation` 매개변수는 그냥 무시해도 돼요. 주변 회전의 올바른 경로는 예제 3의 `begin_ambient_camera_rotation()`이에요.

### set_camera_orientation / move_camera

`set_camera_orientation`은 뷰를 **즉시** 설정하고(애니메이션 없이 한 프레임 점프), `move_camera`는 **애니메이션과 함께** 이동해요(내부에서 `self.play(...)`를 호출하므로 RTM에서는 먼저 `self.play = win.play`로 연결해야 해요). 두 메서드에서 매개변수의 의미는 같고, `None`으로 넘긴 매개변수는 그대로 유지돼요.

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None`(변경 없음) | 극각(라디안): `0` = 정면에서 수직으로 내려다보는 뷰, `70 * DEGREES` ≈ 고전적 사선 뷰. **전달 가능**: 임의의 라디안 값 |
| `theta` | `float \| None` | `None`(변경 없음) | 방위각(라디안): 수직축을 중심으로 얼마나 회전할지, 고전적 값은 `-135 * DEGREES` |
| `gamma` | `float \| None` | `None`(변경 없음) | 롤 각도(라디안): 뷰 축을 중심으로 프레임이 "고개를 기울이는" 정도. 크게 잡는 것은 **권장하지 않음**, 텍스트가 거꾸로 돌아가요 |
| `zoom` | `float \| None` | `None`(변경 없음, 즉 `1.0`) | 줌 배율: `>1`이면 확대, `<1`이면 축소. **전달 가능**: 보통 `0.5` ~ `3`, 너무 크면 검은 화면만 남아요 |
| `focal_distance` | `float \| None` | `None`(변경 없음) | 초점 거리(원근 강도). 보통은 비워 두고 `zoom`과 함께 조정할 때만 써요 |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None`(프레임 중심) | 프레임 중심을 어떤 객체나 좌표로 옮겨요. **전달 가능**: mobject 또는 `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | `move_camera` 전용: 카메라 이동과 **동시에** 재생할 다른 애니메이션 |
| `**kwargs` | `Any` | — | `move_camera` 전용: `self.play`로 전달돼요(예: `run_time=1.2`). `set_camera_orientation`은 애니메이션이 없어서 넘겨도 아무 일도 없어요 |

> **반환**: 없음.

#### 예제: `set_camera_orientation` / `move_camera` 바꾸기

`set_camera_orientation`은 한 번에 도달하고, `move_camera`는 미끄러지듯 이동해요. 하나의 예제에서 다섯 가지 진입점 — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — 를 차례로 짚고 마지막에 전부 초기화해요.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 교체해요
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # move_camera는 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = ThreeDAxes()   # 기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   # 기준이 될 파란 큐브
        cap = Text("", font_size=30, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        self.add_fixed_in_frame_mobjects(cap)   # 제목을 화면에 고정해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(axes, cube, cap)   # 세 객체를 씬에 추가해요

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # 애니메이션 없이 새 뷰로 즉시 점프해요
        win.play(Wait(0.8))   # 결과를 보기 위해 0.8초 멈춰요

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # 새 phi/theta로 궤도를 애니메이션해요
        win.play(Wait(0.3))   # 0.3초 멈춰요

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # 뷰 축을 중심으로 프레임을 25° 롤해요
        win.play(Wait(0.3))   # 0.3초 멈춰요

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # 1.8배로 확대해요
        win.play(Wait(0.3))   # 0.3초 멈춰요

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # 프레임 중심을 큐브 위로 옮겨요
        win.play(Wait(0.6))   # 0.6초 멈춰요

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # phi/theta/gamma/zoom을 한 번에 초기화해요
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # 0.5초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 `set_camera_orientation`으로 `phi=30°`의 내려다보는 뷰로 한 프레임 만에 점프한 뒤, `move_camera`로 `70°/-45°`까지 미끄러지듯 이동해요. 이어서 같은 `move_camera`로 세 가지 "부분" 매개변수를 차례로 보여줘요: `gamma`는 프레임을 25° 롤하고, `zoom=1.8`은 확대하며, `frame_center=cube`는 프레임 중심을 큐브로 옮겨요(앞의 둘은 중심을 움직이지 않고, 이것은 줌을 바꾸지 않아요).

마지막으로 `set_camera_orientation` 한 번으로 `phi`/`theta`/`gamma`/`zoom`/`frame_center`를 모두 초기화하면 카메라가 고전적인 사선 전체 뷰로 돌아와요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> 참고: `set_camera_orientation`에는 애니메이션이 없어요(한 프레임 점프). 부드러운 전환에는 `move_camera`를 쓰세요. `move_camera`는 내부에서 `self.play`를 호출하므로 RTM에서는 반드시 먼저 `self.play = win.play`를 써야 하고, 그러지 않으면 카메라가 움직이지 않아요. 각도는 모두 라디안이라 `25 * DEGREES`는 25°예요.
>
> 초기화할 때 `frame_center=ORIGIN`을 잊지 마세요 — `phi/theta`만으로는 앞서 옮겨둔 프레임 중심이 그대로 남아요.
>
> 또한 `zoom` **생성자 매개변수**는 예전부터 동작했지만, 런타임의 `move_camera(zoom=…)` / `set_zoom`은 2026-10-17에야 RTM에서 실제로 효과가 생겼어요(그 전에는 `camera_state`가 `ThreeDCamera`의 한 번 쓰고 마는 죽은 속성인 `camera.zoom`을 읽었고, 애니메이션은 `zoom_tracker` / `get_zoom`을 구동했어요). 그래서 이 클립의 `zoom=1.8` 확대는 당시에는 효과가 없었고, 이 항목은 수정 이후 기준으로 작성되었어요.

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

주변 회전은 축을 중심으로 일정하게 돌아가고(음수면 반대로), 회전은 "재생 중"에만 진행돼요. 그래서 `Wait`와 짝지으면 익숙한 궤도 전환 효과를 얻을 수 있어요. 3D 착시 회전은 현재 뷰 주변에서 살짝 흔들려 깊이감을 만들어요.

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02`(착시 회전 `1`) | 초당 회전 라디안 / 흔들림 속도. **전달 가능**: 임의의 실수, 예제에서는 `0.15`, `0.2`를 사용해요. 음수면 반대로 돌아요 |
| `about` | `str` | `"theta"` | 어느 축을 중심으로 돌지: `"theta"`(수직축 궤도), `"phi"`(피치), `"gamma"`(롤) 중 하나 |
| `origin_phi` | `float \| None` | `None`(현재 값을 사용) | 착시가 흔들리는 기준 극각, 보통 비워 둬요 |
| `origin_theta` | `float \| None` | `None`(현재 값을 사용) | 착시가 흔들리는 기준 방위각, 보통 비워 둬요 |

> **반환**: 없음(`stop_*`의 `about`과 `begin_*`의 `about`은 짝을 이뤄야 해요).

#### 예제: 주변 회전 / 3D 착시 바꾸기

주변 회전은 축을 중심으로 일정하게 돌아가고, 도는 동안 프레임이 "재생 중"이어야 해요(RTM에서는 `win.play(Wait(...))` 중이라는 뜻). 3D 착시는 현재 뷰 주변에서 살짝 흔들려요.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 교체해요
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # 씬 메서드들은 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = ThreeDAxes()   # 기본 3D 축
        cube = Cube(side_length=1.5).set_color(BLUE)   # 기준이 될 파란 큐브
        cap = Text("", font_size=30, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        self.add_fixed_in_frame_mobjects(cap)   # 제목을 화면에 고정해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(axes, cube, cap)   # 세 객체를 씬에 추가해요
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # 먼저 사선 뷰를 설정해요

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # 수직축을 중심으로 초당 0.15라디안씩 일정하게 궤도 회전해요
        win.play(Wait(1.6))   # 도는 동안 계속 기다려야 프레임이 계속 회전해요
        self.stop_ambient_camera_rotation()   # 정지해요(about은 begin에 넘긴 것과 같아야 해요)

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # 극각 방향 회전으로 전환해요
        win.play(Wait(1.6))   # 도는 동안 계속 기다려요
        self.stop_ambient_camera_rotation(about="phi")   # 정지해요

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # 깊이감을 위해 현재 뷰 주변에서 살짝 흔들어요
        win.play(Wait(1.6))   # 흔들리는 동안 계속 기다려요
        self.stop_3dillusion_camera_rotation()   # 정지해요
        win.play(Wait(0.3))   # 0.3초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 카메라를 사선 뷰로 설정한 뒤 세 구간의 회전을 시작해요. 첫 번째는 수직축(`about="theta"`)을 중심으로 1.6초 동안 일정하게 궤도 회전하고 멈춰요. 두 번째는 `about="phi"`로 바꿔 피치 방향으로 1.6초 더 돌고, `stop`에도 같은 `about`을 넘겨줘요. 세 번째는 3D 착시 회전(`rate=1`)을 시작해 현재 뷰 주변에서 살짝 흔들려 깊이감을 주고, 마지막으로 정지하고 마무리해요.

전체 과정에서 상단 제목은 화면에 고정되어 있으므로 계속 시청자를 향해요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> 참고: `stop_*`의 `about`은 `begin_*`에 넘긴 것과 일치해야 해요(`theta`와 `phi`가 각자 정지해요. 잘못 넘기면 멈추지 않아요).
>
> 회전은 "재생 중"에만 진행되므로, RTM에서는 `win.play(Wait(1.6))` 같은 대기 중에 돌아요 — 재생 루프에 진입하지 않는 형태로 바꾸지 마세요. 생성자 매개변수 `ambient_camera_rotation`은 이 효과가 없어요(예제 1 참고). 회전하려면 반드시 메서드를 호출해야 해요.

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects`는 객체를 화면에 "고정"해요(위치와 방향이 모두 잠겨서 카메라가 어떻게 돌아가든 움직이지 않아요 — 3D 씬의 제목이나 수식에 좋아요). `add_fixed_orientation_mobjects`는 **방향**만 잠가요(텍스트는 항상 카메라를 향하지만 위치는 여전히 3D 공간에 있어서 카메라 원근에 따라 함께 이동해요). `remove_*`는 해당 잠금을 해제해요.

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 고정할(또는 해제할) 객체들이에요. 한 번에 여러 개를 넘길 수 있어요 |
| `**kwargs` | `Any` | — | `add_fixed_orientation_mobjects` 전용: `use_static_center_func: bool`, `center_func: Callable`로 방향 잠금의 중심점 알고리즘을 제어해요. 보통은 비워 둬요 |

> **반환**: 없음.

#### 예제: `add_fixed_in_frame_mobjects` 바꾸기

같은 씬에 두 객체를 둬요. 제목은 `fixed_in_frame`(위치와 방향 모두 잠금), 라벨은 `fixed_orientation`(방향만 잠금)을 사용하고, 한 바퀴 궤도 회전한 뒤 잠금을 해제하면 둘 다 즉시 평범한 3D 객체로 돌아와요.

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # move_camera는 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = ThreeDAxes()   # 기본 3D 축
        cube = Cube(side_length=1.2).set_color(BLUE)   # 기준이 될 파란 큐브
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # 화면 고정을 보여주는 제목
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # 방향 잠금을 보여주는 라벨
        tag.next_to(cube, UP)   # 라벨을 3D 공간에서 큐브 위에 둬요
        self.add_fixed_in_frame_mobjects(title)   # 제목: 위치와 방향 모두 화면에 잠금
        title.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add_fixed_orientation_mobjects(tag)   # 라벨: 방향만 잠그고 위치는 여전히 3D 공간에 있어요
        self.add(axes, cube, tag)   # 축, 큐브, 라벨을 씬에 추가해요(제목은 이미 고정됨)
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # 사선 뷰를 설정해요
        win.play(Wait(0.8))   # 두 객체의 위치를 보기 위해 0.8초 멈춰요

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # 90° 궤도 회전: 제목은 꿈쩍하지 않고, 라벨은 큐브와 함께 프레임 안에서 움직여요
        win.play(Wait(0.4))   # 0.4초 멈춰요

        self.remove_fixed_in_frame_mobjects(title)   # 화면 고정을 해제해요
        self.remove_fixed_orientation_mobjects(tag)   # 방향 잠금을 해제해요
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # 한 번 더 궤도 회전: 두 객체 모두 평범한 3D 객체가 되어 뷰와 함께 기울어요
        win.play(Wait(0.4))   # 0.4초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 사선 뷰를 설정해 두 객체의 초기 상태를 보여줘요 — 노란 제목은 화면 상단에 붙어 있고, 초록 라벨은 3D 공간에서 큐브 위에 매달려 있어요.

첫 번째 `move_camera`가 90° 궤도 회전할 때 제목은 꿈쩍하지 않고(고정되어 있으므로), 라벨은 큐브와 함께 프레임 안에서 위치가 바뀌어요(위치가 여전히 3D 공간에 있으므로). 이어서 두 잠금을 모두 해제하면 두 번째 궤도 회전에서 둘 다 평범한 3D 객체가 되어 뷰와 함께 기울고, 함께 뒤쪽으로 돌아가요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> 참고: `add_fixed_in_frame_mobjects`는 객체를 **바로 씬에 추가**하므로 `self.add(...)`를 다시 할 필요가 없어요(예제에서 제목이 `self.add` 인자에 없는 이유예요). `remove_*`는 잠금만 해제하고 객체는 씬에 남아 있어요.
>
> "항상 카메라를 향하되 원근에 따라 밀려나야 하는" 텍스트(객체에 붙은 라벨 등)에는 `fixed_orientation`을, 완전히 고정된 것(제목, 캡션)에는 `fixed_in_frame`을 쓰세요.

### class SpecialThreeDScene

강화된 `ThreeDScene`이에요. 셰이딩과 지수 투영이 기본으로 켜져 있고, 3D 축 세트와 구에 대한 기본 매개변수를 자체적으로 갖고 있어요.

짝을 이루는 메서드: `get_axes()`는 3D 축을 만들고, `get_sphere(**kwargs)`는 구를 만들며, `get_default_camera_position()`은 기본 뷰 딕셔너리를 반환하고, `set_camera_to_default_position()`은 카메라를 기본 사선 뷰로 되돌려요.

> 업스트림 `manim` 0.21의 이 서브클래스에는 **세 가지 버그**가 있어요(생성 중에 `self.renderer`를 읽고, 기본 `three_d_axes_config`에 제거된 `tick_frequency`가 들어 있고, `get_axes`가 제거된 `axis.tick_marks`를 사용해요). 그대로 상속하면 커맨드라인 렌더링에서도 크래시가 나요.
>
> 예제에서 세 가지 우회 방법을 제시하니 그대로 복사하면 렌더링이 동작해요.

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | 축을 구의 반지름에서 잘라요(무한히 뻗지 않게). **전달 가능**: `False`를 주면 축이 구를 통과해 뻗어요 |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | 셰이딩 + 지수 투영. 보통은 건드리지 않아요 |
| `three_d_axes_config` | `dict` | 소스 참고 | `get_axes()`의 매개변수예요. 업스트림 기본값에 이미 사라진 `tick_frequency`가 들어 있어서 예제에서는 자체 `AXIS_CFG`로 바꿔 넣어요 |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | `get_sphere()`의 기본 매개변수로, `get_sphere(**kwargs)`가 그 자리에서 덮어쓸 수 있어요 |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | 서브클래스 자체의 기본 사선 뷰예요(`ThreeDScene`이 저장하는 `-135°`가 아니라 `-110°`라는 점에 주의하세요) |
| `low_quality_config` | `dict` | 소스 참고 | **신경 쓸 필요 없음**: ManimCE가 `-ql` 등급에 주는 오버라이드 설정이며, RTM에는 등급이 없어서 이 필드를 읽지 않아요 |
| `**kwargs` | `Any` | — | `ThreeDScene.__init__`으로 전달돼요 |

> **반환**: 없음(인스턴스를 생성해요).

#### 예제: `SpecialThreeDScene` 바꾸기

`SpecialThreeDScene`은 잘린 축, 반투명 구, 자체 기본 뷰를 갖고 있어요. 세 가지 우회 방법은 업스트림의 세 버그에 각각 대응하며 주석에 적혀 있어요.

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# 업스트림 manim 0.21 버그 2: 기본 three_d_axes_config의 tick_frequency는
# 0.21의 NumberLine에 더 이상 없어서 그대로 넘기면 TypeError가 나요. 그 항목을 빼요
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # 업스트림 manim 0.21 버그 1: SpecialThreeDScene는 super().__init__() 전에
        # self.renderer를 읽어요. 그래서 camera_config만 가진 대역 객체를 넣어둬요
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # tick_frequency가 들어 있는 기본 축 설정을 바꿔 넣어요

    def get_axes(self):
        # 업스트림 manim 0.21 버그 3: NumberLine에 더 이상 tick_marks 속성이 없어요.
        # 그래서 get_tick_marks()를 대신 사용해요. 나머지는 manim 소스 그대로예요
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 연결해요
        self.play = win.play   # move_camera는 내부에서 self.play를 호출하므로 먼저 창에 연결해요
        axes = self.get_axes()   # three_d_axes_config로 만들어요. 축은 구의 반지름에서 잘려요
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # sphere_config 기본값은 radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # 상단 제목
        self.add_fixed_in_frame_mobjects(cap)   # 제목을 화면에 고정해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(axes, sphere, cap)   # 축, 구, 제목을 씬에 추가해요
        self.set_camera_to_default_position()   # default_angled_camera_position(phi=70° theta=-110°)으로 돌아가요
        print("default view:", self.get_default_camera_position())   # 기본 뷰를 콘솔에 출력해요
        win.play(Wait(0.8))   # 기본 사선 뷰를 보기 위해 0.8초 멈춰요
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # 깊이감을 보여주도록 궤도 회전해요
        win.play(Wait(0.4))   # 0.4초 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 세 가지 우회 방법(`renderer` 대역 객체, `tick_frequency` 제거, `get_axes` 오버라이드)으로 업스트림 버그를 메우고, 이어서 설정으로 "구의 반지름에서 잘린" 축과 반투명 구를 만들고 제목을 고정해요.

`set_camera_to_default_position()`이 이 서브클래스 자체의 기본 사선 뷰로 돌아가고(콘솔에도 `get_default_camera_position()`의 내용이 출력돼요), 0.8초 멈춘 뒤 `move_camera`가 한 번 궤도 회전해 깊이감을 보여줘요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> 참고: 세 가지 우회 방법이 모두 필요해요(`self.renderer` 대역 객체, `tick_frequency` 제거, `get_tick_marks()`). 하나라도 빠지면 크래시가 나니 그대로 복사하세요 — RTM 전용 패치가 아니라 순수 커맨드라인 렌더링에도 필요한 것들이에요.
>
> `SpecialThreeDScene`의 기본 뷰는 `phi=70° theta=-110°`로, `ThreeDScene` 생성자에 저장되는 `-135°`와 같지 않으니 섞어 쓰지 마세요.
>
> `low_quality_config`는 ManimCE의 `-ql` 저화질 등급을 위한 설정이에요; RTM에는 등급이 없어서 이 필드는 영원히 읽히지 않아요.

---

관련: [ThreeDCamera](../카메라/03-ThreeDCamera-3D-카메라.md), [MovingCameraScene](01-MovingCameraScene-카메라-팬과-줌.md), [씬 기초](../씬/01-씬-기초.md)
