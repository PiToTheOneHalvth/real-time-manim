# 그래프 편집 및 레이아웃 변환

`GenericGraph`는 인덱스 접근과 `.animate`에 바로 쓸 수 있는 추가/제거/레이아웃 메서드 세트를 제공하며, 모두 `win.play(g.animate.xxx(...))`와 함께 사용해 부드럽게 애니메이션할 수 있어요. RTM에는 전용 그래프 렌더러가 없어서 일반 벡터 폴백을 거쳐요. 테스트에서 정점과 간선 인덱싱, 정점/간선 추가, 정점/간선 제거, 레이아웃 반복 변경이 모두 동작했어요(아래 예제 참고).

## g[k] — 정점/간선 인덱싱

### GenericGraph.__getitem__ (RTM 일반 벡터 폴백 렌더링)

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[vertex name]`은 정점 mobject를 가져오고 `g[(u, v)]`는 간선 mobject를 가져와요. 이는 이들에 접근하는 가장 일반적인 방법이며(단일 정점/단일 간선 애니메이션을 위해 `.animate`와 함께 사용), 알 수 없는 키는 `ValueError`를 발생시켜요.

| 매개변수 | 타입 | 설명 |
| --- | --- | --- |
| `k` | `Hashable` | 정점 이름; 정점 mobject를 가져옴 |
| `k` | `tuple[Hashable, Hashable]` | `(u, v)` 간선 튜플; 간선 mobject를 가져옴 |

#### 예제: getitem으로 정점과 간선 가져오기

링 위의 정점 네 개: 먼저 `g[2].animate.shift(...)`가 정점 2를 이동시키고(간선은 자동으로 따라옴), 그다음 `g[(1, 2)].animate.set_stroke(...)`가 (1,2) 간선을 두껍게 하고 주황색으로 바꿔요.

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # 시그니처 레이블
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # 레이블이 아래에서 페이드 인
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # 링 위의 정점 네 개
            layout="circular", layout_scale=2.2,             # 원형 레이아웃
            labels=True, label_fill_color=BLACK,             # 숫자 정점 레이블
        )
        win.play(Create(g), run_time=0.8)   # 전체 그래프를 획 단위로 그림
        win.play(g[2].animate.shift(UP + LEFT), run_time=0.8)   # 매개변수 "k": 정점 2 이동; 간선은 자동으로 따라옴
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=0.5)   # 매개변수 "k": (1,2) 간선을 두껍게 하고 색상 변경
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 먼저 네 정점 링 그래프를 획 단위로 그린 다음, 정점 2를 왼쪽 위로 한 칸 이동시켜요. 각각 updater를 가진 네 간선은 끝점을 따라 자동으로 따라와요.

그다음 `(1, 2)` 간선을 너비 8로 두껍게 하고 주황색으로 바꿔서, 간선을 정확히 인덱싱해 개별적으로 애니메이션할 수 있음을 보여줘요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> 참고: 인덱싱은 **동일한 mobject 자체**를 반환하며(복사본이 아님) 적용한 `.animate`는 그래프에 직접 작용해요. 변경 후 복원하려면 직접 `set_stroke`로 되돌려야 해요.

## add_vertices / add_edges — 정점과 간선 추가

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)`는 새 정점을 부드럽게 '성장'시켜요(`positions=None`이면 그래프 중심에 배치되며, **실무에서는 거의 항상 `positions`를 주는 것이 좋아요**). `add_edges`에 등장하는 새 정점은 자동으로 생성돼요. 둘 다 추가된 정점과 간선의 `Group`을 **반환**해요.

### 추가/제거 매개변수

| 메서드 | 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | 필수 | 새 정점 이름 |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; 기본값은 그래프 중심 |
| add_vertices | labels | `bool \| dict` | `False` | 생성자 매개변수와 동일 |
| add_vertices | label_fill_color | `str` | `BLACK` | 레이블 색상 |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | 정점 클래스 |
| add_vertices | vertex_config | `dict \| None` | `None` | 정점 매개변수(그래프 기본값과 병합됨) |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | 정점에 직접 사용할 mobject |
| add_edges | *edges | `tuple` | 필수 | 간선 `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | 간선 클래스 |
| add_edges | edge_config | `dict \| None` | `None` | 공통 간선 매개변수 또는 `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | `add_vertices`로 전달됨(`positions`, `labels`, `vertex_config`, …) |

#### 예제: add — 정점과 간선 추가

