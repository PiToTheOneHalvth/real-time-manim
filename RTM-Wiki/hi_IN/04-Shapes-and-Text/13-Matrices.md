# मैट्रिक्स

एक 2D सूची को कोष्ठकों के साथ मैट्रिक्स के रूप में रेंडर करता है (`mobject/matrix.py`): कोष्ठक LaTeX से और तत्व डिफ़ॉल्ट रूप से `MathTex` से रेंडर होते हैं। प्रत्येक फ़ंक्शन के लिए एक उदाहरण, और `Matrix` उदाहरण **इसके सभी कंस्ट्रक्टर पैरामीटर** पर चक्रण करता है।

> **`font_size` मैट्रिक्स पैरामीटर नहीं है**: `Matrix(..., font_size=40)` त्रुटि उठाता है `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` (`**kwargs` अंततः `Mobject.__init__` तक पहुँचता है)।
> तत्व का फ़ॉन्ट आकार समायोजित करने के लिए, `element_to_mobject_config={"font_size": …}` का उपयोग करें।
> जब तत्व **संख्याएँ** हों, तो `element_to_mobject` को `Text`/`MathTex` से न बदलें (वे स्ट्रिंग चाहते हैं, और `Text(1.2)` त्रुटि उठाता है `AttributeError: 'int' object has no attribute 'find'`); संख्यात्मक तत्वों के लिए `DecimalNumber`/`Integer` का उपयोग करें।

## पैरामीटर

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | 2D डेटा; तत्व स्ट्रिंग के रूप में दिए जाते हैं (डिफ़ॉल्ट रूप से `MathTex` से रेंडर) या संख्याओं के रूप में |
| `v_buff` | `float` | `0.8` | पंक्ति अंतराल; उदाहरण का `1.6` तुलना के लिए उन्हें अलग खींचता है |
| `h_buff` | `float` | `1.3` | स्तंभ अंतराल; उदाहरण `2.6` का उपयोग करता है |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | कोष्ठकों और सामग्री के बीच **क्षैतिज** अंतराल; उदाहरण `0.8` का उपयोग करता है |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | कोष्ठकों और सामग्री के बीच **ऊर्ध्वाधर** अंतराल; उदाहरण `0.7` का उपयोग करता है |
| `add_background_rectangles_to_entries` | `bool` | `False` | **प्रत्येक तत्व** को पृष्ठभूमि ब्लॉक से पैड करें |
| `include_background_rectangle` | `bool` | `False` | **पूरे मैट्रिक्स** को पृष्ठभूमि से पैड करें |
| `element_to_mobject` | `class`/`callable` | `MathTex` | तत्व रेंडरिंग क्लास; जब मैट्रिक्स के तत्व **संख्याएँ** हों तो ऐसी क्लास का उपयोग करें जो संख्याएँ स्वीकार करती हो (`DecimalNumber`/`Integer`) |
| `element_to_mobject_config` | `dict` | `{}` | तत्व रेंडरिंग क्लास को पास किया गया config (उदा. `{"font_size": 40}`) |
| `element_alignment_corner` | `array-like` | `DR` | किसी तत्व के उसके सेल के भीतर संरेखण कोना; उदाहरण `UL` की तुलना डिफ़ॉल्ट `DR` से करता है |
| `left_bracket` | `str` | `"["` | बायाँ कोष्ठक आकार; उदाहरण इसे `"("` और `r"\langle"` में बदलता है |
| `right_bracket` | `str` | `"]"` | दायाँ कोष्ठक आकार; `r"\rangle"` के साथ युग्मित |
| `stretch_brackets` | `bool` | `True` | क्या कोष्ठक मैट्रिक्स की ऊँचाई के साथ खिंचते हैं; `False` के साथ एक लंबे, पतले मैट्रिक्स के कोष्ठक अब नहीं बढ़ते |
| `bracket_config` | `dict` | `{}` | कोष्ठक शैली config; उदाहरण `{"color": ORANGE}` का उपयोग करता है |

