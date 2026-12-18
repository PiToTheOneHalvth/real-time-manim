# LinearTransformationScene

教育用のシーンで、独自のグリッド（変形される背景のグレーグリッドと手前のティールグリッド）、基底ベクトル `î`/`ĵ`、ラベルシステムを備え、`apply_*` 系メソッドを使って行列/関数変換アニメーションを再生します。グリッドを変形させずにベクトルだけを描画したい場合は、[VectorScene](04-VectorScene.md) を使用してください。

RTM ではすべて動作確認済みです（コンストラクタのスイッチ、4 種類の `apply_*`、自動書き換え変換ラベル）。

## パラメータ

### class LinearTransformationScene

```python
def __init__(self, include_background_plane: bool = True, include_foreground_plane: bool = True, background_plane_kwargs: dict[str, Any] | None = None, foreground_plane_kwargs: dict[str, Any] | None = None, show_coordinates: bool = False, show_basis_vectors: bool = True, basis_vector_stroke_width: float = 6, i_hat_color: ParsableManimColor = X_COLOR, j_hat_color: ParsableManimColor = Y_COLOR, leave_ghost_vectors: bool = False, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `include_background_plane` | `bool` | `True` | グレーの背景グリッドを追加するかどうか。これだけをオフにしても**フレーム内にグリッドが残ります**（手前のプレーンにも独自のグリッドがあるため）。完全に消すには次の行もオフにする必要があります（サンプル 1、3 番目のクリップ） |
| `include_foreground_plane` | `bool` | `True` | 変形されるティール色の手前グリッドを追加するかどうか。オフにすると `self.plane` が `None` になり、`apply_*` は基底ベクトルのみを変形します |
| `background_plane_kwargs` | `dict \| None` | `None`（組み込みのグレー細線スタイル） | 背景 `NumberPlane` のパラメータを上書きします。通常は空のままにします |
| `foreground_plane_kwargs` | `dict \| None` | `None`（組み込みの `x/y_range=±frame_width`、`faded_line_ratio=1`） | 手前 `NumberPlane` のパラメータを上書きします。通常は空のままにします |
| `show_coordinates` | `bool` | `False` | 背景グリッドに目盛りの数字を表示します。**`True` を受け付けます**（サンプル 1、2 番目のクリップ） |
| `show_basis_vectors` | `bool` | `True` | `î`/`ĵ` を表示するかどうか。**`False` を受け付けて基底ベクトルを非表示にします** |
| `basis_vector_stroke_width` | `float` | `6` | 基底ベクトルのストローク幅。[VectorScene](04-VectorScene.md) と同じパラメータです |
| `i_hat_color` | `ParsableManimColor` | `X_COLOR`（`GREEN_C`） | `î` の色。**任意の色を受け付けます** |
| `j_hat_color` | `ParsableManimColor` | `Y_COLOR`（`RED_C`） | `ĵ` の色。**任意の色を受け付けます** |
| `leave_ghost_vectors` | `bool` | `False` | 変換後の基底ベクトルの「ゴースト」を古い位置に残します。**`True` を受け付けます**（サンプル 1、4 番目のクリップ） |
| `**kwargs` | `Any` | — | `VectorScene.__init__` → `Scene.__init__` に転送されます（[シーンの基本](../シーン/01-シーンの基本.md) 参照） |

> **戻り値**: なし（インスタンスを構築します）。グリッドと基底ベクトルはシーン開始時に `setup()` によって自動的に追加され、`construct` 内で使用可能になります。

#### サンプル: コンストラクタパラメータの変更

4 つのクリップで、コンストラクタパラメータを一段階ずつ変更します：デフォルトのステージング、`show_coordinates=True`、両方のプレーンをオフ（基底ベクトルのみ）、そして `leave_ghost_vectors=True`（1 回のせん断でゴーストを確認）。

```python
from real_time_manim import LinearTransformationScene, Text, \
    Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorBase(LinearTransformationScene):
    KW = {}            # サブクラスは LinearTransformationScene.__init__ に渡すコンストラクタパラメータをここに入力します
    LABEL = ""         # サブクラスはこのクリップのタイトルテキストを入力します
    NOTE = ""          #subclasses fill in what to look at
    TRANSFORM = False  # True のサブクラスは最後に 1 回せん断を再生します

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # "KW" のキーを LinearTransformationScene.__init__ に渡します

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        self.play = win.play   # apply_* は内部で self.play を呼ぶので、まずウィンドウに接続
        cap = Text(self.LABEL, font_size=26, color=YELLOW)   # 上部タイトルに現在のコンストラクタパラメータを表示
        cap.to_edge(UP)   # タイトルをフレーム上部へ
        cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
        cap.set_z_index(10, family=True)
        self.add(cap)   # シーンに追加（setup が自動的にグリッドと基底ベクトルを追加）
        if self.NOTE:
            note = Text(self.NOTE, font_size=22, color=GREY_B).next_to(cap, DOWN, buff=0.25)   #second line: what this option changes
            note.add_background_rectangle(color="#000000", opacity=1.0, buff=0.1)
            note.set_z_index(10, family=True)
            self.add(note)
        win.play(Wait(2.1))   #hold 2.1s to see the default stage
        if self.TRANSFORM:
            self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # 1 回の水平せん断: これでゴーストスイッチが見える
            win.play(Wait(1.6))   # 1.6 秒停止してゴーストを確認
        win.close()   # RTM ウィンドウを閉じる








