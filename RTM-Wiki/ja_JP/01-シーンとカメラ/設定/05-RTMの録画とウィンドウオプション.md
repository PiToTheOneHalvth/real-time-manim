# RTMの録画とウィンドウオプション

RTMには`manim`コマンドラインがなく、manimの`config`も読み取りません。**録画**は`real_time_manim.record`内の2つの関数（`fast_record_scene`はオフラインでフルスピード / `record_scene`はライブで可視）によって行われ、**ウィンドウ・画幅・フレームレート**は`MLWindow(w, h, fps=...)`で決まります。デフォルトは1920×1080@60で、320〜7680 pxの任意の偶数辺長（面積 ≤ 33.2 Mpx）と1〜240の任意の整数fpsを受け付けます。このページではRTM自身の主要パラメータを、それぞれのクリップとともに説明します。

## パラメータ

### `fast_record_scene(...)`（オフライン高速録画）

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `scene` | `Scene` クラス / インスタンス / 引数なし呼び出し可能オブジェクト | —（必須） | 実行するシーン。**指定可能**: シーンクラス（最も一般的）、シーンインスタンス、引数を取らない任意の関数（サンプル参照） |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | 出力`.mp4`の**ファイルパス**（ディレクトリテンプレートではない）。サブディレクトリは自動的に作成される。1つのシーンが複数のウィンドウを開く場合、後続のウィンドウには`_partN`が付加される |
| `fps` | `int \| None` | `None` → 60 | 出力フレームレート。1〜240の任意の整数。エンコーダの`-framerate`とplayのフレームグリッドの両方を決める。テスト済みの値の外側では1行のヒントを表示し、非整数 / <1 / >240 は`OutputFormatError`を送出する（サンプル参照） |
| `hidden` | `bool` | `True` | **指定可能**: `True`（ウィンドウは表示されず、オフラインでフルスピード） / `False`（レンダリング中にウィンドウを表示） |
| `count_only` | `bool` | `False` | プローブモード：フレーム数のみカウントし、キャプチャ、GPUレンダリング、ファイル出力は行わない |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)`を指定すると、フレーム範囲で**BMPディレクトリ**を出力する（`out_path`はディレクトリになる）。単一MP4の代わり |
| `overwrite` | `bool` | `True` | `False`の場合、対象ファイルが既に存在すると`FileExistsError`を送出 |
| `cleanup` | `bool` | `True` | 録画後にこの実行の一時出力を削除する。共有の`media/Tex` / `media/texts`キャッシュは残る。`False`にするとこの実行の一時出力も保持する |
| `verbose` | `bool` | `True` | 各ウィンドウの進捗行を表示するかどうか |
| `jobs` | `int \| "auto" \| None` | `None`（`RTM_JOBS` で既定値を変更可） | 並列録画のワーカープロセス数（下の「並列録画」参照） |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | 「エンコーダパラメータ」参照 | エンコーダと品質/ビットレート。デフォルトはx264 `-crf 18 -preset fast` |

**戻り値**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`。`files`は実際にディスク上に存在する出力（`count_only`のときは空）。

**並列録画**（`jobs=N`）はシーンを複数プロセスに分割します。各ワーカーは依然としてモブジェクトを再構築する必要があります（manimシーンはpickle化できません）が、高価な純データは一度だけ準備できます：`@classmethod prepare()`に置き、`prepared()`で読み取ります。親プロセスが一度計算し、各ワーカーがpickleをロードします。

毎回 `jobs=` を渡さずに済ませるには、環境変数を設定します：`export RTM_JOBS=auto`（または `RTM_JOBS=4`）。以降そのシェル内の `fast_record_scene` はすべてこれに従います。明示的な引数が優先され、変数が設定されていても `jobs=1` で単一パスを強制できます。解釈できない値は無視され、レンダリングは失敗しません。

単一パスは Python 1 コア＋エンコーダ（16 コア機で約 3 コア）しか使わないため、**マルチコアを使えるのは並列化だけ**です。1080 フレームのシーンで実測：単一パス 14.0 s / 3.4 コア、`RTM_JOBS=auto` で 8.9 s / 8.5 コア。

**ただし短いクリップでは`jobs`を有効にしないでください（実測）**：各ワーカーは再インポートとシーン再構築（約2〜4秒）が必要で、`jobs="auto"`は最終的に「分割しない」と判断した場合でも、すでにプローブコスト（`FrameServer`を一度構築し、数フレーム試走して計測）を支払っています。そのため4秒 / 240フレームのクリップではかえって遅くなります：

