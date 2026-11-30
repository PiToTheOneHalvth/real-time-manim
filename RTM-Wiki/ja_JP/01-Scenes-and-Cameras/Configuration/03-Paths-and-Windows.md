# パスとウィンドウ

`config` 内で**出力パス**（`media_dir` 周りのディレクトリテンプレート群）と**ウィンドウ**（OpenGL プレビューウィンドウの位置・サイズ・フルスクリーン）を制御するキーは、RTM では**最終クリップパスに対して一切配線されていません**。RTM の出力はあなたが指定した唯一のファイルパス（`out_path`）そのものであり、ウィンドウは `MLWindow(w, h, hidden)` によって制御されます。

**例外**: `tex_dir` / `text_dir` / `assets_dir` は**中間生成物**（LaTeX/Typst のコンパイルディレクトリ、`Text` の svg、画像/音声の検索ディレクトリ）に対しては引き続き有効です。また `tex_template` / `tex_template_file` は実際に有効です（2026-10-17 測定、以下の表を参照）。

必要なことはすべて可能です。エントリポイントが変わっただけです。対応関係については本ページ末尾のサンプルを、パラメータの詳細は [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) を参照してください。

## パラメータ

### `config` 出力パスキー（チートシート C; 最終クリップは接続されておらず、中間生成物は `tex_dir` / `text_dir` / `assets_dir` を参照）

**動作**: ManimCE では、この一連のキーは `media/videos/...` や `media/Tex` のようなディレクトリテンプレートを組み立てます。RTM の**最終クリップ**はこのテンプレートを経由しません。生成物は単一のファイル `out_path` です（録画後に自動的にクリーンアップされる一時的な manim の `media/` ディレクトリを伴います）。しかし manim 自身の LaTeX / Text / 画像パイプラインは依然として動作しており、それらが読み取るディレクトリキーは引き続き有効です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | 最終クリップは接続されていません。出力ルートディレクトリテンプレートは無意味で、RTM にはファイルパス `out_path` が直接渡されます。ただし `tex_dir` / `text_dir` はそのサブディレクトリにデフォルト設定されているため、変更すると LaTeX / Text の中間生成物も移動します。またクリーンアップヘルパー `util.clear_media()` は `<cwd>/media` のみを削除し（`real_time_manim/util.py:144-166`）、**`config.media_dir` には追従しません** |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | 接続されていません：上記と同じ |
| `sections_dir` | `str` | `{video_dir}/sections` | 接続されていません：セクション分割出力の場合、シーンに分割して個別に録画します |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | 接続されていません |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | 接続されていません：RTM には部分キャッシュがなく、部分ムービーは生成されません |
| `tex_dir` | `str` | `{media_dir}/Tex` | **中間生成物に対して有効です**：LaTeX/Typst のコンパイルディレクトリは正確に `config.get_dir("tex_dir")` です（`manim/utils/tex_file_writing.py:105,202,277`、`manim/utils/typst_file_writing.py:84`）。変更すると `.tex`/`.svg` の中間ファイルが移動します（2026-10-17 測定: 一時ディレクトリに設定した後、`Tex('a + b')` の `.tex`/`.svg` が実際にそこに配置されました）。**接続されていないのは最終クリップの出力パスのみです**（RTM は `out_path` のみを使用します）。デフォルトでは `media/` の下にあります。レコーダーの `cleanup` はそれを削除しません（LaTeX キャッシュを消去するには `clear_tex_cache()` を使用してください） |
| `text_dir` | `str` | `{media_dir}/texts` | **中間生成物に対して有効です**：`Text` の svg キャッシュディレクトリは正確に `config.get_dir("text_dir")` です（`manim/mobject/text/text_mobject.py:841,1388`；2026-10-17 測定、`Text('hello rtm')` が変更したディレクトリに配置されました）。上記と同じです |
| `log_dir` | `str` | `{media_dir}/logs` | 接続されていません：RTM はログファイルを書き込まず、出力は端末に送られます |
| `assets_dir` | `str` | `./` | **検索ディレクトリに対して有効です**：`get_full_raster_image_path` / `get_full_svg_image_path`（`manim/utils/images.py:27-38`、音声 `manim/utils/sounds.py:24` も同様）は、`config.get_dir("assets_dir")` をデフォルトの検索ディレクトリの1つとして扱います。最初に指定した相対パスをそのまま試し、次に `assets_dir` の下に同名のファイルを探します（2026-10-17 測定: 変更後、新しいディレクトリ内の同名の png が `ImageMobject` で見つかりました）。**接続されていないのは最終クリップの出力パスのみです** |
| `input_file` | `str \| Path` | — | 接続されていません：RTM には「レンダリングされるスクリプト」という概念がありません |
| `scene_names` | `list[str]` | `[]` | 接続されていません：どのシーンをレンダリングするかは、自分のスクリプト内で呼び出す `fast_record_scene` によって決まります |
| `custom_folders` | `str` | `False` | 接続されていません（カスタムディレクトリ構造は `media_dir` とともに機能しません） |
| `tex_template` | `TexTemplate` | デフォルトテンプレート | **実際に有効です**：`config.tex_template` は実際の `TexTemplate` オブジェクトです（2026-10-17 測定、`type(...) == TexTemplate`、`hasattr(..., "add_to_preamble") == True`）。また RTM は manim 自身の LaTeX パイプラインを経由します（`manim/utils/tex_file_writing.py:56-57,98-99` が `config["tex_template"]` を直接読み取ります）。測定: テンプレートにカスタムコメント行を追加した後、書き出された `.tex` にその行が含まれています |
| `tex_template_file` | `Path` | `""` | **実際に有効です**：このキーが空でない場合、`tex_template` のゲッターは `TexTemplate.from_file(...)` を実行します（`manim/_config/utils.py:1811-1820`）。設定することはテンプレート全体を置き換えることと同じです |
| `plugins` | `list[str]` | `[]` | 接続されていません：プラグインは manim のコマンドラインによって読み込まれますが、RTM はコマンドラインを経由しません |
| `log_to_file` | `bool` | `False` | 接続されていません |
| `ffmpeg_loglevel` | `str` | `ERROR` | 接続されていません：RTM は ffmpeg を自身で起動します（stderr は直接破棄されます）。このキーは到達できません |
| `notify_outdated_version` | `bool` | `True` | 接続されていません |
| `no_latex_cleanup` | `bool` | `False` | 接続されていません：RTM の `cleanup` は今回の実行の一時出力のみを削除し、決して `media/Tex` は削除しません。LaTeX 中間生成物を削除するには `clear_tex_cache()` を使用してください |
| `preview_command` | `str` | `""` | 接続されていません：レンダリング後、自分でプレイヤーを開いて視聴してください |

