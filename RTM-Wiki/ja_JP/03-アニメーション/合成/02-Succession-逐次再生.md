# Succession: 逐次再生

ハンドブックの「8. アニメーションの合成」後半: 1つのアニメーションが終了してから次のアニメーションが再生される直列合成で、同時に実行される子アニメーションは1つだけです。RTM 独自の実装を使用し、レンダリングが確認されています。`Wait` を子アニメーションとして直接使用して空白を残すことができます。

## 引数

### Succession

```python
Succession(*animations, lag_ratio=1, **kwargs)
```

`Succession(AnimationGroup)` を継承し、ソースは `animation/composition.py` です。**1つが終了してから次が再生されます**（`lag_ratio` の既定値は `1` に固定、つまり 100% 逐次）。物語的な順序（待機 → 追加 → 待機 → 変形…）を整理し、複数のアクションを1つの `play` にまとめるために使用します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 子アニメーション（リスト/ジェネレータは自動的に平坦化され、それぞれ `prepare_animation` を通過します）。**渡せるもの**: 任意のアニメーション、`.animate` ビルダー、`Wait` |
| `lag_ratio` | `float` | `1` | 100% 逐次の固定既定値。1 未満に設定すると隣接するアニメーションが重なります。RTM 独自の `Succession` は RTM の `AnimationGroup` を継承しているため、この引数が有効になります |
| `**kwargs` | `Any` | — | `AnimationGroup` と同じ: `group`、`run_time=None`、`rate_func=linear`、および共通の `Animation` 引数。`run_time` が受け付けられるようになりました。非 `None` の場合、直列軸全体を比例的に伸縮します（`None` = 子アニメーションの `run_time` の合計）。 |

> **戻り値**: `Animation`（`play` に渡します）。

> `Wait`（既にサポート済み）は、2つのアクションの間に空白を残すために、`Succession` のタイムラインに子アニメーションとして直接組み込むことができます。`Animation` ベースクラスも直接インスタンス化して埋め草として使用できます（[Wait、rate、speed](../待機とレート/01-待機-レート-速度-Wait-ChangeSpeed-Animation.md) を参照）。
>
> `AnimationGroup` と `LaggedStart`/`LaggedStartMap` に関する実測の結論については、[01-AnimationGroup-とラグ比-LaggedStart-LaggedStartMap](01-AnimationGroup-とラグ比-LaggedStart-LaggedStartMap.md) を参照してください。

#### サンプル: 移動 → 移動 → 空白 → 色変更、1つの play でスケジュールされる4つのセグメント

3つの正方形が並び、1つの `play` が4つのセグメント「移動 → 移動 → `Wait` 空白 → 色変更」すべてを直列タイムラインにスケジュールします。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("02-Succession", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        l1 = Text("Succession(sq1.animate.move_to(sq2),", font_size=30, color=GREY_B)
        l2 = Text("           sq2.animate.move_to(sq3), Wait(1.2),", font_size=30, color=GREY_B)
        l3 = Text("           sq3.animate(run_time=1.5).set_color(RED))", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #シグネチャラベル
        sq1 = Square(side_length=1.1, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.6 + DOWN * 2.1)   #青い正方形
        sq2 = Square(side_length=1.1, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.1)   #緑の正方形
        sq3 = Square(side_length=1.1, color=GREY_B).shift(RIGHT * 3.6 + DOWN * 2.1)   #灰色の正方形
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(sq1, sq2, sq3)), run_time=0.9)   #ラベルと正方形がフェードイン
        win.play(Succession(                                      #引数 "*animations"（子アニメーション4つ）
            sq1.animate(run_time=1.7).move_to(sq2.get_center()),
            sq2.animate(run_time=1.7).move_to(sq3.get_center()),
            Wait(1.2),                                            #引数 "*animations"（Wait を空のセグメントとして直接使用）
            sq3.animate(run_time=1.5).set_color(RED),
        ))
        win.play(Wait(1.6))   #結果を見るために待機
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 青い正方形が緑の正方形の位置へ移動し（1秒）、次に緑の正方形が灰色の正方形の位置へ移動し（1秒）、その後 `Wait(0.6)` が0.6秒の空白を残し、最後に灰色の正方形が0.8秒かけて赤に変わります。

