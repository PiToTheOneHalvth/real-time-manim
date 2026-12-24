# スタイルと色（Mobject レベル）

`Mobject` 自体が提供するスタイルのエントリポイント。`set_fill` / `set_stroke` / `set_opacity` は `VMobject` で定義されているため、[04 図形とテキスト](../04-図形とテキスト/07-VMobject-スタイル-1-塗り-ストローク-オブジェクト全体のスタイル.md) を参照してください。以下のメソッドはすべて `self` を返します。

## 引数

### set_color

```python
def set_color(color: ParsableManimColor = PURE_YELLOW, alpha: Any = None,
              family: bool = True) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | 色文字列 / `ManimColor` | `PURE_YELLOW` | **`"red"`、`"#ff0000"`、`RED`、`ManimColor("#83c167")` を渡せます** |
| `alpha` | any | `None` | `Mobject` 基底クラスのシグネチャにのみ存在し、`VMobject.set_color` **にはこの引数はありません**。ベクターオブジェクトに渡すと即座に `TypeError` が発生します |
| `family` | `bool` | `True` | `False` の場合、自身の属性のみを変更し、サブモブジェクトへは**再帰しません** |

> **戻り値**: self。デフォルトではすべてのサブモブジェクトに再帰します。`color=` は `self.color` も更新します（後で `to_original_color` がリセットに使用します）。

#### サンプル: `set_color` の `family`

大きな青い四角の中に小さな黄色い四角（サブモブジェクト）が入っています。`set_color(ORANGE)` はデフォルトでサブモブジェクトを含むグループ全体を変更します。`set_color(GREEN, family=False)` はグループ自身の属性のみを変更します — サブモブジェクトはオレンジのままです（グループ自体は描画されないため、画面は変わりません）。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SetColorDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        sq = Square(color=BLUE, side_length=2.2, fill_opacity=0.7)   # 青い四角
        kid = Square(color=YELLOW, side_length=0.8, fill_opacity=0.9)   # 小さな黄色い四角
        g = Group(sq, kid)   # 小さな四角をサブモブジェクトとしてグループに入れる
        self.add(g)   # シーンに追加
        win.play(g.animate.set_color(ORANGE), run_time=1.2)   # デフォルト family=True: サブモブジェクトを含むグループ全体を変更
        win.play(g.animate.set_color(GREEN, family=False), run_time=1.2)   # family=False: グループ自身の属性のみ変更
        print("sq =", sq.get_color(), "| kid =", kid.get_color())   # サブモブジェクトはオレンジのまま: family=False は下に伝播しない
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 「大きな四角の中に小さな四角」という状況で、最初の `set_color(ORANGE)` はデフォルトの `family=True` を使い、グループ全体が青からオレンジに変わります（小さな四角も含む）。2番目の `set_color(GREEN, family=False)` は `Group` 自身の色属性だけを緑に変えますが、コンテナ自体は描画されないため、画面上ではどちらの四角も動かず、コンソールには `sq = #FF862F | kid = #FF862F` と表示され、サブモブジェクトがオレンジのままであり、`family=False` の変更が下に伝播しなかったことが証明されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-set_color.mp4" controls width="560"></video>

> 注意: `alpha` 引数は `Mobject` 基底クラスのシグネチャにのみ存在し、`VMobject.set_color` **にはありません** — 四角に `set_color(RED, alpha=0.5)` を渡すと即座に `TypeError` が発生します（0.21で確認済み）。不透明度を変更するには `set_fill(opacity=...)` / `fade_to` を使用してください。コンテナ（`Group`）に `family=False` を使用しても基本的に変化はありません — 変更した部分は描画に含まれていません。

### set_color_by_gradient / set_submobject_colors_by_gradient / 放射状グラデーション

```python
def set_color_by_gradient(*colors: ParsableManimColor) -> Self
def set_submobject_colors_by_gradient(*colors: ParsableManimColor) -> Self
def set_colors_by_radial_gradient(center: Point3DLike | None = None, radius: float = 1,
                                  inner_color: ParsableManimColor = WHITE,
                                  outer_color: ParsableManimColor = BLACK) -> Self
def set_submobject_colors_by_radial_gradient(center=None, radius=1,
                                             inner_color=WHITE, outer_color=BLACK) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*colors` | 色 | — | 線形グラデーションの終端色。最低1つ、通常は2〜3つ |
