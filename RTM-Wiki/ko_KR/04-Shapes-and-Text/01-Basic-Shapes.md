# 기본 도형 (1): 호, 원, 점들

이 섹션에서는 기하학에서 가장 기본적인 도형 묶음인 호 계열(`Arc` / `ArcBetweenPoints` / `TangentialArc`), 두 점 사이의 곡선 화살표, 원과 채워진 점을 다룹니다.

이 클래스들은 모두 `mobject/geometry/arc.py`에 정의되어 있으며, 상속 체인은 `Arc → TipableVMobject → VMobject`입니다. 따라서 기본적으로 화살표 팁을 붙일 수 있고([화살표 팁](02b-Arrow-Tips.md) 참조), 채우기와 획 스타일도 적용할 수 있습니다([VMobject 스타일](07-VMobject-Styles.md) 참조).

이 페이지의 세 예제 모두 RTM에서 렌더링되고 검증되었습니다.

## 매개변수

### Arc, ArcBetweenPoints (예제 `01-Basic-Shapes-arc.mp4`), TangentialArc (예제 `01-Basic-Shapes-arc.mp4`)

```python
def __init__(self, radius: float | None = 1.0, start_angle: float = 0,
             angle: float = TAU / 4, num_components: int = 9,
             arc_center: Point3DLike = ORIGIN, **kwargs: Any) -> None:  # Arc

def __init__(self, start: Point3DLike, end: Point3DLike,
             angle: float = TAU / 4, radius: float | None = None,
             **kwargs: Any) -> None:  # ArcBetweenPoints

def __init__(self, line1: Line, line2: Line, radius: float,
             corner: Any = (1, 1), **kwargs: Any) -> None:  # TangentialArc
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `1.0` (`Arc`) | 호의 반지름, 양수; `ArcBetweenPoints`에서는 기본적으로 `None`이 됩니다 (`angle`에서 파생됨) |
| `start_angle` | `float` | `0` | (`Arc`) 시작 각도(라디안): 0은 오른쪽 방향, 반시계 방향이 양수 |
| `angle` | `float` | `TAU/4` (90°) | 스윕 각도(라디안): 음수는 시계 방향; `ArcBetweenPoints` / `TangentialArc`에서는 굽는 방향과 크기를 제어하는 데 사용됨 |
| `num_components` | `int` | `9` | (`Arc`) 호의 세그먼트 수, 클수록 부드러움; **변경하지 마세요**, 기본값이 이미 충분합니다 |
| `arc_center` | `Point3DLike` | `ORIGIN` | (`Arc`) 중심 좌표 |
| `start` / `end` | `Point3DLike` | 필수 | (`ArcBetweenPoints`) 호의 양 끝점 좌표 |
| `line1` / `line2` | `Line` | 필수 | (`TangentialArc`) 교차에 참여하는 두 **선 객체** (교차점은 호 중심을 정하기 위해 내부적으로 계산됨), 방향 벡터가 아님 |
| `radius` | `float` | 필수 | (`TangentialArc`) 모서리 호 반지름, **기본값 없음, 반드시 전달해야 함** |
| `corner` | `tuple[int,int]` | `(1, 1)` | (`TangentialArc`) `(±1, ±1)` 중 하나를 선택하여 교차점의 네 사분면 중 한 모서리를 고름 |

> **반환값**: 호 객체(`Arc`의 하위 클래스). 자주 쓰는 읽기 전용 메서드: `get_start()` / `get_end()` / `get_center()` (`Arc`), `get_arc_angle()` (실제 스윕 각도).

#### 예제: 세 개의 호를 나란히

하나의 비디오에 세 가지 호 클래스를 그립니다:

- `Arc`는 `arc_center`를 사용하여 중심을 직접 고정하고, 위쪽 반원을 그리며, 중심 위치에 점을 찍습니다.
- `ArcBetweenPoints`는 양수/음수 `angle` 값 쌍을 사용하여 "어느 쪽으로 굽는지"를 보여줍니다.
- `TangentialArc`는 먼저 두 개의 교차하는 점선을 그린 다음, 교차점에 모서리 호를 만듭니다.

```python
from real_time_manim import Scene, Arc, ArcBetweenPoints, TangentialArc, DashedLine, \
    Dot, Text, BLUE, GREEN, ORANGE, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArcDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-Arc family", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— Arc: 반지름 / 시작 각도 / 각도 / 호 중심 ——
        arc = Arc(radius=1.2, start_angle=0, angle=PI, color=BLUE, stroke_width=8,
                  arc_center=[-4.6, -1.0, 0])   # 반지름 1.2, 오른쪽 직선에서 반시계 방향으로 180° 스윕
        cdot = Dot([-4.6, -1.0, 0], radius=0.06, color=YELLOW)   # 중심 점 = arc_center
        l1 = Text("Arc(angle=PI)", font_size=24, color=GREY_B)   # 호 라벨
        l1.next_to(arc, DOWN, buff=0.3)   # 호 바로 아래에 배치
        win.play(Create(arc), FadeIn(cdot), run_time=0.8)   # 호를 그리고 중심에 점 찍기
        win.play(FadeIn(l1), run_time=0.3)   # 라벨 페이드 인

        # —— ArcBetweenPoints: angle이 굽는 방향과 크기를 제어 ——
        ab1 = ArcBetweenPoints([-1.7, -0.3, 0], [1.7, -0.3, 0], angle=PI / 2,
                               color=GREEN, stroke_width=8)   # 양수 각도(반시계): 계곡 모양으로 아래로 처짐
        ab2 = ArcBetweenPoints([-1.7, -2.1, 0], [1.7, -2.1, 0], angle=-PI / 2,
                               color=ORANGE, stroke_width=8)   # 음수 각도(시계): 언덕 모양으로 위로 솟음
        lu = Text("angle=+PI/2", font_size=24, color=GREY_B).next_to(ab1, UP, buff=0.15)
        ld = Text("angle=-PI/2", font_size=24, color=GREY_B).next_to(ab2, DOWN, buff=0.15)
        win.play(Create(ab1), FadeIn(lu), run_time=0.7)   # 양수 각도 호 + 위쪽 라벨
        win.play(Create(ab2), FadeIn(ld), run_time=0.7)   # 음수 각도 호 + 아래쪽 라벨

        # —— TangentialArc: 두 교차 선에 대한 모서리 호 (corner가 사분면 선택) ——
        ln1 = DashedLine([3.1, -1.0, 0], [6.1, -1.0, 0], color=GREY_B)   # 교차에 참여하는 수평선
        ln2 = DashedLine([4.6, -2.7, 0], [4.6, 0.7, 0], color=GREY_B)   # 교차에 참여하는 수직선
        ta = TangentialArc(ln1, ln2, radius=0.9, corner=(1, 1), color=TEAL)   # 교차점의 모서리 호
        lt = Text("TangentialArc(corner=(1,1))", font_size=22, color=GREY_B)
        lt.next_to(ln1, DOWN, buff=0.25)   # 수평 점선 아래에 배치하여 보조선과 겹치지 않게 함
        win.play(Create(ln1), Create(ln2), run_time=0.6)   # 먼저 두 보조선을 그림
        win.play(Create(ta), FadeIn(lt), run_time=0.7)   # 그 다음 모서리 호 + 라벨
        win.play(Wait(0.6))   # 0.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 프레임에 세 종류의 호를 차례로 그립니다.