> 注意:
>
> - 最もよくある落とし穴: `media_dir` テンプレートで出力ファイルを「整理」してから `media/videos/xxx/1080p60/` を探すこと — RTM はそのパスを生成しません。ファイルは `out_path` が指定した場所に正確に存在します（存在しないサブディレクトリは自動的に作成されます）。
> - RTM の `cleanup` は今回の実行の一時出力のみを削除します。共有の `media/Tex` と `media/texts` キャッシュはそのまま残ります。

### `config` ウィンドウキー（チートシート D、すべて接続されていません）

**動作**: ManimCE では、この一連のキーは OpenGL プレビューウィンドウ（位置、サイズ、フルスクリーン、デバッグスイッチ）を設定します。RTM のウィンドウは `MLWindow(w, h, hidden)` によって作成され、サイズは 1920×1080 のみです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | 接続されていません（DearPyGUI コントロールパネル; RTM にはありません） |
| `gui_location` | `tuple[int,...]` | `(0,0)` | 接続されていません |
| `fullscreen` | `bool` | `False` | 接続されていません：録画出力はウィンドウがフルスクリーンかどうかに関係なく常に 1920×1080 フレームです |
| `window_position` | `str` | `UR` | 接続されていません：RTM はウィンドウ位置を管理しません（ポップアップ位置はシステムに従います） |
| `window_size` | `str \| tuple` | `default` | 接続されていません：ウィンドウサイズは `MLWindow(w, h)` の2つのパラメータで指定し、1920×1080 のみです |
| `window_monitor` | `int` | `0` | 接続されていません（どのモニターにレンダリングするか） |
| `force_window` | `bool` | `False` | 接続されていません：ウィンドウを開くには `fast_record_scene(hidden=False)` または `record_scene` を使用します |
| `enable_wireframe` | `bool` | `False` | 接続されていません（ワイヤーフレームデバッグ） |
| `use_projection_fill_shaders` | `bool` | `False` | 接続されていません（OpenGL シェーダー互換性スイッチ; RTM は独自のレンダーパイプラインを使用します） |
| `use_projection_stroke_shaders` | `bool` | `False` | 接続されていません（上記と同じ） |
| `media_embed` | `bool \| None` | `False` | 接続されていません（Jupyter 埋め込み動画） |
| `media_width` | `str` | `60%` | 接続されていません（上記と同じ） |

