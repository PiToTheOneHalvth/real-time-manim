# アニメーションのライフサイクルと共通コンストラクタ引数

すべてのアニメーションクラス（`Create`/`FadeIn`/…）は `Animation` の4段階ライフサイクルを継承し、共通のコンストラクタ引数一式を共有します。RTMの `win.play(...)` はこれらのキーワード引数を受け付けます。この2つを理解すれば、多くの「なぜ」が自ずと解けます。

## 引数

### `Animation`（アニメーション基底クラス: ライフサイクル + 共通コンストラクタ引数）

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

すべてのアニメーションオブジェクトは1回の `win.play(...)` 内で4つの段階を経ます。**これらをオーバーライドする必要はありません**が、理解することで多くの「なぜ」が説明できます。

| 段階 | タイミング | 動作内容 |
| --- | --- | --- |
| `begin()` | 再生前の一度きりの初期化 | `starting_mobject = mobject.copy()` を保存し、ターゲットを構築し、必要に応じてアップデータを一時停止します（`suspend_mobject_updating=True` の場合） |
| `interpolate(alpha)` | フレームごとに1回、`alpha` 0 → 1 | 実際の補間。`rate_func` と `lag_ratio` の両方がここで作用します（`get_sub_alpha()` が各サブモブジェクト自身の進行度を計算します） |
| `finish()` | 再生終了時 | `interpolate(1)` を強制し、アップデータを復元します |
| `_setup_scene()` / `clean_up_from_scene(scene)` | 開始前 / 終了後 | 開始前に**introducer**のモブジェクトをシーンに追加し、終了後に**remover**のモブジェクトをシーンから削除します |

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | アニメーション対象のオブジェクト。**渡せるもの**: 任意の `Mobject`。`None` の場合、空の `Mobject` が使用されます（通常、`Wait`/`Add` 以外では何かを渡します） |
| `run_time` | `float` | `1.0` | アニメーションの合計時間（秒）。**渡せるもの**: 任意の正の数。**RTM独自のクラスは構築時に検証しません**（値はそのまま格納され、負の値や0でもエラーになりません）。**ManimCE版**では構築時に `ValueError("The run_time of Animation cannot be negative...")` を発生させます（`0` はエラーになりません）。RTMのフォールバックは `win.play` 内にあります: **合計 `run_time <= 0` の再生全体**に対して `ValueError` を発生させます（`window/play.py:_validate_play_run_time`、CEの `Scene.validate_run_time` に相当）。また、1フレームより小さい正の値は警告付きで1フレームに切り上げられます |
| `lag_ratio` | `float` | `0.0` | サブモブジェクトのラグ比: サブモブジェクト `i` の進行度 = `rate_func` を `alpha*full_length - i*lag_ratio` に適用した値。ここで `full_length = (n-1)*lag_ratio + 1`。合計時間は変えず、`n` 個のサブモブジェクト間でのみ時間配分を変えます |
| `rate_func` | `Callable` | `smooth` | レート関数。「進行度 ↔ 時間」の対応を決定します。**渡せるもの**: `linear`、`smooth`、`there_and_back`、`rush_into`、`rush_from`、`double_smooth`、`exponential_decay` など（[レート関数](../../08-Utilities/02-Rate-Functions.md) を参照） |
| `reverse_rate_function` | `bool` | `False` | `True` にするとレート関数を逆転します（「巻き戻し」の感覚）。**非推奨**: `remover`/`introducer` として使う場合、これら2つのフラグは変更されません |
| `name` | `str \| None` | `None` | レンダリングログに表示される名前。既定では `<クラス名>(<Mobject名>)`。**変更は非推奨**: ログにのみ影響し、画像は変わりません |
| `remover` | `bool` | `False` | `True` にすると、再生終了時にモブジェクトをシーンから削除します |
| `introducer` | `bool` | `False` | `True` にすると、再生前にモブジェクトをシーンに追加します |
| `suspend_mobject_updating` | `bool` | `True` | アニメーション中にモブジェクト自身のアップデータを一時停止します（アップデータが補間を上書きしないようにするため）。**変更は非推奨**: アップデータを持たないモブジェクトでは、どちらの値でも画像は同一になります |
| `use_override` | `bool` | `True` | モブジェクトの型が `override_animation` でこのアニメーションクラスをオーバーライドしている場合、そのオーバーライド版を使用するかどうか。オーバーライドの仕組みは配線済みです（`Animation.__new__` がオーバーライドレジストリを参照し、`animation_override_for` は名前空間をまたいだ同名フォールバックをサポートし、`False` の場合は元のアニメーションクラスを維持します）。**変更は非推奨**: 日常的には不要です |

