# 圖論：Graph 與 DiGraph

`Graph`（無向圖）與 `DiGraph`（有向圖）都是"頂點 + 邊"的圖對象：內部用 networkx 保存拓撲，邊自帶 updater 跟隨頂點移動，所以畫完還能繼續挪頂點。RTM 沒有專門實現圖渲染，走通用矢量回退出圖——實測 `Create` 逐筆畫、標籤、箭頭、佈局動畫全部正常（見下方各樣例）。

## Graph —— 無向圖

### class Graph（RTM 通用矢量回退渲染）

```python
Graph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

頂點是任意可哈希對象，邊用 `(u, v)` 元組（無向圖裏順序無關）；每條邊都掛着 updater，頂點挪動時邊自動跟隨。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `vertices` | `Sequence[Hashable]` | 必填 | 頂點名列表；**能填**任意可哈希值（數字、字符串都行），同名頂點會直接 `ValueError` |
| `edges` | `Sequence[tuple]` | 必填 | 邊列表，每項 `(u, v)`；順序無關 |
| `labels` | `bool \| dict` | `False` | `True` 用 `MathTex(頂點名)` 打標籤（**要 LaTeX/Typst**）；也可傳 `{頂點: 標籤mobject}`，**必須覆蓋全部頂點**——缺一個就 `LabeledDot` 缺 label 崩（上游行為） |
| `label_fill_color` | `str` | `BLACK` | 僅 `labels=True` 時的標籤色；頂點是默認白色 `Dot` 時保持 `BLACK` 最清楚 |
| `layout` | `str \| dict \| LayoutFunction` | `"spring"` | 佈局名 / 手寫座標字典 / 自定義佈局函數，見下方速查表 |
| `layout_scale` | `float \| tuple` | `2` | 自動佈局座標落在 `[-scale, scale]`；tuple 版 `(sx, sy)` 分軸縮放 |
| `layout_config` | `dict \| None` | `None` | 透傳給佈局算法的關鍵字參數；**鍵必須是該佈局函數接受的**（`{"seed": ...}` 只有 `spring`/`random` 這類隨機佈局吃，傳給 `circular`/`kamada_kawai` 會 `TypeError`） |
| `vertex_type` | `type[Mobject]` | `Dot` | 頂點 mobject 類；有標籤時自動換成 `LabeledDot` |
| `vertex_config` | `dict \| None` | `None` | 兩用：**公共參數** dict（如 `{"radius": 0.16, "color": YELLOW}`），或 `{頂點: 參數dict}` 逐頂點覆蓋；兩種可混寫（鍵是頂點名的當逐頂點覆蓋） |
| `vertex_mobjects` | `dict \| None` | `None` | 直接指定某些頂點用哪個現成 mobject（優先級最高） |
| `edge_type` | `type[Mobject]` | `Line` | 邊的類，**必須是 `Line` 子類**（否則 updater 失效）；`DoubleArrow` 實測可用，`CurvedArrow` 不是 `Line` 子類會 `TypeError` |
| `partitions` | `Sequence[Sequence] \| None` | `None` | `layout="partite"` 時的分欄頂點；沒列進分欄的頂點單獨放最右一欄 |
| `root_vertex` | `Hashable \| None` | `None` | `layout="tree"` 時的根頂點 |
| `edge_config` | `dict \| None` | `None` | 與 `vertex_config` 同款兩用：公共邊參數 / `{(u,v): 參數dict}` 逐邊覆蓋（無向圖兩個方向的鍵都認） |

**返回**：`Graph` 實例（是 `VMobject`，可直接 `Create`/`add`）。

#### 樣例：vertex_config / edge_config 逐項定製

`vertex_config` / `edge_config` 都是"公共參數 + 逐個覆蓋"兩用 dict：公共鍵作用於所有頂點/邊，鍵寫成頂點名或 `(u, v)` 邊元組的項只覆蓋那一個。

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphConfigDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-Graph-config", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題
        lab = VGroup(
            Text("vertex_config={radius:0.16, color:YELLOW, 3:{color:RED}}",
                 font_size=26, color=GREY_B),
            Text("edge_config={stroke_width:5, color:BLUE, (1,3):{...:10}}",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   #兩行參數摘要
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   #標籤從下方淡入
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in [1, 2, 3, 4, 5]}                   #小號黑字標籤：數字不糊在邊上
        g = Graph(
            [1, 2, 3, 4, 5],                                   #五個頂點
            [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5), (1, 3)],  #六條邊
            layout="circular", layout_scale=2.4,               #環形佈局並放大一點
            labels=labels,                                     #參數 “labels”：自定義小號標籤
            vertex_config={"radius": 0.16, "color": YELLOW,    #公共頂點樣式
                           3: {"color": RED, "radius": 0.26}}, #頂點 3 單獨覆蓋
            edge_config={"stroke_width": 5, "color": BLUE,     #公共邊樣式
                         (1, 3): {"stroke_width": 10,          #該邊單獨覆蓋
                                  "color": ORANGE}},
        )
        g.move_to(DOWN * 0.75)   #整體下移：頂部留給標題和參數摘要
        win.play(Create(g), run_time=1.7)   #逐筆畫出整張圖
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：造一個五頂點六邊的環形圖，所有頂點是半徑 0.16 的黃色圓點（頂點 3 單獨覆蓋成更大的紅點），所有邊是 5 號粗的藍線（`(1, 3)` 這條單獨覆蓋成 10 號粗的橙線）。`labels` 傳入 `{頂點: MathTex(..., font_size=20)}` 自定義小號黑色數字標籤，數字清楚落在圓點裏而不糊到邊上；`g.move_to(DOWN * 0.75)` 把整圖下移，避開頂部兩行參數説明。`Create` 逐筆畫出整張圖。

<video src="../../zh_CN/07-图论与向量场/assets/RTM output/01-Graph与DiGraph-config.mp4" controls width="560"></video>

> 提醒：
>
> - `vertex_config`/`edge_config` 的"逐個覆蓋"項是**整體替換**而非合併——給某頂點寫了 `{color: RED}`，公共的 `radius` 就不再作用於它。
> - `labels=True` 默認用大號 `MathTex` 數字，頂點小的時候數字會蓋住邊或壓到説明；可以像樣例這樣傳 `labels={頂點: MathTex(..., font_size=20)}` 自定義小號標籤，黑字淺色點才看得清，別把標籤色改成和頂點同色。

### layout —— 佈局（12 種取值速查）

`layout` 決定頂點怎麼擺；大部分取值就是 networkx 的同名佈局算法，`layout_config` 透傳該算法的關鍵字參數。

| layout 值 | 形態 | 常用 `layout_config` | 實測 |
| --- | --- | --- | --- |
| `"spring"`（默認） | Fruchterman-Reingold 力導向，均衡散開 | `{"k":..., "seed":...}`（支持 `seed`） | 樣例實測 |
| `"circular"` | 頂點均勻排在一個圓上 | -（不接受 `seed`） | 樣例實測 |
| `"partite"` | 按 `partitions` 分成若干豎欄（畫神經網絡層常用） | 需配合構造參數 `partitions` | 樣例實測 |
| `"kamada_kawai"` | 儘量保持給定圖距離 | `{"dist": {u:{v:d}}}` | 構造實測 OK，未單獨出片 |
| `"planar"` | 平面圖佈局，邊儘量不交叉（非平面圖會報錯） | - | 同上 |
| `"random"` | 隨機撒點 | `{"seed": 0}`（支持 `seed`） | 同上 |
| `"shell"` | 同心圓分層 | `{"nlist": [[...], [...]]}` | 同上 |
| `"spectral"` | 圖拉普拉斯特徵向量投影 | - | 同上 |
| `"spiral"` | 螺旋線 | - | 同上 |
| `"tree"` | 樹形分層 | 需 `root_vertex`，可選 `{"vertex_spacing", "orientation": "down"}` | 同上 |
| `{頂點: [x,y,z]}` | 手寫座標字典 | - | 同上 |
| `callable` | 自定義佈局函數，簽名 `(nx_graph, scale=2, **kwargs) -> dict` | 用 `layout_config` 傳自定義參數 | 同上 |

#### 樣例：layout 三種佈局對比

同一張圖只換 `layout`：`"circular"` 環形、`"spring"` 力導向（配 `layout_config={"seed": 7}` 固定隨機結果，兩引擎才能逐幀對上）、`"partite"` 按 `partitions` 分成兩欄。

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GraphLayoutDemo(Scene):
    LAYOUT = "circular"   #佈局名：換成 “spring” 力導向散開，“partite” 見下方變體
    PARTITIONS = None     #“partite” 佈局的分欄；其他佈局留 None
    CONFIG = {}           #“layout_config”：佈局算法參數（如 spring 的隨機種子）

    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-Graph-layout", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題
        lab = Text('layout="%s"' % self.LAYOUT, font_size=30, color=GREY_B)   #當前佈局名
        lab.next_to(title, DOWN, buff=0.35)   #標籤放到標題正下方
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   #標籤從下方淡入
        g = Graph(
            [1, 2, 3, 4, 5, 6],                                        #頂點：任意可哈希值
            [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (1, 4)],  #邊：(u, v) 元組
            layout=self.LAYOUT,                                        #參數 “layout”
            layout_config=self.CONFIG,                                 #參數 “layout_config”
            partitions=self.PARTITIONS,                                #參數 “partitions”
            labels=True,                                               #參數 “labels”
            label_fill_color=BLACK,                                    #參數 “label_fill_color”
        )
        g.move_to(DOWN * 0.55)   #整體下移：頂部留給標題和參數摘要
        win.play(Create(g), run_time=2.0)   #逐筆畫出整張圖
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：六個頂點七條邊的同一張圖，只換 `layout` 參數畫三遍：

- `"circular"`：頂點均勻站成一個圈（1→4 的弦跨過圓心）。
- `"spring"`：力導向隨機散開（種子 7 寫死保證可復現）。
- `"partite"`：把 `[[1,2,3],[4,5,6]]` 排成左右兩欄、欄間連線。

三條片段拼在一條視頻裏。

<video src="../../zh_CN/07-图论与向量场/assets/RTM output/01-Graph与DiGraph-layout.mp4" controls width="560"></video>

> 提醒：`"spring"` / `"random"` 這類隨機佈局**一定要在 `layout_config` 裏寫死 `seed`**，否則每次跑座標都不一樣；而 `"circular"` / `"kamada_kawai"` 這類確定性佈局不吃 `seed`，傳了反而 `TypeError`。

## DiGraph —— 有向圖

### class DiGraph（RTM 通用矢量回退渲染，箭頭 updater 正常）

```python
DiGraph(vertices: Sequence[Hashable], edges: Sequence[tuple[Hashable, Hashable]], labels: bool | dict = False, label_fill_color: str = BLACK, layout: LayoutName | dict[Hashable, Point3DLike] | LayoutFunction = "spring", layout_scale: float | tuple[float, float, float] = 2, layout_config: dict | None = None, vertex_type: type[Mobject] = Dot, vertex_config: dict | None = None, vertex_mobjects: dict | None = None, edge_type: type[Mobject] = Line, partitions: Sequence[Sequence[Hashable]] | None = None, root_vertex: Hashable | None = None, edge_config: dict | None = None)
```

有向圖：`(u, v)` 表示從 `u` 指向 `v` 的箭頭，邊在構造時自動 `add_tip()`。構造參數與 `Graph` 完全一致，差異只有兩點：邊自帶箭頭（頂點順序有意義）、邊的 updater 每幀會重擺箭頭尖防止變形。

**返回**：`DiGraph` 實例。

DiGraph 獨有的只有 `edge_config` 裏的 `tip_config`：

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `edge_config["tip_config"]` | `dict` | `{}`（默認箭頭尖） | 箭頭尖配置，鍵如 `tip_shape`（箭頭形狀類）、`tip_length`（長）、`tip_width`（寬）；可寫在公共層，也可寫在某條邊的 dict 裏逐邊覆蓋 |

#### 樣例：tip_config 箭頭尖大小

同一張有向圖渲兩遍：默認箭頭尖 vs `tip_config={"tip_length": 0.3, "tip_width": 0.26}` 放大一號的箭頭尖。

```python
from real_time_manim import (
    Scene, Graph, DiGraph, Text, VGroup, MathTex,
    BLACK, YELLOW, GREY_B, RED, BLUE, BLUE_E, GREEN, ORANGE,
    UP, DOWN, Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DiGraphTipDemo(Scene):
    TIP = None   #箭頭尖配置：None 用默認大小，{...} 把箭頭放大一號

    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-DiGraph-tip", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題
        lab = Text(
            "tip_config=%s" % ("{tip_length:0.3, tip_width:0.26}"
                               if self.TIP else "{}"),
            font_size=28, color=GREY_B,
        ).next_to(title, DOWN, buff=0.35)   #顯示當前箭頭尖配置
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   #標籤從下方淡入
        d = DiGraph(
            [1, 2, 3, 4],                               #頂點
            [(1, 2), (2, 3), (1, 3), (3, 4), (4, 1)],   #有向邊：u 指向 v
            layout="circular", layout_scale=2.2,        #環形佈局
            labels=True,                                #參數 “labels”
            label_fill_color=BLACK,                     #參數 “label_fill_color”
            edge_config={"color": BLUE_E, "stroke_width": 5,   #公共邊樣式
                         "tip_config": self.TIP or {}},        #參數 “tip_config”
        )
        d.move_to(DOWN * 0.55)   #整體下移：頂部留給標題和參數摘要
        win.play(Create(d), run_time=1.7)   #逐筆畫出整張圖（箭頭隨 updater 重定位）
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：四個頂點的環形有向圖，五條有向邊（含 `3→4→1` 和橫穿的 `1→3`）都是深藍 5 號粗線，箭頭尖由 `tip_config` 控制。兩段對比：第一段用默認箭頭尖，第二段把 `tip_length`/`tip_width` 放大到 0.3/0.26，箭頭明顯更粗大。

<video src="../../zh_CN/07-图论与向量场/assets/RTM output/01-Graph与DiGraph-digraph.mp4" controls width="560"></video>

> 提醒：
>
> - DiGraph 的邊 updater 每幀會 `pop_tips()` 再 `add_tip()` 重擺箭頭尖——所以挪動頂點/改佈局時箭頭不會被拉變形，這也是它比 Graph 多一層開銷的原因。
> - 想畫"無向圖但用雙向箭頭"，用 `Graph(..., edge_type=DoubleArrow)` 即可（`CurvedArrow` 不是 `Line` 子類，會 `TypeError`）。

## from_networkx —— 從 networkx 圖構建

### GenericGraph.from_networkx

```python
GenericGraph.from_networkx(nxgraph: nx.Graph | nx.DiGraph, **kwargs)  # classmethod
```

把現成的 networkx 圖直接轉成 `Graph`/`DiGraph`（`Graph.from_networkx` 出無向圖、`DiGraph.from_networkx` 出有向圖），`**kwargs`（`layout`、`labels`、`vertex_config`……）與構造函數完全相同。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `nxgraph` | `nx.Graph \| nx.DiGraph` | 必填 | 現成的 networkx 圖對象 |
| `**kwargs` | — | — | 透傳給 `Graph`/`DiGraph` 構造函數，能填的與構造參數表一致 |

**返回**：由調用的類決定（`Graph.from_networkx` → `Graph`）。

#### 樣例：from_networkx 導入輪狀圖

`nx.wheel_graph(7)` 是 networkx 自帶的輪狀圖（中心 0 號連外圈 1~6 號），直接轉成 manim 圖並用帶種子的 spring 佈局擺開。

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
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-Graph-from_networkx", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題
        lab = Text('Graph.from_networkx(nx.wheel_graph(7), layout="spring")',
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.35)   #參數摘要
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   #標籤從下方淡入
        nxg = nx.wheel_graph(7)   #networkx 的輪狀圖：中心 0 號 + 外圈 1~6 號
        labels = {v: MathTex(str(v), color=BLACK, font_size=20)
                  for v in range(7)}                             #0~6 小號黑色數字標籤
        g = Graph.from_networkx(
            nxg,                                                 #現成的 networkx 圖
            layout="spring", layout_config={"seed": 5},          #佈局名與隨機種子
            labels=labels,                                       #參數 “labels”：自定義小號標籤
            vertex_config={"color": GREEN, "radius": 0.15},      #公共頂點樣式
        )
        g.move_to(DOWN * 0.65)   #整體下移：頂部留給標題和參數摘要
        win.play(Create(g), run_time=2.0)   #逐筆畫出整張圖
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：先用 networkx 造一個 7 頂點 12 邊的輪狀圖（中心一個點、外圈六個點成環），然後 `Graph.from_networkx(...)` 一步轉成 manim 圖：spring 佈局（種子 5 固定結果）、綠色小頂點、0～6 的小號黑色數字標籤；`g.move_to(DOWN * 0.65)` 把整圖下移，數字不擠壓相鄰頂點也不貼頂部參數説明。`Create` 逐筆畫出。

<video src="../../zh_CN/07-图论与向量场/assets/RTM output/01-Graph与DiGraph-from_networkx.mp4" controls width="560"></video>

> 提醒：`from_networkx` 就是個語法糖，最終還是走 `Graph(...)`/`DiGraph(...)` 構造——構造參數表裏所有坑（佈局 seed、labels dict 要全覆蓋等）對它同樣適用。

---

相關：[圖的增刪與佈局](01b-圖的增刪與佈局.md) · [向量場與流線](02-向量場與流線.md) · [流線 StreamLines](02b-流線StreamLines.md)
