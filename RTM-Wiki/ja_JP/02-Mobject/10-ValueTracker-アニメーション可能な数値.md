# ValueTracker: アニメーション可能な数値

`ValueTracker` は、頂点座標に値をエンコードする**不可視**の「数値コンテナ」であり、`.animate` でアニメーションでき、updater から読み取ることができます。

変化するパラメータをアニメーションに組み込むための中核となる存在です。

## 引数

### ValueTracker コンストラクタ

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `value` | `float` | `0` | 初期値 |
| `**kwargs` | `Any` | — | `Mobject.__init__` に渡されます |

> **戻り値**: 新しい `ValueTracker` インスタンス。
>
> **使用上の注意**: updater で駆動するには **`self.add(tracker)` が必須**です（そうしないとシーンが進みません）。再生中に値を変更するには `win.play(tracker.animate.set_value(...))` を使います。`tracker += 1.5` のように即座に変更することもできます（アニメーションなし）。それ自体は何も表示しません。数値を描画するには `DecimalNumber` ＋ updater、または `always_redraw` を使います。

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `value` | `float` | — | ターゲット値（`set_value` のみ） |
| `d_value` | `float` | — | 増分。負でも可（`increment_value` のみ） |

> **戻り値**: `get_value` は `float` を返します。他の2つはオブジェクト自身を返し、チェーン可能です。現在値の読み取り / 設定 / 加算を行います。

#### サンプル: 値の設定、算術、そして `+=` の落とし穴

画面上部の表示が tracker の値をリアルタイムで示します。0→5 をアニメーション、-2 をアニメーション、`+= 2` で即座に変更。その後、各種の算術結果が表示されます（すべて**新しいオブジェクト**です）。

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # self という名前の manim シーンを win という名前の RTM ウィンドウにバインド
        tracker = ValueTracker(0.0)   # 初期値 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # 毎フレーム値を読み取って表示
        self.add(lbl, tracker)   # 駆動されるために tracker をシーンに追加する必要がある
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # 値の変化をアニメーション: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # 増分のアニメーション: -2
        tracker += 2.0   # その場で即座に値を変更 (+= のインプレース版)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   # * → 新しいオブジェクト。元は不変
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   # 各算術演算子 → 新しい ValueTracker
        print("bool(tracker) =", bool(tracker))   # bool は bool(get_value()) と等価
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 読み出しラベルは毎フレーム `get_value()` を呼び出して現在値を表示するため、2つのアニメーション（0→5、次に -2）がスクロールする数値として現れます。その後 `tracker += 2.0` が**その場で**即座に値を変更し、数値が 3.0 から 5.0 へ1フレーム内でジャンプします。コンソール出力は算術を検証します: `tracker * 3`、`tracker - 1`、`/ // % **` はすべて**新しい** `ValueTracker` を返し（元は 5.0 のまま）、`bool(tracker)` は `bool(get_value())` と等価です。

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> 注意: `tracker += 1.5` と `tracker = tracker + 1.5` は全く異なる意味を持ちます。前者は元のオブジェクトを**その場で**変更し（アタッチされた updater は同じ参照を使い続ける）、後者は新しいオブジェクトに置き換えます。古い参照は古い値を読み続けるため、「数値が動かない」事故の最も一般的な原因です。
>
> 最も一般的なイディオムは、時間ベースの updater 内での `tracker += dt` です。

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | 開始 / 終了状態（通常は一時的な `ValueTracker`） |
| `alpha` | `float` | — | 0 = 開始、1 = 終了 |
| `path_func` | callable | `straight_path()` | 補間パス |

> **戻り値**: オブジェクト自身。`Mobject.interpolate` をオーバーライドし、**ポイント配列**のみを補間します（`ValueTracker` には色の概念がありません）。

#### サンプル: 補間状態を即座に取得

