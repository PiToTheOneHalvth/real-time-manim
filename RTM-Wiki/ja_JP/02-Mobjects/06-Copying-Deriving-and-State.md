# コピー、派生、状態

このセクションでは、オブジェクトのコピー、別のオブジェクトへの変形、状態の保存と復元、および `Transform` の背後にある補間と位置合わせのインターフェースについて説明します。

これらのメソッドのうち、`copy`（新しいオブジェクトを返す）と `generate_target`（`self.target` を返す）を除き、すべて self を返し、チェーンできます。

## 引数

### copy

```python
def copy() -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （引数なし） | — | — | ディープコピー（すべてのサブモブジェクトとスタイルを含む） |

> **戻り値**: 新しい独立したオブジェクト。新しいコピーは**自動的にシーンに表示されません** — 手動で `self.add(...)` するか、アニメーションに渡す必要があります。後で元のオブジェクトに変更を加えても、コピーには影響しません。

#### サンプル: ディープコピーで2つが独立したまま

青い正方形が赤い双子にコピーされ、その後元の正方形が緑に変わります。双子は赤のままで、2つが完全に独立していることを示します。

```python
from real_time_manim import Scene, Square, \
    BLUE, RED, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CopyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.6).shift(LEFT * 3.5)   # 元のオブジェクト
        self.add(sq)   # シーンに追加
        twin = sq.copy()   # ディープコピー：自動的にシーンに入らない独立したコピー
        twin.set_color(RED).shift(RIGHT * 2.0)   # コピーを再着色して移動：元のオブジェクトから独立
        self.add(twin)   # コピーをシーンに追加
        win.play(FadeIn(twin), run_time=0.5)   # コピーをフェードイン
        win.play(sq.animate.set_color(GREEN), run_time=0.5)   # 元のオブジェクトを再着色：コピーは全く動かない
        win.play(Wait(0.4))   # 0.4秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：左側の青い正方形はまず `copy()` で双子を作り、その双子はすぐに赤く再着色され、シーンに入る前に右へ移動します（`copy` 自体はシーンに入りません）。

次に**元のオブジェクト**が緑に変わるアニメーションを再生します。右側のコピーはまったく動かず、赤のままです。これが「ディープコピー」の意味です。頂点、色、サブモブジェクトがすべて独立しているため、一方を変更しても他方には影響しません。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-copy.mp4" controls width="560"></video>

> 注意: `copy` は**ディープ**コピーなので、コピーはすべてのアップデーターもクローンします。使用前に `clear_updaters` を呼び出すことを忘れないでください。
>
> 「同期して変化する2つの同一コピー」には参照 / `VGroup` を使用してください。`copy` は独立した変更が必要な場合にのみ使用してください。

### become

```python
def become(mobject: Mobject, match_height: bool = False, match_width: bool = False,
           match_depth: bool = False, match_center: bool = False,
           stretch: bool = False) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 対象の形状 |
| `match_height` / `match_width` / `match_depth` | `bool` | `False` | **自分自身の**高さ/幅/奥行きを維持（対象を比例してスケーリング） |
| `match_center` | `bool` | `False` | 自分自身の中心位置を維持（そうでなければ対象の位置も引き継ぐ） |
| `stretch` | `bool` | `False` | 3つの `match_*` を無視し、対象を**3次元それぞれに沿って**自分自身の高さ/幅/奥行きに伸縮させる（歪ませる） |

> **戻り値**: self。`become` は形状を**即座に**変更します。直接呼び出すとトランジションはありません。`.animate` を付けた場合のみアニメーションになります。

#### サンプル: `become` の位置と `stretch`

円はまず右側の長方形に直接 `become` します（形状と位置の両方が移動します）。次に左側の小さな円に `match_center=True, stretch=True` を付けて `become` します。小さな円は 3.0×1.4 の楕円に引き伸ばされ、位置はそのままです。

```python
from real_time_manim import Scene, Circle, Rectangle, \
    ORANGE, PURPLE, TEAL, RIGHT, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BecomeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        circ = Circle(radius=0.9, color=ORANGE, fill_opacity=0.7)   # 円
        self.add(circ)   # シーンに追加
        rect = Rectangle(width=3.0, height=1.4, color=PURPLE, fill_opacity=0.7).shift(RIGHT * 3.2)   # 対象の長方形は右側
        win.play(circ.animate.become(rect), run_time=0.6)   # 形状と位置が対象のものに変わる
        print("after become: width =", round(circ.width, 2), "position =", circ.get_center().round(2))   # 3.0、右に移動
        dot = Circle(radius=0.3, color=TEAL).shift(LEFT * 3.2)   # 対象の小さな円は左側
        win.play(circ.animate.become(dot, match_center=True, stretch=True),
                 run_time=0.5)   # stretch は対象を自分の 3.0×1.4 に引き伸ばす（小さな円→楕円）、match_center は位置をそのまま維持
        print("after stretch+center:", round(circ.width, 2), round(circ.height, 2), circ.get_center().round(2))   # 3.0 1.4、位置は変わらない
        win.play(Wait(0.4))   # 0.4秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：オレンジ色の円の最初の `become(rect)` では、頂点と色がすべて右側の紫色の長方形に置き換わり、**位置**さえも移動します（コンソール出力 `width=3.0`、中心が右に移動）。

