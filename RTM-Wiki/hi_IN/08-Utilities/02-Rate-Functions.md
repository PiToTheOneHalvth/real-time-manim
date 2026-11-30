# रेट फ़ंक्शन

एक रेट फ़ंक्शन एनिमेशन प्रगति `t ∈ [0, 1]` को वास्तविक प्रगति `f(t)` पर मैप करता है; इसे `play(..., rate_func=...)` के माध्यम से पास करें — वही शिफ़्ट, अलग वक्र के साथ पूरी तरह अलग महसूस होती है।

सामान्य फ़ंक्शन शीर्ष स्तर पर निर्यात किए जाते हैं (`rate_func=smooth`); मानक ईज़िंग्स `ease_*` **निर्यात नहीं** हैं, इसलिए आपको `rate_func=rate_functions.ease_out_bounce` लिखना होगा। `smoothstep` / `smootherstep` जैसे निकट संबंधी और `ease_*` परिवार generic fallback से जाते हैं, जिन्हें RTM प्रति-बिंदु मूल्यांकन (`use_vectorized=False`; स्केलर कार्यान्वयन भी उतना ही सुरक्षित है) के साथ रेंडर करता है।

तीन उदाहरण क्रमशः "चार सामान्य वक्र", "चार सजाए गए वक्र" और "एक मूवमेंट × चार रेट" बनाते हैं; सभी RTM में रेंडर किए गए हैं।

> **2026-10-17 अपडेट (एकीकृत गणना)**: manim 0.21 में `manim.utils.rate_functions` मॉड्यूल **50 नाम परिभाषित करता है** = **47 रेट फ़ंक्शन** (`__all__` में 17 स्पष्ट रूप से + 30 का पूरा `ease_*` परिवार मॉड्यूल एट्रिब्यूट के रूप में) + 2 डेकोरेटर (`unit_interval` / `zero`) + 1 `Protocol` (`RateFunction`) — इस पेज के चार अनुभागों 12 + 5 + 30 + 3 = 50 से मद-दर-मद मेल खाता है। `real_time_manim` इनमें से **17** को शीर्ष स्तर पर निर्यात करता है (12 सामान्य + 5 विशेष/फ़ैक्टरी); 30 `ease_*` और डेकोरेटर/`Protocol` शीर्ष स्तर पर नहीं हैं और उन्हें `rate_functions.` उपसर्ग चाहिए।

## `rate_func` (`play` का एनिमेशन पैरामीटर)

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | `smooth` | हो सकता है: एक शीर्ष-स्तरीय सामान्य फ़ंक्शन (`linear`, `smooth`, `rush_into`, …), एक फ़ैक्टरी उत्पाद (`squish_rate_func(smooth, 0.2, 0.8)`), या एक `rate_functions.ease_*` मानक ईज़िंग; इनपुट `t ∈ [0, 1]`, आउटपुट वास्तविक प्रगति (**0-1 से अधिक हो सकती है** — मूवमेंट के लिए ठीक है, लेकिन `set_opacity`-प्रकार के गुणों के लिए ओवरशूट करने वाले फ़ंक्शन उपयोग न करें) |

#### उदाहरण: एक मूवमेंट × चार रेट

चार लेन बिल्कुल वही मूवमेंट ट्रैक बनाती हैं; प्रत्येक ट्रैक के बाईं ओर एक छोटे बॉक्स में उस लेन के रेट वक्र का थंबनेल है, और चार समान-रंग वाले बिंदु एक साथ शुरू होते हैं — केवल `rate_func` अलग है, और उनकी स्थितियाँ तुरंत अलग हो जाती हैं; `there_and_back` बिंदु अंत में प्रारंभ तक वापस भी दौड़ता है।

