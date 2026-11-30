# स्थिति निर्धारण (उन्नत)

व्यवस्थापन, ग्रिड, घेराव और निर्देशांक की बारीक ट्यूनिंग — ऐसे प्लेसमेंट टूल्स जो `next_to` से बेहतर बल्क में काम करते हैं। नीचे दिए गए सभी मेथड `self` लौटाते हैं।

## पैरामीटर

### align_on_border

```python
def align_on_border(direction: Vector3DLike, buff: float = 0.5) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `direction` | vector | — | किनारे/कोने की ओर दिशा, **यूनिट वेक्टर होना ज़रूरी नहीं**। **स्वीकार करता है** `UP` / `LEFT` जैसी किनारे की दिशाएँ (किनारे पर स्नैप) या `UL` / `DR` जैसी विकर्ण दिशाएँ (कोने पर स्नैप) |
| `buff` | `float` | `0.5` | मार्जिन। वास्तविक विस्थापन `buff * direction` घटाता है, इसलिए नॉन-यूनिट दिशा मार्जिन को घटक के अनुसार स्केल करती है |

> **लौटाता है**: `self`। अपने `direction` क्रिटिकल पॉइंट को `sign(direction) × (frame_x_radius, frame_y_radius)` पर संरेखित करता है — `to_edge` / `to_corner` (देखें [02-Positioning](02-Positioning.md)) इसके ऊपर दो रैपर हैं।

#### उदाहरण: `align_on_border` का किनारे और कोने पर स्नैप होना

लाल वर्ग ऊपरी किनारे पर और नीला वर्ग निचले-दाएँ कोने पर स्नैप होता है, दोनों का मार्जिन 0.4 है।

```python
from real_time_manim import Scene, Square, \
    RED, BLUE, UP, DR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        a = Square(color=RED, side_length=0.9)   # ऊपरी किनारे पर वर्ग
        b = Square(color=BLUE, side_length=0.9)   # निचले-दाएँ कोने पर वर्ग
        a.align_on_border(UP, buff=0.4)   # क्रिटिकल पॉइंट ऊपरी सीमा पर स्नैप होता है, मार्जिन 0.4
        b.align_on_border(DR, buff=0.4)   # क्रिटिकल पॉइंट निचले-दाएँ कोने पर स्नैप होता है
        self.add(a, b)   # उन्हें दृश्य में जोड़ें
        win.play(FadeIn(a), FadeIn(b), run_time=0.6)   # दोनों वर्गों को फ़ेड इन करें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: दो समान आकार के वर्ग अपनी-अपनी जगह पर स्नैप होते हैं — लाल वर्ग का `direction=UP` उसके ऊपरी किनारे के मध्यबिंदु को फ़्रेम की ऊपरी सीमा से 0.4 अंदर ले जाता है; नीले वर्ग का `direction=DR` उसके निचले-दाएँ कोने को निचले-दाएँ दिशा में सीमा पर स्नैप करता है। `to_edge` / `to_corner` अंदर से ठीक यही करते हैं, बस यहाँ दिशा दो मेथड में बाँटने के बजाय एक ही बार में दी जाती है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-border.mp4" controls width="560"></video>

> नोट: `buff * direction` वाला कार्यान्वयन विवरण का अर्थ है कि नॉन-यूनिट वेक्टर (जैसे `UP * 2`) मार्जिन को दोगुना कर देता है; यदि आप दिशा वेक्टर का उपयोग केवल उसके चिह्न के लिए कर रहे हैं, तो सामान्यीकृत करना याद रखें। रोज़मर्रा के उपयोग में सीधे `to_edge` / `to_corner` पर जाना कम परेशानी देता है।

### set_coord / set_x / set_y / set_z

