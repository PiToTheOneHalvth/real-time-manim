# अक्षर-दर-अक्षर लिखना और मिटाना: AddTextLetterByLetter और संबंधित क्लासें

तीन एनिमेशन क्लासें जो एक `Text` को एक बार में एक अक्षर दिखाती/छिपाती हैं। `AddTextLetterByLetter` और `RemoveTextLetterByLetter` रेंडर-सत्यापित हैं (दोनों इंजनों में फ़्रेम-दर-फ़्रेम संरेखित); `AddTextWordByWord` एक टूटा हुआ अपस्ट्रीम कार्यान्वयन है और अनुशंसित नहीं है (नीचे देखें)।

कर्सर के साथ टाइपराइटर प्रभाव के लिए [01b-कर्सर-के-साथ-टाइपिंग-TypeWithCursor-UntypeWithCursor](01b-कर्सर-के-साथ-टाइपिंग-TypeWithCursor-UntypeWithCursor.md) देखें। `Write`/`Unwrite` "एक स्ट्रोक में लिखना/मिटाना" हैं और निर्माण-और-हटाने वाले अध्याय में आते हैं, देखें [Create और ड्राइंग फ़ैमिली](../निर्माण-और-निष्कासन/01-Create-और-ड्राइंग-परिवार-Create-Write-DrawBorderThenFill-ShowPartial.md) और [रिवर्स रिमूवल](../निर्माण-और-निष्कासन/02-रिवर्स-रिमूवल-Uncreate-Unwrite-Add.md); यह पृष्ठ उन्हें कवर नहीं करता।

## पैरामीटर

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

एक `Text` को **एक बार में एक अक्षर पॉप आउट** कराता है (उसे अक्षर-दर-अक्षर दिखाता है, न कि उसे सहजता से फ़ेड इन करता है); `time_per_char` टाइपिंग की गति नियंत्रित करता है। जब `run_time` पास नहीं किया जाता, तो इसे स्वचालित रूप से `max(1/frame rate, time_per_char) * number of characters` के रूप में गणना किया जाता है। **केवल `Text` समर्थित है, `MathTex` नहीं**; खाली टेक्स्ट `ValueError` उत्पन्न करता है। **इनहेरिट करता है** `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text` | `Text` | — | अक्षर-दर-अक्षर दिखाया जाने वाला टेक्स्ट (खाली नहीं होना चाहिए) |
| `suspend_mobject_updating` | `bool` | `False` | क्या updaters को suspend करना है |
| `int_func` | `Callable` | `np.ceil` | प्रगति को राउंड करने वाला फ़ंक्शन (`ceil` = पहुँचते ही दिखाएँ) |
| `rate_func` | `Callable` | `linear` | एकसमान टाइपिंग गति |
| `time_per_char` | `float` | `0.1` | प्रति अक्षर न्यूनतम प्रदर्शन अंतराल (सेकंड) |
| `run_time` | `float \| None` | `None` | यदि पास नहीं किया गया, तो स्वचालित रूप से = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | यदि `True`, तो यह उल्टे क्रम में एकत्र करता है |
| `introducer` | `bool` | `True` | play से पहले दृश्य में जोड़ें |
| `**kwargs` | — | — | `ShowIncreasingSubsets`/`Animation` के सामान्य पैरामीटर |

> **रिटर्न करता है**: एक `AddTextLetterByLetter` इंस्टेंस।

वन-लाइनर:

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

पैरेंट का उल्टा प्लेबैक — **एक बार में एक अक्षर गायब हो जाता है** और पूरा होने पर दृश्य से हटा दिया जाता है। पैरेंट से एकमात्र अंतर डिफ़ॉल्ट्स का है, जो सिग्नेचर पहले ही दिखा रहा है। **इनहेरिट करता है** `RemoveTextLetterByLetter(AddTextLetterByLetter)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text` | `Text` | — | अक्षर-दर-अक्षर हटाया जा रहा टेक्स्ट |
| `suspend_mobject_updating` | `bool` | `False` | क्या updaters को suspend करना है |
| `int_func` | `Callable` | `np.ceil` | प्रगति को राउंड करने वाला फ़ंक्शन |
| `rate_func` | `Callable` | `linear` | एकसमान |
| `time_per_char` | `float` | `0.1` | प्रति अक्षर अंतराल (सेकंड) |
| `run_time` | `float \| None` | `None` | पैरेंट की तरह स्वचालित रूप से गणना किया जाता है |
| `reverse_rate_function` | `bool` | `True` | उल्टे क्रम में play करें (पैरेंट के `False` के विपरीत) |
| `introducer` | `bool` | `False` | play से पहले दृश्य में नहीं जोड़ा जाता (पैरेंट के `True` के विपरीत) |
| `remover` | `bool` | `True` | पूरा होने पर दृश्य से हटाएँ |
| `**kwargs` | — | — | `ShowIncreasingSubsets`/`Animation` के सामान्य पैरामीटर |

> **रिटर्न करता है**: एक `RemoveTextLetterByLetter` इंस्टेंस।

वन-लाइनर:

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (टूटा हुआ अपस्ट्रीम कार्यान्वयन, अनुशंसित नहीं)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