```python
from real_time_manim import Scene, Text, VGroup, Line, Dot, Arrow, Rectangle, \
    FunctionGraph, BLUE, GREEN, RED, YELLOW, GREY_B, UP, DOWN, LEFT, \
    FadeIn, Write, Create
from real_time_manim import linear, rush_into, smooth, \
    there_and_back
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateMotionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02-rate_func on a shift", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        names = ["linear", "smooth", "rush_into", "there_and_back"]   # प्रति लेन एक रेट
        funcs = [linear, smooth, rush_into, there_and_back]
        cols = [GREY_B, BLUE, GREEN, RED]
        xs0, xs1 = -2.4, 6.0   # मूवमेंट ट्रैक का प्रारंभ और अंत (चारों के लिए समान)
        mx0, mx1 = -5.0, -3.0   # बाईं ओर छोटे वक्र बॉक्स की क्षैतिज सीमा
        lanes, dots = [], []
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            y = 1.9 - i * 1.2   # प्रत्येक लेन का y निर्देशांक
            box = Rectangle(width=mx1 - mx0, height=1.0, stroke_width=1)
            box.set_stroke(GREY_B, 1, opacity=0.5).set_fill(opacity=0)   # प्लॉट क्षेत्र के रूप में खोखला छोटा बॉक्स
            box.move_to([(mx0 + mx1) / 2, y, 0])
            lab = Text(nm, font_size=15, color=c).next_to(box, LEFT, buff=0.25)   # वक्र बॉक्स के बाईं ओर लेन का नाम

            def g(u, f=f):   # इस लेन के रेट फ़ंक्शन को बॉक्स में बनाएँ (x 0→1, y 0→1)
                t = (u - mx0) / (mx1 - mx0)
                v = f(t)
                v = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)   # सीमा से बाहर के मानों को बॉक्स किनारे पर क्लैंप करें
                return y + (v - 0.5) * 0.8   # f=0 → बॉक्स तल, f=1 → बॉक्स शीर्ष

            curve = FunctionGraph(g, x_range=[mx0, mx1, (mx1 - mx0) / 40],
                                  color=c, stroke_width=3)   # इस लेन के रेट वक्र का थंबनेल
            trk = Line([xs0, y, 0], [xs1, y, 0], color=GREY_B, stroke_width=2)
            trk.set_stroke(opacity=0.4)   # मूवमेंट ट्रैक (अर्धपारदर्शी ग्रे रेखा)
            dot = Dot([xs0, y, 0], radius=0.13, color=c)   # प्रारंभिक बिंदु, वक्र के समान रंग
            lanes += [box, lab, curve, trk]
            dots.append((dot, y, f))
        note = Text("same shift, only rate_func differs", font_size=19, color=YELLOW).to_edge(DOWN)   # नीचे का नोट
        win.play(FadeIn(VGroup(*lanes)), FadeIn(note), run_time=0.5)   # चारों लेन और नोट अपनी जगह पर आ जाते हैं
        self.add(*[d for d, _, _ in dots])   # चारों बिंदु दृश्य में जोड़ें (सभी ट्रैक के बाएँ सिरे से शुरू होते हैं)
        win.play(*[d.animate(run_time=1.6, rate_func=f).move_to([xs1, y, 0])
                   for d, y, f in dots])   # "rate_func" पैरामीटर: एक मूवमेंट × चार रेट, साथ में शुरू
        win.play(Wait(0.6))   # 0.6s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चारों लेन के ट्रैक, प्रारंभ बिंदु और अवधि समान हैं; एकमात्र चर `animate` को पास किया गया `rate_func` है:

- `linear` इसे स्थिर गति से तय करता है;
- `smooth` दोनों सिरों पर धीमा, बीच में तेज़ है;
- `rush_into` बहुत धीमे शुरू होता है और अंत में दौड़ता है;
- `there_and_back` अंत तक जाता है और प्रारंभ पर लौट आता है।

प्रत्येक छोटे बॉक्स में समान-रंग वाला वक्र उस लेन का `f(t)` आकार है; बिंदु की लाइव स्थिति फ़्रेम-दर-फ़्रेम वक्र की ऊँचाई से मेल खाती है।

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-motion.mp4" controls width="560"></video>

> नोट:
>
> - `rate_func` एक **प्रगति→प्रगति** फ़ंक्शन लेता है, ईज़िंग टाइमस्टैम्प नहीं।
> - `there_and_back` / `wiggle` जैसे फ़ंक्शन एनिमेशन के अंत में शून्य पर लौटते हैं, जो मूवमेंट के लिए "प्रारंभ पर वापस" के रूप में दिखता है; इन्हें `set_fill(opacity=...)` जैसे कठोर-0-1 गुणों को चलाने के लिए उपयोग करने पर गलत व्यवहार होता है।

## सामान्य रेट फ़ंक्शन (शीर्ष स्तर पर सीधे उपयोग योग्य) (12)

| फ़ंक्शन | RTM | आवृत्ति | वक्र आकार |
| --- | --- | --- | --- |
| `linear` | — | 🔴 | पहचान रेखा `y = t`, स्थिर गति |
| `smooth` | — | 🔴 | S-आकार का सिग्मॉइड (`inflection=10`), स्मूद शुरुआत और अंत — **अधिकांश एनिमेशन के लिए Manim का डिफ़ॉल्ट** |
| `smoothstep` | — | 🟡 | `3t²−2t³`, सिरों पर पहला अवकलज 0, क्लासिक SmoothStep |
| `smootherstep` | — | 🟡 | `6t⁵−15t⁴+10t³`, सिरों पर पहला और दूसरा अवकलज 0, smoothstep से कोमल |
| `smoothererstep` | — | ⚪ | तृतीय-क्रम स्मूद संस्करण (तीसरे अवकलज तक शून्य), सबसे कोमल S आकार |
| `there_and_back` | — | 🔴 | बाहर और वापस: 0→1→0, मध्यबिंदु पर सबसे तेज़, "बाउंस फिर रीसेट" के लिए अच्छा |
| `there_and_back_with_pause` | — | 🟡 | ऊपर जैसा, लेकिन लौटने से पहले `pause_ratio=1/3` समय तक दूर सिरे पर रुकता है |
| `exponential_decay` | — | 🔴 | `1−e^(−t/0.1)`: अंत के पास तुरंत दौड़ता है, फिर लंबी पूँछ अभिसरित होती है; "उड़कर आना और जमना" के लिए अच्छा |
| `rush_into` | — | 🟡 | त्वरित वक्र: बहुत धीमी शुरुआत, अंत तक कठोर चार्ज (अचानक रुकावट) |
| `rush_from` | — | 🟡 | मंदित वक्र: कठोर शुरुआत, कोमल जमाव |
| `slow_into` | — | ⚪ | चतुर्थांश वृत्त `sqrt(1−(1−t)²)`: पूरी गति से शुरू, 0 तक क्षय (कोई ईज़-इन नहीं) |
| `double_smooth` | — | ⚪ | प्रत्येक आधे भाग पर एक `smooth`; मध्यबिंदु के पास संक्षिप्त "विराम" |

#### उदाहरण: चार सामान्य रेट फ़ंक्शनों के वक्र

x-अक्ष पर प्रगति `t` और y-अक्ष पर वास्तविक प्रगति `f(t)` वाले निर्देशांक तंत्र में, चार वक्र `linear`, `smooth`, `rush_into`, `rush_from` एक-एक करके बनाएँ, दाईं ओर समान-रंग का लेजेंड रखें — जब `f(t)` विकर्ण से ऊपर होता है तो एनिमेशन आगे चलता है, नीचे होता है तो पीछे रहता है।

```python
from real_time_manim import Scene, Text, VGroup, Arrow, FunctionGraph, BLUE, \
    GREEN, RED, YELLOW, GREY_B, UP, DOWN, LEFT, FadeIn, Write, Create