```python
def set_coord(value: float, dim: int, direction: Vector3DLike = ORIGIN) -> Self
def set_x(x: float, direction: Vector3DLike = ORIGIN) -> Self
def set_y(y: float, direction: Vector3DLike = ORIGIN) -> Self
def set_z(z: float, direction: Vector3DLike = ORIGIN) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `value` / `x` / `y` / `z` | `float` | — | लक्ष्य निर्देशांक (निरपेक्ष मान, डेल्टा नहीं) |
| `dim` | `int` | — | **केवल** `0`=x, `1`=y, `2`=z (केवल `set_coord`) |
| `direction` | vector | `ORIGIN` | कौन-सा क्रिटिकल पॉइंट उस निर्देशांक को लक्षित करता है: डिफ़ॉल्ट रूप से केंद्र; `LEFT` का अर्थ है “बाएँ किनारे का x इस मान पर सेट करें” |

> **लौटाता है**: `self`। `set_x` / `set_y` / `set_z` निश्चित `dim` वाले `set_coord` हैं। केवल एक अक्ष बदलता है और दूसरा जैसा था वैसा रहता है; updater लिखते समय `get_x` के साथ सुविधाजनक।

#### उदाहरण: `set_x` / `set_y` / `set_coord` से अक्ष-दर-अक्ष निर्देशांक सेट करना

तीन चरणों में वर्ग x को -3, y को 1.5 पर सेट करता है, फिर `set_coord` से x को 2.5 पर सेट करता है; अंत में `direction=LEFT` केवल बाएँ किनारे को मानता है, और z परिवर्तन कंसोल पर प्रिंट होता है।

```python
from real_time_manim import Scene, Square, \
    BLUE, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6)   # नीला वर्ग
        self.add(sq)   # इसे दृश्य में जोड़ें
        win.play(sq.animate.set_x(-3.0), run_time=0.5)   # set_x: x को -3 पर सेट, y अपरिवर्तित
        win.play(sq.animate.set_y(1.5), run_time=0.5)   # set_y: y को 1.5 पर सेट, x अपरिवर्तित
        win.play(sq.animate.set_coord(2.5, 0), run_time=0.5)   # set_coord: dim=0, यानी x को 2.5 पर सेट
        sq.set_x(0.0, direction=LEFT)   # direction=LEFT: बाएँ किनारे का x 0 पर सेट (केंद्र 0.6 पर रुकता है)
        sq.set_z(0.5)   # set_z: z निर्देशांक बदलें, 2D फ़्रेम में अदृश्य
        print("get_z =", sq.get_z())   # सत्यापित करें कि z वाकई 0.5 हुआ
        win.play(Wait(0.5))   # 0.5s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: एक नीले वर्ग के निर्देशांक तीन चरणों में “सेट” होते हैं — `set_x(-3)` केवल x हिलाता है, `set_y(1.5)` केवल y हिलाता है, `set_coord(2.5, 0)` `set_x(2.5)` के समतुल्य है; फिर `set_x(0.0, direction=LEFT)` उसे बदलकर **बाएँ किनारे** का x 0 पर लक्षित करता है, इसलिए वर्ग का केंद्र 0 के बजाय 0.6 पर रुकता है। अंत में `set_z(0.5)` z अक्ष बदलता है — 2D फ़्रेम में अदृश्य, और कंसोल `get_z` प्रिंट करके सत्यापित करता है कि यह वाकई लागू हुआ।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-coords.mp4" controls width="560"></video>

> नोट: ये **निरपेक्ष निर्देशांक** हैं (`set_x(2)` = x 2 हो जाता है); इन्हें `shift` के सापेक्ष विस्थापन से न मिलाएँ। `direction` आपको किनारे/कोने के अनुसार लक्षित करने देता है, जो “बाएँ किनारे को गाइड लाइन पर रखो” जैसे लेआउट के लिए सुविधाजनक है; कुछ भी पास न करने पर यह केंद्र का उपयोग करता है।

### arrange

