# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <b>हिन्दी</b> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a></p>

**[ManimCE](https://www.manim.community/) के लिए Vulkan-accelerated, रियल-टाइम रेंडरिंग
बैकएंड**। RTM ManimCE के अपने `Mobject` / `Animation` मॉडल को नेटिव Vulkan पाइपलाइन से चलाता है,
इसलिए वही सीन **लाइव** देखा जा सकता है, किसी भी फ़्रेम पर तुरंत जाया जा सकता है, और डिफ़ॉल्ट
रेंडरर से कई गुना तेज़ी से MP4 में रिकॉर्ड किया जा सकता है।

**PyPI:** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **यहाँ से शुरू करें:** [प्रोजेक्ट वेबसाइट](https://team-axioviva.github.io/real-time-manim_website/)
> पर अवलोकन, डेमो और इंटरैक्टिव wiki ग्राफ़ देखें, और
> [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki) पर सोर्स-लेवल
> walkthrough।
> पूरा हिन्दी मैनुअल [`RTM-Wiki/hi_IN/`](../RTM-Wiki/hi_IN/README.md) में है।
>
> **AI एजेंट:** पहले [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md) पढ़ें — पूरा API
> एक grep-friendly संदर्भ में, साथ में [`gotchas.md`](../RTM-Wiki/agent/gotchas.md),
> [`patterns.md`](../RTM-Wiki/agent/patterns.md) और [`llms.txt`](../llms.txt)।
> फ़िल्म बनानी है? [`runbook.md`](../RTM-Wiki/agent/runbook.md) परखी हुई पाइपलाइन है।
> नई मशीन पर [`setup.md`](../RTM-Wiki/agent/setup.md) बताता है कि किस क्रम में जाँचें
> (डिस्प्ले, GPU, ffmpeg, फ़ॉन्ट) — एक सेकंड का रेंडर चारों को सिद्ध करता है।
> क्लोन की जगह इंस्टॉल किया गया पैकेज इस्तेमाल कर रहे हैं? `python -m real_time_manim` वही
> सूची छापता है, `--full` पूरी wiki एक फ़ाइल में, `--path` उनकी डायरेक्टरी; Python में
> `real_time_manim.agent_docs()` और `real_time_manim.llms()` वही फ़ाइलें देते हैं।

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## इंस्टॉलेशन

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # वैकल्पिक: इन-प्रोसेस Typst गणित बैकएंड
```

wheel में प्लेटफ़ॉर्म की नेटिव बाइनरी शामिल है (Windows पर `vulkan_core.dll`, Apple Silicon पर
`vulkan_core.dylib`); नेटिव बिल्ड की ज़रूरत नहीं।
Vulkan सपोर्ट वाला GPU/ड्राइवर चाहिए, और रिकॉर्डिंग के लिए `ffmpeg` `PATH` में होना चाहिए।
**macOS** पर रनटाइम में MoltenVK भी चाहिए (`brew install molten-vk`); Intel Mac पर
`bash native/build_mac.sh` से dylib बना सकते हैं।

**Linux** XCB के ज़रीए X11 से बात करता है, इसलिए XWayland डेस्कटॉप भी चलेगा। PyPI पर Linux के लिए
wheel अभी नहीं है; सोर्स डिस्ट्रिब्यूशन में पहले से बना x86-64 `vulkan_core.so` शामिल है, इसलिए
रनटाइम लाइब्रेरी इंस्टॉल करने के बाद `pip install` काम करता है। हर GitHub Release के साथ Linux x86-64 wheel भी जुड़ा है।

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # रनटाइम (Debian/Ubuntu)
pip install real-time-manim
python -c "import real_time_manim"            # स्मोक टेस्ट

# वैकल्पिक: दूसरी आर्किटेक्चर के लिए या सोर्स चेकआउट से दोबारा बनाएँ
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

**डेस्कटॉप के बिना** मशीन (सर्वर, कंटेनर, सिर्फ़ SSH सेशन) के पास कोई डिस्प्ले नहीं होता और वह
`RuntimeError: no X11 display ...` देती है। हेडलेस फ़्रेम एक्सपोर्ट के लिए Xvfb के नीचे चलाएँ
(`Xvfb :99 & DISPLAY=:99 python scene.py`)।

---

## त्वरित शुरुआत

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # डिफ़ॉल्ट 1920x1080@60; w, h, fps= से दूसरा फ़ॉर्मैट चुनें
        win.scene = self              # ज़रूरी
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # ज़रूरी: फ़्लश करता है और एनकोडर समाप्त करता है

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow` एक context manager भी है: `with MLWindow(...) as win:` ब्लॉक से बाहर निकलते समय
इसे बंद कर देता है।

> **ManimCE अलग से इंस्टॉल करने की ज़रूरत नहीं, और `import manim` न करें।** RTM में ManimCE
> **0.21.0** शामिल है और पूरा namespace फिर से export करता है। `manim` नहीं,
> `real_time_manim` import करें, वरना class identity बँट जाती है।

---

## संदर्भ फ़िल्म

हाउस रेफरेंस 38.8 सेकंड की 1920×1080 @ 60 fps शॉर्ट है: कॉम्प्लेक्स-प्लेन हीरो इमेज → आउटलाइन से
खरादा गया क्वाटरनियन 3D स्लाइस → 4D हाइपरप्लेन स्लाइसिंग → एंड कार्ड। इसका ढाँचा, पैलेट और गति के
नियम agent docs [`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md) और
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md) में हैं। RTM एक लाइब्रेरी है, डेमो होस्ट
नहीं — पैकेज के `real_time_manim/` में कोई डेमो फ़िल्म शामिल नहीं है।

---

## मुख्य बातें

- **रियल-टाइम विंडो** — 1920×1080 @ 60 fps, कोड और तस्वीर के बीच कोई export स्टेप नहीं।
- **तेज़ रिकॉर्डिंग** — ManimCE Cairo से लगभग **1.9–2.8×** तेज़। हर play की स्थिर जड़ें एक
  texture में bake होती हैं, और `Wait` सीन दोबारा बनाए बिना encode होता है।
  दोनों इंजनों को उनकी सर्वोत्तम सेटिंग (CE `max_inflight_encoders`, RTM `jobs`) पर रखने पर वही workloads 16-कोर लैपटॉप पर **1.7–7.3×** तक पहुँचते हैं — प्रदर्शन पृष्ठ की *Best of each* तालिका देखें।
- **समानांतर फ़्रेम** — `jobs="auto"` लंबे सीन को workers में बाँटता है; `prepare()` /
  `shared_prepare()` हर worker में महँगी तैयारी दोहराने से बचाते हैं।
- **सटीक फ़्रेम सीक** — तैयार सीन का कोई भी फ़्रेम O(1) में, `FrameServer` / `FramePreview` से।
- **डेप्थ-टेस्टेड 3D** — `MeshMobject` / `MeshBatch` / `MeshGroup` GPU depth buffer का उपयोग
  करते हैं, इसलिए एक-दूसरे को काटती और खुद को ढकती सतहें पिक्सेल-दर-पिक्सेल हल होती हैं।
  CPU-baked Manim shading या नेटिव lit material।
- **पोस्ट-प्रोसेसिंग** — वैकल्पिक नेटिव bloom और ACES/Reinhard tonemapping।
- **पूरा ManimCE** — मौजूदा सीन बिना बदलाव चलते हैं, `from manim import ...` कोड भी।
- **LaTeX के बिना गणित** — `MathTex` इन-प्रोसेस **Typst** बैकएंड पर जाता है
  (`RTM_TYPST=0` से बंद)।

**2.0.14 में नया:** Linux सपोर्ट — नेटिव X11/XCB बैकएंड, `native/build_linux.sh`,
`vulkan_core.so` के लिए लोडर, और डिस्प्ले न होने पर साफ़ `RuntimeError`। आउटपुट आकार और फ़्रेम दर
अब कॉन्फ़िगर करने योग्य हैं (डिफ़ॉल्ट 1920×1080 @ 60 fps; परखे गए मैट्रिक्स से बाहर की वैल्यू
चेतावनी के साथ मान्य), टेक्स्ट/छवि रेंडरिंग और घनी `Surface` रोटेशन के लिए GPU तेज़ पथ, और
`FramePreview` में सख़्त कोनों वाली मोनोक्रोम बार है (slider/input मोड, चौकोर नियंत्रण,
पारदर्शी-सफ़ेद RTM चिह्न और हमेशा दिखने वाला `SAVE → <out_dir>` लेबल)। Windows और macOS का
व्यवहार पहले जैसा है।

---

## 3D और पोस्ट-प्रोसेसिंग

`MeshMobject` असली Manim mobject है, इसलिए `shift`, `rotate` और `.animate` mesh को हिलाते हैं:

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # Manim-शैली लाइटिंग
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- स्थिर mesh: `surf.set_shade_in_3d(False)` के बाद
  `win.set_mesh(MeshBatch.from_surface(surf))`। यह world-space snapshot है; Surface को
  `add` न करें।
- नेटिव material: `MeshMobject.from_surface(surf, lit=True)` और
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`।
  `shade=True` और `lit=True` साथ नहीं चलते।
- Bloom/tonemap: `win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`;
  `set_post(False)` से बंद, `RTM_POST=1` से हर जगह चालू।
- `from_surface()` सिर्फ़ अपारदर्शी quads bake करता है; mesh में per-pixel transparency sort
  नहीं है। `MeshBatch.MAX_QUADS = 131072`, प्रति फ़्रेम एक native mesh।

---

## आउटपुट के तीन तरीके

| आउटपुट | API | नोट्स |
| --- | --- | --- |
| **लाइव विंडो** | `MLWindow` | रियल-टाइम में रेंडर करके देखें; कोई फ़ाइल नहीं |
| **MP4** | `fast_record_scene` / `record_scene` | छिपा ऑफ़लाइन (सबसे तेज़) या दिखाई देने वाला रियल-टाइम; `jobs=N` फ़्रेम बाँटता है |
| **PNG फ़्रेम** | `FrameServer` / `FramePreview` | किसी भी `t` का फ़्रेम O(1) में, या timeline scrub |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. लाइव विंडो
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4: छिपा/ऑफ़लाइन (सबसे तेज़), समानांतर, या दिखाई देने वाला/रियल-टाइम
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. PNG फ़्रेम: एक, समयों की सूची, या इंटरैक्टिव scrub
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

रिकॉर्डर `Scene` सबक्लास / इंस्टेंस / बिना आर्ग्युमेंट वाला callable लेते हैं और
`{out_path, windows, files, with_audio}` लौटाते हैं। `jobs="auto"` सिर्फ़ import हो सकने वाले,
एक विंडो वाले, कम से कम 480 फ़्रेम (60 fps पर 8 सेकंड) के सीन को बाँटता है; महँगी शुद्ध तैयारी `prepare()` में
डालें ताकि हर worker उसे साझा करे।

### एन्कोडर विकल्प

दोनों रिकॉर्डर वही कोडेक नॉब लेते हैं; डिफ़ॉल्ट वही कमांड है जिससे हर प्रकाशित क्लिप रिकॉर्ड हुआ था
(x264 `-crf 18 -preset fast`), इसलिए बिना आर्ग्युमेंट का कॉल पहले जैसा बाइट-दर-बाइट रहता है।

| आर्ग्युमेंट | env | डिफ़ॉल्ट | |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | कोई भी ffmpeg H.264 एन्कोडर: `h264_vaapi`, `h264_nvenc`, `h264_qsv`, `h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | गुणवत्ता 0–51 (x264 CRF / NVENC CQ / VAAPI QP); हार्डवेयर पर यह bitrate की जगह लेता है |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC स्पीड प्रीसेट |
| `bitrate` | `RTM_VIDEO_BITRATE` | हार्डवेयर पर `12M` | गुणवत्ता संख्या की जगह दर-नियंत्रण |
| `threads` | — | एन्कोडर डिफ़ॉल्ट | एन्कोडर का thread pool सीमित करें |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | पहला `/dev/dri/renderD*` | `*_vaapi` के लिए render node |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux हार्डवेयर एन्कोडिंग
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

हर फ़्रेम बदलने वाले 1080p60 पर Intel Arc iGPU का `h264_vaapi` एक फ़्रेम **5.3 ms** में एन्कोड करता है,
जबकि तुलनीय गुणवत्ता में x264 को **14.2 ms** लगते हैं, और CPU 6 गुना कम लगता है। एक सीन आम तौर पर
रेंडर-बाउंड होता है, इसलिए हार्डवेयर रास्ता मुख्यतः CPU की खाली जगह (और `jobs=N` के लिए कोर) देता
है; डिफ़ॉल्ट x264 ही रहता है। VAAPI को Intel का iHD ड्राइवर (`intel-media-driver`) चाहिए; अनुपलब्ध
एन्कोडर चुपचाप fallback करने के बजाय ffmpeg की अपनी त्रुटि दिखाता है।

**macOS** पर fast record ffmpeg pipe के बजाय डिफ़ॉल्ट रूप से VideoToolbox लेता है: फ़्रेम media engine
एन्कोड करता है (1080p readback नहीं, pipe नहीं) और hidden रिकॉर्डिंग विंडो present भी छोड़ देती है
(`RTM_NO_PRESENT`)। M4 मापन: text 10 / static 8 ms/फ़्रेम, CE के 10 / 8 के मुक़ाबले, और आउटपुट
निर्धारक है। `RTM_MAC_VT=0` x264 pipe पर मजबूर करता है (ऊपर के विकल्प वहीं लागू होते हैं);
`RTM_VT_BITRATE` (पूर्णांक bit/s, डिफ़ॉल्ट `12000000`, यानी 12 Mbit/s) media engine का लक्ष्य तय
करता है। `Vulkan_VTStart` न होने वाला बिल्ड अपने आप pipe पर लौट आता है।

### GPU चुनाव

RTM **discrete GPU** को प्राथमिकता देता है और इस्तेमाल की गई कार्ड छापता है
(`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`), इसलिए hybrid
मशीन अब गलती से integrated GPU पर रिकॉर्ड नहीं करती। दूसरा GPU चुनने के लिए `MLWindow`,
`fast_record_scene`, `record_scene` या `FrameServer` पर `device=`, या `RTM_VULKAN_DEVICE` दें:
इंडेक्स (`0`), प्रकार (`"discrete"` / `"integrated"`), या नाम का हिस्सा (`"5080"`)। कुछ भी न मिलने
पर यह चुपचाप दूसरा कार्ड लेने के बजाय डिवाइस सूची दिखाकर विफल होता है।

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # नाम से
MLWindow(1920, 1080, device=0)                          # इंडेक्स से
record_scene(MyScene, "live.mp4", device="discrete")    # प्रकार से
```

---

## सीमाएँ

- आउटपुट **डिफ़ॉल्ट रूप से 1920×1080 @ 60 fps** है और कॉन्फ़िगर करने योग्य है: `MLWindow(w, h, fps=...)`,
  `fast_record_scene(..., width=, height=, fps=)`, `RTM_RESOLUTION=WxH`, `RTM_FPS=N`. कोई भी सम पक्ष 320–7680 px
  (क्षेत्र ≤ 33.2 Mpx) और पूर्णांक 1–240 fps स्वीकार्य हैं; परीक्षण-सूची से बाहर का वैध संयोजन एक चेतावनी छापता है,
  अस्वीकार्य मान `OutputFormatError` देता है। 16:9 के अलावा `config.frame_width` पिक्सेल अनुपात (`8 * w / h`) का अनुसरण करता है।
- **प्रति प्रोसेस एक विंडो**; `win.scene = self` और `win.close()` ज़रूरी हैं (`atexit` सिर्फ़
  best-effort fallback है और encoder errors नहीं बता सकता)।
- `manim` CLI नहीं है — RTM एक लाइब्रेरी है: `MLWindow`, recorders, `FrameServer`,
  `FramePreview`, `Timeline`।

---

## संपर्क

बग रिपोर्ट और फ़ीचर अनुरोध: [issue खोलें](https://github.com/Team-Axioviva/real-time-manim/issues)।
ईमेल: **axioviva@gmail.com**।

---

## लाइसेंस

[MIT](../LICENSE)। ManimCE, Vulkan और Typst अपने-अपने प्रोजेक्ट्स के हैं।

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