정점 세 개와 간선 두 개의 링 그래프에서 먼저 새 정점 4에 연결된 간선이 자라나고, 그다음 고립된 정점 5를 추가한 뒤, 마지막으로 4와 5를 연결해요.

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        self.play = win.play   # 그래프의 동적 메서드는 내부에서 애니메이션을 재생하므로 먼저 "self.play"를 win.play에 연결
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # 시그니처 레이블
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # 레이블이 아래에서 페이드 인
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # 정점 세 개와 간선 두 개로 시작
            layout="circular", layout_scale=2.0,   # 원형 레이아웃
            labels=True, label_fill_color=BLACK,   # 숫자 정점 레이블
        )
        win.play(Create(g), run_time=0.6)   # 초기 그래프를 획 단위로 그림
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # 매개변수 "*edges" / "positions"
                                     labels=True), run_time=0.8)   # 새 간선이 새 정점 4와 함께 자라남
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # 매개변수 "*vertices"
                                         labels=True), run_time=0.6)   # 고립된 정점 5 하나만 추가
        win.play(g.animate.add_edges((4, 5)), run_time=0.5)   # 그다음 새 정점 4와 5 연결
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일:

- `add_edges((1, 4), positions=..., labels=True)`에는 아직 그래프에 없는 정점 4가 포함되어 있어요. 업스트림이 `positions`에 따라 이를 생성하므로 간선과 정점이 함께 부드럽게 자라나요.
- `add_vertices(5, ...)`는 레이블이 있는 고립된 정점 하나만 추가해요.
- 마지막으로 `add_edges((4, 5))`가 두 새 정점을 연결해요(`positions` 없이 새 정점을 추가하면 그래프 중심에 놓이지만, 여기서는 두 정점이 이미 존재하므로 선만 그려요).

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> 참고:
>
> - `add_edges`의 `**kwargs`는 모두 `add_vertices`로 전달돼요. 따라서 `add_edges(...)` 안에 `positions`, `labels`, `label_fill_color`를 적어도 똑같이 동작해요.
> - **2026-10-17 측정**: `.animate` 아래에서 그래프의 동적 메서드(add/remove/change_layout)는 `override_animate`를 거치며, 이는 `AnimationGroup`/`Uncreate`/`_MethodAnimation`을 반환하고 **`win.play`가 직접 재생**하며 `self.play`를 호출하지 **않아요**. 예제 첫 줄의 `self.play = win.play`는 안전을 위한 이중 연결이에요(실제로 연결해야 하는 것은 `move_camera` 같은 씬 메서드예요).

## remove_vertices / remove_edges — 정점과 간선 제거

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

정점을 제거하면 연결된 모든 간선도 함께 제거돼요. 간선을 제거하면 정점은 유지돼요. `g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)`는 `Uncreate` 애니메이션을 만들고 제거된 mobject의 `Group`을 **반환**해요.

| 메서드 | 매개변수 | 타입 | 설명 |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | 제거할 정점; 연결된 간선도 함께 제거됨 |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | 제거할 간선; 양 끝 정점은 유지됨 |

#### 예제: remove — 간선과 정점 제거

링 위의 정점 네 개에 현 `(1, 3)` 하나를 더한 그래프: 먼저 `remove_edges((1, 3))`가 현만 제거하고(전체가 페이드 아웃됨), 그다음 `remove_vertices(4)`가 정점 4를 제거해요(연결된 두 간선도 함께 사라짐).

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        self.play = win.play   # 그래프의 동적 메서드는 내부에서 애니메이션을 재생하므로 먼저 "self.play"를 win.play에 연결
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # 시그니처 레이블
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # 레이블이 아래에서 페이드 인
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # 링 위의 정점 네 개와 현 하나
            layout="circular", layout_scale=2.2,   # 원형 레이아웃
            labels=True, label_fill_color=BLACK,   # 숫자 정점 레이블
        )
        win.play(Create(g), run_time=0.8)   # 전체 그래프를 획 단위로 그림
        win.play(g.animate.remove_edges((1, 3)), run_time=0.5)   # 매개변수 "*edges": 간선만 제거하고 정점은 유지
        win.play(g.animate.remove_vertices(4), run_time=0.5)   # 매개변수 "*vertices": 정점과 연결된 간선 제거
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 간선 다섯 개짜리 그래프에서 먼저 가로지르는 현 `(1, 3)`이 사라지고 정점 네 개는 그대로 남아요. 그다음 정점 4를 제거하면 연결된 `(3, 4)`와 `(4, 1)` 간선도 함께 페이드 아웃돼요. '정점 제거는 간선까지 연쇄되고, 간선 제거는 정점을 건드리지 않는다'는 차이를 보여줘요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> 참고: 제거 후 **레이아웃은 자동으로 다시 계산되지 않아요**. 남은 정점은 있던 자리에 그대로 있어요. 다시 간격을 조정하려면 `change_layout`을 다시 호출해요.

## change_layout — 레이아웃 재배치

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

새 레이아웃에 따라 모든 정점을 새 위치로 `move_to`해요. 대개 '레이아웃 변환' 전환으로 `.animate`와 함께 사용하며, `self`를 **반환**해요(체이닝 가능).

