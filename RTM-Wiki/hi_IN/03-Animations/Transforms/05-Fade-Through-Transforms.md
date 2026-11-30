# फ़ेड-आउट / फ़ेड-इन ट्रांसफ़ॉर्म

"चीज़ों को बदलने" वाला ट्रांसफ़ॉर्म जिसमें स्रोत फ़ेड आउट होता है और लक्ष्य फ़ेड इन होता है — यह तब अच्छा रहता है जब आकृतियाँ एक-दूसरे से बहुत भिन्न हों और कोई `Transform` चारों ओर फैलकर गड़बड़ बना दे। यह पेज `TransformAnimations` को भी कवर करता है, जो **दो एनिमेशन्स को स्वयं** एक-दूसरे में इंटरपोलेट करता है।

## पैरामीटर

### FadeTransform

```python
FadeTransform(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

**स्रोत फ़ेड आउट होता है जबकि लक्ष्य फ़ेड इन होता है**, और लक्ष्य को स्रोत के आकार तक खींचा / स्केल किया जाता है और फिर वापस बहाल किया जाता है; समाप्त होने पर, स्रोत अपने मूल आकार में लौट आता है और हटा दिया जाता है, और लक्ष्य दृश्य में शामिल हो जाता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | स्रोत (पूरा होने पर बहाल और दृश्य से हटा दिया जाता है) |
| `target_mobject` | `Mobject` | — (आवश्यक) | लक्ष्य (पूरा होने पर दृश्य में जोड़ा जाता है) |
| `stretch` | `bool` | `True` | क्या लक्ष्य को स्रोत के आकार तक खींचना है |
| `dim_to_match` | `int` | `1` | `stretch=False` होने पर उपयोग होता है: `0/1/2` क्रमशः x/y/z के अनुदिश लंबाई मिलाते हैं |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न करता है**: एक `FadeTransform` इंस्टेंस (`FadeTransform(Transform)` का सबक्लास)।

### FadeTransformPieces

```python
FadeTransformPieces(mobject, target_mobject, stretch=True, dim_to_match=1, **kwargs)
```

`FadeTransform` जैसा ही, लेकिन यह **उप-ऑब्जेक्ट दर उप-ऑब्जेक्ट क्रॉस-फ़ेड** करता है (दोनों ओर के उप-ऑब्जेक्ट एक-से-एक जोड़े में बाँधे जाते हैं), पूरी चीज़ को बदलने के बजाय — ऐसे मामलों के लिए जहाँ "समग्र संरचना वही रहती है, बस हर टुकड़ा बदला जाता है"। निर्माण के समय यह दोनों ओर की संख्याएँ मिलाने के लिए पहले `align_submobjects` कॉल करता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | स्रोत (पूरा होने पर बहाल और दृश्य से हटा दिया जाता है) |
| `target_mobject` | `Mobject` | — (आवश्यक) | लक्ष्य (पूरा होने पर दृश्य में जोड़ा जाता है) |
| `stretch` | `bool` | `True` | क्या लक्ष्य को स्रोत के आकार तक खींचना है |
| `dim_to_match` | `int` | `1` | `stretch=False` होने पर उपयोग होता है: `0/1/2` क्रमशः x/y/z के अनुदिश लंबाई मिलाते हैं |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न करता है**: एक `FadeTransformPieces` इंस्टेंस। **2026-10-16 से कंस्ट्रक्टर `run_time=` को सपोर्ट करता है** (`AnimationGroup` को `run_time=` / `group=` पैरामीटर मिले), इसलिए `run_time` / `rate_func` **कंस्ट्रक्टर** में या **play स्तर** पर दिए जा सकते हैं। इस पेज का नमूना play-स्तर वाला रूप रखता है (रेंडर किए गए क्लिप इसी संस्करण से मेल खाते हैं), और कोड की टिप्पणियाँ उस इतिहास को दर्ज करती हैं।

### TransformAnimations

```python
TransformAnimations(start_anim, end_anim, rate_func=squish_rate_func(smooth), **kwargs)
```

**दो एनिमेशन्स को स्वयं** एक-दूसरे में इंटरपोलेट करता है (यह `start_anim` और `end_anim` को एक ही समय पर चलाता है और उनके दो mobject के पॉइंट सेट्स को एक-दूसरे में रूपांतरित करता है)। स्रोत पर `TODO, this may be deprecated` अंकित है; जब आपको "एनिमेशन्स के बीच संक्रमण" चाहिए, तो आमतौर पर `AnimationGroup` + `lag_ratio` या `Succession` पर जाएँ।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `start_anim` | `Animation` | — (आवश्यक) | प्रारंभिक एनिमेशन |
| `end_anim` | `Animation` | — (आवश्यक) | अंतिम एनिमेशन |
| `rate_func` | `Callable` | `squish_rate_func(smooth)` | एक रेट वक्र जो प्रगति को मध्य में सिकोड़ता है |
| `run_time` | `float` | `max(start.run_time, end.run_time)` | छोड़े जाने पर, दोनों एनिमेशन्स की अवधियों में से बड़ी लेता है |
| `**kwargs` | … | — | सामान्य `Transform`/`Animation` पैरामीटर |

> **रिटर्न करता है**: एक `TransformAnimations` इंस्टेंस (`TransformAnimations(Transform)` का सबक्लास)।

## उदाहरण

#### उदाहरण: FadeTransform / FadeTransformPieces / TransformAnimations

पेज-विशिष्ट नमूना (`../../../en_US/03-Animations/Transforms/assets/RTM code/05-Fade-Through-Transforms.py`):

- दो `FadeTransform` संयोजन: `stretch=True` डिफ़ॉल्ट; और केवल x के अनुदिश लंबाई मिलाने के लिए `stretch=False + dim_to_match=0`।
- `FadeTransformPieces` उप-ऑब्जेक्ट्स को टुकड़ा दर टुकड़ा जोड़ता है (नमूना `run_time` / `rate_func` को play स्तर पर पास करता है — 2026-10-16 के बाद कंस्ट्रक्टर का `run_time=` भी सपोर्टेड है, इसलिए दोनों रूप समकक्ष हैं)।
- `TransformAnimations` दो नेटिव उप-एनिमेशन्स `MCreate` / `MFadeOut` को एक-दूसरे में इंटरपोलेट करता है (`rate_func=squish_rate_func(smooth)`, `run_time=1.5`)।

```python
import os

