# सदिश क्षेत्र: ArrowVectorField और VectorField

तीनों `VectorField` से विरासत में मिलते हैं: इसे `func(point) -> vector` दें और यह रंग भरने का काम संभालता है, दृश्यमान तत्व उत्पन्न करता है, और mobject को क्षेत्र के साथ आगे बढ़ाता है।

मॉड्यूल स्थिरांक `DEFAULT_SCALAR_FIELD_COLORS = [BLUE_E, GREEN, YELLOW, RED]` डिफ़ॉल्ट "परिमाण के अनुसार ग्रेडिएंट" पैलेट है; यह शीर्ष स्तर पर निर्यात नहीं होता, इसलिए इसे `from manim.mobject.vector_field import ...` से आयात करें।

RTM में कोई समर्पित सदिश-क्षेत्र रेंडरर नहीं है; यह सामान्य सदिश fallback से गुज़रता है। परीक्षण में, तीर ग्रिड, एक RK4 चरण, सतत updater प्रवाह और उप-ऑब्जेक्ट समूह बहाव सभी काम करते हैं (नीचे उदाहरण देखें)।

## ArrowVectorField — तीर ग्रिड से सदिश क्षेत्र का निरूपण

### class ArrowVectorField (RTM सामान्य सदिश fallback रेंडरिंग)

```python
ArrowVectorField(func: Callable[[np.ndarray], np.ndarray], color: ParsableManimColor | None = None, color_scheme: Callable[[np.ndarray], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, x_range: Sequence[float] = None, y_range: Sequence[float] = None, z_range: Sequence[float] = None, three_dimensions: bool = False, length_func: Callable[[float], float] = lambda norm: 0.45 * sigmoid(norm), opacity: float = 1.0, vector_config: dict | None = None, **kwargs)
```

एक नियमित ग्रिड पर `func` का नमूनाकरण करता है और `Vector` तीरों का पूरा क्षेत्र बनाता है; डिफ़ॉल्ट रूप से **तीर का रंग परिमाण के अनुसार `colors` में ग्रेडिएंट होता है** (यदि `color` दिया गया है, तो पूरा क्षेत्र एक ही रंग का होता है), और लंबाई को `length_func` से संपीड़ित किया जाता है ताकि वे बहुत लंबे न हो जाएँ। **लौटाता है** एक `ArrowVectorField` (एक `VGroup`, सीधे `self.add` करने योग्य)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `func` | `Callable[[ndarray], ndarray]` | required | क्षेत्र फ़ंक्शन: स्थिति → सदिश |
| `color` | `ParsableManimColor \| None` | `None` | यदि सेट हो, तो पूरा क्षेत्र एक ही रंग का होता है और स्थिति-आधारित रंग भरना बंद हो जाता है |
| `color_scheme` | `Callable[[ndarray], float] \| None` | `None` | सदिश → अदिश मैपिंग; डिफ़ॉल्ट `np.linalg.norm` (परिमाण) |
| `min_color_scheme_value` / `max_color_scheme_value` | `float` | `0` / `2` | पहले/अंतिम ग्रेडिएंट रंग पर मैप किए गए अदिशों की सीमा |
| `colors` | `Sequence[ParsableManimColor]` | `[BLUE_E, GREEN, YELLOW, RED]` | ग्रेडिएंट रंग सूची |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `None` | `[min, max, step]`; डिफ़ॉल्ट फ़्रेम विस्तार, step का डिफ़ॉल्ट 0.5 |
| `three_dimensions` | `bool` | `False` | 3D नमूनाकरण; यदि `z_range` दिया गया है तो स्वतः `True` हो जाता है |
| `length_func` | `Callable[[float], float]` | `0.45 * sigmoid(norm)` | वास्तविक परिमाण → प्रदर्शित लंबाई (डिफ़ॉल्ट संतृप्ति संपीड़न) |
| `opacity` | `float` | `1.0` | तीर की अपारदर्शिता |
| `vector_config` | `dict \| None` | `None` | `Vector` कंस्ट्रक्टर को पास किया जाता है (`stroke_width`, `tip_shape`, …) |
| `**kwargs` | - | - | `VectorField` को अग्रेषित किया जाता है |

अन्य सार्वजनिक विधि ⚪: `get_vector(point)` — क्षेत्र फ़ंक्शन और रंग भरने से एक अकेला तीर बनाता है (आमतौर पर स्वतः कॉल होता है)।

