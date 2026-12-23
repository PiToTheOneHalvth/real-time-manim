# 残りのホモトピークラス: Smoothed / Complex / PhaseFlow

マニュアルの「7.3 Homotopy」にある `Homotopy` 以外の3つのクラス: 平滑化された点ごとの再マッピング、複素関数による駆動、変位を蓄積するベクトル場。

3つのクラスはすべてレンダリング可能であることが確認されています（シグネチャはマニュアルからコピー、ソースは `animation/movement.py`）。3つのサンプルにはそれぞれ独自のクリップがあります。`SmoothedVectorizedHomotopy` は通常のコマンドラインレンダリングでは上流のバグの回避策が必要です（サンプルと注意を参照）。

## 引数

### SmoothedVectorizedHomotopy

```python
SmoothedVectorizedHomotopy(homotopy, mobject, run_time=3, apply_function_kwargs=None, **kwargs)
```

`SmoothedVectorizedHomotopy(Homotopy)` を継承しています（**独自の `__init__` はありません**、シグネチャは `Homotopy` から完全に継承されます）。`animation/movement.py` からのものです（docstringなし; ソースから整理）。`Homotopy` と同様に使用しますが、毎フレーム結果に対して `make_smooth()` を呼び出して曲線を滑らかに保ちます（`VMobject` に対してのみ有効で、それ以外の場合は `assert` が失敗します）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `homotopy` | `Callable[[float, float, float, float], tuple]` | — | 古い座標と時間を入力として受け取り、新しい座標を出力します（`Homotopy` と同じ）。**任意の4引数関数を受け付けます** |
| `mobject` | `Mobject` | — | 変形されるオブジェクト。**`VMobject`（ベクトルオブジェクト）である必要があります** |
| `run_time` | `float` | `3` | 持続時間（秒） |
| `apply_function_kwargs` | `dict \| None` | `None` | `Mobject.apply_function` に転送されるパラメータ。修正済み（2026-10-16、テスト `tests/test_gap_transform_motion.py`）: 実際の原因は上流の `VMobject.apply_function` が `about_point` / `about_edge` を宣言しながら親クラスに渡していなかったことで（0.19-0.21 全体で発生）、RTMは埋め込みコピーの1行変更と冪等なランタイムパッチで修正しています（既にインポート済みの外部 manim にも有効）。 |
| `**kwargs` | `Any` | — | `Animation` 共通パラメータ（`rate_func` など） |

> **戻り値**: `Animation`（`play` に渡して再生します）。

#### サンプル: 円を滑らかに押しつぶしてから引き伸ばす