4 にアニメーションした後、`interpolate(ValueTracker(0), ValueTracker(2), 0.5)` が即座に値を 1.0（0 と 2 の中点）に設定し、表示が1フレームでジャンプします。

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # self という名前の manim シーンを win という名前の RTM ウィンドウにバインド
        tracker = ValueTracker(0.0)   # 数値トラッカー
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # 毎フレーム値を読み取って表示
        self.add(lbl, tracker)   # シーンに追加
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # まず 4.0 にアニメーション
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # 0 と 2 の 0.5 での補間を直接取得（即座に）
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず、読み出しがアニメーションとともに 0 から 4.0 までスクロールします。

その後、`interpolate` は2つの一時的な `ValueTracker`（0 と 2）を使って `alpha=0.5` の中点を計算し、このオブジェクトの値を**即座に** 1.0 に設定します。数値は1フレーム内で 4.0 から 1.0 へジャンプします。

これは `Transform` が2つの `ValueTracker` を変換する際に内部的に行っていることそのものです。手動で呼び出すのは「中間値を直接設定したい」場合に適しています。

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> 注意: `interpolate` は即時関数です。連続的な遷移のためには `animate` を `Transform` に渡してください。
>
> 2つの一時オブジェクト `ValueTracker(0)` / `ValueTracker(2)` は作成後に破棄され、そのポイント配列のみが使用されます。

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | 初期複素数値 |

> **戻り値**: 新しい `ComplexValueTracker`。**複素**パラメータを追跡し、値を内部的に `[実部, 虚部, 0]` として格納するため、`dot.move_to(ct.points)` で幾何学的位置として使用できます。`get_value -> complex` と `set_value(value) -> Self` をオーバーライドします。
>
> 継承された算術演算子は 0.21 では**使用不可と確認済み**です（`tracker * 1j` / `tracker + 1` はどちらも `TypeError: float argument must be a string or a real number, not 'complex'` を発生）。これは両エンジンで上流の挙動と一致します。

#### サンプル: 複素数を座標として使う

`ComplexValueTracker(-2 + 1j)` から始め、青いドットが updater で `ct.points` を直接追従します。`animate.set_value(3 + 2j)` でドットが (-2, 1) から (3, 2) へ滑らかに移動します。

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # self という名前の manim シーンを win という名前の RTM ウィンドウにバインド
        ct = ComplexValueTracker(-2 + 1j)   # 複素トラッカー: 値は内部的に [実部, 虚部, 0] として格納
        cdot = Dot(color=BLUE, radius=0.12)   # 青いドット
        cdot.add_updater(lambda x: x.move_to(ct.points))   # ドットが内部座標を直接追従
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # 追従を停止
        print("ct.get_value() =", ct.get_value())   #3+2j
        #実演不可: ct * 1j / ct + 1 などの算術
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `ComplexValueTracker(-2 + 1j)` は値をポイント座標として `[実部, 虚部, 0]` に格納し、青いドットの updater が直接 `move_to(ct.points)` を呼び出します。複素数が文字通り画面座標です。

`ct.animate.set_value(3 + 2j)` は実部を -2 から 3 へ、虚部を 1 から 2 へ 1.7 秒かけて変化させ、青いドットは直線に沿って右上へ滑らかに飛びます。値の変更が終わると追従を停止し、`ct.get_value()`（`3+2j`）を出力します。

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> 実演不可: `ComplexValueTracker` の算術 `ct * 1j` / `ct + 1` / `ct * 2` — **上流の挙動**: `TypeError: float argument must be a string or a real number, not 'complex'`（実数ポイント座標に格納された複素スカラーは float として読み戻されます）。
>
> `set_value` / `get_value` / `.animate` はすべて正常に動作し、このページの他のすべてのパラメータはレンダリング済みです。複素算術が必要な場合は、`get_value` を取得して自分で計算し、`set_value` で設定し直してください。

---

関連: [Updaters](08-Updaters-Mobject-のメソッド.md) | [アップデータユーティリティ（モジュールレベル）](08b-アップデータユーティリティ-モジュールレベル.md)
