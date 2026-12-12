# ZoomedScene (화면 속 화면 줌 씬)

화면 속 화면 줌 씬이에요. `MovingCameraScene`의 하위 클래스로, 내장된 "줌 카메라"(`self.zoomed_camera`, 그 자체가 `MovingCamera`)와 확대된 결과를 보여 주는 작은 창(`self.zoomed_display`)이 있어요. `setup()`이 두 객체를 자동으로 만들어요.

줌이 켜지면 작은 창은 줌 카메라가 담는 내용을 계속 보여 줘요. 뷰 프레임을 작은 대상 위에 두면 그 대상이 창 안에서 커져요. RTM 테스트에서 화면 속 화면 체인 전체가 동작했어요(`animate=True` 진입 애니메이션과 수동 시퀀싱 포함).

## 매개변수

### 클래스 ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | 기본 카메라 클래스예요. 변경은 **권장하지 않음**: 작은 창을 기본 카메라에 등록하는 작업이 `MultiCamera`의 `add_image_mobject_from_camera`에 의존해요 |
| `zoomed_display_height` | `float` | `3` | 줌 창 높이예요(화면 공간 기준이며 기본 프레임과 비례 관계가 없어요). 양수라면 **어떤 값이든 받아요** |
| `zoomed_display_width` | `float` | `3` | 줌 창 너비예요. 양수라면 **어떤 값이든 받아요**; 예제 2에서는 `4`를 사용해요 |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | 작은 창의 중심 좌표예요. `None`(기본값)이면 `corner`로 위치가 정해지며, 보통 비워 둬요 |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | 작은 창이 어느 모서리에 놓일지예요. `UP + RIGHT`(오른쪽 위, 기본값), `DOWN + LEFT`(왼쪽 아래) 및 기타 방향 조합을 **받아요** |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | 작은 창과 모서리 사이의 간격이에요. 양수를 **받아요**; 예제 2에서는 `0.3`을 사용해요 |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | 줌 카메라(뷰 프레임)의 config예요. 보통 그대로 둬요 |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | 작은 창의 이미지 `ImageMobject`에 대한 config예요. 보통 비워 둬요 |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | 줌 뷰 프레임의 초기 위치예요(줌을 켠 직후 무엇이 확대될지 결정해요). 바꿀 수 있지만, 예제에서는 `frame.move_to()`로 제자리에서 이동시켜요 |
| `zoom_factor` | `float` | `0.15` | 줌 계수의 역수예요. 뷰 프레임 크기 = 작은 창 × `zoom_factor`이므로 **작을수록 확대가 커져요**. `0.05` ~ `0.5`를 **받아요**; 예제에서는 `0.15`와 `0.08`을 대조해요 |
| `image_frame_stroke_width` | `float` | `3` | 작은 창의 흰색 테두리 획 너비예요. `0`(테두리 없음) ~ `6`을 **받아요** |
| `zoom_activated` | `bool` | `False` | **직접 설정하는 것은 권장하지 않음**: `activate_zooming()`이 관리해요. 수동으로 `True`로 설정하면 등록 단계만 건너뛰게 되어 바로 실패해요 |
| `**kwargs` | `Any` | — | `MovingCameraScene.__init__`로 전달돼요(뷰 프레임 등, [MovingCameraScene](01-MovingCameraScene-카메라-팬과-줌.md) 참고) |

> **반환**: 없음(인스턴스를 생성해요).

#### 예제: 생성자 매개변수 바꾸기

같은 씬과 같은 애니메이션 세트에서 생성자 매개변수 네 개만 바꿔요. 기본 단계(`0.15`, `3×3`, 오른쪽 위)와 더 강한 단계(`0.08`, `4×2.5`, 왼쪽 아래)예요.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # 작고 밀도 높은 대상: 작은 텍스트와 점들이라 줌 없이는 읽을 수 없어요
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # 아주 작은 제목 텍스트
        Dot(radius=0.04, color=GREEN),              # 작은 점 두 개
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # 프레임 중앙에서 왼쪽 아래에 배치해요

