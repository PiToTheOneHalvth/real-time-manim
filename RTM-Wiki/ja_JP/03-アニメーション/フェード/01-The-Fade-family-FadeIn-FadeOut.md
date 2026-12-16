# The Fade family: FadeIn / FadeOut

最もよく使われる入場・退場アニメーション: `FadeIn` は「完全透明 + (オプションで)オフセット/スケール」から通常状態へフェードインし、`FadeOut` は逆にフェードアウトしてシーンから自動的に削除されます。`shift` / `target_position` / `scale` は変位・スケーリング・不透明度の複合効果を組み合わせます。

## 引数

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> ソース上では `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` (RTM 独自実装、`real_time_manim/animations/fade_in.py`)。上の行は**実際に使える統合シグネチャ**であり、両バージョンで同一です。

`FadeIn(Animation)` を継承します。3つのオプション引数はそれぞれ1つのことを処理します:

- `shift` は方向を決定します;
- `target_position` は開始位置を決定します;
- `scale` は開始サイズを決定します。

RTM 側では `introducer` は**固定されていません**（デフォルト `False`; 明示的に `True` を渡すと効果があり無害です）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(必須) | 1つ以上（2つ以上は `Group` にラップされます）。少なくとも1つ渡してください: CE 版は `ValueError("At least one mobject must be passed.")` を発生させますが、RTM 独自版は空の `mobjects` でもエラーにならず、単にアニメーションするオブジェクトがありません |
| `shift` | `np.ndarray \| None` | `None` | フェードイン時の変位ベクトル（`-shift` から入場します）。**受け付ける**のは `UP`/`DOWN`/`LEFT`/`RIGHT`/任意のベクトル; `None` かつ `target_position` が指定されない場合は `ORIGIN`（純粋な不透明度変化）です |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | フェードインの開始位置。**受け付ける**のは座標またはmobject（その**中心**を取り、`shift = target_position - mobject.get_center()` を自動計算します） |
| `scale` | `float` | `1` | 開始スケール係数: `scale` 倍から元のサイズへスケーリングしながらフェードインします。**受け付ける**のは正の数。2026-10-16以降は**リーフ VMobjects**（`Circle`/`Square`/`Dot`）にも効果があります（以前はサブモブジェクトを持つコンテナのみで動作し、リーフは黙って無視されていました） |
| `introducer` | `bool` | `False` | RTM 側では**固定されておらず**、渡すことが可能（デフォルト `False`） |
| その他 | — | — | `Animation` 共通引数（`run_time=1.0`, `rate_func=smooth`, `lag_ratio=0`, `name`, `suspend_mobject_updating`, `reverse_rate_function`, `use_override`）。RTM 独自の `FadeIn` は**`Transform` のサブクラスではなく**、`path_arc` / `path_func` 引数を持ちません（渡しても `**kwargs` に吸収され、効果はありません） |

> **戻り値**: `FadeIn` インスタンス。

#### サンプル: shift / scale / target_position の3つの入場スタイル

正方形 `FadeIn(sq, shift=DOWN, scale=0.5, ...)` は下から半分のサイズで元の位置に成長し、円 `FadeIn(ci, target_position=ORIGIN, ...)` は画面中央から漂って入場します。

同じ行には `Animation` 共通引数 `run_time` / `lag_ratio` / `name` なども列挙し、2つの `FadeIn` を1つの `win.play` に入れて同時に終了させます。

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン「self」をRTMウィンドウ「win」にバインド
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   #write the title
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #two-line "FadeIn" signature label

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # デモオブジェクト「sq」
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # デモオブジェクト「ci」
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        win.play(
            FadeIn(sq,                               # 「*mobjects」の1つ
                   shift=DOWN,                       # 引数「shift」: 下から入場
                   scale=0.5,                        # 引数「scale」: 半分のサイズから元のサイズへ成長
                   run_time=1.8,                     # 引数「run_time」
                   lag_ratio=0.0,                    # 引数「lag_ratio」
                   name="FadeIn(Square)",            # 引数「name」
                   suspend_mobject_updating=True,    # 引数「suspend_mobject_updating」
                   reverse_rate_function=False,      # 引数「reverse_rate_function」
                   use_override=True),               # 引数「use_override」
            FadeIn(ci,                               # 「*mobjects」の2つ目（別インスタンス）
                   target_position=ORIGIN,           # 引数「target_position」: 中央から漂って入場
                   run_time=1.8),                    # 引数「run_time」
            run_time=1.8, rate_func=smooth,          # playレベルの「rate_func」
        )
        win.play(Wait(1.6))   # 1.6秒間停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: ラベルがまず完全な呼び出しをレイアウトし、その後2つのオブジェクトが別々にフェードインします。