| 構成 | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None`（デフォルト） | 13 ms/フレーム | 18 ms/フレーム | 9 ms/フレーム |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

20秒のクリップでようやく逆転します：heavyは単一プロセス20.9秒 → `jobs=4`で17.2秒（1.21×）。経験値：**8秒未満は`jobs=None`、8秒以上は`auto`、長尺または同じシーンを繰り返し再レンダリングする場合は固定の`jobs=4`。**

**エンコードパラメータは速度にほとんど影響しません**：`crf` 18（デフォルト）と23の所要時間差はノイズの範囲内です（4秒のクリップ：text 3.24 vs 3.07秒、heavy 4.25 vs 4.41秒）。`preset`のデフォルトは`fast`です。ManimCEと速度を比べるときは`RTM_CRF=23`でCEが固定で使う23に揃えてください。RTMの18でCEの23と比べてはいけません。

**ManimCEとの速度比較**：`scripts/bench/compare.py`を使います（各caseでRTM→CEを交互に実行し、3回の中央値）。2回に分けて実行しないでください — 同じノートPCでも前後で±15%変動します。CEの`max_inflight_encoders`（環境変数`CE_INFLIGHT`）はここではレバーになりません：1→4で実測では変化なし（vector 29→30、heavy 105→107、画像133→145 ms/フレーム）。CEはCPUラスタライズで詰まっており、エンコードではないからです。1080p60、4秒のクリップ、RTM `crf=23`の実測：vector 13 vs 29（2.2×）、heavy 18 vs 105（5.8×）、text 13 vs 25（1.9×）、static 9 vs 19（2.1×）、画像10 vs 133（13×）、画像+マスク9 vs 236（26×）。

> `jobs=N`が描画する**フレーム**は単一パス（`jobs=None`）と一致します（240・1080フレーム、updater付きのシーンで検証済み）。ただし2つの`.mp4`はバイト単位では一致しません。各ワーカーが自分のセグメントを個別にエンコードし、`-c copy`で連結するため、各セグメントはIDRから始まり、x264の再構成がわずかに異なります。レンダラーが一致しているか判断するには、可逆エンコード（`crf=0`、再構成が入力そのもの）で比較してください（コマンドは`tests/README.md`）。各アニメーションの`finish()`副作用に依存するシーンは引き続き`jobs=None`を推奨します。

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # numpy/dict/listなどに限る

    def construct(self):
        data = prepared()                      # 録画フロー外ではNoneを返す
        world = shared_prepare("world-v3", build_world)   # 同様に一度だけ計算
```

`prepared()`はシーンが直接実行される（レコーダーがない）場合は`None`を返すので、単体で動作させる必要がある場合はフォールバックを用意してください。`shared_prepare(key, builder, version=...)`は、クラスメソッドへの変更が不便な場合のための小規模なクロスプロセスキャッシュです。ビルダーの入力が変わったら`version`を上げてください。

#### サンプル: `scene`（クラス / インスタンス / 引数なし呼び出し可能オブジェクト）

同じシーンを3つの異なる渡し方で3回録画します：クラスを渡す（RTMが自らインスタンスを構築し`setup()`+`construct()`を実行）、インスタンスを渡す、引数を取らない関数を渡す。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # 渡し方: クラス / インスタンス / 引数なし呼び出し可能オブジェクト

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # 画面上に現在の渡し方を表示
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 青い正方形
        self.add(label)   # ラベルをシーンに追加
        win.play(Create(sq), run_time=0.8)   # 正方形を描画
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 正方形を拡大
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTMウィンドウを閉じる


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # 同じシーン、インスタンス形式に変更


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # 同じシーン、引数なし呼び出し可能オブジェクト形式に変更


