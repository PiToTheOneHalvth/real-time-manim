# 構築、コンテナ、および追加/削除（上級）

ファミリーツリー走査、一括属性設定、構築フック — カスタムサブクラスやユーティリティ関数を書くときにのみ使うAPI。通常のアニメーションスクリプトでは、存在を知っておくだけで十分です。

## 引数

### get_family / family_members_with_points / split

```python
def get_family(recurse: bool = True) -> list[Mobject]
def family_members_with_points() -> list[Mobject]
def split() -> list[Mobject]
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `recurse` | `bool` | `True` | OpenGL版とのシグネチャ互換性のためだけに保持されており、値が何であっても動作は同じです |
| （他の2つは引数を取らない） | — | — | — |

> **戻り値**: `get_family` は **self + すべての子孫** のフラットなリストを返します（深さ優先、重複なし）。`family_members_with_points` は **実際に頂点を所有する** オブジェクトのみを保持します（コンテナ自身と空のグループは除外されます）。`split` は「self（点を持つ場合）+ **直接の** 子」を返し、これがインデックス付けと反復の基礎になります。

#### サンプル: 3種類のファミリーツリー走査

外側の `Group` が、2つの正方形を含む `VGroup`、空の `Group`、そして単独の正方形を保持しています。3つの走査それぞれが何を返すかは一目瞭然で、最後に `family_members_with_points` の各オブジェクトに色を付けます — 実際の3つの正方形だけが色付きます。

```python
from real_time_manim import Scene, Group, VGroup, Square, \
    RED, BLUE, GREEN, ORANGE, YELLOW, PURPLE, RIGHT, UP, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FamilyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" というRTMウィンドウにバインド
        inner = VGroup(Square(color=RED, side_length=1.0), Square(color=BLUE, side_length=1.0))   # 内側レイヤー：2つの正方形
        inner.arrange(RIGHT, buff=0.4)   # 内側レイヤーを整列
        empty = Group()   # 空のコンテナ：頂点が1つもない
        solo = Square(color=GREEN, side_length=1.0)   # 単独の正方形
        outer = Group(inner, empty, solo)   # 外側レイヤー：内側グループ、空グループ、正方形1つ
        inner.shift(LEFT * 2.2)   # 内側グループを左に配置（arrangeを使わない：空グループは幅ゼロで、互いに押しつぶされてしまうため）
        solo.shift(RIGHT * 2.2)   # 単独の正方形を右に配置
        outer.shift(UP * 1.0)   # ツリー全体を少し持ち上げる
        self.add(outer)   # ツリー全体をシーンに追加
        print("get_family =", len(outer.get_family()), [type(m).__name__ for m in outer.get_family()])   # self + すべての子孫
        print("family_members_with_points =", [type(m).__name__ for m in outer.family_members_with_points()])   # 頂点を所有するもののみ
        print("split =", [type(m).__name__ for m in outer.split()])   # self（点を持つ場合）+ 直接の子
        for i, m in enumerate(outer.family_members_with_points()):   # shift/scaleが実際に作用するオブジェクト
            m.set_color([ORANGE, YELLOW, PURPLE][i])   # 1つずつ色を付ける：3つの正方形だけが色付く
        win.play(Wait(0.6))   # 0.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：3階層のオブジェクトツリー（外側の `Group` → 2つの正方形の内側 `VGroup` + 空の `Group` + 単独の正方形）を構築し、画面上に表示された後に3つの走査の結果を出力します：

- `get_family` はツリー全体をフラット化します（すべてのコンテナ自身も含む）。
- `family_members_with_points` は頂点を所有する3つの正方形のみを残します。
- `split` は1階層のみを見ます。

最後に、3つの正方形が `family_members_with_points` の順にオレンジ、黄、紫に色付けされます — 画面上で色が変わるものはまさに「実際に幾何データを所有している」3つです。

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-family.mp4" controls width="560"></video>

> 注意: `shift` / `scale` / `rotate` などの幾何変換が実際に作用するオブジェクトの集合は `family_members_with_points()` であるため、空のコンテナは伸縮されず、テキストは全体として移動し、そのグリフの点集合はそれに従います。`get_family` の `recurse` 引数は飾りです（OpenGL版のみが使用します）。`False` を渡しても1階層だけが得られるとは期待しないでください。

