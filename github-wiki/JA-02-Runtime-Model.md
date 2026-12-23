> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · **日本語** · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 実行モデル

## Scene のライフサイクル

RTM は ManimCE の `Scene.render()` を駆動しません。レコーダーはライフサイクルを明示的に実行します：

```text
scene.setup()
scene.construct()
scene.tear_down()
```

実装は `record.scene_lifecycle()`。あなたが書くのは `construct()` だけで、その中で：

1. `MLWindow` を作成する；
2. `win.scene = self` でシーンをバインドする；
3. `self.add(...)` で静的コンテンツを置く；
4. `win.play(...)` でアニメートまたは待機する；
5. `win.close()` で締める（録画中はこれ自体がエンコードも終了します）。

`MLWindow` はプロセス内に生存ウィンドウをちょうど 1 つだけ許すレジストリを持ちます。2 つ目は即座に例外です。ネイティブな Vulkan の状態がプロセスグローバルだからです。

## ウィンドウ初期化

`MLWindow.__init__` はだいたい次のことをします：

- `ctypes.CDLL` で `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` を探して読み込む；
- エクスポート関数（`Vulkan_Init`、`AddRect`、`AddImageQuad`、`AddMesh...`）をバインドする；
- `Vulkan_InitEx(w, h, hidden)` を呼んで instance / surface / device / スワップチェーンを作る；
- 失敗時は例外を投げる前に `Vulkan_Shutdown()` を呼び、半端な初期化状態を残さない。

`with MLWindow(...) as win:` はブロック脱出時に `close()` を呼びます。`atexit` のフォールバックもありますが、手動の fast record を完成しエンコーダーエラーを表に出せるのは明示的な `close()` です。

## play() の 2 モード

`MLWindow` はクラスレベルの `_schedule_mode` を持ちます：

### ライブモード（既定）

`win.play(*animations, run_time=...)`：

1. アニメーションの長さと `Wait` が凍結するかを解決する；
2. このグループの `Timeline` を構築する；
3. フレームごとにループ：`timeline.evaluate(t)` → `sync(scene)` → `tick()`；
4. 終了時に各アニメーションの `finish()` / `clean_up_from_scene()` を実行する；
5. `_cursor` を進める。

### スケジュールモード（`FrameServer` / worker）

`FrameServer` は `_schedule_mode = True` を一時的に設定してから `construct()` を実行します：

- `win.play(...)` は**描かない**。アニメーションを `win._sched` に追加するだけ；
- `_cursor` が累積し、グローバルタイムラインを形成する；
- `construct()` 復帰後、`window.build_timeline()` が `finalize()` を一度呼ぶ；
- 以降 `render_frame(t)` は `evaluate` + 描画だけ。

これが「一度 construct、任意フレーム」の出どころです。

```text
ライブ:  play → Timeline → 毎フレーム evaluate + sync + tick
スケジューラ:  play → _sched（記録のみ） → build_timeline() → FrameServer.render_frame(t)
```

## 毎フレームの sync / tick

`MLWindow.sync(scene)` は Python 側の毎フレームのエントリポイントです。やること：

- カメラを公開する（`camera_state`：フレーム中心、高さ、回転、焦点距離、光源）；
- 背景色を公開する；
- 静的レイヤーを再利用できるか判断する；
- シーンルートを収集し描画順を計算する；
- 明示的な mesh / シーン内の `MeshMobject` を送信する；
- painter プリミティブをネイティブコマンドリストへ渡す。

`tick()` はネイティブの `Vulkan_Tick` を発動します：コマンドバッファーを記録し、提出し、present（または読み戻し）。

## カメラと 2D/3D

- 2D シーンに回転行列はない。投影はアフィンで、描画順はドキュメント順 + `z_index` にフォールバックする。
- 3D シーン（`ThreeDCamera` / `set_camera_orientation`）は回転行列を公開する。送信器はカメラ空間へ投影し、描画順はカメラ深度でソートする。
- `fixed_in_frame_mobjects` は回転を無視し、画面空間に留まります（字幕、タイトル）。

## close() の順序

`close()` はまず録画スレッド / fast record を止め、そのあと `Vulkan_Shutdown()` を呼びます。この順序は必須です：録画スレッドがまだスワップチェーンを読んでいる間に Vulkan を落とすとクラッシュします。

`record._AutoRecord` は本物の `close()` の前に `_finish_fast_record()` / `stop_record()` を差し込みます。録画対象シーンの中で普通に `win.close()` と書けば、エンコードまで完了します。

## 主要ファイル

- `real_time_manim/window/core.py`：ウィンドウ構築、DLL バインディング、`sync`
- `real_time_manim/window/play.py`：play ループ、タイムライン描画
- `real_time_manim/window/recording.py`：`close`、録画ライフサイクル
- `real_time_manim/record.py`：`scene_lifecycle`
- `real_time_manim/frames.py`：スケジュールモードと `FrameServer`
