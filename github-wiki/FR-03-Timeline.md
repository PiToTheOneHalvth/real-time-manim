> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · **Français** · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 Timeline et adressage d'images

## Pourquoi un timeline

Le Manim traditionnel avance `Scene.play` image par image contre l'horloge réelle pendant que les `Mobject` mutent sur place. Sauter à l'image N veut dire rejouer depuis 0 — ce qui rend lents enregistrement, aperçu et travail parallèle.

Le `Timeline` de RTM représente une scène comme des entrées d'animation sur un seul axe temporel global :

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # l'image à 1.5 s, directement
```

Cela exige qu'`interpolate(alpha)` soit une **fonction pure de alpha** : `begin()` capture les copies de départ/fin, ensuite n'importe quel alpha peut recalculer l'état.

## Structure de données

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration : start + run_time de la dernière entrée
  _prepared: True après finalize()
  _baseline: instantané de l'état écrit de la scène (seul un ordonnancement décalé en a besoin)
  _start_snapshots: état au begin() de chaque animation
  _frozen_windows: intervalles [start, end) du freeze_current_frame de CE
```

## finalize()

`finalize()` tourne une fois, et l'ordre compte :

1. **Décider si un baseline est nécessaire** : si les entrées ne démarrent pas toutes à 0 (le timeline global de `FrameServer` / `jobs=N`), snapshotter d'abord l'état complet de `scene.mobjects`.
2. `begin()` des entrées **par start croissant** ; avant chacune, avancer les précédentes jusqu'à leur start, pour qu'une animation chaînée (fin de A, début de B) voie l'état final de A et non l'état initial de la scène.
3. Enregistrer le snapshot de départ de chaque animation, pour qu'un seek puisse revenir à l'état « pas encore commencée ».
4. Résoudre la sémantique gelée/passée de `Wait` et construire `_frozen_windows`.

Le baseline est la correction du #122 : `begin()` peut appeler `interpolate(0)` et écrire dans des mobjects qui n'appartiennent pas à l'animation ; sans baseline, ces écritures contamineraient toutes les images antérieures.

## evaluate(t)

`evaluate(t)` ne change que l'état de la scène ; il ne dessine jamais :

- **Premier appel / vers l'avant** : la scène porte déjà l'état de l'image précédente, il suffit d'avancer les entrées commencées dans l'ordre de départ.
- **Seek arrière / premier pas décalé** : restaurer le baseline, puis remettre les entrées « pas encore commencées » à leurs snapshots de départ (ordre de départ inverse, pour que la plus ancienne s'écrive en dernier).
- **Fenêtre gelée** : ne pas actionner les updaters ; l'image tient, mais `_last_t` continue d'avancer et la première image après la fenêtre reçoit le dt de la précédente.
- **Updaters** : `drive_animation_updaters` avance d'abord la copie propre de l'animation, puis interpole les mobjects, conformément à `Scene.update_to_time` de CE.
- **Crochets de finish** : avec `finish_hooks=True`, une entrée exécute `finish()` une fois après sa fin puis tient son état final, pour que des choses comme `Blink` ne soient pas ré-interpolées en arrière.

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # change l'état de la scène
  ├─ sync(scene)          # met cet état en file comme commandes natives
  ├─ tick()               # écrit le command buffer, soumet, présente
  └─ request_readback()   # optionnel : copier cette image en staging avant la présentation
```

L'ordre ne peut pas s'inverser : `sync` doit mettre en file l'état de `t` avant que `tick` ne le dessine. Une première version les avait à l'envers, et la lecture après `render_at(t)` renvoyait l'image précédente.

## frame_times(fps)

`Timeline.frame_times` construit la liste de temps depuis **la grille d'images locale de chaque play** :

- les entrées d'un même `start` forment un groupe ;
- chaque groupe suit la règle de comptage CE (`ce_frame_count`) ;
- les waits gelés comptent par `int()`, si bien que `round(duration*fps)` ne peut rien contredire avec la lecture image par image.

Ainsi un indice d'image signifie la même chose dans `FramePreview`, `FrameServer`, `record_mp4` et les workers parallèles.

## FrameServer

```python
fs = FrameServer(MyScene)      # un construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # rendre + lire en retour
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` cache la fenêtre par défaut ; `show_frame(t)` la révèle. `save_frame_async` donne l'encodage/écriture PNG à un pool de fils, ne laissant sur le fil principal que la lecture GPU.

## Animations à état

Ce qui suit n'est pas fonction pure de alpha :

- les accumulatives (`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed`, ...) ;
- celles qui portent leurs propres updaters ;
- un `interpolate_mobject` sur mesure dépendant d'un état externe (compteurs de module, `Story.state(t)`, ...).

`Timeline.add` les marque `stateful` ; `strict=True` les refuse net. `FrameServer` tourne quand même, mais la sémantique d'un seek quelconque reste à la charge de l'animation. Une animation sur mesure doit loger son état dans une copie du mobject, ou garder `interpolate(alpha)` sans effet de bord.

## Fichiers clés

- `real_time_manim/timeline.py` : `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py` : `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py` : la boucle `play` directe