from real_time_manim import linear, rush_from, rush_into, smooth
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveCommonDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02-common rate_funcs", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        x0, x1, y0, y1 = -6.0, 2.6, -2.4, 1.8   # प्लॉट क्षेत्र: t बाएँ से दाएँ, f(t) नीचे से ऊपर
        lo, hi = -0.05, 1.05   # ऊर्ध्वाधर प्रदर्शन सीमा (प्रत्येक सिरे पर 5% मार्जिन)

        def plot(f, color):   # रेट फ़ंक्शन को वक्र के रूप में बनाएँ: स्क्रीन x को वापस t पर मैप करें, फिर f(t) को प्लॉट क्षेत्र में मैप करें
            def g(u):
                t = (u - x0) / (x1 - x0)   # स्क्रीन x → प्रगति t
                y = f(t)   # रेट फ़ंक्शन द्वारा दी गई वास्तविक प्रगति
                if y < lo:
                    y = lo   # सीमा से बाहर के मानों को क्लैंप करें (उदाहरण 2 में wiggle 0-1 से ओवरशूट करता है)
                elif y > hi:
                    y = hi
                return y0 + (y - lo) / (hi - lo) * (y1 - y0)   # दृश्य y निर्देशांक में मैप करें
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   # x-अक्ष: प्रगति t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   # y-अक्ष: वास्तविक प्रगति f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   # x-अक्ष का नाम
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   # y-अक्ष का नाम
        l0 = Text("0", font_size=18, color=GREY_B).next_to([x0, y0, 0], DOWN, buff=0.15)   # मूल टिक
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   # t=1 टिक
        l1f = Text("1", font_size=18, color=GREY_B).next_to([x0, y1, 0], LEFT, buff=0.15)   # f(t)=1 टिक
        win.play(FadeIn(VGroup(xax, yax, lt, lf, l0, l1t, l1f)), run_time=0.4)   # पहले अक्ष स्थित करें

        names = ["linear", "smooth", "rush_into", "rush_from"]   # चार सामान्य रेट फ़ंक्शन
        funcs = [linear, smooth, rush_into, rush_from]
        cols = [GREY_B, BLUE, GREEN, RED]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   # i-वाँ वक्र
            lab = Text(nm, font_size=17, color=c).move_to([3.2, 1.2 - i * 0.8, 0])   # दाईं ओर समान रंग का लेजेंड
            win.play(Create(g), run_time=0.6)   # प्रत्येक वक्र को बारी-बारी से बनाएँ
            win.play(FadeIn(lab), run_time=0.2)   # फिर उसका नाम जोड़ें
        win.play(Wait(0.6))   # 0.6s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले "t क्षैतिज, f(t) ऊर्ध्वाधर" वाला निर्देशांक तंत्र सेट करता है, फिर चार सामान्य रेट फ़ंक्शन एक-एक करके बनाता है:

- ग्रे `linear` विकर्ण है (स्थिर गति);
- नीला `smooth` S आकार है, सिरों पर कोमल और बीच में तीव्र;
- हरा `rush_into` पूरे समय विकर्ण के नीचे रहता है (धीमी शुरुआत, बाद में पकड़ता है);
- लाल `rush_from` इसका विपरीत है (तेज़ शुरुआत, पीछे रहने वाला अंत)।

चारों वक्र एक ही `plot` रैपर साझा करते हैं: स्क्रीन x निर्देशांक को वापस `t` पर मैप किया जाता है, और फिर `f(t)` को प्लॉट क्षेत्र में रैखिक रूप से मैप किया जाता है।

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_common.mp4" controls width="560"></video>

> नोट:
>
> - `linear` / `smooth` जैसे 12 सामान्य फ़ंक्शन सीधे `manim` शीर्ष स्तर पर निर्यात किए जाते हैं; `from manim import linear` या `from manim.utils.rate_functions import linear` दोनों काम करते हैं।
> - `smoothstep` परिवार, जब अलग से सूचीबद्ध नहीं होता, प्रति-बिंदु मूल्यांकन (`use_vectorized=False`) के साथ generic fallback से जाता है; वक्र आकार समान होता है, लेकिन यह वेक्टराइज़्ड तेज़ पथ नहीं लेता।

## विशेष-उद्देश्य और फ़ैक्टरी फ़ंक्शन (5)

| फ़ंक्शन | RTM | आवृत्ति | वक्र आकार और उपयोग |
| --- | --- | --- | --- |
| `running_start(t, pull_factor=-0.5)` | — | 🟡 | पहले थोड़ा **पीछे** खींचता है, फिर अंत तक दौड़ता है — स्प्रिंगी "प्रत्याशा" एहसास |
| `wiggle(t, wiggles=2)` | — | 🟡 | `there_and_back × sin(wiggles·π·t)`, 0 और 1 के बीच `wiggles` बार दोलन करता है |
| `lingering` | — | ⚪ | `[0, 0.8]` पर रैखिक, फिर अंतिम 20% के लिए स्थिर रहता है (ठहरा हुआ अंत) |
| `not_quite_there(func=smooth, proportion=0.7)` | — | 🟡 | **फ़ैक्टरी**: केवल `proportion` × `func` परिणाम तक पहुँचता है, हमेशा "पूरी तरह वहाँ नहीं" |
| `squish_rate_func(func, a=0.4, b=0.6)` | — | 🔴 | **फ़ैक्टरी**: `func` को समय अंतराल `[a, b]` में स्क्विश करता है, पहले 0 और बाद में 1 रखता है |

