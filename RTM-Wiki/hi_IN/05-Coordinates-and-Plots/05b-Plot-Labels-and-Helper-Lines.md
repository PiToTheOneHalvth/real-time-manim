# प्लॉट लेबल और सहायक रेखाएँ

यह अनुभाग बताता है कि `ax.plot` से खींचे गए वक्र को कैसे एनोटेट और सहायता दी जाए:

- `plot_implicit_curve` इम्प्लिसिट वक्र `f(x,y)=0` खींचता है;
- `get_graph_label` / `get_T_label` वक्र पर लेबल और त्रिभुज मार्कर लगाते हैं;
- `get_vertical_lines_to_graph` x-अक्ष से वक्र तक लंबवत डैश्ड रेखाएँ खींचता है;
- `get_secant_slope_group` Δx / Δy / सेकेंट-रेखा समूह बनाता है।

स्पर्श रेखाएँ और अवकलज [अवकलज, प्रतिअवकलज और स्पर्श रेखाएँ](05c-Derivatives-Antiderivatives-and-Tangents.md) में हैं।

> नोट: ये सभी मेथड `Axes` (और `NumberPlane` जैसे उपवर्गों) के अंतर्गत आते हैं, इसलिए पहले निर्देशांक तंत्र होना आवश्यक है। साथ ही, `graph` पैरामीटर `ax.plot(...)` का रिटर्न मान होना चाहिए, क्योंकि मेथड आंतरिक रूप से इसका सैंपलिंग फ़ंक्शन पढ़ते हैं।

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

यह `f(x, y) = 0` का लेवल वक्र निकालता है और एक `ImplicitFunction` लौटाता है। एक क्वाडट्री सैंपलिंग क्षेत्र को पुनरावर्ती रूप से उपविभाजित करता है; `min_depth` न्यूनतम रिकर्शन गहराई है और `max_quads` उपविभाजन ब्लॉकों की अधिकतम संख्या है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | आवश्यक | उदा. `lambda x, y: x**2 + y**2 - 4`, शून्य लेवल वक्र निकालने के लिए |
| `min_depth` | `int` | `5` | न्यूनतम क्वाडट्री गहराई; यह जितनी छोटी होगी, उतना ही तेज़ और कम सटीक |
| `max_quads` | `int` | `1500` | उपविभाजन ब्लॉकों की अधिकतम संख्या, ताकि कोई पैथोलॉजिकल फ़ंक्शन अत्यधिक बढ़ने से रुके |
| `**kwargs` | — | — | वक्र को पास किए जाते हैं (`color`, `stroke_width`…) |

#### उदाहरण: `plot_implicit_curve` से इम्प्लिसिट वृत्त खींचना

