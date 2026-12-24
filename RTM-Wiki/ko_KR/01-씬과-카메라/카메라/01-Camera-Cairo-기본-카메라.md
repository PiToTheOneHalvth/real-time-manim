# Camera (Cairo 기본 카메라)

모든 씬 뒤에서 조용히 일을 처리하는 기본 카메라: RTM이 창으로부터 여러분을 위해 만들어 주므로 직접 생성할 일은 거의 없어요. 일상적인 사용에서 실제로 쓸 수 있는 것은 세 가지뿐이에요: 배경색, `is_in_frame` 검사, `use_z_index` 그리기 순서.

나머지 생성자 매개변수와 API의 "픽셀 읽기 / 직접 프레임 캡처" 부분은 Cairo 픽셀 파이프라인에 속해요 — RTM은 Vulkan으로 렌더링하며 이들에 대한 연결이 없어요 (아래에 표시).

## 매개변수

### class Camera (생성자 매개변수)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | 배경 이미지 경로; **연결되지 않음**: 배경 이미지는 Cairo 픽셀 합성에 속하며, RTM의 벡터 렌더링은 이를 인식하지 못해요 |
| `frame_center` | `Point3D` | `ORIGIN` | 화면 중심; **변경 권장하지 않음**: CE는 이 값으로 화면을 이동시키지만 RTM의 화면은 중앙에 고정되어 있어요 (`is_in_frame` 검사에 사용되는 중심만 바뀜), 따라서 두 엔진이 달라요 |
| `image_mode` | `str` | `"RGBA"` | 픽셀 모드; **연결되지 않음** (픽셀 배열 전용; RTM에는 `pixel_array`가 없음) |
| `n_channels` | `int` | `4` | 픽셀 채널 수; **연결되지 않음**, 위와 같음 |
| `pixel_array_dtype` | `str` | `"uint8"` | 픽셀 배열 dtype; **연결되지 않음**, 위와 같음 |
| `cairo_line_width_multiple` | `float` | `0.01` | Cairo 선 너비 배수; **연결되지 않음**: RTM은 획을 자체적으로 래스터화하며 이 계수를 사용하지 않아요 |
| `use_z_index` | `bool` | `True` | `z_index` 기준으로 정렬해 그릴지 여부; `True`/`False`를 **받아들임**, 두 엔진 모두에서 유효 (런타임에 속성을 바꿔도 동작, 예제 3 참고) |
| `background` | `PixelArray \| None` | `None` | 초기 배경 픽셀 배열; **연결되지 않음**, 픽셀 배열 전용 |
| `pixel_height` | `int \| None` | `None` → `config`에서 가져옴 | Cairo 카메라가 기록하는 픽셀 높이; **RTM의 출력을 결정하지 않아요**: 출력 높이는 `MLWindow(w, h)` / 레코더의 `width=`/`height=`(기본 1080)에서 정해지므로 바꿔도 화면은 그대로예요 |
| `pixel_width` | `int \| None` | `None` → `config`에서 가져옴 | Cairo 카메라가 기록하는 픽셀 너비; 마찬가지로 출력 너비는 `MLWindow(w, h)`(기본 1920)에서 정해져요 |
| `frame_height` | `float \| None` | `None` → `config`에서 가져옴 | 논리 프레임 높이(기본 8.0); **변경 권장하지 않음**: 좌표는 `config` 프레임을 따르며, 생성자 매개변수는 어차피 카메라에 전달되지 않아요 |
| `frame_width` | `float \| None` | `None` → `config`에서 가져옴 | 논리 프레임 너비(기본 14.222, `MLWindow`의 픽셀 종횡비로 갱신됨); 위와 같음 |
| `frame_rate` | `float \| None` | `None` → `config`에서 가져옴 | Cairo 카메라가 기록하는 프레임 레이트; **RTM의 출력을 결정하지 않아요**: 프레임 레이트는 `MLWindow(..., fps=)` / 레코더의 `fps=`(기본 60)에서 정해져요 |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | 배경색; 어떤 색이든 받아들이지만 생성자 매개변수는 전달되지 않으므로 (아래 참고) 프로퍼티가 더 직접적이에요 (예제 1) |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | 배경 불투명도 0–1; 읽고 쓸 수 있지만 출력은 바뀌지 않아요 (예제 1) |
| `**kwargs` | `Any` | — | 추가 키워드 매개변수 (시그니처에 나열됨) |

