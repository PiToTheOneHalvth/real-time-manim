# Create와 드로잉 계열: Create / Write / DrawBorderThenFill / ShowPartial

이 섹션에서는 "획 단위로 그리기"로 분류되는 클래스를 다룹니다. 이들은 모두 벡터 경로를 따라가며 객체를 무에서 생성합니다.

- `Create`: 가장 표준적인 드로잉 애니메이션.
- `Write`: 가장 널리 쓰이는 등장 애니메이션.
- `DrawBorderThenFill`: 채우기가 있는 도형에 적합하다.
- `ShowPartial`: 이들의 공통 추상 기본 클래스.

## 매개변수

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

`Create(Animation)`을 상속 (RTM 자체 구현, `real_time_manim/animations/create.py`; `ShowPartial`의 하위 클래스가 **아님**). 벡터 경로를 따라 **처음부터 끝까지** 점진적으로 그리며 — 가장 표준적인 "드로잉" 애니메이션이다. RTM 버전은 **타입 검사를 하지 않으며**, 기본 `lag_ratio=1.0`은 여러 하위 획이 **차례로** 완성되게 한다.

> **2026-10-17 업데이트 · import**: 이 페이지의 시그니처는 **RTM 자체의** `Create`를 설명하며, `from real_time_manim.vulkan_bind import Create` (또는 `real_time_manim.animations`)로 임포트해야 한다.
>
> 예제 코드는 `real_time_manim`의 **최상위 레벨**에서 임포트하므로 내장 **ManimCE 0.21 버전**을 사용한다:
>
> - `Create(ShowPartial)`
> - `introducer`가 `True`로 고정됨
> - 벡터가 아닌 객체는 `TypeError` 발생
>
> 두 버전은 이름, 매개변수, 사용법이 동일하며, 예제는 이 차이에 의존하지 않는다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(필수) | 그릴 객체. 모든 `VMobject`를 **받아들임**: `Square`/`Circle`/`Text`/`MathTex`/`Arrow`…; RTM 자체 버전은 타입 검사를 하지 않으므로 일반 `Mobject`도 생성됨 (화면은 여전히 획 단위로 진행됨) |
| `run_time` | `float` | `1.0` | 그리기를 끝내는 데 걸리는 초; 모든 양수를 **받아들임** |
| `lag_ratio` | `float` | `1.0` | 하위 획의 지연 비율; `0`~`1`을 **받아들임**, `1.0` = 차례로 그림, `0` = 모든 획이 동시에 자라남 |
| `introducer` | `bool` | `False` | 재생 전에 객체를 씬에 추가. RTM 자체 `Create`는 이 매개변수를 **고정하지 않음** (`Animation`의 기본값 `False`를 따름; 명시적으로 `True`를 넘기면 적용됨). 예제에서는 명시적으로 `True`를 넘기므로 두 버전이 동일하게 동작 |
| 나머지 | — | — | `Animation`의 `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` 상속 ([수명 주기 및 공통 매개변수](../공통/01-애니메이션-수명-주기와-공통-생성자-매개변수.md) 참조) |

> **반환값**: `Create` 인스턴스.

#### 예제: 모든 공통 매개변수, lag_ratio로 글자가 차례로 그려짐