निर्देशांक तंत्र की फ़्रेमिंग त्रिज्या 2 से मेल खाती है (`x_range=[-3,3]`, `y_range=[-2,2]`), और `x²+y²-4=0` का लेवल वक्र त्रिज्या 2 का वृत्त है।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # रेंज त्रिज्या 2 से मेल खाती है
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": f(x,y)=0 का लेवल वक्र
                                        color=TEAL)   # x²+y²=4, अर्थात् त्रिज्या 2 का वृत्त
        lab = Text("plot_implicit_curve(x^2+y^2-4=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(circle), run_time=1.2)   # इम्प्लिसिट वृत्त खींचें
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `plot_implicit_curve` को x रेंज की आवश्यकता नहीं होती। फ़्रेमिंग क्षेत्र के भीतर यह `f(x,y)` पर क्वाडट्री उपविभाजन चलाता है, जिन ब्लॉकों का चिह्न बदलता है उन्हें `min_depth` तक आधा करता जाता है, और फिर सीमा बिंदुओं को जोड़कर लेवल वक्र बनाता है। ध्यान दें कि फ़्रेमिंग (`x_range` / `y_range`) पूरे वक्र को घेर सके, अन्यथा केवल दिखाई देने वाला भाग खींचा जाएगा।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> नोट:
>
> - `plot_implicit_curve` केवल निर्देशांक तंत्र के फ़्रेमिंग क्षेत्र के भीतर मूल्यांकन करता है; फ़्रेमिंग के बाहर का वक्र भाग नहीं खींचा जाता।
> - यह एक `ImplicitFunction` लौटाता है, जिसे `get_area` / `plot_derivative_graph` जैसे उन मेथड को **पास नहीं** किया जा सकता जिन्हें विश्लेषिक फ़ंक्शन चाहिए।

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

यह वक्र पर दिए गए `x_val` पर लेबल लगाता है (डिफ़ॉल्ट रूप से `MathTex` के रूप में रेंडर होता है), और वैकल्पिक रूप से उसी समय वक्र पर एक बिंदु भी जोड़ता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | आवश्यक | `ax.plot` का रिटर्न मान |
| `label` | `float \| str \| VMobject` | `"f(x)"` | लेबल सामग्री (स्ट्रिंग `MathTex` के माध्यम से रेंडर होती है) |
| `x_val` | `float \| None` | `None` → वक्र का मध्यबिंदु | वह x जहाँ लेबल बैठता है |
| `direction` | `Sequence[float]` | `RIGHT` | बिंदु के सापेक्ष लेबल की दिशा, उदा. `DL` (नीचे-बाएँ) |
| `buff` | `float` | `MED_SMALL_BUFF` | लेबल और बिंदु के बीच की स्पेसिंग |
| `color` | `ParsableManimColor \| None` | `None` → वक्र का रंग | लेबल का रंग |
| `dot` | `bool` | `False` | क्या वक्र पर एक बिंदु भी जोड़ना है |
| `dot_config` | `dict \| None` | `None` | बिंदु का config (`radius`, `color`…) |

#### उदाहरण: `get_graph_label` + `get_T_label` से वक्र लेबल

परवलय `y=x²` पर दो प्रकार के एनोटेशन दिखाए गए हैं:

- `get_graph_label(x_val=-2, direction=DL, dot=True)` नीचे-बाएँ "x²" लेबल लगाता है और एक बिंदु जोड़ता है;
- `get_T_label(x_val=4, label="x-value")` x=4 पर त्रिभुज + लंबवत रेखा + टेक्स्ट का मार्कर समूह बनाता है।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-4, 4, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # परवलय फ़्रेमिंग
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # परवलय y=x²
        lab = Text("get_graph_label(x_val=-2) + get_T_label(x_val=4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(curve), run_time=0.8)   # परवलय खींचें

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": वक्र पर x=-2 पर लेबल लगाएँ
                                   direction=DL, dot=True)   # पैरामीटर "dot": वक्र पर एक बिंदु भी जोड़ें
        win.play(FadeIn(label), run_time=0.5)   # लेबल और बिंदु फ़ेड-इन होते हैं

        t_label = ax.get_T_label(x_val=4, graph=curve,   # "get_T_label": x=4 पर मार्कर समूह
                                 label="x-value")   # त्रिभुज + लंबवत रेखा + टेक्स्ट लेबल
        win.play(FadeIn(t_label), run_time=0.5)   # T मार्कर समूह फ़ेड-इन होता है
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: दोनों एनोटेशन "पहले कंस्ट्रक्ट करें, बाद में play करें" वाले हैं।

- `get_graph_label` लेबल को `MathTex("x^2")` से बनाता है और फिर वक्र पर x=-2 वाले बिंदु पर `next_to` करता है; `direction=DL` प्लेसमेंट दिशा सेट करता है और `dot=True` वक्र पर एक बिंदु भी जोड़ देता है।
- `get_T_label` एक `VGroup` (त्रिभुज + x-अक्ष से वक्र तक खींची गई लंबवत रेखा + टेक्स्ट) लौटाता है, और एक `FadeIn` पूरे समूह को स्क्रीन पर ले आता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> नोट:
>
> - `get_graph_label` का `label` `MathTex` से होकर जाता है (डिफ़ॉल्ट रूप से असली LaTeX; जब `real-time-manim[typst]` एक्स्ट्रा इंस्टॉल हो और `RTM_TYPST=0` सेट न हो तो Typst बैकएंड द्वारा कंपाइल किया जाता है), इसलिए `x²` के बजाय `x^2` लिखें।
> - `get_T_label` का त्रिभुज x-अक्ष पर और टेक्स्ट रेखा के पास बैठता है; उनके `color` अलग-अलग हैं और `triangle_color` / `label_color` से नियंत्रित होते हैं।

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

यह पूरा मार्कर समूह "x-अक्ष पर त्रिभुज + लंबवत रेखा + टेक्स्ट लेबल" बनाता है, जिसका उपयोग सामान्यतः किसी x मान के संगत वक्र बिंदु की ओर संकेत करने के लिए होता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_val` | `float` | आवश्यक | वह x जहाँ मार्कर बैठता है |
| `graph` | `ParametricFunction` | आवश्यक | जिस वक्र तक लंबवत रेखा खींची जाती है |
| `label` | `float \| str \| Mobject \| None` | `None` → कोई टेक्स्ट नहीं | टेक्स्ट लेबल (स्ट्रिंग `MathTex` के माध्यम से जाती है) |
| `label_color` | `ParsableManimColor \| None` | `None` | टेक्स्ट का रंग |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | त्रिभुज का आकार |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | त्रिभुज का रंग |
| `line_func` | `type[Line]` | `Line` | लंबवत रेखा का प्रकार; इसे `DashedLine` में बदला जा सकता है |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | लंबवत रेखा का रंग |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

`(x, f(x))` पर यह एक समूह बनाता है: Δx क्षैतिज खंड + Δy लंबवत खंड + वैकल्पिक टेक्स्ट लेबल + सेकेंट रेखा; "सेकेंट ढलान = Δy/Δx" समझाते समय इसे सीधे उपयोग करें।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x` | `float` | आवश्यक | सेकेंट का प्रारंभिक x |
| `graph` | `ParametricFunction` | आवश्यक | लक्ष्य वक्र |
| `dx` | `float \| None` | `None` → x-अक्ष की लंबाई का 10% | क्षैतिज वृद्धि |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | Δx खंड का रंग |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → `dx` जैसा ही | Δy खंड का रंग |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | खंडों के पास टेक्स्ट लेबल |
| `include_secant_line` | `bool` | `True` | क्या सेकेंट रेखा स्वयं शामिल करनी है |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | सेकेंट रेखा का रंग |
| `secant_line_length` | `float` | `10` | सेकेंट रेखा की लंबाई (दृश्य इकाइयाँ) |

#### उदाहरण: `get_vertical_lines_to_graph` + सेकेंट समूह

पहले `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` सैंपलिंग स्थितियाँ दिखाने के लिए x-अक्ष से वक्र तक 9 समान दूरी वाली धूसर लंबवत डैश्ड रेखाएँ खींचता है; फिर `FadeOut` उन्हें हटा देता है, और अंत में x=2 पर Δx=1 वाला सेकेंट समूह बनाया जाता है।

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखकर दिखाएँ

        ax = Axes(x_range=[-1, 5, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # परवलय फ़्रेमिंग
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # परवलय y=x²
        lab = Text("get_vertical_lines_to_graph(9) + secant(dx=1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # पैरामीटर सारांश लेबल
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # निर्देशांक तंत्र और लेबल साथ में प्रवेश करते हैं
        win.play(Create(curve), run_time=0.8)   # परवलय खींचें

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 4],   # "get_vertical_lines_to_graph": लंबवत डैश्ड रेखाएँ समान रूप से वक्र तक खींचें
                                                num_lines=9, color=GREY)   # पैरामीटर "num_lines": डैश्ड रेखाओं की संख्या
        win.play(Create(vlines), run_time=0.6)   # लंबवत डैश्ड रेखा समूह खींचें
        win.play(FadeOut(vlines), run_time=0.3)   # सेकेंट समूह के लिए जगह बनाने हेतु डैश्ड रेखाएँ हटाएँ

        group = ax.get_secant_slope_group(x=2.0, graph=curve, dx=1.0,   # "get_secant_slope_group": Δx क्षैतिज रेखा + Δy लंबवत रेखा + सेकेंट रेखा एक समूह के रूप में
                                          dx_label="dx", dy_label="dy",   # पैरामीटर "dx_label"/"dy_label": रेखाओं के पास लेबल
                                          secant_line_color=GREEN, secant_line_length=4)   # पैरामीटर "secant_line_color"/"secant_line_length": सेकेंट रेखा शैली
        win.play(FadeIn(group), run_time=0.8)   # सेकेंट समूह फ़ेड-इन होता है
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है:

- `get_vertical_lines_to_graph` `x_range=[0,4]` के भीतर समान दूरी पर `num_lines=9` रेखाएँ लेता है, प्रत्येक को x-अक्ष से वक्र तक लंबवत खींचा जाता है (`**kwargs` शैली पास करता है, उदा. `color=GREY`)।
- `get_secant_slope_group(x=2.0, dx=1.0)` एक `VGroup` बनाता है — क्षैतिज खंड [2,3], लंबवत खंड [f(2),f(3)], "dx"/"dy" टेक्स्ट और हरी सेकेंट रेखा — और `FadeIn` पूरे समूह को स्क्रीन पर ले आता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> नोट:
>
> - `get_secant_slope_group` का `secant_line_length` **दृश्य इकाइयों** में है, डेटा इकाइयों में नहीं; इसे छोटा मान (उदा. 4) दें ताकि यह स्क्रीन से बाहर न निकले।
> - `dx_label` / `dy_label` `MathTex` से होकर जाते हैं।

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

यह सैंपलिंग स्थितियाँ चिह्नित करने के लिए x-अक्ष से वक्र तक समान रूप से लंबवत डैश्ड रेखाएँ खींचता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | आवश्यक | लक्ष्य वक्र |
| `x_range` | `Sequence[float] \| None` | `None` → वक्र की पूरी रेंज | `[x_min, x_max]`, वह अंतराल जिस पर खंड फैलाए जाते हैं |
| `num_lines` | `int` | `20` | रेखाओं की संख्या |
| `**kwargs` | — | — | प्रत्येक `DashedLine` को पास किए जाते हैं (`color`, `stroke_width`…) |

---

इन्हें भी देखें: [फ़ंक्शन ग्राफ़](05-Function-Graphs.md) · [अवकलज, प्रतिअवकलज और स्पर्श रेखाएँ](05c-Derivatives-Antiderivatives-and-Tangents.md) · [क्षेत्रफल और रीमैन आयत](06-Areas-and-Riemann-Rectangles.md)