class ZoomBase(ZoomedScene):
    LABEL = ""   # 하위 클래스가 이 클립의 제목 텍스트를 채워요
    KW = {}      # 하위 클래스가 ZoomedScene.__init__에 전달할 생성자 매개변수를 채워요

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # "KW"의 키를 ZoomedScene.__init__에 전달해요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        target = make_target()   # 확대할 작은 대상이에요
        self.add(target)   # 씬에 추가해요(여기서는 너무 작아서 읽을 수 없어요)
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # 상단 제목에 현재 생성자 매개변수를 보여 줘요
        self.add(cap)   # 씬에 추가해요(2D 씬에서 텍스트는 기본적으로 화면에 고정돼요)
        self.activate_zooming(animate=False)   # 줌을 켜요: 작은 창이 애니메이션 없이 즉시 나타나요
        self.zoomed_camera.frame.move_to(target)   # 돋보기의 뷰 프레임을 대상 위에 둬요
        win.play(Wait(0.8))   # 확대된 결과를 보기 위해 0.8초 동안 멈춰요
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # 대상을 오른쪽으로 1.2만큼 이동시켜 뷰 프레임 밖으로 보내요
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # 뷰 프레임이 대상을 따라가요
        win.play(Wait(0.4))   # 0.4초 동안 멈추고 마무리해요
        win.close()   # RTM 창을 닫아요


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # 기본 단계: 프레임 15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # 더 강한 단계: 프레임 8% = 약 12배 확대
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

이 코드가 하는 일: 각 클립은 너무 작아서 읽을 수 없는 대상(작은 텍스트 + 작은 점 두 개)을 배치하고, `activate_zooming(animate=False)`로 작은 창을 즉시 나타나게 한 뒤 줌 뷰 프레임을 대상 위로 `move_to` 해요. 그러면 작은 창이 확대된 그림을 바로 보여 줘요. 다음으로 대상이 뷰 프레임 밖 오른쪽으로 이동하고(창이 비어 버려요), 뷰 프레임이 그 뒤를 `animate.move_to`로 따라가 다시 정렬해요.

두 클립의 유일한 차이는 생성자 매개변수예요. 첫 번째는 기본 단계인 `0.15` / `3×3` / 오른쪽 위이고, 두 번째는 `0.08` / `4×2.5` / 왼쪽 아래에 `0.3` 간격으로 맞춘 약 12배 확대예요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> 참고: `zoom_factor`는 "작은 창 대비 뷰 프레임"을 뜻하므로 **작을수록 확대가 커져요**(`0.15` ≈ 6.7배, `0.08` ≈ 12.5배). "0.15배 확대"가 아니에요.
>
> 뷰 프레임 `self.zoomed_camera.frame`은 그냥 `MovingCamera`의 뷰 프레임이에요. 여기에 `.animate.move_to(...)`를 적용하면 돋보기가 대상을 따라가요(대상이 먼저 빠져나가게 두고 프레임이 뒤따라잡는 것이 뷰 프레임이 움직인다는 증거예요).
>
> 작은 창의 너비와 높이는 기본 프레임과 전혀 비례 관계가 없으므로 아무 값이나 넣어도 돼요. 모서리를 바꾸는 것은 `zoomed_display_corner`만 바꿔요.

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

줌을 활성화해요. 작은 창을 기본 카메라에 등록하고, 전경 레이어에 올리며, `zoom_activated`를 `True`로 설정해요. 그 뒤에야 `self.zoomed_camera.frame`이 "돋보기의 뷰 프레임"이 되고, 이 프레임을 `animate`하면 어디를 확대할지 정할 수 있어요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: 작은 창이 한 프레임에 나타나요. `True`: "카메라가 밀고 들어오기"와 "작은 창이 튀어나오기"를 두 개의 진입 애니메이션으로 먼저 재생해요(내부적으로 `self.play`를 사용하므로 RTM에서는 먼저 `self.play = win.play`로 설정해야 해요) |

