# 다각형과 별 (1): Polygram 계열

이 섹션의 클래스들은 `mobject/geometry/polygram.py`에 정의되어 있으며 모두 `Polygram` → `VMobject`를 상속합니다: 손으로 그린 다각형, 정다각형, 별, 그리고 만능 모서리 둥글림 메서드.

`Polygram` / `Polygon` / `Triangle`은 네이티브 경로를 사용합니다. `Star(Polygon)` (`polygram.py:465`)도 다각형이며 **네이티브** `_send_polygon` (`paint.py:1036`)을 사용하고, `tests/test_polygram_groups.py:195`에 전용 단언("`Star`는 10개 정점의 한 그룹입니다")이 있으며 더 이상 "일반 베지어 폴백"이 아닙니다. `RegularPolygram` / `RegularPolygon` / `round_corners`는 이 페이지의 예제로 렌더링됩니다.

이 페이지의 두 예제(`polygons` / `stars_round`)는 2026-10-17에 렌더링되었으며 (`frames>4.0` 모두 0)입니다.

## 매개변수

### Polygram, Polygon, RegularPolygon (이 페이지의 예제에서), Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | required | (`Polygram`) **모든 위치 인자는 하나의 정점 그룹입니다**, 각 그룹 자체가 점들의 리스트입니다: `Polygram([p1, p2, p3, p4])`처럼 작성하세요; 점들을 바로 개별적으로 전달하면 (`Polygram(p1, p2, ...)`) `IndexError`가 발생합니다(확인됨) |
| `color` | `ManimColor` | `BLUE` | 색상(기본값은 파란색; 예제들 모두 명시적으로 변경합니다) |
| `*vertices` | `array-like...` | required | (`Polygon`) 정점 좌표; 순서대로 연결한 후 **자동으로 닫힙니다**; `[x, y]`는 z를 생략하며 0으로 채워집니다 |
| `n` | `int` | `6` | (`RegularPolygon`) 변의 개수; 정수 ≥3을 **허용합니다** |
| `radius` | `float` | `1` | (상속됨) 외접원 반지름, `RegularPolygon` / `Triangle`이 공유합니다 |
| `start_angle` | `float \| None` | `None` | (상속됨) 시작 각도; `None`이면 도형에 따라 자동으로 선택합니다 |

> **반환값**: 닫힌 다각형 객체입니다. 주요 메서드: `get_vertices()`는 모든 정점의 배열을 반환합니다(예제 2에서 정점 점을 배치하는 데 사용합니다). `round_corners(...)`에 대해서는 두 번째 하위 섹션을 참조하세요. `Triangle` ≡ `RegularPolygon(n=3)`의 특수화로 `n`을 쓰는 수고만 덜어줍니다.

#### 예제: 뒤섞인 보타이, 불규칙 사각형, 정삼각형, 그리고 n 변경

맨 윗줄에는 세 도형이 있습니다: `Polygram`은 네 정점을 일부러 "왼쪽 위 → 오른쪽 아래 → 오른쪽 위 → 왼쪽 아래" 순서로 교차 배치하여 그 모서리가 **자체 교차**하여 보타이 모양이 됩니다(순서가 모양을 결정합니다). `Polygon`은 네 정점을 일반적인 순서로 받아 채워진 사각형을 만듭니다. `Triangle()`은 정삼각형을 만듭니다. 아랫줄은 `RegularPolygon`의 `n`만 바꾸어 n=4 / 6 / 8 집합을 그립니다.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 작성합니다

        # —— Polygram: 정점 한 그룹 = 위치 인자 하나, 뒤섞인 순서는 자체 교차할 수 있습니다 ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # 정점이 "왼쪽 위 → 오른쪽 아래 → 오른쪽 위 → 왼쪽 아래" 순서로 교차 배치됨
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # 보타이 + 캡션 그리기

        # —— Polygon: 정점 순서대로 연결하고 닫으며 채울 수 있습니다 ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # 네 정점으로 이루어진 불규칙 사각형
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # 사각형 + 캡션 그리기

        # —— Triangle: 정삼각형(n=3 특수화) ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # 정삼각형
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # 삼각형 + 캡션 그리기

        # —— RegularPolygon: n이 바뀌면 모양이 즉시 바뀝니다 ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # n=4 그리기
        win.play(Create(r6), run_time=1.0)   # n=6 그리기
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # n=8 + 캡션 그리기
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 맨 윗줄에는 세 도형이 나란히 있습니다.

