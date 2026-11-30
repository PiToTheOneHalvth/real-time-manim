# 기본 도형 (2): 주석 점, 고리 부채꼴, 자유 곡선

[기본 도형 (1)](01-Basic-Shapes.md)의 원호와 원 계열에서 이어집니다. 이 페이지는 세 가지 객체 그룹을 다룹니다. 강조/라벨 점과 타원, 파이 차트 스타일의 고리 부채꼴과 링, 그리고 손으로 그린 3차 베지에 곡선과 "모서리가 꼭짓점 사이의 원호인" 다각형입니다.

**네이티브** 경로를 거치는 것들:

- `Ellipse` (`Circle` 하위 클래스, 핵심 클래스는 이미 렌더링 검증됨, 2026-10-11);
- `AnnotationDot` / `LabeledDot` (`Dot` 하위 클래스, `arc.py:826/846` → 네이티브 `_send_dot`);
- 고리 부채꼴 계열 `AnnularSector` / `Sector` / `Annulus` (`Arc` / `Circle` 하위 클래스 → 네이티브 `_send_arc`, 전용 `tests/test_arc_fill.py`와 `tests/test_passing_flash_and_fill.py` 포함).

`CubicBezier` / `ArcPolygon` / `ArcPolygonFromArcs`는 직접적인 `VMobject` 자손이며 일반 폴백을 거치지만, 이 페이지의 예제들로 이미 올바르게 렌더링됩니다. 이 페이지의 두 예제 모두 RTM에서 렌더링 및 검증되었습니다.

## 매개변수

### AnnotationDot (`01b-Basic-Shapes-Advanced-dots_ellipse.mp4` 내), LabeledDot (`01b-Basic-Shapes-Advanced-dots_ellipse.mp4` 내), Ellipse