| `center` | 点 または `None` | `None` | グラデーションの中心。`None` は自身の中心を使用（放射状のみ） |
| `radius` | `float` | `1` | 外側の色に達する距離（放射状のみ） |
| `inner_color` / `outer_color` | 色 | `WHITE` / `BLACK` | 放射状グラデーションの内側/外側の色 |

> **戻り値**: self。`set_*` の両バージョンは、**頂点を持つ子孫**に順序または距離に基づいて単色を分配します — 色は**オブジェクト単位**であり、単一の図形内部の真のグラデーションではありません。`set_color_by_gradient` は内部的に `set_submobject_colors_by_gradient` を呼び出します。放射状の2つのメソッドも同様です。

#### サンプル: 線形および放射状グラデーション

小さな図形の4つの行、各メソッド1つずつ: 線形グラデーション（青→赤、緑→紫）と放射状グラデーション（内側白/外側青、内側黄/外側赤）— 各行はサブモブジェクトの順序または中心からの距離に基づいて色を決定します。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        r1 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # 4つの四角の列
        r1.arrange(RIGHT, buff=0.25).shift(UP * 2.2)
        self.add(r1)   # シーンに追加
        win.play(r1.animate.set_color_by_gradient(BLUE, RED), run_time=1.0)   # グループ全体にグラデーション: 4つの四角が順番に中間色を取る
        r2 = VGroup(*[Square(side_length=0.8) for _ in range(4)])   # 2番目の行
        r2.arrange(RIGHT, buff=0.25).shift(UP * 0.7)
        self.add(r2)   # シーンに追加
        win.play(r2.animate.set_submobject_colors_by_gradient(GREEN, PURPLE), run_time=1.0)   # サブモブジェクトを直接1つずつ色付け（同等の実装）
        r3 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # 3番目の行: 異なるサイズの円
        r3.arrange(RIGHT, buff=0.35).shift(DOWN * 1.0)
        self.add(r3)   # シーンに追加
        win.play(r3.animate.set_colors_by_radial_gradient(radius=1.6, inner_color=WHITE, outer_color=BLUE), run_time=1.0)   # 放射状: 中心からの距離で色を決定
        r4 = VGroup(*[Circle(radius=0.2 + 0.15 * i) for i in range(3)])   # 4番目の行
        r4.arrange(RIGHT, buff=0.35).shift(DOWN * 2.4)
        self.add(r4)   # シーンに追加
        win.play(r4.animate.set_submobject_colors_by_radial_gradient(radius=1.6, inner_color=YELLOW, outer_color=RED), run_time=1.0)   # 上と同じ
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 4つの小さな図形の行がグラデーションの4重奏を示します。最初の行の4つの四角は `set_color_by_gradient(BLUE, RED)` で青から赤へ左から右へ中間色を取ります（計測値 `#58C4DD → #8EA3AF → #C58282 → #FC6255`）。2番目の行は `set_submobject_colors_by_gradient` を使用して全く同じ結果になります — 前者は内部的に後者を呼び出します。3番目の行の3つの異なるサイズの円は `set_colors_by_radial_gradient` を使用し、白（内側）と青（外側）の間の色を各サブモブジェクトの**中心からの距離**に基づいて取ります（中央の円が一番白い）。4番目の行は対応する `set_submobject_colors_by_radial_gradient` バージョンで、内側が黄、外側が赤です。

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-gradient.mp4" controls width="560"></video>

> 注意: これは**サブモブジェクトごとに単色**を分配するものであり、単一の図形内部の真のグラデーションではありません — グループ内に1つのサブモブジェクトしかない場合は単一の単色が見えます。**単一の図形内部にグラデーション**を作るには、`set_fill(color1, opacity).set_style(...)` （`VMobject` の頂点ごとの色）を超えるもの、またはテクスチャ/パターン塗りに切り替える必要があります。`Mobject` レイヤーではこれらは提供されません。`radius` / `center` は放射状バージョンにのみ意味があります。

### fade_to / fade

