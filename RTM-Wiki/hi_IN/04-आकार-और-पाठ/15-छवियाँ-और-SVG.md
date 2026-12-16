# छवियाँ और SVG

बिटमैप फ़ोटो और SVG वेक्टर फ़ाइलों को दृश्य में रखने के लिए एंट्री क्लासेस। प्रत्येक क्लास के लिए एक उदाहरण, और प्रत्येक उदाहरण उस क्लास के प्रत्येक **भरने योग्य पैरामीटर** को एक बार बदलता है (`ImageMobjectFromCamera` और `VMobjectFromSVGPath` पहले "अलग से फ़िल्माए नहीं गए" थे और अब जोड़ दिए गए हैं)।

> **तीन आसान जाल (सभी उदाहरणों में सत्यापित, दोनों इंजनों पर समान)**
> 1. क्लास का नाम **`ImageMobject`** है (छोटा `m`), पुराने डॉक्स का `ImageMObject` नहीं; `real_time_manim` टॉप लेवल पर `ImageMobject`, `ImageMobjectFromCamera`, `SVGMobject`, `VMobjectFromSVGPath` और `Camera` एक्सपोर्ट करता है; `AbstractImageMobject` **टॉप लेवल पर नहीं** है और इसे `manim.mobject.types.image_mobject` से इम्पोर्ट करना पड़ता है (आम तौर पर आप इसे सीधे कंस्ट्रक्ट नहीं करते)।
> 2. `SVGMobject(..., svg_default={...})` **पूरी** डिफ़ॉल्ट स्टाइल टेबल है: हर की मौजूद होनी चाहिए (`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`), और एक की कमी `KeyError: 'color'` देती है।
> 3. `VMobjectFromSVGPath(path_obj, ...)` को **पहले से पार्स किया गया `svgelements.Path`** चाहिए (`se.Path("M 0 0 L 2 0 L 2 2 Z")`); सीधे `d` स्ट्रिंग पास करने पर `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` आता है — पेज की पुरानी टेबल में लिखा `str` गलत है।

## पैरामीटर

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | आवश्यक | छवि पथ (png/jpg…) या पिक्सेल सरणी; उदाहरण `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` का उपयोग करता है |
| `scale_to_resolution` | `int` | `1080` | वह लक्ष्य रिज़ॉल्यूशन ऊँचाई जिस पर छवि को स्केल किया जाता है; इसे `120` पर सेट करें और `NEAREST` के साथ यह स्पष्ट रूप से पिक्सेलेट हो जाती है |
| `invert` | `bool` | `False` | रंग उलटना (स्कैन/गहरे बैकग्राउंड वाली छवियों के लिए सामान्य) |
| `image_mode` | `str` | `'RGBA'` | पिक्सेल मोड (`'RGBA'` अल्फा चैनल के साथ, `'RGB'` बिना) |

मेथड्स: `set_opacity(alpha)`, `get_pixel_array()` (एक `(H, W, 4)` `uint8` सरणी लौटाता है), `set_resampling_algorithm(algorithm)`.

