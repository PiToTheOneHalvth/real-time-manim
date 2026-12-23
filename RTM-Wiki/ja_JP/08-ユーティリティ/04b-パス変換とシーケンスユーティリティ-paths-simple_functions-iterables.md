# パス変換とシーケンスユーティリティ: paths、simple_functions、iterables

3つの小さなユーティリティモジュール: 変換軌跡、小さな数学関数、シーケンス処理。特に記載がない限り `from manim import ...` で利用できます。RTM は manim の実装をそのまま再利用しており、`Transform` の `path_func` フックと numpy のシーケンス操作はビット単位で同一です。このページの2つのサンプルでは、`path_along_arc` の3つの軌跡と、`adjacent_pairs` の閉じたエッジ + 3つの小さな数学関数の値を示します。すべて RTM でレンダリング済みです。

## `path_along_arc` — 円弧に沿った変換 (`utils/paths.py`)

```python
path_along_arc(arc_angle: float, axis: Vector3DLike = OUT) -> PathFuncType
```

`Transform(m1, m2, path_func=...)` 用: 各点が円弧に沿って移動し、`arc_angle` ラジアン回転して終点に到達します (`axis` を軸として)。`arc_angle=TAU/2` は半回転、`-TAU/2` は逆回転です。`|arc_angle| < 0.01` の場合は自動的に直線パスに縮退します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `arc_angle` | `float` | required | 各点が掃引する角度 (ラジアン、負も可) |
| `axis` | `Vector3DLike` | `OUT` | 回転軸 |

> **戻り値**: シグネチャ `(start_points, end_points, alpha) -> points` を持つ `PathFuncType`。そのまま `Transform(..., path_func=...)` に渡します。

#### サンプル: 同じ弦の3つの変換軌跡

