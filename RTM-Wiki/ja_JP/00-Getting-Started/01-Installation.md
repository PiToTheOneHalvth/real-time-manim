# インストール

このページでは、real-time-manimのすべての依存関係のインストール手順を説明します。real-time-manimは**Windows 10/11**と**macOS**に対応しており（Linuxビルドはありません）、Python 3.11以降が必要です。

ここまでのすべてをインストールしたら、[クイックスタート](02-Quickstart.md)を読んで最初のアニメーションをレンダリングしてください。

## インストール一覧

| 依存関係 | 用途 | 必須? |
| --- | --- | --- |
| Python 3.11+ | real-time-manimを実行するインタープリタ | 必須 |
| real-time-manim | RTM本体（独自のManimCE 0.21.0を同梱 — **manimを個別にインストールしないでください**） | 必須 |
| Vulkan（macOSではMoltenVK） | RTMのレンダリングエンジン | 必須 |
| ffmpeg | 録画時にフレームをmp4に合成する | 動画録画に必須 |
| typst | `MathTex`数式のコンパイルバックエンド（これがあれば数式にLaTeXは不要） | 任意 |
| LaTeX（TeX Live / MacTeX / MiKTeX） | `Tex`テキスト数式には常に必要。typstがない場合の`MathTex`にも必要 | 任意 |

## 1. Pythonのインストール

[python.org](https://www.python.org/downloads/)から**Python 3.11以降**をダウンロードしてインストールし、インストール中に（Windowsでは）「Add Python to PATH」にチェックを入れてください。

ターミナルで確認します。

```bash
python3 --version
```

バージョン（3.11以降）が表示されたら次へ進みます。

## 2. 仮想環境を作成する（推奨）

各real-time-manimプロジェクトに専用の仮想環境を作成し、他のプロジェクトとパッケージが競合しないようにすることを推奨します。

```bash
python3 -m venv .venv   # プロジェクトディレクトリに仮想環境を作成
```

使用前に毎回アクティベートします（VS Codeのターミナルがアクティベートを提案してくれます）。

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. real-time-manimのインストール

```bash
pip install real-time-manim            # パッケージのみ
pip install "real-time-manim[typst]"   # パッケージ + typst（推奨: LaTeXなしでMathTex数式を使える）
```

`[typst]`エクストラは`typst>=0.14`もインストールし、その後は`MathTex`がそのまま動作します。LaTeXが必要になるのは`Tex`（行全体のテキスト数式）を使う場合だけです。

### WindowsでのVulkan

Windowsのホイールには`vulkan_core.dll`が同梱されており、**別途Vulkan SDKは必要ありません**。VulkanドライバーはGPUドライバーに含まれます。NVIDIA / AMD / Intelのグラフィックスドライバーを最新に更新してください。Vulkan SDKが必要になるのは、RTMのネイティブ部分を自分でコンパイルする場合（`native/build.ps1`）だけです。

### macOSでのVulkan（MoltenVK）

macOSにはネイティブVulkanがないため、RTMは**MoltenVK**（Vulkan → Metal変換レイヤー）を介して動作します。

```bash
brew install molten-vk   # HomebrewでMoltenVKをインストール
```

PyPIはビルド済みのmacOS arm64ホイールを公開しており、`pip install`はそれを直接使います。pipがsdistにフォールバックする場合（Intel Mac、またはプラットフォームタグが一致しない場合）、sdistにはネイティブソースとビルド済みの`vulkan_core.dylib`が同梱されており、ホイールをローカルでビルドします。Apple Siliconでそのビルドが失敗した場合は、以下の環境変数で再試行してください。

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

ネイティブライブラリをソースからビルドするには`bash native/build_mac.sh`を実行します（リポジトリ開発の場合のみ必要）。

## 4. ffmpegのインストール（動画録画に必要）

録画時、RTMはffmpegに依存してフレームをmp4に合成するため、ffmpegが`PATH`上に必要です。

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget、または公式サイトからダウンロードしてPATHに追加
winget install ffmpeg
```

確認します。

```bash
ffmpeg -version
```

## 5. （任意）LaTeXのインストール

typstをインストールしていれば、`MathTex`（インライン数式）にLaTeXは不要です。ただし`Tex`（行全体の数式テキスト）には**常に**LaTeXが必要です。

| プラットフォーム | インストール方法 | サイズ |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui`（または軽量なBasicTeX） | 大（数GB） |
| Windows | [TeX Live](https://tug.org/texlive/)またはMiKTeXをインストール | 大 |

`Tex`を使用せず、`MathTex`とtypstだけを使う場合は、このセクションをスキップしてください。

## 6. インストールの確認

以下のコードを`main.py`として保存して実行し、mp4が生成されれば、一連の環境はすべて動作しています。

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # シーンをウィンドウにバインド
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # 1秒かけてテキストをフェードイン
        win.close()   # ウィンドウを閉じる

fast_record_scene(Hello, "hello.mp4")# プロジェクトディレクトリのhello.mp4にエクスポート
```

```bash
python main.py
```

正常に動作すれば、プロジェクトディレクトリに`hello.mp4`が生成され、コンソールに`[FastRecord] Saved: ...`と表示されます。

## よくあるエラー

| エラー | 原因 | 修正方法 |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll not found...` | ネイティブライブラリが見つからない | Windows: ホイールを再インストール。macOS: `bash native/build_mac.sh`を実行してから再インストール |
| `RuntimeError: Vulkan_Init failed` | Vulkanデバイス/ドライバーの初期化に失敗 | GPUドライバーを更新（macOS: `brew install molten-vk`が成功したことを確認） |
| `[Record] ffmpeg not found` | ffmpegがPATH上にない | セクション4の手順でffmpegをインストール |
| `latex error converting to dvi` | LaTeXなしで`Tex`/`MathTex`を使用した | LaTeXをインストールするか、`MathTex`のためにtypstをインストール（セクション3） |

> 注意: real-time-manimはManimCE 0.21.0を**同梱**しています。`pip install manim`を個別に実行したり、`import real_time_manim`より前に`import manim`を実行したりしないでください（後者を行うとRTMが外部のmanimコピーを使用します）。常に`real_time_manim`からインポートしてください。

---

関連: [クイックスタート](02-Quickstart.md) · [録画方法](03-Recording-Methods.md)