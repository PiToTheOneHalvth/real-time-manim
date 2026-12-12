# RTM 的錄製與窗口參數

RTM 沒有 `manim` 命令行、也不讀 `manim` 的 `config`：**錄製**由 `real_time_manim.record` 的兩個函數完成（`fast_record_scene` 離線滿速 / `record_scene` 實時可見），**窗口與畫幅與幀率**由 `MLWindow(w, h, fps=...)` 決定：默認 1920×1080@60，任意偶數邊長 320–7680 px（面積 ≤ 33.2 Mpx）和任意整數 1–240 fps 都接受。這頁是 RTM 自己的核心參數，逐個出片。

## 參數

### `fast_record_scene(...)`（離線快速錄製）

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `scene` | `Scene` 類 / 實例 / 無參可調用 | —（必填） | 要跑的場景。**能填**：場景類（最常用）、場景實例、任何不收參數的函數（見樣例） |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | 輸出 `.mp4` 的**文件路徑**（不是目錄模板）；子目錄自動創建；一個場景開多個窗口時後續窗口追加 `_partN` |
| `fps` | `int \| None` | `None` → 60 | 輸出幀率，任意整數 1–240。它同時決定編碼器的 `-framerate` 和 play 的幀網格；矩陣外的值打印一行提示，非整數 / <1 / >240 拋 `OutputFormatError`（見樣例） |
| `hidden` | `bool` | `True` | **能填** `True`（窗口從不彈出，離線滿速）/ `False`（邊渲邊彈窗） |
| `count_only` | `bool` | `False` | 探測模式：只數幀數，不採集、不做 GPU 渲染、不寫文件 |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` 按幀區間導出 **BMP 目錄**（`out_path` 變成目錄），而不是一個 MP4 |
| `overwrite` | `bool` | `True` | `False` 時目標文件已存在就拋 `FileExistsError` |
| `cleanup` | `bool` | `True` | 錄完刪本次運行的臨時輸出；共享的 `media/Tex` / `media/texts` 緩存保留。`False` 連本次臨時輸出也保留 |
| `verbose` | `bool` | `True` | 打不打每個窗口的進度行 |
| `jobs` | `int \| "auto" \| None` | `None`（`RTM_JOBS` 可改預設） | 並行的 worker 進程數，見下面的「並行錄製」 |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | 見「編碼器參數」 | 編碼器與質量/碼率；默認 x264 `-crf 18 -preset fast` |

**返回**：`dict` —— `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`，`files` 是磁盤上真實存在的輸出（`count_only` 時為空）。

**並行錄製**（`jobs=N`）會把場景分到多個進程。每個 worker 仍然要重建 mobject（manim 場景不能 pickle），但昂貴的純數據可以只準備一次：放到 `@classmethod prepare()` 裏，用 `prepared()` 讀取。父進程算一次，各 worker 直接加載 pickle。

不想每次調用都寫 `jobs=`，可以設環境變數：`export RTM_JOBS=auto`（或 `RTM_JOBS=4`），之後這個 shell 裏的每次 `fast_record_scene` 都按它來。顯式參數優先，包括用 `jobs=1` 在變數開着時強制單進程；寫錯的值會被忽略，不會讓渲染失敗。

單進程錄製只用一個 Python 核加編碼器（16 核機器上約 3 核），**並行是唯一能吃多核的開關**。實測 1080 幀場景：單進程 14.0 s / 3.4 核，`RTM_JOBS=auto` 8.9 s / 8.5 核。

**但短片別開 `jobs`（實測）**：每個 worker 都要重新 import 並重建場景（約 2–4 s），而 `jobs="auto"` 即使最後判定「不拆分」，也已經付了探測成本（建一次 `FrameServer`、試跑幾幀計時）。所以 4 s / 240 幀的片子反而更慢：

| 配置 | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None`（默認） | 13 ms/幀 | 18 ms/幀 | 9 ms/幀 |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

20 s 的片子才翻轉：heavy 單進程 20.9 s → `jobs=4` 17.2 s（1.21×）。經驗值：**< 8 s 用 `jobs=None`；8 s 以上用 `auto`；長片、或同一場景要反覆重渲，用固定 `jobs=4`。**

