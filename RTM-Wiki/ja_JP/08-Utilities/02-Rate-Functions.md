# レート関数

レート関数はアニメーションの進行 `t ∈ [0, 1]` を実際の進行 `f(t)` に写像します。`play(..., rate_func=...)` で渡します。同じ移動でも曲線が異なると体感がまったく変わります。

一般的な関数はトップレベルでエクスポートされています（`rate_func=smooth`）。標準イージング `ease_*` は**エクスポートされていません**。したがって `rate_func=rate_functions.ease_out_bounce` と書く必要があります。`smoothstep` / `smootherstep` や `ease_*` ファミリーのような近縁種は汎用フォールバックを通り、RTM が点ごとの評価で描画します（`use_vectorized=False`。スカラー実装も同様に安全です）。

3つのサンプルはそれぞれ「4つの一般的な曲線」「4つの装飾された曲線」「1つの移動 × 4つのレート」を描画します。すべて RTM でレンダリング済みです。

> **2026-10-17 更新（統一カウント）**: manim 0.21 の `manim.utils.rate_functions` モジュールは **50個の名前** = **47個のレート関数**（`__all__` に明示的に17個 + モジュール属性として完全な `ease_*` ファミリー30個）+ 2個のデコレータ（`unit_interval` / `zero`）+ 1個の `Protocol`（`RateFunction`）を定義しています。このページの4つのセクション 12 + 5 + 30 + 3 = 50 項目と一致します。`real_time_manim` はトップレベルで **17個** をエクスポートします（12個の一般 + 5個の特殊/ファクトリ）。30個の `ease_*` とデコレータ/`Protocol` はトップレベルにはなく、`rate_functions.` プレフィックスが必要です。

## `rate_func`（`play` のアニメーションパラメータ）

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | トップレベルの一般関数（`linear`, `smooth`, `rush_into`, …）、ファクトリ生成物（`squish_rate_func(smooth, 0.2, 0.8)`）、または `rate_functions.ease_*` 標準イージングを指定できます。入力 `t ∈ [0, 1]`、出力は実際の進行（**0-1 を超えてもよい** — 移動では問題ありませんが、`set_opacity` のようなプロパティにはオーバーシュートする関数を使わないでください） |

#### サンプル: 1つの移動 × 4つのレート

4つのレーンがまったく同じ移動軌道を描きます。各軌道の左側の小さなボックスにはそのレーンのレート曲線のサムネイルがあり、4つの同色のドットが同時にスタートします。異なるのは `rate_func` だけで、位置はすぐに分かれます。`there_and_back` のドットは最後にスタート地点まで戻ってきます。

