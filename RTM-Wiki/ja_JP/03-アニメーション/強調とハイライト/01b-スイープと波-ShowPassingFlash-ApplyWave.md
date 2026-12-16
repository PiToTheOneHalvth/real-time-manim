# スイープと波 (ShowPassingFlash, ApplyWave)

3つの「走光/擾乱」アニメーション: ストロークに沿って掃引するビームと、オブジェクトを横切る波紋。

## 引数

### `ShowPassingFlash`

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

各フレームでは、ストロークに沿って小さな「走行ビーム」だけが表示され（徐々に描画されるのではなく）、終了するとオブジェクトは `remover` に応じて処理されます。輪郭や曲線に「エネルギーが流れる」効果を与えるのに適しています。**継承**: `ShowPassingFlash(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (必須) | 掃引されるベクターオブジェクト |
| `time_width` | `float` | `0.1` | ストローク全体に対するビーム長の割合（`1` = ストローク全体、`2` = 2倍の長さ） |
| `run_time` | `float` | `1.0` | 継続時間 |
| `remover` | `bool` | `True` | 終了時にオブジェクトをシーンから削除するかどうか。2026-10-16以降、**明示的に `False` を渡すことが可能**（以前は常に `True`）: `False` の場合、オブジェクトはシーンに残り、フルストロークが復元されます |
| `**kwargs` | … | — | `Animation` 共通引数（`rate_func`、`lag_ratio`、…） |

> **戻り値**: `ShowPassingFlash` インスタンス。

ワンライナー:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth`

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

幅が減少するストローク幅とビーム幅を持つ `n_segments` 個の `ShowPassingFlash` を重ねて再生し、「彗星の尾が徐々に細くなる」掃引を実現します（このクラスには**docstring がありません**。ソースから組み立てた説明です）。**継承**: `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (必須) | 掃引されるベクターオブジェクト |
| `n_segments` | `int` | `10` | セグメント数 |
| `time_width` | `float` | `0.1` | 開始ビーム幅 |
| `remover` | `bool` | `True` | 終了時に削除するかどうか |
| `**kwargs` | … | — | 各セグメントの `ShowPassingFlash` に渡される（その `time_width` は先に取り除かれる） |

> **戻り値**: `ShowPassingFlashWithThinningStrokeWidth` インスタンス。

ワンライナー:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave`

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

オブジェクトを横切る**波紋**を送り、その点集合を方向に沿って周期的に変位させた後、復元します（形状は完全に回復します）。`ripples` は波の山の数を制御し、`time_width` はオブジェクトの幅に対する波の長さを制御します。**継承**: `ApplyWave(Animation)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 擾乱されるオブジェクト |
| `direction` | `Vector3DLike` | `UP` | 波が点を押す方向（正規化される） |
| `amplitude` | `float` | `0.2` | 最大変位量 |
| `wave_func` | `RateFunction` | `smooth` | 単一の山の形状関数 |
| `time_width` | `float` | `1` | オブジェクトの幅に対する波長の割合 |
| `ripples` | `int` | `1` | 波紋の数 |
| `run_time` | `float` | `2` | 継続時間 |
| `**kwargs` | … | — | `Animation` 共通引数。RTM 独自の `ApplyWave` には **`apply_function_kwargs` がありません**（`Homotopy` サブクラスではないため、そのキーワードは `**kwargs` に飲み込まれ、効果はありません） |

> **戻り値**: `ApplyWave` インスタンス。

ワンライナー:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### サンプル: ShowPassingFlash / 細くなる彗星の尾 / ApplyWave を項目ごとに実演

ページクリップでは、ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave の順に、各セグメントを1つずつ、すべての引数を画面上にラベル表示して実演します。

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w=1280 / h=720 / hidden=True
        win.scene = self                          # 引数 win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #タイトルはASCIIのみを使用: 両エンジンでフォントフォールバックが安定
        win.play(Write(title), run_time=1.5)

        # —— ステップ 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # 引数 mobject ✓
                time_width=0.5,                          # 引数 time_width=0.5 ✓ (既定値 0.1: ビームはストローク全体の50%をカバー)
                run_time=2.5,                            # 引数 **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # RTM版は既定で remover が True になり、終了時に mobject をシーンから削除するため、五角形は再度 FadeOut されません
        #(2026-10-16以降、remover に False を明示的に渡すことができ、オブジェクトはシーンに残ります)
        win.play(FadeOut(sig1), run_time=1.0)

        # —— ステップ 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # 引数 vmobject ✓
                n_segments=12,                           # 引数 n_segments=12 ✓ (既定値 10)
                time_width=0.15,                         # 引数 time_width=0.15 ✓ (既定値 0.1)
                remover=True,                            # 引数 remover=True ✓ (既定値、明示的に渡す)
                run_time=2.9,                            # 引数 **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— ステップ 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # 引数 mobject ✓
                direction=UP,                            # 引数 direction=UP ✓ (明示: 波が押す方向)
                amplitude=0.35,                          # 引数 amplitude=0.35 ✓ (既定値 0.2)
                wave_func=smooth,                        # 引数 wave_func=smooth ✓ (単一の山の形状)
                time_width=1,                            # 引数 time_width=1 ✓ (波長の割合)
                ripples=3,                               # 引数 ripples=3 ✓ (既定値 1)
                run_time=3.2,                              # 引数 run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

このコードの動作: 最初にタイトルを書き、その後3つのセグメントを実演します。

- セグメント1: 濃い灰色の五角形; `ShowPassingFlash` がストローク全体の50%をカバーするビームを辺に沿って一周掃引します (1.6秒)。
- セグメント2: 青いリング; `ShowPassingFlashWithThinningStrokeWidth` が幅が減少する12回の掃引を重ね、「細くなる彗星の尾」を演出します。
- セグメント3: 黄色いテキスト「WaveWaveWave」; `ApplyWave` が3つの山を下から上へ送り、終了すると形状は完全に復元されます。

各セグメントは終了時にステージをクリアし、最後にウィンドウが閉じます。

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> 注意:
>
> - `ShowPassingFlash` の `remover` は既定で `True`（後方互換性のため）: 終了するとオブジェクトは**シーンから削除されます**（サンプルでは既定値を使用するため、五角形は再度 `FadeOut` されません）。明示的に `remover=False` を指定すると、オブジェクトはシーンに残り、フルストロークが復元されます（`_restore_full_stroke`）。
> - `ApplyWave` の `time_width`/`ripples` はどちらもオブジェクトの**幅**に対する相対値です。より幅の広いオブジェクトに同じ引数を使用すると、波はより平坦になります。

実演されていない項目: `ShowPassingFlash` の終了後の「フルストローク復元」（`remover=False`）動作 — 配線済みです（`remover` パラメータは2026-10-16に完成、テスト `tests/test_gap_indication_fade.py`）: `remover=True`（既定値）の場合、`clean_up_from_scene` が五角形をシーンから削除します。サンプルでは掃引自体のみを実演しているため、このページにはまだ `remover=False` のビデオはありません。
関連: [インジケートとフラッシュ](01-Indicate-と-Flash-Indicate-Flash-Blink.md), [外接とフォーカス](02-Circumscribe-と-Focus-Circumscribe-FocusOn-Wiggle.md), [変形コア](../変換/01-Transform-Core-A-を-B-に変える.md)