def run_callable():
    SceneFormCallable().construct()   # 引数なし呼び出し可能オブジェクト形式: 引数を取らない関数で、シーンを最後まで実行する


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # クラス: 最も一般的な形式
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # インスタンス: 自分で構築して渡す
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # 引数なし呼び出し可能オブジェクト: フロー全体を自分で書く
```

このコードの動作：3つのサブクラスはラベルを`scene = class` / `scene = instance` / `scene = callable`に変更するだけで、シーンの内容はまったく同じです。その後3つの`fast_record_scene`呼び出しで**クラス、インスタンス、引数なし呼び出し可能オブジェクト**の3形式で録画し、生成された3つのクリップが動画の3つのパネルに対応します。

クラスを渡すとRTMがインスタンスを構築し`setup()`+`construct()`を実行します。インスタンスを渡すと与えたものを実行します。関数を渡すと単に呼び出し、その内容はすべて関数次第です（サンプルでは`SceneFormCallable().construct()`です）。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> 注意: 引数なし呼び出し可能オブジェクトを渡す場合、RTMは`setup()`を呼び出しません。シーンが`setup()`に依存する場合（例えば`MovingCameraScene`のフレーミングボックスは`setup()`で構築されます）、クラスかインスタンスを渡すか、関数内で自分で呼び出してください。日常的にはクラスを渡すだけで十分です。

#### サンプル: `out_path`（出力パス）

`out_path`は単に「ファイルの置き場所」です：ファイルパスを直接指定し、存在しないサブディレクトリは自動的に作成され、`media_dir`のディレクトリテンプレート設定は通りません。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # 出力パスを画面に表示
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 青い正方形
        self.add(label)   # ラベルをシーンに追加
        win.play(Create(sq), run_time=0.8)   # 正方形を描画
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 正方形を拡大
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTMウィンドウを閉じる


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_pathはファイルパスを直接指定し、サブディレクトリは自動的に作成される
```

このコードの動作：シーン内容は前のサンプルと同じですが、呼び出しに`out_path="clips/demo.mp4"`を指定しています。出力は`clips/`サブディレクトリ内の`demo.mp4`に直接保存され、`clips/`が存在しなければ自動的に作成されます。

ページに埋め込まれた動画はこのファイルそのものです（命名規則に従い最終的に`../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4`として公開）。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> 注意:
>
> - `out_path`を渡さない場合、デフォルトで`~/Downloads/output.mp4`に書き込まれ、うっかりダウンロードフォルダをいっぱいにしがちです。毎回明示的にパスを指定することをお勧めします。
> - マルチウィンドウシーンでは2番目のウィンドウは`xxx_part2.mp4`と書かれます。自分で付けたファイル名と衝突しないようにしてください。

#### サンプル: `fps`（フレームレートは設定可能）

同じシーンが`fps=30`と`fps=60`を要求してそれぞれ1つのクリップを録画します：**どちらも要求どおりに出力されます** — 30 fpsは57フレーム、60 fpsは114フレームで、長さはどちらも1.90秒です。フレームグリッド（`ce_frame_count`）もそのフレームレートで並ぶため、`scene.time`の進行とアニメーションのテンポはフレームレートに従います。60 fpsのクリップを早送り/スローモーションにするのではありません。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # 要求フレームレート: 30なら本当に30 fpsで出力される（フレーム数は60 fpsの半分）

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # 要求フレームレートを画面に表示
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 青い正方形
        self.add(label)   # ラベルをシーンに追加
        win.play(Create(sq), run_time=0.8)   # 正方形を描画
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 正方形を拡大
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTMウィンドウを閉じる


class FpsDemo60(FpsDemo):
    FPS = 60   # 同じシーン、60 fpsを要求


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   # fps=30: 30 fpsで出力（フレームグリッドも30に変わる）
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   # fps=60: 同じシーンで114フレーム
```

このコードの動作：2つのクリップの唯一の違いは呼び出しの`fps=30` / `fps=60`です（シーンはラベルに数値を表示するだけです）。違いはすべてタイムラインに現れます：30 fpsのクリップは1.90秒で57フレームしかなく、60 fpsのクリップは114フレームで、画面上の動きの速さは同じです。

30 fps（1920×1080、57フレーム）：

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps（1920×1080、114フレーム）：

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> 注意: テスト済みの値の外側の整数（例えば75）でもそのままレンダリングされ、`[rtm] 75 fps is outside the tested rates ...`と1行表示されるだけです。非整数、<1、>240は`OutputFormatError`を送出し、黙って60に変わることはありません。

#### サンプル: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose`（クリップなし）

これら5つのパラメータは「録画するか、どこに録画するか、上書きするか、一時ディレクトリを保持するか、出力するか」を変更します。画面内容はまったく同じです（動画が生成されないこともあります）。そのためコードと計測された出力のみを示し、動画はありません。以下のプローブはデモスクリプトにあります。`python 05-RTM-Record-and-Window-Options.py probes`を実行して再現してください：

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: フレーム数のみカウントし、キャプチャやファイルなし
    print("count_only return value: ", result)   # out_pathは通常どおり返されるが、ファイルはディスクに存在しない
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: フレーム範囲でBMPディレクトリを出力、MP4ではない
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: この実行の一時出力を保持
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: 対象が既に存在するとエラー
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: target already exists
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: 進捗行を表示しない
```

計測された出力（順に）：

| 引数 | 計測された動作 |
| --- | --- |
| `count_only=True` | `[FastRecord] Count: 114 frames`と表示し、ファイルは書き込まれない。戻り値の`files`は空のリスト |
| `segment=(0, 30)` | `[FastRecord] BMP mode (0, 30)`と`[FastRecord] BMP: 30 frames in ...`を表示。ディレクトリには`frame_000000.bmp`〜`frame_000029.bmp`が含まれる |
| `cleanup=False` | この実行の一時出力がその場に残る（デフォルトではそれのみ削除され、共有キャッシュは常に残る） |
| `overwrite=False` | 対象が既に存在すると`FileExistsError: target already exists: ... (pass overwrite=True to replace it)`を送出 |
| `verbose=False` | `[record] window #1 -> ...` / `[FastRecord] ...`のような進捗行を表示しない |