#### उदाहरण: ArrowVectorField कंस्ट्रक्टर पैरामीटर

एक ही क्षेत्र दो बार रेंडर किया गया। पहला खंड डिफ़ॉल्ट रंग भरने और डिफ़ॉल्ट लंबाई फ़ंक्शन का उपयोग करता है, परिमाण के अनुसार नीला→हरा→पीला→लाल ग्रेडिएंट करता है; दूसरा खंड एकल रंग के लिए `color=RED`, स्थिर रैखिक लंबाई के लिए `length_func=lambda x: x/3`, और पतले शाफ्ट के लिए `vector_config={"stroke_width": 2}` का उपयोग करता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowVectorFieldDemo(Scene):
    TUNED = False   # False डिफ़ॉल्ट रंग भरने और लंबाई फ़ंक्शन का उपयोग करता है; True एकल रंग + रैखिक लंबाई पर स्विच करता है

    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-ArrowVectorField", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ
        lab = Text(
            "color=RED, length_func=lambda x: x/3, vector_config={stroke_width:2}"
            if self.TUNED else "default: color=norm gradient, length_func=0.45*sigmoid",
            font_size=24, color=GREY_B,
        ).next_to(title, DOWN, buff=0.3)   # वर्तमान कंस्ट्रक्टर पैरामीटर दिखाएँ
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # क्षेत्र फ़ंक्शन: स्थिति -> सदिश
        if self.TUNED:
            vf = ArrowVectorField(
                func,                                   # पैरामीटर "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # नमूनाकरण ग्रिड
                color=RED,                              # पैरामीटर "color": पूरा क्षेत्र एक ही रंग का
                length_func=lambda x: x / 3,            # पैरामीटर "length_func": स्थिर रैखिक लंबाई
                vector_config={"stroke_width": 2},      # पैरामीटर "vector_config"
            )
        else:
            vf = ArrowVectorField(
                func,                                   # पैरामीटर "func"
                x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1],   # नमूनाकरण ग्रिड
            )
        vf.shift(DOWN * 0.75)   # shift the field down, so the top arrows clear the parameter caption
        win.play(FadeIn(vf), run_time=1.5)   # पूरा तीर क्षेत्र फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह `sin/cos` से एक स्थिति→सदिश क्षेत्र फ़ंक्शन बनाता है और `x∈[-4,4]`, `y∈[-2.5,2.5]` पर ग्रिड में प्रत्येक 1 इकाई पर एक तीर का नमूनाकरण करता है; `vf.shift(DOWN * 0.75)` पूरे क्षेत्र को नीचे खिसकाता है ताकि ऊपरी तीर पंक्ति हेडर कैप्शन के नीचे जगह छोड़ दे।

पहला खंड कंस्ट्रक्टर के डिफ़ॉल्ट व्यवहार का उपयोग करता है: तीर परिमाण के अनुसार नीला-हरा-पीला-लाल ग्रेडिएंट होते हैं, लंबाई sigmoid से संपीड़ित होती है।

दूसरा खंड एक साथ तीन पैरामीटर बदलता है:

- पूरा क्षेत्र लाल है;
- लंबाई रैखिक `x/3` हो जाती है, इसलिए अधिक परिमाण वाले तीर स्पष्ट रूप से लंबे होते हैं;
- शाफ्ट चौड़ाई 2 तक पतले हो जाते हैं।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-field.mp4" controls width="560"></video>

> नोट:
>
> - `color` और `colors` / `color_scheme` प्रभाव में परस्पर अनन्य हैं: एक बार `color` सेट हो जाने पर पूरा क्षेत्र एक ही रंग का होता है; स्थिति-आधारित ग्रेडिएंट वापस पाने के लिए, `color` को `None` रहने दें।
> - `length_func` को **सामान्यीकृत परिमाण** मिलता है, और इसका रिटर्न मान सीधे तीर की लंबाई के रूप में उपयोग होता है; समान-लंबाई वाले तीर बनाने के लिए इसे स्थिर फ़ंक्शन दें।

## VectorField — सदिश क्षेत्र आधार वर्ग (कुछ नहीं बनाता, केवल गति नियम प्रदान करता है)

### class VectorField (RTM सामान्य सदिश fallback रेंडरिंग)