### has_points / has_no_points / get_num_points

```python
def has_points() -> bool
def has_no_points() -> bool
def get_num_points() -> int
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （すべて引数を取らない） | — | — | 空のコンテナ（新しく作られた `Group`）は0ポイントを持ちます。`Square` のような幾何オブジェクトは頂点を所有します。`Text` 自体は0ポイントです — すべてグリフの子に存在します。 |

> **戻り値**: `has_points` / `has_no_points` は `bool` を返し、`get_num_points` は `int` を返します。

#### サンプル: 空のコンテナ / 正方形 / テキストのポイント数

3つのオブジェクトそれぞれのポイント数を問い合わせます。空の `Group` はすべて「空」、`Square` は16頂点を所有し、`Text` 自体は0ポイントで、ポイントはグリフの子に分散しています。

```python
from real_time_manim import Scene, Group, Square, Text, \
    BLUE, YELLOW, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" というRTMウィンドウにバインド
        g = Group()   # 空のコンテナ
        sq = Square(color=BLUE, side_length=1.6)   # 頂点を持つ正方形
        txt = Text("points", font_size=36, color=YELLOW)   # テキスト：ポイントはグリフの子に存在
        sq.shift(LEFT * 3.2)   # 正方形を左に配置
        txt.shift(RIGHT * 2.4)   # テキストを右に配置
        self.add(sq, txt)   # 両方のオブジェクトをシーンに追加
        print("empty Group: has_points =", g.has_points(), "has_no_points =", g.has_no_points(), "get_num_points =", g.get_num_points())   # すべて「空」
        print("Square: has_points =", sq.has_points(), "get_num_points =", sq.get_num_points())   # 正方形は頂点を所有
        print("Text itself get_num_points =", txt.get_num_points(), "| glyphs =", [m.get_num_points() for m in txt.submobjects])   # ポイントはグリフにある
        win.play(FadeIn(sq), FadeIn(txt), run_time=0.5)   # 両方のオブジェクトをフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：空の `Group`、`Square`、`Text("points")` のポイント数を問い合わせてコンソールに出力します — 空のグループは `has_points=False` / `has_no_points=True` / カウント0、正方形のカウントは16（形状サンプルポイント）、テキスト **自体** は0ポイントで、各文字のグリフの子だけが頂点を所有します。正方形とテキストが画面上にフェードインするので、コンソールの数値をオブジェクトと対応させられます。

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-points.mp4" controls width="560"></video>

> 注意: 複雑なオブジェクトの総頂点数を数えるには、`Text` に対して `get_num_points` を直接呼ぶのではなく、`get_all_points().shape[0]`（[03-Measurement](03-Measurement.md) 参照）を使用してください — 後者は0しか返しません。これら3つのメソッドは純粋なクエリであり、状態を変更しません。

### set

```python
def set(**kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` | any | — | 「属性名=値」のペア。`mob.foo = v` と1つずつ書くのと同等です。実際にオブジェクトに存在する属性（`width=`、`color=`、`fill_opacity=` など）を受け付けます。 |

> **戻り値**: `self`。チェーン可能です。主に `.animate` と共に使用します（[07-animate-Syntax](07-animate-Syntax.md) 参照）：`win.play(rect.animate.set(width=7))`。レガシーの `mob.get_foo()` / `mob.set_foo(v)` はまだ動作しますが、`DeprecationWarning` を発します。属性アクセスまたは `set` を優先してください。

#### サンプル: `.animate` を使った `set`

`rect.animate.set(width=..., color=...)` は複数の属性を一度に変更し、トランジションを再生します。`animate` なしの `set` は即座に変更します。その後、レガシーの `set_width` が `DeprecationWarning` を表示します。

