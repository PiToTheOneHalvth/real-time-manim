> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · **हिन्दी** · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 रिकॉर्डिंग और समानांतरता

## रिकॉर्डिंग के तीन रास्ते

| प्रवेश | विंडो | फ़्रेम-स्रोत | इस्तेमाल |
| --- | --- | --- | --- |
| `fast_record_scene` | छिपी | प्रति-फ़्रेम GPU readback → ffmpeg pipe | सबसे तेज़, बैच रेंडर |
| `record_scene` | दिखती | render थ्रेड present होते फ़्रेम सैंपल करता है | देखना / इंटरैक्टिव |
| `FrameServer` + `save_frame` | छिपी | `render_at(t)` माँग पर + PNG | स्थिर-छवियाँ, थंबनेल, स्टोरीबोर्ड |

तीनों `sync → paint → tick` साझा करते हैं, इसलिए आउटपुट एक जैसा रहता है।

## fast_record_scene का प्रवाह

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() MLWindow बनाता है
  ├─ _AutoRecord close() को लपेटता है
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # प्रति फ़्रेम evaluate + sync + tick
  │    └─ हर फ़्रेम की readback → ffmpeg stdin
  └─ close() → _finish_fast_record() → ffmpeg समेटता है
```

`fast_record_scene` फ़्रेम-गिनति `Timeline.frame_times(fps)` से लेता है, `round(duration*fps)` से नहीं — इससे play की सीमाएँ एकल-फ़्रेम प्लेबैक से मेल खाती हैं।

`count_only=True` दृश्य बनाकर समय नापता है पर फ़ाइल नहीं लिखता; `segment=(start, end)` MP4 की जगह BMP निर्देशिका निर्यात करता है।

## ffmpeg pipe

- रिकॉर्डिंग एक ffmpeg उप-प्रक्रिया खोलती है और staging buffer के पिक्सेल सीधे stdin पर लिखती है;
- fast record Windows/Linux पर साझा zero-copy readback ring से BGRA पिक्सेल पढ़ता है; macOS डिफ़ॉल्ट रूप से VideoToolbox (`RTM_MAC_VT=0` से x264 pipe) उपयोग करता है, और hidden रिकॉर्डिंग डिफ़ॉल्ट रूप से present छोड़ देती है (`RTM_NO_PRESENT=0`); पुराना BGR24/BMP केवल fallback है;
- एन्कोडर के आर्ग्युमेंट `window/recording.py::fast_pipe_ffmpeg_args` में रहते हैं;
- हार्डवेयर एन्कोडर opt-in हैं: `encoder=` / `RTM_VIDEO_ENCODER` (`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`); `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` से ट्यून करें;
- `ffmpeg` `PATH` में होना चाहिए, वरना साफ़-साफ़ त्रुटि मिलती है।

`_finish_fast_record` stdin बंद करके एन्कोडर के निकलने का इंतज़ार करता है; `close()` का क्रम गारंटी देता है कि Vulkan तोड़ने से एन्कोडिंग पूरा हो चुका हो।

## FrameServer

```python
fs = FrameServer(MyScene)       # एक construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # रेंडर + readback
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG एन्कोड/राइट थ्रेड-पूल पर
fs.flush()
fs.close()
```

- विंडो डिफ़ॉल्ट में छिपी;
- `render_at` एक अकेला फ़्रेम रेंडर करता है, पिछले पर निर्भर नहीं;
- `save_frame_async` सीमित क्यू + थ्रेड-पूल इस्तेमाल करता है, मुख्य थ्रेड पर सिर्फ़ GPU readback।

## jobs=N समानांतरता

### योजना

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # केवल import-होने योग्य Scene क्लासेस
  ├─ FrameServer(scene) से जाँच   # एक construct, n_frames पढ़ो
  ├─ केवल एक विंडो है, यह जाँचो
  └─ {jobs, scene_ref, n_frames} लौटाओ
```

`jobs` केवल छिपी विंडो पर, `count_only` और `segment` के बिना लागू होता है; instances, lambdas और फंक्शन-अंदर-परिभाषित क्लासेस एकल प्रक्रिया पर लौट आते हैं।

### खंड

`_record_worker.frame_block(n_frames, jobs, index)` फ़्रेम-सीमा को लगातार खंडों में काटता है: पहले `n_frames % jobs` workers को एक-एक फ़्रेम ज़्यादा मिलता है, इसलिए जोड़ने पर बिल्कुल पूरी श्रृंखला बनती है।

हर worker:

1. अपनी प्रक्रिया में दृश्य import करता है;
2. अपनी छिपी `MLWindow` बनाता है;
3. `FrameServer(scene)` से `construct()` दोबारा चलाता है;
4. सिर्फ़ अपना फ़्रेम-खंड रेंडर करता है;
5. `seg_XXX.mp4` लिखता है;
6. जनक ffmpeg concat से बिना-हानि जोड़ देता है।

### साझा prepare

हर worker को mobjects फिर बनाने पड़ते हैं (वे pickle नहीं होते), पर महँगी शुद्ध-डेटा गणना एक बार हो सकती है:

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # जनक में एक बार गिना, यहाँ लोड
        grid = shared_prepare("grid-v2", build_grid)
```

- जनक `prepare()` एक बार चलाकर pickle लिखता है;
- workers `prepared()` से लोड करते हैं;
- `shared_prepare(key, builder, version=...)` अंतर-प्रक्रिया लॉक वाला सामान्य डिस्क-कैश है;
- `RTM_PREPARE_DIR` स्थायी कैश निर्देशिका बता सकता है।

## ऑडियो और उपशीर्षक

workers `add_sound` के cues और `play(subcaption=...)` की प्रविष्टियाँ `.sounds.json` / `.subcaptions.json` में लिखते हैं; जनक जोड़ने के बाद ऑडियो mux और SRT निर्माण एकसाथ करता है।

## रिकॉर्डिंग के प्रतिबंध

- प्रति प्रक्रिया एक `MLWindow`; समानांतरता का मतलब कई प्रक्रियाएँ है, कई विंडो नहीं।
- `jobs=N` के workers हर एनिमेशन का `finish()` / `clean_up_from_scene()` नहीं चलाते; ऐसी दृश्य जो उन प्रभावों पर निर्भर हों, उनके लिए `jobs=None` रखो।
- fast record माँगे गए `width=`/`height=`/`fps=` का पालन करता है; डिफ़ॉल्ट 1920×1080 @ 60fps है।
- `cleanup=True` केवल इस रन का अस्थायी आउटपुट हटाता है, साझा `media/Tex` / `media/texts` कैश को कभी नहीं।

## मुख्य फ़ाइलें

- `real_time_manim/record.py`: `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py`: प्रति-worker फ़्रेम-खंड और एन्कोडिंग
- `real_time_manim/prepare.py`: `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py`: ffmpeg pipe, `_AutoRecord`
