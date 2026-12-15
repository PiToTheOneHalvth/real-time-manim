# 이미지와 SVG

비트맵 사진과 SVG 벡터 파일을 씬에 배치하기 위한 진입 클래스들입니다. 클래스마다 예제가 하나씩 있고, 각 예제는 해당 클래스의 **채울 수 있는 매개변수** 각각을 한 번씩 변경합니다(`ImageMobjectFromCamera`와 `VMobjectFromSVGPath`는 예전에는 "별도로 촬영되지 않았다"가 이제 추가되었습니다).

> **세 가지 쉬운 함정(모두 예제에서 확인, 두 엔진에서 동일)**
> 1. 클래스 이름은 **`ImageMobject`**(소문자 `m`)이며, 예전 문서의 `ImageMObject`가 아닙니다. `real_time_manim`은 최상위 레벨에서 `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath`, `Camera`를 내보냅니다. `AbstractImageMobject`는 최상위 레벨에 **없으며** `manim.mobject.types.image_mobject`에서 임포트해야 합니다(보통 직접 생성하지는 않습니다).
> 2. `SVGMobject(..., svg_default={...})`는 **전체** 기본 스타일 테이블입니다. 모든 키가 있어야 하며(`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), 키 하나라도 빠지면 `KeyError: 'color'`가 발생합니다.
> 3. `VMobjectFromSVGPath(path_obj, ...)`는 **이미 파싱된 `svgelements.Path`**를 원합니다(`se.Path("M 0 0 L 2 0 L 2 2 Z")`). `d` 문자열을 직접 전달하면 `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'`가 발생합니다. 페이지의 이전 표에 적힌 `str`은 잘못되었습니다.

## 매개변수

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | required | 이미지 경로(png/jpg 등) 또는 픽셀 배열; 예제에서는 `../../en_US/04-Shapes-and-Text/assets/demo_photo.png`를 사용합니다 |
| `scale_to_resolution` | `int` | `1080` | 이미지가 조정될 대상 해상도 높이; `120`으로 설정하고 `NEAREST`를 쓰면 뚜렷하게 픽셀화됩니다 |
| `invert` | `bool` | `False` | 색상 반전(스캔/어두운 배경 이미지에 흔히 사용) |
| `image_mode` | `str` | `'RGBA'` | 픽셀 모드(알파 채널이 있는 `'RGBA'`, 없는 `'RGB'`) |

메서드: `set_opacity(alpha)`, `get_pixel_array()` (`(H, W, 4)` `uint8` 배열을 반환), `set_resampling_algorithm(algorithm)`.

#### 예제: 기본값 / 낮은 해상도 + NEAREST / `invert` / `set_opacity` + `image_mode` / 픽셀 배열 읽기

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기
        photo = os.path.join(ASSETS, "demo_photo.png")   # "filename_or_array" 매개변수: 이미지 경로

        # —— 기본값: scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution 낮춤 + NEAREST 리샘플링: 픽셀화 ——
        b = ImageMobject(photo, scale_to_resolution=120)   # "scale_to_resolution" 매개변수
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # "set_resampling_algorithm" 메서드
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True: 색상 반전 ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode: 다른 하나 위에 반투명하게 오버레이 ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # "set_opacity(alpha)" 메서드
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array: 픽셀 배열의 모양을 읽어 출력 ——
        arr = d.get_pixel_array()   # "get_pixel_array()" 메서드
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창 닫기


# ===== 예제 2: ImageMobjectFromCamera —— 카메라 사진을 이미지로 사용
```

이 코드가 하는 일: 같은 파일을 다섯 번 렌더링합니다.

- 첫 번째는 기본값(`scale_to_resolution=1080`)을 사용합니다.
- 두 번째는 해상도를 120으로 낮추고 리샘플링 알고리즘을 `NEAREST`로 바꾸어 확대하면 모자이크 타일처럼 보입니다.
- 세 번째는 `invert=True`로 색상을 모두 반전합니다.
- 네 번째는 `image_mode='RGB'`와 `set_opacity(0.5)`로 같은 이미지의 다른 복사본 위에 반투명하게 겹쳐서 아래쪽이 비쳐 보이게 합니다.
- 마지막으로 `get_pixel_array()`의 모양과 dtype을 읽어 출력합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> 참고: `scale_to_resolution`은 "로드할 때 픽셀이 얼마나 줄어드는지"를 결정하고, 화면에서 이미지가 얼마나 크게 보일지는 `.scale()`/`.set(height=…)`로 결정합니다. 모자이크가 보이려면 두 값이 모두 작아야 하므로 예제에서 일부러 양쪽을 모두 낮췄습니다.

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `camera` | `Camera` | required | 소스 카메라; 씬에서는 `self.camera`이며, 내용이 있으려면 먼저 `capture_mobject(...)`로 사진을 `pixel_array`에 캡처해야 합니다 |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | 외곽 프레임의 기본 스타일; 예제에서는 두꺼운 노란 프레임 `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}`을 사용합니다 |

메서드: `add_display_frame(**kwargs)` (나중에 외곽 프레임을 추가/변경; kwargs가 `default_display_frame_config`를 덮어씁니다), `get_pixel_array()`.

#### 예제: `capture_mobject` + 생성자의 프레임 + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 먼저 씬에 몇 개의 객체를 배치한 후, 카메라로 "사진"을 찍습니다 ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # 이 세 객체를 카메라의 픽셀 배열에 그림

        # —— default_display_frame_config: 생성 시 프레임 스타일 지정 ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # "camera / default_display_frame_config" 매개변수
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # 프레임이 두꺼운 노란색입니다

        # —— add_display_frame: 프레임을 나중에 추가(스타일 덮어쓰기 가능) ——
        img2 = ImageMobjectFromCamera(self.camera)   # "camera" 매개변수
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # "add_display_frame(**kwargs)" 메서드
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창 닫기


# ===== 예제 3: AbstractImageMobject —— 픽셀 배열의 세 가지 메서드 ===
```