```python
VectorField(func: Callable[[Point3D], Vector3D], color: ParsableManimColor | None = None, color_scheme: Callable[[Vector3D], float] | None = None, min_color_scheme_value: float = 0, max_color_scheme_value: float = 2, colors: Sequence[ParsableManimColor] = DEFAULT_SCALAR_FIELD_COLORS, **kwargs)
```

`ArrowVectorField` और `StreamLines` का साझा आधार वर्ग; यह स्वयं कोई दृश्यमान तत्व उत्पन्न नहीं करता। यह "mobject को क्षेत्र के साथ चलाने" के तरीकों का पूरा सेट और स्थिति-आधारित रंग भरने की व्यवस्था प्रदान करता है; पैरामीटर ऊपर की तालिका के समान हैं (ग्रिड संबंधी पैरामीटर नहीं)।

### सार्वजनिक विधियाँ

| सिग्नेचर | आवृत्ति | प्रभाव |
| --- | --- | --- |
| `nudge(mob, dt=1, substeps=1, pointwise=False) -> VectorField` | 🔴 | `mob` को RK4 के साथ क्षेत्र के साथ एक चरण धकेलता है; बड़ा `dt` अधिक दूर ले जाता है, बड़ा `substeps` अधिक सटीक होता है; `pointwise=True` बिंदु-दर-बिंदु धकेलता है (जो विकृत करता है) |
| `get_nudge_updater(speed=1, pointwise=False) -> Callable` | 🔴 | एक updater लौटाता है; mobject को क्षेत्र के साथ बहते रहने के लिए इसे `mob.add_updater(...)` को दें |
| `nudge_submobjects(dt=1, substeps=1, pointwise=False) -> VectorField` | 🟡 | अपने प्रत्येक उप-ऑब्जेक्ट को एक चरण धकेलता है |
| `start_submobject_movement(speed=1, pointwise=False) -> VectorField` | 🟡 | सभी उप-ऑब्जेक्ट को बहते रखने के लिए updater जोड़ता है; इसे दोबारा कॉल करने पर पुराना updater बदल जाता है |
| `stop_submobject_movement() -> VectorField` | 🟡 | पिछले updater को रोकता है |
| `shift_func(func, shift_vector) -> Callable` | 🟡 | स्थिर सहायक: `lambda p: func(p - shift_vector)` लौटाता है, क्षेत्र फ़ंक्शन के डोमेन का स्थानांतरण करता है |
| `scale_func(func, scalar) -> Callable` | 🟡 | स्थिर सहायक: `lambda p: func(p * scalar)` लौटाता है, क्षेत्र फ़ंक्शन के डोमेन का मापन करता है |
| `fit_to_coordinate_system(coordinate_system) -> None` | ⚪ | क्षेत्र के एंकर बिंदुओं को दिए गए निर्देशांक तंत्र में परिवर्तित करता है (**केवल एक बार कॉल करें**; उसी स्थान पर रूपांतरण करता है) |
| `get_colored_background_image(sampling_rate=5) -> Image` | ⚪ | स्थिति-रंगीन बिटमैप बनाता है (`StreamLines` इसे आंतरिक रूप से रंग भरने के लिए उपयोग करता है); एकल-रंगीन क्षेत्र त्रुटि उत्पन्न करता है |
| `get_vectorized_rgba_gradient_function(start, end, colors) -> Callable` | ⚪ | एक सदिशीकृत "अदिश सरणी → RGBA सरणी" ग्रेडिएंट फ़ंक्शन (OpenGL रेंडरर द्वारा उपयोग किया जाता है) |

### nudge / get_nudge_updater — एक-चरण धकेलना और सतत प्रवाह

`vf.nudge(dot, dt=1, substeps=20)` लाल बिंदु को RK4 के साथ क्षेत्र के साथ एक बड़ा चरण धकेलता है (**यह तुरंत उसी स्थान पर पहुँच जाता है**, कोई एनिमेशन उत्पन्न नहीं करता — विस्थापन दृश्यमान बनाने के लिए इसे `Line` एनोटेशन के साथ जोड़ें); `dot.add_updater(vf.get_nudge_updater(speed=1))` के बाद इसे सतत updater में बदलने पर, लाल बिंदु क्षेत्र रेखाओं के साथ बहता रहता है।

#### उदाहरण: एक चरण nudge और सतत updater

