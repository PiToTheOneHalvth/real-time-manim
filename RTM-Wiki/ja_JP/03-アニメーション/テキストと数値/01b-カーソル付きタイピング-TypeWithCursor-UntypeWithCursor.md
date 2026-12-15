# カーソル付きタイピング: TypeWithCursor / UntypeWithCursor

各文字が入力されるたびにカーソルmobjectが末尾を追い、その逆再生バージョンであるタイプライター効果。

## 引数

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

**カーソルが末尾を追い**ながら文字を1文字ずつ入力し、文字が入力されるたびに右へ移動します(`buff`が間隔を制御)。終了時にカーソルを残すか隠すかを選択できます。完全な入力効果のために`Blink`と組み合わせることが多いです([01-Indicate-と-Flash-Indicate-Flash-Blink](../強調とハイライト/01-Indicate-と-Flash-Indicate-Flash-Blink.md)参照)。

**継承**: `TypeWithCursor(ShowIncreasingSubsets) ← Animation`。`run_time=None`の場合、`time_per_char × 文字数`として自動計算されます(サンプルコメントの0.14×9=1.26秒はまさにこれです)。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 入力されるテキスト |
| `cursor` | `Mobject` | — (必須、既定値なし) | カーソル(例: 細い長方形やアンダースコア)。アニメーション中に一時的に位置が変更されます |
| `buff` | `float` | `0.1` | カーソルと最後の文字との間隔 |
| `keep_cursor_y` | `bool` | `True` | `True`の場合、カーソルのy座標をテキスト全体の中心に保ちます。そうでない場合は現在の文字の中心に追従します |
| `leave_cursor_on` | `bool` | `True` | アニメーション終了後にカーソルを残すかどうか(`False`で非表示) |
| `time_per_char` | `float` | `0.1` | 1文字あたりの間隔(`run_time=None`の場合の自動持続時間も決定) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × 文字数`) | 明示的に渡すと自動値より優先 |
| `rate_func` | `Callable` | `smooth` (`Animation`既定) | RTM独自版にはCEの`AddTextLetterByLetter`にある`linear`既定**はない** |
| `reverse_rate_function` | `bool` | `False` | 逆方向(`**kwargs`経由で`Animation`へ転送、**明示的な引数ではない**) |
| `introducer` | `bool` | `False` (`Animation`既定) | RTM独自版では**固定されない**(`Animation`の既定`False`を通り、サンプルのように明示的に`True`を渡せる) |
| `**kwargs` | — | — | `Animation`共通引数(`suspend_mobject_updating`など)。RTM版にはCEの`AddTextLetterByLetter`にある`int_func` / `suspend_mobject_updating=False`の既定はない |

> **戻り値**: `TypeWithCursor`インスタンス。

ワンライナー:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

カーソル付きの**逆方向タイピング**(文字が末尾から1文字ずつ消え、カーソルがそれに追従)、完了時にシーンから削除 — “この入力が削除される”ショット用。**継承**: `UntypeWithCursor(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 1文字ずつ削除されるテキスト |
| `cursor` | `VMobject` | — (**必須、既定値なし**) | RTM独自版では`cursor`は**2番目の位置必須引数**で、`None`既定はない |
| `buff` | `float` | `0.1` | カーソルと最後の文字との間隔 |
| `keep_cursor_y` | `bool` | `True` | カーソルのy座標をロック |
| `leave_cursor_on` | `bool` | `True` | 終了時にカーソルを残すかどうか |
| `time_per_char` | `float` | `0.1` | 1文字あたりの間隔 |
| `run_time` | `float \| None` | `None` (→ `time_per_char × 文字数`) | 明示的に渡すと自動値より優先 |
| `reverse_rate_function` / `remover` | — | — | RTM独自版には**これらの引数はどちらもない**(`introducer`もない)。逆方向はクラス内でハードコード(`index = n - floor(alpha*n)`)されており、`remover`/`introducer`は`**kwargs`経由で`Animation`に渡すことしかできず、`clean_up_from_scene`は基底クラスの`pass`のため、完了しても実際にはシーンから何も削除しない。これら2つの明示的な引数があるのはManimCE版のみ |
| `**kwargs` | — | — | `Animation`共通引数(`rate_func`など) |

> **戻り値**: `UntypeWithCursor`インスタンス。

ワンライナー:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### サンプル: TypeWithCursor / UntypeWithCursor を項目ごとに実演

ページクリップはTypeWithCursor(終了後にカーソルが2回点滅する含む)→ UntypeWithCursorの順に、各1セグメントずつ、画面上にすべての引数をラベル表示して実演します。

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  ファイル末尾の __main__ で使用


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w=1280 / h=720 / hidden=True
        win.scene = self                          # 引数 win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   # タイトルはASCIIのみ使用: 両エンジンでフォントフォールバックが安定
        win.play(Write(title), run_time=1.5)

        # —— ステップ 1: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                           leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # カーソル色: カーソル作成時に設定
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # 引数 text ✓
                cur01,                                # 引数 cursor ✓ (細い長方形カーソル、RED)
                buff=0.12,                            # 引数 buff=0.12 ✓ (既定 0.1: カーソルと最後の文字との間隔)
                keep_cursor_y=True,                   # 引数 keep_cursor_y=True ✓ (yはテキスト全体の中心にロック)
                leave_cursor_on=True,                 # 引数 leave_cursor_on=True ✓ (終了時にカーソルが残る)
                time_per_char=0.14,                   # 引数 time_per_char=0.14 ✓ (既定 0.1)
                reverse_rate_function=False,          # 引数 reverse_rate_function=False ✓
                introducer=True,                      # 引数 introducer=True ✓ (再生前にシーンへ追加)
            ),
            Wait(2.5),                                # 自動run_time(=0.14*9=1.26s)よりわずかに長く、最後のフレームがアルファ1に到達
        )
        win.play(                                     # ページ例: タイピング後にカーソルを2回点滅
            Blink(
                cur01,                                # 引数 mobject ✓
                time_on=0.3,                          # 引数 time_on=0.3 ✓
                time_off=0.3,                         # 引数 time_off=0.3 ✓
                blinks=2,                             # 引数 blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— ステップ 2: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                             introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # 引数 introducer=False → 先に手動でシーンへ追加
        win.play(
            UntypeWithCursor(
                txt02,                                # 引数 text ✓
                cur02,                                # 引数 cursor ✓
                buff=0.12,                            # 引数 buff ✓ (TypeWithCursorから継承)
                keep_cursor_y=True,                   # 引数 keep_cursor_y ✓
                leave_cursor_on=True,                 # 引数 leave_cursor_on ✓
                time_per_char=0.14,                   # 引数 time_per_char=0.14 ✓
                reverse_rate_function=True,           # 引数 reverse_rate_function=True ✓ (親のFalseとは異なる)
                introducer=False,                     # 引数 introducer=False ✓ (親のTrueとは異なる)
                remover=True,                         # 引数 remover=True ✓ (完了時にシーンから削除)
            ),
            Wait(2.5),                                # 上記同様: 最後のフレームがアルファ1に到達するように持続時間を延長
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 2つのセグメント。1つは順方向タイピング、1つは逆方向削除。

- 最初のセグメントはタイプライター: 細い赤い長方形カーソルが "Inserting" の先頭に付き、`TypeWithCursor`が`time_per_char=0.14`で1文字ずつ入力し、カーソルはその後ろを右へ移動します(`buff=0.12`が間隔を空ける)。タイピング終了後カーソルは残り(`leave_cursor_on=True`)、`Blink`が2回点滅させます。`Wait(1.6)`がこの拍を自動持続時間(0.14×9=1.26秒)より延長し、最後のフレームが進捗1に到達します。
- 2番目のセグメントは逆再生: "Deleting" とカーソルがまず`self.add`でシーンに追加され(`introducer=False`)、`UntypeWithCursor`が末尾から1文字ずつ削除し、カーソルもそれに合わせて引き戻され、終了時にテキスト全体がシーンから削除されます。

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> 注意:
>
> - カーソルは単なる通常のmobjectなので、**色/太さは作成時に設定**されます(サンプルは細い赤い長方形を使用)。アニメーションシグネチャに色の引数はありません。
> - RTM独自版の`UntypeWithCursor`の`introducer`は**明示的な引数ではない**(`**kwargs`経由で`Animation`に到達し、既定`False`)— 最初に`self.add(text, cursor)`がないとオブジェクトはシーンに存在せず、アニメーションは何もせずに回ります。
> - タイピングリズムを決定的にしたい場合、`Blink`のような自身の合計持続時間を持つアニメーションを、playレベルの`run_time`で圧縮しないでください。両者は「短縮セマンティクス」の扱いが異なり、点滅位相がずれます(サンプルの`Blink(..., run_time=1.2)`がまさにこのケース。比較ノート参照)。

実演していないもの:

- カーソルの「色」はアニメーションシグネチャにはない — `cursor`は単なるmobjectで、色は長方形作成時に設定されます(サンプルはRED、ページ例はGREY_A)。
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — RTM独自版には**これらの引数はどちらもない**(逆方向はクラス内でハードコード、`remover`は渡してもシーンから削除しない)。
- `**kwargs`の残りの共通引数には視覚的効果がない。

関連: [一文字ずつの書き込みと消去: AddTextLetterByLetter と関連クラス](01-一文字ずつの書き込みと消去-AddTextLetterByLetter-と関連クラス.md) · [数値アニメーション: ChangingDecimal / ChangeDecimalToValue](02-数値アニメーション-ChangingDecimal-ChangeDecimalToValue.md)
