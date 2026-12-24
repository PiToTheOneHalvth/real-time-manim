# सामग्री प्रदर्शित करना: add / remove और z-order

ऑब्जेक्ट्स को स्क्रीन पर रखें, हटाएँ, और उनका occlusion क्रम समायोजित करें। RTM हर फ़्रेम को `scene.mobjects` के क्रम के अनुसार बनाता है, इसलिए add क्रम ही draw क्रम है: पहले जोड़े गए नीचे रहते हैं, बाद वाले उन्हें ढक देते हैं। foreground सूची (`foreground_mobjects`) सदैव सबसे ऊपर बनाई जाती है।

## पैरामीटर

### `Scene.add`

```python
def add(self, *mobjects: Mobject | OpenGLMobject) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | स्क्रीन पर रखने के लिए ऑब्जेक्ट्स; आप एक साथ कई पास कर सकते हैं। **accepts** किसी भी `Mobject` को; add क्रम में पृष्ठभूमि से अग्रभाग की ओर बनाया जाता है (पहले वाले नीचे), और chaining के लिए `Scene` स्वयं लौटाता है। कोई ऑब्जेक्ट जो पहले से दृश्य में है और फिर से `add` किया जाता है, उसे सबसे ऊपर ले जाया जाता है |

#### उदाहरण: `Scene.add`

तीन आकार एक-एक करके जोड़े गए हैं, ताकि एक नज़र में स्पष्ट हो कि कौन किसे ढकता है; किसी animation द्वारा नया जोड़ा गया ऑब्जेक्ट (छोटा हरा वर्ग) सीधे सबसे ऊपर चला जाता है।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        back = Square(color=BLUE, side_length=2.5)   #पहली जोड़ी गई वर्ग
        mid = Circle(color=RED, radius=1.6)   #दूसरी जोड़ी गई वृत्त
        top = Triangle(color=YELLOW).scale(1.3).shift(RIGHT * 2.2)   #तीसरा जोड़ा गया त्रिभुज
        self.add(back)   #पहले जोड़े गए नीचे बनाए जाते हैं
        self.add(mid, top)   #बाद वाले उन्हें ढक देते हैं; आप एक साथ कई पास कर सकते हैं
        self.add(Text("add order = paint order", font_size=36, color=WHITE).to_edge(UP))   #सबसे अंत में जोड़ा गया टेक्स्ट सबसे ऊपर है
        win.play(Wait(1.0))   #कौन किसे ढकता है यह देखने के लिए 1.0s रुकें
        win.play(FadeIn(Square(color=GREEN, side_length=1.2)), run_time=1.0)   #animation द्वारा नया जोड़ा गया ऑब्जेक्ट सीधे सबसे ऊपर चला जाता है
        win.play(Wait(1.6))   #एक और 1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले एक नीला वर्ग जोड़ता है, फिर एक लाल वृत्त, फिर एक पीला त्रिभुज, और अंत में एक शीर्षक पंक्ति जोड़ता है। चूँकि drawing add क्रम में नीचे से ऊपर होती है, वृत्त वर्ग को ढकता है, त्रिभुज वृत्त को ढकता है, और शीर्षक सभी आकारों को ढक देता है।

फिर `FadeIn` एक छोटा हरा वर्ग चलाकर लाता है; यह "animation द्वारा नया जोड़ा गया ऑब्जेक्ट" गिना जाता है और इसी तरह सीधे सबसे ऊपर चला जाता है। पूरी प्रक्रिया में z-order का कोई कॉल नहीं है — सब कुछ `add` क्रम पर निर्भर है।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-add.mp4" controls width="560"></video>

> नोट: किसी animation के माध्यम से ऑब्जेक्ट जोड़ना भी इसी नियम का पालन करता है: यदि `win.play(FadeIn(x))` में `x` दृश्य में नहीं है तो उसे पंजीकृत करके सूची के अंत (सबसे ऊपर) में जोड़ दिया जाता है; दृश्य में पहले से मौजूद ऑब्जेक्ट (किसी `Group` का child भी हो) को पुनः क्रमबद्ध नहीं किया जाता, वह उसी स्थान पर रहता है।

### `Scene.remove`

```python
def remove(self, *mobjects: Mobject) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | स्क्रीन से हटाने के लिए ऑब्जेक्ट्स; आप एक साथ कई पास कर सकते हैं; `Scene` स्वयं लौटाता है। यह child ऑब्जेक्ट्स को भी संभालता है: किसी `Group` से एक child हटाने पर समूह "विघटित" हो जाता है और शेष सदस्य शीर्ष-स्तरीय ऑब्जेक्ट के रूप में बने रहते हैं |

