> [English](04-Paint-Pipeline) · **简体中文** · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 绘制队列与顺序

## sync() 不是“遍历 self.mobjects 直接画”

ManimCE 的绘制顺序不是简单的文档顺序。`MLWindow.sync(scene)` 先把“这一帧要画什么、按什么顺序画”收集成一个延迟队列，再统一 flush：

```text
sync(scene)
  ├─ 发布 camera / background
  ├─ 判断静态层是否可以复用
  ├─ 展开 scene 的根 mobject
  ├─ 按 CE 规则把每个“绘制单元”塞进 _PaintQueue
  ├─ 提交 mesh（显式 batch + 场景里的 MeshMobject）
  └─ queue.flush() → 发送器 → native 命令列表
```

## CE 的排序规则

`paint_order.depth_key()` 复刻 `ThreeDCamera.get_mobjects_to_display`：

- `shade_in_3d=False` 的 mobject 深度记为 `inf`（永远在 3D 内容上面）；
- 3D 对象用 `get_z_index_reference_point()`（或 `z_index_group` 的组中心）点乘相机旋转矩阵的第三行；
- 2D 场景没有旋转矩阵，所有深度都是 `inf`，退回文档顺序。

`_PaintQueue` 的排序键是四元组：

```text
(depth_key, z_index, family_preorder, visit_order)
```

稳定排序保证：

1. 相机深度大的（更近的）后画；
2. 同深度按 `z_index`；
3. 再按 CE flatten 后的 family 顺序；
4. 最后按访问顺序。

## 绘制单元

一个“单元”可能不是一个 mobject：

- `Text` 可能按字形/行拆成多个单元；
- 一个容器可能把子 mobject 拆出来，让不同根的子对象按深度交错；
- `fixed_in_frame_mobjects` 不参与深度排序，保持屏幕坐标；
- 平铺的 Square / Polygon 在满足条件时会走批量发送（`_send_quad_batch` / `_send_polygon_batch`）；
- 密集不透明 `Surface` 根在进入 painter 遍历前会由 `fast_surface.py` 转入 mesh 通道。

## 发送器 → native 命令列表

每个单元最终调用 `render/` 里的发送器，向 native 追加一条命令：

| Python 发送器 | native 入口 | 命令 |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| polygon / bezier fill | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| line strip / dashed | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| 曲面面片（旧 painter） | `AddFaceRun` 批量入口 → 每个面仍发 `AddBezierPath` + `AddLineStrip` | `CMD_BEZIER` / `CMD_LINE_STRIP` |
| text glyph | 通常走 `AddBezierRunPacked` → `AddBezierPath`，纯平移的缓存字形走 `AddPaintTriangles` | `CMD_BEZIER` / `CMD_PAINT_TRIANGLES` |
| image | `AddImageQuad` | `CMD_IMAGE` |
| mesh | `AddMesh` / `AddSurfaceMesh` / `AddQuadMesh` / `AddMeshIndexed` / `...Lit` | 独立 mesh 通道 |

命令列表保存的是 **提交顺序**；native 回放时按顺序构建顶点，因此 painter 的“后画覆盖先画”语义被保留。

`Text` 的纯填充根会在首次绘制时把字形轮廓缓存成屏幕空间三角形（earcut，配合 4x MSAA 目标），只要只有整体世界平移、父偏移、基线偏移或根透明度变化，就用 `AddPaintTriangles` 一次提交；native `CheckPaintTriangleBatch` 负责廉价校验平移。样式变化、逐字形透明度/进度/grow 状态、非平移变形、相机/投影变化，或 DLL 没有该导出时，都会回退到原来的逐字形 `AddBezierRunPacked` / `AddBezierPath` 路径。
密集不透明 `Surface` 可以完全绕过 painter：`window/fast_surface.py` 把满足条件的单个根（≥512 面、每面均匀不透明填充、可选统一描边和 3D 光照、没有带点兄弟对象、帧内没有其它带深度的根）以填充三角形 + 轮廓线带送入 mesh 通道；native `AddSurfaceMesh` 在 C 里完成网格/面片投影。不满足条件的曲面保留旧 painter，其中 `AddFaceRun` 把大量面片合并成一次 native 调用并保持逐面顺序；`RTM_FAST_SURFACE=0` 可强制走 painter。

## 静态层

如果这一帧的根都没有 updater，`play.py` 可以把“永远不会动”的根烘焙成一张纹理：

1. 在离屏目标渲染静态根；
2. 把结果作为一张 image quad 提交；
3. `sync` 跳过这些根的 id，只画动态内容。

规则：

- 场景或任一 mobject 有 updater → 禁用烘焙（updater 可能写别的对象，静态判定不可靠）；
- 背景色/相机变化 → 静态层失效，重新烘焙；
- 静态层是像素，不参与 mesh 深度；它按 painter 覆盖层绘制。

## mesh 与 painter 的关系

native 每帧先画 mesh（写深度），再画 painter：

```text
mesh（深度测试 + 写深度）
  ↓
painter 图元（深度测试，不写深度）
  ↓
image / text 覆盖层
```

- 显式 `win.set_mesh(batch)`、场景里的 `MeshMobject`、自动 `Surface` 路径都归入 mesh。
- painter 图元默认在最上面；只有 `shade_in_3d=True` 的单元才把深度映射到 mesh 的 `[0,1]` 深度，参与遮挡。
- 2D 文字/公式/图片的深度是 0，保持“永远在 3D 内容上面”的既有语义。

## 透明与顺序

- painter 的 alpha 混合依赖提交顺序，所以队列必须稳定排序。
- mesh 没有逐像素透明排序：相机空间深度相同的半透明面仍按提交顺序混合；需要精确排序时请拆 batch 或避免共面。
- 静态层把一批根压成像素后，内部顺序被冻结；它只适用于确定性内容。

## 关键文件

- `real_time_manim/window/paint_order.py`：`depth_key`、`_PaintQueue`、批处理
- `real_time_manim/window/paint.py`：具体发送器、批量发送
- `real_time_manim/window/core.py`：`sync`、静态层、mesh 提交
- `real_time_manim/window/play.py`：静态层准备与 play 循环