विधियाँ: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` संगत संरचनाएँ लौटाती हैं; `set_row_colors(*colors)` / `set_column_colors(*colors)` पंक्ति/स्तंभ के अनुसार रंग भरती हैं; `add_background_to_entries()` बाद में प्रत्येक सेल में पृष्ठभूमि जोड़ती है।

#### उदाहरण: बारह कंस्ट्रक्टर पैरामीटर + तीन विधियों पर चक्रण

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        stage = VGroup()   # पिछले चरण का मैट्रिक्स + कैप्शन: अगले चरण से पहले फेड आउट करें ताकि कुछ ओवरलैप न हो
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.25)
            stage = grp

        # —— डिफ़ॉल्ट पैरामीटर: एक 2x2 पूर्णांक मैट्रिक्स ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: पंक्ति और स्तंभ अंतराल ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: कोष्ठकों और सामग्री के बीच अंतराल ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: कोष्ठक आकार बदलें ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: कोष्ठक अब ऊँचाई के साथ नहीं खिंचते (लंबे, पतले मैट्रिक्स पर स्पष्ट) ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: तत्व रेंडरिंग क्लास बदलें ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: सेल के भीतर संरेखण कोना बदलें (जब तत्वों का आकार अलग हो तो दिखता है) ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: केवल कोष्ठक शैली बदलें ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— विधियाँ: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.25)   # पहले पिछले चरण की तुलना साफ़ करें
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=0.5)
        m.set_column_colors(RED, BLUE)   # "set_column_colors(*colors)" विधि
        win.play(Write(m), run_time=0.3)
        win.play(FadeOut(m), run_time=0.25)
        m2.set_row_colors(GREEN, PURPLE)   # "set_row_colors(*colors)" विधि
        m2.add_background_to_entries()   # "add_background_to_entries()" विधि
        win.play(Write(m2), run_time=0.5)   # पंक्ति रंग + प्रति-सेल पृष्ठभूमि ब्लॉक
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.3)   # "get_entries / get_rows / get_columns / get_brackets" विधियाँ
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: DecimalMatrix —— एक दशमलव मैट्रिक्स ========================
```

यह कोड क्या करता है: यह उसी 2×2 मैट्रिक्स को एक-एक अनुभाग करके फिर से बनाता है।

- पहले डिफ़ॉल्ट रूप, फिर एक-एक करके: `v_buff`/`h_buff`, `bracket_h_buff`/`bracket_v_buff`, `left_bracket`/`right_bracket` (गोल कोष्ठक, कोण कोष्ठक), `stretch_brackets`, दो प्रकार के पृष्ठभूमि ब्लॉक, `element_to_mobject`, `element_alignment_corner` और `bracket_config`; प्रत्येक अनुभाग के नीचे पैरामीटर कैप्शन की एक पंक्ति होती है।
- अंतिम अनुभाग विधियों को प्रदर्शित करता है: `set_column_colors` स्तंभ के अनुसार रंग भरता है, `set_row_colors` पंक्ति के अनुसार रंग भरता है, `add_background_to_entries()` बाद में पृष्ठभूमि जोड़ता है, और फिर `get_entries/get_rows/get_columns/get_brackets` की लंबाइयाँ एक पंक्ति के रूप में प्रिंट होती हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> नोट: `**kwargs` पूरी तरह से `Mobject.__init__` तक पहुँचता है, इसलिए `font_size` जैसी कुंजी, जो "मौजूद होनी चाहिए जैसी दिखती है", वास्तव में `TypeError` उठाती है। कोष्ठक LaTeX द्वारा खींचे जाते हैं — `stretch_brackets=False` केवल खिंचाव रोकता है, आकार अभी भी LaTeX से होकर जाता है — इसलिए कोष्ठक शैली को `bracket_config` से रंगा भी जा सकता है।

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | संख्यात्मक डेटा (floats) |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | तत्व रेंडरिंग क्लास। आप `DecimalNumber` (डिफ़ॉल्ट) या संख्याएँ स्वीकार करने वाली कोई अन्य क्लास (जैसे `Integer`) **रख सकते हैं**; `Text`/`MathTex` न रखें — `Text(1.2)` `AttributeError` उठाता है |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | तत्व config; उदाहरण 1 / 3 / 0 दशमलव स्थान प्रत्येक को एक बार करता है |

