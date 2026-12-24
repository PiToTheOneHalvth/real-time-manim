# AnimationGroup とラグ比: LaggedStart / LaggedStartMap

ハンドブック「8. アニメーションの合成」の前半: 複数のアニメーションを1つとして再生する基本的な合成ツールと、その2つのストリーミングスタッガー派生版です。

`AnimationGroup` は RTM 独自の実装を使用します。`LaggedStart` / `LaggedStartMap` は RTM 独自のエクスポートリストには含まれておらず、manim のネイティブクラスを RTM のタイムラインで描画します。ストリーミングスタッガーとバッチアニメーション効果の両方とも、同一の結果が測定されました。

## 引数

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

`AnimationGroup(Animation)` を継承し、ソースは `animation/composition.py` です。複数のアニメーションを **1つのアニメーションとして** 再生します。`run_time=None` の場合、合計時間は `lag_ratio` で配置されたタイムラインの最大終了時刻から自動的に決まります。`run_time` が指定された場合は、全体がその時間に引き伸ばし/圧縮されます。`lag_ratio` は **前のアニメーションのどの割合で次が始まるか** を決定します（`start[i+1] = start[i] + run_time[i] * lag_ratio`）。

子には任意のアニメーションまたは `.animate` ビルダーを指定でき、`AnimationGroup` は **ネスト** できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 子アニメーション（リスト/ジェネレータは自動的に平坦化され、それぞれ `prepare_animation` を通ります）。**渡せるもの**: 任意のアニメーションと `.animate` ビルダー |
| `group` | `Group \| None` | `None` | グループ全体のコンテナを手動で指定します。既定では、すべての非イントロデューサー子アニメーションの mobject が1つの `Group` に集められます。CE セマンティクスで受け付けられます（コンテナ mobject はグループに集められ、`get_all_mobjects()` で返されます） |
| `run_time` | `float \| None` | `None` | 合計時間。`None` の場合は子タイムラインから自動計算されます。コンストラクタへの受け渡しもサポートされました: `None` 以外の場合、子タイムラインが CE セマンティクスで全体として伸縮されます。属性代入 `ag.run_time = 1.8` も引き続き機能します（サンプルで使用） |
| `rate_func` | `Callable` | `linear` | **グループレベル** のレート関数（タイムライン全体に適用されます。子アニメーションはそれぞれ独自の `rate_func` を持ちます）。**渡せるもの**: `linear`、`smooth`、… |
| `lag_ratio` | `float` | `0` | `0` は全員同時に開始、`0.5` は前のアニメーションが半分終わった時点で次が開始、`1` は完全に順番に再生 |
| `**kwargs` | `Any` | — | 共通の `Animation` 引数（`name`、`remover`、`introducer`、`suspend_mobject_updating`、…）。`synchronize_with_wall_clock` はサポートされておらず **明示的に拒否されます**: `True` にすると `ValueError` が発生します |

> **戻り値**: `Animation`（`play` に渡します）。

合成のヒント（同じハンドブック節より）:

- `play` レベルで `run_time=1.5` を渡すと、複数のアニメーションが均一にフラット化されます。
- `lag_ratio=0.3` は「順番に開始」効果を与えます。
- ネストする場合、外側のレベルが大きなリズムを整え、内側のレベルが小さな動きを整えます。
- 外側の `lag_ratio=1` は「前のグループが完全に終了してから次のグループが再生される」ことを意味します。

#### サンプル: 3つの `.animate` ビルダーが順番に開始し、全体の時間軸が1.8秒に引き伸ばされる

赤い正方形、青い円、緑の三角形がそれぞれ `.animate.shift` で `AnimationGroup` にまとめられます。`lag_ratio=0.5` により3つのアクションが順番に始まり、属性代入 `ag.run_time = 1.8` がタイムライン全体を1.8秒に引き伸ばします。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #"self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #シグネチャラベル
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #赤い正方形
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #青い円
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #緑の三角形
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #ラベルと図形がフェードイン
        ag = AnimationGroup(                                      #引数 "*animations" (3つの .animate ビルダー)
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #引数 "lag_ratio" (赤 → 青 → 緑の順に開始)
            rate_func=linear,                                     #引数 "rate_func" (グループレベル)
        )
        ag.run_time = 1.8                                         #引数 "run_time" (属性代入で全体の時間軸を1.8秒に引き伸ばす)
        win.play(ag)   #3つのアクションが順番に開始
        win.play(Wait(1.6))   #結果を確認するために待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 赤い正方形が最初に動き、青い円は赤い正方形が半分終わった時点で始まり、緑の三角形はさらに1巡待ちます。`lag_ratio=0.5` は「前のアニメーションが50%終了した時点で次が始まる」ことを意味します。

3つのアクションが1つの `play` にまとめられた後、属性代入 `ag.run_time = 1.8` がタイムライン全体を1.8秒に引き伸ばします。

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-animationgroup.mp4" controls width="560"></video>

> 注意: `lag_ratio` は「**前のアニメーションのどの割合で**次が始まるか」であり、秒単位の間隔ではありません。
>
> - `0.5` = 半分終了時
> - `1` = 完全に順番に
> - `0` = 全員同時に
>
> コンストラクタへの `run_time` の受け渡しと、属性代入 `ag.run_time = 1.8` の両方が機能します。

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