from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Rectangle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
    squish_rate_func,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    FadeTransform,
    FadeTransformPieces,
    Wait,
    Write,
)
# TransformAnimations एक नेटिव ManimCE एनिमेशन है (RTM ने इसे दोबारा नहीं लिखा; यह RTM के साथ निर्यात किया जाता है);
# और इसे नेटिव उप-एनिमेशन्स की आवश्यकता है (यह set_run_time / starting_mobject कॉल करता है), इसलिए उप-एनिमेशन्स भी नेटिव उपनामों के अंतर्गत आयात किए जाते हैं
from real_time_manim import Create as MCreate, FadeOut as MFadeOut, TransformAnimations
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_05_Fade_Through_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैराम: w / h / hidden
        win.scene = self                          # पैराम: win.scene

        title = Text("Fade-out / fade-in transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. FadeTransform: स्रोत फ़ेड आउट होता है जबकि लक्ष्य फ़ेड इन होता है (और स्रोत के आकार तक खींचा जाता है) ---
        lab1 = VGroup(
            Text("FadeTransform(rect, circ, stretch=True,", font_size=30, color=GREY_B),
            Text("              dim_to_match=1, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect = Rectangle(width=4.0, height=1.0, color=BLUE).set_fill(BLUE, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        circ = Circle(radius=1.1, color=GREEN).set_fill(GREEN, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect)                             # पहले स्रोत ऑब्जेक्ट को दृश्य में डालें
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect, circ, stretch=True, dim_to_match=1,   # पैराम: stretch / dim_to_match ✓
                          run_time=1.2),                               # पैराम: run_time ✓
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, circ)), run_time=0.5)

        # --- 2. FadeTransform: dim_to_match केवल तभी प्रभावी होता है जब stretch=False हो (0 = x के अनुदिश मिलान) ---
        lab2 = VGroup(
            Text("FadeTransform(rect2, tri, stretch=False,", font_size=30, color=GREY_B),
            Text("              dim_to_match=0, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        rect2 = Rectangle(width=4.5, height=0.8, color=RED).set_fill(RED, 0.5).move_to(LEFT * 2.4 + DOWN * 1.4)
        tri = Triangle(color=YELLOW).scale(1.1).set_fill(YELLOW, 0.5).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(rect2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(
            FadeTransform(rect2, tri, stretch=False, dim_to_match=0,  # पैराम: stretch=False / dim_to_match=0 ✓
                          run_time=1.2),
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab2, tri)), run_time=0.5)

        # --- 3. FadeTransformPieces: उप-ऑब्जेक्ट एक-एक करके जोड़े में बाँधे और क्रॉस-फ़ेड किए जाते हैं ---
        lab3 = VGroup(
            Text("FadeTransformPieces(grp, grp2,", font_size=30, color=GREY_B),
            Text("  stretch=True, dim_to_match=1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        grp = VGroup(Square(side_length=1.0, color=BLUE),
                     Circle(radius=0.5, color=GREEN).shift(RIGHT * 1.6)).move_to(LEFT * 2.6 + DOWN * 1.4)
        grp2 = VGroup(Circle(radius=0.5, color=RED),
                      Triangle(color=YELLOW).scale(0.55).shift(RIGHT * 1.6)).move_to(RIGHT * 3.0 + DOWN * 1.4)
        self.add(grp)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        # नोट: नमूना पुराना रूप रखता है - RTM का FadeTransformPieces एक AnimationGroup है,
        #     इसलिए run_time / rate_func play स्तर पर जाते हैं (2026-10-16 से कंस्ट्रक्टर भी run_time लेता है; दोनों काम करते हैं)।
        win.play(FadeTransformPieces(grp, grp2, stretch=True, dim_to_match=1),   # पैराम: stretch / dim_to_match ✓
                 run_time=1.5,                                                    # पैराम: run_time ✓ (play स्तर)
                 rate_func=smooth)                                               # पैराम: rate_func ✓
        win.play(FadeOut(VGroup(lab3, grp2)), run_time=0.5)

        # --- 4. TransformAnimations: दो एनिमेशन्स स्वयं एक-दूसरे में इंटरपोलेट होते हैं ---
        lab4 = VGroup(
            Text("TransformAnimations(MCreate(sq),", font_size=30, color=GREY_B),
            Text("  MFadeOut(sq), run_time=1.5,", font_size=30, color=GREY_B),
            Text("  rate_func=squish_rate_func(smooth))", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.8, color=GREEN).set_fill(GREEN, 0.5).move_to(LEFT * 2.8 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.6)
        win.play(                                   # दो एनिमेशन्स स्वयं एक-दूसरे में इंटरपोलेट होते हैं
            TransformAnimations(MCreate(sq), MFadeOut(sq),          # पैराम: start_anim / end_anim ✓
                                rate_func=squish_rate_func(smooth), # पैराम: rate_func ✓ (गैर-डिफ़ॉल्ट)
                                run_time=1.5),                      # पैराम: run_time ✓ (गैर-डिफ़ॉल्ट)
            run_time=1.5,
        )

        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(title, lab4)), run_time=0.6)
        win.close()                                 # पैराम: win.close()
```

यह कोड क्या करता है: चार खंड।

- (1) एक नीला आयत एक हरे वृत्त में क्रॉस-फ़ेड होता है — स्रोत का फ़ेड आउट और लक्ष्य का फ़ेड इन एक ही समय पर होते हैं, और लक्ष्य को पहले स्रोत के आकार तक खींचा जाता है और फिर बहाल किया जाता है (`stretch=True`)।
- (2) `stretch=False + dim_to_match=0` पर जाने से, लक्ष्य त्रिभुज केवल x के अनुदिश लंबाई मिलाता है और अपनी ऊँचाई का अनुपात बनाए रखता है।
- (3) `FadeTransformPieces` "वर्ग + वृत्त" को "वृत्त + त्रिभुज" से टुकड़ा दर टुकड़ा बदलता है — प्रत्येक उप-ऑब्जेक्ट अलग-अलग जोड़े में बाँधा और क्रॉस-फ़ेड किया जाता है, पूरे समूह को बदलने के बजाय (`run_time` / `rate_func` `play` स्तर पर जाते हैं, नमूने की टिप्पणियाँ देखें)।
- (4) `TransformAnimations` `Create` और `FadeOut` एनिमेशन्स को स्वयं एक-दूसरे में इंटरपोलेट करता है: वर्ग बनते-बनते फीका पड़ता जाता है, और प्रगति को `squish_rate_func` द्वारा मध्य में सिकोड़ा जाता है।

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/05-Fade-Through-Transforms.mp4" controls width="560"></video>

> नोट: `FadeTransform` / `FadeTransformPieces` `real_time_manim.vulkan_bind` से आयात किए जाते हैं (RTM का अपना कार्यान्वयन; परीक्षण में क्रॉस-फ़ेड ठीक काम करता है)।
>
> `TransformAnimations` एक नेटिव ManimCE एनिमेशन है (RTM ने इसे दोबारा नहीं लिखा; यह `real_time_manim` के साथ निर्यात किया जाता है), और इसके उप-एनिमेशन्स को नेटिव संस्करण का उपयोग करना चाहिए (उन्हें `set_run_time` / `starting_mobject` चाहिए), इसलिए नमूना `MCreate` / `MFadeOut` को उपनामों के अंतर्गत आयात करता है।

इन्हें भी देखें: [Core Transform](01-Transform-Core.md) · [Swapping / copy transforms](04-Swapping-and-Copy-Transforms.md) · [In-place style: ShrinkToCenter / FadeToColor](03b-Shrink-and-Recolor.md)