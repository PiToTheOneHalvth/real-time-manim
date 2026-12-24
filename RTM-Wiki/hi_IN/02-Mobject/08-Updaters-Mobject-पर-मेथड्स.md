# Updaters: Mobject पर मेथड्स

किसी ऑब्जेक्ट पर "हर फ़्रेम चलने वाला" फंक्शन अटैच करें: अनुसरण, संचयी गति, लाइव रीडआउट।

## पैरामीटर

### add_updater

```python
def add_updater(update_function: _Updater, index: int | None = None,
                call_updater: bool = False) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `update_function` | callable | — | `f(mob)` गैर-समय-आधारित रूप है, प्रति फ़्रेम एक बार; `f(mob, dt)` समय-आधारित रूप है, जहाँ `dt` पिछले फ़्रेम से बीते सेकंड हैं |
| `index` | `int` या `None` | `None` | इंसर्ट करने की स्थिति; `None` अंत में जोड़ता है (यह निष्पादन क्रम तय करता है) |
| `call_updater` | `bool` | `False` | `True` के साथ यह अटैच होने के तुरंत बाद एक बार चलता है (`dt=0`) |

> **रिटर्न**: self. **updater वाली वस्तु को चलाने के लिए उसे दृश्य में `self.add(...)` करना ज़रूरी है** (`ValueTracker` भी इससे अलग नहीं है, देखें [ValueTracker](10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md))। एनिमेशन के दौरान updaters चलते रहते हैं।

#### उदाहरण: समय-आधारित बनाम गैर-समय-आधारित

एक घूमता हुआ वर्ग एक समय-आधारित updater रखता है (`f(mob, dt)`); एक लेबल दो गैर-समय-आधारित updaters रखता है — एक हर फ़्रेम स्थिर भुजा-लंबाई `1.00` लिखता है (वह घूर्णन के साथ बदलती बाउंडिंग-बॉक्स चौड़ाई नहीं पढ़ता, इसलिए संख्या हिलती नहीं बल्कि स्थिर रहती है), दूसरा `index=0, call_updater=True` का उपयोग करके तुरंत वर्ग के निचले हिस्से से चिपक जाता है और अंत तक उसका अनुसरण करता है।

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddUpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो जिसका नाम "self" है, को RTM विंडो जिसका नाम "win" है, से बाइंड करें
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.5)   #नीला वर्ग
        self.add(sq)   #दृश्य में जोड़ें (updater वाली वस्तु को चलाने के लिए उसे दृश्य में होना ज़रूरी है)
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #समय-आधारित f(mob, dt): प्रति सेकंड 90° घुमाएँ
        sq.add_updater(spin)   #updater अटैच करें
        lbl = DecimalNumber(1.0, num_decimal_places=2, color=YELLOW).scale(0.7).shift(LEFT * 3.5 + DOWN * 1.6)   #रीडआउट लेबल
        val = lambda d: d.set_value(round(float(sq.side_length), 2))   #non-time-based f(mob): read the square's bounding-box width every frame
        pos = lambda d: d.next_to(sq, DOWN, buff=0.3)   #गैर-समय-आधारित: लेबल वर्ग का अनुसरण करता है
        lbl.add_updater(val)   #डिफ़ॉल्ट रूप से सूची के अंत में जोड़ा जाता है
        lbl.add_updater(pos, index=0, call_updater=True)   #शुरुआत में इंसर्ट करें और अटैच होते ही तुरंत एक बार चलाएँ
        self.add(lbl)   #लेबल को दृश्य में जोड़ें
        win.play(Wait(1.7))   #1.7 सेकंड रोकें: वर्ग घूमता रहता है और संख्या ताज़ा होती रहती है
        win.play(sq.animate.shift(RIGHT * 2.0), run_time=1.0)   #एनिमेशन के दौरान updaters चलते रहते हैं
        win.play(Wait(1.6))   #1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: नीला वर्ग एक **समय-आधारित** updater रखता है — `f(mob, dt)` हर फ़्रेम `dt × 90°` से घुमाता है (एक सेकंड में ठीक 90°) — और 1.7-सेकंड के `Wait` के दौरान दिखाई देने वाली स्थिर गति से घूमता है।

वर्ग घूमते समय उसकी बाउंडिंग-बॉक्स चौड़ाई बदलती रहनी चाहिए, लेकिन पीले संख्यात्मक लेबल का updater हर फ़्रेम स्थिर `sq.side_length` (`1.00`) लिखता है, इसलिए संख्या अपनी जगह रहती है और अब इधर-उधर नहीं उछलती; दूसरा गैर-समय-आधारित updater लेबल को वर्ग के नीचे चिपका रखता है। `index=0` स्थिति updater को निष्पादन सूची के शुरू में इंसर्ट करता है, और `call_updater=True` उसे अटैच होते ही उसी स्थान पर ले आता है।

अंतिम `animate.shift` एनिमेशन के दौरान रोटेशन चलता रहता है, लेबल वर्ग के साथ खिसकता है, और संख्या स्थिर `1.00` बनी रहती है।

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-add_updater.mp4" controls width="560"></video>

> नोट: गैर-समय-आधारित updater के **पैरामीटर में मान कैश न करें** — `d.next_to(sq, UP, buff=0.3)` इस तरह लिखें कि `sq` की स्थिति हर बार नए सिरे से पढ़ी जाए; यही गति बनाए रखता है; `always.next_to` sugar के लिए भी यही बात है।
>
> वस्तु पर `self.add` भूल जाना "updater कुछ नहीं करता" का सबसे आम कारण है।

### remove_updater / clear_updaters

```python
def remove_updater(update_function: _Updater) -> Self
def clear_updaters(recursive: bool = True) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `update_function` | callable | — | जो पास किया जाए वह **वही फंक्शन ऑब्जेक्ट** होना चाहिए (उसे वेरिएबल में रखें) |
| `recursive` | `bool` | `True` | केवल `clear_updaters`: क्या submobjects को भी साफ़ करना है |

