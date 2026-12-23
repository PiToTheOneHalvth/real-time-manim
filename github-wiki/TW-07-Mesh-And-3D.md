> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · **繁體中文** · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 網格與 3D

## 為什麼需要 mesh

painter 是「按提交順序覆蓋」的 2D 管線。一個自相交的曲面、一個穿過自身邊緣的 rim、共面格子，光靠排序無法逐像素決定誰在前。RTM 的 mesh 路徑把幾何交給 GPU 深度緩衝：

```text
mesh（寫深度）
  ↓
painter（深度測試，不寫深度）
  ↓
文字 / 圖片 / 2D 覆蓋層
```

## MeshBatch 的兩種存儲

### 顯式四邊形

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`：`(Q, 4, 3)`，四個角的世界座標；
- `colors`：`(Q, 4, 4)`，逐角 RGBA。

### 唯一頂點 + 索引

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`：`(N, 3)` 唯一頂點；
- `quads`：`(Q, 4)` 整數索引；
- 共享角點只投影一次，再按四個角 gather。

`MeshBatch.from_surface(surface)` 把普通 `Surface` 的面直接烘焙成索引 batch；`MeshMobject.from_surface(...)` 則把 mesh 變成場景 mobject，`shift/rotate/scale/.animate` 會真正移動它。

**密集 `Surface` 快速路徑（2.0.14）：** 密集 `Surface` 根物件可由 `window/fast_surface.py` 做 GPU 批次提交（`AddMesh`），剛性 `Rotate` 直接更新一整塊連續面陣列（`manim/animation/rotation.py`）；非剛性或自訂路徑走標準 Transform。

## 原生索引提交

最新的原生路徑每四邊形提交 **4 個頂點 + 6 個 uint32 索引**：

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

舊路徑是 6 個展開頂點；索引路徑省掉重複頂點，並把容量提高到：

- `MAX_MESH_VERTS = 524,288`
- 索引路徑：`131,072` 四邊形
- 舊六頂點回退：`87,381` 四邊形

`MeshGroup(*batches)` / `win.set_mesh([a, b])` 把多個獨立 batch 合到幀內唯一的 native mesh，列表順序就是繪製順序；它改變歸屬和順序，不增加總容量。

## 多 mesh 與場景

- `win.set_mesh(batch)`：顯式幀級 mesh，不隨場景 transform 移動。
- `MeshMobject`：場景 mobject，`sync` 會把每個 `MeshMobject`（包括嵌套）收集起來，和顯式 batch 合併成幀內唯一 mesh。
- `MeshGroup`：多個 batch 的合併體；每個 batch 仍可獨立更新自己的數組。

## 受光網格

兩條互斥的路徑：

### CPU 烘焙

```python
MeshMobject.from_surface(surf, shade=True)
```

- 烘焙 ManimCE 的兩端面光照到逐角顏色；
- 跟隨幾何變換和世界光源重新着色；
- 不依賴 `win.set_mesh_light`。

### GPU 受光

```python
MeshBatch.from_surface(surf, lit=True)
# 或 MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- 頂點帶法線：`x,y,z,nx,ny,nz,r,g,b,a`；
- fragment 做 Lambert + Blinn-Phong；
- `ambient=1, diffuse=0, specular=0` 與不受光結果逐像素一致；
- `append_indexed(normals=...)` 支持逐頂點平滑法線 `(N,3)` 或逐角平面法線 `(Q,4,3)`。

## 畫家深度

默認文字、公式、圖片永遠在最上面。要讓一個 3D 圖元被 mesh 遮擋：

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

它的 paint unit 深度會映射到 mesh 的 `[0,1]` 深度，參與深度測試；沒有標記的 2D 內容深度為 0，保持覆蓋層語義。

## 自動深度

`RTM_AUTO_DEPTH=1` 時，`depth_mesh.py` 會嘗試把「不透明、平面着色、無可見描邊」的 `Surface` 根自動轉到深度通道；只要有一項不滿足，整幀回退到 painter，避免跨對象順序錯亂。

## 限制

- 只支持四邊形；三角形請用退化四邊形，或走 `from_surface`。
- mesh 沒有逐像素透明排序；半透明共面仍按提交順序混合。
- 一個幀只有一份 native mesh；超出容量時 `append` 拋 `ValueError`，直接改公開數組則截斷為完整四邊形並給一次 `RuntimeWarning`。
- `MeshGroup` 的逐批次所有權不改變幀預算；總四邊形數仍受 `131,072` 限制。
- `lit=True` 與 `shade=True` 不能在同一 mesh 上混用。

## 關鍵文件

- `real_time_manim/mesh.py`：`MeshBatch`、`MeshGroup`、`from_surface`、索引/受光構建
- `real_time_manim/mesh_mobject.py`：`MeshMobject`、場景變換
- `real_time_manim/window/depth_mesh.py`：`RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`：密集 Surface GPU 批次 + 快速剛體 Rotate
- `native/vulkan_draw.c`、`native/platform.c`：`AddMesh*` 與 lit 管線