#### उदाहरण: `Scene.remove`

वृत्त वर्ग को ढकता है; वृत्त को `remove` करें तो नीचे का वर्ग दिखाई देने लगता है।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        back = Square(color=BLUE, side_length=2.5)   #ढका हुआ वर्ग
        front = Circle(color=RED, radius=1.6)   #ऊपर का वृत्त
        self.add(back, front)   #वृत्त को वर्ग के ऊपर रखकर स्क्रीन पर लाएँ
        win.play(Wait(1.0))   #पहले स्पष्ट देखें कि "वृत्त वर्ग को ढकता है"
        self.remove(front)   #वृत्त को स्क्रीन से हटाएँ, नीचे का वर्ग दिखाई देने लगेगा
        win.play(Wait(1.6))   #प्रभाव देखने के लिए एक और 1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले वर्ग और वृत्त को दृश्य में रखता है (वृत्त बाद में जोड़ा गया, वर्ग को ढकता हुआ) और 1.0 सेकंड प्रतीक्षा करता है ताकि आप occlusion देख सकें; फिर `remove` वृत्त को स्क्रीन से हटा देता है — ढका हुआ नीला वर्ग तुरंत पूरी तरह दिखाई देने लगता है — और 1.6 सेकंड और प्रतीक्षा करके समाप्त होता है।

`remove` तुरंत प्रभावी होता है और इसे किसी animation की आवश्यकता नहीं होती।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-remove.mp4" controls width="560"></video>

> नोट: `remove` को दिया गया ऑब्जेक्ट दृश्य में होना चाहिए (यदि नहीं है तो कुछ नहीं होता)। RTM आंतरिक रूप से उसी entry से गुज़रता है: `Uncreate`, `FadeOut` जैसी "गायब होने वाली" animations wrap-up के समय `scene.remove` को कॉल करके ऑब्जेक्ट हटा देती हैं।

### `Scene.clear`

