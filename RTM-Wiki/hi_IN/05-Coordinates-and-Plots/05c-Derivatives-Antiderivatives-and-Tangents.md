# अवकलज, प्रति-अवकलज और स्पर्शरेखाएँ

यह अनुभाग वक्र पर निर्देशांक रूपांतरण और कैलकुलस की तिकड़ी को समझाता है:

- `input_to_graph_point` / `input_to_graph_coords` किसी x मान को वक्र पर स्क्रीन बिंदु / डेटा निर्देशांक में बदलते हैं;
- `plot_derivative_graph` संख्यात्मक रूप से अवकलन करके `f'` खींचता है;
- `plot_antiderivative_graph` संख्यात्मक रूप से समाकलन करके `F` खींचता है;
- `slope_of_tangent` / `angle_of_tangent` किसी भी बिंदु पर स्पर्शरेखा की ढलान और कोण देते हैं।

अस्पष्ट वक्र और छेदक-रेखा समूह [प्लॉट लेबल और सहायक रेखाएँ](05b-Plot-Labels-and-Helper-Lines.md) में हैं।

> नोट: ये सभी **संख्यात्मक** विधियाँ हैं — अवकलज परिमित अंतर का उपयोग करता है और प्रति-अवकलज समलंब नियम का; कोई प्रतीकात्मक अवकलन नहीं है। `graph` पैरामीटर `ax.plot` का वापसी मान होना चाहिए, क्योंकि ये विधियाँ आंतरिक रूप से उसका प्रतिचयन फ़ंक्शन पढ़ती हैं।

## Axes.input_to_graph_point (उपनाम i2gp)

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

यह वक्र पर x पर **स्क्रीन बिंदु** (दृश्य निर्देशांक) लौटाता है; सामान्यतः `Dot` रखने या दूरियाँ निकालने के लिए उपयोग होता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` | `float` | required | इनपुट x मान |
| `graph` | `ParametricFunction \| VMobject` | required | `ax.plot` का वापसी मान |

#### उदाहरण: `i2gp` / `i2gc` से वक्र पर बिंदु लेना

ग्रिड के साथ `NumberPlane` पर `y=x²` खींचें:

- `input_to_graph_point(x=PI)` स्क्रीन बिंदु लेता है और एक पीला डॉट तथा लेबल रखता है;
- `input_to_graph_coords(x=2.0)` डेटा निर्देशांक लेता है, उन्हें वापस पढ़ता है और `(2.0, 4.0)` दिखाता है।

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # ग्रिड वाला निर्देशांक तंत्र
                         background_line_style={"stroke_opacity": 0.4})   # ग्रिड रेखाएँ धुँधली करें ताकि वे मुख्य चीज़ को न ढकें
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # परवलय y=x²
        lab = Text("i2gp(x) -> screen point   i2gc(x) -> data coords",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # विधि सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(curve), run_time=0.8)   # परवलय खींचें

        pos = ax.input_to_graph_point(x=PI, graph=curve)   # "input_to_graph_point" (उपनाम i2gp): x पर स्क्रीन बिंदु
        dot = Dot(pos, color=YELLOW)   # स्क्रीन बिंदु मिलने पर सीधे एक Dot रखें
        tag = Text("i2gp(PI)", font_size=24, color=YELLOW).next_to(dot, UR, buff=0.2)
        win.play(FadeIn(dot), FadeIn(tag), run_time=0.4)   # पीला डॉट और लेबल फ़ेड इन होते हैं

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords" (उपनाम i2gc): x पर डेटा निर्देशांक
        tag2 = Text("i2gc(2.0)=(%.1f, %.1f)" % coords,   # वापस पढ़े गए डेटा निर्देशांक दिखाएँ
                    font_size=24, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.4)   # वापस पढ़े गए डेटा निर्देशांक फ़ेड इन होते हैं
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `i2gp(PI)` सीधे वक्र पर एक बिंदु "पिन" करता है — आंतरिक रूप से यह `PI` पर वक्र का प्रतिचयित मान लेता है और स्क्रीन निर्देशांक पाने के लिए उसे `c2p` से गुज़ारता है; वापसी मान `Dot` / `next_to` को दिया जा सकता है।
- `i2gc(2.0)` उलटा रास्ता लेता है, स्क्रीन बिंदु को वापस **डेटा निर्देशांक** `(2, 4)` में बदलता है; उदाहरण इसे `%.1f` से प्रारूपित करके बिंदु के पास दिखाता है, जिससे `2²=4` सत्यापित होता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> नोट: `i2gp` दृश्य निर्देशांक लौटाता है (आप सीधे `Dot(pos)` कर सकते हैं) और `i2gc` डेटा निर्देशांक (एक `(x, y)` ट्यूपल) लौटाता है; दोनों को मिलाएँ नहीं।

## Axes.input_to_graph_coords (उपनाम i2gc)

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

यह वक्र पर x पर **डेटा निर्देशांक** `(x, y)` लौटाता है (स्क्रीन बिंदु नहीं), ताकि वक्र पर वास्तविक मान वापस पढ़े जा सकें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` | `float` | required | इनपुट x मान |
| `graph` | `ParametricFunction` | required | `ax.plot` का वापसी मान |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

