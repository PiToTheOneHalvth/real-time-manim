# 多角形と星 (1): Polygram ファミリー

この節のクラスは `mobject/geometry/polygram.py` で定義され、すべて `Polygram` → `VMobject` を継承します: 手描き多角形、正多角形、星、そして汎用の角丸めメソッドです。

`Polygram` / `Polygon` / `Triangle` はネイティブパスを使用します。`Star(Polygon)` (`polygram.py:465`) も多角形であり、**ネイティブ** の `_send_polygon` (`paint.py:1036`) を使用し、`tests/test_polygram_groups.py:195` には専用のアサーション（「`Star` は 10 個の頂点からなる 1 つのグループ」）があり、もはや「汎用ベジェフォールバック」ではありません。`RegularPolygram` / `RegularPolygon` / `round_corners` はこのページのサンプルでレンダリングされます。

このページの 2 つのサンプル (`polygons` / `stars_round`) は 2026-10-17 にレンダリングされ、(すべての `frames>4.0` は 0) です。

## 引数

### Polygram、Polygon、RegularPolygon（このページのサンプル）、Triangle

```python
def __init__(self, *vertex_groups: ArrayLike, color: ManimColor = BLUE,
             **kwargs: Any) -> None:  # Polygram

def __init__(self, *vertices: ArrayLike, **kwargs: Any) -> None:  # Polygon

def __init__(self, n: int = 6, **kwargs: Any) -> None:  # RegularPolygon

def __init__(self, **kwargs: Any) -> None:  # Triangle
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*vertex_groups` | `array-like...` | 必須 | (`Polygram`) **各位置引数 = 1 つの頂点グループ**。各グループ自体が点のリストです: `Polygram([p1, p2, p3, p4])` のように記述します。単一の点を直接渡す (`Polygram(p1, p2, ...)`) と `IndexError` が発生します（確認済み） |
| `color` | `ManimColor` | `BLUE` | 色（デフォルトは青。サンプルではすべて明示的に変更しています） |
| `*vertices` | `array-like...` | 必須 | (`Polygon`) 頂点座標。順に結合した後、**自動的に閉じます**。`[x, y]` は z を省略し、0 が補われます |
| `n` | `int` | `6` | (`RegularPolygon`) 辺の数。**整数 ≥3 を受け付けます** |
| `radius` | `float` | `1` | (継承) 外接円半径。`RegularPolygon` / `Triangle` で共有 |
| `start_angle` | `float \| None` | `None` | (継承) 開始角度。`None` の場合は形状ごとに自動選択されます |

> **戻り値**: 閉じた多角形オブジェクト。よく使うメソッド: `get_vertices()` は全頂点の配列を返します（サンプル 2 では頂点ドットの配置に使用）。`round_corners(...)` については 2 番目のサブセクションを参照。`Triangle` は `RegularPolygon(n=3)` の特殊化で、`n` を書く手間を省くだけです。

#### サンプル: 交差した蝶ネクタイ、不規則四角形、正三角形、そして n の変更

