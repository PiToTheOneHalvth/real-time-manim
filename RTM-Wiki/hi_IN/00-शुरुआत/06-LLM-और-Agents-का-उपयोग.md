# LLM और Agents का उपयोग

real-time-manim एक नया प्रोजेक्ट है: सामान्य-उद्देश्य वाले LLM (ChatGPT, Claude, आदि) के प्रशिक्षण डेटा में इसके बारे में लगभग कुछ भी नहीं है — लेकिन RTM स्वयं **ManimCE का डेटा मॉडल + एक Vulkan विंडो** है, इसलिए जो मॉडल ManimCE लिख सकता है, वह पहले से ही 90% काम जानता है। जो चीज़ छूट रही है वह केवल RTM शेल है। यह पेज आपको सिखाता है कि वह शेल मॉडल को कैसे दें: सही कॉन्टेक्स्ट के साथ, वह जो RTM कोड लिखता है वह आमतौर पर पहली बार में ही चल जाता है।

## 1. आपका मॉडल क्या जानता है और क्या नहीं

| यह पहले से जानता है | यह नहीं जानता (RTM-विशिष्ट) |
| --- | --- |
| सभी ManimCE क्लास, एनिमेशन, रंग (RTM में ManimCE 0.21.0 बंडल है — namespace बिल्कुल वही है) | विंडो लेयर: `MLWindow`, `win.play`, `win.scene`, `win.close` |
| Python लिखना, traceback पढ़ना | RTM में **कोई manim CLI नहीं** है — आप `fast_record_scene` से रेंडर करते हैं |
| सामान्य Manim ट्यूटोरियल में जो कुछ भी है | RTM के नियम: निश्चित 1920×1080@60, Vulkan, typst राउटिंग |

मूल बात: **इसे ManimCE दोबारा सीखने पर मजबूर न करें — केवल RTM लेयर भरें**। यह रही वह लेयर।

## 2. इसे यह कॉन्टेक्स्ट ब्लॉक पेस्ट करें

किसी भी मॉडल के लिए (वेब चैट, Claude Code, Codex — सभी काम करते हैं), पहले अनुरोध से पहले यह ब्लॉक पेस्ट करें। अंग्रेज़ी अनुशंसित है — agent-facing संदर्भ दस्तावेज़ अंग्रेज़ी में हैं:

```text
You are writing real-time-manim (RTM) code. RTM is a Vulkan real-time rendering
backend for ManimCE: it bundles ManimCE 0.21.0 and re-exports the whole namespace,
so every ManimCE class/animation works — but the driving layer is different.

Hard facts (do not contradict these):
- Import name: real_time_manim (underscores). Never write real-time-manim (the
  pip package name, hyphens) in an import. Always import real_time_manim first.
- There is NO manim CLI. Render from Python:
    fast_record_scene(SceneClass, "out.mp4")   # offline, no window, frame-exact
    record_scene(SceneClass, "out.mp4")        # visible window, wall-clock
- Every scene must create an MLWindow inside construct():
    win = MLWindow(1920, 1080)   # size is force-corrected to 1920x1080
    win.scene = self           # REQUIRED binding
    win.play(...)              # playback goes through the window, not self.play
    win.close()                # REQUIRED, or nothing is flushed
- Output is fixed at 1920x1080 @ 60 fps: no -ql/-qm quality flags, no --fps,
  no transparent output, manim.cfg is mostly not read.
- MathTex compiles via Typst when the typst extra is installed (no LaTeX needed);
  Tex always needs LaTeX.
- Reference (read before coding, in this order): RTM-Wiki/agent/README.md first,
  then the domain file (runtime, scene-camera, mobject, animation-transform,
  animation-motion, geometry, text, coords-charts, three-d, graph-vector, utils),
  then gotchas.md for errors, patterns.md for recipes.
```

### व्याख्या

- पहली पंक्ति RTM–ManimCE संबंध स्थापित करती है: मॉडल RTM को किसी अज्ञात लाइब्रेरी के रूप में नहीं, बल्कि "जो स्टैक वह पहले से जानता है + एक विंडो लेयर" के रूप में देखता है;
- "Hard facts" सभी कठोर बाधाएँ हैं (देखें [रिकॉर्डिंग विधियाँ](03-रिकॉर्डिंग-के-तरीके.md) और प्रत्येक अध्याय की पैरामीटर तालिकाएँ) — इनके साथ, मॉडल कोई अनुपस्थित `manim -qh` गढ़ेगा नहीं;
- अंतिम पैराग्राफ़ एक पठन-सूची है: कोडिंग से पहले संदर्भ पढ़ना trial-and-error से बेहतर है।

## 3. इसे agent wiki की ओर इंगित करें

रेपो में एक पूरा **agent-facing संक्षिप्त संदर्भ** है: `RTM-Wiki/agent/`, 14 फ़ाइलें जो अध्याय 00–08 सभी को कवर करती हैं, साथ ही एक error catalog और recipes:

| फ़ाइल | विषय |
| --- | --- |
| `README.md` | अवलोकन: तथ्य, कठोर बाधाएँ, एंट्री पॉइंट, निष्पादन मोड, पठन क्रम (**इसे पहले पढ़ें**) |
| `runtime.md` | इंस्टॉल, रन, MLWindow, रिकॉर्डिंग, मनमाने फ़्रेम, Timeline |
| `scene-camera.md` | Scene जीवनचक्र, play/wait, स्क्रीन पर जोड़ना, विशेष scenes, कैमरा, config |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | डोमेन संदर्भ (इस मैनुअल के अध्याय 01–08 के अनुरूप) |
| `gotchas.md` | Error catalog: त्रुटि → कारण → समाधान (डीबग करने से पहले पढ़ें) |
| `patterns.md` | कॉपी-पेस्ट करने योग्य recipes: scene skeletons, updaters, कैमरा, 3D, charts… |

इसे देने के दो तरीके:

1. **Agent रेपो के अंदर चलता है** (Claude Code / Codex / Hermes): कुछ न करें — रेपो-रूट का `AGENTS.md` उन्हें स्वतः `RTM-Wiki/agent/README.md` पर भेज देता है;
2. **वेब चैट**: यह रेपो नहीं पढ़ सकता; अनुभाग 2 का ब्लॉक पर्याप्त है। और अधिक के लिए, उसके बाद पूरा `agent/README.md` पेस्ट कर दें।

## 4. न्यूनतम scene skeleton

Agent से कहें कि शुरू से लिखने के बजाय इस skeleton से शुरू करे:

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # एक RTM विंडो बनाएँ (आकार बलपूर्वक 1920x1080 कर दिया जाता है)
        win.scene = self   # scene को विंडो से बाइंड करें (आवश्यक)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # 1 सेकंड में वर्ग बनाएँ
        win.play(Wait(0.5))   # 0.5 सेकंड प्रतीक्षा करें
        win.close()   # विंडो बंद करें (आवश्यक, अन्यथा कुछ भी फ़्लश नहीं होगा)

fast_record_scene(MyScene, "out.mp4")# प्रोजेक्ट डायरेक्टरी में out.mp4 पर एक्सपोर्ट करें
```

### व्याख्या

- Skeleton में चार चीज़ें हैं: **विंडो बनाएँ, scene बाइंड करें, play करें, बंद करें** — `win.scene = self` के बिना, `play` तुरंत त्रुटि देता है; `win.close()` के बिना, फ़ाइल खाली रह सकती है;
- `fast_record_scene` ऑफ़लाइन रेंडर करता है: कोई विंडो नहीं, frame-exact, प्रति रन कुछ सेकंड (देखें [रिकॉर्डिंग विधियाँ](03-रिकॉर्डिंग-के-तरीके.md))।

## 5. Agents जो सामान्य गलतियाँ करते हैं

| इसने लिखा | आपको क्या दिखेगा | इसे यह बताएँ |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTM में कोई CLI नहीं है; `fast_record_scene(Hello, "out.mp4")` का उपयोग करें |
| `from manim import *` / `import manimlib` | `RuntimeWarning` (बाहरी कॉपी से class identities) | हमेशा पहले `import real_time_manim` करें |
| `import real-time-manim` | `SyntaxError` | import नाम `real_time_manim` है (underscores) |
| `win.scene = self` भूल गया | `RuntimeError: win.play() called before the scene was bound...` | इसे `construct` के अंदर बाइंड करें |
| `win.close()` भूल गया | खाली/अपूर्ण आउटपुट फ़ाइल | अंत में `win.close()` कॉल करें |
| `win.play` को सीधा Mobject दिया | `TypeError: Unexpected argument ... passed to MLWindow.play()` | इसे `FadeIn`/`Create`/`Write` में लपेटें |
| `-ql` / `--fps 30` / `-t` flags | इनका अस्तित्व ही नहीं है | आउटपुट निश्चित रूप से 1920×1080@60 है, केवल एक ही quality |
| कोई अनुपस्थित RTM API गढ़ दिया | `AttributeError` | पहले उसे मिलती-जुलती `RTM-Wiki/agent/` फ़ाइल पढ़ने दें, या सोर्स में grep करें |

## 6. वर्कफ़्लो: इसे स्वयं कोड चलाने दें

`fast_record_scene` कोई विंडो नहीं खोलता और सेकंडों में रेंडर करता है, इसलिए "लिखो → चलाओ → त्रुटि पढ़ो → ठीक करो" का चक्र बहुत तेज़ है:

1. अनुभाग 2 का ब्लॉक + अपना अनुरोध पेस्ट करें (जो agent रेपो पढ़ सकता है उसे पहले `AGENTS.md` पढ़ना चाहिए);
2. उसे स्वयं `python xxx.py` चलाने दें (Claude Code / Codex कमांड चला सकते हैं);
3. अगर यह विफल हो, तो traceback ज्यों का त्यों वापस पेस्ट करें — यह उसे पढ़ सकता है, और `gotchas.md` की प्रविष्टियाँ मेल खाएँगी;
4. वेब चैट कोड नहीं चला सकता: आप इसे चलाएँ और traceback वापस पेस्ट करें — वही प्रभाव।

---

इन्हें भी देखें: [इंस्टॉलेशन](01-इंस्टॉलेशन.md) · [क्विकस्टार्ट](02-क्विकस्टार्ट.md) · [रिकॉर्डिंग विधियाँ](03-रिकॉर्डिंग-के-तरीके.md) · [ManimCE उपयोगकर्ता गाइड](04-ManimCE-उपयोगकर्ता-गाइड.md)