> 注意: `hidden` は RTM ウィンドウの唯一の可視性スイッチです（コンストラクタパラメータまたは `fast_record_scene(hidden=...)`）。これは**あなたのデスクトップ**上にウィンドウがポップアップするかどうかにのみ影響します。録画されたビデオ内容はまったく同じです。これにはクリップ比較があります。`MLWindow` サンプルは [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) を参照してください。

### RTM 側の対応関係：パスは `out_path` に、ウィンドウは `MLWindow` に

| やりたいこと | RTM での使用 | 参照 |
| --- | --- | --- |
| 出力ファイルを指定する | `fast_record_scene(..., out_path="my.mp4")` | `out_path` サンプルは [05](05-RTM-Record-and-Window-Options.md) を参照 |
| サブディレクトリに出力する | `out_path="clips/my.mp4"`（ディレクトリは自動的に作成されます） | 上記と同じ |
| ウィンドウサイズ | `MLWindow(w, h)`（1920×1080 のみ） | `MLWindow` サンプルは [05](05-RTM-Record-and-Window-Options.md) を参照 |
| ウィンドウの可視性 | `fast_record_scene(..., hidden=...)` | 上記と同じ |
| レンダリング中に視聴する / ライブ録画 | `record_scene(...)` | `record_scene` サンプルは [05](05-RTM-Record-and-Window-Options.md) を参照 |
| manim の一時ディレクトリを保持する | `fast_record_scene(..., cleanup=False)` | [05](05-RTM-Record-and-Window-Options.md) |

#### サンプル: config -> RTM 対応関係

このサンプルは単一のパラメータを示すのではなく、上の2つの表の「誰が主導権を握るか」の関係を画面上でアニメーションします。`config` キーの1行と、RTM の実際のエントリポイントの1行です。

```python
from real_time_manim import Scene, Text, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # manim ウィンドウ "self" を RTM ウィンドウ "win" にバインド
        title = Text("config  ->  RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # タイトル行
        rows = VGroup(
            Text("media_dir / video_dir  ->  out_path = my.mp4", font_size=30, color=GREY_B),
            Text("window_size / window_position  ->  MLWindow(w, h)", font_size=30, color=GREY_B),
            Text("fullscreen / force_window  ->  hidden", font_size=30, color=GREY_B),
            Text("preview  ->  hidden=False", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(title, DOWN, buff=0.7)   # 4つの行をレイアウト
        self.add(title)   # タイトルをシーンに追加
        win.play(Write(title), run_time=0.7)   # タイトルを書く
        for row in rows:   # 対応行を1つずつ画面に表示
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.4)   # 1行をフェードイン
        win.play(Wait(0.5))   # 0.5秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 最初に "config -> RTM" タイトルを書き、その後4つの対応行を1つずつフェードインします。

- ディレクトリテンプレートは `out_path` になります。
- ウィンドウサイズ/位置は `MLWindow(w, h)` になります。
- フルスクリーン/強制ウィンドウ表示は `hidden` になります。
- レンダリング後プレビューは `hidden=False` になります。

最後に0.5秒待って停止します。この動画はこのページの要約版です。左側の `config` キーはすべて接続されておらず、右側が RTM の実際のエントリポイントです。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> 注意: 対応関係を思い出せないときは、一言で十分です。「パス = `out_path`、ウィンドウ = `MLWindow`、残りの config キーは存在しないものとして扱う」。
>
> RTM の `cleanup` は今回の実行の一時出力のみを削除します。`media/Tex` と `media/texts` は残るので、キャッシュはレンダリング間で機能し続けます。

2つのエンジンはピクセル単位で同一です（168フレーム / 2.80秒）。このページのすべての `config` キーは画面上の効果がなく、クリップを生成する唯一のものはこの対応アニメーションです。

---

関連: [01-Quality-and-Output](01-Quality-and-Output.md) | [02-Frame-and-Coordinates](02-Frame-and-Coordinates.md) | [04-ManimCE-CLI-Cheat-Sheet](04-ManimCE-CLI-Cheat-Sheet.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)
