# 그래프 이론: Graph와 DiGraph

`Graph`(무방향)와 `DiGraph`(방향)는 모두 "정점 + 간선" 그래프 객체예요. 내부적으로 networkx가 위상 구조를 저장하고, 각 간선은 자체 updater를 가져 정점을 따라가요. 따라서 그린 후에도 정점을 계속 움직일 수 있어요. RTM에는 전용 그래프 렌더러가 없고, 일반 벡터 fallback 경로를 통해 렌더링돼요. 테스트에서 `Create`의 획 단위 그리기, 레이블, 화살촉, 레이아웃 애니메이션이 모두 동작했어요(아래 예제 참고).

## Graph — 무방향

### class Graph (RTM 일반 벡터 fallback 렌더링)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

정점은 해시 가능한 임의의 객체이고 간선은 `(u, v)` 튜플이에요(무방향 그래프에서는 순서가 중요하지 않아요). 모든 간선이 updater를 가지므로 정점이 움직이면 간선도 자동으로 따라가요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | required | 정점 이름 목록; 해시 가능한 임의의 값(**담을 수 있음** — 숫자, 문자열 모두 가능); 정점 이름이 중복되면 `ValueError`를 던져요 |
| `edges` | `Sequence[tuple]` | required | 간선 목록, 각 항목은 `(u, v)`; 순서는 무관해요 |
| `labels` | `bool \| dict` | `False` | `True`이면 `MathTex(정점 이름)`으로 레이블을 붙여요(**LaTeX/Typst 필요**); `{정점: label_mobject}`를 전달할 수도 있는데, 이 경우 **모든 정점을 반드시 포함해야** 해요 — 하나라도 빠지면 `LabeledDot`이 누락된 레이블에서 충돌해요(업스트림 동작) |
| `label_fill_color` | `str` | `BLACK` | 레이블 색상, `labels=True`일 때만 적용돼요; 기본 흰색 `Dot` 정점에서는 `BLACK`이 가장 선명해요 |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | 레이아웃 이름 / 직접 작성한 좌표 dict / 사용자 정의 레이아웃 함수; 아래 치트 시트를 참고하세요 |
| `layout_scale` | `float \| tuple` | `2` | 자동 레이아웃 좌표가 `[-scale, scale]` 범위에 들어가요; 튜플 형태 `(sx, sy)`는 축별로 스케일링해요 |
| `layout_config` | `dict \| None` | `None` | 레이아웃 알고리즘으로 전달되는 키워드 인수; **키는 해당 레이아웃 함수가 받아들여야 해요** (`{"seed": ...}`는 `spring`/`random` 같은 무작위 레이아웃에서만 소비돼요. `circular`/`kamada_kawai`에 전달하면 `TypeError`가 발생해요) |
| `vertex_type` | `type[Mobject]` | `Dot` | 정점 mobject 클래스; 레이블이 있으면 자동으로 `LabeledDot`으로 전환돼요 |
| `vertex_config` | `dict \| None` | `None` | 이중 용도: **공통 매개변수** dict(예: `{"radius": 0.16, "color": YELLOW}`) 또는 `{정점: kwargs}` 정점별 재정의; 두 가지를 섞을 수 있어요(키가 정점 이름이면 정점별 재정의로 동작해요) |
| `vertex_mobjects` | `dict \| None` | `None` | 각 정점이 사용할 기존 mobject를 직접 지정해요(최우선 순위) |
| `edge_type` | `type[Mobject]` | `Line` | 간선 클래스; **반드시 `Line`의 서브클래스여야** 해요(그렇지 않으면 updater가 깨져요); 테스트에서 `DoubleArrow`는 동작하고, `CurvedArrow`는 `Line` 서브클래스가 아니어서 `TypeError`가 발생해요 |
| `partitions` | `Sequence[Sequence] \| None` | `None` | `layout="partite"`일 때의 열 정점들; 어떤 열에도 나열되지 않은 정점은 오른쪽 끝에 자체 열로 배치돼요 |
| `root_vertex` | `Hashable \| None` | `None` | `layout="tree"`일 때의 루트 정점 |
| `edge_config` | `dict \| None` | `None` | `vertex_config`와 같은 이중 용도: 공통 간선 매개변수 / `{(u,v): kwargs}` 간선별 재정의(무방향 그래프에서는 키의 양방향 모두 허용돼요) |

