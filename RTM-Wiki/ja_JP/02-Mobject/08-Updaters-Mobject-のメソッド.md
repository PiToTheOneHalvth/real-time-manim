# Updaters: Mobject のメソッド

オブジェクトに「毎フレーム実行される」関数を付加：追従、モーションの累積、ライブ読み出し。

## 引数

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)` は非時間ベース形式で、フレームごとに1回呼ばれる。`f(mob, dt)` は時間ベース形式で、`dt` は前のフレームからの秒数 |
| `index` | `int` または `None` | `None` | 挿入位置。`None` は末尾に追加（実行順序を決定する） |
| `call_updater` | `bool` | `False` | `True` の場合、アタッチ直後に一度だけ実行される（`dt=0`） |

> **戻り値**: self。**アップデータを持つオブジェクトは駆動されるために `self.add(...)` でシーンに追加されなければならない**（`ValueTracker` も同様、[ValueTracker](10-ValueTracker-アニメーション可能な数値.md) を参照）。アップデータはアニメーション中も実行され続ける。

#### サンプル: 時間ベース vs 非時間ベース

1つの回転する正方形が時間ベースのアップデータ（`f(mob, dt)`）を1つ持ち、ラベルが非時間ベースのものを2つ持つ——1つは毎フレーム固定の辺長 `1.00` を書き込み（回転に伴って変化するバウンディングボックス幅を読まないので、数値はジッターせず安定する）、もう1つは `index=0, call_updater=True` を使って即座に正方形の下面にスナップし、ずっと追従する。

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #青い正方形
        self.add(sq)   #シーンに追加（アップデータを持つオブジェクトは駆動されるためにシーン内にある必要がある）
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #時間ベース f(mob, dt): 1秒あたり90°回転
        sq.add_updater(spin)   #アップデータをアタッチ
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #読み出しラベル
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #非時間ベース: ラベルが正方形に追従
        lbl.add_updater(val)   #既定ではリスト末尾に追加
        lbl.add_updater(pos, index=0, call_updater=True)   #先頭に挿入し、アタッチ時に一度だけ即座に実行
        self.add(lbl)   #ラベルをシーンに追加
        win.play(Wait(1.7))   #1.7秒ホールド：正方形は回転を続け、数値は更新され続ける
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #アニメーション中もアップデータは駆動し続ける
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：青い正方形は**時間ベース**のアップデータを持ち——`f(mob, dt)` が各フレームで `dt × 90°` 回転し（1秒でちょうど90°）——1.7秒の `Wait` の間、目に見えて安定した速度で回転する。

正方形が回転するとバウンディングボックス幅は変化し続けるはずだが、黄色い数値ラベルのアップデータは毎フレーム固定の `sq.side_length`（`1.00`）を書き込むため、数値は動かず飛び回らなくなります。もう1つの非時間ベースのアップデータがラベルを正方形の下に張り付けたままにします。`index=0` が位置アップデータを実行リストの先頭に挿入し、`call_updater=True` がアタッチされた瞬間にそれを所定の位置に置きます。

最後の `animate.shift` アニメーション中も回転は続き、ラベルは正方形とともに移動し、数値は安定した `1.00` のままです。

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> 注意: **非時間ベースのアップデータのパラメータに値をキャッシュしないでください** — `d.next_to(sq, UP, buff=0.3)` のように `sq` の位置を毎回新しく読み取ることが追従を維持します。これは `always.next_to` の糖衣構文にも同じことが言えます。
>
> オブジェクトへの `self.add` を忘れることが「アップデータが何もしない」最も一般的な理由です。

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `update_function` | callable | — | 渡されるのは**同じ関数オブジェクト**でなければならない（変数に保持しておく） |
| `recursive` | `bool` | `True` | `clear_updaters` のみ：サブオブジェクトもクリアするか |

> **戻り値**: self。`remove_updater` は参照によって**1つ**を削除する。`clear_updaters` はすべてを空にする（同じ関数が複数回アタッチされていた場合はすべて削除される）。

#### サンプル: アタッチ、削除、再アタッチ、クリア

名前付きの `spin` がアタッチされて回転する。`remove_updater(spin)` が同じ関数オブジェクトによってそれを取り除く。匿名関数が入れ替わって落下させ、最後に `clear_updaters()` が一括ですべてを消去する——各ステップはカウントを出力して確認される。

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #緑の正方形
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #名前を付けておく：削除には同じ関数オブジェクトが必要
        sq.add_updater(spin)   #アタッチ
        self.add(sq)   #シーンに追加
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #回転し始める
        sq.remove_updater(spin)   #同じ関数オブジェクトによって削除
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #別の匿名関数をアタッチ：1秒あたり1落下
        win.play(Wait(1.0))   #落下する
        sq.clear_updaters()   #すべてのアップデータをクリア（再帰的）
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：緑の正方形は最初に名前付きの `spin` をアタッチして1.2秒回転する（コンソールは `updaters after attach = 1`）。`remove_updater(spin)` が**同じ関数オブジェクト**を渡してそれを取り除き、正方形はすぐに停止する（`0`）。その後、匿名関数がアタッチされて1.0秒安定して落下する。最後に `clear_updaters()` がすべてを空にし、落下も停止する（`0`）。

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> 注意: `remove_updater` は**参照等価**で同じ関数を必要とする——匿名の `lambda m, dt: ...` は再度指し示すことができないため、削除したい場合は変数に格納しておくこと。
>
> `clear_updaters(recursive=True)` はサブオブジェクトを再帰的にクリアする。`recursive=False` を渡すと自身の分のみクリアする。

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | サブオブジェクトにも再帰的に作用するか |
| `dt` | `float` | `0` | `update` のみ：時間ベースのアップデータに渡される秒数 |

> **戻り値**: self。`suspend_updating` は実行を一時停止するが**関数はリストに残る**。`resume_updating` は再開時に一度だけ `dt=0` で即座に実行する。`update(dt)` は手動で一度トリガーする——通常はレンダーループが呼び出すので、`Scene` の外（インタラクティブスクリプト、ユニットテスト）でのみ必要。停止中は `update` が完全にスキップする。

#### サンプル: 回転 → 停止 → 再回転 → 手動トリガー

回転する正方形が1.0秒再生し、その後一時停止（1.0秒停止）し、再開後に0.8秒再び回転し、最後に `update(dt=0)` で手動で一度トリガーされます。

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #赤い正方形
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #1秒あたり120°回転
        self.add(sq)   #シーンに追加
        win.play(Wait(1.0))   #回転し始める
        sq.suspend_updating(recursive=True)   #一時停止：関数はまだリストにあるが実行されない
        win.play(Wait(1.0))   #回転が止まる
        sq.resume_updating(recursive=True)   #再開：dt=0で一度だけ即座に実行
        win.play(Wait(0.8))   #再び回転する
        sq.update(dt=0, recursive=True)   #手動で一度トリガー（レンダーループ外でのみ必要）
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：赤い正方形が回転アップデータをアタッチした後、4つの段階を経る。

- 最初の `Wait` の間、安定した速度で回転する。
- 2番目の `Wait` の間、`suspend_updating(recursive=True)` の後、完全に停止する（アップデータはまだリストにアタッチされているが、実行されない）。
- `resume_updating` で再開し、3番目の段階で再び回転する。
- 最後に `sq.update(dt=0, recursive=True)` で手動で一度トリガーする（`dt=0` なので目に見える効果はない——このAPIはレンダーループ外での使用のためのもので、ビデオが示すのは通常のリズムを壊さないこと）。

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> 注意:
>
> - 典型的な使用法は、**アニメーション中に** `suspend_updating` してアップデータが補間に干渉しないようにし、終了時に `resume_updating` すること。
> - 再開時には非時間ベースのアップデータが一度 `dt=0` で実行されるため、追従ラベルは即座に正しい位置に戻る。
> - `update` はほとんど必要ない——RTMは毎フレーム自動的に駆動する。

### always (property)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | ターゲットメソッドにそのまま渡されるパラメータ |

> **戻り値**: `_UpdaterBuilder`（アタッチされるとすぐに有効）。`t.always.next_to(sq, UP)` は `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)` と同等。チェーン内の各メソッドは**それぞれ独立した**アップデータ。読み取り専用メソッド（例：`mob.always.get_value(...)`）を書かないこと——パラメータはアタッチ時に一度だけ評価されるため、毎フレーム再計算が必要な値には `add_updater` を使うこと。

#### サンプル: 追従ラベル

1行、`tag.always.next_to(sq, UP, buff=0.3)` が追従を設定する——正方形が動く間、ラベルは常にその上に張り付いている。

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #青い正方形
        self.add(sq)   #シーンに追加
        tag = Text("tag", font_size=28, color=YELLOW)   #追従ラベル
        tag.always.next_to(sq, UP, buff=0.3)   #糖衣構文：add_updater(..., call_updater=True)と同等
        self.add(tag)   #シーンに追加
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #ラベルはずっと追従する
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：1行、`tag.always.next_to(sq, UP, buff=0.3)` が「ラベルは常に正方形の上0.3の位置」というアップデータをアタッチする（アタッチ時に一度実行されるため、最初から正しい位置にある）。1.5秒の間に正方形が右へ動く間、黄色い `tag` はずっと張り付いたままである。これは `add_updater(lambda m: m.next_to(...), call_updater=True)` の糖衣構文である。

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> 注意: `.always.method(...)` のパラメータは**アタッチ時に一度だけ評価**される——`t.always.next_to(sq, UP)` と書くのは問題ない（`sq` は参照なので、実行ごとにその位置が新しく読み取られる）が、パラメータ式を毎フレーム再計算することを期待してはいけない。フレームごとに動的なパラメータには正直に `add_updater(lambda m: m.next_to(target(), UP))` を使うこと。
>
> モジュールレベルの `always` 関数（[アップデータユーティリティ](08b-アップデータユーティリティ-モジュールレベル.md) 参照）とは別物である。

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | `match_updaters` のみ：そのアップデータリストをコピーする（そのオブジェクト自身のもののみ） |

> **戻り値**: 最初の3つはリスト / `bool` を返す（デバッグの神頼み）。`match_updaters` は self を返す。

#### サンプル: クエリとコピー

正方形が回転をアタッチした後、3つのクエリ結果が出力される。赤い点の `match_updaters(square)` がそれらをコピーした後、それも回転する。

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前のmanimウィンドウを「win」という名前のRTMウィンドウにバインド
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #緑の正方形
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #名前を付けておく
        sq.add_updater(spin)   #アタッチ
        self.add(sq)   #シーンに追加
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #赤い点
        d2.match_updaters(sq)   #sqのアップデータリストをコピー（sq自身のもののみ）
        self.add(d2)   #シーンに追加
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #両方とも回転している
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：緑の正方形が時間ベースの `spin` をアタッチした後、3つのクエリがすべて成功する——`get_updaters` の長さは1、`get_time_based_updaters` の長さは1、`has_time_based_updater` は `True`。

右側の赤い点に対する一度の `match_updaters(sq)` が正方形のアップデータリストをコピーし（`d2 updaters = 1`）、それも安定して回転する——2つのオブジェクトは同じ関数オブジェクトを共有し、両方とも正しく回転する。

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> 注意: `match_updaters` は相手の**自身の**リストのみをコピーする（サブオブジェクトには再帰しない）。コピーされるのは関数参照であり——同じ関数が2つのオブジェクトで実行される場合、それぞれが自分の `mob` を受け取るため、クロストークはない。
>
> 「アップデータが実際にアタッチされているか」をデバッグするには、これら3兄弟のプリントだけで十分である。

---

関連: [アップデータユーティリティ（モジュールレベル）](08b-アップデータユーティリティ-モジュールレベル.md) | [ValueTracker](10-ValueTracker-アニメーション可能な数値.md)