- 왼쪽에서 `Arc`는 중심 `arc_center=[-4.6, -1.0, 0]`, 반지름 1.2, 스윕 `PI`를 부여하여 위쪽 반원을 그리고 중심을 노란색 점으로 표시합니다.
- 가운데에서 한 쌍의 `ArcBetweenPoints`가 끝점을 공유하면서 하나는 `angle`이 양수이고 다른 하나는 음수입니다: 양수 각도는 시작점에서 반시계 방향으로 진행하여 양쪽 끝은 높고 중간은 낮은 "계곡"을 만들고, 음수 각도는 시계 방향으로 진행하여 중간은 높고 양쪽 끝은 낮은 "언덕"을 만듭니다.
- 오른쪽에서 먼저 교차하는 회색 점선 두 개를 그린 후, `TangentialArc`가 교차점에 반지름 0.9의 모서리 호를 만듭니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-arc.mp4" controls width="560"></video>

> 참고:
>
> - `TangentialArc`는 두 개의 **`Line` 객체**를 받습니다 (호 중심을 정하기 위해 교차점을 내부적으로 계산함); 방향 벡터를 전달하지 마세요. `radius`는 기본값이 없어서 잊으면 즉시 `TypeError`가 발생합니다.
> - `Arc`를 다른 곳에 그리려면 그린 후 `shift`하는 것보다 `arc_center=`를 사용하는 것이 더 직관적입니다.
> - `ArcBetweenPoints`의 굽힘 규칙: 두 끝점이 같은 높이에 있고 왼쪽에서 오른쪽으로 볼 때, 양수 `angle`은 반시계 방향으로 진행하여 "아래로 처진 계곡"을 만들고, 음수 `angle`은 시계 방향으로 진행하여 "위로 솟은 언덕"을 만듭니다.

