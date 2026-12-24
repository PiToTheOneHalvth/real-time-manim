# Create और ड्राइंग परिवार: Create / Write / DrawBorderThenFill / ShowPartial

यह अनुभाग "draw it stroke by stroke" के अंतर्गत आने वाली कक्षाओं को कवर करता है: वे सभी वेक्टर पथ को ट्रेस करती हैं और किसी ऑब्जेक्ट को शून्य से अस्तित्व में लाती हैं।

- `Create`: सबसे मानक ड्राइंग एनिमेशन।
- `Write`: सबसे अधिक उपयोग होने वाला प्रवेश एनिमेशन।
- `DrawBorderThenFill`: उन आकृतियों के लिए अच्छा जिनमें fill होता है।
- `ShowPartial`: उनका साझा अमूर्त आधार क्लास।

## पैरामीटर

### `Create`

```python
Create(mobject, run_time=1.0, lag_ratio=1.0, **kwargs)
```

`Create(Animation)` को इनहेरिट करता है (RTM का अपना कार्यान्वयन, `real_time_manim/animations/create.py`; यह `ShowPartial` का subclass **नहीं** है)। यह वेक्टर पथ के साथ **शुरू से अंत तक** धीरे-धीरे खींचता है — सबसे मानक "drawing" एनिमेशन। RTM संस्करण **कोई type checking नहीं** करता; डिफ़ॉल्ट `lag_ratio=1.0` कई उप-स्ट्रोक को **एक के बाद एक** पूरा कराता है।

> **2026-10-17 update · import**: इस पेज पर दिया signature **RTM के अपने** `Create` का वर्णन करता है, जिसे `from real_time_manim.vulkan_bind import Create` (या `real_time_manim.animations`) से इम्पोर्ट करना होता है।
>
> sample code `real_time_manim` के **top level** से इम्पोर्ट करता है, इसलिए उसे **बिल्ट-इन ManimCE 0.21 संस्करण** मिलता है:
>
> - `Create(ShowPartial)`
> - `introducer` `True` पर निश्चित है
> - गैर-vector ऑब्जेक्ट `TypeError` उठाते हैं
>
> दोनों संस्करणों का नाम, पैरामीटर और उपयोग समान हैं; samples इस अंतर पर निर्भर नहीं हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(आवश्यक) | खींचने के लिए ऑब्जेक्ट। कोई भी `VMobject` **स्वीकार करता है**: `Square`/`Circle`/`Text`/`MathTex`/`Arrow`…; RTM का अपना संस्करण कोई type checking नहीं करता, इसलिए सादा `Mobject` भी निर्मित होता है (चित्र फिर भी स्ट्रोक दर स्ट्रोक आगे बढ़ता है) |
| `run_time` | `float` | `1.0` | ड्राइंग पूरी करने में लगने वाले सेकंड; कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `lag_ratio` | `float` | `1.0` | उप-स्ट्रोक का stagger अनुपात; `0`~`1` **स्वीकार करता है**, `1.0` = एक के बाद एक खींचना, `0` = सभी स्ट्रोक एक साथ बढ़ना |
| `introducer` | `bool` | `False` | खेलने से पहले ऑब्जेक्ट को दृश्य में जोड़ें। RTM का अपना `Create` इस पैरामीटर को **निश्चित नहीं** करता (यह `Animation` के डिफ़ॉल्ट `False` से जाता है; स्पष्ट रूप से `True` पास करने पर प्रभावी होता है)। Sample स्पष्ट रूप से `True` पास करता है, इसलिए दोनों संस्करण समतुल्य हैं |
| rest | — | — | `Animation` के `rate_func`/`remover`/`name`/`suspend_mobject_updating`/`reverse_rate_function`/`use_override` को इनहेरिट करता है (देखें [जीवनचक्र और सामान्य पैरामीटर](../सामान्य/01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md)) |

> **लौटाता है**: एक `Create` इंस्टेंस।

#### उदाहरण: हर सामान्य पैरामीटर, lag_ratio से अक्षर एक के बाद एक खींचे गए

