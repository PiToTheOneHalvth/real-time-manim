# अपडेटर एनिमेशन क्लासेस (`Scene.play` द्वारा सीधे चलाए जाने वाले)

तीन अपडेटर एनिमेशन जिन्हें आप `Scene.play` को दे सकते हैं: शुरुआत और अंत वाले कॉलबैक-शैली के एनिमेशन।

## पैरामीटर

### UpdateFromFunc

```python
def UpdateFromFunc(mobject: Mobject, update_function: Callable[[Mobject], Any],
                   suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | संचालित ऑब्जेक्ट (एनिमेशन के दौरान यह दृश्य में दिखाई देता है) |
| `update_function` | `Callable[[Mobject], Any]` | — | वह फ़ंक्शन `f(mob)` जो हर फ़्रेम में `mobject` प्राप्त करता है |
| `suspend_mobject_updating` | `bool` | `False` | एनिमेशन के दौरान ऑब्जेक्ट के **मौजूदा** अपडेटर को रोकना है या नहीं |
| `**kwargs` | `Any` | — | `Animation` को पास किया जाता है (`run_time=`, `rate_func=`, …) |

> **रिटर्न**: `Animation`। यह `play` की **पूरी अवधि** के दौरान बार-बार `update_function(mobject)` कॉल करता है। `add_updater` से अंतर: यह एक **परिमित एनिमेशन** है (`run_time` समाप्त होने पर रुक जाता है), जबकि अपडेटर स्थायी रूप से माउंटेड रहता है।

#### उदाहरण: डॉट का अनुसरण करने वाला रीडआउट

एक पीला डॉट स्क्रीन को पार करता है। दूसरे play में डॉट वापस चलता है और `UpdateFromFunc(lab, follow)` लेबल को **डॉट के ठीक ऊपर** रखता है, जिससे उसका x निर्देशांक वास्तविक समय में दिखता है — एनिमेशन समाप्त होते ही कॉलबैक रुक जाता है।

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateFromFuncDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        dot = Dot(color=YELLOW, radius=0.12).shift(LEFT * 4.0)   # पीला डॉट
        lab = DecimalNumber(0, num_decimal_places=2, color=WHITE).scale(0.7)   # रीडआउट लेबल
        lab.to_edge(UP, buff=0.5)   # पहले इसे ऊपर रखें
        self.add(dot, lab)   # दृश्य में जोड़ें

        def follow(m):   # एनिमेशन के दौरान हर फ़्रेम में कॉल होता है: लेबल को डॉट के ऊपर पिन करें और डॉट का x निर्देशांक दिखाएँ
            m.move_to(dot.get_center() + UP * 1.2)
            m.set_value(round(float(dot.get_x()), 2))
        cap = Text("no UpdateFromFunc yet: dot moves, readout stays", font_size=24,
                   color=GREY_B).to_edge(DOWN)   #pass 1: deliberately not hooked up; the readout is dead
        self.add(cap)
        win.play(dot.animate.shift(RIGHT * 8.0), run_time=2.0)   #dot crosses the screen (label not hooked up yet)
        cap.become(Text("with UpdateFromFunc: readout refreshes every frame", font_size=24,
                        color=GREY_B).to_edge(DOWN))
        win.play(UpdateFromFunc(lab, follow), dot.animate.shift(LEFT * 8.0), run_time=2.0)   #driven every frame for the whole animation
        win.play(Wait(1.6))   #wait 1.6s

        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: पीला डॉट पहले अपने आप स्क्रीन को पार करता है (लेबल अभी भी ऊपर पिन है और हिलता नहीं है)।

दूसरा `play` एक साथ दो एनिमेशन चलाता है — डॉट वापस चलता है, जबकि `UpdateFromFunc(lab, follow)` **पूरे 1.2 सेकंड** के दौरान हर फ़्रेम में `follow` कॉल करता है, लेबल को डॉट के ऊपर ले जाता है और उसका x निर्देशांक लिखता है (संख्या वास्तविक समय में बदलती है)।

`run_time` पूरा होते ही कॉलबैक स्वतः रुक जाता है और लेबल वहीं रहता है जहाँ अंतिम फ़्रेम ने उसे छोड़ा था।

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_func.mp4" controls width="560"></video>

> नोट: `add_updater` के साथ दोनों में से एक चुनें — "हमेशा अनुसरण" के लिए अपडेटर का उपयोग करें, "केवल एक एनिमेशन के दौरान अनुसरण" के लिए `UpdateFromFunc` का उपयोग करें।
>
> संचालित ऑब्जेक्ट स्वतः दृश्य में जोड़ दिया जाता है (पहले उसे `add` करने की आवश्यकता नहीं); `suspend_mobject_updating=True` कॉलबैक के दौरान उसके स्वयं के अपडेटर को दबा देता है ताकि वे आपस में टकराएँ नहीं।

### UpdateFromAlphaFunc

```python
def UpdateFromAlphaFunc(mobject: Mobject, update_function: Callable[[Mobject, Any], Any],
                        suspend_mobject_updating: bool = False, **kwargs: Any) -> Animation
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | संचालित ऑब्जेक्ट |
| `update_function` | `Callable[[Mobject, Any], Any]` | — | सिग्नेचर `func(mobject, alpha)` है, जहाँ `alpha` `rate_func` के बाद 0→1 प्रगति है |
| `suspend_mobject_updating` | `bool` | `False` | एनिमेशन के दौरान ऑब्जेक्ट के मौजूदा अपडेटर को रोकना है या नहीं |
| `**kwargs` | `Any` | — | `Animation` को पास किया जाता है |

