# グラフの編集とレイアウト変換

`GenericGraph` はインデックスアクセスに加え、`.animate` 対応の追加/削除/レイアウトメソッド一式を提供し、いずれも `win.play(g.animate.xxx(...))` で滑らかにアニメーションできます。RTM には専用のグラフレンダラーはなく、汎用ベクトルフォールバックを経由します。テストでは、頂点と辺のインデックス参照、頂点/辺の追加、頂点/辺の削除、レイアウトの繰り返し変更がすべて動作します（以下のサンプル参照）。

## g[k] — 頂点/辺のインデックス参照

### GenericGraph.__getitem__（RTM 汎用ベクトルフォールバックレンダリング）

```python
GenericGraph.__getitem__(k: Hashable | tuple[Hashable, Hashable]) -> Mobject
```

`g[頂点名]` は頂点 mobject を取得し、`g[(u, v)]` は辺 mobject を取得します。これがアクセスの最も一般的な方法です（単一頂点/単一辺のアニメーションには `.animate` と組み合わせます）。未知のキーは `ValueError` を送出します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `Hashable` | 頂点名。頂点 mobject を取得します |
| `k` | `tuple[Hashable, Hashable]` | `(u, v)` の辺タプル。辺 mobject を取得します |

#### サンプル: getitem による頂点と辺の取得

リング上の4頂点: まず `g[2].animate.shift(...)` で頂点2を移動し（その辺は自動的に追従）、次に `g[(1, 2)].animate.set_stroke(...)` で (1,2) 辺を太くしてオレンジ色に変えます。

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, ORANGE, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetItemDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01b-Graph-getitem", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す
        lab = Text("g[2].animate.shift(...)   g[(1,2)].animate.set_stroke(...)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # シグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # ラベルが下からフェードイン
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1)],   # リング上の4頂点
            layout="circular", layout_scale=2.2,             # 円形レイアウト
            labels=True, label_fill_color=BLACK,             # 数値の頂点ラベル
        )
        win.play(Create(g), run_time=0.8)   # グラフ全体を一本ずつ描画
        win.play(g[2].animate.shift(UP + LEFT), run_time=0.8)   # 引数 "k": 頂点2を移動。その辺は自動的に追従
        win.play(g[(1, 2)].animate.set_stroke(ORANGE, width=8), run_time=0.5)   # 引数 "k": (1,2) 辺を太くして色を変える
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

「このコードの動作」: まず4頂点のリンググラフを一本ずつ描画し、次に頂点2を左上に1ステップ移動します。各辺はアップデーターを保持しており、端点に自動的に追従します。

次に `(1, 2)` 辺を幅8に太くしてオレンジ色に変え、辺を正確にインデックス参照して個別にアニメーションできることを示します。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-getitem.mp4" controls width="560"></video>

> 注意: インデックス参照は**同じ mobject 自体**を返します（コピーではありません）。したがって、それに適用する `.animate` はグラフに直接作用します。変更後に元に戻すには、自分で `set_stroke` で戻してください。

## add_vertices / add_edges — 頂点と辺の追加

### GenericGraph.add_vertices / add_edges

```python
GenericGraph.add_vertices(*vertices: Hashable, positions: dict | None = None, labels: bool | dict = False, label_fill_color: str = BLACK, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None)
GenericGraph.add_edges(*edges: tuple[Hashable, Hashable], edge_type: type[Mobject] = Line, edge_config: dict | None = None, **kwargs)
```

`g.animate.add_vertices(...)` は新しい頂点を滑らかに「成長」させます（`positions=None` の場合はグラフ中心に配置され、**実際にはほとんどの場合 `positions` を与えるべきです**）。`add_edges` 内に現れる新しい頂点は自動的に作成されます。どちらも追加された頂点と辺の `Group` を**返します**。

### 追加/削除の引数

