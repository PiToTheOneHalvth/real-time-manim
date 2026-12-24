# मिलान ट्रांसफ़ॉर्म: TransformMatchingShapes / Tex

यह ट्रांसफ़ॉर्म परिवार स्रोत और लक्ष्य दोनों को "भागों" में विभाजित करता है और फिर उन्हें कुंजी द्वारा जोड़ता है: प्रत्येक भाग को पहले एक **कुंजी** मिलती है, समान कुंजी वाले भाग एक-दूसरे में `Transform` होते हैं, और अलग कुंजी वाले भाग फ़ेड आउट / फ़ेड इन होते हैं (या पैरामीटर के आधार पर जबरदस्ती ट्रांसफ़ॉर्म किए जाते हैं)।

सूत्र व्युत्पन्न करने या अक्षरों को पुनर्व्यवस्थित करने जैसे दृश्य, जहाँ "केवल बदलते पद ही चलते हैं", इसका मुख्य उपयोग-क्षेत्र हैं।

## पैरामीटर

### `TransformMatchingShapes`

```python
TransformMatchingShapes(mobject, target_mobject, transform_mismatches=False,
                        fade_transform_mismatches=False, key_map=None, **kwargs)
```

**आकार** द्वारा मिलान करता है। यह दोनों ओर के सभी बिंदु-युक्त सबमॉब्जेक्ट लेता है, उन्हें सामान्यीकृत करता है (मूल बिंदु पर ले जाता है, ऊँचाई 1 सेट करता है, निर्देशांक 3 दशमलव स्थानों तक रखता है) और उन्हें हैश करता है: समान हैश "एक ही आकार" माने जाते हैं और एक-दूसरे में ट्रांसफ़ॉर्म होते हैं; बिना मिलान वाले स्रोत भाग फ़ेड आउट और लक्ष्य भाग फ़ेड इन होते हैं।

एक सामान्य उपयोग `Text("abcdef")` → `Text("uvwxyz")` जैसे अक्षरों को पुनर्व्यवस्थित करना है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | स्रोत (समाप्त होने पर हटा दिया जाता है; `target_mobject` उसका स्थान लेता है) |
| `target_mobject` | `Mobject` | — | लक्ष्य (समाप्त होने पर दृश्य में जोड़ा जाता है) |
| `transform_mismatches` | `bool` | `False` | `True`: बिना मिलान वाले भाग भी जबरदस्ती `Transform` से विरूपित किए जाते हैं |
| `fade_transform_mismatches` | `bool` | `False` | `True`: बिना मिलान वाले भाग `FadeTransformPieces` के साथ संक्रमण करते हैं |
| `key_map` | `dict \| None` | `None` | मैन्युअल रूप से "अलग कुंजियाँ जिन्हें फिर भी जोड़ा जाना चाहिए" निर्दिष्ट करें: `{source key: target key}` |
| `**kwargs` | … | — | प्रत्येक आंतरिक सब-ट्रांसफ़ॉर्म को पास किए जाते हैं (सामान्यतः `path_arc=PI/2`), साथ ही `Animation` के सामान्य पैरामीटर |

> **रिटर्न**: एक `TransformMatchingShapes` इंस्टेंस।

#### उदाहरण: डिफ़ॉल्ट समान-आकार मिलान (चाप के साथ path_arc)

