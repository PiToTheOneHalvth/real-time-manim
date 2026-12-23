> [English](05-Native-Layer) · [简体中文](ZH-05-Native-Layer) · [繁體中文](TW-05-Native-Layer) · [日本語](JA-05-Native-Layer) · [한국어](KO-05-Native-Layer) · [हिन्दी](HI-05-Native-Layer) · [Español](ES-05-Native-Layer) · [Português](PT-05-Native-Layer) · **Français** · [Deutsch](DE-05-Native-Layer) · [Русский](RU-05-Native-Layer)

# 05 La couche Vulkan native

## Initialisation

`Render_Init` (exposé en `Vulkan_InitEx` sous Windows ; Linux XCB/X11 ; MoltenVK sous macOS) crée, dans l'ordre :

```text
instance → surface → périphérique physique → périphérique logique
  → swapchain → image views → render pass
  → graphics pipelines → framebuffers
  → command pool / buffers → objets de synchro
  → tampons sommets / maillages / textures
```

Constantes clés :

- format du swapchain : `B8G8R8A8_UNORM`
- MSAA : 8× sous Windows, 4× sous macOS/MoltenVK (plafond Metal)
- profondeur : `D32_SFLOAT`
- sortie : par défaut 1920×1080@60fps (configurable via `MLWindow(w, h, fps=)`)

## Render pass

Le pass de scène a trois attachments :

| # | Contenu | Notes |
| --- | --- | --- |
| 0 | couleur MSAA | cible couleur multi-échantillonnée |
| 1 | cible de resolve | résolue dans l'image du swapchain (`PRESENT_SRC`) |
| 2 | profondeur | test de profondeur pour les maillages |

Le pipeline painter n'écrit jamais la profondeur ; celui des maillages oui. C'est ce qui permet à l'ordre « maillages d'abord, painter ensuite » de conserver à la fois la couverture du painter et l'occlusion par pixel des maillages.

## Cinq pipelines

| Pipeline | Disposition des sommets | Profondeur | Pour quoi |
| --- | --- | --- | --- |
| solid painter | `x,y,z,r,g,b,a` (7) | test, sans écriture | rect/circle/line/polygon/bezier/text |
| textured | `x,y,z,u,v,alpha` (6) | test, sans écriture | ImageMobject, images caméra |
| mesh | `x,y,z,r,g,b,a` (7) | test + écriture | `MeshBatch` non éclairé |
| lit mesh | `x,y,z,nx,ny,nz,r,g,b,a` (10) | test + écriture | maillages `lit=True` |
| post | triangle plein écran | aucune | bloom/tonemapping |

Le z de solid et textured vient de la profondeur de l'unité de rendu Python ; le z des maillages est la profondeur caméra normalisée ; les maillages éclairés portent aussi normales et matériau.

## Écrire une image

```text
Render_DrawScene(...)         # une fois Python soumis ses commandes
  ├─ rejoue la liste CMD_*
  ├─ PushVertex / BuildVerticesFromImageQuad
  ├─ monte les sommets solid / mesh / lit / image
  └─ Tex_EndFrame()

Vulkan_Tick
  └─ Render_DrawFrame
       ├─ acquisition de l'image
       ├─ RecordCommandBuffer
       │    ├─ vkCmdBeginRenderPass
       │    ├─ maillage / lit mesh (écrivent la profondeur)
       │    ├─ solid painter
       │    ├─ Tex_RecordInterleaved (images insérées à leur point de soumission)
       │    ├─ vkCmdEndRenderPass
       │    ├─ Post_Record (optionnel)
       │    └─ copie de lecture retour (optionnel)
       ├─ vkQueueSubmit
       └─ vkQueuePresentKHR
```

`Render_DrawScene` ne construit que sommets et commandes ; le vrai draw GPU se passe dans `RecordCommandBuffer`. D'où : toute la géométrie peut être rassemblée d'abord, soumise d'un coup.

## Tampons de sommets et synchronisation

- `g_vertices` : painter solide, 7 flottants/sommet.
- `g_mesh_vertices` / `g_mesh_lit_vertices` : maillages, 7/10 flottants/sommet.
- `g_tex_vertices` : images, 6 flottants/sommet.
- Ces tampons host-visibles sont **partagés entre images** ; avant d'écrire, `Render_WaitAllInFlight()` attend tous les fences en vol pour ne pas écraser un tampon que le GPU de l'image précédente lit encore.

`MAX_VERTICES` est grand (4M), mais le dépasser perd quand même des sommets : les scènes à texte ou courves denses doivent surveiller des diagnostics comme `RtmTest_VertexCount`.

## Pourquoi les images sont « entrelacées »

Painter et images sont des pipelines séparés, mais l'ordre de soumission doit survivre. `Tex_RecordInterleaved` enregistre combien de sommets solides précèdent chaque quad d'image :

```text
draw solid[0..n1) → bind texture → draw image 1
draw solid[n1..n2) → bind texture → draw image 2
...
```

Sinon, une image dessinée en dernier recouvrirait le texte et les formes soumis après elle.

## Post-traitement (optionnel)

`Post_Record` tourne après le pass de scène, avant la lecture retour et la présentation :

1. copie le swapchain dans une texture échantillonnable ;
2. extraction des hautes lumières à mi-résolution, genou doux ;
3. flou gaussien horizontal + vertical ;
4. `scene + bloom * strength`, fois l'exposition, avec ACES/Reinhard optionnel ;
5. écriture dans le swapchain.

Post désactivé, rien n'est écrit ici et l'image est identique à un build sans la fonction.

## Lecture retour

Captures et enregistrement partagent un seul chemin :

- `Vulkan_RequestReadback` marque l'image suivante pour copie avant présentation ;
- `Platform_RecordReadbackCopy` (Windows) ou le chemin en deux temps de MoltenVK copie le swapchain dans un tampon staging host-visible ;
- Windows et Linux partagent `native/readback_common.c` (request + anneau/slots de readback) ; macOS utilise le chemin en deux temps de MoltenVK ;
- côté Python, `SaveScreenshotRaw` / `SaveScreenshotRawBGRA` récupèrent les pixels ;
- le pas de ligne peut porter du padding : encodage et PNG doivent respecter `row_bytes`.

La lecture se fait avant la présentation parce qu'ensuite le présentateur peut réemployer l'image.

## Différences macOS

- MoltenVK plaque Vulkan sur Metal ;
- le swapchain est un drawable de `CAMetalLayer`, illisible après présentation : la lecture doit finir dans le même command buffer ;
- MSAA plafonné à 4× ;
- `libMoltenVK` requis à l'exécution (`brew install molten-vk`).

## Fichiers clés

- `native/vulkan_init.c` : instance/périphérique/swapchain/render pass/pipelines
- `native/vulkan_draw.c` : rejeu des commandes, montée des sommets, écriture du command buffer, présentation
- `native/vulkan_texture.c` : textures d'images et dessins entrelacés
- `native/vulkan_post.c` : bloom/tonemapping
- `native/platform.c`, `native/platform_linux.c` / `native/platform_mac.m` : entrées plateforme, lecture retour
- `native/readback_common.c`, `native/draw_state.c`
