# コンテンツの表示: 追加/削除とZオーダー

オブジェクトを画面に置き、取り除き、その重なり順を調整します。RTMは毎フレーム、`scene.mobjects`の順序に従って描画するため、追加順序が描画順序となります。先に追加されたものは下になり、後から追加されたものはそれらを覆います。前面リスト(`foreground_mobjects`)は常に最前面に描画されます。

## 引数

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 画面に置くオブジェクト。複数同時に渡せます。**任意の** `Mobject` を受け取ります。追加順で奥から手前に描画され(先に追加されたものが下)、チェーン用に `Scene` 自身を返します。既にシーンにあるオブジェクトを再度 `add` すると最前面に移動します。 |

#### サンプル: `Scene.add`

3つの図形が1つずつ追加され、誰が誰を覆うかが一目でわかります。アニメーションで新たに追加されたオブジェクト(小さな緑の四角形)はすぐに最前面へ行きます。

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Text,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン"self"をRTMウィンドウ"win"にバインド
        back = Square(color=BLUE, side_length=2.5)   # 最初に追加される四角形
        mid = Circle(color=RED, radius=1.6)   # 2番目に追加される円
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   # 3番目に追加される三角形
        self.add(back)   # 先に追加されたものは下に描画される
        self.add(mid, top)   # 後から追加されたものが覆う。複数同時に渡せる
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   # 最後に追加されたテキストが最前面
        win.play(Wait(0.5))   # 0.5秒ホールドして誰が誰を覆うか確認
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=0.5)   # アニメーションで新たに追加されたオブジェクトはすぐに最前面へ
        win.play(Wait(0.5))   # さらに0.5秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 最初に青い四角形、次に赤い円、次に黄色い三角形、最後にタイトル行を追加します。描画は追加順で下から上に行われるため、円が四角形を覆い、三角形が円を覆い、タイトルがすべての図形を覆います。

次に `FadeIn` が小さな緑の四角形を表示します。これは「アニメーションで新たに追加されたオブジェクト」として数えられ、同様にすぐに最前面へ行きます。全体のプロセスにZオーダーの呼び出しは一切なく、すべて `add` の順序に依存しています。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> 注意: アニメーションを通じてオブジェクトを追加する場合もこのルールに従います。`win.play(FadeIn(x))` の `x` がシーンにない場合、それは登録されてリストの最後(最前面)に追加されます。既にシーンにあるオブジェクト(ある `Group` の子でさえ)は再ソートされず、その場に留まります。

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 画面から取り除くオブジェクト。複数同時に渡せます。`Scene` 自身を返します。子オブジェクトも処理します。`Group` から1つの子を削除すると、そのグループは「解散」し、残りのメンバーはトップレベルのオブジェクトとして保持されます。 |

#### サンプル: `Scene.remove`

円が四角形を覆っています。円を `remove` すると、下にある四角形が見えるようになります。

```python
from real_time_manim import Scene, Square, Circle, BLUE, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン"self"をRTMウィンドウ"win"にバインド
        back = Square(color=BLUE, side_length=2.5)   # 覆われている四角形
        front = Circle(color=RED, radius=1.6)   # 最前面の円
        self.add(back, front)   # 円が四角形を覆うように画面に配置
        win.play(Wait(0.5))   # まず「円が四角形を覆っている」ことを確認
        self.remove(front)   # 円を画面から取り除き、下の四角形を露出
        win.play(Wait(0.5))   # 効果を確認するためさらに0.5秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず四角形と円をシーンに入れ(円が後で追加され、四角形を覆う)、0.5秒待って遮蔽を確認します。その後 `remove` が円を画面から取り除き、覆われていた青い四角形が即座に完全に見えるようになります。仕上げにさらに0.5秒待ちます。

`remove` は即座に効果を発揮し、アニメーションは必要ありません。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> 注意: `remove` に渡すオブジェクトはシーン内に存在する必要があります(存在しない場合は何も起こりません)。RTMは内部で同じエントリを通ります。`Uncreate`、`FadeOut` などの「消失」アニメーションは、ラップアップ時に `scene.remove` を呼び出してオブジェクトを取り除きます。

### `Scene.clear`

```python
def clear(self) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| (引数なし) | — | — | ワンキーで画面から消去: `mobjects` と `foreground_mobjects` の両方のリストを空にします。`Scene` 自身を返します。「ページめくり」スタイルのシーン切り替えによく使われます。 |