4つのセグメントは1つの `play` にまとめられ、一度に動くのは1つの小さなセグメントだけなので、順序は完全に信頼できます（`AnimationGroup` の並列/スタッガー動作とは対照的）。グループレベルの `run_time` が渡されない場合、合計時間は子アニメーションの `run_time` の合計になります。

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-succession.mp4" controls width="560"></video>

> 注意: `Succession` にグループレベルの `run_time` が指定されない場合、合計時間 = 子アニメーションの `run_time` の**合計**になります。`run_time` を渡すと直列軸全体が比例的に伸縮されます。`Wait` は単純に子アニメーションとして渡せます。子アニメーションを**重ねたい**場合は、`lag_ratio` を1未満に設定するか、`AnimationGroup(lag_ratio=0.5)` / `LaggedStart` に切り替えてください。

#### サンプル: rate_func=smooth を直列タイムライン全体に適用

2つの円が順番に上へ移動します。グループレベルの `rate_func=smooth` が直列タイムライン全体に適用されます。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle,
    RED, BLUE, GREEN, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Succession, Wait

class SuccessionRateFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("02-SuccessionRateFunc", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        l1 = Text("Succession(a.animate.shift(UP), b.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("           rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #シグネチャラベル
        a = Circle(radius=0.55, color=RED).set_fill(RED, 0.5).shift(LEFT * 2.2 + DOWN * 2.3)   #赤い円
        b = Circle(radius=0.55, color=BLUE).set_fill(BLUE, 0.5).shift(RIGHT * 2.2 + DOWN * 2.3)   #青い円
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(a, b)), run_time=0.9)   #ラベルと円がフェードイン
        win.play(Succession(                                      #引数 "rate_func"（直列タイムライン全体に適用）
            a.animate(run_time=1.7).shift(UP * 1.6),
            b.animate(run_time=1.7).shift(UP * 1.6),
            rate_func=smooth,
        ))
        win.play(Wait(1.6))   #結果を見るために待機
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 2つの円が順番に上へ移動し、`smooth` が直列タイムライン全体にわたる**グループレベル**の `rate_func` として機能します。全体の始まりと終わりがイーズイン/アウトし、中央のつなぎ目も滑らかになります。各子アニメーションが個別にイージングするのではありません。

<video src="../../../en_US/03-Animations/Composition/assets/RTM output/02-Succession-ratefunc.mp4" controls width="560"></video>

> 注意: グループレベルの `rate_func` は**直列タイムライン全体**に作用します（開始/終了でのイージング、つなぎ目での滑らかさ）。1つの子アニメーションのリズムを調整するには、その子アニメーション自身のコンストラクタに `rate_func` を記述します。

### ラグ比との違い

| | `Succession` | `AnimationGroup(lag_ratio=...)` | `LaggedStart` |
| --- | --- | --- | --- |
| 既定のリズム | `lag_ratio=1`、完全に直列 | `lag_ratio=0`、完全に並列 | `lag_ratio=0.05`、わずかにスタッガー |
| 任意の時点で | 子アニメーション1つだけ | すべて / 比率に応じて重複 | ほとんど重複 |
| 典型的な用途 | 物語的な順序、段階的な説明 | 並列アクション、全体的な合成 | 1つずつ順に現れる演出 |

未実演: `lag_ratio` — サポートされていますが、ここでは実演していません。`run_time` — サポートされています（非 `None` の場合、直列軸全体を比例的に伸縮します）が、ここでは実演していません（サンプルでは渡していないため、既定は子アニメーションの `run_time` の合計です）。

---

関連: [AnimationGroup とラグ比](01-AnimationGroup-とラグ比-LaggedStart-LaggedStartMap.md) · [Wait、rate、speed](../待機とレート/01-待機-レート-速度-Wait-ChangeSpeed-Animation.md) · [Updater アニメーション](../Updaterアニメーション/01-アップデータアニメーションとアップデータツール-UpdateFromFunc-とその仲間たち.md)