**반환**: `Graph` 인스턴스(`VMobject`이며, 직접 `Create`/`add`할 수 있어요).

#### 예제: vertex_config / edge_config 항목별 사용자 정의

`vertex_config` / `edge_config`는 둘 다 "공통 매개변수 + 항목별 재정의"의 이중 용도 dict예요. 공통 키는 모든 정점/간선에 적용되고, 정점 이름이나 `(u, v)` 간선 튜플을 키로 하는 항목은 해당 항목만 재정의해요.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # two-line parameter summary
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # label fades in from below
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # five vertices
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # six edges
            layout="circular", layout_scale=2.4,               # circular layout, scaled up a bit
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # common vertex style
                           3: {"color": RED, "radius": 0.26}}, # vertex 3 overridden individually
            edge_config={"stroke_width": 5, "color": BLUE,     # common edge style
                         (1, 3): {"stroke_width": 10,          # this edge overridden individually
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # close the RTM window
```

이 코드가 하는 일: 정점 다섯 개, 간선 여섯 개의 고리 그래프를 만들어요 — 모든 정점은 반지름 0.16의 노란 점이고(정점 3은 더 큰 빨간 점으로 재정의), 모든 간선은 너비 5의 파란 선이에요(`(1, 3)` 간선은 너비 10의 주황 선으로 재정의). `labels`에는 작은 검은 숫자 레이블용으로 `{vertex: MathTex(..., font_size=20)}`을 전달해 숫자가 정점의 가장자리를 번지리지 않고 정점 안에 또렷이 들어가요; `g.move_to(DOWN * 0.75)`는 그래프 전체를 아래로 옮겨 두 헤더 줄과 겹치지 않게 해요. `Create`는 그래프 전체를 획 단위로 그려요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> 참고:
>
> - `vertex_config`/`edge_config`의 "항목별 재정의" 항목은 **병합이 아니라 전체 교체**예요 — 어떤 정점에 `{color: RED}`를 쓰면 공통 `radius`가 더 이상 그 정점에 적용되지 않아요.
> - `labels=True`의 기본값은 큰 `MathTex` 숫자라서 정점이 작으면 간선을 덮거나 캡션과 충돌할 수 있어요; 예제처럼 `labels={vertex: MathTex(..., font_size=20)}`을 전달해 작은 레이블로 만들고, 밝은 점 위에는 검은 텍스트를 쓰며, 레이블 색을 정점 색과 같게 설정하지 마세요.

### layout — 레이아웃(12개 값 치트 시트)

`layout`은 정점 배치를 결정해요. 대부분의 값은 networkx의 동명 레이아웃 알고리즘이고, `layout_config`는 그 알고리즘의 키워드 인수를 전달해요.

| layout 값 | 형태 | 대표적인 `layout_config` | 테스트 여부 |
| --- | --- | --- | --- |
| `"spring"`(기본값) | Fruchterman-Reingold 힘 기반, 균형 잡힌 분포 | `{"k":..., "seed":...}` (`seed` 허용) | 예제에서 테스트됨 |
| `"circular"` | 정점을 원 위에 균등하게 배치 | - (`seed`를 받지 않음) | 예제에서 테스트됨 |
| `"partite"` | `partitions`에 따라 세로 열로 분할(신경망 레이어에 흔함) | 생성자의 `partitions` 필요 | 예제에서 테스트됨 |
| `"kamada_kawai"` | 주어진 그래프 거리를 최대한 보존 | `{"dist": {u:{v:d}}}` | 생성 테스트 통과, 별도 클립 없음 |
| `"planar"` | 평면 레이아웃, 간선 교차 최소화(비평면 그래프에서는 예외 발생) | - | 위와 같음 |
| `"random"` | 무작위 산포 | `{"seed": 0}` (`seed` 허용) | 위와 같음 |
| `"shell"` | 동심 레이어 | `{"nlist": [[...], [...]]}` | 위와 같음 |
| `"spectral"` | 그래프 라플라시안 고유벡터 투영 | - | 위와 같음 |
| `"spiral"` | 나선 | - | 위와 같음 |
| `"tree"` | 계층형 트리 | `root_vertex` 필요, 선택적으로 `{"vertex_spacing", "orientation": "down"}` | 위와 같음 |
| `{vertex: [x,y,z]}` | 직접 작성한 좌표 dict | - | 위와 같음 |
| `callable` | 사용자 정의 레이아웃 함수, 시그니처 `(nx_graph, scale=2, **kwargs) -> dict` | `layout_config`로 사용자 매개변수 전달 | 위와 같음 |

#### 예제: 세 가지 레이아웃 비교

같은 그래프에서 `layout`만 바꾼 것: `"circular"`는 고리, `"spring"`은 힘 기반(`layout_config={"seed": 7}`로 무작위 결과를 고정해 두 엔진이 프레임 단위로 일치), `"partite"`는 `partitions`에 따라 두 열로 분할.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # layout name: switch to "spring" for the force-directed spread, "partite" is shown in the variant below
    PARTITIONS = None     # columns for the "partite" layout; leave None for other layouts
    CONFIG = {}           # "layout_config": layout algorithm kwargs (e.g. spring's random seed)

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # current layout name
        lab.next_to(title, DOWN, buff=0.35)   # place the label right below the title
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # label fades in from below
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # vertices: any hashable value
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # edges: (u, v) tuples
            layout=self.LAYOUT,                                        # parameter "layout"
            layout_config=self.CONFIG,                                 # parameter "layout_config"
            partitions=self.PARTITIONS,                                # parameter "partitions"
            labels=True,                                               # parameter "labels"
            label_fill_color=BLACK,                                    # parameter "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # close the RTM window
```

이 코드가 하는 일: 같은 정점 여섯 개, 간선 일곱 개의 그래프를 `layout` 매개변수만 바꿔 세 번 그려요:

- `"circular"`: 정점이 원 위에 균등하게 놓여요(1→4 현이 중심을 가로질러요).
- `"spring"`: 힘 기반 무작위 분포(재현성을 위해 시드 7 고정).
- `"partite"`: `[[1,2,3],[4,5,6]]`을 왼쪽·오른쪽 열로 배치하고 그 사이에 간선을 그어요.

세 클립이 하나의 영상으로 이어져요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> 참고: `"spring"` / `"random"` 같은 무작위 레이아웃은 **반드시 `layout_config`에서 `seed`를 고정해야** 해요. 그렇지 않으면 실행할 때마다 좌표가 달라져요. `"circular"` / `"kamada_kawai"` 같은 결정론적 레이아웃은 `seed`를 받지 않으며, 전달하면 `TypeError`가 발생해요.

## DiGraph — 방향

### class DiGraph (RTM 일반 벡터 fallback 렌더링, 화살촉 updater 동작)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

방향 그래프: `(u, v)`는 `u`에서 `v`로 향하는 화살을 의미하고, 간선은 생성 시 자동으로 `add_tip()`을 받아요. 생성자 매개변수는 `Graph`와 동일하며, 두 가지만 달라요. 간선이 자체 화살촉을 가지며(정점 순서가 중요해요), 간선 updater가 매 프레임 화살촉을 재배치해 변형을 방지해요.

**반환**: `DiGraph` 인스턴스.

`DiGraph`에만 고유한 것은 `edge_config` 안의 `tip_config`예요:

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}`(기본 화살촉) | 화살촉 구성; 키에는 `tip_shape`(화살촉 모양 클래스), `tip_length`(길이), `tip_width`(너비)가 있어요; 공통 수준에서 설정하거나 특정 간선의 dict에 작성해 간선별로 재정의할 수 있어요 |

#### 예제: tip_config 화살촉 크기

같은 방향 그래프를 두 번 렌더링: 기본 화살촉과 `tip_config={"tip_length": 0.3, "tip_width": 0.26}`으로 한 단계 키운 화살촉.

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # tip config: None uses the default size, {...} enlarges the tip one notch

    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # show the current tip config
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # label fades in from below
        d = DiGraph(
            [1, 2, 3, 4],                               # vertices
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # directed edges: u points to v
            layout="circular", layout_scale=2.2,        # circular layout
            labels=True,                                # parameter "labels"
            label_fill_color=BLACK,                     # parameter "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # common edge style
                         "tip_config": self.TIP or {}},        # parameter "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # close the RTM window
```

이 코드가 하는 일: 정점 네 개의 고리 방향 그래프; 다섯 개의 방향 간선(`3→4→1`과 교차하는 `1→3` 포함)은 모두 너비 5의 진한 파란 선이고, 화살촉은 `tip_config`로 제어돼요. 비교용 두 구간: 첫 번째는 기본 화살촉을, 두 번째는 `tip_length`/`tip_width`를 0.3/0.26으로 키워 화살촉이 확실히 굵어져요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> 참고:
>
> - DiGraph의 간선 updater는 매 프레임 `pop_tips()` 후 `add_tip()`을 수행해 화살촉을 재배치해요 — 그래서 정점을 움직이거나 레이아웃을 바꿔도 화살촉이 눌려 변형되지 않아요. 이것이 Graph보다 한 레이어 더 드는 이유이기도 해요.
> - "화살표가 양방향인 무방향 그래프"를 그리려면 그냥 `Graph(..., edge_type=DoubleArrow)`를 쓰면 돼요(`CurvedArrow`는 `Line` 서브클래스가 아니어서 `TypeError`가 발생해요).

## from_networkx — networkx 그래프에서 빌드

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # classmethod
```

기존 networkx 그래프를 곧바로 `Graph`/`DiGraph`로 바꿔요(`Graph.from_networkx`는 무방향, `DiGraph.from_networkx`는 방향). `**kwargs`(`layout`, `labels`, `vertex_config`, …)는 생성자의 것과 정확히 같아요.

| 매개변수 | 타입 | 기본값 | 설명 |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | required | 기존 networkx 그래프 객체 |
| `**kwargs` | — | — | `Graph`/`DiGraph` 생성자로 전달돼요; 허용되는 키는 생성자 매개변수 표와 일치해요 |

**반환**: 호출한 클래스에 따라 결정돼요(`Graph.from_networkx` → `Graph`).

#### 예제: from_networkx로 바퀴 그래프 가져오기

`nx.wheel_graph(7)`은 networkx 내장 바퀴 그래프예요(중심 0이 바깥 고리 1–6과 연결). 이를 곧바로 manim 그래프로 변환하고 시드가 고정된 spring 레이아웃으로 펼쳐요.

```python
import networkx as nx
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class FromNetworkxDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # create an RTM window
        win.scene = self   # bind the manim scene named "self" to the RTM window named "win"
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # page title
        win.play(Write(title), run_time=1.0)   # write out the title
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # parameter summary
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # label fades in from below
        nxg = nx.wheel_graph(7)   # networkx wheel graph: center 0 plus outer ring 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # the existing networkx graph
            layout="spring", layout_config={"seed": 5},          # layout name and random seed
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # common vertex style
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # close the RTM window
```

이 코드가 하는 일: 먼저 networkx로 정점 7개, 간선 12개의 바퀴 그래프를 만들어요(중심점 하나 더하기 바깥 고리 여섯 점). 그런 다음 `Graph.from_networkx(...)`로 한 번에 manim 그래프로 변환해요: spring 레이아웃(시드 5로 결과 고정), 작은 초록 정점, 0–6의 작은 검은 숫자 레이블; `g.move_to(DOWN * 0.65)`는 그래프 전체를 아래로 옮겨 숫자가 이웃 정점을 붐비거나 헤더에 닿지 않게 해요. `Create`가 획 단위로 그려요.

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> 참고: `from_networkx`는 문법적 편의일 뿐이에요. 최종적으로 `Graph(...)`/`DiGraph(...)` 생성자를 거치므로, 생성자 매개변수 표의 모든 함정(레이아웃 시드, 레이블 dict의 전체 포함 요구 등)이 똑같이 적용돼요.

---

관련: [그래프 편집과 레이아웃](01b-그래프-편집-및-레이아웃-변환.md) · [벡터장과 유선](02-벡터장-ArrowVectorField와-VectorField.md) · [StreamLines](02b-StreamLines.md)