यह वक्र का संख्यात्मक अवकलन करके अवकलज वक्र लौटाता है (मूल वक्र के समान फ़्रेमिंग में)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | required | जिस वक्र का अवकलन किया जा रहा है |
| `color` | `ParsableManimColor` | `GREEN` | अवकलज वक्र का रंग |
| `**kwargs` | — | — | `ParametricFunction` को भेजे जाते हैं |

#### उदाहरण: अवकलज और प्रति-अवकलज वक्र

एक ही निर्देशांक तंत्र में तीन रेखाएँ खींची जाती हैं:

- मूल फ़ंक्शन `x²` (बैंगनी);
- संख्यात्मक अवकलज `2x` (हरा, मूल बिंदु से गुज़रने वाली रेखा);
- संख्यात्मक प्रति-अवकलज `x³/3` (नारंगी, समलंब नियम 0 से x तक समाकलन करता है, `y_intercept=0`)।

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # तीनों वक्रों को घेरने वाली फ़्रेमिंग
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # मूल वक्र y=x²
        lab = Text("f=x^2   f'=2x   F=x^3/3 (y_intercept=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # विधि सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(c1), run_time=0.7)   # मूल वक्र खींचें

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": संख्यात्मक अवकलन, 2x खींचता है
        win.play(Create(c2), run_time=0.7)   # अवकलज खींचें (मूल बिंदु से गुज़रने वाली रेखा)

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": समलंब नियम 0 से x तक समाकलन करता है
                                           color=ORANGE)   # पैरामीटर "y_intercept": समाकलन स्थिरांक (y-अक्ष अंतःखंड)
        win.play(Create(c3), run_time=0.9)   # प्रति-अवकलज x³/3 खींचें
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `plot_derivative_graph(c1)` `c1` के प्रतिचयन बिंदुओं पर केंद्रीय अंतर `(f(x+h)-f(x-h))/2h` करता है; `x²` का अवकलज ठीक मूल बिंदु से गुज़रने वाली रेखा `2x` है।
- `plot_antiderivative_graph(c1, y_intercept=0)` समलंब नियम से 0 से प्रत्येक x तक समाकलन करता है। `y_intercept` समाकलन स्थिरांक है — इसे `0.5` कर दें तो पूरी नारंगी रेखा समानांतर रूप से 0.5 ऊपर खिसक जाएगी।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> नोट:
>
> - अवकलज और प्रति-अवकलज दोनों **संख्यात्मक** परिणाम हैं, इसलिए जहाँ वक्र तीव्र या असंतत है वहाँ त्रुटियाँ होती हैं।
> - `plot_antiderivative_graph` का समाकलन सदैव न्यूनतम x से शुरू होता है; `y_intercept` केवल उसे ऊर्ध्वाधर रूप से खिसकाता है।

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

यह वक्र का समलंब नियम से संख्यात्मक समाकलन करके प्रति-अवकलज वक्र लौटाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | required | जिस वक्र का समाकलन किया जा रहा है |
| `y_intercept` | `float` | `0` | समाकलन स्थिरांक (y-अक्ष अंतःखंड) |
| `samples` | `int` | `50` | समाकलन प्रतिचयनों की संख्या; जितनी अधिक, उतना सटीक और धीमा |
| `use_vectorized` | `bool` | `False` | यदि फ़ंक्शन सरणी इनपुट स्वीकार करता है तो गति के लिए `True` करें |
| `**kwargs` | — | — | `ParametricFunction` को भेजे जाते हैं |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