> **रिटर्न**: self. `remove_updater` रेफ़रेंस से **एक** हटाता है; `clear_updaters` सभी खाली कर देता है (यदि वही फंक्शन कई बार अटैच किया गया था, तो सभी हट जाते हैं)।

#### उदाहरण: अटैच करना, हटाना, फिर से अटैच करना, साफ़ करना

एक नामित `spin` अटैच किया जाता है और घूमता है; `remove_updater(spin)` उसी फंक्शन ऑब्जेक्ट से उसे हटा देता है; गिराने के लिए एक अनाम फंक्शन बदलकर लगाया जाता है, और अंत में `clear_updaters()` सब कुछ एक ही बार में मिटा देता है — हर चरण को गिनती प्रिंट करके सत्यापित किया जाता है।

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RemoveClearDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो जिसका नाम "self" है, को RTM विंडो जिसका नाम "win" है, से बाइंड करें
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #हरा वर्ग
        spin = lambda m, dt: m.rotate(dt * 120 * DEGREES)   #इसे नामित रखें: हटाने के लिए वही फंक्शन ऑब्जेक्ट चाहिए
        sq.add_updater(spin)   #अटैच करें
        self.add(sq)   #दृश्य में जोड़ें
        print("updaters after attach =", len(sq.get_updaters()))   #1
        win.play(Wait(1.2))   #यह घूमना शुरू करता है
        sq.remove_updater(spin)   #उसी फंक्शन ऑब्जेक्ट से हटाएँ
        print("updaters after remove =", len(sq.get_updaters()))   #0
        sq.add_updater(lambda m, dt: m.shift(DOWN * dt))   #एक और अनाम फंक्शन अटैच करें: प्रति सेकंड 1 गिरें
        win.play(Wait(1.0))   #यह गिरता है
        sq.clear_updaters()   #हर updater साफ़ करें (recursive)
        print("updaters after clear =", len(sq.get_updaters()))   #0
        win.play(Wait(1.6))   #1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: हरा वर्ग पहले नामित `spin` अटैच करता है और 1.2 s तक घूमता है (कंसोल `updaters after attach = 1`); `remove_updater(spin)` **वही फंक्शन ऑब्जेक्ट** पास करके उसे हटा देता है और वर्ग तुरंत रुक जाता है (`0`); फिर 1.0 s तक लगातार गिराने के लिए एक अनाम फंक्शन अटैच किया जाता है; अंत में `clear_updaters()` सब कुछ खाली कर देता है और गिरना भी रुक जाता है (`0`)।

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-remove_clear.mp4" controls width="560"></video>

