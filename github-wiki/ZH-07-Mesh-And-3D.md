> [English](07-Mesh-And-3D) · **简体中文** · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 网格与 3D

## 为什么需要 mesh

painter 是“按提交顺序覆盖”的 2D 管线。一个自相交的曲面、一个穿过自身边缘的 rim、共面格子，光靠排序无法逐像素决定谁在前。RTM 的 mesh 路径把几何交给 GPU 深度缓冲：

```text
mesh（写深度）
  ↓
painter（深度测试，不写深度）
  ↓
文字 / 图片 / 2D 覆盖层
```

## MeshBatch 的两种存储

### 显式四边形

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`：`(Q, 4, 3)`，四个角的世界坐标；
- `colors`：`(Q, 4, 4)`，逐角 RGBA。

### 唯一顶点 + 索引

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`：`(N, 3)` 唯一顶点；
- `quads`：`(Q, 4)` 整数索引；
- 共享角点只投影一次，再按四个角 gather。

`MeshBatch.from_surface(surface)` 把普通 `Surface` 的面直接烘焙成索引 batch；`MeshMobject.from_surface(...)` 则把 mesh 变成场景 mobject，`shift/rotate/scale/.animate` 会真正移动它。

**密集 `Surface` 快速路径（2.0.14）：** `window/fast_surface.py` 会自动把满足条件的单个密集不透明 `Surface` 根（≥512 面、每面均匀不透明填充、可选统一描边和 3D 光照、没有带点兄弟对象且帧内没有其它带深度的根）合并成一个 GPU mesh：填充三角形 + 带微小深度偏移的 1 像素轮廓线带。native `AddSurfaceMesh` 在 C 里投影面片（参数网格走网格节点快速路径）并原地写入带索引的 mesh 缓冲；缺少该导出时 Python 构建相同顶点再通过 `AddMesh` 提交。不满足条件的曲面保留旧 painter，`RTM_FAST_SURFACE=0` 可强制走 painter。刚性 `Rotate` 保持一整块连续的 `(faces, 16, 3)` 数组（`manim/animation/rotation.py` 里的 `_rtm_shared_face_points`），不再每帧重建面对象；非刚性或自定义路径仍走标准 Transform。

## 原生索引提交

最新的原生路径每四边形提交 **4 个顶点 + 6 个 uint32 索引**：

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

`AddQuadMesh` 在 C 里为 `MeshMobject`/显式 batch 投影带索引的 `MeshBatch` 四边形；`AddSurfaceMesh` 则是密集 `Surface` 的填充+轮廓顶点原生构建入口。两者都直接填充本帧唯一的 native mesh。
旧路径是 6 个展开顶点；索引路径省掉重复顶点，并把容量提高到：

- `MAX_MESH_VERTS = 524,288`
- 索引路径：`131,072` 四边形
- 旧六顶点回退：`87,381` 四边形

`MeshGroup(*batches)` / `win.set_mesh([a, b])` 把多个独立 batch 合到帧内唯一的 native mesh，列表顺序就是绘制顺序；它改变归属和顺序，不增加总容量。

## 多 mesh 与场景

- `win.set_mesh(batch)`：显式帧级 mesh，不随场景 transform 移动。
- `MeshMobject`：场景 mobject，`sync` 会把每个 `MeshMobject`（包括嵌套）收集起来，和显式 batch 合并成帧内唯一 mesh。
- `MeshGroup`：多个 batch 的合并体；每个 batch 仍可独立更新自己的数组。

## 受光网格

两条互斥的路径：

### CPU 烘焙

```python
MeshMobject.from_surface(surf, shade=True)
```

- 烘焙 ManimCE 的两端面光照到逐角颜色；
- 跟随几何变换和世界光源重新着色；
- 不依赖 `win.set_mesh_light`。

### GPU 受光

```python
MeshBatch.from_surface(surf, lit=True)
# 或 MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- 顶点带法线：`x,y,z,nx,ny,nz,r,g,b,a`；
- fragment 做 Lambert + Blinn-Phong；
- `ambient=1, diffuse=0, specular=0` 与不受光结果逐像素一致；
- `append_indexed(normals=...)` 支持逐顶点平滑法线 `(N,3)` 或逐角平面法线 `(Q,4,3)`。

## 画家深度

默认文字、公式、图片永远在最上面。要让一个 3D 图元被 mesh 遮挡：

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

它的 paint unit 深度会映射到 mesh 的 `[0,1]` 深度，参与深度测试；没有标记的 2D 内容深度为 0，保持覆盖层语义。

## 自动深度

`RTM_AUTO_DEPTH=1` 时，`depth_mesh.py` 会尝试把“不透明、平面着色、无可见描边”的 `Surface` 根自动转到深度通道；只要有一项不满足，整帧回退到 painter，避免跨对象顺序错乱。

## 限制

- 只支持四边形；三角形请用退化四边形，或走 `from_surface`。
- mesh 没有逐像素透明排序；半透明共面仍按提交顺序混合。
- 一个帧只有一份 native mesh；超出容量时 `append` 抛 `ValueError`，直接改公开数组则截断为完整四边形并给一次 `RuntimeWarning`。
- `MeshGroup` 的逐批次所有权不改变帧预算；总四边形数仍受 `131,072` 限制。
- `lit=True` 与 `shade=True` 不能在同一 mesh 上混用。

## 关键文件

- `real_time_manim/mesh.py`：`MeshBatch`、`MeshGroup`、`from_surface`、索引/受光构建
- `real_time_manim/mesh_mobject.py`：`MeshMobject`、场景变换
- `real_time_manim/window/depth_mesh.py`：`RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`：密集 Surface GPU 批量 + 快速刚体 Rotate
- `native/vulkan_draw.c`、`native/platform.c`：`AddMesh*` 与 lit 管线
