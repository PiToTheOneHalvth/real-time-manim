# フェードアウト / フェードイン変換

「物を入れ替える」変換で、元のオブジェクトがフェードアウトし、ターゲットがフェードインする——形状が大きく異なり、`Transform`だとぐちゃぐちゃになりそうな場合に適しています。このページでは、**2つのアニメーション自体**を互いに補間する`TransformAnimations`も扱います。

## 引数

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**ソースがフェードアウトしながらターゲットがフェードインし**、ターゲットはソースのサイズにストレッチ/スケールされてから復元されます。終了時にはソースが元の形状に戻って削除され、ターゲットがシーンに追加されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | ソース（終了時に復元されシーンから削除される） |
| `target_mobject` | `Mobject` | — (必須) | ターゲット（終了時にシーンに追加される） |
| `stretch` | `bool` | `True` | ターゲットをソースのサイズにストレッチするかどうか |
| `dim_to_match` | `int` | `1` | `stretch=False`のときに使用：`0/1/2`はそれぞれx/y/z方向の長さを一致させる |
| `**kwargs` | … | — | 共通の`Transform`/`Animation`パラメータ |

> **戻り値**: `FadeTransform`インスタンス（`FadeTransform(Transform)`のサブクラス）。

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

`FadeTransform`と同様ですが、**サブオブジェクトごとにクロスフェード**します（両側のサブオブジェクトが1対1でペアリングされます）。全体を置き換えるのではなく、「全体的な構造はそのままで、各ピースだけが入れ替わる」場合に使います。構築時にまず`align_submobjects`を呼び出して、両側の個数を揃えます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | ソース（終了時に復元されシーンから削除される） |
| `target_mobject` | `Mobject` | — (必須) | ターゲット（終了時にシーンに追加される） |
| `stretch` | `bool` | `True` | ターゲットをソースのサイズにストレッチするかどうか |
| `dim_to_match` | `int` | `1` | `stretch=False`のときに使用：`0/1/2`はそれぞれx/y/z方向の長さを一致させる |
| `**kwargs` | … | — | 共通の`Transform`/`Animation`パラメータ |

> **戻り値**: `FadeTransformPieces`インスタンス。**2026-10-16以降、コンストラクタは`run_time=`をサポート**します（`AnimationGroup`に`run_time=` / `group=`引数が追加されたため）。したがって`run_time` / `rate_func`は**コンストラクタ**でも**playレベル**でも指定できます。このページのサンプルではplayレベルの形式を維持しています（レンダリングされたクリップはこのバージョンと一致します）。コード内のコメントにその履歴が記録されています。

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

**2つのアニメーション自体**を互いに補間します（`start_anim`と`end_anim`を同時に実行し、それぞれのmobjectの点集合を互いに変換します）。ソースは`TODO, this may be deprecated`とマークされています。アニメーション間の遷移が必要な場合は、通常`AnimationGroup` + `lag_ratio`または`Succession`に切り替えます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (必須) | 開始アニメーション |
| `end_anim` | `Animation` | — (必須) | 終了アニメーション |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | 進行を中間に圧縮するレートカーブ |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | 省略時は2つのアニメーションの長い方の長さを採用 |
| `**kwargs` | … | — | 共通の`Transform`/`Animation`パラメータ |

> **戻り値**: `TransformAnimations`インスタンス（`TransformAnimations(Transform)`のサブクラス）。

## 例

#### サンプル: FadeTransform / FadeTransformPieces / TransformAnimations

