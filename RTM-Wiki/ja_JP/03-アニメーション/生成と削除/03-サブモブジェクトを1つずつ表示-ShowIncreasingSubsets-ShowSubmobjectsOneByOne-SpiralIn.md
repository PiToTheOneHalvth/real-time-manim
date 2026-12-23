# サブモブジェクトを1つずつ表示: ShowIncreasingSubsets / ShowSubmobjectsOneByOne / SpiralIn

この節では「サブモブジェクトを1つずつ表示」に分類される3つのクラスを扱います。いずれもコンテナの各サブモブジェクトに作用します。

- `ShowIncreasingSubsets`: 次々にポップアウトし、前のものは残ります。
- `ShowSubmobjectsOneByOne`: 一度に1つだけ表示します。
- `SpiralIn`: 螺旋軌道に沿って飛び込んできます。

## 引数

### `ShowIncreasingSubsets`

```python
ShowIncreasingSubsets(group, suspend_mobject_updating=False, int_func=np.floor,
                      reverse_rate_function=False, **kwargs)
```

`ShowIncreasingSubsets(Animation)` を継承します。サブモブジェクトを**ビートに合わせて1つずつ表示し、すでに表示されたものは画面に残ります**（不透明度が0から1に跳ぶため、「ポップアウト」でありフェードインではありません）。

**注意**: 構築時に即座に全てのサブモブジェクトを `set_opacity(0)` に設定するため、先に `self.add(group)` してから構築するか、`play` 時にのみシーンに入るようにしてください。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `group` | `Mobject` | —(必須) | 1つずつ表示されるコンテナ（`VGroup` など） |
| `suspend_mobject_updating` | `bool` | `False` | **変更は非推奨**: デフォルトではアップデータは停止されません（不透明度は外部で制御されます） |
| `int_func` | `Callable` | `np.floor` | 連続的な進捗を「表示数」に丸める関数。**受け付けます** `np.floor`/`np.ceil`/カスタム呼び出し可能オブジェクト |
| `reverse_rate_function` | `bool` | `False` | `True` は逆順で収集します（全て表示された状態から1つずつ消える） |
| rest | — | — | `Animation` 共通引数（このクラスでは `lag_ratio` は `int_func` に置き換えられます） |

> **戻り値**: `ShowIncreasingSubsets` インスタンス。

#### サンプル: 4つの図形がビートに合わせてポップアウトし、前のものは残る

