# 逆方向の除去: Uncreate / Unwrite / Add

このセクションでは「逆方向の除去」に分類されるクラスを扱います:

- `Uncreate`: `Create` を逆再生したもの。
- `Unwrite`: テキストを手で消すことをシミュレートします。
- `Add`: 「シーンに配置する」のアニメーション版です — 何も消しませんが、上記の2つと同様にアニメーションを通じてオブジェクトのシーンへの出入りを制御し、タイムライン上で順序付けることができます。

## 引数

### `Uncreate`

```python
Uncreate(mobject, run_time=1.0, lag_ratio=1.0, remover=True,
         rate_func=None, reverse_rate_function=True, **kwargs)
```

`Uncreate(Create)` を継承します。`Create` を逆再生したものです: すでに描かれたオブジェクトを**パスに沿って逆方向に消去**し、デフォルトでは終了時にオブジェクトをシーンから削除します。`FadeOut` との違い: これはストロークパスを露出させる「逆方向の再描画」であり、`FadeOut` は全体の不透明度をフェードアウトさせます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(必須) | 消去するベクトルオブジェクト |
| `reverse_rate_function` | `bool` | `True` | 逆再生を行います。2026-10-16以降、デフォルトでCEの `smooth(1-t)` 曲線になります(この引数は明示的に渡すことも可能)。線形の逆再生ではなくなりました |
| `remover` | `bool` | `True` | 終了時にシーンから削除します。`False` に変更することは**推奨されません**(消去後にシーンに残るのは通常望ましくないため) |
| `introducer` | `bool` | `False` | RTM版は**受け付けます**(`Animation` のデフォルト `False` を通過します。明示的に `True` を渡すと効果があります)
| `run_time` / `lag_ratio` | `float` | `1.0` / `1.0` | `Create` と同じ既定値 |
| その他 | — | — | `Create`/`Animation` の共通引数(`rate_func=smooth` など) |

> **戻り値**: `Uncreate` インスタンス。

#### サンプル: まず描画し、その後パスに沿って逆方向に消去

