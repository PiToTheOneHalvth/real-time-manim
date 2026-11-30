# セクション、サブキャプション、サウンド

3部構成のレンダリング出力制御セットのうち、RTMは**サウンド**と**サブキャプション**をサポートしています。`Scene.add_sound`は録画中にキャプチャされ、MP4音声トラックにミックスされます。`win.play(..., subcaption=...)`のサブキャプションは録画終了時に`.srt`ファイルに書き込まれます。

セクション（`next_section`）と`Scene.add_subcaption`の直接呼び出しは、依然としてmanimのファイルライターに依存しています。RTMはその経路を取らないため、呼び出しはエラーを発生させませんが**何も生成しません**。ページの最後に、RTMでは利用できないOpenGLインタラクティブデバッグAPIを列挙します。

## 引数

### `Scene.add_sound`

```python
def add_sound(self, sound_file: str, time_offset: float = 0, gain: float | None = None, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `sound_file` | `str` | — | 音声ファイルのパス（`.wav` / `.mp3`）。相対パスは**作業ディレクトリ**に対して解決されます。絶対パスを推奨します |
| `time_offset` | `float` | `0` | **現在の時点**から何秒後に再生を開始するか。負の値も可能 |
| `gain` | `float \| None` | `None` | **dB**単位の音量ゲイン（乗数ではありません）：`6.0`で約2倍の大きさ、`-6`で半分、`None`/`0`で元の音量 |
| `**kwargs` | `Any` | — | 転送されます。サポートされているもの（例：`gain_to_background` → pydubの`gain_during_overlay`）は適用され、サポートされていないキーワードは黙って無視されるのではなく**明示的な警告が出力されます** |

現在の時点（オプションのオフセット付き）で音声セグメントを挿入します。録画中、RTMは`audio_track`フックを通じてすべての`add_sound`をキャプチャし、レンダリング後にすべての音を1つのトラックにミックスし、ffmpegで生成されたMP4に多重化します（ビデオストリームは再エンコードされません）。

ライブウィンドウ自体は音を出しません。音は録画出力にのみ存在します。

#### サンプル: `Scene.add_sound`

2つの「ビープ音」：最初は0.5秒後、+6 dBのゲインで。2つ目は円が完成した瞬間、コントロールとして元の音量で。音がどこに配置されるかを聞いてから、円の`Indicate`が時間を刻むのを見てください。

```python
import os

from real_time_manim import Scene, Circle, ORANGE, Create, Indicate
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddSoundDemo(Scene):
    GAIN = 6.0   #音量ゲイン（dB）：元の音量にするには0に、少し小さくするには-6に変更してください

    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #"self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   #シーンメソッドは内部でself.playを呼び出すため、最初に配線しておく
        beep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beep.wav")   #デモの"ビープ音"
        self.add_sound(beep, time_offset=0.5, gain=self.GAIN)   #0.5秒後に一度ビープ音を鳴らす（より大きく）
        dot = Circle(radius=0.9, color=ORANGE)   #円
        self.add(dot)   #円を画面に配置
        win.play(Create(dot), run_time=1.0)   #この円を1.0秒かけて描画
        self.add_sound(beep, time_offset=0, gain=0)   #今すぐ（1.0秒時点で）もう一度ビープ音を鳴らす。ゲインなしで、コントロールとして
        win.play(Indicate(dot), run_time=0.6)   #2番目のサウンドに合わせて、円を強調するためにIndicateする
        win.play(Wait(0.6))   #0.6秒待って、音の余韻の余地を残す
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：開始直後に最初の「ビープ音」を登録します（`time_offset=0.5`は今から0.5秒後に鳴ることを意味し、`gain=6.0`は明らかに大きくなります）。その後、円を1秒かけて描画します。円が完成した瞬間に2つ目の「ビープ音」を登録し（ゲインなし）、直後に`Indicate`が円を拡大縮小してその音に合わせて時間を刻み、最後に0.6秒待ってまとめます。

録画されたMP4には独自の音声トラックが含まれ、2つの「ビープ音」は0.5秒と1.0秒の位置に配置されます。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/04-Subcaptions-and-Sound-sound.mp4" controls width="560"></video>