하나의 Text에 `Animation` 공통 매개변수 전체가 전달됩니다. `lag_ratio=0.3`은 글자들이 지연되며 차례로 나타나게 하고, 나머지는 하나씩 명명됩니다.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 작성

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 "Create" 시그니처 라벨
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # 획 단위로 그려지는 글자들
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        win.play(
            Create(obj1,                               # 매개변수 "mobject"
                   lag_ratio=0.3,                      # 매개변수 "lag_ratio": 글자가 차례로 그려짐
                   introducer=True,                    # 매개변수 "introducer"
                   run_time=2.1,                       # 매개변수 "run_time"
                   rate_func=smooth,                   # 매개변수 "rate_func"
                   remover=False,                      # 매개변수 "remover": 그려진 후 유지
                   name="Create(Text)",                # 매개변수 "name"
                   suspend_mobject_updating=True,      # 매개변수 "suspend_mobject_updating"
                   reverse_rate_function=False,        # 매개변수 "reverse_rate_function"
                   use_override=True),                 # 매개변수 "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `Animation` 공통 매개변수 전체를 `Create`에 한 번에 전달합니다. 특히 `lag_ratio=0.3`을 주목하세요.

- `lag_ratio=0.3`: Text의 각 글자가 30% 지연을 두고 차례로 그려집니다 (기본값 `1.0`은 차례로, `0`은 모든 획이 동시에 자라남).
- `rate_func=smooth`: 완료에 이징이 적용됩니다.
- `remover=False`: 그려진 후 글자가 화면에 유지됩니다.
- `introducer=True`: 재생 전에 객체를 씬에 직접 추가할 필요가 없습니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

`Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)`을 상속. "필기/손그림"을 시뮬레이션합니다: 먼저 윤곽선을 획으로 그린 다음, 채우기를 하여 획 단위로 나타나는 — 가장 널리 쓰이는 등장 애니메이션; `Text`, `Tex`, `MathTex`, 모든 `VMobject`에 작동한다.

기본 rate는 `linear`이다. `run_time`과 `lag_ratio`는 모두 기본값 `None`이며 객체의 복잡도에 따라 자동으로 선택된다 (`length < 15`이면 `run_time=1`, 아니면 `2`; `lag_ratio = min(4/length, 0.2)`); 명시적으로 전달하면 사용자의 값이 우선한다. `reverse=True`는 "거꾸로 쓰기"로 바뀌며 자동으로 `remover=True`, `introducer=False`로 설정된다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(필수) | 작성할 객체 |
| `rate_func` | `Callable` | `linear` | **변경 권장하지 않음**: 일정한 속도가 필기의 직관과 일치한다 |
| `reverse` | `bool` | `False` | `True`이면 역순으로 쓰며 기본값 `remover=True` (작성 후 제거됨) |
| `run_time` | `float \| None` | `None` | 모든 양수를 **받아들임**; 전달하지 않으면 길이에 따라 `1` 또는 `2`로 선택됨 |
| `lag_ratio` | `float \| None` | `None` | `0`~`1`을 **받아들임**; 전달하지 않으면 `min(4/max(1,length), 0.2)` |
| 나머지 | — | — | `Animation` 공통 매개변수 + `DrawBorderThenFill`의 `stroke_width=2`/`stroke_color=None` |

> **반환값**: `Write` 인스턴스.

#### 예제: 자동 run_time / lag_ratio를 덮어쓰는 일정 속도 linear 필기

"Hello Manim"이 `Write`로 작성되며, `run_time=1.5` / `lag_ratio=0.2`가 길이 기반 기본값을 덮어씁니다.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 작성

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 "Write" 시그니처 라벨
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # 작성될 텍스트
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        win.play(
            Write(obj2,                                # 매개변수 "vmobject"
                  rate_func=linear,                    # 매개변수 "rate_func": 일정 속도 필기
                  reverse=False,                       # 매개변수 "reverse": 순방향으로 작성
                  run_time=2.4,                        # 매개변수 "run_time": 자동값을 덮어씀
                  lag_ratio=0.2,                       # 매개변수 "lag_ratio": 자동값을 덮어씀
                  stroke_width=2,                      # 매개변수 "stroke_width"
                  stroke_color=None),                  # 매개변수 "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)`는 먼저 윤곽선을 획으로 그린 다음 채우기를 하여 "Hello Manim"을 획 단위로 작성합니다. `linear`의 일정한 속도만이 필기처럼 보이며, `run_time` / `lag_ratio`를 명시적으로 전달하면 길이 기반 기본 논리를 덮어씁니다 (참고 참조).

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> 참고: `run_time` / `lag_ratio`가 전달되지 않으면 `Write`는 글자 수에 따라 선택합니다 (`length<15` → `run_time=1`, 아니면 `2`; `lag_ratio=min(4/max(1,length), 0.2)`) — 정밀하게 제어하려면 명시적으로 전달하세요. 예제가 정확히 그렇게 합니다.

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

`DrawBorderThenFill(Animation)`을 상속 (RTM 자체 구현). **먼저 윤곽선을 그린 다음 채우기를 보여주는 2단계 애니메이션**이며, `Write`의 직접적인 부모이기도 하다. 다만 자체적인 자동 `lag_ratio` 논리가 없고 획 단위로 세분화하지 않으므로, "채우기가 있는 도형"을 전체적으로 나타나게 하는 데 적합하다. RTM 자체 버전은 **타입 검사를 하지 않는다**.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(필수) | 애니메이션이 적용될 벡터 객체; RTM 자체 버전은 타입 검사를 하지 않음 |
| `run_time` | `float` | `2` | 총 지속 시간 (두 단계가 공유). 모든 양수를 **받아들임** |
| `rate_func` | `Callable` | `double_smooth` | 두 단계 각각에 스무딩 패스가 하나씩 적용되어 "잠시 멈췄다가 채우기" 느낌을 줌; **변경 권장하지 않음** |
| `stroke_width` | `float` | `2` | 첫 번째 단계의 윤곽선 두께. 모든 양수를 **받아들임** |
| `stroke_color` | `str \| None` | `None` | 윤곽선 색상; `None`이면 객체 자체의 획 색상 (또는 획이 없으면 채우기 색상)을 사용 |
| `introducer` | `bool` | `True` | 재생 전에 씬에 추가 (RTM 자체 버전은 이를 명시적 매개변수로 만들고 기본값 `True`이며, `False`도 전달 가능) |
| 나머지 | — | — | `Animation` 공통 매개변수 |

> **반환값**: `DrawBorderThenFill` 인스턴스.

#### 예제: 파란색 stroke_width=6 윤곽선 + double_smooth 끊김 있는 채우기

주황색 단색 정사각형이 두 단계를 거칩니다: 먼저 `stroke_width=6`, `stroke_color=BLUE`로 두꺼운 윤곽선이 그려지고, 잠시 멈춘 후 주황색으로 채워집니다.

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 작성

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 세 줄짜리 시그니처 라벨
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # 채워진 주황색 정사각형
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        win.play(
            DrawBorderThenFill(                        # 매개변수 "vmobject"
                obj3,
                run_time=2.9,                          # 매개변수 "run_time"
                rate_func=double_smooth,               # 매개변수 "rate_func": 단계마다 스무딩 패스 하나씩
                stroke_width=6,                        # 매개변수 "stroke_width": 더 두꺼운 윤곽선
                stroke_color=BLUE,                     # 매개변수 "stroke_color": 파란색 윤곽선
                introducer=True),                      # 매개변수 "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))    # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 두 단계 — `DrawBorderThenFill`은 먼저 `stroke_width=6` 파란색 선 (`stroke_color=BLUE`)으로 정사각형의 윤곽선을 그린 다음, `double_smooth`가 두 단계 사이에 잠시 멈추게 하고, 그 후 주황색 채우기가 들어옵니다. `Write`와 달리 획 단위로 세분화하지 않으며, 윤곽선 전체가 한 번에 나타납니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (추상 기본 클래스, 직접 사용 권장하지 않음)

```python
ShowPartial(mobject, **kwargs)
```

`ShowPartial(Animation)`을 상속 (**이것은 ManimCE 클래스**: `ShowPartial`은 RTM 자체 39개 애니메이션 내보내기 목록에 없으므로, `real_time_manim` 최상위 레벨에서 임포트된 내장 ManimCE와 함께 제공된다).

**추상 기본 클래스**이며, CE에서는 "매 프레임 획의 일부만 보여주는" 애니메이션 (`Create`, `ShowPassingFlash`)의 부모이다. 생성 시 객체에 `pointwise_become_partial` 메서드가 있는지 확인하고, 없으면 `TypeError`를 발생시킨다.

직접 인스턴스화하여 재생하면 `NotImplementedError("Please use Create or ShowPassingFlash")`가 보고되므로 **사용자는 직접 사용하면 안 된다**. 여기에는 CE 측 상속 체인을 설명하기 위해 나열된 것뿐이다.

RTM **자체의** `Create` / `ShowPassingFlash`는 그 하위 클래스가 **아니다** (각각 `Animation`을 직접 상속). RTM에서는 실제로 직접 전달하여 재생할 수 있다: `real_time_manim/compat.py`가 `_get_bounds`를 패치하여 Create 스타일 경계로 렌더링한다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(필수) | 애니메이션이 적용될 객체 |
| 나머지 | — | — | `Animation` 공통 매개변수 (이 클래스에는 추가 매개변수가 없음) |

> **반환값**: `ShowPartial` 인스턴스 (**직접 재생하지 말 것**, `Create` / `ShowPassingFlash` 사용).

#### 예제: 추상 기본 클래스를 직접 재생, 경로를 따라 그려지는 원

`ShowPartial(obj4, run_time=1.3, introducer=True)`를 구성하여 한 번 재생해 `Create`와 공유하는 "일부 그리기" 효과를 확인합니다 (RTM에서는 compat 패치 덕분에 재생 가능).

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목 작성

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 시그니처 라벨
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # 프레임 단위로 그려지는 원
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인
        win.play(
            ShowPartial(obj4,                          # 매개변수 "mobject"
                        run_time=2.1,                  # 매개변수 "run_time"
                        introducer=True),              # 매개변수 "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 추상 기본 클래스 `ShowPartial(obj4, run_time=1.3)`를 직접 재생합니다 — 초록색 원이 시작점에서 끝점까지 경로를 따라 그려지며, `Create`와 같은 계열입니다. 그 가치는 `Create` / `ShowPassingFlash`의 부모라는 점에 있으므로 일반 코드에서는 직접 사용하지 않아야 합니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

관련: [수명 주기 및 공통 매개변수](../공통/01-애니메이션-수명-주기와-공통-생성자-매개변수.md) · [역방향 제거](02-역방향-제거-Uncreate-Unwrite-Add.md) · [부분 공개](03-서브몹젝트를-하나씩-드러내기-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)