### CurvedArrow (예제 `01-Basic-Shapes-curved.mp4`), CurvedDoubleArrow (예제 `01-Basic-Shapes-curved.mp4`)

```python
def __init__(self, start_point: Point3DLike, end_point: Point3DLike,
             **kwargs: Any) -> None:  # CurvedArrow / CurvedDoubleArrow
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `start_point` / `end_point` | `Point3DLike` | 필수 | 곡선 화살표의 시작 / 끝 |
| `angle` | `float` | `TAU/4` | (`ArcBetweenPoints`에서 상속됨) 굽힘 각도: 양수 = 반시계 방향 아치, 음수 = 반대 방향으로 굽음 |
| `radius` | `float \| None` | `None` | (상속됨) 명시적 반지름; `None`이면 `angle`에서 파생됨 |
| `**kwargs` | — | — | 나머지 모든 것은 호와 팁에 전달됩니다: `color`, `stroke_width`, …; 팁 모양을 바꾸려면 [화살표 팁](02b-Arrow-Tips.md) 참조 |

> **반환값**: 화살표 팁이 있는 호 객체. `CurvedDoubleArrow`는 양쪽 끝에 팁이 있고 그 외에는 `CurvedArrow`와 완전히 동일합니다.

#### 예제: 단일 머리와 이중 머리 곡선 화살표

세 개의 곡선 화살표를 나란히: 기본 굽힘(양수 `angle`, 아래로 처진 계곡), 음수 `angle`로 반대 방향으로 굽은 것(위로 솟은 언덕), 그리고 양쪽 끝에 팁이 있는 `CurvedDoubleArrow`.

```python
from real_time_manim import Scene, CurvedArrow, CurvedDoubleArrow, Text, \
    BLUE, RED, GREEN, YELLOW, GREY_B, UP, TAU, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CurvedArrowDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-CurvedArrow / CurvedDoubleArrow", font_size=32, color=YELLOW)
        title.to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        ca1 = CurvedArrow([-3.2, 1.4, 0], [3.2, 1.4, 0], color=BLUE, stroke_width=6)   # 기본 angle=TAU/4: 아래로 처진 계곡
        l1 = Text("CurvedArrow (default angle)", font_size=24, color=GREY_B)
        l1.next_to(ca1, UP, buff=0.1)   # 화살표 위에 라벨 배치
        win.play(Create(ca1), FadeIn(l1), run_time=0.8)   # 기본 굽힘 곡선 화살표 그리기

        ca2 = CurvedArrow([-3.2, -0.4, 0], [3.2, -0.4, 0], angle=-TAU / 4,
                          color=GREEN, stroke_width=6)   # 음수 각도: 굽힘이 반전됨 (위로 솟은 언덕)
        l2 = Text("CurvedArrow(angle=-TAU/4)", font_size=24, color=GREY_B)
        l2.next_to(ca2, DOWN, buff=0.15)   # 아래에 라벨 배치 (곡선은 중간이 높고 끝이 낮음)
        win.play(Create(ca2), FadeIn(l2), run_time=0.8)   # 반대 방향 굽힘 곡선 화살표 그리기

        cda = CurvedDoubleArrow([-3.2, -2.3, 0], [3.2, -2.3, 0], color=RED, stroke_width=6)   # 양쪽 끝에 팁
        l3 = Text("CurvedDoubleArrow", font_size=24, color=GREY_B)
        l3.next_to(cda, UP, buff=0.2)   # 계곡 안쪽(오목한 쪽)에 라벨 배치, 화면에 유지되도록
        win.play(Create(cda), FadeIn(l3), run_time=0.8)   # 이중 머리 곡선 화살표 그리기
        win.play(Wait(0.6))   # 0.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 세 개의 곡선 화살표가 위에서 아래로 배치됩니다.