> 注意:
>
> - `segment`は**BMPシーケンス**（非圧縮、ディスク容量を大きく消費）を出力します。フレーム単位のツールチェーンに接続する場合に使用してください。単に「このアニメーションが何フレームか」を知りたい場合は`count_only=True`が最速です。
> - `overwrite=False`の保護はファイルの存在のみを確認し、内容は比較しません。バッチスクリプトでの上書き防止に適しています。

### `record_scene(...)`（ライブ可視ウィンドウ録画）

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `scene` | `Scene` クラス / インスタンス / 引数なし呼び出し可能オブジェクト | —（必須） | 実行するシーン。3つの形式は`fast_record_scene`と同じ |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | 出力`.mp4`ファイルパス、上記と同じ |
| `fps` | `int \| None` | `None` → ウィンドウ自身のフレームレート（デフォルト60） | キャプチャフレームレート。1〜240の任意の整数。未テストのフレームレートは一度だけ警告する |
| `overwrite` | `bool` | `True` | `fast_record_scene`と同じ |
| `cleanup` | `bool` | `True` | `fast_record_scene`と同じ |
| `verbose` | `bool` | `True` | `fast_record_scene`と同じ |
| `encoder` など | — | 「エンコーダパラメータ」参照 | `fast_record_scene`と同じ（ライブパイプラインも直接ffmpegに送る） |

`fast_record_scene`との唯一の違いは1点です：**ウィンドウが可視である必要がある**こと。アニメーションはリアルタイムで再生され、バックグラウンドスレッドが画面を取得しながら見ます（内部では`win.start_record(...)` ... `win.stop_record()`）。人に見せながらレンダリングする場合に適しています。バッチクリップ生成には`fast_record_scene`の方がはるかに高速です。

#### サンプル: `record_scene`

同じアニメーションをライブ録画で行います：可視ウィンドウがポップアップし、壁時計の時間で最後まで再生され、バックグラウンドスレッドが画面をキャプチャしてmp4を合成します。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # ライブ録画: ウィンドウが可視
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 青い正方形
        self.add(label)   # ラベルをシーンに追加
        win.play(Create(sq), run_time=0.8)   # 正方形を描画
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 正方形を拡大
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTMウィンドウを閉じる


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # ライブ可視ウィンドウ録画: ウィンドウをポップアップし、リアルタイムで実行
```

このコードの動作：シーン内容は以前と同じです（ラベルは`record_scene = live window`に変更）。しかし録画は`record_scene`を経由します。ウィンドウが実際にポップアップしてアニメーションを最後まで再生するのが見え、コンソールには`[Record] Recording to ... at 60 fps`と表示され、最後に`Captured N frames in X.Xs (... fps), encoding ...`と報告されます。

出力動画のタイミングは実際の再生に一致します。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> 注意: ライブ録画の**フレーム数はオフラインレンダリングと一致する保証はありません**。壁時計に従い（ウィンドウの起動・終了時間を含む）、キャプチャ速度もマシン性能に制限されます（このマシンでは約6.5フレーム/秒のキャプチャが計測されました。クリップは実際の長さに合わせて60fpsに再配置されるため、映像はややカクつきますがリズムは正しいです：130フレーム / 2.17秒、オフラインの114フレーム / 1.90秒と比較）。
>
> フレーム単位で再現可能な出力が必要な場合は`fast_record_scene`を使用してください。

### エンコーダパラメータ（`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`）

両方の録画関数は同じエンコードパラメータ群を受け取ります。デフォルト値はこのドキュメントのすべてのデータとすべてのクリップの出所です：**x264 `-crf 18 -preset fast`**。どれも渡さない場合、ffmpegコマンドは以前とバイト単位で同じです。

| 引数 | 環境変数 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | 任意のffmpeg H.264エンコーダ：`h264_vaapi`（Linuxの内蔵/外部GPU）、`h264_nvenc`（NVIDIA）、`h264_qsv`（Intel QSV）、`h264_videotoolbox`（macOS） |
| `crf` | `RTM_VIDEO_CRF` | `18` | 品質0〜51（小さいほど良い）：x264のCRF、NVENCのCQ、VAAPIのQP、QSVのglobal_quality。ハードウェアエンコーダではビットレートの代わりにこれを使う |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENCの速度プリセット（`ultrafast` … `veryslow`）。このオプションがないエンコーダは無視する |
| `bitrate` | `RTM_VIDEO_BITRATE` | ハードウェアのデフォルト `12M` | 品質ではなくビットレートを使う。`-bufsize`はビットレートの2倍 |
| `threads` | — | エンコーダが自動選択 | エンコードスレッド数を制限する。`jobs=N`並列時は`(cpu - jobs) / jobs`で自動計算 |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | 最初の `/dev/dri/renderD*` | `*_vaapi`のレンダーノード。マシンにない場合は`ValueError`を送出し`libx264`に戻すよう促す |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linuxのハードウェアエンコード
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   # NVIDIAのリアルタイム
```

