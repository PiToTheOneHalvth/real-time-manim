# グラフ理論: Graph と DiGraph

`Graph` (無向) と `DiGraph` (有向) はどちらも「頂点 + 辺」のグラフオブジェクトです。内部的には networkx がトポロジを保持し、各辺は自身のアップデータを持ち、頂点に追従します。つまり、描画後も頂点を動かし続けることができます。RTM には専用のグラフレンダラーはなく、汎用ベクターフォールバックを経由します。テストでは、`Create` によるストロークごとの描画、ラベル、矢印の先端、レイアウトアニメーションがすべて動作します（以下のサンプルを参照）。

## Graph — 無向グラフ

### class Graph (RTM 汎用ベクターフォールバックレンダリング)

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

頂点は任意のハッシュ可能なオブジェクトで、辺は `(u, v)` のタプルです（無向グラフでは順序は重要ではありません）。各辺はアップデータを持ち、頂点が動くと自動的に追従します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | 必須 | 頂点名のリスト。**任意のハッシュ可能な値**（数値、文字列どちらも可）を保持できます。重複する頂点名は `ValueError` を発生させます |
| `edges` | `Sequence[tuple]` | 必須 | 辺のリスト。各項目は `(u, v)`。順序は無関係 |
| `labels` | `bool \| dict` | `False` | `True` の場合は `MathTex(頂点名)` でラベル付け（**LaTeX/Typst が必要**）。`{頂点: ラベルモブジェクト}` の辞書を渡すこともできますが、**すべての頂点を網羅する必要があります**。1つでも欠けると `LabeledDot` が欠落ラベルでクラッシュします（上流の挙動） |
| `label_fill_color` | `str` | `BLACK` | ラベルの色。`labels=True` の場合のみ。デフォルトの白い `Dot` 頂点では `BLACK` が最も鮮明です |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | レイアウト名 / 手書き座標辞書 / カスタムレイアウト関数。以下のチートシートを参照 |
| `layout_scale` | `float \| tuple` | `2` | 自動レイアウト座標は `[-scale, scale]` の範囲になります。タプル形式 `(sx, sy)` は軸ごとにスケーリングします |
| `layout_config` | `dict \| None` | `None` | レイアウトアルゴリズムに渡されるキーワード引数。**キーはそのレイアウト関数が受け付けるものでなければなりません**（`{"seed": ...}` は `spring`/`random` などのランダムレイアウトのみが受け付けます。`circular`/`kamada_kawai` に渡すと `TypeError` になります） |
| `vertex_type` | `type[Mobject]` | `Dot` | 頂点のモブジェクトクラス。ラベルが存在する場合は自動的に `LabeledDot` に切り替わります |
| `vertex_config` | `dict \| None` | `None` | 二重用途: **共通パラメータ**の辞書（例: `{"radius": 0.16, "color": YELLOW}`）、または `{頂点: kwargs}` の頂点ごとの上書き。両者を混在させることもできます（頂点名であるキーは頂点ごとの上書きとして機能します） |
| `vertex_mobjects` | `dict \| None` | `None` | 各頂点が使用する既存のモブジェクトを直接指定します（最優先） |
| `edge_type` | `type[Mobject]` | `Line` | 辺のクラス。**`Line` のサブクラスでなければなりません**（そうでないとアップデータが壊れます）。テストでは `DoubleArrow` が動作します。`CurvedArrow` は `Line` のサブクラスではないため `TypeError` になります |
| `partitions` | `Sequence[Sequence] \| None` | `None` | `layout="partite"` のための列頂点。どの列にも含まれない頂点は独自の右端の列になります |
| `root_vertex` | `Hashable \| None` | `None` | `layout="tree"` のためのルート頂点 |
| `edge_config` | `dict \| None` | `None` | `vertex_config` と同じ二重用途: 共通の辺パラメータ / `{(u,v): kwargs}` の辺ごとの上書き（無向グラフではキーの両方向が受け付けられます） |

