# VectorScene

線形代数の教授用シーン。数直線平面上でベクトルを描画し、座標を書き、基底ベクトルにラベルを付ける。グリッド変形の遊びについては [LinearTransformationScene](05-LinearTransformationScene.md) を参照。RTM テストでは、再生可能なアニメーションを持つすべてのメソッドが動作する。

まず、一般的な前提条件が一つある。`add_plane()` が返す平面は**自動的には** `self.plane` に掛けられない。一方、`get_vector` / `add_vector` は `self.plane` を読む必要がある。

そのため、サンプル内の `add_plane` の直後には必ず `self.plane = plane` と書いて手動で掛けており、自分のコードでも同じようにする必要がある。

## 引数

### class VectorScene

```python
def __init__(self, basis_vector_stroke_width: float = 6.0, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `basis_vector_stroke_width` | `float` | `6.0` | 基底ベクトル（`get_basis_vectors` が構築する `i_hat` / `j_hat`）のストローク幅。**正の数を受け付ける**。サンプルでは `6.0` と `2.0` を対比し、小さいほど細くなる |
| `**kwargs` | `Any` | — | `Scene.__init__` に転送される（`random_seed` など。 [シーンの基本](../シーン/01-シーンの基本.md) 参照） |

> **戻り値**: なし（インスタンスを構築する）。

### add_plane / add_axes

```python
def add_plane(self, animate: bool = False, **kwargs: Any) -> NumberPlane:
def add_axes(self, animate: bool = False, color: ParsableManimColor | Iterable[ParsableManimColor] = WHITE) -> Axes:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `True` にすると、`Create` でグリッド描画 / 軸描画の登場を再生する（内部的に `self.play` を使うため、RTM では `self.play = win.play` を先に設定する） |
| `color` | `ParsableManimColor \| Iterable[...]` | `WHITE` | `add_axes` のみ: 軸の色。**任意の色を受け付ける** |
| `**kwargs` | `Any` | — | `add_plane` のみ: `NumberPlane` に転送される（例: `x_range`, `y_range`） |

> **戻り値**: `add_plane` は `NumberPlane` を返す（`self.plane = ...` を手動で忘れないこと）。`add_axes` は `Axes` を返す。

#### サンプル: コンストラクタ引数と `add_plane` の変更

コンストラクタ引数 `basis_vector_stroke_width` だけを入れ替えて同じシーンを2回実行する。まずグリッドを `Create` で描き、次に軸描画に切り替え、最後に基底ベクトルを画面に置いてストローク幅の違いを確認する。

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションを瞬時に置換する
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class PlaneAxesBase(VectorScene):
    STROKE = 6.0   # サブクラスで小さくして基底ベクトルが細くなるのを見る
    TAG = ""       # サブクラスがタイトル用にストローク幅の数値を入れる

    def __init__(self, **kwargs):
        super().__init__(basis_vector_stroke_width=self.STROKE, **kwargs)   # "basis_vector_stroke_width" を VectorScene.__init__ に渡す

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        self.play = win.play   # add_plane / add_axes は内部で self.play を呼ぶので、先にウィンドウへ配線する
        cap = Text("", font_size=28, color=YELLOW)   # 上部のキャプションテキスト（後で内容を差し替える）
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(cap)   # シーンに追加

        say(cap, "add_plane(animate=True)")
        plane = self.add_plane(animate=True)   # Create でグリッド平面を描画
        self.plane = plane   # get_vector / add_vector は self.plane を読むので、手動で掛ける
        win.play(Wait(1.2))   # 1.2秒待機

        say(cap, "add_axes(animate=True, color=WHITE)")
        self.remove(plane)   # グリッドを取り除く
        self.add_axes(animate=True, color=WHITE)   # Create で軸を描画
        win.play(Wait(0.9))   # 0.9秒待機

        say(cap, "get_basis_vectors() stroke=%.1f" % self.STROKE)
        self.add(self.get_basis_vectors())   # i_hat / j_hat を画面上に置く（コンストラクタのストローク幅で）
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTM ウィンドウを閉じる




