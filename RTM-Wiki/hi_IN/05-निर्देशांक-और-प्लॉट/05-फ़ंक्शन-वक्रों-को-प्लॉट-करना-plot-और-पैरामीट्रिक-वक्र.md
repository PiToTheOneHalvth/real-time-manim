# फ़ंक्शन वक्रों को प्लॉट करना (plot और पैरामीट्रिक वक्र)

दो प्रकार के वक्र, `y = f(x)` और पैरामीट्रिक समीकरण, कैसे खींचें: `ax.plot` किसी निर्देशांक तंत्र पर सैंपल और प्लॉट करता है (यह असंततता बिंदु घोषित करने के लिए `discontinuities` का समर्थन करता है), `FunctionGraph` बिना किसी निर्देशांक तंत्र के सीधे खींचता है, और `plot_parametric_curve` Lissajous आकृतियों जैसे पैरामीट्रिक वक्र खींचता है। क्षेत्रफल/Riemann आयत [क्षेत्रफल और Riemann आयत](06-क्षेत्रफल-और-Riemann-आयत.md) में हैं, और प्लॉट लेबल 05b/05c में हैं।

> नोट: स्रोत में पुराने ट्यूटोरियल्स के `ax.get_graph(...)` या `plot_area` जैसे **कोई** उपनाम नहीं हैं; एकमात्र प्रवेश बिंदु `ax.plot(...)` है।

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

यह `x_range` के अनुदिश सैंपल करता है और `coords_to_point` के माध्यम से स्क्रीन बिंदुओं में परिवर्तित करता है, तथा एक `ParametricFunction` लौटाता है। `**kwargs` `ParametricFunction` को जाता है; नीचे दी गई तालिका की अंतिम 5 पंक्तियाँ सबसे सामान्य हैं।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | आवश्यक | उदाहरण: `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = पूरा x अक्ष | `[x_min, x_max]` या `[x_min, x_max, x_step]`; `x_step` **सैंपलिंग स्टेप** है (टिक नहीं), और जितना छोटा होगा उतना अधिक चिकना और धीमा होगा |
| `use_vectorized` | `bool` | `False` | जब फ़ंक्शन array इनपुट स्वीकार करता है तो इसे `True` पर सेट करें; बड़ी गति वृद्धि होती है |
| `colorscale` | रंग अनुक्रम / `(color, pivot)` अनुक्रम \| `None` | `None` | y मान के अनुसार ग्रेडिएंट रंगाई; **इसे `x_range` के साथ ही पास करना होगा**, अन्यथा `TypeError` उठता है |
| `colorscale_axis` | `int` | `1` | जिस अक्ष के अनुसार ग्रेडिएंट होगा: `0`=x, `1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | वक्र का रंग (`**kwargs`) |
| `discontinuities` | `Iterable[float] \| None` | `None` | असंततता बिंदुओं के x मान, उदाहरण: `[-2, 2]`; इनके बिना एक ऊर्ध्वाधर रेखा उन्हें जोड़ देती है |
| `dt` | `float` | `1e-8` | असंततता के आसपास टॉलरेंस, सामान्यतः `0.1` लिखा जाता है |
| `use_smoothing` | `bool` | `True` | स्मूदिंग करनी है या नहीं (जब बिंदु कम हों या फ़ंक्शन बहुत तीव्र ढलान वाला हो तो इसे बंद करना अधिक सटीक रहता है) |
| `stroke_width` | `float` | विरासत में प्राप्त | रेखा की चौड़ाई |

> **लौटाता है**: एक `ParametricFunction`; `graph.underlying_function` (मूल फ़ंक्शन), `graph.t_min`/`graph.t_max` (सैंपलिंग अंतराल, जिसे `get_area` आदि उपयोग करते हैं)।

#### उदाहरण: `discontinuities`/`dt` के साथ असंततताएँ घोषित करना