まず `Create` で青い正方形を描画し、その後5つの `Uncreate` 引数を1つずつ指定して逆再生で消去し、終了時にシーンから削除します。

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UncreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02-Uncreate", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l1 = Text("Uncreate(mobject, reverse_rate_function=True, remover=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         lag_ratio=1.0, run_time=2.0, rate_func=smooth)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行の"Uncreate"シグネチャラベル
        sq = Square(side_length=1.6, color=BLUE).next_to(lab1, DOWN, buff=0.6)   # まず描画し後で消去する青い正方形
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        win.play(Create(sq, run_time=1.7), run_time=1.7)   # まず正方形を描画
        win.play(
            Uncreate(sq,                            # 引数 "mobject"
                     reverse_rate_function=True,    # 引数 "reverse_rate_function": 逆再生
                     remover=True,                  # 引数 "remover": 消去後にシーンから削除
                     lag_ratio=1.0,                 # 引数 "lag_ratio"
                     run_time=2.0,                  # 引数 "run_time"
                     rate_func=smooth),             # 引数 "rate_func"
            run_time=2.0,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず `Create(sq, run_time=1.0)` で青い正方形を完全に描画し、その後 `Uncreate(sq, reverse_rate_function=True, remover=True, lag_ratio=1.0, run_time=1.2, rate_func=smooth)` で同じパスに沿って逆方向に消去します — 画面上では「ストロークごとに消えていく」ように見え、消去が完了すると正方形全体がシーンから消えます。逆再生は `reverse_rate_function=True` によるものです(これはデフォルトですが、明確にするためにここでは1つずつ指定しています)。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-uncreate.mp4" controls width="560"></video>

### `Unwrite`

```python
Unwrite(mobject, rate_func=linear, reverse=True, run_time=1.0, **kwargs)
```

`Unwrite(Write) ← DrawBorderThenFill(Animation)` を継承します。テキスト/図形を手で消すことをシミュレートします: 画像は**完全な状態 → 消滅**へと進みます(`_apply_two_phase` が手動で `rate_func(1 - sub_alpha)` を計算します)。

`reverse` は**どちらの端から消去するか**のみを決定します — `True`(デフォルト)は最後のサブモブジェクトから先に消去し、`False` は最初のサブモブジェクトから開始します。`run_time` は**明示的にデフォルト `1.0`** です(RTM版は `Write` の「長さから選択する」動作を取りません)。`lag_ratio` は渡されない場合、依然として `min(4/length, 0.2)` として自動的に選択されます。

継承された `DrawBorderThenFill.interpolate` は**`reverse_rate_function` を読み取ります**(最初に `alpha` を反転させ、それを上記の逆計算に渡します)。そのため `True` を渡すと画像がもう一度反転します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(必須) | 消去するオブジェクト |
| `rate_func` | `Callable` | `linear` | **変更は推奨されません**: 等速消去が「手で消す」直感に最もよく一致します |
| `reverse` | `bool` | `True` | `True`: 最後のサブモブジェクトから消去。`False`: 最初から。RTM版では `reverse` は**もはや `remover` を連動させません**(`remover` は次の行にあります) |
| `run_time` | `float` | `1.0` | 任意の正の数を**受け付けます**。RTM版は**デフォルトを `1.0` にハードコード**しており、長さから選択しません |
| `lag_ratio` | `float \| None` | `None` (→ 自動) | `0`~`1` を**受け付けます**。渡されない場合は `min(4/max(1,length), 0.2)` です |
| `remover` | `bool` | `False` | RTM版ではデフォルトで**常に `False`** であり、**`reverse` と連動しなくなりました**。RTM側ではストローク/サブモブジェクトの進行度が0に設定されるため不可視になりますが、`Unwrite` は自身の `clean_up_from_scene` を持たず(基底クラスは `pass`)、**終了時にシーンから切り離されません** — `remover=True` を明示的に渡しても切り離すことはできず、属性値のみが変わります |
| `reverse_rate_function` | `bool` | `False` | 動作することが測定されています(継承された `DrawBorderThenFill.interpolate` が最初にこれで `alpha` を反転させ、その後逆計算に渡します): デフォルト `False` = 完全な状態から消滅へ消去。`True` を渡すともう一度反転し、画像が「無から完全へ」に戻ります。RTM版はデフォルト `False`、ManimCE版は `True` です(2つのデフォルトは逆です)。このページの完成した `unwrite` は**トップレベルでインポートされたCE版**を使用しています(上記の「import」の注意を参照)。そのためCEとフレームごとに一致し、RTM版の中間フレームもフレームごとに一致することを意味するものではありません |
| その他 | — | — | `Write`/`DrawBorderThenFill`/`Animation` の共通引数 |

> **戻り値**: `Unwrite` インスタンス。

#### サンプル: 等速リニアな手による消去、reverse=Falseで先頭から消去

まず "Goodbye Manim" を書き出し、その後デフォルトでない `reverse=False` を使用して最初の文字から手で消去します。`run_time`/`lag_ratio` は自動値を明示的に上書きします。

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class UnwriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02-Unwrite", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l3 = Text("Unwrite(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.3, lag_ratio=0.2)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 2行の"Unwrite"シグネチャラベル
        txt = Text("Goodbye Manim", font_size=44, color=GREEN).next_to(lab2, DOWN, buff=0.6)   # まず書き出し後で消去するテキスト
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        win.play(Write(txt, rate_func=linear, run_time=1.7), run_time=1.7)   # まずテキストを書き出す
        win.play(
            Unwrite(txt,                            # 引数 "vmobject"
                    rate_func=linear,               # 引数 "rate_func": 等速の手による消去
                    reverse=False,                  # 引数 "reverse": デフォルトでない、先頭から消去
                    run_time=2.3,                   # 引数 "run_time"
                    lag_ratio=0.2),                 # 引数 "lag_ratio"
            run_time=2.3,
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず `Write(txt, rate_func=linear, run_time=1.0)` で "Goodbye Manim" を書き出し、その後 `Unwrite(txt, rate_func=linear, reverse=False, run_time=1.4, lag_ratio=0.2)` で手で消去します。`reverse=False` はデフォルトでない方向です — **最初の**サブモブジェクトから消去します(デフォルトの `True` は最後から消去します)。RTM版は終了時に自動的にシーンから**削除しません**(`remover` は常に `False` で、進行度を0に設定するだけです)。そのためテキストは消去された後も画面上に残ります。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-unwrite.mp4" controls width="560"></video>

> 注意: `Unwrite` の反転はクラス内部で `rate_func(1-alpha)` として手動で計算されます。`reverse_rate_function` は `Unwrite` 自身の引数ではありませんが、継承チェーンがそれを読み取ります: デフォルトの `False` は完全な状態から消滅へ消去し、`True` を渡すともう一度反転します(引数表を参照)。RTM版では `run_time` は**ハードコードされた `1.0` がデフォルト**であり、長さから選択されません。`lag_ratio` は渡されない場合依然として自動です。
>
> このページのデモの `Uncreate` / `Unwrite` / `Create` / `Write` は `real_time_manim` の**トップレベル**からインポートされています。**RTM版は `from real_time_manim.vulkan_bind import` を使用する必要があり**、2つのバージョンにはいくつかの逆のデフォルトがあります。サンプルでは明示的に `run_time=1.4, lag_ratio=0.2` と `reverse=False` を渡しているため、画像の方向は同じです。

### `Add`

```python
Add(*mobjects, run_time=0.0, **kwargs)
```

`Add(Animation)` を継承します。1つ以上のモブジェクトを**瞬時にシーンに配置する**アニメーション版で、`Scene.add` と同等ですが、アニメーションであるため `Succession`/`AnimationGroup` で組み合わせてタイムライン上で順序付けることができます。複数のモブジェクトは1つの `Group` にまとめられます。デフォルトの `run_time=0.0` は「挿入が完了」を意味し、`run_time>0` は「配置後にこれだけ留まる」になります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —(必須) | 1つ以上。2つ以上は内部で `Group` にラップされます |
| `run_time` | `float` | `0.0` | 追加後に留まる時間(挿入自体は瞬時)。`0` または任意の正の数を**受け付けます** |
| `introducer` | `bool` | `False` | RTM独自の `Add` は**この引数を修正しません**(`Animation` のデフォルト `False` を通過します。明示的に `True` を渡すと効果があります) |
| その他 | — | — | `Animation` の共通引数 |

> **戻り値**: `Add` インスタンス。

#### サンプル: Successionタイムライン上で順序付けられたAdd、瞬時追加 vs 1.0秒ホールド

黄色いボックス内の3つのドットが2つのバッチでシーンに入ります: 緑のドットは `run_time=0.0` で瞬時に追加され、0.9秒後に赤と青のドットが `Group` にラップされ、一緒に追加されて1.0秒間ホールドされます — すべて1つの `Succession` タイムライン上で順序付けられます。

```python
from real_time_manim import (
    Scene, Text, Square, Rectangle, Circle, VGroup,
    BLUE, GREEN, RED, YELLOW, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    linear, smooth,
    Create, FadeIn, Uncreate, Unwrite, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait, Succession, Add

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("02-Add", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        l5 = Text("Add(*mobjects, run_time=0.0 instant / 0.5 hold) in Succession",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # シグネチャラベル
        rect = (Rectangle(width=3.4, height=1.4, color=YELLOW)
                .next_to(l5, DOWN, buff=0.6))   # ドットを保持する黄色いボックス
        dot_a = Circle(radius=0.16, color=GREEN).move_to(rect.get_left() + RIGHT * 0.7)   # 最初に追加されるドット
        dot_b = Circle(radius=0.16, color=RED).move_to(rect.get_center() + RIGHT * 0.7)   # 2番目に追加されるドット
        dot_c = Circle(radius=0.16, color=BLUE).move_to(rect.get_right() + LEFT * 0.7)   # "dot_b"と同じグループで追加される
        win.play(FadeIn(l5, shift=DOWN), run_time=0.9)   # ラベルが下からフェードイン
        win.play(Create(rect, run_time=1.5), run_time=1.5)   # 黄色いボックスを描画
        win.play(
            Succession(
                Add(dot_a, run_time=0.0),           # 引数 "run_time=0.0": 瞬時に追加
                Wait(0.9),                          # 0.9秒の間隔
                Add(dot_b, dot_c, run_time=1.0),    # 2つ以上はGroupにラップ。run_time=1.0で1.0秒ホールド
            ),
        )
        win.play(Wait(1.6))   # 1.6秒停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 黄色いボックスが描画された後、1つの `Succession` が3つのステップを並べます — `Add(dot_a, run_time=0.0)` は緑のドットを瞬時にシーンに配置し(挿入が完了)、`Wait(0.9)` は0.9秒待機し、`Add(dot_b, dot_c, run_time=1.0)` は赤と青のドットを `Group` にラップして一緒に追加し、1.0秒間ホールドします。3つのドットはそれぞれのスロットに到達したときにのみ現れ、`run_time=0`(瞬時)と `run_time>0`(追加後にホールド)の対比が明確です。

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/02-Reverse-Removal-add.mp4" controls width="560"></video>

> 注意: 2つ以上のモブジェクトは `Add` によって `Group` にラップされ、1つのアニメーションとして再生されます(サンプルでは `dot_b` と `dot_c`)。
>
> このページのデモは `Add` / `Succession` を `real_time_manim.vulkan_bind` からインポートするスタイルを維持しています。以前の相互運用問題 — 「manimの `Succession` がRTMの `Wait` を保持すると `TypeError` が発生し、manimの `Add` がシーンに登録されなかった」 — は**修正済み**です(`window/patches.py`: コンポジション/シーンモジュールでの `prepare_animation` 再バインド + `_RtmAnimationAdapter` セマンティクスブリッジ + manimの `Add` 認識、テスト `tests/test_gap_interop.py`)。両方を `manim` からインポートしても動作するようになりました。`win.play(Add(x))` を直接再生することは `self.add(x)` と同等ですが、`run_time` を取ることができます。

---

関連: [Createと描画ファミリー](01-Createと描画ファミリー-Create-Write-DrawBorderThenFill-ShowPartial.md) · [サブセットの表示](03-サブモブジェクトを1つずつ表示-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md) · [フェードファミリー](../フェード/01-The-Fade-family-FadeIn-FadeOut.md)
