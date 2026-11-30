# 방향과 수학 상수

상수는 `constants.py`에 있으며 `from manim import ...`으로 모두 사용할 수 있습니다; 아래 표는 내보내진 64개의 이름을 모두 다룹니다. 방향 상수는 `numpy.ndarray`이므로 직접 더하거나 스칼라로 곱할 수 있습니다 (`2 * UP + 3 * RIGHT`).

RTM은 manim의 constants 모듈을 직접 재사용하며, 값은 업스트림과 비트 단위로 동일합니다.

두 예제 — 방향 구성과 원 분할 — 모두 RTM에서 렌더링되었습니다. 크기, 품질, 글꼴 두께와 같은 순수 값 상수는 독립적인 시각적 표현이 없어 페이지 후반부의 표에 모아두었습니다.

## 방향 및 축 벡터 (14)

| 상수 | 값 | 의미 |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | 원점 |
| `UP` | `[0, 1, 0]` | +Y 방향 1단위 |
| `DOWN` | `[0, -1, 0]` | -Y 방향 1단위 |
| `RIGHT` | `[1, 0, 0]` | +X 방향 1단위 |
| `LEFT` | `[-1, 0, 0]` | -X 방향 1단위 |
| `IN` | `[0, 0, -1]` | -Z 방향 1단위 (**화면 안쪽으로**) |
| `OUT` | `[0, 0, 1]` | +Z 방향 1단위 (**화면 바깥쪽으로**, 3D 기본 축) |
| `X_AXIS` | `[1, 0, 0]` | X 기저 벡터 |
| `Y_AXIS` | `[0, 1, 0]` | Y 기저 벡터 |
| `Z_AXIS` | `[0, 0, 1]` | Z 기저 벡터 |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | 왼쪽 위 대각선 |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | 오른쪽 위 대각선 |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | 왼쪽 아래 대각선 |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | 오른쪽 아래 대각선 |

#### 예제: 8개의 방향과 대각선 구성

원점을 점으로 표시합니다. 네 개의 기본 방향 화살표를 오른쪽 → 위 → 왼쪽 → 아래 순서로 차례로 그린 후, 네 개의 대각선 화살표가 한꺼번에 페이드 인됩니다. 하단 설명은 대각선이 어떻게 만들어지는지와 `IN` / `OUT`의 Z축 의미를 설명합니다.

```python
from real_time_manim import Scene, Text, VGroup, Dot, Arrow, BLUE, GREEN, RED, \
    ORANGE, PURPLE, YELLOW, GREY_B, WHITE, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    UL, UR, DL, DR, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   # 원점 ORIGIN
        win.play(FadeIn(origin), run_time=0.3)   # 원점을 먼저 표시
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN, buff=0.2)
        win.play(FadeIn(lab0), run_time=0.25)   # 원점 라벨

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   # 네 개의 기본 방향
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   # 오른쪽 → 위 → 왼쪽 → 아래 순서로 화살표를 차례로 그립니다
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   # 길이 1단위의 방향 화살표
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   # 상수 이름을 화살표 바깥에 씁니다
            win.play(Create(ar), run_time=0.45)   # 화살표를 그립니다
            win.play(FadeIn(lb), run_time=0.2)   # 그 다음 이름을 추가합니다

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   # 네 개의 대각선 방향
        dgrp = VGroup()
        for nm, d in diags:   # 대각선 = 두 기본 방향의 합, 모두 한꺼번에
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=0.5)   # 대각선 화살표 그룹 전체가 페이드 인
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   # 대각선 구성 방법과 Z축에 대한 설명
        win.play(FadeIn(note), run_time=0.35)   # 설명이 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 원점에 "ORIGIN"이라고 표시된 흰색 점을 놓고, 오른쪽 → 위 → 왼쪽 → 아래 순서로 길이가 두 배인 화살표를 하나씩 그립니다. 각 화살표 바깥에는 해당 상수 이름이 같은 색으로 표시됩니다. 네 개의 대각선(`UR` / `UL` / `DL` / `DR`)은 그룹으로 묶여 한꺼번에 페이드 인되고, 하단 설명은 "대각선 = 두 기본 방향의 합"과 `IN` / `OUT`이 Z축을 따라 뻗는다는 것을 설명합니다.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> 참고: 방향 상수는 `numpy.ndarray`이며 `IN` / `OUT` 외에 별칭이 **없습니다** — `IN = [0, 0, -1]`은 화면 안쪽을 가리키고, `OUT = [0, 0, 1]`은 화면 바깥쪽을 가리킵니다; 대각선에는 `UP + RIGHT`라고 직접 쓸 수도 있는데, `UR`은 그냥 미리 만들어진 별칭일 뿐입니다.

## 수학 상수 `PI` / `TAU` / `DEGREES`와 `compass_directions`

| 상수 | 값 | 의미 |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | 원주/반지름 (한 바퀴의 라디안) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | 도→라디안 변환 계수: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)`는 `start_vect`를 `TAU / n`만큼 ` n `번 회전시켜 원 주위에 균등하게 배치된 `n`개의 방향 벡터를 반환합니다 (`dot[0]`이 시작 방향입니다); 나침반, 분할, 등각 화살표 등에 사용합니다.

