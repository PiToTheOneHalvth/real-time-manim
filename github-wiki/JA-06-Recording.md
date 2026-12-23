> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · **日本語** · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 録画と並列

## 3 つの録画経路

| エントリポイント | ウィンドウ | フレーム供給元 | 用途 |
| --- | --- | --- | --- |
| `fast_record_scene` | 非表示 | フレーム単位の GPU 読み戻し → ffmpeg パイプ | 最速、バッチ描画 |
| `record_scene` | 表示 | 描画スレッドが present されるフレームをサンプリング | 観察 / インタラクティブ |
| `FrameServer` + `save_frame` | 非表示 | `render_at(t)` を随時 + PNG | スチール、サムネイル、絵コンテ |

3 つとも `sync → paint → tick` を共有するので、出力は同一です。

## fast_record_scene の流れ

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() が MLWindow を作成
  ├─ _AutoRecord が close() をラップ
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # フレームごとに evaluate + sync + tick
  │    └─ 毎フレーム読み戻し → ffmpeg stdin
  └─ close() → _finish_fast_record() → ffmpeg が締める
```

`fast_record_scene` のフレーム数は `Timeline.frame_times(fps)` から取り、`round(duration*fps)` は使いません。play の境界が単一フレーム再生と一致します。

`count_only=True` はファイルを書かずにシーンの構築と計測だけ。`segment=(start, end)` は MP4 ではなく BMP ディレクトリを書き出します。

## ffmpeg パイプ

- 録画は ffmpeg のサブプロセスを開き、staging buffer のピクセルを直接 stdin へ書き込む；
- fast record は Windows/Linux で共有 zero-copy readback リングから BGRA ピクセルを読み、macOS は既定で VideoToolbox を使います（`RTM_MAC_VT=0` で x264 pipe）。隠し録画は既定で present を省略（`RTM_NO_PRESENT=0` で無効化）。旧 BGR24/BMP 経路はフォールバックのみ；
- エンコーダ引数は `window/recording.py::fast_pipe_ffmpeg_args` にある；
- ハードウェアエンコーダーは明示指定時のみ：`encoder=` / `RTM_VIDEO_ENCODER`（`h264_nvenc`、`h264_qsv`、`h264_vaapi`、`h264_videotoolbox`）。`crf` / `preset` / `bitrate` / `threads` / `vaapi_device` で調整；
- `ffmpeg` は `PATH` に必要。無い場合は明示的なエラーになります。

`_finish_fast_record` は stdin を閉じてエンコーダの終了を待ちます。`close()` の順序により、Vulkan を壊す前にエンコードが終わることが保証されます。

## FrameServer

```python
fs = FrameServer(MyScene)       # 一度の construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # 描画 + 読み戻し
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG エンコード/書き込みはスレッドプール
fs.flush()
fs.close()
```

- ウィンドウは既定で非表示；
- `render_at` は単一フレームを描画し、前フレームに依存しません；
- `save_frame_async` は有限キュー + スレッドプールを使い、メインスレッドには GPU 読み戻しだけ残します。

## jobs=N 並列

### 計画

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # import できる Scene クラスのみ
  ├─ FrameServer(scene) をプローブ # 一度 construct して n_frames を得る
  ├─ ウィンドウが 1 つだけか確認
  └─ {jobs, scene_ref, n_frames} を返す
```

`jobs` は非表示ウィンドウで、`count_only` でも `segment` でもないときにだけ効きます。インスタンス、lambda、関数内定義クラスは単一プロセスへフォールバックします。

### 分割

`_record_worker.frame_block(n_frames, jobs, index)` はフレーム範囲を連続ブロックへ切ります。先頭の `n_frames % jobs` 個の worker は 1 フレーム多く受け、結合後はちょうど完全な列になります。

各 worker：

1. 自分のプロセスでシーンを import する；
2. 自分の非表示 `MLWindow` を作る；
3. `FrameServer(scene)` でもう一度 `construct()` する；
4. 自分の範囲だけ描画する；
5. `seg_XXX.mp4` へ書く；
6. 親が ffmpeg concat で非可逆なく結合します。

### prepare の共有

各 worker は mobject をやっぱり再構築します（pickle できない）。ただし高コストな純データは 1 回で済ませられます：

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # 親で 1 回計算、worker は読み込むだけ
        grid = shared_prepare("grid-v2", build_grid)
```

- 親は `prepare()` を 1 回実行して pickle に書く；
- worker は `prepared()` で読み込む；
- `shared_prepare(key, builder, version=...)` はプロセス間ロック付きの汎用ディスクキャッシュ；
- `RTM_PREPARE_DIR` は永続キャッシュの場所として使えます。

### 音声とサブタイトル

worker は `add_sound` のキューと `play(subcaption=...)` の条目を `.sounds.json` / `.subcaptions.json` に書き、親が結合後に音声の mux と SRT 生成をまとめます。

## 録画の制約

- ウィンドウはプロセスに 1 つ。並列は複数ウィンドウではなく複数プロセスです。
- `jobs=N` の worker は各アニメーションの `finish()` / `clean_up_from_scene()` を実行しません。この副作用に依存するシーンは `jobs=None` を使ってください。
- fast record は指定した `width=`/`height=`/`fps=` に従い、既定は 1920×1080 @ 60fps です。
- `cleanup=True` は今回の実行の一時的な出力だけを消し、`media/Tex` / `media/texts` のキャッシュには触れません。

## 主要ファイル

- `real_time_manim/record.py`：`fast_record_scene`、`record_scene`、`_parallel_plan`、`_fast_record_parallel`
- `real_time_manim/_record_worker.py`：worker ごとのフレームブロックとエンコード
- `real_time_manim/prepare.py`：`prepared`、`shared_prepare`
- `real_time_manim/window/recording.py`：ffmpeg パイプ、`_AutoRecord`
