> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · **繁體中文** · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 繪製隊列與順序

## sync() 不是「遍歷 self.mobjects 直接畫」

ManimCE 的繪製順序不是簡單的文檔順序。`MLWindow.sync(scene)` 先把「這一幀要畫什麼、按什麼順序畫」收集成一個延遲隊列，再統一 flush：

```text
sync(scene)
  ├─ 發佈 camera / background
  ├─ 判斷靜態層是否可以複用
  ├─ 展開 scene 的根 mobject
  ├─ 按 CE 規則把每個「繪製單元」塞進 _PaintQueue
  ├─ 提交 mesh（顯式 batch + 場景中的 MeshMobject）
  └─ queue.flush() → 發送器 → native 命令列表
```

## CE 的排序規則

`paint_order.depth_key()` 復刻 `ThreeDCamera.get_mobjects_to_display`：

- `shade_in_3d=False` 的 mobject 深度記為 `inf`（永遠在 3D 內容上面）；
- 3D 對象用 `get_z_index_reference_point()`（或 `z_index_group` 的組中心）點乘相機旋轉矩陣的第三行；
- 2D 場景沒有旋轉矩陣，所有深度都是 `inf`，退回文檔順序。

`_PaintQueue` 的排序鍵是四元組：

```text
(depth_key, z_index, family_preorder, visit_order)
```

穩定排序保證：

1. 相機深度大的（更近的）後畫；
2. 同深度按 `z_index`；
3. 再按 CE flatten 後的 family 順序；
4. 最後按訪問順序。

## 繪製單元

一個「單元」可能不是一個 mobject：

- `Text` 可能按字形/行拆成多個單元；
- 一個容器可能把子 mobject 拆出來，讓不同根的子對象按深度交錯；
- `fixed_in_frame_mobjects` 不參與深度排序，保持屏幕座標；
- 平鋪的 Square / Polygon 在滿足條件時會走批量發送（`_send_quad_batch` / `_send_polygon_batch`）。

## 發送器 → native 命令列表

每個單元最終調用 `render/` 中的發送器，向 native 追加一條命令：

| Python 發送器 | native 入口 | 命令 |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| polygon / bezier fill | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| line strip / dashed | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| text glyph | 通常轉成 polygon / bezier | 同上 |
| image | `AddImageQuad` | `CMD_IMAGE` |
| mesh | `AddMesh` / `AddMeshIndexed` / `...Lit` | 獨立 mesh 通道 |

命令列表保存的是 **提交順序**；native 回放時按順序構建頂點，因此 painter 的「後畫覆蓋先畫」語義被保留。

## 靜態層

如果這一幀的根都沒有 updater，`play.py` 可以把「永遠不會動」的根烘焙成一張紋理：

1. 在離屏目標渲染靜態根；
2. 把結果作為一張 image quad 提交；
3. `sync` 跳過這些根的 id，只畫動態內容。

規則：

- 場景或任一 mobject 有 updater → 禁用烘焙（updater 可能寫別的對象，靜態判定不可靠）；
- 背景色/相機變化 → 靜態層失效，重新烘焙；
- 靜態層是像素，不參與 mesh 深度；它按 painter 覆蓋層繪製。

## mesh 與 painter 的關係

native 每幀先畫 mesh（寫深度），再畫 painter：

```text
mesh（深度測試 + 寫深度）
  ↓
painter 圖元（深度測試，不寫深度）
  ↓
image / text 覆蓋層
```

- 顯式 `win.set_mesh(batch)`、場景中的 `MeshMobject`、自動 `Surface` 路徑都歸入 mesh。
- painter 圖元默認在最上面；只有 `shade_in_3d=True` 的單元才把深度映射到 mesh 的 `[0,1]` 深度，參與遮擋。
- 2D 文字/公式/圖片的深度是 0，保持「永遠在 3D 內容上面」的既有語義。

## 透明與順序

- painter 的 alpha 混合依賴提交順序，所以隊列必須穩定排序。
- mesh 沒有逐像素透明排序：相機空間深度相同的半透明面仍按提交順序混合；需要精確排序時請拆 batch 或避免共面。
- 靜態層把一批根壓成像素後，內部順序被凍結；它只適用於確定性內容。

## 關鍵文件

- `real_time_manim/window/paint_order.py`：`depth_key`、`_PaintQueue`、批處理
- `real_time_manim/window/paint.py`：具體發送器、批量發送
- `real_time_manim/window/core.py`：`sync`、靜態層、mesh 提交
- `real_time_manim/window/play.py`：靜態層準備與 play 循環
