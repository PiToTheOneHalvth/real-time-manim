# 03-アニメーション

> 機能索引 · 32ページ。

## 作成と除去

| ページ | 機能 |
| --- | --- |
| [01-Createと描画ファミリー](Creation-and-Removal/01-Create-and-the-Drawing-Family.md) | Create · Write · DrawBorderThenFill · ShowPartial |
| [02-逆の除去](Creation-and-Removal/02-Reverse-Removal.md) | Uncreate · Unwrite · Add |
| [03-部分集合の表示](Creation-and-Removal/03-Revealing-Subsets.md) | ShowIncreasingSubsets · ShowSubmobjectsOneByOne · SpiralIn |

## マッチング変換

| ページ | 機能 |
| --- | --- |
| [01-マッチング変換](Matching-Transforms/01-Matching-Transforms.md) | TransformMatchingShapes · TransformMatchingTex · TransformMatchingAbstractBase · TransformMatchingStrings |

## 変換

| ページ | 機能 |
| --- | --- |
| [01-変換のコア](Transforms/01-Transform-Core.md) | Transform · ReplacementTransform · MoveToTarget |
| [02-メソッドと関数駆動](Transforms/02-Method-and-Function-Driven.md) | ApplyMethod · ApplyFunction · ApplyPointwiseFunction |
| [02b-さらなる関数駆動](Transforms/02b-More-Function-Driven.md) | ApplyPointwiseFunctionToCenter · ApplyComplexFunction · ApplyMatrix |
| [03-状態保存とスタイル変換](Transforms/03-Saving-State-and-Style-Transform.md) | Restore · ScaleInPlace |
| [03b-縮小と色変更](Transforms/03b-Shrink-and-Recolor.md) | ShrinkToCenter · FadeToColor |
| [04-入れ替えとコピー変換](Transforms/04-Swapping-and-Copy-Transforms.md) | TransformFromCopy · ClockwiseTransform / CounterclockwiseTransform · CyclicReplace / Swap |
| [05-フェードスルー変換](Transforms/05-Fade-Through-Transforms.md) | FadeTransform · FadeTransformPieces · TransformAnimations |

## 強調とハイライト

| ページ | 機能 |
| --- | --- |
| [01-IndicateとFlash](Emphasis-and-Highlights/01-Indicate-and-Flash.md) | Indicate · Flash · Blink |
| [01b-スイープと波](Emphasis-and-Highlights/01b-Sweeps-and-Waves.md) | ShowPassingFlash · ShowPassingFlashWithThinningStrokeWidth · ApplyWave |
| [02-CircumscribeとFocus](Emphasis-and-Highlights/02-Circumscribe-and-Focus.md) | Circumscribe · FocusOn · Wiggle |

## テキストと数値

| ページ | 機能 |
| --- | --- |
| [01-書き込みと消去](Text-and-Numbers/01-Writing-and-Unwriting.md) | AddTextLetterByLetter · RemoveTextLetterByLetter · AddTextWordByWord |
| [01b-カーソルでのタイピング](Text-and-Numbers/01b-Typing-with-a-Cursor.md) | TypeWithCursor · UntypeWithCursor |
| [02-数値アニメーション](Text-and-Numbers/02-Number-Animations.md) | ChangingDecimal · ChangeDecimalToValue |

## Updaterアニメーション

| ページ | 機能 |
| --- | --- |
| [01-Updaterアニメーション](Updater-Animations/01-Updater-Animations.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [01b-Updaterツール](Updater-Animations/01b-Updater-Tools.md) | 12.1 updaterユーティリティ関数 · TracedPath · AnimatedBoundary |

## フェード

| ページ | 機能 |
| --- | --- |
| [01-フェードファミリー](Fades/01-The-Fade-Family.md) | FadeIn · FadeOut · AnimationGroup |

## 成長

| ページ | 機能 |
| --- | --- |
| [01-成長ファミリー](Growth/01-The-Grow-Family.md) | GrowFromPoint · GrowFromCenter · GrowFromEdge |
| [01b-矢印とスピンイン](Growth/01b-Arrows-and-Spin-In.md) | GrowArrow · SpinInFromNothing |

## 移動と回転

| ページ | 機能 |
| --- | --- |
| [01-回転](Movement-and-Rotation/01-Rotation.md) | Rotate · Rotating |
| [02-パス沿いとホモトピー](Movement-and-Rotation/02-Along-Path-and-Homotopy.md) | MoveAlongPath · Homotopy |
| [02b-さらなるホモトピークラス](Movement-and-Rotation/02b-More-Homotopy-Classes.md) | SmoothedVectorizedHomotopy · ComplexHomotopy · PhaseFlow |
| [03-特殊な登場](Movement-and-Rotation/03-Special-Entrances.md) | Broadcast |

## 待機とレート

| ページ | 機能 |
| --- | --- |
| [01-待機・レート・速度](Waiting-and-Rate/01-Wait-Rate-and-Speed.md) | Wait · ChangeSpeed · Animation |

## 合成

| ページ | 機能 |
| --- | --- |
| [01-AnimationGroupとラグ比率](Composition/01-AnimationGroup-and-Lag-Ratios.md) | AnimationGroup · LaggedStart · LaggedStartMap |
| [02-連続実行](Composition/02-Succession.md) | Succession · ラグ比率との違い |

## 共通

| ページ | 機能 |
| --- | --- |
| [01-ライフサイクルと共通引数](Common/01-Lifecycle-and-Common-Parameters.md) | Animation · Animation.set_default · set_rate_func |
| [02-playとwaitの引数](Common/02-play-and-wait-Parameters.md) | Scene.play · Wait · Scene.pause |
| [03-animate構文](Common/03-animate-Syntax.md) | Mobject.animate · generate_target |