> 注意: `gain`は**dB**単位です。`1.5`はほんの少し大きくなるだけなので、はっきりした違いには`6.0`前後を指定してください。
>
> RTMのタイムスタンプは「録画されたタイムラインの現在位置」（各`win.play`の後に進む）なので、`add_sound`を置いた場所がサウンドの配置場所になります。ライブプレビューウィンドウは音を出しません。エクスポート後にプレイヤーで聞いてください。
>
> デモ音声`beep.wav`は`../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM code/beep.wav`にあります。`add_sound`の相対パスは**作業ディレクトリ**に対して解決されるため、両方のバージョンはそれぞれのコードディレクトリから実行されます。

### `Scene.next_section`

```python
def next_section(self, name: str = "unnamed", section_type: str = DefaultSectionType.NORMAL, skip_animations: bool = False) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `name` | `str` | `"unnamed"` | セクション名（一意ではない）。元々は出力ファイル名/インデックスに使用されていました |
| `section_type` | `str` | `DefaultSectionType.NORMAL` (`"default.normal"`) | サードパーティ（例：プレゼンテーションツール）が認識するためのタイプタグ |
| `skip_animations` | `bool` | `False` | このセクション内のすべてのアニメーションのレンダリングをスキップします |

**呼び出しは無害ですが何も生成しません**：セクション出力はコマンドラインの`--save_sections`と`sections_dir`（manimのファイルライターが各セクションを個別のクリップにレンダリングする）に依存しています。RTMには`manim`コマンドラインがなく、ファイルライターも実行されないため、`next_section`はメモリ内にセクションマーカーを記録するだけで、最後に何も書き込まれません。

長い動画を分割するには、セクションごとに1つのシーンを書き、それぞれを`fast_record_scene`でレンダリングし、ffmpegで結合/カットします。動画はありません。

### `Scene.add_subcaption` / `play(..., subcaption=...)`

```python
def add_subcaption(self, content: str, duration: float = 1, offset: float = 0) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `content` | `str` | — | サブキャプションのテキスト |
| `duration` | `float` | `1` | サブキャプションを表示する時間（秒） |
| `offset` | `float` | `0` | 開始時刻のオフセット（秒） |

両方の経路は同じメモリ内サブキャプションテーブルに記録され、自動的に`.srt`をエクスポートします：

* `win.play(..., subcaption=..., subcaption_duration=..., subcaption_offset=...)`：「このプレイの開始時刻 + `subcaption_offset`」から計時されます。`subcaption_duration`が省略された場合、このプレイの実際の継続時間が使用されます。
* `self.add_subcaption(...)`（2026-10-18以降）：**録画されたタイムラインの現在位置** + `offset`から計時されます。`duration`が省略された場合、デフォルトで1秒になります。これはmanimのセマンティクスと一致します。

録画が終了すると（`audio_track.apply_sounds`にフックされて）、出力mp4の隣に同じ名前の`.srt`が自動的に書き込まれます（実際にサブキャプションがある場合のみファイルが書き込まれます。エンドツーエンドで検証済み：直接呼び出しとplayの両方のキューパスのタイムスタンプが、古いt=0ではなく0.5秒に正しく配置されます）。動画はありません。

### インタラクティブデバッグ: `interactive_embed` / `embed` / `set_key_function`

```python
def interactive_embed(self) -> None:
def embed(self) -> None:
def set_key_function(self, char: str, func: Callable[[], Any]) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `char` | `str` | — | キー文字 |
| `func` | `Callable[[], Any]` | — | そのキーが押されたときに実行される関数 |

すべて何も返しません。このグループはOpenGLレンダラーのインタラクティブデバッグ機能です：

- `interactive_embed`はIPythonシェル+ライブプレビューを開きます
- `embed`はプレビューウィンドウ内にIPythonを埋め込みます
- `set_key_function`は単一のキーをバインドします

RTMは独自のVulkanウィンドウとTimelineでフレームを出力し、そのようなインタラクティブなリンクを持たないため、これら3つはどれも利用できません。見ながら試すには、小さなシーンを書き、`fast_record_scene`を使用して数秒でレンダリングしてください。動画はありません。

---

関連: [プレイと待機](03-Play-and-Wait.md) · [シーンの基本](01-Scene-Basics.md) · [録画方法](../../00-Getting-Started/03-Recording-Methods.md) · [クイックスタート](../../00-Getting-Started/02-Quickstart.md)