**編碼參數對速度幾乎沒有影響**：`crf` 18（默認）和 23 的耗時差在噪聲內（4 s 短片：text 3.24 vs 3.07 s，heavy 4.25 vs 4.41 s），`preset` 默認 `fast`。和 ManimCE 比速度時用 `RTM_CRF=23` 對齊 CE 寫死的 23，別拿 RTM 的 18 去比 CE 的 23。

**和 ManimCE 比速度**：用 `scripts/bench/compare.py`（每個 case 交替 RTM→CE、取 3 次中位數），不要分兩批跑——同一台筆記本前後能漂 ±15%。CE 的 `max_inflight_encoders`（環境變數 `CE_INFLIGHT`）在這裏不是槓桿：1→4 實測沒有變化（vector 29→30、heavy 105→107、圖片 133→145 ms/幀），因為 CE 卡在 CPU 光柵化，不是編碼。實測 1080p60、4 s 短片、RTM `crf=23`：vector 13 vs 29（2.2×）、heavy 18 vs 105（5.8×）、text 13 vs 25（1.9×）、static 9 vs 19（2.1×）、圖片 10 vs 133（13×）、圖片+遮罩 9 vs 236（26×）。

> `jobs=N` 渲染出的**幀**和單進程（`jobs=None`）逐幀一致（240 幀和 1080 幀、帶 updater 的場景都驗過），但兩個 `.mp4` 文件不是逐字節相同：每個 worker 各自編碼自己的片段，再用 `-c copy` 拼接，每段都從 IDR 開始，x264 對這些幀的重建會略有差異。要判斷「渲染器是否一致」，用無損編碼（`crf=0`，此時重建就是輸入）再比幀；具體命令見 `tests/README.md`。依賴每個動畫 `finish()` 副作用的場景仍然建議用 `jobs=None`。

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # 只能是 numpy/dict/list 等

    def construct(self):
        data = prepared()                      # 不在錄製流程裏時返回 None
        world = shared_prepare("world-v3", build_world)   # 同樣只算一次
```

`prepared()` 在場景被直接運行（沒有錄製器）時返回 `None`，所以需要獨立運行的話自己留個兜底。`shared_prepare(key, builder, version=...)` 是一個跨進程小緩存，適合不方便改成 classmethod 的調用；builder 的輸入變了就遞增 `version`。

#### 樣例：`scene`（類 / 實例 / 無參可調用）

同一個場景用三種傳法各錄一段：傳類（RTM 自己建實例、跑 `setup()`+`construct()`）、傳實例、傳一個不收參數的函數。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   #傳法標籤：類 / 實例 / 無參可調用

    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   #上屏顯示當前的傳法
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   #藍色方塊
        self.add(label)   #把標籤放進場景
        win.play(Create(sq), run_time=0.8)   #畫出方塊
        win.play(sq.animate.scale(1.2), run_time=0.6)   #方塊放大
        win.play(Wait(0.5))   #進行 0.5s 的等待
        win.close()   #關閉 RTM 窗口


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   #同一個場景，改成實例形態


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   #同一個場景，改成無參可調用形態


def run_callable():
    SceneFormCallable().construct()   #無參可調用形態：一個不收參數的函數，把場景跑完


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   #類：最常用的形態
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   #實例：自己先建好再傳
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   #無參可調用：流程完全自己寫
```

這段代碼在做什麼：三個子類只是把標籤換成了 `scene = class` / `scene = instance` / `scene = callable`，場景內容一模一樣；然後用三條 `fast_record_scene` 調用分別以**類、實例、無參可調用**三種形態錄製，出來的三段畫面對應視頻裏的三格。

傳類時 RTM 會替你建實例並跑 `setup()`+`construct()`；傳實例就跑你給的那個；傳函數則只調用它，跑什麼全由函數自己寫（樣例裏就是 `SceneFormCallable().construct()`）。

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-scene_forms.mp4" controls width="560"></video>

> 提醒：傳無參可調用時 RTM **不會**替你調 `setup()`——如果你的場景依賴 `setup()`（比如 `MovingCameraScene` 的取景框是在 `setup()` 裏建的），要麼傳類/實例，要麼在函數裏自己調。日常一律傳類就好。

