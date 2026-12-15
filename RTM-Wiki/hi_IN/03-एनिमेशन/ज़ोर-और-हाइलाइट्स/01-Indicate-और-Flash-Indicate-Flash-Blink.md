# Indicate और Flash (Indicate, Flash, Blink)

तीन एनिमेशन जो क्षण भर के लिए दर्शक की नज़र किसी वस्तु पर खींचते हैं: स्केल-और-टिंट ज़ोर (`Indicate`), एक विकिरण करती चिंगारी (`Flash`), और चालू/बंद होती ब्लिंकिंग (`Blink`)।

## पैरामीटर

### `Indicate`

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

क्षण भर के लिए **वस्तु को बड़ा करता है, उसे हाइलाइट रंग में टिंट करता है, फिर उसे सामान्य अवस्था में लौटा देता है** (`rate_func=there_and_back` "वहाँ जाओ और वापस आओ" गति की गारंटी देता है); यह सबसे अधिक इस्तेमाल किया जाने वाला "यहाँ ध्यान दो" एनिमेशन है। **विरासत प्राप्त करता है** `Indicate(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह वस्तु जिस पर ज़ोर दिया जा रहा है |
| `scale_factor` | `float` | `1.2` | ज़ोर देते समय स्केल कारक |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | ज़ोर देते समय का रंग (समाप्त होने पर मूल रंग में बहाल हो जाता है)। RTM के अपने संस्करण का डिफ़ॉल्ट manim का **`YELLOW`** (`#F7D96F`, शुद्ध पीले की तुलना में क्रीमी) है — दोनों संस्करणों के डिफ़ॉल्ट रंग अलग हैं; उन्हें मेल कराने के लिए मान स्पष्ट रूप से पास करें |
| `rate_func` | `RateFunction` | `there_and_back` | वहाँ-और-वापस प्रगति वक्र |
| `run_time` | `float` | `1.0` (स्थिर) | कंस्ट्रक्टर का `kwargs.pop('run_time')` **सीधे निरस्त कर दिया जाता है**: `Indicate(sq, run_time=3)` का कोई प्रभाव नहीं होता और यह हमेशा `1.0` रहता है; अवधि बदलने के लिए इसे केवल **play स्तर पर** पास कर सकते हैं (`win.play(Indicate(...), run_time=1.4)` उस पर setattrs करता है) |
| `**kwargs` | … | — | `Animation` के सामान्य पैरामीटर (`reverse_rate_function`, `name`, …)। RTM का अपना `Indicate` **`Transform` का उपवर्ग नहीं है**, इसलिए `path_arc` जैसा कुछ पास करने का कोई प्रभाव नहीं होता (वह `**kwargs` में निगल लिया जाता है) |

> **लौटाता है**: एक `Indicate` इंस्टेंस।

एक पंक्ति का उदाहरण:

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