> नोट: `remove_updater` को **रेफ़रेंस समानता** से वही फंक्शन चाहिए — अनाम `lambda m, dt: ...` को फिर से इंगित नहीं किया जा सकता, इसलिए यदि आप उसे हटाना चाहते हैं तो उसे वेरिएबल में रखें।
>
> `clear_updaters(recursive=True)` submobjects को पुनरावर्ती रूप से साफ़ करता है; केवल अपने स्वयं के साफ़ करने के लिए `recursive=False` पास करें।

### suspend_updating / resume_updating / update

```python
def suspend_updating(recursive: bool = True) -> Self
def resume_updating(recursive: bool = True) -> Self
def update(dt: float = 0, recursive: bool = True) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `recursive` | `bool` | `True` | क्या submobjects पर पुनरावर्ती रूप से कार्य करना है |
| `dt` | `float` | `0` | केवल `update`: समय-आधारित updaters को दिए जाने वाले सेकंड |

> **रिटर्न**: self. `suspend_updating` निष्पादन को रोकता है लेकिन **फंक्शन सूची में रहता है**; `resume_updating` फिर शुरू होते समय `dt=0` के साथ तुरंत एक बार चलता है; `update(dt)` इसे हाथ से एक बार ट्रिगर करता है — सामान्यतः इसे रेंडर लूप कॉल करता है, और इसकी आवश्यकता आपको केवल `Scene` के बाहर होती है (इंटरैक्टिव स्क्रिप्ट, यूनिट टेस्ट); सस्पेंड रहने के दौरान, `update` इसे पूरी तरह छोड़ देता है।

#### उदाहरण: घुमाएँ → रोकें → फिर घुमाएँ → हाथ से ट्रिगर करें

एक घूमता हुआ वर्ग 1.0 s तक चलता है और फिर रुक जाता है (1.0 s तक रुका रहता है), फिर शुरू होने के बाद 0.8 s तक दोबारा घूमता है, और अंत में `update(dt=0)` के साथ हाथ से एक बार ट्रिगर किया जाता है।

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SuspendDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो जिसका नाम "self" है, को RTM विंडो जिसका नाम "win" है, से बाइंड करें
        sq = Square(color=RED, side_length=1.0, fill_opacity=0.6).shift(UP * 1.5)   #लाल वर्ग
        sq.add_updater(lambda m, dt: m.rotate(dt * 120 * DEGREES))   #प्रति सेकंड 120° घुमाएँ
        self.add(sq)   #दृश्य में जोड़ें
        win.play(Wait(1.0))   #यह घूमना शुरू करता है
        sq.suspend_updating(recursive=True)   #पॉज़ करें: फंक्शन अभी भी सूची में है, बस चलता नहीं
        win.play(Wait(1.0))   #यह घूमना बंद कर देता है
        sq.resume_updating(recursive=True)   #फिर शुरू करें: dt=0 के साथ तुरंत एक बार चलाएँ
        win.play(Wait(0.8))   #यह फिर घूमता है
        sq.update(dt=0, recursive=True)   #हाथ से एक बार ट्रिगर करें (केवल रेंडर लूप के बाहर आवश्यक)
        win.play(Wait(1.6))   #1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: लाल वर्ग अपना रोटेशन updater अटैच करने के बाद चार चरणों से गुज़रता है।

- पहले `Wait` के दौरान यह स्थिर गति से घूमता है।
- दूसरे `Wait` के दौरान, `suspend_updating(recursive=True)` के बाद, यह पूरी तरह रुक जाता है (updater अभी भी सूची में अटैच है, बस चलता नहीं)।
- `resume_updating` इसे फिर शुरू करता है और यह तीसरे चरण में दोबारा घूमता है।
- अंत में `sq.update(dt=0, recursive=True)` हाथ से एक बार ट्रिगर करता है (`dt=0`, इसलिए कोई दृश्यमान प्रभाव नहीं — यह API रेंडर लूप के बाहर उपयोग के लिए है, और वीडियो में दिखता है कि यह सामान्य लय को नहीं तोड़ता)।

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-suspend.mp4" controls width="560"></video>

> नोट:
>
> - सामान्य उपयोग यह है कि **एनिमेशन के दौरान** `suspend_updating` करें ताकि updater इंटरपोलेशन में बाधा न डाले, फिर समाप्त होने पर `resume_updating` करें।
> - फिर शुरू होने पर यह गैर-समय-आधारित updaters को `dt=0` के साथ एक बार चलाता है, इसलिए अनुसरण करने वाले लेबल तुरंत वापस अपनी जगह पर आ जाते हैं।
> - `update` की आवश्यकता शायद ही पड़ती है — RTM हर फ़्रेम को स्वचालित रूप से चलाता है।

### always (प्रॉपर्टी)

```python
def always.method(*args, **kwargs) -> _UpdaterBuilder
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*args`, `**kwargs` | `Any` | — | सीधे लक्ष्य मेथड को पास किए गए पैरामीटर |

> **रिटर्न**: एक `_UpdaterBuilder` (अटैच होते ही प्रभावी)। `t.always.next_to(sq, UP)` `t.add_updater(lambda m: m.next_to(sq, UP), call_updater=True)` के बराबर है; श्रृंखला में प्रत्येक मेथड अपना **स्वतंत्र** updater है। `mob.always.get_value(...)` जैसे केवल-पढ़ने वाले मेथड न लिखें — पैरामीटर अटैच के समय एक बार मूल्यांकित होते हैं, इसलिए हर फ़्रेम पर पुनर्गणना करने वाले मानों के लिए `add_updater` का उपयोग करें।

#### उदाहरण: अनुसरण करने वाला लेबल

एक पंक्ति, `tag.always.next_to(sq, UP, buff=0.3)`, अनुसरण सेट करती है — जैसे-जैसे वर्ग चलता है, लेबल पूरे समय उसके ऊपर चिपका रहता है।

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AlwaysDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो जिसका नाम "self" है, को RTM विंडो जिसका नाम "win" है, से बाइंड करें
        sq = Square(color=BLUE, side_length=1.2, fill_opacity=0.6).shift(LEFT * 3.0)   #नीला वर्ग
        self.add(sq)   #दृश्य में जोड़ें
        tag = Text("tag", font_size=28, color=YELLOW)   #अनुसरण करने वाला लेबल
        tag.always.next_to(sq, UP, buff=0.3)   #sugar: add_updater(..., call_updater=True) के बराबर
        self.add(tag)   #दृश्य में जोड़ें
        win.play(sq.animate.shift(RIGHT * 2.5), run_time=1.5)   #लेबल पूरे समय अनुसरण करता है
        win.play(Wait(1.6))   #1.6s प्रतीक्षा करें
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: एक पंक्ति, `tag.always.next_to(sq, UP, buff=0.3)`, "लेबल हमेशा वर्ग के ठीक 0.3 ऊपर" को updater के रूप में अटैच करती है (यह अटैच के समय एक बार चलती है, इसलिए शुरुआत से ही सही जगह पर है); 1.5 s के दौरान वर्ग दाईं ओर चलता है, पीला `tag` पूरे रास्ते उससे चिपका रहता है। यह `add_updater(lambda m: m.next_to(...), call_updater=True)` के लिए sugar है।

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-always.mp4" controls width="560"></video>

> नोट: `.always.method(...)` के पैरामीटर **अटैच के समय एक बार मूल्यांकित होते हैं** — `t.always.next_to(sq, UP)` लिखना ठीक है (`sq` एक रेफ़रेंस है, इसलिए हर रन पर उसकी स्थिति नए सिरे से पढ़ी जाती है), लेकिन यह अपेक्षा न करें कि यह हर फ़्रेम पर पैरामीटर एक्सप्रेशन की पुनर्गणना करेगा; प्रति-फ़्रेम गतिशील पैरामीटर के लिए ईमानदारी से `add_updater(lambda m: m.next_to(target(), UP))` का उपयोग करें।
>
> यह मॉड्यूल-स्तरीय `always` फंक्शन से अलग चीज़ है (देखें [Updater उपयोगिताएँ](08b-Updater-उपयोगिताएँ-मॉड्यूल-स्तर.md))।

### get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters

```python
def get_updaters() -> list[_Updater]
def get_time_based_updaters() -> list[_TimeBasedUpdater]
def has_time_based_updater() -> bool
def match_updaters(mobject: Mobject) -> Self
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | केवल `match_updaters`: इसकी updater सूची की प्रतिलिपि बनाता है (केवल उस वस्तु की अपनी) |

