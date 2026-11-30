# तालिकाएँ

2D सूची से एक रेखांकित तालिका बनाता है; `mobject/table.py` में परिभाषित। प्रत्येक क्लास के लिए एक उदाहरण, और `Table` का उदाहरण **उसके सभी कंस्ट्रक्टर पैरामीटर** को एक-एक करके दिखाता है; `MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` पहले "अलग से फ़िल्माए नहीं गए" थे और अब जोड़ दिए गए हैं।

> **सेल रेंडरिंग क्लास ही तय करती है कि "अंदर क्या जा सकता है"**:
>
> - `Table` डिफ़ॉल्ट रूप से `Paragraph` (सादा टेक्स्ट) लेता है
> - `MathTable` डिफ़ॉल्ट रूप से `MathTex` (LaTeX से गुज़रता है) लेता है
> - `MobjectTable` डिफ़ॉल्ट रूप से आइडेंटिटी फ़ंक्शन (तैयार objects सीधे रखें) लेता है
> - `IntegerTable`/`DecimalTable` डिफ़ॉल्ट रूप से `Integer`/`DecimalNumber` (**संख्याएँ**) लेते हैं
>
> यदि किसी तत्व का प्रकार रेंडरिंग क्लास से मेल नहीं खाता तो त्रुटि उठती है (संख्या वाला तत्व `Text`/`MathTex` को देने पर `AttributeError` आता है, वही जाल जो [मैट्रिसेज़](13-Matrices.md) में है)।
>
> **`Table`, `VGroup` से इनहेरिट करता है**: इसलिए हर सामान्य `VGroup` तकनीक (`arrange`, `scale`, पूरी चीज़ को रंगना, सबस्क्रिप्ट इंडेक्सिंग) काम करती है; तीन तालिका-विशिष्ट मेथड `get_cell` / `add_highlighted_cell` / `create` के लिए [Table मेथड](14b-Table-Methods.md) देखें।

## पैरामीटर

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `table` | `list[list]` | required | 2D सामग्री (तत्व `element_to_mobject` के लिए स्वीकार्य होने चाहिए) |
| `row_labels` | `list[Mobject] \| None` | `None` | पंक्ति लेबल (उदाहरण में दो `Text` दिए गए हैं) |
| `col_labels` | `list[Mobject] \| None` | `None` | कॉलम लेबल |
| `top_left_entry` | `Mobject \| None` | `None` | ऊपर-बाएँ वाला सेल; **केवल तभी उपयोगी जब पंक्ति और कॉलम दोनों के लेबल दिए गए हों** |
| `v_buff` | `float` | `0.8` | पंक्ति अंतराल; उदाहरण में `1.6` |
| `h_buff` | `float` | `1.3` | कॉलम अंतराल; उदाहरण में `2.6` |
| `include_outer_lines` | `bool` | `False` | सबसे बाहरी फ़्रेम रेखाएँ खींचनी हैं या नहीं; उदाहरण इसे `include_inner_lines` के साथ मिलाकर तुलना करता है |
| `include_inner_lines` | `bool` | `True` | भीतरी ग्रिड रेखाएँ खींचनी हैं या नहीं |
| `add_background_rectangles_to_entries` | `bool` | `False` | **हर सेल** में बैकग्राउंड जोड़ें |
| `entries_background_color` | `ManimColor` | `BLACK` | प्रति-सेल बैकग्राउंड रंग; उदाहरण में `TEAL` |
| `include_background_rectangle` | `bool` | `False` | **पूरी तालिका** के लिए एक बैकग्राउंड जोड़ें |
| `background_rectangle_color` | `ManimColor` | `BLACK` | पूरी तालिका का बैकग्राउंड रंग; उदाहरण में `GREEN` |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | सेल रेंडरिंग क्लास; उदाहरण इसे `Text` पर स्विच करता है |
| `element_to_mobject_config` | `dict` | `{}` | रेंडरिंग क्लास को पास किया जाने वाला config (जैसे `{"font_size": 34}`) |
| `arrange_in_grid_config` | `dict` | `{}` | ग्रिड व्यवस्था config; उदाहरण में `{"cell_alignment": UP}` |
| `line_config` | `dict` | `{}` | रेखा शैली; उदाहरण में `{"stroke_width": 4, "color": YELLOW}` |

मेथड: `get_rows()` / `get_columns()` / `get_entries()` (उपसंरचनाएँ लौटाते हैं), `get_horizontal_lines()` / `get_vertical_lines()` (रेखा objects लौटाते हैं), `set_row_colors(*colors)` / `set_column_colors(*colors)` (पंक्ति/कॉलम के अनुसार रंगना), `add_background_to_entries(color)` (बाद में हर सेल में बैकग्राउंड जोड़ें)।

