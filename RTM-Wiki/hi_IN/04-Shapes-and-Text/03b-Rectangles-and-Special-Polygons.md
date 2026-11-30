# बहुभुज और तारे (2): आयत और विशेष बहुभुज

[बहुभुज और तारे (1)](03-Polygons-and-Stars.md) से आगे बढ़ते हुए: आयत परिवार, गोल कोने, कट-आउट और उत्तल हल। प्रत्येक उदाहरण फ़ंक्शन के प्रत्येक **भरने योग्य पैरामीटर** को एक बार बदलता है, तुलना के लिए एक ही वीडियो में श्रृंखलाबद्ध।

## पैरामीटर

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | रंग। **स्वीकार करता है** कोई भी रंग (`BLUE`, `"#33AADD"`, (r,g,b)); उदाहरण का पहला आयत इसे बदलता है |
| `height` | `float` | `2.0` | ऊँचाई। **स्वीकार करता है** कोई भी धनात्मक संख्या; उदाहरण का दूसरा आयत `height=1.6` का उपयोग करता है |
| `width` | `float` | `4.0` | चौड़ाई। **स्वीकार करता है** कोई भी धनात्मक संख्या; उदाहरण का दूसरा आयत `width=2.4` का उपयोग करता है |
| `grid_xstep` | `float \| None` | `None` | **बदलें नहीं**: इसे भरने पर आयत के अंदर ग्रिड-रेखा submobjects का एक समूह लटक जाता है (`submobjects` में एक परत जुड़ जाती है, और उसके बाद `set_color` / `MoveToTarget` / `Create` सभी शुद्ध आयत से अलग व्यवहार करते हैं)। "ग्रिड वाला आयत" पाने का अधिक नियंत्रणीय तरीका `VGroup(rectangle, hand-drawn lines)` है; उदाहरण का तीसरा आयत केवल प्रभाव दिखाने के लिए इसे भरता है |
| `grid_ystep` | `float \| None` | `None` | **बदलें नहीं**: ऊपर जैसा ही |
| `mark_paths_closed` | `bool` | `True` | **बदलें नहीं**: पथ-बंद फ़्लैग; इसे बदलने से फ़िल परीक्षण प्रभावित होता है |
| `close_new_points` | `bool` | `True` | **बदलें नहीं**: क्या नए बिंदु स्वतः बंद होते हैं |

#### उदाहरण: रंग बदलना / चौड़ाई और ऊँचाई बदलना / आंतरिक ग्रिड जोड़ना