| メソッド | 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- | --- |
| add_vertices | *vertices | `Hashable` | required | 新しい頂点名 |
| add_vertices | positions | `dict \| None` | `None` | `{vertex: [x,y,z]}`; 既定はグラフ中心 |
| add_vertices | labels | `bool \| dict` | `False` | コンストラクタ引数と同じ |
| add_vertices | label_fill_color | `str` | `BLACK` | ラベルの色 |
| add_vertices | vertex_type | `type[Mobject]` | `Dot` | 頂点クラス |
| add_vertices | vertex_config | `dict \| None` | `None` | 頂点パラメータ（グラフの既定値とマージ） |
| add_vertices | vertex_mobjects | `dict \| None` | `None` | 頂点に直接使用する mobject |
| add_edges | *edges | `tuple` | required | 辺 `(u, v)` |
| add_edges | edge_type | `type[Mobject]` | `Line` | 辺クラス |
| add_edges | edge_config | `dict \| None` | `None` | 共通の辺パラメータ、または `{(u,v): kwargs}` |
| add_edges | **kwargs | - | - | `add_vertices` に転送（`positions`、`labels`、`vertex_config`、…） |

#### サンプル: add — 頂点と辺の追加

3頂点2辺のリンググラフは、まず新しい頂点4につながる辺を成長させ、次に孤立頂点5を追加し、最後に4と5を接続します。

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphAddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # グラフの動的メソッドは内部でアニメーションを再生するため、最初に "self.play" を win.play に結線する
        title = Text("01b-Graph-add", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す
        lab = Text("g.animate.add_edges((1,4), positions=..., labels=True)",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # シグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # ラベルが下からフェードイン
        g = Graph(
            [1, 2, 3], [(1, 2), (2, 3)],   # 3頂点と2辺で開始
            layout="circular", layout_scale=2.0,   # 円形レイアウト
            labels=True, label_fill_color=BLACK,   # 数値の頂点ラベル
        )
        win.play(Create(g), run_time=0.6)   # 初期グラフを一本ずつ描画
        win.play(g.animate.add_edges((1, 4), positions={4: [3.2, 1.2, 0]},   # 引数 "*edges" / "positions"
                                     labels=True), run_time=0.8)   # 新しい辺が新しい頂点4と一緒に成長する
        win.play(g.animate.add_vertices(5, positions={5: [3.2, -1.4, 0]},   # 引数 "*vertices"
                                         labels=True), run_time=0.6)   # 孤立頂点5のみを追加
        win.play(g.animate.add_edges((4, 5)), run_time=0.5)   # 次に新しい頂点4と5を接続
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

「このコードの動作」:

- `add_edges((1, 4), positions=..., labels=True)` にはまだグラフに存在しない頂点4が含まれており、上流が `positions` に従って頂点を作成するため、辺と頂点が滑らかに一緒に成長します。
- `add_vertices(5, ...)` はラベル付きの孤立頂点を1つだけ追加します。
- 最後に `add_edges((4, 5))` が2つの新しい頂点を接続します（`positions` がない場合、新しい頂点はグラフ中心に配置されますが、ここでは両方の頂点が既に存在するため、線を引くだけです）。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-add.mp4" controls width="560"></video>

> 注意:
>
> - `add_edges` の `**kwargs` はすべて `add_vertices` に転送されます。したがって、`add_edges(...)` 内に `positions`、`labels`、`label_fill_color` を書いても同様に機能します。
> - **2026-10-17 測定**: `.animate` によるグラフの動的メソッド（add/remove/change_layout）は `override_animate` を経由し、`AnimationGroup`/`Uncreate`/`_MethodAnimation` を返します。これらは **`win.play` によって直接再生され**、`self.play` を**呼び出しません**。サンプル先頭の `self.play = win.play` は念のための結線です（実際に結線が必要なのは `move_camera` のようなシーンメソッドです）。

## remove_vertices / remove_edges — 頂点と辺の削除

### GenericGraph.remove_vertices / remove_edges

```python
GenericGraph.remove_vertices(*vertices: Hashable)
GenericGraph.remove_edges(*edges: tuple[Hashable, Hashable])
```

頂点を削除すると、それに接続するすべての辺も削除されます。辺を削除しても頂点は残ります。`g.animate.remove_vertices(...)` / `g.animate.remove_edges(...)` は `Uncreate` アニメーションを生成し、削除された mobject の `Group` を**返します**。

| メソッド | 引数 | 型 | 説明 |
| --- | --- | --- | --- |
| remove_vertices | *vertices | `Hashable` | 削除する頂点。接続する辺も削除されます |
| remove_edges | *edges | `tuple[Hashable, Hashable]` | 削除する辺。両端点の頂点は保持されます |

#### サンプル: remove — 辺と頂点の削除

リング上の4頂点に弦 `(1, 3)` が1本加わっています。まず `remove_edges((1, 3))` で弦だけを削除し（全体がフェードアウト）、次に `remove_vertices(4)` で頂点4を削除します（その2本の辺も一緒に消えます）。

```python
from real_time_manim import Scene, Graph, Text, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # グラフの動的メソッドは内部でアニメーションを再生するため、最初に "self.play" を win.play に結線する
        title = Text("01b-Graph-remove", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す
        lab = Text("g.animate.remove_edges((1,3))  then  g.animate.remove_vertices(4)",
                   font_size=24, color=GREY_B).next_to(title, DOWN, buff=0.3)   # シグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # ラベルが下からフェードイン
        g = Graph(
            [1, 2, 3, 4], [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)],   # リング上の4頂点に弦1本
            layout="circular", layout_scale=2.2,   # 円形レイアウト
            labels=True, label_fill_color=BLACK,   # 数値の頂点ラベル
        )
        win.play(Create(g), run_time=0.8)   # グラフ全体を一本ずつ描画
        win.play(g.animate.remove_edges((1, 3)), run_time=0.5)   # 引数 "*edges": 辺のみを削除し、頂点は保持
        win.play(g.animate.remove_vertices(4), run_time=0.5)   # 引数 "*vertices": 頂点とその接続辺を削除
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

「このコードの動作」: 5辺のグラフはまず交差する弦 `(1, 3)` を失い、4つの頂点はすべて無傷で残ります。次に頂点4を削除すると、それに接続する `(3, 4)` と `(4, 1)` の辺も一緒にフェードアウトします。これは「頂点の削除は接続辺に波及する」ことと「辺の削除は頂点をそのままにする」ことの違いを示しています。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-remove.mp4" controls width="560"></video>

> 注意: 削除後、**レイアウトは自動的に再計算されません**。残った頂点はその場に留まります。再配置するには `change_layout` を呼び出してください。

## change_layout — レイアウト変更

### GenericGraph.change_layout

```python
GenericGraph.change_layout(layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict[str, Any] | None = None, partitions: list[list[Hashable]] | None = None, root_vertex: Hashable | None = None) -> Graph
```

新しいレイアウトに従って各頂点を `move_to` で新しい位置へ移動します。通常は `.animate` と組み合わせて「レイアウト変換」トランジションとして使用します。**`self` を返します**（チェーン可能）。

### 引数

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| layout | same as constructor | `"spring"` | 新しいレイアウト（コンストラクタと同じ） |
| layout_scale | `float \| tuple` | `2` | 新しいスケール |
| layout_config | `dict \| None` | `None` | レイアウトアルゴリズムのパラメータ |
| partitions | `list[list] \| None` | `None` | `layout_config["partitions"]` にマージ |
| root_vertex | `Hashable \| None` | `None` | `layout_config["root_vertex"]` にマージ |

#### サンプル: change_layout によるレイアウトの繰り返し変換

5頂点のリンググラフが連続して2回のレイアウト変換を行います。まず `"spring"` の力指向展開（シード7固定）、次に手書きの座標辞書 `{1: [-3.2, 0, 0], ...}` による水平一列配置です。

```python
from real_time_manim import Scene, Graph, Text, VGroup, \
    BLACK, YELLOW, GREY_B, UP, DOWN, LEFT, \
    Write, FadeIn, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphChangeLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # グラフの動的メソッドは内部でアニメーションを再生するため、最初に "self.play" を win.play に結線する
        title = Text("01b-Graph-change_layout", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す
        lab = VGroup(
            Text('g.animate.change_layout("spring", layout_config={"seed":7})',
                 font_size=26, color=GREY_B),
            Text("g.animate.change_layout({1:[-3.2,0,0], ...})  # manual",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # 2行のシグネチャラベル
        win.play(FadeIn(lab, shift=DOWN), run_time=0.3)   # ラベルが下からフェードイン
        g = Graph(
            [1, 2, 3, 4, 5], [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)],   # リング上の5頂点
            layout="circular", layout_scale=2.2,   # 初期の円形レイアウト
            labels=True, label_fill_color=BLACK,   # 数値の頂点ラベル
        )
        win.play(Create(g), run_time=0.6)   # グラフ全体を一本ずつ描画
        win.play(g.animate.change_layout("spring", layout_config={"seed": 7}),   # 引数 "layout"
                 run_time=1.0)   # 各頂点が新しいレイアウトへ移動し、辺が追従
        win.play(g.animate.change_layout(
            {1: [-3.2, 0, 0], 2: [-1.6, 0, 0], 3: [0, 0, 0],   # 手書きの座標辞書も有効なレイアウト
             4: [1.6, 0, 0], 5: [3.2, 0, 0]}), run_time=1.0)   # 今回は5頂点を水平に並べる
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

「このコードの動作」: 5頂点のリンググラフはまず、シード付きスプリング力指向レイアウトへ変形します。頂点は新しい位置へ平行移動し、辺のアップデーターが各セグメントを端点に接続し続けます。

次に手書きの座標辞書へ変形し、5つの点を水平な直線に引き伸ばします。これにより `layout` がアルゴリズム名と既成の座標の両方を受け付けることが示されます。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01b-Graph-Editing-and-Layout-change_layout.mp4" controls width="560"></video>

> 注意:
>
> - `change_layout` はコンストラクタとまったく同じ `layout`/`layout_config` ルールを受け付けます。`"spring"`/`"random"` は `seed` を固定する必要があり、`"circular"` のような決定的レイアウトに `seed` を渡すと `TypeError` が送出されます。また、手書きの座標辞書のキーは**グラフ内のすべての頂点を網羅**している必要があります。
> - 両エンジンの座標をフレームごとに一致させるには、ランダムレイアウトのシードを1つも省略してはいけません。

## その他のグラフ理論詳細

| 項目 | 説明 |
| --- | --- |
| `Graph.update_edges(graph)` | アップデーター本体: 各辺の端点をその2つの頂点の現在位置にリセットします。`add_updater` によって自動的に接続されるため、**手動で呼び出さないでください** |
| `Graph.vertices` / `.edges` / `._layout` | 公開属性: 頂点辞書、辺辞書 `{(u,v): mobject}`、現在のレイアウト座標 |
| 手動での頂点再配置 | `g[v].move_to(...)` で直接移動し、辺も追従します。ただし `_layout` は同期されません（`change_layout` のみが一括して再計算します） |
| `LayoutFunction` (プロトコル) | カスタムレイアウト関数は純粋な `(graph, scale=2, **kwargs) -> dict[node, np.ndarray(3)]` であり、渡されたグラフを変更してはいけません |
| グラフ動的メソッドとRTM | `add_vertices`/`remove_vertices`/`change_layout` の `.animate` バージョンは `_AnimationBuilder` によって構築され、**`win.play` によって直接再生されます**。測定では `self.play` へのコールバックは**行われません**。サンプル先頭の `self.play = win.play` は念のための結線です（実際に必要になるのは `move_camera` のようなシーンメソッドのみです。add/remove サンプルの先頭行を参照） |

---

関連: [グラフと DiGraph](01-Graph-and-DiGraph.md) · [ベクトル場と流線](02-Vector-Fields-and-Streamlines.md) · [StreamLines](02b-StreamLines.md)