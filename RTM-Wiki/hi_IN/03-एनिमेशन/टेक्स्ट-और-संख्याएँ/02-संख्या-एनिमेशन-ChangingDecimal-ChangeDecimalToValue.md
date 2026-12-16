# संख्या एनिमेशन: ChangingDecimal / ChangeDecimalToValue

दो एनिमेशन क्लास जो `DecimalNumber` के प्रदर्शित मान में परिवर्तन चलाते हैं — एक अपना मान मनमाना फ़ंक्शन से लेता है, दूसरा वर्तमान मान से लक्ष्य मान तक रैखिक रूप से कूदता है।

## पैरामीटर

### `ChangingDecimal` 

```python
ChangingDecimal(decimal_mob, number_update_func, suspend_mobject_updating=False, **kwargs)
```

आपके द्वारा दिए गए फ़ंक्शन `f(alpha) -> value` के अनुसार `DecimalNumber` जो संख्या प्रदर्शित करता है उसे लगातार बदलता है (हर फ़्रेम `set_value(f(rate_func(alpha)))`), इसलिए यह कोई भी समय-से-मान मैपिंग कर सकता है। गैर-`DecimalNumber` इनपुट `TypeError` उठाता है। **इनहेरिट करता है** `ChangingDecimal(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | एनिमेट किया जा रहा संख्या ऑब्जेक्ट (एक `DecimalNumber` होना चाहिए) |
| `number_update_func` | `Callable[[float], float]` | — | प्रगति `alpha` लेता है और प्रदर्शित करने के लिए मान लौटाता है |
| `suspend_mobject_updating` | `bool` | `False` | updaters को suspend करना है या नहीं (डिफ़ॉल्ट रूप से यह suspend नहीं होता, इसलिए यह `ValueTracker` के साथ सह-अस्तित्व में रह सकता है) |
| `**kwargs` | … | — | `Animation` के सामान्य पैरामीटर (`run_time`, `rate_func`, …) |

> **लौटाता है**: एक `ChangingDecimal` इंस्टेंस।

एक पंक्ति:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangingDecimal(number, lambda a: 5 * a, run_time=3))
win.play(Wait(1))
```

### `ChangeDecimalToValue` 

```python
ChangeDecimalToValue(decimal_mob, target_number, **kwargs)
```

