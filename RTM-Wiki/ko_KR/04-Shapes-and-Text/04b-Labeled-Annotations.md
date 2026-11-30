# 각도와 콜아웃 박스 (2): 라벨이 있는 주석

라벨이 붙은 선/다각형 클래스는 `mobject/geometry/labeled.py`에 정의되어 있으며, 모두 `Label`( "텍스트 + 배경 박스 + 프레임"의 3층 조합)을 기반으로 합니다. 각 클래스에는 하나의 예제가 있고, 모든 예제는 해당 클래스의 **채울 수 있는 매개변수**를 한 번씩 바꿉니다.

> **설정 딕셔너리는 라벨이 문자열일 때만 적용됩니다**: `label_config` / `box_config` / `frame_config`는 `label`이 `str`일 때만 사용됩니다(문자열은 `MathTex`로 렌더링됨). 미리 만들어진 `Text`/`MathTex` 객체를 직접 전달하면 세 딕셔너리는 무시되고 해당 객체의 자체 스타일이 우선합니다(예제의 첫 번째 블록이 이를 보여줍니다).

## 매개변수

### `Label`

```python
def __init__(self, label: str | ManimTextLabel, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | 필수 | 라벨 내용; **문자열**은 `MathTex`로 렌더링되며(그때만 아래 세 딕셔너리가 적용됨), 또는 미리 만들어진 객체를 직접 전달할 수 있습니다 |
| `label_config` | `dict \| None` | `None` | 라벨에 전달되는 설정(문자열에만 유효; 기본값은 `color=WHITE`, `font_size=48`), 예: `{"color": RED, "font_size": 72}` |
| `box_config` | `dict \| None` | `None` | 배경 박스에 전달되는 설정, 예: `{"color": TEAL, "fill_opacity": 0.8}` |
| `frame_config` | `dict \| None` | `None` | 프레임에 전달되는 설정, 예: `{"color": ORANGE, "stroke_width": 6}` |

`VGroup`(프레임 + 배경 박스 + 텍스트, 세 레이어)을 반환하며, `.scale()`과 `.move_to()`로 전체를 조작할 수 있습니다.

#### 예제: 기본값 / 세 딕셔너리 각각 한 번씩 변경 / 미리 만들어진 객체 전달

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabelDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("04b-Label", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        # —— 기본값: 흰색 텍스트 + 기본 배경 박스 ——
        l1 = Label("x")   # "label" 매개변수: 문자열은 MathTex로 렌더링됨
        l1.move_to([-4.2, 1.2, 0])
        cap1 = Text('Label("x")', font_size=18, color=GREY_B).next_to(l1, DOWN, buff=0.3)
        win.play(FadeIn(l1), FadeIn(cap1), run_time=0.5)

        # —— label_config: 문자열 라벨에만 유효 (색상 / 글꼴 크기) ——
        l2 = Label("y", label_config={"color": RED, "font_size": 72})   # "label_config" 매개변수
        l2.move_to([-0.6, 1.2, 0])
        cap2 = Text('label_config={"color": RED, "font_size": 72}', font_size=18, color=GREY_B).next_to(l2, DOWN, buff=0.3)
        win.play(FadeIn(l2), FadeIn(cap2), run_time=0.5)

        # —— box_config: 배경 박스의 색상과 불투명도 ——
        l3 = Label("z", box_config={"color": TEAL, "fill_opacity": 0.8})   # "box_config" 매개변수
        l3.move_to([3.0, 1.2, 0])
        cap3 = Text('box_config={"color": TEAL, "fill_opacity": 0.8}', font_size=18, color=GREY_B).next_to(l3, DOWN, buff=0.3)
        win.play(FadeIn(l3), FadeIn(cap3), run_time=0.5)

        # —— frame_config: 프레임의 색상과 획 두께 ——
        l4 = Label("w", frame_config={"color": ORANGE, "stroke_width": 6})   # "frame_config" 매개변수
        l4.move_to([-4.2, -1.0, 0])
        cap4 = Text('frame_config={"color": ORANGE, "stroke_width": 6}', font_size=18, color=GREY_B).next_to(l4, DOWN, buff=0.3)
        win.play(FadeIn(l4), FadeIn(cap4), run_time=0.5)

        # —— label이 문자열이 아니면 *_config가 읽히지 않음: 미리 만들어진 mobject를 라벨로 사용 ——
        l5 = Label(Text("hi", color=YELLOW, font_size=40),
                   label_config={"color": RED})   # Mobject가 주어진 "label" 매개변수: config는 무시됨
        l5.move_to([-0.6, -1.0, 0])
        cap5 = Text("Label(Text(...))  config ignored", font_size=18, color=GREY_B).next_to(l5, DOWN, buff=0.3)
        win.play(FadeIn(l5), FadeIn(cap5), run_time=0.5)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 2: LabeledLine —— 선 위의 라벨 ===========================
```