- 첫 번째는 기본값(`angle=TAU/4`, 반시계 방향 진행)을 사용하여 두 끝점 사이에서 아래로 처진 "계곡"을 만듭니다.
- 두 번째는 `angle=-TAU/4`를 전달합니다: 같은 끝점이지만 굽힘이 반전되어 위로 솟은 "언덕"을 만듭니다.
- 세 번째인 `CurvedDoubleArrow`는 첫 번째와 같은 모양이지만 각 끝에 추가 화살표 팁이 있어 "양방향 관계"를 의미합니다; 라벨은 계곡의 오목한 쪽에 위치합니다.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-curved.mp4" controls width="560"></video>

> 참고: 직선 화살표는 `Arrow`를 사용하세요 ([선과 화살표](02-Lines-and-Arrows.md) 참조); `CurvedArrow`는 "곡률이 있는" 버전이며, 굽힘은 오직 `angle`의 부호와 크기에 의해 결정됩니다. 굽힘을 더 뚜렷하게 하려면 `angle`을 키우거나(예: `PI`), `radius`를 직접 전달하세요.

### Circle, Dot

```python
def __init__(self, radius: float | None = None,
             color: ParsableManimColor = RED, **kwargs: Any) -> None:  # Circle

def __init__(self, point: Point3DLike = ORIGIN, radius: float = 0.08,
             stroke_width: float = 0, fill_opacity: float = 1.0,
             color: ParsableManimColor = WHITE, **kwargs: Any) -> None:  # Dot
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `radius` | `float \| None` | `None` (`1.0`으로 처리됨) | (`Circle`) 반지름; 양수 |
| `color` | `ManimColor` | `RED` | (`Circle`) 획 색상 — 기본이 **빨간색**이고 기본적으로 **채우기 없음**임에 유의 |
| `point` | `Point3DLike` | `ORIGIN` | (`Dot`) 점의 중심 |
| `radius` | `float` | `0.08` | (`Dot`) 반지름; 주석에는 `0.12` ~ `0.2`가 일반적 |
| `stroke_width` | `float` | `0` | (`Dot`) 획 두께; 기본적으로 획 없음 |
| `fill_opacity` | `float` | `1.0` | (`Dot`) 채우기 불투명도; `<1`은 반투명 점 |
| `color` | `ManimColor` | `WHITE` | (`Dot`) 채우기 색상 |

> **반환값**: 원/점 객체. 자주 쓰는 `Circle` 메서드: `surround(mobject)` (어떤 객체를 둘러쌀 때까지 크기 조정), `point_at_angle(angle)` (원 위의 점 가져오기), `Circle.from_three_points(p1, p2, p3)` (세 점을 지나는 원).

#### 예제: 원에서 `surround`와 점 선택, 기본 빨간 원, 세 개의 점

왼쪽에서 작은 원이 `animate.surround()`로 사각형을 감싸고, 노란 점이 원 위 45°에 고정됩니다; 가운데에는 기본 `Circle()`이 "기본 반지름 1, 빨간 획"을 보여줍니다; 오른쪽에는 세 개의 `Dot`이 기본 스타일, 크기 조정/색상 변경된 것, 반투명한 것을 보여줍니다.

```python
from real_time_manim import Scene, Circle, Dot, Square, Text, GREEN, BLUE, \
    YELLOW, ORANGE, TEAL, GREY_B, UP, DOWN, LEFT, RIGHT, DEGREES, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class CircleDotDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01-Circle / Dot", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기

        # —— Circle.surround(): 어떤 객체를 둘러쌀 때까지 원을 확대 ——
        sq = Square(side_length=1.3, color=GREEN, fill_opacity=0.4).shift(LEFT * 4.2)   # 둘러싸일 사각형
        cir = Circle(radius=0.55, color=BLUE, stroke_width=7).shift(LEFT * 4.2 + UP * 1.7)   # 처음에는 둘러싸지 않는 원
        l1 = Text("Circle.surround()", font_size=24, color=GREY_B)
        l1.next_to(sq, DOWN, buff=0.5)   # 사각형 아래에 라벨 배치
        self.add(sq)   # 사각형을 씬에 정적으로 먼저 추가
        win.play(FadeIn(cir), run_time=0.5)   # 먼저 아무것도 둘러싸지 않는 작은 원 보기
        win.play(cir.animate.surround(sq), run_time=0.8)   # 원이 이동하며 사각형을 꼭 둘러쌀 때까지 확대 (1.2배 여백)
        win.play(FadeIn(l1), run_time=0.3)   # 라벨 페이드 인
        pdot = Dot(cir.point_at_angle(45 * DEGREES), radius=0.07, color=YELLOW)   # 원 위 45° 지점 가져오기
        win.play(FadeIn(pdot), run_time=0.3)   # 그 지점에 점 찍기

        # —— Circle 기본값: radius=None은 1, color=RED ——
        red_c = Circle().shift(RIGHT * 3.0)   # 기본: 반지름 1, 빨간 획
        l2 = Text("Circle() default: r=1, RED", font_size=24, color=GREY_B)
        l2.next_to(red_c, DOWN, buff=0.35)   # 빨간 원 아래에 라벨 배치
        win.play(Create(red_c), FadeIn(l2), run_time=0.7)   # 기본 빨간 원 그리기

        # —— Dot: point / radius / color / fill_opacity ——
        d1 = Dot(point=[0.6, -2.5, 0])   # 기본: 반지름 0.08, 흰색 채우기
        d2 = Dot(point=[2.2, -2.5, 0], radius=0.2, color=ORANGE)   # 더 큰 주황색 점
        d3 = Dot(point=[3.8, -2.5, 0], radius=0.12, color=TEAL, fill_opacity=0.5)   # 반투명 청록색 점
        l3 = Text("Dot(radius=...)", font_size=24, color=GREY_B)
        l3.next_to(d2, DOWN, buff=0.4)   # 가운데 점 아래에 라벨 배치 (빨간 원 라벨과 겹치지 않게)
        win.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), run_time=0.5)   # 세 점을 함께 페이드 인
        win.play(FadeIn(l3), run_time=0.3)   # 라벨 페이드 인
        win.play(Wait(0.6))   # 0.6초 일시 정지
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 프레임이 왼쪽에서 오른쪽으로 세 블록으로 나뉩니다.

