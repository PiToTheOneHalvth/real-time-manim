> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · **한국어** · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 그리기 큐와 순서

## sync()는 self.mobjects를 돌아다니며 바로 그리지 않는다

ManimCE의 그리기 순서는 단순한 문서 순서가 아닙니다. `MLWindow.sync(scene)`은 먼저 "이 프레임에 무엇을, 어떤 순서로 그릴지"를 지연 큐에 모은 뒤, 한꺼번에 flush합니다:

```text
sync(scene)
  ├─ 카메라 / 배경 공개
  ├─ 정적 레이어 재사용 가능 여부 판단
  ├─ 씬 루트 mobject 펼치기
  ├─ CE 규칙으로 그리기 단위마다 _PaintQueue에 적립
  ├─ 메시 제출(명시적 batch + 씬 안의 MeshMobject)
  └─ queue.flush() → 발송기 → 네이티브 명령 리스트
```

## CE의 순서 규칙

`paint_order.depth_key()`는 `ThreeDCamera.get_mobjects_to_display`를 본뜬 것입니다:

- `shade_in_3d=False`인 mobject는 깊이 `inf`(3D 콘텐츠 항상 위);
- 3D 객체는 `get_z_index_reference_point()`(또는 `z_index_group`의 중심)와 카메라 회전 행렬 세 번째 행의 내적을 사용;
- 2D 씬에는 회전 행렬이 없어 모든 깊이가 `inf`이고, 문서 순서가 이깁니다.

`_PaintQueue`의 정렬 키는 4항조:

```text
(depth_key, z_index, family_preorder, visit_order)
```

안정 정렬이 보장하는 것:

1. 카메라 깊이가 큰(더 가까운) 쪽이 나중에 그려짐;
2. 같은 깊이는 `z_index`;
3. 그다음이 CE의 flatten 후 family 순서;
4. 마지막으로 방문 순서.

## 그리기 단위

"단위"가 반드시 mobject 하나라는 보장은 없습니다:

- `Text`는 글자나 줄 단위로 여러 단위에 나뉠 수 있음;
- 컨테이너는 갈라져 서로 다른 루트의 자식들이 깊이로 엇갈릴 수 있음;
- `fixed_in_frame_mobjects`는 깊이 정렬에 들어가지만, 화면 좌표에 남음;
- 평평한 Square / Polygon은 조건이 맞으면 일괄 발송(`_send_quad_batch` / `_send_polygon_batch`) 사용.

## 발송기 → 네이티브 명령 리스트

각 단위는 최종적으로 `render/`의 발송기를 호출해 네이티브 명령을 한 개 적립합니다:

| Python 발송기 | 네이티브 진입점 | 명령 |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| polygon / bezier 채움 | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| line strip / 점선 | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| 텍스트 글자 | 보통 polygon / bezier로 변환 | 위와 같음 |
| 이미지 | `AddImageQuad` | `CMD_IMAGE` |
| 메시 | `AddMesh` / `AddMeshIndexed` / `...Lit` | 독립 메시 채널 |

명령 리스트가 기록하는 것은 **제출 순서**입니다. 네이티브 재생은 이 순서로 정점을 만들기 때문에, 나중에 그린 것이 앞을 가린다는 painter 규율이 보존됩니다.

## 정적 레이어

이 프레임의 루트에 업데이터가 하나도 없으면, `play.py`는 "절대 안 움직일" 루트를 한 장의 텍스처로 베이크할 수 있습니다:

1. 정적 루트를 오프스크린 타깃에 렌더;
2. 결과를 이미지 quad 한 장으로 제출;
3. `sync`는 이 루트들의 id를 건너뛰고 동적 콘텐츠만 그림.

규칙:

- 씬이나 mobject에 업데이터가 하나라도 있으면 → 베이크 무효(업데이터는 다른 객체에 쓸 수 있어 정적 판단을 믿을 수 없습니다);
- 배경이나 카메라가 바뀌면 레이어가 무효화되고 다시 베이크;
- 정적 레이어는 지오메트리가 아니라 픽셀입니다. 메시 깊이에 참여하지 않고 painter 오버레이로 그려집니다.

## 메시와 painter

네이티브는 먼저 메시(깊이 테스트 + 깊이 쓰기), 다음에 painter를 그립니다:

```text
메시(깊이 테스트 + 쓰기)
  ↓
painter 도형(깊이 테스트, 쓰기 없음)
  ↓
이미지 / 텍스트 오버레이
```

- 명시적 `win.set_mesh(batch)`, 씬 안의 `MeshMobject`, 자동 `Surface` 경로가 모두 메시가 됩니다.
- painter 도형은 기본이 최상위. `shade_in_3d=True`인 단위만 깊이를 메시의 `[0,1]` 범위로 매핑해 가림에 참여합니다.
- 2D 텍스트/수식/이미지의 깊이는 0이며 "3D 콘텐츠 위에 항상"의 기존 시맨틱을 유지합니다.

## 투명과 순서

- painter의 alpha 블렌딩은 제출 순서에 의존하므로, 큐는 안정 정렬이어야 합니다.
- 메시에는 픽셀 단위 투명 정렬이 없습니다: 카메라 깊이가 같은 반투명 면은 여전히 제출 순서로 블렌딩됩니다. 정확한 순서가 필요하면 batch를 나누거나 같은 평면의 겹침을 피하세요.
- 루트들을 픽셀로 베이크하면 내부 순서가 얼어붙습니다. 결정적인 콘텐츠에만 쓰세요.

## 핵심 파일

- `real_time_manim/window/paint_order.py`: `depth_key`, `_PaintQueue`, 일괄 처리
- `real_time_manim/window/paint.py`: 구체적 발송기와 일괄 발송
- `real_time_manim/window/core.py`: `sync`, 정적 레이어, 메시 제출
- `real_time_manim/window/play.py`: 정적 레이어 준비와 play 루프