इसे "एक बार में एक शब्द" के रूप में दिखाना है, लेकिन अपस्ट्रीम सोर्स में `# TODO, this is broken...` एनोटेशन है और इसका डॉकस्ट्रिंग भी *वर्तमान में टूटा हुआ* कहता है: सादे `Text` को शब्दों में विभाजित करने से कुछ नहीं मिलता, इसलिए यह एक स्थिर फ़्रेम रेंडर करता है — वही परिणाम; यह एक अपस्ट्रीम बग है, RTM में कमी नहीं। **नए स्क्रिप्ट्स में अनुशंसित नहीं**; शब्द-दर-शब्द प्रभाव के लिए `Text` की लाइन-स्तरीय स्लाइसिंग और `LaggedStart(FadeIn)` का उपयोग करें। **इनहेरिट करता है** `AddTextWordByWord(Succession)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | शब्द-दर-शब्द दिखाया जा रहा टेक्स्ट |
| `run_time` | `float \| None` | `None` | कुल अवधि (यदि पास नहीं किया गया, तो आंतरिक सीक्वेंस से गणना की जाती है) |
| `time_per_char` | `float` | `0.06` | प्रति शब्द अंतराल |
| `**kwargs` | — | — | `Succession`/`AnimationGroup` के सामान्य पैरामीटर |

> **रिटर्न करता है**: एक `AddTextWordByWord` इंस्टेंस (बनाना अनुशंसित नहीं)।

#### उदाहरण: AddTextLetterByLetter / RemoveTextLetterByLetter का एक-एक करके प्रदर्शन

पेज क्लिप AddTextLetterByLetter → RemoveTextLetterByLetter को उसी क्रम में दर्शाता है, प्रत्येक का एक सेगमेंट, और स्क्रीन पर हर पैरामीटर लेबल किया गया है।

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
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


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   # title केवल ASCII का उपयोग करता है: दोनों इंजनों में फ़ॉन्ट फ़ॉलबैक विश्वसनीय रहता है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # पैरामीटर text ✓ (केवल Text समर्थित है)
                suspend_mobject_updating=False,        # पैरामीटर suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # पैरामीटर int_func=np.ceil ✓ (पहुँचते ही दिखाया जाता है)
                rate_func=linear,                      # पैरामीटर rate_func=linear ✓ (एकसमान टाइपिंग गति)
                time_per_char=0.25,                    # पैरामीटर time_per_char=0.25 ✓ (डिफ़ॉल्ट 0.1)
                run_time=3.7,                          # पैरामीटर run_time=2.4 ✓ (यदि पास नहीं किया गया, तो अक्षरों की संख्या से गणना की जाती है)
                reverse_rate_function=False,           # पैरामीटर reverse_rate_function=False ✓
                introducer=True,                       # पैरामीटर introducer=True ✓ (play से पहले दृश्य में जोड़ा जाता है)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— चरण 2: RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # पैरामीटर introducer=False → पहले हाथ से दृश्य में जोड़ा गया
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # पैरामीटर text ✓
                suspend_mobject_updating=False,        # पैरामीटर suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # पैरामीटर int_func=np.ceil ✓
                rate_func=linear,                      # पैरामीटर rate_func=linear ✓
                time_per_char=0.2,                     # पैरामीटर time_per_char=0.2 ✓
                run_time=3.2,                          # पैरामीटर run_time=2.0 ✓
                reverse_rate_function=True,            # पैरामीटर reverse_rate_function=True ✓ (पैरेंट के False के विपरीत)
                introducer=False,                      # पैरामीटर introducer=False ✓ (पैरेंट के True के विपरीत)
                remover=True,                          # पैरामीटर remover=True ✓ (पूरा होने पर दृश्य से हटा दिया जाता है)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: यह पहले शीर्षक लिखता है, फिर टाइपिंग के दो सेगमेंट प्रदर्शित करता है।

- सेगमेंट 1: नीला "Typing..." `time_per_char=0.25` के साथ एक बार में एक अक्षर पॉप आउट करता है (`run_time=2.4` स्वचालित अवधि को ओवरराइड करता है)।
- सेगमेंट 2: लाल "Vanishing" को पहले दृश्य में `self.add` किया जाता है (`introducer=False` इसे स्वचालित रूप से इंट्रोड्यूस नहीं करता), फिर `reverse_rate_function=True` के साथ अंत से एक बार में एक अक्षर गायब होता है; `remover=True` पूरा होने पर पूरे टेक्स्ट को दृश्य से हटा देता है।

कंसोल में चलने के बाद आप इसे गिन सकते हैं: प्रत्येक सेगमेंट के अक्षरों की संख्या × `time_per_char` उसकी लय बताती है।

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> नोट:
>
> - `RemoveTextLetterByLetter` का डिफ़ॉल्ट `introducer=False` है: **पहले `self.add(...)` के बिना ऑब्जेक्ट दृश्य में बिल्कुल नहीं होता** और एनिमेशन बिना किसी ऑब्जेक्ट के ही चलता रहता है; पैरेंट `AddTextLetterByLetter` इसका उल्टा है (`introducer=True` इसे स्वचालित रूप से इंट्रोड्यूस करता है)।
> - दोनों क्लासें **केवल `Text` समर्थित करती हैं**; उन्हें `MathTex` देने पर गड़बड़ हो जाती है।
> - `run_time` के लिए, यदि आप "एकसमान टाइपिंग" चाहते हैं, तो उसे `time_per_char * number of characters` के अनुसार पर्याप्त दें; बहुत कम देंगे तो अक्षर सटे-सटे पॉप आउट होंगे।