```

このコードの動作: 最初のクリップ（ストローク幅 6.0）は `add_plane(animate=True)` でグリッドを `Create` し、手動で `self.plane` に掛ける。次にグリッドを取り除いた後、`add_axes(animate=True, color=WHITE)` で軸を描き、最後に既定の `i_hat`/`j_hat` を画面に置く。基底ベクトルの太さはコンストラクタ引数で決まる。2番目のクリップはストローク幅が `2.0` である点以外は一字一句同じで、比較のために2つのクリップが1つの動画に結合される。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-plane.mp4" controls width="560"></video>

> 注意: `self.plane = plane` を忘れないこと（`get_vector` / `add_vector` / `label_vector` はすべてそれを読む）。`add_axes` で軸を描いた後、サンプルでは意図的に `self.remove(plane)` を行ってから描いており、2つのステップがフレーム内で重ならないようにしている。`basis_vector_stroke_width` は `get_basis_vectors()`（およびシーン開始時に自動的に画面に置かれる基底ベクトル）にのみ影響し、軸のストローク幅には影響しない。

### add_vector / get_vector

```python
def add_vector(self, vector: Arrow | Vector3DLike, color: ParsableManimColor | Iterable[ParsableManimColor] = PURE_YELLOW, animate: bool = True, **kwargs: Any) -> Arrow:
def get_vector(self, numerical_vector: Vector3DLike, **kwargs: Any) -> Arrow:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vector` | `Arrow \| Vector3DLike` | — | ベクトル: 座標リスト `[2, 1]` または既製の `Arrow` オブジェクト |
| `color` | `ParsableManimColor \| Iterable[...]` | `PURE_YELLOW` | ベクトルの色。**任意の色を受け付ける** |
| `animate` | `bool` | `True` | `GrowArrow` で登場するかどうか（内部的に `self.play` を使うため、RTM では `self.play = win.play` を先に設定する） |
| `numerical_vector` | `Vector3DLike` | — | `get_vector` のみ: 座標から `Arrow` を構築する |
| `**kwargs` | `Any` | — | `Arrow` / アニメーションに転送される |

> **戻り値**: 両方とも `Arrow` を返す。`add_vector` はそれをシーンに追加し、`moving_vectors` に登録する。一方 `get_vector` は**構築するだけで追加しない**。`self.add` のタイミングは自分で決める。

#### サンプル: `add_vector` / `get_vector` の変更

1つのグリッド上で、`add_vector` が自動的に登場する黄色いベクトルを追加し、`get_vector` が別のベクトルを構築して手動で `self.add` する。

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションを瞬時に置換する
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorAddDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        self.play = win.play   # add_vector は内部で self.play を呼ぶので、先にウィンドウへ配線する
        cap = Text("", font_size=28, color=YELLOW)   # 上部のキャプションテキスト（後で内容を差し替える）
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(cap)   # シーンに追加
        plane = self.add_plane(animate=False)   # グリッドを直接画面に置く
        self.plane = plane   # get_vector / add_vector は self.plane を読むので、手動で掛ける

        say(cap, "add_vector([2, 1], color=YELLOW, animate=True)")
        self.add_vector([2, 1], color=YELLOW, animate=True)   # 座標からベクトルを構築し、GrowArrow で登場
        win.play(Wait(1.5))   # 1.5秒待機

        say(cap, "get_vector([-2, 1]) -> self.add(arrow)")
        arrow = self.get_vector([-2, 1])   # Arrow を構築するだけで、シーンに追加されず、登録もされない
        self.add(arrow)   # いつ追加するかは自分で決める
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: グリッドを画面に置いて `self.plane` に掛けた後、最初に `add_vector([2, 1], animate=True)` を呼ぶ。座標から黄色い矢印を構築し、`GrowArrow` で伸ばす。次に `get_vector([-2, 1])` は白い矢印オブジェクトを構築するだけで、シーンには何も変化がなく、手動で `self.add(arrow)` を呼んだときに現れる。最終的に2つのベクトルが1つのフレームに並び、2つのメソッドの「追加するか、再生するか」の違いを直接示す。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-addvec.mp4" controls width="560"></video>

> 注意: `add_vector` の `animate` は既定で `True`（`get_vector` はアニメーションを一切再生しない）。「先に構築して後で画面に置く」場合は `get_vector` + 自分自身の `self.add` を使う。`color` は座標を渡したとき（既製の `Arrow` ではないとき）にのみ効果がある。両方のメソッドが `self.plane` を読むので、手動で掛けるのを忘れないこと。

### write_vector_coordinates, label_vector, get_vector_label

```python
def write_vector_coordinates(self, vector: Vector, **kwargs: Any) -> Matrix:
def label_vector(self, vector: Vector, label: ManimTextLabel | str, animate: bool = True, **kwargs: Any) -> ManimTextLabel:
def get_vector_label(self, vector: Vector, label: ManimTextLabel | str, at_tip: bool = False, direction: str = "left", rotate: bool = False, color: ParsableManimColor | None = None, label_scale_factor: float = LARGE_BUFF - 0.2) -> ManimTextLabel:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vector` | `Vector` | — | ラベル付け / 座標を書く対象のベクトル（シーン内に既にある `Arrow`） |
| `label` | `ManimTextLabel \| str` | — | ラベルの内容。**1文字は矢印付きの文字として組版される**（サンプルの `v`）。複数文字は通常どおり水平に配置される |
| `animate` | `bool` | `True` | `label_vector` のみ: `Write` で登場するかどうか（内部的に `self.play` を使うため、RTM では `self.play = win.play` を先に設定する） |
| `at_tip` | `bool` | `False` | `get_vector_label` のみ: ラベルを矢印の先端に置く |
| `direction` | `str` | `"left"` | `get_vector_label` のみ: ベクトルのどちら側に置くか。`"left"` / `"right"` |
| `rotate` | `bool` | `False` | `get_vector_label` のみ: ベクトルの方向に沿って傾けるかどうか |
| `color` | `ParsableManimColor \| None` | `None`（ベクトルに従う） | `get_vector_label` のみ: ラベルの色 |
| `label_scale_factor` | `float` | `LARGE_BUFF - 0.2` | `get_vector_label` のみ: ラベルのスケール。サンプルでは `1.0` を使用 |
| `**kwargs` | `Any` | — | `Matrix` / ラベル作成 / アニメーションに転送される |

> **戻り値**: `write_vector_coordinates` は `Matrix`（列行列。前景レイヤーにも追加される）を返す。`label_vector` / `get_vector_label` はラベル mobject を返す。前者はアニメーションを再生して登録し、後者は**構築するだけ**なので、自分で `self.add` する。

#### サンプル: `write_vector_coordinates` / `label_vector` の変更

1つのベクトルが順番に3つのことを行う。列行列 `[2, 1]` を書き、`label_vector` でラベルを付ける（1文字は矢印付きの文字として組版される）、そして `get_vector_label` で先端に別のラベルを構築して手動で追加する。

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションを瞬時に置換する
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class VectorLabelDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        self.play = win.play   # 以下のいくつかのメソッドが内部で self.play を呼ぶので、先にウィンドウへ配線する
        cap = Text("", font_size=28, color=YELLOW)   # 上部のキャプションテキスト（後で内容を差し替える）
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(cap)   # シーンに追加
        plane = self.add_plane(animate=False)   # グリッドを直接画面に置く
        self.plane = plane   # add_vector は self.plane を読むので、手動で掛ける
        v = self.add_vector([2, 1], color=YELLOW, animate=True)   # まずベクトルオブジェクトが必要

        say(cap, "write_vector_coordinates(v)")
        self.write_vector_coordinates(v)   # 列行列 [2, 1] を書き、前景レイヤーに登録
        win.play(Wait(1.5))   # 1.5秒待機

        say(cap, "label_vector(v, 'v')")
        self.label_vector(v, "v")   # Write でベクトルの横にラベルを書く。1文字は矢印文字 v として組版される
        win.play(Wait(1.5))   # 1.5秒待機

        say(cap, "get_vector_label(v, 'w', at_tip=True, ...)")
        lab = self.get_vector_label(   # ラベルを構築するだけでアニメーションは再生しない。すべての引数がここにある
            v, "w", at_tip=True, direction="right",
            rotate=False, color=GREEN, label_scale_factor=1.0)
        self.add(lab)   # 自分でシーンに追加する
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず `[2, 1]` の黄色いベクトルを追加し、その後3つの注釈を順番に表示する。

- (1) `write_vector_coordinates(v)` はベクトルの横に列行列 `★[2, 1]` を書く
- (2) `label_vector(v, "v")` は `Write` でベクトルの横にラベルを書き、1文字 `v` は矢印付きの文字として組版される
- (3) `get_vector_label(v, "w", at_tip=True, ...)` は矢印の先端に緑の `w` を構築するだけで、手動で `self.add` すると現れる

3つの注釈が最終的に画面を共有する。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-labels.mp4" controls width="560"></video>

> 注意: `label_vector` はアニメーションを再生する（既定で `animate=True`）。RTM では先に `self.play = win.play` と書く。`get_vector_label` はアニメーションを再生せず「ビルダー」なので、`self.add` を忘れないこと。1文字 `label` の矢印文字への組版は上流の組版規則であり、レンダリングの問題ではない。
>
> `at_tip=True` はラベルを矢印の先端に置く。近くに行列もある場合はかなり接近するので、間隔を空けるには既定の `at_tip=False` + `direction="left"` を使う。

### get_basis_vectors / get_basis_vector_labels

```python
def get_basis_vectors(self, i_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = X_COLOR, j_hat_color: ParsableManimColor | Iterable[ParsableManimColor] = Y_COLOR) -> VGroup:
def get_basis_vector_labels(self, **kwargs: Any) -> VGroup:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `i_hat_color` | `ParsableManimColor \| Iterable[...]` | `X_COLOR`（すなわち `GREEN_C`） | `î` の色。**任意の色を受け付ける**。サンプルでは標準の `GREEN`（1段階だけ濃い。フレーム内では微妙な違い）に交換する |
| `j_hat_color` | `ParsableManimColor \| Iterable[...]` | `Y_COLOR`（すなわち `RED_C`） | `ĵ` の色。サンプルでは `RED` に交換する |
| `**kwargs` | `Any` | — | `get_basis_vector_labels` のみ: ラベル作成に転送される |