2回目の呼び出しでは `match_center=True, stretch=True` を組み合わせます。`stretch` は対象の小さな円を**自分自身の現在の 3.0×1.4** に沿って楕円に引き伸ばし、`match_center` は位置をその場に固定します。その結果、左側の小さな円の対象は右上に位置するティール色の楕円になります。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-become.mp4" controls width="560"></video>

> 注意: `stretch=True` の場合、**3次元すべて**が自分自身に一致するように引き伸ばされ、3つの `match_*` は効果がなくなります（ソースコードでは `stretch` 分岐がそれらを完全に上書きします）。`stretch` がない場合、`match_*` は対象を**比例して**スケーリングします。
>
> `become` を直接呼び出すと即座にジャンプします。トランジションには `animate.become(...)` または `Transform` を使用してください。

### save_state / restore

```python
def save_state() -> Self
def restore() -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （どちらも引数を取らない） | — | — | 前者は位置/サイズ/色/構造を `self.saved_state` に保存し、後者は `become(saved_state)` で復元する |

> **戻り値**: self。事前の保存なしに `restore` を呼び出すとエラーになります。`save_state` を繰り返し呼び出してスナップショットを上書きできます。

#### サンプル: 保存と復元

左上の正方形はまず `save_state` で保存し、その後拡大され、緑色になり、右に移動します。そして `animate.restore()` で保存時の状態に完全に戻ります。

```python
from real_time_manim import Scene, Square, \
    BLUE, GREEN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class SaveRestoreDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        sq = Square(color=BLUE, side_length=1.4, fill_opacity=0.7).shift(LEFT * 3.0)   # 青い正方形
        self.add(sq)   # シーンに追加
        sq.save_state()   # 位置/サイズ/色/構造を saved_state に保存
        win.play(sq.animate.scale(1.8).set_color(GREEN).shift(RIGHT * 3.0), run_time=0.7)   # 拡大、緑色、右に移動
        win.play(sq.animate.restore(), run_time=0.6)   # 保存時の状態に復元
        win.play(Wait(0.4))   # 0.4秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：左側の青い正方形はまず `save_state()` で全体を保存します（「位置、サイズ、色、頂点構造」）。次に、同じ `animate` チェーンに3つの変更（1.8倍に拡大、緑色に変更、右に3移動）を積み重ねて一気に変更します。最後に `sq.animate.restore()` が復元アニメーションを再生し、サイズ、色、位置が保存した瞬間の状態に戻ります。これは「出かけて遊んで、ワンクリックで家に帰る」という標準的なパターンです。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-save_restore.mp4" controls width="560"></video>

> 注意: `save_state` は**参照スタイルのスナップショット**（`become` のセマンティクス）なので、構造の変更も復元されます。スナップショットなしで `restore()` を呼び出すと即エラーになるため、条件分岐内でギャンブルしないでください。複数回の `save_state` 呼び出しは古いスナップショットを上書きします。複数のスロットが必要な場合は、自分で複数のコピーを保持してください。

### generate_target