#### उदाहरण: डिफ़ॉल्ट / कम रिज़ॉल्यूशन + NEAREST / `invert` / `set_opacity` + `image_mode` / पिक्सेल सरणी पढ़ना

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें
        photo = os.path.join(ASSETS, "demo_photo.png")   # "filename_or_array" पैरामीटर: छवि पथ

        # —— डिफ़ॉल्ट: scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution घटाया गया + NEAREST रीसैंपलिंग: पिक्सेलेशन ——
        b = ImageMobject(photo, scale_to_resolution=120)   # "scale_to_resolution" पैरामीटर
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # "set_resampling_algorithm" मेथड
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True: रंग उलटें ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode: दूसरी छवि पर अर्ध-पारदर्शी रूप से ओवरले करें ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # "set_opacity(alpha)" मेथड
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array: पिक्सेल सरणी का आकार रीडिंग के रूप में प्रिंट करें ——
        arr = d.get_pixel_array()   # "get_pixel_array()" मेथड
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: ImageMobjectFromCamera —— कैमरा चित्र को छवि के रूप में उपयोग करना
```

यह कोड क्या करता है: वही फ़ाइल पाँच बार रेंडर की गई है।

- पहला डिफ़ॉल्ट (`scale_to_resolution=1080`) का उपयोग करता है।
- दूसरा रिज़ॉल्यूशन को घटाकर 120 करता है और रीसैंपलिंग एल्गोरिद्म को `NEAREST` पर स्विच करता है, जो बड़ा करने पर मोज़ेक टाइल्स जैसा दिखता है।
- तीसरा `invert=True` है, जो सभी रंगों को उलट देता है।
- चौथा `image_mode='RGB'` के साथ `set_opacity(0.5)` है, जिसे उसी छवि की दूसरी प्रति पर अर्ध-पारदर्शी रूप से ओवरले किया गया है, ताकि नीचे वाली छवि झलकती दिखे।
- अंत में `get_pixel_array()` का shape और dtype रीडिंग के रूप में प्रिंट किए जाते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> नोट: `scale_to_resolution` तय करता है "लोड के समय पिक्सेल कितने कम किए जाएँ", जबकि स्क्रीन पर छवि कितनी बड़ी दिखेगी यह `.scale()`/`.set(height=…)` तय करता है; मोज़ेक तभी दिखता है जब दोनों छोटे हों, इसलिए उदाहरण जानबूझकर दोनों दिशाओं को घटाता है।

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `camera` | `Camera` | आवश्यक | स्रोत कैमरा; दृश्य में यह `self.camera` होता है, और कोई सामग्री होने से पहले आपको पहले `capture_mobject(...)` करके चित्र को `pixel_array` में कैप्चर करना होगा |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | बाहरी फ़्रेम की डिफ़ॉल्ट स्टाइल; उदाहरण एक मोटा पीला फ़्रेम देता है `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` |

मेथड्स: `add_display_frame(**kwargs)` (बाद में बाहरी फ़्रेम जोड़ें/बदलें; kwargs `default_display_frame_config` को ओवरराइड करते हैं), `get_pixel_array()`.

#### उदाहरण: `capture_mobject` + कंस्ट्रक्टर का फ़्रेम + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— पहले दृश्य में कुछ ऑब्जेक्ट्स रखें, फिर कैमरा से उन्हें "फ़ोटो" करें ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # इन तीन ऑब्जेक्ट्स को कैमरा के पिक्सेल सरणी में ड्रॉ करें

        # —— default_display_frame_config: कंस्ट्रक्शन के समय फ़्रेम स्टाइल निर्दिष्ट करें ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # "camera / default_display_frame_config" पैरामीटर
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # फ़्रेम एक मोटा पीला है

        # —— add_display_frame: बाद में फ़्रेम जोड़ें (स्टाइल ओवरराइड कर सकते हैं) ——
        img2 = ImageMobjectFromCamera(self.camera)   # "camera" पैरामीटर
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # "add_display_frame(**kwargs)" मेथड
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: AbstractImageMobject —— पिक्सेल सरणी के तीन मेथड्स ===
```