> **रिटर्न**: पहले तीन सूचियाँ / एक `bool` लौटाते हैं (डीबगिंग के लिए वरदान); `match_updaters` self लौटाता है।

#### उदाहरण: क्वेरी करना और प्रतिलिपि बनाना

वर्ग के रोटेशन अटैच करने के बाद, तीन क्वेरी परिणाम प्रिंट होते हैं; लाल बिंदु का `match_updaters(square)` उनकी प्रतिलिपि बनाने के बाद, वह भी घूमता है।

```python
from real_time_manim import (
    Scene, Square, Dot, Text, DecimalNumber,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES, FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class QueryMatchDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #एक RTM विंडो बनाएँ
        win.scene = self   #manim विंडो जिसका नाम "self" है, को RTM विंडो जिसका नाम "win" है, से बाइंड करें
        sq = Square(color=GREEN, side_length=1.0, fill_opacity=0.6).shift(LEFT * 3.0)   #हरा वर्ग
        spin = lambda m, dt: m.rotate(dt * 90 * DEGREES)   #इसे नामित रखें
        sq.add_updater(spin)   #अटैच करें
        self.add(sq)   #दृश्य में जोड़ें
        print("get_updaters =", len(sq.get_updaters()))   #1
        print("get_time_based_updaters =", len(sq.get_time_based_updaters()))   #1
        print("has_time_based_updater =", sq.has_time_based_updater())   #True
        d2 = Dot(color=RED, radius=0.1).shift(RIGHT * 3.0)   #लाल बिंदु
        d2.match_updaters(sq)   #sq की updater सूची की प्रतिलिपि बनाएँ (केवल sq की अपनी)
        self.add(d2)   #दृश्य में जोड़ें
        print("d2 updaters =", len(d2.get_updaters()))   #1
        win.play(Wait(1.6))   #दोनों घूम रहे हैं
        win.close()   #RTM विंडो बंद करें
```

