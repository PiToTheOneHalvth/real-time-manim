# 録画メソッド

real-time-manim には**コマンドラインがありません** — Python の関数呼び出しからレンダリングします。3 つのメソッドは「何が見えるか」という問いに対する 3 つの異なる答えに対応します。

| メソッド | 見えるもの | 出力 | フレーム正確性 | 用途 |
| --- | --- | --- | --- | --- |
| `fast_record_scene` | 何も表示されません。進行状況がコンソールに出力されます | mp4 | はい | バッチレンダリング、日常のデフォルト |
| `record_scene` | ウィンドウがポップアップし、アニメーションを実際に再生します | mp4 | いいえ（実時間） | 人に見せながらのレンダリング |
| `FramePreview` | 静止ウィンドウ + コントロールバー。フレーム単位でスクラブ | なし（PNG保存可） | はい | アニメーションの調整、フレーム探し |

詳細は以下です。

## 1. `fast_record_scene` — オフライン高速録画（ウィンドウなし）

ウィンドウは**決してポップアップしません**。RTM はバックグラウンドで Vulkan フレームバッファをフレームごとに読み取り、そのまま ffmpeg に送ります。これが最速のパスであり、フレーム単位で正確です。バッチレンダリングやスクリプト化された出力に使用してください。

```python
from real_time_manim import *

class Demo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # シーンをウィンドウにバインド
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 円を1秒かけてフェードイン
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # 円を右に移動
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # ウィンドウを閉じる

fast_record_scene(Demo, "demo.mp4")# プロジェクトディレクトリのdemo.mp4にエクスポート
```

**見えるもの**: 画面には何も表示されません。コンソールには順番に次のように出力されます。

```
[rtm] forcing 1920x1080: RTM supports high quality only (asked for 960x540)
[FastRecord] Pipe: 1920x1080 @ 60 fps (bgra) -> .../demo.mp4
[record] window #1 -> .../demo.mp4
[FastRecord] Saved: .../demo.mp4 (150 frames, ... KB)
```

最初の行は通常の「サイズが1920×1080に強制補正されました」という通知です。`150 frames` = 2.5秒のアニメーション × 60fps — **すべてのフレームが正確にディスクに保存され**、`win.play` 呼び出しの継続時間と一致します。

一般的な引数: `out_path`（省略時は `~/Downloads/output.mp4` がデフォルト）、`hidden=False`（**レンダリング中にウィンドウをポップアップ表示し、それでもフレーム単位で正確なまま** — 見ながら正確なビデオが必要な場合に使用）、`fps`（60のみ）。すべての引数: [RTM録画とウィンドウオプション](../01-Scenes-and-Cameras/Configuration/05-RTM-Record-and-Window-Options.md)。

## 2. `record_scene` — ライブ可視録画（ウィンドウが見える）

ウィンドウは**実際にポップアップ表示され**、アニメーションがリアルタイムで再生されます。その間、バックグラウンドスレッドが実時間に基づいてフレームを取得し、mp4 を合成します。レンダリングしながら同時に人に見せたい場合に使用してください。

```python
from real_time_manim import *
from real_time_manim.record import record_scene

class Demo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # シーンをウィンドウにバインド
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 円を1秒かけてフェードイン
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # 円を右に移動
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # ウィンドウを閉じる

record_scene(Demo, "demo_live.mp4")# ウィンドウをポップアップしてライブ再生し、demo_live.mp4に録画
```

**見えるもの**: 実際のウィンドウがポップアップし、アニメーションを最後まで再生します（開始時に `[Record] Recording to ... at 60 fps`、終了時に `[Record] Captured N frames in X.Xs ... encoding ...`）。録画された mp4 の長さは実際の再生時間と一致します。

> 注意: このパスのフレーム数は**オフラインレンダリングと一致するとは限りません** — 実時間で動作し（ウィンドウの起動/終了時間を含む）、キャプチャ速度はマシンによって制限されます（測定されたキャプチャ速度は約6.5フレーム/秒で、結果は実際の継続時間に基づいて60fpsに再タイミングされます：同じアニメーションはオフラインで114フレーム/1.90秒ですが、ライブでは130フレーム/2.17秒です）。フレーム単位で正確な再現可能な出力には、`fast_record_scene` を使用してください。

## 3. `FramePreview` — フレームプレビュー（スクラブ、ビデオなし）

デフォルトでは何も再生しない**静止ウィンドウ + コントロールバー**をポップアップ表示します。コントロールバーに任意のフレーム番号または時刻を入力すると、そのフレームが**即座に**ウィンドウに表示されます — フレーム0から再生し直す必要も、ビデオ全体を事前レンダリングする必要もありません。

セクション1のファイルを用意し、最後の行 `fast_record_scene(Demo, "demo.mp4")` を以下のスニペットに置き換え（`Demo` シーンはそのまま）、ファイルの先頭にインポートを追加します。

```python
from real_time_manim import FramePreview   # ファイルの先頭に追加

FramePreview(Demo).run()   # フレームプレビューウィンドウを開く（デフォルト：テキストボックスモード）
```

**見えるもの**: その直下にコントロールバーが配置されたビデオウィンドウ（テキストボックスと3つのボタン：Jump / Save PNG / Quit）が表示され、タイトルバーにはライブで `frame 0/150   t=0.000s` と表示されます。テキストボックスには次のように入力できます。

| 入力 | 意味 |
| --- | --- |
| `120` / `120f` | フレーム120にジャンプ |
| `1.5` / `1.5s` | 1.5秒にジャンプ |
| `+10` / `-1` | 現在のフレームからNフレーム進む/戻る |
| `s` | 現在のフレームをPNGとして保存（デフォルト `frames/` ディレクトリ） |
| `p` | 現在のフレームから再生（任意の入力で中断） |
| `q` | 終了 |

スライダーモードでは、スライダーをドラッグしてフレームを直接サンプリングします： `FramePreview(Demo, controls="slider").run()`。

スクリプトから直接特定のフレームを取得して保存するには（コントロールバーなし）、その背後にある `FrameServer` をセクション1の `Demo` シーンに接続します（同様に、ファイルの先頭にインポートを追加してください）。

```python
from real_time_manim import FrameServer   # ファイルの先頭に追加

fs = FrameServer(Demo)            # construct()を一度実行し、何も描画しない
fs.save_frame(1.5, "frame_1.5.png")# 1.5秒のフレームをPNGとして保存（約10ms、どのフレームでも同じ速さ）
fs.close()
```

---

**まとめ**: 日常的な出力には `fast_record_scene`。レンダリングの様子を人に見せるには `record_scene`（または `fast_record_scene(hidden=False)` — ウィンドウはポップアップしますが、結果はフレーム単位で正確なまま）。アニメーションを調整してフレームを見つけるには `FramePreview` / `FrameServer`。

関連: [インストール](01-Installation.md) · [RTM録画とウィンドウオプション](../01-Scenes-and-Cameras/Configuration/05-RTM-Record-and-Window-Options.md)