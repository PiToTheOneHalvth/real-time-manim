> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · **日本語** · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 メッシュと 3D

## なぜメッシュが存在するか

painter は提出順で覆っていく 2D パイプラインです。自己交差する曲面、自分の縁をまたぐリム、同一平面上のグリッドセルでは、ソートだけでは「何が前か」をピクセル単位で決定できません。RTM の mesh 経路はジオメトリを GPU の深度バッファーへ渡します：

```text
mesh（深度書き込みあり）
  ↓
painter（深度テスト、書き込みなし）
  ↓
テキスト / 画像 / 2D オーバーレイ
```

## MeshBatch の 2 つの保存法

### 明示的な quad

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`：`(Q, 4, 3)`、4 隅の世界空間座標；
- `colors`：`(Q, 4, 4)`、角ごとの RGBA。

### 一意頂点 + インデックス

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`：`(N, 3)` の一意頂点；
- `quads`：`(Q, 4)` の整数インデックス；
- 共有された隅は一度だけ投影され、quad ごとに集められます。

`MeshBatch.from_surface(surface)` は通常の `Surface` をインデックス済み batch へベイクします。`MeshMobject.from_surface(...)` は mesh をシーン mobject にするので、`shift/rotate/scale/.animate` が実際に動かします。

**密な `Surface` 高速路（2.0.14）：** 密な `Surface` ルートは `window/fast_surface.py`（`AddMesh`）で GPU バッチできる。剛体 `Rotate` は一続きの面配列を直接更新（`manim/animation/rotation.py`）、非剛体・独自パスは通常の Transform。

## ネイティブのインデックス提出

現在ネイティブ経路は quad あたり **頂点 4 + uint32 インデックス 6** で提出します：

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

従来の経路は展開済み頂点 6 個。インデックス化は重複を省き、容量を次まで引き上げます：

- `MAX_MESH_VERTS = 524,288`
- インデックス経路：`131,072` quad
- 旧 6 頂点フォールバック：`87,381` quad

`MeshGroup(*batches)` / `win.set_mesh([a, b])` は独立した batch をフレーム内で唯一のネイティブ mesh へ統合します。リスト順が描画順。所有関係と順序が変わるだけで、総量は増えません。

## 複数の mesh とシーン

- `win.set_mesh(batch)`：明示的なフレームレベルの mesh。シーンの transform に追随しません。
- `MeshMobject`：シーン mobject。`sync` はすべての `MeshMobject`（入れ子を含む）を収集し、明示的 batch と統合してフレーム内で唯一の mesh にします。
- `MeshGroup`：複数 batch の統合。各 batch は引き続き自分の配列を独立に更新できます。

## ライティングメッシュ

両立しない 2 つの経路：

### CPU ベイク

```python
MeshMobject.from_surface(surf, shade=True)
```

- ManimCE の両面シェーディングを角ごとの色へベイク；
- ジオメトリの移動と世界光源の変化に合わせて再シェーディング；
- `win.set_mesh_light` に依存しません。

### GPU ライティング

```python
MeshBatch.from_surface(surf, lit=True)
# または MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- 頂点が法線を運ぶ：`x,y,z,nx,ny,nz,r,g,b,a`；
- フラグメントステージで Lambert + Blinn-Phong；
- `ambient=1, diffuse=0, specular=0` は非ライティング結果とピクセル単位で一致；
- `append_indexed(normals=...)` は頂点ごとの滑らかな法線 `(N,3)` と角ごとの面法線 `(Q,4,3)` の両方に対応。

## painter の深度

テキスト、数式、画像は既定で常に一番上。3D プリミティブを mesh に遮蔽させたければ：

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

その paint unit の深度は mesh の `[0,1]` 範囲へ写され、深度テストに参加します。印を付けない 2D コンテンツの深度は 0 のまま、オーバーレイのセマンティクスを保ちます。

## 自動深度

`RTM_AUTO_DEPTH=1` では、`depth_mesh.py` が「不透明・平面着色・可視ストローク無し」の `Surface` ルートを深度チャネルへ自動的に回そうとします。どれか 1 つでも条件を外れたら、フレーム全体が painter へフォールバック。オブジェクト間の順序違いを防ぐためです。

## 制限

- quad のみ。三角形は縮退 quad を使うか、`from_surface` 経由にしてください。
- ピクセル単位の透明ソートはありません。半透明で同一平面の面は提出順でブレンドされます。
- ネイティブ mesh はフレームに 1 個。容量超過時、`append` は `ValueError` を投げ、公開配列への直接書き込みは完全 quad へ切り詰めて `RuntimeWarning` を 1 度だけ出します。
- `MeshGroup` の batch 単位の所有権はフレーム予算を変えません。合計は引き続き `131,072` quad 上限です。
- `lit=True` と `shade=True` は同一 mesh で混用できません。

## 主要ファイル

- `real_time_manim/mesh.py`：`MeshBatch`、`MeshGroup`、`from_surface`、インデックス/ライティング構築
- `real_time_manim/mesh_mobject.py`：`MeshMobject`、シーン変換
- `real_time_manim/window/depth_mesh.py`：`RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`：密な Surface の GPU バッチ + 高速な剛体 Rotate
- `native/vulkan_draw.c`、`native/platform.c`：`AddMesh*` と lit パイプライン