तीन आयत साथ-साथ: डिफ़ॉल्ट 4×2, स्पष्ट `width` / `height`, और `grid_xstep` / `grid_ystep` के साथ आंतरिक ग्रिड। पैरामीटर मान प्रत्येक कैप्शन पर छपे हैं।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट 4x2 ——
        r1 = Rectangle(color=BLUE)   # color पैरामीटर: डिफ़ॉल्ट रूप से WHITE
        r1.move_to([-4.4, 1.4, 0])   # डिफ़ॉल्ट width=4.0 / height=2.0
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=0.6)   # डिफ़ॉल्ट आयत + कैप्शन बनाएँ

        # —— width / height स्पष्ट रूप से दिए गए ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # "width / height" पैरामीटर
        r2.move_to([0, 1.4, 0])   # संकरा और छोटा
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=0.6)   # कस्टम आकार + कैप्शन बनाएँ

        # —— grid_xstep / grid_ystep: आयत के अंदर ग्रिड बनाएँ ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # "grid_xstep / grid_ystep" पैरामीटर
        r3.move_to([4.4, 1.4, 0])   # अंदरूनी भाग छोटी कोशिकाओं में कट जाता है
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=0.6)   # ग्रिड वाला आयत + कैप्शन बनाएँ
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: Square —— side_length पठनीय और लिखने योग्य है ============
```

यह कोड क्या करता है: तीनों आयत `Create` से बनाए जाते हैं, प्रत्येक के साथ एक कैप्शन पंक्ति है जो उसके पैरामीटर मान बताती है। पहला केवल `color` का उपयोग करता है (आकार डिफ़ॉल्ट 4×2 लेता है); दूसरा `width` / `height` को स्पष्ट रूप से 2.4/1.6 करता है, ताकि एक नज़र में दिखे कि "चौड़ाई और ऊँचाई ठीक ये दो संख्याएँ हैं"; तीसरा `grid_xstep=0.8` और `grid_ystep=0.6` दोनों देता है, इसलिए आयत को अंदर ग्रिड submobjects की एक अतिरिक्त परत मिलती है (यही कारण है कि तालिका उन्हें बदलने से मना करती है)। `mark_paths_closed` / `close_new_points` अपने डिफ़ॉल्ट पर रहते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> नोट: `width` / `height` केवल निर्माण-समय का आकार हैं; बाद में आकार बदलने के लिए `scale()` / `stretch()` का उपयोग करें; केवल `grid_*step` आयत के अंदर submobjects लटकाता है, और `get_vertices()`, `Create` तथा `set_color` सभी उन ग्रिड रेखाओं पर भी काम करते हैं।

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | भुजा की लंबाई। निर्माण के समय कोई भी धनात्मक संख्या पास की जा सकती है; **यह एक पठनीय और लिखने योग्य विशेषता भी है** — निर्माण के बाद `sq.side_length = 2.6` लिखने पर आकृति उसी स्थान पर नई भुजा लंबाई में पुनः स्केल हो जाती है (`scale()` के माध्यम से, ऑब्जेक्ट को दोबारा बनाए बिना)। उदाहरण दोनों का प्रदर्शन करता है |

#### उदाहरण: निर्माण के समय `side_length` पास करना / बाद में `side_length` बदलना

एक का डिफ़ॉल्ट 2.0 है, एक को निर्माण के समय 1.2 दिया गया है, और तीसरा बनने के बाद सीधे `side_length = 2.6` लिखता है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # डिफ़ॉल्ट side_length=2.0
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=0.6)   # डिफ़ॉल्ट वर्ग + कैप्शन बनाएँ

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # "side_length" पैरामीटर
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=0.6)   # छोटा वर्ग + कैप्शन बनाएँ

        # —— side_length एक पठनीय और लिखने योग्य विशेषता है: इसे असाइन करने से आकृति उसी स्थान पर बदल जाती है ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=0.6)   # पहले इसे डिफ़ॉल्ट आकार में बनाएँ
        sq3.side_length = 2.6   # डिफ़ॉल्ट 2.0; असाइन करने से आकृति तुरंत बदल जाती है (कोई पुनर्निर्माण नहीं)
        win.play(Wait(0.5))   # असाइन करने के बाद रुकें ताकि परिवर्तन दिखे
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: RoundedRectangle —— कोने की त्रिज्या (एकल / चार अलग) ==
```

यह कोड क्या करता है: पहले दो वर्ग केवल `side_length` में भिन्न हैं (डिफ़ॉल्ट 2.0 और 1.2), और साथ-साथ देखकर पता चलता है कि भुजा की लंबाई ठीक वही एक संख्या है। तीसरा पहले डिफ़ॉल्ट आकार में बनाया जाता है, और बनने के बाद `sq3.side_length = 2.6` लिखा जाता है — वीडियो में यह उसी स्थान पर बढ़ता है, क्योंकि setter आंतरिक रूप से `value / current side length` से `scale()` करता है। इसलिए दोनों मार्ग, "निर्माण के समय देना" और "बाद में बदलना", एक ही वीडियो में स्पष्ट रूप से देखे जा सकते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> नोट: `side_length` **दो पड़ोसी बिंदुओं के बीच की वास्तविक दूरी** पढ़ता है, जो 3D घुमाव के बाद भी सही रहती है; इसे लिखना `scale(new value / old value)` के बराबर है, इसलिए फ़िल और स्ट्रोक चौड़ाई भी आनुपातिक रूप से स्केल होते हैं।

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | कोने की त्रिज्या। **स्वीकार करता है** एक संख्या (चारों कोने समान त्रिज्या) या लंबाई 4 की सूची (क्रम में ऊपर-बाएँ → ऊपर-दाएँ → नीचे-दाएँ → नीचे-बाएँ, प्रत्येक कोने के लिए एक); उदाहरण दोनों का प्रदर्शन करता है |
| `width` / `height` | `float` | `4.0` / `2.0` | `Rectangle` से विरासत में मिला; उदाहरण स्पष्ट रूप से 3.4×1.6 देता है |

