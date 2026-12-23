# ManimGL ユーザーガイド

これまでに **ManimGL**（3b1bのインタラクティブな `manimgl` バージョン）でアニメーションを書いたことがあるなら、本ページはその関数を real-time-manim の対応物に対応付けます。RTM は manimGL と同様の **リアルタイムレンダリングエンジン**です（manimGL は OpenGL を使用し、RTM は Vulkan を使用して約1.9〜2.8倍高速）。ただし、インタラクションモデルは完全に異なります。RTM には **`manimgl` コマンドライン、アニメーション途中の `embed`、ライブコードリロードはありません**。インタラクションは「フレームプレビューウィンドウ」に置き換えられます。

## 関数対応表

| ManimGL | RTM | 備考 |
| --- | --- | --- |
| `manimgl scene.py`（ウィンドウをポップアップしてアニメーションを再生） | スクリプトの `construct` を直接実行するか、`FramePreview(S).run()` | RTM ではウィンドウは `construct` 内部の `MLWindow` によって作成されます |
| `manimgl scene.py -w`（動画を書き出す） | `fast_record_scene(S, out_path="out.mp4")` | オフラインの高速レンダリング、フレーム単位で正確 |
| `manimgl scene.py -w -o`（書き込み後に自動で開く） | mp4 を自分で開く | 自動で開く機能はない |
| `-l / -m / -h` 品質フラグ | なし | RTM にティアはありません：既定は 1920×1080@60 で、`MLWindow(w, h, fps=)` または `fast_record_scene(..., width=, height=, fps=)` で別のサイズ/レートを選べます |
| `self.embed()`（アニメーションの途中で Python REPL に入る） | なし | 「フレームで停止」するには `FramePreview` のスクラブを使用 |
| `self.wait()` の入力ボックス | `FramePreview` の `p`（再生）/ `s`（PNG保存）/ `q`（終了） | シーン内の入力ボックスはない |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | 保持されていますが、順方向再生中のみ有効（スクラブ時は安全でない） |
| ライブコードリロード（ライブ編集） | なし | 編集してからスクリプトを再実行 |
| `%%manim -w` IPython マジック | なし | スクリプトを直接実行、マジックは不要 |
| `config.renderer = "opengl"` | なし | RTM は常に Vulkan、選択肢なし |
| `-s, --skip_animations`（最後までジャンプ） | `FrameServer.save_frame(fs.duration, path)` | 任意のフレームを O(1) で取得、最後のフレームも含む |
| `gui` パネル（pyqt ウィジェット） | なし | 唯一のコントロールバーはフレームプレビューのもの（テキストボックス / スライダー） |
| `self.add_sound(...)` | 同名 | 動作します。`gain` は **dB** 単位 |
| `from manimlib import *` | `from real_time_manim import *` | RTM の名前空間は **ManimCE 0.21.0** であり、manimGL の `manimlib` ではありません。クラス名とアニメーション名はほぼ同じですが、詳細が異なる場合は CE が優先されます |

## 最小限のシーン形状

manimGL では `construct` が直接 `self.play(...)` を呼び出しますが、RTM ではウィンドウオブジェクトが1つ追加されます。

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成（デフォルト 1920×1080@60。w、h、fps= で別の値も選べます）
        win.scene = self   # シーンをウィンドウにバインド（必須）
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # 円を1秒でフェードイン
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # 円を右へ移動
        win.play(Wait(0.5))   # 0.5秒待つ
        win.close()   # ウィンドウを閉じる（必須。これがないと動画がディスクに出力されない）

fast_record_scene(MyScene, "my_scene.mp4")# プロジェクトディレクトリの my_scene.mp4 に書き出す
```

manimGL と同様に、アニメーションは `alpha`（時間）の純粋関数なので、任意のフレームを即座に計算できます。エントリポイントが「コードリロード + `embed`」から[フレームプレビュー](03-録画メソッド.md)のスクラバーに変わっただけです。

## エラー対応表

| 何をしたか | 何が表示されるか | 修正方法 |
| --- | --- | --- |
| `import real_time_manim` の前に `import manimlib` または `import manim` をした | `RuntimeWarning`（クラスの同一性が外部コピー由来になる） | 常に `real_time_manim` を先にインポートする |
| `self.embed()` / `interactive_embed` を使った | 属性が存在しない | `FramePreview` でフレームを探す |
| `win.scene = self` を忘れた | `RuntimeError: win.play() called before the scene was bound...` | `construct` 内でバインドする |
| `win.close()` を忘れた | 出力ファイルが空または不完全 | 最後に `win.close()` を呼ぶ |
| `play` に素の Mobject を渡した | `TypeError: Unexpected argument ... passed to MLWindow.play()` | `FadeIn`/`Create` でラップするか、先に `self.add(...)` する |
| manimGL の `manimlib` 限定クラスを使った | インポートできない、または挙動が異なる | ManimCE 0.21.0 のクラス名で書く（RTM の名前空間はそれです） |

---

関連: [クイックスタート](02-クイックスタート.md) · [記録方法](03-録画メソッド.md) · [ManimCE ユーザーガイド](04-ManimCE-ユーザーガイド.md)
