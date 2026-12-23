# APIの残り:低頻度だが公開されているもの

残りの細かな機能:ビットマップ出力、サブオブジェクトの並べ替え、ファミリ全体への操作、パスに沿った点の取得。描画可能な3つのグループにはそれぞれサンプル動画があります。**描画できない**2つは、その理由がセクション内に書かれており、空の動画スロットはありません。

## 引数

### get_image / show / save_image — 描画不可

```python
def get_image(camera: Camera | None = None) -> Image.Image
def show(camera: Camera | None = None) -> None
def save_image(name: str | None = None) -> None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `camera` | `Camera` または `None` | `None` | カスタムカメラ |
| `name` | `str` または `None` | `None` | ファイル名（拡張子なし）。デフォルトはオブジェクト名 |

> **戻り値**: `get_image` はPIL `Image` を返します。`show` は画像ビューアをポップアップ表示します。`save_image(name)` は現在の `video_dir` の下に `name.png` として保存します。ドキュメントの設計どおり、これらは「これは実際にはどのように見えるか」のデバッグに適しています。

**動画がない理由**: manim 0.21の実装では、これら3つのメソッドは内部で `Camera` を**インポートせずに**参照しており（上流のバグ）、直接呼び出すと `NameError: name 'Camera' is not defined` が発生します。テストではRTMと標準エンジンの両方が**同様にクラッシュ**し、描画する画像がないため、このセクションには動画がありません。

回避策: ビットマップの場合は、レンダリングパイプラインの出力（RTMの記録フレーム / `manim` の `-s` 保存フレーム）を直接使用するか、ポイント配列から自分で描画してください。

```python
from real_time_manim import Square
Square().get_image()   #NameError: name 'Camera' is not defined (両エンジンで同一)
```

### sort / shuffle / invert

```python
def sort(point_to_num_func: Callable[[Point3DLike], float] = lambda p: p[0],
         submob_func: Callable[[Mobject], Any] | None = None) -> Self
def shuffle(recursive: bool = False) -> Self
def invert(recursive: bool = False) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point_to_num_func` | callable | `lambda p: p[0]` | 点からソートキーを計算する（`sort`） |
| `submob_func` | callable または `None` | `None` | サブオブジェクトから直接ソートキーを計算し、**優先される** |
| `recursive` | `bool` | `False` | サブオブジェクトに再帰するかどうか |

> **戻り値**: オブジェクト自身。`submobjects` リストを並べ替えます。これは描画順序と `arrange` が使用する順序に直接影響します。`sort` はデフォルトで中心のx座標でソートし、`shuffle` はランダム化し、`invert` は逆順にします。

#### サンプル: 連続4回の並べ替え

散らばった5つの色付き正方形: `sort`（位置による）→ `invert`（逆順）→ シード付き `shuffle`（ランダム）→ `sort(submob_func=...)`（色名による）。各ステップ後に `arrange` が新しい順序を示します。

```python
import random
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SortShuffleInvertDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # 5つの色
        spots = (LEFT * 3.5 + UP * 1.4, RIGHT * 2.0 + UP * 0.6, LEFT * 1.0 + DOWN * 1.2, RIGHT * 3.2 + DOWN * 1.6, LEFT * 2.4)   # 5つの異なる散らばった位置
        v = VGroup(*[Square(color=c, side_length=0.8).shift(p) for c, p in zip(colors, spots)])   # 最初に散らばせる
        self.add(v)   # シーンに追加
        win.play(Wait(0.9))   # 初期の散らばった位置を見るために一時停止
        v.sort()   #sort: 現在の中心x座標で左から右にリストを並べ替える
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # リスト順に並べる: 位置順の色
        v.invert(recursive=False)   #invert: リストの順序を逆にする
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # 順序が完全に逆になる
        random.seed(7)   # 再現性のために乱数シードを固定
        v.shuffle(recursive=False)   #shuffle: ランダム化
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # ランダムな順序
        v.sort(submob_func=lambda m: str(m.color))   #submob_funcが優先: 色名でソート
        win.play(v.animate.arrange(RIGHT, buff=0.3), run_time=1.0)   # 色名をアルファベット順に
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 5つの色付き正方形は最初にグリッド上に散らばり、その後リストの順序が連続4回変わります。

