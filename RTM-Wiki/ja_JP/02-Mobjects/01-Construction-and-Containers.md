# 構築、コンテナ、追加・削除

`Mobject` はすべての可視オブジェクトの基底クラスです。このページでは、そのコンストラクタ引数、`Group` コンテナ、子オブジェクトの追加・削除・インデックスアクセスについて説明します。これらはアニメーションスクリプトにおいて避けて通れない4つの入口です。

## 引数

### クラス Mobject

```python
def __init__(self, color: ParsableManimColor | list[ParsableManimColor] = WHITE,
             name: str | None = None, dim: int = 3,
             target: Mobject | None = None, z_index: float = 0) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | color string / `ManimColor` / color list | `WHITE` | オブジェクトの色。**受け付け**：`"red"`、`"#ff0000"`、`RED`、`ManimColor("#83c167")`。色のリストも受け取ります（一部のサブクラスはリストから各子に色を割り当てます）。サブクラスは `init_colors()` でこれを使用してストロークと塗りを設定します |
| `name` | `str \| None` | `None` | オブジェクト名。**受け付け**：任意の文字列。既定ではクラス名（例：`Square`）。`repr` などのデバッグ出力にのみ影響するため、自由に変更できます |
| `dim` | `int` | `3` | 頂点座標の次元。**変更しないでください**：実際には `3` のみが機能します。他の値にすると点配列の次元が一致しなくなります。カスタムサブクラスの純粋な内部パラメータです |
| `target` | `Mobject \| None` | `None` | `.target` キャッシュスロット。**手動で設定しないでください**：`generate_target()` によって設定されます（[06-Copying-Deriving-and-State](06-Copying-Deriving-and-State.md) を参照）。値を強制すると `MoveToTarget` と競合しやすくなります |
| `z_index` | `float` | `0` | レンダリングの描画順序。**受け付け**：任意の数値。大きいほど上に表示されます。`add` の順序とは無関係です（同じ `z_index` の場合のみ `add` の順序にフォールバックします） |

> **戻り値**：なし（インスタンスを構築します）。これら5つの引数はすべてのサブクラス（`Square`、`Text`、`Circle`、…）で `**kwargs` としてそのまま渡されるため、**任意の**サブクラスのコンストラクタで指定できます。

#### サンプル：`color` / `name` / `z_index` の変更

同じ大きさの2つの正方形を重なるようにずらします。後からシーンに追加された方は青ですが、赤の方が大きな `z_index=2` を持つため、重なり部分では常に赤が青の上に表示されます。これが `z_index` の役割です。`name` はフレームを変更せず、コンソール出力のオブジェクト名のみを変更します。`dim` / `target` は内部パラメータです。サンプルでは現在の値を確認のために出力するだけです。

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        front = Square(color=RED, side_length=2.4, fill_opacity=0.8, name="hero", z_index=2)   # 名前 "hero"、レイヤー2
        back = Square(color=BLUE, side_length=2.4, fill_opacity=0.8)   # 残りはすべて既定：名前はクラスから取得、z_index=0
        back.shift(RIGHT * 1.2)   # 少し右にずらして2つの正方形が重なるようにする
        self.add(front, back)   # "front"が "back"より先に追加されたが、より高いレイヤーが上に表示される
        print("color =", back.color, "| name =", back.name, "| dim =", back.dim)   # 色、名前、頂点座標の次元
        print("target =", front.target, "| z_index =", front.z_index, back.z_index)   # targetキャッシュは既定では空
        win.play(FadeIn(front), FadeIn(back), run_time=0.6)   # 両方の正方形を一緒にフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：最初にRTMウィンドウを開いてシーンをバインドし、次に2つの同一の正方形を作成します。赤い方は `hero` という名前でレイヤー2、青い方は何も指定せずすべて既定値を使用します。青い方を右に1.2ずらして重ね、その後両方をシーンに「赤が先、青が後」の順で追加します。

コンソールにはコンストラクタ引数 `color` / `name` / `dim` / `target` / `z_index` の実際の値が出力されます。フレーム上では、青が後からシーンに追加されたにもかかわらず、重なり部分で赤を覆っていないことが確認できます。これは大きな `z_index` が上にレンダリングされるためです。

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-ctor.mp4" controls width="560"></video>

> 注意：
>
> - `Square` は既定ではストロークのみで塗りがありません。サンプルでは明示的に `fill_opacity=0.8` を渡しています。そうしないと両方の正方形が中空になり、重なり部分でどちらが上かを判別できません。
> - `z_index` は等しい場合のみ `add` の順序にフォールバックするため、「後から `add` したものが上」というのは、既定の `z_index` がすべて0であることによる偶然にすぎません。
> - `target` を手動で設定しないでください。それは `generate_target()` の領域です。

### クラス Group

```python
def Group(*mobjects: Mobject, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | any `Mobject` | — | グループに入れるオブジェクト。**任意の型を受け付けます**（`Text`、`ImageMobject` などの純粋な幾何オブジェクト以外も含む） |
| `**kwargs` | `Any` | — | `Mobject.__init__` に転送されるため、[前のセクション](#class-mobject)の5つの引数（`color=`, `z_index=` など）もここで使用できます |

> **戻り値**：新しい `Group`。独自のメソッドは持たず（`Mobject` のセットを使用します）。`VGroup` との違い：`VGroup` はベクターオブジェクト（`VMobject` サブクラス）のみを受け付け、それ以外は `TypeError` を発生させますが、`Group` はすべてを受け付けます。同じオブジェクトをグループに2回追加しても無視されます（2つのコピーを作るには、最初に `.copy()` を呼びます）。

#### サンプル：異なる型を混在させる `Group`

正方形、テキスト、ドットという3つの異なる型のオブジェクトを1つの `Group` に入れ、その後1つのオブジェクトとして配置してフェードインします。また、重複した追加が無視されることと、`VGroup` が非ベクターオブジェクトを拒否することも示します。

```python
from real_time_manim import Scene, Mobject, Group, VGroup, Square, Circle, Text, Dot, \
    BLUE, YELLOW, GREEN, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class GroupDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.2)   # 正方形
        label = Text("G", font_size=48, color=YELLOW)   # テキスト：正方形とは異なるクラス
        dot = Dot(color=GREEN, radius=0.35)   # ドット：さらに別の型
        g = Group(sq, label, dot, z_index=1)   # "Group"は任意の型を受け付け、"z_index"はMobjectに転送される
        g.arrange(RIGHT, buff=0.6)   # 3つの子を一列に並べる
        self.add(g)   # グループ全体をシーンに追加
        print("len(g) =", len(g), "| type =", [type(m).__name__ for m in g])   # 3つの子がすべて存在する
        g.add(sq)   # 同じオブジェクトをもう一度追加：無視され、1つのコピーのみ保持される
        print("len(g) after duplicate add =", len(g))   # 依然として3
        try:
            VGroup(Mobject())   # "VGroup"はベクターオブジェクトのみを受け付ける
        except TypeError as exc:   # 裸の "Mobject" にはベクターデータがない
            print("VGroup rejects non-vector objects ->", exc)
        win.play(FadeIn(g), run_time=0.6)   # グループ全体をフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：正方形、テキスト `G`、ドットという3つの異なる型のオブジェクトを1つの `Group` に入れ、`arrange` で一列に並べ、グループ全体をシーンに追加して1つとしてフェードインします。コンソールにはグループが3つの子を持ち、それぞれの型を出力します。その後、正方形をもう一度 `add` しますが、グループは依然として3つのままです。重複は無視されます。最後に、裸の `Mobject` を使用して `VGroup` を構築し、`TypeError` が発生することで `VGroup` がベクターオブジェクトのみを受け付けることを証明します。

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-group.mp4" controls width="560"></video>

> 注意：`Group.arrange` などの配置メソッドは各子のバウンディングボックスを使用するため、テキストと幾何オブジェクトを混在させても問題ありません。ただし、`Group` をスライスする (`g[1:3]`) と、戻り値も `Group` であり、`VGroup` にはなりません。グループ全体に対して `set_fill` などのベクタースタイルの操作を行うには、`VGroup` の方が便利です。

### add / remove / add_to_back / insert

```python
def add(*mobjects: Mobject) -> Self
def remove(*mobjects: Mobject) -> Self
def add_to_back(*mobjects: Mobject) -> Self
def insert(index: int, mobject: Mobject) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 追加/削除するオブジェクト（`add` / `remove` / `add_to_back`）。`add` は重複を無視して警告を出力し、`remove` は存在しないオブジェクトを黙って無視します |
| `index` | `int` | — | `insert` の位置。負の値はPythonのリストの規則に従います |
| `mobject` | `Mobject` | — | `insert` で挿入するオブジェクト |

> **戻り値**：すべてメソッドチェーンのために `self` を返します。**レンダリング順序 = `submobjects` リストの順序**：リストの先頭が最初に描画され（下）、末尾が最後に描画されます（上を覆います）。
>
> - `add` は末尾に追加します（上）。
> - `add_to_back` は先頭に追加します（下）。
> - `insert` は位置を正確に設定します。
>
> 親がすでにシーンにある場合、新しく追加された子は自動的に表示されます。

#### サンプル：`add` / `remove` / `add_to_back` / `insert`

赤い正方形と青い円盤が繰り返しレイヤリングを調整します。末尾に追加すると正方形を覆い、`remove` で取り除くと正方形のみが残り、`add_to_back` で先頭に追加すると正方形の下に潜り、`insert(1, ...)` で再び末尾に戻ります。

```python
from real_time_manim import Scene, Group, Square, Circle, \
    RED, BLUE, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddRemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        box = Square(color=RED, side_length=2.6, fill_opacity=0.8)   # 赤い正方形（塗りあり）
        disc = Circle(color=BLUE, radius=1.25, fill_opacity=0.8)   # 青い円盤（塗りあり）
        g = Group(box)   # まず正方形を "Group" に入れる
        g.add(disc)   # add：円盤が末尾に追加され、正方形の上に表示される
        self.add(g)   # グループ全体をシーンに追加
        win.play(FadeIn(g), run_time=0.5)   # フェードイン：円盤が正方形の中心を覆う
        g.remove(disc)   # remove：円盤がグループから離れ、画面上には正方形のみが残る
        win.play(Wait(0.4))   # 結果を見るために0.4秒停止
        g.add_to_back(disc)   # add_to_back：円盤が先頭に追加され、正方形の下に表示される
        win.play(Wait(0.4))   # 結果を見るために0.4秒停止
        g.remove(disc)   # まず取り除く：insertは重複を除去しないため、既存のオブジェクトは2つ目の参照を得る
        g.insert(1, disc)   # insert：インデックスで末尾に挿入し、円盤が再び正方形を覆う
        win.play(Wait(0.4))   # 結果を見るために0.4秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：赤い正方形と青い円盤が `Group` に入り、リスト順序のいくつかの変更によってレイヤリングがどのように変わるかを示します。

- `add` は円盤を末尾に追加し、正方形を覆います。
- `remove` はそれを取り除き、画面上には正方形のみが残ります。
- `add_to_back` はそれを先頭に追加するため、正方形の下に潜ります（中心が赤い正方形に覆われます）。
- 最後に、まず `remove` してから `insert(1, disc)` でインデックスにより末尾に挿入し、円盤が再び正方形の上に戻ります。

3つの `Wait` はそれぞれ0.4秒停止し、各ステップの結果を確認できるようにします。

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-add_remove.mp4" controls width="560"></video>

> 注意：
>
> - これらのメソッドは**即座に**効果を発揮し、トランジションアニメーションはありません。「追加する」プロセスを演出するには、`FadeIn` / `Write` などのアニメーションクラスを使用します。
> - `remove` は親子関係を解除するだけで、オブジェクト自体は存在し続け、いつでも別の場所に `add` できます。
> - 同じオブジェクトを2回 `add` することは無視されますが、`insert` は重複を**除去しません**。リスト内に既に存在するオブジェクトは2つ目の参照を得るため、移動するにはまず `remove` してから `insert` します。

### インデックス、スライス、反復

```python
def __getitem__(value: int | slice) -> Mobject | Group
def __iter__() -> Iterator[Mobject]
def __len__() -> int
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `value` | `int` / `slice` | — | 子のインデックスまたはスライス。負のインデックスはPythonのリストの規則に従います |

> **戻り値**：`int` インデックスは子 `Mobject` を返し、`slice` は**同じ型**の新しいグループを返します（`VGroup` をスライスしても `VGroup` が返されます）。`len()` は子の数を返し、`for` ループは直接の子を順番に生成します。これは `split()`（「self + 直接の子」）によって支えられており、より深いレベルを自動的に展開することはありません。

#### サンプル：`mob[i]` / `mob[a:b]` / 反復

5つの正方形が一列に並びます。インデックスで3番目を取り出して上に動かし、スライスで中央の2つを取り出して色を変更し、最後にグループ全体を反復して型を出力します。

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, BLUE, GREEN, YELLOW, PURPLE, ORANGE, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class IndexingDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        colors = (RED, BLUE, GREEN, YELLOW, PURPLE)   # 5つの色
        g = VGroup(*[Square(color=c, side_length=0.9) for c in colors])   # 5つの正方形を "VGroup" に入れる
        g.arrange(RIGHT, buff=0.35)   # 一列に並べる
        self.add(g)   # グループ全体をシーンに追加
        print("len(g) =", len(g))   # 子の数
        print("g[0] =", type(g[0]).__name__, "| g[1:3] =", type(g[1:3]).__name__)   # スライスは同じ型の新しいグループを返す
        win.play(g[2].animate.shift(UP * 1.2), run_time=0.5)   # インデックスで取り出した子は直接アニメーションできる
        part = g[1:3]   # 中央の2つの正方形をスライスで取り出す
        win.play(part.animate.set_color(ORANGE), run_time=0.5)   # これら2つだけ色を変更する
        print("iteration =", [type(m).__name__ for m in g])   # forループは子を順番に生成する
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：5つの異なる色の正方形が一列に並んで画面に表示されます。まず子の数のために `len(g)` を出力し、スライスが同じ型の新しいグループを返すかどうかを確認するために `type(g[1:3])` を出力します。次に `g[2]` がインデックスで3番目の正方形を取り出し、その `animate` を再生して上に動かします。続いて `g[1:3]` が中央の2つをスライスで取り出し（これらは元のグループの子への参照であり、コピーではありません）、両方をオレンジ色に変更します。最後に `for` ループがグループ全体を反復して型を出力します。

<video src="../../en_US/02-Mobjects/assets/RTM output/01-Construction-and-Containers-indexing.mp4" controls width="560"></video>

> 注意：スライスは**子への参照**を返し、コピーではありません。そのため `part.animate.set_color(...)` は元のグループ内のまさにその2つの正方形を変更します。独立したコピーには `.copy()` を使用してください。また、スライス/反復は「直接の子」レベルしか見ません。`VGroup` の中にネストされた `VGroup` は自動的に展開されず、そのインデックスは依然として1つの全体です。

---

関連：[Positioning](02-Positioning.md) · [Copying, Deriving and State](06-Copying-Deriving-and-State.md)