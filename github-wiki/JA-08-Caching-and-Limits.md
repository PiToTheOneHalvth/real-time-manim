> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · **日本語** · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 キャッシュ・性能・制限

## キャッシュの階層

RTM の性能は「同じ作業を毎フレームやり直さない」ことから来ています。キャッシュは数層に分かれています：

| キャッシュ | 場所 | 無効化のきっかけ |
| --- | --- | --- |
| テキスト/数式コンパイル | manim の `media/Tex`、`media/texts` | 内容の変更 / `clear_tex_cache()` |
| ImageMobject テクスチャ | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| batch 送信のリプレイ | `_rtm_quad_run` / `_rtm_poly_run` | ジオメトリ・ビューポート・色の変更 |
| mesh 投影 | `MeshBatch._projected`、`_idx_key`、`_lit_key` | `mark_geometry_dirty()` / ビューポート変更 |
| 静的レイヤー | `MLWindow._static_layer` | カメラ/背景/アップデータの変更 |
| 3D 面シェーディング | `mob._rtm_shade_cache` | ジオメトリ/色/光源の変更 |

### テキストと数式

- `[typst]` extra を導入すると `MathTex` はプロセス内 Typst バックエンドを使い、LaTeX 不要；
- コンパイル済み出力は manim のメディアキャッシュに載る；
- 並列 worker は専用のメディアディレクトリを持つので、SVG と一時ファイルが衝突しない；
- `restore_tex_cache` / `save_tex_cache` はマシン間でコンパイルキャッシュを運びます。

### 画像

`send_image`は本当に変わったテクスチャだけに仕事します：

- 全面透明の画像はピクセル処理に入る前に alpha でスキップ；
- 静止画像は opaque RGBA buffer・digest・ctypes コピーをキャッシュ；
- 均一 alpha の `set_opacity` は quad の opacity だけ変え、ピクセル alpha は書き直しません；
- ピクセル単位のマスクはやはり再転送（カメラフレームは revision カウンター頼み）。

### mesh

- `append_indexed` は一意頂点の投影を 1 回だけ実行；
- ビューポートとジオメトリが変わらなければ、投影・gather・インデックスバッファーは再利用；
- 手動で無効化したいときは `mark_geometry_dirty()`。

### 静的レイヤー

アップデータを持たないルートは 1 枚のテクスチャへベイクでき、以後毎フレームは image quad 1 枚だけ。代償は「ピクセルの凍結」なので、他のオブジェクトへ書き込むものを含めアップデータが 1 つでもあればベイクは無効です。

## 性能モデル

1 フレームのコストは大きく分けて次の三部分：

```text
CPU: 描画ユニットを walk → 投影 → ネイティブコマンド/頂点を詰める
GPU: 転送 → mesh → painter → 画像 → ポスト
IO:  読み戻し → ffmpeg（録画中）
```

1080p でよくある経験値：

- 空の `FrameServer.render_frame` はミリ秒オーダー；
- テキスト/曲線が多いシーンは CPU の送信器と頂点数に支配される；
- 大きな mesh の主コストは Python の投影 + 頂点転送で、ドローコールではない；
- bloom/トーンマップは全画面コピー 1 枚 + 半解像度パスで、1080p なら GPU 約 0.4 ms；
- `jobs=N` は線形に伸びません。読み戻し・エンコード・メモリ帯域・プロセス起動がどれもゲインを削ります。

## 診断

`RTM_DIAGNOSTICS=1` は play に 1 行出します：

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

意味：

- `static=on/off`：静的レイヤーが参加したか；
- `mesh=...v`：この play の mesh 頂点ピーク数。262k/524k に近づいたら注意；
- `tex_uploads`：実テクスチャ転送の回数；
- `post=on/off`：ポスト処理が有効か。

`RTM_AUTO_DEPTH_DEBUG=1` は自動深度経路のルート数と頂点数を出します。

## ハードな制約

- **出力形式**：既定は 1920×1080@60。320–7680 px の偶数辺（面積 ≤ 33.2 Mpx）と 1–240 の整数 fps を受け付け、テスト済みマトリクス外では warning を 1 回、異常値では `OutputFormatError` を出します。
- **プロセスに 1 ウィンドウ**：ネイティブな Vulkan 状態はプロセスグローバル。並列録画は複数プロセスです。
- **mesh にピクセル単位の透明ソートなし**：同一平面の半透明ジオメトリは提出順でブレンド。
- **状態を持つアニメーション**：`Rotate`、`SpeedModifier`、アップデータ付き、外部状態依存の `interpolate_mobject` は任意シークで純関数の意味を保証できません。
- **macOS**：MoltenVK が必要（`brew install molten-vk`）。bloom、lit mesh、painter depth は 2.0.14 で macOS 上検証済み。dylib に無い任意のバッチ加速は Python パスへ自動フォールバックします。
- **ffmpeg**：録画には `PATH` に必要。

## よくあるボトルネック

| 症状 | ありがちな原因 | 対処 |
| --- | --- | --- |
| テキストが多いと遅い | 毎フレームグリフを再コンパイル/再送信 | キャッシュを使う。毎フレームの `Text` 再構築を避ける |
| 曲面が遅い | painter が面ごとに送信 | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| 録画のフレーム数が違う | `duration*fps` 推算 | `Timeline.frame_times` を使う |
| 並列チャンクの境が飛ぶ | H.264 の I フレーム量子化 | 中間を無損にする、または同一キーフレームで比較 |
| 画面の半分が消える | 頂点数が `MAX_VERTICES` 超 | シーン分割 / bezier の分割数を下げる |
| mac で起動しない | MoltenVK 無し | `brew install molten-vk` |

## 主要ファイル

- `real_time_manim/render/image.py`：画像テクスチャキャッシュ
- `real_time_manim/window/core.py`：静的レイヤー、mesh 送信
- `real_time_manim/window/play.py`：静的レイヤー準備、診断行
- `real_time_manim/render/util.py`：3D シェーディングキャッシュ
- `real_time_manim/util.py`：テキストキャッシュヘルパ

> シーンタイプ別の実測加速比は [09 シーンタイプ別の性能](JA-09-Performance) に。
