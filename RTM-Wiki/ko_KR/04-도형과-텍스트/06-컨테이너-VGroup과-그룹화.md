# 컨테이너: VGroup과 그룹화

이 클래스들은 모두 `mobject/types/vectorized_mobject.py`에 정의되어 있습니다. 다섯 클래스 각각에 대해 예제가 하나씩 제공되며, 각 예제는 해당 클래스의 **채울 수 있는 매개변수**를 한 번에 모두 변경합니다.

이 중 `VDict` / `DashedVMobject` / `VectorizedPoint` / `CurvesAsSubmobjects`는 이전에는 자체 영상 예제가 없었지만 이번에 다루어졌습니다.

> **`VGroup`은 벡터 객체만 담을 수 있습니다**: `VGroup(Circle, ImageMobject("x.png"))`은 `TypeError: Only values of type VMobject can be added as submobjects of ...` 오류를 발생시킵니다. 이미지와 같은 비벡터 객체를 도형과 함께 담으려면 범용 컨테이너인 `Group`을 사용하세요(타입 제한이 없습니다; 아래 예제 비교 참조).
> **`VDict`은 위치가 아닌 키로 인덱싱됩니다**: `vd["c"]`는 작동하지만, `vd[2]`는 `KeyError: 2` 오류를 발생시킵니다 — 딕셔너리이지 리스트가 아닙니다.

## 매개변수

### `VGroup`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | 비어 있을 수 있음 | 담을 벡터 객체들 (비어 있을 수 있으며 나중에 `add`할 수 있음); `VMobject`가 아닌 객체(예: `ImageMobject`)는 `TypeError`를 발생시키며, 이 경우 `Group`을 사용하세요. |

자주 사용하는 메서드: `add(*vmobjects)`, `remove(*vmobjects)`, `arrange(direction, buff)`, `shift(...)`, 위치 인덱싱 `vg[i]` (`-1`은 마지막), 그리고 그룹 전체 스타일 지정(`set_color_by_gradient` 등은 모든 하위 객체에 적용).

