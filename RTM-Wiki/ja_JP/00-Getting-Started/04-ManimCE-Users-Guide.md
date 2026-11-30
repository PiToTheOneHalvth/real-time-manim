# ManimCE ユーザーガイド

これまでに **ManimCE**（`manim` コマンドライン）でアニメーションを作成したことがあるなら、このページでは各関数を real-time-manim の対応物に対応付けます。**RTM には `manim` コマンドも、コマンドラインフラグもなく、`manim.cfg` も読み込みません。**

## 最速の移行（3つのステップ）

1. インポートを `from manim import ...` から `from real_time_manim import ...` に変更します（RTM は完全な ManimCE 0.21.0 を同梱しています — 図形、色、アニメーションは**まったく同じように**使用されます）；
2. 各 `construct` の先頭に2行追加します：`win = MLWindow(960, 540)` と `win.scene = self`、そして末尾に `win.close()` を追加します；
3. コマンドラインでのレンダリングを `fast_record_scene(SceneName, out_path="xxx.mp4")` に置き換えます。

## 関数対応表

| ManimCE | RTM | 備考 |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | コマンドラインは全く存在しません。関数を通してレンダリングします |
| `from manim import *` | `from real_time_manim import *` | 同じ名前空間です（RTM は ManimCE を同梱） |
| `self.play(...)` | `win.play(...)` | RTM では再生はウィンドウを通して行われます。ウィンドウがバインドされた後は `self.play` も機能しますが、内部的に `self.play` を呼び出すシーンメソッド（`move_camera` など）は先に `self.play = win.play` とする必要があります |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` は `real_time_manim.vulkan_bind` からインポートされます（トップレベルの `from real_time_manim import *` にも含まれます） |
| `-ql / -qm / -qh / -qp / -qk` | なし | 唯一の品質は 1920×1080@60 です。それ以外は強制補正され `[rtm] forcing ...` と表示されます |
| `--fps 30` | なし | フレームレートは 60 のみです |
| `-o name` | `out_path="xxx.mp4"` | `.mp4` で終わるファイルパスを直接渡します |
| `--format png` / `-s`（最終フレーム保存） | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | 任意のフレームをO(1)でPNGとして保存します。セグメントをBMPファイルのディレクトリとしてエクスポートします |
| `--save_sections` / `next_section` | なし（ファイルを生成しません） | 複数のシーンに分割してそれぞれを録画するか、ffmpegでカットします |
| `--renderer cairo/opengl` | なし | RTM は常に Vulkan です。選択肢はありません |
| `-a, --write_all` | 各自で呼び出します | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | フレーム数のみカウントします。キャプチャもファイル書き込みもしません |
| `-t, --transparent` | なし | 出力は決して透明になりません（黒背景） |
| `manim.cfg` | ほとんど読み込まれません | いくつかのキーのみが有効です：`background_color`（背景色、変更可能 — [品質と出力](../01-Scenes-and-Cameras/Configuration/01-Quality-and-Output.md) 参照）、`seed`、tex パス |
| `Scene.render()` / file_writer | 存在しません | RTM は `setup() → construct() → tear_down()` を自身で実行します |
| `MathTex(...)` | 同じ名前 | typst がインストールされていれば Typst でコンパイルされます — **LaTeX は不要**です。typst がない場合は LaTeX にフォールバックします |
| `Tex(...)` | 同じ名前 | 常に LaTeX が必要です |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | 対話型プレビューはフレームプレビューウィンドウに置き換えられます |
| `self.add_sound(...)` | 同じ名前 | 動作します。`gain` は乗数ではなく **dB** 単位です |
| `%%manim` Jupyter マジック | なし | スクリプトを直接実行します。マジックは不要です |

各フラグの行単位のクイックリファレンスについては、[ManimCE CLI早見表](../01-Scenes-and-Cameras/Configuration/04-ManimCE-CLI-Cheat-Sheet.md) を参照してください。

## 最小限のシーン構成

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する（サイズは1920×1080に強制補正されます）
        win.scene = self   # シーンをウィンドウにバインドする（必須）
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 正方形を1秒かけて描画する
        win.play(sq.animate.scale(1.5), run_time=1.0)   # 正方形を拡大する
        win.play(Wait(0.5))   # 0.5秒待機する
        win.close()   # ウィンドウを閉じる（必須。そうしないとビデオがディスクに書き込まれません）

fast_record_scene(MyScene, "my_scene.mp4")# プロジェクトディレクトリ内の my_scene.mp4 にエクスポートする
```

2つの厳格なルールに注意してください：`win.scene = self` がないと `play` は即座にエラーになります。`win.close()` がないとビデオエンコーディングが終了せず、ファイルが空になる可能性があります。

## エラー対応表

| 実行した内容 | 表示される内容 | 修正方法 |
| --- | --- | --- |
| `import real_time_manim` の前に `import manim` をした | `RuntimeWarning`（クラスの同一性が外部のmanimから来ています） | 常に `real_time_manim` を最初にインポートする |
| `play` に裸の Mobject を渡した | `TypeError: Unexpected argument ... passed to MLWindow.play()` | `FadeIn`/`Create`/`Write` でラップするか、先に `self.add(...)` する |
| `win.scene = self` を忘れた | `RuntimeError: win.play() called before the scene was bound...` | `construct` 内でバインドする |
| `win.close()` を忘れた | 空または不完全な出力ファイル | 最後に `win.close()` を呼ぶ |
| `play` に未知のパラメータを入れた | 警告が出力される：`unsupported keyword(s) ... ignored` | `run_time`/`rate_func` のみ渡す。他のすべてはアニメーションコンストラクタに渡す |
| `next_section` でセクション分割しようとした | 何も出力されない | シーンに分割するか、ffmpeg でカットする |
| `Scene.render()` を呼んだ | 誰も呼び出さないので出力なし | `fast_record_scene` / `record_scene` を使う |
| `MathTex` が `latex error converting to dvi` を報告する | LaTeX がなく、typst ルートも失敗した | `real-time-manim[typst]` をインストールするか、数式のエスケープを確認する（raw文字列として書く） |

---

関連: [クイックスタート](02-Quickstart.md) · [ManimCE CLI早見表](../01-Scenes-and-Cameras/Configuration/04-ManimCE-CLI-Cheat-Sheet.md) · [RTM記録とウィンドウオプション](../01-Scenes-and-Cameras/Configuration/05-RTM-Record-and-Window-Options.md)