#### 예제: 원을 8등분하고 세 가지 호 길이 표시

왼쪽 절반은 `compass_directions(8, start_vect=RIGHT)`를 사용하여 보조 원 위에 8개의 균등한 방향 점을 배치합니다 (0번째 점은 시작 방향으로 표시). 오른쪽 절반은 같은 중심에 세 개의 호를 겹쳐 그립니다 — `TAU`(한 바퀴), `PI`(반 바퀴), `45 * DEGREES`(45° 호) — 그리고 아래에 세 값을 나열합니다.

```python
from real_time_manim import Scene, Text, VGroup, Dot, Circle, Arc, BLUE, GREEN, \
    RED, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES, \
    compass_directions, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창을 생성
        win.scene = self   # "self"라는 manim 창을 "win"이라는 RTM 창에 바인딩
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목을 씁니다

        # —— 왼쪽 절반: compass_directions가 start_vect를 n번 회전 ——
        c = [-3.6, -0.4, 0]   # 왼쪽 그림의 중심
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   # 보조 원
        pts = compass_directions(8, start_vect=RIGHT)   # 오른쪽에서 시작하여 TAU/8씩 8번 회전하여 8개 방향 생성
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   # 인덱스 0은 start_vect
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   # 왼쪽 그림 제목
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   # 파란 점이 시작 방향입니다
        win.play(Create(ring), FadeIn(lab_l), run_time=0.5)   # 보조 원과 제목
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=0.5)   # 8개의 균등한 방향 점
        # —— 오른쪽 절반: 세 수학 상수 TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   # 오른쪽 그림의 중심
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   # 한 바퀴 = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   # 반 바퀴 = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   # 45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   # 세 값 줄, 세 호와 같은 색상
        vals.move_to([3.0, -2.4, 0])   # 오른쪽 그림 아래에 배치
        win.play(Create(full), run_time=0.7)   # 먼저 한 바퀴를 그립니다
        win.play(Create(half), run_time=0.45)   # 그 다음 반 바퀴를 겹쳐 그립니다
        win.play(Create(wedge), run_time=0.3)   # 마지막으로 45° 호
        win.play(FadeIn(vals), run_time=0.45)   # 세 값 줄이 페이드 인
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 왼쪽에는 보조 원이 그려지고 `compass_directions(8, start_vect=RIGHT)`가 8개의 균등한 방향 점을 배치합니다. 0번째 점은 일부러 파란색으로 칠해 "시작 방향"임을 보여줍니다.

오른쪽에는 같은 중심에 두께가 다른 세 개의 호가 "한 바퀴 → 반 바퀴 → 45°" 순서로 그려지고, 아래에 세 개의 같은 색 값 줄이 `TAU`, `PI`, `45 * DEGREES`의 실제 크기를 나타냅니다 — 도를 라디안으로 바꾸려면 `DEGREES`를 곱하면 됩니다.

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> 참고:
>
> - `compass_directions`는 **방향 벡터**(길이 1)를 반환합니다; 점을 배치하려면 직접 반지름을 곱해야 합니다 (예제에서는 `1.6 * p + c`); `clockwise=True`는 반대 방향으로 회전합니다.
> - `Arc(angle=...)`는 **라디안**을 받습니다 — `45`가 아니라 `45 * DEGREES`라고 쓰세요.

## 기본 크기, 버퍼 및 타이밍 (19)

| 상수 | 값 | 의미 | 상수 | 값 | 의미 |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | 초기 캔버스 너비 (px, 내부) | `START_Y` | `20` | 초기 캔버스 높이 (px, 내부) |
| `DEFAULT_DOT_RADIUS` | `0.08` | 기본 `Dot` / `Dot3D` 반지름 | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | 더 작은 기본 점 반지름 |
| `DEFAULT_DASH_LENGTH` | `0.05` | `DashedLine` 기본 선분 길이 | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | 기본 화살촉 길이 |
| `SMALL_BUFF` | `0.1` | 가장 작은 간격 단위 | `MED_SMALL_BUFF` | `0.25` | 작은-중간 간격 단위 |
| `MED_LARGE_BUFF` | `0.5` | 중간-큰 간격 단위 | `LARGE_BUFF` | `1` | 큰 간격 단위 |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | mobject→프레임 가장자리 기본 여백 | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | 두 mobject 사이 기본 여백 |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | `apply_points_function` 유형 애니메이션의 기본 지속 시간 (초) | `DEFAULT_WAIT_TIME` | `1.0` | 기본 `self.wait()` 지속 시간 (초) |
| `DEFAULT_POINT_DENSITY_2D` | `25` | 2D 곡선 샘플링 밀도 | `DEFAULT_POINT_DENSITY_1D` | `10` | 1D 곡선 샘플링 밀도 |
| `DEFAULT_STROKE_WIDTH` | `4` | 기본 획 두께 | `DEFAULT_FONT_SIZE` | `48` | 기본 글꼴 크기 |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | 글꼴 포인트 → 스케일 계수 | | | |

## 렌더링 품질, 렌더러 및 기타 (10)

| 상수 | 값/타입 | 의미 | 상수 | 값/타입 | 의미 |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | 품질 테이블: `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, no flag)` | `DEFAULT_QUALITY` | `"high_quality"` | 기본 품질 (`-ql/-qm/-qh`로 재정의) |
| `EPILOG` | `str` | 렌더링 종료 크레딧 텍스트 | `CONTEXT_SETTINGS` | `cloup.Context.settings` | CLI 매개변수 그룹/제약 표시 설정 |
| `SHIFT_VALUE` | `65505` | 키보드 Shift 키코드 (키 바인딩용) | `CTRL_VALUE` | `65507` | 키보드 Ctrl 키코드 |
| `RESAMPLING_ALGORITHMS` | `dict` | 이미지 크기 조정 알고리즘 이름 맵: `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (기본 2D/벡터) 및 `RendererType.OPENGL`; `config.renderer = "cairo"/"opengl"`로 변환 |
| `LineJointType` | `Enum` | 폴리라인 연결 스타일: `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (`joint_type=`으로 사용) | `CapStyleType` | `Enum` | 선 끝 스타일: `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (`cap_style=`으로 사용) |

