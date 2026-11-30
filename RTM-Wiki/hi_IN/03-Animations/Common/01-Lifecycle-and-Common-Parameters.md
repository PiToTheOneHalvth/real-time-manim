# एनिमेशन जीवनचक्र और सामान्य कंस्ट्रक्टर पैरामीटर

प्रत्येक एनिमेशन क्लास (`Create`/`FadeIn`/…) `Animation` के चार-चरणीय जीवनचक्र को इनहेरिट करती है और सामान्य कंस्ट्रक्टर पैरामीटर का एक ही सेट साझा करती है; RTM का `win.play(...)` इन कीवर्ड आर्ग्युमेंट्स को स्वीकार करता है। इन दोनों को समझ लें तो कई "क्यों" का उत्तर स्वयं मिल जाता है।

## पैरामीटर

### `Animation` (एनिमेशन बेस क्लास: जीवनचक्र + सामान्य कंस्ट्रक्टर पैरामीटर)

```python
Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
          reverse_rate_function=False, name=None, remover=False,
          suspend_mobject_updating=True, introducer=False, use_override=True)
```

प्रत्येक एनिमेशन ऑब्जेक्ट एक `win.play(...)` में चार चरणों से गुज़रता है; **आपको इन्हें ओवरराइड करने की आवश्यकता नहीं है**, लेकिन इन्हें समझने से कई "क्यों" स्पष्ट हो जाते हैं:

