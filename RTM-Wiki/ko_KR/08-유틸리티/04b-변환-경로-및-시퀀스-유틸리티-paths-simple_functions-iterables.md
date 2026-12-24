# 변환 경로 및 시퀀스 유틸리티: paths, simple_functions, iterables

세 개의 작은 유틸리티 모듈: 변환 궤적, 작은 수학 함수, 시퀀스 처리; 별도 표시가 없는 한 `from manim import ...`으로 사용 가능합니다. RTM은 manim 구현을 직접 재사용합니다 — `Transform`의 `path_func` 훅과 numpy 시퀀스 연산은 비트 단위로 동일합니다. 이 페이지의 두 예제는 `path_along_arc`의 세 가지 궤적과 `adjacent_pairs` 닫힌 변 + 세 가지 작은 수학 함수 값을 보여줍니다; 모두 RTM에서 렌더링되었습니다.

## `path_along_arc` — 호를 따라 변환 (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

`Transform(m1, m2, path_func=...)`용: 각 점이 호를 따라 이동하며, `arc_angle` 라디안만큼 회전하여 (축 `axis` 기준) 끝점에 도달합니다. `arc_angle=TAU/2`는 반 바퀴, `-TAU/2`는 반대 방향; `|arc_angle| < 0.01`이면 자동으로 직선 경로로 퇴화합니다.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `arc_angle` | `float` | 필수 | 각 점이 휩쓰는 각도 (라디안, 음수 가능) |
| `axis` | `Vector3DLike` | `OUT` | 회전 축 |

> **반환값**: `(start_points, end_points, alpha) -> points` 시그니처의 `PathFuncType`; `Transform(..., path_func=...)`에 바로 전달하세요.

#### 예제: 같은 현의 세 가지 변환 궤적

세 레인은 시작점과 끝점이 동일(같은 현)하고 함께 출발합니다: 위 레인 `path_along_arc(-TAU / 2)`는 현 위로 볼록하게 부풀고, 중간 레인은 기본 직선, 아래 레인 `path_along_arc(TAU / 2)`는 현 아래로 볼록하게 부풉니다 — 반 바퀴 호는 정확히 현을 지름으로 하는 반원입니다.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathArcDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   #페이지 제목
        win.play(Write(title), run_time=1.0)   #제목 쓰기

        xs0, xs1 = -1.8, 1.8   #세 레인의 공유 시작/끝 x (동일한 현 길이)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   #위: 역방향 반 바퀴 (호가 위로 볼록)
            (-0.2, BLUE, "straight (default)", None),   #중간: 기본 직선 경로
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   #아래: 정방향 반 바퀴 (호가 아래로 볼록)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   #현 (반투명 기준 직선)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   #트랙 위 레인 이름
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   #시작 링
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   #끝 링
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   #출발 점
            target = Dot([xs1, y, 0], radius=0.14, color=c)   #끝의 목표 점
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   #먼저 레인 위치 표시
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   #세 점이 자리 잡음
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   #하나의 현 × 세 가지 path_func 동시 시작
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #하단 노트
        win.play(FadeIn(note), run_time=0.8)   #노트 페이드 인
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 각 레인의 회색 반투명 현은 "직선 거리" 기준이고, 세 가지 색 점이 동일한 끝점으로 `Transform`을 동시에 수행합니다 — 오직 `path_func`만 다릅니다. 초록색과 빨간색 점은 현의 양쪽에서 반원으로 부풀고(`±TAU/2`는 현을 지름으로 하는 정확한 반원), 파란색 점은 기본적으로 직선으로 이동합니다. 중간 프레임을 잡으면 세 점이 완전히 다른 궤적 위에 있음을 볼 수 있습니다.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> 참고:
>
> - `path_along_arc`의 호는 **시작-끝의 중점을 중심으로 휩쓸리는 호**입니다; `±π`에서 현을 지름으로 하는 반원이며, 호의 "부풀 높이"는 현 길이의 절반과 같습니다 — 현이 너무 길면 호가 화면 밖으로 나가므로 프레임을 잡을 때 충분한 여백을 두세요.
> - 작은 각도(`< 0.01`)에서는 자동으로 직선으로 퇴화하여 수치 문제로 인한 떨림이 없습니다.

