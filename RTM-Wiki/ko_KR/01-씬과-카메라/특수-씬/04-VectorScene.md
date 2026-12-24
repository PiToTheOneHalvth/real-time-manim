# VectorScene

수직선 평면 위에 벡터를 그리고, 좌표를 쓰고, 기저 벡터에 레이블을 붙이는 선형대수 교육용 씬이에요. 그리드 변환 놀이는 [LinearTransformationScene](05-LinearTransformationScene.md)을 참고하세요. RTM 테스트에서는 재생 가능한 애니메이션이 있는 모든 메서드가 동작해요.

먼저 일반적인 전제가 하나 있어요: `add_plane()`이 반환하는 평면은 `self.plane`에 자동으로 걸리지 **않아요**. 반면 `get_vector` / `add_vector`는 `self.plane`을 읽어야 해요.

그래서 예제의 모든 `add_plane` 뒤에는 곧바로 `self.plane = plane`을 두어 직접 걸어 두고, 직접 작성하는 코드도 똑같이 해야 해요.

## 매개변수

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | 기저 벡터(즉, `get_basis_vectors`가 만드는 `i_hat` / `j_hat`)의 획 너비예요. **양수**를 받으며, 예제에서는 `6.0`과 `2.0`을 비교하는데 작을수록 더 얇아요 |
| `**kwargs` | `Any` | — | `Scene.__init__`로 전달돼요(`random_seed` 등, [씬 기초](../씬/01-씬-기초.md) 참고) |

> **반환**: 없음(인스턴스를 생성해요).

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `True`이면 `Create`로 그리드 그리기 / 축 그리기 등장을 재생해요(내부적으로 `self.play`를 쓰므로 RTM에서는 먼저 `self.play = win.play`로 연결해야 해요) |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | `add_axes` 전용: 축 색상이며, 어떤 색상이든 **받아요** |
| `**kwargs` | `Any` | — | `add_plane` 전용: `NumberPlane`으로 전달돼요(예: `x_range`, `y_range`) |

> **반환**: `add_plane`은 `NumberPlane`을 반환해요(직접 `self.plane = ...`로 걸어 두는 걸 잊지 마세요). `add_axes`는 `Axes`를 반환해요.

#### 예제: 생성자 매개변수와 `add_plane` 바꾸기

동일한 씬을 `basis_vector_stroke_width` 생성자 매개변수만 바꿔 두 번 실행해요. 먼저 그리드를 `Create`하고, 이어서 축 그리기로 전환한 뒤, 마지막으로 기저 벡터를 화면에 올려 획 너비 차이를 확인해요.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # 서브클래스에서 이 값을 낮춰 기저 벡터가 얇아지는 걸 확인해요
    TAG = ""       # 서브클래스에서 제목용 획 너비 숫자를 채워요

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # VectorScene.__init__에 "basis_vector_stroke_width"를 전달해요

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # add_plane / add_axes는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=28, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # Create로 그리드 평면을 그려요
        self.plane = plane   # get_vector / add_vector 둘 다 self.plane을 읽으므로 직접 걸어 둬요
        win.play(Wait(1.2))   # 1.2초 멈춰요

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # 그리드를 치워요
        self.add_axes(animate=True, color=WHITE)   # Create로 축을 그려요
        win.play(Wait(0.9))   # 0.9초 멈춰요

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # i_hat / j_hat을 생성자의 획 너비로 화면에 올려요
        win.play(Wait(1.6))   # 1.6초 멈추고 마쳐요
        win.close()   # RTM 창을 닫아요