#### 樣例：`out_path`（輸出路徑）

`out_path` 就是「文件落在哪」：直接給文件路徑，不存在的子目錄自動創建，不走 `media_dir` 那套目錄模板。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   #上屏顯示輸出路徑
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   #藍色方塊
        self.add(label)   #把標籤放進場景
        win.play(Create(sq), run_time=0.8)   #畫出方塊
        win.play(sq.animate.scale(1.2), run_time=0.6)   #方塊放大
        win.play(Wait(0.5))   #進行 0.5s 的等待
        win.close()   #關閉 RTM 窗口


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   #out_path 直接給文件路徑，子目錄自動創建
```

這段代碼在做什麼：場景內容和上一個樣例一樣，只是調用裏 `out_path="clips/demo.mp4"` ——輸出直接落到 `clips/` 子目錄下的 `demo.mp4`，`clips/` 不存在會自動建。

頁面裏嵌的這條視頻就是這個文件本身（最終按命名規範發佈為 `../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-out_path.mp4`）。

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-out_path.mp4" controls width="560"></video>

> 提醒：
>
> - 不傳 `out_path` 時默認寫到 `~/Downloads/output.mp4`，一不小心就把桌面下載目錄塞滿了——建議每次都顯式給路徑。
> - 多窗口場景第二個窗口會寫 `xxx_part2.mp4`，別和自己給的文件名打架。

#### 樣例：`fps`（幀率可配）

同一個場景分別請求 `fps=30` 和 `fps=60` 各錄一段：**兩段都按請求出片**——30 fps 是 57 幀，60 fps 是 114 幀，時長都是 1.90 s。幀網格（`ce_frame_count`）也按該幀率排，所以 `scene.time` 的推進和動畫節奏跟着幀率走，不是把 60 fps 的片子快放/慢放。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   #請求的幀率：30 就真的出 30 fps（幀數是 60 fps 的一半）

    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   #上屏顯示請求的幀率
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   #藍色方塊
        self.add(label)   #把標籤放進場景
        win.play(Create(sq), run_time=0.8)   #畫出方塊
        win.play(sq.animate.scale(1.2), run_time=0.6)   #方塊放大
        win.play(Wait(0.5))   #進行 0.5s 的等待
        win.close()   #關閉 RTM 窗口


class FpsDemo60(FpsDemo):
    FPS = 60   #同一個場景，請求 60 fps


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   #fps=30：按 30 fps 出片（幀網格也跟着改成 30）
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   #fps=60：同一場景，114 幀
```

這段代碼在做什麼：兩段只差調用裏的 `fps=30` / `fps=60`（場景裏只是把數字打到標籤上）。區別全在時間軸上：30 fps 那段 1.90 s 只有 57 幀，60 fps 那段是 114 幀，動作在屏幕上的速度一樣。

30 fps（1920×1080，57 幀）：

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-fps-30.mp4" controls width="560"></video>

60 fps（1920×1080，114 幀）：

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-fps-60.mp4" controls width="560"></video>

> 提醒：矩陣外的整數（例如 75）仍然照渲，只打印一行 `[rtm] 75 fps is outside the tested rates ...`；非整數、<1、>240 會拋 `OutputFormatError`，不會悄悄改成 60。

#### 樣例：`count_only` / `segment` / `overwrite` / `cleanup` / `verbose`（不出片）