#### उदाहरण: 15 कंस्ट्रक्टर पैरामीटर + छह मेथड का प्रदर्शन

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        stage = VGroup()   # वर्तमान सेक्शन की तालिका + कैप्शन: पहले पिछला सेक्शन फ़ेड आउट करें ताकि कुछ ओवरलैप न हो
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— डिफ़ॉल्ट: केवल भीतरी ग्रिड रेखाएँ खींची जाती हैं, सेल Paragraph से रेंडर होते हैं ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # "table" पैरामीटर
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines: बाहरी फ़्रेम और भीतरी रेखाएँ ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # "include_outer_lines / include_inner_lines" पैरामीटर
        show(t2, "outer=True inner=False")

        # —— line_config: रेखा शैली ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # "line_config" पैरामीटर
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # "row_labels" पैरामीटर
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # "col_labels" पैरामीटर
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # "top_left_entry" पैरामीटर
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # "v_buff / h_buff" पैरामीटर
                   arrange_in_grid_config={"cell_alignment": UP},   # "arrange_in_grid_config" पैरामीटर
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— दो तरह के बैकग्राउंड: प्रति-सेल बैकग्राउंड + पूरी तालिका का बैकग्राउंड ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # "add_background_rectangles_to_entries / entries_background_color" पैरामीटर
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # "include_background_rectangle / background_rectangle_color" पैरामीटर
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.2)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— मेथड: पंक्तियाँ/कॉलम/सेल पढ़ना, पंक्तियों और कॉलमों को रंगना, फ़्रेम और भीतरी खंड, बाद में बैकग्राउंड जोड़ना ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # "get_rows / get_columns / get_entries" मेथड
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # "get_horizontal_lines / get_vertical_lines" मेथड
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=0.5)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.3)
        t7.set_column_colors(RED, BLUE)   # "set_column_colors(*colors)" मेथड
        win.play(Write(t7), run_time=0.4)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # "set_row_colors(*colors)" मेथड
        win.play(Write(t7), run_time=0.4)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # "add_background_to_entries(color)" मेथड
        win.play(Write(t7), run_time=0.5)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: MathTable —— एक फ़ॉर्मूला तालिका =============================
```

यह कोड क्या करता है: यह एक बार में एक पैरामीटर या पैरामीटर का एक समूह बदलता है, प्रत्येक सेक्शन के साथ एक कैप्शन पंक्ति होती है।

- डिफ़ॉल्ट: केवल भीतरी ग्रिड रेखाएँ, सेल `Paragraph` से गुज़रते हैं।
- `include_outer_lines=True` + `include_inner_lines=False`: केवल बाहरी फ़्रेम।
- `line_config` को मोटी पीली रेखाओं में बदला गया।
- `row_labels`/`col_labels`/`top_left_entry` एक साथ दिए गए।
- `v_buff`/`h_buff` को फैलाया गया, साथ में `arrange_in_grid_config={"cell_alignment": UP}`।
- "प्रति-सेल बैकग्राउंड `TEAL`" दिखाया गया।
- "पूरी तालिका का बैकग्राउंड `GREEN`" दिखाया गया।
- अंतिम सेक्शन मेथड चलाता है: `get_rows/get_columns/get_entries` और `get_horizontal_lines/get_vertical_lines` से मिलने वाली गिनतियाँ रीडिंग के रूप में दिखाई जाती हैं, फिर बारी-बारी से `set_column_colors`, `set_row_colors` और `add_background_to_entries(TEAL)`।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> नोट: `top_left_entry` केवल तब दिखता है जब **पंक्ति और कॉलम दोनों** के लेबल दिए गए हों (तालिका को ऊपर-बाएँ कोने में उसके लिए जगह छोड़नी पड़ती है); `set_row_colors`/`set_column_colors` "पंक्ति/कॉलम के अनुसार ब्रश रंगना" हैं, और बाद का कोई कॉल उन्हीं सेलों पर पहले वाले का रंग बदल देता है।

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | required | सेल टेक्स्ट (LaTeX गणित मोड से गुज़रता है, इसलिए `r"\frac{a}{b}"` सीधे लिखा जा सकता है) |
| `element_to_mobject` | `class` | `MathTex` | सेल रेंडरिंग क्लास; उदाहरण इसे `Text` पर स्विच करता है (साधारण टेक्स्ट टाइपसेटिंग में बदलकर) |
| अन्य | — | — | `Table` के बिल्कुल समान (उदाहरण में लेबल, `line_config`, `v_buff`/`h_buff`, प्रति-सेल बैकग्राउंड का उपयोग है) |

#### उदाहरण: फ़ॉर्मूला सेल / `Text` पर स्विच / लेबल + रेखा शैली + अंतराल + बैकग्राउंड

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: सेल MathTex (LaTeX गणित मोड) से रेंडर होते हैं ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True)   # "table" पैरामीटर
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: Text पर स्विच करें (केवल उन सेलों के लिए अर्थपूर्ण जिन्हें टेक्स्ट के रूप में पढ़ा जा सके) ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # "element_to_mobject" पैरामीटर
                        include_outer_lines=True)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=0.7)

        # —— बाकी पैरामीटर Table के समान हैं: लेबल, रेखाएँ, अंतराल, बैकग्राउंड ——
        self.clear()   # स्टेज साफ़ करें: पिछले सेक्शन की तालिका और कैप्शन दोनों हटा दें
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: MobjectTable —— सेलों में आकृतियाँ =====================
```