यह कोड क्या करता है: यह पहले दृश्य में तीन ऑब्जेक्ट्स रखता है (एक वर्ग, एक त्रिभुज, एक बिंदु) और उन्हें कैमरे में "फ़ोटो" करने के लिए `self.camera.capture_mobject(...)` का उपयोग करता है। फिर वही कैमरा चित्र दो छवि ऑब्जेक्ट्स में बनाया जाता है — बाएँ वाले को कंस्ट्रक्शन के समय मोटा पीला फ़्रेम दिया जाता है (`default_display_frame_config`), और दायाँ वाला डिफ़ॉल्ट फ़्रेम का उपयोग करता है और फिर `add_display_frame(stroke_color=TEAL, buff=0.1)` उसे बाद में टील फ़्रेम में बदल देता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> नोट: यह उस **क्षण** पर कैमरे का `pixel_array` लेता है, इसलिए क्रम है "ऑब्जेक्ट्स रखें → `capture_mobject` → फिर छवि ऑब्जेक्ट कंस्ट्रक्ट करें"; बाद में दृश्य बदलने से इस चित्र में वापस नहीं लिखा जाता (यह एक स्थिर स्नैपशॉट है)।

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | आवश्यक | लक्ष्य रिज़ॉल्यूशन ऊँचाई (कंक्रीट क्लास `ImageMobject` आपके लिए `1080` भर देती है) |
| `pixel_array_dtype` | `str` | `'uint8'` | पिक्सेल सरणी प्रकार; उदाहरण `"uint8"` लिखता है और इसे रीडिंग के रूप में प्रिंट करता है |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | स्केल करते समय उपयोग होने वाला रीसैंपलिंग एल्गोरिद्म; उदाहरण `Image.Resampling.BICUBIC` की तुलना `NEAREST` से करता है |

**इसे सीधे कंस्ट्रक्ट न करें** (यह एक अमूर्त बेस क्लास है और टॉप लेवल पर भी एक्सपोर्ट नहीं की जाती): जब आपको पिक्सेल सरणी और रीसैंपलिंग की परवाह हो, तो इसके मेथड्स का उपयोग करें — `get_pixel_array()`, `set_resampling_algorithm(...)`, `set_color(...)`.