這五個參數改的是「錄不錄、錄到哪、覆蓋不覆蓋、留不留臨時目錄、説不説話」，畫面內容一模一樣（甚至不產視頻），所以只給代碼和實測輸出，不貼視頻。下面這段探針在 demo 腳本裏，跑 `python 05-RTM的錄製與窗口參數.py probes` 可復現：

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   #count_only：只數幀，不採集也不寫文件
    print("count_only 的返回值：", result)   #out_path 照常返回，但磁盤上沒有這個文件
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   #segment：按幀區間導出 BMP 目錄，不是 MP4
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   #cleanup=False：保留本次運行的臨時輸出
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   #overwrite=False：目標已存在就報錯
    except FileExistsError as exc:
        print("overwrite=False 的報錯：", exc)   #FileExistsError：target already exists
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   #verbose=False：不打進度行
```

實測輸出（依次）：

| 參數 | 實測行為 |
| --- | --- |
| `count_only=True` | 打印 `[FastRecord] Count: 114 frames`，不寫任何文件；返回值的 `files` 是空列表 |
| `segment=(0, 30)` | 打印 `[FastRecord] BMP mode (0, 30)` 和 `[FastRecord] BMP: 30 frames in ...`，目錄裏是 `frame_000000.bmp` ~ `frame_000029.bmp` |
| `cleanup=False` | 本次運行的臨時輸出保留在原地（默認只刪它；共享緩存始終保留） |
| `overwrite=False` | 目標已存在時拋 `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` |
| `verbose=False` | 不打 `[record] window #1 -> ...` / `[FastRecord] ...` 這些進度行 |

> 提醒：
>
> - `segment` 導出的是**BMP 序列**（未壓縮，很佔盤），拿它對接逐幀工具鏈；只想知道「這段動畫有多少幀」就用 `count_only=True`，最快。
> - `overwrite=False` 的保護只看文件存不存在，不比內容——批量腳本裏很適合用來防覆蓋。

### `record_scene(...)`（實時可見窗口錄製）

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `scene` | `Scene` 類 / 實例 / 無參可調用 | —（必填） | 要跑的場景，三種形態同 `fast_record_scene` |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | 輸出 `.mp4` 文件路徑，同上 |
| `fps` | `int \| None` | `None` → 窗口自己的幀率（默認 60） | 採集幀率，任意整數 1–240；未測試的幀率只警告一次 |
| `overwrite` | `bool` | `True` | 同 `fast_record_scene` |
| `cleanup` | `bool` | `True` | 同 `fast_record_scene` |
| `verbose` | `bool` | `True` | 同 `fast_record_scene` |
| `encoder` 等 | — | 見「編碼器參數」 | 同 `fast_record_scene`（實時管道同樣直接送 ffmpeg） |

和 `fast_record_scene` 的區別只有一條：**窗口必須可見**，動畫按真實時間播放，後台線程邊看邊抓屏（底層是 `win.start_record(...)` … `win.stop_record()`）。適合「渲染的同時給人看」的場合；批量出片用 `fast_record_scene` 快得多。

#### 樣例：`record_scene`

同一個動畫走實時錄製：彈出可見窗口、按牆鍾播完、後台抓屏合成 mp4。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   #實時錄製：窗口可見
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   #藍色方塊
        self.add(label)   #把標籤放進場景
        win.play(Create(sq), run_time=0.8)   #畫出方塊
        win.play(sq.animate.scale(1.2), run_time=0.6)   #方塊放大
        win.play(Wait(0.5))   #進行 0.5s 的等待
        win.close()   #關閉 RTM 窗口


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   #實時可見窗口錄製：彈窗、按真實時間跑
```

這段代碼在做什麼：場景內容和前面一樣（標籤換成 `record_scene = live window`），但錄製走的是 `record_scene`——你會看到窗口真的彈出來把動畫播完，控制台打印 `[Record] Recording to ... at 60 fps`，收尾時報告 `Captured N frames in X.Xs (... fps), encoding ...`。

輸出視頻的時間和真實播放一致。

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-record_scene.mp4" controls width="560"></video>

> 提醒：實時錄製的**幀數不保證和離線渲染對齊**——它按牆鍾走（含窗口啓動/收尾時間），抓屏速度還受機器性能限制（本機實測約 6.5 幀/秒抓屏，成片按實際時長重排到 60fps，畫面略卡但節奏正確：130 幀 / 2.17s，對比離線的 114 幀 / 1.90s）。
>
> 要幀級可復現的輸出，用 `fast_record_scene`。

### 編碼器參數（`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`）

兩個錄製函數都接受同一組編碼參數，默認值就是文檔裏所有數據、所有成片的出處：**x264 `-crf 18 -preset fast`**。一個都不傳時，ffmpeg 命令與之前逐字節相同。

| 參數 | 環境變數 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | 任意 ffmpeg H.264 編碼器：`h264_vaapi`（Linux 核顯/獨顯）、`h264_nvenc`（NVIDIA）、`h264_qsv`（Intel QSV）、`h264_videotoolbox`（macOS） |
| `crf` | `RTM_VIDEO_CRF` | `18` | 質量 0–51（越小越好）：x264 的 CRF、NVENC 的 CQ、VAAPI 的 QP、QSV 的 global_quality。給硬件編碼器時用它替代碼率 |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC 的速度檔（`ultrafast` … `veryslow`）；沒有該選項的編碼器忽略它 |
| `bitrate` | `RTM_VIDEO_BITRATE` | 硬件默認 `12M` | 用碼率而不是質量；`-bufsize` 取 2 倍碼率 |
| `threads` | — | 編碼器自選 | 限制編碼線程數；`jobs=N` 並行時按 `(cpu - jobs) / jobs` 自動算 |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | 第一個 `/dev/dri/renderD*` | `*_vaapi` 的渲染節點；機器上沒有時拋 `ValueError` 並提示換回 `libx264` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   #Linux 硬件編碼
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   #NVIDIA 實時
```

