# LinearTransformationScene

자체 그리드(회색 배경 그리드와 변환되는 청록색 전경 그리드), 기저 벡터 `î`/`ĵ`, 레이블 시스템을 갖춘 교육용 씬이며, `apply_*` 계열 메서드로 행렬/함수 변환 애니메이션을 재생해요. 그리드를 변환하지 않고 벡터만 그리고 싶다면 [VectorScene](04-VectorScene.md)을 사용하세요.

RTM에서는 이 모든 것이 동작하는 것으로 검증되었어요(생성자 스위치, 네 가지 `apply_*`, 자동 재작성되는 변환 레이블).

## 매개변수

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | 회색 배경 그리드를 추가할지 여부예요. 이것만 꺼도 **프레임에는 여전히 그리드가 남아 있고**(전경 평면에 자체 그리드가 있음), 완전히 지우려면 다음 행도 함께 꺼야 해요(예제 1, 세 번째 클립) |
| `include_foreground_plane` | `bool` | `True` | 변환되는 청록색 전경 그리드를 추가할지 여부예요. 이걸 끄면 `self.plane`이 `None`이 되어 `apply_*`는 기저 벡터만 변환해요 |
| `background_plane_kwargs` | `dict \| None` | `None` (내장 회색 가는 선 스타일) | 배경 `NumberPlane` 매개변수를 재정의해요. 보통은 비워 두세요 |
| `foreground_plane_kwargs` | `dict \| None` | `None` (내장 `x/y_range=±frame_width`, `faded_line_ratio=1`) | 전경 `NumberPlane` 매개변수를 재정의해요. 보통은 비워 두세요 |
| `show_coordinates` | `bool` | `False` | 배경 그리드에 눈금 숫자를 표시해요. `True`를 **허용해요**(예제 1, 두 번째 클립) |
| `show_basis_vectors` | `bool` | `True` | `î`/`ĵ`를 표시할지 여부예요. 기저 벡터를 숨기려면 `False`를 **허용해요** |
| `basis_vector_stroke_width` | `float` | `6` | 기저 벡터의 획 너비이며, [VectorScene](04-VectorScene.md)과 같은 매개변수예요 |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR` (`GREEN_C`) | `î`의 색이에요. 아무 색이나 **허용해요** |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR` (`RED_C`) | `ĵ`의 색이에요. 아무 색이나 **허용해요** |
| `leave_ghost_vectors` | `bool` | `False` | 변환 후 기저 벡터의 이전 위치에 남는 "고스트"를 유지해요. `True`를 **허용해요**(예제 1, 네 번째 클립) |
| `**kwargs` | `Any` | — | `VectorScene.__init__` → `Scene.__init__`로 전달돼요([Scene 기초](../씬/01-씬-기초.md) 참고) |

> **반환**: 없음(인스턴스를 생성해요). 그리드와 기저 벡터는 씬이 시작될 때 `setup()`이 자동으로 추가하며, `construct`에서 바로 사용할 수 있어요.

#### 예제: 생성자 매개변수 바꾸기

네 개의 클립이 각각 생성자 매개변수를 한 단계씩 바꿔요: 기본 구성, `show_coordinates=True`, 두 평면 모두 끄기(기저 벡터만 남김), `leave_ghost_vectors=True`(고스트를 보기 위해 전단 한 번 포함).

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # 서브클래스가 LinearTransformationScene.__init__에 전달할 생성자 매개변수를 채워요
    LABEL = ""         # 서브클래스가 이 클립의 제목 텍스트를 채워요
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # True인 서브클래스는 끝에서 전단을 한 번 재생해요

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # "KW"의 키를 LinearTransformationScene.__init__에 전달해요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # apply_*는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # 상단 제목에 현재 생성자 매개변수를 표시해요
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # 씬에 추가해요(setup이 그리드와 기저 벡터를 자동으로 추가해요)
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # 가로 전단 한 번: 그래야 고스트 스위치가 보여요
            win.play(Wait(1.6))   # 고스트를 보기 위해 1.6초 일시정지해요
        win.close()   # RTM 창을 닫아요








