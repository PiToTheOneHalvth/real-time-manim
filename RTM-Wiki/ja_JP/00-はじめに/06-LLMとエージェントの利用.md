# LLMとエージェントの利用

real-time-manimは若いプロジェクトです。汎用LLM（ChatGPT、Claudeなど）の学習データにはほとんど含まれていません。しかし、RTM自体は**ManimCEのデータモデル + Vulkanウィンドウ**なので、ManimCEを書けるモデルは仕事の90%を既に知っています。欠けているのはRTMのシェルだけです。このページでは、そのシェルをモデルに与える方法を教えます。適切なコンテキストがあれば、モデルが書くRTMコードは通常一回で動作します。

## 1. モデルが知っていることと知らないこと

| 既に知っていること | 知らないこと（RTM固有） |
| --- | --- |
| すべてのManimCEクラス、アニメーション、色（RTMはManimCE 0.21.0を同梱 ― 名前空間は同一） | ウィンドウレイヤー：`MLWindow`、`win.play`、`win.scene`、`win.close` |
| Pythonの記述、トレースバックの読み取り | RTMには**manim CLIがありません** ― `fast_record_scene`でレンダリングします |
| 一般的なManimチュートリアルの内容すべて | 出力のデフォルトは 1920×1080@60（設定可能）、Vulkan、typstルーティングなどのRTMのルール |

結論：**ManimCEを再学習させないでください ― RTMレイヤーを埋めるだけです**。これがそれです。

## 2. このコンテキストブロックを貼り付ける

任意のモデル（Webチャット、Claude Code、Codex ― すべて動作します）に対して、最初のリクエストの前にこのブロックを貼り付けてください。英語を推奨します ― エージェント向けリファレンスドキュメントは英語です：

```text
You are writing real-time-manim (RTM) code. RTM is a Vulkan real-time rendering
backend for ManimCE: it bundles ManimCE 0.21.0 and re-exports the whole namespace,
so every ManimCE class/animation works — but the driving layer is different.

Hard facts (do not contradict these):
- Import name: real_time_manim (underscores). Never write real-time-manim (the
  pip package name, hyphens) in an import. Always import real_time_manim first.
- There is NO manim CLI. Render from Python:
    fast_record_scene(SceneClass, "out.mp4")   # オフライン、ウィンドウなし、フレーム単位で正確
    record_scene(SceneClass, "out.mp4")        # 可視ウィンドウ、実時間
- Every scene must create an MLWindow inside construct():
    win = MLWindow(1920, 1080)   # 1920x1080@60 がデフォルト。w、h、fps= で別の値も選べます
    win.scene = self           # REQUIRED binding
    win.play(...)              # playback goes through the window, not self.play
    win.close()                # REQUIRED, or nothing is flushed
- Output defaults to 1920x1080 @ 60 fps and is set in Python: the scene's
  MLWindow(w, h, fps=...) owns the format (any even 320-7680 px side, integer
  1-240 fps, area <= 33.2 Mpx); a recorder only overrides it when you pass
  width=/height=/fps=. There are still no -ql/-qm quality flags, no --fps and
  no transparent output; manim.cfg is mostly not read.
- MathTex compiles via Typst when the typst extra is installed (no LaTeX needed);
  Tex always needs LaTeX.
- Reference (read before coding, in this order): RTM-Wiki/agent/README.md first,
  setup.md when the machine is new, perf.md before adding jobs= or optimising,
  debug.md when a frame looks wrong, then the domain file (runtime, scene-camera,
  mobject, animation-transform, animation-motion, geometry, text, coords-charts,
  three-d, graph-vector, utils), then gotchas.md for errors, patterns.md for recipes.
```

### 説明

- 最初の行はRTMとManimCEの関係を確立します。モデルはRTMを未知のライブラリではなく、「既に知っているスタック + ウィンドウレイヤー」として扱います。
- 「Hard facts」はすべてハードな制約です（[録画メソッド](03-録画メソッド.md)および各章のパラメータ表を参照）。これらがあれば、モデルは存在しない `manim -qh` をでっち上げません。
- 最後の段落は読書リストです。コーディング前にリファレンスを読むことは、試行錯誤より優れています。

## 3. エージェントWikiを参照させる

リポジトリには、**エージェント向けの英語の凝縮リファレンス**が丸ごと含まれています：`RTM-Wiki/agent/`、20ページ。基本的に本マニュアルの再構成であり、さらにマニュアルにはない3ページが加わっています：

