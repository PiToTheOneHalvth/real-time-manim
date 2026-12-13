# क्षेत्रफल और Riemann आयत

यह अनुभाग वक्र के नीचे के क्षेत्रफल और समाकलन सन्निकटन को समाहित करता है:

- `get_area` वक्र से x अक्ष तक (या किसी अन्य वक्र तक) भरा हुआ क्षेत्रफल बनाता है;
- `get_riemann_rectangles` Riemann-योग आयत समूह (बाएँ / दाएँ / मध्यबिंदु सैंपलिंग) बनाता है।

स्पर्शरेखाएँ और अवकलज [अवकलज, प्रतिअवकलज और स्पर्शरेखाएँ](05c-अवकलज-प्रति-अवकलज-और-स्पर्शरेखाएँ.md) में हैं।

> नोट:
>
> - दोनों विधियों के लिए आवश्यक है कि `graph`, `ax.plot` का रिटर्न मान हो; आंतरिक रूप से वे इसका सैंपलिंग फ़ंक्शन और `t_min` / `t_max` पढ़ती हैं।
> - क्षेत्रफल का चिह्न स्वचालित रूप से संभाला जाता है — जब वक्र x अक्ष के नीचे हो, `get_riemann_rectangles` ऋणात्मक क्षेत्रफल दिखाने के लिए रंग उलट देता है।

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

यह `x_range` के भीतर वक्र के नीचे के क्षेत्रफल (या दो वक्रों के बीच के क्षेत्रफल) को निरूपित करने वाला एक `Polygon` लौटाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | आवश्यक | लक्ष्य वक्र |
| `x_range` | `tuple[float, float] \| None` | `None` → वक्र की पूरी सीमा | क्षेत्रफल का x अंतराल |
| `color` | एकल रंग / रंग अनुक्रम | `(BLUE, GREEN)` | एक सूची x के अनुदिश ग्रेडिएंट बनाती है |
| `opacity` | `float` | `0.3` | फ़िल अपारदर्शिता |
| `bounded_graph` | `ParametricFunction \| None` | `None` | ऊपरी सीमा वक्र; एक बार दिए जाने पर, क्षेत्रफल दोनों वक्रों के **बीच** होता है |
| `**kwargs` | — | — | `Polygon` को पास किया जाता है |

#### उदाहरण: `get_area` के साथ वक्र के नीचे का क्षेत्रफल

परवलय `0.5x²-0.5` पर बारी-बारी से दो प्रकार के क्षेत्रफल प्रदर्शित किए गए हैं:

- पहले `[0,2]` से x अक्ष तक हरा ग्रेडिएंट क्षेत्रफल;
- इसे हटाने के बाद, रेखा `y=3` जोड़ी जाती है और `bounded_graph` का दो-वक्रों-के-बीच वाला क्षेत्रफल प्रदर्शित किया जाता है।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # टिक संख्याओं वाला निर्देशांक तंत्र
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # परवलय
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(quad), run_time=0.7)   # परवलय बनाएँ

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": वक्र के नीचे से x अक्ष तक का क्षेत्रफल
                           color=(GREEN_B, GREEN_D), opacity=1)   # पैरामीटर "color"/"opacity": एकल रंग, ग्रेडिएंट सूची और अपारदर्शिता
        win.play(FadeIn(area), run_time=0.6)   # हरा ग्रेडिएंट क्षेत्रफल फ़ेड इन होता है
        win.play(FadeOut(area), run_time=0.3)   # दो-वक्रों-के-बीच वाले डेमो के लिए जगह बनाने हेतु इसे हटाएँ

        bound = ax.plot(lambda x: 3, color=RED)   # दूसरा वक्र y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area" और "bounded_graph": दोनों वक्रों के बीच का क्षेत्रफल
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.4)   # ऊपरी सीमा रेखा बनाएँ
        win.play(FadeIn(area2), run_time=0.6)   # दोनों रेखाओं के बीच का क्षेत्रफल फ़ेड इन होता है
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- पहले `get_area` को `bounded_graph` नहीं दिया गया है, इसलिए क्षेत्रफल वक्र और x अक्ष के बीच का है; रंग सूची `color=(GREEN_B, GREEN_D)` पास करने से x के अनुदिश ग्रेडिएंट बनता है, और `opacity=1` इसे ठोस बनाता है।
- दूसरे में पहले ऊपरी सीमा `y=3` बनाई जाती है, फिर `bounded_graph=bound` समाकलन क्षेत्र को दोनों वक्रों के बीच (नीचे वक्र, ऊपर रेखा) बदल देता है, और `opacity=0.6` थोड़ी पारदर्शिता बनाए रखता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> नोट:
>
> - `bounded_graph` को `graph` के **ऊपर** होना चाहिए, अन्यथा क्षेत्रफल ऋणात्मक हो जाता है और दिशा उलट जाती है।
> - `get_area` एक `Polygon` लौटाता है, जिसे `FadeIn` / `Transform` एनिमेशन में लपेटा जा सकता है।

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

