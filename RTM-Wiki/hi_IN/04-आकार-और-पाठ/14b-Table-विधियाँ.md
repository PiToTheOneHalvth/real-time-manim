# Table विधियाँ

[तालिकाएँ](14-तालिकाएँ.md) की चार इंस्टेंस विधियाँ: किसी सेल में हाइलाइट ब्लॉक जोड़ना, सेल निकालना, "पहले से हाइलाइटेड" बैकग्राउंड ब्लॉक प्राप्त करना, और टेबल का अपना व्यवस्थित प्रवेश एनिमेशन। प्रत्येक विधि के लिए एक उदाहरण।

> **स्थिति `pos` `(row, column)` है, 1-आधारित**: `(1, 1)` सबसे ऊपर-बाएँ सेल है — Python इंडेक्सिंग (जो 0 से शुरू होती है) के विपरीत, चारों विधियाँ यही निर्देशांक तंत्र इस्तेमाल करती हैं।

## पैरामीटर

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | सेल की स्थिति `(row, column)`, 1-आधारित; उदाहरण `(1, 2)` पर एक और `(2, 1)` पर एक जोड़ता है |
| `color` | `ManimColor` | `YELLOW` | हाइलाइट ब्लॉक का रंग; उदाहरण `YELLOW` / `BLUE` इस्तेमाल करता है |
| `**kwargs` | `Any` | — | बैकग्राउंड ब्लॉक (`BackgroundRectangle`) को दिया जाता है; उदाहरण `fill_opacity=0.4` इस्तेमाल करता है |

टेबल में **बैकग्राउंड हाइलाइट** जोड़ता है (उसी स्थान पर) और टेबल को ही लौटाता है (ताकि चेन किया जा सके); हाइलाइट ब्लॉक फिर टेबल के साथ ट्रांसफ़ॉर्म होता है।