**반환**: 없음 (인스턴스를 생성). `None`인 모든 매개변수는 `config`에서 같은 이름의 값을 자동으로 가져와요.

이 절에 영상이 없는 이유: `Scene`은 **클래스** `camera_class`만 저장하고, 렌더러는 인수 없는 `camera_class()` 호출로 카메라를 만들기 때문에 생성자 매개변수는 그냥 전달될 수 없어요 (전달하려면 `functools.partial(Camera, ...)`나 기본값을 재정의하는 서브클래스를 사용해야 해요).

그리고 이 매개변수 중 어느 것도 수고할 가치가 없어요:

- RTM이 전혀 사용하지 않는 픽셀 파이프라인 매개변수;
- 배경 관련 두 가지 — 프로퍼티를 직접 바꾸세요 (예제 1);
- `use_z_index` — 런타임에 속성을 바꾸는 것도 똑같이 잘 동작해요 (예제 3).

### Camera.background_color / Camera.background_opacity (프로퍼티)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | 값을 할당하면 배경이 즉시 다시 만들어져요; 어떤 색 문자열이나 상수든 **받아들임** (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **읽고 쓸 수 있지만 출력 화면은 바뀌지 않음** — 영상은 알파 채널 없이 RGB만 저장해요 |

**반환**: getter는 `ManimColor` / `float`를 반환하고, setter는 아무것도 반환하지 않으며 할당은 즉시 적용돼요 (다음 프레임의 애니메이션을 기다릴 필요 없음).

#### 예제: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   #기준점 역할을 할 파란 사각형
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   #상단의 캡션
        self.add(sq, cap)   #사각형과 캡션을 씬에 추가
        win.play(FadeIn(sq), run_time=1.0)   #사각형이 페이드인: 이 시점에서는 아직 기본 검은색 배경
        win.play(Wait(0.9))   #0.9초 유지
        self.camera.background_color = "#1E3A5F"   #배경색 변경: 할당이 즉시 적용됨
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   #캡션 텍스트를 배경색으로 교체
        win.play(Wait(1.5))   #남색 배경을 보기 위해 1.5초 유지
        self.camera.background_opacity = 0.6   #배경 불투명도 변경: 읽고 쓸 수 있음
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   #불투명도를 다시 읽음: 출력은 불투명한 MP4
        self.add(info)   #읽은 값을 씬에 추가
        win.play(Wait(1.6))   #1.6초 유지: 화면은 흐려지지 않음
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 먼저 파란 사각형을 띄워요; 이때 배경은 아직 manim의 기본 검은색이에요.

그다음 `self.camera.background_color = "#1E3A5F"` 한 줄로 배경을 남색으로 바꿔요 — 애니메이션을 재생할 필요가 없어요; 할당이 일어나는 순간 화면이 바뀌고, 영상에서 배경 색이 확 바뀌는 것을 분명히 볼 수 있어요.

그런 다음 `background_opacity = 0.6`을 쓰고 현재 값을 화면에 표시해요: 값은 읽고 쓸 수 있지만 출력은 불투명한 MP4(RGB만)라서 후반부의 화면은 꿈쩍도 하지 않아요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> 참고:
>
> - 배경색은 언제든 바꿀 수 있고 즉시 적용되므로 "색 전환"에는 별도 애니메이션이 필요 없어요.
> - `background_opacity`는 카메라에 기록된 숫자일 뿐이며 영상 내보낼 때 버려져요 — 반투명 효과를 원하면 mobject 자체에 `fill_opacity`를 설정하고, 배경이 흐려지기를 기대하지 마세요.
> - `MLWindow(w, h)`는 요청한 크기를 정확히 렌더링해요; 유효하지만 테스트되지 않은 조합은 안내 문구 한 줄을 출력하고, 범위를 벗어난 크기는 `OutputFormatError`를 발생시켜요.

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 검사할 객체; 어떤 mobject든 **받아들임** (자식은 별도로 계산되지 않음) |

