# 特殊な登場: Broadcast

マニュアルの「7.4 特殊な登場」セクションでは、ここでは1つのクラス `Broadcast` だけを扱います。これは焦点からリング状にコピーを放射状に広げ、レーダー/ソナーの波紋効果を作り出します。

検証済みレンダラブル — `Broadcast` はRTM自体のアニメーションエクスポートリストには含まれていません。サンプルは、RTMタイムラインを通じてmanim自身の `Broadcast` をレンダリングしており、RTMの `_spec.Broadcast` パッチによって動作します。2つのパラメータセットそれぞれに独自のクリップがあります。

## パラメータ

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

`Broadcast(LaggedStart) ← AnimationGroup` を継承し、`animation/specialized.py` に由来します。`focal_point` から **`n_mobs` 個の形状のコピーをリング状に放射します**。各コピーは `initial_width` から元のサイズへ `Restore` し、不透明度は `initial_opacity` から `final_opacity` へ変化します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 放送される形状（内部的に `n_mobs` 回コピーされ、元のオブジェクトは影響を受けません）。**受け付ける**のは、`Circle`、`Dot` などの任意のベクトルオブジェクトです |
| `focal_point` | `Sequence[float]` | `ORIGIN` | 放射中心。**受け付ける**のは座標点です — キーワードと位置引数の両方が厳密に効きます（2026-10-16修正: 明示的な `focal_point=ORIGIN` はマニュアルの意味論をもたらし、位置形式 `Broadcast(mob, ORIGIN, 3)` はもはや `TypeError` を発生しません）。渡されない場合、RTMパッチは依然としてmobjectの中心を使用します（既存の違いであり、既存のレンダリングが変わらないようにデフォルトはそのまま。両サンプルとも明示的に渡します） |
| `n_mobs` | `int` | `5` | コピー数 |
| `initial_opacity` | `float` | `1` | 開始不透明度（0–1） |
| `final_opacity` | `float` | `0` | 終了不透明度（0–1） |
| `initial_width` | `float` | `0.0` | 開始幅（`0` は点から開始、`0.2` は小さな円から開始） |
| `remover` | `bool` | `True` | 完了時にコピーを削除する |
| `lag_ratio` | `float` | `0.2` | リング間のスタッガー比率（大きいほど「次々に」） |
| `run_time` | `float` | `3` | 合計持続時間 |
| `**kwargs` | `Any` | — | `LaggedStart`/`AnimationGroup` に転送（例: `rate_func`） |

> **戻り値**: `Animation`（`play` に渡して再生）。`LaggedStart` に依存しています — RTMもmanim自身のクラスでレンダリングします（[AnimationGroup とラグ比](../合成/01-AnimationGroup-とラグ比-LaggedStart-LaggedStartMap.md) の測定を参照）。

#### サンプル: 焦点から透明へ広がる6リングのレーダー波

青緑色のリングが6回コピーされます。コピーは小さな円からスタッガーして拡大し、フェードアウトして、次々と波が外側へ広がります。

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成する
        win.scene = self   # "self"というmanimウィンドウをRTMウィンドウ"win"にバインドする
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 署名ラベル
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # 放射中心
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # 放送されるリング
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # ラベルと焦点をフェードイン
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # パラメータ "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # パラメータ "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # パラメータ "lag_ratio / run_time"
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: フレーム下部の青緑色の焦点に大きなリングを置き、`Broadcast` がそれを6回コピーします。各コピーは `initial_width=0.2` の小さな円からフルサイズへ拡大し、`lag_ratio=0.3` でスタッガーされ、不透明度が1から0へフェードします — 次々とレーダー波が外側へ広がります。

`remover=True` は完了時にコピーを消去し、焦点だけが残ります。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> 注意: `focal_point` が渡されない場合、デフォルトは依然としてmobjectの中心です（既存のRTMの違い、既存のレンダリングが変わらないようにそのまま）。**明示的な**値のみがマニュアルの意味論と一致します — そして現在ではキーワードと位置引数の両方が厳密に効きます（両サンプルともキーワードで明示的に渡します）。

#### サンプル: 異なる焦点、少ないリング、半透明の仕上がりを持つ比較セット

2番目のパラメータセット: 4リング、より広い開始幅、40%の不透明度で終了、より広いスタッガー、そして `rate_func=smooth`。

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成する
        win.scene = self   # "self"というmanimウィンドウをRTMウィンドウ"win"にバインドする
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # 署名ラベル
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # 新しい放射中心
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # より小さなリング
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # ラベルと焦点をフェードイン
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # パラメータ "n_mobs=4" (リングが少ない)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # パラメータ "opacity / initial_width" (半透明の仕上がり)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # パラメータ "lag_ratio / rate_func"
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 焦点がフレーム左のグレーのドットに移動し、リング半径が1.5になり、パラメータセット全体が入れ替わります:

- リングは4つだけ。
- 開始幅はすでにリング半分の幅（`initial_width=0.5`）。
- 終了時には不透明度40%で止まる。
- スタッガーは `lag_ratio=0.5` に広がる。
- `rate_func=smooth`。

波紋はより少なく、ゆっくりで、「かすか」になります。並べて見ると、上の表の各パラメータが単独で何をするかがわかります。

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

未実証: `Broadcast` の `remover` — 動画なし: 最後に削除されるのは内部コピーであり、`final_opacity=0` になると画面上では区別できません。マニュアルのセクションには他にエントリはありません。

> **2026-10-16更新**: `focal_point` のデフォルトは依然としてmobjectの中心です（既存のRTMの違い。既存のレンダリングが変わらないようにデフォルトは変更しません）が、明示的な値は現在厳密に効きます — キーワード `focal_point=ORIGIN` はマニュアルの意味論を与え、位置形式 `Broadcast(mob, ORIGIN, 3)` はもはや `TypeError` を全面的に発生させません（以前はクラッシュしていました）。

---

関連: [AnimationGroup とラグ比: LaggedStart / LaggedStartMap](../合成/01-AnimationGroup-とラグ比-LaggedStart-LaggedStartMap.md) · [回転アニメーション: Rotate と Rotating](01-回転アニメーション-Rotate-と-Rotating.md)