実測（Intel Arc内蔵GPU、1080p60、毎フレーム画面が変化）：`h264_vaapi`は1フレーム**5.3 ms**でエンコードし、x264は同等品質で**14.2 ms**かかり、CPU時間は6分の1です（`crf=20`でソースに対するPSNR 47 dB）。ただしRTMの単一シーンは通常まずレンダリングで制限されるため、ハードウェアエンコードは主にCPUを節約し、`jobs=N`にコアを空ける効果があります。デフォルトは引き続きx264で、既存のクリップとベンチマークデータは変わりません。

> VAAPIにはシステムにIntelのiHDドライバ（`intel-media-driver`）が必要で、ない場合はffmpegが`Failed to initialise VAAPI connection`を報告します。エンコーダが利用できない場合に報告されるのはffmpeg自身のエラー（`Unknown encoder ...`）で、**x264に静かにフォールバックすることはありません**。

### macOS：VideoToolbox（デフォルト）

macOSのオフライン録画は**デフォルトでffmpegパイプラインを通らなくなりました**：フレームはGPU上で直接VideoToolbox（AVAssetWriter）に渡され、1080pの読み戻しもパイプラインもありません。非表示録画は同時にウィンドウのpresentもスキップします（`RTM_NO_PRESENT`、macOSではデフォルトで有効）。M4での実測（1080p60、240フレーム、5回）：

| シーン | CE 0.21 | RTMデフォルト（VT） | 強制pipe（`RTM_MAC_VT=0`） |
| --- | ---: | ---: | ---: |
| text | 10 ms/フレーム | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** でx264パイプラインに戻ります。上の「エンコーダパラメータ」はパイプラインにのみ作用し、VTには無効です。
- **`RTM_VT_BITRATE`**（デフォルト `12000000`）でメディアエンジンの目標ビットレートを設定します。
- ビルドに`Vulkan_VTStart`がない（古いdylib）場合や、マシンにハードウェアエンコーダがない場合は、**自動的にパイプラインにフォールバック**し、エラーにはなりません。
- リグレッション確認：`python scripts/bench/mac_vt_verify.py`（frozen hold 240フレーム、present/no-presentのframemd5一致、pipeのバイト単位一致）。

### 実行スイッチ（診断 / 静止フレームレイヤー / コンパイルヒント）

これらのスイッチは関数シグネチャには含まれず、環境変数を直接設定します（空でなければ有効）：

| 環境変数 | 既定 | 作用 |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | 未設定 | 空でない場合：各`play`の終了時に1行の統計を表示（下記参照） |
| `RTM_NO_STATIC_LAYER` | 未設定（静止フレームレイヤーは有効） | 空でない場合：静止フレームレイヤーを無効にし、毎フレーム全体を描画 |
| `RTM_NO_PRESENT` | 非表示録画 + macOSでは自動的に有効 | `1` / `0`で強制的に有効/無効にする（X11、Windowsではデフォルトで強制有効にしない） |
| `RTM_WAIT_POPUP` | `1` | `0`：数式コンパイルの待機ポップアップを無効にする |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | ポップアップが表示されるまでの待ち時間（秒） |
| `RTM_WAIT_ICON` | 内蔵 `wait.ico` | ポップアップアイコンをカスタマイズ |
| `RTM_LANG` | システムに従う | ポップアップの言語：`zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`：各`play`に1行

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| フィールド | 意味 |
| --- | --- |
| `240f` / `1.79s` | この`play`のフレーム数と壁時計時間 |
| `static=on` / `off` | 静止フレームレイヤーがこの区間で有効だったか |
| `mesh=0v` | この区間で最大の3Dメッシュバッチの頂点数 |
| `tex_uploads` | この区間で新たにアップロードされたテクスチャ枚数 |
| `post=off` | ブルーム / トーンマップ（`set_post`）が有効かどうか |