- 正方形は下から半分のサイズで「成長」して元の位置に戻ります — `shift` が方向、`scale` が開始サイズを与えます。
- 円は画面中央 `ORIGIN` から漂って入場します — `target_position` が開始点を与えます。

括弧内の `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` はすべて `Animation` 共通引数です。行ごとの説明は[ライフサイクルと共通引数](../共通/01-アニメーションのライフサイクルと共通コンストラクタ引数.md)を参照してください。フェードインが完了するとオブジェクトはシーン内に変化なく残ります。

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> `FadeIn` と同様: RTM 独自の `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)` で、3つのオプション引数は親クラス `_Fade` が受け取ります。上の行は**実際に使える統合シグネチャ**であり、両バージョンで同一です。

`FadeOut(Animation)` を継承します。オブジェクトは**フェードアウト**して消えるまで続き、完了するとシーンから自動的に削除されます。

`remover=True` は RTM 独自版では**固定値**です: 最初に `super.__init__` を呼び、その後 `self.remover = True` を上書きするため、`remover=False` を渡しても上書きされます。

`shift=UP*2` のような指定で「漂流退場」効果を作れ、`target_position=other` で別のオブジェクトに向かってフェードできます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(必須) | 1つ以上（2つ以上は `Group` にラップされます）。少なくとも1つ渡してください: CE 版は `ValueError` を発生させますが、RTM 独自版はエラーにならずアニメーションするオブジェクトがありません |
| `shift` | `np.ndarray \| None` | `None` | フェードアウト時の変位ベクトル（その方向へ漂流退場します）。**受け付ける**のは `FadeIn` と同じ; `None` かつ `target_position` が指定されない場合は `ORIGIN`（その場でフェードアウト）です |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | フェードアウトの終了位置。**受け付ける**のは座標またはmobject（中心を取り、`shift` を自動計算します） |
| `scale` | `float` | `1` | 終了スケール係数: フェードアウト中に `scale` 倍まで縮小します。**受け付ける**のは正の数。2026-10-16以降は**リーフ VMobjects** にも効果があります（`FadeIn` と同じ） |
| その他 | — | — | `FadeIn` と同じ: `Animation` 共通引数（`introducer` はデフォルト `False` で渡せます。`remover` は**`True` に固定**）。RTM 独自版には追加の内部メソッド `_park_opacity(mob, value)` があります（ペイント走査が訪れるノードにアニメーション不透明度をパークするため、デタッチされたラッパーを持つサブクラスのみオーバーライドが必要）。非公開引数です |

> **戻り値**: `FadeOut` インスタンス。

#### サンプル: shift 漂流 / scale 縮小 / target_position 退場

前のセグメントで残った正方形と円をまず静的にシーンに配置し、2つの `FadeOut` でデモします:

