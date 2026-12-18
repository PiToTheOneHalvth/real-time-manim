# परिक्रमा और फ़ोकस (Circumscribe, FocusOn, Wiggle)

तीन ध्यानाकर्षण एनिमेशन: किसी वस्तु के चारों ओर खींचा गया अस्थायी फ़्रेम, एक फ़ोकस पर सिकुड़ती हुई चमक, और किसी वस्तु का तेज़ "हिलना"।

## पैरामीटर

### `Circumscribe`

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**वस्तु के चारों ओर एक अस्थायी फ़्रेम खींचता है और फिर उसे मिटा देता है**; **ध्यान दें कि `shape` एक क्लास लेता है, इंस्टेंस नहीं**।

दोनों संस्करण `shape` को अलग-अलग तरीके से मान्य करते हैं:

- **CE संस्करण** केवल `Rectangle` / `Circle` स्वीकार करता है और बाकी किसी भी चीज़ के लिए `ValueError("shape should be either Rectangle or Circle.")` उठाता है।
- **RTM का अपना संस्करण नहीं उठाता**: `shape is Rectangle` होने पर `SurroundingRectangle` से जाता है, और **बाकी सब कुछ `Circle` माना जाता है** (कोई `Dot` या इसी तरह की चीज़ पास करने पर चुपचाप एक वृत्त खींच दिया जाता है)।

**उत्तराधिकार में लेता है** `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (RTM की अपनी श्रृंखला CE की श्रृंखला के समरूप है)।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह वस्तु जिसके चारों ओर घेरा बनाया जा रहा है |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | फ़्रेम का आकार देने वाली **क्लास** (`Rectangle` या `Circle`) |
| `fade_in` | `bool` | `False` | फ़्रेम फ़ेड-इन होता है (और खींचने की दिशा उलट जाती है) |
| `fade_out` | `bool` | `False` | फ़्रेम फ़ेड-आउट होता है |
| `time_width` | `float` | `0.3` (सेंटिनल डिफ़ॉल्ट) | अब जोड़ा गया है (2026-10-16, परीक्षण `tests/test_gap_indication_fade.py`): जब **स्पष्ट रूप से** पास किया जाए (स्पष्ट `0.3` सहित) तो ग़ैर-फ़ेड शाखा `ShowPassingFlash` बीम अर्थशास्त्र पर चली जाती है (प्रत्येक फ़्रेम में केवल `time_width` चौड़ाई का एक छोटा हिस्सा प्रकाशित होता है); **जब नहीं पास किया जाए तो पुराना `Create` क्रमिक चित्रण बना रहता है** (मौजूदा रेंडर फ़्रेम-दर-फ़्रेम अपरिवर्तित रहते हैं; डिफ़ॉल्ट को एक सेंटिनल ऑब्जेक्ट से पहचाना जाता है और `signature` अब भी `0.3` ही प्रिंट करता है); `fade_in`/`fade_out=True` शाखा इस पैरामीटर को **अनदेखा** करती है (इस पृष्ठ के दोनों उदाहरण फ़ेड शाखा का उपयोग करते हैं) |
| `buff` | `float` | `SMALL_BUFF` | फ़्रेम और वस्तु के बीच का अंतराल |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | फ़्रेम का रंग। RTM का अपना संस्करण डिफ़ॉल्ट के रूप में `None` लिखता है और आंतरिक रूप से manim के **`YELLOW`** (क्रीमी रंगत वाले) पर लौट आता है |
| `run_time` | `float` | `1` | कुल अवधि (फ़ेड मोड में इसे दोनों हिस्सों के बीच बराबर बाँट दिया जाता है) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | फ़्रेम की रेखा की चौड़ाई |
| `**kwargs` | … | — | आंतरिक `Succession` और उसके उप-एनिमेशन को अग्रेषित किए जाते हैं |

> **लौटाता है**: एक `Circumscribe` इंस्टेंस।

एक पंक्ति वाला उदाहरण:

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn`

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

