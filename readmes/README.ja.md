# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <b>日本語</b> · <a href="README.ko.md">한국어</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a></p>

**Vulkan で高速化された [ManimCE](https://www.manim.community/) のリアルタイムレンダリング
バックエンド**です。RTM は ManimCE 自身の `Mobject` / `Animation` モデルをネイティブ Vulkan
パイプラインで駆動するため、同じシーンを**ライブ表示**し、任意のフレームへ瞬時にシークし、
既定のレンダラーより数倍速く MP4 に録画できます。

**PyPI:** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **まずはこちら：** 概要・デモ・インタラクティブな wiki グラフは
> [プロジェクトサイト](https://team-axioviva.github.io/real-time-manim_website/)、
> ソースレベルの解説は
> [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki) をご覧ください。
> 完全な日本語マニュアルは [`RTM-Wiki/ja_JP/`](../RTM-Wiki/ja_JP/README.md) にあります。
>
> **AI エージェント：** まず [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md) を読んで
> ください——API 全体を grep しやすい 1 つのリファレンスにまとめてあり、
> [`gotchas.md`](../RTM-Wiki/agent/gotchas.md)、[`patterns.md`](../RTM-Wiki/agent/patterns.md)、
> [`llms.txt`](../llms.txt) も用意しています。
> 動画を作るときは [`runbook.md`](../RTM-Wiki/agent/runbook.md) がテスト済みの手順です。
> 新しいマシンでは [`setup.md`](../RTM-Wiki/agent/setup.md) の順に確認してください
> （ディスプレイ、GPU、ffmpeg、フォント）。1 秒のレンダーで 4 つすべてを確かめられます。
> クローンではなくインストール済みパッケージを使う場合は `python -m real_time_manim` がその索引を表示します。
> `--full` で wiki 全体を 1 ファイルに、`--path` でそのディレクトリを表示し、Python では
> `real_time_manim.agent_docs()` と `real_time_manim.llms()` が同じファイルを指します。

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## インストール

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # 任意：プロセス内 Typst 数式バックエンド
```

wheel にはプラットフォーム用のネイティブバイナリ（Windows は `vulkan_core.dll`、
Apple Silicon は `vulkan_core.dylib`）が含まれており、ネイティブビルドは不要です。
Vulkan 対応の GPU / ドライバーが必要で、録画には `ffmpeg` が `PATH` に必要です。
**macOS** では実行時に MoltenVK も必要です（`brew install molten-vk`）。Intel Mac では
`bash native/build_mac.sh` で dylib をビルドできます。

**Linux** は XCB 経由で X11 と通信するため、XWayland のデスクトップでも動作します。Linux 用の
wheel はまだ PyPI にありませんが、sdist にはビルド済みの x86-64 `vulkan_core.so` が含まれるため、
実行時ライブラリを入れれば `pip install` で使えます。 各 GitHub Release には Linux x86-64 wheel も添付されています。

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # 実行時（Debian/Ubuntu）
pip install real-time-manim
python -c "import real_time_manim"            # スモークテスト

# 任意: 別アーキテクチャやソースチェックアウトから再ビルド
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

**デスクトップのない**マシン（サーバー、コンテナ、素の SSH セッション）には表示先がないため、
`RuntimeError: no X11 display ...` になります。ヘッドレスでフレームを書き出すには Xvfb を使います
（`Xvfb :99 & DISPLAY=:99 python scene.py`）。

---

## クイックスタート

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # 既定は 1920x1080@60。w, h, fps= で別の形式を指定
        win.scene = self              # 必須
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # 必須：残りのデータを書き出してエンコーダーを完了させる

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow` はコンテキストマネージャーとしても使えます：`with MLWindow(...) as win:` は
ブロックを抜けるときに自動で閉じます。

> **ManimCE を別途インストールする必要はなく、`import manim` も不要です。** RTM は
> ManimCE **0.21.0** を同梱し、名前空間全体を再エクスポートします。`manim` ではなく
> `real_time_manim` を先にインポートしてください。順序を誤るとクラス同一性が分裂します。

---

## リファレンスフィルム

ハウス基準は 38.8 秒、1920×1080 @ 60 fps の短編です：複素平面のヒーロー画像 → 輪郭から
旋盤加工した四元数 3D スライス → 4D 超平面の切断 → エンドカード。構成・配色・テンポのルールは
agent ドキュメントの [`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md) と
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md) にあります。RTM はライブラリであり
デモホストではないため、`real_time_manim/` にデモフィルムは同梱しません。

---

## ハイライト

- **リアルタイムウィンドウ** —— 既定は 1920×1080 @ 60 fps（設定可能）。コードと映像の間に書き出し工程がありません。
- **高速録画** —— ManimCE Cairo より約 **1.9–2.8 倍**高速。play ごとの静的ルートは 1 枚の
  テクスチャにベイクされ、`Wait` はシーンを再描画せずにエンコードされます。
  両エンジンをそれぞれ最適な設定（CE の `max_inflight_encoders`、RTM の `jobs`）にすると、同じワークロードが 16 コアのノート PC で **1.7–7.3 倍**に達します——性能ページの *Best of each* 表を参照。
- **フレーム並列** —— `jobs="auto"` が長いシーンをワーカーに分割します。`prepare()` /
  `shared_prepare()` により、高コストな準備を各ワーカーで繰り返しません。
- **フレーム単位のシーク** —— 準備済みシーンの任意のフレームを O(1) で取得。
  `FrameServer` / `FramePreview`。
- **深度テスト付き 3D** —— `MeshMobject` / `MeshBatch` / `MeshGroup` は GPU 深度バッファーを
  使い、交差・自己遮蔽する面をピクセル単位で解決します。CPU ベイクの Manim シェーディングか、
  ネイティブのライティング素材を選べます。
- **ポストプロセス** —— 任意のネイティブ bloom と ACES/Reinhard トーンマッピング。
- **ManimCE 完全対応** —— 既存のシーンはそのまま動作し、`from manim import ...` のコードも
  含みます。
- **LaTeX なしの数式** —— `MathTex` はプロセス内 **Typst** バックエンドにルーティングされます
  （`RTM_TYPST=0` で無効化）。

**2.0.14 の新着：** Linux 対応——ネイティブ X11/XCB バックエンド、`native/build_linux.sh`、
`vulkan_core.so` のローダー、ディスプレイがない場合の明確な `RuntimeError`。出力サイズと
フレームレートを設定可能に（既定は 1920×1080 @ 60 fps、検証済みマトリクス外の値は警告付きで
許可）。テキスト/画像描画と密な `Surface` の回転に GPU 向け高速パスを追加し、`FramePreview`
は直線的なモノクロバーに刷新（slider/input モード、角型コントロール、透明背景の白い RTM
マーク、常時表示の `SAVE → <out_dir>` ラベル）。Windows と macOS の挙動は従来どおりです。

---

## 3D とポストプロセス

`MeshMobject` は本物の Manim mobject なので、`shift`、`rotate`、`.animate` でメッシュが
移動します：

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # Manim 風のライティング
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- 静的メッシュ：`surf.set_shade_in_3d(False)` の後に
  `win.set_mesh(MeshBatch.from_surface(surf))`。ワールド空間のスナップショットなので、
  Surface を `add` しないでください。
- ネイティブ素材：`MeshMobject.from_surface(surf, lit=True)` と
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`。
  `shade=True` と `lit=True` は同時に使えません。
- Bloom/tonemap：`win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`。
  `set_post(False)` で無効、`RTM_POST=1` で全体に有効。
- `from_surface()` は不透明な四角形のみをベイクします。mesh にはピクセル単位の透明ソートが
  ありません。`MeshBatch.MAX_QUADS = 131072`、1 フレームにつき 1 つのネイティブメッシュです。

---

## 3 つの出力方法

| 出力 | API | 説明 |
| --- | --- | --- |
| **ライブウィンドウ** | `MLWindow` | リアルタイムに描画して見る。ファイルは作らない |
| **MP4** | `fast_record_scene` / `record_scene` | 非表示オフライン（最速）または表示リアルタイム。`jobs=N` でフレーム分割 |
| **PNG フレーム** | `FrameServer` / `FramePreview` | 任意の `t` のフレームを O(1) で書き出し、またはタイムラインをスクラブ |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. ライブウィンドウ
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4：非表示オフライン（最速）、並列、または表示リアルタイム
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. PNG フレーム：1 枚、時刻のリスト、またはインタラクティブなスクラブ
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

レコーダーは `Scene` サブクラス / インスタンス / 引数なし callable を受け取り、
`{out_path, windows, files, with_audio}` を返します。`jobs="auto"` はインポート可能で
単一ウィンドウ、480 フレーム以上（60 fps で 8 秒）のシーンだけを分割します。重い純粋な準備処理は
`prepare()` に移してワーカー間で共有してください。

### エンコーダーオプション

両レコーダーは同じコーデック指定を受け付けます。既定値は公開済みの全クリップを録画したコマンド
（x264 `-crf 18 -preset fast`）と同じなので、引数なしの呼び出しは以前とバイト単位で同一です。

| 引数 | 環境変数 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | ffmpeg の任意の H.264 エンコーダー：`h264_vaapi`、`h264_nvenc`、`h264_qsv`、`h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | 品質 0–51（x264 CRF / NVENC CQ / VAAPI QP）。ハードウェアではビットレートを置き換える |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC の速度プリセット |
| `bitrate` | `RTM_VIDEO_BITRATE` | ハードウェアでは `12M` | 品質数値の代わりにレート制御 |
| `threads` | — | エンコーダーの既定 | エンコーダーのスレッドプールを上限設定 |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | 最初の `/dev/dri/renderD*` | `*_vaapi` 用のレンダーノード |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux ハードウェアエンコード
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

全フレームが変化する 1080p60 で、Intel Arc iGPU の `h264_vaapi` は 1 フレームを **5.3 ms** で
エンコードし、同等画質の x264 は **14.2 ms**、CPU 使用率は 6 分の 1 です。単一シーンは通常
レンダー律速なので、ハードウェア経路の主な利点は CPU の余裕（と `jobs=N` 用のコア）です。既定は
x264 のままです。VAAPI には Intel の iHD ドライバー（`intel-media-driver`）が必要で、使えない
エンコーダーは黙ってフォールバックせず ffmpeg のエラーをそのまま出します。

**macOS** では fast record が ffmpeg pipe ではなく VideoToolbox を既定にします。フレームはメディア
エンジンがエンコードし（1080p の読み戻しも pipe もなし）、隠し録画はウィンドウ present も省略します
（`RTM_NO_PRESENT`）。M4 の実測はテキスト 10 / 静的 8 ms/フレームで CE も 10 / 8、出力は決定的です。
`RTM_MAC_VT=0` は x264 pipe を強制し（上のオプションはそこで有効）、`RTM_VT_BITRATE`（整数 bit/s、
既定 `12000000`、つまり 12 Mbit/s）がメディアエンジンの目標レートを設定します。`Vulkan_VTStart` を
持たないビルドは pipe に自動フォールバックします。

### GPU の選択

RTM は**ディスクリート GPU** を優先し、使用したカードを表示します
（`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`）。これでハイブリッド
マシンが誤って内蔵 GPU で録画することがなくなります。`MLWindow`、`fast_record_scene`、`record_scene`、
`FrameServer` の `device=`、または `RTM_VULKAN_DEVICE` で別の GPU を選べます。インデックス（`0`）、
種類（`"discrete"` / `"integrated"`）、名前の一部（`"5080"`）のいずれかです。何にも一致しない指定は
別のカードを黙って使わず、デバイス一覧を出して失敗します。

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # 名前で
MLWindow(1920, 1080, device=0)                          # インデックスで
record_scene(MyScene, "live.mp4", device="discrete")    # 種類で
```

---

## 制約

- 出力は**既定で 1920×1080 @ 60 fps**、設定可能: `MLWindow(w, h, fps=...)`、`fast_record_scene(..., width=, height=, fps=)`、
  `RTM_RESOLUTION=WxH`、`RTM_FPS=N`。偶数辺 320–7680 px（面積 ≤ 33.2 Mpx）と整数 1–240 fps を受け付けます。
  テスト行列外の合法な組み合わせは 1 行の警告、不合理な値は `OutputFormatError`。16:9 以外では `config.frame_width` が画素比（`8 * w / h`）に従います。
- **1 プロセスにつき 1 ウィンドウ**。`win.scene = self` と `win.close()` が必須です
  （`atexit` はベストエフォートのフォールバックで、エンコーダーのエラーを報告できません）。
- `manim` CLI はありません。RTM はライブラリです（`MLWindow`、レコーダー、`FrameServer`、
  `FramePreview`、`Timeline`）。

---

## 連絡先

バグ報告・機能要望：[issue を作成](https://github.com/Team-Axioviva/real-time-manim/issues)。
メール：**axioviva@gmail.com**。

---

## ライセンス

[MIT](../LICENSE)。ManimCE、Vulkan、Typst はそれぞれのプロジェクトに帰属します。

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