`abcdef` को `uvwxyz` में पुनर्व्यवस्थित किया गया है। डिफ़ॉल्ट पैरामीटर के साथ, समान आकार वाले अक्षर चाप के साथ अदला-बदली करते हैं, जबकि अलग आकार वाले भाग फ़ेड आउट और नए अक्षर फ़ेड इन होते हैं।

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesDefaultDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        title = Text("01-ShapesDefault", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("TransformMatchingShapes(src, tar, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l2 = Text("    fade_transform_mismatches=False, key_map=None, path_arc=PI/2)",
                  font_size=28, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो-पंक्ति वाला सिग्नेचर लेबल
        src = Text("abcdef", font_size=44).next_to(lab1, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar = Text("uvwxyz", font_size=44).move_to(src)   # target: the rearranged sentence
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        self.add(src)   # स्रोत को पहले दृश्य में जोड़ें (समाप्त होने पर यह हट जाता है और लक्ष्य स्थान लेता है)
        win.play(
            TransformMatchingShapes(                # पैरामीटर "mobject" (स्रोत, समाप्त होने पर हटा दिया जाता है)
                src,
                tar,                                # पैरामीटर "target_mobject" (समाप्त होने पर दृश्य का स्थान लेता है)
                transform_mismatches=False,         # पैरामीटर "transform_mismatches": False, अलग आकार वाले भाग फ़ेड आउट और इन होते हैं
                fade_transform_mismatches=False,    # पैरामीटर "fade_transform_mismatches": False
                key_map=None,                       # पैरामीटर "key_map": None, कोई मैन्युअल युग्मन नहीं
                path_arc=PI / 2,                    # पैरामीटर "path_arc" (**kwargs): समान-आकार वाले भाग चाप के साथ चलते हैं
            ),
            run_time=4.0,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: स्रोत वाक्य `src` को पहले दृश्य में `self.add` किया जाता है। `TransformMatchingShapes` दोनों ओर के प्रत्येक अक्षर को सामान्यीकृत करता है और फिर उन्हें आकार हैश द्वारा जोड़ता है: समान आकार वाले अक्षर `h`/`e`/`o`… `path_arc=PI/2` चाप के साथ नए शब्दों की अपनी स्थितियों तक चलते हैं, और जो अक्षर मेल नहीं खाते वे उसी स्थान पर फ़ेड आउट होते हैं जबकि लक्ष्य अक्षर फ़ेड इन होते हैं। समाप्त होने पर स्रोत वाक्य हटा दिया जाता है और `tar` दृश्य का स्थान ले लेता है।

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_default.mp4" controls width="560"></video>

#### उदाहरण: transform_mismatches=True जबरदस्ती विरूपण करता है

वही वाक्य केवल एक अंतर के साथ फिर चलाया जाता है: `transform_mismatches=True`, इसलिए जो भाग मेल नहीं खाते वे अब फ़ेड आउट और इन नहीं होते बल्कि `Transform` के साथ जबरदस्ती एक-दूसरे में विरूपित किए जाते हैं।

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesMismatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        title = Text("01-ShapesMismatch", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l3 = Text("TransformMatchingShapes(src, tar, transform_mismatches=True, ...)",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        src2 = Text("abcdef", font_size=44).next_to(l3, DOWN, buff=0.8)   # source: the sentence to rearrange
        tar2 = Text("uvwxyz", font_size=44).move_to(src2)   # target: the rearranged sentence
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        self.add(src2)   # स्रोत को पहले दृश्य में जोड़ें (समाप्त होने पर यह हट जाता है और लक्ष्य स्थान लेता है)
        win.play(
            TransformMatchingShapes(                # पैरामीटर "mobject" (स्रोत, समाप्त होने पर हटा दिया जाता है)
                src2,
                tar2,                               # पैरामीटर "target_mobject" (समाप्त होने पर दृश्य का स्थान लेता है)
                transform_mismatches=True,          # पैरामीटर "transform_mismatches": True, अलग आकार वाले भाग भी जबरदस्ती विरूपित किए जाते हैं
                fade_transform_mismatches=False,    # पैरामीटर "fade_transform_mismatches": False
                key_map=None,                       # पैरामीटर "key_map": None, कोई मैन्युअल युग्मन नहीं
                path_arc=PI / 2,                    # पैरामीटर "path_arc" (**kwargs): समान-आकार वाले भाग चाप के साथ चलते हैं
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पिछले वाले जैसा ही स्रोत और लक्ष्य, केवल `transform_mismatches=True`, इसलिए जिन भागों के हैश मेल नहीं खाते वे भी `Transform` के साथ जबरदस्ती एक-दूसरे में विरूपित किए जाते हैं (आकारों के आर-पार कठोर मॉर्फ), बजाय अलग-अलग फ़ेड होने के। समाप्ति के दो तरीकों में अंतर पहचानने के लिए दोनों को साथ-साथ रखें: "फ़ेड आउट और फ़ेड इन" बनाम "कठोर विरूपण"।

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_mismatch.mp4" controls width="560"></video>

#### उदाहरण: key_map के साथ मैन्युअल कुंजी युग्मन

`cat` → `hat`: `key_map` अलग आकार वाले स्रोत `"c"` को लक्ष्य `"h"` के साथ मैन्युअल रूप से जोड़ता है, इसलिए केवल पहला अक्षर बदलता और ट्रांसफ़ॉर्म होता है।

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class ShapesKeyMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        title = Text("01-ShapesKeyMap", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l4 = Text("key_map = {shape_key('c'): shape_key('h')}  # manual key pairing",
                  font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        l5 = Text("TransformMatchingShapes(cat, hat, key_map=key_map, ...)",
                  font_size=28, color=GREY_B).next_to(l4, DOWN, buff=0.06)   # दूसरी सिग्नेचर पंक्ति
        lab2 = VGroup(l4, l5)
        src3 = Text("cat", font_size=52, color=GREY_B).next_to(lab2, DOWN, buff=0.8).shift(LEFT * 2.0)   # स्रोत शब्द cat
        tar3 = Text("hat", font_size=52, color=GREY_B).move_to(src3)   # लक्ष्य शब्द hat (केवल पहला अक्षर बदलता है)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        self.add(src3)   # स्रोत को पहले दृश्य में जोड़ें (समाप्त होने पर यह हट जाता है और लक्ष्य स्थान लेता है)
        key_map = {
            TransformMatchingShapes.get_mobject_key(src3[0]):   # स्रोत अक्षर "c" की आकार कुंजी
            TransformMatchingShapes.get_mobject_key(tar3[0]),   # लक्ष्य अक्षर "h" की आकार कुंजी
        }
        win.play(
            TransformMatchingShapes(                # पैरामीटर "mobject" (स्रोत, समाप्त होने पर हटा दिया जाता है)
                src3,
                tar3,                               # पैरामीटर "target_mobject" (समाप्त होने पर दृश्य का स्थान लेता है)
                transform_mismatches=False,         # पैरामीटर "transform_mismatches": False
                fade_transform_mismatches=False,    # पैरामीटर "fade_transform_mismatches": False
                key_map=key_map,                    # पैरामीटर "key_map" ("c" -> "h" जबरदस्ती युग्मन)
                path_arc=PI / 2,                    # पैरामीटर "path_arc" (**kwargs): समान-आकार वाले भाग चाप के साथ चलते हैं
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `get_mobject_key(src3[0])` / `get_mobject_key(tar3[0])` स्रोत के पहले अक्षर `c` और लक्ष्य के पहले अक्षर `h` की आकार कुंजियाँ मौके पर गणना करते हैं (अलग आकार, इसलिए स्वाभाविक रूप से अलग हैश)। दोनों कुंजियों को `key_map` में डालने पर, अक्षरों की वह जोड़ी जबरदस्ती युग्मित हो जाती है: केवल पहला अक्षर बदलता और ट्रांसफ़ॉर्म होता है, जबकि `a`/`t` अपनी जगह रहते हैं।

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-shapes_keymap.mp4" controls width="560"></video>

### `TransformMatchingTex`

```python
TransformMatchingTex(mobject, target_mobject, transform_mismatches=False,
                     fade_transform_mismatches=False, key_map=None, **kwargs)
```

**LaTeX फ़्रैगमेंट के `tex_string`** द्वारा मिलान करता है: जब तक किसी उप-भाग की TeX स्रोत स्ट्रिंग दोनों ओर समान है, वे एक-दूसरे में ट्रांसफ़ॉर्म होते हैं — "सूत्र व्युत्पन्न करते समय केवल बदलते पद चलें और बाकी अपनी जगह रहें" के लिए यह बेहतरीन उपकरण है। `Group`/`VGroup` के लिए यह पुनरावर्ती रूप से उन भागों तक नीचे जाता है जिनमें वास्तव में `tex_string` होता है। (MathTex उदाहरण RTM में मापा गया है: MathTex Typst रूपांतरण चैनल से गुजरता है और सूत्र अक्षर-दर-अक्षर सही ढंग से रेंडर होता है)

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | स्रोत |
| `target_mobject` | `Mobject` | — | लक्ष्य |
| `transform_mismatches` | `bool` | `False` | क्या बिना मिलान वाले भाग जबरदस्ती `Transform` किए जाते हैं |
| `fade_transform_mismatches` | `bool` | `False` | क्या बिना मिलान वाले भाग `FadeTransformPieces` का उपयोग करते हैं |
| `key_map` | `dict \| None` | `None` | मैन्युअल कुंजी युग्मन `{source key: target key}` |
| `**kwargs` | … | — | आंतरिक सब-ट्रांसफ़ॉर्म पैरामीटर और `Animation` के सामान्य पैरामीटर |

> **रिटर्न**: एक `TransformMatchingTex` इंस्टेंस।

#### उदाहरण: डिफ़ॉल्ट के साथ fade_transform_mismatches की तुलना

MathTex `tex_string` द्वारा मिलान करता है; वही सूत्र दो बार चलाया जाता है, `x²+y²=z²` → `x²=z²−y²`, पहले `fade_transform_mismatches=True` के साथ, फिर तुलना के लिए डिफ़ॉल्ट व्यवहार पर वापस।

```python
from real_time_manim import (
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    UP,
    PI,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    VGroup,
    Write,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    TransformMatchingShapes,
    TransformMatchingTex,
    Wait,
)

class MatchingTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        title = Text("01-MatchingTex", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l6 = Text("TransformMatchingTex(eq1, eq2, transform_mismatches=False,",
                  font_size=28, color=GREY_B)
        l7 = Text("    fade_transform_mismatches=True, key_map=None)",
                  font_size=28, color=GREY_B)
        lab3 = VGroup(l6, l7).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # दो-पंक्ति वाला सिग्नेचर लेबल
        eq1 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").next_to(lab3, DOWN, buff=0.8)   # स्रोत सूत्र x²+y²=z²
        eq2 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # लक्ष्य सूत्र x²=z²−y²
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)   # लेबल नीचे से फ़ेड इन होता है
        self.add(eq1)   # स्रोत सूत्र को पहले दृश्य में जोड़ें (समाप्त होने पर यह हट जाता है और लक्ष्य स्थान लेता है)
        win.play(
            TransformMatchingTex(                  # पैरामीटर "mobject" (स्रोत, समाप्त होने पर हटा दिया जाता है)
                eq1,
                eq2,                                # पैरामीटर "target_mobject" (समाप्त होने पर दृश्य का स्थान लेता है)
                transform_mismatches=False,         # पैरामीटर "transform_mismatches": False
                fade_transform_mismatches=True,     # पैरामीटर "fade_transform_mismatches": True, अलग आकार वाले भाग FadeTransformPieces का उपयोग करते हैं
                key_map=None,                       # पैरामीटर "key_map": None, कोई मैन्युअल युग्मन नहीं
            ),
            run_time=3.7,
        )
        # उसी ट्रांसफ़ॉर्म के डिफ़ॉल्ट व्यवहार से तुलना: अलग आकार वाले भाग सीधे फ़ेड आउट / इन होते हैं
        eq3 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2").move_to(eq1)   # तुलना: स्रोत सूत्र वापस बदला जाता है
        eq4 = MathTex("{{x}}^2", "=", "{{z}}^2", "-", "{{y}}^2").move_to(eq1)   # तुलना: वही लक्ष्य सूत्र
        l8 = VGroup(
            Text("(default) transform_mismatches=False,", font_size=28, color=GREY_B),
            Text("          fade_transform_mismatches=False", font_size=28, color=GREY_B),
        ).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #comparison label: two lines so it is not clipped
        win.play(FadeOut(VGroup(lab3, eq2)), FadeIn(l8, shift=DOWN), run_time=1.0)   #swap labels; the result makes room
        self.add(eq3)   # तुलना का स्रोत सूत्र दृश्य में जोड़ें
        win.play(
            TransformMatchingTex(                  # पैरामीटर "mobject" (स्रोत, समाप्त होने पर हटा दिया जाता है)
                eq3,
                eq4,                                # पैरामीटर "target_mobject" (समाप्त होने पर दृश्य का स्थान लेता है)
                transform_mismatches=False,         # पैरामीटर "transform_mismatches": False
                fade_transform_mismatches=False,    # पैरामीटर "fade_transform_mismatches": False, अलग आकार वाले भाग सीधे फ़ेड आउट और इन होते हैं
                key_map=None,                       # पैरामीटर "key_map": None, कोई मैन्युअल युग्मन नहीं
            ),
            run_time=3.7,
        )
        win.play(Wait(1.6))   # 1.6s रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: `x²+y²=z²` को `x²=z²−y²` में ट्रांसफ़ॉर्म किया जाता है। `x²`/`=`/`z²` के TeX स्रोत स्ट्रिंग दोनों ओर समान हैं, इसलिए वे अपनी जगह रहते हैं; केवल `+`/`y²` और `−`/`y²` चलते हैं।

पहले पास में `fade_transform_mismatches=True` है, इसलिए अलग आकार वाले भाग `FadeTransformPieces` के साथ संक्रमण करते हैं; लेबल बदलने के बाद, दूसरे पास में डिफ़ॉल्ट व्यवहार का उपयोग होता है, जहाँ अलग आकार वाले भाग फ़ेड आउट और नए भाग सीधे फ़ेड इन होते हैं। पैरामीटर का अंतर देखने के लिए दोनों को साथ-साथ रखें।

<video src="../../../en_US/03-Animations/Matching-Transforms/assets/RTM output/01-Matching-Transforms-tex.mp4" controls width="560"></video>

> नोट:
>
> - `TransformMatchingShapes` / `TransformMatchingTex` को `real_time_manim.vulkan_bind` से इम्पोर्ट किया जाता है (RTM का अपना कार्यान्वयन, ऊपर का फ़िक्स रिकॉर्ड देखें)।
> - `key_map` में कुंजियाँ `Class.get_mobject_key(part)` से मौके पर गणना की जानी चाहिए, जैसे `TransformMatchingShapes.get_mobject_key(src3[0])`; स्रोत कुंजी को लक्ष्य कुंजी के साथ जोड़ना याद रखें और दिशा उलटी न लिखें।
> - स्रोत ऑब्जेक्ट को पहले दृश्य में `self.add` करना याद रखें: समाप्त होने पर स्रोत हटा दिया जाता है और लक्ष्य उसका स्थान ले लेता है।

### `TransformMatchingAbstractBase` (अमूर्त आधार वर्ग)

```python
TransformMatchingAbstractBase(mobject, target_mobject, transform_mismatches=False,
                              fade_transform_mismatches=False, key_map=None, **kwargs)
```

ऊपर की दोनों क्लासों का **अमूर्त आधार वर्ग**; यह दो स्टैटिक हुक परिभाषित करता है: `get_mobject_parts` (भागों को विभाजित करें) और `get_mobject_key` (कुंजियाँ गणना करें)। इसे सीधे इंस्टैंशिएट करने पर हुक कॉल `raise NotImplementedError` करते हैं; केवल "पाठ सामग्री / कस्टम एट्रिब्यूट के आधार पर मिलान" को अनुकूलित करने के लिए इसे सबक्लास करना होता है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | स्रोत |
| `target_mobject` | `Mobject` | — | लक्ष्य |
| `transform_mismatches` | `bool` | `False` | क्या बिना मिलान वाले भाग जबरदस्ती `Transform` किए जाते हैं |
| `fade_transform_mismatches` | `bool` | `False` | क्या बिना मिलान वाले भाग `FadeTransformPieces` का उपयोग करते हैं |
| `key_map` | `dict \| None` | `None` | मैन्युअल कुंजी युग्मन `{source key: target key}` |
| `**kwargs` | … | — | आंतरिक सब-ट्रांसफ़ॉर्म पैरामीटर और `Animation` के सामान्य पैरामीटर |

> **रिटर्न**: एक आधार-वर्ग इंस्टेंस (**सीधे प्ले नहीं किया जा सकता**)।
>
> **बिना मिलान वाले भागों को संभालने के नियम** (तीनों क्लासों के लिए साझा):
>
> - `transform_mismatches=True` → `Transform` का उपयोग करें;
> - `fade_transform_mismatches=True` → `FadeTransformPieces` का उपयोग करें;
> - दोनों `False` (डिफ़ॉल्ट) → स्रोत भाग लक्ष्य की ओर `FadeOut` और लक्ष्य भाग स्रोत की ओर `FadeIn` होते हैं।
>
> मिलान अनुकूलित करने के लिए, इसे सबक्लास करें और दोनों हुक लागू करें (मैनुअल का उदाहरण `MatchByColor` कुंजी के रूप में `submobjects` + `str(get_color())` का उपयोग करता है)।

### `TransformMatchingStrings` (मैनुअल में उल्लिखित "स्ट्रिंग द्वारा मिलान")

स्ट्रिंग सामग्री द्वारा मिलान की क्षमता पहले से ही `TransformMatchingTex` (`tex_string` के द्वारा) में शामिल है। इसे सीधे इम्पोर्ट करने पर मापा गया है कि यह उठता है:

```text
ImportError: cannot import name 'TransformMatchingStrings' from 'manim'
(C:\...\Lib\site-packages\manim\__init__.py). Did you mean: 'TransformMatchingShapes'?
```

प्रदर्शित करने योग्य नहीं: `TransformMatchingAbstractBase` एक अमूर्त आधार वर्ग है (`get_mobject_key` सीधे `raise NotImplementedError`) और सीधे प्ले नहीं किया जा सकता; कस्टम मिलान (जैसे रंग के आधार पर) के लिए इसे सबक्लास करना और दोनों हुक लागू करना आवश्यक है। `TransformMatchingStrings` वर्तमान में किसी भी इंजन में मौजूद नहीं है (ऊपर का उपखंड और मूल त्रुटि देखें)।

---

इन्हें भी देखें: [Create और ड्राइंग परिवार](../निर्माण-और-निष्कासन/01-Create-और-ड्राइंग-परिवार-Create-Write-DrawBorderThenFill-ShowPartial.md) · [Writing और Unwriting](../टेक्स्ट-और-संख्याएँ/01-अक्षर-दर-अक्षर-लिखना-और-मिटाना-AddTextLetterByLetter-और-संबंधित-क्लासें.md)
