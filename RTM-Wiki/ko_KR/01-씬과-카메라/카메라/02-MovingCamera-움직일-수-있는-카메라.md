# MovingCamera (움직일 수 있는 카메라)

뷰파인더 `frame`을 따라가는 카메라입니다: `frame`이 어디에 있든, 얼마나 크든, 화면은 그 공간 조각을 보여 줍니다. 이 페이지는 카메라 **자체**의 생성자 매개변수, 속성 및 `auto_zoom`을 다룹니다; 팬/줌/틸트를 위한 뷰파인더 애니메이션(`frame.animate`, `Restore`)은 [MovingCameraScene](../특수-씬/01-MovingCameraScene-카메라-팬과-줌.md) 페이지에서 다룹니다.

## 매개변수

### class MovingCamera (생성자 매개변수)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | 뷰파인더 mobject; **전달하지 마세요**: 전달해도 `Camera.__init__`이 기본값으로 되돌립니다 — 생성이 끝날 때 `frame_height`/`frame_width`/`frame_center`를 차례로 기록하여 사용자 지정 뷰파인더를 8.0×14.222로 되돌리고 원점으로 다시 옮깁니다; 측정해 보면 전달하는 것과 전달하지 않는 것이 같습니다(두 엔진 모두 바이트 단위로 동일한 화면) |
| `fixed_dimension` | `int` | `0` | 프레임 조정 시 어느 쪽을 고정할지(0 = 너비에서 높이를 유도); **전달하지 마세요**: 0.21에서는 저장되지만 사용되지 않습니다(이를 읽는 코드는 주석 처리됨), 따라서 무엇을 전달해도 화면은 바뀌지 않습니다 |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | 뷰파인더 획 색; 뷰파인더 자체의 획에 영향을 줍니다: 기본적으로 프레임은 씬에 없고 어느 것도 그려지지 않습니다; 명시적으로 `self.add(self.camera.frame)`를 호출하고 획이 보이면, **RTM도 이제 그것을 그립니다** |
| `default_frame_stroke_width` | `int` | `0` | 뷰파인더 획 너비; 위와 같음(기본값 `0` = 픽셀 출력 없음, 기존 렌더링에 변화 없음) |
| `**kwargs` | `Any` | — | `Camera.__init__`으로 전달됩니다(예: `background_color`, [Camera](01-Camera-Cairo-기본-카메라.md) 참조) |

**반환**: 없음(인스턴스 생성). 일반 속성(모두 읽기/쓰기 가능, 다음 섹션 참조): `frame_height`, `frame_width`, `frame_center`; `frame` 자체는 뷰파인더 mobject입니다(변경해서 팬/줌/틸트, MovingCameraScene 페이지 참조).

이 섹션에 영상이 없는 이유: `frame`은 `Camera.__init__`에 의해 기본값으로 되돌아가고 `fixed_dimension`은 저장만 될 뿐 사용되지 않습니다(두 엔진 모두 동일). 두 획 매개변수는 `self.camera.frame`을 씬에 명시적으로 `add`할 때만 뷰파인더를 그리며, 기본 획 너비 0과 채우기 0인 프레임은 두 엔진 모두에서 픽셀 출력을 만들지 않으므로 기본값으로 세그먼트를 렌더링해도 차이가 보이지 않습니다.

참고로, `Scene`의 `camera_class`는 **클래스**만 받으며, 렌더러는 인자 없는 `camera_class()` 호출로 카메라를 만듭니다. 생성자 매개변수를 정말로 전달하려면 `functools.partial(MovingCamera, ...)` 또는 기본값을 재정의한 서브클래스를 사용해야 합니다 — 이 매개변수들에는 그럴 만한 가치가 없습니다.

### MovingCamera.frame_height / frame_width / frame_center (속성)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | 현재 화면 높이(manim 단위); 양수라면 모두 **받습니다**; `frame_width`와 **함께** 16:9 쌍으로 할당해야 비례 줌이 됩니다 |
| `frame_width` | `float` | `14.222` | 현재 화면 너비; 양수라면 모두 **받습니다**; 이것 또는 `frame_height`만 따로 바꾸면 화면이 왜곡됩니다(참고 참조) |
| `frame_center` | `Point3DLike` 또는 `Mobject` | `[0, 0, 0]` (화면 중심) | 뷰파인더 중심; 어떤 좌표든 **받습니다**, 또는 mobject를 직접 전달할 수 있습니다(카메라가 그쪽으로 팬) |