यह कोड क्या करता है: तीन खंड।

- बाईं ओर, चार फ़ॉर्मूले `MathTex` से रेंडर होते हैं (`x^2`, `\sqrt{y}`, `\frac{a}{b}`, `\sum`), जो LaTeX गणित मोड की टाइपसेटिंग दिखाते हैं।
- दाईं ओर, `element_to_mobject` को `Text` पर स्विच किया गया है, और वही सेल सामग्री साधारण टेक्स्ट के रूप में टाइपसेट होती है।
- नीचे वाला पूरा कॉन्फ़िगरेशन है: पंक्ति और कॉलम लेबल + `top_left_entry` सभी `MathTex` के साथ, मोटा नारंगी `line_config`, फैलाए गए `v_buff`/`h_buff`, और `BLUE` प्रति-सेल बैकग्राउंड।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> नोट: `MathTable` की सेल स्ट्रिंग्स **मान्य LaTeX होनी चाहिए** (बिना एस्केप किया अंडरस्कोर, `%`, आदि कंपाइल नहीं होते); साधारण टेक्स्ट डालना हो तो `Text` या `element_to_mobject=Text` का उपयोग करें।

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | required | हर सेल एक तैयार Mobject है (`Circle`, `Square`, `Text`…) |
| `element_to_mobject` | `callable` | आइडेंटिटी फ़ंक्शन | तत्व रूपांतरण फ़ंक्शन; उदाहरण `lambda m: m.copy().scale(0.5)` देता है ताकि एकसमान रूप से छोटा किया जा सके |
| अन्य | — | — | `Table` के समान (उदाहरण में `v_buff`/`h_buff`/`line_config` का उपयोग है) |

#### उदाहरण: तैयार objects रखना / रूपांतरण फ़ंक्शन से छोटा करना / आकृतियाँ और टेक्स्ट मिलाना

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट element_to_mobject आइडेंटिटी फ़ंक्शन है: तैयार objects सीधे रखें ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # "table" पैरामीटर
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=0.9)

        # —— element_to_mobject: एकसमान रूपांतरण (यहाँ हर object आधा किया गया है) ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # "element_to_mobject" पैरामीटर
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=0.9)

        # —— आकृतियाँ + टेक्स्ट मिलाकर: एक सेल में object, एक सेल में टेक्स्ट ——
        self.clear()   # स्टेज साफ़ करें: पिछले सेक्शन की तालिका और कैप्शन दोनों हटा दें
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 4: IntegerTable —— एक पूर्णांक तालिका ========================
```

यह कोड क्या करता है: तीन खंड।

- बाईं ओर चार आकृतियाँ सीधे रखी गई हैं (वृत्त, वर्ग, बिंदु, तारा)।
- दाईं ओर तत्वों को पहले बड़ा किया जाता है और फिर `element_to_mobject=lambda m: m.copy().scale(0.5)` को दिया जाता है; स्क्रीन पर दोनों समूह एक ही आकार के हैं, जो दिखाता है कि यह पैरामीटर "हर सेल के object के लिए रूपांतरण फ़ंक्शन" है।
- नीचे वाला एक ही तालिका में टेक्स्ट और आकृतियाँ मिलाता है, एक सेल टेक्स्ट और एक सेल आकृति।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> नोट: रूपांतरण फ़ंक्शन के अंदर बदलाव करने से पहले `m.copy()` कॉल करें; अंदर आए object को सीधे बदलने से कॉलर के पास मौजूद object भी बदल जाता है। तालिका की रेखाएँ **अलग objects** हैं और सेलों के साथ स्केल नहीं होतीं।

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | required | पूर्णांक डेटा |
| `element_to_mobject` | `class` | `Integer` | सेल रेंडरिंग क्लास; उदाहरण इसे `DecimalNumber` पर स्विच करता है (संख्यात्मक तत्व स्वीकार्य हैं, `num_decimal_places=0` के साथ) |
| अन्य | — | — | `Table` के समान (उदाहरण में पंक्ति और कॉलम लेबल + `color` का उपयोग है) |

#### उदाहरण: डिफ़ॉल्ट / `DecimalNumber` पर स्विच / लेबल और रंग के साथ

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट: सेल Integer से रेंडर होते हैं ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # "table" पैरामीटर
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: DecimalNumber पर स्विच करें (कोई भी संख्यात्मक तत्व स्वीकार्य है) ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # "element_to_mobject / config" पैरामीटर
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=0.8)

        # —— बाकी पैरामीटर Table के समान हैं: पंक्ति और कॉलम लेबल + रंग ——
        self.clear()   # स्टेज साफ़ करें: पिछले सेक्शन की तालिका और कैप्शन दोनों हटा दें
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 5: DecimalTable —— एक दशमलव तालिका =========================
```