एक ही Text `Animation` के पूरे सामान्य पैरामीटर लेता है: `lag_ratio=0.3` अक्षरों में क्रमिक अंतराल लाता है और उन्हें एक के बाद एक प्रकट करता है, और बाकी को एक-एक करके नाम दिया गया है।

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Create", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक Write करें

        l1 = Text("Create(mobject, lag_ratio=0.3, introducer=True,",
                  font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.1, rate_func=smooth, remover=False, ...)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो-पंक्ति "Create" सिग्नेचर लेबल
        obj1 = Text("Create", font_size=52, color=BLUE).next_to(lab1, DOWN, buff=0.7)   # स्ट्रोक दर स्ट्रोक खींचे जाने वाले अक्षर
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(
            Create(obj1,                               # पैरामीटर "mobject"
                   lag_ratio=0.3,                      # पैरामीटर "lag_ratio": अक्षर एक के बाद एक खींचे जाते हैं
                   introducer=True,                    # पैरामीटर "introducer"
                   run_time=2.1,                       # पैरामीटर "run_time"
                   rate_func=smooth,                   # पैरामीटर "rate_func"
                   remover=False,                      # पैरामीटर "remover": खींचे जाने के बाद बना रहता है
                   name="Create(Text)",                # पैरामीटर "name"
                   suspend_mobject_updating=True,      # पैरामीटर "suspend_mobject_updating"
                   reverse_rate_function=False,        # पैरामीटर "reverse_rate_function"
                   use_override=True),                 # पैरामीटर "use_override"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह `Animation` के पूरे सामान्य पैरामीटर एक ही बार में `Create` को पास करता है; विशेष रूप से `lag_ratio=0.3` पर ध्यान दें।

- `lag_ratio=0.3`: Text का हर अक्षर 30% क्रमिक अंतराल के साथ बारी-बारी से खींचा जाता है (डिफ़ॉल्ट `1.0` एक के बाद एक है, और `0` सभी स्ट्रोक एक साथ बढ़ाता है)।
- `rate_func=smooth`: अंत में easing होती है।
- `remover=False`: खींचे जाने के बाद अक्षर स्क्रीन पर रहते हैं।
- `introducer=True`: खेलने से पहले ऑब्जेक्ट को हाथ से दृश्य में जोड़ने की जरूरत नहीं।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-create.mp4" controls width="560"></video>

### `Write`

```python
Write(mobject, rate_func=linear, reverse=False, run_time=None, lag_ratio=None, **kwargs)
```

`Write(DrawBorderThenFill) ← DrawBorderThenFill(Animation)` को इनहेरिट करता है। यह "handwriting / hand drawing" का अनुकरण करता है: पहले outline पर स्ट्रोक, फिर fill, स्ट्रोक दर स्ट्रोक प्रकट होता हुआ — सबसे अधिक उपयोग होने वाला प्रवेश एनिमेशन; `Text`, `Tex`, `MathTex` और कोई भी `VMobject` सभी काम करते हैं।

डिफ़ॉल्ट rate `linear` है। `run_time` और `lag_ratio` दोनों का डिफ़ॉल्ट `None` है और ऑब्जेक्ट की जटिलता से स्वचालित रूप से चुने जाते हैं (`length < 15` होने पर `run_time=1`, अन्यथा `2`; `lag_ratio = min(4/length, 0.2)`); इन्हें स्पष्ट रूप से पास करें और आपके दिए मान प्रभावी होंगे। `reverse=True` इसे "writing backwards" में बदल देता है और स्वचालित रूप से `remover=True`, `introducer=False` सेट करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | —(आवश्यक) | लिखकर निकालने के लिए ऑब्जेक्ट |
| `rate_func` | `Callable` | `linear` | **बदलना अनुशंसित नहीं**: स्थिर गति ही handwriting के अनुभव से मेल खाती है |
| `reverse` | `bool` | `False` | `True` उल्टे क्रम में लिखता है और डिफ़ॉल्ट रूप से `remover=True` हो जाता है (लिखे जाने के बाद हटा दिया जाता है) |
| `run_time` | `float \| None` | `None` | कोई भी धनात्मक संख्या **स्वीकार करता है**; न पास करने पर लंबाई से `1` या `2` चुना जाता है |
| `lag_ratio` | `float \| None` | `None` | `0`~`1` **स्वीकार करता है**; न पास करने पर यह `min(4/max(1,length), 0.2)` होता है |
| rest | — | — | `Animation` सामान्य पैरामीटर + `DrawBorderThenFill` के `stroke_width=2`/`stroke_color=None` |

> **लौटाता है**: एक `Write` इंस्टेंस।

#### उदाहरण: स्थिर-गति linear handwriting जो स्वचालित run_time / lag_ratio को override करता है

"Hello Manim" को `Write` से लिखा जाता है, जिसमें `run_time=1.5` / `lag_ratio=0.2` लंबाई-आधारित डिफ़ॉल्ट को override करते हैं।

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WriteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-Write", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक Write करें

        l3 = Text("Write(vmobject, rate_func=linear, reverse=False,",
                  font_size=30, color=GREY_B)
        l4 = Text("        run_time=2.4, lag_ratio=0.2, stroke_width=2, ...)",
                  font_size=30, color=GREY_B)
        lab2 = VGroup(l3, l4).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो-पंक्ति "Write" सिग्नेचर लेबल
        obj2 = Text("Hello Manim", font_size=48, color=GREEN).next_to(lab2, DOWN, buff=0.7)   # लिखा जा रहा टेक्स्ट
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(
            Write(obj2,                                # पैरामीटर "vmobject"
                  rate_func=linear,                    # पैरामीटर "rate_func": स्थिर-गति handwriting
                  reverse=False,                       # पैरामीटर "reverse": सीधे क्रम में लिखें
                  run_time=2.4,                        # पैरामीटर "run_time": स्वचालित मान को override करता है
                  lag_ratio=0.2,                       # पैरामीटर "lag_ratio": स्वचालित मान को override करता है
                  stroke_width=2,                      # पैरामीटर "stroke_width"
                  stroke_color=None),                  # पैरामीटर "stroke_color"
            run_time=2.4,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `Write(obj2, rate_func=linear, run_time=1.5, lag_ratio=0.2, ...)` पहले outline पर स्ट्रोक करता है, फिर fill करता है, और "Hello Manim" को स्ट्रोक दर स्ट्रोक लिखता है। केवल `linear` की स्थिर गति handwriting जैसी लगती है; `run_time` / `lag_ratio` स्पष्ट रूप से देने पर लंबाई-आधारित डिफ़ॉल्ट तर्क override हो जाता है (नोट देखें)।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-write.mp4" controls width="560"></video>

> नोट: जब `run_time` / `lag_ratio` पास नहीं किए जाते, तो `Write` उन्हें अक्षर-गणना से चुनता है (`length<15` → `run_time=1`, अन्यथा `2`; `lag_ratio=min(4/max(1,length), 0.2)`) — सटीक नियंत्रण के लिए इन्हें स्पष्ट रूप से पास करें; sample बिल्कुल यही करता है।

### `DrawBorderThenFill`

```python
DrawBorderThenFill(mobject, run_time=2.0, stroke_width=2, stroke_color=None,
                   rate_func=double_smooth, introducer=True, **kwargs)
```

`DrawBorderThenFill(Animation)` को इनहेरिट करता है (RTM का अपना कार्यान्वयन)। यह **दो-चरणीय एनिमेशन है जो पहले outline खींचता है, फिर fill दिखाता है**, और `Write` का सीधा parent भी है; लेकिन इसका अपना स्वचालित `lag_ratio` तर्क नहीं है और यह स्ट्रोक दर स्ट्रोक उप-विभाजन नहीं करता, इसलिए यह "fill वाली आकृति" को समग्र रूप में प्रकट कराने के लिए उपयुक्त है। RTM का अपना संस्करण **कोई type checking नहीं** करता।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | —(आवश्यक) | एनिमेट किया जा रहा vector ऑब्जेक्ट; RTM का अपना संस्करण कोई type checking नहीं करता |
| `run_time` | `float` | `2` | कुल अवधि (दोनों चरणों में साझा)। कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `rate_func` | `Callable` | `double_smooth` | दोनों में से प्रत्येक चरण को एक-एक smoothing pass मिलता है, जिससे "रुककर, फिर fill" का अनुभव मिलता है; **बदलना अनुशंसित नहीं** |
| `stroke_width` | `float` | `2` | पहले चरण में outline की चौड़ाई। कोई भी धनात्मक संख्या **स्वीकार करता है** |
| `stroke_color` | `str \| None` | `None` | outline का रंग; जब `None` हो तो ऑब्जेक्ट का अपना stroke रंग लेता है (या stroke न हो तो उसका fill रंग) |
| `introducer` | `bool` | `True` | खेलने से पहले दृश्य में जोड़ें (RTM का अपना संस्करण इसे स्पष्ट पैरामीटर बनाता है, डिफ़ॉल्ट `True`, और `False` पास किया जा सकता है) |
| rest | — | — | `Animation` सामान्य पैरामीटर |

> **लौटाता है**: एक `DrawBorderThenFill` इंस्टेंस।

#### उदाहरण: नीला stroke_width=6 outline + double_smooth रुक-रुक कर भरने वाला fill

एक नारंगी ठोस वर्ग दोनों चरणों से गुजरता है: पहले `stroke_width=6`, `stroke_color=BLUE` से मोटा outline खींचा जाता है, फिर नारंगी fill से पहले वह रुकता है।

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BorderFillDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-DrawBorderThenFill", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक Write करें

        l5 = Text("DrawBorderThenFill(vmobject, run_time=2.9,",
                  font_size=30, color=GREY_B)
        l6 = Text("    rate_func=double_smooth, stroke_width=6,",
                  font_size=30, color=GREY_B)
        l7 = Text("    stroke_color=BLUE, introducer=True)",
                  font_size=30, color=GREY_B)
        lab3 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # तीन-पंक्ति सिग्नेचर लेबल
        obj3 = (Square(side_length=1.8, color=ORANGE)
                .set_fill(ORANGE, 1.0).next_to(lab3, DOWN, buff=0.6))   # भरा हुआ नारंगी वर्ग
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(
            DrawBorderThenFill(                        # पैरामीटर "vmobject"
                obj3,
                run_time=2.9,                          # पैरामीटर "run_time"
                rate_func=double_smooth,               # पैरामीटर "rate_func": प्रत्येक चरण में एक smoothing pass
                stroke_width=6,                        # पैरामीटर "stroke_width": अधिक मोटा outline
                stroke_color=BLUE,                     # पैरामीटर "stroke_color": नीला outline
                introducer=True),                      # पैरामीटर "introducer"
            run_time=2.9,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: दो चरण — `DrawBorderThenFill` पहले वर्ग का outline `stroke_width=6` वाली नीली रेखा (`stroke_color=BLUE`) से खींचता है, `double_smooth` दोनों चरणों के बीच रुकावट लाता है, फिर नारंगी fill आता है। `Write` के विपरीत, यह स्ट्रोक दर स्ट्रोक उप-विभाजन नहीं करता; पूरा outline एक ही बार में प्रकट होता है।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-border_fill.mp4" controls width="560"></video>

### `ShowPartial` (अमूर्त आधार क्लास, सीधे उपयोग करना अनुशंसित नहीं)

```python
ShowPartial(mobject, **kwargs)
```

`ShowPartial(Animation)` को इनहेरिट करता है (**यह ManimCE क्लास है**: `ShowPartial` RTM की अपनी 39 animations की export सूची में नहीं है, इसलिए यह `real_time_manim` के top level से इम्पोर्ट किए गए बिल्ट-इन ManimCE के साथ आता है)।

यह एक **अमूर्त आधार क्लास** है, और CE में यह उन एनिमेशन का parent है जो "हर फ़्रेम में स्ट्रोक का केवल एक हिस्सा दिखाते हैं" (`Create`, `ShowPassingFlash`)। निर्माण के समय यह जाँचता है कि ऑब्जेक्ट में `pointwise_become_partial` मेथड है या नहीं, और न होने पर `TypeError` उठाता है।

इसे सीधे instantiate करने पर खेलते समय `NotImplementedError("Please use Create or ShowPassingFlash")` रिपोर्ट होता है, इसलिए **उपयोगकर्ताओं को इसे सीधे उपयोग नहीं करना चाहिए**; यहाँ इसे केवल CE पक्ष की inheritance श्रृंखला समझाने के लिए सूचीबद्ध किया गया है।

RTM के **अपने** `Create` / `ShowPassingFlash` इसके subclasses **नहीं** हैं (प्रत्येक सीधे `Animation` को इनहेरिट करता है)। RTM के अंतर्गत इसे सीधे पास करके वास्तव में चलाया जा सकता है: `real_time_manim/compat.py` `_get_bounds` को patch करता है, और Create-शैली bounds के साथ रेंडर करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `VMobject \| OpenGLVMobject \| OpenGLSurface` | —(आवश्यक) | एनिमेट किया जा रहा ऑब्जेक्ट |
| rest | — | — | `Animation` सामान्य पैरामीटर (इस क्लास में अतिरिक्त पैरामीटर नहीं हैं) |

> **लौटाता है**: एक `ShowPartial` इंस्टेंस (**इसे सीधे न चलाएँ**, `Create` / `ShowPassingFlash` का उपयोग करें)।

#### उदाहरण: अमूर्त आधार क्लास को सीधे चलाया गया, एक वृत्त उसके पथ के साथ खींचा गया

`ShowPartial(obj4, run_time=1.3, introducer=True)` का निर्माण करके एक बार चलाया जाता है ताकि वह "draw a part" प्रभाव देखा जा सके जो वह `Create` के साथ साझा करता है (RTM के अंतर्गत compat patch के कारण चलाया जा सकता है)।

```python
from real_time_manim import (
    Scene, Text, Circle, Square, VGroup,
    BLUE, GREEN, ORANGE, YELLOW, GREY_B,
    UP, DOWN,
    double_smooth, linear, smooth,
    Create, DrawBorderThenFill, FadeIn, ShowPartial, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ShowPartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-ShowPartial", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक Write करें

        l8 = Text("ShowPartial(mobject, run_time=2.1, introducer=True)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        obj4 = Circle(radius=0.7, color=GREEN).next_to(l8, DOWN, buff=0.7)   # फ़्रेम दर फ़्रेम खींचा जाने वाला वृत्त
        win.play(FadeIn(l8, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        win.play(
            ShowPartial(obj4,                          # पैरामीटर "mobject"
                        run_time=2.1,                  # पैरामीटर "run_time"
                        introducer=True),              # पैरामीटर "introducer"
            run_time=2.1,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: अमूर्त आधार क्लास `ShowPartial(obj4, run_time=1.3)` सीधे चलाई जाती है — एक हरा वृत्त उसके पथ के साथ आरंभ बिंदु से अंत बिंदु तक खींचा जाता है, जो `Create` का ही परिवार है; इसका महत्व यह है कि यह `Create` / `ShowPassingFlash` का parent है, इसलिए सामान्य कोड में इसे सीधे उपयोग नहीं करना चाहिए।

<video src="../../../en_US/03-Animations/Creation-and-Removal/assets/RTM output/01-Create-and-the-Drawing-Family-showpartial.mp4" controls width="560"></video>

---

इन्हें भी देखें: [जीवनचक्र और सामान्य पैरामीटर](../सामान्य/01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md) · [उल्टा निष्कासन](02-रिवर्स-रिमूवल-Uncreate-Unwrite-Add.md) · [उपसमुच्चय प्रकट करना](03-सबमobject-को-एक-एक-करके-प्रकट-करना-ShowIncreasingSubsets-ShowSubmobjectsOneByOne-SpiralIn.md)