**반환**: `bool`. 뷰파인더 경계에 대한 순수한 수학적 검사예요: 객체 전체가 화면 밖에 있으면 `False`를 반환하고, **일부라도 보이면 `True`로 간주해요** (RTM에서 뷰파인더는 현재 프레임을 따릅니다: 기본 1920×1080은 14.222×8에 해당하고, `config.frame_width`는 `MLWindow(w, h)`의 종횡비에 따라 바뀌며, 중심은 `ORIGIN`입니다; `MovingCamera`에서는 해당 `frame`에서 계산돼요).

#### 예제: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   #화면 중앙의 사각형: 뷰파인더 안에 있음
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   #멀리 떨어진 원: 뷰파인더 밖에 있음
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   #상단의 캡션
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   #첫 번째 측정값: 사각형 True, 원 False
        self.add(near, far, cap, info)   #네 객체를 씬에 추가
        win.play(FadeIn(near), run_time=1.0)   #사각형이 페이드인
        win.play(Wait(1.0))   #1.0초 유지
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   #사각형을 뷰파인더 밖으로 밀어냄
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   #두 번째 측정값: 사각형이 False가 됨
        win.play(Wait(1.6))   #1.6초 유지하고 마무리
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 화면 중앙에 사각형을, 오른쪽 멀리 원을 놓고(아직 완전히 보이지 않음) 먼저 `is_in_frame` 결과 한 세트를 화면에 표시해요 — 사각형 `True`, 원 `False`; 그다음 사각형을 화면 밖으로 밀어낸 뒤 애니메이션이 끝난 다음 다시 검사하면 측정값이 `False`로 뒤집혀요.

이 검사 전체는 렌더링을 건드리지 않는 순수 기하 계산이라 어느 순간에 호출해도 즉시 반환해요; "객체가 프레임을 벗어나면 샷을 전환" 같은 로직에 자주 사용돼요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> 참고:
>
> - 판정 기준은 "뷰파인더와 교차하는가"이며, 화면 절반이 벗어난 객체도 여전히 `True`를 반환해요; `RIGHT * 10`에 놓고 씬에 추가한 원은 완전히 보이지 않는데, 이것이 바로 `False`의 효과예요 — 무언가가 화면에 있는지 추측할 필요 없이 물어보면 돼요.
> - 일반 `Camera`의 뷰파인더는 현재 프레임을 따릅니다(기본 14.222×8, `MLWindow`의 종횡비로 갱신됨); `frame_center`는 테스트 중심도 옮기지만(화면은 움직이지 않아요, 위 표 참고), 확실하지 않다면 `frame_center`를 그대로 두세요.

### Camera.use_z_index

**하는 일**: `z_index` 기준으로 정렬해 그릴지 여부예요. 속성은 읽고 쓸 수 있으며(`True`/`False`), 바꾸면 다음 프레임에 적용돼요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | `True`(`z_index` 기준 정렬, `z_index`가 클수록 위에 그림) / `False`(추가 순서대로 그림, 나중에 추가된 것이 위에)를 **받아들임** |

**반환**: 없음 (일반적인 속성 할당).