- `sort()` は現在の**中心x座標**でリストを並べ替えるため、`arrange` 後の色の並びは左から右への位置の並びと一致します。
- `invert()` はリスト全体を逆転させ、再整列後の順序は左右対称になります。
- `shuffle()` はランダム化します（サンプルでは `random.seed(7)` で乱数列を固定しているため、2つのエンジン/2回の実行で同じ結果になります）。
- 最後に `sort(submob_func=lambda m: str(m.color))` は**優先度の高い**サブオブジェクトキーを使用し、色名をアルファベット順に BLUE→GREEN→PURPLE→RED→YELLOW に並べ替えます。

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-sort_shuffle_invert.mp4" controls width="560"></video>

> 注意: これら3つのメソッドは**リストの順序**を変更し（描画順序と `arrange` の両方に影響）、座標には一切触れません。シードなしの `shuffle` は毎回異なる結果になります。
>
> `recursive=True` はサブオブジェクト内のリストも並べ替えます。

### apply_to_family

```python
def apply_to_family(func: Callable[[Mobject], None]) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | `Callable[[Mobject], None]` | — | **点を持つ**すべての子孫に対して一度ずつ呼び出される |

> **戻り値**: オブジェクト自身。`func` を自身と点を持つすべての子孫に対して呼び出します。ループを書くよりも便利です。

#### サンプル: 一括スタイル変更

3つの正方形と2つの円は、それぞれのストロークを1行の `apply_to_family` で一括変更します。`for m in ...` ループよりも3行少なくなります。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyFamilyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        v = VGroup(*[Square(color=BLUE, side_length=0.9) for _ in range(3)])   # 3つの正方形
        v.arrange(RIGHT, buff=0.3).shift(UP * 1.5)
        self.add(v)   # シーンに追加
        v.apply_to_family(lambda m: m.set_stroke(width=6))   # 点を持つすべてのメンバーに対して一度呼び出される
        win.play(FadeIn(v), run_time=0.9)   # 太いストロークの正方形がフェードイン
        g = Group(Circle(radius=0.45), Circle(radius=0.45)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.5)   # 2つの円
        self.add(g)   # シーンに追加
        g.apply_to_family(lambda m: m.set_stroke(color=RED, width=6))   # 円にも同様に機能する
        win.play(FadeIn(g), run_time=0.9)   # 赤い太いストロークの円がフェードイン
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 3つの正方形の列は `apply_to_family(lambda m: m.set_stroke(width=6))` で一度に太いストロークになります。下の2つの円も1行で赤い太いストロークになります。コールバックは**点を持つメンバーにのみ送信され**（コンテナ自体は受け取りません）、手書きのループ `for m in v.family_members_with_points(): f(m)` と同等です。

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-apply_family.mp4" controls width="560"></video>

> 注意: コールバックは**点を持つファミリの全メンバー**を受け取ります。これには（点を持つ場合は）自身も含まれます。新しいオブジェクトを返すのではなく、その場で状態を変更します。
>
> 「毎フレームの一括変更」にはアップデータを使用してください。

### get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point

```python
def get_start() -> Point3D    def get_end() -> Point3D    def get_start_and_end() -> tuple
def get_pieces(n_pieces: float) -> Group
def point_from_proportion(alpha: float) -> Point3D
def proportion_from_point(point: Point3DLike) -> float
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `n_pieces` | `float` | — | 分割するセグメント数（`get_pieces` のみ） |
| `alpha` | `float` | — | パス上の割合 0~1（`point_from_proportion` のみ） |
| `point` | point | — | 割合に逆変換する対象の点（`proportion_from_point` のみ） |

> **戻り値**: `get_start` / `get_end` は**最初/最後の頂点**を返します。`point_from_proportion` / `proportion_from_point` は「曲線上の点を取得する」ための一般的なエントリポイントであり、**基本クラスは `NotImplementedError` を発生させ**、`Line` / `Arc` / `VMobject` などが実装します。`get_pieces(n)` はオブジェクトをn個のセグメントのグループに分割します。最初のいくつかの引数なしメソッドは `np.ndarray` / `tuple` を返します。