> **반환**: 없음.

#### 예제: `activate_zooming(animate)` 바꾸기

같은 씬에서 `animate` 매개변수만 바꾼 두 클립을 실행해요. 즉시 나타나기와 진입 애니메이션 포함이에요.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # 작고 밀도 높은 대상: 작은 텍스트와 점들이라 줌 없이는 읽을 수 없어요
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # 아주 작은 제목 텍스트
        Dot(radius=0.04, color=GREEN),              # 작은 점 두 개
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # 프레임 중앙에서 왼쪽 아래에 배치해요

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # 하위 클래스가 True로 바꾸면 작은 창의 진입 애니메이션을 볼 수 있어요
    LABEL = ""        # 하위 클래스가 이 클립의 제목 텍스트를 채워요

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # 두 클래스가 같은 zoom_factor를 공유하고 animate만 비교해요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # animate=True이면 activate_zooming이 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        target = make_target()   # 확대할 작은 대상이에요
        self.add(target)   # 씬에 추가해요
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # 상단 제목에 animate 값을 보여 줘요
        self.add(cap)   # 씬에 추가해요
        self.activate_zooming(animate=self.ANIMATE)   # False = 작은 창이 즉시 나타남; True = 카메라를 먼저 밀고 들어간 뒤 창을 튀어나오게 함
        self.zoomed_camera.frame.move_to(target)   # 돋보기의 뷰 프레임을 대상 위에 둬요
        win.play(Wait(0.8))   # 확대된 결과를 보기 위해 0.8초 동안 멈춰요
        win.close()   # RTM 창을 닫아요


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # 작은 창이 바로 나타나요
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # 진입 애니메이션을 재생해요
    LABEL = "activate_zooming(animate=True)"
