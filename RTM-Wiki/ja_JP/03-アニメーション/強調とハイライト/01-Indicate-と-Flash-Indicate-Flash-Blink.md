# Indicate と Flash (Indicate, Flash, Blink)

視聴者の目を一時的にオブジェクトに引き付ける3つのアニメーション：スケールと色付けによる強調（`Indicate`）、放射状の火花（`Flash`）、点滅（`Blink`）。

## 引数

### `Indicate`

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

短時間で**オブジェクトを拡大し、ハイライト色に色付けし、その後通常に戻します**（`rate_func=there_and_back` が「行って帰る」動きを保証します）。これは最もよく使われる「注意を引く」アニメーションです。**継承**: `Indicate(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 強調されるオブジェクト |
| `scale_factor` | `float` | `1.2` | 強調中のスケール係数 |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 強調中の色（終了時に元の色に戻ります）。RTM独自のバージョンではmanimの**`YELLOW`**（`#F7D96F`、純粋な黄色ではなくクリーム色）がデフォルトです。両バージョンでデフォルト色が異なるため、明示的に値を渡して一致させてください |
| `rate_func` | `RateFunction` | `there_and_back` | 行って戻る進行曲線 |
| `run_time` | `float` | `1.0` (固定) | コンストラクタの`kwargs.pop('run_time')`は**完全に破棄されます**：`Indicate(sq, run_time=3)`は効果がなく常に`1.0`です。持続時間を変更するには**playレベルでのみ**渡すことができます（`win.play(Indicate(...), run_time=1.4)`が上書きします） |
| `**kwargs` | … | — | `Animation`の共通パラメータ（`reverse_rate_function`、`name`など）。RTM独自の`Indicate`は**`Transform`のサブクラスではありません**ので、`path_arc`のようなものを渡しても効果はありません（`**kwargs`に飲み込まれます） |

> **戻り値**: `Indicate`インスタンス。

