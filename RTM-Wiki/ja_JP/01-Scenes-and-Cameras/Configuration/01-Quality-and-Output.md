# 品質と出力

manim の `config` にある「品質と出力」を司るキー群——解像度、フレームレート、フォーマット、出力ファイル名など——は、RTM では**ほとんど配線されていません**。RTM は manim のレンダラーを通さず、品質は 1920×1080@60 に固定され、フレームレートと出力ファイル名は録画関数の `fps` / `out_path` で与えられます。

このページ全体で実際に配線されているキーは1つだけです: `background_color`(背景色)。変更すると効果がすぐに現れます——下にクリップがあります。他に2つの例外があります。`seed` は間接的に効果を持ち、`renderer` はむしろ入力すべきではないものです。

## 引数

### `config` 品質・出力キー(ほとんど配線されていない; `seed` / `renderer` は表参照)

**機能**: ManimCE ではこのキー群が解像度、フレームレート、出力フォーマット、ファイル名などを制御します。RTM は品質・出力経路を一切読み取りません(スクリプトに記述しても画面上の効果はありません)。例外は2つだけです。`seed` は `Scene.__init__` を通じて間接的に乱数を固定し、`renderer` は同梱の ManimCE が読み取ります(そのため入力しないでください)。

以下の表は、項目ごとに RTM の配線状況と「誰がこれを担当しているか」を示します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `pixel_width` | `int` | `1920` | 配線されていません: 出力幅は常に 1920 で、`MLWindow(w, h)` のサイズによって決まります(1920×1080 のみ渡せます) |
| `pixel_height` | `int` | `1080` | 配線されていません: 出力高さは常に 1080 で、上記と同じです |
| `quality` | `str \| None` | `high_quality` | 配線されていません: `low_quality` / `medium_quality` / `high_quality` / `production_quality` / `fourk_quality` を**入力できます**が、RTM には 1920×1080@60 の単一の階層しかないため、何を入力しても映像は変わりません |
| `frame_rate` | `float` | `60` | 配線されていません: フレームレートは `fast_record_scene(fps=...)` で与えられ、60 のみがサポートされます。それ以外は強制的に補正されます |
| `format` | `str \| None` | `mp4` | 配線されていません: `png` / `gif` / `mp4` / `webm` / `mov` を**入力できます**が、RTM は `mp4` のみを出力します。フレームごとに1枚の画像を得るには `segment=(...)` を使って BMP をエクスポートしてください |
| `output_file` | `str` | `""` | 配線されていません: 出力ファイル名は `fast_record_scene(out_path=...)` で与えられます |
| `background_color` | `ManimColor` | `BLACK` | **配線されています**: 動作する唯一のキーです。下記セクションを参照 |
| `background_opacity` | `float` | `1` | 配線されていません: 0〜1 を**入力できます**が、RTM が送るクリアカラーは RGB しかないため、出力は常に不透明です |
| `transparent` | `bool` | `False` | 配線されていません: RTM は透明背景を出力しません(上の行に 0 を入れても効果はありません) |
| `save_last_frame` | `bool` | `False` | 配線されていません: 1フレームだけ必要な場合は、`segment=(n, n+1)` を使って BMP をエクスポートしてください |
| `write_to_movie` | `bool` | `True` | 配線されていません: ファイルを書き出したくない場合は `count_only=True` を使用してください(フレームを数えるだけで何も書き出しません) |
| `write_all` | `bool` | `False` | 配線されていません: RTM には「ファイル内の全シーンをレンダリングする」という概念がありません。特定のシーンをレンダリングするには、自分のスクリプトで1つずつ呼び出してください |
| `save_sections` | `bool` | `False` | 配線されていません: セクション分割された出力が必要な場合は、複数のシーンに分割して別々に録画してください |
| `zero_pad` | `int` | `4` | 配線されていません(PNG インデックスのゼロ埋め桁数。RTM は PNG シーケンスを出力しません) |
| `movie_file_extension` | `str` | `.mp4` | 配線されていません: 常に `.mp4` |
| `from_animation_number` | `int` | `0` | 配線されていません: N番目のアニメーションからレンダリングを開始するには、その前の `win.play(...)` 呼び出しをコメントアウトしてください |
| `upto_animation_number` | `int` | `-1` | 配線されていません: 上記と同じです。ある時点までレンダリングするには、その後の `win.play(...)` 呼び出しを削除してください |
| `preview` | `bool` | `False` | 配線されていません: レンダリング中に視聴するには、`fast_record_scene(hidden=False)` または `record_scene` を使用してください |
| `show_in_file_browser` | `bool` | `False` | 配線されていません |
| `verbosity` | `str` | `INFO` | 配線されていません: `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL` を**入力できます**が、RTM のログ量は `fast_record_scene(verbose=...)` によって制御されます |
| `progress_bar` | `str` | `display` | 配線されていません: `display`/`leave`/`none` を**入力できます**が、RTM は `[FastRecord] Saved: ...` という1行しか出力しません |
| `disable_caching` | `bool` | `False` | 配線されていません: RTM には部分動画キャッシュがなく、毎回フルレンダリングです |
| `flush_cache` | `bool` | `False` | 配線されていません(クリアするキャッシュがありません) |
| `max_files_cached` | `int` | `100` | 配線されていません(上記と同じ) |
| `disable_caching_warning` | `bool` | `False` | 配線されていません |
| `seed` | `int \| None` | `None` | **間接的に効果を持ちます**: `Scene.__init__` の `random_seed` のデフォルト値は `config.seed` です(明示的に渡さない場合はそこから取得され、その後 `random.seed(...)` / `np.random.seed(...)`、`manim/scene/scene.py:180,223-224`)。`config.seed = 42` も同様に乱数を固定します。乱数を固定するには、明示的に `random_seed=...` を渡すことが依然として推奨されます([Special Scenes / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) 参照) |
| `renderer` | `RendererType` | `cairo` | **入力しないでください**: RTM のレンダラーは実際には Vulkan であり、この値によって OpenGL に切り替わることはありませんが、**同梱の ManimCE コードの多くがこれを読み取ります**(`Scene.__init__` がレンダラー/`mouse_point` を選択、`VMobject` のクラス選択など)。`opengl` を入力すると動作が変わったり壊れたりするため、「まったく効果がない」わけでは決してありません |
| `dry_run` | `bool` | `False` | 配線されていません: ファイルを書き出さずにパイプラインを実行する = `count_only=True` |
| `save_pngs` | `bool` | `False` | 配線されていません(**非推奨**): フレームごとの画像には `segment=(...)` を使用してください |
| `save_as_gif` | `bool` | `False` | 配線されていません(**非推奨**): RTM は GIF を出力しません。mp4 を自分で変換してください |