```python
def __init__(self, radius: float = 0.104, stroke_width: float = 5,
             stroke_color: ParsableManimColor = WHITE,
             fill_color: ParsableManimColor = BLUE,
             **kwargs: Any) -> None:  # AnnotationDot

def __init__(self, label: str | SingleStringMathTex | Text | Tex,
             radius: float | None = None, buff: float = 0.1,
             **kwargs: Any) -> None:  # LabeledDot

def __init__(self, width: float = 2, height: float = 1,
             **kwargs: Any) -> None:  # Ellipse
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `radius` | `float` | `0.104` | (`AnnotationDot`) 반지름 — `Dot` 기본값의 1.3배; **어떤 양수든 허용** |
| `stroke_width` | `float` | `5` | (`AnnotationDot`) 획 두께; `0`이면 흰 링 제거 |
| `stroke_color` | `ManimColor` | `WHITE` | (`AnnotationDot`) 획 색상 |
| `fill_color` | `ManimColor` | `BLUE` | (`AnnotationDot`) 채우기 색상; **어떤 색상 문자열 / `ManimColor`든 허용** |
| `label` | `str \| MathTex \| Text \| Tex` | 필수 | (`LabeledDot`) 점 중앙의 라벨; 문자열은 자동으로 `MathTex`로 렌더링됨(수학 이탤릭체), 일반 글꼴을 원하면 `Text` 객체를 직접 전달하세요 |
| `radius` | `float \| None` | `None` | (`LabeledDot`) 반지름; `None`이면 라벨 크기에 맞게 자동 조정 |
| `buff` | `float` | `0.1` | (`LabeledDot`) 라벨과 점 가장자리 사이 간격; `radius=None`이고 자동 조정될 때만 적용 |
| `width` | `float` | `2` | (`Ellipse`) 가로 축 길이 |
| `height` | `float` | `1` | (`Ellipse`) 세로 축 길이 |

> **반환값**: 점 / 타원 객체 (`Dot` 또는 `Circle` 하위 클래스). `AnnotationDot`은 `Dot`과 정확히 "흰 획 + 파란 채우기 + 한 단계 큰 크기"로 다릅니다; `LabeledDot`은 `label`을 점 중앙에 놓고 자동으로 크기를 조정합니다.

#### 예제: 강조 점, 라벨 점, 두 타원

왼쪽부터 먼저 `AnnotationDot`을 기본 `Dot`과 대비시킵니다(어느 것이 "강조 점"인지 한눈에 명확). 중앙에는 라벨에 맞춰 반지름이 조정되는 `LabeledDot` 하나와 수동 `radius`를 가진 `LabeledDot` 하나를 놓습니다. 오른쪽에는 `width` / `height`를 사용해 납작한 타원과 길쭉한 타원 두 개를 그립니다.

```python
from real_time_manim import Scene, AnnotationDot, LabeledDot, Ellipse, Dot, Text, \
    PURPLE, TEAL, YELLOW, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class DotsEllipseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("01b-AnnotationDot / LabeledDot / Ellipse", font_size=30, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— AnnotationDot: 흰 획이 있는 강조 점 (기본 Dot과 대비) ——
        ad = AnnotationDot().move_to([-4.2, 0.6, 0])   # 기본: 파란 채우기, 흰 획 5, 반지름 0.104 (위치 인자 없음, 생성 후 이동)
        d = Dot([-2.7, 0.6, 0])   # 비교용: 기본 작은 흰 점 (반지름 0.08, 획 없음)
        l1 = Text("AnnotationDot vs Dot", font_size=22, color=GREY_B)
        l1.move_to([-3.45, -0.15, 0])   # 라벨을 두 점 아래 중앙에 배치
        win.play(FadeIn(ad), FadeIn(d), run_time=0.5)   # 두 점 함께 페이드 인
        win.play(FadeIn(l1), run_time=0.3)   # 라벨 페이드 인

        # —— LabeledDot: 중앙에 라벨이 있는 점 (문자열은 자동으로 MathTex로 렌더링) ——
        ld1 = LabeledDot("x").shift([0, 0.7, 0])   # 반지름이 라벨에 맞게 조정
        ld2 = LabeledDot("42", radius=0.55).shift(DOWN * 1.15)   # 수동 반지름
        l2 = Text("LabeledDot(label, radius)", font_size=22, color=GREY_B)
        l2.move_to([0, -2.35, 0])   # 라벨을 두 라벨 점 아래에 배치
        win.play(FadeIn(ld1), run_time=0.5)   # 적응형 반지름 라벨 점
        win.play(FadeIn(ld2), run_time=0.5)   # 수동 반지름 라벨 점
        win.play(FadeIn(l2), run_time=0.3)   # 라벨 페이드 인

        # —— Ellipse: width / height, 두 축 길이 ——
        e1 = Ellipse(width=4.2, height=1.6, color=PURPLE).shift([4.3, 0.9, 0])   # 납작한 타원
        e2 = Ellipse(width=1.6, height=3.0, color=TEAL).shift([4.3, -1.4, 0])   # 길쭉한 타원
        l3 = Text("Ellipse(width=, height=)", font_size=22, color=GREY_B)
        l3.move_to([4.3, -3.4, 0])   # 라벨을 두 타원 아래에 배치
        win.play(Create(e1), run_time=0.6)   # 납작한 타원 그리기
        win.play(Create(e2), run_time=0.6)   # 길쭉한 타원 그리기
        win.play(FadeIn(l3), run_time=0.3)   # 라벨 페이드 인
        win.play(Wait(0.6))   # 0.6초 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 프레임이 왼쪽에서 오른쪽으로 세 블록으로 나뉩니다.

- 왼쪽에는 파란 점과 흰 점이 나란히 있습니다: `AnnotationDot`은 파란 채우기와 흰 획이 있고 옆의 기본 `Dot`보다 한 단계 크므로 어느 것이 "강조 점"인지 즉시 명확합니다.
- 중앙에는 라벨 적응형 반지름을 가진 `LabeledDot("x")`가 먼저 나타나고, 그 다음 수동 `radius=0.55`인 `LabeledDot("42")`가 나타납니다.
- 오른쪽에는 "납작한" 타원과 "길쭉한" 타원이 차례로 그려져 `width` / `height`가 어느 축을 늘리는지 직접 보여줍니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-dots_ellipse.mp4" controls width="560"></video>

> 참고:
>
> - `LabeledDot`의 문자열 라벨은 `MathTex`(수학 이탤릭체)를 거칩니다; 일반 글꼴(예: 본문 텍스트)을 사용하려면 `Text("label")` 객체를 직접 전달하세요.
> - `AnnotationDot` 생성자는 **위치 인자가 없습니다** — 첫 번째 위치 인자는 `radius`입니다. 좌표를 `AnnotationDot([-4.2, 0.6, 0])`처럼 쓰면 반지름으로 취급되어 원점에 거대하고 이상한 원을 그립니다(이 페이지의 예제가 테스트 중 겪은 문제). 대신 `.move_to(...)` / `.shift(...)`로 이동하세요.
> - `AnnotationDot`의 기본 파란 채우기는 다른 파란빛 도형과 충돌할 수 있으므로, 그림에 이미 지배적인 색상이 있으면 `fill_color=`를 변경하세요.

### AnnularSector / Sector / Annulus (네이티브 `_send_arc`, `01b-Basic-Shapes-Advanced-sectors.mp4` 내), CubicBezier / ArcPolygon / ArcPolygonFromArcs (일반 폴백, 같은 비디오 내)

```python
def __init__(self, inner_radius: float = 1, outer_radius: float = 2,
             angle: float = TAU / 4, start_angle: float = 0,
             fill_opacity: float = 1, stroke_width: float = 0,
             color: ParsableManimColor = WHITE,
             **kwargs: Any) -> None:  # AnnularSector

def __init__(self, radius: float = 1, **kwargs: Any) -> None:  # Sector

def __init__(self, start_anchor: Point3DLike, start_handle: Point3DLike,
             end_handle: Point3DLike, end_anchor: Point3DLike,
             **kwargs: Any) -> None:  # CubicBezier

def __init__(self, *vertices: Point3DLike, angle: float = TAU / 4,
             radius: float | None = None, arc_config: list[dict] | None = None,
             **kwargs: Any) -> None:  # ArcPolygon

def __init__(self, *arcs: Arc | ArcBetweenPoints, **kwargs: Any) -> None:  # ArcPolygonFromArcs
```

고리 부채꼴 계열 (`Sector`와 `Annulus`는 모두 `AnnularSector`과 다음 매개변수를 공유합니다):

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `inner_radius` | `float` | `1` | 내부 반지름; `Sector`에는 이런 매개변수가 없습니다 (`inner_radius=0`인 특수 경우이며 `radius`만 받음) |
| `outer_radius` | `float` | `2` | 외부 반지름 (`Annulus`도 동일); **내부 반지름보다 큰 양수 허용** |
| `radius` | `float` | `1` | (`Sector`) 부채꼴 반지름 |
| `angle` | `float` | `TAU/4` (90°) | 휩쓸 각도(라디안); 음수면 방향 반전 |
| `start_angle` | `float` | `0` | 시작 각도(라디안) |
| `fill_opacity` | `float` | `1` | 채우기 불투명도; 기본적으로 평평한 단색 |
| `stroke_width` | `float` | `0` | 획 두께; 기본적으로 **획 없음**; 외곽선을 원하면 직접 설정하세요 |
| `color` | `ManimColor` | `WHITE` | 색상 (기본 흰색; 차트 씬에서는 변경하세요) |
| `mark_paths_closed` | `bool` | `False` | (`Annulus`) 경로 닫힘 플래그, **변경하지 마세요** |

손으로 그린 곡선과 원호 다각형:

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start_anchor` / `end_anchor` | `Point3DLike` | 필수 | (`CubicBezier`) 곡선의 시작 / 끝 (앵커는 곡선 위에 있음) |
| `start_handle` / `end_handle` | `Point3DLike` | 필수 | (`CubicBezier`) 시작 / 끝의 제어 핸들 (이 점들은 곡선 위에 있지 않고 곡선을 "당기는" 역할) |
| `*vertices` | `Point3DLike...` | 필수 | (`ArcPolygon`) 꼭짓점 좌표 — **매개변수당 한 그룹? 아니요 — 각 위치 인자가 하나의 꼭짓점** |
| `angle` | `float` | `TAU/4` | (`ArcPolygon`) 모든 모서리가 공유하는 굽힘 각도(라디안) |
| `radius` | `float \| None` | `None` | (`ArcPolygon`) 고정 반지름으로 굽힘; `angle`이 주어지면 무시됨 |
| `arc_config` | `list[dict] \| None` | `None` | (`ArcPolygon`) 모서리별 사용자 지정 굽힘 (각 모서리에 `{"radius":..., "arc_center":...}` 딕셔너리 하나); 이와 `angle` 중 하나 선택 |
| `*arcs` | `Arc \| ArcBetweenPoints...` | 필수 | (`ArcPolygonFromArcs`) 이미 그려진 원호들, **끝과 끝이 정확히 이어져야 함** (이전 `end` == 다음 `start`) |

> **반환값**: 채워진 블록 / 곡선 객체. `Sector` ≡ `AnnularSector(inner_radius=0)`; `CubicBezier`는 `VMobject`를 상속하며 끝점은 `get_start()` / `get_end()`로 읽을 수 있습니다.

#### 예제: 3조각 고리 부채꼴 계열, 베지에 곡선, 원호 모서리 다각형

위쪽 행에는 왼쪽부터 오른쪽으로 세 개의 채워진 도형이 있습니다: 내부와 외부 반지름을 조절할 수 있는 `AnnularSector`, 파이 차트 `Sector`, 도넛 `Annulus`; 아래쪽 행에는 세 개의 "선"이 있습니다: 네 점에서 당겨진 S자형 `CubicBezier`, 세 꼭짓점이 `PI/6`만큼 굽은 모서리로 이어진 `ArcPolygon`, 그리고 끝과 끝이 이어진 두 원호로 만든 `ArcPolygonFromArcs`.

```python
from real_time_manim import Scene, AnnularSector, Sector, Annulus, CubicBezier, \
    ArcPolygon, ArcPolygonFromArcs, ArcBetweenPoints, Text, \
    ORANGE, RED, GREEN, BLUE, TEAL, PURPLE, YELLOW, GREY_B, \
    UP, DOWN, LEFT, RIGHT, PI, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SectorsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # manim 씬 "self"를 RTM 창 "win"에 바인딩
        title = Text("01b-AnnularSector / Sector / Annulus / Bezier / ArcPolygon",
                     font_size=24, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— 첫 번째 행: 채워진 "고리 부채꼴 / 링" 블록 세 개 ——
        asec = AnnularSector(inner_radius=0.5, outer_radius=1.2, angle=2.0,
                             start_angle=PI / 2, color=ORANGE).shift(LEFT * 4.4 + UP * 0.9)   # 고리 부채꼴
        cap1 = Text("AnnularSector", font_size=20, color=GREY_B).next_to(asec, DOWN, buff=0.3)
        win.play(Create(asec), FadeIn(cap1), run_time=0.6)   # 고리 부채꼴 그리기

        sec = Sector(radius=0.95, angle=TAU / 3, color=RED).shift(UP * 0.9)   # 단색 부채꼴 (파이 차트 한 조각)
        cap2 = Text("Sector", font_size=20, color=GREY_B).next_to(sec, DOWN, buff=0.3)
        win.play(Create(sec), FadeIn(cap2), run_time=0.6)   # 단색 부채꼴 그리기

        ann = Annulus(inner_radius=0.4, outer_radius=1.0, color=GREEN).shift(RIGHT * 4.4 + UP * 0.9)   # 링 (도넛)
        cap3 = Text("Annulus", font_size=20, color=GREY_B).next_to(ann, DOWN, buff=0.3)
        win.play(Create(ann), FadeIn(cap3), run_time=0.6)   # 링 그리기

        # —— 두 번째 행: 손으로 그린 베지에, 꼭짓점 사이가 원호인 다각형 ——
        cb = CubicBezier([-6.2, -2.6, 0], [-4.9, -0.9, 0], [-3.9, -3.5, 0], [-2.7, -1.8, 0],
                         color=PURPLE, stroke_width=6)   # 앵커 두 개 + 제어 핸들 두 개
        cap4 = Text("CubicBezier(4 pts)", font_size=20, color=GREY_B).move_to([-4.45, -3.7, 0])
        win.play(Create(cb), FadeIn(cap4), run_time=0.6)   # S자형 베지에 곡선 그리기

        ap = ArcPolygon([-1.7, -2.9, 0], [0, -1.5, 0], [1.7, -2.9, 0],
                        angle=PI / 6, color=BLUE, stroke_width=6)   # 세 꼭짓점, 모서리가 원호로 이어짐
        cap5 = Text("ArcPolygon(angle=PI/6)", font_size=20, color=GREY_B).move_to([0, -3.7, 0])
        win.play(Create(ap), FadeIn(cap5), run_time=0.6)   # 원호 모서리 삼각형 그리기

        a1 = ArcBetweenPoints([2.7, -2.9, 0], [4.4, -1.6, 0], angle=-PI / 3, color=TEAL)   # 첫 번째 원호, 위로 아치
        a2 = ArcBetweenPoints([4.4, -1.6, 0], [6.1, -2.9, 0], angle=PI / 3, color=TEAL)   # 두 번째 원호, 아래로 내려감
        apa = ArcPolygonFromArcs(a1, a2)   # 두 원호를 끝과 끝으로 이어 하나의 객체로
        cap6 = Text("ArcPolygonFromArcs", font_size=20, color=GREY_B).move_to([4.4, -3.7, 0])
        win.play(Create(a1), run_time=0.4)   # 첫 번째 원호 그리기
        win.play(Create(a2), run_time=0.4)   # 그 다음 두 번째
        win.play(FadeIn(cap6), run_time=0.3)   # 라벨 페이드 인
        win.play(Wait(0.6))   # 0.6초 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 위쪽 행은 채워진 도형 세 개를 차례로 그리며 각각 작은 캡션을 붙입니다.

- 주황색 고리 부채꼴: `inner_radius=0.5`가 중앙을 비웁니다.
- 빨간 파이 차트 조각: `Sector`, 중앙까지 완전히 채워짐.
- 초록 링: 내부 반지름 0.4, 외부 반지름 1.0의 도넛.

아래쪽 행은 세 개의 "선"을 차례로 그립니다: 먼저 네 점에서 당겨진 보라색 S자형 3차 베지에, 그 다음 "세 꼭짓점의 모서리가 `angle=PI/6`만큼 굽은" 원호 모서리 삼각형, 마지막으로 두 개의 `ArcBetweenPoints`(하나는 위로 아치, 하나는 아래로 내려감)를 `ArcPolygonFromArcs`로 이어 하나의 연속 객체로 만듭니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01b-Basic-Shapes-Advanced-sectors.mp4" controls width="560"></video>

> 참고:
>
> - `Sector`는 "중앙까지 완전히 잘린" 부채꼴입니다; 링의 중앙을 비우려면 `AnnularSector`를 사용해야 합니다; 고리 부채꼴 계열은 기본적으로 `fill_opacity=1, stroke_width=0` (평평한 색, 선 없음)이므로 와이어프레임 느낌을 원하면 직접 `stroke_width=2`를 추가하세요.
> - `ArcPolygonFromArcs`는 인접한 원호들이 **정확히 끝과 끝으로 이어져야** 합니다(첫 번째 원호의 `end`가 두 번째의 `start`와 같은 지점); 조금이라도 어긋나면 틈이 생깁니다.
> - `CubicBezier`의 네 위치 인자 순서는 "시작 앵커 → 시작 핸들 → 끝 핸들 → 끝 앵커"입니다; 앵커와 핸들을 바꾸지 마세요 — 바꾸면 곡선이 예상 범위 밖으로 날아갑니다.
> - 각 `ArcPolygon` 모서리의 오목함은 **꼭짓점을 쓰는 순서와 `angle`의 부호**에 의해 결정됩니다: 이 예제는 점을 "위 → 왼쪽 → 오른쪽"으로 쓰고 안쪽으로 오목한 원호 모서리(세 뾰족한 별 모양)를 얻습니다; 꼭짓점 순서나 `angle` 부호를 바꾸면 오목함이 반전됩니다.

---

관련: [기본 도형](01-Basic-Shapes.md) · [선과 화살표](02-Lines-and-Arrows.md) · [다각형과 별](03-Polygons-and-Stars.md) · [직사각형과 특수 다각형](03b-Rectangles-and-Special-Polygons.md)