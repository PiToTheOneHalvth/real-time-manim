# ValueTracker: एनिमेट किए जा सकने वाली संख्याएँ

`ValueTracker` एक **अदृश्य** "संख्या कंटेनर" है जो किसी मान को vertex निर्देशांकों में एन्कोड करता है, इसलिए इसे `.animate` से एनिमेट किया जा सकता है और किसी updater द्वारा पढ़ा जा सकता है।

यह वह केंद्र है जो बदलते पैरामीटर को एनिमेशन में जोड़ता है।

## पैरामीटर

### ValueTracker कंस्ट्रक्टर

```python
def ValueTracker(value: float = 0, **kwargs: Any) -> None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `value` | `float` | `0` | प्रारंभिक मान |
| `**kwargs` | `Any` | — | `Mobject.__init__` को आगे भेजे जाते हैं |

> **रिटर्न करता है**: एक नया `ValueTracker` इंस्टेंस।
>
> **उपयोग संबंधी नोट**: किसी updater से इसे चलाने के लिए आपको **`self.add(tracker)` करना ही होगा** (अन्यथा दृश्य इसे आगे नहीं बढ़ाएगा); playback के ज़रिए मान बदलने के लिए `win.play(tracker.animate.set_value(...))` का उपयोग करें; आप इसे `tracker += 1.5` से तुरंत भी बदल सकते हैं (बिना एनिमेशन)। यह स्वयं कुछ भी प्रदर्शित नहीं करता — संख्या बनाने के लिए `DecimalNumber` + कोई updater या `always_redraw` का उपयोग करें।

### get_value / set_value / increment_value

```python
def get_value() -> float
def set_value(value: float) -> Self
def increment_value(d_value: float) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `value` | `float` | — | लक्ष्य मान (केवल `set_value`) |
| `d_value` | `float` | — | वृद्धि, ऋणात्मक भी हो सकती है (केवल `increment_value`) |

> **रिटर्न करता है**: `get_value` एक `float` लौटाता है; अन्य दो ऑब्जेक्ट स्वयं लौटाते हैं और चेन किए जा सकते हैं। वर्तमान मान को पढ़ें / सेट करें / उसमें जोड़ें।

#### उदाहरण: मान सेट करना, अंकगणित और `+=` का जाल

