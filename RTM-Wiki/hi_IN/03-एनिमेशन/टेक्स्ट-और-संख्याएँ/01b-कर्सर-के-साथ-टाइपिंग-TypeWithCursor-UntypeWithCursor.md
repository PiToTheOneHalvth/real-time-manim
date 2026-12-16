# कर्सर के साथ टाइपिंग: TypeWithCursor / UntypeWithCursor

टाइपराइटर प्रभाव जिसमें प्रत्येक अक्षर टाइप होते समय एक कर्सर mobject अंत का अनुसरण करता है, और इसका रिवर्स-प्लेबैक संस्करण।

## पैरामीटर

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

अक्षर-दर-अक्षर टाइप करता है जबकि **एक कर्सर अंत का अनुसरण करता है**, अक्षर टाइप होते जाने पर दाईं ओर बढ़ता है (`buff` अंतराल नियंत्रित करता है); समाप्त होने पर आप कर्सर को रखने या छिपाने का चयन कर सकते हैं। पूर्ण इनपुट प्रभाव के लिए अक्सर `Blink` के साथ संयोजित किया जाता है (देखें [01-Indicate-और-Flash-Indicate-Flash-Blink](../ज़ोर-और-हाइलाइट्स/01-Indicate-और-Flash-Indicate-Flash-Blink.md))।