**반환**: getter는 `float` / `Point3D`를 반환하고, setter는 아무것도 반환하지 않습니다(즉시 적용).

#### 예제: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #보고 싶은 화면 높이: 2.0으로 바꾸고 다시 실행하면 4× 확대

    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        cam = self.camera   #MovingCameraScene에 내장된 움직일 수 있는 카메라
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #왼쪽 대상
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #오른쪽 대상
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #뷰파인더의 높이와 너비(화면 안쪽에 배치: 확대 후 가장자리에 붙은 라벨은 화면 밖으로 나감)
        self.add(a, b, info)   #두 사각형과 수치 표시를 씬에 추가
        win.play(FadeIn(a, b), run_time=0.5)   #두 사각형이 페이드 인: 이 시점에서는 아직 기본 프레임
        win.play(Wait(0.4))   #0.4초 유지
        cam.frame_height = self.HEIGHT   #높이 변경
        cam.frame_width = self.HEIGHT * 16 / 9   #16:9에 맞게 너비 변경: 쌍으로 할당해야 비례 줌
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #수치 표시 갱신
        win.play(Wait(1.0))   #1.0초 유지하여 확대된 화면 확인
        win.close()   #RTM 창 닫기


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        cam = self.camera   #MovingCameraScene에 내장된 움직일 수 있는 카메라
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #왼쪽 대상
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #오른쪽 대상
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #뷰파인더 중심
        self.add(a, b, info)   #두 사각형과 수치 표시를 씬에 추가
        win.play(FadeIn(a, b), run_time=0.5)   #두 사각형이 페이드 인
        win.play(Wait(0.4))   #0.4초 유지
        cam.frame_center = b   #뷰파인더 중심을 빨간 사각형으로 이동(좌표 배열도 허용)
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #수치 표시 갱신
        win.play(Wait(1.0))   #1.0초 유지: 카메라가 오른쪽으로 팬
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 첫 번째 세그먼트는 먼저 기본 프레임(`8.00 × 14.22`)에서 5단위 떨어진 두 사각형을 보여 주고, 그다음 `frame_height`를 4.0으로, `frame_width`를 16:9에 맞춰 7.11로 설정합니다 — 둘 다 할당해야 깔끔한 비례 줌이 되고, 화면이 즉시 2× 클로즈업으로 바뀌며, 수치 표시도 함께 갱신됩니다.

두 번째 세그먼트는 팬을 보여 줍니다: `cam.frame_center = b`는 뷰파인더 중심 전체를 빨간 사각형으로 옮기고(이 줄은 좌표 배열도 받습니다, 예: `cam.frame_center = [4, 0, 0]`), 화면이 오른쪽으로 팬하여 빨간 사각형이 중앙에 오고 파란 사각형은 시야에서 벗어납니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> 참고:
>
> - `frame_height`/`frame_width`는 **독립적인** 두 setter입니다 — **하나만** 따로 바꾸면 뷰파인더가 16:9에서 벗어나 늘어납니다: CE는 두 축을 각각 따로 스케일링하여(화면을 왜곡), RTM은 높이 기준으로 비례 스케일링하고 너비는 완전히 무시하므로 두 엔진이 다릅니다.
> - 안전한 비례 줌을 하려면: 예제처럼 16:9로 쌍을 할당하거나 `frame.animate.set(width=...)`를 사용하세요(자동으로 16:9에 고정됩니다, MovingCameraScene 페이지 참조).
> - 수치 표시 텍스트를 화면 안쪽에 두는 것(`move_to(UP * 1.6)`)도 작은 함정입니다: 확대 후 가장자리에 붙은 `to_edge(UP)` 텍스트는 곧바로 화면 밖으로 나갑니다.

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

카메라를 객체 그룹을 향하게 하고 정확히 프레이밍하도록 줌합니다. XY 평면의 2D 콘텐츠에만 유효합니다(카메라가 회전된 경우 부정확합니다).

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | 초점을 맞출 객체들; 단일 mobject 또는 리스트 모두 가능 |
| `margin` | `float` | `0` | 추가 뷰파인더 여백(manim 단위); 음수가 아닌 수; **더 "빡빡한" 쪽에만 추가됩니다** (크기는 너비/높이 중 비율이 더 큰 쪽으로 결정됨) |
| `only_mobjects_in_frame` | `bool` | `False` | `True`: **현재 화면에 있는** 객체만 고려하고 화면 밖 객체는 무시 |
| `animate` | `bool` | `True` | `True`이면 재생 가능한 애니메이션 빌더를 반환합니다(`win.play`에 넘김); `False`이면 즉시 적용되어 화면이 곧바로 그 위치로 점프합니다 |

