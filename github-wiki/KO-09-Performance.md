> [English](09-Performance) · [简体中文](ZH-09-Performance) · [繁體中文](TW-09-Performance) · [日本語](JA-09-Performance) · **한국어** · [हिन्दी](HI-09-Performance) · [Español](ES-09-Performance) · [Português](PT-09-Performance) · [Français](FR-09-Performance) · [Deutsch](DE-09-Performance) · [Русский](RU-09-Performance)

# 09 씬 유형별 성능

이 페이지 갱신: 2026-12-26. RTM의 가속은 균일하지 않으며, 최신 전체 3엔진 측정은 Linux/X11(2026-12-25)과 Windows 동일 GPU(2026-12-26, AMD Radeon 내장 GPU) 결과입니다. macOS는 재측정 대기 중입니다.

## Linux/X11 전체 3엔진 측정 (2026-12-25)

| 씬 | RTM 기본(최적) | CE 기본 / 최적 | MGL 기본 / 최적 | 기본 가속비 |
| --- | ---: | ---: | ---: | ---: |
| Vector / 4 s | 2.280 (2.280) | 6.835 / 6.790 | 4.736 / 4.214 | CE 3.00× · MGL 2.08× | CE 2.98× · MGL 1.85× |
| Dense vector / 4 s | 3.510 (3.510) | 24.775 / 24.545 | 13.197 / 13.161 | CE 7.06× · MGL 3.76× | CE 6.99× · MGL 3.75× |
| Text / 4 s | 1.780 (1.780) | 5.020 / 5.020 | 3.064 / 2.830 | CE 2.82× · MGL 1.72× | CE 2.82× · MGL 1.59× |
| Static / 4 s | 1.730 (1.730) | 3.790 / 3.790 | 8.889 / 8.544 | CE 2.19× · MGL 5.14× | CE 2.19× · MGL 4.94× |
| Image / 4 s | 1.575 (1.575) | 32.255 / 32.050 | 2.194 / 2.045 | CE 20.48× · MGL 1.39× | CE 20.35× · MGL 1.30× |
| Image + scrim / 4 s | 1.545 (1.545) | 57.760 / 57.670 | 2.279 / 1.971 | CE 37.39× · MGL 1.48× | CE 37.33× · MGL 1.28× |
| Heavy / 20 s | 16.250 (12.900) | 122.480 / 120.930 | 56.848 / 56.848 | CE 7.54× · MGL 3.50× | CE 9.37× · MGL 4.41× |

서피스(60프레임 전체 클립): RTM 기본 0.64 s(vf23 0.46 s), MeshBatch 0.67 s(vf23 0.44 s), MGL 기본 0.832 s/최적 0.721 s, CE 134.09 s.

## Windows 동일 GPU 전체 측정 (2026-12-26, AMD Radeon 내장 GPU)

`RTM_VULKAN_DEVICE=integrated`로 RTM Vulkan과 ManimGL OpenGL이 같은 AMD Radeon GPU를 사용합니다. 1429.5 s, 0 errors(DONE_OK).

| 행 | RTM 기본 | RTM 최적 | CE 기본 / 최적 | MGL 기본 / 최적 |
| --- | ---: | ---: | ---: | ---: |
| Vector / 4 s | 2.775 | 2.775 | 5.205 / 5.205 | 3.101 / 2.910 |
| Dense vector / 4 s | 4.790 | 4.200 | 19.915 / 19.915 | 9.514 / 9.466 |
| Text / 4 s | 2.240 | 2.240 | 3.980 / 3.980 | 2.385 / 2.319 |
| Static / 4 s | 2.130 | 2.130 | 2.805 / 2.805 | 5.434 / 5.374 |
| Image / 4 s | 1.575 | 1.565 | 27.740 / 27.740 | 1.801 / 1.589 |
| Image + scrim / 4 s | 1.705 | 1.675 | 52.140 / 51.800 | 1.833 / 1.674 |
| Heavy / 20 s | 22.080 | 12.240 | 98.010 / 98.010 | 41.728 / 41.728 |

## macOS(Apple Silicon) — 미측정 (待测)

**상태: 미측정(待测).** 2.0.14의 새 native 경로는 macOS에서 아직 재측정되지 않았습니다. 구형 dylib은 새 export가 없으면 Python/bezier 경로로 자동 폴백합니다. macOS에서 dylib를 다시 빌드하고 `run_bench.py --platform mac`을 실행해 갱신해야 합니다.

## 측정 방법

4 s 행은 2회 중앙값, 20 s 행은 1회. 서피스는 엔진별 60프레임 전체 녹화 3회 중앙값. 모듈 import 제외, 씬 구성+렌더+인코딩+파일 쓰기 포함. 동일 GPU 서피스: RTM 기본 0.680 s/vf23 0.600 s, MeshBatch 0.500/0.440 s, MGL 기본 0.692 s/vf 0.675 s, CE 118.630 s.

> Full details, tables and historical runs: [09 Performance by Scene Type](09-Performance) · [ZH-09-Performance](ZH-09-Performance).
