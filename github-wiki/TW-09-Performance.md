> [English](09-Performance) · [简体中文](ZH-09-Performance) · **繁體中文** · [日本語](JA-09-Performance) · [한국어](KO-09-Performance) · [हिन्दी](HI-09-Performance) · [Español](ES-09-Performance) · [Português](PT-09-Performance) · [Français](FR-09-Performance) · [Deutsch](DE-09-Performance) · [Русский](RU-09-Performance)

# 09 場景類型性能基準

本頁最後更新：2026-12-26。RTM 的加速不是固定倍數；最新完整三引擎測試為 Linux/X11（2026-12-25）與 Windows 嚴格同 GPU（2026-12-26，AMD Radeon 集顯）。macOS 尚待重測。

## Linux/X11 完整三引擎測試（2026-12-25）

| 場景 | RTM 預設（最佳） | CE 預設 / 最佳 | MGL 預設 / 最佳 | 預設加速比 |
| --- | ---: | ---: | ---: | ---: |
| Vector / 4 s | 2.280 (2.280) | 6.835 / 6.790 | 4.736 / 4.214 | CE 3.00× · MGL 2.08× | CE 2.98× · MGL 1.85× |
| Dense vector / 4 s | 3.510 (3.510) | 24.775 / 24.545 | 13.197 / 13.161 | CE 7.06× · MGL 3.76× | CE 6.99× · MGL 3.75× |
| Text / 4 s | 1.780 (1.780) | 5.020 / 5.020 | 3.064 / 2.830 | CE 2.82× · MGL 1.72× | CE 2.82× · MGL 1.59× |
| Static / 4 s | 1.730 (1.730) | 3.790 / 3.790 | 8.889 / 8.544 | CE 2.19× · MGL 5.14× | CE 2.19× · MGL 4.94× |
| Image / 4 s | 1.575 (1.575) | 32.255 / 32.050 | 2.194 / 2.045 | CE 20.48× · MGL 1.39× | CE 20.35× · MGL 1.30× |
| Image + scrim / 4 s | 1.545 (1.545) | 57.760 / 57.670 | 2.279 / 1.971 | CE 37.39× · MGL 1.48× | CE 37.33× · MGL 1.28× |
| Heavy / 20 s | 16.250 (12.900) | 122.480 / 120.930 | 56.848 / 56.848 | CE 7.54× · MGL 3.50× | CE 9.37× · MGL 4.41× |

曲面（60 幀完整片段）: RTM 預設 0.64 s（vf23 0.46 s）、MeshBatch 0.67 s（vf23 0.44 s）；MGL 預設 0.832 s／最佳 0.721 s；CE 134.09 s。

## Windows 嚴格同 GPU 全量測試（2026-12-26，AMD Radeon 集顯）

全程設定 `RTM_VULKAN_DEVICE=integrated`，RTM Vulkan 與 ManimGL OpenGL 使用同一 AMD Radeon 集顯；1429.5 s、0 errors（DONE_OK）。

| 行 | RTM 預設 | RTM 最佳 | CE 預設 / 最佳 | MGL 預設 / 最佳 |
| --- | ---: | ---: | ---: | ---: |
| Vector / 4 s | 2.775 | 2.775 | 5.205 / 5.205 | 3.101 / 2.910 |
| Dense vector / 4 s | 4.790 | 4.200 | 19.915 / 19.915 | 9.514 / 9.466 |
| Text / 4 s | 2.240 | 2.240 | 3.980 / 3.980 | 2.385 / 2.319 |
| Static / 4 s | 2.130 | 2.130 | 2.805 / 2.805 | 5.434 / 5.374 |
| Image / 4 s | 1.575 | 1.565 | 27.740 / 27.740 | 1.801 / 1.589 |
| Image + scrim / 4 s | 1.705 | 1.675 | 52.140 / 51.800 | 1.833 / 1.674 |
| Heavy / 20 s | 22.080 | 12.240 | 98.010 / 98.010 | 41.728 / 41.728 |

## macOS（Apple Silicon）— 待測

**狀態：待測。** 2.0.14 新 native 路徑尚未在 macOS 重測；舊 dylib 缺少新導出時會自動回退 Python/bezier 路徑。需在 macOS 重編 dylib 並執行 `run_bench.py --platform mac` 後刷新本頁。

## 測試方法

4 s 行取 2 次中位數，20 s 行 1 次；曲面為三個引擎各自 60 幀完整錄製 3 次中位數。計時不含模組 import，含場景構建、渲染、編碼寫檔。同 GPU 曲面：RTM 預設 0.680 s／vf23 0.600 s、MeshBatch 0.500/0.440 s vs MGL 預設 0.692 s／vf 0.675 s、CE 118.630 s。

> Full details, tables and historical runs: [09 Performance by Scene Type](09-Performance) · [ZH-09-Performance](ZH-09-Performance).
