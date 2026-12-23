> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · **繁體中文** · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 原生 Vulkan 層

## 初始化

`Render_Init`（Windows 的 `Vulkan_InitEx` / Linux 的 XCB/X11 / macOS 的 MoltenVK）按順序創建：

```text
instance → surface → physical device → logical device
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → sync objects
  → vertex / mesh / texture buffers
```

關鍵常量：

- swapchain 格式：`B8G8R8A8_UNORM`
- MSAA：Windows 8×，macOS/MoltenVK 4×（Metal 上限）
- 深度：`D32_SFLOAT`
- 輸出：預設 1920×1080@60fps（可透過 `MLWindow(w, h, fps=)` 設定）

## Render pass

場景 pass 有三個 attachment：

| # | 內容 | 説明 |
| --- | --- | --- |
| 0 | MSAA color | 多重採樣顏色目標 |
| 1 | resolve target | 解析到 swapchain image（`PRESENT_SRC`） |
| 2 | depth | mesh 的深度測試 |

painter 管線不做深度寫入，mesh 管線做；因此「mesh 先畫、painter 後畫」的順序能同時保留 painter 的覆蓋語義和 mesh 的逐像素遮擋。

## 五條管線

| 管線 | 頂點佈局 | 深度 | 用途 |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | test，no write | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | test，no write | ImageMobject、相機幀 |
| mesh | `x,y,z,r,g,b,a` (7) | test + write | 非受光 MeshBatch |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | test + write | `lit=True` 的受光網格 |
| post | 全屏三角形 | 無 | bloom/tonemap |

solid 和 textured 的 z 來自 Python 的 paint unit 深度；mesh 的 z 來自相機空間深度歸一化；lit mesh 還帶法線和材質。

## 一幀的命令錄製

```text
Render_DrawScene(...)         # Python 提交完命令後
  ├─ 回放 CMD_* 列表
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ 上傳 solid / mesh / lit / image 頂點
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ acquire image
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ mesh / lit mesh（寫深度）
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved（圖片按提交點插入）
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record（可選）
       │    └─ readback copy（可選）
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` 只構建頂點/命令，不真正 GPU 繪製；真正的繪製在 `RecordCommandBuffer`。這樣所有幾何可以先彙總，再一次性提交。

## 頂點緩衝與同步

- `g_vertices`：solid painter，7 floats/vertex。
- `g_mesh_vertices` / `g_mesh_lit_vertices`：mesh，7/10 floats/vertex。
- `g_tex_vertices`：image，6 floats/vertex。
- 這些 host-visible buffer 是 **跨幀共享** 的；寫之前 `Render_WaitAllInFlight()` 等所有 in-flight fence，避免上一幀的 GPU 還在讀時被覆蓋。

`MAX_VERTICES` 很大（4M），但超出仍會丟頂點，所以文本/曲線密集場景要注意 `RtmTest_VertexCount` 之類的診斷。

## 圖片為什麼是「交錯」的

painter 和圖片是兩條管線，但必須保持提交順序。`Tex_RecordInterleaved` 記錄每個圖片 quad 之前有多少個 solid 頂點：

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

這樣一張圖片不會因為「圖片管線最後統一畫」而蓋住它後面的文字/形狀。

## 後處理（可選）

`Post_Record` 在場景 pass 之後、讀回/呈現之前：

1. 把 swapchain 拷到可採樣紋理；
2. 半分辨率 soft-knee 亮部提取；
3. 水平 + 垂直高斯模糊；
4. `scene + bloom * strength`，乘曝光，可選 ACES/Reinhard；
5. 寫回 swapchain。

後處理關閉時這裡什麼都不錄製，畫面與沒有該功能時完全一致。

## 讀回

截圖和錄製都走同一條讀迴路徑：

- `Vulkan_RequestReadback` 標記下一幀在 present 前拷貝；
- `Platform_RecordReadbackCopy`（Windows）或 MoltenVK 的兩階段路徑把 swapchain 拷到 host-visible staging buffer；
- Windows 與 Linux 共用 `native/readback_common.c`（request + readback 環/槽）；macOS 走 MoltenVK 兩階段路徑；
- Python `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` 取像素；
- 行 stride 可能帶 padding，編碼/寫 PNG 時要按 `row_bytes` 處理。

讀回發生在 present 之前，因為 presentation engine 接管後圖像內容不再保證。

## macOS 差異

- 使用 MoltenVK 把 Vulkan 映射到 Metal；
- swapchain 是 `CAMetalLayer` 的 drawable，present 後不可再讀，所以讀回必須在同一個 command buffer 內完成；
- MSAA 上限 4×；
- 需要運行時安裝 `libMoltenVK`（`brew install molten-vk`）。

## 關鍵文件

- `native/vulkan_init.c`：instance/device/swapchain/render pass/pipelines
- `native/vulkan_draw.c`：命令回放、頂點上傳、命令緩衝錄製、present
- `native/vulkan_texture.c`：圖片紋理與交錯繪製
- `native/vulkan_post.c`：bloom/tonemap
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`：平台入口、讀回
- `native/readback_common.c`, `native/draw_state.c`
