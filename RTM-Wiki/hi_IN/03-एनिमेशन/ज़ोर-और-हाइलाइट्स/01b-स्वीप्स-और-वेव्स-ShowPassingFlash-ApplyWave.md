# स्वीप्स और वेव्स (ShowPassingFlash, ApplyWave)

तीन "रनिंग-लाइट / व्यवधान" एनिमेशन: एक किरण जो किसी स्ट्रोक के साथ-साथ स्वीप करती है, और एक तरंग जो किसी ऑब्जेक्ट को पार करती है।

## पैरामीटर

### `ShowPassingFlash`

```python
ShowPassingFlash(mobject, time_width=0.1, run_time=1.0, remover=True, **kwargs)
```

प्रत्येक फ़्रेम में केवल एक छोटी "सरकती किरण" दिखाई देती है जो स्ट्रोक के साथ-साथ स्वीप करती है (न कि उसे धीरे-धीरे खींचा जाता है); समाप्त होने पर ऑब्जेक्ट को `remover` के अनुसार संभाला जाता है। किसी आउटलाइन या वक्र में "ऊर्जा प्रवाहित होने" का प्रभाव देने के लिए उपयुक्त। **इनहेरिट करता है** `ShowPassingFlash(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `VMobject` | — (आवश्यक) | वह सदिश ऑब्जेक्ट जिस पर स्वीप होता है |
| `time_width` | `float` | `0.1` | पूरे स्ट्रोक के अनुपात के रूप में किरण की लंबाई (`1` = एक पूरा स्ट्रोक, `2` = दोगुनी लंबी) |
| `run_time` | `float` | `1.0` | अवधि |
| `remover` | `bool` | `True` | समाप्त होने पर ऑब्जेक्ट को दृश्य से हटाना है या नहीं। 2026-10-16 से **`False` स्पष्ट रूप से पास किया जा सकता है** (पहले सदैव `True`): `False` देने पर ऑब्जेक्ट दृश्य में बना रहता है और उसका पूरा स्ट्रोक पुनर्स्थापित हो जाता है |
| `**kwargs` | … | — | `Animation` के सामान्य पैरामीटर (`rate_func`, `lag_ratio`, …) |

> **रिटर्न करता है**: एक `ShowPassingFlash` इंस्टेंस।

वन-लाइनर:

```python
win.play(ShowPassingFlash(RegularPolygon(5, color=DARK_GRAY).scale(2), time_width=0.5))
```

### `ShowPassingFlashWithThinningStrokeWidth`

```python
ShowPassingFlashWithThinningStrokeWidth(vmobject, n_segments=10, time_width=0.1, remover=True, **kwargs)
```

घटती स्ट्रोक चौड़ाई और घटती किरण चौड़ाई के साथ `n_segments` संख्या में `ShowPassingFlash` को एक साथ स्टैक करके चलाता है, जिससे एक ऐसा स्वीप बनता है जिसमें "धूमकेतु की पूँछ धीरे-धीरे पतली होती जाती है" (इस क्लास का **कोई docstring नहीं है**; यह स्रोत से जोड़कर लिखा गया है)। **इनहेरिट करता है** `ShowPassingFlashWithThinningStrokeWidth(AnimationGroup)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | — (आवश्यक) | वह सदिश ऑब्जेक्ट जिस पर स्वीप होता है |
| `n_segments` | `int` | `10` | सेगमेंट की संख्या |
| `time_width` | `float` | `0.1` | प्रारंभिक किरण चौड़ाई |
| `remover` | `bool` | `True` | समाप्त होने पर हटाना है या नहीं |
| `**kwargs` | … | — | प्रत्येक सेगमेंट के `ShowPassingFlash` को पास किए जाते हैं (पहले उसका `time_width` पॉप किया जाता है) |

> **रिटर्न करता है**: एक `ShowPassingFlashWithThinningStrokeWidth` इंस्टेंस।

वन-लाइनर:

```python
win.play(ShowPassingFlashWithThinningStrokeWidth(Circle(stroke_width=8), run_time=2))
```

### `ApplyWave`

```python
ApplyWave(mobject, direction=UP, amplitude=0.2, wave_func=smooth, time_width=1,
          ripples=1, run_time=2, **kwargs)
```