3つのレーンは同じ開始点と終了点 (同じ弦) を持ち、同時に出発します。上段のレーンは `path_along_arc(-TAU / 2)` で弦の上に膨らみ、中段はデフォルトの直線、下段は `path_along_arc(TAU / 2)` で弦の下に膨らみます。半回転の円弧は、弦を直径とするちょうど半円になります。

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
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim ウィンドウ "self" を RTM ウィンドウ "win" にバインド
        title = Text("04b-path_along_arc", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        xs0, xs1 = -1.8, 1.8   #3つのレーン共通の開始 x と終了 x (同じ弦の長さ)
        lanes = [
            (1.1, GREEN, "path_along_arc(-TAU/2)", -TAU / 2),   #上段: 逆方向に半回転 (円弧が上に膨らむ)
            (-0.2, BLUE, "straight (default)", None),   #中段: デフォルトの直線パス
            (-1.4, RED, "path_along_arc(TAU/2)", TAU / 2),   #下段: 順方向に半回転 (円弧が下に膨らむ)
        ]
        movers = []
        for y, c, nm, arc in lanes:
            track = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            track.set_stroke(opacity=0.3)   #弦 (参照用の直線、半透明)
            lab = Text(nm, font_size=16, color=c).next_to(track, UP, buff=0.15)   #トラックの上にレーン名
            s0 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs0, y, 0])   #開始リング
            s1 = Circle(radius=0.12, color=GREY_B, stroke_width=2).move_to([xs1, y, 0])   #終了リング
            dot = Dot([xs0, y, 0], radius=0.14, color=c)   #出発ドット
            target = Dot([xs1, y, 0], radius=0.14, color=c)   #終点のターゲットドット
            win.play(FadeIn(VGroup(track, lab, s0, s1)), run_time=0.9)   #まずレーンの位置を表示
            movers.append((dot, target, arc))
        win.play(FadeIn(VGroup(*[m for m, _, _ in movers])), run_time=0.8)   #3つのドットが配置される
        win.play(*[Transform(m, t, path_func=path_along_arc(a) if a else None,
                             run_time=2.5)
                   for m, t, a in movers])   #1つの弦 × 3つの path_func が同時に開始
        note = Text("Transform(..., path_func=path_along_arc(arc))",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #下部の注釈
        win.play(FadeIn(note), run_time=0.8)   #注釈がフェードイン
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 各レーンの灰色の半透明の弦は「直線距離」の基準です。3つの色付きドットが同じ終点へ同時に `Transform` を実行します。異なるのは `path_func` だけです。緑と赤のドットは弦の両側に半円として膨らみ (`±TAU/2` は弦を直径とするちょうど半円)、青のドットはデフォルトで直線的に進みます。途中のフレームをキャプチャすると、3つのドットが完全に異なる軌跡上にあるのがわかります。

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-paths.mp4" controls width="560"></video>

> 注意:
>
> - `path_along_arc` の円弧は **始点と終点の中点を中心として掃引される円弧** です。`±π` では弦を直径とする半円になり、円弧の「膨らみの高さ」は弦の長さの半分に等しくなります。弦が長すぎると円弧が画面外に出るため、フレーミング時に十分な余白を確保してください。
> - 小さい角度 (`< 0.01`) では自動的に直線に縮退し、数値的問題によるジッターは発生しません。

## その他のパス関数 (`utils/paths.py`)

| シグネチャ | 意味 |
| --- | --- |
| `straight_path() -> PathFuncType` | 直線パス (`Transform` のデフォルトの動作) |
| `clockwise_path() -> PathFuncType` | 時計回りの半円 (= `path_along_arc(-π)`) |
| `counterclockwise_path() -> PathFuncType` | 反時計回りの半円 (= `path_along_arc(π)`) |
| `path_along_circles(arc_angle, circles_centers, axis=OUT)` | 各点が **自身の** 中心を回る (トップレベルではなく `real_time_manim.manim.utils.paths.path_along_circles` が必要) |
| `spiral_path(angle, axis=OUT)` | 回転しながら終点に収束する螺旋パス (トップレベルではなく `real_time_manim.manim.utils.paths.spiral_path` が必要) |
| `STRAIGHT_PATH_THRESHOLD = 0.01` | これ以下の角度は自動的に直線パスに縮退 (トップレベルではない) |

## `iterables` — シーケンスヘルパー

> ⚙ が付いた項目は `from real_time_manim.manim.utils.iterables import ...` が必要です (深いパス。RTM のエイリアスは同じバンドルモジュールに解決されます)。それ以外は `from real_time_manim import ...` で利用できます。

| シグネチャ | 頻度 | 意味 |
| --- | --- | --- |
| `listify(obj) -> list` | 🟡 | スマートなリスト化: 文字列は `[str]`、イテラブルは `list(...)`、それ以外は `[obj]` になる |
| `tuplify(obj) -> tuple` | ⚪ | 同様にタプル化 |
| `adjacent_pairs(objects)` | 🟡 | 循環する隣接ペア: `[1,2,3,4] → (1,2),(2,3),(3,4),(4,1)` (多角形の辺を描画する際によく使う) |
| `adjacent_n_tuples(objects, n)` | ⚪ | 長さ `n` の循環タプル (`adjacent_pairs` の一般化) |
| `remove_nones(sequence) -> list` | 🟡 | すべての「偽」要素 (`None`, `""`, `0`, `False`, …) を削除 |
| `list_update(l1, l2) -> list` | 🟡 | 重複を除いてマージし、**l2 の順序を保持** |
| `list_difference_update(l1, l2) -> list` | 🟡 | `l1` のうち `l2` に含まれない要素 |
| `concatenate_lists(*list_of_lists) -> list` | 🟡 | 複数のリストを1つに平坦化 |
| `remove_list_redundancies(lst) -> list` | 🟡 | **最後** の出現を保持して重複除去 (最後の位置順)。`list(set(...))` の代わり |
| `make_even(i1, i2) -> tuple[list, list]` | ⚪ | 短い方を **前の要素を繰り返して** 同じ長さにパディング |
| `make_even_by_cycling(i1, i2) -> tuple[list, list]` | ⚪ | 同様だが **循環** によってパディング |
| `all_elements_are_instances(iterable, Class) -> bool` | ⚪ | すべての要素がある型かどうか |
| `stretch_array_to_length(nparray, length)` | ⚪ | 配列をターゲット長にインデックス再サンプリング |
| ⚙ `batch_by_property(items, property_func)` | ⚪ | シーケンスを同じプロパティの連続バッチに分割 |
| ⚙ `resize_array(nparray, length)` | ⚪ | 長さに対して循環パディング/切り詰め |
| ⚙ `resize_preserving_order(nparray, length)` | ⚪ | 要素を複製してリサイズ (順序保持) |
| ⚙ `resize_with_interpolation(nparray, length)` | ⚪ | 線形補間でリサイズ |
| ⚙ `uniq_chain(*args)` | ⚪ | ジェネレータ: 指定順で重複を除いた全要素を yield |
| ⚙ `hash_obj(obj) -> int` | ⚪ | 可変コンテナ (dict/set/list) 用のハッシュ |

#### サンプル: `adjacent_pairs` の閉じたエッジと3つの小さな数学関数

左側では、4つの点の辺が `adjacent_pairs` によって1本ずつ描画されます。4番目の辺は自動的に最後の点から **最初の点に戻り**、四角形を閉じます。右側では、3行が `choose(5, 2)`（`\binom{5}{2} = 10` として組版）、`clip(3.7, 0, 1)`、`sigmoid(0)` の実際の値を示します。ヘッダー、3つの数式行、最下行の注はすべて `MathTex`（Typst 経路）で `\to` 矢印を使って組版されており、単純な ASCII の `->` ではありません。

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
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim ウィンドウ "self" を RTM ウィンドウ "win" にバインド
        title = Text("04b-iterables_functions", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        pts = [(-3.2, -0.9, 0), (-1.5, -2.0, 0),   #左側の4点 (不規則な四角形)
               (-0.9, 0.5, 0), (-2.9, 1.4, 0)]
        head = MathTex(r"\text{adjacent_pairs: } 4 \text{ pts} \to 4 \text{ edges}",
                       font_size=24, color=GREY_B)
        head.move_to([-2.1, 2.1, 0])   #左図のタイトル
        dots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #4つの頂点
        win.play(FadeIn(head), FadeIn(dots), run_time=1.0)   #タイトルと頂点をまず配置
        edges = [Line(a, b, color=BLUE, stroke_width=4)   #隣接ペア: (1,2)(2,3)(3,4)(4,1)
                 for a, b in adjacent_pairs(pts)]   #最後のペア (4,1) は自動的に追加され、四角形が閉じる
        for e in edges:
            win.play(Create(e), run_time=0.8)   #4本の辺を1本ずつ描画 (4本目は始点に戻る)

        vals = VGroup(
            MathTex(r"\binom{5}{2} = %d" % choose(5, 2), font_size=27, color=WHITE),
            MathTex(r"\text{clip}(3.7, 0, 1) = %.1f" % clip(3.7, 0, 1), font_size=27, color=GREEN),
            MathTex(r"\text{sigmoid}(0) = %.3f" % sigmoid(0), font_size=27, color=TEAL),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)   #右側の3行の値
        vals.move_to([1.9, 0.3, 0])
        win.play(FadeIn(vals), run_time=1.2)   #3行の値がフェードイン
        note = MathTex(r"\text{remove_list_redundancies: } [1,2,1,3,2] \to [1,3,2]",
                       font_size=26, color=YELLOW).to_edge(DOWN)   #dedup keeping the last occurrence
        win.play(FadeIn(note), run_time=0.8)   #下部の注釈がフェードイン
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 順番に `adjacent_pairs` に渡された4つの赤い点は、4つのペア `(1,2)(2,3)(3,4)(4,1)` を生成します。4本の青い辺が1本ずつ描画され、最後の辺が自然に図形を **閉じます**。これが「循環する隣接ペア」の要点です (任意の多角形の輪郭を1行で描画する)。

右側の3行は、3つの小さな数学関数の実際の値です: 二項係数 `C(5,2)=10`、クランプ `clip(3.7,0,1)=1.0`、`sigmoid(0)=0.500`。

最下行は、重複除去関数が「最後の出現を保持する」ことを説明しています。最後の `2` は末尾にあるため、`3` の後になります。

<video src="../../en_US/08-Utilities/assets/RTM output/04b-Path-and-Sequence-Utilities-iterables.mp4" controls width="560"></video>

> 注意:
>
> - `adjacent_pairs` は **zip イテレータ** を返し、リストではありません (再反復や `len` を取るには `list(...)` でラップしてください)。
> - `remove_list_redundancies` は **最後** の出現を保持するため、`[1,2,1,3,2]` は `[1,3,2]` になります (`[1,2,3]` ではありません)。最初の出現順序が必要な場合は、自分で `dict.fromkeys` を使用してください。

## `simple_functions` — 小さな数学ヘルパー (`utils/simple_functions.py`)

| シグネチャ | 頻度 | 意味 |
| --- | --- | --- |
| `sigmoid(x) -> float` | 🟡 | ロジスティック関数 `1/(1+e^-x)`。`ArrowVectorField` のデフォルト `length_func` での飽和に使用。サンプル2の右側では既に `sigmoid(0) = 0.500` を紹介 |
| `clip(a, min_a, max_a)` | 🟡 | `a` を `[min_a, max_a]` にクランプ。任意の比較可能なオブジェクトで動作。サンプル2では `clip(3.7, 0, 1) = 1.0` を紹介 |
| `choose(n, k) -> int` | ⚪ | 二項係数 `C(n,k)` (`lru_cache` 付き)。サンプル2では `choose(5, 2) = 10` を紹介 |
| `binary_search(function, target, lower_bound, upper_bound, tolerance=1e-4) -> float \| None` | ⚪ | 数値二分法: 区間内で `function(x) == target` となる `x` を探索。見つからなければ `None` |

デモ未実施: `listify` / `tuplify` / `adjacent_n_tuples` / `remove_nones` / `list_update` / `list_difference_update` / `concatenate_lists` / `make_even` / `resize_*` / `batch_by_property` / `uniq_chain` / `hash_obj` / `binary_search` / `straight_path` / `clockwise_path` / `counterclockwise_path` / `path_along_circles` / `spiral_path` — 最初の3グループはリスト/タプル/数値の入出力を持つ純粋なデータ関数であるため、画面では結果をテキストとして再提示するしかありません (サンプル2では既に同じ系統の代表例を示しています)。

`clockwise_path` / `counterclockwise_path` はサンプル1の `path_along_arc(±π)` とビット単位で同一で、`straight_path` はサンプル1の中段レーンのデフォルト動作です。

---

関連: [ベクトルとジオメトリユーティリティ](04-ベクトル-幾何ユーティリティ-1-space_ops.md) | [方向と定数](03-方向と数学定数.md)
