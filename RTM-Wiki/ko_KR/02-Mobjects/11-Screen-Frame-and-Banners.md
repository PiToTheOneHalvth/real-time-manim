# 화면 프레임과 브랜드 배너

레이아웃 목업 사각형과 공식 Manim 로고 배너 — `frame.py` / `logo.py`의 저빈도 시각 객체.

## 매개변수

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | 종횡비 |
| `height` | `float` | `4` | 높이 |
| `**kwargs` | `Any` | — | `Rectangle`으로 전달됨 (`color=`, `fill_opacity=`, …) |

> **반환값**: 새 `ScreenRectangle` (`Rectangle`의 모든 메서드를 상속받음). "화면 비율"에 맞춰 만들어진 사각형으로, 보통 "화면 / 레이아웃 영역"을 나타내며 `arrange`, `to_edge`로 배치함. **추가 읽기/쓰기 속성 `aspect_ratio`**: 할당하면 자동으로 `stretch_to_fit_width`를 호출하여 높이를 바꾸지 않고 비율을 변경함.

#### 예제: 16:9 목업 화면과 `aspect_ratio`

두 개의 16:9 화면 사각형이 나란히 있고, 오른쪽 것의 `aspect_ratio`를 1.0으로 설정하면 높이는 유지되고 너비가 높이와 같아지도록 축소됨.

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩합니다
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # 16:9로 생성된 목업 화면
        s1.shift(LEFT * 3.4)   # 왼쪽에 배치합니다
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # 오른쪽에 비교용으로 배치합니다
        self.add(s1, s2)   # 씬에 추가합니다
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=0.5)   # 페이드 인합니다
        s2.aspect_ratio = 1.0   # 추가 읽기/쓰기 속성: 정사각형이 되고 높이는 변하지 않습니다 (즉시 적용됨)
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 높이가 2.6인 두 화면 사각형이 나란히 페이드 인합니다 — `s1`의 가로세로 비율은 4.62 : 2.6 = 16 : 9입니다 (콘솔에서 확인 가능).

그런 다음 `s2.aspect_ratio = 1.0`을 할당하면 setter인 `stretch_to_fit_width`가 너비를 2.6으로 축소하지만 **높이는 그대로** 유지되므로 화면에서 초록색 화면이 정사각형이 됩니다. 이것이 "화면 비율로 레이아웃하기"의 기본 구성 요소입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> 참고: `aspect_ratio` 할당은 **즉시** 반영됩니다 (전환을 원하면 `animate.set(aspect_ratio=...)`을 작성하세요). 너비만 바꾸고 `height`는 건드리지 않습니다.
>
> 목업 사각형은 **월드 좌표계**의 영역입니다. 카메라 줌을 자동으로 따라가리라 기대하지 마세요 (가장자리 스냅 관련 내용은 [02 위치 지정](02-Positioning.md) 참조).

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | `ScreenRectangle`으로 전달됨 (예: `fill_opacity=`, `color=`) |

> **반환값**: 새 `FullScreenRectangle`. 전체 화면을 덮는 사각형 (높이는 `config.frame_height`에서 가져옴). 주로 마스크나 어두운 배경으로 사용됨: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`.

#### 예제: 전체 화면 어둡게 하는 마스크

반투명 검은색 마스크가 흰색 텍스트와 사각형이 있는 씬 위에 깔려 모든 것을 어둡게 하고, `remove`로 마스크를 제거하면 원래대로 복원됩니다.

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩합니다
        txt = Text("SCENE", font_size=48, color=WHITE)   # 흰색 텍스트
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # 파란색 사각형
        self.add(txt, sq)   # 씬에 추가합니다
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.4)   # 콘텐츠를 페이드 인합니다
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # 전체 화면을 덮는 어둡게 하는 마스크
        self.add(mask)   # 씬에 추가합니다
        win.play(FadeIn(mask), run_time=0.5)   # 마스크가 페이드 인: 전체 화면이 어두워집니다
        win.play(Wait(0.4))   # 마스크 효과를 보기 위해 잠시 멈춥니다
        self.remove(mask)   # 마스크를 제거합니다
        win.play(Wait(0.3))   # 0.3초 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 흰색 텍스트와 파란색 사각형이 먼저 페이드 인한 다음 `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`이 페이드 인합니다 — 크기 계산 없이 자동으로 전체 화면을 덮어 모든 것을 30% 밝기로 어둡게 합니다.

0.4초 멈춰 효과를 본 후 `self.remove(mask)`로 마스크를 제거하고 원래 상태로 복원합니다. 이것이 "전환을 위한 어둡게 하기"의 표준 방법입니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> 참고: 마스크는 `ScreenRectangle`과 달리 **프레임 크기** (`frame_height`/`frame_width`)에 맞춰 만들어집니다. `remove`는 즉시 제거되므로 페이드 아웃하려면 `fill_opacity`를 애니메이션하세요.
>
> 여러 마스크를 겹쳐 `add`하면 나중에 추가된 것이 위에 그려집니다.

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True`는 다크 테마(밝은 글자), `False`는 라이트 테마(어두운 글자) |
| `run_time` | `float` | `2` / `1.5` | `create` / `expand`의 애니메이션 지속 시간 |
| `direction` | `str` | `"center"` | `expand` 아이콘이 양보하는 방향. **오직** `"left"` / `"right"` / `"center"`만 허용되며, 다른 값은 `ValueError`를 발생시킵니다 |
| `scale_factor` | `float` | — | 배율 |