이 코드가 하는 일: 첫 번째 블록은 기본 스타일입니다. 다음 세 블록은 각각 하나의 딕셔너리만 변경하며, 각각 아래의 캡션이 어떤 매개변수를 바꾸는지 알려줍니다:

- `label_config` (빨간 텍스트, 크기 72);
- `box_config` (청록색 반투명 배경);
- `frame_config` (두꺼운 주황색 프레임).

마지막 블록은 `Text`를 라벨로 직접 전달하면서도 `label_config={"color": RED}`를 주지만, 화면의 텍스트는 여전히 `Text` 자체의 작은 노란색 텍스트입니다 — 딕셔너리가 문자열 라벨에만 적용된다는 것을 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-label.mp4" controls width="560"></video>

> 참고: 미리 만들어진 `Text`/`MathTex`의 스타일을 바꾸려면 해당 객체에 직접 설정하세요(`Text("hi", color=YELLOW)`). `label_config`가 대신 처리해 줄 것이라고 기대하지 마세요.

### `LabeledLine`

```python
def __init__(self, label: str | ManimTextLabel, label_position: float = 0.5, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, *args, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `label` | `str \| MathTex \| Text \| Typst` | 필수 | 선 위의 라벨(문자열은 `MathTex`로 렌더링됨) |
| `label_position` | `float` | `0.5` | 선을 따라 라벨이 위치하는 비율(0 시작 ~ 1 끝); 예제는 0.2 / 0.5 / 0.8을 차례로 비교합니다 |
| `label_config` | `dict \| None` | `None` | 라벨 설정(문자열 라벨에만 유효) |
| `box_config` | `dict \| None` | `None` | 배경 박스 설정 |
| `frame_config` | `dict \| None` | `None` | 프레임 설정 |
| `*args` / `**kwargs` | — | — | **`start`/`end`는 반드시 키워드로 작성해야 합니다** (`LabeledLine("3cm", start=..., end=...)`): 시그니처의 처음 5개 위치 매개변수는 `label` / `label_position` / `label_config` / `box_config` / `frame_config`가 차지하므로, 두 번째부터 여섯 번째 매개변수를 위치 인자로 전달하면 모두 밀려납니다(manim 업스트림 버그, 98-Feature-List §5.2에 기록됨) |

#### 예제: 세 가지 `label_position` 값 + 설정 삼총사 + 미리 만들어진 객체를 라벨로 사용

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledLineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("04b-LabeledLine", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        # —— label_position: 선을 따라 라벨이 위치하는 비율 (0 시작 ~ 1 끝) ——
        for i, pos in enumerate([0.2, 0.5, 0.8]):   # "label_position" 매개변수
            ln = LabeledLine("3cm", start=[-4.4, 1.5 - i * 1.5, 0], end=[-0.4, 1.5 - i * 1.5, 0],
                             label_position=pos)   # "start / end는 키워드여야 함" 매개변수
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=0.5)   # 라벨이 선을 따라 미끄러짐

        # —— label_config / box_config / frame_config 삼총사 ——
        ln2 = LabeledLine("L", start=[1.6, 0.4, 0], end=[5.4, 0.4, 0],
                          label_config={"color": RED, "font_size": 64},
                          box_config={"color": TEAL, "fill_opacity": 0.8},
                          frame_config={"color": ORANGE, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(ln2, DOWN, buff=0.4)
        win.play(Create(ln2), FadeIn(cap2), run_time=0.6)

        # —— 같은 선에도 미리 만들어진 mobject를 라벨로 사용할 수 있음 ——
        ln3 = LabeledLine(Text("Tetra", color=YELLOW, font_size=32),
                          start=[1.6, -1.4, 0], end=[5.4, -1.4, 0], label_position=0.35)
        cap3 = Text("label=Text(...)  label_position=0.35", font_size=18, color=GREY_B).next_to(ln3, DOWN, buff=0.4)
        win.play(Create(ln3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 3: LabeledArrow —— 화살표 버전 ==========================
```

이 코드가 하는 일: 그림은 왼쪽과 오른쪽 블록으로 나뉩니다.

- 왼쪽에는 세 개의 동일한 선이 `label_position` 0.2 / 0.5 / 0.8을 차례로 받고, 라벨이 선을 따라 왼쪽에서 오른쪽으로 미끄러집니다.
- 오른쪽의 위쪽 선은 `label_config` / `box_config` / `frame_config`를 함께 제공합니다(빨간 텍스트, 청록색 배경, 주황색 프레임).
- 아래쪽 선은 `Text`를 라벨로 전달하고 `label_position`을 0.35로 설정합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledline.mp4" controls width="560"></video>