「どの区間が遅いか」を特定するのに最も直接的です：レンダリングが遅ければ`static`、テクスチャの入れ替えが多ければ`tex_uploads`、3Dシーンなら`mesh`を見ます。

#### 静止フレームレイヤー（デフォルト有効、`RTM_NO_STATIC_LAYER`で無効）

オフラインの非表示録画（`fast_record_scene`、デフォルト`hidden=True`）では、その`play`が一部の内容について**変化しない**ことを証明できる場合（updaterなし、3Dメッシュなし、カスタムカメラ/カメラ画像なし）、RTMはそれを1枚の画像にベイクし、以降のフレームでは動くモブジェクトだけを描き直します。`RTM_DIAGNOSTICS`の`static=on`はそれが動作していることを示します。

**ベイクされるのは常に「最初に動くルートより前」の区間です**：静止フレームレイヤーは背景として一度描画されるため、動くオブジェクトの後ろに並ぶ静的オブジェクト（例えばアニメーションの上に重なるタイトル板）はベイクに含まれず、元の順序どおり後に描画されます。これはManimCEの`static_mobjects`サフィックス規則と一致します。`static=off`は、そうした静的プレフィックスが存在しないだけの可能性もあります。

このマシンのstaticベンチマーク（1200個の正方形 + 8個のラベル + 1個の回転する正方形、240フレーム）：**15 ms/フレーム**、`RTM_NO_STATIC_LAYER=1`で無効にすると**70 ms/フレーム**。

> 有効/無効は**バイト単位で同一ではありません**：可逆エンコード（`encoder="ffv1"`）でフレームごとに比較すると、このマシンのこのシーンでは約**0.15%**のピクセルが異なり（最大で20段階程度の差）、すべて「動くオブジェクトのアンチエイリアス辺が静的オブジェクトのアンチエイリアス辺に重なる」位置に現れます。静止フレームレイヤーは静的コンテンツを先に1枚の画像へ解決（resolve）してから合成するため、この2層のAAの前後関係を再現できません。ManimCEの`static_image`も同じ手法なので、RTM固有の偏りではありません。`mp4`のmd5は、エンコーダがこの残差を伝播させるため全体として異なります。レンダリング差異の尺度には使わないでください。既存のファイルを厳密に再現したい場合は`RTM_NO_STATIC_LAYER=1`で再録画してください。

### `MLWindow(w, h, hidden, device)`（ウィンドウと画幅）

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | 出力幅（ピクセル）。320〜7680の任意の偶数を受け付ける。奇数、<320、>7680、面積 >33.2 Mpx は`OutputFormatError`を送出 |
| `h` | `int \| None` | `None` → 1080 | 出力高さ、上記と同じ。`w*h`が`config.frame_width = frame_height * w / h`を決める |
| `fps` | `int \| None` | `None` → 60 | 出力フレームレート。1〜240の整数（キーワード引数） |
| `hidden` | `bool \| None` | `None` → クラス属性`_hidden_default`に従う | **指定可能**: `True`（非表示ウィンドウとして構築） / `False` / `None`（デフォルトに従う）。通常は直接渡さない: `fast_record_scene(hidden=...)`が既に設定している |
| `device` | `int \| str \| None` | `None` → 自動 | どのGPUを使うか。下の「GPUの選択」を参照 |

#### GPUの選択（`device` / `RTM_VULKAN_DEVICE`）

デフォルトでは**ディスクリートGPUを優先**します：ハイブリッドGPUのマシンで、列挙された最初のデバイス（通常は内蔵GPU）を黙って使うことはもうありません。ウィンドウ初期化時に実際に使うカードを表示します：

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| 書き方 | 意味 |
| --- | --- |
| 渡さない / `None` / `"auto"` | `discrete`を優先し、なければVRAMが最大のデバイス |
| `0`、`1` … | `vkEnumeratePhysicalDevices`の序数 |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | その種類の中でVRAMが最大のデバイス |
| `"5080"`、`"nvidia"`、`"radeon"` | デバイス名の**大文字小文字を区別しない部分文字列** |

