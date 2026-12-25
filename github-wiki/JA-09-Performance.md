> [English](09-Performance) · [简体中文](ZH-09-Performance) · [繁體中文](TW-09-Performance) · **日本語** · [한국어](KO-09-Performance) · [हिन्दी](HI-09-Performance) · [Español](ES-09-Performance) · [Português](PT-09-Performance) · [Français](FR-09-Performance) · [Deutsch](DE-09-Performance) · [Русский](RU-09-Performance)

# 09 シーンタイプ別の性能

本ページ更新：2026-12-26。RTM の加速は一律ではなく、最新の完全 3 エンジン計測は Linux/X11（2026-12-25）と Windows 同一 GPU（2026-12-26、AMD Radeon 内蔵 GPU）です。macOS は再計測待ちです。

## Linux/X11 完全 3 エンジン計測（2026-12-25）

| シーン | RTM 既定（最良） | CE 既定 / 最良 | MGL 既定 / 最良 | 既定の加速比 |
| --- | ---: | ---: | ---: | ---: |
| Vector / 4 s | 2.280 (2.280) | 6.835 / 6.790 | 4.736 / 4.214 | CE 3.00× · MGL 2.08× | CE 2.98× · MGL 1.85× |
| Dense vector / 4 s | 3.510 (3.510) | 24.775 / 24.545 | 13.197 / 13.161 | CE 7.06× · MGL 3.76× | CE 6.99× · MGL 3.75× |
| Text / 4 s | 1.780 (1.780) | 5.020 / 5.020 | 3.064 / 2.830 | CE 2.82× · MGL 1.72× | CE 2.82× · MGL 1.59× |
| Static / 4 s | 1.730 (1.730) | 3.790 / 3.790 | 8.889 / 8.544 | CE 2.19× · MGL 5.14× | CE 2.19× · MGL 4.94× |
| Image / 4 s | 1.575 (1.575) | 32.255 / 32.050 | 2.194 / 2.045 | CE 20.48× · MGL 1.39× | CE 20.35× · MGL 1.30× |
| Image + scrim / 4 s | 1.545 (1.545) | 57.760 / 57.670 | 2.279 / 1.971 | CE 37.39× · MGL 1.48× | CE 37.33× · MGL 1.28× |
| Heavy / 20 s | 16.250 (12.900) | 122.480 / 120.930 | 56.848 / 56.848 | CE 7.54× · MGL 3.50× | CE 9.37× · MGL 4.41× |

サーフェス（60 フレーム完全クリップ）: RTM 既定 0.64 s（vf23 0.46 s）、MeshBatch 0.67 s（vf23 0.44 s）、MGL 既定 0.832 s／最良 0.721 s、CE 134.09 s。

## Windows 同一 GPU 完全計測（2026-12-26、AMD Radeon 内蔵 GPU）

`RTM_VULKAN_DEVICE=integrated` を設定し、RTM Vulkan と ManimGL OpenGL が同じ AMD Radeon を使用。1429.5 s、0 errors（DONE_OK）。

| 行 | RTM 既定 | RTM 最良 | CE 既定 / 最良 | MGL 既定 / 最良 |
| --- | ---: | ---: | ---: | ---: |
| Vector / 4 s | 2.775 | 2.775 | 5.205 / 5.205 | 3.101 / 2.910 |
| Dense vector / 4 s | 4.790 | 4.200 | 19.915 / 19.915 | 9.514 / 9.466 |
| Text / 4 s | 2.240 | 2.240 | 3.980 / 3.980 | 2.385 / 2.319 |
| Static / 4 s | 2.130 | 2.130 | 2.805 / 2.805 | 5.434 / 5.374 |
| Image / 4 s | 1.575 | 1.565 | 27.740 / 27.740 | 1.801 / 1.589 |
| Image + scrim / 4 s | 1.705 | 1.675 | 52.140 / 51.800 | 1.833 / 1.674 |
| Heavy / 20 s | 22.080 | 12.240 | 98.010 / 98.010 | 41.728 / 41.728 |

## macOS（Apple Silicon）— 未測定（待测）

**状態：未測定（待测）。** 2.0.14 の新しい native 経路は macOS で未計測です。古い dylib では新しいエクスポートが無い場合 Python/bezier 経路へ自動フォールバックします。macOS で dylib を再ビルドし `run_bench.py --platform mac` を実行して更新します。

## 計測方法

4 s 行は 2 回の中央値、20 s 行は 1 回。サーフェスは各エンジン 60 フレーム完全録画 3 回の中央値。import を除き、シーン構築・描画・エンコード・書き込みを含みます。同一 GPU サーフェス：RTM 既定 0.680 s／vf23 0.600 s、MeshBatch 0.500/0.440 s、MGL 既定 0.692 s／vf 0.675 s、CE 118.630 s。

> Full details, tables and historical runs: [09 Performance by Scene Type](09-Performance) · [ZH-09-Performance](ZH-09-Performance).
