> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · **Français** · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 Vue d'ensemble et architecture

## Ce qu'est RTM

RTM sépare le rôle de metteur en scène de ManimCE et le rôle de rasteriseur de Vulkan :

- **ManimCE** garde la main sur le modèle de données : `Mobject`, `Animation`, `Scene`, `Camera`, la mise en page, les couleurs, le texte, les graphes.
- **RTM** prend le timeline, l'ordre de rendu, la montée native des sommets/textures, le rendu Vulkan, la lecture retour et l'enregistrement.

Donc `from real_time_manim import *` donne toujours les classes ManimCE ; RTM patche l'espace de noms à l'import et branche le moteur natif dans `MLWindow`.

```text
script utilisateur
  └─ Scene / Mobject / Animation   (modèle de données ManimCE)
       └─ MLWindow                  (fenêtre RTM + liaisons natives)
            ├─ sync / paint          (côté Python : ordre, projection, commandes)
            └─ vulkan_core.dll/.dylib/.so (côté natif : Vulkan)
```

## Composants

| Couche | Emplacement | Responsabilité |
| --- | --- | --- |
| Scène et timeline | `real_time_manim/timeline.py`, `frames.py` | ordonnancement des animations, adressage d'images, `FrameServer` |
| Fenêtre et rendu | `real_time_manim/window/` | `MLWindow`, `sync`, file de rendu, enregistrement |
| Émetteurs | `real_time_manim/render/` | transforment formes/texte/images/maillages en commandes natives |
| Couche native | `native/` | initialisation Vulkan, pipelines, construction des sommets, lecture retour, post |
| Couche plateforme | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## Cinq modes d'exécution

| Mode | Point d'entrée | Caractéristiques |
| --- | --- | --- |
| Fenêtre temps réel | `MLWindow.play(...)` | avance à l'horloge réelle, on voit le dessin |
| Image à la demande | `FrameServer.render_frame(t)` | un seul `construct()`, puis O(1) |
| Enregistrement hors ligne | `fast_record_scene` | fenêtre cachée, lecture retour par image → ffmpeg |
| Enregistrement en direct | `record_scene` | fenêtre visible, un fil de rendu échantillonne les images |
| Enregistrement parallèle | `jobs=N` | segments multi-processus, assemblage sans perte ensuite |

`FramePreview` enveloppe la même grille d'images dans une interface interactive à curseur/terminal.

## Arbitrages de conception

1. **Adressabilité d'abord** : une scène devient un timeline, donc n'importe quel `t` s'évalue directement au lieu d'être rejoué depuis 0.
2. **Un seul chemin de dessin** : direct, photos, enregistrement et workers parallèles passent tous par `sync → paint → native`, ce qui empêche l'aperçu et la vidéo finale de diverger.
3. **Une fenêtre par processus** : l'état Vulkan natif est global au processus (`g_inst` / `g_dev` / `g_swapchain`) ; le multi-fenêtres n'est pas pris en charge.
4. **Sortie explicite** : la taille et la cadence appartiennent à l'API (`MLWindow(w, h, fps=)` ou `width=`/`height=`/`fps=` du recorder), 1920×1080@60 par défaut ; une paire légale hors de la matrice testée imprime un avertissement.
5. **Compatibilité ManimCE** : `finish()`, `clean_up_from_scene()`, updaters et `z_index` suivent la sémantique CE au plus près.

## Plan du code

```text
real_time_manim/
  __init__.py          # réassemblage de l'espace de noms, entrées RTM paresseuses
  record.py            # fast_record_scene / record_scene / ordonnancement parallèle
  frames.py            # FrameServer : construire une fois, rendre n'importe quelle image
  timeline.py          # Timeline : begin/evaluate/render_at/frame_times
  preview.py           # aperçu interactif (curseur / terminal)
  window/
    core.py            # liaisons DLL, publication caméra, sync
    paint.py           # par mobject → émetteurs Add* natifs
    paint_order.py     # ordre de rendu CE et _PaintQueue
    play.py            # boucle de play, rendu du timeline, couche statique
    fast_surface.py    # batch GPU Surface dense + Rotate rigide rapide
    recording.py       # captures, pipe ffmpeg, cycle d'enregistrement
  render/              # émission formes/texte/images, ombrage, caches
native/
  vulkan_init.c        # instance/périphérique/swapchain/render pass/pipelines
  vulkan_draw.c        # rejeu des commandes, montée des sommets, écriture du command buffer
  vulkan_texture.c     # pipeline textures d'images et dessins entrelacés
  vulkan_post.c        # post-traitement bloom / tonemapping
  platform.c/.m/.linux.c        # entrées plateforme, pool de formes, lecture retour
  readback_common.c    # anneau readback partagé Windows/Linux
  draw_state.c         # files de primitives partagées + envoi rapide des runs
```

> Le chapitre suivant commence par le cycle de vie `Scene` et `MLWindow`.