```python
def arrange(direction: Vector3DLike = RIGHT, buff: float = 0.25,
            center: bool = True, **kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `direction` | vector | `RIGHT` | व्यवस्थापन दिशा। **स्वीकार करता है** `RIGHT` (एक पंक्ति), `DOWN` (एक स्तंभ), इत्यादि |
| `buff` | `float` | `0.25` | पड़ोसियों के बीच अंतर |
| `center` | `bool` | `True` | बाद में पूरे समूह को मूल बिंदु पर ले जाना है या नहीं; स्थिति बनाए रखने के लिए `False` दें |
| `**kwargs` | `Any` | — | हर `next_to` को अग्रेषित (जैसे `aligned_edge=`) |

> **लौटाता है**: `self`। प्रत्येक चाइल्ड बारी-बारी से पिछले वाले के `next_to` रखा जाता है; बल्क लेआउट के लिए पहला विकल्प।

#### उदाहरण: `arrange` से पंक्ति और स्तंभ, तथा `center`

तीन वर्ग पहले केंद्रित पंक्ति में पंक्तिबद्ध होते हैं, फिर स्तंभ में (स्पेसिंग 0.6) एनिमेट होते हैं, और अंत में `center=False` उन्हें उसी स्थान पर वापस पंक्ति में व्यवस्थित करता है।

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, BLUE, GREEN, RIGHT, DOWN, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrangeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        row = VGroup(*[Square(color=c, side_length=0.8) for c in (RED, BLUE, GREEN)])   # तीन वर्ग
        row.arrange(RIGHT, buff=0.35)   # डिफ़ॉल्ट center=True: पूरे समूह को केंद्रित करें
        self.add(row)   # इसे दृश्य में जोड़ें
        win.play(FadeIn(row), run_time=0.5)   # पंक्ति को फ़ेड इन करें
        win.play(row.animate.arrange(DOWN, buff=0.6), run_time=0.6)   # स्तंभ में बदलें, स्पेसिंग 0.6
        win.play(row.animate.arrange(RIGHT, buff=1.0, center=False), run_time=0.6)   # center=False: फिर से केंद्रित न करें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: तीन वर्ग पहले डिफ़ॉल्ट पैरामीटर (`center=True`, पंक्ति फ़्रेम के मध्य में चली जाती है) के साथ एक पंक्ति में पंक्तिबद्ध होते हैं; फिर `arrange(DOWN, buff=0.6)` चलाया जाता है और तीनों वर्ग एक-दूसरे की ओर बढ़ते हुए स्तंभ में बदल जाते हैं; अंत में `arrange(RIGHT, buff=1.0, center=False)` उन्हें वापस पंक्ति में व्यवस्थित करता है — ध्यान दें कि `center=False` के साथ पंक्ति फिर से केंद्रित **नहीं** होती बल्कि उसी स्थान पर फैलती है, जहाँ स्तंभ था।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-arrange.mp4" controls width="560"></video>

> नोट: `arrange` हमेशा **वर्तमान** चाइल्ड क्रम से लेआउट करता है — क्रम निश्चित करने के लिए पहले `sort` करें या निर्माण के समय ही उन्हें व्यवस्थित करें (देखें [11b-Misc-APIs](11b-Misc-APIs.md))। `**kwargs` हर सन्निकट जोड़ी के `next_to` को अग्रेषित होता है, इसलिए `aligned_edge=DOWN` आदि से पूरी पंक्ति को निचले किनारे से संरेखित किया जा सकता है।

### arrange_in_grid

```python
def arrange_in_grid(rows: int | None = None, cols: int | None = None,
                    buff: float | tuple[float, float] = 0.25,
                    cell_alignment: Vector3DLike = ORIGIN,
                    row_alignments: str | None = None,
                    col_alignments: str | None = None,
                    row_heights: Iterable[float | None] | None = None,
                    col_widths: Iterable[float | None] | None = None,
                    flow_order: str = "rd", **kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `rows` / `cols` | `int` or `None` | `None` | पंक्तियों / स्तंभों की संख्या; केवल एक दें तो दूसरा अपने-आप भर जाता है, दोनों न दें तो लगभग-वर्गाकार अनुमान लगाया जाता है; जब `rows*cols` सब कुछ फ़िट नहीं कर सकता तो `ValueError` उठाता है |
| `buff` | `float` or `(row, col)` tuple | `0.25` | सेल स्पेसिंग; टपल रूप पंक्ति और स्तंभ स्पेसिंग अलग-अलग निर्दिष्ट करता है |
| `cell_alignment` | vector | `ORIGIN` | किसी एलिमेंट का उसके सेल के अंदर संरेखण |
| `row_alignments` | `str` or `None` | `None` | प्रति-पंक्ति संरेखण: `"u"` शीर्ष / `"c"` केंद्र / `"d"` तल |
| `col_alignments` | `str` or `None` | `None` | प्रति-स्तंभ संरेखण: `"l"` बाएँ / `"c"` केंद्र / `"r"` दाएँ |
| `row_heights` | iterable or `None` | `None` | प्रति-पंक्ति ऊँचाई; `None` उस पंक्ति के सबसे ऊँचे एलिमेंट का उपयोग करता है |
| `col_widths` | iterable or `None` | `None` | प्रति-स्तंभ चौड़ाई; `None` उस स्तंभ के सबसे चौड़े एलिमेंट का उपयोग करता है |
| `flow_order` | `str` | `"rd"` | भरने का क्रम। **स्वीकार करता है** `rd`/`dr`/`ld`/`dl`/`ru`/`ur`/`lu`/`ul` (r=दाएँ, l=बाएँ, d=नीचे, u=ऊपर) |

> **लौटाता है**: `self`। बच्चे “भरने के क्रम” के अनुसार एक-एक करके ग्रिड सेल में रखे जाते हैं; रंगों का क्रम ही भरने का क्रम है।

#### उदाहरण: `arrange_in_grid` ग्रिड और `flow_order`

छह अलग-अलग रंगों वाले वर्ग पहले 2×3 में व्यवस्थित होते हैं (पंक्ति स्पेसिंग 0.4, स्तंभ स्पेसिंग 0.8), फिर स्तंभ-वार भरे 3×2 में एनिमेट होते हैं — कौन-सा रंग कहाँ जाएगा, यह `flow_order` का प्रभाव है।

```python
from real_time_manim import Scene, VGroup, Square, \
    RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class GridDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        colors = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)   # छह रंग = भरने का क्रम
        cells = VGroup(*[Square(color=c, side_length=0.7) for c in colors])   # छह वर्ग
        cells.arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))   # 2 पंक्तियाँ 3 स्तंभ, पंक्ति स्पेसिंग 0.4, स्तंभ स्पेसिंग 0.8
        self.add(cells)   # उन्हें दृश्य में जोड़ें
        win.play(FadeIn(cells), run_time=0.6)   # ग्रिड को फ़ेड इन करें: पहली पंक्ति में लाल, नारंगी, पीला
        win.play(cells.animate.arrange_in_grid(rows=3, cols=2, flow_order="dr"), run_time=0.7)   # 3 पंक्तियाँ 2 स्तंभ, स्तंभ-वार भरें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: छह रंगीन वर्ग “लाल, नारंगी, पीला, हरा, नीला, बैंगनी” क्रम में समूह में प्रवेश करते हैं; पहला `arrange_in_grid(rows=2, cols=3, buff=(0.4, 0.8))` डिफ़ॉल्ट `flow_order="rd"` के साथ पंक्ति-वार भरता है — पहली पंक्ति में लाल, नारंगी, पीला; दूसरा एनिमेशन `rows=3, cols=2, flow_order="dr"` में बदलता है, स्तंभ-वार और नीचे की ओर, इसलिए लाल और हरा एक स्तंभ में, नारंगी और नीला दूसरे में, पीला और बैंगनी तीसरे में होते हैं। भरने का क्रम जाँचने के लिए हर रंग कहाँ गिरता है, यह देखना सबसे स्पष्ट तरीका है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-grid.mp4" controls width="560"></video>

> नोट:
>
> - `rows*cols` को सभी बच्चों को फ़िट करना चाहिए, वरना यह सीधे `ValueError` उठाता है।
> - जब एलिमेंट्स आकार में भिन्न हों, तो `row_heights` / `col_widths` या `cell_alignment` से बारीक ट्यूनिंग करें, वरना सेल सबसे बड़े एलिमेंट के अनुसार आकार पाते हैं।
> - जब `buff` टपल हो तो वह “(पंक्ति स्पेसिंग, स्तंभ स्पेसिंग)” है; इसे `(col, row)` मत समझिए।

### surround / replace

```python
def surround(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False,
             buff: float = 0.25) -> Self
def replace(mobject: Mobject, dim_to_match: int = 0, stretch: bool = False) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | घेरने / संदर्भित करने का लक्ष्य |
| `dim_to_match` | `int` | `0` | किस आयाम से मिलाना है: `0` चौड़ाई, `1` ऊँचाई, `2` गहराई |
| `stretch` | `bool` | `False` | `False` मिलाने के लिए एकसमान स्केल करता है; `True` चौड़ाई और ऊँचाई को स्वतंत्र रूप से स्ट्रेच करता है (विकृत करता है) |
| `buff` | `float` | `0.25` | घेराव मार्जिन (केवल `surround`) |

> **लौटाता है**: `self`। `surround` self को लक्ष्य के चारों ओर घेराव बनाता है (वही केंद्र, `dim_to_match` के अनुसार लक्ष्य प्लस मार्जिन के आकार में); `replace` self को लक्ष्य के समान आकार और केंद्र बनाता है (अक्सर बैकिंग पैनल के रूप में उपयोग किया जाता है)।

#### उदाहरण: `surround` से फ़्रेम और `replace` से बैकिंग पैनल

एक टेक्स्ट को पहले `surround` से लाल फ़्रेम घेरता है, फिर एक नीले वर्ग को `replace` से समान आकार की पारदर्शी बैकिंग में स्ट्रेच किया जाता है।

```python
from real_time_manim import Scene, Rectangle, Text, \
    RED, BLUE, YELLOW
from real_time_manim.vulkan_bind import MLWindow, Wait

class SurroundReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        txt = Text("target", font_size=36, color=YELLOW)   # घेरा जाने वाला टेक्स्ट
        self.add(txt)   # इसे दृश्य में जोड़ें
        frame = Rectangle(color=RED)   # एक खाली आयत
        frame.surround(txt, buff=0.25)   # surround: टेक्स्ट को चौड़ाई से घेरें, मार्जिन 0.25
        self.add(frame)   # इसे दृश्य में जोड़ें
        win.play(FadeIn(frame), run_time=0.5)   # फ़्रेम को फ़ेड इन करें
        panel = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # एक छोटा वर्ग
        panel.replace(txt, stretch=True)   # replace: वही केंद्र, चौड़ाई और ऊँचाई टेक्स्ट से मिलाने के लिए स्वतंत्र रूप से स्ट्रेच
        self.add(panel)   # इसे दृश्य में जोड़ें
        win.play(FadeIn(panel), run_time=0.5)   # बैकिंग को फ़ेड इन करें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पीला टेक्स्ट `target` स्क्रीन पर आने के बाद, एक खाली लाल आयत `surround(txt, buff=0.25)` टेक्स्ट को घेरने वाला फ़्रेम बन जाता है (चौड़ाई से मिलान, डिफ़ॉल्ट रूप से एकसमान स्केलिंग); फिर एक छोटा नीला वर्ग `replace(txt, stretch=True)` अपनी चौड़ाई और ऊँचाई को टेक्स्ट के बाउंडिंग बॉक्स से मिलाने के लिए **अलग-अलग** स्ट्रेच करता है, केंद्र संपाती रहते हैं, और टेक्स्ट के पीछे पारदर्शी बैकिंग बन जाता है। दोनों मेथड “किसी और को रूलर बनाकर खुद को नापते हैं”।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-surround_replace.mp4" controls width="560"></video>

> नोट:
>
> - `stretch=False` (डिफ़ॉल्ट) के साथ स्केलिंग एकसमान होती है, इसलिए किसी चौड़े सपाट टेक्स्ट को `surround` करने पर टेक्स्ट से काफ़ी अधिक ऊँचा बॉक्स मिलता है; कसकर फ़िट करने के लिए `stretch=True` (बॉक्स विकृत होगा) उपयोग करें या `dim_to_match=0` के साथ `buff` समायोजित करें।
> - `replace` में `buff` नहीं है; थोड़ा बड़ा बैकिंग पैनल चाहिए तो पहले `replace` करें और फिर `stretch_to_fit_width(width + 2*buff)` करें।

### put_start_and_end_on

```python
def put_start_and_end_on(start: Point3DLike, end: Point3DLike) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start` | point | — | लक्ष्य start निर्देशांक |
| `end` | point | — | लक्ष्य end निर्देशांक |

> **लौटाता है**: `self`। अंदर से यह “लंबाई से स्केल + सम्मिलित कोण से घुमाना + ट्रांसलेट” का तिकड़ी करता है ताकि अपने start और end को **ठीक** उन दो बिंदुओं पर पिन कर सके। बंद पथ (start=end, जैसे `Circle`) के लिए यह केवल `start` पर ट्रांसलेट करता है और चेतावनी देता है — मिलाने के लिए कोई दिशा नहीं होती।

#### उदाहरण: `put_start_and_end_on` से दोनों सिरों को पिन करना

एक क्षैतिज रेखा के दोनों सिरे ठीक-ठीक दो लाल बिंदुओं पर पिन किए जाते हैं (एक ही कॉल में स्केल + घुमाव + ट्रांसलेशन)।

```python
from real_time_manim import Scene, Line, Dot, \
    BLUE, RED, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class PutEndsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        line = Line(LEFT * 2, RIGHT * 2, color=BLUE)   # शुरू में: लंबाई 4 की क्षैतिज रेखा
        p1 = Dot(color=RED, radius=0.1).move_to(LEFT * 3 + DOWN * 1.5)   # लक्ष्य start
        p2 = Dot(color=RED, radius=0.1).move_to(RIGHT * 1 + UP * 2)   # लक्ष्य end
        self.add(line, p1, p2)   # उन्हें दृश्य में जोड़ें
        win.play(line.animate.put_start_and_end_on(p1.get_center(), p2.get_center()), run_time=0.7)   # दोनों सिरों को दोनों बिंदुओं पर पिन करने के लिए स्केल + घुमाव + ट्रांसलेशन
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लंबाई 4 की एक क्षैतिज नीली रेखा, जिसमें दो लाल बिंदु लक्ष्य start और end चिह्नित करते हैं। `put_start_and_end_on(p1, p2)` एक ही कॉल में तीन काम करता है: “लक्ष्य लंबाई / वर्तमान लंबाई” से एकसमान स्केल करता है, start के चारों ओर लक्ष्य दिशा में घुमाता है, फिर ट्रांसलेट करता है ताकि start p1 पर पहुँचे — एनिमेशन खत्म होने पर रेखा के दोनों सिरे ठीक उन दो लाल बिंदुओं पर बैठते हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-put_ends.mp4" controls width="560"></video>

> नोट: क्रम है “start के चारों ओर स्केल → start के चारों ओर घुमाव → ट्रांसलेशन”, जो **पथ-जैसी** वस्तुओं (`Line`, `Arrow`, `Arc`) के लिए सबसे प्रभावी है; `Circle` जैसे बंद पथ में `get_start()==get_end()` होता है, इसलिए यह केवल ट्रांसलेट करता है और `put_start_and_end_on has been called on a closed loop` चेतावनी प्रिंट करता है; वृत्त का आकार बदलने के लिए `scale` / `surround` उपयोग करें।

### shift_onto_screen / is_off_screen

```python
def shift_onto_screen(**kwargs: Any) -> Self
def is_off_screen() -> bool
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | आंतरिक `to_edge` को अग्रेषित (जैसे `buff=`); `is_off_screen` कोई आर्ग्युमेंट नहीं लेता |

> **लौटाता है**: `shift_onto_screen` `self` लौटाता है, `is_off_screen` `bool` लौटाता है। पहला केवल **फ़्रेम से बाहर** वाले किनारों को वापस खींचता है (पहले से दिखाई देने वाले पक्ष अछूते रहते हैं); दूसरा केवल तब `True` होता है जब ऑब्जेक्ट **पूरी तरह** फ़्रेम से बाहर हो — कोई भी दिखाई देने वाला अंश `False` माना जाता है।

#### उदाहरण: इसे वापस स्क्रीन पर खींचना और जाँच

वर्ग को पहले फ़्रेम से बहुत दूर ले जाया जाता है (`is_off_screen=True`), `shift_onto_screen` उसे वापस बाएँ किनारे के अंदर खींचता है, और जाँच परिणाम फिर से प्रिंट होता है।

```python
from real_time_manim import Scene, Square, \
    RED, LEFT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class OffScreenDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        sq = Square(color=RED, side_length=1.2)   # लाल वर्ग
        sq.shift(LEFT * 12)   # इसे फ़्रेम से बहुत दूर ले जाएँ
        print("is_off_screen =", sq.is_off_screen())   # True: पूरी तरह फ़्रेम से बाहर
        self.add(sq)   # इसे दृश्य में जोड़ें
        win.play(sq.animate.shift_onto_screen(buff=0.5), run_time=0.7)   # इसे वापस स्क्रीन पर लाएँ, मार्जिन 0.5
        print("is_off_screen after pulling back =", sq.is_off_screen())   # False
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: लाल वर्ग को पहले `shift(LEFT * 12)` से फ़्रेम से बाहर फेंका जाता है (इस समय `is_off_screen = True` प्रिंट होता है और स्क्रीन पर कुछ दिखाई नहीं देता); `shift_onto_screen(buff=0.5)` चलाने पर यह वापस स्क्रीन पर सरकता है — यह मेथड केवल सीमा से बाहर वाले किनारों को हिलाता है, इसलिए वर्ग बाएँ किनारे से 0.5 के मार्जिन पर रुकता है, मध्य में नहीं कूदता; वापस आने के बाद `is_off_screen = False` फिर से प्रिंट होता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-off_screen.mp4" controls width="560"></video>

> नोट:
>
> - `shift_onto_screen` “केंद्रित” या “पूरी तरह दृश्य” की गारंटी नहीं है — यह **किनारे के मध्यबिंदुओं** के ज़रिए किनारा-दर-किनारा वापस खींचता है, इसलिए बहुत बड़ा ऑब्जेक्ट वापस खींचे जाने के बाद भी चारों ओर से फ़्रेम से बाहर हो सकता है।
> - `is_off_screen` भी चार बाउंडिंग-बॉक्स किनारों पर आधारित है।
> - ये भी फ़्रेम (`config`) को संदर्भित करते हैं, कैमरा व्यूफ़ाइंडर को नहीं।

### space_out_submobjects

```python
def space_out_submobjects(factor: float = 1.5, **kwargs: Any) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `factor` | `float` | `1.5` | स्पेसिंग गुणक: `>1` फैलाता है, `<1` कसता है |
| `**kwargs` | `Any` | — | आंतरिक `scale` को अग्रेषित (जैसे `about_point=` फैलाने के लिए पिवट सेट करता है) |

> **लौटाता है**: `self`। कार्यान्वयन है “पूरे समूह को `factor` से स्केल करें + हर चाइल्ड को `1/factor` से स्केल करें”: चाइल्ड **स्थितियाँ** स्केल बढ़ जाती हैं जबकि उनके **आकार** कट जाते हैं, इसलिए केवल स्पेसिंग बदलती है, आकार नहीं।

#### उदाहरण: `space_out_submobjects` से फैलाना और कसना

लगभग छूते तीन वर्ग पहले 1.8× फैलते हैं (आकार अपरिवर्तित), फिर 0.5× से वापस कसे जाते हैं।

```python
from real_time_manim import Scene, VGroup, Square, \
    BLUE, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class SpaceOutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        g = VGroup(*[Square(color=BLUE, side_length=0.7) for _ in range(3)])   # तीन वर्ग
        g.arrange(RIGHT, buff=0.05)   # लगभग छूते हुए
        self.add(g)   # इसे दृश्य में जोड़ें
        win.play(g.animate.space_out_submobjects(1.8), run_time=0.6)   # factor>1: केवल स्पेसिंग फैलती है, वर्ग बड़े नहीं होते
        win.play(g.animate.space_out_submobjects(0.5), run_time=0.6)   # factor<1: कसें
        win.play(Wait(0.4))   # 0.4s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: एक-दूसरे के बगल में तीन नीले वर्ग पहले `space_out_submobjects(1.8)` चलाते हैं — पूरे समूह के केंद्र को पिवट बनाकर, चाइल्ड **स्थितियाँ** 1.8× स्केल बढ़ती हैं जबकि उनके **आकार** ठीक से कट जाते हैं, इसलिए वर्ग बड़े हुए बिना फैल जाते हैं; फिर `factor=0.5` उन्हें वापस कसता है। फैलाने के लिए कोने को पिवट बनाना हो तो `about_point=` पास करें और यह आंतरिक `scale` को अग्रेषित हो जाता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/02b-Positioning-Advanced-space_out.mp4" controls width="560"></video>

> नोट: कार्यान्वयन पहले पूरे समूह को स्केल बढ़ाता है और फिर हर चाइल्ड को वापस स्केल करता है, इसलिए बच्चों के बीच का **सापेक्ष लेआउट** `factor` से एकसमान रूप से स्केल होता है — किसी पंक्ति को फैलाने पर स्तंभ दिशा भी स्केल बढ़ती है; इसके अलावा, चाइल्ड का अपना स्केलिंग तभी कटता है जब दोनों स्केलिंग एक ही पिवट का उपयोग करें, इसलिए `about_point=` के अलावा अन्य स्केल आर्ग्युमेंट्स जोड़ें तो परिणाम पर ध्यान दें।

---

इन्हें भी देखें: [स्थिति निर्धारण](02-Positioning.md) · [स्केलिंग, रोटेशन और स्ट्रेचिंग](04-Scaling-Rotation-and-Stretching.md)