#### उदाहरण: एक त्रिज्या / प्रत्येक कोने के लिए अलग त्रिज्या

ऊपर वाला `corner_radius=0.5` है (चारों कोने समान), नीचे वाला `corner_radius=[0.05, 0.35, 0.65, 1.0]` है (ऊपर-बाएँ से नीचे-बाएँ तक क्रमशः अधिक गोल)।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # "corner_radius=0.5" पैरामीटर
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=0.6)   # चारों कोने समान त्रिज्या + कैप्शन

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # "corner_radius=[four values]" पैरामीटर
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=0.6)   # प्रत्येक कोने पर अलग त्रिज्या + कैप्शन
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: Cutout —— मुख्य आकृति से छेद काटना ==============
```

यह कोड क्या करता है: समान 3.4×1.6 के दो गोल कोने वाले आयत, जिनका एकमात्र अंतर यह है कि `corner_radius` कैसे लिखा गया है। ऊपर वाले को एक 0.5 दिया गया है, इसलिए चारों कोने समान त्रिज्या से गोल हैं; नीचे वाले को चार-तत्वों की सूची दी गई है और कोने 0.05 से 1.0 तक क्रमशः अधिक गोल होते जाते हैं, जिससे एक नज़र में दिखता है कि सूची का क्रम ऊपर-बाएँ → ऊपर-दाएँ → नीचे-दाएँ → नीचे-बाएँ है।

गोल कोने वास्तविक चाप हैं (Bezier tessellation से बने, चैम्फर नहीं); `Rectangle(..., corner_radius=0.3)` वाला रूप भी इसी क्लास में परिवर्तित हो जाता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> नोट: जब त्रिज्या आधी चौड़ाई / आधी ऊँचाई से बड़ी होती है, तो दो पड़ोसी कोनों के चाप एक-दूसरे में घुस जाते हैं और आकृति "कैप्सूल" में बदल जाती है; चारों कोनों का अंतर स्पष्ट देखने के लिए `width` / `height` बढ़ाकर फिर प्रयास करें।

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | आवश्यक | मुख्य आकृति। **स्वीकार करता है** कोई भी `VMobject`; उदाहरण एक भरा हुआ आयत पास करता है |
| `*mobjects` | `VMobject...` | आवश्यक | काटने के लिए आकृतियाँ; **स्वीकार करता है** उनमें से कोई भी संख्या; उदाहरण एक गोल छेद + एक त्रिकोणीय छेद काटता है |

#### उदाहरण: एक गोल छेद + एक त्रिकोणीय छेद

मुख्य आयत पहले बनाया जाता है, फिर उसे `Cutout(main, Circle, Triangle)` से बदला जाता है — तीनों आकृतियों में से प्रत्येक अपना रंग / स्ट्रोक रखती है (छेदों को केवल स्ट्रोक दिया गया है)।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # मुख्य आकृति (फ़िल के साथ)
        # "main_shape / *mobjects" पैरामीटर: इसके बाद की प्रत्येक आकृति मुख्य आकृति से काटी जाती है
        cut = Cutout(main,
                     Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0]),   # एक गोल छेद काटें
                     Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0]))   # और एक त्रिकोणीय छेद काटें
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=0.5)   # पहले मुख्य आकृति बनाएँ
        win.play(Create(cut), FadeIn(cap), run_time=0.8)   # छेद वाली आकृति + कैप्शन बदलकर लाएँ
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: ConvexHull —— बिंदुओं के परिवार का उत्तल हल =======
```