#### उदाहरण: 1 स्थान / 3 स्थान / 0 स्थान + `Integer` रेंडरिंग पर स्विच

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: element_to_mobject=DecimalNumber, config में num_decimal_places=1 ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=0.6)   # डिफ़ॉल्ट 1 दशमलव स्थान

        # —— element_to_mobject_config: 3 दशमलव स्थानों में बदलें ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=0.6)   # 3 स्थान रखें

        # —— element_to_mobject_config: 0 दशमलव स्थान = गोलाकार प्रदर्शन ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=0.6)   # 0 स्थान = गोलाकार प्रदर्शन

        # —— element_to_mobject: पूरी क्लास बदलें (Integer रेंडरिंग पर स्विच करें, तत्व पूर्णांक बन जाते हैं) ——
        # Text/MathTex न बदलें: वे स्ट्रिंग चाहते हैं, जबकि DecimalMatrix के तत्व floats हैं,
        # इसलिए Text(1.2) सीधे AttributeError उठाता है (मापा गया)।
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.8)
        win.play(FadeOut(d3), FadeOut(cap3), run_time=0.25)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=0.6)   # Integer रेंडरिंग पर स्विच करें (दशमलव मिटा देता है)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: IntegerMatrix —— एक पूर्णांक मैट्रिक्स =======================
```

यह कोड क्या करता है: तीनों दशमलव मैट्रिक्स केवल `element_to_mobject_config` के भीतर `num_decimal_places` में भिन्न हैं — 1 स्थान (डिफ़ॉल्ट), 3 स्थान (अधिक दशमलव रखना) और 0 स्थान (गोलाकार प्रदर्शन)। 0-स्थान वाला अंतिम `element_to_mobject=Integer` वाले के समान स्थान पर रखा गया है, जो दिखाता है कि दोनों एक जैसे रेंडर होते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> नोट: `element_to_mobject_config` एक **पूर्ण प्रतिस्थापन** है, डिफ़ॉल्ट के साथ मर्ज नहीं होता, इसलिए स्थानों की संख्या बदलते समय `font_size` को भी लिखना सबसे सुरक्षित है (जो उदाहरण करता है)।

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | संख्यात्मक डेटा |
| `element_to_mobject` | `class`/`callable` | `Integer` | तत्व रेंडरिंग क्लास; उदाहरण इसे `DecimalNumber` में बदलता है ताकि तत्व दशमलव के रूप में टाइपसेट हों (संख्यात्मक तत्वों पर `Text`/`MathTex` त्रुटि उठाते हैं) |
| अन्य | — | — | `Matrix` के समान (उदाहरण `v_buff` / `h_buff` का उपयोग करता है) |

#### उदाहरण: डिफ़ॉल्ट / `DecimalNumber` पर स्विच / पंक्ति और स्तंभ अंतराल

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=0.6)

        # —— element_to_mobject: DecimalNumber रेंडरिंग पर स्विच करें (तत्व दशमलव के रूप में टाइपसेट होते हैं) ——
        # Text/MathTex न बदलें: वे स्ट्रिंग चाहते हैं, जबकि मैट्रिक्स के तत्व संख्याएँ हैं, इसलिए Text(1)
        # AttributeError उठाता है (दोनों इंजनों पर एक जैसा मापा गया)।
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=0.6)

        # —— शेष पैरामीटर Matrix के समान हैं: v_buff / h_buff भी काम करते हैं ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: MobjectMatrix —— तत्व मनमाने Mobjects हैं =====
```

यह कोड क्या करता है: बाईं ओर डिफ़ॉल्ट (पूर्णांक रेंडरिंग) है और दाईं ओर `element_to_mobject` को `DecimalNumber` से बदला गया है `num_decimal_places=1` के साथ, इसलिए तत्वों को दशमलव बिंदु मिल जाते हैं; तीसरा 2×3 मैट्रिक्स `v_buff`/`h_buff` बदलता है, जो साबित करता है कि शेष पैरामीटर `Matrix` के साथ पूरी तरह साझा हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> नोट: `IntegerMatrix` की डिफ़ॉल्ट रेंडरिंग क्लास `Integer` है (पूर्णांक तत्वों के लिए सबसे स्वाभाविक विकल्प); दशमलव दिखाने के लिए, `IntegerMatrix` का उपयोग न करें, सीधे `DecimalMatrix` का उपयोग करें।

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | required | प्रत्येक सेल एक **तैयार Mobject** है (`Circle`/`Square`/`Dot`…) |
| `element_to_mobject` | `callable` | तत्समक फलन (`lambda m: m`) | तत्व रूपांतरण फलन; उदाहरण `lambda m: m.copy().scale(0.5)` देता है ताकि सब कुछ आधा सिकुड़ जाए |
| अन्य | — | — | `Matrix` के समान (उदाहरण `v_buff` / `h_buff` का उपयोग करता है) |

