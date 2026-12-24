# 서브몹젝트를 하나씩 드러내기: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

이 섹션에서는 "서브몹젝트를 하나씩 드러내기"로 분류되는 세 클래스를 다룹니다. 모두 컨테이너의 각 서브몹젝트에 작용합니다.

- `ShowIncreasingSubsets`: 하나씩 튀어나오고 이전 것들은 남아 있습니다.
- `ShowSubmobjectsOneByOne`: 한 번에 하나만 보여줍니다.
- `SpiralIn`: 나선 궤적을 따라 날아 들어옵니다.

## 매개변수

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

`ShowIncreasingSubsets(Animation)`을 상속합니다. 서브몹젝트를 **박자에 맞춰 하나씩 드러내며, 이미 드러난 것들은 화면에 남아 있습니다** (불투명도가 0에서 1로 점프하므로 페이드 인이 아니라 "툭 튀어나옵니다").

**참고**: 생성 시점에 즉시 모든 서브몹젝트를 `set_opacity(0)`으로 설정하므로, 먼저 `self.add(group)`를 호출한 후 생성하거나, `play` 시점에만 씬에 들어오도록 해야 합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(필수) | 하나씩 드러낼 컨테이너 (`VGroup` 등) |
| `suspend_mobject_updating` | `bool` | `False` | **변경을 권장하지 않음**: 기본적으로 업데이터가 일시 중지되지 않음(불투명도는 외부에서 제어됨) |
| `int_func` | `Callable` | `np.floor` | 연속적인 진행률을 "드러난 개수"로 반올림하는 함수. **허용**: `np.floor`/`np.ceil`/사용자 정의 콜러블 |
| `reverse_rate_function` | `bool` | `False` | `True`면 역순으로 수집(모두 드러난 상태에서 하나씩 사라짐) |
| 나머지 | — | — | `Animation` 공통 매개변수 (이 클래스에서는 `lag_ratio`가 `int_func`로 대체됨) |

> **반환값**: `ShowIncreasingSubsets` 인스턴스.

#### 예제: 네 도형이 박자에 맞춰 툭 튀어나오고, 이전 도형은 유지됨

