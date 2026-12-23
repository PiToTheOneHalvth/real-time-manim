# Camera（Cairo 基類相機）

所有場景背後默默幹活的基類相機：RTM 會按窗口把它建好，你幾乎不用手動構造。日常真正能用上的只有三樣：背景色、`is_in_frame` 判定、`use_z_index` 繪製順序。

其餘構造參數，以及「讀像素 / 手動抓幀」那半邊 API，都屬 Cairo 像素管線——RTM 走 Vulkan 渲染，沒有接線（下文標）。

## 參數

### class Camera（構造參數）

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | 背景圖路徑； **未接線**：背景圖屬 Cairo 像素合成，RTM 的向量渲染不認它 |
| `frame_center` | `Point3D` | `ORIGIN` | 畫面中心；**不建議改**：CE 會按它挪畫面，RTM 畫面固定居中不動（只改變 `is_in_frame` 的判定中心），兩引擎不一致 |
| `image_mode` | `str` | `"RGBA"` | 像素模式； **未接線**（像素數組專用，RTM 沒有 `pixel_array`） |
| `n_channels` | `int` | `4` | 像素通道數； **未接線**，同上 |
| `pixel_array_dtype` | `str` | `"uint8"` | 像素數組 dtype； **未接線**，同上 |
| `cairo_line_width_multiple` | `float` | `0.01` | Cairo 線寬倍數； **未接線**：RTM 自己光柵化描邊，不用這個係數 |
| `use_z_index` | `bool` | `True` | 是否按 `z_index` 排序繪製；**能填** `True`/`False`，兩引擎都生效（運行期改屬性同樣生效，見樣例 3） |
| `background` | `PixelArray \| None` | `None` | 初始背景像素數組； **未接線**，像素數組專用 |
| `pixel_height` | `int \| None` | `None` → 取 `config` | Cairo 相機記錄的像素高度；**不決定 RTM 輸出**：輸出尺寸由 `MLWindow(w, h)` / 錄製器 `width=`/`height=` 決定（默認 1080），改這裏不改變畫面 |
| `pixel_width` | `int \| None` | `None` → 取 `config` | Cairo 相機記錄的像素寬度；同上，輸出寬度由 `MLWindow(w, h)` 決定（默認 1920） |
| `frame_height` | `float \| None` | `None` → 取 `config` | 邏輯畫幅高（默認 8.0）；**不建議改**：座標換算按 `config` 畫幅走，構造參數本身也遞不進相機 |
| `frame_width` | `float \| None` | `None` → 取 `config` | 邏輯畫幅寬（默認 14.222，隨 `MLWindow` 的像素寬高比更新）；同上 |
| `frame_rate` | `float \| None` | `None` → 取 `config` | Cairo 相機記錄的幀率；**不決定 RTM 輸出**：幀率由 `MLWindow(..., fps=)` / 錄製器 `fps=` 決定（默認 60） |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | 背景色；能填任意顏色，但構造參數傳不進來（見下），用 property 更直接（樣例 1） |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | 背景不透明度 0~1；能讀能寫但出片無變化（樣例 1） |
| `**kwargs` | `Any` | — | 額外關鍵字參數（簽名中列出） |

**返回**：無（構造實例）。所有為 `None` 的參數會自動取 `config` 的同名值。

為什麼這節不出視頻：`Scene` 只保存 `camera_class` 這個**類**，渲染器建相機用的是 `camera_class()` 無參調用——構造參數根本遞不進去（想遞只能用 `functools.partial(Camera, ...)` 或子類覆蓋默認值）。

而這批參數又沒有一個值得費這個勁：

- 像素管線參數，RTM 壓根不走；
- 背景相關的兩個，直接改 property（樣例 1）；
- `use_z_index`，運行期改屬性一樣生效（樣例 3）。

### Camera.background_color / Camera.background_opacity（property）

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | 賦值立即重建背景；**能填**任意顏色字符串或常量（`"#1E3A5F"`、`BLUE`…） |
| `alpha` | `float` | — | 0~1；**能讀能寫，但出片畫面不變**——視頻只存 RGB，沒有透明通道 |

**返回**：getter 返回 `ManimColor` / `float`；setter 無返回，賦值立即生效（不用等下一幀動畫）。

#### 樣例：background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   #一個藍色方塊當參照物
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   #頂部説明
        self.add(sq, cap)   #把方塊和説明放進場景
        win.play(FadeIn(sq), run_time=1.0)   #方塊淡入：此刻還是默認的黑背景
        win.play(Wait(0.9))   #停 0.9s
        self.camera.background_color = "#1E3A5F"   #改背景色：賦值立即生效
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   #説明文字換成背景色
        win.play(Wait(1.5))   #停 1.5s 看清深藍背景
        self.camera.background_opacity = 0.6   #改背景不透明度：可讀可寫
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   #讀回透明度：出片是不透明的 MP4
        self.add(info)   #把讀數放進場景
        win.play(Wait(1.6))   #停 1.6s：畫面不會變淡
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：先放一個藍色方塊，此刻背景還是 manim 默認的黑。

接着一行 `self.camera.background_color = "#1E3A5F"` 把背景換成深藍——不用播放任何動畫，賦值那一瞬間畫面就變了，視頻裏能清楚看到背景跳色。

然後寫入 `background_opacity = 0.6` 並把當前值打到屏幕上：這個值讀得出來也寫得進去，但出片是不透明的 MP4（只有 RGB），所以後半段畫面紋絲不動。