이 코드가 하는 일: 먼저 씬에 세 객체(정사각형, 삼각형, 점)를 배치하고 `self.camera.capture_mobject(...)`로 카메라에 "사진"을 찍습니다. 그런 다음 같은 카메라 사진으로 두 개의 이미지 객체를 만듭니다. 왼쪽은 생성 시 두꺼운 노란 프레임(`default_display_frame_config`)을 지정하고, 오른쪽은 기본 프레임을 사용한 후 `add_display_frame(stroke_color=TEAL, buff=0.1)`로 나중에 청록색 프레임으로 바꿉니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> 참고: 카메라의 `pixel_array`를 그 **순간**에 가져오므로 순서가 "객체 배치 → `capture_mobject` → 이미지 객체 생성"입니다. 이후 씬을 변경해도 이 사진에는 반영되지 않습니다(정적 스냅샷).

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | required | 대상 해상도 높이(구체 클래스 `ImageMobject`가 `1080`을 채워줍니다) |
| `pixel_array_dtype` | `str` | `'uint8'` | 픽셀 배열 타입; 예제에서는 `"uint8"`을 쓰고 읽어 출력합니다 |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | 스케일링 시 사용하는 리샘플링 알고리즘; 예제에서는 `Image.Resampling.BICUBIC`과 `NEAREST`를 비교합니다 |

**직접 생성하지 마세요** (추상 기본 클래스이며 최상위 레벨에서도 내보내지지 않습니다): 픽셀 배열과 리샘플링에 관심이 있다면 메서드 `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`를 사용하세요.

#### 예제: `NEAREST` + `set_color` + `BICUBIC` 비교

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— 추상 기본 클래스는 직접 생성하지 않습니다: 구체 인스턴스를 가져와 메서드를 사용합니다 ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # "scale_to_resolution / pixel_array_dtype" 매개변수
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # "set_resampling_algorithm" 메서드
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # "get_pixel_array()" 메서드
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color: 전체에 색조를 입힙니다 ——
        img.set_color(RED)   # "set_color(color)" 메서드
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— 리샘플링 알고리즘만 다른 같은 이미지(BICUBIC): 가장자리가 더 부드럽습니다 ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # "resampling_algorithm" 매개변수
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창 닫기