**戻り値**: `Graph` インスタンス（`VMobject`、直接 `Create`/`add` 可能）。

#### サンプル: vertex_config / edge_config を項目ごとにカスタマイズ

`vertex_config` / `edge_config` はどちらも「共通パラメータ + 項目ごとの上書き」の二重用途辞書です。共通キーはすべての頂点/辺に適用され、頂点名または `(u, v)` の辺タプルをキーとするエントリはその項目だけを上書きします。

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # 2行のパラメータ概要
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}
        g = Graph(
            [1, 2, 3, 4, 5],                                   # 5つの頂点
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  # 6つの辺
            layout="circular", layout_scale=2.4,               # 円形レイアウト、少し拡大
            labels=labels,                                     # parameter "labels"
            vertex_config={"radius": 0.16, "color": YELLOW,    # 共通の頂点スタイル
                           3: {"color": RED, "radius": 0.26}}, # 頂点3は個別に上書き
            edge_config={"stroke_width": 5, "color": BLUE,     # 共通の辺スタイル
                         (1, 3): {"stroke_width": 10,          # この辺は個別に上書き
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=1.7)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 5頂点、6辺のリンググラフを構築します。各頂点は半径0.16の黄色いドット（頂点3はより大きな赤いドットに上書き）、各辺は幅5の青い線（`(1, 3)` の辺は幅10のオレンジの線に上書き）です。`labels` には `{頂点: MathTex(..., font_size=20)}` を渡して小さな黒いカスタム数値ラベルを付け、数字が頂点の縁をぼかさずはっきり内側に収まるようにしています。`g.move_to(DOWN * 0.75)` はグラフ全体を下に移動し、2行のヘッダーに重ならないようにします。`Create` がグラフ全体をストロークごとに描画します。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-config.mp4" controls width="560"></video>

> 注意:
>
> - `vertex_config`/`edge_config` の「項目ごとの上書き」エントリは**全体置換であり、マージではありません**。頂点に `{color: RED}` と書くと、共通の `radius` はその頂点には適用されなくなります。
> - `labels=True` の既定は大きな `MathTex` の数字で、頂点が小さいと辺を覆ったりキャプションと重なったりします。サンプルのように `labels={頂点: MathTex(..., font_size=20)}` を渡して小さなラベルにし、明るい頂点には黒いテキストを使い、ラベルの色を頂点の色と同じにしないでください。

### layout — レイアウト（12種類の値のチートシート）

`layout` は頂点の配置方法を決定します。ほとんどの値は networkx の同名レイアウトアルゴリズムで、`layout_config` はそのアルゴリズムのキーワード引数を転送します。

| layout 値 | 形式 | 典型的な `layout_config` | テスト済み |
| --- | --- | --- | --- |
| `"spring"` (デフォルト) | Fruchterman-Reingold 力指向、バランスよく広がる | `{"k":..., "seed":...}` (`seed` を受け付ける) | サンプルでテスト済み |
| `"circular"` | 頂点を円上に均等配置 | - (`seed` を受け付けない) | サンプルでテスト済み |
| `"partite"` | `partitions` に従って縦列に分割（ニューラルネット層でよく使われる） | コンストラクタの `partitions` が必要 | サンプルでテスト済み |
| `"kamada_kawai"` | 与えられたグラフの距離を可能な限り保存 | `{"dist": {u:{v:d}}}` | 構築テストは OK、個別クリップなし |
| `"planar"` | 平面レイアウト、辺の交差を最小化（非平面グラフではエラー） | - | 同上 |
| `"random"` | ランダム散布 | `{"seed": 0}` (`seed` を受け付ける) | 同上 |
| `"shell"` | 同心円状の層 | `{"nlist": [[...], [...]]}` | 同上 |
| `"spectral"` | グラフラプラシアン固有ベクトル射影 | - | 同上 |
| `"spiral"` | 螺旋 | - | 同上 |
| `"tree"` | 階層ツリー | `root_vertex` が必要、任意で `{"vertex_spacing", "orientation": "down"}` | 同上 |
| `{vertex: [x,y,z]}` | 手書き座標辞書 | - | 同上 |
| `callable` | カスタムレイアウト関数、シグネチャ `(nx_graph, scale=2, **kwargs) -> dict` | `layout_config` でカスタムパラメータを渡す | 同上 |

#### サンプル: 3つのレイアウトの比較

同じグラフで `layout` のみを変更: `"circular"` はリング、`"spring"` は力指向（`layout_config={"seed": 7}` でランダム結果を固定し、両エンジンがフレームごとに一致）、`"partite"` は `partitions` に従って2列に分割。

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   # レイアウト名: 力指向の広がりには "spring" に切り替え、"partite" は下のバリアントで示す
    PARTITIONS = None     # "partite" レイアウトの列; 他のレイアウトでは None のまま
    CONFIG = {}           # "layout_config": レイアウトアルゴリズムの kwargs (例: spring のランダムシード)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   # 現在のレイアウト名
        lab.next_to(title, DOWN, buff=0.35)   # ラベルをタイトルの直下に配置
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        # 頂点: 任意のハッシュ可能な値
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  # 辺: (u, v) タプル
            layout=self.LAYOUT,                                        # パラメータ "layout"
            layout_config=self.CONFIG,                                 # パラメータ "layout_config"
            partitions=self.PARTITIONS,                                # パラメータ "partitions"
            labels=True,                                               # パラメータ "labels"
            label_fill_color=BLACK,                                    # パラメータ "label_fill_color"
        )
        g.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 同じ6頂点、7辺のグラフを、`layout` パラメータだけを変えて3回描画します。

- `"circular"`: 頂点が円上に均等に配置されます（1→4の弦が中心を横切ります）。
- `"spring"`: 力指向のランダムな広がり（再現性のためシード7で固定）。
- `"partite"`: `[[1,2,3],[4,5,6]]` を左右の列として配置し、間に辺が張られます。

3つのクリップは1つの動画に連結されています。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-layout.mp4" controls width="560"></video>

> 注意: `"spring"` / `"random"` のようなランダムレイアウトは **`layout_config` で `seed` を固定する必要があります**。そうしないと実行ごとに座標が異なります。`"circular"` / `"kamada_kawai"` のような決定的レイアウトは `seed` を受け付けず、渡すと `TypeError` になります。

## DiGraph — 有向グラフ

### class DiGraph (RTM 汎用ベクターフォールバックレンダリング、矢印先端アップデータが動作)

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

有向グラフ: `(u, v)` は `u` から `v` への矢印を意味し、辺には構築時に自動的に `add_tip()` が付けられます。コンストラクタのパラメータは `Graph` と同一ですが、2点だけ異なります。辺が独自の先端を持ち（頂点の順序が重要）、辺のアップデータが毎フレーム先端を再配置して変形を防ぎます。

**戻り値**: `DiGraph` インスタンス。

`DiGraph` に固有なのは `edge_config` 内の `tip_config` だけです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}` (デフォルトの先端) | 先端の設定。キーには `tip_shape` (先端形状クラス)、`tip_length` (長さ)、`tip_width` (幅) が含まれます。共通レベルで設定するか、特定の辺の辞書に記述して辺ごとに上書きできます |

#### サンプル: tip_config の先端サイズ

同じ有向グラフを2回描画: デフォルトの先端と、`tip_config={"tip_length": 0.3, "tip_width": 0.26}` で一段階拡大した先端。

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   # 先端設定: None はデフォルトサイズ、{...} は先端を一段階拡大

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   # 現在の先端設定を表示
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        d = DiGraph(
            [1, 2, 3, 4],                               # 頂点
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   # 有向辺: u が v を指す
            layout="circular", layout_scale=2.2,        # 円形レイアウト
            labels=True,                                # パラメータ "labels"
            label_fill_color=BLACK,                     # パラメータ "label_fill_color"
            edge_config={"color": BLUE_E, "stroke_width": 5,   # 共通の辺スタイル
                         "tip_config": self.TIP or {}},        # パラメータ "tip_config"
        )
        d.move_to(DOWN * 0.55)   #shift down: the top belongs to the title and signature
        win.play(Create(d), run_time=1.7)   #draw the whole graph (arrows relocate via updater)
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 4頂点のリング有向グラフで、5本の有向辺（`3→4→1` と交差する `1→3` を含む）はすべて幅5の濃紺の線で、先端は `tip_config` で制御されます。比較のための2つのセグメント: 最初はデフォルトの先端、2番目は `tip_length`/`tip_width` を 0.3/0.26 に拡大して先端を明らかに太くしています。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-digraph.mp4" controls width="560"></video>

> 注意:
>
> - DiGraph の辺のアップデータは毎フレーム `pop_tips()` と `add_tip()` を行って先端を再配置します。そのため、頂点を動かしたりレイアウトを変更しても先端が引き伸ばされて変形しません。また、これが Graph より1レイヤー多くコストがかかる理由です。
> - 「二重矢印の無向グラフ」を描くには、`Graph(..., edge_type=DoubleArrow)` を使用してください（`CurvedArrow` は `Line` のサブクラスではないため `TypeError` になります）。

## from_networkx — networkx グラフから構築

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # classmethod
```

