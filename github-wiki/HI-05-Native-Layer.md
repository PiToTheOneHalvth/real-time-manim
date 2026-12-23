> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · **हिन्दी** · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · [Français](FR-05-Native-Layer) · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 नेटिव Vulkan परत

## आरंभ

`Render_Init` (Windows पर `Vulkan_InitEx` के नाम से निर्यातित; Linux पर XCB/X11; macOS पर MoltenVK) क्रम से बनाता है:

```text
instance → surface → physical device → logical device
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → sync objects
  → vertex / mesh / texture buffers
```

मुख्य स्थिरांक:

- swapchain स्वरूप: `B8G8R8A8_UNORM`
- MSAA: Windows पर 8×, macOS/MoltenVK पर 4× (Metal की सीमा)
- गहराई: `D32_SFLOAT`
- आउटपुट: डिफ़ॉल्ट 1920×1080@60fps (`MLWindow(w, h, fps=)` से कॉन्फ़िगर करें)

## render pass

दृश्य pass में तीन attachments:

| # | क्या | टिप्पणी |
| --- | --- | --- |
| 0 | MSAA रंग | multisampled रंग-लक्ष्य |
| 1 | resolve target | swapchain image में resolve (`PRESENT_SRC`) |
| 2 | गहराई | mesh की गहराई-जाँच |

painter pipeline कभी गहराई नहीं लिखता; mesh pipeline लिखता है। इसीलिए "पहले mesh, फिर painter" का क्रम painter की कवरेज सेमैंटिक्स और mesh की पिक्सेलवार ओक्लूज़न — दोनों बचाता है।

## पाँच pipelines

| pipeline | vertex विन्यास | गहराई | किसके लिए |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | जाँच, लेखन नहीं | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | जाँच, लेखन नहीं | ImageMobject, कैमरा-फ़्रेम |
| mesh | `x,y,z,r,g,b,a` (7) | जाँच + लेखन | बिना-प्रकाश `MeshBatch` |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | जाँच + लेखन | `lit=True` वाली mesh |
| post | पूरी-स्क्रीन triangle | कोई नहीं | bloom/tonemapping |

solid और textured की z Python की ड्रॉ-यूनिट गहराई से आती है; mesh की z कैमरा-स्पेस गहराई का normalized मान; lit mesh साथ में normals और सामग्री भी ले जाती है।

## एक फ़्रेम रिकॉर्ड करना

```text
Render_DrawScene(...)         # Python अपने कमांड सबमिट कर दे, उसके बाद
  ├─ CMD_* सूची का पुनर्वाचन
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ solid / mesh / lit / image vertices का अपलोड
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ image हासिल
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ mesh / lit mesh (गहराई लिखते हैं)
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved (छवियाँ अपने सबमिट-स्थान पर डाली जाती हैं)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record (वैकल्पिक)
       │    └─ readback प्रति (वैकल्पिक)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` सिर्फ़ vertices और कमांड बनाता है; असली GPU draw `RecordCommandBuffer` में होता है। इसी पूरी ज्यामिति पहले इकट्ठी होकर एक बार में submit हो सकती है।

## vertex buffers और तुल्यकालन

- `g_vertices`: solid painter, 7 floats/vertex।
- `g_mesh_vertices` / `g_mesh_lit_vertices`: mesh, 7/10 floats/vertex।
- `g_tex_vertices`: छवियाँ, 6 floats/vertex।
- ये host-visible buffers **फ़्रेमों के बीच साझा** होते हैं; लिखने से पहले `Render_WaitAllInFlight()` सभी in-flight fences का इंतज़ार करता है, ताकि पिछली फ़्रेम का GPU अभी-ही-पढ़ रहा buffer पर लिखा न जाए।

`MAX_VERTICES` बड़ा है (4M), पर पार करने पर vertices फिर भी गिरते हैं; अधिक टेक्स्ट/वक्र वाली दृशियों को `RtmTest_VertexCount` जैसे निदान पर नज़र रखनी चाहिए।

## छवियाँ "interleaved" क्यों

painter और छवियाँ अलग pipelines हैं, पर सबमिट-क्रम ज़िंदा रहना चाहिए। `Tex_RecordInterleaved` दर्ज करता है कि हर image quad से पहले कितने solid vertices थे:

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

वरना आखिर में ड्रॉ हुई छवि, उसके बाद submit हुए टेक्स्ट/आकृतियों को ढँक देती।

## post-processing (वैकल्पिक)

`Post_Record` दृश्य pass के बाद, readback/present से पहले चलता है:

1. swapchain को sampleable texture में कॉपी;
2. अर्ध-रिज़ॉल्यूशन soft-knee चमकदार-क्षेत्र निष्कर्षण;
3. क्षैतिज + ऊर्ध्वाधर Gaussian धुंधलापन;
4. `scene + bloom * strength`, exposure से गुणा, वैकल्पिक ACES/Reinhard;
5. swapchain में वापस लेखन।

post बंद हो तो यहाँ कुछ रिकॉर्ड नहीं होता, और तस्वीर उस फ़ीचर-रहित build से हूबहू समान रहती है।

## readback

स्क्रीनशॉट और रिकॉर्डिंग एक ही readback मार्ग साझा करते हैं:

- `Vulkan_RequestReadback` अगली फ़्रेम को present से पहले कॉपी करने का चिह्न लगाता है;
- `Platform_RecordReadbackCopy` (Windows) या MoltenVK का दो-चरणीय मार्ग swapchain को host-visible staging buffer में कॉपी करता है;
- Windows और Linux `native/readback_common.c` (request + readback ring/slots) साझा करते हैं; macOS MoltenVK का दो-चरणीय मार्ग लेता है;
- Python के `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` पिक्सेल उठाते हैं;
- row stride में padding हो सकता है, इसलिए एन्कोडिंग/PNG-राइटिंग `row_bytes` का मान रखे।

readback present से पहले इसलिए, कि present के बाद presentation engine उस image को दोबारा इस्तेमाल कर सकता है।

## macOS के फ़र्क

- MoltenVK Vulkan को Metal पर चढ़ाता है;
- swapchain एक `CAMetalLayer` drawable है, present के बाद पढ़ने-योग्य नहीं — readback उसी command buffer में पूरा होना चाहिए;
- MSAA की ऊपरी सीमा 4×;
- रनटाइम पर `libMoltenVK` चाहिए (`brew install molten-vk`)।

## मुख्य फ़ाइलें

- `native/vulkan_init.c`: instance/device/swapchain/render pass/pipelines
- `native/vulkan_draw.c`: कमांड पुनर्वाचन, vertex अपलोड, command buffer रिकॉर्डिंग, present
- `native/vulkan_texture.c`: छवि-टेक्सचर pipeline और interleaved draws
- `native/vulkan_post.c`: bloom/tonemapping
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m`: प्लेटफ़ॉर्म entry points, readback
- `native/readback_common.c`, `native/draw_state.c`