> **戻り値**: 両方とも `VGroup` を返す（構築するだけでシーンに追加しないので、自分で `self.add` する）。ストローク幅はコンストラクタ引数 `basis_vector_stroke_width` で決まる。

#### サンプル: `get_basis_vectors` の変更

1つの画面上で、まず既定色（`X_COLOR` / `Y_COLOR`）の基底ベクトルとラベルを表示し、次に比較のために `GREEN` / `RED` に交換する。

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションを瞬時に置換する
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class BasisDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        cap = Text("", font_size=28, color=YELLOW)   # 上部のキャプションテキスト（後で内容を差し替える）
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(cap)   # シーンに追加
        plane = self.add_plane(animate=False)   # グリッドを直接画面に置く
        self.plane = plane   # ベクトルとは無関係。背景として使うだけ

        say(cap, "get_basis_vectors() default X_COLOR / Y_COLOR")
        basis = self.get_basis_vectors()   # 既定: i_hat は緑（X_COLOR）、j_hat は赤（Y_COLOR）
        labels = self.get_basis_vector_labels()   # i_hat / j_hat 用の MathTex ラベル
        self.add(basis, labels)   # まとめてシーンに追加
        win.play(Wait(1.6))   # 1.6秒待機

        self.remove(basis, labels)   # 既定色の基底ベクトルを取り除く
        say(cap, "get_basis_vectors(i_hat_color=GREEN, j_hat_color=RED)")
        basis2 = self.get_basis_vectors(   # manim の標準 GREEN / RED に交換する（既定値とは異なる）
            i_hat_color=GREEN, j_hat_color=RED)
        self.add(basis2, labels)   # ラベルは再利用。色だけが変わった
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 最初に `get_basis_vectors()` で既定色の `î`/`ĵ`（それぞれ `GREEN_C`/`RED_C`）を呼び、`get_basis_vector_labels()` からの `MathTex` ラベルと一緒に画面に置く。0.9秒後にそれらを取り除き、明示的に渡した `GREEN`/`RED` のバージョンに交換する（ラベルは再利用）。さらに0.9秒観察する。

