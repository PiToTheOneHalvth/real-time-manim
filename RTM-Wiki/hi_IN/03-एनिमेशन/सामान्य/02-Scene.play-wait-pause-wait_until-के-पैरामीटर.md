# Scene.play / wait / pause / wait_until के पैरामीटर

वह प्रवेश-बिंदु जो हर एनीमेशन को चलाता है। RTM का scene manim के renderer का उपयोग नहीं करता; प्लेबैक एक समान रूप से `win.play(...)` लिखा जाता है, और प्रतीक्षा के लिए अनुशंसित रूप `win.play(Wait(...))` है।

## पैरामीटर

### `Scene.play` (RTM रूप: `win.play(...)`)

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `*anims` | `Animation` / `.animate` builder | — | **कई एनीमेशन ऑब्जेक्ट** हो सकते हैं (समानांतर में चलते हैं, कुल अवधि = सबसे बड़ा `run_time`), या एक `.animate` builder। **स्वीकार नहीं करता** किसी नंगी मेथड को (`win.play(sq.shift, RIGHT)` `TypeError` देता है), और न ही किसी नंगे mobject को |
| `subcaption` | `str \| None` | `None` | play-स्तरीय subcaption: RTM का `win.play` subcaption टेक्स्ट को मेमोरी में एकत्र करता है, `subcaption_duration` के साथ जोड़ा जाता है; रिकॉर्डिंग समाप्त होने पर `export_srt()` mp4 के बगल में स्वतः एक `.srt` लिखता है ([Subcaptions and sound](../../01-दृश्य-और-कैमरे/दृश्य/04-अनुभाग-उपकैप्शन-और-ध्वनि.md) में प्रदर्शन)। सीधे `Scene.add_subcaption` कॉल करने पर वही स्टोर लिखा जाता है और वह भी `.srt` में पहुँचता है (समीक्षित 2026-10-19, `tests/test_wiki_marked_gaps.py`) |
| `subcaption_duration` | `float \| None` | `None` | प्रत्येक subcaption कितने सेकंड रुकता है (`subcaption` के साथ उपयोग; इस पृष्ठ पर कोई वीडियो नहीं) |
| `subcaption_offset` | `float` | `0` | एनीमेशन प्रारंभ के सापेक्ष सेकंडों में subcaption ऑफ़सेट (ऊपर जैसा ही) |
| `**kwargs` | `Any` | — | वे कीवर्ड जो प्रभावी होते हैं: `run_time=` इस play की **हर** एनीमेशन की अवधि को ओवरराइड करता है, `rate_func=` रेट कर्व को ओवरराइड करता है (प्रत्येक एनीमेशन इंस्टेंस पर setattr), और `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=` (2026-10-17 से; manim का `apply_*` `play(...)` के माध्यम से arc कोण का प्रसार करता है)। अन्य कीवर्ड (जैसे play-स्तरीय `lag_ratio=`) **समर्थित नहीं** हैं: अब वे स्पष्ट चेतावनी प्रिंट करते हैं (अपरिचित आइटम + "RTM does not support this parameter" सूचीबद्ध करते हुए) बजाय चुपचाप निगले जाने के; staggering एनीमेशन कंस्ट्रक्टर पर या `AnimationGroup` पर लिखें |

> **रिटर्न**: कुछ नहीं। मुख्य बात: एक `play` की कुल अवधि = `max(anim.run_time)`; आप एक साथ एक सूची/जनरेटर चला सकते हैं: `win.play(*[FadeIn(m) for m in mobs])`.

### `Wait` / `Scene.wait`