> **戻り値**: `Animation` インスタンス。そのまま `win.play(...)` に渡します。

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | 一括で上書きする既定値（例: `run_time=2, rate_func=linear`）。**渡せるもの**: 上の表にある任意のコンストラクタ引数。グローバルに適用され、ライブラリコード内での変更は**非推奨**です。引数なしで `set_default()` を呼ぶと元の既定値に戻ります |

> **戻り値**: なし（そのアニメーションクラスのコンストラクタ既定値をその場で変更します）。

### `set_rate_func`（チェーンメソッド）

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | 新しいレート関数（例: `linear`）。`self` を返すので、チェーンを続行できます |

> **戻り値**: `self`（`rate_func` をその場で変更し、自身を返します）。`set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy` などのチェーンメソッドはすべて RTM 独自の `Animation` に実装されています（テスト `tests/test_gap_wait_timeline.py`）。

#### サンプル: アニメーション共通コンストラクタ引数を一つずつ

コンストラクタ引数を一つずつ明示的に渡します: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`、さらに `set_default` による一括既定値と `set_rate_func` チェーンメソッドも。

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— signature on screen: the constructor parameters all animations share ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=0.5)

        # —— Step 1: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=1.4, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(Create(sq, run_time=1.4, rate_func=linear))    # params run_time / rate_func

        # —— Step 2: lag_ratio: Write staggered by glyph ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=1.6)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(Write(txt, lag_ratio=0.5, run_time=1.6))       # param lag_ratio (glyphs written one by one)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.3)

        # —— Step 3: introducer / remover: the two lifecycle hooks for entering/leaving the scene ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=0.9))   # param introducer
        win.play(Wait(0.3))
        win.play(FadeOut(sq2, remover=True, run_time=0.9))               # param remover

        # —— Step 4: reverse_rate_function: rewind ——
        win.play(FadeOut(l3), run_time=0.3)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=1.2, rate_func=linear))        # param reverse_rate_function (rewinds from PI/2 back to 0)
        win.play(FadeOut(l4), run_time=0.3)

        # —— Step 5: set_default bulk defaults + set_rate_func chained method ——
        l5 = Text("Rotate.set_default(run_time=1.2, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 1.2s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.4)
        Rotate.set_default(run_time=1.2, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # params run_time=1.2 / rate_func=linear (from the defaults)
        Rotate.set_default()                                    # called with no arguments to restore the defaults
        rot = Rotate(ci, -PI / 2, run_time=0.8)
        rot.set_rate_func(linear)                               # method set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 最初にタイトルと `Animation(...)` のシグネチャ全体を書き出し、その後5つのステップで示します。

- ① `Create(sq, run_time=1.4, rate_func=linear)` — デフォルトでない時間と一定速度。
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — グリフごとに段差がつき、文字が1文字ずつ書き出されます。
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — シーンへの登場と退場の2つのフックを巡ります。
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — 終了点から逆回転で戻ります。
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` により、後の `Rotate(ci, PI/2)` が引数なしで1.2秒の線形動作になります。最後に `set_default()` で既定値を復元し、`set_rate_func(linear)` で手動でレート関数を変更して比較します。

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> 注意:
>
> - `FadeOut` は内部的に `remover=True` を固定しています（渡してもしなくても違いはありません）。
> - `FadeIn` の `introducer` はRTMでは**固定されていません**: 既定は `False` で、明示的な `introducer=True` が受け付けられます。「任意のアニメーションでの introducer/remover」を示すには、`Create` やカスタムアニメーションに渡す方が確実です。
> - `set_default` はクラスレベルのグローバルスイッチです。使用後は必ず復元してください。

未デモの項目:

- `name` — repr/レンダリングログにのみ影響し、画像は変わりません。
- `suspend_mobject_updating` — 映像なし: アップデータを持たないモブジェクトでは True/False で画像は同一になります。
- `use_override` — オーバーライドの仕組みは配線されていますが（`override_animation` レジストリ + 名前空間をまたぐ `animation_override_for` の同名フォールバック、`use_override=False` は元のクラスを維持）、未デモです。カスタム Mobject サブクラスが必要で、目に見える引数の違いがありません。
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — 実装されていますが（テスト `tests/test_gap_wait_timeline.py`）、未デモです。純粋な属性アクセスで、画像に違いがありません。

---

関連: [play と wait の引数](02-play-and-wait-Parameters.md) · [.animate 構文](03-animate-Syntax.md) · [フェードファミリー](../Fades/01-The-Fade-Family.md)