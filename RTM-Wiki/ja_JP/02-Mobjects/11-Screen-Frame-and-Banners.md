# 画面フレームとブランドバナー

レイアウト用モックアップ矩形と公式 Manim ロゴバナー — `frame.py` / `logo.py` にある低頻度のビジュアルオブジェクト。

## 引数

### ScreenRectangle

```python
def ScreenRectangle(aspect_ratio: float = 16.0 / 9.0, height: float = 4,
                    **kwargs: Any) -> None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `aspect_ratio` | `float` | `16/9` | アスペクト比 |
| `height` | `float` | `4` | 高さ |
| `**kwargs` | `Any` | — | `Rectangle` に渡される (`color=`、`fill_opacity=`、… ) |

> **戻り値**: 新しい `ScreenRectangle` (`Rectangle` のすべてのメソッドを継承)。 「画面比率」で構築された矩形で、通常は「画面 / レイアウト領域」を表し、`arrange`、`to_edge` と共に配置されます。 **追加の読み書き可能プロパティ `aspect_ratio`**: これに代入すると自動的に `stretch_to_fit_width` が呼び出され、高さを変えずに比率が変更されます。

#### サンプル: 16:9 のモック画面と `aspect_ratio`

2つの16:9画面矩形を横に並べ、右側の `aspect_ratio` を 1.0 に設定すると高さが維持され、幅が高さと等しくなるまで縮小されます。

```python
from real_time_manim import Scene, ScreenRectangle, \
    BLUE, GREEN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScreenRectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # 「self」という名前のmanimシーンを「win」という名前のRTMウィンドウにバインド
        s1 = ScreenRectangle(height=2.6, color=BLUE)   # 16:9で生成されたモック画面
        s1.shift(LEFT * 3.4)   # 左に配置
        s2 = ScreenRectangle(height=2.6, color=GREEN).next_to(s1, RIGHT, buff=0.5)   # 右側に比較用
        self.add(s1, s2)   # シーンに追加
        print("s1 width, height =", round(s1.width, 2), round(s1.height, 2))   #16:9
        win.play(FadeIn(s1), FadeIn(s2), run_time=0.5)   # フェードイン
        s2.aspect_ratio = 1.0   # 追加の読み書き可能プロパティ: 正方形になり、高さは変更されない（即座に反映）
        print("s2 after =", round(s2.aspect_ratio, 2), round(s2.width, 2), round(s2.height, 2))   #1.0 2.6 2.6
        win.play(Wait(0.5))   # 結果を見るために一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 高さ2.6の2つの画面矩形が横に並んでフェードインします — `s1` の幅対高さは 4.62 : 2.6 = 16 : 9 です（コンソールで確認可能）。

その後、`s2.aspect_ratio = 1.0` を直接代入すると、セッター `stretch_to_fit_width` が幅を 2.6 に縮小し、**高さは変わらない**ため、緑の画面は画面上で正方形になります。これは「画面比率によるレイアウト」の基本構成要素です。

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-screen_rect.mp4" controls width="560"></video>

> 注意: `aspect_ratio` の代入は**即座**です（トランジションの場合は `animate.set(aspect_ratio=...)` と書きます）。幅のみを変更し、`height` には一切影響しません。
>
> モックアップ矩形は**ワールド座標**内の領域です。カメラのズームに自動的に追従することは期待しないでください（[02 Positioning](02-Positioning.md) の端スナップに関する注意を参照）。

### FullScreenRectangle

```python
def FullScreenRectangle(**kwargs: Any) -> None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | `ScreenRectangle` に渡されます（例: `fill_opacity=`、`color=`） |

> **戻り値**: 新しい `FullScreenRectangle`。画面全体を覆う矩形（高さは `config.frame_height` から取得）で、マスクや減光背景としてよく使用されます: `FullScreenRectangle(fill_opacity=0.7, color=BLACK)`。

#### サンプル: 全画面減光マスク

白いテキストと正方形のシーンに半透明の黒いマスクを重ね、全体を減光します。`remove` でマスクを外して元に戻します。

```python
from real_time_manim import Scene, Square, Text, FullScreenRectangle, \
    BLUE, WHITE, BLACK, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class FullScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # 「self」という名前のmanimシーンを「win」という名前のRTMウィンドウにバインド
        txt = Text("SCENE", font_size=48, color=WHITE)   # 白いテキスト
        sq = Square(color=BLUE, side_length=1.5).shift(DOWN * 1.5)   # 青い正方形
        self.add(txt, sq)   # シーンに追加
        win.play(FadeIn(txt), FadeIn(sq), run_time=0.4)   # コンテンツをフェードイン
        mask = FullScreenRectangle(fill_opacity=0.7, color=BLACK)   # 画面全体を覆う減光マスク
        self.add(mask)   # シーンに追加
        win.play(FadeIn(mask), run_time=0.5)   # マスクがフェードインして画面全体が減光
        win.play(Wait(0.4))   # マスク効果を見るために一時停止
        self.remove(mask)   # マスクを外す
        win.play(Wait(0.3))   # 0.3秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 最初に白いテキストと青い正方形がフェードインし、次に `FullScreenRectangle(fill_opacity=0.7, color=BLACK)` がフェードインします — 画面全体を自動的に覆い（サイズ計算不要）、すべてを輝度30%に減光します。