```python
# RTM का wait एनीमेशन (real_time_manim.vulkan_bind से आयातित); manim के Wait जैसे ही पैरामीटर
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | सेकंडों में प्रतीक्षा अवधि। **क्या पास किया जा सकता है**: कोई भी धनात्मक संख्या; अनुशंसित रूप `win.play(Wait(1.2))` है, और `Scene.wait(1.2)` समतुल्य है (आंतरिक रूप से यह एक `Wait` चलाता है) |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | हर फ़्रेम पर मूल्यांकित: प्रत्येक फ़्रेम खींचे जाने के बाद एक बार कॉल किया जाता है; सत्य होने पर प्रतीक्षा जल्दी समाप्त हो जाती है। `frozen_frame=True` के साथ परस्पर अपवर्जी; दोनों देने पर `ValueError` फेंकता है। देखें [Play and wait (Scene chapter)](../../01-दृश्य-और-कैमरे/दृश्य/03-play-और-wait-play-wait-परिवार.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = प्रतीक्षा के दौरान updater बिल्कुल नहीं चलाए जाते और छवि स्थिर रहती है; `False` = यह सामान्य रूप से फ़्रेम-दर-फ़्रेम आगे बढ़ता है; `None` (डिफ़ॉल्ट) स्वतः तय करता है — जब कोई updater न हो तो स्थिर करता है, अन्यथा आगे बढ़ता है |

> **रिटर्न**: कुछ नहीं।

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| पैरामीटर | प्रकार | डिफ़ॉल्ट | विवरण |
| --- | --- | --- | --- |
| `duration` (pause) | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`: एक बाध्य स्थिर-फ़्रेम विराम जिसके दौरान updater नहीं चलाए जाते और छवि स्थिर रहती है |
| `stop_condition` (wait_until) | `Callable[[], bool]` | — | हर फ़्रेम पर मूल्यांकित; जब शर्त सत्य होती है तो प्रतीक्षा तुरंत समाप्त हो जाती है (`max_time` तक पहुँचे बिना)। यह केवल फ़ॉरवर्ड प्लेबैक के दौरान प्रभावी होता है; रैंडम-एक्सेस फ़्रेम निष्कर्षण अभी भी पूरी अवधि रेंडर करता है |
| `max_time` | `float` | `60` | प्रतीक्षा की ऊपरी सीमा; यदि `stop_condition` जल्दी सत्य हो जाती है तो यह इस अवधि तक नहीं पहुँचती |

> **रिटर्न**: कुछ नहीं।

#### उदाहरण: win.play के समानांतर/ओवरराइड पैरामीटर और Wait