#### 예제: 생성 / 그룹 전체 변환 / `add`+`remove` / 인덱스별 색상 / 그룹 전체 그라데이션

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("06-VGroup", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 생성: 세 도형을 함께 담기 ——
        vg = VGroup(Circle(radius=0.5, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.5))   # "*vmobjects" 매개변수
        vg.arrange(RIGHT, buff=0.4).move_to([-3.4, 1.2, 0])   # "arrange(direction, buff)" 메서드
        cap = Text("VGroup(circle, square, triangle)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35)
        win.play(Create(vg), FadeIn(cap), run_time=1.2)

        # —— 그룹 전체 변환: 전체가 함께 움직임 ——
        win.play(vg.animate.shift(RIGHT * 1.2).scale(1.15), run_time=1.3)   # 그룹 전체를 오른쪽으로 이동하고 확대

        # —— 추가/제거: 언제든지 하위 객체를 추가하고 제거 (캡션은 제자리에서 업데이트, 텍스트 겹침 없음) ——
        vg.add(Dot([1.6, 0, 0], color=RED, radius=0.14))   # "add(*vmobjects)" 메서드
        cap.become(Text("add(Dot)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeIn(vg[-1]), run_time=1.0)
        vg.remove(vg[1])   # "remove(*vmobjects)" 메서드: 사각형을 제거
        cap.become(Text("remove(square)", font_size=18, color=GREY_B).next_to(vg, DOWN, buff=0.35))
        win.play(FadeOut(vg[1].copy().move_to(vg[1])), run_time=1.0)

        # —— 인덱싱과 개별 색상: vg[i]는 하위 객체 ——
        vg2 = VGroup(*[Dot(point=[-4.0 + i * 0.9, -1.4, 0], radius=0.16) for i in range(7)])
        vg2[0].set_color(RED)   # 위치 인덱싱
        vg2[3].set_color(TEAL)
        vg2[-1].set_color(GOLD)
        cap2 = Text("vg2[0] / vg2[3] / vg2[-1] coloured individually", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4)
        win.play(FadeIn(vg2), FadeIn(cap2), run_time=1.2)

        # —— 그룹 전체 스타일: 모든 하위 객체에 한번에 적용 ——
        win.play(vg2.animate.set_color_by_gradient(BLUE, PURPLE), run_time=1.3)
        cap2.become(Text("set_color_by_gradient applies to all", font_size=18, color=GREY_B).next_to(vg2, DOWN, buff=0.4))
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: VDict —— 이름이 있는 컨테이너 ==========================
```

이 코드가 하는 일: 먼저 원, 사각형, 삼각형이 `VGroup`에 담기고 `arrange(RIGHT)`로 가로로 정렬됩니다.

- 그런 다음 그룹 전체가 함께 `shift`+`scale`되어 "그룹이 하나처럼 동작함"을 보여줍니다.
- 그런 다음 `add(Dot)`가 점을 추가하고 `remove(vg[1])`가 사각형을 제거하여 컨테이너의 내용이 언제든지 변경될 수 있음을 보여줍니다.
- 두 번째 그룹은 7개의 점이며, `vg2[0]`, `vg2[3]`, `vg2[-1]`을 통해 각각 빨강/청록/금색으로 색칠되고, 마지막으로 그룹 전체에 `set_color_by_gradient`를 적용하여 전체적인 효과를 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vgroup.mp4" controls width="560"></video>

> 참고: `arrange`는 추가한 것뿐만 아니라 그룹 전체를 **다시 배치**하므로, `add` 후에는 보통 `arrange`를 한 번 더 해야 합니다. 그룹 전체 스타일은 스타일만 변경하고 상대 위치는 변경하지 않습니다.

### `VDict`

```python
def __init__(self, mapping_or_iterable: Mapping[Hashable, VMobject] | Iterable[tuple[Hashable, VMobject]] = {}, show_keys: bool = False, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `mapping_or_iterable` | `dict \| iterable` | `{}` | 초기 키-값 쌍: 딕셔너리 또는 `[("key", mob), ...]` 리스트 (예제에서는 둘 다 사용) |
| `show_keys` | `bool` | `False` | 각 하위 객체 옆에 키를 텍스트로 표시할지 여부; 예제에서는 `True`/`False`를 비교 |

자주 사용하는 메서드: `add(mapping)`, `remove(key)`, `add_key_value_pair(key, value)`, `get_all_submobjects`; **키**(`vd["c"]`)로 하위 객체를 가져옵니다 — 위치 인덱스를 사용하면 `KeyError: 2` 오류가 발생합니다.

#### 예제: 딕셔너리 형태 / 리스트 형태 / 키로 가져오기 / 세 가지 추가-제거 메서드

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VDictDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("06-VDict", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 딕셔너리 형태 + show_keys=True: 각 하위 객체 옆에 키가 표시됨 ——
        vd = VDict({"c": Circle(radius=0.55, color=BLUE),
                    "s": Square(side_length=0.9, color=GREEN)},
                   show_keys=True)   # "mapping_or_iterable / show_keys" 매개변수
        vd.arrange(RIGHT, buff=1.1).move_to([-3.2, 1.2, 0])
        cap = Text('VDict({"c":…, "s":…}, show_keys=True)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4)
        win.play(FadeIn(vd), FadeIn(cap), run_time=1.2)

        # —— 키-값 리스트 형태 + show_keys=False ——
        vd2 = VDict([("tri", Triangle(color=ORANGE).scale(0.55)),
                     ("dot", Dot([0.5, 0, 0], color=RED, radius=0.16))],
                    show_keys=False)   # "mapping_or_iterable" 매개변수에 반복 가능한 객체를 전달
        vd2.arrange(RIGHT, buff=1.0).move_to([1.6, 1.2, 0])
        win.play(FadeIn(vd2), FadeIn(Text('[("tri",…), ("dot",…)] show_keys=False', font_size=18, color=GREY_B).next_to(vd2, DOWN, buff=0.4)), run_time=1.2)

        # —— 키로 가져오기: vd["c"]가 해당 하위 객체를 가져옴 ——
        vd["c"].set_color(YELLOW)   # 인덱스/키로 하위 객체 가져오기
        cap.become(Text('vd["c"].set_color(YELLOW)', font_size=18, color=GREY_B).next_to(vd, DOWN, buff=0.4))
        win.play(Wait(0.9), run_time=0.9)

        # —— add / add_key_value_pair / remove: 언제든지 추가 및 제거 (인덱스가 아닌 키로) ——
        vd3 = VDict({"t": Triangle(color=TEAL).scale(0.5),
                     "d": Dot([0.6, 0, 0], color=PURPLE, radius=0.14)})
        vd3.arrange(RIGHT, buff=0.9).move_to([-3.2, -1.6, 0])
        win.play(FadeIn(vd3), run_time=1.0)
        vd3.add({"s2": Square(side_length=0.6, color=GREEN)})   # "add(mapping)" 메서드
        vd3.add_key_value_pair("c2", Circle(radius=0.32, color=BLUE))   # "add_key_value_pair(key, value)" 메서드
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])
        cap3 = Text('add + add_key_value_pair + remove("t")', font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4)
        win.play(FadeIn(vd3["s2"]), FadeIn(vd3["c2"]), FadeIn(cap3), run_time=1.0)   # 키로 가져오기: vd3["s2"]
        vd3.remove("t")   # "remove(key)" 메서드
        vd3.arrange(RIGHT, buff=0.7).move_to([-3.2, -1.6, 0])

        # —— get_all_submobjects: 하위 객체 목록을 가져와 함께 이동 ——
        subs = vd3.get_all_submobjects()   # "get_all_submobjects()" 메서드
        win.play(vd3.animate.shift(RIGHT * 0.8), run_time=1.2)
        cap3.become(Text("get_all_submobjects() -> %d items" % len(subs), font_size=18, color=GREY_B).next_to(vd3, DOWN, buff=0.4))
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: DashedVMobject —— 점선 처리 =================================
```

이 코드가 하는 일: 이 예제 그룹은 `VDict`을 사용하는 여러 방법을 보여줍니다.

- 첫 번째는 딕셔너리 `{"c": circle, "s": square}`와 `show_keys=True`를 사용하여 각 도형의 키가 화면에 옆에 표시됩니다.
- 두 번째는 `[("tri", …), ("dot", …)]`와 `show_keys=False`를 사용합니다.
- 그런 다음 `vd["c"].set_color(YELLOW)`가 키로 해당 하위 객체를 가져와 색을 변경합니다.
- 마지막으로 `add({"s2": …})`, `add_key_value_pair("c2", …)`, `remove("t")`가 추가와 제거를 시연하고, `get_all_submobjects()`의 개수가 읽어내어 출력됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vdict.mp4" controls width="560"></video>

> 참고: `show_keys=True`로 추가된 키 이름 텍스트도 하위 객체이며, 나머지와 함께 `arrange`/`shift`되므로 애니메이션할 때 그룹에 포함되어 있음을 기억하세요. `get_all_submobjects()`도 키 이름 텍스트를 포함하므로 개수가 "도형의 수"보다 클 수 있습니다.

### `DashedVMobject`

```python
def __init__(self, vmobject: VMobject, num_dashes: int = 15, dashed_ratio: float = 0.5, dash_offset: float = 0, color: ManimColor = WHITE, equal_lengths: bool = True, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | 필수 | 점선으로 만들 객체 (직선에만 국한되지 않음; 원, 사각형, 곡선 모두 작동) |
| `num_dashes` | `int` | `15` | 점선 조각의 수; 예제에서는 10 / 40 비교 |
| `dashed_ratio` | `float` | `0.5` | 실선 부분이 차지하는 비율; `0.1`로 하면 점선이 됨 |
| `dash_offset` | `float` | `0` | 시작 오프셋 (경로에서 점선이 시작되는 위치) |
| `color` | `ManimColor` | `WHITE` | 색상 |
| `equal_lengths` | `bool` | `True` | 조각들의 길이가 균등한지 여부; `False`이면 호 길이 비율에 따라 분할 (긴 조각이 더 길어짐) |

#### 예제: `num_dashes` / `dashed_ratio` / `dash_offset` / `equal_lengths` / 다른 도형

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DashedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("06-DashedVMobject", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— num_dashes: 점선 조각의 수 (10 대 40) ——
        base = Circle(radius=0.85, color=BLUE)
        d10 = DashedVMobject(base, num_dashes=10, color=BLUE).move_to([-4.6, 1.3, 0])   # "vmobject / num_dashes" 매개변수
        d40 = DashedVMobject(base, num_dashes=40, color=TEAL).move_to([-1.8, 1.3, 0])
        win.play(FadeIn(d10), FadeIn(Text("num_dashes=10", font_size=18, color=GREY_B).next_to(d10, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(d40), FadeIn(Text("num_dashes=40", font_size=18, color=GREY_B).next_to(d40, DOWN, buff=0.25)), run_time=1.0)

        # —— dashed_ratio: 실선 비율 (0.5 대 0.1) ——
        d50 = DashedVMobject(base, num_dashes=20, dashed_ratio=0.5, color=ORANGE).move_to([1.2, 1.3, 0])   # "dashed_ratio" 매개변수
        ddot = DashedVMobject(base, num_dashes=20, dashed_ratio=0.1, color=YELLOW).move_to([4.0, 1.3, 0])
        win.play(FadeIn(d50), FadeIn(Text("dashed_ratio=0.5", font_size=18, color=GREY_B).next_to(d50, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(ddot), FadeIn(Text("dashed_ratio=0.1 (dotted)", font_size=18, color=GREY_B).next_to(ddot, DOWN, buff=0.25)), run_time=0.5)

        # —— dash_offset: 시작 오프셋 (경로에서 점선이 시작되는 위치) ——
        off0 = DashedVMobject(base, num_dashes=12, color=GREEN).move_to([-4.6, -1.6, 0])   # "dash_offset" 매개변수, 기본값 0
        off5 = DashedVMobject(base, num_dashes=12, dash_offset=0.5, color=PURPLE).move_to([-1.8, -1.6, 0])
        win.play(FadeIn(off0), FadeIn(Text("dash_offset=0", font_size=18, color=GREY_B).next_to(off0, DOWN, buff=0.25)), run_time=1.0)
        win.play(FadeIn(off5), FadeIn(Text("dash_offset=0.5", font_size=18, color=GREY_B).next_to(off5, DOWN, buff=0.25)), run_time=1.0)

        # —— equal_lengths=False: 조각들의 길이가 균등하지 않음 (긴 조각은 여전히 호 길이 비례) ——
        circle = Circle(radius=0.85, color=BLUE).move_to([1.2, -1.6, 0])
        eq = DashedVMobject(circle, num_dashes=12, equal_lengths=False, color=GOLD).move_to([1.2, -1.6, 0])   # "equal_lengths" 매개변수
        win.play(FadeIn(eq), FadeIn(Text("equal_lengths=False", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.25)), run_time=1.0)

        # —— 원에만 국한되지 않음: 어떤 벡터 객체도 점선으로 만들 수 있음 ——
        rr = DashedVMobject(Rectangle(width=2.4, height=1.2, color=RED), num_dashes=24,
                            dashed_ratio=0.6, color=RED).move_to([4.0, -1.6, 0])
        win.play(FadeIn(rr), FadeIn(Text("a rectangle can be dashed too", font_size=18, color=GREY_B).next_to(rr, DOWN, buff=0.25)), run_time=0.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 4: VectorizedPoint —— 보이지 않는 앵커 ====================
```

이 코드가 하는 일: 동일한 호를 사용하여 여러 매개변수 비교를 연속으로 시연합니다.

- `num_dashes`는 10과 40으로 점선 조각의 수를 보여줍니다.
- `dashed_ratio`는 0.5와 0.1이며, 후자는 점선입니다.
- `dash_offset`은 0과 0.5로 점선 전체를 경로를 따라 이동시킵니다.
- `equal_lengths=False`는 호 길이 비율에 따라 분할하여 긴 조각이 더 길어집니다.
- 마지막으로 사각형도 점선으로 만들어 도형 타입에 의존하지 않음을 증명합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-dashed.mp4" controls width="560"></video>

> 참고: `dashed_ratio`는 "한 조각에서 실선이 차지하는 비율"이므로 `num_dashes=20, dashed_ratio=0.5`가 더 조밀해 보입니다. `equal_lengths=False`는 원과 같이 호 길이가 균등한 객체에서는 차이가 없으며, 타원이나 곡선 경로에서만 차이가 드러납니다.

### `VectorizedPoint`

```python
def __init__(self, location: Point3DLike = ORIGIN, color: ManimColor = BLACK, fill_opacity: float = 0, stroke_width: float = 0, artificial_width: float = 0.01, artificial_height: float = 0.01, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `location` | `array-like` | `ORIGIN` | 점의 위치 |
| `color` | `ManimColor` | `BLACK` | 색상 (기본값 검정색이므로 거의 보이지 않음) |
| `fill_opacity` | `float` | `0` | 채우기 불투명도; 예제에서는 `1.0`으로 설정하여 작은 보이는 점으로 만듦 |
| `stroke_width` | `float` | `0` | 획 두께; 예제에서는 `0` (채우기만) |
| `artificial_width` | `float` | `0.01` | **보고된 너비** (`p.width`와 정렬 수학에 영향을 주지만 실제 그려지는 크기는 아님); 예제에서는 `0.8` 사용 |
| `artificial_height` | `float` | `0.01` | 보고된 높이; 예제에서는 `0.5` 사용 |

메서드: `get_location()`, `set_location(new_loc)`. 위치 앵커나 정렬 기준으로 자주 사용됩니다.

#### 예제: 기본적으로 보이지 않음 / 보고된 크기 확대 / 보이는 점이 됨 / 앵커로 이동

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class VectorizedPointDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("06-VectorizedPoint", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 기본: 완전히 보이지 않지만 아주 작은 "보고된 크기"를 차지함 ——
        p = VectorizedPoint(location=[-4.6, 1.5, 0])   # "location" 매개변수
        box = Rectangle(width=p.width + 0.4, height=p.height + 0.4,
                        color=GREY_B).move_to(p.get_location())
        cap = Text("default 0.01 x 0.01", font_size=16, color=GREY_B).next_to(box, DOWN, buff=0.3)
        win.play(Create(box), FadeIn(cap), run_time=1.2)

        # —— artificial_width / artificial_height: "보고된 크기"를 부풀림 ——
        p2 = VectorizedPoint(location=[-1.6, 1.5, 0], artificial_width=0.8,
                             artificial_height=0.5)   # "artificial_width / artificial_height" 매개변수
        box2 = Rectangle(width=p2.width + 0.2, height=p2.height + 0.2,
                         color=GREY_B).move_to(p2.get_location())
        cap2 = Text("artificial 0.8 x 0.5", font_size=16, color=GREY_B).next_to(box2, DOWN, buff=0.3)
        win.play(Create(box2), FadeIn(cap2), run_time=1.2)

        # —— color / fill_opacity / stroke_width: 작은 보이는 점으로 그릴 수도 있음 ——
        p3 = VectorizedPoint(location=[1.6, 1.5, 0], color=RED, fill_opacity=1.0,
                             stroke_width=0, artificial_width=0.06,
                             artificial_height=0.06)   # "color / fill_opacity / stroke_width" 매개변수
        dot = Dot(p3.get_location(), color=YELLOW, radius=0.05)
        cap3 = Text("visible (fill_opacity=1)", font_size=16, color=GREY_B).next_to(p3.get_location(), DOWN, buff=0.35)
        win.play(FadeIn(dot), FadeIn(cap3), run_time=1.2)

        # —— get_location / set_location: 앵커로 이동 ——
        target = Dot([-3.0, -1.9, 0], color=TEAL, radius=0.1)
        p.set_location([-3.0, -1.9, 0])   # "set_location(new_loc)" 메서드
        win.play(FadeIn(target), run_time=0.9)

        # —— 앵커를 사용하여 다른 객체 배치: 상자를 현재 위치로 이동 ——
        win.play(box.animate.move_to(p.get_location()), run_time=1.5)   # "get_location()" 메서드
        cap.become(Text("set_location + get_location: the box follows the anchor", font_size=16, color=GREY_B).next_to(target, DOWN, buff=0.4))
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 5: CurvesAsSubmobjects —— 조각으로 분할 ============
```

이 코드가 하는 일:

- 첫 번째 점은 기본 매개변수를 사용하며 화면에 아무것도 나타나지 않지만, `p.width`/`p.height`로 그린 회색 상자가 "보고된 크기" (0.01×0.01)를 표시합니다.
- 두 번째 점은 `artificial_width`/`artificial_height`를 0.8×0.5로 부풀려 회색 상자가 확실히 커집니다 — 이 두 매개변수가 **보고된 크기**만 변경하고 시각적 표현은 변경하지 않음을 보여줍니다.
- 세 번째 점에서 `color=RED, fill_opacity=1`을 켜야만 작은 보이는 점으로 그려집니다.
- 마지막으로 `p.set_location(...)`이 첫 번째 점을 왼쪽 아래로 이동시키고, `box.animate.move_to(p.get_location())`가 회색 상자가 따라가게 하여 "앵커 + `get_location()` 위치 지정"을 시연합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-vpoint.mp4" controls width="560"></video>

> 참고: 기본적으로 보이지 않을 뿐만 아니라 크기도 0.01이므로, `VGroup`에 추가하고 `arrange`할 때 간격을 열어줄 것이라고 기대하지 마세요 — 간격을 얻으려면 `artificial_width/height`를 높이세요.

### `CurvesAsSubmobjects`

```python
def __init__(self, vmobject: VMobject, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | 필수 | 분할할 객체; 결과 하위 객체 수 = 하위 곡선 조각 수 (예제에서 조각 수를 출력) |

복합 경로 객체의 각 하위 곡선 조각을 별도의 하위 객체로 분할하여, 조각별 처리(조각별 애니메이션, 조각별 색상)에 편리합니다.

#### 예제: 원 분할 + 조각별 색상 + 조각별 이동 + `Star`에서 조각별 색상

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, VGroup, VDict, DashedVMobject, VectorizedPoint, CurvesAsSubmobjects,
    Circle, Square, Triangle, Dot, Line, Rectangle, Text, Arc, Star,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CurvesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩
        title = Text("06-CurvesAsSubmobjects", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.9)   # 제목 쓰기

        # —— 원은 여러 베지어 곡선 조각으로 구성: 분할하면 하나씩 셀 수 있음 ——
        cs = CurvesAsSubmobjects(Circle(radius=1.1, color=BLUE))   # "vmobject" 매개변수
        cs.move_to([-3.4, 0.4, 0])
        cap = Text("circle -> %d segments" % len(cs), font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8)
        win.play(Create(cs), FadeIn(cap), run_time=1.3)

        # —— 조각별 색상: 각 조각은 별도의 하위 객체 ——
        colors = [RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, GOLD]
        cap.become(Text("set_color per segment: each is its own submobject", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))
        for i, part in enumerate(cs):
            win.play(part.animate.set_color(colors[i % len(colors)]), run_time=0.5)
        win.play(*[part.animate.shift(DR * 0.22 * (i % 3)) for i, part in enumerate(cs)],
                 run_time=1.2)
        cap.become(Text("per-segment set_color", font_size=18, color=GREY_B).next_to(cs, DOWN, buff=0.8))

        # —— 조각별 애니메이션: 각 조각을 약간 떨어뜨려 독립적임을 증명 ——

        # —— 더 복잡한 객체 분할: `Star`의 여러 직선 조각도 조각별로 색칠 가능 ——
        star = Star(outer_radius=1.2, color=TEAL)
        cs2 = CurvesAsSubmobjects(star)   # "vmobject" 매개변수
        cs2.scale(0.85).move_to([2.6, 0.4, 0])
        cap2 = Text("Star -> %d segments" % len(cs2), font_size=18, color=GREY_B).next_to(cs2, DOWN, buff=0.4)
        win.play(Create(cs2), FadeIn(cap2), run_time=1.5)

        # —— 분할된 조각에 그라데이션: 조각별 색상이 더 편리 ——
        win.play(cs2.animate.set_color_by_gradient(ORANGE, PURPLE), run_time=1.5)
        win.play(Wait(1.6))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일:

- 원이 `CurvesAsSubmobjects`에 전달되고 캡션이 조각 수를 출력합니다 (원의 8개 베지어 곡선 조각).
- 그런 다음 `cs[i].set_color(...)`가 각 조각을 다르게 색칠하고 `cs[i].shift(...)`가 각각을 약간 떨어뜨려 독립적임을 증명합니다.
- 두 번째 그룹은 `Star` (10개의 직선 조각)를 분할하고, 캡션이 같은 방식으로 조각 수를 출력하며, 마지막으로 분할된 조각들에 그룹 전체 그라데이션이 적용됩니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/06-Containers-and-Grouping-curves.mp4" controls width="560"></video>

> 참고: 분할된 하위 객체들은 **여전히 원본 곡선 조각** (단지 별도의 객체로)이므로, 전체적으로 `shift`하면 조각들이 흩어집니다 — 이것이 가장 흔한 용도이기도 합니다 ("조각들이 날아가기 / 조각별 강조").

---

관련: [기본 도형](01-기본-도형-1-호-원-점들.md) · [다각형과 별](03-다각형과-별-1-Polygram-계열.md) · [VMobject 스타일](07-VMobject-스타일-1-채우기-획-및-전체-객체-스타일.md)