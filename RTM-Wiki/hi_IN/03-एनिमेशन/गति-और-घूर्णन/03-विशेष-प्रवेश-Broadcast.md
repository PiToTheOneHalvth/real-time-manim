# विशेष प्रवेश: Broadcast

मैनुअल का "7.4 Special entrances" अनुभाग यहाँ केवल एक क्लास, `Broadcast` को कवर करता है: यह किसी केंद्र-बिंदु से छल्ले-दर-छल्ले फैलती प्रतियाँ उत्सर्जित करता है, जिससे रडार/सोनार जैसा तरंग प्रभाव बनता है।

रेंडर-सत्यापित — `Broadcast` RTM की अपनी एनीमेशन एक्सपोर्ट सूची में नहीं है; उदाहरण manim के अपने `Broadcast` का उपयोग RTM टाइमलाइन के माध्यम से रेंडर करते हैं, जिसे RTM का `_spec.Broadcast` पैच काम करने योग्य बनाता है। दोनों पैरामीटर सेटों का अपना अलग क्लिप है।

## पैरामीटर

### Broadcast

```python
Broadcast(mobject, focal_point=ORIGIN, n_mobs=5, initial_opacity=1, final_opacity=0,
          initial_width=0.0, remover=True, lag_ratio=0.2, run_time=3, **kwargs)
```

`animation/specialized.py` से `Broadcast(LaggedStart) ← AnimationGroup` को इनहेरिट करता है। `focal_point` से यह **आकृति की `n_mobs` प्रतियाँ छल्ले-दर-छल्ले फैलाते हुए उत्सर्जित करता है**: प्रत्येक प्रति `initial_width` से अपने मूल आकार तक `Restore` करती है, जबकि उसकी अपारदर्शिता `initial_opacity` से `final_opacity` तक जाती है।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | वह आकृति जिसे ब्रॉडकास्ट किया जा रहा है (आंतरिक रूप से `n_mobs` बार कॉपी की जाती है, मूल अप्रभावित रहती है)। **स्वीकार करता है** `Circle`, `Dot` जैसे किसी भी सदिश ऑब्जेक्ट को |
| `focal_point` | `Sequence[float]` | `ORIGIN` | उत्सर्जन केंद्र। **स्वीकार करता है** एक निर्देशांक बिंदु — कीवर्ड और पोज़िशनल दोनों मान सख्ती से प्रभावी होते हैं (2026-10-16 को ठीक किया गया: स्पष्ट `focal_point=ORIGIN` मैनुअल के अर्थ-व्यवहार देता है, और पोज़िशनल रूप `Broadcast(mob, ORIGIN, 3)` अब `TypeError` नहीं उठाता)। जब इसे पास नहीं किया जाता, तो RTM पैच अब भी mobject का केंद्र लेता है (एक पूर्व-विद्यमान अंतर; डिफ़ॉल्ट को यथावत छोड़ा गया है ताकि मौजूदा रेंडर अपरिवर्तित रहें; दोनों उदाहरण इसे स्पष्ट रूप से पास करते हैं) |
| `n_mobs` | `int` | `5` | प्रतियों की संख्या |
| `initial_opacity` | `float` | `1` | प्रारंभिक अपारदर्शिता (0–1) |
| `final_opacity` | `float` | `0` | अंतिम अपारदर्शिता (0–1) |
| `initial_width` | `float` | `0.0` | प्रारंभिक चौड़ाई (`0` किसी बिंदु से शुरू होता है, `0.2` एक छोटे वृत्त से शुरू होता है) |
| `remover` | `bool` | `True` | पूरा होने पर प्रतियों को हटा दें |
| `lag_ratio` | `float` | `0.2` | छल्लों के बीच अंतराल अनुपात (जितना बड़ा होगा, उतना अधिक "एक के बाद एक") |
| `run_time` | `float` | `3` | कुल अवधि |
| `**kwargs` | `Any` | — | `LaggedStart`/`AnimationGroup` को अग्रेषित (जैसे `rate_func`) |

