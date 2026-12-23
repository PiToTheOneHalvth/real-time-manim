# Createと描画ファミリー: Create / Write / DrawBorderThenFill / ShowPartial

このセクションでは、「ストロークごとに描く」に分類されるクラスを扱います。それらはすべてベクトルパスをたどり、何もない状態からオブジェクトを出現させます。

- `Create`: 最も標準的な描画アニメーション。
- `Write`: 最も一般的に使用される出現アニメーション。
- `DrawBorderThenFill`: 塗りつぶしのある図形に適しています。
- `ShowPartial`: これらに共通する抽象基底クラス。

## 引数

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

`Create(Animation)`を継承します（RTM独自の実装、`real_time_manim/animations/create.py`; **`ShowPartial`のサブクラスではありません**）。ベクトルパスに沿って**始点から終点まで**徐々に描画します。これが最も標準的な「描画」アニメーションです。RTM版では**型チェックを行いません**。デフォルトの`lag_ratio=1.0`により、複数のサブストロークが**一つずつ順番に**完成します。

> **2026-10-17 更新 · インポート**: このページのシグネチャは**RTM独自の**`Create`について説明しています。これは`from real_time_manim.vulkan_bind import Create`（または`real_time_manim.animations`）でインポートする必要があります。
>
> サンプルコードは`real_time_manim`の**トップレベル**からインポートしているため、**組み込みのManimCE 0.21版**を使用します：
>
> - `Create(ShowPartial)`
> - `introducer`は`True`に固定されています
> - 非ベクトルオブジェクトは`TypeError`を発生させます
>
> 2つのバージョンは同じ名前、同じ引数、同じ使用方法を共有しており、サンプルはこの違いに依存しません。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(必須) | 描画するオブジェクト。任意の`VMobject`を受け付けます：`Square`/`Circle`/`Text`/`MathTex`/`Arrow`…。RTM独自版では型チェックを行わないため、単なる`Mobject`でも構築できます（絵はストロークごとに進みます） |
| `run_time` | `float` | `1.0` | 描画を完了するのに必要な秒数。**受け付けます**任意の正の数 |
| `lag_ratio` | `float` | `1.0` | サブストロークのずらし比率。**受け付けます** `0`~`1`、`1.0` = 一つずつ順番に描画、`0` = すべてのストロークが同時に成長 |
| `introducer` | `bool` | `False` | 再生前にオブジェクトをシーンに追加します。RTM独自の`Create`ではこの引数は**固定されません**（`Animation`のデフォルトである`False`を経由します。明示的に`True`を渡すと効果があります）。サンプルでは明示的に`True`を渡しているため、両バージョンは同等です |
| その他 | — | — | `Animation`の`rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override`を継承します（[ライフサイクルと共通引数](../共通/01-アニメーションのライフサイクルと共通コンストラクタ引数.md)を参照） |

> **戻り値**: `Create`インスタンス。

#### サンプル: すべての共通引数、lag_ratioで文字が1つずつ描かれる