實測（Intel Arc 核顯，1080p60、畫面每幀都在變）：`h264_vaapi` 編碼一幀 **5.3 ms**，x264 同等質量要 **14.2 ms**，CPU 時間少 6 倍（`crf=20` 時對源 PSNR 47 dB）。但 RTM 單個場景通常先受渲染限制，所以硬件編碼主要省 CPU、給 `jobs=N` 騰出核心；默認仍是 x264，已有成片和基準數據都不變。

> VAAPI 需要系統裝 Intel 的 iHD 驅動（`intel-media-driver`），否則 ffmpeg 報 `Failed to initialise VAAPI connection`。編碼器不可用時報的是 ffmpeg 自己的錯誤（`Unknown encoder ...`），**不會靜默退回 x264**。

### macOS：VideoToolbox（默認）

macOS 上的離線錄製**默認不再走 ffmpeg 管道**：幀在 GPU 上直接交給 VideoToolbox（AVAssetWriter），沒有 1080p 回讀、沒有管道；隱藏錄製同時跳過窗口 present（`RTM_NO_PRESENT`，macOS 默認開）。M4 實測（1080p60，240 幀，5 次）：

| 場景 | CE 0.21 | RTM 默認（VT） | 強制 pipe（`RTM_MAC_VT=0`） |
| --- | ---: | ---: | ---: |
| text | 10 ms/幀 | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** 回到 x264 管道；上面的「編碼器參數」只作用於管道，對 VT 無效。
- **`RTM_VT_BITRATE`**（默認 `12000000`）設置媒體引擎的目標碼率。
- 構建裏沒有 `Vulkan_VTStart`（舊 dylib）或機器沒有硬件編碼器時，**自動回退**到管道，不會報錯。
- 回歸檢查：`python scripts/bench/mac_vt_verify.py`（frozen hold 240 幀、present/no-present 的 framemd5 一致、pipe 逐字節一致）。

### 運行開關（診斷 / 靜幀層 / 編譯提示）

這幾個開關不進函數簽名，直接設環境變數，設成非空即生效：

| 環境變數 | 默認 | 作用 |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | 未設置 | 非空：每次 `play` 結束打印一行統計（見下） |
| `RTM_NO_STATIC_LAYER` | 未設置（靜幀層開着） | 非空：關掉靜幀層，逐幀全繪 |
| `RTM_NO_PRESENT` | 隱藏錄製 + macOS 時自動開 | `1` / `0` 強制開或關（X11、Windows 默認不強開） |
| `RTM_WAIT_POPUP` | `1` | `0`：關掉公式編譯的等待提示窗 |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | 提示窗出現前等多久（秒） |
| `RTM_WAIT_ICON` | 內置 `wait.ico` | 自定義提示窗圖標 |
| `RTM_LANG` | 跟隨系統 | 提示窗語言：`zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`：每次 `play` 一行

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| 字段 | 含義 |
| --- | --- |
| `240f` / `1.79s` | 這段 `play` 的幀數與牆鐘時間 |
| `static=on` / `off` | 靜幀層有沒有在這段生效 |
| `mesh=0v` | 這段裏最大的一次三維網格批的頂點數 |
| `tex_uploads` | 這段新上傳的紋理張數 |
| `post=off` | 輝光 / 色調映射（`set_post`）是否開着 |