- `FadeOut(sq, shift=UP, ...)` は正方形を上へ漂流させます;
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` は円を30%に縮小しながら中央へ向かってフェードさせます。

スワップ用ラベルも `FadeOut` で新しいものに交換します。

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン「self」をRTMウィンドウ「win」にバインド
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 前のセグメントで残ったシグネチャラベル
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   # フェードアウトするオブジェクト「sq」
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   # フェードアウトするオブジェクト「ci」
        self.add(lab1, sq, ci)   # デモオブジェクトをまず静的にシーンへ配置（このサンプルの主役は「FadeOut」）
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # スワップ用ラベル（lab1と同じ位置）
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   # 古いラベルがフェードアウトし、新しいラベルがその場でスワップイン
        win.play(
            FadeOut(sq,                              # 「*mobjects」の1つ
                    shift=UP,                        # 引数「shift」: 上へ漂流退場
                    run_time=1.7,                    # 引数「run_time」
                    lag_ratio=0.0),                  # 引数「lag_ratio」
            FadeOut(ci,                              # 「*mobjects」の2つ目
                    scale=0.3,                       # 引数「scale」: フェードアウト中に0.3倍へ縮小
                    target_position=ORIGIN,          # 引数「target_position」: 中央へ向かってフェード
                    run_time=1.7,                    # 引数「run_time」
                    name="FadeOut(Circle)"),         # 引数「name」
            run_time=1.7, rate_func=linear,          # playレベルの「rate_func」
        )
        win.play(FadeOut(l3), run_time=0.9)   # ラベルもフェードアウト
        win.play(Wait(1.6))   # 1.6秒間停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 前のセグメントの「結果」を `self.add` で直接シーンに配置し（このセグメントの主役はフェードアウトなので入場を再演する必要はありません）、冒頭の `FadeOut(lab1)` で古いラベルを新しいものと交換します。

その後、正方形は `shift=UP` で上へ漂流し、円は `scale=0.3` で30%に縮小し `target_position=ORIGIN` で中央へ向かってフェードします。

`FadeOut` が完了するとオブジェクトは自動的にシーンから削除されるため（`remover=True`）、最後にラベルがフェードアウトすると画面はきれいに閉じます。

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-fadeout.mp4" controls width="560"></video>

### マニュアル流の「ページスワップ」: `AnimationGroup` を一対一で

マニュアルの定番ページスワップイディオム: 1つの `AnimationGroup(FadeOut(old, shift=UP), FadeIn(new1, new2, shift=UP), lag_ratio=0.0)` で古いオブジェクトを上へフェードアウトさせ、同時に新しいオブジェクトを下からフェードインさせます（`AnimationGroup` 自身の引数とさらなる使用法は[AnimationGroupとラグ比](../合成/01-AnimationGroup-とラグ比-LaggedStart-LaggedStartMap.md)を参照）。

トップレベルの `real_time_manim` からインポートした `AnimationGroup` は RTM で正常に動作し、サンプルでも使用しています。RTM の**独自版**では以前この組み合わせが「通常通りスワップアウトするが、スワップインが欠ける」状態でしたが、2026-10-16に修正され、両バージョンとも動作します（下記の注意を参照）。

#### サンプル: 1つがスワップアウト、1つがスワップイン

赤い正方形をまず `Create` で描き、1つの `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` で「黄色い円 + 緑の三角形」と交換します。

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン「self」をRTMウィンドウ「win」にバインド
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # 組み合わせシグネチャラベル
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   # スワップアウトされる赤い正方形「x」
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   # スワップインオブジェクト1: 「x」の元の位置に重ねる
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   # スワップインオブジェクト2
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        win.play(Create(x), run_time=1.3)   # スワップアウトする正方形をまず描く
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                # スワップアウト: 上へ漂流退場
                FadeIn(ya, yb, shift=UP),            # スワップイン: 新しいオブジェクトが下からフェードイン
                lag_ratio=0.0,                       # 引数「lag_ratio」: 同時に上下する
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6秒間停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `AnimationGroup` が「スワップアウト」と「スワップイン」を同じ `win.play` に入れ、`lag_ratio=0.0` が2つの半分を同時に上下させます — 動画では、赤い正方形が上へ漂流退場するのと同時に、黄色い円と緑の三角形が「x」の元の位置に下からフェードインし、視覚的に古いカードが新しいカードに置き換わるように見えます。

<video src="../../../en_US/03-Animations/Fades/assets/RTM output/01-The-Fade-Family-swap.mp4" controls width="560"></video>

> 注意:
>
> - `FadeIn`/`FadeOut` の `introducer`/`remover` は **CE版では**コンストラクタで固定値のため、明示的に渡さないでください（`TypeError` になります）。RTM 独自版は `FadeIn(introducer=...)` を受け付けます。
> - `FadeTransform` / `FadeTransformPieces` は「トランスフォーム」の章に属し、このページでは扱いません。

デモ不可の項目:

- `introducer`: RTM 独自の `FadeIn` では**固定されておらず**、渡すことが可能（デフォルト `False`）。CE版のみ `True` に固定され、渡すと `TypeError` になります。両バージョンで画面の違いはありません。`FadeOut` の `remover` は両側とも `True` に固定され、違いはありません。
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`: RTM 独自の `FadeIn`/`FadeOut` は `Transform` のサブクラスではなく、これらの引数を持ちません（渡しても吸収され、純粋なフェードイン/アウトでは見えません）。
- 空の `*mobjects`: CE版は `ValueError` を発生させ、RTM 独自版はエラーになりません。どちらも画面に変化はありません。

---

関連: [ライフサイクルと共通引数](../共通/01-アニメーションのライフサイクルと共通コンストラクタ引数.md) · [Createと描画ファミリー](../生成と削除/01-Createと描画ファミリー-Create-Write-DrawBorderThenFill-ShowPartial.md) · [逆方向の削除](../生成と削除/02-逆方向の除去-Uncreate-Unwrite-Add.md)