**반환**: `animate=True`이면 재생 가능한 애니메이션 빌더, 그렇지 않으면 갱신된 뷰파인더.

#### 예제: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        cam = self.camera   #MovingCameraScene에 내장된 움직일 수 있는 카메라
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #왼쪽 사각형
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #오른쪽 원
            Dot(color=YELLOW).shift(DOWN * 2),   #아래쪽 작은 점
        )   #세 객체를 하나의 그룹으로
        self.add(group)   #세 객체를 씬에 추가
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #세 객체를 정확히 프레이밍하도록 애니메이션으로 확대
        win.play(Wait(0.6))   #0.6초 유지
        win.close()   #RTM 창 닫기


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        cam = self.camera   #MovingCameraScene에 내장된 움직일 수 있는 카메라
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #왼쪽 사각형
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #오른쪽 원
            Dot(color=YELLOW).shift(DOWN * 2),   #아래쪽 작은 점
        )   #세 객체를 하나의 그룹으로
        self.add(group)   #세 객체를 씬에 추가
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: 즉시 적용되어 화면이 바로 그 위치로 점프
        win.play(Wait(1.0))   #1.0초 유지
        win.close()   #RTM 창 닫기


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        cam = self.camera   #MovingCameraScene에 내장된 움직일 수 있는 카메라
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #왼쪽 멀리 있는 사각형
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #오른쪽 원
        self.add(sq, circ)   #사각형과 원을 씬에 추가
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #먼저 원으로 확대: 사각형이 프레임 밖으로 나감
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #사각형은 화면 밖이라 무시: 카메라가 움직이지 않음
        win.play(Wait(0.5))   #0.5초 유지
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #제한 없음: 사각형도 포함되므로 카메라가 축소
        win.play(Wait(0.5))   #0.5초 유지하고 마무리
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 영상은 차례로 세 구간으로 구성됩니다.

- 첫 번째는 세 객체(사각형, 원, 작은 점)를 하나의 그룹으로 묶습니다; `cam.auto_zoom(group, margin=0.5)`는 "뷰파인더를 그들 주위에 맞추는" 애니메이션을 반환하고, `win.play`로 재생하면 반 단위 여백을 두고 부드럽게 확대됩니다.
- 두 번째는 같은 그룹과 같은 여백을 사용하지만 `animate=False`입니다 — 애니메이션은 반환되지 않고, 호출되는 순간 화면이 대상 뷰로 곧바로 점프합니다.
- 세 번째는 `only_mobjects_in_frame`을 다룹니다: 먼저 오른쪽 원으로 확대하여(왼쪽 사각형을 프레임 밖으로 밀어냄) `[circle, square]`를 `only_mobjects_in_frame=True`로 호출합니다 — 사각형은 화면 밖이라 무시되므로 카메라는 꿈쩍도 하지 않습니다; 마지막으로 제한을 제거한 같은 호출은 사각형도 포함하므로 카메라가 둘 다 맞도록 축소합니다.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> 참고:
>
> - `auto_zoom`는 `frame.animate` 애니메이션 빌더를 반환하며, 움직이려면 **반드시** `win.play`에 넘겨야 합니다(`animate=False`이면 뷰파인더만 바로잡고 반환하므로 `play`로 감싸지 마세요).
> - `margin`은 네 변에 각각 절반씩 추가되는 것이 아니라, 비례상 더 좁은 쪽의 크기에 전부 추가됩니다.
> - `only_mobjects_in_frame=True`의 전형적인 사용법은 "현재 샷에 이미 있는 것에 초점을 맞추고, 화면 밖 객체에 닿기 위해 카메라를 끌고 다니지 않기"입니다.

---

관련: [Camera](01-Camera-Cairo-기본-카메라.md), [MovingCameraScene](../특수-씬/01-MovingCameraScene-카메라-팬과-줌.md), [ZoomedScene](../특수-씬/03-ZoomedScene-화면-속-화면-줌-씬.md), [Scene 기본](../씬/01-씬-기초.md)