> **रिटर्न**: `Animation` (इसे चलाने के लिए `play` को दें)। यह `LaggedStart` पर निर्भर करता है — RTM भी इसे manim के अपने क्लास से रेंडर करता है ([Composition](../संयोजन/01-AnimationGroup-और-lag-अनुपात-LaggedStart-LaggedStartMap.md) में माप देखें)।

#### उदाहरण: केंद्र-बिंदु से पारदर्शिता की ओर फैलती 6-छल्लों वाली रडार तरंग

एक टील छल्ले की 6 बार कॉपी की जाती है; प्रतियाँ एक छोटे वृत्त से क्रमबद्ध रूप से बड़ी होती हैं और फीकी पड़ती जाती हैं, जिससे एक के बाद एक तरंग बाहर की ओर फैलती है।

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("03-Broadcast", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("Broadcast(ring, focal_point=ORIGIN, n_mobs=6,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.3, run_time=3.7)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        focal = Dot(point=DOWN * 1.4, radius=0.07, color=TEAL_A)   # उत्सर्जन केंद्र
        ring = Circle(radius=2.0, color=TEAL_A).move_to(focal)   # वह छल्ला जिसे ब्रॉडकास्ट किया जा रहा है
        win.play(FadeIn(sig, shift=DOWN), FadeIn(focal), run_time=0.9)   # लेबल और केंद्र-बिंदु को फ़ेड-इन करें
        win.play(Broadcast(ring, focal_point=focal.get_center(), n_mobs=6,   # पैरामीटर "focal_point / n_mobs"
                           initial_opacity=1.0, final_opacity=0.0, initial_width=0.2,   # पैरामीटर "opacity / initial_width"
                           lag_ratio=0.3, run_time=3.7))   # पैरामीटर "lag_ratio / run_time"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: यह फ़्रेम के निचले भाग में एक टील केंद्र-बिंदु पर एक बड़ा छल्ला रखता है, और `Broadcast` उसकी 6 बार कॉपी करता है; प्रत्येक प्रति `initial_width=0.2` वाले छोटे वृत्त से अपने पूर्ण आकार तक बड़ी होती है, `lag_ratio=0.3` से क्रमबद्ध, जबकि उसकी अपारदर्शिता 1 से 0 तक फीकी पड़ती है — एक के बाद एक रडार तरंग बाहर की ओर फैलती है।

`remover=True` पूरा होने पर प्रतियों को साफ़ कर देता है, केवल केंद्र-बिंदु शेष रहता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast.mp4" controls width="560"></video>

> नोट: जब `focal_point` पास नहीं किया जाता तो डिफ़ॉल्ट अब भी mobject का केंद्र होता है (एक पूर्व-विद्यमान RTM अंतर, यथावत छोड़ा गया ताकि मौजूदा रेंडर अपरिवर्तित रहें); केवल **स्पष्ट** मान मैनुअल के अर्थ-व्यवहार से मेल खाता है — और अब कीवर्ड तथा पोज़िशनल दोनों मान सख्ती से प्रभावी होते हैं (दोनों उदाहरण इसे कीवर्ड द्वारा स्पष्ट रूप से पास करते हैं)।

#### उदाहरण: भिन्न केंद्र-बिंदु, कम छल्लों और अर्ध-पारदर्शी अंत वाला तुलनात्मक सेट

दूसरा पैरामीटर सेट: 4 छल्ले, अधिक चौड़ी शुरुआत, 40% अपारदर्शिता पर समाप्ति, अधिक चौड़ा अंतराल, और `rate_func=smooth`।

```python
from real_time_manim import (
    Scene, Text, VGroup, Circle, Dot,
    TEAL_A, GREY_B, YELLOW, LEFT, UP, DOWN,
    Broadcast, FadeIn, Write, smooth,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BroadcastTunedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # "self" नामक manim विंडो को "win" नामक RTM विंडो से बाँधें
        title = Text("03-BroadcastTuned", font_size=34, color=YELLOW).to_edge(UP)   # पेज शीर्षक
        win.play(Write(title), run_time=1.0)   # शीर्षक लिखें

        l1 = Text("Broadcast(ring, focal_point=SPOT, n_mobs=4,", font_size=30, color=GREY_B)
        l2 = Text("           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,", font_size=28, color=GREY_B)
        l3 = Text("           lag_ratio=0.5, run_time=3.4, rate_func=smooth)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   # सिग्नेचर लेबल
        spot = Dot(point=LEFT * 2.6 + DOWN * 1.4, radius=0.09, color=GREY_B)   # नया उत्सर्जन केंद्र
        ring = Circle(radius=1.5, color=TEAL_A).move_to(spot)   # एक छोटा छल्ला
        win.play(FadeIn(sig, shift=DOWN), FadeIn(spot), run_time=0.9)   # लेबल और केंद्र-बिंदु को फ़ेड-इन करें
        win.play(Broadcast(ring, focal_point=spot.get_center(), n_mobs=4,   # पैरामीटर "n_mobs=4" (कम छल्ले)
                           initial_opacity=0.9, final_opacity=0.4, initial_width=0.5,   # पैरामीटर "opacity / initial_width" (अर्ध-पारदर्शी अंत)
                           lag_ratio=0.5, run_time=3.4, rate_func=smooth))   # पैरामीटर "lag_ratio / rate_func"
        win.play(Wait(1.6))   # परिणाम देखने के लिए रुकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: केंद्र-बिंदु फ़्रेम के बाईं ओर स्थित ग्रे बिंदु पर चला जाता है, छल्ले की त्रिज्या 1.5 हो जाती है, और पूरा पैरामीटर सेट बदल दिया जाता है:

- केवल 4 छल्ले;
- शुरुआत पहले से ही आधे छल्ले जितनी चौड़ी है (`initial_width=0.5`);
- अंत में यह 40% अपारदर्शिता पर रुक जाता है;
- अंतराल `lag_ratio=0.5` तक चौड़ा किया गया है;
- `rate_func=smooth`।

तरंगें कम, धीमी और "अधिक फीकी" हैं। साथ-साथ देखने पर, दोनों उदाहरण दिखाते हैं कि ऊपर की तालिका का प्रत्येक पैरामीटर अपने आप में क्या करता है।

<video src="../../../en_US/03-Animations/Movement-and-Rotation/assets/RTM output/03-Special-Entrances-broadcast_tuned.mp4" controls width="560"></video>

प्रदर्शित नहीं: `Broadcast` का `remover` — कोई वीडियो नहीं: अंत में जो हटता है वह आंतरिक प्रतियाँ हैं, जो `final_opacity=0` होने पर स्क्रीन पर अलग नहीं पहचानी जा सकतीं। मैनुअल के अनुभाग में कोई अन्य प्रविष्टि नहीं है।

> **2026-10-16 अद्यतन**: `focal_point` का डिफ़ॉल्ट अब भी mobject का केंद्र है (एक पूर्व-विद्यमान RTM अंतर; डिफ़ॉल्ट अपरिवर्तित है ताकि मौजूदा रेंडर वैसे ही रहें), लेकिन एक स्पष्ट मान अब सख्ती से प्रभावी होता है — कीवर्ड `focal_point=ORIGIN` मैनुअल के अर्थ-व्यवहार देता है, और पोज़िशनल रूप `Broadcast(mob, ORIGIN, 3)` अब सीधे `TypeError` नहीं उठाता (पहले यह क्रैश होता था)।

---

इन्हें भी देखें: [AnimationGroup और Lag Ratios](../संयोजन/01-AnimationGroup-और-lag-अनुपात-LaggedStart-LaggedStartMap.md) · [Rotation एनिमेशन](01-रोटेशन-एनिमेशन-Rotate-और-Rotating.md)