네 개의 도형이 한 줄로 `self.add`로 먼저 씬에 추가된 후, 다섯 개의 매개변수가 하나씩 명시됩니다. `int_func=np.floor`가 진행률을 "드러난 개수"로 반올림하여 도형들이 하나씩 툭 튀어나오고 모두 화면에 남습니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # self라는 이름의 manim 씬을 win이라는 이름의 RTM 창에 바인딩합니다
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 서명 라벨
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # 하나씩 드러낼 네 개의 도형
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인됩니다
        self.add(g1)   # 생성 시점에 서브몹젝트가 set_opacity(0)으로 설정되므로 씬에 먼저 추가합니다
        win.play(
            ShowIncreasingSubsets(                  # "group" 매개변수
                g1,
                suspend_mobject_updating=False,     # "suspend_mobject_updating" 매개변수
                int_func=np.floor,                  # "int_func" 매개변수: 드러난 개수를 반올림
                reverse_rate_function=False,        # "reverse_rate_function" 매개변수
                run_time=3.2,                       # "run_time" 매개변수
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 네 개의 도형이 한 줄로 배열되고, `self.add(g1)`가 먼저 씬에 추가합니다 (`ShowIncreasingSubsets` 생성 시점에 이미 서브몹젝트가 `set_opacity(0)`으로 설정됨). 그런 다음 `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)`가 박자에 맞춰 재생됩니다. `int_func=np.floor`가 연속적인 진행률을 "드러난 개수"로 반올림하여 도형들이 하나씩 툭 튀어나오고, 먼저 나온 도형들은 모두 화면에 남습니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> 참고: `ShowIncreasingSubsets`는 생성 시점에 모든 서브몹젝트를 `set_opacity(0)`으로 설정합니다. 예제의 `self.add(g1)` 줄은 "먼저 씬에 추가하고 나서 애니메이션을 재생"하기 위한 것입니다. 이 줄을 생략하면 객체가 씬에 들어갈 때 보이지 않게 됩니다.

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

`ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation`을 상속합니다. `ShowIncreasingSubsets`의 반대입니다 — **한 번에 하나의** 서브몹젝트만 보여주고 이전 것들은 자동으로 숨깁니다("순서대로 깜빡임"). 생성 시점에 전달된 반복 가능 객체를 `Group`으로 감쌉니다. 이 클래스는 RTM의 내보내기 목록에 없으며, `real_time_manim`에서 가져온 번들 ManimCE와 함께 제공되며 재생 가능함이 확인되었습니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(필수) | 서브몹젝트의 반복 가능한 컨테이너 (내부적으로 `Group`으로 변환됨) |
| `int_func` | `Callable` | `np.ceil` | 진행률 반올림 함수. **허용**: 위와 동일 |
| 나머지 | — | — | `ShowIncreasingSubsets`의 `suspend_mobject_updating=False`, `reverse_rate_function=False`와 `Animation` 공통 매개변수를 상속합니다 |

> **반환값**: `ShowSubmobjectsOneByOne` 인스턴스.

#### 예제: 한 번에 하나만 켜지고, 네 도형이 순서대로 깜빡임

같은 도형 묶음을 `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)`로 전환합니다. `int_func=np.ceil`이 이전과 정확히 반대입니다. 한 번에 하나만 켜지고 이전 도형은 자동으로 숨겨집니다. 마찬가지로 `self.add`로 먼저 추가한 후 재생합니다.

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # self라는 이름의 manim 씬을 win이라는 이름의 RTM 창에 바인딩합니다
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 서명 라벨
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # 순서대로 깜빡일 네 개의 도형
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인됩니다
        self.add(g2)   # 생성 시점에 0으로 설정되므로 씬에 먼저 추가합니다
        win.play(
            ShowSubmobjectsOneByOne(                # "group" 매개변수
                g2,
                int_func=np.ceil,                   # "int_func" 매개변수: 반올림 함수
                run_time=3.2,                       # "run_time" 매개변수
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 같은 도형 묶음을 `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)`로 전환합니다. `int_func=np.ceil`이 진행률을 "지금 어떤 것이 켜져야 하는지"로 반올림합니다. 한 번에 하나의 서브몹젝트만 켜지고 이전 것들은 자동으로 숨겨져 네 도형이 순서대로 깜빡입니다. `ShowIncreasingSubsets`를 상속하며 마찬가지로 생성 시점에 서브몹젝트를 0으로 설정하므로 `self.add(g2)`도 먼저 필요합니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> 참고: `ShowSubmobjectsOneByOne`은 RTM의 내보내기 목록에 없습니다. `real_time_manim`에서 가져오면 되며(코드 블록 참조) 재생 가능함이 확인되었습니다. `int_func`를 다른 콜러블로 바꾸면 반올림 규칙도 함께 바뀝니다.

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

`SpiralIn(Animation)`을 상속합니다. `shapes`의 **각 서브몹젝트**가 "전체 그룹 중심을 기준으로 `scale_factor`배 확대된 위치"에서 **나선 궤적**을 따라 제자리로 날아 들어오며, 처음 `fade_in_fraction` 진행 동안 페이드 인됩니다. 도형 묶음의 화려한 등장 효과로 좋습니다.

**주의**: 생성자가 **서브몹젝트를 즉시 이동**시키므로(나선의 시작점으로 옮김) 미리 `self.add(shapes)`를 호출하지 마세요. 이 페이지의 데모는 `real_time_manim`의 최상위에서 가져오므로 재생 시점에 인트로듀서로 씬에 들어갑니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(필수) | 애니메이션될 컨테이너; **각 서브몹젝트가 개별적으로 날아 들어옴** |
| `scale_factor` | `float` | `8` | 전체 그룹 중심을 기준으로 시작 위치가 바깥으로 확대되는 배수. **허용**: 임의의 양수 (클수록 더 멀리서 날아 들어옴) |
| `fade_in_fraction` | `float` | `0.3` | 페이드 인에 사용되는 진행률의 비율. **허용**: `0`~`1` |
| `introducer` | `bool` | `False` | RTM 자체 버전에서 **허용** (`Animation`의 기본값 `False`를 거치며, 명시적으로 `True`를 전달하면 효과가 있음) |
| 나머지 | — | — | `Animation` 공통 매개변수 |

> **반환값**: `SpiralIn` 인스턴스.

#### 예제: 네 도형이 나선 궤적을 따라 날아 들어옴

`samples`에서 `scale_factor=6`은 기본값이 아닙니다(기본값 8). `fade_in_fraction=0.3`은 처음 30% 동안 페이드 인합니다. 이 부분은 미리 `self.add`하지 **않습니다**.

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # self라는 이름의 manim 씬을 win이라는 이름의 RTM 창에 바인딩합니다
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 두 줄짜리 서명 라벨
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # 나선을 따라 날아 들어올 네 개의 도형
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # 라벨이 아래에서 페이드 인됩니다
        # 미리 추가하지 않습니다: SpiralIn은 생성 시점에 서브몹젝트를 나선 시작점으로 이동시키고 인트로듀서로 씬에 들어갑니다
        win.play(
            SpiralIn(g3,                            # "shapes" 매개변수
                     scale_factor=6,                # "scale_factor" 매개변수: 기본값 8 대신 6
                     fade_in_fraction=0.3,          # "fade_in_fraction" 매개변수
                     run_time=2.9),                 # "run_time" 매개변수
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)`이 네 도형 각각을 "전체 그룹 중심을 기준으로 6배 확대된 위치"에서 나선 궤적을 따라 제자리로 날아 들어오게 하며, 처음 30% 진행 동안 페이드 인합니다. 이 부분은 미리 `self.add`하지 않습니다 — `SpiralIn`은 생성 시점에 서브몹젝트를 나선 시작점으로 이동시켜 재생 시점에 인트로듀서로 씬에 들어가게 합니다.

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> 참고: `SpiralIn`은 처음 두 개와 반대입니다 — 미리 `self.add`하지 **마세요** (생성 시점에 서브몹젝트를 나선 시작점으로 이동시키며, 일찍 추가하면 그 시작 위치가 화면에 바로 나타납니다).

시연되지 않는 사항:

- `introducer`: RTM 자체 `SpiralIn`은 **허용**하며, `ShowIncreasingSubsets`에는 해당 매개변수가 없고 두 버전이 일치합니다.
- mobject 타입 검사: RTM 자체 버전은 타입 검사를 수행하지 않습니다.

---

관련: [생성과 그리기 계열](01-Create와-드로잉-계열-Create-Write-DrawBorderThenFill-ShowPartial.md) · [역방향 제거](02-역방향-제거-Uncreate-Unwrite-Add.md) · [수명주기와 공통 매개변수](../공통/01-애니메이션-수명-주기와-공통-생성자-매개변수.md)