#### उदाहरण: `NEAREST` + `set_color` + एक `BICUBIC` तुलना

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— अमूर्त बेस क्लास सीधे कंस्ट्रक्ट नहीं की जाती: एक कंक्रीट इंस्टेंस लें और उसके मेथड्स का उपयोग करें ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # "scale_to_resolution / pixel_array_dtype" पैरामीटर
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # "set_resampling_algorithm" मेथड
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # "get_pixel_array()" मेथड
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color: पूरी छवि पर रंग चढ़ाएँ ——
        img.set_color(RED)   # "set_color(color)" मेथड
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— वही छवि एक अलग रीसैंपलिंग एल्गोरिद्म (BICUBIC) के साथ: किनारे अधिक चिकने ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # "resampling_algorithm" पैरामीटर
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: SVGMobject —— वेक्टर फ़ाइलें ===============================
```

यह कोड क्या करता है: यह बेस-क्लास इंटरफ़ेस प्रदर्शित करने के लिए एक `ImageMobject` इंस्टेंस का उपयोग करता है।

- पहले `scale_to_resolution=200` और `pixel_array_dtype="uint8"` दिए जाते हैं, `NEAREST` रीसैंपलिंग के साथ, और `get_pixel_array()` का dtype/shape एक बार पढ़कर नीचे प्रिंट किया जाता है।
- फिर `set_color(RED)` पूरी छवि पर रंग चढ़ा देता है।
- दाईं ओर वही छवि रखी जाती है लेकिन `resampling_algorithm=BICUBIC` के साथ, और इसके किनारे बाएँ वाले से अधिक चिकने होते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> नोट: `set_color()` पूरी छवि पर "रंग की एक परत" चढ़ाता है (एक मल्टीप्लाई), पैलेट प्रतिस्थापन नहीं; फ़ेड इन/आउट के लिए, `set_opacity()` अधिक स्वाभाविक है।

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | SVG फ़ाइल पथ (उदाहरण `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg` का उपयोग करता है) |
| `should_center` | `bool` | `True` | क्या आकृति को मूल बिंदु पर ले जाकर केंद्रित करना है; `False` फ़ाइल में निर्देशांक मूल को बनाए रखता है |
| `height` | `float \| None` | `2` | लोड के बाद ऊँचाई (उदाहरण `1.1`, `1.5` का उपयोग करता है) |
| `width` | `float \| None` | `None` | चौड़ाई से स्केल करें (`height` और `width` में से एक चुनें; उदाहरण `2.2` का उपयोग करता है) |
| `color` | `ManimColor \| None` | `None` | सबके लिए एक ही रंग (fill और stroke दोनों बदलते हैं); उदाहरण `WHITE` का उपयोग करता है |
| `opacity` | `float \| None` | `None` | समग्र ओपेसिटी; उदाहरण `0.6` का उपयोग करता है |
| `fill_color` | `ManimColor \| None` | `None` | fill रंग; उदाहरण `TEAL` का उपयोग करता है |
| `fill_opacity` | `float \| None` | `None` | fill ओपेसिटी; उदाहरण `0.8` का उपयोग करता है |
| `stroke_color` | `ManimColor \| None` | `None` | stroke रंग; उदाहरण `ORANGE` का उपयोग करता है |
| `stroke_opacity` | `float \| None` | `None` | stroke ओपेसिटी; उदाहरण `1.0` का उपयोग करता है |
| `stroke_width` | `float \| None` | `None` | stroke चौड़ाई; उदाहरण `8` का उपयोग करता है |
| `svg_default` | `dict \| None` | `None` | **पूरी** डिफ़ॉल्ट स्टाइल टेबल (हर की मौजूद होनी चाहिए, अन्यथा `KeyError: 'color'`); आम तौर पर ऊपर के `fill_*`/`stroke_*` पैरामीटर आसान हैं |
| `path_string_config` | `dict \| None` | `None` | प्रत्येक पाथ की पार्सिंग को पास किया गया config (जैसे `{"long_lines": True}`) |
| `use_svg_cache` | `bool` | `True` | एक ही फ़ाइल के लिए पार्स कैश का पुनः उपयोग करें; ड्रॉइंग की तुलना करते समय इसे बंद करें |

एक `SVGMobject` लौटाता है (इसके सबऑब्जेक्ट्स अलग-अलग पाथ होते हैं, जिनमें से प्रत्येक को रंगा/एनिमेट किया जा सकता है); `Text` स्वयं इसकी सबक्लास है।

#### उदाहरण: डिफ़ॉल्ट / `height` + `color` / `width` / `should_center` / fill-and-stroke सेट / `svg_default` / पाथ-दर-पाथ रंगना

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # "file_name" पैरामीटर

        # —— डिफ़ॉल्ट: height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color: बस ऊँचाई बदलें और रंग एकीकृत करें ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # "height / color" पैरामीटर
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width: चौड़ाई से स्केल करें (height और width में से एक चुनें) ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # "width" पैरामीटर
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False: अब केंद्रित नहीं (मूल बिंदु फ़ाइल के मूल पर रहता है) ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # "should_center" पैरामीटर
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— fill/stroke सेट + opacity ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # "opacity / fill_* / stroke_* / use_svg_cache" पैरामीटर
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config: फ़ाइल के अंदर डिफ़ॉल्ट स्टाइल्स को ओवरराइड करें ——
        # svg_default **पूरी** डिफ़ॉल्ट स्टाइल टेबल है (हर की मौजूद होनी चाहिए; एक भी कम हुई तो KeyError)
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # "svg_default / path_string_config" पैरामीटर
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— सबऑब्जेक्ट्स अलग-अलग पाथ हैं: आप उन्हें एक-एक करके रंग सकते हैं ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # पहला पाथ (स्टार)
        i7[1].set_color(GREEN)   # दूसरा पाथ (वृत्त)
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: VMobjectFromSVGPath —— पाथ डेटा हाथ में =================
```

यह कोड क्या करता है: एक ही आइकन के सात टेक।