青い円が `squash(x, y, z, t)` によって点ごとにマッピングされます。`t` が進むにつれて x 方向に引き伸ばされ、y 方向に押しつぶされ、輪郭は常に滑らかに保たれます。

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SmoothedHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimウィンドウを "win" という名前のRTMウィンドウにバインド
        title = Text("02b-SmoothedVectorizedHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("SmoothedVectorizedHomotopy(squash, c, run_time=2.9,", font_size=30, color=GREY_B)
        l2 = Text("                            rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        c = Circle(radius=1.0, color=BLUE).set_fill(BLUE, 0.4).shift(DOWN * 1.5)   # 青い円
        win.play(FadeIn(sig, shift=DOWN), FadeIn(c), run_time=0.9)   # ラベルと円をフェードイン

        def squash(x, y, z, t):   # パラメータ "homotopy": xを引き伸ばし、yを押しつぶす
            return (x * (1.0 + 0.9 * t), y * (1.0 - 0.45 * t), z)
        note = Text("resampled every frame: edges slide along the curve -- inherent to the Smoothed class",
                    font_size=22, color=GREY_B).to_edge(DOWN)   #say it up front so it does not look like a bug
        self.add(note)
        win.play(SmoothedVectorizedHomotopy(squash, c, run_time=2.9, rate_func=linear))
        win.play(Wait(1.6))   #hold to view the result

        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `squash(x, y, z, t)` は各点を `(x*(1+0.9t), y*(1-0.45t))` にマッピングします。1.8秒かけて青い円が横方向に1.9倍に引き伸ばされ、同時に高さが半分に押しつぶされます。

`SmoothedVectorizedHomotopy` は毎フレーム結果に対して `make_smooth()` を呼び出すため、伸びている間も輪郭は滑らかな曲線のままで、角が生じることはありません。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-smoothed.mp4" controls width="560"></video>

> 注意: 上流のmanim 0.21の `SmoothedVectorizedHomotopy.interpolate_submobject` は `VMobject` をインポートせずに使用するため、通常のmanimでは最初の補間で `NameError` が発生します。`movement.VMobject = VMobject` を追加すると修正されます（RTMの `compat.py` には既にこの修正が含まれており、サンプルは正常にレンダリングされます）。

### ComplexHomotopy

```python
ComplexHomotopy(complex_homotopy, mobject, **kwargs)
```

`ComplexHomotopy(Homotopy)` を継承し、`animation/movement.py` から来ています。変形を複素関数 `C × [0,1] -> C` で記述します。内部的には `(x, y)` を複素数 `z` として扱い、`complex_homotopy(complex(x, y), t)` を計算し、実部と虚部を取り出します（`z` 座標は変更されません）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `complex_homotopy` | `Callable[[complex, float], complex]` | — | 複素数と時間を入力として受け取り、新しい複素数を出力します。例えば `lambda z, t: z * np.exp(1j * t * PI / 2)`（複素平面での回転）を**受け付けます** |
| `mobject` | `Mobject` | — | 変形されるオブジェクト |
| `**kwargs` | `Any` | — | `Homotopy` の `run_time=3`、`apply_function_kwargs`、および `Animation` 共通パラメータ |

> **戻り値**: `Animation`（`play` に渡して再生します）。

#### サンプル: e^(i*t*PI/2) を掛けると複素平面内でその場で90°回転する

赤い正方形の各点は複素数として扱われ、回転因子を掛けることでその場で90°回転します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexHomotopyDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimウィンドウを "win" という名前のRTMウィンドウにバインド
        title = Text("02b-ComplexHomotopy", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("ComplexHomotopy(lambda z, t: z*e^(i*t*PI/2), sq,", font_size=30, color=GREY_B)
        l2 = Text("                run_time=2.9)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        sq = Square(side_length=1.6, color=RED).set_fill(RED, 0.4).shift(DOWN * 1.5)   # 赤い正方形
        win.play(FadeIn(sig, shift=DOWN), FadeIn(sq), run_time=0.9)   # ラベルと正方形をフェードイン
        win.play(ComplexHomotopy(lambda z, t: z * np.exp(1j * t * np.pi / 2), sq,   # パラメータ "complex_homotopy"（複素平面での回転）
                                 run_time=2.9))
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `lambda z, t: z * np.exp(1j * t * np.pi / 2)` は「`t` とともに偏角が 0 から PI/2 まで増加する絶対値 1 の複素数を掛ける」ことで、幾何学的には各点を原点を中心に反時計回りに90°回転させることに等しいです。

1.8秒かけて赤い正方形はその場で90°回転を完了し、`z` 座標（ページに垂直）は影響を受けません。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-complex.mp4" controls width="560"></video>

### PhaseFlow

```python
PhaseFlow(function, mobject, virtual_time=1, suspend_mobject_updating=False,
          rate_func=linear, **kwargs)
```

`PhaseFlow(Animation)` を継承し、`animation/movement.py` から来ています（docstringなし; ソースから整理）。ベクトル場 `function(point) -> velocity` に沿って**フレームごとに変位を蓄積**します（フレーム毎の変位は `Δ = virtual_time * (rate_func(a2) - rate_func(a1)) * function(p)`）。これにより形状が位相流に沿って移動します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | ベクトル場: 点を入力として受け取り、速度を出力します。例えば `lambda p: np.array([-p[1], p[0], 0])`（原点を中心に回転する場）を**受け付けます** |
| `mobject` | `Mobject` | — | 押されるオブジェクト |
| `virtual_time` | `float` | `1` | 変位の乗数 |
| `suspend_mobject_updating` | `bool` | `False` | アップデータを一時停止するかどうか（アップデータのないシーンでは `True`/`False` は同じに見えます） |
| `rate_func` | `Callable` | `linear` | 進捗関数 |
| `**kwargs` | `Any` | — | `Animation` 共通パラメータ |

> **戻り値**: `Animation`（`play` に渡して再生します）。

#### サンプル: ベクトル場に押されて中心の周りに弧を描くドット

灰色のドットが回転するベクトル場に押され、左下の中心点の周りに弧を描きます。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Circle, Square, Dot,
    BLUE, RED, GREY_B, YELLOW, LEFT, UP, DOWN,
    ComplexHomotopy, FadeIn, PhaseFlow, SmoothedVectorizedHomotopy, Write, linear,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class PhaseFlowDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimウィンドウを "win" という名前のRTMウィンドウにバインド
        title = Text("02b-PhaseFlow", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("PhaseFlow(lambda p: [-p[1]-1.3, p[0], 0], dot,", font_size=30, color=GREY_B)
        l2 = Text("          virtual_time=1.2, run_time=3.2, rate_func=linear)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        dot = Dot(radius=0.13, color=GREY_B).shift(LEFT * 1.9 + DOWN * 1.3)   # ベクトル場に押されるドット
        center = Dot(radius=0.06, color=GREY_B).shift(DOWN * 1.3)   # ベクトル場の回転の中心
        win.play(FadeIn(sig, shift=DOWN), FadeIn(VGroup(dot, center)), run_time=0.9)   # ラベルとドットをフェードイン
        win.play(PhaseFlow(lambda p: np.array([-p[1] - 1.3, p[0], 0.0]), dot,   # パラメータ "function"（ベクトル場）
                           virtual_time=1.2, run_time=3.2, rate_func=linear))   # パラメータ "virtual_time / run_time / rate_func"
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: ベクトル場 `lambda p: [-p[1]-1.3, p[0], 0]` は「点 `(-1.3, 0)` を中心とする反時計回りの回転」場です。`PhaseFlow` は毎フレーム現在の速度で小さなステップを積分し、灰色のドットが押されて下の灰色の中心ドットの周りに弧を描きます。

`virtual_time=1.2` はステップの乗数で（大きいほど速く進みます）、`rate_func=linear` は全体の実行を一定速度に保ちます。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/02b-More-Homotopy-Classes-phaseflow.mp4" controls width="560"></video>

未デモ:

- `SmoothedVectorizedHomotopy` の `apply_function_kwargs` — 修正済みで使用可能（2026-10-16、テスト `tests/test_gap_transform_motion.py`）。既定の `None` では画像が旧バージョンと一致するため、このページには個別のクリップがありません。
- `PhaseFlow` の `suspend_mobject_updating` — 動画なし: アップデータのないシーンでは `True`/`False` を渡してもまったく同じに見えます（`PhaseFlow` には `apply_function_kwargs` パラメータ自体がありません。その `**kwargs` 行を参照）。

---

関連: [パスに沿ったアニメーションとホモトピー](02-パスに沿った移動とホモトピー-MoveAlongPath-Homotopy.md) · [回転アニメーション](01-回転アニメーション-Rotate-と-Rotating.md)