```

이 코드가 하는 일: 기본 클래스가 생성자 매개변수를 `KW` 딕셔너리로 모아 `LinearTransformationScene.__init__`에 전달하고, 네 서브클래스가 각각 한 단계씩 바꿔요.

- 첫 번째는 아무것도 전달하지 않아 기본 구성(회색 배경 그리드 + 청록색 전경 그리드 + 초록색 `î`/빨간색 `ĵ`)을 보여줘요
- 두 번째는 `show_coordinates=True`이고, 배경 그리드에 눈금 숫자가 생겨요
- 세 번째는 두 평면을 모두 꺼서 프레임에 두 기저 벡터만 남겨요(가장 뚜렷한 대비)
- 네 번째는 `leave_ghost_vectors=True`예요. 끝에서 가로 전단을 한 번 한 뒤 기저 벡터가 이전 위치에 고스트를 남겨요

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> 참고: **배경 평면만 끄면 프레임에는 여전히 그리드가 남아 있어요**(청록색 전경 평면에 자체 그리드 선이 있음). 완전히 지우려면 두 매개변수를 모두 꺼야 하며, 세 번째 클립이 바로 그 이유예요. 고스트는 **기저 벡터**에만 적용되고(그리드는 고스트를 남기지 않아요), "변환이 일어날 때"만 나타나므로 정적인 구성에서는 아무것도 보이지 않아요. `show_coordinates` 숫자는 배경 평면에 그려지므로 해당 평면을 끄면 자연히 함께 사라져요.

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

네 가지 선형 변환 진입점이며, 모두 전경 그리드, 기저 벡터, `moving_vectors`(단위 정사각형 포함)에 작용해요:

- `apply_matrix`는 행렬 M을 적용해요
- `apply_inverse`는 M의 역행렬을 적용해요(되돌려요)
- `apply_transposed_matrix`는 M을 받아 실제로는 그 전치를 적용해요
- `apply_inverse_transpose`는 전치의 역행렬을 적용해요

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | 2×2 행렬(리스트도 괜찮아요)이에요. 가역 행렬이라면 아무거나 **허용해요**. `apply_inverse`는 행렬이 가역이어야 해요(특이 행렬이면 예외가 발생해요) |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | 위와 같아요. 전달하는 것은 "전치 전" 원본 행렬이고, 실제로 적용되는 것은 그 전치예요(예제에서 `[[1,1],[0,1]]`을 전달하면 실제로는 세로 전단이에요) |
| `**kwargs` | `Any` | — | `self.play`로 전달돼요: `run_time`(예제에서는 `1.2` 사용), `path_arc` 등이에요. `path_arc`는 **play 수준** 전파를 통해 전달돼요(manim의 `apply_transposed_matrix`가 그렇게 작성되어 있어요). 2026-10-17 이전에는 RTM의 `win.play()`가 `run_time`/`rate_func`만 전달하고 이를 무시했지만, 이제는 수정되었어요(`Transform.path_arc`의 setter가 `path_func`를 다시 만들어요) |

> **반환**: 없음(내부적으로 `self.play`를 통해 애니메이션을 재생하므로, RTM에서는 먼저 `self.play = win.play`로 설정해야 해요).

#### 예제: apply 계열 바꾸기

하나의 전단 행렬로 네 단계를 진행해요: 적용(가로 전단) → 되돌리기 위한 역행렬 → 전치(세로 전단이 됨) → 되돌리기 위한 역전치. 네 번 연속 재생하며, 그리드가 바뀌는 방향을 눈으로 확인할 수 있어요.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # 모든 apply_*는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=26, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # 가로 전단: 그리드 전체가 위쪽과 오른쪽으로 기울어요
        win.play(Wait(1.0))   # 1.0초 일시정지

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # M의 역행렬을 적용해 이전 단계를 되돌려요
        win.play(Wait(1.0))   # 1.0초 일시정지

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # M을 전달하고 그 전치(세로 전단)를 적용해요
        win.play(Wait(1.0))   # 1.0초 일시정지

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # 역전치를 적용해 원래 그리드로 돌아가요
        win.play(Wait(1.6))   # 1.6초 일시정지하고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 하나의 행렬 `[[1, 1], [0, 1]]`로 전체 순환을 진행해요.

- (1) `apply_matrix`는 그리드를 가로로 전단해요(x 방향을 기울여요)
- (2) `apply_inverse`는 이를 역으로 되돌려 직교 그리드로 만들어요
- (3) `apply_transposed_matrix`는 전치를 적용해 그리드를 세로 전단으로 바꿔요((1)과 눈에 띄게 달라요)
- (4) `apply_inverse_transpose`는 역전치를 적용해 다시 원래 그리드로 돌아가요

네 메서드의 "작용 방향"을 한 화면에서 차례로 비교할 수 있어요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> 참고: `apply_transposed_matrix` / `apply_inverse_transpose`의 매개변수는 **원본 행렬**이에요(메서드가 내부에서 전치해요). 따라서 이미 전치된 행렬을 전달하면 안 돼요. `apply_inverse`는 특이 행렬(행렬식 0)에 대해 `LinAlgError`를 바로 발생시켜요. `run_time`은 `self.play`로 전달되며 네 메서드 모두에 넘길 수 있어요.

### apply_nonlinear_transformation / apply_function

두 가지 비선형 진입점이에요. 전자는 전경 그리드를 먼저 세분화한 뒤(`prepare_for_nonlinear_transform`) 함수를 적용하고(곡선 부분이 부드러워요), 후자는 함수를 점별로 적용해요(단순한 늘리기에 적합해요).

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | 점 변환 함수예요. `[x, y, z]`를 받고 **세 성분을 반환해야 해요**: `np.array([x', y', z'])`(`p[2]`를 빠뜨리면 안 돼요). 점별 함수라면 아무거나 **허용해요** |
| `added_anims` | `list[Animation]` | `[]` | `apply_function` 전용: 변환과 동시에 재생할 다른 애니메이션이에요 |
| `**kwargs` | `Any` | — | `self.play`로 전달돼요: `run_time`(예제에서는 `1.6` 사용) 등이에요 |

> **반환**: 없음(내부적으로 `self.play`를 통해 애니메이션을 재생해요).

#### 예제: 비선형 변환 바꾸기

점별 함수 두 개를 연속으로 재생해요: `swirl`(원점에서 멀수록 더 많이 회전)과 `squash`(`tanh`로 세로로 납작하게 만들며, 값이 유계로 유지돼요).

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # 모든 apply_*는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=26, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요
        self.add_unit_square(animate=False)   # 휘어짐이 더 잘 보이도록 단위 정사각형을 추가해요

        def swirl(p):   # 원점에서의 거리에 따라 회전: 멀수록 더 많이 돌아요
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # 반지름 1 단위당 0.5라디안씩 더 회전해요
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # 세로로 납작하게: x축에서 멀수록 더 세게 눌러요
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh가 값을 유계로 유지해요

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # 평면을 먼저 세분화한 뒤 함수를 적용해요
        win.play(Wait(1.2))   # 1.2초 일시정지

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # 모든 점에 함수를 직접 적용해요
        win.play(Wait(1.6))   # 1.6초 일시정지하고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 기준이 되도록 단위 정사각형을 화면에 올린 뒤, (1) `apply_nonlinear_transformation(swirl)` — 모든 점이 원점을 기준으로 `0.5 × 반지름`라디안만큼 회전해서 그리드 전체가 소용돌이처럼 돌고 정사각형은 곡선 가장자리로 비틀려요. (2) `apply_function(squash)` — y 좌표가 `3·tanh(y/3)`를 거치므로 x축에서 멀수록 더 세게 눌려요(먼 그리드 선은 빽빽한 줄무늬로 몰리고 중심은 그대로예요). 정사각형은 옆으로 납작해져요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> 참고: 함수 시그니처는 `p -> np.array([x', y', z'])`이고, 반환값은 **세 성분이어야 해요**(`p[2]`는 z 성분이므로 그대로 복사하면 돼요). 두 성분만 반환하면 형상 오류가 발생해요.
>
> `apply_nonlinear_transformation`은 그리드를 먼저 세분화하고(선이 더 부드럽고 프레임 부하가 더 큼), `apply_function`은 점별로 처리해요(`squash`처럼 완만한 변환에 적합해요). 둘 다 전경 그리드, 기저 벡터, 단위 정사각형, `moving_vectors`에 동시에 작용해요.

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | 제목 내용이에요. `str`은 `Tex` 조판을 거치고 자동으로 배경 막대가 생기며 전경 레이어에 들어가요 |
| `scale_factor` | `float` | `1.5` | `str` 제목에만 적용되는 배율이에요(이미 `Mobject`라면 무시돼요). 제목은 `to_edge(UP)`로 **프레임 상단**에 고정되고 위쪽 내용을 압박해요(그래서 예제 4의 캡션 텍스트는 아래로 갔어요) |
| `animate` | `bool` | `False` | `True`이면 내부적으로 `Write`를 재생해요(RTM에서는 먼저 `self.play = win.play`로 설정해야 해요) |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | `get_unit_square` 전용: 정사각형의 색이에요 |
| `opacity` | `float` | `0.3` | `get_unit_square` 전용: 채우기 불투명도예요 |
| `stroke_width` | `float` | `3` | `get_unit_square` 전용: 획 너비예요 |
| `**kwargs` | `Any` | — | `add_unit_square` 전용: 애니메이션으로 전달돼요(`run_time` 등) |

> **반환**: `add_title` / `add_unit_square`는 `Self`를 반환해요(이미 씬에 있고 변환 가능하도록 등록되어 있어요). `get_unit_square`는 `Rectangle`만 만들어요.

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | 좌표 리스트(예: `[2, 1]`) 또는 이미 만든 `Arrow`예요. `moving_vectors`에 등록되어 `apply_*`가 함께 변환해요 |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | `add_vector` 전용: 벡터 색이에요 |
| `animate` | `bool` | `False` | `add_vector` 전용: `VectorScene`과 달리 **기본적으로 애니메이션이 재생되지 않아요**. `GrowArrow` 등장을 원하면 `True`를 전달하세요(예제 4) |
| `label` | `MathTex \| str` | — | `add_transformable_label` 전용: 변환 시 자동으로 다시 작성되는 레이블이에요(예제의 `w`) |
| `transformation_name` | `str \| MathTex` | `"L"` | `add_transformable_label` 전용: 재작성 후의 접두사예요. `w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None` (자동으로 `L(...)` 생성) | `add_transformable_label` 전용: 완전히 사용자 지정한 재작성 레이블이에요 |
| `label_scale_factor` | `float` | `0.8` | `add_transformable_label` 전용: 레이블 배율이에요 |
| `**kwargs` | `Any` | — | `Arrow` / 애니메이션 / 레이블 생성으로 전달돼요 |

> **반환**: `add_vector`는 `Arrow`를 반환해요. `write_vector_coordinates`는 `Matrix`(열 행렬이며 전경 레이어에도 추가됨)를 반환해요. `add_transformable_label`은 `MathTex`를 반환해요.

#### 예제: 구성 바꾸기

위 메서드들을 하나의 완성된 "선형대수 수업"으로 엮어요: 제목 → 단위 정사각형 → 벡터 → 좌표 행렬 → 재작성 가능한 레이블 → 90° 회전까지 모두 연결돼요.

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # ComposeDemo 전용: 상단의 add_title 자리를 만들기 위해 캡션을 아래에 둬요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # add_title / add_unit_square / add_vector는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=26, color=YELLOW)   # 상단 제목 자리를 만들기 위해 캡션을 아래에 둬요
        cap.to_edge(DOWN)   # 제목을 프레임 하단으로 옮겨요
        self.add(cap)   # 씬에 추가해요

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # 상단의 큰 제목(자동으로 배경 막대가 생기고 전경 레이어에 들어가요)
                       scale_factor=0.9, animate=True)   # animate=True이면 내부적으로 Write를 재생해요
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # 1.3초 일시정지

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # 단위 정사각형 그리기(DrawBorderThenFill)
        win.play(Wait(1.0))   # 1.0초 일시정지

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # 벡터를 추가하고 moving_vectors에 등록해요
        win.play(Wait(1.2))   # 1.2초 일시정지

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # 열 행렬 좌표를 작성해요
        win.play(Wait(1.2))   # 1.2초 일시정지

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # 변환 시 자동으로 재작성되는 레이블
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # 1.2초 일시정지

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # 90° 회전: 정사각형이 세로로 서고 레이블이 행렬로 다시 작성돼요
        win.play(Wait(1.6))   # 1.6초 일시정지하고 마무리해요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 클립 전체가 "교육 요소 한 세트가 어떻게 연결되는지" 보여줘요.

- (1) `add_title(..., animate=True)`가 상단에 큰 제목을 `Write`해요(배경 막대도 자동으로 생겨요)
- (2) `add_unit_square(animate=True)`가 단위 정사각형을 그려요
- (3) `add_vector([2, 1], animate=True)`가 노란색 벡터를 `GrowArrow`로 자라나게 하고 `moving_vectors`에 등록해요
- (4) `write_vector_coordinates(v)`가 옆에 열 행렬 `★[2, 1]`을 작성해요
- (5) `add_transformable_label(v, "w", ...)`가 변환과 함께 재작성되는 레이블을 추가해요
- (6) `apply_matrix`가 90° 회전해요 — 정사각형은 세로로 서고, 벡터는 왼쪽 위를 가리키며, `w` 레이블은 `L(w)`로 다시 작성되고, 좌표 행렬은 그대로 있어요(전경 레이어는 변환에 참여하지 않아요)

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> 참고: `add_title`은 프레임의 **상단**에 고정되므로, 이 예제는 캡션 텍스트를 아래에 둬요(`say_low`). 여러분의 씬에서도 같은 방식으로 제목 자리를 만들어 주세요.
>
> `LinearTransformationScene`에서 `add_vector`는 **기본값이 `animate=False`**예요(`VectorScene`의 `True`와 반대). 등장 애니메이션을 원하면 명시적으로 전달하세요.
>
> 레이블 재작성은 `apply_*`가 재생되는 동안 일어나요(영상 끝에서 `w` → `L(w)`). 열 행렬은 전경 레이어에 있어 **변환과 함께 움직이지 않으며**, 이는 의도된 동작이에요(좌표값은 변환 전 값이에요).

---

관련: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-3D-씬.md), [Scene 기초](../씬/01-씬-기초.md)