ऑब्जेक्ट पर **एक तरंग भेजता है**, जो समय-समय पर उसके बिंदु-समुच्चय को किसी दिशा में विस्थापित करती है और फिर उसे पुनर्स्थापित कर देती है (अंत में आकृति पूरी तरह बहाल हो जाती है); `ripples` शिखरों की संख्या नियंत्रित करता है, और `time_width` ऑब्जेक्ट की चौड़ाई के सापेक्ष तरंग की लंबाई नियंत्रित करता है। **इनहेरिट करता है** `ApplyWave(Animation)`।

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (आवश्यक) | वह ऑब्जेक्ट जिसे व्यवधान दिया जा रहा है |
| `direction` | `Vector3DLike` | `UP` | वह दिशा जिसमें तरंग बिंदुओं को धकेलती है (इसे सामान्यीकृत किया जाता है) |
| `amplitude` | `float` | `0.2` | अधिकतम विस्थापन |
| `wave_func` | `RateFunction` | `smooth` | एकल शिखर की आकृति-फ़ंक्शन |
| `time_width` | `float` | `1` | ऑब्जेक्ट की चौड़ाई के अनुपात के रूप में तरंग की लंबाई |
| `ripples` | `int` | `1` | तरंगों की संख्या |
| `run_time` | `float` | `2` | अवधि |
| `**kwargs` | … | — | `Animation` के सामान्य पैरामीटर। RTM के अपने `ApplyWave` में **`apply_function_kwargs` नहीं है** (यह `Homotopy` का सबक्लास नहीं है, इसलिए वह kwarg `**kwargs` द्वारा निगल लिया जाता है और उसका कोई प्रभाव नहीं होता) |

> **रिटर्न करता है**: एक `ApplyWave` इंस्टेंस।

वन-लाइनर:

```python
win.play(ApplyWave(Tex("WaveWaveWave").scale(2), ripples=3, amplitude=0.3))
```

#### उदाहरण: ShowPassingFlash / पतली होती धूमकेतु-पूँछ / ApplyWave का एक-एक करके प्रदर्शन

पेज क्लिप में ShowPassingFlash → ShowPassingFlashWithThinningStrokeWidth → ApplyWave इसी क्रम में प्रदर्शित होते हैं, प्रत्येक एक-एक सेगमेंट में, और स्क्रीन पर हर पैरामीटर लेबल किया गया है।

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    YELLOW,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    RegularPolygon,
    Scene,
    ShowPassingFlashWithThinningStrokeWidth,
    Text,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    ApplyWave,
    FadeIn,
    FadeOut,
    ShowPassingFlash,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  फ़ाइल के अंत में __main__ द्वारा उपयोग किया जाता है