```python
from real_time_manim import Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, \
    FunctionGraph, BLUE, GREEN, RED, YELLOW, GREY_B, UP, DOWN, LEFT, \
    FadeIn, Write, Create
from real_time_manim import linear, rush_into, smooth, \
    there_and_back
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimウィンドウ "self" をRTMウィンドウ "win" にバインド
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        names = ["linear", "smooth", "rush_into", "there_and_back"]   # 各レーンに1つのレート
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   # 移動軌道の始点と終点（4つとも同じ）
        mx0, mx1 = -5.0, -3.0   # 左側の小さな曲線ボックスの水平範囲
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   # 各レーンのy座標
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   # プロット領域としての中空の小さなボックス
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   # 曲線ボックスの左にレーン名

            def g(u, f=f):   # このレーンのレート関数をボックス内に描画（x 0→1, y 0→1）
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   # 範囲外の値はボックス端にクランプ
                return y + (v - 0.5) * 0.8   # f=0 → ボックス下端、f=1 → ボックス上端

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   # このレーンのレート曲線のサムネイル
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   # 移動軌道（半透明の灰色の線）
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   # 曲線と同じ色の開始ドット
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   # 下部の注
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=0.5)   # 4つのレーンと注が定位置に収まる
        self.add(*[d for d, _, _ in dots])   # 4つのドットをシーンに追加（すべて軌道の左端から開始）
        win.play(*[d.animate(run_time=1.6, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   # "rate_func" パラメータ: 1つの移動 × 4つのレートが同時にスタート
        win.play(Wait(0.6))   # 0.6秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 4つのレーンは軌道、開始点、持続時間がすべて同じです。唯一の変数は `animate` に渡す `rate_func` です。

- `linear` は一定速度で進みます。
- `smooth` は両端で遅く、中間で速くなります。
- `rush_into` は最初は極端に遅く、最後に疾走します。
- `there_and_back` は終点まで行ってから始点に戻ります。

各小さなボックス内の同色の曲線はそのレーンの `f(t)` の形です。ドットのライブ位置はフレームごとに曲線の高さと一致します。

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> 注意:
>
> - `rate_func` は**進行→進行**の関数を受け取ります。イージングのタイムスタンプではありません。
> - `there_and_back` / `wiggle` のような関数はアニメーション終了時に0に戻るため、移動では「開始点に戻る」ように見えます。厳密に0-1のプロパティ（例: `set_fill(opacity=...)`）の駆動に使うと誤動作します。

## 一般的なレート関数（トップレベルで直接使用可能）（12）

| 関数 | RTM | 頻度 | 曲線の形 |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | 恒等線 `y = t`、一定速度 |
| `smooth` | — | 🔴 | S字シグモイド（`inflection=10`）、滑らかな開始と終了 — **Manim のほとんどのアニメーションの既定** |
| `smoothstep` | — | 🟡 | `3t²−2t³`、端点での一次導関数が0、古典的な SmoothStep |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`、端点での一次・二次導関数が0、smoothstep より柔らかい |
| `smoothererstep` | — | ⚪ | 三次までの滑らかさ（三次導関数まで0）、最も柔らかいS字形 |
| `there_and_back` | — | 🔴 | 行って戻る: 0→1→0、中間で最速。「跳ねてリセット」に良い |
| `there_and_back_with_pause` | — | 🟡 | 上記と同様だが、戻る前に `pause_ratio=1/3` の時間だけ遠端で保持 |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: 終端近くで瞬間的に急上昇し、その後長い裾で収束。「飛び込んで落ち着く」に良い |
| `rush_into` | — | 🟡 | 加速曲線: 非常に遅いスタート、終端へハードチャージ（急停止） |
| `rush_from` | — | 🟡 | 減速曲線: ハードスタート、優しく着地 |
| `slow_into` | — | ⚪ | 四分円 `sqrt(1−(1−t)²)`: 全速で始まり、0へ減衰（イーズインなし） |
| `double_smooth` | — | ⚪ | 各半分に `smooth`。中間付近に短い「ポーズ」 |

#### サンプル: 4つの一般的なレート関数の曲線

x軸に進行 `t`、y軸に実際の進行 `f(t)` をとる座標系で、`linear`, `smooth`, `rush_into`, `rush_from` の4曲線を順に描画し、右側に同色の凡例を表示します。`f(t)` が対角線より上ならアニメーションは先行し、下なら遅れます。

```python
from real_time_manim import Scene, Text, VGroup, Arrow, FunctionGraph, BLUE, \
    GREEN, RED, YELLOW, GREY_B, UP, DOWN, LEFT, FadeIn, Write, Create
from real_time_manim import linear, rush_from, rush_into, smooth
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimウィンドウ "self" をRTMウィンドウ "win" にバインド
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        x0, x1, y0, y1 = -6.0, 2.6, -2.4, 1.8   # プロット領域: t左から右、f(t)下から上
        lo, hi = -0.05, 1.05   # 垂直表示範囲（各端に5%のマージン）

        def plot(f, color):   # レート関数を曲線として描画: 画面xをtに戻し、f(t)をプロット領域に写像
            def g(u):
                t = (u - x0) / (x1 - x0)   # 画面x → 進行t
                y = f(t)   # レート関数による実際の進行
                if y < lo:
                    y = lo   # 範囲外の値をクランプ（サンプル2のwiggleは0-1をオーバーシュート）
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   # シーンy座標に写像
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   # x軸: 進行t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   # y軸: 実際の進行f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   # x軸名
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   # y軸名
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   # 原点目盛り
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   # t=1目盛り
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   # f(t)=1目盛り
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.4)   # 軸を最初に配置

        names = ["linear", "smooth", "rush_into", "rush_from"]   # 4つの一般的なレート関数
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   # i番目の曲線
            lab = Text(nm, font_size=17, color=c).move_to([3.2, 1.2 - i * 0.8, 0])   # 右側に同色の凡例
            win.play(Create(g), run_time=0.6)   # 各曲線を順に描画
            win.play(FadeIn(lab), run_time=0.2)   # 名前を追加
        win.play(Wait(0.6))   # 0.6秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず「tが横、f(t)が縦」の座標系を設定し、その後4つの一般的なレート関数を1つずつ描画します。

- 灰色 `linear` は対角線（一定速度）です。
- 青 `smooth` はS字形で、端で緩やか、中央で急になります。
- 緑 `rush_into` は常に対角線の下にあります（遅いスタート、後で追いつく）。
- 赤 `rush_from` はその逆（速いスタート、末尾で遅れる）。

4つの曲線は1つの `plot` ラッパーを共有します。画面x座標を `t` に戻し、`f(t)` をプロット領域へ線形に写像します。

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> 注意:
>
> - `linear` / `smooth` などの12個の一般関数は `manim` トップレベルで直接エクスポートされています。`from manim import linear` も `from manim.utils.rate_functions import linear` も機能します。
> - `smoothstep` ファミリーは個別にリストされていない場合、汎用フォールバックを通り点ごとの評価（`use_vectorized=False`）になります。曲線の形は同じですが、ベクトル化された高速パスは使いません。

## 特殊用途・ファクトリ関数（5）

| 関数 | RTM | 頻度 | 曲線の形と用途 |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | 最初に少し**後退**してから終端へ突進 — バネのような「予備動作」感 |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`、0と1の間を `wiggles` 回振動 |
| `lingering` | — | ⚪ | `[0, 0.8]` では線形、最後の20%は静止（名残のある終了） |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **ファクトリ**: `func` の結果の `proportion` 倍のみ到達。常に「あと少し足りない」 |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **ファクトリ**: `func` を時間区間 `[a, b]` に押し込み、その前は0、後は1を保持 |

