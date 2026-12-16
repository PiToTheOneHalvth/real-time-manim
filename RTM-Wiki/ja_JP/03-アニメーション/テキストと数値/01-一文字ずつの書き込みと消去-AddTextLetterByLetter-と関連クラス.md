# 一文字ずつの書き込みと消去: AddTextLetterByLetter と関連クラス

`Text` を一度に一文字ずつ表示/非表示にする3つのアニメーションクラスです。`AddTextLetterByLetter` と `RemoveTextLetterByLetter` はレンダリング検証済み（両エンジンでフレーム単位で一致）です。`AddTextWordByWord` はアップストリームの壊れた実装であり、非推奨です（下記参照）。

カーソル付きのタイプライター効果については [01b-カーソル付きタイピング-TypeWithCursor-UntypeWithCursor](01b-カーソル付きタイピング-TypeWithCursor-UntypeWithCursor.md) を参照してください。`Write`/`Unwrite` は「一筆書き/一筆消し」であり、生成と削除の章に属します。[生成と描画ファミリー](../生成と削除/01-Createと描画ファミリー-Create-Write-DrawBorderThenFill-ShowPartial.md) と [逆方向の削除](../生成と削除/02-逆方向の除去-Uncreate-Unwrite-Add.md) を参照してください。このページでは扱いません。

## 引数

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

`Text` を **一度に一文字ずつポップアウトさせます**（滑らかにフェードインさせるのではなく、文字ごとに表示します）。`time_per_char` がタイピング速度を制御します。`run_time` が渡されない場合、自動的に `max(1/frame rate, time_per_char) * number of characters` として計算されます。**`Text` のみをサポートし、`MathTex` はサポートしません**。空のテキストでは `ValueError` が発生します。**継承**: `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 一文字ずつ表示するテキスト（空でないこと） |
| `suspend_mobject_updating` | `bool` | `False` | アップデータを一時停止するかどうか |
| `int_func` | `Callable` | `np.ceil` | 進行の丸め関数（`ceil` = 到達した時点で表示） |
| `rate_func` | `Callable` | `linear` | 均一なタイピング速度 |
| `time_per_char` | `float` | `0.1` | 文字ごとの最小表示間隔（秒） |
| `run_time` | `float \| None` | `None` | 渡されない場合、自動的に = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | `True` の場合、逆方向に収集します |
| `introducer` | `bool` | `True` | 再生前にシーンに追加します |
| `**kwargs` | — | — | `ShowIncreasingSubsets`/`Animation` 共通の引数 |

> **戻り値**: `AddTextLetterByLetter` インスタンス

ワンライナー:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

親クラスの逆再生です — **一度に一文字ずつ消え**、終了時にシーンから削除されます。親クラスとの唯一の違いはデフォルト値であり、シグネチャがすでに示しています。**継承**: `RemoveTextLetterByLetter(AddTextLetterByLetter)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text` | `Text` | — | 一文字ずつ削除されるテキスト |
| `suspend_mobject_updating` | `bool` | `False` | アップデータを一時停止するかどうか |
| `int_func` | `Callable` | `np.ceil` | 進行の丸め関数 |
| `rate_func` | `Callable` | `linear` | 均一 |
| `time_per_char` | `float` | `0.1` | 文字ごとの間隔（秒） |
| `run_time` | `float \| None` | `None` | 親と同様に自動計算 |
| `reverse_rate_function` | `bool` | `True` | 逆方向に再生します（親の `False` とは異なります） |
| `introducer` | `bool` | `False` | 再生前にシーンに追加されません（親の `True` とは異なります） |
| `remover` | `bool` | `True` | 終了時にシーンから削除します |
| `**kwargs` | — | — | `ShowIncreasingSubsets`/`Animation` 共通の引数 |

> **戻り値**: `RemoveTextLetterByLetter` インスタンス

ワンライナー:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (アップストリームの壊れた実装、非推奨)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

「一度に一単語ずつ」表示することを意図していますが、アップストリームのソースには `# TODO, this is broken...` と注釈があり、docstring にも *currently broken*（現在は壊れている）と書かれています。通常の `Text` を単語分割しても何も得られないため、静止フレームをレンダリングするだけです — 同じ結果です。これはアップストリームのバグであり、RTM の欠落ではありません。**新しいスクリプトでは非推奨**です。単語ごとの効果には、`Text` の行レベルスライスと `LaggedStart(FadeIn)` を使用してください。**継承**: `AddTextWordByWord(Succession)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | 単語ごとに表示されるテキスト |
| `run_time` | `float \| None` | `None` | 合計時間（渡されない場合は内部シーケンスから計算されます） |
| `time_per_char` | `float` | `0.06` | 単語ごとの間隔 |
| `**kwargs` | — | — | `Succession`/`AnimationGroup` 共通の引数 |