`LaggedStart(AnimationGroup)` を継承し、ソースは `animation/composition.py` です。`AnimationGroup` の便利版で、`lag_ratio` の既定値が **0.05**、つまり「前のアニメーションが5%再生された後に次が始まる」になっており、**ストリーミングスタッガー** を作るために使われます。意味論は `AnimationGroup` とまったく同じで、既定値が同時ではなくスタッガーになっているだけです。

サンプルでは manim 自身の `LaggedStart` を RTM のタイムラインで描画しており、スタッガーは正常に動作します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | `AnimationGroup` と同じ子アニメーション。**渡せるもの**: 例: `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | ラグ比（`AnimationGroup` の `0` とは異なります）。**渡せるもの**: 0〜1 |
| `**kwargs` | `Any` | — | `AnimationGroup` と同じ: `group`、`run_time=None`、`rate_func=linear`、および共通の `Animation` 引数 |

> **戻り値**: `Animation`（`play` に渡します）。

#### サンプル: 5つの色付きドットがストリーミングスタッガーでフェードイン

異なる色の5つの `FadeIn` が `LaggedStart` に渡され、ラグ比が0.3に上げられています。ドットがストリームのように次々とフェードインします。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #"self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #シグネチャラベル
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #5つのレーンの色
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5つの色付きドット
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #ラベルがフェードイン
        win.play(LaggedStart(                                    #引数 "*animations" (異なる色の5つの FadeIn)
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #引数 "lag_ratio" (ストリーミングスタッガー)
            run_time=2.5,                                        #引数 "run_time"
        ))
        win.play(Wait(1.6))   #結果を確認するために待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: `AnimationGroup` との唯一の違いは既定値です。`LaggedStart` は `lag_ratio` を既定で0.05に設定し、ここでは0.3に上げられています。5つのドットがストリームのように次々とフェードインし、`run_time=1.6` がグループの合計時間を制御します。

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstart.mp4" controls width="560"></video>

> 注意: `LaggedStart` / `LaggedStartMap` は RTM 独自のエクスポートリスト（39クラス）には含まれていません。サンプル（コードブロック参照）では単に `from real_time_manim import LaggedStart` とできますが、得られるのは **組み込みの ManimCE バージョン** です（トップレベルは `from manim import *` なので、`from manim import LaggedStart` と同じクラスです）。タイムラインは通常どおりそれを駆動し、CE とフレーム単位で同一です。

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=2, lag_ratio=0.05, **kwargs)
```

`LaggedStartMap(LaggedStart)` を継承し、ソースは `animation/composition.py` です。`mobject` の **各サブ mobject** に対して1つの `animation_class` を構築し、それらをスタッガーで再生します。「クラスによってファミリー全体にアニメーションを適用する」最短の方法です。`arg_creator(submob)` はサブ mobject をそのアニメーションの引数リストに変換します。指定しない場合は、サブ mobject 自体が既定で渡されます。

サンプルも同様に manim 独自のクラスを使用し、実際にレンダリングされました。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | 一括でインスタンス化するアニメーションクラス。**渡せるもの**: `FadeIn`、`ApplyMethod`、… |
| `mobject` | `Mobject` | — | 走査するコンテナ。**サブ mobject** ごとに処理されます |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (アニメーション引数タプル)`。`None` の場合は `submob` が唯一の引数として渡されます。**渡せるもの**: 例: `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | グループ合計時間 |
| `lag_ratio` | `float` | `0.05` | ラグ比（`**kwargs` で再び渡された場合は取り除かれ、この引数が優先されます） |
| `**kwargs` | `Any` | — | **各** `animation_class` インスタンスに渡される引数（例: `rate_func=there_and_back`） |

> **戻り値**: `Animation`（`play` に渡します）。

#### サンプル: arg_creator が各文字を順番に黄色に染め、その後元に戻す

`arg_creator` が "manim" の各文字を `ApplyMethod(set_color)` に変換し、各文字が黄色に染まり、その後 `there_and_back` によって自分の色に戻ります。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #"self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #シグネチャラベル
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #文字ごとに染められる単語
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #ラベルと単語がフェードイン
        win.play(LaggedStartMap(                                 #引数 "animation_class / mobject / arg_creator"
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #引数 "arg_creator" (サブ mobject -> 引数タプル)
            lag_ratio=0.15,                                      #引数 "lag_ratio"
            run_time=3.2,                                        #引数 "run_time"
            rate_func=there_and_back,                            #引数 "**kwargs" (各子アニメーションにそのまま渡される)
        ))
        win.play(Wait(1.6))   #結果を確認するために待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 5つの `ApplyMethod` を手書きする必要はありません。`LaggedStartMap` が "manim" の各文字を走査し、`arg_creator` がサブ mobject をアニメーション引数（ここでは黄色に染める）に変換します。`there_and_back` は `**kwargs` を通じて各子アニメーションに渡されるため、文字は黄色に染まった後、元の色に戻ります。

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/01-AnimationGroup-and-Lag-Ratios-laggedstartmap.mp4" controls width="560"></video>

> 注意: `LaggedStartMap` の `**kwargs` は **各子アニメーション** に渡されます（ここでの `rate_func=there_and_back` のように）。グループレベルの引数ではありません。`arg_creator` が指定されない場合、サブ mobject 自体が唯一の引数として使われます。

---

関連: [連続](02-Succession-逐次再生.md) · [特別な登場](../移動と回転/03-特殊な登場-Broadcast.md) · [play と wait の引数](../共通/02-Scene.play-wait-pause-wait_until-の引数.md)