```

이 코드가 하는 일: 첫 번째 클립(획 너비 6.0)은 `add_plane(animate=True)`로 그리드를 `Create`하고 직접 `self.plane`에 걸어 둔 뒤, 그리드를 치운 다음 `add_axes(animate=True, color=WHITE)`로 축을 그리고, 마지막으로 기본 `i_hat`/`j_hat`을 화면에 올려요. 기저 벡터의 두께는 생성자 매개변수예요. 두 번째 클립은 획 너비가 `2.0`이라는 점만 빼면 한 글자도 다르지 않고, 두 클립을 하나의 영상으로 이어 비교해요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> 참고: `self.plane = plane`을 잊지 마세요(`get_vector` / `add_vector` / `label_vector` 모두 이걸 읽어요). `add_axes`로 축을 그리기 전에 예제에서는 일부러 `self.remove(plane)`을 호출해서 두 단계가 프레임에서 겹치지 않게 해요. `basis_vector_stroke_width`는 `get_basis_vectors()`(그리고 씬이 시작될 때 자동으로 화면에 올라가는 기저 벡터)에만 영향을 주고, 축의 획 너비에는 영향을 주지 않아요.

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | 벡터: 좌표 목록 `[2, 1]` 또는 미리 만든 `Arrow` 객체예요 |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | 벡터 색상이며, 어떤 색상이든 **받아요** |
| `animate` | `bool` | `True` | `GrowArrow`로 등장할지 여부예요(내부적으로 `self.play`를 쓰므로 RTM에서는 먼저 `self.play = win.play`로 연결해야 해요) |
| `numerical_vector` | `Vector3DLike` | — | `get_vector` 전용: 좌표로부터 `Arrow`를 만들어요 |
| `**kwargs` | `Any` | — | `Arrow` / 애니메이션으로 전달돼요 |

> **반환**: 둘 다 `Arrow`를 반환해요. `add_vector`는 씬에 추가하고 `moving_vectors`에 등록하며, `get_vector`는 **만들기만 하고 추가하지 않아요**. 언제 `self.add`할지는 직접 정하면 돼요.

#### 예제: `add_vector` / `get_vector` 바꾸기

하나의 그리드 위에서: `add_vector`는 자동으로 등장하는 노란색 벡터를 추가하고, `get_vector`는 직접 `self.add`해야 하는 또 다른 벡터를 만들어요.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # add_vector는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=28, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요
        plane = self.add_plane(animate=False)   # 그리드를 바로 화면에 올려요
        self.plane = plane   # get_vector / add_vector 둘 다 self.plane을 읽으므로 직접 걸어 둬요

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # 좌표로 벡터를 만들고 GrowArrow로 등장시켜요
        win.play(Wait(1.5))   # 1.5초 멈춰요

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # Arrow만 만들어요: 씬에 추가되지 않고 등록되지도 않아요
        self.add(arrow)   # 언제 추가할지는 직접 정해요
        win.play(Wait(1.6))   # 1.6초 멈추고 마쳐요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 그리드를 화면에 올리고 `self.plane`에 걸어 둔 뒤, 먼저 `add_vector([2, 1], animate=True)`를 호출해 좌표로 노란 화살표를 만들고 `GrowArrow`로 자라나오게 해요. 그다음 `get_vector([-2, 1])`은 흰색 화살표 객체만 만들고, 직접 `self.add(arrow)`를 호출하기 전까지는 씬에 아무 변화가 없다가 그때 나타나요. 결국 두 벡터가 한 프레임에 나란히 놓여 두 메서드의 "추가하는가, 재생하는가" 차이를 바로 보여 줘요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> 참고: `add_vector`의 `animate` 기본값은 `True`이고(`get_vector`는 애니메이션을 전혀 재생하지 않아요). "먼저 만들고 나중에 화면에 올리기"에는 `get_vector` + 직접 `self.add`를 사용하세요. `color`는 좌표를 넘길 때만(미리 만든 `Arrow`가 아닐 때) 효과가 있어요. 두 메서드 모두 `self.plane`을 읽으므로 직접 걸어 두는 걸 잊지 마세요.

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | 레이블을 붙이거나 좌표를 쓸 벡터예요(이미 씬에 있는 `Arrow`) |
| `label` | `ManimTextLabel \| str` | — | 레이블 내용이에요. **한 글자는 화살표가 붙은 문자로 조판**되고(예제의 `v`), 여러 글자는 평소처럼 가로로 배치돼요 |
| `animate` | `bool` | `True` | `label_vector` 전용: `Write`로 등장할지 여부예요(내부적으로 `self.play`를 쓰므로 RTM에서는 먼저 `self.play = win.play`로 연결해야 해요) |
| `at_tip` | `bool` | `False` | `get_vector_label` 전용: 레이블을 화살표 끝에 둬요 |
| `direction` | `str` | `"left"` | `get_vector_label` 전용: 벡터의 어느 쪽에 둘지, `"left"` / `"right"` |
| `rotate` | `bool` | `False` | `get_vector_label` 전용: 벡터 방향을 따라 기울일지 여부예요 |
| `color` | `ParsableManimColor \| None` | `None` (벡터를 따라감) | `get_vector_label` 전용: 레이블 색상이에요 |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | `get_vector_label` 전용: 레이블 크기 조정 비율이며, 예제에서는 `1.0`을 사용해요 |
| `**kwargs` | `Any` | — | `Matrix` / 레이블 생성 / 애니메이션으로 전달돼요 |

> **반환**: `write_vector_coordinates`는 `Matrix`를 반환해요(열 행렬이며, 전경 레이어에도 추가돼요). `label_vector` / `get_vector_label`은 레이블 mobject를 반환해요. 전자는 애니메이션을 재생하고 등록하며, 후자는 **만들기만 하므로** 직접 `self.add`해야 해요.

#### 예제: `write_vector_coordinates` / `label_vector` 바꾸기

하나의 벡터로 세 가지를 차례로 해요: 열 행렬 `[2, 1]`을 쓰고, `label_vector`로 레이블을 붙이고(한 글자는 화살표가 붙은 문자로 조판), `get_vector_label`로 화살표 끝에 또 다른 레이블을 만든 뒤 직접 추가해요.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # 아래 여러 메서드가 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=28, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요
        plane = self.add_plane(animate=False)   # 그리드를 바로 화면에 올려요
        self.plane = plane   # add_vector가 self.plane을 읽으므로 직접 걸어 둬요
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # 먼저 벡터 객체가 필요해요

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # 열 행렬 [2, 1]을 쓰고 전경 레이어에 등록해요
        win.play(Wait(1.5))   # 1.5초 멈춰요

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # 벡터 옆에 레이블을 Write해요; 한 글자 v는 화살표가 붙은 문자로 조판돼요
        win.play(Wait(1.5))   # 1.5초 멈춰요

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # 레이블만 만들고 애니메이션은 재생하지 않아요; 모든 매개변수는 여기 있어요
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # 직접 씬에 추가해요
        win.play(Wait(1.6))   # 1.6초 멈추고 마쳐요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 `[2, 1]` 노란색 벡터를 추가한 뒤, 세 가지 주석을 차례로 등장시켜요.

- (1) `write_vector_coordinates(v)`는 벡터 옆에 열 행렬 `★[2, 1]`을 써요
- (2) `label_vector(v, "v")`는 `Write`로 벡터 옆에 레이블을 쓰고, 한 글자 `v`는 화살표가 붙은 문자로 조판돼요
- (3) `get_vector_label(v, "w", at_tip=True, ...)`는 화살표 끝에 초록색 `w`만 만들고, 직접 `self.add`해야 나타나요

세 주석은 결국 한 화면을 함께 써요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> 참고: `label_vector`는 애니메이션을 재생하므로(`animate=True`가 기본) RTM에서는 먼저 `self.play = win.play`를 써야 해요. `get_vector_label`은 애니메이션을 재생하지 않는 "빌더"이므로 `self.add`를 잊지 마세요. 한 글자 `label`의 화살표 문자 조판은 업스트림 조판 규칙이지 렌더링 문제가 아니에요.
>
> `at_tip=True`는 레이블을 화살표 끝에 둬요. 근처에 행렬도 있으면 둘이 꽤 가까워지므로, 간격을 두려면 기본값인 `at_tip=False` + `direction="left"`를 사용하세요.

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR` (즉 `GREEN_C`) | `î`의 색상이에요. 어떤 색상이든 **받아요**. 예제에서는 표준 `GREEN`으로 바꿔 넣으며(한 단계 더 깊은 색이라 프레임에서는 미세한 차이), |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR` (즉 `RED_C`) | `ĵ`의 색상이에요. 예제에서는 `RED`로 바꿔 넣어요 |
| `**kwargs` | `Any` | — | `get_basis_vector_labels` 전용: 레이블 생성으로 전달돼요 |

> **반환**: 둘 다 `VGroup`을 반환해요(만들기만 하고 씬에 추가하지 않으므로 직접 `self.add`해야 해요). 획 너비는 생성자 매개변수 `basis_vector_stroke_width`가 결정해요.

#### 예제: `get_basis_vectors` 바꾸기

한 화면에서 먼저 기본 색상(`X_COLOR` / `Y_COLOR`)의 기저 벡터 + 레이블을 보여 주고, 그다음 `GREEN` / `RED`로 바꿔 비교해요.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        cap = Text("", font_size=28, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요
        plane = self.add_plane(animate=False)   # 그리드를 바로 화면에 올려요
        self.plane = plane   # 벡터와는 상관없고 그냥 배경이에요

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # 기본값: i_hat은 녹색(X_COLOR), j_hat은 빨간색(Y_COLOR)
        labels = self.get_basis_vector_labels()   # i_hat / j_hat용 MathTex 레이블
        self.add(basis, labels)   # 둘을 함께 씬에 추가해요
        win.play(Wait(1.6))   # 1.6초 멈춰요

        self.remove(basis, labels)   # 기본 색상 기저 벡터를 치워요
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # manim 표준 GREEN / RED로 바꿔 넣어요(기본값과 다름)
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # 레이블은 재사용하고 색상만 바꿔요
        win.play(Wait(1.6))   # 1.6초 멈추고 마쳐요
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 먼저 `get_basis_vectors()`로 기본 색상의 `î`/`ĵ`(각각 `GREEN_C`/`RED_C`)를 만들고, `get_basis_vector_labels()`의 `MathTex` 레이블과 함께 화면에 올려요. 0.9초 뒤에 그것들을 치우고 `GREEN`/`RED`를 명시적으로 넘긴 버전으로 바꿔 넣은 뒤(레이블은 재사용), 다시 0.9초 동안 지켜봐요.

두 색상 단계는 한 단계 색조만 달라서 눈으로 비교하기 미묘해요. 확실히 보이게 하려면 직접 색을 넘기면 돼요(예: `BLUE`/`ORANGE`).

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> 참고: 기본값은 `X_COLOR = GREEN_C`와 `Y_COLOR = RED_C`이고 `GREEN`/`RED`와 한 단계 색조만 달라서 두 클립이 거의 같아 보여요. 뚜렷한 차이를 보려면 강하게 대비되는 색으로 바꿔 넣으세요. 두 메서드 모두 만들기만 하고 씬에 추가하지 않아요. 레이블은 `MathTex`이고(RTM의 Typst 변환 경로로 렌더링), 획 너비는 오직 `basis_vector_stroke_width`가 결정해요.

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | 분해할 좌표예요. 예: `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | 레이블을 정수로 반올림해 표시해요(`-1.0` 대신 `-1`). **`False`를 받으면** 소수 레이블을 볼 수 있어요 |
| `clean_up` | `bool` | `True` | 뒤에서 씬을 복원해요(분해선과 행렬이 자동으로 사라져요) |