> **戻り値**: `AddTextWordByWord` インスタンス（構築は非推奨）

#### サンプル: AddTextLetterByLetter / RemoveTextLetterByLetter を項目ごとに実演

ページのクリップでは、AddTextLetterByLetter → RemoveTextLetterByLetter の順に、それぞれ1セグメントずつ、すべての引数を画面上にラベル付けして実演します。

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  ファイル末尾の __main__ で使用


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w=1280 / h=720 / hidden=True
        win.scene = self                          # 引数 win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   # title は ASCII のみを使用: フォントフォールバックが両エンジンで安定します
        win.play(Write(title), run_time=1.5)

        # —— ステップ 1: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # 引数 text ✓ (Text のみサポート)
                suspend_mobject_updating=False,        # 引数 suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # 引数 int_func=np.ceil ✓ (到達した時点で表示)
                rate_func=linear,                      # 引数 rate_func=linear ✓ (均一なタイピング速度)
                time_per_char=0.25,                    # 引数 time_per_char=0.25 ✓ (既定値 0.1)
                run_time=3.7,                          # 引数 run_time=2.4 ✓ (渡さない場合は文字数から計算)
                reverse_rate_function=False,           # 引数 reverse_rate_function=False ✓
                introducer=True,                       # 引数 introducer=True ✓ (再生前にシーンに追加)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— ステップ 2: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # 引数 introducer=False → 手動で先にシーンに追加
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # 引数 text ✓
                suspend_mobject_updating=False,        # 引数 suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # 引数 int_func=np.ceil ✓
                rate_func=linear,                      # 引数 rate_func=linear ✓
                time_per_char=0.2,                     # 引数 time_per_char=0.2 ✓
                run_time=3.2,                          # 引数 run_time=2.0 ✓
                reverse_rate_function=True,            # 引数 reverse_rate_function=True ✓ (親の False とは異なる)
                introducer=False,                      # 引数 introducer=False ✓ (親の True とは異なる)
                remover=True,                          # 引数 remover=True ✓ (終了時にシーンから削除)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 最初にタイトルを書き、その後2つのタイピングセグメントを実演します。

- セグメント1: 青い「Typing...」が `time_per_char=0.25` で一度に一文字ずつポップアウトします（`run_time=2.4` が自動計算の時間を上書きします）。
- セグメント2: 赤い「Vanishing」はまず `self.add` でシーンに追加され（`introducer=False` は自動的には導入しません）、その後 `reverse_rate_function=True` により末尾から一度に一文字ずつ消えていきます。`remover=True` が終了時にテキスト全体をシーンから削除します。

コンソールで実行したら、数えることができます: 各セグメントの文字数 × `time_per_char` がリズムを与えます。

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> 注意:
>
> - `RemoveTextLetterByLetter` の既定値は `introducer=False` です: **先に `self.add(...)` がないとオブジェクトはまったくシーンに存在せず**、アニメーションは何もない状態で回ります。親の `AddTextLetterByLetter` は逆です（`introducer=True` で自動的に導入されます）。
> - 両クラスとも **`Text` のみをサポートします**。`MathTex` を渡すと失敗します。
> - `run_time` については、「均一なタイピング」を望むなら、`time_per_char * number of characters` 分の十分な時間を与えてください。少なすぎると文字がまとまってポップアウトします。
