> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · **日本語** · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 ネイティブ Vulkan 層

## 初期化

`Render_Init`（Windows では `Vulkan_InitEx` として公開、Linux は XCB/X11、macOS は MoltenVK）は次の順に生成します：

```text
instance → surface → physical device → logical device
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → sync objects
  → vertex / mesh / texture buffers
```

重要な定数：

- スワップチェーンのフォーマット：`B8G8R8A8_UNORM`
- MSAA：Windows は 8×、macOS/MoltenVK は 4×（Metal の上限）
- 深度：`D32_SFLOAT`
- 出力：既定 1920×1080@60fps（`MLWindow(w, h, fps=)` で設定可能）

## レンダーパス

シーンパスの attachment は 3 つ：

| # | 内容 | 説明 |
| --- | --- | --- |
| 0 | MSAA color | マルチサンプルのカラーターゲット |
| 1 | resolve target | スワップチェーン image へ解決（`PRESENT_SRC`） |
| 2 | depth | mesh の深度テスト |

painter パイプラインは深度に書き込みません。mesh パイプラインは書き込みます。だから「mesh が先、painter が後」の順序で、painter のカバレッジ意味と mesh のピクセル単位の遮蔽の両方が成立します。

## 5 本のパイプライン

| パイプライン | 頂点レイアウト | 深度 | 用途 |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | テストのみ | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | テストのみ | ImageMobject、カメラフレーム |
| mesh | `x,y,z,r,g,b,a` (7) | テスト + 書き込み | 非ライティングの `MeshBatch` |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | テスト + 書き込み | `lit=True` のライティングメッシュ |
| post | 全画面三角形 | なし | bloom / トーンマップ |

solid と textured の z は Python の描画ユニットの深度由来。mesh の z はカメラ空間深度の正規化値。lit mesh は法線とマテリアルも運びます。

## 1 フレームのコマンド記録

```text
Render_DrawScene(...)         # Python がコマンドを出し終わった後
  ├─ CMD_* リストを再生
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ solid / mesh / lit / image の頂点を転送
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ image を取得
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ mesh / lit mesh（深度書き込みあり）
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved（画像は提出位置に挿入）
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record（任意）
       │    └─ 読み戻しコピー（任意）
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` は頂点とコマンドを組み立てるだけで、実際の GPU ドローは `RecordCommandBuffer`。だからすべてのジオメトリを先に集め、一度で提出できます。

## 頂点バッファーと同期

- `g_vertices`：solid painter、7 float/頂点。
- `g_mesh_vertices` / `g_mesh_lit_vertices`：mesh、7/10 float/頂点。
- `g_tex_vertices`：画像、6 float/頂点。
- これらの host-visible バッファーは**フレーム間で共有**。書く前に `Render_WaitAllInFlight()` がすべての in-flight fence を待ち、前フレームの GPU がまだ読んでいる状態で上書きされないようにします。

`MAX_VERTICES` は大きい（4M）ものの、超えれば頂点は捨てられます。テキスト/曲線が多いシーンは `RtmTest_VertexCount` などの診断に注意してください。

## 画像が「インターリーブ」な理由

painter と画像は別パイプラインですが、提出順序は生き続けなければなりません。`Tex_RecordInterleaved` は画像 quad の前に何個 solid の頂点があるかを記録します：

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

でないと、最後に描かれた画像が、後から提出したテキストや図形を覆ってしまいます。

## ポスト処理（任意）

`Post_Record` はシーンパスの後、読み戻し/present の前に走ります：

1. swapchain をサンプリング可能テクスチャへコピー；
2. 半解像度で soft-knee の明部抽出；
3. 水平 + 垂直のガウシアンぼかし；
4. `scene + bloom * strength`、露光を掛け、任意で ACES/Reinhard；
5. swapchain へ書き戻し。

ポスト処理がオフならここでは何も記録されず、画像はこの機能が無いビルドと完全に同一です。

## 読み戻し

スクリーンショットと録画は同じ読み戻し経路：

- `Vulkan_RequestReadback` が次フレームを present 前にコピーするよう印付ける；
- `Platform_RecordReadbackCopy`（Windows）または MoltenVK の 2 段階パスで swapchain を host-visible の staging buffer へコピー；
- Windows と Linux は `native/readback_common.c` を共有（request + readback リング/スロット）、macOS は MoltenVK の 2 段階パス；
- Python の `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` がピクセルを取り出す；
- 行の stride に padding が入ることがあるので、エンコード/PNG 書き出しは `row_bytes` を守ること。

読み戻しが present 前なのは、present 後は presentation engine が画像を再利用する保証が無いからです。

## macOS の違い

- MoltenVK が Vulkan を Metal へマッピングする；
- スワップチェーンは `CAMetalLayer` の drawable で、present 後に読めない。読み戻しは同じコマンドバッファー内で完了させる；
- MSAA の上限は 4×；
- ランタイムに `libMoltenVK` が必要（`brew install molten-vk`）。

## 主要ファイル

- `native/vulkan_init.c`：instance/device/swapchain/render pass/pipelines
- `native/vulkan_draw.c`：コマンド再生、頂点転送、コマンドバッファー記録、present
- `native/vulkan_texture.c`：画像テクスチャとインターリーブ描画
- `native/vulkan_post.c`：bloom / トーンマップ
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`：プラットフォームエントリ、読み戻し
- `native/readback_common.c`, `native/draw_state.c`
