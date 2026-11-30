# दिशाएँ और गणितीय स्थिरांक

स्थिरांक `constants.py` में रहते हैं और सभी `from manim import ...` के माध्यम से उपलब्ध हैं; नीचे दी गई तालिकाओं में सभी 64 निर्यातित नाम शामिल हैं। दिशा स्थिरांक `numpy.ndarray` हैं, इसलिए आप उन्हें सीधे जोड़ सकते हैं और अदिशों से गुणा कर सकते हैं (`2 * UP + 3 * RIGHT`)।

RTM सीधे manim के constants मॉड्यूल का पुनः उपयोग करता है; मान upstream के बिट-समान हैं।

दोनों उदाहरण — दिशा निर्माण और वृत्त विभाजन — RTM में रेंडर किए गए हैं; आकार, गुणवत्ता और फ़ॉन्ट वेट जैसे शुद्ध-मान स्थिरांकों का कोई अलग दृश्य नहीं है और उन्हें पृष्ठ के उत्तरार्ध की तालिकाओं में संग्रहित किया गया है।

## दिशा और अक्ष सदिश (14)

| स्थिरांक | मान | अर्थ |
| --- | --- | --- |
| `ORIGIN` | `[0, 0, 0]` | मूल |
| `UP` | `[0, 1, 0]` | +Y एक इकाई |
| `DOWN` | `[0, -1, 0]` | −Y एक इकाई |
| `RIGHT` | `[1, 0, 0]` | +X एक इकाई |
| `LEFT` | `[-1, 0, 0]` | −X एक इकाई |
| `IN` | `[0, 0, -1]` | −Z एक इकाई (**स्क्रीन के अंदर**) |
| `OUT` | `[0, 0, 1]` | +Z एक इकाई (**स्क्रीन के बाहर**, 3D डिफ़ॉल्ट अक्ष) |
| `X_AXIS` | `[1, 0, 0]` | X आधार सदिश |
| `Y_AXIS` | `[0, 1, 0]` | Y आधार सदिश |
| `Z_AXIS` | `[0, 0, 1]` | Z आधार सदिश |
| `UL` | `UP + LEFT` = `[-1, 1, 0]` | ऊपर-बाएँ विकर्ण |
| `UR` | `UP + RIGHT` = `[1, 1, 0]` | ऊपर-दाएँ विकर्ण |
| `DL` | `DOWN + LEFT` = `[-1, -1, 0]` | नीचे-बाएँ विकर्ण |
| `DR` | `DOWN + RIGHT` = `[1, 1, 0]` | नीचे-दाएँ विकर्ण |

#### उदाहरण: आठ दिशाएँ और विकर्ण निर्माण

एक बिंदु मूल को दर्शाता है; चार मुख्य तीर दाएँ → ऊपर → बाएँ → नीचे क्रम में बनाए जाते हैं, फिर चारों विकर्ण तीर सब एक साथ फ़ेड इन होते हैं; नीचे का नोट बताता है कि विकर्ण कैसे बनते हैं और `IN` / `OUT` का Z-अक्ष अर्थ क्या है।