पृष्ठभूमि के रूप में एक अर्ध-पारदर्शी क्षेत्र; लाल बिंदु को पहले एक RK4 चरण से नई स्थिति पर धकेला जाता है (एक नारंगी रेखा इस चरण के विस्थापन को चिह्नित करती है), फिर क्षेत्र के साथ 2 सेकंड तक बहने के लिए `get_nudge_updater` जोड़ा जाता है, और अंत में `clear_updaters` इसे रोकता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NudgeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-VectorField-nudge", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ
        lab = VGroup(
            Text("vf.nudge(dot, dt=1, substeps=20)   # one RK4 step",
                 font_size=26, color=GREY_B),
            Text("dot.add_updater(vf.get_nudge_updater(speed=1))",
                 font_size=26, color=GREY_B),
            Text("red dot flows along the arrows; orange line = one step", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.3)   # दो-पंक्ति सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # क्षेत्र फ़ंक्शन
        vf = ArrowVectorField(func, x_range=[-4, 4, 1], y_range=[-3.3, 0.7, 0.8],
                              opacity=0.4)   # पृष्ठभूमि के रूप में एक अर्ध-पारदर्शी क्षेत्र
        dot = Dot(radius=0.12, color=RED).move_to([1.5, -2.2, 0])   # starting point where the arrows point up-left
        win.play(FadeIn(vf), FadeIn(dot), run_time=1.0)   # क्षेत्र और लाल बिंदु फ़ेड इन होते हैं
        start = dot.get_center().copy()   # प्रारंभिक बिंदु याद रखें
        vf.nudge(dot, dt=1, substeps=20)   # पैरामीटर "dt" / "substeps": एक बड़ा RK4 चरण (तत्काल, कोई एनिमेशन नहीं)
        step = Line(start, dot.get_center(), stroke_width=4, color=ORANGE)   # इस चरण का विस्थापन खींचें
        win.play(Create(step), run_time=0.9)   # नारंगी खंड एक-चरण विस्थापन को चिह्नित करता है
        win.play(Wait(0.8))   # 0.8 सेकंड प्रतीक्षा करें
        dot.add_updater(vf.get_nudge_updater(speed=1))   # पैरामीटर "speed": क्षेत्र के साथ सतत प्रवाह पर स्विच करें
        win.play(Wait(2.0))   # लाल बिंदु 2.0 सेकंड तक क्षेत्र के साथ बहता है
        dot.clear_updaters()   # updater हटाएँ; बिंदु रुक जाता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पृष्ठभूमि के रूप में `opacity=0.4` वाला तीर ग्रिड, `y_range=[-3.3, 0.7, 0.8]` के साथ नीचे खिसकाया गया ताकि तीन हेडर पंक्तियों के लिए जगह हो; लाल बिंदु `[1.5, -2.2]` पर है, जहाँ तीर लगातार ऊपर-बाएँ की ओर इशारा करते हैं इसलिए प्रवाह को समझना आसान है।

`vf.nudge(dot, dt=1, substeps=20)` **एकबारगी** है: बिंदु तीरों के साथ सीधे नई ऊपर-बाएँ स्थिति पर कूद जाता है, इसलिए इस चरण के विस्थापन को चिह्नित करने के लिए प्रारंभ से एक नारंगी खंड हाथ से खींचा जाता है।

फिर `add_updater(vf.get_nudge_updater(speed=1))` सतत मोड पर स्विच करता है; लाल बिंदु उन्हीं क्षेत्र रेखाओं के साथ ऊपर-बाएँ बहता रहता है (तीरों की दिशा से मेल खाते हुए और फ़्रेम से बाहर न जाते हुए), और एक ही `clear_updaters()` कॉल इसे जमा देता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-nudge.mp4" controls width="560"></video>

> नोट:
>
> - `nudge` स्वयं **कोई एनिमेशन उत्पन्न नहीं करता** (बिंदु टेलीपोर्ट हो जाता है); यदि आप प्रक्रिया दृश्यमान चाहते हैं, तो अपना `Line` एनोटेशन जोड़ें या updater पर स्विच करें।
> - `substeps=1` पर RK4 एक ही नमूने में सिमट जाता है; बड़ा `dt` आसानी से ओवरशूट करता है, इसलिए एनिमेशन आमतौर पर `dt=1, substeps=20`, एक "बड़ा तेज़ धक्का" उपयोग करते हैं।
> - सतत updater जोड़े जाने के बाद, **बिंदु तब तक चलता रहता है जब तक फ़्रेम रेंडर होता रहता है** — `clear_updaters()` हमेशा याद रखें।

### start_submobject_movement / stop_submobject_movement — समूह बहाव

किसी `ArrowVectorField` पर पूरे के रूप में `start_submobject_movement(speed=...)` कॉल करें (`StreamLines` भी वैसा ही व्यवहार करता है) और इसके प्रत्येक तीर स्वतंत्र रूप से क्षेत्र के साथ बहते हैं; `stop_submobject_movement()` उन्हें उनकी वर्तमान स्थितियों पर जमा देता है। उदाहरण क्षेत्र को नीचे खिसकाता है और `speed=0.6` इस्तेमाल करता है, जिससे बहाव कैप्शन के नीचे और फ़्रेम के अंदर रहता है।

#### उदाहरण: उप-ऑब्जेक्ट समूह बहाव

थोड़ा विरल हरा तीर ग्रिड (`y_range=[-2.6, 0.4, 1.0]`, पूरा नीचे खिसकाया गया): `start_submobject_movement(speed=0.6)` के बाद सभी तीर 2 सेकंड तक एक साथ क्षेत्र के साथ बहते हैं, फिर `stop_submobject_movement()` उन्हें जमा देता है।

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Line, ArrowVectorField,
    RED, ORANGE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT,
    Write, FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SubmobjectMoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("02-VectorField-submobjects", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ
        lab = Text("vf.start_submobject_movement(speed=0.6) ... stop_...()",
                   font_size=26, color=GREY_B).next_to(title, DOWN, buff=0.3)   # सिग्नेचर लेबल
        win.play(FadeIn(lab, shift=DOWN), run_time=0.8)   # लेबल नीचे से फ़ेड इन होता है
        func = lambda pos: np.sin(pos[1] / 2) * RIGHT + np.cos(pos[0] / 2) * UP   # क्षेत्र फ़ंक्शन
        vf = ArrowVectorField(func, x_range=[-4, 4, 1.5], y_range=[-2.6, 0.4, 1.0],
                              color=GREEN)   # थोड़ा विरल हरा तीर ग्रिड
        win.play(FadeIn(vf), run_time=1.0)   # पूरा तीर क्षेत्र फ़ेड इन होता है
        vf.start_submobject_movement(speed=0.6)   # पैरामीटर "speed": सभी तीर एक साथ क्षेत्र के साथ बहते हैं
        win.play(Wait(2.0))   # 2.0 सेकंड तक बहाव
        vf.stop_submobject_movement()   # वर्तमान स्थिति पर रोकें
        win.play(Wait(2.8))   # 2.8 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह ग्रिड चरण को 1.5 तक चौड़ा करता है और पूरे क्षेत्र को हरा रंग देता है, जिससे तीरों की एक विरल सरणी बनती है। `start_submobject_movement(speed=0.6)` **प्रत्येक तीर** पर क्षेत्र-के-साथ updater जोड़ता है, इसलिए 2 सेकंड में पूरा क्षेत्र एक साथ बहता है जैसे हवा से उड़ रहा हो, और एक ही `stop_submobject_movement()` कॉल उन सभी को जमा देता है।

<video src="../../en_US/07-Graphs-and-Vector-Fields/assets/RTM output/02-Vector-Fields-and-Streamlines-submobject.mp4" controls width="560"></video>

> नोट:
>
> - यह विधि क्षेत्र ऑब्जेक्ट के अपने उप-ऑब्जेक्ट (प्रत्येक `Vector`) को चलाती है; यह किसी मनमाने mobject को साथ चलने **नहीं** देती — किसी और चीज़ को धकेलने के लिए, `nudge` / `get_nudge_updater` का उपयोग करें।
> - इसे दोबारा कॉल करने पर पुराना updater बदल जाता है; इसे केवल `stop_submobject_movement()` से रोका जा सकता है, और `clear_updaters()` का इस पर कोई प्रभाव नहीं होता।

---

इन्हें भी देखें: [StreamLines](02b-StreamLines.md) · [Graph and DiGraph](01-ग्राफ़-सिद्धांत-Graph-और-DiGraph.md) · [Graph Editing and Layout](01b-ग्राफ़-संपादन-और-लेआउट-रूपांतरण.md)