एक "फ़ोकस" प्रभाव जिसमें **एक बड़ी चमक सिकुड़कर लक्ष्य बिंदु तक आती है** और एक छोटा चमकीला बिंदु छोड़ देती है (आंतरिक रूप से यह पहले त्रिज्या = स्क्रीन त्रिज्या वाला एक बड़ा `Dot` बनाता है, फिर उसे लक्ष्य से जुड़े एक छोटे बिंदु में रूपांतरित करता है); समाप्त होने पर यह स्वतः हट जाता है (`remover=True`)। **उत्तराधिकार में लेता है** `FocusOn(Transform)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (आवश्यक) | फ़ोकस बिंदु; जब कोई mobject दिया जाए, तो उसका केंद्र उपयोग किया जाता है |
| `opacity` | `float` | `0.2` | फ़ोकस करने के बाद चमक की अपारदर्शिता |
| `color` | `ParsableManimColor` | `GREY` | चमक का रंग |
| `run_time` | `float` | `2` | अवधि |
| `**kwargs` | … | — | `Transform`/`Animation` के सामान्य पैरामीटर |

> **लौटाता है**: एक `FocusOn` इंस्टेंस।

एक पंक्ति वाला उदाहरण:

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle`

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

वस्तु **थोड़ी सी बड़ी होती है और उसी स्थान पर `n_wiggles` बार बाएँ-दाएँ झूलती है**, फिर सामान्य हो जाती है (`wiggle` रेट फ़ंक्शन का उपयोग करते हुए), जैसे उसे "हिला दिया गया" हो; `ApplyWave` से अंतर यह है कि `Wiggle` पूरी वस्तु को झुलाता है जबकि `ApplyWave` उसके भीतर से एक तरंग प्रसारित करता है। **उत्तराधिकार में लेता है** `Wiggle(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह वस्तु जिसे हिलाया जा रहा है |
| `scale_value` | `float` | `1.1` | अस्थायी रूप से बड़ा होने की मात्रा |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | एक झूले का कोण |
| `n_wiggles` | `int` | `6` | झूलों की संख्या |
| `scale_about_point` | `Point3DLike \| None` | `None` | स्केलिंग का केंद्र; `None` होने पर वस्तु का केंद्र उपयोग होता है |
| `rotate_about_point` | `Point3DLike \| None` | `None` | घूर्णन का केंद्र; `None` होने पर वस्तु का केंद्र उपयोग होता है |
| `run_time` | `float` | `2` | अवधि |
| `**kwargs` | … | — | `Animation` के सामान्य पैरामीटर |

> **लौटाता है**: एक `Wiggle` इंस्टेंस।

एक पंक्ति वाला उदाहरण:

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### उदाहरण: दोनों Circumscribe फ़्रेम / FocusOn / Wiggle को मद-दर-मद प्रदर्शित किया गया

पृष्ठ का क्लिप Circumscribe (आयत) → Circumscribe (वृत्त) → FocusOn → Wiggle इसी क्रम में दिखाता है, प्रत्येक का एक खंड, और स्क्रीन पर हर पैरामीटर अंकित रहता है।

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  used by __main__ at the end of the file


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # parameters w=1280 / h=720 / hidden=True
        win.scene = self                          # parameter win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   #title uses ASCII only: font fallback stays reliable in both engines
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— step 1: Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # parameter mobject ✓
            shape=Rectangle,                         # parameter shape=Rectangle (a class, not an instance) ✓
            fade_in=False,                           # parameter fade_in=False ✓
            fade_out=True,                           # parameter fade_out=True ✓ (default False: the frame fades out)
            time_width=0.3,                          # parameter time_width=0.3 (here fade_out=True: the fade branch ignores this parameter)
            buff=SMALL_BUFF,                         # parameter buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # parameter color=PURE_YELLOW ✓
            run_time=2.5,                            # parameter run_time=1.6 ✓ (fade mode splits it evenly between the two halves)
            stroke_width=6,                          # parameter stroke_width=6 ✓ (default 4)
        )
        # add the label lbl to the scene by hand (Circumscribe's .mobject is None and carries no text);
        # since 2026-10-16 the frame _frame is also brought into the scene automatically by the play layer's "grouped sub-animation presentation",
        # so the self.add here becomes an idempotent fallback; clean_up_from_scene still removes _frame when it finishes.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— step 2: Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # parameter mobject ✓
            shape=Circle,                            # parameter shape=Circle ✓ (default Rectangle)
            fade_in=True,                            # parameter fade_in=True ✓ (default False: the frame fades in)
            buff=0.18,                               # parameter buff=0.18 ✓ (default SMALL_BUFF)
            color=TEAL,                              # parameter color=TEAL ✓ (default PURE_YELLOW)
            stroke_width=6,                          # parameter stroke_width=6 ✓
            run_time=2.5,                            # parameter run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— step 3: FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # parameter focus_point (passing a mobject → its centre) ✓
                opacity=0.4,                           # parameter opacity=0.4 ✓ (default 0.2)
                color=PURPLE,                          # parameter color=PURPLE ✓ (default GREY)
                run_time=2.3,                          # parameter run_time=1.4 ✓ (default 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— step 4: Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # parameter mobject ✓
                scale_value=1.35,                      # parameter scale_value=1.35 ✓ (default 1.1)
                rotation_angle=0.03 * TAU,             # parameter rotation_angle=0.03*TAU ✓ (default 0.01*TAU)
                n_wiggles=4,                           # parameter n_wiggles=4 ✓ (default 6)
                scale_about_point=None,                # parameter scale_about_point=None ✓ (uses the object's centre)
                rotate_about_point=None,               # parameter rotate_about_point=None ✓ (uses the object's centre)
                run_time=2.5,                          # parameter run_time=1.6 ✓ (default 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: यह शीर्षक लिखता है, एक हरा "Circumscribe" टेक्स्ट रखता है, फिर चार खंड प्रदर्शित करता है।

- खंड 1: एक पीला आयताकार फ़्रेम खींचा जाता है और फिर फ़ेड-आउट होता है (`fade_out=True`), टेक्स्ट के चारों ओर घेरा बनाते हुए।
- खंड 2: एक टील रंग का वृत्ताकार फ़्रेम फ़ेड-इन होता है और फिर मिटा दिया जाता है (`fade_in=True` + `shape=Circle`)।
- खंड 3: एक बड़ी बैंगनी चमक सिकुड़कर एक छोटे बिंदु पर आ जाती है (`FocusOn`, `opacity=0.4`)।
- खंड 4: "Wiggle" टेक्स्ट पूरी तरह 1.35× बड़ा होता है और 4 बार झूलकर सामान्य हो जाता है।

`self.add(lbl, cs1._frame)` वह है जो **लेबल** को दृश्य में लाता है (`Circumscribe` का `.mobject` `None` है और उसमें कोई टेक्स्ट नहीं होता), जबकि आंतरिक फ़्रेम play परत द्वारा स्वतः प्रस्तुत किया जाता है (कोड टिप्पणी इसका कारण बताती है)।

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> नोट:
>
> - `shape` एक **क्लास** लेता है (`Rectangle` / `Circle`), इंस्टेंस नहीं; जब आप **कोई अन्य क्लास** पास करते हैं, तो **CE संस्करण `ValueError` उठाता है** जबकि **RTM का अपना संस्करण नहीं उठाता** (`Rectangle` न होने वाली कोई भी चीज़ `Circle` के रूप में वृत्त खींच देती है, पैरामीटर तालिका देखें)।
> - `Circumscribe` का `.mobject` `None` है और **वह टेक्स्ट जिसके चारों ओर घेरा बन रहा है उसे नहीं रखता**, इसलिए उदाहरण लेबल को `self.add(lbl, ...)` से हाथ से दृश्य में जोड़ता है; 2026-10-16 की "grouped sub-animation presentation" के बाद से (जिसमें `_ensure_animated_present` `animations` के mobjects की एक परत पर चलता है) आंतरिक फ़्रेम `_frame` भी स्वतः दृश्य में आ जाता है, इसलिए `self.add(cs1._frame)` एक **idempotent fallback** बन गया है — जोड़ें या न जोड़ें, दिखता एक जैसा ही है, और समाप्त होने पर `clean_up_from_scene` `_frame` को साफ़ कर देता है।
> - `FocusOn` समाप्त होने पर खुद को हटा देता है (`remover=True`), इसलिए इसे `FadeOut` करने की आवश्यकता नहीं है।

इन्हें भी देखें: [Indicate और Flash](01-Indicate-और-Flash-Indicate-Flash-Blink.md), [स्वीप और तरंगें](01b-स्वीप्स-और-वेव्स-ShowPassingFlash-ApplyWave.md), [The Grow परिवार](../ग्रोथ/01-Grow-Grow-परिवार-बिंदु-केंद्र-किनारे-से.md)
