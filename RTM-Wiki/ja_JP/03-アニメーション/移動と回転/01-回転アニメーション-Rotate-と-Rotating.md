# 回転アニメーション: Rotate と Rotating

マニュアルの「7.1 Rotation」には2つのクラスがあります。`Rotate` はオブジェクトを `angle` だけ**一発で**回転させます（明示的なピボットまたは非z軸が指定された場合、RTMネイティブ版はフレームごとの実際の回転をベイクします）。`Rotating` は「実際にフレームごとに回転する」連続的な回転です。

両クラスともレンダリング可能であることが確認されており（`Rotate`/`Rotating` はRTMネイティブ実装を経由します）、3つのサンプルそれぞれに専用のクリップがあります。

## 引数

### Rotate

```python
Rotate(mobject, angle=PI, axis=OUT, about_point=None, about_edge=None, **kwargs)
```

`Rotate(Animation)` を継承します（RTMネイティブ実装、`real_time_manim/animations/rotate.py`; **`Transform` サブクラスではありません**）。オブジェクトを `angle` ラジアンだけ**一発で**回転させます（既定値 `PI`）。

RTMは**フレームごとのベイキング**を使用します。明示的な `about_point`/`about_edge`（または非z軸）が指定された場合、各フレームで点集合の実際の回転 / ピボットを中心とする軌道が適用され、最終状態はCEと点単位で一致します。オブジェクト自身の中心を中心に軸がzに平行な場合のみ、レンダラのスカラー描画チャネルにフォールバックします（最も低コスト）。

`about_point` が指定されない場合、オブジェクトの中心が使用されます。`about_edge` を使用すると、バウンディングボックスの辺を回転中心として機能させることができます（例: `about_edge=UP`）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 回転されるオブジェクト |
| `angle` | `float` | `PI` | 回転角（ラジアン）。`PI`、`2*PI/3`、`90 * DEGREES` などのラジアン値**を受け付けます** |
| `axis` | `Vector3DLike` | `OUT` | 回転軸（2Dではz軸）。配線済み（2026-10-16完了、テスト `tests/test_gap_transform_motion.py`）: 軸が±zに平行な場合はスカラー描画チャネルを使用し、軸の符号に応じて角度を反転します（`axis=IN` は逆方向に回転し、以前は全く効果がありませんでした）。その他の軸ではフレームごとの3Dロドリゲス回転を行います（2Dシーンでは遠近圧縮として現れ、3Dシーンでは完全な回転として現れます）。**使用上の注意**: `axis` は本質的に3Dパラメータであるため、2Dで変更しても通常は目に見える効果がありません（zに平行な場合はミラー/反転と同等です） |
| `about_point` | `Point3DLike \| None` | `None` | 回転中心。`None` の場合 `mobject.get_center()` を使用します。座標点**を受け付けます** |
| `about_edge` | `Vector3DLike \| None` | `None` | `about_point` が `None` の場合、バウンディングボックスの辺が中心の代わりになります（例: `UP`）。配線済み（2026-10-16完了）: 優先順位は `about_point` > `about_edge`（`get_critical_point(about_edge)` を取得）> どちらも指定されない場合は既定の自身の中心が維持されます |
| `**kwargs` | `Any` | — | `Animation` 共通パラメータ（`run_time`、`rate_func`…）。RTMネイティブの `Rotate` は `Transform` サブクラスではないため、`Rotate` では `path_arc`/`path_func` の2つのキーワード引数は依然として無視されます。円弧パスには `Transform` を経由する必要があります（[Transform Core](../変換/01-Transform-Core-A-を-B-に変える.md) 参照） |

> **戻り値**: `Animation`（`play` に渡して再生します）

#### サンプル: オレンジ色の固定点を中心に120°回転