**इनहेरिट करता है** `TypeWithCursor(ShowIncreasingSubsets) ← Animation`। `run_time=None` के साथ इसे स्वचालित रूप से `time_per_char × number of characters` के रूप में गणना किया जाता है (नमूना टिप्पणियों में 0.14×9=1.26 s ठीक यही है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text` | `Text` | — | टाइप किया जाने वाला टेक्स्ट |
| `cursor` | `Mobject` | — (आवश्यक, कोई डिफ़ॉल्ट नहीं) | कर्सर (जैसे एक पतला आयत / अंडरस्कोर); एनिमेशन के दौरान इसे अस्थायी रूप से पुनःस्थापित किया जाता है |
| `buff` | `float` | `0.1` | कर्सर और अंतिम अक्षर के बीच का अंतराल |
| `keep_cursor_y` | `bool` | `True` | `True` कर्सर का y पूरे टेक्स्ट के केंद्र पर रखता है, अन्यथा यह वर्तमान अक्षर के केंद्र का अनुसरण करता है |
| `leave_cursor_on` | `bool` | `True` | एनिमेशन समाप्त होने के बाद कर्सर रखना है या नहीं (`False` इसे छिपा देता है) |
| `time_per_char` | `float` | `0.1` | प्रति अक्षर अंतराल (यह `run_time=None` होने पर स्वचालित अवधि भी निर्धारित करता है) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | इसे स्पष्ट रूप से पास करने पर स्वचालित मान ओवरराइड हो जाता है |
| `rate_func` | `Callable` | `smooth` (`Animation` डिफ़ॉल्ट) | RTM के अपने संस्करण में CE के `AddTextLetterByLetter` का `linear` डिफ़ॉल्ट **नहीं** है |
| `reverse_rate_function` | `bool` | `False` | उल्टा (`**kwargs` के माध्यम से `Animation` को अग्रेषित, **स्पष्ट पैरामीटर नहीं**) |
| `introducer` | `bool` | `False` (`Animation` डिफ़ॉल्ट) | RTM का अपना संस्करण **इसे पिन नहीं करता** (यह `Animation` के डिफ़ॉल्ट `False` से जाता है और स्पष्ट रूप से `True` पास किया जा सकता है, जैसा नमूना करता है) |
| `**kwargs` | — | — | `Animation` के सामान्य पैरामीटर (`suspend_mobject_updating`, …)। RTM संस्करण में CE के `AddTextLetterByLetter` से `int_func` / `suspend_mobject_updating=False` डिफ़ॉल्ट नहीं हैं |

> **रिटर्न करता है**: एक `TypeWithCursor` इंस्टेंस।

एक पंक्ति में:

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

कर्सर के साथ **उल्टी टाइपिंग** (अक्षर अंत से एक-एक करके गायब होते हैं, कर्सर साथ-साथ चलता है), पूरा होने पर दृश्य से हटा दिया जाता है — उस शॉट के लिए जहाँ "यह इनपुट हटा दिया जाता है"। **इनहेरिट करता है** `UntypeWithCursor(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `text` | `Text` | — | अक्षर-दर-अक्षर हटाया जा रहा टेक्स्ट |
| `cursor` | `VMobject` | — (**आवश्यक, कोई डिफ़ॉल्ट नहीं**) | RTM के अपने संस्करण में `cursor` **दूसरा स्थितीय आवश्यक पैरामीटर** है, जिसका कोई `None` डिफ़ॉल्ट नहीं है |
| `buff` | `float` | `0.1` | कर्सर और अंतिम अक्षर के बीच का अंतराल |
| `keep_cursor_y` | `bool` | `True` | कर्सर का y लॉक करता है |
| `leave_cursor_on` | `bool` | `True` | पूरा होने पर कर्सर रखना है या नहीं |
| `time_per_char` | `float` | `0.1` | प्रति अक्षर अंतराल |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | इसे स्पष्ट रूप से पास करने पर स्वचालित मान ओवरराइड हो जाता है |
| `reverse_rate_function` / `remover` | — | — | RTM के अपने संस्करण में **इनमें से कोई भी पैरामीटर नहीं है** (`introducer` भी नहीं); उल्टी दिशा क्लास में हार्ड-कोडेड है (`index = n - floor(alpha*n)`), इसलिए `remover`/`introducer` केवल `**kwargs` के माध्यम से `Animation` को पास किए जा सकते हैं, और `clean_up_from_scene` बेस क्लास का `pass` है, इसलिए पूरा होने पर यह वास्तव में दृश्य से कुछ नहीं हटाता। केवल ManimCE के संस्करण में ये दो स्पष्ट पैरामीटर हैं |
| `**kwargs` | — | — | `Animation` के सामान्य पैरामीटर (`rate_func`, आदि) |

> **रिटर्न करता है**: एक `UntypeWithCursor` इंस्टेंस।

एक पंक्ति में:

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### उदाहरण: TypeWithCursor / UntypeWithCursor का मद-दर-मद प्रदर्शन

पेज क्लिप TypeWithCursor (इसके पूरा होने के बाद कर्सर के दो बार ब्लिंक करने सहित) → UntypeWithCursor को उसी क्रम में प्रदर्शित करती है, प्रत्येक के लिए एक खंड, और स्क्रीन पर हर पैरामीटर लेबल किया गया है।

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  फ़ाइल के अंत में __main__ द्वारा उपयोग किया गया


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   #शीर्षक केवल ASCII का उपयोग करता है: दोनों इंजनों में फ़ॉन्ट फ़ॉलबैक विश्वसनीय रहता है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                           leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # कर्सर का रंग: कर्सर बनाते समय सेट किया गया
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # पैरामीटर text ✓
                cur01,                                # पैरामीटर cursor ✓ (एक पतला आयताकार कर्सर, RED)
                buff=0.12,                            # पैरामीटर buff=0.12 ✓ (डिफ़ॉल्ट 0.1: कर्सर और अंतिम अक्षर के बीच का अंतराल)
                keep_cursor_y=True,                   # पैरामीटर keep_cursor_y=True ✓ (y पूरे टेक्स्ट के केंद्र पर लॉक)
                leave_cursor_on=True,                 # पैरामीटर leave_cursor_on=True ✓ (पूरा होने पर कर्सर रहता है)
                time_per_char=0.14,                   # पैरामीटर time_per_char=0.14 ✓ (डिफ़ॉल्ट 0.1)
                reverse_rate_function=False,          # पैरामीटर reverse_rate_function=False ✓
                introducer=True,                      # पैरामीटर introducer=True ✓ (खेलने से पहले दृश्य में जोड़ा गया)
            ),
            Wait(2.5),                                # स्वचालित run_time (=0.14*9=1.26s) से थोड़ा लंबा ताकि अंतिम फ़्रेम alpha 1 तक पहुँचे
        )
        win.play(                                     # पेज उदाहरण: टाइपिंग के बाद कर्सर को दो बार ब्लिंक करें
            Blink(
                cur01,                                # पैरामीटर mobject ✓
                time_on=0.3,                          # पैरामीटर time_on=0.3 ✓
                time_off=0.3,                         # पैरामीटर time_off=0.3 ✓
                blinks=2,                             # पैरामीटर blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— चरण 2: UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                             introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # पैरामीटर introducer=False → पहले हाथ से दृश्य में जोड़ा गया
        win.play(
            UntypeWithCursor(
                txt02,                                # पैरामीटर text ✓
                cur02,                                # पैरामीटर cursor ✓
                buff=0.12,                            # पैरामीटर buff ✓ (TypeWithCursor से इनहेरिट किया गया)
                keep_cursor_y=True,                   # पैरामीटर keep_cursor_y ✓
                leave_cursor_on=True,                 # पैरामीटर leave_cursor_on ✓
                time_per_char=0.14,                   # पैरामीटर time_per_char=0.14 ✓
                reverse_rate_function=True,           # पैरामीटर reverse_rate_function=True ✓ (पैरेंट के False के विपरीत)
                introducer=False,                     # पैरामीटर introducer=False ✓ (पैरेंट के True के विपरीत)
                remover=True,                         # पैरामीटर remover=True ✓ (पूरा होने पर दृश्य से हटा दिया गया)
            ),
            Wait(2.5),                                # ऊपर की तरह: अवधि बढ़ाएँ ताकि अंतिम फ़्रेम alpha 1 तक पहुँचे
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: दो खंड, एक आगे टाइप करता है और एक उल्टे क्रम में हटाता है।

- पहला खंड एक टाइपराइटर है: "Inserting" के आरंभ से एक पतला लाल आयताकार कर्सर जोड़ा जाता है; `TypeWithCursor` इसे `time_per_char=0.14` के साथ अक्षर-दर-अक्षर टाइप करता है जबकि कर्सर इसके पीछे दाईं ओर बढ़ता है (`buff=0.12` एक अंतराल छोड़ता है); टाइपिंग समाप्त होने पर कर्सर रहता है (`leave_cursor_on=True`) और `Blink` इसे दो बार चमकाता है; `Wait(1.6)` इस बीट को स्वचालित अवधि (0.14×9=1.26 s) से आगे बढ़ाता है ताकि अंतिम फ़्रेम प्रगति 1 तक पहुँचे।
- दूसरा खंड उल्टा चलता है: "Deleting" और कर्सर को पहले `self.add` के द्वारा दृश्य में जोड़ा जाता है (`introducer=False`); `UntypeWithCursor` अंत से एक-एक करके अक्षर हटाता है जबकि कर्सर को उनके साथ पीछे खींचा जाता है, और समाप्त होने पर पूरा टेक्स्ट दृश्य से हटा दिया जाता है।

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> नोट:
>
> - कर्सर केवल एक सामान्य mobject है, इसलिए **इसका रंग/मोटाई बनाते समय सेट की जाती है** (नमूना एक पतला लाल आयत उपयोग करता है); एनिमेशन सिग्नेचर में कोई रंग पैरामीटर नहीं है।
> - `UntypeWithCursor` का `introducer` RTM के अपने संस्करण में **स्पष्ट पैरामीटर नहीं है** (यह `**kwargs` के माध्यम से `Animation` तक पहुँचता है, डिफ़ॉल्ट `False`) — पहले `self.add(text, cursor)` के बिना ऑब्जेक्ट दृश्य में नहीं होता और एनिमेशन कुछ भी नहीं पर घूमता है।
> - यदि आप टाइपिंग की लय को नियतात्मक बनाना चाहते हैं, तो `Blink` जैसे अपनी कुल अवधि रखने वाले एनिमेशन को प्ले-स्तर के `run_time` से संपीड़ित न करें: दोनों "छोटा किए गए अर्थ" को अलग-अलग ढंग से संभालते हैं और ब्लिंक चरण खिसक जाता है (नमूने का `Blink(..., run_time=1.2)` ठीक यही मामला है, तुलना नोट देखें)।

प्रदर्शित नहीं:

- कर्सर का "रंग" एनिमेशन सिग्नेचर में नहीं है — `cursor` केवल एक mobject है, और इसका रंग आयत बनाते समय सेट किया जाता है (नमूना RED उपयोग करता है, पेज उदाहरण GREY_A उपयोग करता है)।
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — RTM के अपने संस्करण में **इनमें से कोई भी पैरामीटर नहीं है** (उल्टी दिशा क्लास में हार्ड-कोडेड है, और `remover` पास किए जाने पर भी इसे दृश्य से नहीं हटाता)।
- `**kwargs` में शेष सामान्य पैरामीटर का कोई दृश्य प्रभाव नहीं है।

इन्हें भी देखें: [Writing and Unwriting](01-अक्षर-दर-अक्षर-लिखना-और-मिटाना-AddTextLetterByLetter-और-संबंधित-क्लासें.md) · [Number Animations](02-संख्या-एनिमेशन-ChangingDecimal-ChangeDecimalToValue.md)
