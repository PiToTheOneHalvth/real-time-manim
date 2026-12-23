> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · **हिन्दी** · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 अवलोकन और वास्तुकला

## RTM क्या है

RTM ManimCE की "निर्देशक" की भूमिका और Vulkan की "रैस्टराइज़र" भूमिका अलग-अलग कर देता है:

- **ManimCE** डेटा मॉडल का मालिक है: `Mobject`, `Animation`, `Scene`, `Camera`, लेआउट, रंग, टेक्स्ट, ग्राफ़।
- **RTM** टाइमलाइन, ड्रॉ क्रम, native vertex/texture अपलोड, Vulkan रेंडरिंग, readback और रिकॉर्डिंग का मालिक है।

इसलिए `from real_time_manim import *` से अब भी ManimCE की ही क्लासेस मिलती हैं; RTM import के समय namespace में पैच लगाता है और native रेंडरर को `MLWindow` से जोड़ देता है।

```text
यूज़र स्क्रिप्ट
  └─ Scene / Mobject / Animation   (ManimCE डेटा मॉडल)
       └─ MLWindow                  (RTM विंडो + native bindings)
            ├─ sync / paint          (Python पक्ष: क्रम, प्रक्षेपण, कमांड)
            └─ vulkan_core.dll/.dylib/.so (native पक्ष: Vulkan)
```

## घटक

| परत | कहाँ | ज़िम्मेदारी |
| --- | --- | --- |
| दृश्य और टाइमलाइन | `real_time_manim/timeline.py`, `frames.py` | एनिमेशन शेड्यूलिंग, फ़्रेम एड्रेसिंग, `FrameServer` |
| विंडो और ड्रॉइंग | `real_time_manim/window/` | `MLWindow`, `sync`, paint क्यू, रिकॉर्डिंग |
| एमीटर | `real_time_manim/render/` | आकृतियाँ/टेक्स्ट/छवियाँ/mesh को native कमांड में बदलना |
| नेटिव परत | `native/` | Vulkan आरंभ, pipelines, vertex निर्माण, readback, post |
| प्लेटफ़ॉर्म परत | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## पाँच execution modes

| मोड | प्रवेश-बिंदु | विशेषता |
| --- | --- | --- |
| लाइव विंडो | `MLWindow.play(...)` | असली समय के साथ बढ़ता है, बनता हुआ दिखता है |
| माँग पर फ़्रेम | `FrameServer.render_frame(t)` | एक `construct()`, फिर O(1) |
| ऑफ़लाइन रिकॉर्डिंग | `fast_record_scene` | छिपी विंडो, प्रति-फ़्रेम readback → ffmpeg |
| लाइव रिकॉर्डिंग | `record_scene` | दिखती विंडो, render थ्रेड फ़्रेम सैंपल करता है |
| समानांतर रिकॉर्डिंग | `jobs=N` | बहु-प्रक्रिया खंड, अंत में बिना-हानि जोड़ |

`FramePreview` उसी फ़्रेम ग्रिड पर स्लाइडर/टर्मिनल का इंटरैक्टिव scrub UI देता है।

## डिज़ाइन के फ़ैसले

1. **फ़्रेम-एड्रेसिंग पहले**: दृश्य टाइमलाइन बन जाता है, इसलिए कोई भी `t` 0 से दोहराने के बजाए सीधे evaluate होता है।
2. **एक ही ड्रॉ पथ**: लाइव, स्थिर-छवियाँ, रिकॉर्डिंग और समानांतर workers सब `sync → paint → native` से गुज़रते हैं, इसलिए preview और अंतिम वीडियो अलग नहीं हो सकते।
3. **प्रति प्रक्रिया एक विंडो**: native Vulkan स्थिति प्रक्रिया-वैश्विक है (`g_inst` / `g_dev` / `g_swapchain`); बहु-विंडो अभी समर्थित नहीं।
4. **स्पष्ट आउटपुट**: आकार और दर API तय करता है (`MLWindow(w, h, fps=)` या रिकॉर्डर का `width=`/`height=`/`fps=`), डिफ़ॉल्ट 1920×1080@60; परखे गए matrix से बाहर का वैध जोड़ एक warning छापता है।
5. **ManimCE अनुरूपता**: `finish()`, `clean_up_from_scene()`, अपडेटर और `z_index` की CE सेमैंटिक्स जितना हो सके उतने करीब।

## कोड नक्शा

```text
real_time_manim/
  __init__.py          # namespace का पुनर्संयोजन, RTM entry points सुस्त लोड
  record.py            # fast_record_scene / record_scene / समानांतर शेड्यूलिंग
  frames.py            # FrameServer: एक बार बनाओ, कोई भी फ़्रेम रेंडर करो
  timeline.py          # Timeline: begin/evaluate/render_at/frame_times
  preview.py           # इंटरैक्टिव प्रीव्यू (स्लाइडर / टर्मिनल)
  window/
    core.py            # DLL bindings, कैमरा प्रकाशन, sync
    paint.py           # प्रति-mobject → native Add* एमीटर
    paint_order.py     # CE ड्रॉ क्रम और _PaintQueue
    play.py            # play लूप, टाइमलाइन रेंडरिंग, static परत
    fast_surface.py    # घनी Surface GPU batch + तेज़ rigid Rotate
    recording.py       # स्क्रीनशॉट, ffmpeg pipe, रिकॉर्डिंग जीवन-चक्र
  render/              # आकृति/टेक्स्ट/छवि उत्सर्जन, शेडिंग, कैश
native/
  vulkan_init.c        # instance/device/swapchain/render pass/pipelines
  vulkan_draw.c        # कमांड पुनर्वाचन, vertex अपलोड, command buffer रिकॉर्डिंग
  vulkan_texture.c     # छवि-टेक्सचर pipeline और interleaved draws
  vulkan_post.c        # bloom / tonemapping post-processing
  platform.c/.m/.linux.c        # प्लेटफ़ॉर्म entry points, आकृति pool, readback
  readback_common.c    # Windows/Linux साझा readback ring
  draw_state.c         # साझा primitive queues + तेज़ run senders
```

> अगला अध्याय `Scene` के जीवन-चक्र और `MLWindow` से शुरू होता है।