> **रिटर्न**: `Animation`। कस्टम एनिमेशन के लिए `UpdateFromFunc` का उपवर्ग जो **प्रगति के अनुसार ठीक-ठीक इंटरपोलेट** करता है — कॉलबैक को एक अतिरिक्त `alpha` मिलता है, इसलिए यह रंग ग्रेडिएंट और स्थिति मैपिंग जैसे **नियतात्मक** ट्रांसफ़ॉर्म कर सकता है।

#### उदाहरण: प्रगति के अनुसार इंटरपोलेट करना

एक नीला वर्ग 1 सेकंड में केंद्र से दाएँ चलता है, जबकि उसका रंग `alpha` द्वारा नीले से लाल में इंटरपोलेट होता है — प्रगति स्वयं `alpha` आर्ग्युमेंट से आती है और हर फ़्रेम पर एक निश्चित मान होती है।

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class UpdateAlphaDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.7)   # नीला वर्ग
        self.add(sq)   # दृश्य में जोड़ें
        start = sq.get_center().copy()   # प्रारंभ बिंदु याद रखें

        def morph(m, alpha):   # प्रगति के अनुसार इंटरपोलेट करें: रंग नीला→लाल, दाएँ चलें
            m.set_color(interpolate_color(BLUE, RED, alpha))
            m.move_to(start + alpha * RIGHT * 3.0)

        win.play(UpdateFromAlphaFunc(sq, morph, suspend_mobject_updating=False), run_time=1.7)   # rate_func के बाद alpha 0→1 जाता है
        win.play(Wait(1.6))   # 1.6 सेकंड रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: वर्ग के `morph(m, alpha)` को मिलने वाला `alpha` **`rate_func` के बाद की प्रगति** है (डिफ़ॉल्ट रूप से ease-in-out, 0→1) — रंग `interpolate_color(BLUE, RED, alpha)` के माध्यम से रैखिक रूप से इंटरपोलेट होता है और स्थिति `start + alpha * RIGHT * 3.0` के माध्यम से रैखिक रूप से मैप होती है।

1 सेकंड के एनिमेशन के दौरान दोनों पूरी तरह तालमेल में रहते हैं: आधे समय पर रंग ठीक आधा बैंगनी की ओर होता है। "एक कॉलबैक से कई विशेषताओं को चलाने" का यह सबसे छोटा रास्ता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-update_alpha.mp4" controls width="560"></video>

> नोट:
>
> - `alpha` पहले ही `rate_func` से गुज़र चुका है — स्थिर गति के लिए `rate_func=linear` पास करें।
> - कॉलबैक जो करता है वह **alpha का शुद्ध फ़ंक्शन** होना चाहिए (एक ही alpha एक ही स्थिति देता है), अन्यथा दोहराए गए फ़्रेम के बीच प्लेबैक उछलेगा।
> - वृद्धिशील ट्रांसफ़ॉर्म (जैसे प्रति फ़्रेम 5° घुमाना) के लिए `UpdateFromFunc` + `dt` या अपडेटर का उपयोग करें।