```python
def clear(self) -> Self:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| (कोई पैरामीटर नहीं) | — | — | एक-की-से-ऑफ़-स्क्रीन: `mobjects` और `foreground_mobjects` दोनों सूचियों को खाली कर देता है। `Scene` स्वयं लौटाता है। अक्सर "पेज-पलटने" जैसे दृश्य परिवर्तनों के लिए उपयोग किया जाता है |

#### उदाहरण: `Scene.clear`

स्क्रीन साफ़ करने के बाद एक नया शीर्षक लगाया जाता है, जैसे पन्ना पलटना।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.add(Square(color=BLUE, side_length=2).shift(LEFT * 2))   #एक वर्ग लगाएँ
        self.add(Circle(color=RED, radius=1.2).shift(RIGHT * 2))   #एक वृत्त लगाएँ
        self.add(Text("before clear", font_size=40, color=YELLOW).to_edge(UP))   #एक शीर्षक जोड़ें
        win.play(Wait(1.0))   #पहले देखें स्क्रीन पर क्या है
        self.clear()   #एक-की-से-साफ़: mobjects और foreground_mobjects दोनों स्क्रीन से हट जाते हैं
        self.add(Text("after clear", font_size=40, color=GREEN).to_edge(UP))   #नया शीर्षक लगाएँ
        win.play(Wait(1.6))   #स्क्रीन पर केवल नया शीर्षक बचा है
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले एक वर्ग, एक वृत्त और एक पीला शीर्षक लगाता है और सामग्री देखने के लिए 1.0 सेकंड प्रतीक्षा करता है; फिर `clear()` सब कुछ एक साथ स्क्रीन से हटा देता है (foreground सूची भी खाली कर देता है), एक नया हरा शीर्षक लगाता है और 1.6 सेकंड प्रतीक्षा करता है — स्क्रीन "तीन ऑब्जेक्ट्स" से "एक शीर्षक" हो जाती है, यह एक पेज टर्न है।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-clear.mp4" controls width="560"></video>

> नोट: `clear()` केवल ऑब्जेक्ट्स को दृश्य से हटाता है, ऑब्जेक्ट्स को नष्ट नहीं करता; उन्हें फिर से उपयोग करने के लिए बस एक बार और `add` करें। यह `foreground_mobjects` को भी साफ़ कर देता है, इसलिए साफ़ करने के बाद foreground को फिर से पंजीकृत करना होगा।

### z-order समायोजन: `bring_to_front` / `bring_to_back` / `add_foreground_mobject(s)` / `remove_foreground_mobject(s)`

```python
def bring_to_front(self, *mobjects: Mobject) -> Scene:
def bring_to_back(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobjects(self, *mobjects: Mobject) -> Scene:
def add_foreground_mobject(self, mobject: Mobject) -> Scene:
def remove_foreground_mobjects(self, *to_remove: Mobject) -> Scene:
def remove_foreground_mobject(self, mobject: Mobject) -> Scene:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*mobjects` / `mobject` | `Mobject` | — | वे ऑब्जेक्ट्स जिनका z-order समायोजित करना है। `bring_to_front` उन्हें फिर से `add` करके सबसे ऊपर ले जाता है; `bring_to_back` उन्हें सबसे नीचे ले जाता है; दोनों `Scene` स्वयं लौटाते हैं |
| `*to_remove` / `mobject` | `Mobject` | — | foreground के रूप में पंजीकृत/अपंजीकृत करने वाले ऑब्जेक्ट्स। Foreground ऑब्जेक्ट्स सदैव सबसे ऊपर बनाए जाते हैं (भले ही बाद में अन्य ऑब्जेक्ट्स जोड़े जाएँ या animation ऑब्जेक्ट्स आए-जाएँ); शीर्षकों, legends, magnifier-frame borders के लिए अच्छा है |

#### उदाहरण: z-order समायोजन

एक वर्ग परत बदलता है और एक बड़ा वृत्त शीर्षक के नीचे डेमो लेबल `front` के ऊपर से गुज़रता है: पहले `bring_to_front` / `bring_to_back` से देखें कि "कौन ऊपर है" कैसे बदलता है, फिर देखें कि लेबल, foreground के रूप में पंजीकृत होने पर, बड़े वृत्त को कैसे ढकता है और अपंजीकृत होने पर फिर से उससे कैसे ढक जाता है; पृष्ठ शीर्षक `z-order` ऊपर ही रहता है और वृत्त कभी उसे नहीं ढकता।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ZorderDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        self.play = win.play   #on-top नियम win.play के अंदर ऑब्जेक्ट्स को पुनः क्रमबद्ध करता है, इसलिए पहले इसे वायर करें
        blue = Square(color=BLUE, side_length=2.2).shift(LEFT * 0.6 + DOWN * 0.25)   #the blue square added first (moved down to leave room above)
        red = Square(color=RED, side_length=2.2).shift(RIGHT * 0.6 + DOWN * 0.25)   #the red square added later, covering the blue
        title = Text("z-order", font_size=40, color=YELLOW).to_edge(UP)   #page title stays at the top, never covered by the circle
        self.add(blue, red)   #लाल ऊपर, नीला नीचे
        win.play(Wait(1.0))
        self.bring_to_front(blue)   #नीले वर्ग को सबसे ऊपर ले जाएँ
        win.play(Wait(1.0))
        self.bring_to_back(blue)   #नीले वर्ग को वापस सबसे नीचे धकेलें
        win.play(Wait(1.0))
        self.add(title)   #the title stays fixed at the top, separate from the demo area below
        tag = Text("front", font_size=28, color=YELLOW).move_to(UP * 1.95)   #demo label swept by the circle (below the title)
        self.add(tag)   #put the tag on screen as an ordinary object first
        sweep = Circle(color=GREEN, radius=0.95, fill_opacity=1).shift(LEFT * 8.5 + UP * 1.95)   #solid green circle: sweeps below the title and never covers it
        self.add(sweep)   #the circle added later, covering the tag
        win.play(sweep.animate.shift(RIGHT * 8.5), run_time=1.5)   #the circle sweeps across and covers the tag
        self.add_foreground_mobject(tag)   #register the tag as foreground: it floats straight to the top
        win.play(Wait(1.0))   #hold 1.0s: the tag covers the circle
        self.remove_foreground_mobject(tag)   #unregister the foreground; but the tag was already moved to the end of the list by add, so it is still on top
        self.bring_to_back(tag)   #to get back down you still have to push it back yourself
        win.play(Wait(1.6))   #hold 1.6s: the tag is covered by the circle again
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: दो अतिव्यापी वर्ग; `bring_to_front(blue)` नीले वर्ग को लाल को ढकने देता है, और `bring_to_back(blue)` उसे फिर से लाल के नीचे धकेल देता है — ओवरलैप का स्वामित्व तदनुसार बदल जाता है।

अगला, एक ठोस हरा वृत्त शीर्षक के नीचे (उसे छुए बिना) बाएँ से दाएँ गुज़रता है और छोटे लेबल `front` को ढक देता है; उस समय `add_foreground_mobject(tag)` लेबल को foreground के रूप में पंजीकृत करता है और वह तुरंत हरे वृत्त के ऊपर तैर जाता है। अंत में `remove_foreground_mobject(tag)` foreground अपंजीकृत करता है और `bring_to_back(tag)` उसे वापस नीचे धकेल देता है, इसलिए लेबल फिर से हरे वृत्त से ढक जाता है। ऊपर का `z-order` शीर्षक पूरे समय स्पष्ट दिखता रहता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-zorder.mp4" controls width="560"></video>

> नोट: दो सावधानियाँ।
>
> ① `add_foreground_mobject` आंतरिक रूप से ऑब्जेक्ट को फिर से `add` करता है (`Scene.add` का foreground नियम उसे साथ-साथ सूची के अंत में ले जाता है), इसलिए यह अक्सर "संयोगवश" सबसे ऊपर चला जाता है; `remove_foreground_mobject` **केवल foreground सूची से हटाता है**, ऑब्जेक्ट सूची के अंत में रहता है और अब भी सबसे ऊपर बनाया जाता है — वास्तव में इसे नीचे लाने के लिए आपको स्वयं `bring_to_back` करना होगा (उदाहरण का अंतिम भाग ठीक इसी चरण को प्रदर्शित करता है)।
>
> ② प्रत्येक `win.play` foreground सूची के अनुसार foreground ऑब्जेक्ट्स को वापस सबसे ऊपर ले आता है, इसलिए foreground ऑब्जेक्ट बाद में जोड़े गए animation ऑब्जेक्ट्स से नहीं ढकेगा (उदाहरण इसे `front` लेबल से दिखाता है; ऊपर का `z-order` शीर्षक वृत्त की पहुँच से बाहर रहता है और पढ़ने योग्य बना रहता है)।

### `Scene.replace` / दृश्य query उपयोगिताएँ

```python
def replace(self, old_mobject: Mobject, new_mobject: Mobject) -> None:
def get_attrs(self, *keys: str) -> list[Any]:
def get_top_level_mobjects(self) -> list[Mobject]:
def get_mobject_family_members(self) -> list[Mobject]:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `old_mobject` | `Mobject` | — | बदला जाने वाला ऑब्जेक्ट; यह पहले से दृश्य में होना चाहिए, अन्यथा `ValueError` उठाया जाता है। यदि यह किसी `Group` का child है, तो इसे समूह के भीतर उसी स्थान पर बदला जाता है |
| `new_mobject` | `Mobject` | — | वह नया ऑब्जेक्ट जो इसका स्थान लेता है; यह पहले से दृश्य में नहीं होना चाहिए। कोई लौटाया गया मान नहीं; draw क्रम वही रहता है और केवल यही एक स्लॉट बदला जाता है |

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*keys` | `str` | — | attribute नाम (केवल `get_attrs`)। तीनों query फ़ंक्शन क्रमशः attribute मानों की सूची, शीर्ष-स्तरीय ऑब्जेक्ट्स की सूची, और सभी ऑब्जेक्ट्स तथा उनके children की सपाट सूची लौटाते हैं |

#### उदाहरण: `Scene.replace`

त्रिभुज को उसी स्थान पर वर्ग से बदल दिया जाता है जबकि उसके पास का लाल बिंदु जस का तस रहता है — वही draw क्रम, एक स्लॉट बदला गया।

```python
from real_time_manim import (
    Scene,
    Square, Circle, Triangle, Dot, Text,
    BLUE, RED, GREEN, YELLOW, ORANGE, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ReplaceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #"self" नामक manim दृश्य को "win" नामक RTM विंडो से बाइंड करें
        tri = Triangle(color=GREEN).scale(1.3).shift(LEFT * 2.5)   #बदला जाने वाला त्रिभुज
        dot = Dot(color=RED, radius=0.35).shift(RIGHT * 2.5)   #पास का लाल बिंदु, नियंत्रण के रूप में
        self.add(tri, dot)   #दोनों ऑब्जेक्ट्स स्क्रीन पर रखें
        print("before replace: top-level = %d" % len(self.get_top_level_mobjects()))   #query उपयोगिता get_top_level_mobjects
        win.play(Wait(1.0))
        self.replace(tri, Square(color=ORANGE, side_length=1.8).shift(LEFT * 2.5))   #त्रिभुज को उसी स्थान पर वर्ग से बदलें
        print("after replace: top-level = %d" % len(self.get_top_level_mobjects()))   #गणना अपरिवर्तित; यह केवल उसी स्थान पर बदला गया है
        win.play(Wait(1.6))
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: यह बाईं ओर एक हरा त्रिभुज और नियंत्रण के रूप में दाईं ओर एक लाल बिंदु रखता है, और पहले `get_top_level_mobjects()` से शीर्ष-स्तरीय ऑब्जेक्ट्स की गणना करता है (2)। 0.5 सेकंड प्रतीक्षा के बाद यह `replace` से त्रिभुज को उसी स्थान पर एक नारंगी वर्ग से बदल देता है और फिर गणना करता है — अब भी 2, जो दर्शाता है कि यह केवल प्रतिस्थापन है, कोई add/remove नहीं, और पास का लाल बिंदु पूरी तरह अप्रभावित है।

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/02-Displaying-Content-replace.mp4" controls width="560"></video>

> नोट: `replace` के बाद पुराने ऑब्जेक्ट को दोबारा संदर्भित न करना याद रखें (वह अब दृश्य में नहीं है)।
>
> गणना करते समय ध्यान दें: manim के `Wait` जैसे `self.wait(...)` से गुज़रने वाली प्रतीक्षाएँ `scene.mobjects` में एक खाली `Mobject` छोड़ देती हैं (upstream व्यवहार), जिससे `len(self.mobjects)` 1 अधिक हो जाता है; `win.play(Wait(...))` ऐसा नहीं करता (विवरण के लिए [Play and wait](03-play-और-wait-play-wait-परिवार.md) देखें)।

---

इन्हें भी देखें: [दृश्य की मूल बातें](01-दृश्य-की-मूल-बातें.md) · [Play and wait](03-play-और-wait-play-wait-परिवार.md) · [क्विकस्टार्ट](../../00-शुरुआत/02-क्विकस्टार्ट.md) · [animate syntax](../../02-Mobject/07-animate-सिंटैक्स.md)
