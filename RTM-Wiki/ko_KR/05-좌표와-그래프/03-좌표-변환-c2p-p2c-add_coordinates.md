# 좌표 변환 (c2p / p2c / @ / add_coordinates)

좌표계에서 **가장 오류가 발생하기 쉬운** 주제: 데이터 좌표 ⇄ 화면 좌표. 모든 요소(`Dot`, `Text`, `next_to`, `move_to`)를 배치하는 것은 이 변환 집합에 의존하며, 스케일을 손으로 계산하는 것은 오류의 원인입니다.

## x_range과 x_length의 의미

| 형태 | 의미 |
| --- | --- |
| `x_range=[a, b, s]` | **데이터 범위** `[x_min, x_max]`와 **눈금 간격** `s`; 간격은 몇 개의 눈금/레이블이 그려질지만 결정하며, 스케일을 바꾸지는 않습니다 |
| `x_length=L` | 축의 화면에서의 **물리적 길이** (Manim 단위) |
| scale | `x_length / (b - a)`, 1 데이터 단위당 Manim 단위의 개수 |
| 기본값 | `Axes()` → `x_range=[-7,7,1]`, `x_length≈12`, `y_range=[-4,4,1]`, `y_length≈6`; `NumberPlane()` → `x_length=None` (1 데이터 단위 = 1 Manim 단위) |
| 두 요소 튜플 | `x_range=[0, 5]`은 `[0, 5, 1]`과 동일합니다 |
| 0이 없는 범위 | 자동으로 0(또는 가장 가까운 끝점)을 중심으로 이동시키며, `c2p`는 여전히 데이터 좌표에서 계산됩니다 |

## coords_to_point / c2p (데이터 → 화면)

```python
def coords_to_point(self, *coords: float | Sequence[float] | np.ndarray) -> np.ndarray
```

별칭 `c2p(*coords)`이며, `ax @ (x, y)`로도 쓸 수 있습니다. 요소를 배치하는 유일하게 올바른 방법입니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `*coords` | `float \| Sequence[float] \| np.ndarray` | 필수 | 단일 점 `ax.c2p(1, 2)` / `ax.c2p([1, 2])`; 배치 `ax.c2p([x0,x1,...], [y0,y1,...])`; 3D의 경우 세 번째 인수를 추가합니다 |

> **반환값**: 입력과 모양이 일치하는 `np.ndarray` (단일 점은 `(3,)` 씬 좌표입니다).

## point_to_coords / p2c (화면 → 데이터)

```python
def point_to_coords(self, point: Point3DLike) -> np.ndarray
```

`c2p`의 역변환으로, "그래프에서 이 점이 무엇인지" 알아내는 데 자주 사용됩니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | 필수 | 씬 좌표의 점; 점들의 리스트 `[RIGHT, [0,1,0]]`를 전달할 수도 있습니다 |

> **반환값**: `np.ndarray` (예: `[4.0, 7.0]`); 점들의 리스트를 전달하면 2D 배열을 반환합니다.

## 빠른 구문 참조 (@ 연산자, 표만)

```python
ax.c2p(2, 1.5)          # 권장함
ax @ (2, 1.5)           # 동일한 것 (__matmul__)
ax.p2c(point)           # 역변환, 권장함
[1.0, 0.5, 0.0] @ ax    # 역변환; 일반 list/tuple만 허용됩니다,
                        # np.ndarray는 numpy가 먼저 가져가서 오류를 발생시킵니다 -- p2c를 사용하세요
NumberLine() @ 3        # 수직선 버전: 값 -> 점 (즉, n2p)
```

극좌표 버전: `CoordinateSystem.polar_to_point(radius, azimuth)` (별칭 `pr2pt`), `point_to_polar(point)` (별칭 `pt2pr`); 내부적으로는 `c2p`/`p2c`의 삼각 변환입니다. 자세한 내용은 [극좌표와 3D 좌표](07-극좌표와-3D-좌표.md)를 참조하세요.

#### 예제: `c2p`/`p2c`/`@`/배치 변환

이 예제는 세 가지 사용법을 보여줍니다:

- 초록 점은 `c2p`를 통해 위치하며, `p2c`로 읽어낸 결과가 옆에 표시됩니다.
- 노란 점은 `@` 형식을 보여주고 `assert`를 사용해 왕복 자체 점검을 수행합니다.
- 파란 점 세 개는 "두 배열을 전달해 배치를 한 번에 변환"하는 방법을 보여줍니다.

