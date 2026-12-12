# VMobject スタイル (1): 塗り、ストローク、オブジェクト全体のスタイル

以下のメソッドは `mobject/types/vectorized_mobject.py` 内の `VMobject` に定義されており、**すべての図形 / テキスト / 行列 / 表に共通**です (`Mobject` 層の `scale`/`rotate`/`shift` はこのページの対象外です)。これらのスタイルチャンネルは実際のレンダリングによって検証されています: コアの `set_fill` / `set_stroke` / `set_color` クラスは動作し、`set_style` のマルチストップグラデーションと光沢は効果を発揮し、`background_image` テクスチャ塗りのみ効果がありません。

## VMobject コンストラクタのスタイルパラメータ (塗り/ストローク項目)
`VMobject(fill_color=None, fill_opacity=0.0, stroke_color=None, stroke_opacity=1.0, stroke_width=4, background_stroke_color=BLACK, background_stroke_opacity=1.0, background_stroke_width=0, sheen_factor=0.0, joint_type=None, sheen_direction=UL, close_new_points=False, cap_style=CapStyleType.AUTO, **kwargs)`: 任意のベクタークラスを構築する際に直接渡せるスタイルパラメータです。これらは `**kwargs` を通じて最終的に具体的な図形に渡されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor` | `None` | 塗り色 |
| `fill_opacity` | `float` | `0.0` | 塗りの不透明度 (デフォルトでは塗りなし) |
| `stroke_color` | `ManimColor` | `None` | ストローク色 |
| `stroke_opacity` | `float` | `1.0` | ストロークの不透明度 |
| `stroke_width` | `float` | `4` | ストローク幅 (グローバルデフォルトは `DEFAULT_STROKE_WIDTH = 4`) |
| `background_stroke_color` | `ManimColor` | `BLACK` | 背景ストローク色 (暗い背景に重ねられる外側のストローク) |
| `background_stroke_opacity` | `float` | `1.0` | 背景ストロークの不透明度 |
| `background_stroke_width` | `float` | `0` | 背景ストローク幅 |
| `sheen_factor` | `float` | `0.0` | 光沢 / グラデーション強度 |
| `sheen_direction` | `array-like` | `UL` | 光沢方向 |
| `joint_type` | `str \| None` | `None` | 角の接合スタイル (`round`/`miter`/`bevel`) |
| `close_new_points` | `bool` | `False` | 新しい点が閉じるかどうか |
| `cap_style` | `int \| str` | `AUTO` | 端のキャップスタイル (`round`/`square`/`projecting`) |

## VMobject.set_fill
`set_fill(color=None, opacity=None, family=True)`: 塗り色と不透明度を設定します。 `opacity=None` は不透明度を変更しないことを意味します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | `ManimColor \| list \| None` | `None` | 塗り色 (色のリストを渡すと多色塗りになります) |
| `opacity` | `float \| None` | `None` | 塗りの不透明度 (0 から 1) |
| `family` | `bool` | `True` | サブオブジェクトにも適用するかどうか |

対になる取得メソッド: `get_fill_color()`, `get_fill_opacity()`.

## VMobject.set_stroke
`set_stroke(color=None, width=None, opacity=None, background=False, family=True)`: ストローク色、幅、不透明度を設定します。 `background=True` とすると「背景ストローク」を変更します。スケーリング時にストローク幅も一緒に拡大縮小したくない場合は、`mob.scale(2, scale_stroke=True)` を使用します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | `ManimColor \| None` | `None` | ストローク色 |
| `width` | `float \| None` | `None` | ストローク幅 |
| `opacity` | `float \| None` | `None` | ストロークの不透明度 |
| `background` | `bool` | `False` | 背景ストロークを変更するかどうか |
| `family` | `bool` | `True` | サブオブジェクトにも適用するかどうか |

対になる取得メソッド: `get_stroke_width()`, `get_stroke_color()`, `get_stroke_opacity()`.

## VMobject.set_style (`background_image` のみ効果がありません)
`set_style(fill_color=None, fill_opacity=None, stroke_color=None, stroke_width=None, stroke_opacity=None, background_stroke_color=None, background_stroke_width=None, background_stroke_opacity=None, sheen_factor=None, sheen_direction=None, background_image=None, family=True)`: ベクタースタイル全体を一度に設定します (`set_fill` + `set_stroke` + 光沢を統合したバージョン)。引数が `None` の項目は元の値を保持します。

> 注意: 光沢 (`sheen_factor`/`sheen_direction`) と **多色 / マルチストップグラデーション塗り** は、RTM の Vulkan パス上で有効です。マルチストップグラデーションはもはや単一色に平均化されず、最初と最後のストップを取得してネイティブの線形グラデーションを実行します (`render/util.py:220-351` 参照、専用テスト `tests/test_gradient_fill_stops.py`)。 `background_image` (テクスチャ塗り) のみ RTM では効果がありません。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `fill_color` | `ManimColor \| None` | `None` | 塗り色 |
| `fill_opacity` | `float \| None` | `None` | 塗りの不透明度 |
| `stroke_color` | `ManimColor \| None` | `None` | ストローク色 |
| `stroke_width` | `float \| None` | `None` | ストローク幅 |
| `stroke_opacity` | `float \| None` | `None` | ストロークの不透明度 |
| `background_stroke_color` | `ManimColor \| None` | `None` | 背景ストローク色 |
| `background_stroke_width` | `float \| None` | `None` | 背景ストローク幅 |
| `background_stroke_opacity` | `float \| None` | `None` | 背景ストロークの不透明度 |
| `sheen_factor` | `float \| None` | `None` | 光沢強度 |
| `sheen_direction` | `array-like \| None` | `None` | 光沢方向 |
| `background_image` | `str \| None` | `None` | 背景テクスチャ画像のパス — **RTM の Vulkan パスではまだ接続されていないため、設定しても視覚効果はありません** |
| `family` | `bool` | `True` | サブオブジェクトにも適用するかどうか |

対になる取得メソッド: `get_style(simple=False)`, `match_style(vmobject, family=True)`.

## VMobject.set_color
`set_color(color, family=True)`: 色を一律に変更します (塗りとストロークに一度に影響する便利なエントリポイントで、`Text`/`Dot` などで最も顕著です)。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | required | 新しい色 |
| `family` | `bool` | `True` | サブオブジェクトにも適用するかどうか |

対になる取得メソッド: `get_color()`.

## 例

```python
sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)
sq.set_stroke(color=YELLOW, width=8)          # ManimCE 相当: sq.set_stroke(...)
sq.set_color(GREEN)
```

関連: [VMobject スタイル (2)](07b-VMobject-スタイル-2-不透明度-光沢-パス処理.md) · [基本図形](01-基本図形-1-円弧-円-ドット.md) · [コンテナとグループ化](06-コンテナ-VGroup-とグループ化.md)