既存の networkx グラフを直接 `Graph`/`DiGraph` に変換します（`Graph.from_networkx` は無向グラフ、`DiGraph.from_networkx` は有向グラフを返します）。`**kwargs`（`layout`、`labels`、`vertex_config` など）はコンストラクタとまったく同じです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | 必須 | 既存の networkx グラフオブジェクト |
| `**kwargs` | — | — | `Graph`/`DiGraph` コンストラクタに転送されます。受け付けられるキーはコンストラクタのパラメータ表と一致します |

**戻り値**: 呼び出したクラスによって決まります（`Graph.from_networkx` → `Graph`）。

#### サンプル: from_networkx でホイールグラフをインポート

`nx.wheel_graph(7)` は networkx 組み込みのホイールグラフ（中心 0 が外周リング 1–6 に接続）です。これを直接 manim グラフに変換し、シード付きスプリングレイアウトで広げます。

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
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   # パラメータ概要
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # ラベルが下からフェードイン
        nxg = nx.wheel_graph(7)   # networkx ホイールグラフ: 中心 0 と外周リング 1..6
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}
        g = Graph.from_networkx(
            nxg,                                                 # 既存の networkx グラフ
            layout="spring", layout_config={"seed": 5},          # レイアウト名とランダムシード
            labels=labels,                                       # parameter "labels"
            vertex_config={"color": GREEN, "radius": 0.15},      # 共通の頂点スタイル
        )
        g.move_to(DOWN * 0.65)   #shift down: the top belongs to the title and signature
        win.play(Create(g), run_time=2.0)   #draw the whole graph
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず networkx で7頂点、12辺のホイールグラフ（中心1点と外周6点のリング）を構築し、それを `Graph.from_networkx(...)` で1ステップで manim グラフに変換します。スプリングレイアウト（シード5で結果固定）、小さな緑の頂点、0〜6の小さな黒い数値ラベル。`g.move_to(DOWN * 0.65)` はグラフ全体を下に移動し、数字が隣の頂点に迫ったりヘッダーに触れたりしないようにします。`Create` がストロークごとに描画します。

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/01-Graph-and-DiGraph-from_networkx.mp4" controls width="560"></video>

> 注意: `from_networkx` は単なるシンタックスシュガーです。最終的には `Graph(...)`/`DiGraph(...)` コンストラクタを経由します。コンストラクタのパラメータ表にあるすべての落とし穴（レイアウトのシード、ラベル辞書の全網羅など）はそのまま適用されます。

---

関連: [グラフの編集とレイアウト変換](01b-グラフの編集とレイアウト変換.md) · [ベクトル場: ArrowVectorField と VectorField](02-ベクトル場-ArrowVectorField-と-VectorField.md) · [StreamLines](02b-StreamLines.md)
