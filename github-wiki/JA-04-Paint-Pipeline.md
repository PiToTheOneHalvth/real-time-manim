> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · **日本語** · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 描画キューと順序

## sync() は `self.mobjects` を歩いてそのまま描くのではない

ManimCE の描画順は単なるドキュメント順ではありません。`MLWindow.sync(scene)` はまず「このフレームで何を、どの順で描くか」を遅延キューに集め、それから flush します：

```text
sync(scene)
  ├─ カメラ / 背景を公開
  ├─ 静的レイヤーを再利用できるか判断
  ├─ シーンのルート mobject を展開
  ├─ CE の規則で描画ユニットごとに _PaintQueue へ積む
  ├─ mesh を送信（明示的 batch + シーン内の MeshMobject）
  └─ queue.flush() → 送信器 → ネイティブコマンドリスト
```

## CE の順序規則

`paint_order.depth_key()` は `ThreeDCamera.get_mobjects_to_display` を模します：

- `shade_in_3d=False` の mobject は深度 `inf`（常に 3D コンテンツの上）；
- 3D オブジェクトは `get_z_index_reference_point()`（または `z_index_group` の中心）とカメラ回転行列の第 3 行の内積を使う；
- 2D シーンには回転行列がない。すべての深度が `inf` で、ドキュメント順が優先されます。

`_PaintQueue` のソートキーは 4 つ組：

```text
(depth_key, z_index, family_preorder, visit_order)
```

安定ソートが保証するのは：

1. カメラ深度が大きい（近い）ほど後に描く；
2. 同深度なら `z_index`；
3. さらに CE の flatten 後の family 順；
4. 最後に訪問順。

## 描画ユニット

「ユニット」は必ずしも 1 つの mobject とは限りません：

- `Text` はグリフや行ごとに複数のユニットへ分割されることがある；
- コンテナは分割され、異なるルートの子どもが深度で交互になる；
- `fixed_in_frame_mobjects` は深度ソートに入らず、画面空間に留まる；
- 平坦な Square / Polygon は条件を満たせば batch 送信（`_send_quad_batch` / `_send_polygon_batch`）を使います。

## 送信器 → ネイティブコマンドリスト

各ユニットは最終的に `render/` の送信器を呼んでネイティブコマンドを 1 件追加します：

| Python 送信器 | ネイティブエントリ | コマンド |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| polygon / bezier fill | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| line strip / 破線 | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| テキストグリフ | 普通は polygon / bezier | 同上 |
| 画像 | `AddImageQuad` | `CMD_IMAGE` |
| mesh | `AddMesh` / `AddMeshIndexed` / `...Lit` | 独立の mesh チャネル |

コマンドリストが記録するのは**提出順**。ネイティブの再生は頂点をこの順で構築するため、「後に描いたものが前を覆う」という painter の規則が保たれます。

## 静的レイヤー

このフレームのルートにアップデータが 1 つもなければ、`play.py` は「絶対動かない」ルートを 1 枚のテクスチャへベイクできます：

1. 静的ルートをオフスクリーンターゲットへ描画する；
2. その結果を 1 枚の image quad として送信する；
3. `sync` はこれらのルートの id をスキップし、動的なものだけ描きます。

規則：

- シーン内ないし mobject にアップデータがあれば → ベイクは無効（アップデータは他のオブジェクトへ書き込むため、静的判断は信頼できません）；
- 背景やカメラが変わるとレイヤーは無効化され、ベイクし直します；
- 静的レイヤーは幾何ではなくピクセルです。mesh の深度には参加せず、painter のオーバーレイとして描かれます。

## mesh と painter の関係

ネイティブはまず mesh を描き（深度テスト + 深度書き込み）、そのあと painter：

```text
mesh（深度テスト + 深度書き込み）
  ↓
painter プリミティブ（深度テスト、書き込みなし）
  ↓
画像 / テキスト オーバーレイ
```

- 明示的な `win.set_mesh(batch)`、シーン内の `MeshMobject`、自動の `Surface` 経路はすべて mesh になる。
- painter プリミティブは既定で一番上。`shade_in_3d=True` のユニットだけが深度を mesh の `[0,1]` 範囲へ写し、遮蔽に参加します。
- 2D のテキスト/数式/画像の深度は 0。「常に 3D コンテンツの上」の既存セマンティクスが保たれます。

## 透明と順序

- painter の alpha ブレンドは提出順に依存するので、キューは安定ソートでなければなりません。
- mesh にピクセル単位の透明ソートはない。カメラ深度が同じ半透明面は提出順でブレンドします。正確な順序が必要なら batch を分けるか、同一平面の重なりを避けてください。
- ルート群をピクセルへベイクすると内部順序が凍結します。決定的なコンテンツにだけ使うこと。

## 主要ファイル

- `real_time_manim/window/paint_order.py`：`depth_key`、`_PaintQueue`、バッチ処理
- `real_time_manim/window/paint.py`：具体的な送信器と batch 送信
- `real_time_manim/window/core.py`：`sync`、静的レイヤー、mesh 送信
- `real_time_manim/window/play.py`：静的レイヤー準備と play ループ