#### उदाहरण: फ़ैक्टरी / आगे-पीछे / मानक ईज़िंग वक्र

एक ही निर्देशांक तंत्र में चार "सजाए गए" रेट फ़ंक्शन:

- `squish_rate_func(smooth, 0.2, 0.8)` S वक्र को 0.2-0.8 में सिकोड़ता है;
- `wiggle(t, 3)` तीन बार दोलन करता है;
- `lingering` अंत में ठहरता है;
- `rate_functions.ease_out_bounce` लैंडिंग पर उछलती गेंद है।

यह समूह 0-1 से ओवरशूट करता है, इसलिए y-अक्ष सीमा को −1.1-1.4 तक चौड़ा किया गया है।

```python
from real_time_manim import Scene, Text, VGroup, Arrow, FunctionGraph, RED, \
    YELLOW, TEAL, PURPLE, GREY_B, UP, DOWN, LEFT, FadeIn, Write, Create
from real_time_manim import rate_functions
from real_time_manim import lingering, smooth, squish_rate_func, \
    wiggle
from real_time_manim.vulkan_bind import MLWindow, Wait

class RateCurveFactoryDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाइंड करें
        title = Text("02-squish / wiggle / ease", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        x0, x1, y0, y1 = -6.0, 2.6, -2.4, 1.8   # प्लॉट क्षेत्र
        lo, hi = -1.1, 1.4   # यह समूह 0-1 से ओवरशूट करता है (wiggle दोलन करता है, ease पीछे खींचता है), इसलिए सीमा चौड़ी करें

        def ypos(v):   # f मान को दृश्य y निर्देशांक में बदलें (टिक लेबल के लिए)
            return y0 + (v - lo) / (hi - lo) * (y1 - y0)

        def plot(f, color):   # इसी तरह रेट फ़ंक्शन को वक्र के रूप में बनाएँ
            def g(u):
                t = (u - x0) / (x1 - x0)   # स्क्रीन x → प्रगति t
                y = f(t)   # रेट फ़ंक्शन द्वारा दी गई वास्तविक प्रगति
                if y < lo:
                    y = lo   # प्रदर्शन सीमाओं में क्लैंप करें
                elif y > hi:
                    y = hi
                return ypos(y)
            return FunctionGraph(g, x_range=[x0, x1, (x1 - x0) / 96], color=color, stroke_width=5)

        xax = Arrow([x0 - 0.3, y0, 0], [x1 + 0.4, y0, 0], color=GREY_B, stroke_width=4, buff=0)   # x-अक्ष: प्रगति t
        yax = Arrow([x0, y0 - 0.3, 0], [x0, y1 + 0.35, 0], color=GREY_B, stroke_width=4, buff=0)   # y-अक्ष: वास्तविक प्रगति f(t)
        lt = Text("t", font_size=22, color=GREY_B).next_to(xax, DOWN, buff=0.12)   # x-अक्ष का नाम
        lf = Text("f(t)", font_size=22, color=GREY_B).next_to(yax, UP, buff=0.12)   # y-अक्ष का नाम
        ticks = VGroup(*[Text(v, font_size=17, color=GREY_B).next_to([x0, ypos(float(v)), 0], LEFT, buff=0.15)
                         for v in ("1", "0", "-1")])   # तीन y-अक्ष टिक: 1 ऊपर, 0 बीच में, -1 नीचे
        l1t = Text("1", font_size=18, color=GREY_B).next_to([x1, y0, 0], DOWN, buff=0.15)   # t=1 टिक
        win.play(FadeIn(VGroup(xax, yax, lt, lf, ticks, l1t)), run_time=0.4)   # पहले अक्ष स्थित करें

        names = ["squish(smooth, .2, .8)", "wiggle(t, 3)", "lingering", "ease_out_bounce"]   # चार "सजाए गए" रेट फ़ंक्शन
        funcs = [squish_rate_func(smooth, 0.2, 0.8), lambda t: wiggle(t, 3),
                 lingering, rate_functions.ease_out_bounce]
        cols = [PURPLE, RED, YELLOW, TEAL]
        for i, (nm, f, c) in enumerate(zip(names, funcs, cols)):
            g = plot(f, c)   # i-वाँ वक्र
            lab = Text(nm, font_size=16, color=c).move_to([3.4, 1.2 - i * 0.8, 0])   # दाईं ओर समान रंग का लेजेंड
            win.play(Create(g), run_time=0.6)   # प्रत्येक वक्र को बारी-बारी से बनाएँ
            win.play(FadeIn(lab), run_time=0.2)   # फिर उसका नाम जोड़ें
        win.play(Wait(0.6))   # 0.6s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: चारों में से प्रत्येक वक्र एक "सजावट" है।

- बैंगनी फ़ैक्टरी `squish_rate_func(smooth, 0.2, 0.8)` का उत्पाद है — जो S वक्र पहले पूरी सीमा में फैला था, वह 0.2-0.8 में सिकुड़ गया है (दोनों सिरों पर क्षैतिज);
- लाल `wiggle(t, 3)` 0 और 1 के बीच तीन बार आगे-पीछे झूलता है;
- पीला `lingering` 80% पूरा करके फिर जस का तस रहता है;
- टील `ease_out_bounce` मानक ईज़िंग्स में लैंडिंग बाउंस है: यह 1 से आगे ओवरशूट करता है और वापस उछलता है।

चारों मिलकर दिखाते हैं कि रेट फ़ंक्शन को पूर्वनिर्धारित नाम होना ज़रूरी नहीं: आप मौके पर ही फ़ैक्टरी से एक गढ़ सकते हैं, और वह 0-1 से ओवरशूट भी कर सकता है।

<video src="../../en_US/08-Utilities/assets/RTM output/02-Rate-Functions-curves_factory.mp4" controls width="560"></video>

> नोट:
>
> - `squish_rate_func` एक **फ़ैक्टरी** है — आपको इसे कॉल करना होगा (`squish_rate_func(smooth, 0.2, 0.8)` एक नया फ़ंक्शन लौटाता है); `rate_func=squish_rate_func` लिखने पर फ़ैक्टरी स्वयं पास होती है और केवल रनटाइम पर विस्फोट होता है।
> - `ease_out_bounce` शीर्ष स्तर पर निर्यात नहीं है; पूरा `rate_functions.ease_out_bounce` लिखें।

## मानक ईज़िंग्स `rate_functions.ease_*` (30, easings.net से)

> 10 परिवार × 3 प्रकार (`_in` ईज़-इन / `_out` ईज़-आउट / `_in_out` दोनों सिरे), **सभी के आगे `rate_functions.` उपसर्ग होना चाहिए**; उदाहरण 2 में पहले से `ease_out_bounce` (लैंडिंग बाउंस) है, और उस परिवार के बाकी सदस्य ठीक उसी तरह बनाए जाते हैं।

| परिवार | ईज़-इन `ease_in_*` | ईज़-आउट `ease_out_*` | ईज़-इन-आउट `ease_in_out_*` | परिवार की विशेषता |
| --- | --- | --- | --- | --- |
| `_sine` | धीमी शुरुआत वाला साइन त्वरण | धीमे अंत वाला साइन मंदन | दोनों सिरों पर धीमा, बीच में तेज़ | सबसे कोमल, कोई ओवरशूट नहीं |
| `_quad` | द्विघात त्वरण शुरुआत | द्विघात मंदन अंत तक | द्विघात, दोनों सिरों पर धीमा | त्वरण का बुनियादी एहसास |
| `_cubic` | घनीय शुरुआत (शुरू में मुश्किल से हिलता है) | घनीय अंत | घनीय, दोनों सिरों पर धीमा | घात जितनी ऊँची, बीच उतना तीखा |
| `_quart` | क्वार्टिक शुरुआत | क्वार्टिक अंत | क्वार्टिक, दोनों सिरों पर धीमा | ऊपर जैसा, अधिक चरम |
| `_quint` | क्विंटिक शुरुआत | क्विंटिक अंत | क्विंटिक, दोनों सिरों पर धीमा | 10 परिवारों में सबसे सुस्त शुरुआत वाला बहुपद |
| `_expo` | एक्सपोनेंशियल: पहले 90% में मुश्किल से हिलता है | एक्सपोनेंशियल: तुरंत पहुँचता है, फिर बारीक समायोजन करता है | दोनों सिरों पर लगभग स्थिर | सबसे तीव्र कंट्रास्ट |
| `_circ` | वृत्तीय-चाप ईज़-इन | वृत्तीय-चाप ईज़-आउट | वृत्तीय, दोनों सिरों पर धीमा | सीमा पर स्पष्ट समकोण एहसास |
| `_back` | पीछे खींचता है, ओवरशूट करता है, फिर लौटता है | लक्ष्य से ओवरशूट करता है, फिर एक बार रीबाउंड करता है | प्रत्येक सिरे पर एक बार पीछे खींचता है | **पुल-बैक/ओवरशूट है** |
| `_elastic` | शुरुआत में स्प्रिंग-खिंचाव दोलन (ऋणात्मक हो सकता है) | अंत में स्प्रिंग-रीबाउंड दोलन | दोनों सिरों पर दोलन करता है | सबसे स्पष्ट दोलन, [0,1] से अधिक हो सकता है |
| `_bounce` | उल्टा बाउंस (जैसे लैंडिंग का रीप्ले) | लैंडिंग पर कई बार उछलती गेंद | दोनों सिरों पर बाउंस करता है | सीढ़ीनुमा बाउंसिंग |

> नोट: `_back`, `_elastic` और `_bounce` के मध्यवर्ती मान `[0, 1]` से अधिक होते हैं; मूवमेंट एनिमेशन के लिए ठीक है, लेकिन `set_opacity` जैसे कठोर-0-1 गुणों को चलाने के लिए इनका उपयोग न करें।

## डेकोरेटर और Protocol (कम उपयोग होते हैं, 3)

> ये 3 नाम `manim` शीर्ष स्तर पर **निर्यात नहीं** हैं और इन्हें `rate_functions.` उपसर्ग चाहिए; इनमें से कोई भी RTM में अंतर्निहित नहीं है (generic fallback)।

| नाम | प्रकार | अर्थ |
| --- | --- | --- |
| `unit_interval(func)` | डेकोरेटर | `t<0 → 0`, `t>1 → 1` की गारंटी देता है, मूल फ़ंक्शन को केवल अंतराल के अंदर कॉल करता है; सभी "सामान्य प्रगति" रेट फ़ंक्शनों पर लागू |
| `zero(func)` | डेकोरेटर | `[0,1]` के बाहर `t` पर 0 लौटाने की गारंटी देता है; `there_and_back`, `wiggle` द्वारा "अंत में रीसेट" के लिए उपयोग होता है |
| `RateFunction` | Protocol क्लास | टाइप एनोटेशन के लिए: `def __call__(self, t: float, *args, **kwargs) -> float` |

प्रदर्शित नहीं: `unit_interval` / `zero` / `RateFunction` — डेकोरेटर अन्य फ़ंक्शनों को रैप करते हैं और Protocol केवल टाइप के लिए है, इसलिए अलग क्लिप मूल फ़ंक्शन के फ़्रेम-समान होगी (उदाहरण 1 के वक्र `unit_interval` लागू होने के बाद पहले से अंतिम रूप हैं)।

`smoothstep` / `smootherstep` / `smoothererstep` / `double_smooth` / `slow_into` / `exponential_decay` / `there_and_back_with_pause` और अन्य S-आकार वाले रूपांतर, साथ ही शेष 29 `ease_*` — उदाहरण 1/2 की तरह ही बनाए जाते हैं (उसी `plot` का उपयोग करके); आकार के अंतर ऊपर तालिका में हैं।

`running_start` / `not_quite_there` और अन्य असूचीबद्ध generic fallback से जाते हैं; उनके आकार तालिका में देखें।

---

इन्हें भी देखें: [रंग](01-Colors.md) | [दिशाएँ और स्थिरांक](03-Directions-and-Constants.md)