定位「哪一段慢」用它最直接：渲染慢看 `static`，貼圖換得勤看 `tex_uploads`，三維場景看 `mesh`。

#### 靜幀層（默認開，`RTM_NO_STATIC_LAYER` 關）

離線隱藏錄製（`fast_record_scene`，默認 `hidden=True`）裏，只要這段 `play` 能證明某部分**不會變**（沒有 updater、沒有三維網格、沒有自定義相機 / 相機圖像），RTM 就把它烘焙成一張圖，後面每幀只重畫會動的 mobject。`RTM_DIAGNOSTICS` 裏的 `static=on` 表示它在工作。

**烘焙的永遠是「第一個會動的根之前」那段**：靜幀層是當作背景一次畫上去的，所以排在會動物體後面的靜態物體（比如蓋在動畫上的標題板）不會進烘焙，仍然按原順序後畫——這和 ManimCE 的 `static_mobjects` 後綴規則一致。`static=off` 也可能只是因為沒有這樣一段靜態前綴。

本機 static 基準（1200 個方塊 + 8 個標籤 + 一個旋轉方塊，240 幀）：**15 ms/幀**，用 `RTM_NO_STATIC_LAYER=1` 關掉後 **70 ms/幀**。

> 開與關**不是逐字節相同**：用無損編碼（`encoder="ffv1"`）逐幀比，本機這個場景約 **0.15%** 的像素不同（最多的差 20 級左右），全部落在「會動物體的抗鋸齒邊壓在靜態物的抗鋸齒邊上」的位置——靜幀層是先把靜態內容解析（resolve）成一張圖再合成，這兩層 AA 的先後順序沒法復現。ManimCE 的 `static_image` 也是同樣的做法，所以這不是 RTM 獨有的偏差。`mp4` 的 md5 會因為編碼器把這點殘差傳下去而整體不同，別拿它當渲染差異的度量。要嚴格復現某個已有文件時，用 `RTM_NO_STATIC_LAYER=1` 重錄。

### `MLWindow(w, h, hidden, device)`（窗口與畫幅）

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | 輸出寬度（像素）。任意偶數 320–7680 都接受；奇數、<320、>7680、面積 >33.2 Mpx 拋 `OutputFormatError` |
| `h` | `int \| None` | `None` → 1080 | 輸出高度，同上；`w*h` 決定 `config.frame_width = frame_height * w / h` |
| `fps` | `int \| None` | `None` → 60 | 輸出幀率，整數 1–240（關鍵字參數） |
| `hidden` | `bool \| None` | `None` → 跟隨類屬性 `_hidden_default` | **能填** `True`（構建為隱藏窗口）/ `False` / `None`（跟隨默認）。一般不直接傳：`fast_record_scene(hidden=...)` 已經替你設好 |
| `device` | `int \| str \| None` | `None` → 自動 | 用哪張顯卡，見下面的「選擇顯卡」 |

#### 選擇顯卡（`device` / `RTM_VULKAN_DEVICE`）

默認**優先獨顯**：混合顯卡機器上不會再默默拿枚舉到的第一張（通常是核顯）。窗口初始化時會打印實際用的卡：

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| 寫法 | 含義 |
| --- | --- |
| 不傳 / `None` / `"auto"` | 優先 `discrete`，沒有就選顯存最大的設備 |
| `0`、`1` … | `vkEnumeratePhysicalDevices` 的序號 |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | 該類型裏顯存最大的設備 |
| `"5080"`、`"nvidia"`、`"radeon"` | 設備名的**不分大小寫子串** |

