# MovingCameraScene (카메라 팬과 줌)

카메라가 움직일 수 있는 씬이에요. 뷰 프레임 `self.camera.frame`은 `ScreenRectangle`이고, 이것을 애니메이션하면 화면이 팬되고 줌돼요. `frame`이 움직이는 동안에는 씬 전체가 "움직이는 중"으로 간주되어 프레임마다 다시 그려져요.

## 매개변수

### class MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | 카메라 클래스. **넘길 수 있음**: `MovingCamera`(기본값), `MultiCamera`(`frame`도 있고 줌 카메라가 하나 더 있음), 그 밖의 다른 `Camera` 서브클래스; **권장하지 않음**: `Camera` — `frame`이 없어서 팬과 줌 전체가 동작하지 않아요 |
| `**kwargs` | `Any` | — | `Scene.__init__`으로 전달돼요; **아래 네 키워드만** 넘길 수 있어요(위 줄의 같은 이름 매개변수가 이미 `camera_class`를 차지하고 있음), 그 밖의 것을 넘기면 `TypeError`가 나요 |

> **반환**: 없음(인스턴스를 생성해요).

`**kwargs`가 받는 네 가지 키워드:

| 키워드 | 타입 / 기본값 | 허용 값 | 바꿀 만한가? |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None` (`config.seed`를 사용) | 아무 정수 | 바꿀 수 있어요; 재현성을 위해 숫자 하나를 하드코딩하세요; 프레임 차이는 아래 예제에 있어요 |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **바꿀 필요 없음**: RTM은 매 프레임 updater를 구동하고, 테스트에서 두 값 모두 똑같이 렌더링돼요 |
| `skip_animations` | `bool` / `False` | `True`, `False` | **바꿀 필요 없음**: RTM은 manim의 skip 경로를 타지 않고 `animate`가 평소처럼 실행되며, 테스트에서 프레임이 동일해요 |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | 보통 비워 두세요 | **바꿀 필요 없음**: RTM이 창과 녹화를 직접 처리해요; 커스텀 렌더러는 시도해 본 적이 없으니 건드리지 마세요 |

#### 예제: `camera_class` 바꾸기

뷰 프레임 `self.camera.frame`은 `camera_class`가 `MovingCamera`(기본값)일 때만 존재해요. 일반 `Camera`로 바꾸면 `frame`이 없어져서 팬과 줌 전체가 동작하지 않아요.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # 카메라 클래스: "Camera"로 바꿔서 다시 실행하면 뷰 프레임이 사라져요

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # "camera_class"를 Scene.__init__에 넘겨요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # 프레임 왼쪽의 파란 사각형
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # 프레임 오른쪽의 빨간 사각형
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # 1번째 줄: 현재 카메라 클래스 이름
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # 2번째 줄: 뷰 프레임이 있는지
        ).arrange(DOWN, buff=0.08)   # 두 줄을 세로로 쌓아요
        head.move_to(left)   # 두 줄을 왼쪽 사각형 안에 넣어요; 카메라가 줌인하면 이것들도 같이 커져요
        self.add(left, right, head)   # 세 객체를 씬에 추가해요
        win.play(FadeIn(left), run_time=0.9)   # 왼쪽 사각형을 페이드인해요
        if hasattr(self.camera, "frame"):   # "frame"은 "MovingCamera"에만 있어요; 일반 "Camera"는 이 분기에 절대 들어오지 않아요
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # 프레임을 4로 줄이고 왼쪽으로 옮김 = 줌인
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # 프레임을 14로 키우고 다시 중앙으로 = 줌아웃
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 RTM 창을 열고 현재 씬을 거기에 바인딩한 다음, 프레임 양쪽에 사각형을 하나씩 놓고 "어떤 카메라를 쓰는지"와 "이 카메라에 뷰 프레임이 있는지"를 나타내는 두 줄의 텍스트를 왼쪽 사각형 안에 배치해요.

재생 중에는 왼쪽 사각형을 페이드인한 뒤 `self.camera`에 `frame`이 있는지 확인해요. 있으면 프레임을 4로 줄여 왼쪽 사각형으로 옮기고(줌인), 다시 14로 키워 중앙으로 되돌려요(줌아웃). 없으면 아무것도 하지 않고 그냥 0.5초 기다려요. 그래서 `CAM`을 `Camera`로 바꿔 다시 실행하면 팬과 줌이 전혀 일어나지 않고, 두 줄은 `frame=True`에서 `frame=False`로 바뀌어요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> 참고: `MLWindow(w, h)`는 요청한 크기를 정확히 렌더링해요; 유효하지만 테스트되지 않은 조합은 안내 문구 한 줄을 출력하고, 범위를 벗어난 크기는 `OutputFormatError`를 발생시켜요.
>
> 두 레이블은 사각형 **안에**(월드 좌표) 있으므로, 카메라가 줌인하면 사각형과 함께 커져요 — 이것이 바로 "카메라가 정말 움직이고 있다"는 증거예요.
>
> 또한 `Camera`로 바꾸면 `self.camera.frame`이 존재하지 않으므로 예제는 `hasattr` 분기로 빠져요. 직접 작성한 코드가 `self.camera.frame`을 그대로 쓴다면 `AttributeError`가 나요.

#### 예제: `**kwargs` 바꾸기

`**kwargs`는 그대로 `Scene.__init__`에 전달돼요. `random_seed`는 난수 시퀀스를 바꾸므로 결과가 바로 눈에 보여요. 테스트에서 `always_update_mobjects` / `skip_animations`는 RTM의 프레임을 바꾸지 않아요(이 절 시작 부분의 `**kwargs` 표를 보세요).

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # 난수 시드: 7로 바꿔서 다시 실행하면 사각형 줄의 색 순서가 바뀌어요

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # "random_seed"를 Scene.__init__으로 전달해요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # 현재 시드를 화면 위쪽에 표시해요
        order = [0, 1, 2, 3, 4]   # 인덱스 리스트 0~4를 준비해요
        random.shuffle(order)   # 섞어요; 결과는 생성자 매개변수 "random_seed"가 결정해요
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # 다섯 가지 색
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # 비교할 수 있게 순서를 콘솔에 출력해요
        win.play(FadeIn(g), run_time=1.0)   # 줄 전체를 페이드인해요
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: `random_seed`가 결정하는 난수 시퀀스로 `[0, 1, 2, 3, 4]`를 섞은 다음, 섞인 순서대로 왼쪽에서 오른쪽으로 배열한 다섯 개의 색 사각형을 페이드인해요. 그동안 현재 시드는 화면 위쪽에 표시되고 섞인 결과는 콘솔에도 출력돼요.

이 씬에는 다른 무작위성 원천이 없으므로, 줄의 색 순서는 전적으로 `random_seed`라는 숫자 하나가 결정해요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> 참고: `random_seed`는 난수에만 영향을 주고 애니메이션 자체에는 영향을 주지 않아요. 매번 똑같이 나오게 하려면 `SEED`를 하드코딩하세요. 다른 정수를 넣으면 다른 배열이 나와요. 또한 `Square`는 기본적으로 획만 그리고 채우기가 없어요. 꽉 찬 사각형을 원하면 `.set_fill(color, 0.6)`을 직접 추가하세요.

같은 씬에서 이 숫자 하나만 바꿔도 두 영상은 픽셀 단위로 달라져요. 반면 다른 매개변수(예: `always_update_mobjects`, `skip_animations`)만 바꾸면 RTM이 출력하는 두 프레임은 바이트 단위로 동일해요:

| `**kwargs` | RTM 측정 결과 |
| --- | --- |
| `random_seed` | 시드에 따라 프레임이 바뀜(위 표) |
| `always_update_mobjects` | 차이 없음: RTM은 매 프레임 updater를 구동해요. manim의 "정지한 Wait는 모든 것을 얼린다"와 달라요 |
| `skip_animations` | 차이 없음: RTM은 manim의 skip 경로를 타지 않고 `animate`가 평소처럼 실행돼요 |

### self.camera.frame (뷰 프레임)

**하는 일**: 카메라의 뷰 프레임 mobject(`ScreenRectangle`)예요. 여기에 `save_state()` / `animate.set(width=...)` / `Restore(...)`를 호출하면 화면이 팬되고 줌돼요. `MovingCamera`가 제공하며 자체 생성자 매개변수는 없어요.

직접 읽고 쓸 수 있는 속성은 아래와 같아요(`.animate`로 바꾸면 카메라 움직임이 생겨요):

| 매개변수 | 타입 | 기본값 | 허용 값 | 바꿀 만한가? |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | 임의의 양수, 보통 `2` ~ `14` | 바꿀 수 있어요(줌이 바로 이것이에요); 객체 하나도 들어가지 않을 만큼 작게 만들지 마세요, 화면이 새까매져요 |
| `height` | `float` | `8.0` | 임의의 양수 | **직접 설정할 필요 없음**: `width` / `height`는 16:9로 고정되어 있어서 하나를 바꾸면 다른 하나가 자동으로 따라와요(`width=4` → `height=2.25`) |
| 위치 (`move_to()` / `shift()`) | `Point3DLike` | `[0, 0, 0]`(프레임 중심) | 임의의 좌표 | 바꿀 수 있어요(팬이 바로 이것이에요); `center()`는 메서드라서 대입할 수 없다는 점에 주의하세요 |

**반환**: 속성 자체는 `ScreenRectangle`이에요. 위치와 크기를 읽고 쓸 수 있어요(기본값 `height=8.0`, `width=14.222`).

#### 예제: `self.camera.frame`

`set(width=...)`는 줌만 바꾸고 `move_to(...)`는 중심만 바꿔요 — 두 일이 명확히 분리되어 있죠. `save_state()` + `Restore(...)`는 카메라를 처음의 전체 뷰로 되돌려요.

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # 뷰 프레임 너비: 더 가까이 가려면 2.0, 전체 뷰는 14.0으로 설정하세요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # 왼쪽 목표
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # 오른쪽 목표
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # 현재 뷰 프레임 너비를 표시해요

        def pin(m):   # 레이블을 뷰 프레임 아래쪽에 붙이고 프레임 너비에 맞춰 크기를 조절해서, 화면상 크기가 절대 변하지 않게 해요
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # 너비 레이블을 뷰 프레임 아래쪽에 고정해요
        self.add(a, b, t)   # 세 객체를 씬에 추가해요
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # 기본값 height 8.0, width 14.222
        self.camera.frame.save_state()   # 현재(전체 뷰) 상태를 기억해 두어 나중에 Restore로 되돌릴 수 있게 해요
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # 너비만 바꿈 = 줌만, 프레임 중심은 움직이지 않아요
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # 중심만 바꿈 = 팬만, 줌은 변하지 않아요
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # 너비는 위에서 설정한 값 그대로이고, 중심이 a로 이동했어요
        win.play(Restore(self.camera.frame), run_time=1.5)   # save_state에서 저장한 전체 뷰로 되돌아가요
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 양쪽에 사각형을 하나씩 놓고 카메라를 따라다니는 너비 레이블을 아래쪽에 배치한 뒤, 뷰 프레임의 초기 크기(`height=8.0`, `width=14.222`)를 출력하고, `save_state()`로 전체 뷰를 기억해 둬요.

그다음 순서대로 세 단계를 거쳐요 — `width`만 바꾸기(프레임 중심은 움직이지 않고 줌만), `move_to`만 바꾸기(줌은 변하지 않고 팬만), 그리고 `Restore`로 원래 전체 뷰로 한 번에 되돌아간 뒤 0.5초 기다리고 끝나요. 콘솔은 줌 전후의 크기를 출력하는데, 여기서 너비가 `WIDTH`가 되고 높이가 16:9로 자동으로 따라오는 것을 볼 수 있어요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> 참고: 뷰 프레임은 16:9이므로 `set(width=...)`가 `height`를 대신 계산해 줘요(`width=4` → `height=2.25`). 따라서 `height`는 직접 바꾸지 **마세요**, 종횡비가 깨져요.
>
> 너무 세게 줌인하지도 마세요 — 객체 하나도 들어가지 않을 만큼 `width`가 작아지면 화면 전체가 검게 변해요. 예제에서 두 사각형을 `±1.5`에 둔 것은 `width=2.0`에서도 프레임 안에 무언가 보이게 하기 위해서예요.
>
> 너비 레이블은 뷰 프레임 아래쪽에 고정되고 프레임 너비에 맞춰 크기가 조절되므로, 어떻게 줌하더라도 화면에서는 항상 같은 크기로 보여요.

세 가지 뷰 프레임 너비는 눈에 띄게 다른 세 프레임을 렌더링해요. 각 클립에서 `move_to(a)`는 중심만 옮기고 `Restore`는 줌과 중심을 모두 초기화해요.

---

관련: [MovingCamera](../카메라/02-MovingCamera-움직일-수-있는-카메라.md), [ZoomedScene](03-ZoomedScene-화면-속-화면-줌-씬.md), [씬 기초](../씬/01-씬-기초.md)