class Page_01b_Sweeps_and_Waves(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # पैरामीटर w=1280 / h=720 / hidden=True
        win.scene = self                          # पैरामीटर win.scene

        title = Text("ShowPassingFlash / ApplyWave",
                     font_size=36, color=GREEN).to_edge(UP)   #title में केवल ASCII है: दोनों इंजनों में फ़ॉन्ट फ़ॉलबैक विश्वसनीय रहता है
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: ShowPassingFlash(mobject, time_width, **kwargs) ——
        sig1 = Text("ShowPassingFlash(poly, time_width=0.5, run_time=2.5)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        poly = RegularPolygon(5, color=DARK_GRAY).scale(1.6).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlash(
                poly,                                    # पैरामीटर mobject ✓
                time_width=0.5,                          # पैरामीटर time_width=0.5 ✓ (डिफ़ॉल्ट 0.1: किरण पूरे स्ट्रोक का 50% ढकती है)
                run_time=2.5,                            # पैरामीटर **kwargs(run_time) ✓
            ),
            run_time=2.5,
        )
        # RTM के संस्करण में remover का डिफ़ॉल्ट True है, समाप्त होने पर mobject दृश्य से हट जाता है, इसलिए पेंटागन को दोबारा FadeOut नहीं किया गया
        #(2026-10-16 से remover को स्पष्ट रूप से False पास किया जा सकता है, जिससे ऑब्जेक्ट दृश्य में बना रहता है)।
        win.play(FadeOut(sig1), run_time=1.0)

        # —— चरण 2: ShowPassingFlashWithThinningStrokeWidth(
        #                vmobject, n_segments, time_width, remover, **kwargs) ——
        s2a = Text("ShowPassingFlashWithThinningStrokeWidth(", font_size=28, color=GREY_B)
        s2b = Text("    ring, n_segments=12, time_width=0.15,", font_size=28, color=GREY_B)
        s2c = Text("    remover=True, run_time=2.9)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        ring = Circle(radius=1.2, stroke_width=10, color=BLUE).next_to(sig2, DOWN, buff=0.6)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            ShowPassingFlashWithThinningStrokeWidth(
                ring,                                    # पैरामीटर vmobject ✓
                n_segments=12,                           # पैरामीटर n_segments=12 ✓ (डिफ़ॉल्ट 10)
                time_width=0.15,                         # पैरामीटर time_width=0.15 ✓ (डिफ़ॉल्ट 0.1)
                remover=True,                            # पैरामीटर remover=True ✓ (डिफ़ॉल्ट, स्पष्ट रूप से पास किया गया)
                run_time=2.9,                            # पैरामीटर **kwargs(run_time) ✓
            ),
            run_time=2.9,
        )
        win.play(FadeOut(sig2), FadeOut(ring), run_time=1.0)

        # —— चरण 3: ApplyWave(mobject, direction, amplitude, wave_func,
        #                      time_width, ripples, run_time) ——
        s3a = Text("ApplyWave(txt, direction=UP, amplitude=0.35,", font_size=30, color=GREY_B)
        s3b = Text("           wave_func=smooth, time_width=1,", font_size=30, color=GREY_B)
        s3c = Text("           ripples=3, run_time=3.2)", font_size=30, color=GREY_B)
        sig3 = VGroup(s3a, s3b, s3c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        wtxt = Text("WaveWaveWave", font_size=46, color=YELLOW).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        win.play(
            ApplyWave(
                wtxt,                                    # पैरामीटर mobject ✓
                direction=UP,                            # पैरामीटर direction=UP ✓ (स्पष्ट: वह दिशा जिसमें तरंग धकेलती है)
                amplitude=0.35,                          # पैरामीटर amplitude=0.35 ✓ (डिफ़ॉल्ट 0.2)
                wave_func=smooth,                        # पैरामीटर wave_func=smooth ✓ (एकल शिखर की आकृति)
                time_width=1,                            # पैरामीटर time_width=1 ✓ (तरंग-लंबाई का अनुपात)
                ripples=3,                               # पैरामीटर ripples=3 ✓ (डिफ़ॉल्ट 1)
                run_time=3.2,                              # पैरामीटर run_time=2 ✓
            ),
        )
        win.play(FadeOut(sig3), FadeOut(wtxt), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Sweeps_and_Waves,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Sweeps-and-Waves.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: पहले शीर्षक लिखता है, फिर तीन सेगमेंट प्रदर्शित करता है।

- सेगमेंट 1: एक गहरे-धूसर रंग का पेंटागन; `ShowPassingFlash` एक ऐसी किरण स्वीप करता है जो पूरे स्ट्रोक का 50% ढकती है, और उसके किनारों पर एक बार घूमती है (1.6 s)।
- सेगमेंट 2: एक नीली रिंग; `ShowPassingFlashWithThinningStrokeWidth` घटती स्ट्रोक चौड़ाई वाले 12 स्वीप स्टैक करके "पतली होती धूमकेतु-पूँछ" बनाता है।
- सेगमेंट 3: पीला टेक्स्ट "WaveWaveWave"; `ApplyWave` नीचे से ऊपर की ओर उस पर 3 शिखर भेजता है, और समाप्त होने पर आकृति पूरी तरह बहाल हो जाती है।

प्रत्येक सेगमेंट समाप्त होने पर मंच साफ़ करता है; अंत में विंडो बंद हो जाती है।

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01b-Sweeps-and-Waves.mp4" controls width="560"></video>

> नोट:
>
> - `ShowPassingFlash` का `remover` डिफ़ॉल्ट रूप से `True` है (बैकवर्ड संगतता के लिए): समाप्त होने पर ऑब्जेक्ट **दृश्य से हटा दिया जाता है** (उदाहरण डिफ़ॉल्ट का उपयोग करता है, इसलिए पेंटागन को दोबारा `FadeOut` नहीं किया गया); स्पष्ट रूप से `remover=False` देने पर ऑब्जेक्ट दृश्य में बना रहता है और उसका पूरा स्ट्रोक पुनर्स्थापित हो जाता है (`_restore_full_stroke`)।
> - `ApplyWave` के `time_width`/`ripples` दोनों ऑब्जेक्ट की **चौड़ाई** के सापेक्ष हैं; किसी चौड़े ऑब्जेक्ट पर वही पैरामीटर उपयोग करें तो तरंग अधिक सपाट हो जाती है।

प्रदर्शित नहीं: समाप्त होने के बाद `ShowPassingFlash` का "पूरा स्ट्रोक पुनर्स्थापित करने" (`remover=False`) का व्यवहार — यह जोड़ा गया है (`remover` पैरामीटर 2026-10-16 को पूरा किया गया, परीक्षण `tests/test_gap_indication_fade.py`): `remover=True` (डिफ़ॉल्ट) के साथ `clean_up_from_scene` पेंटागन को दृश्य से हटा देता है; उदाहरण केवल स्वीप को ही प्रदर्शित करता है, इसलिए इस पेज में `remover=False` का कोई वीडियो अभी नहीं है।
इन्हें भी देखें: [Indicate और Flash](01-Indicate-और-Flash-Indicate-Flash-Blink.md), [Circumscribe और Focus](02-परिक्रमा-और-फ़ोकस-Circumscribe-FocusOn-Wiggle.md), [Transform Core](../रूपांतरण/01-ट्रांसफ़ॉर्म-कोर-A-को-B-में-बदलें.md)