- 왼쪽 위는 보타이 `Polygram`입니다 — "같은 네 점도 쓰는 순서를 바꾸면 자체 교차합니다".
- 가운데의 초록 `Polygon`은 네 점을 순서대로 연결하고 닫고 채웁니다.
- 오른쪽 위의 `Triangle()`은 바로 정삼각형을 만듭니다.

아랫줄의 세 정다각형은 **`n`만 다릅니다** (보라색 4 / 주황색 6 / 파란색 8), 이는 "변의 개수가 바뀌면 모양이 즉시 바뀐다"는 것을 직접 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> 참고:
>
> - `Polygram`의 정점 그룹은 **반드시 하나의 위치 인자로 통째로 전달해야 합니다** (점 리스트들의 리스트); 점들을 바로 개별적으로 전달하면 `IndexError`가 발생합니다 — `Polygon`이 정점마다 위치 인자 하나를 받는 클래스입니다.
> - 정점 순서가 모서리가 연결되는 방식을 결정하므로, 원하는 모서리가 만들어지는 순서로 점을 제공하세요.
> - `radius` 기본값은 1로 매우 작습니다; 합성할 때 필요에 따라 키우는 것을 잊지 마세요.

### RegularPolygram (이 페이지의 예제에서), Star (네이티브 `_send_polygon`), Polygram.round_corners (이 페이지의 예제에서)

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | required / `5` | 전체 정점(모서리) 개수; 정수 ≥3을 **허용합니다** |
| `density` | `int` | `2` | 연결 밀도 — 몇 점마다 선을 연결할지: `1` = 정다각형, `2` = 두 개의 뾰족한 별 / 오각형 와이어프레임; `Star`에서는 `inner_radius=None`일 때만 적용됩니다 |
| `radius` | `float` | `1` | (`RegularPolygram`) 외접원 반지름 |
| `outer_radius` | `float` | `1` | (`Star`) 바깥쪽 정점 반지름 |
| `inner_radius` | `float \| None` | `None` | (`Star`) 안쪽 정점 반지름; `None`이면 `density`에서 유도합니다 (표준 비율을 원하면 `None`으로 두세요) |
| `start_angle` | `float \| None` | `None` / `TAU/4` | 시작 각도 / 회전; `Star`는 기본적으로 `TAU/4`로 설정되어 한 뾰족점이 위를 향합니다 |
| `radius` | `float` | `0.5` | (`round_corners`) 모서리 반지름; 0 ~ 가장 짧은 변의 절반을 **허용합니다** |
| `evenly_distribute_anchors` | `bool` | `False` | 앵커를 균등하게 분배합니다; **변경하지 마세요** |
| `components_per_rounded_corner` | `int` | `2` | 둥글게 처리된 모서리당 세그먼트 수; **변경하지 마세요** |

> **반환값**: 별 / 모서리가 둥근 다각형 객체입니다 (`round_corners`는 **자기 자신**을 반환하며 체이닝할 수 있습니다 — 예제에서는 생성 체인의 맨 끝에 호출합니다). `RegularPolygram`은 `RegularPolygon`과 `Star` 뒤에 있는 공유 생성기입니다; `get_vertices()`도 이들에 대해 동작합니다.

#### 예제: 세 개의 별, 같은 사다리꼴과 두 가지 모서리 반지름, 그리고 정점 점들

