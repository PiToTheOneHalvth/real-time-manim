# LLMとエージェントの利用

real-time-manimは若いプロジェクトです。汎用LLM（ChatGPT、Claudeなど）の学習データにはほとんど含まれていません。しかし、RTM自体は**ManimCEのデータモデル + Vulkanウィンドウ**なので、ManimCEを書けるモデルは仕事の90%を既に知っています。欠けているのはRTMのシェルだけです。このページでは、そのシェルをモデルに与える方法を教えます。適切なコンテキストがあれば、モデルが書くRTMコードは通常一回で動作します。

## 1. モデルが知っていることと知らないこと

| 既に知っていること | 知らないこと（RTM固有） |
| --- | --- |
| すべてのManimCEクラス、アニメーション、色（RTMはManimCE 0.21.0を同梱 ― 名前空間は同一） | ウィンドウレイヤー：`MLWindow`、`win.play`、`win.scene`、`win.close` |
| Pythonの記述、トレースバックの読み取り | RTMには**manim CLIがありません** ― `fast_record_scene`でレンダリングします |
| 一般的なManimチュートリアルの内容すべて | RTMのルール：1920×1080@60固定、Vulkan、typstルーティング |

結論：**ManimCEを再学習させないでください ― RTMレイヤーを埋めるだけです**。これがそれです。

## 2. このコンテキストブロックを貼り付ける

任意のモデル（Webチャット、Claude Code、Codex ― すべて動作します）に対して、最初のリクエストの前にこのブロックを貼り付けてください。英語を推奨します ― エージェント向けリファレンスドキュメントは英語です：

```text
あなたはreal-time-manim (RTM) のコードを書いています。RTMはManimCE向けのVulkanリアルタイムレンダリングバックエンドです。ManimCE 0.21.0を同梱し、名前空間全体を再エクスポートするため、すべてのManimCEクラス/アニメーションが動作します ― ただし駆動レイヤーが異なります。

厳格な事実（これらに反しないでください）：
- インポート名: real_time_manim（アンダースコア）。インポート文で real-time-manim（pipパッケージ名、ハイフン）を決して書かないでください。常に real_time_manim を最初にインポートしてください。
- manim CLI は存在しません。Pythonからレンダリングします：
    fast_record_scene(SceneClass, "out.mp4")   # オフライン、ウィンドウなし、フレーム単位で正確
    record_scene(SceneClass, "out.mp4")        # 可視ウィンドウ、実時間
- すべてのシーンは construct() 内で MLWindow を作成する必要があります：
    win = MLWindow(960, 540)   # サイズは1920x1080に強制補正されます
    win.scene = self           # 必須のバインディング
    win.play(...)              # 再生はウィンドウ経由で行います。self.play ではありません
    win.close()                # 必須。これがないと何もフラッシュされません
- 出力は1920x1080 @ 60fpsに固定されています。-ql/-qm品質フラグ、--fps、透過出力はありません。manim.cfg はほとんど読まれません。
- MathTex は typst extra がインストールされている場合、Typstでコンパイルされます（LaTeX不要）。Tex は常にLaTeXが必要です。
- リファレンス（コーディング前にこの順で読んでください）：最初に RTM-Wiki/agent/README.md、次にドメインファイル（runtime、scene-camera、mobject、animation-transform、animation-motion、geometry、text、coords-charts、three-d、graph-vector、utils）、エラーについては gotchas.md、レシピについては patterns.md。
```

### 説明

- 最初の行はRTMとManimCEの関係を確立します。モデルはRTMを未知のライブラリではなく、「既に知っているスタック + ウィンドウレイヤー」として扱います。
- 「厳格な事実」はすべてハードな制約です（[記録方法](03-Recording-Methods.md)および各章のパラメータ表を参照）。これらがあれば、モデルは存在しない `manim -qh` をでっち上げません。
- 最後の段落は読書リストです。コーディング前にリファレンスを読むことは、試行錯誤より優れています。

## 3. エージェントWikiを参照させる

リポジトリには、**エージェント向けの凝縮リファレンス**が丸ごと含まれています：`RTM-Wiki/agent/`。第00章から第08章までの全内容をカバーする14ファイルに加え、エラーカタログとレシピがあります：

