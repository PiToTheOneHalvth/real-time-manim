# संख्या रेखा NumberLine

`NumberLine` एक सीधी रेखा है जिस पर टिक्स होते हैं, और यह `Axes` / `NumberPlane` / `BarChart` के प्रत्येक अक्ष का मूल कार्यान्वयन है। आप इसे अकेले भी टाइमलाइन के रूप में, या किसी संख्या रेखा के अनुदिश चलते बिंदु को एनिमेट करने के लिए उपयोग कर सकते हैं। यह पृष्ठ कंस्ट्रक्टर पैरामीटर कवर करता है; मेथड्स (`n2p`, `add_numbers`, `add_labels`, …) [संख्या रेखा मेथड्स](01b-संख्या-रेखा-के-मेथड-रूपांतरण-लेबल-और-टिक्स.md) पर हैं।

## पैरामीटर

### class NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`; दो-तत्व वाले ट्यूपल में `step=1` स्वतः भर जाता है; `step` यह तय करता है कि टिक्स / संख्या लेबल कितने सघन होंगे |
| `length` | `float \| None` | `None` | संख्या रेखा की कुल लंबाई (Manim इकाइयाँ); एक बार दिया जाने पर यह `unit_size` को ओवरराइड कर देता है और उसे पीछे से हल कर देता है |
| `unit_size` | `float` | `1` | आसन्न पूर्णांक टिक्स के बीच का अंतराल; तब प्रभावी होता है जब `length` नहीं दिया गया हो |
| `include_ticks` | `bool` | `True` | टिक मार्क खींचे जाएँ या नहीं |
| `tick_size` | `float` | `0.1` | टिक मार्क की लंबाई |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | वे मान जिनके टिक्स लंबे किए जाएँ, जैसे `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | लंबा किया गया टिक साधारण टिक से कितने गुना लंबा हो |
| `exclude_origin_tick` | `bool` | `False` | 0 पर टिक हटाया जाए या नहीं (`Axes` के रैखिक अक्ष इसे डिफ़ॉल्ट रूप से `True` करते हैं) |
| `rotation` | `float` | `0` | पूरी संख्या रेखा का घूर्णन कोण (रेडियन) |
| `stroke_width` | `float` | `2.0` | स्ट्रोक की चौड़ाई |
| `include_tip` | `bool` | `False` | अंत में तीर जोड़ा जाए या नहीं |
| `tip_width` | `float` | `0.35` | तीर की चौड़ाई |
| `tip_height` | `float` | `0.35` | तीर की ऊँचाई |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | तीर-नोक का class (जैसे `StealthTip`); `None` डिफ़ॉल्ट नोक का उपयोग करता है |
| `include_numbers` | `bool` | `False` | `label_direction` में संख्या लेबल दिखाए जाएँ या नहीं |
| `font_size` | `float` | `36` | संख्याओं / लेबल का फ़ॉन्ट आकार |
| `label_direction` | `Point3DLike` | `DOWN` | संख्या रेखा के सापेक्ष लेबल की दिशा |
| `label_constructor` | `type` | `MathTex` | लेबल टेक्स्ट class (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | टिक स्केलिंग मोड; लघुगणकीय रेखा के लिए `LogBase()` पास करें ([टिक्स और स्केलिंग](10-टिक्स-और-स्केलिंग.md) देखें) |
| `line_to_number_buff` | `float` | `0.25` | लेबल और संख्या रेखा के बीच की दूरी |
| `decimal_number_config` | `dict \| None` | स्वतः | `DecimalNumber` को आगे भेजा जाता है; डिफ़ॉल्ट रूप से दशमलव स्थानों की संख्या `step` से अनुमानित की जाती है |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | इन मानों पर लेबल न लगाएँ |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | केवल इन मानों पर लेबल लगाएँ (इसे पास करने से संख्याएँ जोड़ना स्वतः प्रारंभ हो जाता है, `include_numbers=True` की आवश्यकता नहीं) |
| `**kwargs` | — | — | `Line` को आगे भेजा जाता है (`color`, `stroke_opacity`, …) |

> **रिटर्न**: एक `NumberLine` इंस्टेंस (`VMobject`)। निर्माण के बाद सामान्यतः उपयोग किए जाने वाले एट्रिब्यूट्स: `numbers` (संख्या समूह), `labels`, `ticks`, `x_range`/`x_min`/`x_max`/`x_step`, `unit_size`, `scaling`।

> जब `x_range` में धनात्मक और ऋणात्मक दोनों मान हों, तो टिक्स 0 से गिने जाते हैं, और `min`/`max` पर टिक **आवश्यक रूप से नहीं** होता (यह `step` पर निर्भर करता है)।

#### उदाहरण: `x_range`/`length`/`include_tip`/`include_numbers` के साथ मूल निर्माण

एक साथ चार सबसे अधिक उपयोग किए जाने वाले पैरामीटर: डेटा रेंज `[-4,4]`, कुल लंबाई `8`, तीर के साथ और संख्याओं के साथ; लाल बिंदु `n2p` के साथ अक्ष के अनुदिश चलता है।

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # पैरामीटर "x_range": डेटा रेंज और step; "length": कुल लंबाई 8
                         include_numbers=True, include_tip=True)   # पैरामीटर "include_numbers"/"include_tip": संख्या लेबल + अंतिम तीर
        dot = Dot(line.n2p(2), color=RED)   # मान 2 को दृश्य बिंदु में बदलने के लिए "n2p" का उपयोग करें (01b देखें)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # पैरामीटर विवरण लेबल
        win.play(Create(line), run_time=1.5)   # पूरी संख्या रेखा खींचें (टिक्स, संख्याएँ, तीर)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # लाल बिंदु और लेबल फ़ेड इन होते हैं
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # लाल बिंदु को अक्ष के अनुदिश मान -3 तक ले जाएँ
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # फिर मान 3.5 तक (यह टिक्स के बीच भी रुक सकता है)
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले -4 से 4 तक चलने वाली, 8 Manim इकाई लंबी एक संख्या रेखा खींचता है। `x_range` डेटा रेंज और टिक step तय करता है, `length` स्क्रीन पर लंबाई तय करता है, और दोनों मिलकर स्केल निर्धारित करते हैं; `include_numbers=True` स्वतः अक्ष के नीचे संख्याएँ लटका देता है और `include_tip=True` दाएँ सिरे पर तीर जोड़ देता है।

फिर लाल बिंदु `n2p(2)` के माध्यम से मान 2 पर पहुँचता है और बारी-बारी से -3 और 3.5 तक चलता है — `n2p` ही "मान → दृश्य बिंदु" परिवर्तक है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> नोट:
>
> - एक बार `length` देने के बाद `unit_size` की चिंता छोड़ दें; इसे पीछे से हल करके ओवरराइड कर दिया जाता है।
> - तीर `x_max` से आगे खींचा जाता है, इसलिए लाल बिंदु / लेबल को ठीक `x_max` पर न रखें, अन्यथा वह तीर से ओवरलैप हो जाएगा।
> - संख्या रेखा की संख्याएँ डिफ़ॉल्ट रूप से `MathTex` का उपयोग करती हैं: **`real-time-manim[typst]` extra इंस्टॉल होने पर (और `RTM_TYPST=0` सेट न होने पर) उन्हें Typst बैकएंड द्वारा कंपाइल किया जाता है, अन्यथा वे वास्तविक LaTeX होती हैं**; सादे-टेक्स्ट रूप के लिए `label_constructor=Text` पास करें।

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

`[0, 1]` अंतराल के लिए विशेषीकृत संख्या रेखा; यह `NumberLine` का उपवर्ग है और इसकी सभी मेथड्स रखती है। डिफ़ॉल्ट step 0.1 है जिसमें एक दशमलव स्थान होता है, और 0 तथा 1 पर टिक्स लंबे किए जाते हैं — यह प्रायिकता अंतरालों और बेयसियन आरेखों का निर्माण-खंड है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | इकाई लंबाई (साधारण संख्या रेखा से लंबी, फ़्रेम भरती हुई) |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | लंबे किए गए टिक्स की स्थितियाँ |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | संख्या प्रारूप |
| `**kwargs` | — | — | `NumberLine` को आगे भेजा जाता है (`x_range` आदि भी आगे भेजे और ओवरराइड किए जाते हैं) |

> **रिटर्न**: एक `UnitInterval` इंस्टेंस।

#### उदाहरण: `UnitInterval` का डिफ़ॉल्ट रूप

डिफ़ॉल्ट तुरंत काम करते हैं: 0~1 जो 10 इकाइयाँ भरता है, 0.1 का टिक step, एक-दशमलव लेबल, और दोनों सिरों पर लंबे टिक्स।

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाँधें
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखकर दिखाएँ

        line = UnitInterval(unit_size=10)   # पैरामीटर "unit_size": 0~1 10 Manim इकाइयाँ भरता है
        line.add_numbers()   # 0.1 का step स्वतः एक-दशमलव लेबल देता है, और 0/1 के टिक्स लंबे होते हैं
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # पैरामीटर विवरण लेबल
        win.play(Create(line), run_time=1.5)   # [0,1] के लिए संख्या रेखा खींचें
        win.play(FadeIn(lab), run_time=0.9)   # लेबल फ़ेड इन होता है
        win.play(Wait(1.6))   # 1.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `UnitInterval(unit_size=10)` [0,1] के लिए समर्पित एक संख्या रेखा खींचता है, और `add_numbers()` हर 0.1 टिक के नीचे एक-दशमलव वाली संख्या लटका देता है, जिसमें 0 और 1 पर टिक्स डिफ़ॉल्ट रूप से दोगुनी लंबाई तक लंबे किए जाते हैं। हाथ से `NumberLine(x_range=[0,1,0.1], ...)` लिखने की तुलना में, इसमें "लंबे सिरे के टिक्स + दशमलव लेबल" का युग्म डिफ़ॉल्ट रूप से कॉन्फ़िगर होता है।

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> नोट:
>
> - `UnitInterval` का `x_range` अभी भी `**kwargs` के माध्यम से ओवरराइड किया जा सकता है, लेकिन ओवरराइड होने के बाद यह "इकाई अंतराल" नहीं रहता और आप सीधे `NumberLine` का उपयोग कर सकते हैं।
> - अक्ष पर संख्याएँ `MathTex` का उपयोग करती हैं (**`real-time-manim[typst]` extra इंस्टॉल होने और `RTM_TYPST=0` सेट न होने पर उन्हें Typst बैकएंड द्वारा कंपाइल किया जाता है, अन्यथा वे वास्तविक LaTeX होती हैं**); CE के LaTeX अक्षर-रूपों से थोड़ा अंतर सामान्य है।

---

इन्हें भी देखें: [संख्या रेखा मेथड्स](01b-संख्या-रेखा-के-मेथड-रूपांतरण-लेबल-और-टिक्स.md) · [द्वि-आयामी निर्देशांक तंत्र](02-द्वि-आयामी-निर्देशांक-तंत्र-Axes.md) · [टिक्स और स्केलिंग](10-टिक्स-और-स्केलिंग.md)
