> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · **日本語** · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 概要とアーキテクチャ

## RTM とは

RTM は ManimCE の「演出家」役と Vulkan の「ラスタライザ」役を分離します。

- **ManimCE** がデータモデルを所有：`Mobject`、`Animation`、`Scene`、`Camera`、レイアウト、色、テキスト、グラフ。
- **RTM** がタイムライン、描画順、ネイティブへの頂点/テクスチャ転送、Vulkan 描画、読み戻し、録画を所有。

つまり `from real_time_manim import *` が渡すのはやはり ManimCE のクラスです。RTM は import 時に名前空間へパッチを当て、ネイティブレンダラーを `MLWindow` に接続します。

```text
ユーザースクリプト
  └─ Scene / Mobject / Animation   （ManimCE データモデル）
       └─ MLWindow                  （RTM ウィンドウ + ネイティブバインディング）
            ├─ sync / paint          （Python 側：順序・投影・コマンド）
            └─ vulkan_core.dll/.dylib/.so （ネイティブ側：Vulkan）
```

## コンポーネント

| 層 | 位置 | 責任 |
| --- | --- | --- |
| シーンとタイムライン | `real_time_manim/timeline.py`, `frames.py` | アニメーションのスケジューリング、フレームアドレッシング、`FrameServer` |
| ウィンドウと描画 | `real_time_manim/window/` | `MLWindow`、`sync`、描画キュー、録画 |
| 送信器 | `real_time_manim/render/` | 図形/テキスト/画像/メッシュをネイティブコマンドへ変換 |
| ネイティブ層 | `native/` | Vulkan 初期化、パイプライン、頂点構築、読み戻し、ポスト処理 |
| プラットフォーム層 | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## 5 つの実行モード

| モード | エントリポイント | 特徴 |
| --- | --- | --- |
| ライブウィンドウ | `MLWindow.play(...)` | 実時間に沿って進み、描かれながら見える |
| フレーム随時取得 | `FrameServer.render_frame(t)` | `construct()` は一度だけ、以降 O(1) |
| オフライン録画 | `fast_record_scene` | 非表示ウィンドウ、フレーム単位の読み戻し → ffmpeg |
| ライブ録画 | `record_scene` | 表示ウィンドウ、描画スレッドがフレームをサンプリング |
| 並列録画 | `jobs=N` | マルチプロセスで分割し、最後に非可逆なしで結合 |

`FramePreview` は同じフレームグリッドの上にスライダー/ターミナルの対話スクラブ UI を提供します。

## 設計上のトレードオフ

1. **フレームアドレス可能性を最優先**：シーンはタイムラインになり、任意の `t` は 0 から再生し直さず直接評価できます。
2. **描画経路は単一**：ライブ・スチール・録画・並列 worker はいずれも `sync → paint → native` を通るため、プレビューと本番動画が食い違いません。
3. **プロセスに 1 ウィンドウ**：ネイティブな Vulkan の状態はプロセスグローバル（`g_inst` / `g_dev` / `g_swapchain`）で、複数ウィンドウは未対応です。
4. **明示的な出力**：サイズとフレームレートは API が決めます（`MLWindow(w, h, fps=)` またはレコーダーの `width=`/`height=`/`fps=`）。既定は 1920×1080@60 で、テスト済みマトリクス外の合法な組み合わせには warning が 1 行出ます。
5. **ManimCE 互換**：`finish()`、`clean_up_from_scene()`、アップデータ、`z_index` はできる限り CE のセマンティクスに従います。

## コードマップ

```text
real_time_manim/
  __init__.py          # 名前空間の再構築、RTM エントリポイントの遅延エクスポート
  record.py            # fast_record_scene / record_scene / 並列スケジューリング
  frames.py            # FrameServer：一度構築し、任意フレームを描画
  timeline.py          # Timeline：begin/evaluate/render_at/frame_times
  preview.py           # インタラクティブプレビュー（スライダー / ターミナル）
  window/
    core.py            # DLL バインディング、カメラ公開、sync
    paint.py           # mobject 単位 → ネイティブ Add* 送信器
    paint_order.py     # CE の描画順と _PaintQueue
    play.py            # play ループ、タイムライン描画、静的レイヤー
    fast_surface.py    # 密な Surface GPU バッチ + 高速な剛体 Rotate
    recording.py       # スクリーンショット、ffmpeg パイプ、録画ライフサイクル
  render/              # 図形/テキスト/画像の送信、シェーディング、キャッシュ
native/
  vulkan_init.c        # instance/device/スワップチェーン/レンダーパス/パイプライン
  vulkan_draw.c        # コマンド再生、頂点転送、コマンドバッファー記録
  vulkan_texture.c     # 画像テクスチャパイプラインとインターリーブ描画
  vulkan_post.c        # bloom / トーンマップの後処理
  platform.c/.m/.linux.c        # プラットフォームエントリ、シェインプール、読み戻し
  readback_common.c    # Windows/Linux 共有 readback リング
  draw_state.c         # 共有プリミティブキュー + 高速 run 送信
```

> 次章は `Scene` のライフサイクルと `MLWindow` から始めます。
