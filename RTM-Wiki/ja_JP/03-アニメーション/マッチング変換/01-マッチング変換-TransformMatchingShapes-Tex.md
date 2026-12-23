# マッチング変換: TransformMatchingShapes / Tex

この変換ファミリーは、ソースとターゲットの両方を「パーツ」に分割し、キーでペアリングします。各パーツはまず**キー**を取得し、同じキーを持つパーツは互いに `Transform` し、異なるキーを持つパーツはフェードアウト/フェードインします(パラメータによっては強制的に変換されます)。

「変化する項だけが動く」ような、公式の導出や文字の並べ替えなどのシーンがこの変換の得意分野です。

## パラメータ

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

**形状**でマッチングします。両側のポイントを持つすべてのサブオブジェクトを取得し、それらを正規化し(原点に移動し、高さを1に設定し、座標を小数点以下3桁に保つ)、ハッシュ化します。等しいハッシュは「同じ形状」としてカウントされ、互いに変換されます。マッチしないソースパーツはフェードアウトし、ターゲットパーツはフェードインします。

典型的な使用例は、`Text("abcdef")` → `Text("uvwxyz")` のような文字の並べ替えです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | ソース(終了時に削除され、`target_mobject` が引き継ぎます) |
| `target_mobject` | `Mobject` | — | ターゲット(終了時にシーンに追加されます) |
| `transform_mismatches` | `bool` | `False` | `True`: マッチしないパーツも `Transform` で強制的に変形されます |
| `fade_transform_mismatches` | `bool` | `False` | `True`: マッチしないパーツは `FadeTransformPieces` で遷移します |
| `key_map` | `dict \| None` | `None` | 「ペアリングすべき異なるキー」を手動で指定: `{ソースキー: ターゲットキー}` |
| `**kwargs` | … | — | 各内部サブ変換に渡されます(一般的には `path_arc=PI/2`)、さらに `Animation` の共通パラメータも渡されます。 |

> **戻り値**: `TransformMatchingShapes` インスタンス。

#### サンプル: デフォルトの同一形状マッチング(円弧に沿った path_arc)