| ファイル | 内容 |
| --- | --- |
| `README.md` | メンタルモデル、ManimCEとの差異、ルール、エントリポイント、実行モード、キャッシュ、ファイルマップ、マニュアルマップ（**最初に読む**） |
| `setup.md` | マシンそのもの：各プラットフォームのインストール、ディスプレイ/Xvfb、GPU選択、ffmpeg、フォント、環境変数、CIレシピ、そしてそれらを1秒で証明するプローブ |
| `debug.md` | 成果物の見方：静止フレーム、コンタクトシート、モーション用スライダー、`count_only`/`segment`、環境変数のトレース、視覚的な問題のカルテ |
| `perf.md` | 何が速いか：8秒未満ではデフォルトが `jobs` より速い理由、mesh vs painter、画像/テキストのコストモデル、`RTM_DIAGNOSTICS` |
| `runtime.md` | インストール、実行、`MLWindow`、録画、任意フレーム、`Timeline` |
| `scene-camera.md` | シーンライフサイクル、play/wait、画面への追加、特殊シーン、カメラ、config |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | ドメインリファレンス（本マニュアルの第01章～第08章に対応） |
| `gotchas.md` | エラーカタログ：エラー → 原因 → 修正 |
| `patterns.md` | コピーペースト可能なレシピ |
| `runbook.md` / `filmcraft.md` / `style.md` | 人に見せる映像を撮る：パイプライン、技巧、定量化されたスタイル値 |

フィードする方法は3つあります：

1. **エージェントがリポジトリ内で実行される場合**（Claude Code / Codex / Hermes）：何もする必要はありません ― リポジトリルートの `AGENTS.md` が自動的に `RTM-Wiki/agent/README.md` へ誘導します。
2. **エージェントがパッケージだけをインストールし、リポジトリを持たない場合**：`python -m real_time_manim` が索引を、`--full` が連結された全文を、`--path` がディレクトリを出力します。Pythonからは `real_time_manim.llms()` を使います。
3. **1ブロックしか貼れないWebチャットの場合**：`llms-full.txt`（agent wiki全体を1ファイルにしたもの、約750 KB）か、セクション2のコンテキストブロックを渡してください。

## 4. 最小限のシーン骨格

エージェントには、ゼロから書かせる代わりにこの骨格から始めさせてください：

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成（デフォルト 1920×1080@60。w、h、fps= で別の値も選べます）
        win.scene = self   # シーンをウィンドウにバインド（必須）
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 1.0秒かけて正方形を描画
        win.play(Wait(0.5))   # 0.5秒待つ
        win.close()   # ウィンドウを閉じる（必須。これがないと何もフラッシュされない）

fast_record_scene(MyScene, "out.mp4")# プロジェクトディレクトリにout.mp4としてエクスポート
```

### 説明

- 骨格は4つの要素からなります：**ウィンドウを作成、シーンをバインド、再生、閉じる**。`win.scene = self` がないと `play` は即座にエラーになります。`win.close()` がないとファイルが空になる可能性があります。
- `fast_record_scene` はオフラインでレンダリングします：ウィンドウなし、フレーム単位で正確、実行あたり数秒です（[録画メソッド](03-録画メソッド.md)を参照）。

## 5. エージェントがよく犯す間違い

| 書いたコード | 見られる結果 | こう返す |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTMにはCLIがありません。`fast_record_scene(Hello, "out.mp4")` を使ってください |
| `from manim import *` / `import manimlib` | `RuntimeWarning`（外部コピーからのクラス同一性） | 常に `import real_time_manim` を最初に |
| `import real-time-manim` | `SyntaxError` | インポート名は `real_time_manim`（アンダースコア）です |
| `win.scene = self` を忘れた | `RuntimeError: win.play() called before the scene was bound...` | `construct` 内でバインドしてください |
| `win.close()` を忘れた | 出力ファイルが空/不完全 | 最後に `win.close()` を呼んでください |
| 裸のMobjectを `win.play` に渡した | `TypeError: Unexpected argument ... passed to MLWindow.play()` | `FadeIn`/`Create`/`Write` でラップしてください |
| `-ql` / `--fps 30` / `-t` などのフラグ | それらは存在しない | フォーマットはPython側で与えます：`MLWindow(1280, 720, fps=30)` または `fast_record_scene(..., width=1280, height=720, fps=30)` |
| 存在しないRTM APIをでっち上げた | `AttributeError` | 対応する `RTM-Wiki/agent/` ファイルを先に読ませるか、ソースをgrepさせてください |

## 6. ワークフロー：コードを自身で実行させる

`fast_record_scene` はウィンドウを出さずに数秒でレンダリングするため、「書く→実行→エラーを読む→修正する」ループが非常に高速です：

1. セクション2のブロックとリクエストを貼り付けます（リポジトリを読めるエージェントはまず `AGENTS.md` を読むべきです）。
2. 自分で `python xxx.py` を実行させます（Claude Code / Codex はコマンド実行可能）。
3. 失敗したら、トレースバックをそのまま貼り返してください ― モデルはそれを読めますし、`gotchas.md` のエントリが一致します。
4. Webチャットはコードを実行できないので、あなたが実行してトレースバックを貼り返してください ― 同じ効果があります。

---

関連項目: [インストール](01-インストール.md) · [クイックスタート](02-クイックスタート.md) · [録画メソッド](03-録画メソッド.md) · [ManimCEユーザーガイド](04-ManimCE-ユーザーガイド.md)