上段には 3 つの形状があります: `Polygram` は意図的に 4 つの頂点を「左上 → 右下 → 右上 → 左下」の順でインターリーブし、その辺が**自己交差**して蝶ネクタイになります（順序が形状を決定します）。`Polygon` は通常の順序で 4 つの頂点を取り、塗りつぶされた四角形になります。`Triangle()` は正三角形を返します。下段では `RegularPolygon` の `n` のみを変更し、n=4 / 6 / 8 のセットを描画します。

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("03-Polygram / Polygon / RegularPolygon / Triangle", font_size=26, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— Polygram: 1 つの頂点グループ = 1 つの位置引数。順序を変えると自己交差する ——
        pb = Polygram([[-5.6, 2.0, 0], [-2.6, 0.8, 0], [-3.6, 2.0, 0], [-4.6, 0.8, 0]],
                      color=TEAL, stroke_width=5)   # 頂点を「左上 → 右下 → 右上 → 左下」の順でインターリーブ
        cap1 = Text("Polygram (crossed order)", font_size=20, color=GREY_B).move_to([-4.6, 0.4, 0])
        win.play(Create(pb), FadeIn(cap1), run_time=1.3)   # 蝶ネクタイ + キャプションを描画

        # —— Polygon: 頂点順に結合し、閉じて、塗りつぶし可能 ——
        pg = Polygon([-1.6, 2.0, 0], [1.6, 2.0, 0], [0.9, 0.7, 0], [-0.7, 0.7, 0],
                     color=GREEN, fill_opacity=0.55, stroke_width=5)   # 4 頂点の不規則四角形
        cap2 = Text("Polygon(*vertices)", font_size=20, color=GREY_B).move_to([0, 0.4, 0])
        win.play(Create(pg), FadeIn(cap2), run_time=1.3)   # 四角形 + キャプションを描画

        # —— Triangle: 正三角形（n=3 の特殊化） ——
        tri = Triangle(radius=1.2, color=BLUE, fill_opacity=0.55).shift([4.6, 1.5, 0])   # 正三角形
        cap3 = Text("Triangle()", font_size=20, color=GREY_B).move_to([4.6, 0.4, 0])
        win.play(Create(tri), FadeIn(cap3), run_time=1.2)   # 三角形 + キャプションを描画

        # —— RegularPolygon: n が変わるとすぐに形状が変わる ——
        r4 = RegularPolygon(n=4, radius=1.1, color=PURPLE, fill_opacity=0.55).shift([-4.6, -1.5, 0])   # n=4
        r6 = RegularPolygon(n=6, radius=1.1, color=ORANGE, fill_opacity=0.55).shift([0, -1.5, 0])   # n=6
        r8 = RegularPolygon(n=8, radius=1.1, color=BLUE, fill_opacity=0.55).shift([4.6, -1.5, 0])   # n=8
        cap4 = Text("RegularPolygon(n=4 / 6 / 8)", font_size=22, color=GREY_B).move_to([0, -2.8, 0])
        win.play(Create(r4), run_time=1.0)   # n=4 を描画
        win.play(Create(r6), run_time=1.0)   # n=6 を描画
        win.play(Create(r8), FadeIn(cap4), run_time=1.0)   # n=8 + キャプションを描画
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 上段には 3 つの形状が横に並んでいます。

- 左上は蝶ネクタイの `Polygram` — 「同じ 4 点でも書く順序を変えると自己交差する」。
- 中央の緑の `Polygon` は 4 点を順に結合し、閉じて、塗りつぶします。
- 右上の `Triangle()` はそのまま正三角形を返します。

下段の 3 つの正多角形は **`n` が異なるだけ**（4 紫 / 6 オレンジ / 8 青）で、「辺の数が変わるとすぐに形状が変わる」ことを直接示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-polygons.mp4" controls width="560"></video>

> 注意:
>
> - `Polygram` の頂点グループは **1 つの位置引数として全体を渡す必要があります**（点リストのリスト）。単一の点を直接渡すと `IndexError` が発生します — 頂点ごとに 1 つの位置引数を取るのは `Polygon` です。
> - 頂点の順序が辺の結合方法を決定するので、望む辺が得られる順序で点を与えてください。
> - `radius` のデフォルトは 1 と非常に小さいので、合成する際には必要に応じてスケールアップすることを忘れないでください。

### RegularPolygram（このページのサンプル）、Star（ネイティブ `_send_polygon`）、Polygram.round_corners（このページのサンプル）

```python
def __init__(self, num_vertices: int, *, density: int = 2, radius: float = 1,
             start_angle: float | None = None, **kwargs: Any) -> None:  # RegularPolygram

def __init__(self, n: int = 5, *, outer_radius: float = 1,
             inner_radius: float | None = None, density: int = 2,
             start_angle: float = TAU / 4, **kwargs: Any) -> None:  # Star

def round_corners(self, radius: float = 0.5,
                  evenly_distribute_anchors: bool = False,
                  components_per_rounded_corner: int = 2) -> Self:  # Polygram.round_corners
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `num_vertices` / `n` | `int` | 必須 / `5` | 頂点（角）の総数。**整数 ≥3 を受け付けます** |
| `density` | `int` | `2` | 接続密度 — 一定間隔ごとに線を結びます: `1` = 正多角形、`2` = 二点星 / 五芒星ワイヤーフレーム。`Star` では `inner_radius=None` の場合にのみ適用されます |
| `radius` | `float` | `1` | (`RegularPolygram`) 外接円半径 |
| `outer_radius` | `float` | `1` | (`Star`) 外側頂点半径 |
| `inner_radius` | `float \| None` | `None` | (`Star`) 内側頂点半径。`None` の場合は `density` から導出されます（標準的な比率にするには `None` のままにしてください） |
| `start_angle` | `float \| None` | `None` / `TAU/4` | 開始角度 / 回転。`Star` はデフォルトで `TAU/4` なので、1 つの点が上を向きます |
| `radius` | `float` | `0.5` | (`round_corners`) 角の半径。**最短辺の半分の 0 〜 を受け付けます** |
| `evenly_distribute_anchors` | `bool` | `False` | アンカーを均等に配置します。**変更しないでください** |
| `components_per_rounded_corner` | `int` | `2` | 各丸め角のセグメント数。**変更しないでください** |

> **戻り値**: 星 / 角丸め多角形オブジェクト（`round_corners` は**自身を返し**、チェーン可能です — サンプルでは構築チェーンの最後に呼び出しています）。`RegularPolygram` は `RegularPolygon` と `Star` の背後にある共有ジェネレータです。`get_vertices()` もそれらで機能します。

#### サンプル: 3 つの星、2 つの角半径を持つ同一の台形、頂点ドット

上段には 3 つの星があります: 手動で内側半径を与えた金色の五芒星、`RegularPolygram(density=2)` による五芒星**ワイヤーフレーム**（交差線が組み込まれています）、そして `inner_radius=None` のまま `density=3` に導出を任せた七芒星です。下段には同一の台形が 1 組あり、`round_corners` の半径のみを変更しています（0.15 対 0.55）。右端の六角形は `get_vertices()` を使用して各頂点に黄色のドットを配置します。

```python
from real_time_manim import (
    Scene, Polygram, Polygon, RegularPolygon, Triangle, Star, RegularPolygram,
    Dot, VGroup, Text,
    TEAL, GREEN, PURPLE, ORANGE, BLUE, GOLD, YELLOW, GREY_B,
    UP, DOWN, Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class StarsRoundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("03-Star / RegularPolygram / round_corners / get_vertices",
                     font_size=22, color=YELLOW).to_edge(UP, buff=0.2)   # page title
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 1 行目: 3 つの星 ——
        s5 = Star(n=5, outer_radius=1.1, inner_radius=0.45, color=GOLD, fill_opacity=0.9)
        s5.shift([-4.7, 1.3, 0])   # 内側半径を手動で与えた五芒星
        cap1 = Text("Star(inner_radius=0.6)", font_size=19, color=GREY_B).move_to([-4.7, -0.05, 0])
        win.play(Create(s5), FadeIn(cap1), run_time=1.2)   # 金色の五芒星 + キャプションを描画

        rp = RegularPolygram(5, density=2, radius=1.1, color=TEAL, stroke_width=5)
        rp.shift([-0.6, 1.3, 0])   # 五芒星のベースクラス: 1 点おきに結合（交差線が組み込み）
        cap2 = Text("RegularPolygram(density=2)", font_size=19, color=GREY_B).move_to([-0.6, -0.05, 0])
        win.play(Create(rp), FadeIn(cap2), run_time=1.2)   # 五芒星ワイヤーフレーム + キャプションを描画

        s7 = Star(n=7, outer_radius=1.1, density=3, color=BLUE, fill_opacity=0.6)
        s7.shift([4.6, 1.3, 0])   # 七芒星: inner_radius を density に導出させる
        cap3 = Text("Star(n=7, density=3)", font_size=19, color=GREY_B).move_to([4.6, -0.05, 0])
        win.play(Create(s7), FadeIn(cap3), run_time=1.2)   # 七芒星 + キャプションを描画

        # —— 2 行目: 同一の台形、角の半径のみが異なる ——
        t1 = Polygon([-5.9, -0.7, 0], [-3.3, -0.7, 0], [-3.7, -2.5, 0], [-5.5, -2.5, 0],
                     color=ORANGE, fill_opacity=0.55).round_corners(0.15)   # わずかな丸め
        cap4 = Text("round_corners(0.15)", font_size=19, color=GREY_B).move_to([-4.6, -2.85, 0])
        win.play(Create(t1), FadeIn(cap4), run_time=1.2)   # わずかに丸めた台形 + キャプションを描画

        t2 = Polygon([-2.7, -0.7, 0], [-0.1, -0.7, 0], [-0.5, -2.5, 0], [-2.3, -2.5, 0],
                     color=PURPLE, fill_opacity=0.55).round_corners(0.55)   # 強い丸め
        cap5 = Text("round_corners(0.55)", font_size=19, color=GREY_B).move_to([-1.4, -2.85, 0])
        win.play(Create(t2), FadeIn(cap5), run_time=1.2)   # 強く丸めた台形 + キャプションを描画

        # —— get_vertices(): 各頂点をマーク ——
        hexa = RegularPolygon(n=6, radius=1.1, color=BLUE, fill_opacity=0.3).shift([4.6, -1.6, 0])   # 空の六角形
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in hexa.get_vertices()])   # 頂点に黄色いドットを配置
        cap6 = Text("get_vertices() -> dots", font_size=19, color=GREY_B).move_to([4.6, -2.85, 0])
        win.play(Create(hexa), run_time=1.0)   # まず六角形を描画
        win.play(FadeIn(dots), FadeIn(cap6), run_time=1.0)   # 黄色い頂点ドット + キャプション
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 上段の 3 つの星はそれぞれサイズを固定する方法を示しています。

