> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · **Français** · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 Modèle d'exécution

## Cycle de vie de la scène

RTM ne pilote jamais `Scene.render()` de ManimCE ; les enregistreurs déroulent un cycle de vie explicite :

```text
scene.setup()
scene.construct()
scene.tear_down()
```

L'implémentation est `record.scene_lifecycle()`. Vous n'écrivez que `construct()`, et dedans :

1. créer une `MLWindow` ;
2. lier la scène avec `win.scene = self` ;
3. poser le contenu statique avec `self.add(...)` ;
4. animer ou attendre avec `win.play(...)` ;
5. finir avec `win.close()` (qui clôt aussi l'encodage pendant l'enregistrement).

`MLWindow` tient un registre qui n'autorise exactement qu'une fenêtre vivante par processus ; la seconde lève immédiatement, parce que l'état Vulkan natif est global au processus.

## Initialisation de la fenêtre

`MLWindow.__init__` fait à peu près ceci :

- localise et charge `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` avec `ctypes.CDLL` ;
- lie les fonctions exportées (`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`) ;
- appelle `Vulkan_InitEx(w, h, hidden)` pour créer instance/surface/périphérique/swapchain ;
- en cas d'échec, appelle `Vulkan_Shutdown()` avant de lever, pour ne rien laisser à moitié initialisé.

`with MLWindow(...) as win:` appelle `close()` à la sortie du bloc ; un filet `atexit` existe aussi, mais ce qui achève un fast record manuel et remonte les erreurs de l'encodeur, c'est le `close()` explicite.

## Les deux modes de play()

`MLWindow` porte un `_schedule_mode` de niveau classe :

### Mode direct (défaut)

`win.play(*animations, run_time=...)` :

1. résout les durées et si `Wait` gèle ;
2. construit un `Timeline` pour ce groupe d'animations ;
3. boucle sur les images : `timeline.evaluate(t)` → `sync(scene)` → `tick()` ;
4. exécute `finish()` / `clean_up_from_scene()` de chaque animation à la fin ;
5. avance `_cursor`.

### Mode ordonnancement (`FrameServer` / workers)

`FrameServer` met `_schedule_mode = True` un instant puis lance `construct()` :

- `win.play(...)` **ne dessine pas** ; il ajoute l'animation à `win._sched` ;
- `_cursor` s'accumule et forme un timeline global ;
- après le retour de `construct()`, `window.build_timeline()` appelle `finalize()` une fois ;
- dès lors, `render_frame(t)` ne fait que `evaluate` + dessin.

C'est de là que vient « construire une fois, rendre n'importe quelle image ».

```text
direct :        play → Timeline → par image evaluate + sync + tick
ordonnancement : play → _sched (enregistre seulement) → build_timeline() → FrameServer.render_frame(t)
```

## sync / tick par image

`MLWindow.sync(scene)` est le point d'entrée Python de chaque image. Il :

- publie la caméra (`camera_state` : centre du cadre, hauteur, rotation, distance focale, source de lumière) ;
- publie la couleur de fond ;
- décide si la couche statique est réutilisable ;
- rassemble les racines de la scène et calcule l'ordre de rendu ;
- soumet les maillages explicites / `MeshMobject` trouvés dans la scène ;
- remet les primitives painter à la liste de commandes natives.

`tick()` déclenche le `Vulkan_Tick` natif : écrire le command buffer, soumettre, présenter (ou lire en retour).

## Caméra et 2D/3D

- Les scènes 2D n'ont pas de matrice de rotation : la projection est affine et l'ordre de rendu retombe sur l'ordre documentaire + `z_index`.
- Les scènes 3D (`ThreeDCamera` / `set_camera_orientation`) publient une matrice de rotation : les émetteurs projettent en espace caméra et l'ordre de rendu trie par profondeur caméra.
- `fixed_in_frame_mobjects` ignorent la rotation et restent en espace écran (sous-titres, titres).

## Ordre de close()

`close()` arrête d'abord le fil d'enregistrement / le fast record, puis appelle `Vulkan_Shutdown()`. L'ordre n'est pas optionnel : éteindre Vulkan pendant que le fil d'enregistrement lit encore le swapchain fait planter.

`record._AutoRecord` injecte `_finish_fast_record()` / `stop_record()` avant le vrai `close()`, si bien qu'un banal `win.close()` dans une scène enregistrée termine aussi l'encodage.

## Fichiers clés

- `real_time_manim/window/core.py` : construction de fenêtre, liaisons DLL, `sync`
- `real_time_manim/window/play.py` : boucle de play, rendu du timeline
- `real_time_manim/window/recording.py` : `close`, cycle d'enregistrement
- `real_time_manim/record.py` : `scene_lifecycle`
- `real_time_manim/frames.py` : mode ordonnancement et `FrameServer`