> 참고: `label_position=0` / `1`이면 라벨이 정확히 끝점 위에 놓입니다(선을 그릴 때 끝점에 여유 공간을 남기세요). `start`/`end` 외의 매개변수, 예를 들어 색상과 획 두께는 여전히 기본 `Line`에 키워드로 전달됩니다.

### `LabeledArrow`

```python
def __init__(self, *args, **kwargs) -> None:   # LabeledLine / Arrow로 전달; 시그니처는 LabeledLine과 동일
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `label` / `label_position` / `label_config` / `box_config` / `frame_config` | — | `LabeledLine`과 동일 | `LabeledLine`과 완전히 동일한 매개변수 집합 |
| `start` / `end` | `array-like` | 필수 | 마찬가지로 **반드시 키워드여야 합니다** |
| `**kwargs` | — | — | 나머지는 모두 `Arrow`로 전달됩니다(예제는 `color=GOLD`를 제공) |

#### 예제: 두 가지 `label_position` 값 + 설정 삼총사

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("04b-LabeledArrow", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        # —— LabeledLine과 동일한 매개변수 집합, 모양만 화살표 ——
        for i, pos in enumerate([0.2, 0.6]):   # "label_position" 매개변수
            arr = LabeledArrow("5m", start=[-4.4, 1.2 - i * 1.9, 0], end=[0.4, 1.2 - i * 1.9, 0],
                               label_position=pos, color=GOLD)   # 색상 등은 Arrow로 계속 전달됨
            cap = Text("label_position=%.1f" % pos, font_size=18, color=GREY_B).next_to(arr, DOWN, buff=0.35)
            win.play(Create(arr), FadeIn(cap), run_time=0.6)

        # —— 여기서도 설정 삼총사가 작동함 ——
        arr2 = LabeledArrow("A", start=[2.0, 0.2, 0], end=[5.6, 0.2, 0],
                            label_config={"color": RED, "font_size": 60},
                            box_config={"color": PURPLE, "fill_opacity": 0.8},
                            frame_config={"color": YELLOW, "stroke_width": 5})
        cap2 = Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(arr2, DOWN, buff=0.4)
        win.play(Create(arr2), FadeIn(cap2), run_time=0.6)
        win.play(Wait(0.4))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기


# ===== 예제 4: LabeledPolygram —— 다각형 내부의 위치를 찾음 ===
```

이 코드가 하는 일: 위의 두 금색 화살표는 `label_position`(0.2 / 0.6)만 다릅니다. 아래의 화살표는 전체 설정 삼총사를 제공합니다 — 빨간 텍스트, 보라색 배경, 노란색 프레임 — 이는 `LabeledLine`과 동일한 설정 인터페이스이며 모양만 화살표임을 증명합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledarrow.mp4" controls width="560"></video>

> 참고: 화살촉의 폭이 선 길이를 잡아먹으므로, 같은 `label_position`에서 라벨이 선 버전보다 약간 더 앞쪽에 있는 것처럼 보입니다. 정밀한 제어가 필요하면 `label_position`을 "비율"로 해석하고 백분율 눈금으로 보지 마세요.

### `LabeledPolygram`