`MLWindow`、`fast_record_scene`、`record_scene`、`FrameServer` 都接受 `device=`，也可以直接設環境變數 `RTM_VULKAN_DEVICE`。**匹配不到會列出所有設備並報錯**，不會悄悄換一張卡：

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   #按名字
MLWindow(1920, 1080, device=0)                          #按序號
record_scene(MyScene, "live.mp4", device="discrete")    #按類型
```

**輸出規格**：默認 `1920×1080@60`（`SUPPORTED_WIDTH/HEIGHT/FPS` 只是默認值，不是上限）。請求的尺寸/幀率會照做，校驗集中在 `real_time_manim/output_format.py`：偶數邊長 320–7680 px、面積 ≤ 33.2 Mpx、整數幀率 1–240；矩陣外的合法組合打印一行提示，離譜值拋 `OutputFormatError` 並點名規則。非 16:9 時 `config.frame_width` 跟隨像素寬高比（`8 * w / h`），所以 `to_edge`/`to_corner` 落點和 ManimCE 一致。

窗口建好後 `win.scene = self` 把 manim 場景綁上去，`win.play(...)` 驅動播放，`win.close()` 收尾（**經錄製助手包裝**時順帶結束編碼：`record._AutoRecord` 會在真正的 `MLWindow.close()` 之前先跑 `_finish_fast_record()` / `stop_record()`，見本頁 `enable_fast_record` 小節）。

#### 樣例：`w` / `h` / `hidden`（一組強相關參數）

兩段各請求一個尺寸（960×540 / 1080×1080），輸出就是這兩個尺寸——窗口不再參與決定輸出大小，顯隱只影響桌面彈不彈窗。1:1 那段同時演示了新的寬高比規則：`frame_width` 變成 8，居中和 `to_edge(UP)` 的位置與 ManimCE 一致。

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   #窗口參數：尺寸 + 是否隱藏
    W, H = 960, 540   #窗口尺寸：請求多少就出多少（偶數邊長，320–7680）

    def construct(self):
        win = MLWindow(self.W, self.H)   #創建一個 RTM 窗口：“w” / “h” 就是這兩個參數
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   #上屏顯示這組窗口參數
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   #藍色方塊
        self.add(label)   #把標籤放進場景
        win.play(Create(sq), run_time=0.8)   #畫出方塊
        win.play(sq.animate.scale(1.2), run_time=0.6)   #方塊放大
        win.play(Wait(0.5))   #進行 0.5s 的等待
        win.close()   #關閉 RTM 窗口


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   #換成 1:1：畫面寬度隨像素寬高比變成 8（frame_width = 8 * w / h）
    W, H = 1080, 1080   #正方形輸出：to_edge(UP) / 居中 依然和 ManimCE 一致


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   #hidden=True：窗口從不彈出（屏幕放不下的尺寸一律用它）
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   #1:1 輸出：居中元素的位置由 frame_width 決定
```

這段代碼在做什麼：`MLWindowDemo` 請求 `MLWindow(1920, 1080)`、`MLWindowBig` 請求 `MLWindow(1080, 1080)`；兩段都 `hidden=True`（離線滿速、不彈窗），標籤把請求的尺寸寫在畫面上。

960×540（16:9）：

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-mlwindow-540.mp4" controls width="560"></video>

1080×1080（1:1，`frame_width` = 8）：

<video src="../../../zh_CN/01-场景与相机/配置/assets/RTM output/05-RTM的录制与窗口参数-mlwindow-1080.mp4" controls width="560"></video>

> 提醒：
>
> - 可見窗口（`hidden=False`）的尺寸由窗口管理器決定：屏幕裝不下的尺寸會被它改寫，錄製會按真實 drawable 尺寸縮放回請求大小；要精確的大尺寸就用 `hidden=True`。
> - `hidden=False` 時窗口會搶焦點，錄完自動關。

### `MLWindow.set_post(...)`（輝光 / 色調映射）

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

打開這個窗口的原生後處理。參數都是可選的，沒傳的沿用當前值。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` 跳過拷貝和所有後處理 pass，畫面與不開後處理完全一致 |
| `bloom` | `float` | `0.6` | 疊加的模糊高光強度（`0` 關閉輝光） |
| `threshold` | `float` | `0.82` | 亮度閾值，高於它才進入亮部提取 |
| `knee` | `float` | `0.12` | 閾值附近的軟過渡寬度 |
| `exposure` | `float` | `1.0` | 色調曲線前的曝光倍數 |
| `radius` | `float` | `1.6` | 半分辨率下的模糊半徑（texel） |
| `tonemap` | `str` | `"none"` | `"none"`、`"aces"` 或 `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