# ===== 예제 4: SVGMobject —— 벡터 파일 ===============================
```

이 코드가 하는 일: `ImageMobject` 인스턴스를 사용해 기본 클래스 인터페이스를 보여줍니다.

- 먼저 `scale_to_resolution=200`과 `pixel_array_dtype="uint8"`을 지정하고 `NEAREST` 리샘플링을 적용한 후, `get_pixel_array()`의 dtype/shape을 한 번 읽어 아래에 출력합니다.
- 그런 다음 `set_color(RED)`로 전체 이미지에 색조를 입힙니다.
- 오른쪽에는 같은 이미지가 `resampling_algorithm=BICUBIC`으로 배치되어 왼쪽보다 가장자리가 부드럽습니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> 참고: `set_color()`는 팔레트 교체가 아니라 전체 이미지 위에 "색상 레이어를 곱합니다". 페이드 인/아웃에는 `set_opacity()`가 더 자연스럽습니다.

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | SVG 파일 경로(예제에서는 `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg` 사용) |
| `should_center` | `bool` | `True` | 도형을 원점으로 이동하고 중앙에 배치할지 여부; `False`면 파일의 좌표 원점을 유지합니다 |
| `height` | `float \| None` | `2` | 로드 후 높이(예제에서는 `1.1`, `1.5` 사용) |
| `width` | `float \| None` | `None` | 너비 기준 스케일(`height`와 `width` 중 하나만 선택; 예제에서는 `2.2` 사용) |
| `color` | `ManimColor \| None` | `None` | 모든 것(채우기와 획 모두 변경)에 대한 단일 색상; 예제에서는 `WHITE` 사용 |
| `opacity` | `float \| None` | `None` | 전체 불투명도; 예제에서는 `0.6` 사용 |
| `fill_color` | `ManimColor \| None` | `None` | 채우기 색상; 예제에서는 `TEAL` 사용 |
| `fill_opacity` | `float \| None` | `None` | 채우기 불투명도; 예제에서는 `0.8` 사용 |
| `stroke_color` | `ManimColor \| None` | `None` | 획 색상; 예제에서는 `ORANGE` 사용 |
| `stroke_opacity` | `float \| None` | `None` | 획 불투명도; 예제에서는 `1.0` 사용 |
| `stroke_width` | `float \| None` | `None` | 획 두께; 예제에서는 `8` 사용 |
| `svg_default` | `dict \| None` | `None` | **전체** 기본 스타일 테이블(모든 키가 있어야 하며, 없으면 `KeyError: 'color'`); 보통 위의 `fill_*`/`stroke_*` 매개변수가 더 쉽습니다 |
| `path_string_config` | `dict \| None` | `None` | 각 경로 파싱에 전달되는 설정(예: `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | 같은 파일에 대한 파싱 캐시 재사용; 그림을 비교할 때 끕니다 |

`SVGMobject`를 반환합니다(하위 객체는 개별 경로이며 각각 다시 색칠하거나 애니메이션할 수 있습니다). `Text` 자체가 이것의 하위 클래스입니다.

#### 예제: 기본값 / `height` + `color` / `width` / `should_center` / 채우기-획 세트 / `svg_default` / 경로별 재색칠

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # "file_name" 매개변수

        # —— 기본값: height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color: 높이만 바꾸고 색상을 통일합니다 ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # "height / color" 매개변수
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width: 너비 기준 스케일 (height와 width 중 하나 선택) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # "width" 매개변수
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False: 더 이상 중앙에 없음(원점은 파일의 원점 유지) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # "should_center" 매개변수
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— 채우기/획 세트 + 불투명도 ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # "opacity / fill_* / stroke_* / use_svg_cache" 매개변수
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config: 파일 내부의 기본 스타일 덮어쓰기 ——
        # svg_default는 **전체** 기본 스타일 테이블입니다(모든 키가 있어야 하며 하나라도 빠지면 KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # "svg_default / path_string_config" 매개변수
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— 하위 객체는 개별 경로입니다: 하나씩 다시 색칠할 수 있습니다 ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # 첫 번째 경로(별)
        i7[1].set_color(GREEN)   # 두 번째 경로(원)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창 닫기