> **반환값**: `create`는 `AnimationGroup`을 반환합니다 (로고 모양이 회전하며 들어오고 글자 `M`이 페이드 인합니다; `Create`의 오버라이드이므로 `banner.create()`와 `Create(banner)` 모두 작동합니다). `expand`는 `Succession`을 반환합니다 (아이콘 전용 로고를 전체 "manim" 배너로 확장하며, 확장 후에만 `anim` 글자 그룹이 `add`됩니다). `scale`은 오버라이드된 버전으로, `self.scale_factor`를 기록하고 아직 장착되지 않은 `anim` 글자 그룹을 함께 스케일하여 `expand()` 실행 시 간격이 올바르게 유지됩니다 — **이 버전을 사용해야 하며, 우회하지 마세요**. 공통 속성: `M`, `circle`, `square`, `triangle`, `shapes`, `anim` (확장 후에만 나타남), `font_color`, `scale_factor`.

#### 예제: create → expand → 잘못된 direction

하단에 0.8 배율로 스케일된 다크 테마 배너: `create`가 로고 등장을 재생하고 `expand`가 전체 워드마크로 확장합니다. 그런 다음 `try`로 잘못된 `direction`이 `ValueError`를 발생시키는 것을 보여주고, 마지막으로 `anim` 속성을 출력하여 확장 후 장착되었는지 확인합니다.

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 매님 씬을 "win"이라는 RTM 창에 바인딩합니다
        banner = ManimBanner(dark_theme=True)   # 다크 테마 배너
        banner.scale(0.8)   # 오버라이드된 scale을 사용해야 합니다: 아직 장착되지 않은 글자 그룹도 함께 스케일합니다
        banner.to_edge(DOWN, buff=0.8)   # 하단에 배치합니다
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # 공통 속성
        self.add(banner)   # 씬에 추가합니다
        win.play(banner.create(run_time=1.2))   # 로고 모양이 회전하며 들어오고 글자 M이 페이드 인합니다
        win.play(banner.expand(run_time=1.0, direction="center"))   # 전체 "manim" 배너로 확장합니다
        try:
            banner.expand(direction="up")   # 잘못된 direction은 ValueError를 발생시킵니다
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # anim은 확장 후에만 장착됩니다
        win.play(Wait(0.4))   # 0.4초 멈춥니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 다크 테마 `ManimBanner`를 먼저 `scale(0.8)`로 스케일하고 (오버라이드된 버전이 필요하며, 그렇지 않으면 `expand`의 간격이 잘못됩니다) 하단에 배치합니다. `banner.create(run_time=1.2)`가 등장을 재생합니다 — 로고 모양이 회전하며 들어오고 글자 `M`이 페이드 인합니다. 그런 다음 `expand(run_time=1.0, direction="center")`가 아이콘을 양보시키고 전체 "manim" 워드마크로 확장합니다.

마지막으로 `try`로 잘못된 `expand(direction="up")`을 실행하면 콘솔에 `ValueError` 메시지가 출력됩니다 (`left/right/center`만 허용됨). `anim` 속성은 `True`를 출력합니다 — 글자 그룹은 확장 후에만 장착됩니다.

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> 참고: `create` 다음 `expand`가 공식적으로 권장되는 순서입니다 (`expand`는 로고가 이미 화면에 있다고 가정합니다). expand를 먼저 하면 아이콘이 등장하기도 전에 양보하는 모습이 보입니다.
>
> `banner.scale(...)`은 배너 자체의 오버라이드된 버전을 사용해야 합니다 (아직 장착되지 않은 `anim` 그룹을 함께 스케일합니다). `Mobject.scale(banner, ...)`을 직접 호출하면 확장 중 글자 간격이 어긋납니다.

---

관련: [기타 API](11b-Misc-APIs.md) | [animate 문법](07-animate-Syntax.md)