説明：

- 後處理在場景 resolve 之後、截屏/呈現之前執行，所以 `win.screenshot(...)`、`fast_record_scene` 和 `record_scene` 都會帶上效果。
- `set_post(bloom=0, tonemap="none")` 與不開後處理逐像素一致。
- `tonemap="aces"` 是真正的調色（白色 255 變成約 204，中間調被提亮）。本身已經很亮的畫面建議配合 `exposure` 調整；`"none"` 只加輝光、不動原圖。
- 成本是一次全分辨率拷貝加幾個 1/4 分辨率 pass；1080p 實測落在幀時間噪聲內。
- 不想改代碼：`RTM_POST=1`（或 `RTM_POST=aces`）對所有窗口啓用；`RTM_POST_BLOOM`、`RTM_POST_THRESHOLD`、`RTM_POST_KNEE`、`RTM_POST_EXPOSURE`、`RTM_POST_RADIUS`、`RTM_POST_TONEMAP` 可覆蓋各項數值。

### `MLWindow.enable_fast_record(...)`（錄製的底層入口）

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `path` | `str` | —（必填） | MP4 輸出路徑（管道模式），或 `segment` 模式下的 BMP 幀目錄 |
| `fps` | `int \| None` | `None` → 60 | 幀率；整數 1–240，矩陣外打印一行提示 |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → BMP 目錄模式 |
| `hidden` | `bool` | `True` | 隱藏窗口（win32 下 `ShowWindow(SW_HIDE)`） |
| `count_only` | `bool` | `False` | 只數幀：不採集、不做 GPU 渲染 |

`fast_record_scene` 內部就是創建 `MLWindow` 後調它；**編碼收尾由 `fast_record_scene` / `record_scene` 安裝的 `record._AutoRecord` 包裝的 `close` 先調 `_finish_fast_record()`（或 `stop_record()`），再執行真正的 `MLWindow.close()`**（`record.py:181-186`、`window/recording.py:217-221`）。

日常用 `fast_record_scene` 即可，需要直接控制窗口時才用這一層。實時錄像對應的底層是 `win.start_record(path, fps=60)` … `win.stop_record()`（`record_scene` 用的就是這對）。

本小節不出片：它的每個參數都和 `fast_record_scene` 同名同義，畫面效果見上面的對應樣例。

> 提醒：直接用這一層要自己負責收尾——`MLWindow.close()` 本身**不做錄製編碼收尾**，**直接手調 `enable_fast_record(...)` + `win.close()` 不會收尾**，必須調用內部收尾方法 `win._finish_fast_record()`（內部 API，普通場景不需要）；忘調它（走 `fast_record_scene` 時即忘調 `win.close()`）ffmpeg 管道就不關，視頻不完整/不存在。
>
> 另外 `segment` 模式寫出的 BMP 文件名是 `frame_000000.bmp` 起步，自己按需排序。

**總結**：出片三件事——場景傳給 `fast_record_scene`（或要可見窗口就 `record_scene`），文件給 `out_path`，格式（寬、高、幀率）由 `MLWindow(w, h, fps=...)` 或錄製函數的 `width=/height=/fps=` 決定；其餘 `config`/命令行的習慣一律改掉。

背景色是唯一接線的 config 鍵，見 [01-畫質與輸出](01-畫質與輸出.md)。

出片情況：`scene_forms` 342 幀 / 5.70s、`out_path` 114 幀 / 1.90s、`fps-30` 57 幀 / 1.90s（30 fps）、`fps-60` 114 幀 / 1.90s、`mlwindow-540` 與 `mlwindow-1080` 各 114 幀 / 1.90s；`record_scene` 130 幀 / 2.17s。兩段 fps 的畫面逐幀對齊，只有幀數不同——這正是幀率被真正採納的證據。

---

相關：[01-畫質與輸出](01-畫質與輸出.md) ｜ [03-路徑與窗口](03-路徑與窗口.md) ｜ [04-ManimCE 命令行速查](04-ManimCE命令行速查.md)