```python
def fade_to(color: ParsableManimColor, alpha: float, family: bool = True) -> Self
def fade(darkness: float = 0.5, family: bool = True) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | 色 | — | 目標色（`fade_to` のみ） |
| `alpha` | `float` | — | ブレンド比率 0–1（`fade_to` のみ） |
| `darkness` | `float` | `0.5` | どれだけ暗く/薄くするか（`fade` のみ） |
| `family` | `bool` | `True` | サブモブジェクトに再帰するかどうか |

> **戻り値**: self。`fade_to` は比率 `alpha` だけ色を目標色へブレンドします（`alpha=0.7` = 新しい色の7割）。`fade` の実際のロジックは `VMobject.fade` にあります — **不透明度を変更し、色は変更しません** — ベクターオブジェクトでは機能しますが、裸の `Mobject` では機能しません。

#### サンプル: `fade_to` のブレンドと `fade` のフェード

2つの青い四角: 左の `fade_to(RED, 0.7)` は赤へブレンドします。右の `fade(darkness=0.6)` はフェードします（`get_color` はまだ青です）。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        f1 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(LEFT * 2.5)   # 左: 色をブレンド
        f2 = Square(color=BLUE, side_length=1.4, fill_opacity=0.8).shift(RIGHT * 2.5)   # 右: フェード
        self.add(f1, f2)   # シーンに追加
        win.play(f1.animate.fade_to(RED, 0.7), run_time=1.2)   # 赤へ70%ブレンド
        win.play(f2.animate.fade(darkness=0.6), run_time=1.2)   # ベクターオブジェクトを60%フェード
        print("f1 =", f1.get_color(), "| f2 =", f2.get_color())   # 色を読み取って確認
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 2つの同一の青い四角、それぞれ1つのメソッド。左の `fade_to(RED, 0.7)` は色を赤へ70%ブレンドし、`#CA7F7D` と表示されます（およそ赤7割、青3割）。右の `fade(darkness=0.6)` は四角を目に見えてフェードさせますが、`get_color` は依然として**青** `#58C4DD` を読み取ります — `VMobject.fade` は不透明度チャンネルを調整し、色属性はそのままにします。

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-fade.mp4" controls width="560"></video>

> 注意: `fade_to` は色を変更し、`fade` は不透明度を変更します — 対称ではないため混同しないでください。フェードアウトアニメーションには直接 `FadeOut` を使用してください。`darkness` が大きいほど薄くなります（`1.0` = 完全に消える）。塗り/ストローク色の概念がない裸の `Mobject` では `fade` は何もしません。

### get_color / match_color / to_original_color

```python
def get_color() -> ManimColor
def match_color(mobject: Mobject) -> Self
def to_original_color() -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 参照オブジェクト（`match_color` のみ） |

> **戻り値**: `get_color` は `ManimColor` を返し、他の2つは self を返します。`match_color` は `self.color` と色の両方を参照オブジェクトのものに設定します（**古い `self.color` も上書きされます**）。`to_original_color` は `self.color` をファミリー全体に再適用します — 実際の用途は `Text` などのオブジェクトの**サブモブジェクトごとの色**をクリアすることです。

#### サンプル: サブモブジェクト色の読み取り、コピー、クリア

赤い四角が緑の四角の色を `match_color` します。白いテキストの最初の2文字だけが赤く着色されており、`to_original_color()` がグリフの個別色を一括でクリアします。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class GetMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        a = Square(color=RED, side_length=1.4).shift(LEFT * 3.0 + UP * 1.2)   # 赤い四角
        b = Square(color=GREEN, side_length=1.4).shift(RIGHT * 3.0 + UP * 1.2)   # 緑の四角
        self.add(a, b)   # シーンに追加
        print("a =", a.get_color())   # 現在の色を読み取る
        win.play(a.animate.match_color(b), run_time=1.2)   # a の色を b の色に設定
        print("after match: a =", a.get_color(), "b =", b.get_color())
        w = Text("color", font_size=38, color=WHITE).shift(DOWN * 1.6)   # 白いテキスト: グリフは個別に着色可能
        w[0:2].set_color(RED)   # 最初の2文字だけを赤く着色
        self.add(w)   # シーンに追加
        win.play(FadeIn(w), run_time=0.9)   # テキストをフェードイン
        win.play(Wait(1.0))   # 最初の2文字が赤いのを確認
        w.to_original_color()   # self.color を全体にリセット: グリフの個別色がクリアされる
        print("after reset w =", w.get_color())   # 属性は黒を表示（Text の color デフォルトは黒）
        win.play(Wait(1.6))   # すべてのグリフが復元されたのを確認
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 上の行では赤い四角が最初に `get_color()` で自身の色を赤（`#FC6255`）と読み取り、`match_color(b)` の後は緑の四角（`#83C167`）と一致します。このステップで `a` の `self.color` も上書きされるため、後で `to_original_color()` しても赤には戻りません。