#### サンプル: 線上の点の取得とセグメント分割

線の最初と最後の頂点、25%位置の赤い点、`get_pieces(4)` で4つのグラデーション色のセグメントに分割。円では25%の点を取り、`proportion_from_point` で割合 `0.25` に逆変換します。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Line, Dot,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, GREY,
    UP, DOWN, LEFT, RIGHT, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        line = Line(LEFT * 3.5, RIGHT * 0.5, color=YELLOW).shift(UP * 1.5)   # 線分
        self.add(line)   # シーンに追加
        print("get_start =", line.get_start().round(2))   # 最初の頂点
        print("get_end =", line.get_end().round(2))   # 最後の頂点
        p = line.point_from_proportion(0.25)   # パスに沿って25%
        self.add(Dot(color=RED, radius=0.09).move_to(p))   # ドットでマーク
        print("point_from_proportion(0.25) =", p.round(2))
        pieces = line.get_pieces(4)   # 4つのセグメントに分割
        pieces.set_color_by_gradient(RED, BLUE)
        self.add(pieces)   # シーンに追加
        win.play(FadeIn(pieces), run_time=1.0)   # 4つのグラデーションセグメントが表示される
        c = Circle(radius=0.9, color=ORANGE).shift(RIGHT * 3.0 + DOWN * 1.2)   # 円: 曲線上の点を取るのがより直感的
        self.add(c)   # シーンに追加
        q = c.point_from_proportion(0.25)
        print("circle 25% =", q.round(2))
        print("proportion_from_point =", round(c.proportion_from_point(q), 4))   # 割合に逆変換
        win.play(FadeIn(c), run_time=0.9)   # 円がフェードイン
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 黄色い線の `get_start` / `get_end` は最初と最後の頂点座標を出力します。`point_from_proportion(0.25)` はパスに沿って25%の位置の点を取り、赤いドットでマークします（線の左端から4分の1の位置）。`get_pieces(4)` は線を4つのセグメントに分割し、グラデーションで色付けしてフェードインします。4つのセグメントはすべて異なる色になります。

右下の円は曲線上の点を取得して**逆変換**するデモです。`point_from_proportion(0.25)` で点を取り、`proportion_from_point(q)` で割合 `0.25` を正確に計算します。

<video src="../../en_US/02-Mobjects/assets/RTM output/11b-Misc-APIs-path.mp4" controls width="560"></video>

> 注意: `get_start` / `get_end` は点を持たないオブジェクト（空の `Group`）ではエラーになります。先に `has_points()` を確認してください。
>
> `point_from_proportion` は**累積弧長**で点を取ります。これは `Line` / `Arc` / `Circle` のような均一なパスでは直感に合います。`proportion_from_point` は点が**実際にパス上にある**ことを要求します（`Circle` では測定どおり0.25を返しますが、少しでもずれると `ValueError: does not lie on this curve` が発生します）。

### mobject/utils.py renderer base-class factories — 視覚要素なし

```python
def get_mobject_class() -> type           # 現在のレンダラーのMobject基底クラス
def get_vectorized_mobject_class() -> type  # VMobject
def get_point_mobject_class() -> type     # PMobject
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （引数なし） | — | — | 現在のレンダラーに対応する基底クラスを返す |

**動画がない理由**: これら3つの関数は**クラスオブジェクト**（`Mobject` / `VMobject` / `PMobject`）を返し、それ自体は画像を生成しません。印刷にのみ役立ちます。Manim自身のコードやプラグイン作者向けに存在し、**通常のアニメーションスクリプトでは必要もなく呼び出すべきでもありません**：

```python
from real_time_manim import get_mobject_class, get_vectorized_mobject_class, get_point_mobject_class
print(get_mobject_class(), get_vectorized_mobject_class(), get_point_mobject_class())
#<class 'manim.mobject.mobject.Mobject'> <class '...VMobject'> <class '...PMobject'>
```

---

関連: [測定](03-測定-サイズと位置の読み取り.md) | [画面フレームとバナー](11-画面フレームとブランドバナー.md)