```python
from real_time_manim import Scene, Text, VGroup, Dot, Arrow, BLUE, GREEN, RED, \
    ORANGE, PURPLE, YELLOW, GREY_B, WHITE, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    UL, UR, DL, DR, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class DirectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("03-direction constants", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        origin = Dot(ORIGIN, radius=0.07, color=WHITE)   # मूल बिंदु ORIGIN
        win.play(FadeIn(origin), run_time=0.3)   # पहले मूल बिंदु दिखाएँ
        lab0 = Text("ORIGIN", font_size=16, color=WHITE).next_to(origin, DOWN, buff=0.2)
        win.play(FadeIn(lab0), run_time=0.25)   # मूल बिंदु लेबल

        mains = [("RIGHT", RIGHT, BLUE), ("UP", UP, GREEN),   # चार मुख्य दिशाएँ
                 ("LEFT", LEFT, RED), ("DOWN", DOWN, ORANGE)]
        for nm, d, c in mains:   # दाएँ → ऊपर → बाएँ → नीचे क्रम में तीर बनाएँ
            ar = Arrow(ORIGIN, 2.0 * d, buff=0, color=c, stroke_width=6)   # एक इकाई लंबाई का दिशा तीर
            lb = Text(nm, font_size=20, color=c).next_to(ar.get_end(), d, buff=0.2)   # तीर के बाहर स्थिरांक का नाम लिखें
            win.play(Create(ar), run_time=0.45)   # तीर बनाएँ
            win.play(FadeIn(lb), run_time=0.2)   # फिर उसका नाम जोड़ें

        diags = [("UR", UR), ("UL", UL), ("DL", DL), ("DR", DR)]   # चार विकर्ण दिशाएँ
        dgrp = VGroup()
        for nm, d in diags:   # विकर्ण = दो मुख्य दिशाओं का योग, सब एक साथ
            ar = Arrow(ORIGIN, 1.7 * d, buff=0, color=PURPLE, stroke_width=5)
            lb = Text(nm, font_size=18, color=PURPLE).next_to(ar.get_end(), d, buff=0.18)
            dgrp.add(ar, lb)
        win.play(FadeIn(dgrp), run_time=0.5)   # विकर्ण तीरों का पूरा समूह फ़ेड इन होता है
        note = Text("UR = UP + RIGHT   |   IN / OUT = Z axis", font_size=18,
                    color=GREY_B).to_edge(DOWN)   # विकर्ण कैसे बनते हैं और Z अक्ष पर नोट
        win.play(FadeIn(note), run_time=0.35)   # नोट फ़ेड इन होता है
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह मूल बिंदु पर "ORIGIN" लेबल वाला एक सफ़ेद बिंदु रखता है, फिर दाएँ → ऊपर → बाएँ → नीचे में से प्रत्येक के लिए दोगुनी लंबाई का एक तीर बनाता है, तीर के बाहर मिलते-जुलते रंग में स्थिरांक का नाम होता है; चारों विकर्ण (`UR` / `UL` / `DL` / `DR`) समूहित हैं और सब एक साथ फ़ेड इन होते हैं, और नीचे का नोट समझाता है कि "विकर्ण = दो मुख्य दिशाओं का योग" और `IN` / `OUT` Z अक्ष के अनुदिश चलते हैं।

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-directions.mp4" controls width="560"></video>

> नोट: दिशा स्थिरांक `numpy.ndarray` हैं और `IN` / `OUT` के अलावा **कोई** उपनाम नहीं हैं — `IN = [0, 0, -1]` स्क्रीन के अंदर की ओर इंगित करता है, `OUT = [0, 0, 1]` उससे बाहर; आप विकर्ण के लिए सीधे `UP + RIGHT` भी लिख सकते हैं, क्योंकि `UR` केवल उसका तैयार उपनाम है।

## गणितीय स्थिरांक `PI` / `TAU` / `DEGREES` और `compass_directions`

| स्थिरांक | मान | अर्थ |
| --- | --- | --- |
| `PI` | `3.14159265…` | π |
| `TAU` | `2 * PI = 6.28318530…` | परिधि/त्रिज्या (एक पूरे चक्कर में रेडियन) |
| `DEGREES` | `TAU / 360 = 0.01745329…` | डिग्री→रेडियन गुणक: `30 * DEGREES` |

`compass_directions(n, start_vect=RIGHT, clockwise=False)` `start_vect` को `TAU / n` से `n` बार घुमाता है, और वृत्त के चारों ओर समान रूप से फैले `n` दिशा सदिश लौटाता है (`dot[0]` प्रारंभिक दिशा है); इसका उपयोग कंपास, विभाजन और समान कोण वाले तीरों के लिए करें।

#### उदाहरण: एक वृत्त को 8 में विभाजित करना और तीन चाप लंबाइयाँ

बायाँ आधा `compass_directions(8, start_vect=RIGHT)` का उपयोग करके सहायक वृत्त पर 8 समान रूप से फैले दिशा बिंदु रखता है (0वें को प्रारंभिक दिशा के रूप में चिह्नित किया गया है); दायाँ आधा उसी केंद्र पर तीन चाप ओवरले करता है — `TAU` (पूरा चक्कर), `PI` (आधा चक्कर) और `45 * DEGREES` (45° चाप) — और नीचे तीनों मान सूचीबद्ध करता है।

```python
from real_time_manim import Scene, Text, VGroup, Dot, Circle, Arc, BLUE, GREEN, \
    RED, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, PI, TAU, DEGREES, \
    compass_directions, FadeIn, Write, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class CompassMathDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम की manim विंडो को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("03-compass_directions", font_size=34, color=YELLOW).to_edge(UP)   # पृष्ठ शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— बायाँ आधा: compass_directions start_vect को n बार घुमाता है ——
        c = [-3.6, -0.4, 0]   # बाएँ चित्र का केंद्र
        ring = Circle(radius=1.6, color=GREY_B, stroke_width=3).move_to(c)   # सहायक वृत्त
        pts = compass_directions(8, start_vect=RIGHT)   # दाएँ से शुरू करें और 8 दिशाओं के लिए हर बार TAU/8 घुमाएँ
        dots = VGroup(*[Dot(1.6 * p + c, radius=0.07,
                            color=BLUE if i == 0 else YELLOW) for i, p in enumerate(pts)])   # इंडेक्स 0 start_vect है
        lab_l = Text("compass_directions(8, start_vect=RIGHT)", font_size=15, color=GREY_B)
        lab_l.move_to([-3.6, 1.7, 0])   # बाएँ चित्र का शीर्षक
        lab_r = Text("dot[0] = start_vect", font_size=15, color=BLUE)
        lab_r.next_to(ring, DOWN, buff=0.35)   # नीला बिंदु प्रारंभिक दिशा है
        win.play(Create(ring), FadeIn(lab_l), run_time=0.5)   # सहायक वृत्त और शीर्षक
        win.play(FadeIn(dots), FadeIn(lab_r), run_time=0.5)   # 8 समान दूरी पर दिशा बिंदु
        # —— दायाँ आधा: तीन गणितीय स्थिरांक TAU / PI / DEGREES ——
        cc = [3.0, 0.2, 0]   # दाएँ चित्र का केंद्र
        full = Arc(radius=1.5, start_angle=0, angle=TAU, arc_center=cc,
                   color=BLUE, stroke_width=4)   # एक पूरा चक्कर = TAU
        half = Arc(radius=1.5, start_angle=0, angle=PI, arc_center=cc,
                   color=GREEN, stroke_width=7)   # आधा चक्कर = PI
        wedge = Arc(radius=1.5, start_angle=0, angle=45 * DEGREES, arc_center=cc,
                    color=RED, stroke_width=12)   # 45° = 45 * DEGREES
        vals = VGroup(
            Text("TAU = 6.28319", font_size=17, color=BLUE),
            Text("PI = 3.14159", font_size=17, color=GREEN),
            Text("45 * DEGREES = 0.78540", font_size=17, color=RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)   # तीन मान पंक्तियाँ, तीन चापों के समान रंग
        vals.move_to([3.0, -2.4, 0])   # दाएँ चित्र के नीचे रखा गया
        win.play(Create(full), run_time=0.7)   # पहले पूरा चक्कर बनाएँ
        win.play(Create(half), run_time=0.45)   # फिर आधा चक्कर ओवरले करें
        win.play(Create(wedge), run_time=0.3)   # अंत में 45° चाप
        win.play(FadeIn(vals), run_time=0.45)   # तीन मान पंक्तियाँ फ़ेड इन होती हैं
        win.play(Wait(0.6))   # 0.6 सेकंड प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बाईं ओर एक सहायक वृत्त बनाया जाता है और `compass_directions(8, start_vect=RIGHT)` 8 समान रूप से फैले दिशा बिंदु रखता है, जिसमें 0वें को जानबूझकर नीला रंग दिया गया है ताकि दिखे कि "यह प्रारंभिक दिशा है"।

दाईं ओर, तीन अलग-अलग मोटाइयों के चाप उसी केंद्र पर "पूरा चक्कर → आधा चक्कर → 45°" के क्रम में बनाए जाते हैं, और नीचे तीन समान-रंग की मान पंक्तियाँ `TAU`, `PI` और `45 * DEGREES` के वास्तविक आकार बताती हैं — डिग्री को रेडियन में बदलने के लिए बस `DEGREES` से गुणा करें।

<video src="../../en_US/08-Utilities/assets/RTM output/03-Directions-and-Constants-compass_math.mp4" controls width="560"></video>

> नोट:
>
> - `compass_directions` **दिशा सदिश** (लंबाई 1) लौटाता है; बिंदु रखने के लिए आपको अभी भी स्वयं त्रिज्या से गुणा करना होगा (उदाहरण में, `1.6 * p + c`); `clockwise=True` दूसरी दिशा में घुमाता है।
> - `Arc(angle=...)` **रेडियन** लेता है — `45 * DEGREES` लिखें, `45` नहीं।

## डिफ़ॉल्ट आकार, बफ़र और समय (19)

| स्थिरांक | मान | अर्थ | स्थिरांक | मान | अर्थ |
| --- | --- | --- | --- | --- | --- |
| `START_X` | `30` | प्रारंभिक कैनवास चौड़ाई (px, आंतरिक) | `START_Y` | `20` | प्रारंभिक कैनवास ऊँचाई (px, आंतरिक) |
| `DEFAULT_DOT_RADIUS` | `0.08` | डिफ़ॉल्ट `Dot` / `Dot3D` त्रिज्या | `DEFAULT_SMALL_DOT_RADIUS` | `0.04` | छोटी डिफ़ॉल्ट डॉट त्रिज्या |
| `DEFAULT_DASH_LENGTH` | `0.05` | `DashedLine` डिफ़ॉल्ट खंड लंबाई | `DEFAULT_ARROW_TIP_LENGTH` | `0.35` | डिफ़ॉल्ट तीर-नोक लंबाई |
| `SMALL_BUFF` | `0.1` | सबसे छोटी स्पेसिंग इकाई | `MED_SMALL_BUFF` | `0.25` | छोटी-मध्यम स्पेसिंग इकाई |
| `MED_LARGE_BUFF` | `0.5` | मध्यम-बड़ी स्पेसिंग इकाई | `LARGE_BUFF` | `1` | बड़ी स्पेसिंग इकाई |
| `DEFAULT_MOBJECT_TO_EDGE_BUFFER` | `0.5` (= `MED_LARGE_BUFF`) | डिफ़ॉल्ट mobject→फ़्रेम-किनारा पैडिंग | `DEFAULT_MOBJECT_TO_MOBJECT_BUFFER` | `0.25` (= `MED_SMALL_BUFF`) | दो mobjects के बीच डिफ़ॉल्ट पैडिंग |
| `DEFAULT_POINTWISE_FUNCTION_RUN_TIME` | `3.0` | `apply_points_function`-प्रकार के एनिमेशन के लिए डिफ़ॉल्ट अवधि (s) | `DEFAULT_WAIT_TIME` | `1.0` | डिफ़ॉल्ट `self.wait()` अवधि (s) |
| `DEFAULT_POINT_DENSITY_2D` | `25` | 2D वक्र सैंपलिंग घनत्व | `DEFAULT_POINT_DENSITY_1D` | `10` | 1D वक्र सैंपलिंग घनत्व |
| `DEFAULT_STROKE_WIDTH` | `4` | डिफ़ॉल्ट स्ट्रोक चौड़ाई | `DEFAULT_FONT_SIZE` | `48` | डिफ़ॉल्ट फ़ॉन्ट आकार |
| `SCALE_FACTOR_PER_FONT_POINT` | `1/960` | फ़ॉन्ट-पॉइंट → स्केल गुणक | | | |

## रेंडर गुणवत्ता, रेंडरर और विविध (10)

| स्थिरांक | मान/प्रकार | अर्थ | स्थिरांक | मान/प्रकार | अर्थ |
| --- | --- | --- | --- | --- | --- |
| `QUALITIES` | `dict[str, QualityDict]` | गुणवत्ता तालिका: `fourk_quality(3840×2160@60, k)`, `production_quality(2560×1440@60, p)`, `high_quality(1920×1080@60, h)`, `medium_quality(1280×720@30, m)`, `low_quality(854×480@15, l)`, `example_quality(854×480@30, no flag)` | `DEFAULT_QUALITY` | `"high_quality"` | डिफ़ॉल्ट गुणवत्ता (`-ql/-qm/-qh` ओवरराइड) |
| `EPILOG` | `str` | रेंडर-समाप्ति क्रेडिट टेक्स्ट | `CONTEXT_SETTINGS` | `cloup.Context.settings` | CLI पैरामीटर समूहन/बाधा प्रदर्शन सेटिंग्स |
| `SHIFT_VALUE` | `65505` | कीबोर्ड Shift keycode (keybinds के लिए) | `CTRL_VALUE` | `65507` | कीबोर्ड Ctrl keycode |
| `RESAMPLING_ALGORITHMS` | `dict` | इमेज रीसाइज़ एल्गोरिद्म नाम मैप: `nearest/none→NEAREST`, `bilinear/linear→BILINEAR`, `bicubic/cubic→BICUBIC` | `RendererType` | `Enum` | `RendererType.CAIRO` (डिफ़ॉल्ट 2D/वेक्टर) और `RendererType.OPENGL`; `config.renderer = "cairo"/"opengl"` इसमें परिवर्तित करता है |
| `LineJointType` | `Enum` | पॉलीलाइन जॉइंट शैली: `AUTO=0`, `ROUND=1`, `BEVEL=2`, `MITER=3` (`joint_type=` के माध्यम से उपयोग) | `CapStyleType` | `Enum` | लाइन-कैप शैली: `AUTO=0`, `ROUND=1`, `BUTT=2`, `SQUARE=3` (`cap_style=` के माध्यम से उपयोग) |

## टेक्स्ट वेट/स्लांट (Pango स्थिरांक; `Text(weight=, slant=)` में पास करें) (14)

| स्थिरांक | अर्थ | स्थिरांक | अर्थ |
| --- | --- | --- | --- |
| `NORMAL` | सामान्य | `BOLD` | बोल्ड |
| `ITALIC` | इटैलिक (फ़ॉन्ट-मूल) | `THIN` | अतिरिक्त पतला (100) |
| `OBLIQUE` | ओब्लिक | `ULTRALIGHT` | अल्ट्रा लाइट (200) |
| `MEDIUM` | मध्यम (500) | `LIGHT` | लाइट (300) |
| `SEMIBOLD` | सेमीबोल्ड (600) | `SEMILIGHT` | सेमीलाइट (250) |
| `ULTRABOLD` | अल्ट्राबोल्ड (800) | `BOOK` | बुक बॉडी वेट (400) |
| `HEAVY` | हैवी (900) | `ULTRAHEAVY` | अल्ट्रा हैवी (950) |

## CLI संदेश स्थिरांक (4)

| स्थिरांक | अर्थ | स्थिरांक | अर्थ |
| --- | --- | --- | --- |
| `SCENE_NOT_FOUND_MESSAGE` | `"{} is not in the script"` — दृश्य लुकअप विफलता प्रॉम्प्ट | `CHOOSE_NUMBER_MESSAGE` | इंटरैक्टिव रूप से दृश्य/पैराम चुनते समय प्रॉम्प्ट |
| `INVALID_NUMBER_MESSAGE` | अमान्य दृश्य संख्या के लिए प्रॉम्प्ट | `NO_SCENE_MESSAGE` | जब स्क्रिप्ट में कोई दृश्य न हो तो प्रॉम्प्ट |

प्रदर्शित नहीं: `START_X` / `DEFAULT_DOT_RADIUS` / `SMALL_BUFF` / `QUALITIES` / `EPILOG` / `SHIFT_VALUE` / `NORMAL` / `SCENE_NOT_FOUND_MESSAGE` और अन्य 47 शुद्ध-मान या शुद्ध-पाठ स्थिरांक — ये सभी डिफ़ॉल्ट और प्रॉम्प्ट हैं जो स्क्रीन पर केवल "संयोगवश उपयोग" हो सकते हैं और अपने आप कोई अंतर नहीं दिखा सकते; मान उसी manim स्रोत से आते हैं और RTM उन्हें बिट-दर-बिट पुनः उपयोग करता है, इसलिए उन्हें ऊपर की तालिकाओं में संग्रहित किया गया है। दिशा और गणित स्थिरांकों के दृश्य भाग पहले से ही दोनों उदाहरणों में शामिल हैं।

---

इन्हें भी देखें: [Rate Functions](02-Rate-Functions.md) | [सदिश और ज्यामिति उपयोगिताएँ](04-Vector-and-Geometry-Utilities.md)