下の行は `to_original_color` の実際の用途を示します: 白いテキストの最初の2文字だけが赤く着色されており（グリフは個別色を持つサブモブジェクト）、`to_original_color()` がすべてのグリフを全体色に一括でリセットします — 画面上の赤い "co" が白に戻り、単語全体が再び一貫します。コンソールに表示される `self.color` は `#000000` です（`Text` の `color` 属性のデフォルトは黒であり、グリフが白く描画されるのとは別物です。グリフの実際の色は `Text` 自身の `font_color` が管理します）。

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-get_match.mp4" controls width="560"></video>

> 注意: `match_color` の後、`to_original_color` が古い色を復元するとは考えないでください — 元の色は上書きされています。復元するには事前に `save_state()` を使用してください（[コピー、派生、状態](06-コピー-派生-状態.md) を参照）。`to_original_color` は「`Text` / `MathTex` のグリフの一部を着色し、ワンクリックで元に戻したい」というケース向けです。

### set_z_index / set_z_index_by_z_Point3D

```python
def set_z_index(z_index_value: float, family: bool = True) -> Self
def set_z_index_by_z_Point3D() -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `z_index_value` | `float` | — | 任意の数値。大きいほど上に表示されます |
| `family` | `bool` | `True` | すべてのサブモブジェクトを同時に設定するかどうか |

> **戻り値**: self。**描画順序は `z_index` によって決まり、`add` の順序には依存しません**（同じ `z_index` 値の場合のみ挿入順にフォールバックします）。後者は `z_index` を**中心の z 座標**に設定し、3D シーンでの遠近オクルージョンに使用します。

#### サンプル: `set_z_index` で重なりを逆転

2つの重なる赤と青の四角: デフォルトでは後から追加した青が上にあります。`zA.set_z_index(2)` の後、赤が上になります。その後、青に `set_z(3.0)` を適用し、`set_z_index_by_z_Point3D()` でその z 座標からレベルを3に設定すると、再び青が赤を覆います。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        zA = Square(color=RED, side_length=2.2, fill_opacity=0.85).shift(LEFT * 2.2)   # 赤い四角
        zB = Square(color=BLUE, side_length=2.2, fill_opacity=0.85).shift(LEFT * 1.3)   # 青い四角
        self.add(zA, zB)   # 後から追加した青が上（同じレベルでは挿入順にフォールバック）
        win.play(Wait(1.0))   # まずデフォルトの重なりを見る
        zA.set_z_index(2)   # 赤のレベルを2に設定: すぐに上層へ移動
        win.play(Wait(1.0))   # 赤が青を覆うのを確認
        zB.set_z(3.0)   # 青にz座標を与える（2Dキャンバスでは位置変化は見えない）
        zB.set_z_index_by_z_Point3D()   # 青のレベル = 中心のz座標 = 3: 再び覆う
        print("z_index:", zA.z_index, zB.z_index)   # 2 3
        win.play(Wait(1.6))   # 青が赤を覆うのを確認
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 半透明の四角がオフセットして重なっています。最初の `Wait` はデフォルトのルールを示します — 両方の `z_index` は0で、**後から追加した青が上**にあります。その後、`zA.set_z_index(2)` が赤のレベルを瞬時に2に上げ、次の区間では赤が上になって青を覆います。最後に青が `set_z(3.0)` でz座標を得て（2Dキャンバスでは位置変化は見えない）、`set_z_index_by_z_Point3D()` がその `z_index` を中心のz=3に設定するため、青が再び覆います。コンソールには `z_index: 2 3.0` と表示されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-z_index.mp4" controls width="560"></video>

> 注意:
>
> - `set_z_index` はレベルを**瞬時に**変更し、トランジションはありません。段階的なレベル変更には独自のアップデータを作成してください。
> - 2つのオブジェクトが同じ `z_index` を共有する場合のみ `add` の順序が影響します。「後から追加したものが上」はデフォルトが等しい場合の偶然にすぎません。
> - `set_z_index_by_z_Point3D` は3Dシーンでのみ意味があります（2Dではすべてのzが0です）。

### add_background_rectangle（および2つの再帰バリアント）

```python
def add_background_rectangle(color: ParsableManimColor | None = None,
                             opacity: float = 0.75, **kwargs: Any) -> Self