#### サンプル: `Scene.clear`

画面をクリアした後、新しいタイトルを表示します。まるでページをめくるようです。

```python
from real_time_manim import Scene, Square, Circle, Text, BLUE, RED, YELLOW, GREEN, LEFT, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン"self"をRTMウィンドウ"win"にバインド
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   # 四角形を表示
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   # 円を表示
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   # タイトルを追加
        win.play(Wait(0.5))   # まず画面の内容を確認
        self.clear()   # ワンキークリア: mobjectsとforeground_mobjectsの両方が画面から消える
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   # 新しいタイトルを表示
        win.play(Wait(0.5))   # 新しいタイトルだけが画面に残る
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず四角形、円、黄色いタイトルを表示し、0.5秒待って内容を確認します。次に `clear()` がすべてのオブジェクトを一括で画面から取り除き(前面リストもクリア)、新しい緑のタイトルを表示して0.5秒待ちます。画面は「3つのオブジェクト」から「1つのタイトル」へ変わり、これが1ページめくりです。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> 注意: `clear()` はシーンからオブジェクトを取り除くだけで、オブジェクト自体を破壊しません。再び使用するには、もう一度 `add` するだけです。`foreground_mobjects` もクリアするため、クリア後は前面を再登録する必要があります。

### Zオーダー調整: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | Zオーダーを調整するオブジェクト。`bring_to_front` はそれらを再 `add` して最前面へ移動し、`bring_to_back` は最背面へ移動します。いずれも `Scene` 自身を返します。 |
| `*to_remove` / `mobject` | `Mobject` | — | 前面として登録/解除するオブジェクト。前面オブジェクトは常に最前面に描画されます(後から他のオブジェクトが追加されたり、アニメーションオブジェクトが行き来しても)。タイトル、凡例、拡大鏡の枠などに適しています。 |

#### サンプル: Zオーダー調整

四角形がレイヤーを変え、大きな円がタイトルを横切ります。まず `bring_to_front` / `bring_to_back` で「誰が上か」が変わるのを見て、次にタイトルが前面に登録されると大きな円を覆い、登録が解除されると再び円に覆われる様子を見ます。

```python
from real_time_manim import Scene, Square, Circle, Text, BLUE, RED, GREEN, YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン"self"をRTMウィンドウ"win"にバインド
        self.play = win.play   # 最前面ルールはwin.play内でオブジェクトを再ソートするため、最初に接続しておく
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6)   # 最初に追加される青い四角形
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6)   # 後から追加され、青を覆う赤い四角形
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   # 最前面に置くタイトル
        self.add(blue, red)   # 赤が上、青が下
        win.play(Wait(0.5))
        self.bring_to_front(blue)   # 青い四角形を最前面へ移動
        win.play(Wait(0.5))
        self.bring_to_back(blue)   # 青い四角形を最背面へ戻す
        win.play(Wait(0.5))
        self.add(title)   # まずタイトルを通常のオブジェクトとして画面に配置
        sweep = Circle(color=GREEN, radius=2.8, fill_opacity=1).shift(LEFT * 9 + UP * 3.5)   # タイトルを横切る塗りつぶしの大きな円
        self.add(sweep)   # 後から追加された円がタイトルを覆う
        win.play(sweep.animate.shift(RIGHT * 8), run_time=0.8)   # 大きな円が横切り、タイトルを覆う
        self.add_foreground_mobject(title)   # タイトルを前面に登録: すぐに最前面へ浮上
        win.play(Wait(0.5))   # 0.5秒ホールド: タイトルが円を覆う
        self.remove_foreground_mobject(title)   # 前面登録を解除。しかしタイトルはaddによってリスト末尾へ移動済みなのでまだ最前面
        self.bring_to_back(title)   # 下に戻すには自分で押し戻す必要がある
        win.play(Wait(0.5))   # 0.5秒ホールド: タイトルは再び円に覆われる
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 2つの重なる四角形。`bring_to_front(blue)` で青い四角形が赤を覆い、`bring_to_back(blue)` で赤の下に戻ります。重なりの所有権がそれに応じて反転します。