यह वक्र पर x पर स्पर्शरेखा की ढलान लौटाता है (एक संख्यात्मक अंतर), जिसे सीधे `Line` को देकर स्पर्शरेखा खींची जा सकती है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` | `float` | required | स्पर्श बिंदु का x |
| `graph` | `ParametricFunction` | required | लक्ष्य वक्र |
| `**kwargs` | — | — | अंतर्निहित अंतर को भेजे जाते हैं (जैसे `dx`) |

#### उदाहरण: `slope_of_tangent` + `angle_of_tangent` से गतिशील स्पर्शरेखा

कोमल परवलय `f=0.25x²+1` पर x=-2/0/2 पर तीन स्पर्शरेखाएँ खींची जाती हैं:

- `slope_of_tangent` ढलान देता है, दोनों अंत बिंदु 1.6 की अर्ध-लंबाई से बढ़ाकर निकाले जाते हैं, और उन्हें जोड़कर हरा स्पर्शरेखा खंड बनाया जाता है;
- `angle_of_tangent` का पाठ्यांक (रेडियन में) स्पर्श बिंदु के पास ढलान के साथ दिखाया जाता है।

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # कोमल परवलय की फ़्रेमिंग
        f = lambda x: 0.25 * x**2 + 1   # अधिक कोमल परवलय, ताकि स्पर्शरेखाएँ बहुत तीव्र न हों
        curve = ax.plot(f, color=PURPLE_B)   # मूल वक्र
        lab = Text("slope_of_tangent(x) + angle_of_tangent(x)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # विधि सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(curve), run_time=0.8)   # वक्र खींचें

        for x0, side in ((-2, DL), (0, UP), (2, DR)):   # तीन स्थानों पर स्पर्शरेखा खींचें
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": स्पर्शरेखा की ढलान, संख्यात्मक रूप से
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": स्पर्शरेखा और x अक्ष के बीच का कोण (रेडियन)
            p = ax.c2p(x0, f(x0))   # स्पर्श बिंदु
            half = 1.6   # स्पर्शरेखा की आधी लंबाई (डेटा इकाइयों में)
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # ढलान से दोनों अंत बिंदु बढ़ाकर निकालें
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # स्पर्शरेखा खंड
            tag = Text("x=%+d  slope=%.1f  ang=%.2frad" % (x0, s, ang),   # ढलान और कोण साथ में दिखाएँ
                       font_size=20, color=GREY_B).next_to(p, side, buff=0.25)
            win.play(Create(tline), FadeIn(tag), run_time=0.5)   # स्पर्शरेखा और पाठ्यांक प्रवेश करते हैं
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: स्पर्शरेखा खंड **हाथ से बनाया** गया है। `slope_of_tangent` से ढलान `s` मिलने के बाद, कोड डेटा निर्देशांक में स्पर्श बिंदु से `half=1.6` बाएँ और दाएँ बढ़ाकर अंत बिंदु निकालता है (`y = f(x0) + s·Δx`), फिर `c2p` से स्क्रीन बिंदुओं में बदलकर उन्हें `Line` में जोड़ता है; `angle_of_tangent` रेडियन (`atan(s)`) लौटाता है और ढलान के साथ पाठ्यांक पाठ में डाल दिया जाता है।

x=0 पर ढलान 0 है और स्पर्शरेखा क्षैतिज है; x=±2 पर दोनों सममित और विपरीत हैं।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> नोट:
>
> - `slope_of_tangent` **डेटा ढलान** (dy/dx) लौटाता है; इसे डेटा निर्देशांक बढ़ाकर निकालने के लिए सीधे उपयोग करना ठीक है, पर इसे स्क्रीन ढलान के रूप में उपयोग न करें (x/y पैमाने भिन्न होने पर यह तिरछा हो जाता है)।
> - `angle_of_tangent` रेडियन में है।

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

यह x पर वक्र की स्पर्शरेखा और x अक्ष के बीच का कोण (रेडियन में) लौटाता है, `atan(slope_of_tangent(x))`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` | `float` | required | स्पर्श बिंदु का x |
| `graph` | `ParametricFunction` | required | लक्ष्य वक्र |
| `dx` | `float` | `1e-8` | अंतर चरण |

---

इन्हें भी देखें: [फ़ंक्शन ग्राफ़](05-Function-Graphs.md) · [प्लॉट लेबल और सहायक रेखाएँ](05b-Plot-Labels-and-Helper-Lines.md) · [क्षेत्रफल और रीमैन आयत](06-Areas-and-Riemann-Rectangles.md)