## 텍스트 두께/기울기 (Pango 상수; `Text(weight=, slant=)`에 전달) (14)

| 상수 | 의미 | 상수 | 의미 |
| --- | --- | --- | --- |
| `NORMAL` | 보통 | `BOLD` | 굵게 |
| `ITALIC` | 이탤릭 (글꼴 네이티브) | `THIN` | 매우 얇게 (100) |
| `OBLIQUE` | 오블리크 | `ULTRALIGHT` | 초경량 (200) |
| `MEDIUM` | 중간 (500) | `LIGHT` | 가볍게 (300) |
| `SEMIBOLD` | 반굵게 (600) | `SEMILIGHT` | 반가볍게 (250) |
| `ULTRABOLD` | 초굵게 (800) | `BOOK` | 본문 두께 (400) |
| `HEAVY` | 무겁게 (900) | `ULTRAHEAVY` | 초무겁게 (950) |

## CLI 메시지 상수 (4)

| 상수 | 의미 | 상수 | 의미 |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — 씬 조회 실패 프롬프트 | `CHOOSE_NUMBER_MESSAGE` | 대화형으로 씬/매개변수를 선택할 때의 프롬프트 |
| `INVALID_NUMBER_MESSAGE` | 잘못된 씬 번호에 대한 프롬프트 | `NO_SCENE_MESSAGE` | 스크립트에 씬이 없을 때의 프롬프트 |

시연되지 않음: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE`와 나머지 47개의 순수 값 또는 순수 텍스트 상수 — 모두 화면에서 "우연히 사용"될 수만 있고 자체적으로 차이를 보여줄 수 없는 기본값과 프롬프트입니다. 값은 동일한 manim 소스에서 가져온 것이며 RTM이 비트 단위로 재사용하므로 위 표에 모아두었습니다. 방향 및 수학 상수의 시각적 부분은 이미 두 예제로 다루었습니다.

---

관련: [Rate Functions](02-Rate-Functions.md) | [Vector and Geometry Utilities](04-Vector-and-Geometry-Utilities.md)