#### उदाहरण: तैयार ऑब्जेक्ट रखना / रूपांतरण फलन से सिकोड़ना

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट element_to_mobject तत्समक फलन है: तैयार ऑब्जेक्ट सीधे रखें ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=0.9)

        # —— element_to_mobject: इसे एक रूपांतरण फलन दें (यहाँ यह सब कुछ आधा सिकोड़ता है) ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # "element_to_mobject" पैरामीटर
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=0.9)
        win.play(Wait(0.5))   # दोनों समूहों की तुलना करने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: get_det_text —— एक सारणिक शीर्षक ======================
```

यह कोड क्या करता है: ऊपरी समूह चार तैयार ऑब्जेक्ट को सीधे मैट्रिक्स तत्वों के रूप में रखता है, केवल अंतराल के अलावा कुछ नहीं देता। निचले समूह के तत्वों को पहले बड़ा बनाया जाता है और फिर `element_to_mobject=lambda m: m.copy().scale(0.5)` को सौंपा जाता है; स्क्रीन पर दोनों समूह एक ही आकार के हैं — जो दिखाता है कि यह पैरामीटर "प्रत्येक सेल के ऑब्जेक्ट के लिए रूपांतरण फलन" है, और इसका उपयोग एकरूपता से स्केल, रंग बदलने या कॉपी करने के लिए किया जा सकता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> नोट: रूपांतरण फलन के भीतर, संशोधित करने से पहले `m.copy()` कॉल करें; सीधे पास किए गए ऑब्जेक्ट को संशोधित करने से कॉलर के पास मौजूद ऑब्जेक्ट भी बदल जाता है।

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | required | पहले से बना मैट्रिक्स ऑब्जेक्ट (चिह्न और आकार पढ़ने के लिए उपयोग होता है) |
| `determinant` | `int \| str \| None` | `None` | सारणिक मान; `None` के साथ यह केवल `det(...)` लिखता है, और यदि दिया गया हो तो `det(A) = value` लिखता है |
| `background_rect` | `bool` | `False` | क्या इस टेक्स्ट को पृष्ठभूमि आयत से पैड करना है |
| `initial_scale_factor` | `float` | `2` | प्रारंभिक स्केल (उदाहरण 1.0 / 1.4 की तुलना करता है) |

#### उदाहरण: केवल det / मान के साथ / पृष्ठभूमि और बड़ा किया गया

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=0.5)   # पहले मैट्रिक्स रखें

        # —— determinant=None: केवल det(...) लिखता है ——
        d0 = get_det_text(m, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # "matrix / initial_scale_factor" पैरामीटर
        win.play(FadeIn(d0), run_time=0.4)

        # —— determinant को मान दिया गया: det(A) = value लिखता है ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # "determinant" पैरामीटर
        win.play(FadeOut(d0), FadeIn(d1), run_time=0.4)

        # —— background_rect=True: इस टेक्स्ट को काली पृष्ठभूमि से पैड करता है ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4).next_to(m, DOWN, buff=0.5)   # "background_rect / initial_scale_factor" पैरामीटर
        win.play(FadeOut(d1), FadeIn(d2), run_time=0.5)   # पृष्ठभूमि के साथ बड़ा टेक्स्ट
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 6: matrix_to_tex_string —— LaTeX स्ट्रिंग में बदलना =====
```

