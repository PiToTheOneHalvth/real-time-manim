> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · **हिन्दी** · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 टाइमलाइन और फ़्रेम एड्रेसिंग

## टाइमलाइन क्यों

पारंपरिक Manim में `Scene.play` असली समय के साथ फ़्रेम-दर-फ़्रेम बढ़ता है, जबकि `Mobject` अपनी जगह ही बदलते रहते हैं। Nवें फ़्रेम पर कूदने का मतलब 0 से दोहराना — इसीलिए रिकॉर्डिंग, प्रीव्यू और समानांतर काम धीमे हो जाते हैं।

RTM का `Timeline` दृश्य को एक वैश्विक समय-अक्ष पर एनिमेशन प्रविष्टियों के रूप में दिखाता है:

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # 1.5s का फ़्रेम, सीधे
```

शर्त यह है कि `interpolate(alpha)` **alpha का शुद्ध फलन** हो: `begin()` शुरू/अंत की प्रतियाँ पकड़ लेता है, उसके बाद कोई भी alpha स्थिति दोबारा गिन सकता है।

## डेटा संरचना

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: आखिरी प्रविष्टि का start + run_time
  _prepared: finalize() के बाद True
  _baseline: दृश्य की लिखी हुई स्थिति का स्नैपशॉट (केवल staggered schedule को चाहिए)
  _start_snapshots: हर एनिमेशन के begin पर की स्थिति
  _frozen_windows: CE के freeze_current_frame की [start, end) सीमाएँ
```

## finalize()

`finalize()` एक बार चलता है, और क्रम मायने रखता है:

1. **फ़ैसला: baseline चाहिए या नहीं** — अगर प्रविष्टियाँ सब 0 से नहीं शुरू होतीं (`FrameServer` / `jobs=N` की वैश्विक टाइमलाइन), पहले `scene.mobjects` की पूरी स्थिति का स्नैपशॉट लो।
2. प्रविष्टियों का **start के चढ़ते क्रम में** `begin()`; हर एक से पहले पिछली अपनी start तक बढ़ाओ, ताकि जंजीबद्ध एनिमेशन (A खत्म, B शुरू) में B A का अंतिम रूप देखे, दृश्य की प्रारंभिक स्थिति नहीं।
3. हर एनिमेशन का start snapshot दर्ज करो, ताकि seek "अभी शुरू नहीं हुई" स्थिति में लौटा सके।
4. `Wait` की frozen/stepped सेमैंटिक्स सुलझाओ और `_frozen_windows` बनाओ।

baseline #122 का सुधार है: `begin()` कभी `interpolate(0)` बुलाकर दूसरों के mobjects पर लिख सकता है; baseline न हो तो ये लेखन सारी पुरानी फ़्रेमें दूषित कर देते हैं।

## evaluate(t)

`evaluate(t)` सिर्फ़ दृश्य की स्थिति बदलता है; कभी ड्रॉ नहीं करता:

- **पहली बार / आगे की ओर**: दृश्य में पिछली फ़्रेम की स्थिति पहले से है; बस शुरू हो चुकी प्रविष्टियाँ शुरू-क्रम में आगे बढ़ाओ।
- **पीछे की ओर seek / पहला staggered कदम**: पहले baseline लौटाओ, फिर "अभी शुरू नहीं हुई" प्रविष्टियों को उनके start snapshots पर वापस रखो (start के उलटे क्रम में, ताकि सबसे पुरानी सबसे अंत में लिखी जाए)।
- **frozen window**: अपडेटर मत चलाओ; तस्वीर जमी रहती है, पर `_last_t` बढ़ता रहता है और सीमा के बाद पहले फ़्रेम को पिछला dt मिलता है।
- **अपडेटर**: `drive_animation_updaters` पहले एनिमेशन की अपनी प्रति आगे बढ़ाता है, फिर mobjects को interpolate करता है — CE की `Scene.update_to_time` से मेल खाते हुए।
- **finish हुक**: `finish_hooks=True` पर प्रविष्टि खत्म होने के बाद एक बार `finish()` चलाती है फिर अंतिम स्थिति पकड़ लेती है, ताकि `Blink` जैसी चीज़ें उलटी interpolate न हों।

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # दृश्य की स्थिति बदलो
  ├─ sync(scene)          # उस स्थिति को native कमांडों में क़तार में डालो
  ├─ tick()               # command buffer रिकॉर्ड, submit, present
  └─ request_readback()   # वैकल्पिक: present से पहले यह फ़्रेम staging में कॉपी
```

क्रम उलटा नहीं हो सकता: `tick` जिस फ़्रेम को ड्रॉ करे, उसका `t` वाली स्थिति `sync` पहले क़तार में डाल चुका हो। शुरुआती इम्प्लिमेंटेशन में यह उलटा था, और `render_at(t)` के बाद readback पिछला फ़्रेम लौटाता था।

## frame_times(fps)

`Timeline.frame_times` समय-सूची **हर play की स्थानीय फ़्रेम-ग्रिड** से बनाता है:

- एक जैसे `start` वाली प्रविष्टियाँ एक समूह बनाती हैं;
- हर समूह CE की फ़्रेम-गिनति नियम (`ce_frame_count`) से;
- frozen wait `int()` से गिनते हैं, ताकि `round(duration*fps)` एकल-फ़्रेम प्लेबैक से कभी बहस न करे।

इससे फ़्रेम-संख्या `FramePreview`, `FrameServer`, `record_mp4` और समानांतर workers — सब जगह एक ही मतलब रखती है।

## FrameServer

```python
fs = FrameServer(MyScene)      # एक construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # रेंडर + readback
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` डिफ़ॉल्ट में विंडो छिपाता है; `show_frame(t)` दिखाता है। `save_frame_async` PNG एन्कोडिंग/डिस्क-राइटिंग थ्रेड-पूल को दे देता है, मुख्य थ्रेड पर सिर्फ़ GPU readback बचता है।

## स्थिति-वान एनिमेशन

ये alpha के शुद्ध फलन नहीं हैं:

- संचयी एनिमेशन (`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed`, ...);
- अपने अपडेटर वाले एनिमेशन;
- बाहरी स्थिति पर निर्भर कस्टम `interpolate_mobject` (मॉड्यूल-स्तरीय काउंटर, `Story.state(t)`, ...)।

`Timeline.add` इन्हें `stateful` चिह्नित करता है; `strict=True` सीधे मना कर देता है। `FrameServer` चलता रहेगा, पर किसी मनमानी seek का अर्थ एनिमेशन की ज़िम्मेदारी है। कस्टम एनिमेशन अपनी स्थिति mobject की प्रति में रखें, या `interpolate(alpha)` को बिना-साइड-इफ़ेक्ट रखें।

## मुख्य फ़ाइलें

- `real_time_manim/timeline.py`: `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py`: `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py`: लाइव `play` लूप