オレンジ色の点が回転中心です。青い正方形がその周りを120°回転します。`rate_func=smooth` によりイージングイン/アウトします。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-Rotate", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("Rotate(sq, angle=2*PI/3, about_point=PIVOT,", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        pivot = Dot(point=ORIGIN + DOWN * 1.4, radius=0.09, color=ORANGE)   # 回転中心
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).move_to(pivot.get_center() + RIGHT * 2.6)   # 青い正方形
        win.play(FadeIn(sig), FadeIn(VGroup(pivot, sq)), run_time=0.9)   # ラベルと図形をフェードイン
        win.play(Rotate(sq, angle=2 * PI / 3, about_point=pivot.get_center(),   # 引数「angle / about_point」
                        run_time=2.5, rate_func=smooth))                        # 引数「run_time / rate_func」
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 明示的な `about_point` が指定された場合、RTMネイティブの `Rotate` は**フレームごとに実際の回転をベイク**します。青い正方形の各点がオレンジ色の点を中心に120°回転します。`about_point` が指定されない場合のみ、オブジェクト自身の中心を中心とする回転にフォールバックします。

120°の回転には1.6秒かかり、`rate_func=smooth` によりイージングイン/アウトします。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotate.mp4" controls width="560"></video>

> 注意:
>
> - `Rotate` は**補間された最終状態**まで回転します。しかし、RTMネイティブ版では明示的な `about_point`/`about_edge` が指定された場合（サンプルのように）、**フレームごとに実際の回転/軌道をベイク**し、最終状態はCEと点単位で一致します。自身の中心を中心に軸がzに平行な場合のみ、レンダラのスカラーチャネルを使用します。
> - `axis`/`about_edge` はRTM側で既に配線されています（パラメータ表に記載、テスト `tests/test_gap_transform_motion.py`）。2Dでは、`axis` は±zに平行な場合のみ目に見える効果があります（`axis=IN` は逆回転）。「実際に毎フレーム回転する」連続的な回転については、以下の2つの `Rotating` サンプルを参照してください。

### Rotating

```python
Rotating(mobject, angle=TAU, axis=None, about_point=None, about_edge=None,
         run_time=5, rate_func=linear, **kwargs)
```

`Rotating(Animation)` を継承します（`Rotate` のサブクラスでも、`Transform` のサブクラスでも**ありません**）。`real_time_manim/animations/rotating.py` から。これは**連続回転**アニメーションです。各フレームでオブジェクトを開始状態にリセットし、`rate_func(alpha)*angle` だけ回転させます（明示的な `about_point`/`about_edge` または非z軸の場合、フレームごとに実際の3D / ピボット中心の回転をベイクします）。

したがって、これは「実際に回転」し、補間による歪みがありません。既定では5秒で一定速度で1周し、歯車、時計の針、3Dオブジェクトに適しています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 回転されるオブジェクト |
| `angle` | `float` | `TAU` | 合計回転角（ラジアン）。`TAU`、`180 * DEGREES`、`PI` など**を受け付けます** |
| `axis` | `Vector3DLike \| None` | **`None`** | RTMネイティブシグネチャの既定値は **`None`** です（意味的には `OUT` と同等: `_is_3d_axis()` は `None` を非3D軸として扱い、`interpolate` は `OUT` として処理します）。**ManimCEシグネチャの既定値は `OUT` と表記されています** — 両者の動作は同じで、既定値の表記が異なるだけです。`OUT`（順回転）と `IN`（2Dフレームでの逆回転）**を受け付けます** |
| `about_point` | `Point3DLike \| None` | `None` | 回転中心。`None` の場合オブジェクトの中心を使用します。明示的な値を渡すと、フレームごとに実際の軌道をベイクします |
| `about_edge` | `Vector3DLike \| None` | `None` | `about_point` が `None` の場合、バウンディングボックスの辺がピボットとして機能します（例: `UP` = 上辺を蝶番として） |
| `run_time` | `float` | `5` | 合計時間（秒） |
| `rate_func` | `Callable` | `linear` | 進行関数。`linear`（一定速度）、`rush_into`、`smooth` など**を受け付けます** |
| `**kwargs` | `Any` | — | `Animation` 共通パラメータ。`Transform` サブクラスではないため、`path_arc`/`path_func` は無視され、何もしません |