2つの色ステップは1段階しか違わないため、目での比較は微妙である。はっきりと見える違いを出すには、独自の色（`BLUE`/`ORANGE` など）を渡すとよい。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-basis.mp4" controls width="560"></video>

> 注意: 既定値は `X_COLOR = GREEN_C` と `Y_COLOR = RED_C` で、`GREEN`/`RED` とは1段階しか違わないため、2つのクリップはほとんど同じに見える。はっきりした違いを出すには、強く対比する色に交換する。両方のメソッドは構築するだけでシーンに追加しない。ラベルは `MathTex`（RTM の Typst 変換経路でレンダリングされる）であり、ストローク幅は `basis_vector_stroke_width` のみで決まる。

### vector_to_coords

```python
def vector_to_coords(self, vector: Vector3DLike, integer_labels: bool = True, clean_up: bool = True) -> tuple[Matrix, Line, Line]:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | — | 分解する座標。例: `[-1, 2]`, `[1.5, -1]` |
| `integer_labels` | `bool` | `True` | ラベルを整数に丸めて表示する（`-1.0` ではなく `-1`）。**`False` を受け付けて小数ラベルを見ることもできる** |
| `clean_up` | `bool` | `True` | 後でシーンを復元する（分解線と行列は自動的に去る） |

> **戻り値**: `(matrix, x line, y line)` の3つ組（このメソッドはアニメーション自体を再生するため、RTM では `self.play = win.play` を先に設定する。このメソッドは `run_time` を取らず、ペースは1回の呼び出しにつき約6秒に固定されている）。

#### サンプル: `vector_to_coords` の変更

1つのシーンで連続して2回分解する。整数ベクトル `[-1, 2]`（`integer_labels=True`）と小数ベクトル `[1.5, -1]`（`integer_labels=False`）。

```python
from real_time_manim import (
    GREEN, RED, WHITE, YELLOW, UP, Dot, Text, Vector, VectorScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションを瞬時に置換する
    old_bg = getattr(cap, "background_rectangle", None)
    if old_bg is not None:
        cap.remove(old_bg)
    cap.become(Text(text, font_size=28, color=YELLOW).to_edge(UP))
    cap.add_background_rectangle(color="#000000", opacity=1.0, buff=0.12)
    cap.set_z_index(10, family=True)

class CoordsDemo(VectorScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        self.play = win.play   # vector_to_coords は内部で self.play を呼ぶので、先にウィンドウへ配線する
        cap = Text("", font_size=28, color=YELLOW)   # 上部のキャプションテキスト（後で内容を差し替える）
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(cap)   # シーンに追加
        plane = self.add_plane(animate=False)   # グリッドを直接画面に置く
        self.plane = plane   # ベクトルとは無関係。背景として使うだけ
        say(cap, "vector_to_coords(Vector([-1, 2]), integer_labels=True)")
        arrow = Vector([-1, 2], stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)   #build a thin arrow: the default head is too wide at an angle
        self.vector_to_coords(arrow, integer_labels=True, clean_up=True)   #vector -> coords decomposition; restores state when done
        win.play(Wait(1.0))   #hold 1.7s


        say(cap, "vector_to_coords([1.5, -1], integer_labels=False)")
        arrow2 = Vector([1.5, -1], stroke_width=3,
                        max_tip_length_to_length_ratio=0.15)
        self.vector_to_coords(arrow2, integer_labels=False, clean_up=True)   #non-integers show decimal labels
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 1回目は `[-1, 2]` を分解する。白いベクトルが伸び、次に緑の x 成分線（ラベル `-1`）と赤の y 成分線（ラベル `2`）が描かれ、その後列行列 `[-1, 2]` が書かれる。`clean_up=True` により、これらすべてが自動的に去る。

2回目は小数ベクトル `[1.5, -1]` に交換し、`integer_labels` をオフにする。そのためラベルは丸められた `2` と `-1` ではなく `1.5` と `-1.0` と表示される。2つの実行は、2つのラベル規則の下で同じ分解アニメーションを示す。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/04-VectorScene-coords.mp4" controls width="560"></video>

> 注意: `vector_to_coords` は複数のアニメーションを順に再生し（ベクトルが伸び、成分線とラベルが描かれ、最後に列行列が書かれます）、**`run_time` 引数を持たない**（シグネチャは固定）— 1回の呼び出しに約5〜6秒かかるため、2回呼ぶクリップは最後のホールドを除いて10秒強になります。
>
> `clean_up=True` は分解線と行列を最後に取り除く。画面上にプロセスを残すには `False` を渡す。
>
> 逆方向、`coords_to_vector`（座標行列 → ベクトル）は上流の `manim` 0.21 にバグがある。次の節を参照。

### lock_in_faded_grid / coords_to_vector / show_ghost_movement

```python
def lock_in_faded_grid(self, dimness: float = 0.7, axes_dimness: float = 0.5) -> None:
def coords_to_vector(self, vector: Vector2DLike, coords_start: Point3DLike = 2 * RIGHT + 2 * UP, clean_up: bool = True) -> None:
def show_ghost_movement(self, vector: Arrow | Vector2DLike | Vector3DLike) -> None:
```

この3つのメソッドは、上流の `manim` 0.21 にそれぞれ固有のバグがあり、**通常のコマンドラインレンダリングでも同様にクラッシュする**。RTM の問題ではないため、動画はない:

| メソッド | 上流の問題 | 状態 |
| --- | --- | --- |
| `lock_in_faded_grid` | 内部で `renderer.update_frame()` を `scene` 引数なしで呼び、ソースに TODO コメントがそのまま残っている | 使用不可 |
| `coords_to_vector` | `Matrix(vector)` が `TypeError: 'numpy.float64' object is not iterable` を発生させる | 使用不可 |
| `show_ghost_movement` | `VMobject(*Dots)` の構築で `ValueError` が発生する（0.20.1 では `Dot object has no attribute 'hex'` だった） | 使用不可 |

「フェードしたグリッド」の外観だけが欲しい場合は、代わりに `add_plane(animate=False)` の後に `plane.set_opacity(0.3)` などを使う。「動くゴースト」の外観については、`apply_*` アニメーションのパスアークのアイデアを参照（[LinearTransformationScene](05-LinearTransformationScene.md) を参照）。

---

関連: [LinearTransformationScene](05-LinearTransformationScene.md), [ThreeDScene](02-ThreeDScene-3Dシーン.md), [シーンの基本](../シーン/01-シーンの基本.md)
