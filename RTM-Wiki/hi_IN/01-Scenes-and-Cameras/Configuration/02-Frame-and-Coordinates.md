# फ़्रेम और निर्देशांक

चित्र का **तार्किक निर्देशांक तंत्र**: डिफ़ॉल्ट रूप से यह 8.0 ऊँचा और 14.222... चौड़ा (= 8×16/9) होता है, जिसका केंद्र मूल बिंदु पर होता है — `to_edge(UP)` और `[7.11, 0, 0]` जैसे निर्देशांक सभी इसी बॉक्स के भीतर गणना किए जाते हैं।

RTM में कुंजियों का यह समूह **लेआउट संदर्भ मान** के रूप में काम करता है: इन्हें पढ़ना ठीक है (लेआउट फ़ंक्शन सामान्य रूप से काम करते हैं, और दोनों इंजनों के चित्र मेल खाते हैं), लेकिन **इन्हें लिखना नियंत्रित नहीं है** — RTM की इमेजिंग के ManimCE के समान होने की गारंटी नहीं है (पहले वाला "वक्र सीधी रेखाओं के साथ स्केल नहीं होते" बग 2026-10-16 को ठीक किया गया था, लेकिन दोनों इंजन अभी भी इन्हें अलग-अलग समय पर पढ़ते हैं, नीचे दिए गए उदाहरण देखें)।

यदि आप कैमरा को स्थानांतरित करना चाहते हैं, तो `MovingCameraScene` के `self.camera.frame` का उपयोग करें (देखें [विशेष दृश्य / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md))।

## पैरामीटर

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (तार्किक फ़्रेम आकार)

```python
config.frame_width: float = 14.222222   # तार्किक चित्र चौड़ाई; frame_x_radius = इसका आधा
config.frame_height: float = 8.0        # तार्किक चित्र ऊँचाई; frame_y_radius = इसका आधा
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | तार्किक चित्र ऊँचाई (manim इकाइयाँ)। पढ़ने योग्य: `to_edge` / `next_to` के मार्जिन इसी से गणना किए जाते हैं। **लिखने के लिए अनुशंसित नहीं**: CE इसे कैमरा बनाए जाते समय पढ़ता है, RTM इसे केवल इमेजिंग रूपांतरण के दौरान पढ़ता है, इसलिए दोनों इंजनों के चित्र मेल खाने की गारंटी नहीं है (नीचे दिया गया उदाहरण देखें; वक्र/सीधी रेखाएँ असंगत रूप से स्केल होने वाला बग 2026-10-16 को ठीक किया गया था) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | तार्किक चित्र चौड़ाई। पढ़ने योग्य; **लिखने के लिए अनुशंसित नहीं**, ऊपर के समान |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`। इसे लिखने से `frame_height` भी बदल जाता है, ऊपर के समान ही समस्या |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`। इसे लिखने से `frame_width` भी बदल जाता है, ऊपर के समान ही समस्या |

#### उदाहरण: डिफ़ॉल्ट फ़्रेम

चित्र के चारों कोनों पर लाल बिंदु रखें और बीच में एक वर्ग तथा एक वृत्त रखें: लाल बिंदु फ़्रेम के चारों कोनों से ठीक सटे होते हैं, वर्ग वर्गाकार और वृत्त गोलाकार होता है — दृश्यमान क्षेत्र 14.222×8.0 का 16:9 बॉक्स है, और निर्देशांक रूपांतरण एकसमान तथा विकृतिरहित है।

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        edge_x = 14.222222 / 2   # चित्र के दाएँ किनारे का x: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # चित्र के ऊपरी किनारे का y: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # स्क्रीन पर फ़्रेम आकार लेबल करें
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # प्रत्येक कोने पर एक लाल बिंदु: फ़्रेम के चारों कोने
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # वर्ग: फ़्रेम के विकृतिरहित होने का प्रमाण
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # वृत्त: ऊपर के समान
        self.add(label)   # लेबल को दृश्य में रखें
        win.play(FadeIn(corners), run_time=0.6)   # चारों कोनों के लाल बिंदुओं को फ़ेड इन करें
        win.play(Create(sq), Create(circ), run_time=0.8)   # वर्ग और वृत्त बनाएँ
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह पहले `frame_width/2 ≈ 7.111` और `frame_height/2 = 4.0` से दृश्यमान क्षेत्र के चारों कोनों की गणना करता है और प्रत्येक पर एक लाल बिंदु रखता है; फिर बीच में एक वर्ग और एक वृत्त बनाता है।

यदि फ़्रेम का पक्षानुपात गलत होता, तो वृत्त खिंचकर दीर्घवृत्त और वर्ग खिंचकर आयत बन जाता; वीडियो में दोनों मानक आकार के हैं और लाल बिंदु ठीक चारों कोनों पर सटे हैं, जो दर्शाता है कि दृश्यमान क्षेत्र 14.222×8.0 का 16:9 बॉक्स है। शीर्ष पर टेक्स्ट वर्तमान फ़्रेम आकार प्रिंट करता है।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> नोट: सीधे कोड में लिखे गए `edge_x = 14.222222 / 2` जैसे स्थिरांक सबसे विश्वसनीय हैं (वे manim के `config` डिफ़ॉल्ट से मेल खाते हैं); आप सीधे `config.frame_x_radius` भी पढ़ सकते हैं, जो डिफ़ॉल्ट के अंतर्गत वही परिणाम देता है।
>
> लाल बिंदु 0.25 से अंदर खींचे गए हैं, इसलिए वे बिना स्क्रीन से बाहर गए सीमा को दर्शा देते हैं — बहुत पास हों तो स्क्रीन किनारा आधा बिंदु काट देता है।

#### उदाहरण: फ़्रेम को फिर से लिखना (दोनों इंजन अलग-अलग व्यवहार करते हैं)

वही कोड `__init__` में `config.frame_x_radius` / `frame_y_radius` को आधा करता है (फ़्रेम 7.11×4.0) और फिर वही ऑब्जेक्ट रखता है।

- **ManimCE में दृश्य क्षेत्र वास्तव में आधा हो जाता है** (कैमरा निर्माण के समय config पढ़ता है, और चित्र पूरी स्क्रीन भरने के लिए बड़ा हो जाता है)।
- **RTM में सीधी रेखाएँ और वक्र समान गुणक से स्केल होते हैं** (वक्र-रूपांतरण बग 2026-10-16 को ठीक किया गया था; RTM इमेजिंग रूपांतरण के दौरान वही `config` कुंजी पढ़ता है)।

दोनों पक्ष अंततः सुसंगत हो जाते हैं; यह उदाहरण वीडियो 2026-10-17 को पुनः रेंडर किया गया था (`mean|diff|` 0.417, `frames>4.0: 0`)।

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # पहले दोनों डिफ़ॉल्ट त्रिज्याएँ याद रखें
        config.frame_x_radius = 3.555   # "frame_x_radius" फिर से लिखें: चित्र चौड़ाई 7.11 हो जाती है
        config.frame_y_radius = 2.0     # "frame_y_radius" फिर से लिखें: चित्र ऊँचाई 4.0 हो जाती है
        super().__init__(**kwargs)   # कैमरा यहाँ बनाया जाता है, CE बदला हुआ फ़्रेम पढ़ता है

    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # स्क्रीन पर फिर से लिखी गई त्रिज्याएँ लेबल करें
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # फिर से लिखे गए फ़्रेम के लिए रखे गए कोने के लाल बिंदु
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # वर्ग: पिछले उदाहरण के समान
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # वृत्त: पिछले उदाहरण के समान
        self.add(label)   # लेबल को दृश्य में रखें
        win.play(FadeIn(corners), run_time=0.6)   # चारों कोनों के लाल बिंदुओं को फ़ेड इन करें
        win.play(Create(sq), Create(circ), run_time=0.8)   # वर्ग और वृत्त बनाएँ
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
        config.frame_x_radius, config.frame_y_radius = self._saved   # डिफ़ॉल्ट बहाल करें ताकि बाद के उदाहरण प्रभावित न हों
```