> **戻り値**: `Animation`（`play` に渡して再生します）

#### サンプル: axis=IN が2Dフレームでの回転方向を反転

金色の矢印が `Rotating` で連続的に180°回転し、`axis=IN` により2Dフレームでの回転方向が反転します。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingAxisDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-RotatingAxis", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("Rotating(arrow, angle=180*DEGREES, axis=IN,", font_size=30, color=GREY_B)
        l2 = Text("          run_time=2.3, rate_func=linear)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        arrow = Arrow(ORIGIN, RIGHT * 2.0, buff=0, color=GOLD).shift(DOWN * 1.6)   # 金色の矢印
        win.play(FadeIn(sig, shift=DOWN), FadeIn(arrow), run_time=0.9)   # ラベルと矢印をフェードイン
        win.play(Rotating(arrow, angle=180 * DEGREES, axis=IN,   # 引数「angle / axis=IN」（2Dフレームでの逆回転）
                          run_time=2.3, rate_func=linear))       # 引数「run_time / rate_func」
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `Rotating` は各フレームでオブジェクトを開始状態にリセットし、`rate_func(alpha)*angle` だけ回転させるため、「実際に回転」し、補間による歪みがありません。`linear` は一定速度です。同じ `angle=180*DEGREES` で、`axis` を既定の `OUT` から `IN` に切り替えると、2Dフレームでの回転方向が反転します。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_axis.mp4" controls width="560"></video>

#### サンプル: about_edge が上辺を蝶番として90°回転

ティール色の三角形が上辺を蝶番として90°回転します。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Arrow, Dot, Triangle,
    BLUE, GOLD, GREY_B, TEAL, ORANGE, YELLOW,
    UP, DOWN, RIGHT, ORIGIN, PI, IN, DEGREES,
    FadeIn, Write, linear, rush_into, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Rotate, Rotating, Wait

class RotatingEdgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-RotatingEdge", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("Rotating(tri, angle=90*DEGREES, about_edge=UP,", font_size=30, color=GREY_B)
        l2 = Text("           run_time=2.5, rate_func=rush_into)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        tri = Triangle(color=TEAL).scale(1.1).set_fill(TEAL, 0.5).shift(DOWN * 2.0)   # ティール色の三角形
        win.play(FadeIn(sig, shift=DOWN), FadeIn(tri), run_time=0.9)   # ラベルと三角形をフェードイン
        win.play(Rotating(tri, angle=90 * DEGREES, about_edge=UP,   # 引数「about_edge=UP」（上辺を蝶番として）
                          run_time=2.5, rate_func=rush_into))       # 引数「run_time / rate_func」
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `about_edge=UP` が指定され、`about_point` が指定されない場合、バウンディングボックスの上辺がピボットとして使用されます。三角形は上辺に掛けられた蝶番のように回転します。`rate_func=rush_into` は最初は遅く、後で速くなり、きびきびと終了します。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/01-Rotation-rotating_edge.mp4" controls width="560"></video>

未デモ: `Rotate` の `axis` / `about_edge` — 配線済み（2026-10-16完了、テスト `tests/test_gap_transform_motion.py` が `axis=IN` の逆回転、`about_edge` のピボット優先順位、非zの3Dロドリゲス経路をカバーしています）ですが、このページにはまだ専用クリップがありません。`Rotating` の同名パラメータは上記の2つのサンプルで示されています。

---

関連: [パスに沿ってとホモトピー](02-パスに沿った移動とホモトピー-MoveAlongPath-Homotopy.md) · [Wait、速度、スピード](../待機とレート/01-待機-レート-速度-Wait-ChangeSpeed-Animation.md) · [拡大縮小、回転、伸縮（Mobjectメソッド）](../../02-Mobject/04-拡大縮小-回転-伸縮.md)