### 매개변수

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| layout | 생성자와 동일 | `"spring"` | 새 레이아웃 |
| layout_scale | `float \| tuple` | `2` | 새 스케일 |
| layout_config | `dict \| None` | `None` | 레이아웃 알고리즘 매개변수 |
| partitions | `list[list] \| None` | `None` | `layout_config["partitions"]`에 병합됨 |
| root_vertex | `Hashable \| None` | `None` | `layout_config["root_vertex"]`에 병합됨 |

#### 예제: change_layout으로 레이아웃 반복 변환

정점 다섯 개의 링 그래프가 두 번의 레이아웃 변환을 연달아 거쳐요. `"spring"` 힘 기반 확산(seed 7 고정) 다음에, 손으로 작성한 좌표 딕셔너리 `{1: [-3.2, 0, 0], ...}`로 일직선 수평 배치를 해요.

```python
from real_time_manim import Scene, Graph, Text, VGroup, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM 창 생성
        win.scene = self   # "self"라는 manim 씬을 "win"이라는 RTM 창에 바인딩
        self.play = win.play   # 그래프의 동적 메서드는 내부에서 애니메이션을 재생하므로 먼저 "self.play"를 win.play에 연결
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # 페이지 제목
        win.play(Write(title), run_time=0.5)   # 제목 쓰기
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # 두 줄 시그니처 레이블
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # 레이블이 아래에서 페이드 인
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # 링 위의 정점 다섯 개
            layout="circular", layout_scale=2.2,   # 초기 원형 레이아웃
            labels=True, label_fill_color=BLACK,   # 숫자 정점 레이블
        )
        win.play(Create(g), run_time=0.6)   # 전체 그래프를 획 단위로 그림
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7}),   # 매개변수 "layout"
                 run_time=1.0)   # 모든 정점이 새 레이아웃으로 이동하고 간선이 따라옴
        win.play(g.animate.change_layout(
            {1: [-3.2, 0, 0], 2: [-1.6, 0, 0], 3: [0, 0, 0],   # 직접 작성한 좌표 딕셔너리도 유효한 레이아웃
             4: [1.6, 0, 0], 5: [3.2, 0, 0]}), run_time=1.0)   # 이번에는 다섯 정점을 수평으로 정렬
        win.play(Wait(0.6))   # 0.6초 대기
        win.close()   # RTM 창 닫기
```

이 코드가 하는 일: 정점 다섯 개의 링 그래프가 먼저 seed가 고정된 spring 힘 기반 레이아웃으로 변형돼요. 정점이 새 위치로 이동하고, 간선 updater가 각 선분을 끝점에 붙여 유지해요.

그다음 손으로 작성한 좌표 딕셔너리로 변형되어 다섯 점이 수평선으로 늘어나요. `layout`이 알고리즘 이름과 미리 만든 좌표를 모두 받는다는 것을 보여줘요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> 참고:
>
> - `change_layout`은 생성자와 정확히 같은 `layout`/`layout_config` 규칙을 받아요. `"spring"`/`"random"`은 `seed`를 고정해야 하고, `"circular"` 같은 결정적 레이아웃에 `seed`를 넘기면 `TypeError`가 발생해요. 또한 직접 작성한 좌표 딕셔너리의 키는 **그래프의 모든 정점을 포함해야 해요**.
> - 두 엔진의 좌표가 프레임마다 일치하려면 무작위 레이아웃 seed를 하나도 빠뜨리면 안 돼요.

## 기타 그래프 세부 사항

| 항목 | 설명 |
| --- | --- |
| `Graph.update_edges(graph)` | 업데이터 본문: 각 간선의 끝점을 두 정점의 현재 위치로 재설정함. `add_updater`에 의해 자동 연결되며, **직접 호출하지 마세요** |
| `Graph.vertices` / `.edges` / `._layout` | 공개 속성: 정점 딕셔너리, 간선 딕셔너리 `{(u,v): mobject}`, 현재 레이아웃 좌표 |
| 수동 정점 재배치 | `g[v].move_to(...)`로 직접 옮기면 간선은 따라오지만, `_layout`은 동기화되지 않아요(`change_layout`만이 전체를 다시 계산해요) |
| `LayoutFunction` (Protocol) | 사용자 지정 레이아웃 함수는 순수 함수여야 하며 `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` 시그니처를 따라야 하고, 전달된 그래프를 변경하면 안 돼요 |
| 그래프 동적 메서드와 RTM | `add_vertices`/`remove_vertices`/`change_layout`의 `.animate` 버전은 `_AnimationBuilder`로 만들어지고 **`win.play`가 직접 재생**해요. 측정 결과 `self.play`를 다시 호출하지 **않아요**. 예제 첫 줄의 `self.play = win.play`는 안전을 위한 이중 연결이에요(`move_camera` 같은 씬 메서드만 실제로 필요해요. add/remove 예제의 첫 줄 참고) |

---

관련: [그래프와 DiGraph](01-Graph-and-DiGraph.md) · [벡터장과 유선](02-Vector-Fields-and-Streamlines.md) · [유선](02b-StreamLines.md)