```python
import warnings

from real_time_manim import Scene, Rectangle, \
    BLUE, ORANGE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" というRTMウィンドウにバインド
        rect = Rectangle(width=3.0, height=1.4, color=BLUE, fill_opacity=0.6)   # 長方形
        self.add(rect)   # シーンに追加
        win.play(rect.animate.set(width=5.0, color=ORANGE), run_time=0.7)   # animate付きの "set"：一度に複数の属性を変更
        rect.set(fill_opacity=1.0)   # "animate"なしでは変更は即座に反映
        print("rect.width =", rect.width, "| rect.color =", rect.color)   # 属性を読み戻して確認
        with warnings.catch_warnings(record=True) as w:   # レガシーの get_foo / set_foo は警告を発する
            warnings.simplefilter("always")
            rect.set_width(4.0)   # レガシースタイル：動作しますが DeprecationWarning を発します
            print("legacy warning =", [str(x.message)[:24] for x in w])   # 警告テキストを覗き見る
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：半透明の青い長方形が画面に表示されます。`rect.animate.set(width=5.0, color=ORANGE)` は「幅を広げる」と「オレンジ色にする」を **1つの** トランジションアニメーションに結合します。その後、`animate` なしの `rect.set(fill_opacity=1.0)` は直接代入で即座に反映されます。コンソールは読み戻した `width` / `color` を出力して変更を確認します。最後にレガシーの `rect.set_width(4.0)` が幅を一度変更し、それが発する `DeprecationWarning` のテキストがキャプチャされて出力されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set.mp4" controls width="560"></video>

> 注意: `.animate.set(...)` の属性は開始状態と終了状態の間で補間可能である必要があります（数値と色は問題ありません）。文字列属性は即座にジャンプするだけです。`set` は妥当性チェックを行わないため、属性名を綴り間違えても単なる動的代入となり、画面上の反応も追跡できるエラーもありません。属性が存在するか不明な場合は、`dir(mob)` を実行して確認してください。

### set_default (classmethod)

```python
def set_default(**kwargs: Any) -> None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` | any | — | `__init__` のキーワード引数で上書きする値。例：`side_length=1.0` |

> **戻り値**: `None`。**そのクラス** の以降の構築に対するデフォルトを変更します。以降に作成されるオブジェクトにのみ影響し、既存のオブジェクトには影響しません。引数なしで呼び出すと **元のデフォルトを復元** します。

#### サンプル: デフォルトの辺の長さを変更する `set_default`

正方形を構築 → `Square` のデフォルトの辺の長さを1に、色を黄色に変更 → 新しいデフォルトを使用してもう1つ構築 → 引数なしで呼び出して復元 → もう1つ構築。3つの正方形が比較のために一列に並びます。

```python
from real_time_manim import Scene, VGroup, Square, \
    YELLOW, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" というRTMウィンドウにバインド
        before = Square()   # デフォルトの正方形：辺の長さ2、白
        Square.set_default(side_length=1.0, color=YELLOW)   # "Square" のデフォルトの辺の長さを1に、デフォルトの色を黄色に変更
        after = Square()   # 新しいオブジェクトは新しいデフォルトを使用
        Square.set_default()   # 引数なしで呼び出す：元のデフォルトを復元
        back = Square()   # もう1つ構築：デフォルトに戻る
        trio = VGroup(before, after, back)   # 3つの正方形を1つのグループに
        trio.arrange(RIGHT, buff=0.8)   # サイズの違いがはっきり分かるように整列
        self.add(trio)   # シーンに追加
        print("side length:", before.width, after.width, back.width)   # 2.0 1.0 2.0
        win.play(FadeIn(trio), run_time=0.6)   # グループ全体をフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：まずデフォルトから白い正方形を構築します（`Square` のデフォルトの辺の長さは **2**）。次に `Square.set_default(side_length=1.0, color=YELLOW)` が `Square` の構築デフォルトを変更し、その直後に構築された正方形は小さな黄色いものになります。引数なしで `Square.set_default()` を呼び出すと元のデフォルトが一括で復元され、3番目の正方形は大きな白いものに戻ります。3つの正方形は一列に並んでフェードインし、コンソールは辺の長さ `2.0 1.0 2.0` を出力します — 既に構築されたオブジェクトは影響を受けず、後に構築されたものだけが新しいデフォルトを使用します。

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-set_default.mp4" controls width="560"></video>