- 金色の星は手動で `inner_radius=0.6` を与えています（より鋭い点）。
- ティール色の `RegularPolygram(5, density=2)` はジェネレータ自体を示しています（5 本の辺が互いに交差するワイヤーフレーム）。
- 青い星は 7 つの点を持ち、内側半径を `density=3` に導出させています。

下段の 2 つの台形は**形状が同一**で、`round_corners` の半径のみが異なります。0.15 はわずかに丸め、0.55 は目立って丸めます。右端の六角形は最初に空の状態を描画し、その後 `get_vertices()` が返す 6 つの各頂点に黄色いドットを配置して、「頂点数 = 6」を確認します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03-Polygons-and-Stars-stars_round.mp4" controls width="560"></video>

> 注意:
>
> - `density=1` の場合、`RegularPolygram` は正多角形に退化します（`RegularPolygon` と同じ形状）。
> - `Star` の `density` は `inner_radius=None` の場合にのみ有効です — 両方が与えられた場合は `inner_radius` が優先されます。
> - `round_corners` は**チェーン可能なメソッド**です（自身を返します）。最短辺の半分より大きい半径は辺を完全に食いつぶして形状を変形させます。サンプルの高さ 1.8 の台形に対して 0.55 はすでに限界に近いデモンストレーションです。
> - `RegularPolygram` / `Star` を `Create` で描画すると、ストロークは頂点順に追従するため、交差する星は「糸通し」のような過程を示します — これは正常です。

---

関連: [長方形と特殊な多角形](03b-ポリゴンと星-2-長方形と特殊なポリゴン.md) · [ブーリアン演算](05-ブール演算.md) · [VMobject スタイル](07-VMobject-スタイル-1-塗り-ストローク-オブジェクト全体のスタイル.md)