効果を確認するために0.4秒一時停止した後、`self.remove(mask)` でマスクを外して元に戻します。これは「トランジション用の減光」を行う標準的な方法です。

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-fullscreen.mp4" controls width="560"></video>

> 注意: マスクは**フレームサイズ**（`frame_height`/`frame_width`）に合わせて構築されます。`ScreenRectangle` とは異なります。`remove` は即座に外すため、フェードアウトさせるには `fill_opacity` をアニメーションさせます。
>
> 複数のマスクを重ねて `add` すると、最後に追加されたものが一番上に描画されます。

### ManimBanner

```python
def ManimBanner(dark_theme: bool = True)
def create(run_time: float = 2) -> AnimationGroup
def expand(run_time: float = 1.5, direction: str = "center") -> Succession
def scale(scale_factor: float, **kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `dark_theme` | `bool` | `True` | `True` ダークテーマ（明るいテキスト）、`False` ライトテーマ（暗いテキスト） |
| `run_time` | `float` | `2` / `1.5` | `create` / `expand` のアニメーション時間 |
| `direction` | `str` | `"center"` | `expand` アイコンが譲る方向。**`"left"` / `"right"` / `"center"` のみ**受け付け、他の値は `ValueError` を発生させます |
| `scale_factor` | `float` | — | スケール倍率 |

> **戻り値**: `create` は `AnimationGroup` を返します（ロゴの図形が回転しながら入り、文字 `M` がフェードインします。`Create` のオーバーライドであり、`banner.create()` と `Create(banner)` の両方が機能します）。`expand` は `Succession` を返します（アイコンのみのロゴを「manim」のフルバナーに展開し、展開後にのみ `anim` 文字グループが `add` されます）。`scale` はオーバーライド版です: 追加で `self.scale_factor` を記録し、まだマウントされていない `anim` 文字グループを同期してスケーリングし、`expand()` 実行時の間隔を正しく保ちます — **このバージョンを使用する必要があり、回避してはいけません**。共通属性: `M`、`circle`、`square`、`triangle`、`shapes`、`anim`（展開後にのみ出現）、`font_color`、`scale_factor`。

#### サンプル: create → expand → 不正な方向

下部に配置した0.8倍のダークテーマバナー: `create` でロゴの入場を再生し、`expand` でフルワードマークに展開します。その後、不正な `direction` が `ValueError` を発生させることを `try` で示し、最後に `anim` 属性を出力して展開後にマウントされたことを確認します。

```python
from real_time_manim import Scene, ManimBanner, \
    DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BannerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # 「self」という名前のmanimシーンを「win」という名前のRTMウィンドウにバインド
        banner = ManimBanner(dark_theme=True)   # ダークテーマのバナー
        banner.scale(0.8)   # オーバーライドされたscaleを使用する必要がある: まだマウントされていない文字グループを同期してスケーリング
        banner.to_edge(DOWN, buff=0.8)   # 下部に配置
        print("font_color =", banner.font_color, "| scale_factor =", banner.scale_factor)   # 共通属性
        self.add(banner)   # シーンに追加
        win.play(banner.create(run_time=1.2))   # ロゴ図形が回転しながら入り、文字Mがフェードイン
        win.play(banner.expand(run_time=1.0, direction="center"))   # フル「manim」バナーに展開
        try:
            banner.expand(direction="up")   # 不正な方向はValueErrorを発生させる
        except ValueError as exc:
            print("expand illegal direction ->", str(exc)[:50])
        print("anim attribute =", getattr(banner, "anim", None) is not None)   # animは展開後にのみマウントされる
        win.play(Wait(0.4))   # 0.4秒一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: ダークテーマの `ManimBanner` をまず `scale(0.8)` し（オーバーライド版が必要。そうしないと `expand` の間隔が正しくなくなります）、下部に配置します。`banner.create(run_time=1.2)` で入場を再生し — ロゴ図形が回転しながら入り、文字 `M` がフェードインします。その後 `expand(run_time=1.0, direction="center")` でアイコンが譲り、フル「manim」ワードマークに展開されます。

最後に `try` で不正な `expand(direction="up")` を実行し、コンソールに `ValueError` メッセージが出力されます（`left/right/center` のみ受け付け）。`anim` 属性は `True` を出力し — 文字グループは展開後にのみマウントされます。

<video src="../../en_US/02-Mobjects/assets/RTM output/11-Screen-Frame-and-Banners-banner.mp4" controls width="560"></video>

> 注意: `create` の後に `expand` が公式に推奨される順序です（`expand` はロゴがすでに画面上にあることを前提としています）。先に expand を行うと、アイコンが入場する前に譲る動作を示してしまいます。
>
> `banner.scale(...)` はバナー自身のオーバーライド版を使用する必要があります（まだマウントされていない `anim` グループを同期してスケーリングします）。`Mobject.scale(banner, ...)` を直接呼び出すと、展開時の文字間隔がずれてしまいます。

---

関連: [Misc APIs](11b-Misc-APIs.md) | [animate Syntax](07-animate-Syntax.md)