def add_background_rectangle_to_submobjects(**kwargs: Any) -> Self
def add_background_rectangle_to_family_members_with_points(**kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | 色 または `None` | `None` | 背景色 |
| `opacity` | `float` | `0.75` | 背景の不透明度 |
| `**kwargs` | `Any` | — | `BackgroundRectangle` に渡されます（後者2つのバリアントはこのセットを直接受け取ります） |

> **戻り値**: self。背景長方形はサブモブジェクトリストに追加され（下に描画されます）、忙しい背景上でテキスト/図形を読みやすくします。3つのバージョン: 自分自身に1つ / 各直接サブモブジェクトにそれぞれ / 頂点を持つファミリーの各メンバーにそれぞれ。

#### サンプル: テキストと図形の背景

縞模様の背景上の白いテキスト: `add_background_rectangle` で単語全体の後ろに1つのブロック、バリアント2で文字 `A B` がそれぞれ独自のブロック、バリアント3で2つの円がそれぞれ独自のブロック — 忙しい背景上のすべてが読みやすくなります。

```python
from real_time_manim import (
    Scene, Group, VGroup, Square, Circle, Text, Rectangle,
    BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE, GREY_B, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BgRectDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("add_background_rectangle variants", font_size=32, color=YELLOW)
        title.to_edge(UP, buff=0.25)
        win.play(Write(title), run_time=1.0)
        bg = VGroup(*[Rectangle(width=2.0, height=6.0, color=c, fill_opacity=1.0) for c in (RED, BLUE, GREEN)])   # 3本の色付き縦棒
        bg.arrange(RIGHT, buff=0)
        txt = Text("READABLE", font_size=44, color=WHITE).shift(UP * 1.6)   # 白いテキスト
        txt.add_background_rectangle(color=BLACK, opacity=0.95)   # 後ろに半透明の黒いブロックを配置
        win.play(FadeIn(bg), FadeIn(txt), run_time=1.2)   # 背景とテキストを一緒にフェードイン
        duo = VGroup(Text("A", font_size=36), Text("B", font_size=36)).arrange(RIGHT, buff=0.9)
        duo.shift(UP * 0.1)
        duo.add_background_rectangle_to_submobjects(color=BLACK, opacity=0.95)   # 各文字に独自のブロックを付与
        rings = VGroup(Circle(radius=0.35), Circle(radius=0.35)).arrange(RIGHT, buff=0.4).shift(DOWN * 1.8)
        rings.add_background_rectangle_to_family_members_with_points(color=BLACK, opacity=0.95)   # 頂点を持つ各メンバーに独自のブロックを付与
        win.play(FadeIn(duo), FadeIn(rings), run_time=1.0)   # 2つのグループをフェードイン
        cap = VGroup(
            Text("1. whole text: add_background_rectangle", font_size=20, color=WHITE),
            Text("2. each letter: add_background_rectangle_to_submobjects", font_size=20, color=WHITE),
            Text("3. each member: add_background_rectangle_to_family_members_with_points", font_size=20, color=WHITE),
        ).arrange(DOWN, buff=0.06, aligned_edge=LEFT).to_edge(DOWN, buff=0.16)
        cap.add_background_rectangle(color=BLACK, opacity=0.85)
        win.play(FadeIn(cap), run_time=0.8)
        win.play(Wait(2.4))
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず上部に、このセクションが `add_background_rectangle` の3つのバリアントを扱うことを示すタイトルが書かれます。次に赤、青、緑の3本の縦棒が「忙しい背景」として敷かれ、その上に白いテキスト `READABLE` が乗ります — 後ろに黒いブロック（`add_background_rectangle(color=BLACK, opacity=0.95)`）があるため、明るい縞を横切る部分もはっきり読めます。中央の `A B` はバリアント2 `add_background_rectangle_to_submobjects` を使用し、**各文字**の後ろにブロックがあります。下部の2つの円はバリアント3 `add_background_rectangle_to_family_members_with_points` を使用し、頂点を持つファミリーの各メンバーに背景を付けます。下部の3行のキャプション（`1.` / `2.` / `3.`）が各呼び出しとオブジェクトの対応を示し、背景の役割は忙しい背景の上で前景を際立たせることです。

<video src="../../en_US/02-Mobjects/assets/RTM output/05-Style-and-Color-background.mp4" controls width="560"></video>

> 注意: 背景長方形は**オブジェクトのサブモブジェクト**であり、一緒に移動・拡大縮小します。`Text` 全体に背景を付けると長方形は**すべてのグリフ**を包みます。特定の色付き文字だけに背景を付けるには、グリフをスライスしてバリアント2を使用してください。`opacity` のデフォルトは0.75で、単色の背景では暗すぎる場合があります — 必要に応じて下げてください。

---

関連: [構築とコンテナ](01-構築-コンテナ-追加-削除.md) | [animate 構文](07-animate-構文.md)