一行コード:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**点から外側へ短い閃光線のリングを放射します**（各線は1つの`ShowPassingFlash`で、`AnimationGroup`によって結合されます）。`point`は座標点またはmobject（その中心が自動的に使用されます）を指定できます。**継承**: `Flash(AnimationGroup)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (必須) | 閃光の中心 |
| `line_length` | `float` | `0.2` | 各線の長さ |
| `num_lines` | `int` | `12` | 線の数 |
| `flash_radius` | `float` | `0.1` | 中心から線の開始点までの距離 |
| `line_stroke_width` | `int` | `3` | 線の幅 |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 線の色 |
| `time_width` | `float` | `1` | `ShowPassingFlash`に渡されるビーム幅 |
| `run_time` | `float` | `1.0` | 持続時間 |
| `**kwargs` | … | — | `animation_config`として保存され、各線の`ShowPassingFlash`に渡されます（例：`rate_func=rush_from`） |

> **戻り値**: `Flash`インスタンス。

一行コード:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

オブジェクトを**点滅させます**：`time_on`秒間表示/`time_off`秒間非表示を`blinks`回繰り返します。カーソルの点滅のために`TypeWithCursor`と組み合わせて使用されることが多いです（[01b-カーソル付きタイピング-TypeWithCursor-UntypeWithCursor](../テキストと数値/01b-カーソル付きタイピング-TypeWithCursor-UntypeWithCursor.md)を参照）。**継承**: `Blink(Succession)` ← `AnimationGroup` ← `Animation`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 点滅させるオブジェクト |
| `time_on` | `float` | `0.5` | 各回の表示時間 |
| `time_off` | `float` | `0.5` | 各回の非表示時間 |
| `blinks` | `int` | `1` | 点滅回数 |
| `hide_at_end` | `bool` | `False` | `True`の場合、最後に非表示のままになります |
| `run_time` | `float` | `time_on`/`time_off`/`blinks`から計算 | `kwargs.pop('run_time')`は**完全に破棄されます**：実際の持続時間は常に`blinks × (time_on + time_off)`です（`hide_at_end=False`の場合はさらに`time_on`が1回追加されます）。コンストラクタで`run_time=`を渡しても効果はありません |
| `**kwargs` | … | — | 内部の`Succession`に転送されます（`run_time`を除く、上の行を参照） |

> **戻り値**: `Blink`インスタンス。

一行コード:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### サンプル: Indicate / Flash / Blink を項目ごとに実演

ページのクリップでは、Indicate → Flash → Blink の順に、各セグメントごとに、画面上にすべてのパラメータをラベル付けして実演します。

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  __main__がファイルの最後で使用します


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # パラメータ w=1280 / h=720 / hidden=True
        win.scene = self                          # パラメータ win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   #タイトルはASCIIのみ使用：両方のエンジンでフォントフォールバックが信頼できるまま
        win.play(Write(title), run_time=1.5)

        # —— ステップ1: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # パラメータ mobject ✓
                scale_factor=1.6,                        # パラメータ scale_factor=1.6 ✓ (既定値 1.2)
                color=RED,                               # パラメータ color=RED ✓ (既定値 PURE_YELLOW)
                rate_func=there_and_back,                # パラメータ rate_func ✓ (明示的: 行ってから戻る)
            ),
            run_time=2.3,                                # パラメータ **kwargs(run_time): playレベルで上書き ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— ステップ2: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # パラメータ point (mobjectを渡すとその中心) ✓
                line_length=0.3,                         # パラメータ line_length=0.3 ✓ (既定値 0.2)
                num_lines=30,                            # パラメータ num_lines=30 ✓ (既定値 12)
                flash_radius=0.18,                       # パラメータ flash_radius=0.18 ✓ (既定値 0.1)
                line_stroke_width=5,                     # パラメータ line_stroke_width=5 ✓ (既定値 3)
                color=RED,                               # パラメータ color=RED ✓ (既定値 PURE_YELLOW)
                time_width=1.5,                          # パラメータ time_width=1.5 ✓ (既定値 1)
                run_time=2.0,                            # パラメータ run_time=1.2 ✓ (既定値 1.0)
                rate_func=rush_from,                     # パラメータ **kwargs → 各線のShowPassingFlashに渡される ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— ステップ3: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  #Blinkはオブジェクトを導入しません：最初にシーンに追加しないと点滅できません
        win.play(
            Blink(
                txt,                                     # パラメータ mobject ✓
                time_on=0.35,                            # パラメータ time_on=0.35 ✓ (既定値 0.5)
                time_off=0.25,                           # パラメータ time_off=0.25 ✓ (既定値 0.5)
                blinks=3,                                # パラメータ blinks=3 ✓ (既定値 1)
                hide_at_end=True,                        # パラメータ hide_at_end=True ✓ (既定値 False: 最後に非表示のまま)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作：RTMウィンドウを開き、シーンをバインドし、最初にタイトルを書き出し、その後3つのセグメントを実演します。

- セグメント1：パラメータのキャプションと青い四角がフェードインし、`Indicate`が四角を1.6倍に拡大し、赤く色付けし、通常に戻します。
- セグメント2：濃い灰色のドット。その中心から`Flash`が30本の短い線を放射します（`rate_func=rush_from`により光線が外側へ射出されます）。
- セグメント3：緑色のテキスト「Blinking」は最初に`self.add`でシーンに追加され、`time_on=0.35` / `time_off=0.25`で3回点滅します。`hide_at_end=True`により終了後は非表示のままになります。

各セグメントは終了時にキャプションとオブジェクトをフェードアウトします。最後にタイトルが削除され、ウィンドウが閉じられます。

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> 注意:
>
> - `Blink`は**オブジェクトをシーンに導入しません** — 最初に`self.add(txt)`を忘れると、何も点滅しない黒い画面になります（サンプルはまさにその行によって救われています）。
> - `Indicate`の`rate_func`に`there_and_back`のような**往復**曲線を残すことを忘れないでください。「戻る」半分がその仕事です。一方向の曲線に切り替えると、オブジェクトは拡大・色付けされた状態で停止します。
> - `Flash`の`**kwargs`は各線の`ShowPassingFlash`に直接渡されます。光線のリズムを変えるには、`Flash(...)`の中に`rate_func`を入れてください。
> - `Blink`のデフォルトは`hide_at_end=False`なので、点滅後もオブジェクトは残っています。終了後に消すには`True`を渡してください。

関連: [Circumscribe と Focus](02-Circumscribe-と-Focus-Circumscribe-FocusOn-Wiggle.md), [スイープと波](01b-スイープと波-ShowPassingFlash-ApplyWave.md), [成長ファミリー](../成長/01-Grow-Grow-ファミリー-点-中心-辺から.md)
