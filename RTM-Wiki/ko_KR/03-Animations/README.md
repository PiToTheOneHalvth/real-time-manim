# 03-애니메이션

> 기능 색인 · 32페이지.

## 생성 및 제거

| 페이지 | 기능 |
| --- | --- |
| [01-Create와 Drawing 계열](Creation-and-Removal/01-Create-and-the-Drawing-Family.md) | Create · Write · DrawBorderThenFill · ShowPartial |
| [02-역방향 제거](Creation-and-Removal/02-Reverse-Removal.md) | Uncreate · Unwrite · Add |
| [03-부분집합 표시](Creation-and-Removal/03-Revealing-Subsets.md) | ShowIncreasingSubsets · ShowSubmobjectsOneByOne · SpiralIn |

## 매칭 변환

| 페이지 | 기능 |
| --- | --- |
| [01-매칭 변환](Matching-Transforms/01-Matching-Transforms.md) | TransformMatchingShapes · TransformMatchingTex · TransformMatchingAbstractBase · TransformMatchingStrings |

## 변환

| 페이지 | 기능 |
| --- | --- |
| [01-변환 핵심](Transforms/01-Transform-Core.md) | Transform · ReplacementTransform · MoveToTarget |
| [02-메서드 및 함수 기반](Transforms/02-Method-and-Function-Driven.md) | ApplyMethod · ApplyFunction · ApplyPointwiseFunction |
| [02b-추가 함수 기반](Transforms/02b-More-Function-Driven.md) | ApplyPointwiseFunctionToCenter · ApplyComplexFunction · ApplyMatrix |
| [03-상태 저장 및 스타일 변환](Transforms/03-Saving-State-and-Style-Transform.md) | Restore · ScaleInPlace |
| [03b-축소 및 색상 변경](Transforms/03b-Shrink-and-Recolor.md) | ShrinkToCenter · FadeToColor |
| [04-교체 및 복사 변환](Transforms/04-Swapping-and-Copy-Transforms.md) | TransformFromCopy · ClockwiseTransform / CounterclockwiseTransform · CyclicReplace / Swap |
| [05-페이드 통과 변환](Transforms/05-Fade-Through-Transforms.md) | FadeTransform · FadeTransformPieces · TransformAnimations |

## 강조 및 하이라이트

| 페이지 | 기능 |
| --- | --- |
| [01-표시 및 깜빡임](Emphasis-and-Highlights/01-Indicate-and-Flash.md) | Indicate · Flash · Blink |
| [01b-스윕 및 웨이브](Emphasis-and-Highlights/01b-Sweeps-and-Waves.md) | ShowPassingFlash · ShowPassingFlashWithThinningStrokeWidth · ApplyWave |
| [02-둘러싸기 및 초점](Emphasis-and-Highlights/02-Circumscribe-and-Focus.md) | Circumscribe · FocusOn · Wiggle |

## 텍스트와 숫자

| 페이지 | 기능 |
| --- | --- |
| [01-쓰기 및 지우기](Text-and-Numbers/01-Writing-and-Unwriting.md) | AddTextLetterByLetter · RemoveTextLetterByLetter · AddTextWordByWord |
| [01b-커서로 타이핑](Text-and-Numbers/01b-Typing-with-a-Cursor.md) | TypeWithCursor · UntypeWithCursor |
| [02-숫자 애니메이션](Text-and-Numbers/02-Number-Animations.md) | ChangingDecimal · ChangeDecimalToValue |

## 업데이터 애니메이션

| 페이지 | 기능 |
| --- | --- |
| [01-업데이터 애니메이션](Updater-Animations/01-Updater-Animations.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [01b-업데이터 도구](Updater-Animations/01b-Updater-Tools.md) | 12.1 updater 유틸리티 함수들 · TracedPath · AnimatedBoundary |

## 페이드

| 페이지 | 기능 |
| --- | --- |
| [01-페이드 계열](Fades/01-The-Fade-Family.md) | FadeIn · FadeOut · AnimationGroup |

## 성장

| 페이지 | 기능 |
| --- | --- |
| [01-성장 계열](Growth/01-The-Grow-Family.md) | GrowFromPoint · GrowFromCenter · GrowFromEdge |
| [01b-화살표 및 스핀 인](Growth/01b-Arrows-and-Spin-In.md) | GrowArrow · SpinInFromNothing |

## 이동 및 회전

| 페이지 | 기능 |
| --- | --- |
| [01-회전](Movement-and-Rotation/01-Rotation.md) | Rotate · Rotating |
| [02-경로 따라가기 및 호모토피](Movement-and-Rotation/02-Along-Path-and-Homotopy.md) | MoveAlongPath · Homotopy |
| [02b-추가 호모토피 클래스](Movement-and-Rotation/02b-More-Homotopy-Classes.md) | SmoothedVectorizedHomotopy · ComplexHomotopy · PhaseFlow |
| [03-특수 등장](Movement-and-Rotation/03-Special-Entrances.md) | Broadcast |

## 대기 및 속도

| 페이지 | 기능 |
| --- | --- |
| [01-대기, 속도 및 배속](Waiting-and-Rate/01-Wait-Rate-and-Speed.md) | Wait · ChangeSpeed · Animation |

## 구성

| 페이지 | 기능 |
| --- | --- |
| [01-AnimationGroup과 지연 비율](Composition/01-AnimationGroup-and-Lag-Ratios.md) | AnimationGroup · LaggedStart · LaggedStartMap |
| [02-연속](Composition/02-Succession.md) | Succession · lag ratio와의 차이 |

## 공통

| 페이지 | 기능 |
| --- | --- |
| [01-수명 주기와 공통 매개변수](Common/01-Lifecycle-and-Common-Parameters.md) | Animation · Animation.set_default · set_rate_func |
| [02-play 및 wait 매개변수](Common/02-play-and-wait-Parameters.md) | Scene.play · Wait · Scene.pause |
| [03-animate 구문](Common/03-animate-Syntax.md) | Mobject.animate · generate_target |