`abcdef` が `uvwxyz` に並べ替えられます。デフォルトパラメータでは、同一形状の文字は円弧に沿って入れ替わり、異なる形状のパーツはフェードアウトし、新しい文字がフェードインします。

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行のシグネチャラベル
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        self.add(src)   # まずソースをシーンに追加(終了時に削除され、ターゲットが引き継ぐ)
        win.play(
            TransformMatchingShapes(                # パラメータ "mobject" (ソース、終了時に削除)
                src,
                tar,                                # パラメータ "target_mobject" (終了時にシーンを引き継ぐ)
                transform_mismatches=False,         # パラメータ "transform_mismatches": False、異なる形状のパーツはフェードアウト/フェードイン
                fade_transform_mismatches=False,    # パラメータ "fade_transform_mismatches": False
                key_map=None,                       # パラメータ "key_map": None、手動ペアリングなし
                path_arc=PI / 2,                    # パラメータ "path_arc" (**kwargs): 同一形状パーツは円弧に沿って移動
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: ソース文 `src` はまず `self.add` でシーンに追加されます。`TransformMatchingShapes` は両側の各文字を正規化し、形状ハッシュでペアリングします。同一形状の文字 `h`/`e`/`o`… は `path_arc=PI/2` の円弧に沿って新しい単語内の位置へ移動し、マッチしない文字はその場でフェードアウトし、ターゲットの文字がフェードインします。終了するとソース文は削除され、`tar` がシーンを引き継ぎます。

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### サンプル: transform_mismatches=True で強制変形

同じ文をもう一度実行しますが、唯一の違いは `transform_mismatches=True` です。マッチしないパーツはフェードアウト/フェードインではなく、`Transform` で強制的に変形されます。

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        self.add(src2)   # まずソースをシーンに追加(終了時に削除され、ターゲットが引き継ぐ)
        win.play(
            TransformMatchingShapes(                # パラメータ "mobject" (ソース、終了時に削除)
                src2,
                tar2,                               # パラメータ "target_mobject" (終了時にシーンを引き継ぐ)
                transform_mismatches=True,          # パラメータ "transform_mismatches": True、異なる形状のパーツも強制的に変形
                fade_transform_mismatches=False,    # パラメータ "fade_transform_mismatches": False
                key_map=None,                       # パラメータ "key_map": None、手動ペアリングなし
                path_arc=PI / 2,                    # パラメータ "path_arc" (**kwargs): 同一形状パーツは円弧に沿って移動
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 前のものと同じソースとターゲットですが、`transform_mismatches=True` なので、ハッシュがマッチしないパーツも個別にフェードする代わりに `Transform` で強制的に変形されます(形状間のハードモーフ)。2つを並べて、終了の仕方の違い「フェードアウト/フェードイン」と「ハード変形」を見分けてください。

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### サンプル: key_map による手動キーペアリング

`cat` → `hat`: `key_map` が異なる形状のソース `"c"` とターゲット `"h"` を手動でペアリングするので、最初の文字だけが入れ替わって変換されます。

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # 2行目のシグネチャ
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # ソースの単語 cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # ターゲットの単語 hat (最初の文字だけが変わる)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        self.add(src3)   # まずソースをシーンに追加(終了時に削除され、ターゲットが引き継ぐ)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # ソース文字 "c" の形状キー
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # ターゲット文字 "h" の形状キー
        }
        win.play(
            TransformMatchingShapes(                # パラメータ "mobject" (ソース、終了時に削除)
                src3,
                tar3,                               # パラメータ "target_mobject" (終了時にシーンを引き継ぐ)
                transform_mismatches=False,         # パラメータ "transform_mismatches": False
                fade_transform_mismatches=False,    # パラメータ "fade_transform_mismatches": False
                key_map=key_map,                    # パラメータ "key_map" ("c" -> "h" の強制ペアリング)
                path_arc=PI / 2,                    # パラメータ "path_arc" (**kwargs): 同一形状パーツは円弧に沿って移動
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` は、その場でソースの最初の文字 `c` とターゲットの最初の文字 `h` (形状が異なるので当然ハッシュも異なる)の形状キーを計算します。2つのキーを `key_map` に入れると、その文字ペアが強制的にペアリングされ、最初の文字だけが入れ替わって変換され、`a`/`t` はそのまま残ります。

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

**LaTeXフラグメントの `tex_string`** でマッチングします。両側でサブパーツのTeXソース文字列が同じであれば、それらは互いに変換されます。これは「公式を導出する際、変化する項だけが動き、残りはそのまま」という場合に最適なツールです。`Group`/`VGroup` の場合、実際に `tex_string` を持つパーツまで再帰的に掘り下げます。(MathTexサンプルはRTMで測定済み: MathTexはTypst変換チャネルを通り、数式が文字ごとに正しくレンダリングされます)

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | ソース |
| `target_mobject` | `Mobject` | — | ターゲット |
| `transform_mismatches` | `bool` | `False` | マッチしないパーツが強制的に `Transform` されるかどうか |
| `fade_transform_mismatches` | `bool` | `False` | マッチしないパーツが `FadeTransformPieces` を使用するかどうか |
| `key_map` | `dict \| None` | `None` | 手動キーペアリング `{ソースキー: ターゲットキー}` |
| `**kwargs` | … | — | 内部サブ変換パラメータと `Animation` の共通パラメータ |

> **戻り値**: `TransformMatchingTex` インスタンス。

#### サンプル: fade_transform_mismatches とデフォルトの対比

MathTexは `tex_string` でマッチングします。同じ数式を2回実行し、`x²+y²=z²` → `x²=z²−y²` を、最初は `fade_transform_mismatches=True` で、次に比較のためにデフォルトの動作に戻します。

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行のシグネチャラベル
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # ソースの数式 x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # ターゲットの数式 x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        self.add(eq1)   # まずソースの数式をシーンに追加(終了時に削除され、ターゲットが引き継ぐ)
        win.play(
            TransformMatchingTex(                  # パラメータ "mobject" (ソース、終了時に削除)
                eq1,
                eq2,                                # パラメータ "target_mobject" (終了時にシーンを引き継ぐ)
                transform_mismatches=False,         # パラメータ "transform_mismatches": False
                fade_transform_mismatches=True,     # パラメータ "fade_transform_mismatches": True、異なる形状のパーツは FadeTransformPieces を使用
                key_map=None,                       # パラメータ "key_map": None、手動ペアリングなし
            ),
            run_time=3.7,
        )
        # 同じ変換のデフォルト動作との比較: 異なる形状のパーツは直接フェードアウト/フェードイン
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # 比較: ソースの数式を戻す
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # 比較: 同じターゲットの数式
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # 比較用のソース数式をシーンに追加
        win.play(
            TransformMatchingTex(                  # パラメータ "mobject" (ソース、終了時に削除)
                eq3,
                eq4,                                # パラメータ "target_mobject" (終了時にシーンを引き継ぐ)
                transform_mismatches=False,         # パラメータ "transform_mismatches": False
                fade_transform_mismatches=False,    # パラメータ "fade_transform_mismatches": False、異なる形状のパーツは直接フェードアウト/フェードイン
                key_map=None,                       # パラメータ "key_map": None、手動ペアリングなし
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `x²+y²=z²` が `x²=z²−y²` に変換されます。`x²`/`=`/`z²` のTeXソース文字列は両側で同じなのでそのまま残り、`+`/`y²` と `−`/`y²` だけが動きます。

最初の実行では `fade_transform_mismatches=True` なので、異なる形状のパーツは `FadeTransformPieces` で遷移します。ラベルを入れ替えた後、2回目の実行ではデフォルト動作を使用し、異なる形状のパーツがフェードアウトして新しいパーツが直接フェードインします。2つを並べてパラメータの違いを確認してください。

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> 注意:
>
> - `TransformMatchingShapes` / `TransformMatchingTex` は `real_time_manim.vulkan_bind` からインポートされます(RTM独自の実装。上部の修正記録を参照)。
> - `key_map` のキーはその場で `Class.get_mobject_key(part)` で計算する必要があります。例: `TransformMatchingShapes.get_mobject_key(src3[0])`。ソースキーとターゲットキーを正しくペアリングし、方向を逆に書かないようにしてください。
> - ソースオブジェクトを最初に必ず `self.add` でシーンに追加してください。終了時にソースが削除され、ターゲットが引き継ぎます。

### `TransformMatchingAbstractBase` (抽象基底クラス)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

上記2つのクラスの**抽象基底クラス**です。2つの静的フック `get_mobject_parts`(パーツの分割)と `get_mobject_key`(キーの計算)を定義します。直接インスタンス化するとフック呼び出しで `raise NotImplementedError` が発生します。「テキスト内容/カスタム属性でマッチング」をカスタマイズするには、サブクラス化するだけで済みます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | ソース |
| `target_mobject` | `Mobject` | — | ターゲット |
| `transform_mismatches` | `bool` | `False` | マッチしないパーツが強制的に `Transform` されるかどうか |
| `fade_transform_mismatches` | `bool` | `False` | マッチしないパーツが `FadeTransformPieces` を使用するかどうか |
| `key_map` | `dict \| None` | `None` | 手動キーペアリング `{ソースキー: ターゲットキー}` |
| `**kwargs` | … | — | 内部サブ変換パラメータと `Animation` の共通パラメータ |

> **戻り値**: 基底クラスのインスタンス(**直接再生できません**)。
>
> **マッチしないパーツの処理ルール**(3つのクラス共通):
>
> - `transform_mismatches=True` → `Transform` を使用;
> - `fade_transform_mismatches=True` → `FadeTransformPieces` を使用;
> - 両方 `False`(デフォルト) → ソースパーツはターゲットに向かって `FadeOut` し、ターゲットパーツはソースに向かって `FadeIn` します。
>
> マッチングをカスタマイズするには、サブクラス化して2つのフックを実装します(マニュアルの例 `MatchByColor` では `submobjects` + `str(get_color())` をキーとして使用)。

### `TransformMatchingStrings` (マニュアルで言及されている「文字列でマッチング」)

文字列内容でマッチングする機能は、既に `TransformMatchingTex`(`tex_string` による)でカバーされています。直接インポートすると次のエラーが発生することが確認されています:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

実演不可: `TransformMatchingAbstractBase` は抽象基底クラスであり(`get_mobject_key` が直接 `raise NotImplementedError`)、直接再生できません。カスタムマッチング(色によるものなど)は、サブクラス化して2つのフックを実装する必要があります。`TransformMatchingStrings` は現在のどちらのエンジンにも存在しません(上記のサブセクションと生のエラーを参照)。

---

関連: [作成と描画ファミリー](../生成と削除/01-Createと描画ファミリー-Create-Write-DrawBorderThenFill-ShowPartial.md) · [書き込みと消去](../テキストと数値/01-一文字ずつの書き込みと消去-AddTextLetterByLetter-と関連クラス.md)