맨 윗줄에는 세 개의 별이 있습니다: 손으로 지정한 안쪽 반지름을 가진 금색 오각별, 자체 교차 선이 내장된 `RegularPolygram(density=2)`에서 나온 오각별 **와이어프레임**, 그리고 `inner_radius=None`으로 두어 `density=3`이 유도한 일곱 개의 뾰족점을 가진 별입니다. 아랫줄에는 `round_corners` 반지름(0.15 vs 0.55)만 바뀐 동일한 사다리꼴 한 쌍이 있고, 맨 오른쪽의 육각형은 `get_vertices()`를 사용하여 각 정점에 노란 점을 배치합니다.

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # 제목을 작성합니다

        # —— 첫 번째 줄: 별 세 개 ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # 손으로 지정한 안쪽 반지름을 가진 오각별
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # 금색 오각별 + 캡션 그리기

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # 오각별 베이스 클래스: 한 점 건너 연결(교차 선 내장)
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # 오각별 와이어프레임 + 캡션 그리기

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # 일곱 개의 뾰족점을 가진 별: inner_radius를 density가 유도하도록 둠
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # 일곱 개의 뾰족점 별 + 캡션 그리기

        # —— 두 번째 줄: 동일한 사다리꼴, 모서리 반지름만 다름 ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # 약간 둥글림
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # 약간 둥근 사다리꼴 + 캡션 그리기

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # 강한 둥글림
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # 강하게 둥근 사다리꼴 + 캡션 그리기

        # —— get_vertices(): 모든 정점을 표시 ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # 빈 육각형
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # 정점에 노란 점 배치
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # 육각형을 먼저 그림
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # 노란 정점 점 + 캡션
        win.play(Wait(1.6))   # 1.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 맨 윗줄의 세 별은 각각 크기를 정하는 한 가지 방법을 보여줍니다.

- 금색 별은 `inner_radius=0.6`을 직접 지정받았습니다(더 날카로운 뾰족점).
- 청록색 `RegularPolygram(5, density=2)`은 생성기 자체를 보여줍니다(다섯 개의 모서리가 서로 교차하는 와이어프레임).
- 파란색 별은 일곱 개의 뾰족점을 가지며 안쪽 반지름을 `density=3`이 유도하도록 둡니다.

아랫줄의 두 사다리꼴은 **모양이 동일**하며 `round_corners` 반지름만 다릅니다. 0.15는 약간만 둥글게 하고 0.55는 눈에 띄게 둥글게 합니다. 맨 오른쪽의 육각형은 먼저 빈 도형을 그린 다음 `get_vertices()`가 반환하는 여섯 정점 각각에 노란 점을 배치하여 "정점 수 = 6"임을 확인합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> 참고:
>
> - `density=1`이면 `RegularPolygram`은 정다각형으로 퇴화합니다 (`RegularPolygon`과 같은 모양).
> - `Star`의 `density`는 `inner_radius=None`일 때만 적용됩니다 — 둘 다 주어지면 `inner_radius`가 우선합니다.
> - `round_corners`는 **체이닝 가능한 메서드**입니다(자기 자신을 반환합니다). 가장 짧은 변의 절반보다 큰 반지름은 변을 완전히 삼켜 도형을 변형시키며, 예제의 높이 1.8 사다리꼴에 0.55를 준 것은 이미 한계에 가까운 시연입니다.
> - `RegularPolygram` / `Star`를 `Create`로 그릴 때 획이 정점 순서를 따르므로 교차하는 별은 "꿰매는" 과정을 보여줍니다 — 정상입니다.

---

관련: [직사각형과 특수 다각형](03b-다각형과-별-2-직사각형과-특수-다각형.md) · [불리언 연산](05-불리언-연산.md) · [VMobject 스타일](07-VMobject-스타일-1-채우기-획-및-전체-객체-스타일.md)