> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · **한국어** · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 네이티브 Vulkan 계층

## 초기화

`Render_Init`(Windows에서는 `Vulkan_InitEx`로 노출, Linux는 XCB/X11, macOS는 MoltenVK)가 순서대로 만듭니다:

```text
instance → surface → physical device → logical device
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → sync objects
  → vertex / mesh / texture buffers
```

주요 상수:

- 스왑체인 포맷: `B8G8R8A8_UNORM`
- MSAA: Windows 8×, macOS/MoltenVK 4×(Metal 상한)
- 깊이: `D32_SFLOAT`
- 출력: 기본 1920×1080@60fps (`MLWindow(w, h, fps=)`로 설정 가능)

## 렌더 패스

장면 패스의 attachment는 셋:

| # | 내용 | 설명 |
| --- | --- | --- |
| 0 | MSAA color | 멀티샘플 색상 타깃 |
| 1 | resolve target | 스왑체인 이미지로 해석(`PRESENT_SRC`) |
| 2 | depth | 메시의 깊이 테스트 |

painter 파이프라인은 깊이에 쓰지 않습니다. 메시 파이프라인은 씁니다. 그래서 "메시 먼저, painter 나중"의 순서로 painter의 커버리지 시맨틱과 메시의 픽셀 단위 가림을 동시에 지킬 수 있습니다.

## 다섯 개 파이프라인

| 파이프라인 | 정점 레이아웃 | 깊이 | 용도 |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | 테스트만 | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | 테스트만 | ImageMobject, 카메라 프레임 |
| mesh | `x,y,z,r,g,b,a` (7) | 테스트 + 쓰기 | 무조명 `MeshBatch` |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | 테스트 + 쓰기 | `lit=True` 조명 메시 |
| post | 화면 전체 삼각형 | 없음 | bloom/톤매핑 |

solid과 textured의 z는 Python 그리기 단위의 깊이에서, 메시의 z는 카메라 공간 깊이 정규화값에서 옵니다. lit mesh는 법선과 재질도 실어 나릅니다.

## 프레임 하나 기록하기

```text
Render_DrawScene(...)         # Python이 명령을 다 제출한 뒤
  ├─ CMD_* 리스트 재생
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ solid / mesh / lit / image 정점 전송
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ image 획득
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ mesh / lit mesh(깊이 쓰기)
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved(이미지는 제출 지점에 삽입)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record(선택)
       │    └─ 읽어오기 복사(선택)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene`은 정점과 명령을 조립할 뿐, 실제 GPU 드로잉은 `RecordCommandBuffer`에서 일어납니다. 그래서 모든 지오메트리를 먼저 모았다가 한 번에 제출할 수 있습니다.

## 정점 버퍼와 동기화

- `g_vertices`: solid painter, 7 float/정점.
- `g_mesh_vertices` / `g_mesh_lit_vertices`: 메시, 7/10 float/정점.
- `g_tex_vertices`: 이미지, 6 float/정점.
- 이 host-visible 버퍼들은 **프레임 간에 공유**됩니다. 쓰기 전에 `Render_WaitAllInFlight()`가 모든 in-flight 펠스를 기다려, 이전 프레임의 GPU가 아직 읽는 데이터를 덮어쓰지 않게 합니다.

`MAX_VERTICES`는 크지만(4M), 넘치면 정점이 사라집니다. 텍스트/곡선 위주 씬은 `RtmTest_VertexCount` 같은 진단을 살피세요.

## 이미지가 "인터리브"인 이유

painter와 이미지는 별도 파이프라인이지만, 제출 순서는 살아 있어야 합니다. `Tex_RecordInterleaved`는 이미지 quad 앞에 solid 정점이 몇 개였는지를 기록합니다:

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

그렇지 않으면 마지막에 그려진 이미지가, 그 뒤에 제출된 텍스트와 도형을 덮어버립니다.

## 포스트 처리(선택)

`Post_Record`는 장면 패스 다음, 읽어오기/present 전에 실행됩니다:

1. swapchain을 샘플링 가능 텍스처로 복사;
2. 반 해상도 soft-knee 밝은 영역 추출;
3. 가로 + 세로 가우시안 블러;
4. `scene + bloom * strength`, 노출 곱, 선택적으로 ACES/Reinhard;
5. swapchain에 다시 기록.

포스트 처리가 꺼져 있으면 여기서 아무것도 기록되지 않고, 화면은 이 기능이 없는 빌드와 완전히 같아집니다.

## 읽어오기

스크린샷과 녹화는 같은 읽어오기 경로를 씁니다:

- `Vulkan_RequestReadback`이 다음 프레임을 present 전에 복사하도록 표시;
- `Platform_RecordReadbackCopy`(Windows) 또는 MoltenVK의 2단계 경로가 swapchain을 host-visible staging 버퍼로 복사;
- Windows와 Linux는 `native/readback_common.c`(request + readback 링/슬롯)를 공유하고 macOS는 MoltenVK 2단계 경로;
- Python의 `SaveScreenshotRaw` / `SaveScreenshotRawBGRA`가 픽셀을 가져감;
- 행 stride에 padding이 붙을 수 있으니, 인코딩/PNG 쓰기는 `row_bytes`를 지킬 것.

읽어오기가 present 앞인 이유는, present 이후에는 presentation engine이 이미지를 재활용할 수 있기 때문입니다.

## macOS의 차이

- MoltenVK가 Vulkan을 Metal에 매핑;
- 스왑체인은 `CAMetalLayer`의 drawable이라 present 후 읽을 수 없음. 읽어오기는 같은 커맨드 버퍼 안에서 끝나야 함;
- MSAA 상한은 4×;
- 런타임에 `libMoltenVK` 설치 필요(`brew install molten-vk`).

## 핵심 파일

- `native/vulkan_init.c`: instance/device/스왑체인/render pass/파이프라인
- `native/vulkan_draw.c`: 명령 재생, 정점 전송, 커맨드 버퍼 기록, present
- `native/vulkan_texture.c`: 이미지 텍스처와 인터리브 드로잉
- `native/vulkan_post.c`: bloom/톤매핑
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`: 플랫폼 진입점, 읽어오기
- `native/readback_common.c`, `native/draw_state.c`