```

이 코드가 하는 일: 기본 클래스는 `zoom_factor`를 `0.15`로 고정하고 하위 클래스만 `ANIMATE`를 바꾸게 해요. 첫 번째 클립은 `animate=False`라서 작은 창이 한 프레임에 나타나고 뷰 프레임이 곧바로 대상 위로 가서 확대를 시작해요. 두 번째 클립은 `animate=True`라서 먼저 "카메라가 밀고 들어오기"(뷰 프레임이 전체 화면에서 줌 크기로 줄어듦)를 재생하고, 이어서 "작은 창이 튀어나오기"(창이 모서리에서 펼쳐짐)를 재생한 뒤, 애니메이션이 끝난 다음에야 대상 위에 정렬해요.

두 클립은 같은 프레임으로 끝나요. 유일한 차이는 작은 창이 등장하는 방식이에요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> 참고: `animate=True`이면 `activate_zooming`이 애니메이션 두 개를 연달아 재생하므로, RTM에서는 먼저 `self.play = win.play`를 써야 해요. 그렇지 않으면 애니메이션이 재생되지 않아요.
>
> `activate_zooming` 전에는 작은 창이 아직 기본 카메라에 등록되지 않아 프레임에서 전혀 보이지 않으므로, `frame.move_to(target)`은 그 **뒤에** 와야 해요. 두 하위 클래스는 불리언 하나만 다르므로 `ANIMATE`를 바꿔 가며 나란히 다시 실행할 수 있어요.

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

각각 "카메라가 밀고 들어오기" 애니메이션, "작은 창이 튀어나오기" 애니메이션, 현재 줌 비율을 반환해요. 진입 과정을 직접 시퀀싱하고 싶을 때 `activate_zooming(animate=True)` 대신 이 세 가지를 사용해요.

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | 밀고 들어오기 애니메이션의 지속 시간이에요(`get_zoom_in_animation` 전용, 예제에서는 `1.2` 사용) |
| `**kwargs` | `Any` | — | `ApplyMethod`로 전달돼요(두 애니메이션 메서드 모두 받아요. 예: `run_time=0.8`) |

> **반환**: 두 애니메이션 메서드는 `ApplyMethod`를 반환해요(재생하려면 `win.play`에 넘겨요). `get_zoom_factor`는 `float` 줌 비율을 반환하며(매개변수 없음), `= 뷰 프레임 높이 ÷ 작은 창 높이`로 측정되고 생성자 매개변수 `zoom_factor`와 일치해요.

#### 예제: `get_zoom_in_animation` 직접 조립하기

`activate_zooming(animate=True)` 안의 세 단계를 직접 수행하며 속도를 완전히 제어하고, 마지막에 `get_zoom_factor()`를 출력해요.

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # 작고 밀도 높은 대상: 작은 텍스트와 점들이라 줌 없이는 읽을 수 없어요
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # 아주 작은 제목 텍스트
        Dot(radius=0.04, color=GREEN),              # 작은 점 두 개
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # 프레임 중앙에서 왼쪽 아래에 배치해요

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # 기본 0.15 단계

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # 아래에서 직접 시퀀싱하는 모든 애니메이션은 win.play를 통해 실행돼요
        target = make_target()   # 확대할 작은 대상이에요
        self.add(target)   # 씬에 추가해요

        # activate_zooming(animate=True)의 세 단계를 직접 수행하며 템포를 직접 맞춰요:
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) 작은 창을 기본 카메라에 등록해요
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) "카메라가 밀고 들어오기": 뷰 프레임이 전체 화면에서 줌 크기로 줄어들어요
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) "작은 창이 튀어나오기": 창 위치에서 펼쳐져 나와요
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # 뷰 프레임과 작은 창을 맨 위에 올려요

        ratio = self.get_zoom_factor()   # 줌 비율 = 줌 뷰 프레임 높이 / 작은 창 높이
        print("get_zoom_factor() =", ratio)   # 줌 비율을 콘솔에 출력해요
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # 상단에도 복사본을 보여 줘요
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # 씬에 추가해요
        self.zoomed_camera.frame.move_to(target)   # 돋보기의 뷰 프레임을 대상 위에 둬요
        win.play(Wait(0.8))   # 확대된 결과를 보기 위해 0.8초 동안 멈춰요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: `activate_zooming(animate=True)`를 분해해 직접 구성해요. (1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)`로 작은 창을 기본 카메라에 등록하고(`activate_zooming`이 내부에서 가장 먼저 하는 일이에요), (2) `get_zoom_in_animation(run_time=1.2)`를 재생해 뷰 프레임이 전체 화면에서 줌 크기로 줄어들게 하고, (3) `get_zoomed_display_pop_out_animation(run_time=0.8)`을 재생해 작은 창이 모서리에서 튀어나오게 한 뒤, `add_foreground_mobjects`로 뷰 프레임과 작은 창을 최상위 레이어에 올려요.

그다음 `get_zoom_factor()`가 줌 비율을 콘솔과 화면 상단에 모두 출력하고, 마지막으로 대상 위에 정렬해 확대된 결과를 보여 줘요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> 참고: 세 단계의 순서는 바꿀 수 없어요. 작은 창은 두 애니메이션이 재생되기 전에 등록되어야 하고, 마지막에 `add_foreground_mobjects(...)`가 뷰 프레임과 작은 창을 최상위 레이어에 올려야 해요. 그렇지 않으면 씬 콘텐츠가 작은 창 위를 덮어요.
>
> `get_zoom_in_animation`의 기본값은 `run_time=2`예요. 직접 시퀀싱할 때는 템포에 맞게 원하는 값을 넘겨요.
>
> `get_zoom_factor()`는 측정 결과 `0.15`를 반환하며, 이는 생성자 매개변수 `zoom_factor`의 값과 정확히 같아요(뷰 프레임 높이 ÷ 작은 창 높이).

---

관련: [MovingCameraScene](01-MovingCameraScene-카메라-팬과-줌.md), [MovingCamera](../카메라/02-MovingCamera-움직일-수-있는-카메라.md), [씬 기초](../씬/01-씬-기초.md)