यह कोड क्या करता है: भरा हुआ मुख्य आयत पहले बनाया जाता है, फिर दूसरे चरण में `Create(cut)` `Cutout(main, circle, triangle)` को प्रतिस्थापित करता है — `main_shape` मुख्य आकृति है, और उसके बाद आने वाली प्रत्येक आकृति को **reverse subpath** के रूप में उसी फ़िल में मिला दिया जाता है। वीडियो में देखा जा सकता है कि प्रतिस्थापन के बाद आयत के अंदरूनी भाग में स्ट्रोक के दो सेट जुड़ जाते हैं, गोले और त्रिकोण के लिए; `*mobjects` की संख्या असीमित है, और उदाहरण दो देता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> नोट: कोई छेद "खोखला" है या नहीं, यह केवल फ़िल नियम से तय होता है, इससे नहीं कि "आकृति कहाँ रखी गई है" — जब छेद वाली आकृतियों को केवल स्ट्रोक दिया जाता है (`fill_opacity=0`), तो मुख्य आकृति का फ़िल छेदों के अंदरूनी भाग को ढक देता है और ऐसा लगता है जैसे "एक वृत्त बनाया गया है"; छेदों में वास्तव में पृष्ठभूमि दिखाने के लिए, छेदों का `fill_opacity` भी चालू करें, या पूरी चीज़ को `Difference` में बदलें ([बूलियन ऑपरेशन](05-Boolean-Operations.md) देखें)।

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*points` | `array-like...` | आवश्यक | इनपुट बिंदु समुच्चय। **स्वीकार करता है** किसी भी संख्या में बिंदु (सूचियाँ, arrays और `Dot`s सभी मिलाए जा सकते हैं); बिंदुओं का क्रम मायने नहीं रखता, और आंतरिक बिंदु हटा दिए जाते हैं |
| `tolerance` | `float` | `1e-05` | **बदलें नहीं**: संरेखता परीक्षण के लिए सहनशीलता; इसे बढ़ाने पर लगभग-संरेख बिंदुओं को एक किनारा माना जा सकता है |

#### उदाहरण: सात बिखरे बिंदुओं का उत्तल हल

पहले सात बिंदुओं को पीले डॉट्स के रूप में बनाया जाता है, फिर `ConvexHull(*pts)` से बना न्यूनतम उत्तल बहुभुज (हरा, अर्ध-पारदर्शी) उन पर बिछाया जाता है।

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # सात अनियमित बिंदु
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # पहले बिंदु बनाएँ
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # "*points / tolerance" पैरामीटर
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=0.5)   # बिखरे बिंदु
        win.play(FadeIn(hull), FadeIn(cap), run_time=0.8)   # उत्तल हल + कैप्शन
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `pts` सात अनियमित बिखरे बिंदु हैं; `FadeIn(dots)` पहले बिंदुओं को बनाता है, फिर `FadeIn(hull)` उन पर `ConvexHull(*pts)` बिछाता है — हरा बहुभुज सभी बिंदुओं को ठीक से घेरता है: पाँच बाहरी बिंदु शीर्ष बन जाते हैं और बीच के दो अंदर छूट जाते हैं। बिंदु समुच्चय का क्रम मायने नहीं रखता, और `tolerance` अपने डिफ़ॉल्ट पर रहता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> नोट: कम से कम 3 बिंदु दें, कम होने पर यह रेखाखंड / बिंदु में बदल जाता है; `tolerance` संरेखता सहनशीलता है, इसलिए जब तक बिंदुओं की संख्या बहुत अधिक न हो और आपने हाथ से जाँच न की हो, इसे न छुएँ।

---

इन्हें भी देखें: [बहुभुज और तारे (1)](03-Polygons-and-Stars.md) · [बूलियन ऑपरेशन](05-Boolean-Operations.md) · [VMobject शैलियाँ](07-VMobject-Styles.md)