ページ固有のサンプル (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- 2つの`FadeTransform`の組み合わせ：`stretch=True`のデフォルトと、`stretch=False + dim_to_match=0`でx方向の長さのみ一致させるケース。
- `FadeTransformPieces`はサブオブジェクトをピースごとにペアリングします（サンプルでは`run_time` / `rate_func`をplayレベルで渡しています——2026-10-16以降はコンストラクタの`run_time=`もサポートされるため、2つの形式は同等です）。
- `TransformAnimations`は2つのネイティブなサブアニメーション`MCreate` / `MFadeOut`を互いに補間します（`rate_func=squish_rate_func(smooth)`、`run_time=1.5`）。

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimationsはネイティブなManimCEアニメーションである（RTMは書き換えておらず、RTMと共にエクスポートされる）；
# また、ネイティブなサブアニメーションが必要である（set_run_time / starting_mobjectを呼び出すため）、サブアニメーションもネイティブの別名でインポートする
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # パラメータ w / h / hidden
        win.scene = self                          # パラメータ win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. FadeTransform: ソースがフェードアウトしながらターゲットがフェードインする（ソースのサイズにストレッチされる） ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # まずソースオブジェクトをシーンに追加する
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # パラメータ stretch / dim_to_match ✓
                          run_time=1.2),                               # パラメータ run_time ✓
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=0.5)

        # --- 2. FadeTransform: dim_to_matchはstretch=Falseの場合のみ有効（0 = x方向の長さを一致させる） ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # パラメータ stretch=False / dim_to_match=0 ✓
                          run_time=1.2),
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=0.5)

        # --- 3. FadeTransformPieces: サブオブジェクトが1つずつペアになってクロスフェードする ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        # 注意: サンプルは古い形式を維持している - RTMのFadeTransformPiecesはAnimationGroupであり、
        #     したがってrun_time / rate_funcはplayレベルで指定する（2026-10-16以降はコンストラクタでもrun_timeを取れる；両方動作する）。
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # パラメータ stretch / dim_to_match ✓
                 run_time=1.5,                                                    # パラメータ run_time ✓（プレイレベル）
                 rate_func=smooth)                                               # パラメータ rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=0.5)

        # --- 4. TransformAnimations: 2つのアニメーション自体が互いに補間される ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=1.5,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.6)
        win.play(                                   # 2つのアニメーション自体が互いに補間される
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # パラメータ start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # パラメータ rate_func ✓（非デフォルト）
                                run_time=1.5),                      # パラメータ run_time ✓（非デフォルト）
            run_time=1.5,
        )

        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(title, lab4)), run_time=0.6)
        win.close()                                 # パラメータ win.close()
```

このコードの動作: 4つのセグメント。

- (1) 青い長方形が緑の円にクロスフェードする——ソースのフェードアウトとターゲットのフェードインが同時に起こり、ターゲットは最初にソースのサイズにストレッチされ、その後元に戻る（`stretch=True`）。
- (2) `stretch=False + dim_to_match=0`へ切り替えると、ターゲットの三角形はx方向の長さのみ一致し、自身の高さの比率を保つ。
- (3) `FadeTransformPieces`は「正方形 + 円」を「円 + 三角形」にピースごとに入れ替える——各サブオブジェクトが個別にペアになってクロスフェードされ、グループ全体を置き換えるのではない（`run_time` / `rate_func`は`play`レベルで指定、サンプルのコメントを参照）。
- (4) `TransformAnimations`は`Create`と`FadeOut`のアニメーション自体を互いに補間する：正方形が描画されながらフェードアウトし、`squish_rate_func`によって進行が中間に圧縮される。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> 注意: `FadeTransform` / `FadeTransformPieces`は`real_time_manim.vulkan_bind`からインポートされます（RTM独自の実装。テストではクロスフェードが正常に動作します）。
>
> `TransformAnimations`はネイティブなManimCEアニメーションです（RTMは書き換えておらず、`real_time_manim`と共にエクスポートされます）。そのサブアニメーションにはネイティブ版を使用する必要があります（`set_run_time` / `starting_mobject`が必要なため）。サンプルでは`MCreate` / `MFadeOut`を別名でインポートしています。

関連: [Core Transform](01-Transform-Core.md) · [Swapping / copy transforms](04-Swapping-and-Copy-Transforms.md) · [In-place style: ShrinkToCenter / FadeToColor](03b-Shrink-and-Recolor.md)