> **반환**: `(matrix, x line, y line)` 튜플이에요(메서드가 애니메이션을 직접 재생하므로 RTM에서는 먼저 `self.play = win.play`로 연결해야 해요. 이 메서드는 `run_time`을 받지 않으며, 호출당 대략 6초로 속도가 고정돼 있어요).

#### 예제: `vector_to_coords` 바꾸기

한 씬에서 연달아 두 번 분해해요: 정수 벡터 `[-1, 2]`(`integer_labels=True`)와 소수 벡터 `[1.5, -1]`(`integer_labels=False`)예요.

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 애니메이션 시간을 쓰지 않고 상단 캡션 텍스트를 즉시 바꿔요
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM 창을 만들어요
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩해요
        self.play = win.play   # vector_to_coords는 내부적으로 self.play를 호출하므로 먼저 창에 연결해요
        cap = Text("", font_size=28, color=YELLOW)   # 상단 캡션 텍스트(내용은 나중에 교체)
        cap.to_edge(UP)   # 제목을 프레임 상단으로 옮겨요
        self.add(cap)   # 씬에 추가해요
        plane = self.add_plane(animate=False)   # 그리드를 바로 화면에 올려요
        self.plane = plane   # 벡터와는 상관없고 그냥 배경이에요
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.7s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # RTM 창을 닫아요
```

이 코드가 하는 일: 첫 번째로 `[-1, 2]`를 분해해요. 흰색 벡터가 자라나오고, 이어서 초록색 x성분 선(레이블 `-1`)과 빨간색 y성분 선(레이블 `2`)이 그려지고, 그다음 열 행렬 `[-1, 2]`이 쓰이며, `clean_up=True` 덕분에 전부 자동으로 사라져요.

두 번째로 소수 벡터 `[1.5, -1]`로 바꾸고 `integer_labels`를 꺼서 레이블이 `1.5`와 `-1.0`(반올림한 `2`와 `-1`이 아니라)으로 표시돼요. 두 실행은 같은 분해 애니메이션을 서로 다른 레이블 규칙으로 보여 줘요.

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> 참고: `vector_to_coords`는 여러 애니메이션을 연달아 재생하고(벡터가 늘어나고, 성분 선과 레이블이 그려진 뒤 열 행렬이 작성됨) **`run_time` 매개변수가 없어요**(시그니처가 고정) — 호출당 약 5–6초가 걸리므로 두 번 호출하는 클립은 마지막 홀드를 제외하고 10초 남짓 재생돼요.
>
> `clean_up=True`는 마지막에 분해선과 행렬을 치워요. `False`를 넘기면 과정을 화면에 남겨 둬요.
>
> 반대 방향인 `coords_to_vector`(좌표 행렬 → 벡터)는 업스트림 `manim` 0.21에 버그가 있어요. 다음 섹션을 참고하세요.

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

이 세 메서드는 업스트림 `manim` 0.21에서 각자의 버그를 갖고 있고, **일반 명령줄 렌더링에서도 똑같이 크래시**해요. RTM 문제가 아니므로 영상은 없어요:

| 메서드 | 업스트림 문제 | 상태 |
| --- | --- | --- |
| `lock_in_faded_grid` | 내부적으로 `renderer.update_frame()`를 `scene` 인자 없이 호출하며, 소스에 TODO 주석이 바로 있어요 | 사용 불가 |
| `coords_to_vector` | `Matrix(vector)`가 `TypeError: 'numpy.float64' object is not iterable`를 발생시켜요 | 사용 불가 |
| `show_ghost_movement` | `VMobject(*Dots)` 생성이 `ValueError`를 발생시켜요(0.20.1에서는 `Dot object has no attribute 'hex'`였어요) | 사용 불가 |

그냥 "희미한 그리드" 느낌을 원한다면 `add_plane(animate=False)`를 쓴 뒤 `plane.set_opacity(0.3)` 같은 걸 쓰면 되고, "움직이는 고스트" 느낌은 `apply_*` 애니메이션의 경로 호(arc) 아이디어를 참고하세요([LinearTransformationScene](05-LinearTransformationScene.md) 참고).

---

관련: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-3D-씬.md), [씬 기초](../씬/01-씬-기초.md)