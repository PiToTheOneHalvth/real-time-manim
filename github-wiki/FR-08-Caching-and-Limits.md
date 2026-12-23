> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · **Français** · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 Caches, performance et limites

## Niveaux de cache

La performance de RTM vient de ne pas refaire le même travail chaque image. Les caches vivent à plusieurs étages :

| Cache | Où | Invalidation par |
| --- | --- | --- |
| compilation texte/math | `media/Tex`, `media/texts` de manim | changement de contenu / `clear_tex_cache()` |
| textures ImageMobject | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| émission par lot | `_rtm_quad_run` / `_rtm_poly_run` | changement de géométrie, viewport ou couleur |
| projection des maillages | `MeshBatch._projected`, `_idx_key`, `_lit_key` | `mark_geometry_dirty()` / changement de viewport |
| couche statique | `MLWindow._static_layer` | changement caméra/fond/updater |
| ombrage des faces 3D | `mob._rtm_shade_cache` | changement géométrie/couleur/lumière |

### Texte et math

- avec l'extra `[typst]` installé, `MathTex` passe par le backend Typst en processus et n'a pas besoin de LaTeX ;
- la sortie compilée atterrit dans le cache média de manim ;
- les workers parallèles reçoivent des répertoires média privés, pour que SVG et temporaires ne se marchent pas dessus ;
- `restore_tex_cache` / `save_tex_cache` déménagent le cache de compilation entre machines.

### Images

`send_image` ne travaille vraiment que sur les textures qui ont changé :

- les images entièrement transparentes sont sautées avant tout travail pixel, d'après l'alpha ;
- les images statiques mettent en cache le tampon RGBA opaque, le digest et la copie ctypes ;
- `set_opacity` avec un alpha uniforme ne change que l'opacité du quad, sans réécrire l'alpha par pixel ;
- les masques par pixel se remontent quand même (les images caméra comptent sur les compteurs de révision).

### Maillages

- `append_indexed` ne projette les sommets uniques qu'une fois ;
- tant que viewport et géométrie ne bougent pas, projection, ramassage et tampon d'indices se réutilisent ;
- `mark_geometry_dirty()` est le crochet d'invalidation manuel.

### Couche statique

Les racines sans updater peuvent se cuire dans une texture, après quoi chaque image ne dessine qu'un seul quad. Le prix : des « pixels gelés » — le moindre updater, y compris un qui écrit ailleurs, désactive la cuisson.

## Modèle de performance

Le coût d'une image se découpe à peu près ainsi :

```text
CPU : parcourir les unités de rendu → projeter → remplir commandes/sommets natifs
GPU : montée → maillages → painter → images → post
IO  : lecture retour → ffmpeg (pendant l'enregistrement)
```

Quelques ordres de grandeur en 1080p :

- un `FrameServer.render_frame` à vide est de l'ordre de la milliseconde ;
- les scènes denses en texte/courbes sont dominées par les émetteurs CPU et les comptes de sommets ;
- les grands maillages coûtent surtout la projection Python + la montée des sommets, pas les draw calls ;
- bloom/tonemapping, c'est une copie plein écran plus un pass mi-résolution, ~0.4 ms de GPU en 1080p ;
- `jobs=N` n'est pas linéaire : lecture retour, encodage, bande passante mémoire et lancement de processus rognent le gain.

## Diagnostic

`RTM_DIAGNOSTICS=1` imprime une ligne par play :

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

Signification :

- `static=on/off` : la couche statique a-t-elle participé ;
- `mesh=...v` : pic de sommets maillage de ce play ; surveiller vers 262k/524k ;
- `tex_uploads` : vraies montées de textures ;
- `post=on/off` : post-traitement activé ou non.

`RTM_AUTO_DEPTH_DEBUG=1` imprime racines et comptes de sommets du chemin de profondeur automatique.

## Contraintes dures

- **Format de sortie** : 1920×1080@60 par défaut ; tout côté pair de 320–7680 px (aire ≤ 33.2 Mpx) et tout fps entier de 1–240 sont acceptés, avec un avertissement hors de la matrice testée et `OutputFormatError` pour les valeurs absurdes.
- **Une fenêtre par processus** : l'état Vulkan natif est global au processus ; l'enregistrement parallèle utilise plusieurs processus.
- **Pas de tri de transparence par pixel pour les maillages** : la géométrie translucide coplanaire se mélange dans l'ordre de soumission.
- **Animations à état** : `Rotate`, `SpeedModifier`, celles avec updaters, et un `interpolate_mobject` sur mesure dépendant d'un état externe ne garantissent pas une sémantique de fonction pure pour un seek quelconque.
- **macOS** : MoltenVK requis (`brew install molten-vk`) ; bloom, lit mesh et profondeur painter sont vérifiés sous macOS en 2.0.14 ; les accélérations optionnelles absentes du dylib retombent automatiquement sur les chemins Python.
- **ffmpeg** : requis dans le `PATH` pour enregistrer.

## Goulots habituels

| Symptôme | Cause probable | Correctif |
| --- | --- | --- |
| lent avec beaucoup de texte | reglyphes recompilés/renvoyés chaque image | utilisez les caches, évitez de rebâtir `Text` par image |
| surfaces lentes | le painter soumet face par face | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| nombre d'images faux à l'enregistrement | estimation par `duration*fps` | utilisez `Timeline.frame_times` |
| couture visible entre tronçons parallèles | quantification des I-frame H.264 | intermédiaires sans perte, ou comparaison sur la même keyframe |
| moitié d'image manquante | comptes de sommets au-dessus de `MAX_VERTICES` | scindez la scène / réduisez la subdivision bezier |
| ne démarre pas sur mac | MoltenVK absent | `brew install molten-vk` |

## Fichiers clés

- `real_time_manim/render/image.py` : cache des textures d'image
- `real_time_manim/window/core.py` : couche statique, soumission des maillages
- `real_time_manim/window/play.py` : préparation de la couche statique, ligne de diagnostic
- `real_time_manim/render/util.py` : cache d'ombrage 3D
- `real_time_manim/util.py` : aides du cache texte

> Les accélérations mesurées par type de scène sont dans [09 Performance par type de scène](FR-09-Performance).