- 왼쪽에서 사각형이 먼저 들어오고, "아무것도 둘러싸지 않는" 작은 원이 위에서 나타납니다. 그런 다음 `surround()`가 원을 이동 및 확대하여 사각형을 꼭 둘러쌀 때까지(기본 1.2배 여백 유지) 조정합니다; `point_at_angle(45°)`가 원주 위의 점을 노란색으로 표시합니다.
- 가운데의 `Circle()`은 인자를 전혀 전달하지 않아 "반지름 1, 빨간 획, 채우기 없음"의 기본 모습을 보여줍니다.
- 오른쪽에서는 세 개의 점이 왼쪽에서 오른쪽으로: 기본 흰색 점, 더 크고 색이 바뀐 주황색 점, 반투명 청록색 점.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/01-Basic-Shapes-circle_dot.mp4" controls width="560"></video>

> 참고:
>
> - `Circle`은 기본적으로 **채우기가 없고** 획만 있습니다; 채워진 원을 만들려면 직접 `.set_fill(colour, opacity)`를 호출하세요.
> - `Circle`의 기본 색상은 **빨간색**이므로 "기본이 흰색"이라고 착각하지 마세요.
> - `Dot`의 기본 반지름은 0.08로 1080p 프레임에서 매우 작습니다; 끝점이나 노드 주석에는 `radius=0.12`부터 시작하세요.

---

관련: [고급 기본 도형](01b-Basic-Shapes-Advanced.md) · [선과 화살표](02-Lines-and-Arrows.md) · [다각형과 별](03-Polygons-and-Stars.md) · [VMobject 스타일](07-VMobject-Styles.md)