# ===== 예제 5: VMobjectFromSVGPath —— 손에 있는 경로 데이터 =================
```

이 코드가 하는 일: 같은 아이콘을 일곱 번 렌더링합니다.

- 기본값: 높이 2, 중앙 정렬.
- `height=1.1`과 `color=WHITE`.
- `width=2.2`.
- `should_center=False`: 원점으로 이동되지 않았음을 볼 수 있습니다.
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width`를 함께 지정하고 `use_svg_cache=False`.
- `svg_default`에 전체 스타일 테이블(빨간 채우기, 노란 획)을 `path_string_config`와 함께 지정.
- 마지막으로 `i7[0]`(별)과 `i7[1]`(원)을 각각 보라색과 초록색으로 색조를 입혀 하위 객체가 개별 경로임을 증명합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> 참고: `color`는 채우기와 획을 모두 덮어쓰므로 채우기와 획을 다른 색으로 하고 싶다면 `color`를 쓰지 말고 `fill_color` + `stroke_color`를 사용하세요. `svg_default`가 주어지면 기본 스타일 전체 세트를 **대체**합니다(병합되지 않음). 그래서 예제에서 일곱 키를 모두 적었습니다.

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | required | **이미 파싱된** 경로 객체: `se.Path("M 0 0 L 2 0 L 2 2 Z")`; `str`을 전달하면 `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'`가 발생합니다 |
| `long_lines` | `bool` | `False` | 곧은 선분을 얼마나 길게 분할할지(예제에서는 `True`와 비교) |
| `should_subdivide_sharp_curves` | `bool` | `False` | 날카로운 모서리에서 분할(예제에서는 `True` 사용) |
| `should_remove_null_curves` | `bool` | `False` | 길이가 0인 선분 제거(예제에서는 `True` 사용; 경로에 일부러 중복 점 두 개를 넣었습니다) |

`Text` / `MathTex`의 모든 글리프 리프는 이런 종류의 객체입니다(그래서 사실상 항상 렌더링되고 있습니다). 직접 생성해야 하는 경우는 "손에 `d` 데이터만 있고 SVG 파일이 없을 때"뿐입니다.

#### 예제: 삼각형 / `long_lines` / 세 가지 스위치 / SVG 파일에서 복사한 `d`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩합니다
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— path_obj는 이미 파싱된 svgelements.Path여야 합니다(문자열을 직접 전달하면 예외 발생) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # "path_obj" 매개변수
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines: 곧은 선분을 얼마나 길게 분할할지 ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # "long_lines" 매개변수
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves: 날카로운 모서리에서 분할 ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # "should_subdivide_sharp_curves" 매개변수
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves: 길이가 0인 선분 제거 ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # "should_remove_null_curves" 매개변수
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— SVG 파일에서 복사해 온 d도 같은 방식으로 사용할 수 있습니다 ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 유지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 개의 `d` 문자열을 `se.Path(...)`에 넘겨 파싱한 다음 `VMobjectFromSVGPath`에 전달합니다.

- 삼각형: 가장 기본적인 사용법.
- 곡선이 있는 경로: `long_lines=True`와 함께.
- 정사각형: `should_subdivide_sharp_curves=True`와 함께.
- 중복 점이 있는 경로: `should_remove_null_curves=True`와 함께.

마지막으로 별의 `d`를 `demo_icon.svg`에서 복사해 같은 방식으로 그립니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> 참고: 세 스위치 `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves`에 대한 주석에는 "OpenGL 렌더러에서만 효과적"이라고 적혀 있습니다. 비-OpenGL 경로에서는 전달해도 오류가 발생하지 않고 모양이 변하지 않을 뿐이며, 예제에서는 비교를 위해 모두 그렸습니다.

---

관련: [Text](08-Text.md) · [브레이스 주석](16-브레이스-주석.md) · [컨테이너와 그룹화](06-컨테이너-VGroup과-그룹화.md)