```python
def generate_target(use_deepcopy: bool = False) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `use_deepcopy` | `bool` | `False` | `True` は `deepcopy` を使用し、デフォルトでは `copy()` を使用する |

> **戻り値**: `self.target` スナップショット自体（self ではありません！）。`MoveToTarget` アニメーションと組み合わせて「オブジェクトをそれに変える」ことができます。ターゲット状態では位置、サイズ、色、サブモブジェクトなど何でも変更できます。

#### サンプル: `generate_target` + `MoveToTarget`

黄色の正方形がターゲットスナップショットを生成します。スナップショットを右に移動し、拡大し、再着色し、`MoveToTarget` がオブジェクトがそれに変わるアニメーションを再生します。

```python
from real_time_manim import Scene, Square, \
    YELLOW, TEAL, LEFT, RIGHT, MoveToTarget
from real_time_manim.vulkan_bind import MLWindow, Wait

class TargetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        sq = Square(color=YELLOW, side_length=1.2).shift(LEFT * 3.5)   # 黄色の正方形
        self.add(sq)   # シーンに追加
        sq.generate_target(use_deepcopy=False)   # self.target スナップショットを生成（オブジェクト自体は消えない）
        sq.target.shift(RIGHT * 3.0).scale(1.6).set_color(TEAL)   # スナップショット上でターゲット形状を配置
        win.play(MoveToTarget(sq), run_time=0.7)   # オブジェクトをターゲット形状にアニメーション
        win.play(Wait(0.4))   # 0.4秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：`generate_target()` の後、黄色の正方形は追加の `self.target` スナップショットを保持します（オブジェクト自体はまだ画面上にあります）。**スナップショット**に直接好きな変更を加えます（右に3移動、1.6倍に拡大、ティール色に再着色）。最後に `MoveToTarget(sq)` がオブジェクトが「ターゲット状態へ移行する」アニメーションを再生します。`Transform(object, copy)` よりも直感的です。ターゲット状態は自由に編集できる単なるスナップショットです。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-target.mp4" controls width="560"></video>

> 注意: `generate_target` は self ではなく `self.target` を返します（直接代入するとオブジェクトが入れ替わってしまうため、チェーン書き込みには注意）。`use_deepcopy=True` はさらに深く（不変属性も含めて）コピーします。通常はデフォルトの `copy()` で十分です。

### interpolate

```python
def interpolate(self, starting_mobject: Mobject, target_mobject: Mobject,
                alpha: float, *args, **kwargs) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `starting_mobject` / `target_mobject` | `Mobject` | — | 開始状態 / 終了状態 |
| `alpha` | `float` | — | 0 = 開始、1 = 終了 |
| `*args` / `**kwargs` | `Any` | — | 内部の Manim オリジナルに転送されます。`path_func`（`straight_path()`、`arc_path` ファミリー）は引き続き機能します |

> **戻り値**: self。`Transform` の下層で、オブジェクトを `alpha` における2つの状態の補間状態に**即座に**変化させます。RTM は元のメソッドを `compat.py` で `original_interpolate` にリネームし、ラップします。点の数が一致しない場合は自動的に `align_points` が呼ばれます（元の `path_func` のアーク動作は変更されません）。

#### サンプル: 補間状態を手動で取得する

緑の正方形は開始状態と終了状態のコピーをそれぞれ保持します。`interpolate(s1, s2, 0.5)` で即座に中間状態を取得し、その後 `become(s2)` で終了状態と比較します。

```python
from real_time_manim import Scene, Square, \
    GREEN, RIGHT, PI, straight_path
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        sq = Square(color=GREEN, side_length=1.2)   # 緑の正方形
        self.add(sq)   # シーンに追加
        win.play(Wait(0.4))   # 開始状態を見る
        s1 = sq.copy()   # 開始状態
        s2 = sq.copy().shift(RIGHT * 2.5).scale(1.5).rotate(PI / 4)   # 終了状態
        sq.interpolate(s1, s2, 0.5, path_func=straight_path())   # alpha=0.5 の補間状態を直接取得（即座に）
        win.play(Wait(0.5))   # 中間状態を見る
        win.play(sq.animate.become(s2), run_time=0.4)   # 比較のため終了状態へアニメーション
        win.play(Wait(0.3))   # 0.3秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：キャンバス中央の緑の正方形はまず0.4秒停止します（開始状態）。次に2つの `copy` が開始状態と終了状態（右に2.5移動、1.5倍拡大、45°回転）を定義します。`interpolate(s1, s2, 0.5, straight_path())` は**即座に**ちょうど中間の位置に配置します（位置、サイズ、角度すべてが中間点）。最後に `animate.become(s2)` で終了状態へアニメーションし、「中間状態」と「終了状態」の位置の違いを比較しやすくします。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-interpolate.mp4" controls width="560"></video>