品質/出力を変更するには、RTM の対応するエントリポイントは以下の通りです(詳細なパラメータは [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) を参照):

| 変更したい項目 | RTM での指定方法 | 説明 |
| --- | --- | --- |
| 解像度 | `MLWindow(w, h)` | 1920×1080 のみ。それ以外を渡すと強制補正され、ヒントが出力されます |
| フレームレート | `fast_record_scene(fps=...)` | 60 のみ、同上 |
| 出力ファイル名 | `fast_record_scene(out_path=...)` | ファイルパスを直接指定します。`media_dir` ディレクトリテンプレートは通りません |
| 背景色 | `self.camera.background_color` | このページ下方のサンプル |
| ログ量 | `fast_record_scene(verbose=...)` | `True` はウィンドウごとに進行行を出力し、`False` はサイレントモードです |

これらのキーは画面上に表示するものがありません(`background_color` を除き、変更しても画像は生じません)。そのためこのセクションにはクリップがありません。実際に確認できるのは背景色だけで、次のセクションを参照してください。

> 注意: スクリプトにこのキー群を記述しても**エラーは発生しません**。また、大多数は**効果もありません**(2つの例外: `seed` は `Scene.__init__` の `random_seed` のデフォルト値を通じて間接的に乱数を固定します。`renderer` はむしろ**入力すべきではない**もので、同梱の ManimCE が読み取ります)。
>
> 最もよくある落とし穴は、`config.frame_rate = 30` とすれば 30fps の動画が生成されると考えることです。実際には RTM は常に 60fps で出力します。60fps 以外の動画が必要な場合は、レンダリング後に ffmpeg で自分で変換するしかありません。
>
> これらのキーに対応する ManimCE のコマンドラインフラグについては、[04-ManimCE-CLI-Cheat-Sheet](04-ManimCE-CLI-Cheat-Sheet.md) を参照してください。