**एक `DecimalNumber` को वर्तमान मान से लक्ष्य मान तक रैखिक रूप से इंटरपोलेट करता है** (आंतरिक रूप से `lambda a: interpolate(start, target, a)`); यह सबसे आम "काउंटर X पर कूदता है" मुहावरा है। **इनहेरिट करता है** `ChangeDecimalToValue(ChangingDecimal)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `decimal_mob` | `DecimalNumber` | — | एनिमेट किया जा रहा संख्या ऑब्जेक्ट |
| `target_number` | `int` | — | लक्ष्य मान; स्रोत `int` एनोटेट करता है, लेकिन यह वास्तव में `interpolate` से गुज़रता है, इसलिए float पास करना भी उतना ही अच्छा काम करता है |
| `**kwargs` | … | — | `ChangingDecimal` का `suspend_mobject_updating=False` और `Animation` के सामान्य पैरामीटर (जैसे `run_time=3`) |

> **लौटाता है**: एक `ChangeDecimalToValue` इंस्टेंस।

एक पंक्ति:

```python
number = DecimalNumber(0)
self.add(number)
win.play(ChangeDecimalToValue(number, 10, run_time=3))
```

> सुझाव: **दीर्घकालिक रूप से** कोई मान प्रदर्शित करने वाले `ValueTracker` **का अनुसरण** करने के लिए updater अधिक उपयुक्त है: `number.add_updater(lambda n: n.set_value(tracker.get_value()))` — यही इस पृष्ठ की क्लिप का तीसरा खंड है।
>
> मैनुअल का यह अनुभाग केवल ऊपर दी गई दो क्लास को कवर करता है। RTM `TextDecimalNumber` भी निर्यात करता है (पहले से समर्थित, `real_time_manim.animations.text`), लेकिन मैनुअल इसके सिग्नेचर का दस्तावेज़ीकरण नहीं करता, इसलिए यह पृष्ठ इसका विवरण नहीं देता।

#### उदाहरण: ChangingDecimal / ChangeDecimalToValue / ValueTracker अनुसरण

पृष्ठ का क्लिप ChangingDecimal → ChangeDecimalToValue → ValueTracker+updater को उसी क्रम में प्रदर्शित करता है, प्रत्येक खंड एक-एक करके, और हर पैरामीटर स्क्रीन पर लेबल किया गया है।

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    ChangeDecimalToValue,
    ChangingDecimal,
    DecimalNumber,
    Scene,
    Text,
    ValueTracker,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  फ़ाइल के अंत में __main__ द्वारा उपयोग किया जाता है


class Page_02_Number_Animations(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("ChangingDecimal / ChangeDecimalToValue",
                     font_size=34, color=GREEN).to_edge(UP)   #title केवल ASCII का उपयोग करता है: दोनों इंजनों में फ़ॉन्ट fallback विश्वसनीय रहता है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: ChangingDecimal(decimal_mob, number_update_func, ...) ——
        s1a = Text("ChangingDecimal(num, lambda a: 5 * a,", font_size=30, color=GREY_B)
        s1b = Text("    suspend_mobject_updating=False, run_time=3.7,", font_size=30, color=GREY_B)
        s1c = Text("    rate_func=linear)", font_size=30, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n01 = DecimalNumber(0, num_decimal_places=2, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        self.add(n01)
        win.play(
            ChangingDecimal(
                n01,                                  # पैरामीटर decimal_mob ✓ (एक DecimalNumber होना चाहिए)
                lambda a: 5 * a,                      # पैरामीटर number_update_func ✓: f(alpha) -> value
                suspend_mobject_updating=False,       # पैरामीटर suspend_mobject_updating=False ✓ (ValueTracker के साथ सह-अस्तित्व में रह सकता है)
                run_time=3.7,                         # पैरामीटर **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # पैरामीटर **kwargs: rate_func=linear ✓
            ),
        )
        win.play(Wait(0.9))
        win.play(FadeOut(sig1), FadeOut(n01), run_time=1.0)

        # —— चरण 2: ChangeDecimalToValue(decimal_mob, target_number, ...) ——
        s2a = Text("ChangeDecimalToValue(num, target_number=10,",
                   font_size=30, color=GREY_B)
        s2b = Text("    run_time=3.7, rate_func=linear,", font_size=30, color=GREY_B)
        s2c = Text("    suspend_mobject_updating=False)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        n02 = DecimalNumber(0, num_decimal_places=2, color=RED).next_to(sig2, DOWN, buff=0.9)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(n02)
        win.play(
            ChangeDecimalToValue(
                n02,                                  # पैरामीटर decimal_mob ✓
                10,                                   # पैरामीटर target_number=10 ✓ (स्रोत int एनोटेट करता है; float भी उतना ही अच्छा काम करता है)
                run_time=3.7,                         # पैरामीटर **kwargs: run_time=2.4 ✓
                rate_func=linear,                     # पैरामीटर **kwargs: rate_func=linear ✓
                suspend_mobject_updating=False,       # पैरामीटर **kwargs: ChangingDecimal से इनहेरिट किया गया ✓
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig2), FadeOut(n02), run_time=1.0)

        # —— चरण 3: पृष्ठ का "सुझाव" — दीर्घकालिक अनुसरण के लिए ValueTracker + updater का उपयोग करें ——
        s3a = Text("tracker = ValueTracker(0)", font_size=30, color=GREY_B)
        s3b = Text("num.add_updater(lambda n: n.set_value(tracker.get_value()))",
                   font_size=30, color=GREY_B)
        s3c = Text("win.play(tracker.animate.set_value(7.5), run_time=3.2)",
                   font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        tracker = ValueTracker(0)
        n03 = DecimalNumber(0, num_decimal_places=1, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        n03.add_updater(lambda n: n.set_value(tracker.get_value()))
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(n03)
        win.play(tracker.animate.set_value(7.5), run_time=3.2, rate_func=linear)
        n03.clear_updaters()
        win.play(FadeOut(sig3), FadeOut(n03), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Number_Animations,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Number-Animations.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: तीनों खंड "संख्या बदलना" हैं।

- खंड 1: नीला `DecimalNumber` `lambda a: 5 * a` के साथ `ChangingDecimal` का उपयोग करके 0.00 से 5.00 तक समान रूप से चढ़ता है (`rate_func=linear`, 2.4 s)।
- खंड 2: लाल संख्या `ChangeDecimalToValue` का उपयोग करके वर्तमान मान से सीधे 10.00 तक कूदती है।
- खंड 3 दीर्घकालिक अनुसरण का मुहावरा प्रदर्शित करता है — एक `ValueTracker` को 0 से 7.5 तक धकेला जाता है और `num.add_updater(...)` हरे नंबर को हर फ़्रेम उसका मान पढ़ने देता है (पूरा होने पर, `clear_updaters()` इसे अनबाइंड करता है)।

पहले दो खंड "वन-शॉट" एनिमेशन हैं जबकि तीसरा "बाइंडिंग" है, और यही इस पृष्ठ का सबसे उपयोगी सबक है।

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/02-Number-Animations.mp4" controls width="560"></video>

> नोट:
>
> - `ChangingDecimal`/`ChangeDecimalToValue` केवल `DecimalNumber` स्वीकार करते हैं; उन्हें कोई अन्य प्रकार देने पर `TypeError` उठता है।
> - ये **वन-शॉट** एनिमेशन हैं: समाप्त होने पर संख्या अंतिम बिंदु पर रुक जाती है; यह अनुसरण जारी रखेगा ऐसी अपेक्षा न करें।
> - "ऐसी संख्या जो हमेशा किसी मात्रा का अनुसरण करे" के लिए, तीसरे खंड का `add_updater` मुहावरा उपयोग करें, और अनबाइंड करने से पहले `clear_updaters()` याद रखें; अन्यथा `FadeOut` जैसे बाद के ऑपरेशन भी updater द्वारा पुराने मान पर वापस खींचे जाते रहेंगे।

इन्हें भी देखें: [अपडेटर एनिमेशन](../अपडेटर-एनिमेशन/01-Updater-एनिमेशन-और-updater-टूल्स-UpdateFromFunc-और-इसके-साथी.md) · [राइटिंग और अनराइटिंग](01-अक्षर-दर-अक्षर-लिखना-और-मिटाना-AddTextLetterByLetter-और-संबंधित-क्लासें.md) · [ValueTracker](../../02-Mobject/10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md)