#### उदाहरण: दो सेल, दो रंग, `fill_opacity` जोड़ना

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos (row, column) (1-आधारित) से स्थान बताता है, color हाइलाइट ब्लॉक का रंग है ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # "pos / color" पैरामीटर
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs बैकग्राउंड ब्लॉक को दिया जाता है (जैसे fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # "**kwargs" पैरामीटर
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 2: get_cell / get_highlighted_cell —— सेल निकालना =====
```

यह कोड क्या करता है: यह पहले 2×2 टेबल रखता है, फिर `add_highlighted_cell((1, 2), color=YELLOW)` ऊपर-दाएँ सेल को हाइलाइट करता है। फिर `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` नीचे-बाएँ सेल को हाइलाइट करता है और उसे अर्ध-पारदर्शी बनाता है — `**kwargs` सीधे बैकग्राउंड ब्लॉक पर लागू होता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> नोट: हाइलाइट ब्लॉक **टेबल का उप-ऑब्जेक्ट** है, इसलिए बाद में टेबल पर किया गया `scale`/`shift`/`set_row_colors` उसे साथ ले जाता है; उसी सेल पर बार-बार कॉल करने से नया बैकग्राउंड ब्लॉक जुड़ता है (पुराना बदलता नहीं)।

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | सेल की स्थिति `(row, column)`, 1-आधारित; उदाहरण `(1, 2)` इस्तेमाल करता है |
| `**kwargs` | `Any` | — | लौटाए गए `Polygon` को दिया जाता है (जैसे `color=`, `fill_opacity=`) |

सेल का **पॉलीगॉन** (`Polygon`) लौटाता है, जिसे अलग से रंगा या एनिमेट किया जा सकता है — "सिर्फ़ इस सेल का बॉर्डर/फ़िल हाइलाइट करने" के लिए अच्छा है।

#### उदाहरण: सेल निकालकर उसे अलग रंगना

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: सेल का पॉलीगॉन लें और उसकी स्टाइल अलग से बदलें ——
        cell = t.get_cell((1, 2))   # "pos" पैरामीटर
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: "पहले से हाइलाइटेड" बैकग्राउंड ब्लॉक सीधे लें ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # "pos / color" पैरामीटर
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: create —— टेबल का व्यवस्थित प्रवेश एनिमेशन ========
```

यह कोड क्या करता है: यह 2×2 टेबल बनाता है, `cell = t.get_cell((1, 2))` ऊपर-दाएँ सेल का पॉलीगॉन निकालता है, और `cell.animate.set_fill(RED, 0.45)` केवल उसी सेल को लाल रंगता है। फिर `get_highlighted_cell((2, 2), TEAL)` नीचे-दाएँ सेल का बैकग्राउंड ब्लॉक सीधे प्राप्त करता है और उसे फ़ेड-इन करता है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> नोट: `get_cell` **सेल पॉलीगॉन** (दिखाई देने वाले स्ट्रोक के साथ) लौटाता है, जो `get_highlighted_cell` के **बैकग्राउंड आयत** से अलग चीज़ है; "बैकग्राउंड रंग वाले सेल" के लिए बाद वाला आसान है (यह आपके लिए `BackgroundRectangle` के `buff`/`fill_opacity` संभाल लेता है)।

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | सेल की स्थिति `(row, column)`, 1-आधारित; उदाहरण `(2, 2)` इस्तेमाल करता है |
| `color` | `ManimColor` | `YELLOW` | बैकग्राउंड ब्लॉक का रंग; उदाहरण `TEAL` इस्तेमाल करता है |
| `**kwargs` | `Any` | — | `BackgroundRectangle` को दिया जाता है (जैसे `fill_opacity=`, `buff=`) |

**बैकग्राउंड आयत** ऑब्जेक्ट लौटाता है (यह खुद को टेबल में नहीं जोड़ता; आप इसे `FadeIn`/`add` करें), तब अच्छा है जब आप पहले इसे प्राप्त करना चाहते हों और बाद में तय करना चाहें कि कब दिखाना है।

#### उदाहरण: बैकग्राउंड ब्लॉक लेकर उसे फ़ेड-इन करना

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: सेल का पॉलीगॉन लें और उसकी स्टाइल अलग से बदलें ——
        cell = t.get_cell((1, 2))   # "pos" पैरामीटर
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: "पहले से हाइलाइटेड" बैकग्राउंड ब्लॉक सीधे लें ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # "pos / color" पैरामीटर
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें


# ===== उदाहरण 3: create —— टेबल का व्यवस्थित प्रवेश एनिमेशन ========
```

यह कोड क्या करता है: पिछली प्रविष्टि जैसे ही दृश्य का दूसरा भाग — `hl = t.get_highlighted_cell((2, 2), color=TEAL)` नीचे-दाएँ सेल का बैकग्राउंड ब्लॉक प्राप्त करता है, फिर `win.play(FadeIn(hl))` उसे प्रकट करता है। चूँकि जो लौटता है वह सामान्य mobject है, आप पहले `hl.set_opacity(0)` करके बाद में एनिमेट भी कर सकते हैं।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> नोट: यह जो ऑब्जेक्ट लौटाता है वह **स्वतः** टेबल में नहीं जोड़ा जाता — हाइलाइट को टेबल के साथ ट्रांसफ़ॉर्म कराने के लिए `t.add(hl)` करें; बस अस्थायी रूप से दिखाने के लिए सीधे `FadeIn` करें।

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | समूहों (लाइनें / लेबल / सेल) के बीच लैग अनुपात; उदाहरण का `0.15` उन्हें लगभग एक साथ प्रकट करता है |
| `line_animation` | `class` | `Create` | ग्रिड लाइनों का प्रवेश एनिमेशन; उदाहरण इसे `Write` में बदलता है |
| `label_animation` | `class` | `Write` | पंक्ति और स्तंभ लेबल का प्रवेश एनिमेशन |
| `element_animation` | `class` | `Create` | सेल सामग्री का प्रवेश एनिमेशन |
| `entry_animation` | `class` | `FadeIn` | पूरे सेल की एंट्रियों के लिए एनिमेशन |
| `**kwargs` | `Any` | — | आंतरिक `AnimationGroup` को दिया जाता है (जैसे `run_time=`) |

सीधे `win.play(...)` को देने के लिए **`AnimationGroup`** लौटाता है — यह `Create(table)` की तुलना में "पहले लाइनें, फिर लिखाई" का अधिक स्तरित एहसास देता है।

#### उदाहरण: डिफ़ॉल्ट `create()` और `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नाम के manim दृश्य को "win" नाम की RTM विंडो से बाइंड करें
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=0.9)   # शीर्षक लिखें

        # —— डिफ़ॉल्ट create(): लाइनें Create, लेबल Write, एलिमेंट Create, एंट्रियाँ FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation बदले जा सकते हैं ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # "lag_ratio / line_animation" पैरामीटर
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पहली टेबल बस `win.play(t1.create())` है, जो डिफ़ॉल्ट "लाइनें → लेबल → सेल" क्रम दिखाती है। दूसरी टेबल `t2.create(lag_ratio=0.15, line_animation=Write)` पर जाती है — `lag_ratio` कम होने से समूह लगभग एक ही समय शुरू होते हैं, और लाइनों को `Write` का लिखा हुआ एहसास मिलता है; दोनों के बीच का अंतर बहुत स्पष्ट है।

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> नोट: `create()` **एनिमेशन समूह** लौटाता है, टेबल स्वयं नहीं — टेबल ऑब्जेक्ट पहले बनाया जाना ही चाहिए (`win.play` से पहले टेबल को दृश्य में `add` न करें, वरना वह दो बार दिखेगा)।

---

इन्हें भी देखें: [तालिकाएँ](14-तालिकाएँ.md) · [मैट्रिक्स](13-मैट्रिक्स.md) · [Text](08-टेक्स्ट.md)