<video src="../../../zh_CN/01-场景与相机/相机/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> 提醒：
>
> - 背景色隨時可改、隨時生效，做「換色轉場」不用額外動畫。
> - `background_opacity` 只是記錄在相機上的一個數，導出視頻時會被丟掉——想做半透明效果，請給 mobject 本身設 `fill_opacity`，別指望背景變淡。
> - `MLWindow(w, h)` 請求多大就出多大；合法但未測試的組合只打印一行提示，越界尺寸拋 `OutputFormatError`。

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | 待判斷對象；**能填**任意 mobject（不算子對象的單獨成員） |

**返回**：`bool`。按取景框邊界做純數學判定：整個對象都在畫面外返回 `False`，**露出一點就算 `True`**（RTM 下取景框按當前畫幅：默認 1920×1080 對應 14.222×8，`MLWindow(w, h)` 改寬高比時 `config.frame_width` 跟着變，中心 ORIGIN；`MovingCamera` 下按它的 `frame` 算）。

#### 樣例：is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   #畫面正中的方塊：在取景框內
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   #遠處的圓：在取景框外
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   #頂部説明
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   #第一組讀數：方塊 True、圓 False
        self.add(near, far, cap, info)   #把四個對象放進場景
        win.play(FadeIn(near), run_time=1.0)   #方塊淡入
        win.play(Wait(1.0))   #停 1.0s
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   #把方塊推出取景框
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   #第二組讀數：方塊變 False
        win.play(Wait(1.6))   #停 1.6s 收工
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：畫面正中放一個方塊、右邊很遠處放一個圓（遠到根本看不見），先讀一組 `is_in_frame` 結果打到屏幕上——方塊 `True`、圓 `False`；然後把方塊平移出畫面，動畫結束後再判一次，讀數翻成 `False`。

整個判定是純幾何計算、不碰渲染，所以任何時刻調用都是瞬間出結果，常用來做「對象出畫就換鏡頭」這類邏輯。

<video src="../../../zh_CN/01-场景与相机/相机/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> 提醒：
>
> - 判定標準是「和取景框有沒有交集」，對象一半在畫面外照樣返回 `True`；圓放在 `RIGHT * 10` 加進場景後完全看不見，這正是 `False` 的效果——出不出畫不用肉眼猜，問它就行。
> - 普通 `Camera` 的取景框按當前畫幅（默認 14.222×8，隨 `MLWindow` 的寬高比更新），`frame_center` 改了判定中心也跟着變（但畫面不動，見上表），拿不準就別動 `frame_center`。

### Camera.use_z_index

**作用**：是否按 `z_index` 排序繪製。屬性可讀寫（`True`/`False`），改完下一幀就生效。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **能填** `True`（按 `z_index` 排序，`z_index` 大的畫在上面）/ `False`（按添加順序繪製，後加的畫在上面） |

**返回**：無（普通屬性賦值）。

#### 樣例：use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   #藍色方塊：先加進場景
        a.z_index = 1   #z 序高：use_z_index=True 時畫在上面
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   #紅色方塊：後加進場景
        b.z_index = 0   #z 序低：只按添加順序繪製時反而在上面
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   #頂部説明
        self.add(a, b, cap)   #先 a 後 b 放進場景
        win.play(Wait(1.7))   #停 1.7s：藍色在上（按 z_index 排序繪製）
        self.camera.use_z_index = False   #關掉 z 序：改成按添加順序繪製
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   #説明文字跟着換
        win.play(Wait(1.7))   #停 1.7s：紅色在上（後加的畫在上面）
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：兩個半透明方塊錯開疊放，藍色先加但 `z_index=1`、紅色後加但 `z_index=0`。

前半段 `use_z_index=True`（默認），按 `z_index` 排序繪製，重疊區是藍色壓着紅色；中途一行 `self.camera.use_z_index = False` 關掉 z 序，立刻改成按添加順序繪製，重疊區翻成紅色壓着藍色。

同一對對象、同一位置，只改這一個布爾值，上下關係整個反過來。

<video src="../../../zh_CN/01-场景与相机/相机/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> 提醒：這是運行期屬性，不需要重新建相機——構造參數傳不進 `Camera`（見本頁開頭），直接 `self.camera.use_z_index = False` 就行。
>
> 另外，兩個對象 `z_index` 相同時，兩種模式的畫面完全一樣（都按添加順序），所以想看出差異，得像樣例這樣給對象設不同的 `z_index`。

### 像素讀取與手動捕獲（capture_mobjects / capture_mobject / get_image / set_background_from_func）

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`：要捕獲的對象 |
| `mobject` | `Mobject` | — | `capture_mobject`：要捕獲的對象 |
| `**kwargs` | `Any` | — | 透傳給 `get_mobjects_to_display`，如 `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`：為 `None` 時取當前幀 |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`：輸入 (x,y) 座標對，輸出 4 元素 RGBA 浮點數組 |

**返回**：`capture_mobjects` / `capture_mobject` / `set_background_from_func` 無返回；`get_image` 返回 `PIL.Image.Image`。

**無視頻**：這四個是 Cairo 像素數組管線的 API——把畫面畫進 `camera.pixel_array` 再讀回來。RTM 走 Vulkan 向量渲染，畫完直接進窗口/編碼器，根本沒有可讀的像素數組，這些調用拿不到當幀圖像。

想要「截一幀」，請用 `fast_record_scene` 出片後用 ffmpeg 抽幀。

**補充區分**：**相機**的 `background_image`（構造參數）在 RTM 下未接線（見本頁開頭參數表）；這裏説的是**給 mobject** 用的 `Mobject.color_using_background_image`——RTM 只取那張圖片的平均色當作該對象的描邊色（`real_time_manim/background_color.py:1-40`），與「截一幀當背景」無關，也不構成截幀手段。

---

相關：[MovingCamera](02-MovingCamera.md)、[ThreeDCamera](03-ThreeDCamera.md)、[MovingCameraScene](../專用場景/01-MovingCameraScene.md)、[Scene 基礎](../場景/01-Scene基礎.md)