```python
def __init__(self, *vertex_groups: Point3DLike_Array, label: str | ManimTextLabel, precision: float = 0.01, label_config: dict | None = None, box_config: dict | None = None, frame_config: dict | None = None, **kwargs) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | 필수 | **각 정점 그룹은 하나의 완전한 정점 고리여야 합니다**: `LabeledPolygram([v1, v2, v3], label=...)`. 세 점을 세 개의 위치 매개변수로 전달하면(`LabeledPolygram(v1, v2, v3, ...)`) `IndexError: too many indices for array: array is 1-dimensional, but 2 were indexed`가 발생합니다(두 엔진에서 동일하게 측정됨). 열린 고리는 자동으로 닫힙니다 |
| `label` | `str \| Mobject` | 필수 | 다각형의 "가장 안쪽 지점"(접근 불가능점)에 배치되는 라벨 |
| `precision` | `float` | `0.01` | PolyLabel 알고리즘 정밀도. **도형의 스케일과 일치해야 합니다**: 도형이 몇 단위에 걸쳐 있으면 기본값으로 충분하지만, 수만 단위에 걸친 도형은 1~10이 필요합니다(예제는 0.5와 비교) |
| `label_config` | `dict \| None` | `None` | 라벨 설정 |
| `box_config` | `dict \| None` | `None` | 배경 박스 설정 |
| `frame_config` | `dict \| None` | `None` | 프레임 설정 |

라벨은 **하나만** 배치합니다: 여러 정점 그룹이 함께 전달되면 PolyLabel이 모든 고리 중에서 면적이 가장 큰 고리를 찾아 그 안에 라벨을 놓습니다. 고리마다 하나씩 놓지 않습니다.

#### 예제: 단일 고리 / `precision` / 두 개의 고리 / 설정 삼총사

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Label, LabeledLine, LabeledArrow, LabeledPolygram,
    Line, Arrow, Polygon, Triangle, Square, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class LabeledPolygramDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("04b-LabeledPolygram", font_size=30, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 작성

        # —— 하나의 정점 그룹(하나의 닫힌 고리): 라벨이 다각형 내부의 "가장 넓은" 위치에 자동으로 놓임 ——
        ring = [[-5.4, -0.4, 0], [-3.4, -0.4, 0], [-4.4, 1.6, 0]]   # "*vertex_groups" 매개변수: 각 그룹은 정점의 한 고리
        tri = LabeledPolygram(ring, label="A", color=TEAL)   # "label" 매개변수
        win.play(Create(tri), FadeIn(Text("one ring, label=\"A\"", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— precision: PolyLabel 알고리즘의 탐색 정밀도, 도형의 스케일과 일치해야 함 ——
        square = [[-1.8, -0.6, 0], [1.4, -0.6, 0], [1.4, 1.6, 0], [-1.8, 1.6, 0]]
        big = LabeledPolygram(square, label="B", precision=0.5, color=GREEN)   # "precision=0.5" 매개변수
        win.play(Create(big), FadeIn(Text("precision=0.5", font_size=18, color=GREY_B).next_to(big, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— 여러 정점 그룹: 각 고리는 스스로 닫히고 라벨은 가장 큰 고리 안에 놓임 ——
        two = LabeledPolygram([[3.2, 0.2, 0], [5.6, 0.2, 0], [4.4, 1.8, 0]],   # 첫 번째 고리: 큰 삼각형
                              [[6.0, 0.2, 0], [6.8, 0.2, 0], [6.4, 0.8, 0]],   # 두 번째 고리: 작은 삼각형
                              label="2x", color=ORANGE)   # "*vertex_groups" 매개변수: 두 개의 고리
        win.play(Create(two), FadeIn(Text("two rings, label=\"2x\"", font_size=18, color=GREY_B).next_to(two, DOWN, buff=0.35)),
                 run_time=0.6)

        # —— 라벨 설정 삼총사: label_config / box_config / frame_config ——
        poly = LabeledPolygram([[-5.4, -2.6, 0], [-3.4, -2.6, 0], [-4.4, -1.0, 0]],
                               label="C",
                               label_config={"color": RED, "font_size": 60},
                               box_config={"color": TEAL, "fill_opacity": 0.8},
                               frame_config={"color": ORANGE, "stroke_width": 5})
        win.play(Create(poly), FadeIn(Text("label/box/frame_config", font_size=18, color=GREY_B).next_to(poly, DOWN, buff=0.35)),
                 run_time=0.6)
        win.play(Wait(0.5))   # 결과를 보기 위해 잠시 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 네 블록이 비교됩니다.

- 왼쪽에는 삼각형 하나에 정점 고리 하나만 주어졌습니다(라벨은 자동으로 가장 넓은 내부 지점에 놓임).
- 상단 중앙의 사각형은 `precision`을 0.5로 설정합니다.
- 오른쪽 위는 **두 개의 완전한 고리**를 함께 전달하고(큰 삼각형 + 작은 삼각형) 라벨은 더 큰 삼각형 안에 놓입니다.
- 왼쪽 아래의 네 번째 삼각형은 전체 설정 삼총사를 제공합니다 — 빨간 텍스트, 청록색 배경, 주황색 프레임.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04b-Labeled-Annotations-labeledpoly.mp4" controls width="560"></video>

> 참고: 각 정점 그룹을 "하나의 고리"로 주고, 서로 다른 고리의 좌표를 같은 리스트에 섞지 마세요. `precision`이 도형의 스케일보다 크면 탐색이 거칠어져 라벨 위치가 흔들릴 수 있으므로, "precision은 스케일과 일치"라는 힌트가 가장 안전한 선택입니다.

---

관련: [각도와 콜아웃 박스](04-Angles-and-Callout-Boxes.md) · [다각형과 별](03-Polygons-and-Stars.md) · [VMobject 스타일](07-VMobject-Styles.md)