> 注意:
>
> - `interpolate` は**即時**関数です（1フレームで完了します）。連続的なトランジションには、1フレームごとにそれを呼び出す `Transform` / `MoveToTarget` に渡してください。
> - 3つのオブジェクト間で点の数が一致しないとエラーが発生します。形状間で補間する前に `align_points` を呼び出してください（下記参照）。
> - `alpha` は0–1を超えてもかまいません（外挿）が、一般的には非推奨です。

### match_dim_size / match_width / match_height / match_depth

```python
def match_dim_size(mobject: Mobject, dim: int, **kwargs: Any) -> Self
def match_width(mobject: Mobject, **kwargs: Any) -> Self
def match_height(mobject: Mobject, **kwargs: Any) -> Self
def match_depth(mobject: Mobject, **kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 参照オブジェクト |
| `dim` | `int` | — | `match_dim_size` のみ: `0` 幅、`1` 高さ、`2` 奥行き |
| `**kwargs` | `Any` | — | `rescale_to_fit` に渡されます（例: `stretch=True`） |

> **戻り値**: self。デフォルトでは参照と同じサイズに**比例して**スケーリングします（`match_width` は幅と高さを一緒に変更します）。`stretch=True` はその次元のみを調整します。

#### サンプル: 比例マッチング vs ストレッチマッチング

灰色の長方形が定規の役割をします。青い正方形の `match_width` は同じ幅になるように比例してスケーリングし（高さも2.6になります）、赤い正方形の `match_dim_size(ref, 1, stretch=True)` は高さのみを一致するように押しつぶします。

```python
from real_time_manim import Scene, Rectangle, Square, \
    BLUE, RED, GREY, UP, LEFT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchSizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        ref = Rectangle(width=2.6, height=1.0, color=GREY, fill_opacity=0.5).shift(UP * 1.6)   # 参照の長方形
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.0)   # 比例比較用
        m2 = Square(color=RED, side_length=1.8).shift(LEFT * 1.0)   # ストレッチ比較用
        self.add(ref, m1, m2)   # シーンに追加
        win.play(m1.animate.match_width(ref), run_time=0.5)   # 参照の幅に比例してスケーリング
        print("after match_width:", round(m1.width, 2), round(m1.height, 2))   # 2.6 2.6
        win.play(m2.animate.match_dim_size(ref, 1, stretch=True), run_time=0.5)   # match_dim_size: dim=1、この次元のみ押しつぶす
        print("after match_dim_size:", round(m2.width, 2), round(m2.height, 2))   # 1.8 1.0
        m2.match_depth(ref)   # match_depth: 平面オブジェクトでは安全な no-op（全次元長が0）
        print("after match_depth:", round(m2.width, 2), round(m2.height, 2))   # 変更なし
        win.play(Wait(0.4))   # 0.4秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：灰色の長方形（2.6×1.0）が定規の役割をします。

- 青い正方形の `match_width(ref)` は幅2.6に**比例して**スケーリングするため、高さも2.6になります（コンソール出力 `2.6 2.6`）。
- 赤い正方形の `match_dim_size(ref, 1, stretch=True)` — `dim=1` は高さを意味し、`stretch=True` はその次元のみを押しつぶして、1.8の正方形を平らな1.8×1.0のバーに変えます。
- 最後に `match_depth` は平面オブジェクトに対して安全な何もしない操作です（幅は変更されません）。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_size.mp4" controls width="560"></video>

> 注意: このファミリーは `rescale_to_fit` の「他人を定規として使う」バージョンです。`match_width` は `rescale_to_fit(reference.width, 0)` と同等です。`match_width` / `match_height` はデフォルトで比例します。単一の次元を強制するには明示的に `stretch=True` を渡す必要があります。

### match_coord / match_x / match_y / match_z / match_points / align_points