```

このコードの動作: 基底クラスがコンストラクタパラメータを `KW` dict に集めて `LinearTransformationScene.__init__` に渡し、4 つのサブクラスがそれぞれ 1 段階ずつ変更します。

- 1 つ目は何も渡さず、デフォルトのステージング（グレー背景グリッド + ティール手前グリッド + 緑 `î`/赤 `ĵ`）を表示
- 2 つ目は `show_coordinates=True` で、背景グリッドに目盛り数字が付く
- 3 つ目は両方のプレーンをオフにして、フレーム内に 2 本の基底ベクトルだけが残る（最も対照的）
- 4 つ目は `leave_ghost_vectors=True` で、最後に 1 回水平せん断した後、基底ベクトルが古い位置にゴーストを残す

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-ctor.mp4" controls width="560"></video>

> 注意: **背景プレーンのみをオフにしてもフレーム内にグリッドが残ります**（ティール手前プレーンに独自のグリッド線があるため）。完全に消すには両方のパラメータをオフにする必要があり、それが 3 番目のクリップの存在理由です。ゴーストは**基底ベクトル**にのみ適用され（グリッドはゴーストを残しません）、「変換が発生したとき」だけ現れるので、静的なセットアップでは何も見えません。`show_coordinates` の数字は背景プレーンに描かれるため、そのプレーンをオフにすると自然に消えます。

### apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose

4 つの線形変換エントリポイントで、手前グリッド、基底ベクトル、`moving_vectors`（単位正方形を含む）に作用します：

- `apply_matrix` は行列 M を適用
- `apply_inverse` は M の逆行列を適用（元に戻す）
- `apply_transposed_matrix` は M を受け取り、実際にはその転置を適用
- `apply_inverse_transpose` は転置の逆行列を適用

```python
def apply_matrix(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse(self, matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_transposed_matrix(self, transposed_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
def apply_inverse_transpose(self, t_matrix: np.ndarray | list | tuple, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list \| tuple` | — | 2×2 行列（リストでも可）。**任意の可逆行列を受け付けます**。`apply_inverse` は行列が可逆である必要があります（特異行列では例外が発生） |
| `transposed_matrix` / `t_matrix` | `np.ndarray \| list \| tuple` | — | 上記と同じ。渡すのは「転置前の」元の行列で、実際に適用されるのはその転置です（サンプルで `[[1,1],[0,1]]` を渡すと実際は縦せん断） |
| `**kwargs` | `Any` | — | `self.play` に転送されます：`run_time`（サンプルでは `1.2`）、`path_arc` など。`path_arc` は**play レベル**の伝播で渡ります（manim の `apply_transposed_matrix` がそのように書かれているため）。2026-10-17 以前の RTM の `win.play()` は `run_time`/`rate_func` のみ転送してこれを飲み込んでいましたが、現在は修正済み（`Transform.path_arc` の setter が `path_func` を再構築） |

> **戻り値**: なし（内部で `self.play` 経由でアニメーションを再生するため、RTM では先に `self.play = win.play` を設定する必要があります）。

#### サンプル: apply ファミリーの変更

1 つのせん断行列が 4 段階を巡回します：適用（水平せん断）→ 逆行列で元に戻す → 転置（縦せん断になる）→ 逆転置で元に戻す。連続 4 回の再生で、グリッドの変化方向が目に見えます。

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 上のキャプションテキストをアニメーション時間を消費せずに即座に交換
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ApplyDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        self.play = win.play   # 各 apply_* は内部で self.play を呼ぶので、まずウィンドウに接続
        cap = Text("", font_size=26, color=YELLOW)   # 上部キャプションテキスト（後で内容交換）
        cap.to_edge(UP)   # タイトルをフレーム上部へ
        self.add(cap)   # シーンに追加

        say(cap, "apply_matrix([[1, 1], [0, 1]])")
        self.apply_matrix([[1, 1], [0, 1]], run_time=2.0)   # 水平せん断：グリッド全体が右上に傾く
        win.play(Wait(1.0))   # 1.0 秒停止

        say(cap, "apply_inverse([[1, 1], [0, 1]])")
        self.apply_inverse([[1, 1], [0, 1]], run_time=2.0)   # M の逆行列を適用して前のステップを元に戻す
        win.play(Wait(1.0))   # 1.0 秒停止

        say(cap, "apply_transposed_matrix([[1, 1], [0, 1]])")
        self.apply_transposed_matrix([[1, 1], [0, 1]], run_time=2.0)   # M を渡し、その転置を適用（縦せん断）
        win.play(Wait(1.0))   # 1.0 秒停止

        say(cap, "apply_inverse_transpose([[1, 1], [0, 1]])")
        self.apply_inverse_transpose([[1, 1], [0, 1]], run_time=2.0)   # 逆転置を適用して元のグリッドへ
        win.play(Wait(1.6))   # 1.6 秒停止して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 1 つの行列 `[[1, 1], [0, 1]]` で全ループを巡回します。

- (1) `apply_matrix` がグリッドを水平にせん断（x 方向を傾ける）
- (2) `apply_inverse` がそれを逆変換して直交グリッドに戻す
- (3) `apply_transposed_matrix` が転置を適用し、グリッドが縦せん断に変わる（(1) と視覚的に異なる）
- (4) `apply_inverse_transpose` が逆転置を適用して再び元のグリッドに戻る

4 つのメソッドの「作用方向」を 1 画面で順に比較できます。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-apply.mp4" controls width="560"></video>

> 注意: `apply_transposed_matrix` / `apply_inverse_transpose` の引数は**元の行列**（メソッドが内部で転置する）なので、既に転置された行列を渡さないでください。`apply_inverse` は特異行列（行列式 0）に対して即座に `LinAlgError` を発生させます。`run_time` は `self.play` に転送され、4 つのメソッドすべてに渡せます。

### apply_nonlinear_transformation / apply_function

2 つの非線形エントリポイント：前者はまず手前グリッドを細分し（`prepare_for_nonlinear_transform`）、その後関数を適用（曲線部が滑らかな線になります）。後者は点ごとに関数を適用します（単純なストレッチに適しています）。

```python
def apply_nonlinear_transformation(self, function: Callable[[np.ndarray], np.ndarray], **kwargs: Any) -> None:
def apply_function(self, function: MappingFunction, added_anims: list[Animation] = [], **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | — | 点変換関数：`[x, y, z]` を受け取り、**3 成分を返す必要があります** `np.array([x', y', z'])`（`p[2]` を落とさないこと）。**任意の点ごとの関数を受け付けます** |
| `added_anims` | `list[Animation]` | `[]` | `apply_function` のみ：変換と同時に再生する他のアニメーション |
| `**kwargs` | `Any` | — | `self.play` に転送されます：`run_time`（サンプルでは `1.6`）など |

> **戻り値**: なし（内部で `self.play` 経由でアニメーションを再生します）。

#### サンプル: 非線形変換の変更

2 つの点ごと関数を連続再生します：`swirl`（原点から離れるほど回転）と `squash`（`tanh` で垂直に押しつぶし、有界に保つ）。

```python
import math
import numpy as np

from real_time_manim import LinearTransformationScene, Text, \
    UP, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 上のキャプションテキストをアニメーション時間を消費せずに即座に交換
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class NonlinearDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        self.play = win.play   # 各 apply_* は内部で self.play を呼ぶので、まずウィンドウに接続
        cap = Text("", font_size=26, color=YELLOW)   # 上部キャプションテキスト（後で内容交換）
        cap.to_edge(UP)   # タイトルをフレーム上部へ
        self.add(cap)   # シーンに追加
        self.add_unit_square(animate=False)   # 単位正方形を追加して曲がりを分かりやすくする

        def swirl(p):   # 原点からの距離に比例して回転: 遠いほど大きく回る
            x, y = p[0], p[1]
            a = 0.5 * math.hypot(x, y)   # 半径 1 あたり 0.5 ラジアン回転
            c, s = math.cos(a), math.sin(a)
            return np.array([x * c - y * s, x * s + y * c, p[2]])

        def squash(p):   # 垂直に押しつぶす: x 軸から離れるほど強く圧縮
            return np.array([p[0], 3.0 * math.tanh(p[1] / 3.0), p[2]])   # tanh で有界に保つ

        say(cap, "apply_nonlinear_transformation(swirl)")
        self.apply_nonlinear_transformation(swirl, run_time=2.5)   # まず平面を細分し、その後関数を適用
        win.play(Wait(1.2))   # 1.2 秒停止

        say(cap, "apply_function(squash)")
        self.apply_function(squash, run_time=2.5)   # 関数をすべての点に直接適用
        win.play(Wait(1.6))   # 1.6 秒停止して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず参照用に単位正方形を画面に置き、次に (1) `apply_nonlinear_transformation(swirl)` — すべての点が原点を中心に `0.5 × 半径` ラジアン回転し、グリッド全体が渦巻き状にねじれ、正方形は曲線の辺に変形します。(2) `apply_function(squash)` — y 座標が `3·tanh(y/3)` を通るため、x 軸から離れるほど強く圧縮され（遠くのグリッド線は密集した縞になり、中心はそのまま）、正方形は横に平たくなります。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-nonlinear.mp4" controls width="560"></video>

> 注意: 関数のシグネチャは `p -> np.array([x', y', z'])` で、戻り値は**必ず 3 成分を持つ必要があります**（`p[2]` は z 成分。そのままコピーしてください）。2 成分を返すと形状エラーが発生します。
>
> `apply_nonlinear_transformation` は最初にグリッドを細分し（線が滑らか、フレームが重い）、`apply_function` は点ごとに処理します（`squash` のような穏やかな変換に向いています）。両方とも手前グリッド、基底ベクトル、単位正方形、`moving_vectors` に同時に作用します。

### add_title / get_unit_square / add_unit_square

```python
def add_title(self, title: str | MathTex | Tex, scale_factor: float = 1.5, animate: bool = False) -> Self:
def get_unit_square(self, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, opacity: float = 0.3, stroke_width: float = 3) -> Rectangle:
def add_unit_square(self, animate: bool = False, **kwargs: Any) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `title` | `str \| MathTex \| Tex` | — | タイトル内容。`str` は `Tex` で組版され、自動的に背景バーが付き、手前レイヤーに参加します |
| `scale_factor` | `float` | `1.5` | `str` タイトルのみのスケール（既に `Mobject` の場合は無視）。タイトルは `to_edge(UP)` で**フレーム上部**に固定され、上部のコンテンツを押しのけます（サンプル 4 でキャプションテキストを下部に置くのはそのため） |
| `animate` | `bool` | `False` | `True` にすると内部で `Write` を再生します（RTM では先に `self.play = win.play` を設定） |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | `get_unit_square` のみ：正方形の色 |
| `opacity` | `float` | `0.3` | `get_unit_square` のみ：塗りの不透明度 |
| `stroke_width` | `float` | `3` | `get_unit_square` のみ：ストローク幅 |
| `**kwargs` | `Any` | — | `add_unit_square` のみ：アニメーションに転送（`run_time` など） |

> **戻り値**: `add_title` / `add_unit_square` は `Self` を返します（既にシーンにあり、変形可能として登録済み）。`get_unit_square` は `Rectangle` を構築するだけです。

### add_vector / write_vector_coordinates / add_transformable_label

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = False, **kwargs: Any) -> Arrow:
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def add_transformable_label(self, vector: Vector, label: MathTex | str, transformation_name: str | MathTex = "L", new_label: str | MathTex | None = None, **kwargs: Any) -> MathTex:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | 座標リスト（例：`[2, 1]`）または既成の `Arrow`。`moving_vectors` に登録され、`apply_*` で一緒に変形されます |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | `add_vector` のみ：ベクトルの色 |
| `animate` | `bool` | `False` | `add_vector` のみ：`VectorScene` と異なり、**デフォルトではアニメーションを再生しません**。`True` で `GrowArrow` の登場（サンプル 4） |
| `label` | `MathTex \| str` | — | `add_transformable_label` のみ：変換時に自動書き換えされるラベル（サンプルの `w`） |
| `transformation_name` | `str \| MathTex` | `"L"` | `add_transformable_label` のみ：書き換え後のプレフィックス、`w` → `L(w)` |
| `new_label` | `str \| MathTex \| None` | `None`（自動で `L(...)` を構築） | `add_transformable_label` のみ：完全にカスタムな書き換え後ラベル |
| `label_scale_factor` | `float` | `0.8` | `add_transformable_label` のみ：ラベルのスケール |
| `**kwargs` | `Any` | — | `Arrow` / アニメーション / ラベル作成に転送 |

> **戻り値**: `add_vector` は `Arrow` を返します。`write_vector_coordinates` は `Matrix`（列行列、手前レイヤーにも追加）を返します。`add_transformable_label` は `MathTex` を返します。

#### サンプル: 構成の変更

上記のメソッドを連鎖させて 1 つの完全な「線形代数の授業」にします：タイトル → 単位正方形 → ベクトル → 座標行列 → 書き換え可能ラベル → 90° 回転、すべてが連動します。

```python
from real_time_manim import LinearTransformationScene, Text, \
    UP, DOWN, YELLOW, Wait
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # 上のキャプションテキストをアニメーション時間を消費せずに即座に交換
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

def say_low(cap, text):   # ComposeDemo 専用：add_title を上部に置くため、キャプションを下部に配置
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=26, color=YELLOW).to_edge(DOWN))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class ComposeDemo(LinearTransformationScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        self.play = win.play   # add_title / add_unit_square / add_vector は内部で self.play を呼ぶので、まずウィンドウに接続
        cap = Text("", font_size=26, color=YELLOW)   # 上部のタイトル用にスペースを空けるため、キャプションを下部へ
        cap.to_edge(DOWN)   # タイトルをフレーム下部へ
        self.add(cap)   # シーンに追加

        say_low(cap, "add_title('Linear Transformation', animate=True)")
        self.add_title("Linear Transformation",   # 大きな上部タイトル（自動的に背景バーが付き、手前レイヤーに参加）
                       scale_factor=0.9, animate=True)   # animate=True で内部で Write を再生
        self.title.background_rectangle.set_fill(opacity=1.0)
        win.play(Wait(1.3))   # 1.3 秒停止

        say_low(cap, "add_unit_square(animate=True)")
        self.add_unit_square(animate=True)   # 単位正方形を描画（DrawBorderThenFill）
        win.play(Wait(1.0))   # 1.0 秒停止

        say_low(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # ベクトルを追加して moving_vectors に登録
        win.play(Wait(1.2))   # 1.2 秒停止

        say_low(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # 列行列の座標を書き出す
        win.play(Wait(1.2))   # 1.2 秒停止

        say_low(cap, "add_transformable_label(v, 'w', ...)")
        self.add_transformable_label(v, "w",   # 変換時に自動書き換えされるラベル
                                     transformation_name="L",
                                     label_scale_factor=0.8)
        win.play(Wait(1.2))   # 1.2 秒停止

        say_low(cap, "apply_matrix([[0, -1], [1, 0]])  rotate 90°")
        self.apply_matrix([[0, -1], [1, 0]], run_time=2.3)   # 90° 回転：正方形が縦に、ベクトルが左上方向へ、ラベルが行列で書き換え
        win.play(Wait(1.6))   # 1.6 秒停止して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: クリップ全体が「教育要素がどう連携するか」を示します。

- (1) `add_title(..., animate=True)` が上部に大きなタイトルを `Write` します（背景バー付き）
- (2) `add_unit_square(animate=True)` が単位正方形を描画
- (3) `add_vector([2, 1], animate=True)` が黄色のベクトルを `GrowArrow` で伸ばし、`moving_vectors` に登録
- (4) `write_vector_coordinates(v)` が隣に列行列 `★[2, 1]` を書き出す
- (5) `add_transformable_label(v, "w", ...)` が変換で書き換えられるラベルを追加
- (6) `apply_matrix` が 90° 回転 — 正方形が縦になり、ベクトルが左上を向き、`w` ラベルが `L(w)` に書き換えられ、座標行列はそのまま（手前レイヤーは変換に参加しない）

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/05-LinearTransformationScene-compose.mp4" controls width="560"></video>

> 注意: `add_title` はフレーム**上部**に固定されるため、このサンプルではキャプションテキストを下部（`say_low`）に置いています。自分のシーンでも同様にタイトルのためのスペースを確保してください。
>
> `LinearTransformationScene` では、`add_vector` は**デフォルトで `animate=False`**（`VectorScene` の `True` と逆）なので、登場アニメーションには明示的に渡してください。
>
> ラベルの書き換えは `apply_*` の再生中に行われます（動画の最後に `w` → `L(w)`）。列行列は手前レイヤーにあり、**変換と一緒に移動しません**。これは意図的なもので、座標値は変換前のものです。

---

関連: [VectorScene](04-VectorScene.md), [ThreeDScene](02-ThreeDScene-3Dシーン.md), [シーンの基本](../シーン/01-シーンの基本.md)