| चरण | कब | यह क्या करता है |
| --- | --- | --- |
| `begin()` | प्लेबैक से पहले एक बार का इनिशियलाइज़ेशन | `starting_mobject = mobject.copy()` सहेजता है, लक्ष्य बनाता है, और आवश्यकता होने पर updater को suspend करता है (जब `suspend_mobject_updating=True`) |
| `interpolate(alpha)` | प्रति फ़्रेम एक बार कॉल होता है, `alpha` 0 → 1 | वास्तविक इंटरपोलेशन; `rate_func` और `lag_ratio` दोनों यहीं प्रभावी होते हैं (`get_sub_alpha()` प्रत्येक submobject की अपनी प्रगति निकालता है) |
| `finish()` | प्लेबैक समाप्त होने पर | `interpolate(1)` को बाध्य करता है और updater बहाल करता है |
| `_setup_scene()` / `clean_up_from_scene(scene)` | आरंभ से पहले / समाप्ति के बाद | आरंभ से पहले **introducer** का mobject दृश्य में जोड़ता है; समाप्ति के बाद **remover** का mobject दृश्य से हटाता है |

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject \| None` | `None` | एनिमेट किया जाने वाला ऑब्जेक्ट; **क्या पास किया जा सकता है**: कोई भी `Mobject`। `None` देने पर एक खाली `Mobject` उपयोग होता है (`Wait`/`Add` के अलावा सामान्यतः आप एक पास करते हैं) |
| `run_time` | `float` | `1.0` | कुल एनिमेशन अवधि (सेकंड)। **क्या पास किया जा सकता है**: कोई भी धनात्मक संख्या। **RTM की अपनी क्लासें कंस्ट्रक्शन समय पर सत्यापन नहीं करतीं** (मान सीधे संग्रहीत होता है; ऋणात्मक/0 से त्रुटि नहीं होती); **ManimCE संस्करण** कंस्ट्रक्शन समय पर `ValueError("The run_time of Animation cannot be negative...")` उठाता है (`0` से त्रुटि नहीं होती)। RTM का फ़ॉलबैक `win.play` में है: यह **ऐसे पूरे play के लिए `ValueError` उठाता है जिसका कुल `run_time <= 0`** हो (`window/play.py:_validate_play_run_time`, CE के `Scene.validate_run_time` से मेल खाता), और एक फ़्रेम से छोटा धनात्मक मान चेतावनी के साथ एक फ़्रेम तक बढ़ा दिया जाता है |
| `lag_ratio` | `float` | `0.0` | submobject लैग अनुपात: submobject `i` की प्रगति = `alpha*full_length - i*lag_ratio` पर लागू `rate_func`, जहाँ `full_length = (n-1)*lag_ratio + 1`; यह कुल अवधि नहीं बदलता, केवल उसे `n` submobjects के बीच पुनर्वितरित करता है |
| `rate_func` | `Callable` | `smooth` | रेट फ़ंक्शन, जो "प्रगति ↔ समय" मैपिंग तय करता है। **क्या पास किया जा सकता है**: `linear`, `smooth`, `there_and_back`, `rush_into`, `rush_from`, `double_smooth`, `exponential_decay`, … (देखें [रेट फ़ंक्शन](../../08-Utilities/02-Rate-Functions.md)) |
| `reverse_rate_function` | `bool` | `False` | `True` रेट फ़ंक्शन को उलट देता है ("रीवाइंड" अनुभव)। `remover`/`introducer` के रूप में **अनुशंसित नहीं**: यह उन दो फ़्लैग्स को नहीं बदलता |
| `name` | `str \| None` | `None` | रेंडर लॉग में दिखने वाला नाम, डिफ़ॉल्ट `<class name>(<Mobject name>)`। **बदलने के लिए अनुशंसित नहीं**: यह केवल लॉग को प्रभावित करता है, छवि अपरिवर्तित रहती है |
| `remover` | `bool` | `False` | `True` प्लेबैक समाप्त होने पर mobject को दृश्य से हटाता है |
| `introducer` | `bool` | `False` | `True` प्लेबैक से पहले mobject को दृश्य में जोड़ता है |
| `suspend_mobject_updating` | `bool` | `True` | एनिमेशन के दौरान mobject के अपने updater को suspend करता है (जिससे updater इंटरपोलेशन को ओवरराइट न करे)। **बदलने के लिए अनुशंसित नहीं**: बिना updater वाले mobject के साथ दोनों मान समान छवि देते हैं |
| `use_override` | `bool` | `True` | यदि mobject के प्रकार ने `override_animation` के साथ इस एनिमेशन क्लास को ओवरराइड किया है तो ओवरराइड किया गया संस्करण उपयोग करना है या नहीं। ओवरराइड तंत्र जुड़ा हुआ है (`Animation.__new__` ओवरराइड रजिस्ट्री देखता है, `animation_override_for` नेमस्पेस्स के पार समान-नाम फ़ॉलबैक का समर्थन करता है, और `False` मूल एनिमेशन क्लास रखता है)। **बदलने के लिए अनुशंसित नहीं**: रोज़मर्रा में आपको इसकी आवश्यकता नहीं होगी |

> **रिटर्न**: एक `Animation` इंस्टेंस; इसे सीधे `win.play(...)` को दें।

### `Animation.set_default`

```python
@classmethod
def set_default(cls, **kwargs) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | बल्क में ओवरराइड करने के लिए डिफ़ॉल्ट (जैसे `run_time=2, rate_func=linear`); **क्या पास किया जा सकता है**: ऊपर की तालिका से कोई भी कंस्ट्रक्टर पैरामीटर। यह वैश्विक रूप से लागू होता है और लाइब्रेरी कोड में **बदलने के लिए अनुशंसित नहीं** है; इसे बिना आर्ग्युमेंट्स के `set_default()` कॉल करने से मूल डिफ़ॉल्ट बहाल हो जाते हैं |

> **रिटर्न**: कुछ नहीं (यह उस एनिमेशन क्लास के कंस्ट्रक्टर डिफ़ॉल्ट को उसी स्थान पर संशोधित करता है)।

### `set_rate_func` (चेन्ड मेथड)