#### 예제: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창을 생성
        win.scene = self   #"self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   #파란 사각형: 씬에 먼저 추가됨
        a.z_index = 1   #높은 z 순서: use_z_index=True일 때 위에 그림
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   #빨간 사각형: 나중에 씬에 추가됨
        b.z_index = 0   #낮은 z 순서: 추가 순서대로만 그릴 때 위에 그림
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   #상단의 캡션
        self.add(a, b, cap)   #a를 먼저, 그다음 b를 씬에 추가
        win.play(Wait(1.7))   #1.7초 유지: 파란색이 위 (z_index 기준으로 정렬해 그림)
        self.camera.use_z_index = False   #z 순서 끄기: 추가 순서대로 그리기로 전환
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   #그에 맞게 캡션 텍스트 교체
        win.play(Wait(1.7))   #1.7초 유지: 빨간색이 위 (나중에 추가된 것이 위에 그림)
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 오프셋을 두고 겹쳐 놓은 반투명 사각형 두 개; 파란색은 먼저 추가되었지만 `z_index=1`, 빨간색은 나중에 추가되었지만 `z_index=0`이에요.

전반부에는 `use_z_index=True`(기본값)라 `z_index` 기준으로 정렬해 그리므로 겹치는 부분에서 파란색이 빨간색 위에 있어요; 중간에 `self.camera.use_z_index = False` 한 줄이 z 순서를 꺼서 즉시 추가 순서대로 그리기로 전환하고, 겹치는 부분이 빨간색이 파란색 위로 뒤집혀요.

같은 위치에 있는 같은 두 객체; 이 불리언 하나만 바꿔도 전체 쌓임 순서가 뒤집혀요.

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> 참고: 이것은 런타임 속성이라 카메라를 다시 만들 필요가 없어요 — 생성자 매개변수는 `Camera`에 들어갈 수 없으므로 (이 페이지 위쪽 참고) 그냥 `self.camera.use_z_index = False`라고 쓰면 돼요.
>
> 또한 두 객체의 `z_index`가 같으면 두 모드가 똑같이 보여요 (둘 다 추가 순서를 따름), 따라서 차이를 보려면 예제처럼 객체에 서로 다른 `z_index` 값을 주어야 해요.

### 픽셀 읽기와 직접 캡처 (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: 캡처할 객체들 |
| `mobject` | `Mobject` | — | `capture_mobject`: 캡처할 객체 |
| `**kwargs` | `Any` | — | `get_mobjects_to_display`로 전달됨, 예: `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: `None`이면 현재 프레임을 사용 |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: (x,y) 좌표 쌍을 받아 4원소 RGBA float 배열을 출력 |

**반환**: `capture_mobjects` / `capture_mobject` / `set_background_from_func`는 아무것도 반환하지 않고, `get_image`는 `PIL.Image.Image`를 반환해요.

**영상 없음**: 이 네 가지는 Cairo 픽셀 배열 파이프라인의 API예요 — 화면을 `camera.pixel_array`에 그린 뒤 다시 읽어요. RTM은 Vulkan 벡터 렌더링을 사용하고 그린 뒤 곧바로 창/인코더로 가므로 읽을 수 있는 픽셀 배열이 전혀 없고, 이 호출들로는 현재 프레임의 이미지를 얻을 수 없어요.

"프레임을 잡으려면" `fast_record_scene`으로 클립을 만든 뒤 ffmpeg으로 프레임을 추출하세요.

**추가 구분**: **카메라**의 `background_image`(생성자 매개변수)는 RTM에서 연결되지 않아요 (이 페이지 위쪽의 매개변수 표 참고); 여기서 말하는 것은 **mobject**의 `Mobject.color_using_background_image`예요 — RTM은 그 이미지의 평균 색을 객체의 획 색으로만 사용하며 (`real_time_manim/background_color.py:1-40`), "배경으로 프레임을 잡는 것"과는 무관하고 프레임 캡처 방법도 아니에요.

---

관련: [MovingCamera](02-MovingCamera-움직일-수-있는-카메라.md), [ThreeDCamera](03-ThreeDCamera-3D-카메라.md), [MovingCameraScene](../특수-씬/01-MovingCameraScene-카메라-팬과-줌.md), [Scene 기초](../씬/01-씬-기초.md)