यह कोड क्या करता है: तीन खंड।

- बाईं ओर, डिफ़ॉल्ट `Integer` से रेंडर हुई 2×3 पूर्णांक तालिका।
- दाईं ओर इसे `element_to_mobject_config={"num_decimal_places": 0}` के साथ `DecimalNumber` पर स्विच किया गया है, जो देखने में पूर्णांक संस्करण जैसा ही है, यह सिद्ध करते हुए कि दोनों समतुल्य हैं।
- नीचे वाला पंक्ति और कॉलम लेबल जोड़ता है, `v_buff`/`h_buff` को फैलाता है, और पूरी तालिका को `color=TEAL` देता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> नोट: संख्यात्मक तत्वों को `Text`/`MathTex` पर न बदलें (वे स्ट्रिंग चाहते हैं); बल्कि किसी दूसरी संख्या क्लास पर स्विच करें; `color` एक साथ सेलों और ग्रिड रेखाओं पर लागू होता है।

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | required | दशमलव डेटा |
| `element_to_mobject` | `class` | `DecimalNumber` | सेल रेंडरिंग क्लास; उदाहरण इसे `Integer` पर स्विच करता है (राउंड करके दिखाना) |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | सेल config; उदाहरण में 3 दशमलव स्थान और `{"font_size": 40}` का उपयोग है |
| अन्य | — | — | `Table` के समान |

#### उदाहरण: डिफ़ॉल्ट 1 स्थान / 3 स्थान / `Integer` पर स्विच

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.4)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट num_decimal_places=1 ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # "table" पैरामीटर
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config: 3 दशमलव स्थान ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # "element_to_mobject_config" पैरामीटर
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject: Integer पर स्विच करें (कोई भी संख्यात्मक तत्व स्वीकार्य है; यहाँ यह राउंड करता है) ——
        self.clear()   # स्टेज साफ़ करें: पिछले सेक्शन की तालिका और कैप्शन दोनों हटा दें
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # "element_to_mobject" पैरामीटर
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=0.8)
        win.play(Wait(0.4))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: तीन खंड।

- बाईं ओर, डिफ़ॉल्ट 1 दशमलव स्थान।
- दाईं ओर `element_to_mobject_config` को `{"num_decimal_places": 3}` में बदला गया है, और डेटा अधिक स्थान रखता है।
- नीचे वाला `element_to_mobject` को `Integer` पर `{"font_size": 40}` के साथ स्विच करता है, जिससे सेल राउंड हो जाते हैं — यह दिखाते हुए कि यह तालिका क्लास केवल यह तय करती है कि "संख्याएँ डिफ़ॉल्ट रूप से कैसे रेंडर हों"।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> नोट: `element_to_mobject_config` **पूरी तरह प्रतिस्थापन** है (डिफ़ॉल्ट के साथ मर्ज नहीं होता), इसलिए दशमलव स्थान बदलते समय `font_size` भी साथ में लिखना सबसे सुरक्षित है (उदाहरण में यही किया गया है)।

---

इन्हें भी देखें: [Table मेथड](14b-Table-Methods.md) · [मैट्रिसेज़](13-Matrices.md) · [टेक्स्ट](08-Text.md)