ऊर्ध्वाधर अनंतस्पर्शी वाला वही फ़ंक्शन दो बार खींचा जाता है: बिना घोषित असंततताओं वाला लाल संस्करण `-2` और `2` पर एक ऊर्ध्वाधर रेखा द्वारा "जोड़ दिया जाता है" (गलत तरीका), जबकि `discontinuities=[-2, 2], dt=0.1` वाला हरा संस्करण असंततताओं पर टूटता है (सही तरीका)।

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # ग्रिड वाला निर्देशांक तंत्र
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # -2 और 2 पर ऊर्ध्वाधर अनंतस्पर्शी; पहले y को ±60 तक सीमित करें: ध्रुवों के पास फ़्लोटिंग पॉइंट 1e14 जैसे विशाल मान उत्पन्न करता है जिन्हें खींचा नहीं जा सकता
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), run_time=1.3)   # निर्देशांक ग्रिड खींचें
        win.play(FadeIn(lab), run_time=0.8)   # सारांश लेबल फ़ेड इन होता है

        bad = ax.plot(f, color=RED)   # कोई असंततता बिंदु घोषित नहीं: -2 और 2 पर एक ऊर्ध्वाधर रेखा उन्हें "जोड़ देती है"
        win.play(Create(bad), run_time=1.7)   # पहले गलत तरीका देखें
        win.play(FadeOut(bad), run_time=0.9)   # गलत तरीका हटाएँ

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # पैरामीटर "discontinuities"/"dt": असंततता बिंदु और टॉलरेंस घोषित करें
                       color=GREEN, use_smoothing=False)   # पैरामीटर "use_smoothing": तीव्र ढलानों पर स्मूदिंग बंद करना अधिक सटीक है
        win.play(Create(good), run_time=2.0)   # अब सही तरीका देखें
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले लाल संस्करण "बिना कोई असंततता बिंदु घोषित किए" खींचता है — नमूने अनंतस्पर्शी के एक ओर धनात्मक और दूसरी ओर ऋणात्मक होते हैं, और एक सीधी रेखा उन्हें फ़्रेम को पार करने वाली ऊर्ध्वाधर रेखा में जोड़ देती है, जो क्लासिक गलत तरीका है। `FadeOut` द्वारा हटाए जाने के बाद, हरा संस्करण खींचा जाता है: `discontinuities=[-2, 2]` दोनों असंततता बिंदु घोषित करता है और `dt=0.1` छोड़ने की टॉलरेंस देता है, इसलिए वक्र वास्तव में असंततताओं पर टूटता है; इसके अलावा, तीव्र ढलानों पर `use_smoothing=False` Bézier स्मूदिंग को तीखे कोने को गोल करने से रोकता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> नोट:
>
> - **अनंतस्पर्शी फ़ंक्शन के y मानों पर एक ऊपरी सीमा होनी चाहिए** (उदाहरण में `max(-60, min(60, ...))`) — ध्रुव के पास फ़्लोटिंग पॉइंट `1e14` के क्रम के विशाल मान उत्पन्न करता है, और उन्हें सीधे खींचना हमेशा गलत होता है।
> - `dt` का डिफ़ॉल्ट `1e-8` बहुत छोटा है; व्यवहार में `0.1` लिखें।

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

यह बिना किसी निर्देशांक तंत्र के सीधे `y = f(x)` खींचता है (डिफ़ॉल्ट रूप से स्क्रीन की पूरी चौड़ाई में फैला हुआ), जो उन दृश्यों के लिए उपयुक्त है जिनमें कोई अक्ष नहीं दिखाया जाता, जैसे "दो फ़ंक्शनों की तुलना"।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | आवश्यक | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | सैंपलिंग अंतराल (तीसरा आइटम स्टेप है) |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | वक्र का रंग |
| `**kwargs` | — | — | `ParametricFunction` को पास किया जाता है (`discontinuities`, `use_smoothing`…) |

#### उदाहरण: कोसाइन बनाम साइन तुलना

कोई निर्देशांक तंत्र नहीं बनाया जाता; दो `FunctionGraph` सीधे ओवरले किए जाते हैं: नीला `cos(3t)` और हरा `sin(3t)`, जो स्पष्ट रूप से आधे ग्रिड सेल के फेज़ अंतर पर हैं।

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # कोसाइन वक्र
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # साइन वक्र
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # मेथड सारांश लेबल
        win.play(Create(g1), run_time=1.6)   # कोसाइन वक्र खींचें
        win.play(Create(g2), run_time=1.6)   # साइन वक्र खींचें (आधे ग्रिड सेल का फेज़ अंतर)
        win.play(FadeIn(lab), run_time=0.9)   # सारांश लेबल फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `FunctionGraph` को किसी निर्देशांक तंत्र की आवश्यकता नहीं होती — इसे `t` से `y` तक का फ़ंक्शन दें और यह रेखा खींच देता है; `x_range=[-4, 4]` सैंपलिंग अंतराल को सीमित करता है (इसके बिना पूरी स्क्रीन चौड़ाई उपयोग होती है)। दोनों रेखाएँ अलग-अलग रंगों में एक के बाद एक `Create` की जाती हैं, और आधे सेल का फेज़ अंतर एक नज़र में स्पष्ट हो जाता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> नोट: `FunctionGraph` का `x_range` **सैंपलिंग अंतराल** है, डेटा निर्देशांक नहीं (इसका निर्देशांक तंत्र से कोई संबंध नहीं है); टिक्स और ग्रिड के लिए इसके बजाय `ax.plot` उपयोग करें।

