> [English](05-Native-Layer) · **简体中文** · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 原生 Vulkan 层

## 初始化

`Render_Init`（Windows 的 `Vulkan_InitEx` / Linux 的 XCB/X11 / macOS 的 MoltenVK）按顺序创建：

```text
instance → surface → physical device → logical device
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → sync objects
  → vertex / mesh / texture buffers
```

关键常量：

- swapchain 格式：`B8G8R8A8_UNORM`
- MSAA：Windows/Linux/macOS 默认均为 4×（`RTM_MSAA=1/2/4/8` 可在设备支持时覆盖；Metal 上限 4×）
- 深度：`D32_SFLOAT`
- 输出：默认 1920×1080@60fps（可通过 `MLWindow(w, h, fps=)` 配置）

## Render pass

场景 pass 有三个 attachment：

| # | 内容 | 说明 |
| --- | --- | --- |
| 0 | MSAA color | 多重采样颜色目标 |
| 1 | resolve target | 解析到 swapchain image（`PRESENT_SRC`） |
| 2 | depth | mesh 的深度测试 |

painter 管线不做深度写入，mesh 管线做；因此“mesh 先画、painter 后画”的顺序能同时保留 painter 的覆盖语义和 mesh 的逐像素遮挡。

## 五条管线

| 管线 | 顶点布局 | 深度 | 用途 |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | test，no write | rect/circle/line/polygon/bezier/text（含缓存字形三角形） |
| textured | `x,y,z,u,v,alpha` (6) | test，no write | ImageMobject、相机帧 |
| mesh | `x,y,z,r,g,b,a` (7) | test + write | 非受光 MeshBatch 与自动密集 Surface 批处理 |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | test + write | `lit=True` 的受光网格 |
| post | 全屏三角形 | 无 | bloom/tonemap |

solid 和 textured 的 z 来自 Python 的 paint unit 深度；mesh 的 z 来自相机空间深度归一化；lit mesh 还带法线和材质。

## 一帧的命令录制

```text
Render_DrawScene(...)         # Python 提交完命令后
  ├─ 回放 CMD_* 列表
  ├─ PushVertex / BuildVerticesFromImageQuad / BuildVerticesFromPaintTriangles
  ├─ 上传 solid / mesh / lit / image 顶点
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ acquire image
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ mesh / lit mesh（写深度）
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved（图片按提交点插入）
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record（可选）
       │    └─ readback copy（可选）
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` 只构建顶点/命令，不真正 GPU 绘制；真正的绘制在 `RecordCommandBuffer`。这样所有几何可以先汇总，再一次性提交。

## 批量快速发送入口

`native/draw_state.c` 管理共享图元队列以及 Python 用来减少逐图元调用的批量入口：

- `AddCircleRun` / `AddCircles` 与 `AddFaceRun`：把一批圆或 Surface 面片合并成一次 native 调用；`AddFaceRun` 仍按提交顺序为每个面片发一条 `AddBezierPath` 和一条 `AddLineStrip`；
- `AddPaintTriangles` + `CheckPaintTriangleBatch`：缓存的纯平移 `Text` 字形三角形。`AddPaintTriangles` 保存 Python 缓存缓冲区的指针，回放时由 `BuildVerticesFromPaintTriangles` 加上当前屏幕偏移/透明度展开；`CheckPaintTriangleBatch` 在 C 里验证所有字形控制点只发生同一整体平移；
- `AddSurfaceMesh`：在 C 里投影一个密集不透明 `Surface` 根（参数网格走网格节点快速路径），并直接写入带索引的 mesh 填充/轮廓缓冲区；`AddQuadMesh` 直接由 `MeshBatch` 四边形填充索引 mesh，无需 Python 展开。

某个导出缺失时（旧 DLL 或没有该导出的 macOS dylib），Python 自动回退到逐图元的 `AddBezierRunPacked` / `AddBezierPath` 或 `AddMesh` 路径。

## 顶点缓冲与同步

- `g_vertices`：solid painter，7 floats/vertex。
- `g_mesh_vertices` / `g_mesh_lit_vertices`：mesh，7/10 floats/vertex。
- `g_tex_vertices`：image，6 floats/vertex。
- 这些 host-visible buffer 是 **跨帧共享** 的；写之前 `Render_WaitAllInFlight()` 等所有 in-flight fence，避免上一帧的 GPU 还在读时被覆盖。

`MAX_VERTICES` 很大（4M），但超出仍会丢顶点，所以文本/曲线密集场景要注意 `RtmTest_VertexCount` 之类的诊断。

## 图片为什么是“交错”的

painter 和图片是两条管线，但必须保持提交顺序。`Tex_RecordInterleaved` 记录每个图片 quad 之前有多少个 solid 顶点：

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

这样一张图片不会因为“图片管线最后统一画”而盖住它后面的文字/形状。

## 后处理（可选）

`Post_Record` 在场景 pass 之后、读回/呈现之前：

1. 把 swapchain 拷到可采样纹理；
2. 半分辨率 soft-knee 亮部提取；
3. 水平 + 垂直高斯模糊；
4. `scene + bloom * strength`，乘曝光，可选 ACES/Reinhard；
5. 写回 swapchain。

后处理关闭时这里什么都不录制，画面与没有该功能时完全一致。

## 读回

截图和录制都走同一条读回路径：

- `Vulkan_RequestReadback` 标记下一帧在 present 前拷贝；
- `Platform_RecordReadbackCopy`（Windows）或 MoltenVK 的两阶段路径把 swapchain 拷到 host-visible staging buffer；
- Windows 与 Linux 共享 `native/readback_common.c`（request + readback 环/槽）；macOS 走 MoltenVK 两阶段路径；
- Python `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` 取像素；
- 行 stride 可能带 padding，编码/写 PNG 时要按 `row_bytes` 处理。

读回发生在 present 之前，因为 presentation engine 接管后图像内容不再保证。

## macOS 差异

- 使用 MoltenVK 把 Vulkan 映射到 Metal；
- swapchain 是 `CAMetalLayer` 的 drawable，present 后不可再读，所以读回必须在同一个 command buffer 内完成；
- MSAA 上限 4×；
- 需要运行时安装 `libMoltenVK`（`brew install molten-vk`）。

## 关键文件

- `native/vulkan_init.c`：instance/device/swapchain/render pass/pipelines
- `native/vulkan_draw.c`：命令回放、顶点上传、命令缓冲录制、present
- `native/vulkan_texture.c`：图片纹理与交错绘制
- `native/vulkan_post.c`：bloom/tonemap
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`：平台入口、读回
- `native/readback_common.c`, `native/draw_state.c`：共享队列、批量发送入口、native mesh 构建