यह कोड क्या करता है: यह पिछले उदाहरण के समान ही ऑब्जेक्ट रखता है, बस दृश्य बनाने से पहले `__init__` में दोनों फ़्रेम त्रिज्याएँ 3.555 / 2.0 में बदल देता है (अर्थात् फ़्रेम 7.11×4.0) और अंत में उन्हें बहाल कर देता है।

परिवर्तन पूरी तरह इमेजिंग में है: ManimCE नया फ़्रेम पढ़ता है, दृश्य क्षेत्र आधा हो जाता है, और वही ऑब्जेक्ट पूरी स्क्रीन भर देते हैं; RTM इमेजिंग रूपांतरण के दौरान वही `config.frame_height` पढ़ता है, सीधी रेखाएँ और वक्र समान गुणक से स्केल होते हैं, और अंतिम चित्र ManimCE से मेल खाता है (वक्र/सीधी-रेखा रूपांतरण की असंगति 2026-10-16 को ठीक की गई थी, क्लिप 2026-10-17 को पुनः रेंडर की गई थी)।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> नोट:
>
> - **`config` की फ़्रेम कुंजियाँ बदलकर फ़्रेम समायोजित न करें** — CE और RTM की अपनी-अपनी समझ है (CE इन्हें कैमरा बनाए जाते समय पढ़ता है, RTM इमेजिंग रूपांतरण के दौरान), और चित्रों के मेल खाने की गारंटी नहीं है।
> - वांछित दृश्य क्षेत्र के लिए `MovingCameraScene` के `self.camera.frame.animate.set(width=...)` का उपयोग करें ([विशेष दृश्य / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md)); वह मार्ग दोनों इंजनों में सुसंगत है।
> - `config` वैश्विक है: उदाहरण के बाद इसे बहाल करना याद रखें, अन्यथा बाद के प्रत्येक दृश्य का लेआउट भी सिकुड़ जाएगा।