- डिफ़ॉल्ट: ऊँचाई 2, केंद्रित।
- `height=1.1` के साथ `color=WHITE`।
- `width=2.2`।
- `should_center=False`: आप देख सकते हैं कि इसे मूल बिंदु पर वापस नहीं ले जाया गया।
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` साथ में दिए गए, `use_svg_cache=False` के साथ।
- `svg_default` को पूरी स्टाइल टेबल दी गई (लाल fill, पीला stroke), `path_string_config` के साथ।
- अंत में `i7[0]` (स्टार) और `i7[1]` (वृत्त) को बैंगनी और हरे रंग में रंगा गया, जो साबित करता है कि सबऑब्जेक्ट्स अलग-अलग पाथ हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> नोट: `color` fill और stroke दोनों को ओवरराइड करता है, इसलिए यदि आप fill और stroke को अलग-अलग रंगों में चाहते हैं, तो `color` का उपयोग न करें, `fill_color` + `stroke_color` का उपयोग करें; एक बार `svg_default` दिए जाने पर यह डिफ़ॉल्ट स्टाइल्स के पूरे सेट को **बदल देता है** (यह मर्ज नहीं होता), इसीलिए उदाहरण सभी सात कीज़ लिखता है।

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | आवश्यक | **पहले से पार्स किया गया** पाथ ऑब्जेक्ट: `se.Path("M 0 0 L 2 0 L 2 2 Z")`; `str` पास करने पर `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` आता है |
| `long_lines` | `bool` | `False` | लंबे सीधे सेगमेंट कैसे विभाजित होते हैं (उदाहरण `True` की तुलना करता है) |
| `should_subdivide_sharp_curves` | `bool` | `False` | तेज़ कोनों पर उपविभाजित करें (उदाहरण `True` का उपयोग करता है) |
| `should_remove_null_curves` | `bool` | `False` | शून्य-लंबाई वाले सेगमेंट हटाएँ (उदाहरण `True` का उपयोग करता है; पाथ में जानबूझकर दो डुप्लिकेट बिंदु डाले गए हैं) |

`Text` / `MathTex` का प्रत्येक ग्लिफ़ लीफ इसी तरह का ऑब्जेक्ट होता है (इसलिए यह वास्तव में शुरू से ही नियमित रूप से रेंडर हो रहा है); आपको स्वयं एक कंस्ट्रक्ट करने की आवश्यकता केवल तब होती है जब "आपके पास केवल `d` डेटा हो और कोई SVG फ़ाइल न हो"।

#### उदाहरण: एक त्रिभुज / `long_lines` / तीन स्विच / SVG फ़ाइल से कॉपी किया गया `d`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— path_obj पहले से पार्स किया गया svgelements.Path होना चाहिए (सीधे स्ट्रिंग पास करने पर त्रुटि आती है) ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # "path_obj" पैरामीटर
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines: लंबे सीधे सेगमेंट कैसे विभाजित होते हैं ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # "long_lines" पैरामीटर
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves: तेज़ कोनों पर उपविभाजित करें ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # "should_subdivide_sharp_curves" पैरामीटर
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves: शून्य-लंबाई वाले सेगमेंट हटाएँ ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # "should_remove_null_curves" पैरामीटर
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— SVG फ़ाइल से कॉपी किया गया d उसी तरह उपयोग किया जा सकता है ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चार `d` स्ट्रिंग्स `se.Path(...)` को पार्स करने के लिए दी जाती हैं, फिर `VMobjectFromSVGPath` को दी जाती हैं।

- त्रिभुज: सबसे बुनियादी उपयोग।
- एक वक्र वाला पाथ: `long_lines=True` के साथ।
- वर्ग: `should_subdivide_sharp_curves=True` के साथ।
- डुप्लिकेट बिंदुओं वाला पाथ: `should_remove_null_curves=True` के साथ।

अंत में स्टार का `d` `demo_icon.svg` से कॉपी किया जाता है और उसी तरह ड्रॉ किया जाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> नोट: तीन स्विच `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` पर टिप्पणियाँ कहती हैं "केवल OpenGL रेंडरर के अंतर्गत प्रभावी" — गैर-OpenGL पाथ पर इन्हें पास करने से **कोई त्रुटि नहीं** आती, आकृति बस नहीं बदलती, और उदाहरण आसान तुलना के लिए उन सभी को ड्रॉ करता है।

---

इन्हें भी देखें: [Text](08-टेक्स्ट.md) · [ब्रेसेस](16-Brace-एनोटेशन.md) · [कंटेनर और ग्रुपिंग](06-कंटेनर-VGroup-और-समूहीकरण.md)
