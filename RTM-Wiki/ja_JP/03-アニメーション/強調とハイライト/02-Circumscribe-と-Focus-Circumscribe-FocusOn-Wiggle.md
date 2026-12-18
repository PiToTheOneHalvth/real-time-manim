# Circumscribe と Focus (Circumscribe, FocusOn, Wiggle)

3 つの注目アニメーション: オブジェクトの周りに一時的なフレームを描くもの、焦点へと縮むグロー、そしてオブジェクトの素早い「振り」です。

## 引数

### `Circumscribe`

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**オブジェクトの周りに一時的なフレームを描き、その後消去します**。**`shape` はインスタンスではなくクラスを受け取ることに注意してください**。

2 つのバージョンでは `shape` の検証方法が異なります。

- **CE 版**は `Rectangle` / `Circle` のみを受け付け、それ以外では `ValueError("shape should be either Rectangle or Circle.")` を発生させます。
- **RTM 独自版では発生しません**: `shape is Rectangle` は `SurroundingRectangle` を通り、**それ以外はすべて `Circle` として扱われます** (`Dot` などを渡すと黙って円が描かれます)。

**継承**: `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (RTM 独自のチェーンは CE と同型です)。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 円で囲まれるオブジェクト |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | フレーム形状の**クラス** (`Rectangle` または `Circle`) |
| `fade_in` | `bool` | `False` | フレームがフェードインする (描画方向が反転する) |
| `fade_out` | `bool` | `False` | フレームがフェードアウトする |
| `time_width` | `float` | `0.3` (番兵の既定値) | 現在は配線済み (2026-10-16、テスト `tests/test_gap_indication_fade.py`): **明示的に**渡された場合 (明示的な `0.3` を含む)、非フェード分岐は `ShowPassingFlash` ビームセマンティクスに切り替わります (各フレームで幅 `time_width` の短い区間だけが点灯する)。**渡されない場合は従来の `Create` プログレッシブ描画を維持します** (既存のレンダリングはフレーム単位で不変。既定値は番兵オブジェクトで識別され、`signature` は引き続き `0.3` を表示する)。`fade_in`/`fade_out=True` の分岐では**この引数は無視されます** (このページの両方のサンプルはフェード分岐を取ります) |
| `buff` | `float` | `SMALL_BUFF` | フレームとオブジェクトの間の隙間 |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | フレームの色。RTM 独自版は既定値として `None` を書き、内部で manim の **`YELLOW`** (クリーミー寄り) にフォールバックします |
| `run_time` | `float` | `1` | 全体の長さ (フェードモードでは 2 つの半分に均等に分割されます) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | フレームの線幅 |
| `**kwargs` | … | — | 内部の `Succession` とそのサブアニメーションに転送されます |

> **戻り値**: `Circumscribe` インスタンス。

ワンライナー:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn`

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

「フォーカス」エフェクトで、**大きなグローが目標点へと縮み**、小さな明るいドットを残します (内部的にはまず半径 = 画面半径の大きな `Dot` を構築し、それを目標に取り付けられた小さなドットへと変形します)。終了時に自動的に除去されます (`remover=True`)。**継承**: `FocusOn(Transform)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (必須) | 焦点。mobject が渡された場合はその中心が使われます |
| `opacity` | `float` | `0.2` | フォーカス後のグローの不透明度 |
| `color` | `ParsableManimColor` | `GREY` | グローの色 |
| `run_time` | `float` | `2` | 長さ |
| `**kwargs` | … | — | `Transform`/`Animation` 共通引数 |

> **戻り値**: `FocusOn` インスタンス。

ワンライナー:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle`

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