## 다른 경로 함수 (`utils/paths.py`)

| 시그니처 | 의미 |
| --- | --- |
| `straight_path() -> PathFuncType` | 직선 경로 (`Transform`의 기본 동작) |
| `clockwise_path() -> PathFuncType` | 시계 방향 반원 (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | 반시계 방향 반원 (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | 각 점이 **자신의** 중심을 기준으로 원을 그립니다 (최상위가 아님; `real_time_manim.manim.utils.paths.path_along_circles` 필요) |
| `spiral_path(angle, axis=OUT)` | 끝점으로 수렴하면서 회전하는 나선 경로 (최상위가 아님; `real_time_manim.manim.utils.paths.spiral_path` 필요) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | 이보다 작은 각도는 자동으로 직선 경로로 퇴화 (최상위가 아님) |

## `iterables` — 시퀀스 도우미

> ⚙ 표시 항목은 `from real_time_manim.manim.utils.iterables import ...`가 필요합니다 (깊은 경로; RTM의 별칭은 동일한 번들 모듈로 해석됩니다); 나머지는 `from real_time_manim import ...`으로 사용 가능합니다.

| 시그니처 | 빈도 | 의미 |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | 스마트 리스트 변환: 문자열은 `[str]`, iterable은 `list(...)`, 그 외는 `[obj]` |
| `tuplify(obj) -> tuple` | ⚪ | 같은데 튜플로 |
| `adjacent_pairs(objects)` | 🟡 | 순환 인접 쌍: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (다각형 변 그리기에 흔히 사용) |
| `adjacent_n_tuples(objects, n)` | ⚪ | 길이 `n`의 순환 튜플 (`adjacent_pairs`의 일반화) |
| `remove_nones(sequence) -> list` | 🟡 | 모든 "거짓" 요소 제거 (`None`, `""`, `0`, `False`, …) |
| `list_update(l1, l2) -> list` | 🟡 | 중복 제거 병합, **l2 순서 유지** |
| `list_difference_update(l1, l2) -> list` | 🟡 | `l1`에는 있지만 `l2`에는 없는 요소 |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | 여러 리스트를 하나로 평탄화 |
| `remove_list_redundancies(lst) -> list` | 🟡 | **마지막** 발생 기준 중복 제거 (마지막 위치 순서); `list(set(...))` 대체 |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | 짧은 쪽을 **이전 요소 반복**으로 채워 길이 동일하게 |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | 같은데 **순환**으로 채움 |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | 모든 요소가 특정 타입인지 |
| `stretch_array_to_length(nparray, length)` | ⚪ | 배열을 목표 길이로 인덱스 리샘플링 |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | 시퀀스를 연속된 동일 속성 배치로 분할 |
| ⚙ `resize_array(nparray, length)` | ⚪ | 순환 패딩/잘라내기로 길이 조정 |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | 요소 복제로 크기 조정 (순서 보존) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | 선형 보간으로 크기 조정 |
| ⚙ `uniq_chain(*args)` | ⚪ | 제너레이터: 주어진 순서대로 중복 제거된 모든 요소를 yield |
| ⚙ `hash_obj(obj) -> int` | ⚪ | 가변 컨테이너(dict/set/list)용 해시 |

#### 예제: `adjacent_pairs` 닫힌 변과 세 가지 작은 수학 함수

왼쪽에는 네 점이 `adjacent_pairs`로 하나씩 변이 그려집니다 — 네 번째 변은 자동으로 마지막 점에서 **첫 번째 점으로** 돌아가 사각형을 닫습니다; 오른쪽에는 세 줄이 `choose(5, 2)`(`\binom{5}{2} = 10`로 조판), `clip(3.7, 0, 1)`, `sigmoid(0)`의 실제 값을 보여줍니다. 헤더, 세 수식 줄, 하단 메모는 모두 `MathTex`(Typst 경로)로 `\to` 화살표를 사용해 조판되며, 단순 ASCII `->`가 아닙니다.

```python
from real_time_manim import (
    Scene, Text, MathTex, VGroup, Dot, Line, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, TEAL, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU,
    adjacent_pairs, choose, clip, sigmoid, remove_list_redundancies,
    path_along_arc, Transform,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SequenceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM 창 생성
        win.scene = self   #manim 창 "self"를 RTM 창 "win"에 바인딩
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   #페이지 제목
        win.play(Write(title), run_time=1.0)   #제목 쓰기

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   #왼쪽의 네 점 (불규칙 사각형)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   #왼쪽 그림 제목
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #네 꼭짓점
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   #제목과 꼭짓점 먼저 표시
        edges = [Line(a, b, color=BLUE, stroke_width=4)   #인접 쌍: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   #마지막 쌍 (4,1)이 자동 추가되어 사각형을 닫음
        for e in edges:
            win.play(Create(e), run_time=0.8)   #네 변을 하나씩 그림 (네 번째는 시작점으로 돌아감)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   #오른쪽의 세 값 줄
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   #세 값 줄 페이드 인
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   #하단 노트 페이드 인
        win.play(Wait(1.6))   #1.6초 대기
        win.close()   #RTM 창 닫기
```

이 코드가 하는 일: 네 개의 빨간 점을 순서대로 `adjacent_pairs`에 넣으면 네 쌍 `(1,2)(2,3)(3,4)(4,1)`이 생성됩니다. 네 개의 파란 변이 하나씩 그려지고 마지막 변이 자연스럽게 도형을 **마감**합니다 — 이것이 "순환 인접 쌍"의 요점입니다(임의의 다각형 테두리를 한 줄로 그리기).

오른쪽의 세 줄은 세 가지 작은 수학 함수의 실제 값입니다: 이항 계수 `C(5,2)=10`, 클램프 `clip(3.7,0,1)=1.0`, `sigmoid(0)=0.500`.

하단 줄은 중복 제거 함수가 "마지막 발생을 유지"함을 설명합니다 — 마지막 `2`가 끝에 있으므로 `3` 뒤에 옵니다.

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> 참고:
>
> - `adjacent_pairs`는 리스트가 아닌 **zip 이터레이터**를 반환합니다 (재반복하거나 `len`을 얻으려면 `list(...)`로 감싸세요).
> - `remove_list_redundancies`는 **마지막** 발생을 유지하므로 `[1,2,1,3,2]`는 `[1,2,3]`이 아니라 `[1,3,2]`를 반환합니다 — 첫 발생 순서를 원하면 직접 `dict.fromkeys`를 사용하세요.

## `simple_functions` — 작은 수학 도우미 (`utils/simple_functions.py`)

| 시그니처 | 빈도 | 의미 |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | 로지스틱 `1/(1+e^-x)`; `ArrowVectorField`의 기본 `length_func`에서 포화에 사용; 예제 2의 오른쪽에 `sigmoid(0) = 0.500` 등장 |
| `clip(a, min_a, max_a)` | 🟡 | `a`를 `[min_a, max_a]`로 클램프; 비교 가능한 모든 객체에 작동; 예제 2에 `clip(3.7, 0, 1) = 1.0` 등장 |
| `choose(n, k) -> int` | ⚪ | 이항 계수 `C(n,k)` (`lru_cache` 포함); 예제 2에 `choose(5, 2) = 10` 등장 |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | 수치 이분법: 구간 내에서 `function(x) == target`인 `x`를 찾거나, 없으면 `None` 반환 |

시연되지 않음: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — 처음 세 그룹은 리스트/튜플/숫자 입출력의 순수 데이터 함수이므로 화면에는 결과를 텍스트로 재진술만 할 수 있습니다 (예제 2가 같은 계열의 대표를 이미 보여줍니다).

`clockwise_path` / `counterclockwise_path`는 예제 1의 `path_along_arc(±π)`와 비트 단위로 동일하며, `straight_path`는 예제 1에서 중간 레인의 기본 동작입니다.

---

관련: [벡터 및 기하 유틸리티](04-벡터-및-기하-유틸리티-1-space_ops.md) | [방향 및 상수](03-방향과-수학-상수.md)