यह कोड क्या करता है: हरे वर्ग के समय-आधारित `spin` अटैच करने के बाद, तीनों क्वेरी पास होती हैं — `get_updaters` की लंबाई 1 है, `get_time_based_updaters` की लंबाई 1 है, और `has_time_based_updater` `True` है।

दाईं ओर के लाल बिंदु पर एक `match_updaters(sq)` वर्ग की updater सूची की प्रतिलिपि बनाता है (`d2 updaters = 1`), इसलिए वह भी स्थिर रूप से घूमता है — दोनों ऑब्जेक्ट वही फंक्शन ऑब्जेक्ट साझा करते हैं और दोनों सही ढंग से घूमते हैं।

<video src="../../en_US/02-Mobjects/assets/RTM output/08-Updaters-query_match.mp4" controls width="560"></video>

> नोट: `match_updaters` केवल दूसरे की **अपनी** सूची की प्रतिलिपि बनाता है (यह submobjects में पुनरावर्ती नहीं होता); जो प्रतिलिपि बनती है वह फंक्शन रेफ़रेंस है — जब वही फंक्शन दो ऑब्जेक्ट पर चलता है तो प्रत्येक को अपना `mob` मिलता है, कोई क्रॉस-टॉक नहीं।
>
> यह डीबग करने के लिए कि "क्या updater वास्तव में अटैच है", इन तीनों संबंधित मेथड्स के प्रिंट ही काफ़ी हैं।

---

इन्हें भी देखें: [Updater उपयोगिताएँ](08b-Updater-उपयोगिताएँ-मॉड्यूल-स्तर.md) | [ValueTracker](10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md)