```python
def set_rate_func(self, rate_func: Callable[[float], float]) -> "Animation":
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `rate_func` | `Callable[[float], float]` | — | नया रेट फ़ंक्शन (जैसे `linear`)। यह `self` लौटाता है, इसलिए चेनिंग जारी रहती है |

> **रिटर्न**: `self` (यह `rate_func` को उसी स्थान पर बदलता है और स्वयं को लौटाता है)। `set_run_time` / `get_run_time` / `get_rate_func` / `set_name` / `is_introducer` / `is_remover` / `copy` जैसी चेन्ड मेथड्स RTM के अपने `Animation` पर लागू हैं (टेस्ट `tests/test_gap_wait_timeline.py`)।

#### उदाहरण: Animation के सामान्य कंस्ट्रक्टर पैरामीटर एक-एक करके

यह कंस्ट्रक्टर पैरामीटर को एक-एक करके स्पष्ट रूप से पास करता है: `run_time` / `lag_ratio` / `rate_func` / `reverse_rate_function` / `introducer` / `remover`, साथ ही `set_default` बल्क डिफ़ॉल्ट और `set_rate_func` चेन्ड मेथड।

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    YELLOW,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Rotate,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_01_Lifecycle_and_Common_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w / h / hidden
        win.scene = self                          # पैरामीटर win.scene

        title = Text("01-Animation lifecycle and common parameters", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— स्क्रीन पर सिग्नेचर: सभी एनिमेशन के साझा कंस्ट्रक्टर पैरामीटर ——
        s1 = Text("Animation(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,", font_size=28, color=GREY_B)
        s2 = Text("           reverse_rate_function=False, name=None, remover=False,", font_size=28, color=GREY_B)
        s3 = Text("           introducer=False, use_override=True)", font_size=28, color=GREY_B)
        sig = VGroup(s1, s2, s3).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.0)
        win.play(FadeIn(sig, shift=DOWN), run_time=0.5)

        # —— चरण 1: run_time + rate_func ——
        l1 = Text("Create(sq, run_time=1.4, rate_func=linear)", font_size=30, color=GREY_B)
        l1.next_to(sig, DOWN, buff=0.35)
        sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 3.4 + DOWN * 2.4)
        ci = Circle(radius=0.62, color=GREEN).set_fill(GREEN, 0.5).shift(DOWN * 2.4)
        tri = Triangle(color=ORANGE).scale(0.75).set_fill(ORANGE, 0.5).shift(RIGHT * 3.4 + DOWN * 2.4)
        win.play(FadeIn(l1, shift=DOWN), run_time=0.4)
        win.play(Create(sq, run_time=1.4, rate_func=linear))    # पैरामीटर run_time / rate_func

        # —— चरण 2: lag_ratio: ग्लिफ़ के अनुसार Write स्टैगर ——
        win.play(FadeOut(l1), run_time=0.3)
        l2 = Text("Write(txt, lag_ratio=0.5, run_time=1.6)", font_size=30, color=GREY_B)
        l2.next_to(sig, DOWN, buff=0.35)
        txt = Text("lag_ratio", font_size=40, color=YELLOW).shift(DOWN * 2.4)
        win.play(FadeIn(l2, shift=DOWN), run_time=0.4)
        win.play(Write(txt, lag_ratio=0.5, run_time=1.6))       # पैरामीटर lag_ratio (ग्लिफ़ एक-एक करके लिखे जाते हैं)
        win.play(FadeOut(VGroup(l2, txt)), run_time=0.3)

        # —— चरण 3: introducer / remover: दृश्य में प्रवेश/निर्गम के दो जीवनचक्र हुक ——
        l3 = Text("FadeIn(sq2, introducer=True) / FadeOut(sq2, remover=True)",
                  font_size=30, color=GREY_B).next_to(sig, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.5).shift(DOWN * 2.4)
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(FadeIn(sq2, introducer=True, shift=UP, run_time=0.9))   # पैरामीटर introducer
        win.play(Wait(0.3))
        win.play(FadeOut(sq2, remover=True, run_time=0.9))               # पैरामीटर remover

        # —— चरण 4: reverse_rate_function: रीवाइंड ——
        win.play(FadeOut(l3), run_time=0.3)
        l4 = Text("Rotate(tri, PI/2, reverse_rate_function=True)", font_size=30, color=GREY_B)
        l4.next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(l4, shift=DOWN), run_time=0.4)
        win.play(Rotate(tri, PI / 2, reverse_rate_function=True,
                        run_time=1.2, rate_func=linear))        # पैरामीटर reverse_rate_function (PI/2 से वापस 0 तक रीवाइंड करता है)
        win.play(FadeOut(l4), run_time=0.3)

        # —— चरण 5: set_default बल्क डिफ़ॉल्ट + set_rate_func चेन्ड मेथड ——
        l5 = Text("Rotate.set_default(run_time=1.2, rate_func=linear)", font_size=30, color=GREY_B)
        l6 = Text("  ->  win.play(Rotate(ci, PI/2))   # 1.2s linear from the defaults", font_size=28, color=GREY_B)
        l7 = Text("rot.set_rate_func(linear)  # chained method on RTM's Animation", font_size=28, color=GREY_B)
        sig5 = VGroup(l5, l6, l7).arrange(DOWN, buff=0.06).next_to(sig, DOWN, buff=0.35)
        win.play(FadeIn(sig5, shift=DOWN), run_time=0.4)
        Rotate.set_default(run_time=1.2, rate_func=linear)      # Animation.set_default(**kwargs)
        win.play(Rotate(ci, PI / 2))                            # पैरामीटर run_time=1.2 / rate_func=linear (डिफ़ॉल्ट से)
        Rotate.set_default()                                    # डिफ़ॉल्ट बहाल करने के लिए बिना आर्ग्युमेंट्स के कॉल किया गया
        rot = Rotate(ci, -PI / 2, run_time=0.8)
        rot.set_rate_func(linear)                               # मेथड set_rate_func
        win.play(rot)

        win.play(FadeOut(VGroup(title, sig, sq, ci, tri, sig5)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Lifecycle_and_Common_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Lifecycle-and-Common-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: यह शुरुआत में शीर्षक और पूरा `Animation(...)` सिग्नेचर लिखता है, फिर पाँच चरणों में प्रदर्शित करता है —

- ① `Create(sq, run_time=1.4, rate_func=linear)` — गैर-डिफ़ॉल्ट अवधि और स्थिर गति;
- ② `Write(txt, lag_ratio=0.5, run_time=1.6)` — ग्लिफ़ के अनुसार स्टैगर, अक्षर-दर-अक्षर लिखा गया;
- ③ `FadeIn(sq2, introducer=True)` / `FadeOut(sq2, remover=True)` — दृश्य में प्रवेश और निर्गम के दो हुक दिखाता है;
- ④ `Rotate(tri, PI/2, reverse_rate_function=True)` — अंतिम बिंदु से वापस घुमाता है;
- ⑤ `Rotate.set_default(run_time=1.2, rate_func=linear)` बाद वाले `Rotate(ci, PI/2)` को बिना किसी आर्ग्युमेंट के 1.2 सेकंड तक लीनियर चलाता है; अंत में `set_default()` डिफ़ॉल्ट बहाल करता है और `set_rate_func(linear)` तुलना के लिए रेट फ़ंक्शन को हाथ से बदलता है।

<video src="../../../en_US/03-Animations/Common/assets/RTM output/01-Lifecycle-and-Common-Parameters.mp4" controls width="560"></video>

> नोट:
>
> - `FadeOut` आंतरिक रूप से `remover=True` निश्चित करता है (पास करें या न करें, कोई अंतर नहीं)।
> - RTM में `FadeIn` का `introducer` **निश्चित नहीं** है: यह डिफ़ॉल्ट रूप से `False` है, और स्पष्ट `introducer=True` स्वीकार किया जाता है। "किसी भी एनिमेशन पर introducer/remover" प्रदर्शित करने के लिए इसे `Create` / कस्टम एनिमेशन को पास करना अधिक विश्वसनीय है।
> - `set_default` क्लास-स्तरीय वैश्विक स्विच है; उपयोग के बाद इसे बहाल करना याद रखें।

प्रदर्शित नहीं:

- `name` — केवल repr/रेंडर लॉग को प्रभावित करता है, छवि अपरिवर्तित रहती है;
- `suspend_mobject_updating` — वीडियो नहीं: बिना updater वाले mobject के साथ True/False समान छवि देते हैं;
- `use_override` — ओवरराइड तंत्र जुड़ा हुआ है (`override_animation` रजिस्ट्री + `animation_override_for` नेमस्पेस्स के पार समान-नाम फ़ॉलबैक, `use_override=False` मूल क्लास रखता है), फिर भी प्रदर्शित नहीं: इसके लिए कस्टम Mobject सबक्लास चाहिए, और कोई दृश्यमान पैरामीटर अंतर नहीं है;
- `set_run_time` / `set_name` / `get_run_time` / `get_rate_func` / `is_introducer` / `is_remover` / `copy` — लागू (टेस्ट `tests/test_gap_wait_timeline.py`), फिर भी प्रदर्शित नहीं: शुद्ध एट्रिब्यूट एक्सेस, कोई छवि अंतर नहीं।

---

इन्हें भी देखें: [play और wait पैरामीटर](02-play-and-wait-Parameters.md) · [.animate सिंटैक्स](03-animate-Syntax.md) · [Fade परिवार](../Fades/01-The-Fade-Family.md)