## ParametricFunction (केवल तालिका)

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

पैरामीट्रिक वक्रों के लिए अंतर्निहित क्लास: `function(t) -> (x, y, z)`। यह अपने आप Lissajous आकृतियों जैसे पैरामीट्रिक वक्र खींच सकती है, और `Axes.plot` जो लौटाता है वह भी यही है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | आवश्यक | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` या `(t_min, t_max, step)`; अनुपस्थित स्टेप `0.01` के रूप में भरा जाता है |
| `scaling` | `_ScaleBase` | `LinearBase()` | पैरामीटर स्केलिंग (लघुगणकीय अक्ष स्वतः अक्ष स्केलिंग विरासत में लेता है) |
| `dt` | `float` | `1e-8` | असंततता टॉलरेंस |
| `discontinuities` | `Iterable[float] \| None` | `None` | पैरामीटर t पर असंततता बिंदु |
| `use_smoothing` | `bool` | `True` | स्मूदिंग करनी है या नहीं |
| `use_vectorized` | `bool` | `False` | क्या पूरा t array फ़ंक्शन में पास करना है (आउटपुट आकार `[[x…],[y…],[z…]]`) |
| `**kwargs` | — | — | `VMobject` को पास किया जाता है (`color`, `stroke_width`…) |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

किसी निर्देशांक तंत्र के भीतर पैरामीट्रिक वक्र खींचता है: फ़ंक्शन **डेटा निर्देशांक** लौटाता है और आंतरिक रूप से `c2p` लागू होता है; इसे कार्डियॉइड और Lissajous आकृतियों जैसे पैरामीट्रिक समीकरणों के लिए उपयोग करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | आवश्यक | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | क्या फ़ंक्शन वेक्टराइज़ेशन का समर्थन करता है |
| `**kwargs` | — | — | `ParametricFunction` को पास किया जाता है; **`t_range` भी यहीं से पास होता है** (उदाहरण: `t_range=[0, 2*PI]`) |

#### उदाहरण: `t_range` के साथ पैरामीट्रिक समीकरण से Lissajous वक्र खींचना

वर्ग के रूप में फ़्रेम किए गए निर्देशांक तंत्र में, `np.array([sin(3t), sin(4t), 0])` Lissajous वक्र खींचता है, जिसमें `t_range=[0, TAU]` को `**kwargs` के माध्यम से पास किया जाता है।

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # वर्गाकार फ़्रेमिंग, ताकि Lissajous आकृति विकृत न हो
        curve = ax.plot_parametric_curve(   # "plot_parametric_curve": पैरामीट्रिक समीकरण से वक्र खींचें
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # पैरामीटर "t_range" **kwargs के माध्यम से पास होता है
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), run_time=1.2)   # निर्देशांक तंत्र खींचें
        win.play(Create(curve), run_time=2.3)   # Lissajous वक्र खींचें
        win.play(FadeIn(lab), run_time=0.9)   # सारांश लेबल फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `x_length=y_length=6` और `[-2,2]²` रेंज मिलकर x और y के स्केल को समान बनाते हैं, जो Lissajous आकृति को विकृत न करने की कुंजी है। फ़ंक्शन **डेटा निर्देशांक** `np.array([sin(3t), sin(4t), 0])` लौटाता है, और `plot_parametric_curve` आंतरिक रूप से `c2p` लागू करता है; `t_range=[0, TAU]` `**kwargs` के माध्यम से जाता है और `ParametricFunction` को पास किया जाता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> नोट:
>
> - `plot_parametric_curve` का फ़ंक्शन **डेटा निर्देशांक** (तीन आइटम वाला `np.array`) लौटाता है, जबकि `ParametricFunction` सीधे दृश्य निर्देशांक लौटाता है।
> - `t_range` को फ़ंक्शन के पैरामीटर में न लिखें; इसे `**kwargs` के माध्यम से पास करें।

---

इन्हें भी देखें: [2D निर्देशांक तंत्र](02-द्वि-आयामी-निर्देशांक-तंत्र-Axes.md) · [प्लॉट लेबल और सहायक रेखाएँ](05b-प्लॉट-लेबल-और-सहायक-रेखाएँ.md) · [अवकलज, प्रतिअवकलज और स्पर्शरेखाएँ](05c-अवकलज-प्रति-अवकलज-और-स्पर्शरेखाएँ.md) · [क्षेत्रफल और Riemann आयत](06-क्षेत्रफल-और-Riemann-आयत.md)