शीर्ष पर एक readout tracker का मान वास्तविक समय में दिखाता है: 0→5 एनिमेट करें, -2 एनिमेट करें, तुरंत बदलने के लिए `+= 2`; फिर विभिन्न अंकगणितीय परिणाम प्रिंट किए जाते हैं (उनमें से सभी **नई ऑब्जेक्ट** हैं)।

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        tracker = ValueTracker(0.0)   # प्रारंभिक मान 0
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # हर फ़्रेम में मान पढ़ें और उसे प्रदर्शित करें
        self.add(lbl, tracker)   # चलाए जाने के लिए tracker को दृश्य में जोड़ना आवश्यक है
        win.play(tracker.animate.set_value(5.0), run_time=1.5)   # एनिमेटेड मान परिवर्तन: 0 → 5
        win.play(tracker.animate.increment_value(-2.0), run_time=1.2)   # एनिमेटेड वृद्धि: -2
        tracker += 2.0   # मान को उसी स्थान पर तुरंत बदलें (+= का in-place संस्करण)
        print("after += :", tracker.get_value())   #5.0
        print("(tracker * 3).get_value() =", (tracker * 3).get_value())   #* → एक नई ऑब्जेक्ट, मूल अपरिवर्तित रहती है
        print("- / / / // / % / ** =", (tracker - 1).get_value(), (tracker / 2).get_value(), (tracker // 2).get_value(), (tracker % 2).get_value(), (tracker ** 2).get_value())   #प्रत्येक अंकगणितीय ऑपरेटर → एक नया ValueTracker
        print("bool(tracker) =", bool(tracker))   #bool, bool(get_value()) के समतुल्य है
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: readout लेबल हर फ़्रेम में `get_value()` कॉल करके वर्तमान मान दिखाता है, इसलिए दोनों एनिमेशन (0→5, फिर -2) एक स्क्रॉल होती संख्या के रूप में दिखाई देते हैं; फिर `tracker += 2.0` मान को **उसी स्थान पर** तुरंत बदल देता है — संख्या एक ही फ़्रेम में 3.0 से 5.0 पर कूद जाती है। कंसोल प्रिंट अंकगणित की पुष्टि करते हैं: `tracker * 3`, `tracker - 1`, `/ // % **` सभी एक **नया** `ValueTracker` लौटाते हैं (मूल में अभी भी 5.0 है), और `bool(tracker)`, `bool(get_value())` के समतुल्य है।

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-basic.mp4" controls width="560"></video>

> नोट: `tracker += 1.5` और `tracker = tracker + 1.5` का अर्थ पूरी तरह अलग है: पहला मूल ऑब्जेक्ट को **उसी स्थान पर** संशोधित करता है (संलग्न updater अभी भी उसी को संदर्भित करता है), दूसरा एक नई ऑब्जेक्ट रख देता है — पुराने संदर्भ पुराना ही मान पढ़ते रहते हैं, और यही सबसे आम "संख्या हिलती ही नहीं" दुर्घटना है।
>
> सबसे आम तरीका है समय-आधारित updater के अंदर `tracker += dt` लिखना।

### interpolate

```python
def interpolate(mobject1: Mobject, mobject2: Mobject, alpha: float,
                path_func: PathFuncType = straight_path()) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject1` / `mobject2` | `Mobject` | — | प्रारंभ / अंत स्थिति (सामान्यतः अस्थायी `ValueTracker`) |
| `alpha` | `float` | — | 0 = प्रारंभ, 1 = अंत |
| `path_func` | callable | `straight_path()` | इंटरपोलेशन पथ |

> **रिटर्न करता है**: ऑब्जेक्ट स्वयं। यह `Mobject.interpolate` को ओवरराइड करता है और केवल **point array** का इंटरपोलेशन करता है (`ValueTracker` में रंग की कोई अवधारणा नहीं है)।

#### उदाहरण: इंटरपोलेटेड स्थिति तुरंत लेना

4 तक एनिमेट करने के बाद, `interpolate(ValueTracker(0), ValueTracker(2), 0.5)` मान को तुरंत 1.0 पर सेट कर देता है (0 और 2 का मध्यबिंदु) — readout एक ही फ़्रेम में कूद जाता है।

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class InterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        tracker = ValueTracker(0.0)   # संख्या tracker
        lbl = DecimalNumber(0, num_decimal_places=2, color=YELLOW).scale(1.6).move_to(ORIGIN)   # readout label
        lbl.add_updater(lambda d: d.set_value(round(float(tracker.get_value()), 2)))   # हर फ़्रेम में मान पढ़ें और उसे प्रदर्शित करें
        self.add(lbl, tracker)   # दृश्य में जोड़ें
        win.play(tracker.animate.set_value(4.0), run_time=1.2)   # पहले 4.0 तक एनिमेट करें
        tracker.interpolate(ValueTracker(0.0), ValueTracker(2.0), 0.5, path_func=straight_path())   # सीधे 0.5 पर 0 और 2 का इंटरपोलेशन लें (तुरंत)
        print("after interpolate =", tracker.get_value())   #1.0
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: readout पहले एनिमेशन के साथ 0 से 4.0 तक स्क्रॉल होता है।

फिर `interpolate` दो अस्थायी `ValueTracker` (0 और 2) का उपयोग करके `alpha=0.5` पर मध्यबिंदु की गणना करता है और इस ऑब्जेक्ट का मान **तुरंत** 1.0 पर सेट कर देता है — संख्या एक ही फ़्रेम में 4.0 से 1.0 पर कूद जाती है।

यही `Transform` दो `ValueTracker` को ट्रांसफ़ॉर्म करते समय आंतरिक रूप से करता है; इसे स्वयं कॉल करना "सीधे कोई मध्यवर्ती मान सेट करना" वाले मामले के लिए उपयुक्त है।

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-interpolate.mp4" controls width="560"></video>

> नोट: `interpolate` एक तात्कालिक फ़ंक्शन है; सतत परिवर्तन के लिए `animate` को `Transform` को सौंपें।
>
> दो अस्थायी ऑब्जेक्ट `ValueTracker(0)` / `ValueTracker(2)` बनने के बाद फेंक दिए जाते हैं; केवल उनके point array का उपयोग होता है।

### ComplexValueTracker

```python
def ComplexValueTracker(value: float = 0, **kwargs: Any) -> None
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `value` | `complex` / `float` | `0` | प्रारंभिक complex मान |

> **रिटर्न करता है**: एक नया `ComplexValueTracker`। यह एक **complex** पैरामीटर ट्रैक करता है, और मान को आंतरिक रूप से `[real, imaginary, 0]` के रूप में संग्रहीत करता है, इसलिए `dot.move_to(ct.points)` इसे ज्यामितीय स्थिति के रूप में उपयोग कर सकता है। यह `get_value -> complex` और `set_value(value) -> Self` को ओवरराइड करता है।
>
> 0.21 पर विरासत में मिले अंकगणितीय ऑपरेटर **अप्रयोगनीय सिद्ध हुए** हैं (`tracker * 1j` / `tracker + 1` दोनों `TypeError: float argument must be a string or a real number, not 'complex'` उठाते हैं), जो दोनों इंजनों पर upstream व्यवहार के अनुरूप है।

#### उदाहरण: निर्देशांक के रूप में एक complex संख्या

`ComplexValueTracker(-2 + 1j)` से शुरू करके, एक नीला बिंदु updater के साथ सीधे `ct.points` का अनुसरण करता है; `animate.set_value(3 + 2j)` बिंदु को (-2, 1) से (3, 2) तक सहजता से ले जाता है।

```python
from real_time_manim import (
    Scene, Dot, Text, DecimalNumber, ValueTracker, ComplexValueTracker,
    BLUE, YELLOW, UP, DOWN, LEFT, RIGHT, ORIGIN, FadeIn, straight_path,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        ct = ComplexValueTracker(-2 + 1j)   # complex tracker: मान आंतरिक रूप से [real, imaginary, 0] के रूप में संग्रहीत होता है
        cdot = Dot(color=BLUE, radius=0.12)   # नीला बिंदु
        cdot.add_updater(lambda x: x.move_to(ct.points))   # बिंदु सीधे आंतरिक निर्देशांक का अनुसरण करता है
        lab = Text("z = -2.0 +1.0i", font_size=44, color=YELLOW).move_to(UP * 2.6)   #complex readout
        lab.add_updater(lambda m: m.become(
            Text("z = %.1f %+.1fi" % (ct.get_value().real, ct.get_value().imag),
                 font_size=44, color=YELLOW).move_to(UP * 2.6)))   #write real/imaginary part every frame
        self.add(cdot, ct, lab)   #add to the scene
        win.play(ct.animate.set_value(3 + 2j), run_time=1.7)   #animate the value: dot walks (-2, 1) -> (3, 2)
        cdot.clear_updaters()   # अनुसरण रोकें
        print("ct.get_value() =", ct.get_value())   #3+2j
        #प्रदर्शित नहीं किया जा सकता: ct * 1j / ct + 1 जैसा अंकगणित
        #    TypeError: float() argument must be a string or a real number, not 'complex'
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `ComplexValueTracker(-2 + 1j)` अपना मान point निर्देशांकों में `[real, imaginary, 0]` के रूप में संग्रहीत करता है, और नीले बिंदु का updater सीधे `move_to(ct.points)` कॉल करता है — complex संख्या वस्तुतः स्क्रीन निर्देशांक ही है।

`ct.animate.set_value(3 + 2j)` 1.7 सेकंड में वास्तविक भाग को -2 से 3 तक और काल्पनिक भाग को 1 से 2 तक खींच ले जाता है, और नीला बिंदु एक सीधी रेखा के अनुदिश सहजता से ऊपर-दाईं ओर उड़ जाता है; मान परिवर्तन पूरा होने पर अनुसरण रोक दिया जाता है और `ct.get_value()` (`3+2j`) प्रिंट होता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/10-ValueTracker-complex.mp4" controls width="560"></video>

> प्रदर्शित नहीं किया जा सकता: `ComplexValueTracker` का अंकगणित `ct * 1j` / `ct + 1` / `ct * 2` — **upstream व्यवहार**: `TypeError: float argument must be a string or a real number, not 'complex'` (वास्तविक point निर्देशांकों में संग्रहीत complex स्केलर को float के रूप में वापस पढ़ा जाता है)।
>
> `set_value` / `get_value` / `.animate` सभी ठीक काम करते हैं और इस पृष्ठ के हर अन्य पैरामीटर को रेंडर किया गया है; यदि आपको complex अंकगणित चाहिए, तो `get_value` लें, स्वयं गणना करें और `set_value` से वापस सेट करें।

---

इन्हें भी देखें: [अपडेटर](08-Updaters-Mobject-पर-मेथड्स.md) | [अपडेटर यूटिलिटीज़](08b-Updater-उपयोगिताएँ-मॉड्यूल-स्तर.md)