यह कोड क्या करता है: 2×2 मैट्रिक्स रखने के बाद, `get_det_text` को तीन बार कॉल किया जाता है — पहला कोई `determinant` नहीं देता (केवल `det(...)`), दूसरा `-2` देता है (`det(A) = -2` लिखता है), और तीसरा `background_rect=True` और बड़ा `initial_scale_factor` दोनों देता है, इसलिए टेक्स्ट को पृष्ठभूमि और बड़ा फ़ॉन्ट आकार मिलता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> नोट: यह एक `VGroup` लौटाता है (टेक्स्ट + वैकल्पिक पृष्ठभूमि ब्लॉक), इसलिए इसे सीधे `next_to(matrix, DOWN)` से स्थित किया जा सकता है और पूरे के रूप में `FadeIn`/`Transform` भी ले सकता है।

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | 2D डेटा; एक **कोष्ठक-रहित** सादी सरणी LaTeX स्ट्रिंग लौटाता है |

#### उदाहरण: दो सरणी आकारों को स्ट्रिंग में बदलकर स्क्रीन पर प्रिंट करना

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— केवल एक पैरामीटर: 2D डेटा; एक str लौटाता है (सादी सरणी, कोई कोष्ठक नहीं) ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # "matrix" पैरामीटर
            lbl = Text(s.replace(" ", ""), font_size=20, color=TEAL).move_to([0, 0.9 - i * 1.8, 0])
            cap = Text("matrix_to_tex_string(%d x %d)" % data.shape,
                       font_size=18, color=GREY_B).next_to(lbl, DOWN, buff=0.25)
            win.play(FadeIn(lbl), FadeIn(cap), run_time=0.5)   # स्ट्रिंग सीधे स्क्रीन पर प्रिंट करें
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 7: matrix_to_mobject —— MathTex ऑब्जेक्ट में बदलना ======
```

यह कोड क्या करता है: 2×2 और 2×3 सरणियों को प्रत्येक को LaTeX स्ट्रिंग में बदला जाता है, और स्ट्रिंग स्वयं सीधे स्क्रीन पर प्रिंट होती है (कैप्शन सरणी आकार बताता है) — यह वह निम्न-स्तरीय फ़ंक्शन है जिस तक पहुँचना चाहिए जब आप `MathTex(..., tex_to_color_map=...)` से आगे "स्वयं LaTeX जोड़ना चाहते हों"।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> नोट: लौटाई गई स्ट्रिंग में **कोष्ठक नहीं** होते (यह मैट्रिक्स ऑब्जेक्ट नहीं है); यदि आप कोष्ठक चाहते हैं, तो स्वयं `\left[` / `\right]` लिखें, या सीधे `Matrix` का उपयोग करें।

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | required | 2D डेटा; एक `MathTex` लौटाता है जो सीधे स्क्रीन पर जा सकता है (फिर से बिना कोष्ठकों के) |

#### उदाहरण: एक पूर्णांक सरणी और एक दशमलव सरणी को ऑब्जेक्ट में बदलना

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.5)   # शीर्षक लिखें

        # —— फिर से एकमात्र पैरामीटर 2D डेटा है; एक MathTex लौटाता है जो सीधे स्क्रीन पर जा सकता है / एनिमेशन ले सकता है ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # "matrix" पैरामीटर
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=0.7)   # सादी सरणी टाइपसेटिंग (कोई कोष्ठक नहीं)

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=0.7)   # दशमलव भी टाइपसेट होते हैं
        win.play(Wait(0.5))   # परिणाम देखने के लिए रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: दो सरणियाँ प्रत्येक `MathTex` ऑब्जेक्ट बन जाती हैं और `Write` की जाती हैं — पूर्णांक वाली जैसी है वैसी दिखती है और दशमलव वाली LaTeX द्वारा टाइपसेट होती है; क्योंकि वे सामान्य `MathTex` हैं, आप `set_color_by_tex`, `Transform`, इत्यादि के साथ आगे बढ़ सकते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> नोट: `matrix_to_tex_string` से एकमात्र अंतर यह है कि यह आपको स्ट्रिंग देता है या तैयार ऑब्जेक्ट; दोनों में कोष्ठक नहीं आते, इसलिए यदि आप कोष्ठक चाहते हैं तो `Matrix` का उपयोग करें।

---

इन्हें भी देखें: [LaTeX](09-LaTeX.md) · [संख्याएँ और चर](12-Numbers-and-Variables.md) · [तालिकाएँ](14-Tables.md)