### `background_color` / `background_opacity`

```python
self.camera.background_color: ManimColor = BLACK   # クリアカラー: RTM は毎フレームこれを読み取り、未設定の場合は config.background_color にフォールバックします
self.camera.background_opacity: float = 1.0        # カメラに記録されるだけです。不透明な MP4 はフェードしません(ManimCE と一貫)
```

| 引数                   | 型           | 既定値     | 説明                                                                                                                                        |
| -------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `background_color`   | `ManimColor` | `BLACK` | 配線されています: 任意の manim 色を**入力できます** — `"#12233a"`、`BLUE`、`"#e8e4d8"` など。RTM は毎フレーム `scene.camera.background_color` からクリアカラーを読み取り(未設定の場合は `config.background_color` にフォールバック)、ネイティブレイヤーへ送信します |
| `background_opacity` | `float`      | `1`     | 配線されていません: 0〜1 の読み書きはできますが、画像は変わりません。CE はフレームのアルファチャンネルにのみ入れ、不透明動画を書き出す際にアルファは破棄されるため、両エンジンの最終クリップはフルカラーになります(2026-10-19 以降、RTM と CE はフレーム単位で一致します。[01-Camera](../Cameras/01-Camera.md) 参照) |

#### サンプル: `background_color` の変更

同じシーンで `background_color` だけをある値に変更し(テキストが見やすいようにラベルの色も変更)、画面全体のベースカラーが切り替わります。2つのクリップがつなぎ合わされ、1つは濃紺、もう1つはオフホワイトです。

```python
from real_time_manim import Scene, Square, Text, WHITE, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundColorDemo(Scene):
    BG = "#12233a"    # 背景色: これを "#e8e4d8" に変更して再度実行すると、全体のクリアカラーが追従します
    TXT = "#e8e4d8"   # ラベルの色: 明るい背景では文字を読みやすく保つために暗い色が必要です

    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        self.camera.background_color = self.BG   # カメラに "background_color" を渡す: これがクリアカラー
        label = Text("background_color = %s" % self.BG, font_size=38,
                     color=self.TXT).to_edge(UP)   # 現在の背景色を画面に表示
        sq = Square(side_length=2.0, color=WHITE).set_fill(WHITE, 0.8).set_stroke(width=4)   # 白い正方形: 背景とのコントラスト
        self.add(label)   # ラベルをシーンに追加
        win.play(Create(sq), run_time=0.8)   # 白い正方形を描画
        win.play(sq.animate.scale(1.25), run_time=0.6)   # 正方形を少し拡大
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTM ウィンドウを閉じる


class BackgroundColorLight(BackgroundColorDemo):
    BG = "#e8e4d8"    # 同じシーンで、"background_color" をオフホワイトに交換するだけ
    TXT = "#12233a"   # ラベルを濃紺に戻す
```

このコードの動作: RTM ウィンドウを開き、シーンをそれにバインドし、`self.camera.background_color` を濃紺に設定します。そのフレーム以降、画面全体のクリアカラーがその色になります。

次に、現在の色を示す1行のテキストを画面に配置し、白い正方形を描画して少し拡大し、0.5秒待って停止します。`BackgroundColorLight` サブクラスは `BG` をオフホワイトに(ラベルの色を濃紺に)変更するだけで、動画の2番目のクリップを生成します。

動画では、ベースカラーが画面全体で濃紺からオフホワイトに切り替わる様子が確認できます。正方形、テキスト、アニメーションは完全に同じで、変わるのは単一のパラメータ、クリアカラーだけです。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/01-Quality-and-Output-background_color.mp4" controls width="560"></video>

> 注意:
>
> - `background_color` は毎フレーム再読み込みされるため、途中で変更しても即座に反映されます(サンプルでは開始時に一度設定するだけです)。
> - 色文字列には 16 進数の `"#rrggbb"` が最も堅牢です。テキストや図形の色を背景と対比させることを忘れないでください。サンプルでは明るい背景に対してラベルを濃紺に変更しています。
> - `background_opacity` / `transparent` に依存しないでください。RTM の出力は常に不透明な mp4 です。

---

関連: [02-Frame-and-Coordinates](02-Frame-and-Coordinates.md) | [03-Paths-and-Windows](03-Paths-and-Windows.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)