यह Riemann-योग आयत समूह (एक `VGroup`) उत्पन्न करता है, जिसे `dx` द्वारा सेलों में विभाजित किया जाता है और ऊँचाइयाँ `input_sample_type` के अनुसार सैंपलिंग से निर्धारित होती हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | आवश्यक | सन्निकटित किया जा रहा वक्र |
| `x_range` | `Sequence[float] \| None` | `None` → वक्र की पूरी सीमा | वह अंतराल जिस पर आयत फैलाए जाते हैं |
| `dx` | `float` | `0.1` | आयत की चौड़ाई (डेटा इकाइयाँ) |
| `input_sample_type` | `str` | `"left"` | सैंपल बिंदु: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | आयत की स्ट्रोक चौड़ाई |
| `stroke_color` | `ParsableManimColor` | `BLACK` | स्ट्रोक रंग |
| `fill_opacity` | `float` | `1` | फ़िल अपारदर्शिता |
| `color` | रंग / रंग अनुक्रम | `(BLUE, GREEN)` | एकल रंग या ग्रेडिएंट (स्थिति के अनुसार इंटरपोलेट किया गया) |
| `show_signed_area` | `bool` | `True` | जब वक्र x अक्ष के नीचे हो तो ऋणात्मक क्षेत्रफल दिखाने के लिए रंग उलट देता है |
| `bounded_graph` | `ParametricFunction \| None` | `None` | दो वक्रों के बीच Riemann आयत |
| `blend` | `bool` | `False` | क्या पड़ोसी आयत अपने रंग मिलाते हैं |
| `width_scale_factor` | `float` | `1.001` | आयत की चौड़ाई के लिए बारीक-ट्यूनिंग फ़ैक्टर (स्ट्रोक पर सीम हटाने हेतु) |

#### उदाहरण: `get_riemann_rectangles` के साथ Riemann-योग सन्निकटन

एक ही परवलय के लिए आयतों के दो संस्करण बनाए गए हैं:

- `dx=0.25` बाएँ-छोर सैंपलिंग (पीला, ऋणात्मक क्षेत्रफल का रंग स्वचालित रूप से उलटा हुआ);
- उन्हें हटाने के बाद, `dx=0.5` मध्यबिंदु सैंपलिंग + एक `(BLUE, GREEN)` ग्रेडिएंट।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # टिक संख्याओं वाला निर्देशांक तंत्र
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # जिस परवलय का सन्निकटन किया जा रहा है
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(quad), run_time=0.7)   # परवलय बनाएँ

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": Riemann-योग आयत समूह
                                          dx=0.25,   # पैरामीटर "dx": आयत की चौड़ाई
                                          input_sample_type="left",   # पैरामीटर "input_sample_type": बाएँ-छोर सैंपलिंग
                                          color=YELLOW)   # पैरामीटर "color": एकल-रंग फ़िल (ऋणात्मक क्षेत्रफल का रंग स्वचालित रूप से उलटा हुआ)
        win.play(FadeIn(rects), run_time=0.6)   # बाएँ-छोर वाले आयत फ़ेड इन होते हैं
        win.play(FadeOut(rects), run_time=0.3)   # उन्हें हटाएँ और मध्यबिंदु सैंपलिंग पर स्विच करें

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # अधिक चौड़ा, इसलिए आयत कम हैं
                                           input_sample_type="center",   # मध्यबिंदु सैंपलिंग
                                           color=(BLUE, GREEN))   # बहु-रंग सूची: ग्रेडिएंट स्वचालित रूप से बनता है
        win.play(FadeIn(rects2), run_time=0.6)   # मध्यबिंदु + ग्रेडिएंट वाले आयत फ़ेड इन होते हैं
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `dx=0.25` `[-2.5, 2.5]` पर 20 आयत बनाता है; बाएँ-छोर सैंपलिंग का अर्थ है कि ऊँचाई प्रत्येक छोटे अंतराल के **बाएँ छोर** पर फ़ंक्शन का मान है — जहाँ वक्र x अक्ष के नीचे है वहाँ ऊँचाइयाँ ऋणात्मक होती हैं, और `show_signed_area=True` उनका रंग स्वचालित रूप से उलट देता है (नीला-हरा)।
- दूसरे संस्करण में `dx=0.5` है, संख्या आधी, और `input_sample_type="center"` मध्यबिंदु लेता है (बेहतर सन्निकटन); `color=(BLUE, GREEN)` आयतों के रंगों को स्थिति के अनुसार नीले से हरे तक ले जाता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> नोट:
>
> - `dx` जितना छोटा होगा, सन्निकटन उतना बेहतर होगा, लेकिन आयत जितने अधिक होंगे, यह उतना धीमा होगा।
> - `input_sample_type` को पूरा `"left"` / `"right"` / `"center"` के रूप में लिखा जाना चाहिए; संक्षिप्ताक्षर स्वीकार नहीं किए जाते।
> - उलटा हुआ ऋणात्मक क्षेत्रफल `show_signed_area` द्वारा नियंत्रित होता है।

---

इन्हें भी देखें: [फ़ंक्शन ग्राफ़](05-फ़ंक्शन-वक्रों-को-प्लॉट-करना-plot-और-पैरामीट्रिक-वक्र.md) · [प्लॉट लेबल और सहायक रेखाएँ](05b-प्लॉट-लेबल-और-सहायक-रेखाएँ.md) · [अवकलज, प्रतिअवकलज और स्पर्शरेखाएँ](05c-अवकलज-प्रति-अवकलज-और-स्पर्शरेखाएँ.md)