### `top` / `bottom` / `left_side` / `right_side` (किनारे के मध्यबिंदु), `aspect_ratio` / `frame_size` (केवल-पढ़ने योग्य)

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | केवल-पढ़ने योग्य: ऊपरी/निचले किनारे के मध्यबिंदु के निर्देशांक; लेबल रखते समय बस `move_to(config.top)` करें |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | केवल-पढ़ने योग्य: बाएँ/दाएँ किनारे के मध्यबिंदु के निर्देशांक, ऊपर के समान |
| `aspect_ratio` | `float` | `1.777...` | केवल-पढ़ने योग्य: पिक्सेल पक्षानुपात = 16/9। लिखा नहीं जा सकता: RTM का आउटपुट 1920×1080 पर लॉक है, फ़्रेम सदैव 16:9 होता है |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | केवल-पढ़ने योग्य: `(pixel_width, pixel_height)`, ऊपर के समान |

#### उदाहरण: किनारे के मध्यबिंदु

`top` / `bottom` / `left_side` / `right_side` की स्थितियों पर चार लाल बिंदु रखे जाते हैं और उन्हें उनके नामों से लेबल किया जाता है, और एक सफ़ेद कर्सर उनके चारों ओर एक लूप में घूमता है — ये चार निर्देशांक लेआउट करते समय सबसे उपयोगी एंकर हैं।

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        edge_x = 14.222222 / 2   # चित्र के दाएँ किनारे का x: "right_side" का x निर्देशांक
        edge_y = 8.0 / 2   # चित्र के ऊपरी किनारे का y: "top" का y निर्देशांक
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: ऊपरी किनारे का मध्यबिंदु
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: दाएँ किनारे का मध्यबिंदु
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: निचले किनारे का मध्यबिंदु
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: बाएँ किनारे का मध्यबिंदु
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # कर्सर: "left_side" से शुरू होता है
        self.add(pts, names, walker)   # चारों किनारे के बिंदु, चारों नाम और कर्सर को दृश्य में रखें
        win.play(FadeIn(pts), FadeIn(names), run_time=0.6)   # चारों किनारे के बिंदु और नाम फ़ेड इन करें
        win.play(walker.animate.move_to(pts[0]), run_time=0.5)   # कर्सर "top" तक चलता है
        win.play(walker.animate.move_to(pts[1]), run_time=0.5)   # कर्सर "right_side" तक चलता है
        win.play(walker.animate.move_to(pts[2]), run_time=0.5)   # कर्सर "bottom" तक चलता है
        win.play(Wait(0.5))   # 0.5s प्रतीक्षा करें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह चारों लाल बिंदुओं को क्रमशः ऊपर, दाएँ, नीचे और बाएँ किनारों के मध्यबिंदुओं पर रखता है (निर्देशांक `±frame_x_radius`, `±frame_y_radius` हैं), उनके पास उनके नामों के साथ लेबल लगाता है, फिर एक सफ़ेद कर्सर को `left_side` से शुरू करके क्रमशः `top`, `right_side`, `bottom` तक चलाता है।

वीडियो में आप स्पष्ट रूप से देख सकते हैं कि ये चारों एंकर चित्र के चारों किनारों के ठीक केंद्रों को छूते हैं — लेआउट लिखते समय इनका उपयोग किसी किनारे से सटने के लिए करें, या बस `move_to(config.top)` करें।

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> नोट:
>
> - `top` / `bottom` / `left_side` / `right_side` गणना किए गए केवल-पढ़ने योग्य गुण हैं; इन्हें असाइन करने का प्रयास न करें। किसी चीज़ को किनारे पर रखने के लिए, या तो `move_to(config.top)` या `to_edge(UP, buff=...)` काम करता है।
> - `aspect_ratio` / `frame_size` भी केवल-पढ़ने योग्य हैं — "फ़्रेम बदलना" संभव नहीं है; RTM का पिक्सेल आउटपुट सदैव 1920×1080 होता है (बाध्य सुधार के प्रदर्शन के लिए [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) में `MLWindow` उदाहरण देखें)।

तीनों उदाहरणों में, `frame_layout` और `edge_points` पिक्सेल-दर-पिक्सेल समान हैं (114 फ़्रेम / 1.90s, 156 फ़्रेम / 2.60s); `frame_override` में समान फ़्रेम संख्या (114 फ़्रेम) है, और दोनों पक्ष अंततः सुसंगत हो जाते हैं (वक्र/सीधी-रेखा रूपांतरण की असंगति बग 2026-10-16 को ठीक किया गया था, क्लिप 2026-10-17 को पुनः रेंडर की गई थी); तुलना के लिए `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md` देखें।

---

इन्हें भी देखें: [01-Quality-and-Output](01-Quality-and-Output.md) | [03-Paths-and-Windows](03-Paths-and-Windows.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)