オブジェクトが**わずかに拡大縮小し、左右に `n_wiggles` 回揺れて**その場で通常に戻ります (`wiggle` レート関数を使用)。「一振り」されたかのようです。`ApplyWave` との違いは、`Wiggle` がオブジェクト全体を揺らすのに対し、`ApplyWave` は内部に波を伝播させる点です。**継承**: `Wiggle(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 揺らされるオブジェクト |
| `scale_value` | `float` | `1.1` | 一時的な拡大量 |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | 1 回の揺れの角度 |
| `n_wiggles` | `int` | `6` | 揺れの回数 |
| `scale_about_point` | `Point3DLike \| None` | `None` | 拡大縮小の中心。`None` はオブジェクトの中心を使います |
| `rotate_about_point` | `Point3DLike \| None` | `None` | 回転の中心。`None` はオブジェクトの中心を使います |
| `run_time` | `float` | `2` | 長さ |
| `**kwargs` | … | — | `Animation` 共通引数 |

> **戻り値**: `Wiggle` インスタンス。

ワンライナー:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### サンプル: Circumscribe の両フレーム / FocusOn / Wiggle を項目ごとに示す

ページのクリップでは Circumscribe (長方形) → Circumscribe (円) → FocusOn → Wiggle の順に、各セグメント 1 つずつ、すべての引数が画面上にラベル付けされて示されます。

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parameters w=1280 / h=720 / hidden=True
        win.scene = self                          # parameter win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   #title uses ASCII only: font fallback stays reliable in both engines
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— step 1: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # parameter mobject ✓
            shape=Rectangle,                         # parameter shape=Rectangle (a class, not an instance) ✓
            fade_in=False,                           # parameter fade_in=False ✓
            fade_out=True,                           # parameter fade_out=True ✓ (default False: the frame fades out)
            time_width=0.3,                          # parameter time_width=0.3 (here fade_out=True: the fade branch ignores this parameter)
            buff=SMALL_BUFF,                         # parameter buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # parameter color=PURE_YELLOW ✓
            run_time=2.5,                            # parameter run_time=1.6 ✓ (fade mode splits it evenly between the two halves)
            stroke_width=6,                          # parameter stroke_width=6 ✓ (default 4)
        )
        # add the label lbl to the scene by hand (Circumscribe's .mobject is None and carries no text);
        # since 2026-10-16 the frame _frame is also brought into the scene automatically by the play layer's "grouped sub-animation presentation",
        # so the self.add here becomes an idempotent fallback; clean_up_from_scene still removes _frame when it finishes.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— step 2: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # parameter mobject ✓
            shape=Circle,                            # parameter shape=Circle ✓ (default Rectangle)
            fade_in=True,                            # parameter fade_in=True ✓ (default False: the frame fades in)
            buff=0.18,                               # parameter buff=0.18 ✓ (default SMALL_BUFF)
            color=TEAL,                              # parameter color=TEAL ✓ (default PURE_YELLOW)
            stroke_width=6,                          # parameter stroke_width=6 ✓
            run_time=2.5,                            # parameter run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— step 3: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # parameter focus_point (passing a mobject → its centre) ✓
                opacity=0.4,                           # parameter opacity=0.4 ✓ (default 0.2)
                color=PURPLE,                          # parameter color=PURPLE ✓ (default GREY)
                run_time=2.3,                          # parameter run_time=1.4 ✓ (default 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— step 4: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # parameter mobject ✓
                scale_value=1.35,                      # parameter scale_value=1.35 ✓ (default 1.1)
                rotation_angle=0.03 * TAU,             # parameter rotation_angle=0.03*TAU ✓ (default 0.01*TAU)
                n_wiggles=4,                           # parameter n_wiggles=4 ✓ (default 6)
                scale_about_point=None,                # parameter scale_about_point=None ✓ (uses the object's centre)
                rotate_about_point=None,               # parameter rotate_about_point=None ✓ (uses the object's centre)
                run_time=2.5,                          # parameter run_time=1.6 ✓ (default 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: タイトルを書き、緑の「Circumscribe」テキストを配置し、4 つのセグメントを示します。

- セグメント 1: 黄色の長方形フレームが描かれ、その後フェードアウトします (`fade_out=True`)。テキストを囲みます。
- セグメント 2: ティール色の円形フレームがフェードインし、その後消去されます (`fade_in=True` + `shape=Circle`)。
- セグメント 3: 大きな紫のグローが小さなドットへと縮みます (`FocusOn`、`opacity=0.4`)。
- セグメント 4: テキスト「Wiggle」が全体として 1.35 倍に拡大し、通常に戻る前に 4 回揺れます。

`self.add(lbl, cs1._frame)` が**ラベル**をシーンに持ち込むものです (`Circumscribe` の `.mobject` は `None` でテキストを保持しません)。一方、内部フレームはプレイレイヤーによって自動的に提示されます (コードコメントがその理由を説明しています)。

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> 注意:
>
> - `shape` はインスタンスではなく**クラス** (`Rectangle` / `Circle`) を受け取ります。**他のクラス**を渡した場合、**CE 版は `ValueError` を発生させます**が、**RTM 独自版は発生させません** (`Rectangle` でないものはすべて `Circle` として円を描きます。引数表を参照)。
> - `Circumscribe` の `.mobject` は `None` であり、**囲まれるテキストを保持しないため**、サンプルでは `self.add(lbl, ...)` でラベルを手動でシーンに追加しています。2026-10-16 の「グループ化サブアニメーション提示」(ここで `_ensure_animated_present` は `animations` の mobject の 1 階層を走査します) 以降、内部フレーム `_frame` も自動的にシーンに持ち込まれるため、`self.add(cs1._frame)` は**冪等なフォールバック**になりました。追加してもしなくても見た目は同じで、`clean_up_from_scene` は終了時に `_frame` をクリアします。
> - `FocusOn` は終了時に自分自身を除去するため (`remover=True`)、`FadeOut` する必要はありません。

関連: [Indicate と Flash (Indicate, Flash, Blink)](01-Indicate-と-Flash-Indicate-Flash-Blink.md)、[スイープと波 (ShowPassingFlash, ApplyWave)](01b-スイープと波-ShowPassingFlash-ApplyWave.md)、[Grow: Grow ファミリー (点 / 中心 / 辺から)](../成長/01-Grow-Grow-ファミリー-点-中心-辺から.md)