```python
import numpy as np

from real_time_manim import Scene, Axes, Dot, Text, VGroup, \
    YELLOW, GREEN, BLUE, GREY_B, UP, DOWN, UR, DL, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class C2PDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 생성합니다
        win.scene = self   # "self"라는 이름의 manim 씬을 "win"이라는 이름의 RTM 창에 바인딩합니다
        title = Text("03-c2p-p2c", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=1.0)   # 제목을 씁니다

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=8, y_length=5, tips=False)   # 화살표가 없는 좌표계
        ax.add_coordinates()   # 눈금 숫자
        labels = ax.get_axis_labels("x", "y")   # 축 이름
        lab = Text("p = ax.c2p(2, 1.5)   coords = ax.p2c(p)",
                   font_size=26, color=GREY_B).to_edge(DOWN)   # 메서드 설명 레이블
        win.play(Create(ax), FadeIn(labels), FadeIn(lab), run_time=1.5)   # 좌표계와 레이블이 함께 나타납니다

        p = ax.c2p(2, 1.5)   # "c2p": 데이터 좌표 -> 화면 좌표, 요소를 배치하는 유일하게 올바른 방법
        dot = Dot(p, color=GREEN)   # c2p 결과 위치의 초록 점
        coords = ax.p2c(p)   # "p2c": 화면 좌표 -> 데이터 좌표 (c2p의 역변환)
        readout = Text("p2c=(%.1f, %.1f)" % (coords[0], coords[1]),   # 화면에 읽어낸 결과를 표시합니다
                       font_size=28, color=GREEN).to_corner(UR, buff=0.7)   #top-right corner, clear of the tick numbers
        win.play(FadeIn(dot), FadeIn(readout), run_time=1.0)   # 초록 점과 읽어낸 텍스트가 페이드 인됩니다
        win.play(Wait(1.2))   # 읽어낸 결과를 보기 위해 1.2초 일시정지합니다

        q = ax @ (1, -2)   # "@" 형식: ax.c2p(1, -2)와 동일합니다
        assert np.allclose(ax.p2c(q), [1, -2], atol=1e-6)   # 왕복 자체 점검: p2c(c2p(x)) == x
        dot2 = Dot(q, color=YELLOW)   # @ 결과 위치의 노란 점
        tag2 = Text("ax @ (1,-2)", font_size=26, color=YELLOW).next_to(dot2, DL, buff=0.2)
        win.play(FadeIn(dot2), FadeIn(tag2), run_time=1.0)   # 노란 점과 레이블이 페이드 인됩니다

        batch = ax.c2p([-3, 0, 3], [-2, 0, 2])   # 배치 변환: 길이가 같은 두 배열을 전달하여 한 번에 3개의 점을 계산합니다
        dots3 = VGroup(*[Dot(pt, color=BLUE) for pt in batch])   # 대각선 위에 배치된 파란 점 세 개
        win.play(FadeIn(dots3), run_time=0.9)   # 파란 점 세 개가 페이드 인됩니다
        win.play(Wait(1.6))   # 1.6초 기다립니다
        win.close()   # RTM 창을 닫습니다
```

이 코드가 하는 일: 초록 점은 `ax.c2p(2, 1.5)`로 배치됩니다 — 좌표계의 스케일에 관계없이 `c2p`가 올바른 화면 좌표를 제공합니다. 그런 다음 `ax.p2c(p)`가 화면 좌표를 다시 `(2.0, 1.5)`로 되돌려 표시하여, 두 변환이 서로 역임을 증명합니다. 노란 점은 `ax @ (1, -2)`로 배치되고, `assert np.allclose(ax.p2c(q), [1, -2])`가 왕복 자체 점검을 수행합니다. 마지막으로 `ax.c2p([-3, 0, 3], [-2, 0, 2])`는 길이가 같은 두 배열을 전달하여 대각선 위의 세 점을 한 번에 변환합니다 — 점들을 배치할 때 루프를 사용하는 것보다 훨씬 빠릅니다.

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/03-Coordinate-Conversion-c2p_p2c.mp4" controls width="560"></video>

> 참고:
>
> - 역방향 `@` (`point @ ax`)는 일반 `list`/`tuple`만 허용합니다 — `np.ndarray`는 numpy가 먼저 가져가 행렬 곱셈으로 해석하여 오류를 발생시키므로, 역방향에는 항상 `p2c`를 사용하세요.
> - `c2p`의 반환값은 `np.ndarray`입니다; `Point` mobject일 것이라고 기대하지 마세요.

## add_coordinates 자세히 (표만)

`CoordinateSystem.add_coordinates(*axes_numbers, **kwargs)`에 대한 빠른 구문 참조 (전체 매개변수 세부 사항과 예제는 [02-2차원-좌표계-Axes](02-2차원-좌표계-Axes.md) 참조):

| 형태 | 효과 |
| --- | --- |
| `ax.add_coordinates()` | 모든 축이 기본 눈금 숫자를 사용합니다 |
| `ax.add_coordinates(None, [0, 0.5, 1])` | x축은 기본값을 유지하고, y축은 주어진 값만 표시합니다 |
| `ax.add_coordinates(range(0, 9, 2), None)` | x축만 변경하고, y축은 그대로 둡니다 |
| `ax.add_coordinates({1: "Mon", 2: "Tue"}, None)` | 딕셔너리 매핑: 값 → 임의의 레이블 (`str`은 자동으로 `MathTex`가 됩니다) |
| `ax.add_coordinates(..., font_size=24)` | `**kwargs`는 `add_numbers`/`add_labels`로 전달됩니다 |

3축(`ThreeDAxes`) 형식: `ax.add_coordinates(x_labels, None, z_labels)`; 레이블은 `ax.coordinate_labels`로 가져옵니다.

---

관련: [2차원 좌표계](02-2차원-좌표계-Axes.md) · [수직선 메서드](01b-수직선-메서드-변환-라벨-틱.md) · [극좌표와 3D 좌표](07-극좌표와-3D-좌표.md)