4つの図形の列は、まず `self.add` でシーンに追加され、その後5つの引数が1つずつ指定されます — `int_func=np.floor` は進捗を「表示数」に丸め、図形が1つずつポップアウトして全て画面に残ります。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IncreasingSubsetsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03-ShowIncreasingSubsets", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l1 = Text("ShowIncreasingSubsets(group, suspend_mobject_updating=False,",
                  font_size=30, color=GREY_B)
        l2 = Text("    int_func=np.floor, reverse_rate_function=False)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行のシグネチャラベル
        g1 = VGroup(Circle(radius=0.35, color=BLUE),
                    Square(side_length=0.9, color=GREEN),
                    Triangle(color=ORANGE).scale(0.6),
                    Circle(radius=0.35, color=RED),
                    ).arrange(RIGHT, buff=0.7).next_to(lab1, DOWN, buff=0.6)   # 1つずつ表示される4つの図形
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        self.add(g1)   # サブモブジェクトは構築時にset_opacity(0)に設定されるため、先にシーンに追加
        win.play(
            ShowIncreasingSubsets(                  # 引数 "group"
                g1,
                suspend_mobject_updating=False,     # 引数 "suspend_mobject_updating"
                int_func=np.floor,                  # 引数 "int_func": 表示数を丸める
                reverse_rate_function=False,        # 引数 "reverse_rate_function"
                run_time=3.2,                       # 引数 "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 4つの図形が一列に配置され、`self.add(g1)` でまずシーンに追加されます（`ShowIncreasingSubsets` の構築が既にサブモブジェクトを `set_opacity(0)` に設定しているため）。その後 `ShowIncreasingSubsets(g1, suspend_mobject_updating=False, int_func=np.floor, reverse_rate_function=False, run_time=2.0)` がビートに合わせて再生されます。`int_func=np.floor` は連続的な進捗を「表示数」に丸め、図形が次々にポップアウトし、先にポップアウトしたものは全て画面に残ります。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-increasing_subsets.mp4" controls width="560"></video>

> 注意: `ShowIncreasingSubsets` は構築時に全てのサブモブジェクトを `set_opacity(0)` に設定します — サンプルの `self.add(g1)` 行は「先にシーンに追加してからアニメーションを再生」するためのものです。この行を省略すると、オブジェクトが画面に表示される際に不可視になります。

### `ShowSubmobjectsOneByOne`

```python
ShowSubmobjectsOneByOne(group, int_func=np.ceil, **kwargs)
```

`ShowSubmobjectsOneByOne(ShowIncreasingSubsets) ← Animation` を継承します。`ShowIncreasingSubsets` の逆です — **一度に1つだけ**サブモブジェクトを表示し、前のものは自動的に隠します（「順番に点滅」）。構築時に渡された反復可能オブジェクトを `Group` にラップします。このクラスはRTMのエクスポートリストにはありません。`real_time_manim` からインポートされる同梱のManimCEに付属しており、動作確認済みです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `group` | `Iterable[Mobject]` | —(必須) | サブモブジェクトの反復可能コンテナ（内部的に `Group` に変換されます） |
| `int_func` | `Callable` | `np.ceil` | 進捗を丸める関数。**受け付けます** 上記と同じもの |
| rest | — | — | `ShowIncreasingSubsets` の `suspend_mobject_updating=False`、`reverse_rate_function=False` および `Animation` 共通引数を継承します |

> **戻り値**: `ShowSubmobjectsOneByOne` インスタンス。

#### サンプル: 一度に1つだけ点灯し、4つの図形が順番に点滅

同じ図形群を `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` に切り替えます — `int_func=np.ceil` は前のものとは正反対で、一度に1つだけ点灯し、前のものは自動的に隠れます。やはり先に `self.add` で追加してから再生します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class OneByOneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03-ShowSubmobjectsOneByOne", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l3 = Text("ShowSubmobjectsOneByOne(group, int_func=np.ceil, run_time=3.2)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        g2 = VGroup(Circle(radius=0.35, color=YELLOW),
                    Square(side_length=0.9, color=RED),
                    Triangle(color=BLUE).scale(0.6),
                    Circle(radius=0.35, color=GREEN),
                    ).arrange(RIGHT, buff=0.7).next_to(l3, DOWN, buff=0.6)   # 順番に点滅する4つの図形
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        self.add(g2)   # 構築時に0に設定されるため、先にシーンに追加
        win.play(
            ShowSubmobjectsOneByOne(                # 引数 "group"
                g2,
                int_func=np.ceil,                   # 引数 "int_func": 丸め関数
                run_time=3.2,                       # 引数 "run_time"
            ),
            run_time=3.2,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 同じ図形群を `ShowSubmobjectsOneByOne(g2, int_func=np.ceil, run_time=2.0)` に切り替えます。`int_func=np.ceil` は進捗を「今どのサブモブジェクトを点灯すべきか」に丸めます。一度に1つだけサブモブジェクトが点灯し、前のものは自動的に隠れるため、4つの図形が順番に点滅します。`ShowIncreasingSubsets` を継承しており、同様に構築時にサブモブジェクトを0に設定するため、やはり `self.add(g2)` が先に必要です。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-one_by_one.mp4" controls width="560"></video>

> 注意: `ShowSubmobjectsOneByOne` はRTMのエクスポートリストにはありません。`real_time_manim` からインポートしてください（コードブロック参照）。動作確認済みです。`int_func` を別の呼び出し可能オブジェクトに切り替えると、丸め規則もそれに合わせて変わります。

### `SpiralIn`

```python
SpiralIn(shapes, scale_factor=8, fade_in_fraction=0.3, **kwargs)
```

`SpiralIn(Animation)` を継承します。`shapes` の**各サブモブジェクト**が、全体のグループ中心から `scale_factor` 倍に拡大された位置から**螺旋軌道**に沿って所定の位置に飛び込みます。進捗の最初の `fade_in_fraction` の間フェードインします。図形グループの派手な登場に適しています。

**注意点**: コンストラクタは**サブモブジェクトを即座に移動させます**（螺旋の開始位置へ移動させる）。そのため事前に `self.add(shapes)` を行わないでください。このページのデモは `real_time_manim` のトップレベルからインポートしているため、`play` 時にイントロデューサーとしてシーンに入ります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `shapes` | `Mobject` | —(必須) | アニメーション対象のコンテナ。**各サブモブジェクトが個別に飛び込みます** |
| `scale_factor` | `float` | `8` | 全体のグループ中心に対して開始位置が外側に何倍拡大されるか。**受け付けます** 任意の正の数（大きいほど遠くから飛び込む） |
| `fade_in_fraction` | `float` | `0.3` | 進捗のどの割合をフェードインに使うか。**受け付けます** `0`~`1` |
| `introducer` | `bool` | `False` | RTM独自版では**受け付けます**（`Animation` のデフォルト `False` を経由します。明示的に `True` を渡すと効果があります） |
| rest | — | — | `Animation` 共通引数 |

> **戻り値**: `SpiralIn` インスタンス。

#### サンプル: 4つの図形が螺旋軌道に沿って飛び込む

`samples` では `scale_factor=6` が非デフォルト（デフォルト8）、`fade_in_fraction=0.3` が最初の30%の間にフェードインします。このセグメントでは事前に `self.add` を**行いません**。

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Triangle,
    BLUE, GREEN, GREY_B, ORANGE, RED, YELLOW,
    UP, DOWN, RIGHT,
    FadeIn, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, SpiralIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpiralInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03-SpiralIn", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l5 = Text("SpiralIn(shapes, scale_factor=6, fade_in_fraction=0.3,",
                  font_size=30, color=GREY_B)
        l6 = Text("        run_time=2.9)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行のシグネチャラベル
        g3 = VGroup(Circle(radius=0.4, color=GREEN),
                    Square(side_length=1.0, color=BLUE),
                    Triangle(color=RED).scale(0.7),
                    Circle(radius=0.4, color=ORANGE),
                    ).arrange(RIGHT, buff=0.7).next_to(lab3, DOWN, buff=0.6)   # 螺旋に沿って飛び込む4つの図形
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        # 事前に追加しない: SpiralInは構築時にサブモブジェクトを螺旋の開始位置へ移動させ、イントロデューサーとしてシーンに入る
        win.play(
            SpiralIn(g3,                            # 引数 "shapes"
                     scale_factor=6,                # 引数 "scale_factor": 非デフォルト8
                     fade_in_fraction=0.3,          # 引数 "fade_in_fraction"
                     run_time=2.9),                 # 引数 "run_time"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `SpiralIn(g3, scale_factor=6, fade_in_fraction=0.3, run_time=1.8)` は、4つの図形それぞれを「全体のグループ中心から6倍に拡大された位置」から螺旋軌道に沿って所定の位置に飛び込ませ、進捗の最初の30%の間にフェードインさせます。このセグメントでは事前に `self.add` を行わないことに注意してください。`SpiralIn` は構築時にサブモブジェクトを螺旋の開始位置へ移動させ、`play` 時にイントロデューサーとしてシーンに入ります。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/03-Revealing-Subsets-spiral_in.mp4" controls width="560"></video>

> 注意: `SpiralIn` は最初の2つとは逆です — 事前に `self.add` を**行わないでください**（構築時にサブモブジェクトを螺旋の開始位置へ移動させます。早く追加するとその開始位置が直接画面に表示されてしまいます）。

デモ不可:

- `introducer`: RTM独自版の `SpiralIn` は**受け付けます**。`ShowIncreasingSubsets` にはそのような引数はなく、2つのバージョンは一致します。
- mobject型チェック: RTM独自版では型チェックを行いません。

---

関連: [Createと描画ファミリー: Create / Write / DrawBorderThenFill / ShowPartial](01-Createと描画ファミリー-Create-Write-DrawBorderThenFill-ShowPartial.md) · [逆方向の除去: Uncreate / Unwrite / Add](02-逆方向の除去-Uncreate-Unwrite-Add.md) · [アニメーションのライフサイクルと共通コンストラクタ引数](../共通/01-アニメーションのライフサイクルと共通コンストラクタ引数.md)