किसी बिंदु से बाहर की ओर **छोटी चमकती रेखाओं का एक वलय विकिरणित करता है** (प्रत्येक रेखा एक `ShowPassingFlash` है, जिन्हें एक `AnimationGroup` द्वारा संयोजित किया जाता है); `point` एक निर्देशांक बिंदु या एक mobject हो सकता है (स्वचालित रूप से उसका केंद्र लिया जाता है)। **विरासत प्राप्त करता है** `Flash(AnimationGroup)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (आवश्यक) | फ़्लैश का केंद्र |
| `line_length` | `float` | `0.2` | प्रत्येक रेखा की लंबाई |
| `num_lines` | `int` | `12` | रेखाओं की संख्या |
| `flash_radius` | `float` | `0.1` | केंद्र से रेखाओं के प्रारंभ तक की दूरी |
| `line_stroke_width` | `int` | `3` | रेखा की चौड़ाई |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | रेखा का रंग |
| `time_width` | `float` | `1` | `ShowPassingFlash` को पास की जाने वाली बीम चौड़ाई |
| `run_time` | `float` | `1.0` | अवधि |
| `**kwargs` | … | — | `animation_config` के रूप में संग्रहीत किए जाते हैं और प्रत्येक रेखा के `ShowPassingFlash` को पास किए जाते हैं (जैसे `rate_func=rush_from`) |

> **लौटाता है**: एक `Flash` इंस्टेंस।

एक पंक्ति का उदाहरण:

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

वस्तु को **ब्लिंक** कराता है: बार-बार `time_on` सेकंड के लिए दिखाया जाता है / `time_off` सेकंड के लिए छिपाया जाता है, `blinks` बार; अक्सर ब्लिंकिंग कर्सर के लिए `TypeWithCursor` के साथ संयोजित किया जाता है (देखें [01b-कर्सर-के-साथ-टाइपिंग-TypeWithCursor-UntypeWithCursor](../टेक्स्ट-और-संख्याएँ/01b-कर्सर-के-साथ-टाइपिंग-TypeWithCursor-UntypeWithCursor.md))। **विरासत प्राप्त करता है** `Blink(Succession)` ← `AnimationGroup` ← `Animation`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह वस्तु जिसे ब्लिंक कराया जा रहा है |
| `time_on` | `float` | `0.5` | हर बार दिखाई देने की अवधि |
| `time_off` | `float` | `0.5` | हर बार छिपे रहने की अवधि |
| `blinks` | `int` | `1` | ब्लिंक की संख्या |
| `hide_at_end` | `bool` | `False` | यदि `True` है, तो अंत में यह छिपा रहता है |
| `run_time` | `float` | `time_on`/`time_off`/`blinks` से परिकलित | `kwargs.pop('run_time')` **सीधे निरस्त कर दिया जाता है**: वास्तविक अवधि हमेशा `blinks × (time_on + time_off)` होती है (`hide_at_end=False` एक और `time_on` जोड़ता है); कंस्ट्रक्टर में `run_time=` पास करने का कोई प्रभाव नहीं होता |
| `**kwargs` | … | — | आंतरिक `Succession` को अग्रेषित किए जाते हैं (`run_time` को छोड़कर, ऊपर की पंक्ति देखें) |

> **लौटाता है**: एक `Blink` इंस्टेंस।

एक पंक्ति का उदाहरण:

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### उदाहरण: Indicate / Flash / Blink का एक-एक करके प्रदर्शन

पेज की क्लिप Indicate → Flash → Blink को उसी क्रम में प्रदर्शित करती है, प्रत्येक का एक खंड, और हर पैरामीटर स्क्रीन पर अंकित है।

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  फ़ाइल के अंत में __main__ द्वारा उपयोग किया जाता है


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   # शीर्षक में केवल ASCII है: दोनों इंजनों में फ़ॉन्ट फ़ॉलबैक विश्वसनीय रहता है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # पैरामीटर mobject ✓
                scale_factor=1.6,                        # पैरामीटर scale_factor=1.6 ✓ (डिफ़ॉल्ट 1.2)
                color=RED,                               # पैरामीटर color=RED ✓ (डिफ़ॉल्ट PURE_YELLOW)
                rate_func=there_and_back,                # पैरामीटर rate_func ✓ (स्पष्ट: वहाँ जाता है फिर वापस आता है)
            ),
            run_time=2.3,                                # पैरामीटर **kwargs(run_time): play स्तर पर ओवरराइड किया गया ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— चरण 2: Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # पैरामीटर point (mobject पास करने पर → उसका केंद्र) ✓
                line_length=0.3,                         # पैरामीटर line_length=0.3 ✓ (डिफ़ॉल्ट 0.2)
                num_lines=30,                            # पैरामीटर num_lines=30 ✓ (डिफ़ॉल्ट 12)
                flash_radius=0.18,                       # पैरामीटर flash_radius=0.18 ✓ (डिफ़ॉल्ट 0.1)
                line_stroke_width=5,                     # पैरामीटर line_stroke_width=5 ✓ (डिफ़ॉल्ट 3)
                color=RED,                               # पैरामीटर color=RED ✓ (डिफ़ॉल्ट PURE_YELLOW)
                time_width=1.5,                          # पैरामीटर time_width=1.5 ✓ (डिफ़ॉल्ट 1)
                run_time=2.0,                            # पैरामीटर run_time=1.2 ✓ (डिफ़ॉल्ट 1.0)
                rate_func=rush_from,                     # पैरामीटर **kwargs → प्रत्येक रेखा के ShowPassingFlash को पास किया गया ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— चरण 3: Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  # Blink वस्तु को नहीं जोड़ता: पहले उसे दृश्य में जोड़ें अन्यथा वह ब्लिंक नहीं कर सकता
        win.play(
            Blink(
                txt,                                     # पैरामीटर mobject ✓
                time_on=0.35,                            # पैरामीटर time_on=0.35 ✓ (डिफ़ॉल्ट 0.5)
                time_off=0.25,                           # पैरामीटर time_off=0.25 ✓ (डिफ़ॉल्ट 0.5)
                blinks=3,                                # पैरामीटर blinks=3 ✓ (डिफ़ॉल्ट 1)
                hide_at_end=True,                        # पैरामीटर hide_at_end=True ✓ (डिफ़ॉल्ट False: अंत में छिपा रहता है)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: यह एक RTM विंडो खोलता है, दृश्य को उससे बाँधता है, पहले शीर्षक लिखता है, फिर तीन खंडों का प्रदर्शन करता है।

- खंड 1: एक पैरामीटर कैप्शन और एक नीला वर्ग फ़ेड इन होते हैं, फिर `Indicate` वर्ग को 1.6× बड़ा करता है, उसे लाल रंग में टिंट करता है, और सामान्य अवस्था में लौटा देता है।
- खंड 2: एक गहरे-भूरे रंग का बिंदु, जिसके केंद्र से `Flash` 30 छोटी रेखाएँ विकिरणित करता है (`rate_func=rush_from` किरणों को बाहर की ओर तेज़ी से प्रक्षेपित करता है)।
- खंड 3: हरा टेक्स्ट "Blinking" पहले `self.add` द्वारा दृश्य में जोड़ा जाता है, फिर `time_on=0.35` / `time_off=0.25` के साथ 3 बार ब्लिंक करता है; `hide_at_end=True` पूरा होने पर उसे छिपा रखता है।

प्रत्येक खंड समाप्त होने पर अपने कैप्शन और वस्तु को फ़ेड आउट कर देता है; अंत में शीर्षक हटाया जाता है और विंडो बंद की जाती है।

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> नोट:
>
> - `Blink` **वस्तु को दृश्य में नहीं लाता** — पहले `self.add(txt)` भूल जाएँ तो आपको कुछ भी ब्लिंक न करता हुआ काला स्क्रीन मिलेगा (उदाहरण ठीक उसी पंक्ति से बचता है)।
> - `Indicate` के `rate_func` पर `there_and_back` जैसा **आने-जाने वाला** वक्र छोड़ना याद रखें: "वापस आने" वाला आधा हिस्सा उसी का काम है; एकतरफ़ा वक्र चुनेंगे तो वस्तु बड़ी और टिंटेड अवस्था में रुक जाएगी।
> - `Flash` के `**kwargs` सीधे प्रत्येक रेखा के `ShowPassingFlash` को पास किए जाते हैं; किरणों की लय बदलने के लिए `rate_func` को `Flash(...)` के अंदर रखें।
> - `Blink` का डिफ़ॉल्ट `hide_at_end=False` है, इसलिए ब्लिंक करने के बाद भी वस्तु वहीं रहती है; "काम होते ही गायब हो जाए" के लिए `True` पास करें।

इन्हें भी देखें: [Circumscribe और Focus](02-परिक्रमा-और-फ़ोकस-Circumscribe-FocusOn-Wiggle.md), [Sweeps और Waves](01b-स्वीप्स-और-वेव्स-ShowPassingFlash-ApplyWave.md), [Grow परिवार](../ग्रोथ/01-Grow-Grow-परिवार-बिंदु-केंद्र-किनारे-से.md)