1つのTextが`Animation`の共通引数の全セットを受け取ります。`lag_ratio=0.3`により文字がずれて1つずつ出現し、残りも1つずつ指定されています。

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行の"Create"シグネチャラベル
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # ストロークごとに描かれる文字
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # ラベルが下からフェードインする
        win.play(
            Create(obj1,                               # 引数 "mobject"
                   lag_ratio=0.3,                      # 引数 "lag_ratio": 文字が1つずつ描かれる
                   introducer=True,                    # 引数 "introducer"
                   run_time=2.1,                       # 引数 "run_time"
                   rate_func=smooth,                   # 引数 "rate_func"
                   remover=False,                      # 引数 "remover": 描画後も保持される
                   name="Create(Text)",                # 引数 "name"
                   suspend_mobject_updating=True,      # 引数 "suspend_mobject_updating"
                   reverse_rate_function=False,        # 引数 "reverse_rate_function"
                   use_override=True),                 # 引数 "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `Animation`の共通引数の全セットを一度に`Create`に渡します。特に`lag_ratio=0.3`に注目してください。

- `lag_ratio=0.3`: Textの各文字が30%のずれで順番に描画されます（デフォルトの`1.0`は1つずつ、`0`はすべてのストロークが同時に成長します）。
- `rate_func=smooth`: 終わりにイージングがあります。
- `remover=False`: 文字は描画後も画面に残ります。
- `introducer=True`: 再生前にオブジェクトを手動でシーンに追加する必要がありません。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

`Write(DrawBorderThenFill)` ← `DrawBorderThenFill(Animation)`を継承します。「手書き/手描き」をシミュレートします。まず輪郭をストロークし、次に塗りつぶし、ストロークごとに出現します。これは最も一般的に使用される出現アニメーションです。`Text`、`Tex`、`MathTex`、および任意の`VMobject`がすべて動作します。

デフォルトのレートは`linear`です。`run_time`と`lag_ratio`はどちらもデフォルトで`None`であり、オブジェクトの複雑さから自動的に選択されます（`length < 15`の場合は`run_time=1`、それ以外は`2`; `lag_ratio = min(4/length, 0.2)`）。明示的に渡すと指定した値が優先されます。`reverse=True`にすると「逆書き」になり、自動的に`remover=True`、`introducer=False`に設定されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(必須) | 書き出すオブジェクト |
| `rate_func` | `Callable` | `linear` | **変更は非推奨です**：一定速度が手書きの直感に合います |
| `reverse` | `bool` | `False` | `True`は逆順で書き、デフォルトで`remover=True`になります（書き終えると削除されます） |
| `run_time` | `float \| None` | `None` | **受け付けます**任意の正の数。渡されない場合は長さから`1`または`2`として選択されます |
| `lag_ratio` | `float \| None` | `None` | **受け付けます**`0`~`1`。渡されない場合は`min(4/max(1,length), 0.2)`になります |
| その他 | — | — | `Animation`の共通引数 + `DrawBorderThenFill`の`stroke_width=2`/`stroke_color=None` |

> **戻り値**: `Write`インスタンス。

#### サンプル: 自動のrun_time / lag_ratioを上書きする一定速度のlinear手書き

「Hello Manim」が`Write`で書き出されます。`run_time=1.5` / `lag_ratio=0.2`が長さに基づくデフォルトを上書きします。

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行の"Write"シグネチャラベル
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # 書き出されるテキスト
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # ラベルが下からフェードインする
        win.play(
            Write(obj2,                                # 引数 "vmobject"
                  rate_func=linear,                    # 引数 "rate_func": 一定速度の手書き
                  reverse=False,                       # 引数 "reverse": 正順で書く
                  run_time=2.4,                        # 引数 "run_time": 自動値を上書きする
                  lag_ratio=0.2,                       # 引数 "lag_ratio": 自動値を上書きする
                  stroke_width=2,                      # 引数 "stroke_width"
                  stroke_color=None),                  # 引数 "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)`はまず輪郭をストロークし、次に塗りつぶし、「Hello Manim」をストロークごとに書きます。`linear`の一定速度だけが手書きのように見えます。`run_time` / `lag_ratio`を明示的に渡すことで、長さに基づくデフォルトのロジックを上書きします（注記参照）。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> 注意: `run_time` / `lag_ratio`が渡されない場合、`Write`は文字数から選択します（`length<15` → `run_time=1`、それ以外は`2`; `lag_ratio=min(4/max(1,length), 0.2)`）。正確に制御するには明示的に渡してください。サンプルはまさにそれを行っています。

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

`DrawBorderThenFill(Animation)`を継承します（RTM独自の実装）。**最初に輪郭を描き、次に塗りつぶしを表示する2段階のアニメーション**であり、`Write`の直接の親でもあります。しかし、独自の自動`lag_ratio`ロジックがなく、ストロークごとに細分しないため、「塗りつぶしのある図形」を全体として出現させるのに適しています。RTM独自版では**型チェックを行いません**。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(必須) | アニメーションされるベクトルオブジェクト。RTM独自版では型チェックを行いません |
| `run_time` | `float` | `2` | 合計時間（2つの段階で共有）。**受け付けます**任意の正の数 |
| `rate_func` | `Callable` | `double_smooth` | 2つの段階それぞれに1回のスムージングパスがあり、「一時停止してから塗りつぶす」感覚を与えます。**変更は非推奨です** |
| `stroke_width` | `float` | `2` | 最初の段階での輪郭の幅。**受け付けます**任意の正の数 |
| `stroke_color` | `str \| None` | `None` | 輪郭の色。`None`の場合はオブジェクト自身のストローク色（ストロークがない場合は塗りつぶし色）を使用します |
| `introducer` | `bool` | `True` | 再生前にシーンに追加します（RTM独自版では明示的な引数となり、デフォルトは`True`で、`False`を渡すこともできます） |
| その他 | — | — | `Animation`の共通引数 |

> **戻り値**: `DrawBorderThenFill`インスタンス。

#### サンプル: 青色のstroke_width=6の輪郭 + double_smoothの途切れ途切れの塗りつぶし

オレンジ色の塗りつぶされた正方形が両方の段階を経ます。最初に`stroke_width=6`、`stroke_color=BLUE`で太い輪郭がストロークされ、その後一時停止してからオレンジ色で塗りつぶされます。

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 3行のシグネチャラベル
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # 塗りつぶされたオレンジ色の正方形
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # ラベルが下からフェードインする
        win.play(
            DrawBorderThenFill(                        # 引数 "vmobject"
                obj3,
                run_time=2.9,                          # 引数 "run_time"
                rate_func=double_smooth,               # 引数 "rate_func": 各段階で1回のスムージング
                stroke_width=6,                        # 引数 "stroke_width": より太い輪郭
                stroke_color=BLUE,                     # 引数 "stroke_color": 青い輪郭
                introducer=True),                      # 引数 "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 2つの段階 — `DrawBorderThenFill`は最初に正方形の輪郭を`stroke_width=6`の青い線（`stroke_color=BLUE`）でストロークし、`double_smooth`が2つの段階の間に一時停止を生じさせ、その後オレンジ色の塗りつぶしが入ります。`Write`とは異なり、ストロークごとに細分せず、輪郭全体が一度に現れます。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial`（抽象基底クラス、直接使用は非推奨）

```python
ShowPartial(mobject, **kwargs)
```

`ShowPartial(Animation)`を継承します（**これはManimCEのクラスです**：`ShowPartial`はRTMが独自にエクスポートする39個のアニメーションのリストにはないため、`real_time_manim`のトップレベルからインポートされる組み込みのManimCEに含まれます）。

これは**抽象基底クラス**であり、CEでは「各フレームでストロークの一部のみを表示する」アニメーション（`Create`、`ShowPassingFlash`）の親です。構築時にオブジェクトが`pointwise_become_partial`メソッドを持つかどうかをチェックし、持たない場合は`TypeError`を発生させます。

直接インスタンス化して再生すると`NotImplementedError("Please use Create or ShowPassingFlash")`が報告されるため、**ユーザーは直接使用すべきではありません**。ここではCE側の継承チェーンを説明するためにのみ掲載されています。

RTM独自の**`Create`** / **`ShowPassingFlash`**はそのサブクラスでは**ありません**（それぞれ`Animation`を直接継承します）。RTMでは、`real_time_manim/compat.py`が`_get_bounds`をパッチしてCreateスタイルの境界でレンダリングするため、実際には直接渡して再生できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(必須) | アニメーションされるオブジェクト |
| その他 | — | — | `Animation`の共通引数（このクラスに追加の引数はありません） |

> **戻り値**: `ShowPartial`インスタンス（**直接再生しないでください**、`Create` / `ShowPassingFlash`を使用してください）。

#### サンプル: 抽象基底クラスをそのまま再生、パスに沿って描かれる円

`ShowPartial(obj4, run_time=1.3, introducer=True)`が構築され、`Create`と共有する「一部を描く」効果を見るために一度再生されます（compatパッチのおかげでRTMで再生可能）。

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # フレームごとに描かれる円
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # ラベルが下からフェードインする
        win.play(
            ShowPartial(obj4,                          # 引数 "mobject"
                        run_time=2.1,                  # 引数 "run_time"
                        introducer=True),              # 引数 "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 抽象基底クラス`ShowPartial(obj4, run_time=1.3)`がそのまま再生されます — 緑の円が始点から終点までパスに沿って描かれ、`Create`と同じファミリーです。その価値は`Create` / `ShowPassingFlash`の親であることであり、通常のコードでは直接使用すべきではありません。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

関連: [ライフサイクルと共通引数](../共通/01-アニメーションのライフサイクルと共通コンストラクタ引数.md) · [逆方向の削除](02-逆方向の除去-Uncreate-Unwrite-Add.md) · [サブセットの表示](03-サブモブジェクトを1つずつ表示-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)