次に、塗りつぶしの緑の円が左から右へタイトルを横切り、それを覆います。その時点で `add_foreground_mobject(title)` がタイトルを前面として登録し、すぐに緑の円の上に浮かびます。最後に `remove_foreground_mobject(title)` が前面登録を解除し、`bring_to_back(title)` がそれを最背面へ押し戻すので、タイトルは再び緑の円に覆われます。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> 注意: 2つの落とし穴があります。
>
> ① `add_foreground_mobject` は内部的にオブジェクトを再度 `add` します(`Scene.add` の前面ルールがその過程でリスト末尾へ移動させます)。そのため、しばしば「偶然」最前面へ移動します。`remove_foreground_mobject` は**前面リストから外すだけ**で、オブジェクトはリスト末尾に留まり、依然として最前面に描画されます。本当に下に戻すには自分で `bring_to_back` する必要があります(サンプルの最後の部分がまさにこの手順を示しています)。
>
> ② すべての `win.play` は前面リストに従って前面オブジェクトを最前面へ引き戻します。したがって、前面タイトルは後から追加されたアニメーションオブジェクトに覆われることはありません。

### `Scene.replace` / シーンクエリユーティリティ

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | 置き換えられるオブジェクト。既にシーン内に存在する必要があり、そうでなければ `ValueError` が発生します。ある `Group` の子である場合、そのグループ内でその場で置き換えられます。 |
| `new_mobject` | `Mobject` | — | その場所を引き継ぐ新しいオブジェクト。既にシーン内に存在してはいけません。戻り値はありません。描画順序は変わらず、この1つのスロットだけが入れ替わります。 |

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*keys` | `str` | — | 属性名(`get_attrs` のみ)。3つのクエリ関数はそれぞれ、属性値のリスト、トップレベルオブジェクトのリスト、すべてのオブジェクトとその子を平坦化したリストを返します。 |

#### サンプル: `Scene.replace`

三角形がその場で四角形に置き換えられ、隣の赤い点はそのまま残ります。同じ描画順序で、1つのスロットだけが入れ替わります。

```python
from real_time_manim import Scene, Square, Triangle, Dot, GREEN, ORANGE, RED, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン"self"をRTMウィンドウ"win"にバインド
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   # 置き換えられる三角形
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   # 制御用の隣の赤い点
        self.add(tri, dot)   # 両方のオブジェクトを画面に配置
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   # クエリユーティリティ get_top_level_mobjects
        win.play(Wait(0.5))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   # 三角形をその場で四角形に置き換え
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   # 数は変わらず、その場で置き換えられただけ
        win.play(Wait(0.5))
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 左に緑の三角形、右に制御用の赤い点を置き、まず `get_top_level_mobjects()` でトップレベルオブジェクトの数を数えます(2)。0.5秒待った後、`replace` で三角形をオレンジの四角形にその場で置き換え、再度数えます。まだ2のままであり、これは追加/削除なしの置き換えにすぎず、隣の赤い点は完全に影響を受けないことを示しています。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> 注意: `replace` の後、古いオブジェクトを再び参照しないようにしてください(それはもはやシーンにありません)。
>
> 数を数える際の注意: `self.wait(...)` のように manim の `Wait` を通る待機では、空の `Mobject` が `scene.mobjects` に残り(アップストリームの動作)、`len(self.mobjects)` が1多くなります。`win.play(Wait(...))` では起こりません(詳細は [Play and wait](03-Play-and-Wait.md) を参照)。

---

関連: [Scene basics](01-Scene-Basics.md) · [Play and wait](03-Play-and-Wait.md) · [Quickstart](../../00-Getting-Started/02-Quickstart.md) · [animate syntax](../../02-Mobjects/07-animate-Syntax.md)