| ファイル | カバー内容 |
| --- | --- |
| `README.md` | 概要：事実、ハード制約、エントリポイント、実行モード、読む順序（**最初に読む**） |
| `runtime.md` | インストール、実行、MLWindow、記録、任意フレーム、タイムライン |
| `scene-camera.md` | シーンライフサイクル、play/wait、画面への追加、特殊シーン、カメラ、設定 |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | ドメインリファレンス（本マニュアルの第01章～第08章に対応） |
| `gotchas.md` | エラーカタログ：エラー → 原因 → 修正（デバッグ前に読む） |
| `patterns.md` | コピーペースト可能なレシピ：シーン骨格、アップデータ、カメラ、3D、チャートなど |

フィードする方法は2つあります：

1. **エージェントがリポジトリ内で実行される場合**（Claude Code / Codex / Hermes）：何もする必要はありません ― リポジトリルートの `AGENTS.md` が自動的に `RTM-Wiki/agent/README.md` へ誘導します。
2. **Webチャットの場合**：リポジトリを読めないため、セクション2のブロックで十分です。さらに必要なら `agent/README.md` 全体をその後に貼り付けてください。

## 4. 最小限のシーン骨格

エージェントには、ゼロから書かせる代わりにこの骨格から始めさせてください：

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成（サイズは1920x1080に強制補正）
        win.scene = self   # シーンをウィンドウにバインド（必須）
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 1秒かけて正方形を描画
        win.play(Wait(0.5))   # 0.5秒待つ
        win.close()   # ウィンドウを閉じる（必須。これがないと何もフラッシュされない）

fast_record_scene(MyScene, "out.mp4")# プロジェクトディレクトリにout.mp4としてエクスポート
```

### 説明

- 骨格は4つの要素からなります：**ウィンドウを作成、シーンをバインド、再生、閉じる**。`win.scene = self` がないと `play` は即座にエラーになります。`win.close()` がないとファイルが空になる可能性があります。
- `fast_record_scene` はオフラインでレンダリングします：ウィンドウなし、フレーム単位で正確、実行あたり数秒です（[記録方法](03-Recording-Methods.md)を参照）。

## 5. エージェントがよく犯す間違い

| 書いたコード | 見られる結果 | こう返す |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTMにはCLIがありません。`fast_record_scene(Hello, "out.mp4")` を使ってください |
| `from manim import *` / `import manimlib` | `RuntimeWarning`（外部コピーからのクラス同一性） | 常に `import real_time_manim` を最初に |
| `import real-time-manim` | `SyntaxError` | インポート名は `real_time_manim`（アンダースコア）です |
| `win.scene = self` を忘れた | `RuntimeError: win.play() called before the scene was bound...` | `construct` 内でバインドしてください |
| `win.close()` を忘れた | 出力ファイルが空/不完全 | 最後に `win.close()` を呼んでください |
| 裸のMobjectを `win.play` に渡した | `TypeError: Unexpected argument ... passed to MLWindow.play()` | `FadeIn`/`Create`/`Write` でラップしてください |
| `-ql` / `--fps 30` / `-t` フラグ | それらは存在しない | 出力は1920×1080@60に固定、品質は1つのみ |
| 存在しないRTM APIをでっち上げた | `AttributeError` | 対応する `RTM-Wiki/agent/` ファイルを先に読ませるか、ソースをgrepさせてください |

## 6. ワークフロー：コードを自身で実行させる

`fast_record_scene` はウィンドウを出さずに数秒でレンダリングするため、「書く→実行→エラーを読む→修正する」ループが非常に高速です：

1. セクション2のブロックとリクエストを貼り付けます（リポジトリを読めるエージェントはまず `AGENTS.md` を読むべきです）。
2. 自分で `python xxx.py` を実行させます（Claude Code / Codex はコマンド実行可能）。
3. 失敗したら、トレースバックをそのまま貼り返してください ― モデルはそれを読めますし、`gotchas.md` のエントリが一致します。
4. Webチャットはコードを実行できないので、あなたが実行してトレースバックを貼り返してください ― 同じ効果があります。

---

関連項目: [インストール](01-Installation.md) · [クイックスタート](02-Quickstart.md) · [記録方法](03-Recording-Methods.md) · [ManimCEユーザーガイド](04-ManimCE-Users-Guide.md)