`MLWindow`、`fast_record_scene`、`record_scene`、`FrameServer`はいずれも`device=`を受け取り、環境変数`RTM_VULKAN_DEVICE`を直接設定することもできます。**一致しない場合はすべてのデバイスを列挙してエラー**になり、黙って別のカードに切り替わることはありません：

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # 名前で
MLWindow(1920, 1080, device=0)                          # 序数で
record_scene(MyScene, "live.mp4", device="discrete")    # 種類で
```

**出力仕様**：デフォルトは`1920×1080@60`です（`SUPPORTED_WIDTH/HEIGHT/FPS`はあくまで既定値で、上限ではありません）。要求されたサイズ/フレームレートはそのまま実行され、検証は`real_time_manim/output_format.py`に集約されています：偶数辺長320〜7680 px、面積 ≤ 33.2 Mpx、整数フレームレート1〜240。テスト済みの値の外側の合法な組み合わせは1行のヒントを表示し、外れた値は`OutputFormatError`を送出して規則を名指しします。16:9以外では`config.frame_width`がピクセルのアスペクト比（`8 * w / h`）に従うため、`to_edge`/`to_corner`の着地点はManimCEと一致します。

ウィンドウ作成後、`win.scene = self`でmanimシーンをバインドし、`win.play(...)`で再生を駆動し、`win.close()`で終了します（**録画ヘルパーでラップされている場合**、途中でエンコードも終了します：`record._AutoRecord`は実際の`MLWindow.close()`の前に`_finish_fast_record()` / `stop_record()`を実行します。このページの`enable_fast_record`セクションを参照）。

#### サンプル: `w` / `h` / `hidden`（強く関連するパラメータ群）

2つのクリップはそれぞれ異なるサイズ（960×540 / 1080×1080）を要求し、出力はその2つのサイズそのままです。ウィンドウはもう出力サイズの決定に関与せず、可視性はデスクトップ上にウィンドウがポップアップするかどうかにのみ影響します。1:1のクリップは新しいアスペクト比の規則も示します：`frame_width`が8になり、中央揃えと`to_edge(UP)`の位置はManimCEと一致します。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # ウィンドウパラメータ: サイズ + 非表示かどうか
    W, H = 960, 540   # ウィンドウサイズ: 要求したとおりに出力される（偶数辺長、320〜7680）

    def construct(self):
        win = MLWindow(self.W, self.H)   # RTMウィンドウを作成: "w" / "h"はまさにこの2つのパラメータ
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # このウィンドウパラメータセットを画面に表示
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # 青い正方形
        self.add(label)   # ラベルをシーンに追加
        win.play(Create(sq), run_time=0.8)   # 正方形を描画
        win.play(sq.animate.scale(1.2), run_time=0.6)   # 正方形を拡大
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTMウィンドウを閉じる


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # 1:1に変更: 画面幅はピクセルのアスペクト比に従って8になる（frame_width = 8 * w / h）
    W, H = 1080, 1080   # 正方形出力: to_edge(UP) / 中央揃え は依然としてManimCEと一致する


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   # hidden=True: ウィンドウは表示されない（画面に収まらないサイズでは常にこれを使う）
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   # 1:1出力: 中央揃え要素の位置はframe_widthが決める
```

このコードの動作：`MLWindowDemo`は`MLWindow(1920, 1080)`を、`MLWindowBig`は`MLWindow(1080, 1080)`を要求します。どちらも`hidden=True`（オフラインでフルスピード、ポップアップなし）で、要求したサイズをラベルとして画面に表示します。

960×540（16:9）：

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080（1:1、`frame_width` = 8）：

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> 注意:
>
> - 可視ウィンドウ（`hidden=False`）のサイズはウィンドウマネージャが決めます：画面に収まらないサイズは書き換えられ、録画は実際のdrawableサイズから要求サイズへスケールし直します。正確な大サイズが必要な場合は`hidden=True`を使ってください。
> - `hidden=False`ではウィンドウがフォーカスを奪い、録画後に自動的に閉じます。

### `MLWindow.set_post(...)`（ブルーム / トーンマップ）

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

