> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · **हिन्दी** · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 रनटाइम मॉडल

## Scene का जीवन-चक्र

RTM ManimCE के `Scene.render()` को कभी नहीं चलाता; रिकॉर्डर एक स्पष्ट जीवन-चक्र चलाते हैं:

```text
scene.setup()
scene.construct()
scene.tear_down()
```

कार्यान्वयन `record.scene_lifecycle()` है। आप सिर्फ़ `construct()` लिखते हैं, और उसके अंदर:

1. एक `MLWindow` बनाएँ;
2. `win.scene = self` से दृश्य बाइंड करें;
3. `self.add(...)` से स्थिर वस्तुएँ रखें;
4. `win.play(...)` से एनिमेट करें या प्रतीक्षा करें;
5. `win.close()` से समेटें (रिकॉर्डिंग में यही एन्कोडिंग भी खत्म करता है)।

`MLWindow` एक रजिस्ट्री रखता है जो प्रति प्रक्रिया ठीक एक जीवित विंडो मानती है; दूसरी बनाते ही तुरंत अपवाद मिलता है, क्योंकि native Vulkan स्थिति प्रक्रिया-वैश्विक है।

## विंडो का आरंभ

`MLWindow.__init__` लगभग इतना करता है:

- `ctypes.CDLL` से `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` को खोजकर लोड करना;
- निर्यातित फंक्शन बाइंड करना (`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`);
- `Vulkan_InitEx(w, h, hidden)` बुलाकर instance/surface/device/swapchain बनाना;
- असफल होने पर exception उठाने से पहले `Vulkan_Shutdown()` बुलाना, ताकि आधा-आरंभित अवस्था न बचे।

`with MLWindow(...) as win:` ब्लॉक से बाहर निकलते वक्त `close()` बुलाता है; एक `atexit` सुरक्षा-जाल भी है, लेकिन मैनुअल fast record को पूरा खत्म करके एन्कोडर की त्रुटियाँ सामने लाना स्पष्ट `close()` का काम है।

## play() के दो मोड

`MLWindow` में क्लास-स्तरीय `_schedule_mode` होता है:

### लाइव मोड (डिफ़ॉल्ट)

`win.play(*animations, run_time=...)`:

1. एनिमेशन की अवधियाँ और यह तय करना कि `Wait` जमता है या नहीं;
2. इस एनिमेशन-समूह के लिए `Timeline` बनाना;
3. फ़्रेम-दर-फ़्रेम लूप: `timeline.evaluate(t)` → `sync(scene)` → `tick()`;
4. अंत में हर एनिमेशन का `finish()` / `clean_up_from_scene()` चलाना;
5. `_cursor` आगे बढ़ाना।

### शेड्यूलिंग मोड (`FrameServer` / workers)

`FrameServer` एक पल के लिए `_schedule_mode = True` करके `construct()` चलाता है:

- `win.play(...)` **ड्रॉ नहीं करता**; एनिमेशन को `win._sched` में जोड़ता है;
- `_cursor` जुगड़ता जाता है और वैश्विक टाइमलाइन बनता है;
- `construct()` लौटने पर `window.build_timeline()` एक बार `finalize()` बुलाता है;
- उसके बाद `render_frame(t)` सिर्फ़ `evaluate` + ड्रॉ करता है।

"एक बार construct, कोई भी फ़्रेम" यहीं से आता है।

```text
लाइव:        play → Timeline → प्रति फ़्रेम evaluate + sync + tick
शेड्यूलिंग:   play → _sched (सिर्फ़ रिकॉर्ड) → build_timeline() → FrameServer.render_frame(t)
```

## प्रति-फ़्रेम sync / tick

`MLWindow.sync(scene)` Python पक्ष का प्रति-फ़्रेम प्रवेश-बिंदु है। यह:

- कैमरा प्रकाशित करता है (`camera_state`: फ़्रेम का केंद्र, ऊँचाई, घूर्णन, फोकस दूरी, प्रकाश-स्रोत);
- पृष्ठभूमि का रंग प्रकाशित करता है;
- तय करता है कि static परत दोबारा इस्तेमाल हो सकती है या नहीं;
- दृश्य की जड़ें इकट्ठा कर ड्रॉ क्रम गिनता है;
- स्पष्ट mesh / दृश्य के अंदर के `MeshMobject` सबमिट करता है;
- painter प्रिमिटिव्स को native command list के हवाले करता है।

`tick()` native `Vulkan_Tick` को हिलाता है: command buffer रिकॉर्ड करना, submit करना, present (या readback)।

## कैमरा और 2D/3D

- 2D दृश्यों में घूर्णन-आव्यूह नहीं होता: प्रक्षेपण affine है, और ड्रॉ क्रम वापस document क्रम + `z_index` पर गिरता है।
- 3D दृश्य (`ThreeDCamera` / `set_camera_orientation`) घूर्णन-आव्यूह प्रकाशित करते हैं: एमीटर कैमरा-स्पेस में प्रक्षेपित करते हैं, ड्रॉ क्रम कैमरा-गहराई से क्रमबद्ध होता है।
- `fixed_in_frame_mobjects` घूर्णन नज़रअंदाज़ करके स्क्रीन-स्पेस में रहते हैं (उपशीर्षक, शीर्षक)।

## close() का क्रम

`close()` पहले रिकॉर्डिंग-थ्रेड / fast record रोकता है, फिर `Vulkan_Shutdown()` बुलाता है। यह क्रम वैकल्पिक नहीं: रिकॉर्डिंग-थ्रेड अभी swapchain पढ़ रहा हो और Vulkan बुझा दिया जाए तो crash होता है।

`record._AutoRecord` असली `close()` से पहले `_finish_fast_record()` / `stop_record()` घुसा देता है, इसलिए रिकॉर्ड होते दृश्य में सादा `win.close()` लिखने सेही एन्कोडिंग पूरा हो जाता है।

## मुख्य फ़ाइलें

- `real_time_manim/window/core.py`: विंडो निर्माण, DLL bindings, `sync`
- `real_time_manim/window/play.py`: play लूप, टाइमलाइन रेंडरिंग
- `real_time_manim/window/recording.py`: `close`, रिकॉर्डिंग जीवन-चक्र
- `real_time_manim/record.py`: `scene_lifecycle`
- `real_time_manim/frames.py`: शेड्यूलिंग मोड और `FrameServer`