### MaintainPositionRelativeTo

```python
def MaintainPositionRelativeTo(mobject: Mobject, tracked_mobject: Mobject,
                               **kwargs: Any) -> Animation
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | वह ऑब्जेक्ट जिसकी सापेक्ष स्थिति बनाए रखी जाती है |
| `tracked_mobject` | `Mobject` | — | ट्रैक किया जाने वाला संदर्भ ऑब्जेक्ट |
| `**kwargs` | `Any` | — | `Animation` को पास किया जाता है |

> **रिटर्न**: `Animation`। एनिमेशन के दौरान `mobject` की स्थिति `tracked_mobject` के सापेक्ष बनाए रखता है (प्रारंभिक ऑफ़सेट रिकॉर्ड किया जाता है और हर फ़्रेम में उसका पालन किया जाता है)।

#### उदाहरण: एक सैटेलाइट और उसका संदर्भ

एक छोटा बैंगनी वृत्त पहले हरे वर्ग के ऊपर बैठता है; `MaintainPositionRelativeTo(sat, ref)` को वर्ग के दाएँ विस्थापन के साथ चलाने पर ऑफ़सेट बना रहता है, इसलिए वृत्त सैटेलाइट की तरह साथ चलता है।

```python
from real_time_manim import (
    Scene, Square, Circle, Dot, DecimalNumber, Text,
    BLUE, RED, GREEN, GREY_B, YELLOW, PURPLE, WHITE,
    UP, DOWN, LEFT, RIGHT, FadeIn, interpolate_color,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim import UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo

class MaintainDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ
        win.scene = self   # manim दृश्य "self" को RTM विंडो "win" से बाइंड करें
        ref = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   # संदर्भ वर्ग
        sat = Circle(color=PURPLE, radius=0.35)   # सैटेलाइट
        sat.next_to(ref, UP, buff=0.25)   # पहले इसे संदर्भ के ऊपर स्नैप करें: यही सापेक्ष स्थिति है जिसे बनाए रखना है
        self.add(ref, sat)   # दृश्य में जोड़ें
        win.play(MaintainPositionRelativeTo(sat, ref), ref.animate.shift(RIGHT * 7.0), run_time=2.0)   # सापेक्ष स्थिति बनी रहती है: वे साथ चलते हैं
        win.play(Wait(1.6))   # 1.6 सेकंड रोकें
        win.close()   # RTM विंडो बंद करें
```

यह कोड क्या करता है: बैंगनी वृत्त पहले `next_to` का उपयोग करके हरे वर्ग के ठीक ऊपर बैठता है — वही प्रारंभिक ऑफ़सेट वह "सापेक्ष स्थिति" है जिसे याद रखा जाता है।

उसी `play` में वर्ग 7 इकाई दाएँ चलता है और `MaintainPositionRelativeTo(sat, ref)` बैंगनी वृत्त को हर फ़्रेम में उस ऑफ़सेट के साथ समन्वयित रखता है, इसलिए ऐसा लगता है जैसे सैटेलाइट वर्ग के साथ उड़ रहा हो। `run_time` समाप्त होने पर बाइंडिंग छोड़ दी जाती है और वृत्त वहीं रहता है।

<video src="../../en_US/02-Mobjects/assets/RTM output/09-Updater-Animations-maintain.mp4" controls width="560"></video>

> नोट: सापेक्ष स्थिति **एनिमेशन शुरू होने पर** रिकॉर्ड की जाती है — चलाने से पहले स्थितियाँ सेट करें।
>
> एनिमेशन समाप्त होने के बाद बाइंडिंग स्वतः छोड़ दी जाती है (यह स्थायी अनुसरण नहीं है); स्थायी अनुसरण के लिए `add_updater(lambda m: m.move_to(ref.get_center() + offset))` या `always` का उपयोग करें।

---

इन्हें भी देखें: [अपडेटर](08-Updaters-Mobject-पर-मेथड्स.md) | [अपडेटर उपयोगिताएँ](08b-Updater-उपयोगिताएँ-मॉड्यूल-स्तर.md) | [ValueTracker](10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md)