```python
def match_coord(mobject: Mobject, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def match_x(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_y(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_z(mobject: Mobject, direction: Vector3DLike = ORIGIN) -> Self
def match_points(mobject: Mobject, copy_submobjects: bool = True) -> Self
def align_points(mobject: Mobject) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 参照オブジェクト |
| `dim` | `int` | — | `match_coord` のみ: `0`/`1`/`2` |
| `direction` | vector | `ORIGIN` | 自分自身のどの基準点で位置合わせするか（`DOWN` = 下端を合わせる） |
| `copy_submobjects` | `bool` | `True` | シグネチャ互換性のために保持されている引数 |

> **戻り値**: self。`match_coord` は1つの次元に沿って自分自身の基準点座標を参照オブジェクトのものに設定します（`match_x` などはその糖衣構文です）。`match_points` は**頂点をそのままコピー**します（形状とサイズが参照のものになります）。`align_points` は**頂点数**のみを揃えます（`Transform` 補間の前提条件）が、見た目は変えません。

#### サンプル: 座標マッチング、頂点コピー、点数の位置合わせ

灰色の円が参照として機能します。青い正方形の `match_x`（x座標を合わせる）、赤い正方形の `match_coord(ref, 1, direction=DOWN)`（下端を合わせる）、小さな円の `match_points(ref)` がそれを参照と同じ円に変え、その後 `align_points` が両方の点数を出力します。

```python
from real_time_manim import Scene, Circle, Square, \
    BLUE, RED, TEAL, GREY, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class MatchPosDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の Manim ウィンドウを "win" という名前の RTM ウィンドウにバインドする
        ref = Circle(radius=0.8, color=GREY, fill_opacity=0.5).shift(UP * 1.5 + RIGHT * 2.0)   # 参照の円
        m1 = Square(color=BLUE, side_length=1.0).shift(LEFT * 3.5 + DOWN * 1.5)   # x位置合わせ比較用
        m2 = Square(color=RED, side_length=1.0).shift(LEFT * 1.5 + DOWN * 1.5)   # y下端位置合わせ比較用
        self.add(ref, m1, m2)   # シーンに追加
        win.play(m1.animate.match_x(ref), run_time=0.5)   # match_x: x座標を参照の中心に合わせる
        win.play(m2.animate.match_coord(ref, 1, direction=DOWN), run_time=0.5)   # match_coord: dim=1、下端で合わせる
        print("ref centre =", ref.get_center().round(2), "| m1 centre =", m1.get_center().round(2))   # xが同じ
        mp = Circle(color=TEAL, radius=0.4).shift(LEFT * 3.5 + UP * 1.5)   # 変形させる円
        self.add(mp)   # シーンに追加
        win.play(mp.animate.match_points(ref), run_time=0.5)   # match_points: 参照の頂点をそのままコピー（形状とサイズが変わる）
        print("after match_points width =", round(mp.width, 2))   # 1.6、参照と一致
        mp.align_points(ref)   # align_points: 頂点数を揃える（補間の前提条件）
        print("points after align_points =", mp.get_num_points(), ref.get_num_points())   # 両方同じ
        win.play(Wait(0.4))   # 0.4秒待つ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：右上の灰色の円が参照として機能します。

- 青い正方形の `match_x(ref)` は x 座標だけを円の中心に合わせて移動します（y は動きません）。
- 赤い正方形の `match_coord(ref, 1, direction=DOWN)` は `DOWN` 基準点を使って y を合わせます。**下端**が円の下端に揃います（コンソールには両方の中心の x/y がチェック用に出力されます）。
- 左上の小さな円は参照の半径の半分しかありませんが、`match_points(ref)` は参照の**頂点配列**を丸ごとコピーするため、小さな円は即座に参照と同じ円になります（幅1.6）。
- `align_points(ref)` は両側の頂点数を揃え、それぞれ32点を出力します。これは `Transform` が形状間で補間する前に行うことと正確に同じです。

<video src="../../en_US/02-Mobjects/assets/RTM output/06-Copying-Deriving-and-State-match_pos.mp4" controls width="560"></video>

> 注意:
>
> - `match_coord` は**1つの次元**の座標を揃えます。全体の位置ではありません。
> - `match_points` は**すべての頂点**をコピーします（色構造以外のすべて）。そのため、円は相手の円を正確に引き継ぎます。
> - `align_points` は点数の一致のみを保証します。途中で塗りつぶしの不一致がフラッシュすることがあるため、通常はアニメーションの前段階としてのみ使用されます。

---

関連: [animate 構文](07-animate-Syntax.md) | [アップデーター](08-Updaters.md)