#### サンプル: ファクトリ / 行き来 / 標準イージング曲線

同じ座標系で4つの「装飾された」レート関数:

- `squish_rate_func(smooth, 0.2, 0.8)` はS曲線を0.2-0.8に押し込みます。
- `wiggle(t, 3)` は3回振動します。
- `lingering` は終端で名残ります。
- `rate_functions.ease_out_bounce` は着地時に跳ねるボールです。

このグループは0-1をオーバーシュートするため、y軸範囲を −1.1-1.4 に広げます。

```python
from real_time_manim import Scene, Text, VGroup, Arrow, FunctionGraph, RED, \
    YELLOW, TEAL, PURPLE, GREY_B, UP, DOWN, LEFT, FadeIn, Write, Create
from real_time_manim import rate_functions
from real_time_manim import lingering, smooth, squish_rate_func, \
    wiggle
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimウィンドウ "self" をRTMウィンドウ "win" にバインド
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        x0, x1, y0, y1 = -6.0, 2.6, -2.4, 1.8   # プロット領域
        lo, hi = -1.1, 1.4   # このグループは0-1をオーバーシュートする（wiggleは振動、easeは引き戻す）ため範囲を広げる

        def ypos(v):   # f値をシーンy座標に変換（目盛りラベル用）
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   # 同様にレート関数を曲線として描画
            def g(u):
                t = (u - x0) / (x1 - x0)   # 画面x → 進行t
                y = f(t)   # レート関数による実際の進行
                if y < lo:
                    y = lo   # 表示範囲にクランプ
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   # x軸: 進行t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   # y軸: 実際の進行f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   # x軸名
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   # y軸名
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   # 3つのy軸目盛り: 上に1、中央0、下に-1
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   # t=1目盛り
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.4)   # 軸を最初に配置

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   # 4つの「装飾された」レート関数
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   # i番目の曲線
            lab = Text(nm, font_size=16, color=c).move_to([3.4, 1.2 - i * 0.8, 0])   # 右側に同色の凡例
            win.play(Create(g), run_time=0.6)   # 各曲線を順に描画
            win.play(FadeIn(lab), run_time=0.2)   # 名前を追加
        win.play(Wait(0.6))   # 0.6秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 4つの曲線はそれぞれ1つの「装飾」です。

- 紫はファクトリ `squish_rate_func(smooth, 0.2, 0.8)` の生成物です。全域に広がっていたS曲線が0.2-0.8に押し込まれます（両端で水平）。
- 赤 `wiggle(t, 3)` は0と1の間を3回往復します。
- 黄 `lingering` は80%完了後に静止します。
- ティール `ease_out_bounce` は標準イージングの中の着地バウンスで、1を超えてオーバーシュートしてから跳ね返ります。

この4つが示すのは、レート関数は事前定義名である必要はなく、ファクトリでその場で組み立てられ、0-1を超えることもあるということです。

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> 注意:
>
> - `squish_rate_func` は**ファクトリ**です。呼び出す必要があります（`squish_rate_func(smooth, 0.2, 0.8)` は新しい関数を返します）。`rate_func=squish_rate_func` と書くとファクトリ自体を渡すことになり、実行時にのみ壊れます。
> - `ease_out_bounce` はトップレベルではエクスポートされていません。完全な `rate_functions.ease_out_bounce` と書いてください。

## 標準イージング `rate_functions.ease_*`（30個、easings.net より）

> 10ファミリー × 3種類（`_in` イーズイン / `_out` イーズアウト / `_in_out` 両端）、**すべて `rate_functions.` プレフィックスが必要**。サンプル2では既に `ease_out_bounce`（着地バウンス）を紹介しており、そのファミリーの残りもまったく同じ方法で描画されます。

| ファミリー | イーズイン `ease_in_*` | イーズアウト `ease_out_*` | イーズインアウト `ease_in_out_*` | ファミリーの特徴 |
| --- | --- | --- | --- | --- |
| `_sine` | 遅いスタートのサイン加速 | 遅いフィニッシュのサイン減速 | 両端で遅く、中間で速い | 最も柔らかく、オーバーシュートなし |
| `_quad` | 二次加速スタート | 終端への二次減速 | 二次、両端で遅い | 基本的な加速感 |
| `_cubic` | 三次スタート（最初はほとんど動かない） | 三次フィニッシュ | 三次、両端で遅い | 次数が高いほど中間が鋭い |
| `_quart` | 四次スタート | 四次フィニッシュ | 四次、両端で遅い | 上記よりさらに極端 |
| `_quint` | 五次スタート | 五次フィニッシュ | 五次、両端で遅い | 10ファミリー中で最も鈍いスタートの多項式 |
| `_expo` | 指数関数: 最初の90%はほとんど動かない | 指数関数: 一瞬で到着し、その後微調整 | 両端でほぼ静止 | 最も強いコントラスト |
| `_circ` | 円弧イーズイン | 円弧イーズアウト | 円形、両端で遅い | 境界で直角のような独特の感触 |
| `_back` | 引き戻して、オーバーシュート、その後戻る | 目標を超えて、一度リバウンド | 両端で一度ずつ引き戻す | **引き戻し/オーバーシュートあり** |
| `_elastic` | 開始時にバネ伸縮振動（負になり得る） | 終了時にバネ反発振動 | 両端で振動 | 最も顕著な振動、[0,1]を超え得る |
| `_bounce` | 逆バウンス（再生された着地のように） | 着地時に数回跳ねるボール | 両端で跳ねる | 階段状のバウンス |

> 注意: `_back`, `_elastic`, `_bounce` の中間値は `[0, 1]` を超えます。移動アニメーションでは問題ありませんが、`set_opacity` のような厳密に0-1のプロパティの駆動には使用しないでください。

## デコレータとプロトコル（稀に使用、3個）

> これら3つの名前は `manim` トップレベルでは**エクスポートされておらず**、`rate_functions.` プレフィックスが必要です。いずれも RTM には組み込まれていません（汎用フォールバック）。

| 名前 | 種類 | 意味 |
| --- | --- | --- |
| `unit_interval(func)` | デコレータ | `t<0 → 0`、`t>1 → 1` を保証し、区間内でのみ元の関数を呼び出す。すべての「通常進行」レート関数に適用される |
| `zero(func)` | デコレータ | `t` が `[0,1]` 外なら0を返すことを保証。`there_and_back`, `wiggle` が「終了時にリセット」に使用 |
| `RateFunction` | Protocol クラス | 型アノテーション用: `def __call__(self, t: float, *args, **kwargs) -> float` |

実演なし: `unit_interval` / `zero` / `RateFunction` — デコレータは他の関数をラップし、Protocol は型のみであるため、別クリップは元の関数とフレーム単位で同一になります（サンプル1の曲線は既に `unit_interval` 適用後の最終形です）。

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` などのS字形バリアント、および残りの29個の `ease_*` — サンプル1/2とまったく同じ方法で描画されます（同じ `plot` を使用）。形状の違いは上の表にあります。

`running_start` / `not_quite_there` などのリスト外のものは汎用フォールバックを通ります。形状については表を参照してください。

---

関連: [色](01-Colors.md) | [方向と定数](03-Directions-and-Constants.md)