このウィンドウのネイティブポストパスを有効にします。すべて任意であり、省略したパラメータは現在の値を維持します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False`にするとコピーとすべてのポストパスをスキップし、画像はポストなし経路とまったく同じになる |
| `bloom` | `float` | `0.6` | ぼかしたハイライトをどれだけ加えるか（`0`でグロー無効） |
| `threshold` | `float` | `0.82` | ピクセルが明るいパスに供給される輝度のしきい値 |
| `knee` | `float` | `0.12` | `threshold`周辺のソフトニー幅 |
| `exposure` | `float` | `1.0` | トーンカーブ前の乗数 |
| `radius` | `float` | `1.6` | 半解像度テクセルでのぼかし半径 |
| `tonemap` | `str` | `"none"` | `"none"`、`"aces"`、`"reinhard"`のいずれか |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

注意:

- パスはシーン解決後、読み出し/提示前に実行されるため、`win.screenshot(...)`、`fast_record_scene`、`record_scene`すべてに含まれます。
- `set_post(bloom=0, tonemap="none")`はポストをオフにした場合とピクセル単位で同一です。
- `tonemap="aces"`は実際のグレードです（白255が約204になり、中間調が持ち上がります）。既に明るいシーンで使用する場合は`exposure`で補正してください。`"none"`はベース画像を変更せず、グローのみ追加します。
- コストはフル解像度コピー1回とクォーター解像度パスで、1080pで計測したところフレーム時間のノイズ内に収まります。
- コードなしでも：`RTM_POST=1`（または`RTM_POST=aces`）で全ウィンドウに有効化。`RTM_POST_BLOOM`、`RTM_POST_THRESHOLD`、`RTM_POST_KNEE`、`RTM_POST_EXPOSURE`、`RTM_POST_RADIUS`、`RTM_POST_TONEMAP`で値を上書きできます。

### `MLWindow.enable_fast_record(...)`（低レベル録画エントリポイント）

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `path` | `str` | —（必須） | MP4出力パス（パイプモード）、または`segment`モードではBMPフレームディレクトリ |
| `fps` | `int \| None` | `None` → 60 | フレームレート。1〜240の整数で、テスト済みの値の外側では1行のヒントを表示 |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → BMPディレクトリモード |
| `hidden` | `bool` | `True` | ウィンドウを隠す（win32では`ShowWindow(SW_HIDE)`） |
| `count_only` | `bool` | `False` | フレーム数のみカウント: キャプチャもGPUレンダリングもしない |

`fast_record_scene`内部では、`MLWindow`作成後にまさにこれが呼ばれます。**エンコードの終了処理は、`fast_record_scene` / `record_scene`がインストールする`record._AutoRecord`によってラップされた`close`が行います。それはまず`_finish_fast_record()`（または`stop_record()`）を呼び、その後実際の`MLWindow.close()`を実行します**（`record.py:181-186`, `window/recording.py:217-221`）。

日常的には`fast_record_scene`で十分です。この層はウィンドウを直接制御する必要がある場合にのみ使用してください。ライブ録画の低レベル版は`win.start_record(path, fps=60)` ... `win.stop_record()`です（このペアは`record_scene`が使用します）。

このセクションにはクリップはありません。各パラメータは`fast_record_scene`と名前と意味を共有しており、画面上の効果は上記の対応するサンプルにあります。

> 注意: この層を直接使用する場合、終了処理は自分で行う必要があります。`MLWindow.close()`自体は**録画エンコードの終了処理を行いません**。**`enable_fast_record(...)` + `win.close()`を手動で呼んでも終了しません**。内部の`win._finish_fast_record()`（内部API、通常のシーンでは不要）を呼ぶ必要があります。忘れると（`fast_record_scene`経由の場合、`win.close()`を忘れることになります）ffmpegパイプが閉じられず、動画が不完全または存在しません。
>
> また、`segment`モードで書き込まれるBMPファイル名は`frame_000000.bmp`から始まります。必要に応じてソートしてください。

**まとめ**：クリップを生成するには3つのこと—シーンを`fast_record_scene`に渡す（可視ウィンドウが欲しい場合は`record_scene`）、ファイルを`out_path`に指定する、形式（幅、高さ、フレームレート）は`MLWindow(w, h, fps=...)`または録画関数の`width=`/`height=`/`fps=`で決める。残りの`config`/コマンドラインの習慣はすべて改める必要があります。

背景色は唯一配線されているconfigキーです。[01-品質と出力](01-品質と出力.md)を参照してください。

クリップ状況：`scene_forms` 342フレーム / 5.70秒、`out_path` 114フレーム / 1.90秒、`fps-30` 57フレーム / 1.90秒（30 fps）、`fps-60` 114フレーム / 1.90秒、`mlwindow-540`と`mlwindow-1080`は各114フレーム / 1.90秒、`record_scene` 130フレーム / 2.17秒。2つのfpsクリップの画面はフレーム単位で揃っており、フレーム数だけが異なります — これがフレームレートが実際に採用されている証拠です。

---

関連: [01-品質と出力](01-品質と出力.md) | [03-パスとウィンドウ](03-パスとウィンドウ.md) | [04-ManimCE-CLI-チートシート-RTM-では非サポート](04-ManimCE-CLI-チートシート-RTM-では非サポート.md)