एक `play` कई एनीमेशन चलाता है; play-स्तरीय `run_time=1.6` / `rate_func=linear` बारी-बारी से प्रत्येक एनीमेशन पर setattr किए जाते हैं; फिर एक सूची `win.play(*[FadeIn(m) for m in dots])` से अनपैक की जाती है। अंत में `win.play(Wait(1.2))` 1.2 सेकंड तक स्थिर रखता है।

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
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
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play_and_wait_Parameters(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("02-Scene.play / wait parameters (win.play equivalent)", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # —— चरण 1: एक play में कई एनीमेशन + play-स्तरीय run_time / rate_func ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=2.5, rate_func=linear)   # setattr on each", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.9)
        win.play(
            Create(sq),                          # param *anims: Create
            FadeIn(ci, scale=0.5),               # param *anims: FadeIn(scale)
            run_time=2.5,                        # param **kwargs: run_time (दोनों एनीमेशन 3.9s तक खींचे गए)
            rate_func=linear,                    # param **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.9)

        # —— चरण 2: सूची अनपैक करना: win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.9)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # param *anims (सूची/जनरेटर अनपैक)
        win.play(Wait(0.9))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.9)

        # —— चरण 3: Wait(duration): ≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(2.0))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("still for 1.2 seconds", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.9)
        win.play(Wait(2.0))                                        # param duration=1.2
        win.play(Wait(0.9))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=1.2)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play_and_wait_Parameters,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play-and-wait-Parameters.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

यह कोड क्या करता है: तीन चरण —

- ① एक `win.play` एक ही समय में `Create(sq)` और `FadeIn(ci, scale=0.5)` करता है, और play-स्तरीय `run_time=1.6, rate_func=linear` दोनों एनीमेशन को स्थिर गति से 1.6 सेकंड तक खींचता है (प्रत्येक पर setattr का प्रभाव);
- ② एक सूची अनपैक करना छह रंगीन बिंदुओं को एक साथ फ़ेड-इन करता है (`*anims` एक जनरेटर/सूची स्वीकार करता है);
- ③ एक त्रिभुज और एक "still for 1.2 seconds" लेबल रखे जाते हैं, और `win.play(Wait(1.2))` पूरे 1.2 सेकंड प्रतीक्षा करता है, छवि बिल्कुल भी नहीं हिलती।

<video src="../../../en_US/03-Animations/Common/assets/RTM output/02-play-and-wait-Parameters.mp4" controls width="560"></video>

> नोट: `win.play(...)` के कीवर्ड में, `run_time` / `rate_func` प्रभावी होते हैं, और `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` भी (2026-10-17 से; manim का `apply_*` इन्हें arc कोण पास करने के लिए उपयोग करता है)। अन्य कीवर्ड स्पष्ट "RTM does not support this parameter" चेतावनी प्रिंट करते हैं (अब चुपचाप निगले नहीं जाते) — यदि आपको चेतावनी दिखे, तो जाँचें कि क्या आपने इसे गलती से play स्तर पर लिखा है।
>
> `real_time_manim.vulkan_bind` से `Wait` का उपयोग करें, manim के `Wait` का नहीं।

> **2026-10-16 अपडेट**:
>
> - तीनों play-स्तरीय `subcaption` पैरामीटर जोड़े गए हैं (इन-मेमोरी संग्रह + `export_srt()`, जो रिकॉर्डिंग समाप्त होने पर mp4 के बगल में `.srt` लिखता है; सीधे `Scene.add_subcaption` कॉल करने पर वही स्टोर लिखा जाता है, समीक्षित 2026-10-19);
> - अपरिचित play-स्तरीय कीवर्ड अब चुपचाप अनदेखा होने के बजाय स्पष्ट चेतावनी प्रिंट करते हैं;
> - `Scene.pause` (= `wait(..., frozen_frame=True)`, एक वास्तविक स्थिर फ़्रेम) और `Scene.wait_until` (शर्त हर फ़्रेम पर मूल्यांकित होती है और सत्य होने पर काट देती है) दोनों लागू किए गए हैं।

प्रदर्शित नहीं:

- `subcaption` / `subcaption_duration` / `subcaption_offset` — तीनों play-स्तरीय पैरामीटर समर्थित हैं (इन-मेमोरी संग्रह + `export_srt`, जो रिकॉर्डिंग समाप्त होने पर mp4 के बगल में `.srt` लिखता है), यहाँ प्रदर्शित नहीं; देखें [Subcaptions and sound](../../01-दृश्य-और-कैमरे/दृश्य/04-अनुभाग-उपकैप्शन-और-ध्वनि.md); सीधे `Scene.add_subcaption` कॉल करने पर वही स्टोर लिखा जाता है (समीक्षित 2026-10-19);
- `Scene.pause` / `Scene.wait_until` और `Wait` के `stop_condition` / `frozen_frame` — समर्थित, यहाँ प्रदर्शित नहीं; देखें [Play and wait (Scene chapter)](../../01-दृश्य-और-कैमरे/दृश्य/03-play-और-wait-play-wait-परिवार.md);
- play-स्तरीय `lag_ratio` — कोई वीडियो नहीं: RTM का `win.play` कीवर्ड `run_time` / `rate_func` को ओवरराइड करता है (और 2026-10-17 से `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`); गलती से पास करने पर "RTM does not support this parameter" चेतावनी प्रिंट होती है (अब चुप नहीं), और staggering एनीमेशन कंस्ट्रक्टर पर या `AnimationGroup` पर ही लिखा जाना चाहिए।

---

इन्हें भी देखें: [Lifecycle and common parameters](01-एनिमेशन-जीवनचक्र-और-सामान्य-कंस्ट्रक्टर-पैरामीटर.md) · [.animate syntax](03-animate-सिंटैक्स-और-generate_target-MoveToTarget.md) · [Play and wait (Scene chapter)](../../01-दृश्य-और-कैमरे/दृश्य/03-play-और-wait-play-wait-परिवार.md)
