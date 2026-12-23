> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · **한국어** · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 메시와 3D

## 메시가 왜 존재하나

painter는 제출 순서로 덮어가는 2D 파이프라인입니다. 자기와 교차하는 곡면, 자기 가장자리를 넘는 림, 같은 평면의 격자 셀에서는 정렬만으로는 "앞에 무엇이 있는지"를 픽셀 단위로 결정할 수 없습니다. RTM의 메시 경로는 지오메트리를 GPU 깊이 버퍼에 넘깁니다:

```text
메시(깊이 쓰기)
  ↓
painter(깊이 테스트, 쓰기 없음)
  ↓
텍스트 / 이미지 / 2D 오버레이
```

## MeshBatch의 두 저장법

### 명시적 quad

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`: `(Q, 4, 3)`, 네 꼭짓점의 월드 좌표;
- `colors`: `(Q, 4, 4)`, 꼭짓점별 RGBA.

### 고유 정점 + 인덱스

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`: `(N, 3)` 고유 정점;
- `quads`: `(Q, 4)` 정수 인덱스;
- shared 꼭짓점은 한 번만 투영하고, quad별로 모읍니다.

`MeshBatch.from_surface(surface)`는 평범한 `Surface`를 인덱스 batch로 베이크합니다. `MeshMobject.from_surface(...)`은 메시를 씬 mobject로 만들어, `shift/rotate/scale/.animate`가 실제로 움직이도록 합니다.

**밀집 `Surface` 고속 경로(2.0.14):** 밀집 `Surface` 루트는 `window/fast_surface.py`(`AddMesh`)로 GPU 배치 가능하며, 강체 `Rotate`는 연속된 면 배열을 직접 갱신(`manim/animation/rotation.py`), 비강체/사용자 지정 경로는 표준 Transform 사용.

## 네이티브 인덱스 제출

현재 네이티브 경로는 quad당 **정점 4 + uint32 인덱스 6**을 제출합니다:

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

옛 경로는 펼친 정점 6개였습니다. 인덱스화로 중복이 사라지고 용량이 다음으로 올라갑니다:

- `MAX_MESH_VERTS = 524,288`
- 인덱스 경로: `131,072` quad
- 옛 6정점 폴백: `87,381` quad

`MeshGroup(*batches)` / `win.set_mesh([a, b])`는 독립 batch들을 프레임 안의 유일한 네이티브 메시로 병합합니다. 리스트 순서가 그려지는 순서. 소유 관계와 순서가 바뀔 뿐 총용량은 그대로입니다.

## 여러 메시와 씬

- `win.set_mesh(batch)`: 명시적 프레임 레벨 메시. 씬 transform을 따라가지 않습니다.
- `MeshMobject`: 씬 mobject. `sync`는 모든 `MeshMobject`(중첩 포함)를 모아 명시적 batch와 병합, 프레임 안 유일한 메시로 만듭니다.
- `MeshGroup`: 여러 batch의 병합체. 각 batch는 여전히 제 배열을 독립적으로 갱신할 수 있습니다.

## 조명 메시

양립 불가한 두 경로:

### CPU 베이크

```python
MeshMobject.from_surface(surf, shade=True)
```

- ManimCE의 양면 셰이딩을 꼭짓점별 색으로 베이크;
- 지오메트리가 움직이고 세계 광원이 바뀌면 다시 칠해짐;
- `win.set_mesh_light`에 의존하지 않음.

### GPU 조명

```python
MeshBatch.from_surface(surf, lit=True)
# 또는 MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- 정점이 법선을 실어 나른다: `x,y,z,nx,ny,nz,r,g,b,a`;
- 프래그먼트 단계에서 Lambert + Blinn-Phong;
- `ambient=1, diffuse=0, specular=0`은 무조명 결과와 픽셀 단위로 동일;
- `append_indexed(normals=...)`은 정점별 매끄러운 법선 `(N,3)`과 꼭짓점별 평면 법선 `(Q,4,3)`을 모두 받습니다.

## painter 깊이

텍스트, 수식, 이미지는 기본이 항상 최상위. 메시에 3D 도형을 가리게 하려면:

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

그 그리기 단위의 깊이가 메시의 `[0,1]` 깊이 범위로 매핑되어 깊이 테스트에 참여합니다. 표시 없는 2D 콘텐츠는 깊이 0을 유지해 오버레이 시맨틱을 지킵니다.

## 자동 깊이

`RTM_AUTO_DEPTH=1`이면 `depth_mesh.py`가 "불투명, 단색 채움, 가시 stroke 없음"인 `Surface` 루트를 깊이 채널로 돌려보려 합니다. 단 하나라도 조건에 못 맞으면 프레임 전체가 painter로 후퇴해, 객체 간 순서 사고를 피합니다.

## 한계

- quad만. 삼각형은 축소된 quad로 쓰거나 `from_surface`를 거치세요.
- 픽셀 단위 투명 정렬 없음. 반투명 공면은 여전히 제출 순서로 블렌딩됩니다.
- 네이티브 메시는 프레임당 하나. 용량 초과 시 `append`는 `ValueError`를 던지고, 공개 배열에 직접 쓰면 완전 quad로 잘라낸 뒤 `RuntimeWarning`을 한 번만 냅니다.
- `MeshGroup`의 batch별 소유권은 프레임 예산을 바꾸지 않습니다. 총계는 여전히 `131,072` quad 상한.
- `lit=True`와 `shade=True`는 같은 메시에서 혼용 불가.

## 핵심 파일

- `real_time_manim/mesh.py`: `MeshBatch`, `MeshGroup`, `from_surface`, 인덱스/조명 생성
- `real_time_manim/mesh_mobject.py`: `MeshMobject`, 씬 변환
- `real_time_manim/window/depth_mesh.py`: `RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`: 밀집 Surface GPU 배치 + 빠른 강체 Rotate
- `native/vulkan_draw.c`, `native/platform.c`: `AddMesh*`와 lit 파이프라인