> 注意:
>
> - `set_default` は **クラスレベルのグローバルな変更** であり、以降のすべてのコードに影響し続けます。`set_default()` で復元するか、手動で古い値を渡し直すことを忘れないでください。
> - 既存のオブジェクトには影響しません。既存のオブジェクトを一括変更するには `set` や `set_color` などのインスタンスメソッドを使用してください。
> - `Square` のデフォルトの辺の長さは2であり、1ではありません。想定したサイズでレイアウトしないでください。

### reset_points / generate_points / init_colors

```python
def reset_points() -> Self
def generate_points() -> Self
def init_colors(propagate_colors: bool = True) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `propagate_colors` | `bool` | `True` | `init_colors` 専用：色をファミリー全体に伝播させるかどうか |

> **戻り値**: すべて `self` を返します。これらはコンストラクタ内で順番に呼び出される3つのフックです：`points` をクリア → 形状を生成 → `color` からスタイルを初期化。**カスタム `Mobject` サブクラスを書くときにのみオーバーライドする必要があります**。通常のスクリプトでは呼び出しません。

#### サンプル: カスタムサブクラスと3つのフック

カスタムの `WideCircle` は `generate_points` をオーバーライドして円を横長の楕円に伸ばします。比較用の通常の円は「クリア → 再生成 → 再着色」の手順を手動で行い、原点で消えて再び現れるのを観察します。

```python
from real_time_manim import Scene, VGroup, Circle, \
    GREEN, BLUE, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class WideCircle(Circle):   # カスタムサブクラス：構築フックで形状を変更
    def generate_points(self):   # コンストラクタは形状を生成するためにこれを呼び出す
        super().generate_points()   # まず "Circle" のデフォルト形状を生成
        self.stretch(1.6, 0)   # 次に水平方向に伸ばして「横長の楕円」にする


class HooksDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" というRTMウィンドウにバインド
        wc = WideCircle(radius=0.9, color=GREEN)   # カスタムサブクラス：生成後に伸ばされる
        c = Circle(radius=0.9, color=BLUE)   # 比較用の通常の円
        duo = VGroup(wc, c)   # 2つの円を1つのグループに
        duo.arrange(DOWN, buff=0.6)   # 縦に積み重ねる
        self.add(duo)   # シーンに追加
        win.play(FadeIn(duo), run_time=0.5)   # フェードイン：横長の楕円が上
        c.reset_points()   # すべての頂点をクリア：円が消える
        win.play(Wait(0.5))   # 0.5秒停止して消えるのを確認
        c.generate_points()   # 形状を再生成：デフォルトの円が原点に再び現れる
        c.init_colors()   # "color" からスタイルを再初期化
        win.play(Wait(0.5))   # 0.5秒停止して結果を確認
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：カスタムの `WideCircle` は `generate_points` をオーバーライドし、まずデフォルトの円を生成してから水平方向に1.6倍伸ばすため、画面上の上側は横長の楕円、下側の通常の円が比較対象です。その後、通常の円に対して3つのフックが順に呼び出されます：

- `reset_points()` は頂点をクリアします（円はその場で消えます）。
- `generate_points()` は形状を再生成します。
- `init_colors()` は `color` から再着色します。

円は **原点** に再び現れます（`generate_points` は原点の周りに形状を生成し、古い位置を記憶しません）。

<video src="../../en_US/02-Mobjects/assets/RTM output/01b-Construction-and-Containers-Advanced-hooks.mp4" controls width="560"></video>

> 注意: `generate_points` はサブクラスが **実際にオーバーライド** している場合にのみ機能します。`Circle` / `Arc` はフック内で形状を生成するため、オーバーライドも再呼び出しも機能しますが、`Square` / `Triangle` / `Polygon` は `__init__` で直接ポイントを設定し、基底クラスの `generate_points` は何もしないため、それらに対して `reset_points()` の後に `generate_points()` を呼び出しても形状は **戻りません**（0.21で確認）。また、再生成された形状は原点に位置し、頂点レイアウトが変わる可能性があります。位置とスタイルを保つには、自分で `move_to` / `init_colors` を追加してください。

---

関連: [構築とコンテナ](01-Construction-and-Containers.md) · [スタイルと色](05-Style-and-Color.md)