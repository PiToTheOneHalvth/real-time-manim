# Méthodes d'enregistrement

real-time-manim n'a **pas d'interface en ligne de commande** — vous effectuez le rendu par des appels de fonctions Python. Les trois méthodes correspondent à trois réponses différentes à la question « que verrez-vous » :

| Méthode | Ce que vous voyez | Sortie | Exact à l'image près ? | Pour |
| --- | --- | --- | --- | --- |
| `fast_record_scene` | Rien ne s'ouvre ; la progression s'affiche dans la console | mp4 | Oui | Rendu par lots, le choix par défaut au quotidien |
| `record_scene` | Une fenêtre s'ouvre et joue l'animation en temps réel | mp4 | Non (horloge réelle) | Rendu pendant que des personnes regardent |
| `FramePreview` | Une fenêtre statique + une barre de contrôle ; naviguez image par image | Aucune (peut enregistrer des PNG) | Oui | Régler les animations, trouver une image |

Détails ci-dessous.

## 1. `fast_record_scene` — enregistrement rapide hors ligne (sans fenêtre)

La fenêtre **ne s'ouvre jamais** ; RTM lit le framebuffer Vulkan image par image en arrière-plan et l'envoie directement à ffmpeg. C'est le chemin le plus rapide et il est exact à l'image près. Utilisez-le pour le rendu par lots et les sorties scriptées.

```python
from real_time_manim import *

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène à la fenêtre
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # fait apparaître un cercle en fondu sur 1 seconde
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # déplace le cercle vers la droite
        win.play(Wait(0.5))   # attend 0,5 seconde
        win.close()   # ferme la fenêtre

fast_record_scene(Demo, "demo.mp4")# exporte vers demo.mp4 dans le répertoire du projet
```

**Ce que vous verrez** : rien à l'écran ; la console affiche, dans l'ordre :

```
[FastRecord] Pipe: 1920x1080 @ 60 fps (bgra) -> .../demo.mp4
[record] window #1 -> .../demo.mp4
[FastRecord] Saved: .../demo.mp4 (150 frames, ... KB)
```

La première ligne est le pipeline d’enregistrement : 1920×1080 est la taille demandée par `MLWindow` dans la scène (et aussi la valeur par défaut). **Sous macOS, ce chemin passe par VideoToolbox par défaut** (le journal affiche `[FastRecord] VideoToolbox: ...`, sans passer par ffmpeg) ; `RTM_MAC_VT=0` fait revenir au pipeline x264 ci-dessus (le journal redevient `[FastRecord] Pipe: ...`).

`150 frames` = une animation de 2,5 secondes × 60 fps — **chaque image est écrite sur le disque exactement**, en correspondance avec les durées des appels `win.play`.

Paramètres courants : `out_path` (par défaut `~/Downloads/output.mp4` s'il est omis), `hidden=False` (**ouvre la fenêtre pendant le rendu tout en restant exact à l'image près** — utilisez-le lorsque vous voulez regarder tout en ayant besoin d'une vidéo exacte), `fps=` (n'importe quel entier de 1 à 240). Tous les paramètres : [Options d'enregistrement et de fenêtre RTM](../01-Scènes-et-caméras/Configuration/05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md).

## 2. `record_scene` — enregistrement en direct et visible (vous voyez la fenêtre)

La fenêtre **s'ouvre réellement** et l'animation se joue en temps réel, tandis qu'un thread en arrière-plan capture les images selon l'horloge réelle et compose un mp4. Utilisez-le lorsque vous voulez effectuer le rendu et le montrer à des personnes en même temps.

```python
from real_time_manim import *
from real_time_manim.record import record_scene

class Demo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM
        win.scene = self   # lie la scène à la fenêtre
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # fait apparaître un cercle en fondu sur 1 seconde
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # déplace le cercle vers la droite
        win.play(Wait(0.5))   # attend 0,5 seconde
        win.close()   # ferme la fenêtre

record_scene(Demo, "demo_live.mp4")# ouvre la fenêtre et joue en direct, en enregistrant vers demo_live.mp4
```

**Ce que vous verrez** : une vraie fenêtre s'ouvre et joue l'animation jusqu'au bout (`[Record] Recording to ... at 60 fps` au début, `[Record] Captured N frames in X.Xs ... encoding ...` à la fin). La durée du mp4 enregistré correspond à la lecture réelle.

> Remarque : `record_scene` capture **image par image** — le thread de rendu lit le framebuffer une fois par image dessinée et l'envoie directement à l'encodeur ; le nombre d'images correspond donc au rendu hors ligne (mesuré sur cette machine : 150 images / 2,50 s, la même durée que le clip hors ligne ci-dessus). Il faut une fenêtre visible et la lecture se fait en temps réel ; pour une sortie exacte et sans tête, utilisez `fast_record_scene`.

## 3. `FramePreview` — aperçu image par image (navigation, sans vidéo)

Ouvre une **fenêtre statique + une barre de contrôle** qui, par défaut, ne joue rien. Faites glisser le curseur (ou passez en mode saisie, tapez un numéro d'image ou un temps, ou saisissez au terminal) et cette image apparaît **immédiatement** dans la fenêtre — pas de relecture depuis l'image 0, pas de pré-rendu de toute la vidéo.

Reprenez le fichier de la section 1, remplacez la dernière ligne `fast_record_scene(Demo, "demo.mp4")` par l'extrait ci-dessous (laissez la scène `Demo` telle quelle), et ajoutez un import en haut du fichier :

```python
from real_time_manim import FramePreview   # à ajouter en haut du fichier

FramePreview(Demo).run()   # ouvre la fenêtre d'aperçu image par image (curseur par défaut)
```

**Ce que vous verrez** : une fenêtre vidéo avec une barre de contrôle monochrome aux arêtes nettes de 64 px juste en dessous (marque RTM blanc transparent, curseur carré, SAVE PNG blanc, QUIT sombre), et sa rangée inférieure affiche `Frame 0 / 150  ·  t = 0.000 s` en direct ainsi que la destination des PNG `SAVE → <out_dir>` à droite. Faites glisser le curseur pour échantillonner n'importe quelle image ; le mode curseur gère aussi le clavier (`←/→` pas à pas, `Space` lecture, `S` enregistrer le PNG, `Q` quitter). En mode zone de texte (`controls="input"`, une zone de texte + Jump / Save PNG / Quit) vous pouvez saisir :

| Saisie | Signification |
| --- | --- |
| `120` / `120f` | aller à l'image 120 |
| `1.5` / `1.5s` | aller à 1,5 seconde |
| `+10` / `-1` | avancer/reculer de N images depuis l'image courante |
| `s` | enregistrer l'image courante en PNG (répertoire `frames/` par défaut) |
| `p` | jouer depuis l'image courante (toute saisie interrompt) |
| `q` | quitter |

Mode zone de texte : `FramePreview(Demo, controls="input").run()`.

La barre de contrôle est une fenêtre native sous Windows / macOS, et **elle existe aussi sous Linux** : une fenêtre X11 redimensionnable (dessinée avec pyglet + Pillow, déjà présents dans le paquet), qu'un gestionnaire de fenêtres en mosaïque peut intégrer à la disposition au lieu de recouvrir les autres fenêtres ; sans session GL/X11, ou avec `--no-bar`, elle retombe automatiquement sur l'entrée terminal.

Sans écrire de script, vous pouvez aussi l'ouvrir directement (`Hello` est une classe de scène dans `my_scene.py`) :

```bash
python -m real_time_manim.preview my_scene:Hello            # à partir de l'image 0
python -m real_time_manim.preview my_scene:Hello --at 300   # s'arrêter directement à l'image 300
python -m real_time_manim.preview my_scene:Hello --controls input --pos 40,40
```

`--out DIR` est le répertoire où `s` / `Save PNG` enregistre les PNG (par défaut `frames/`, relatif au répertoire courant ; la barre affiche le chemin résolu), `--fps` détermine la conversion entre numéros d'image et secondes, et `--quiet` réduit les impressions.

Pour récupérer et enregistrer une image précise directement depuis un script (sans barre de contrôle), branchez le `FrameServer` qui se trouve derrière sur la scène `Demo` de la section 1 (là encore, ajoutez l'import en haut du fichier) :

```python
from real_time_manim import FrameServer   # à ajouter en haut du fichier

fs = FrameServer(Demo)            # exécute construct() une fois, sans rien dessiner
fs.save_frame(1.5, "frame_1.5.png")# enregistre l'image à 1,5 seconde en PNG (~10 ms, toute image est aussi rapide)
fs.close()
```

---

**En résumé** : pour la sortie quotidienne, `fast_record_scene` ; pour montrer le rendu à des personnes au fur et à mesure, `record_scene` (ou `fast_record_scene(hidden=False)` — une fenêtre s'ouvre mais le résultat reste exact à l'image près) ; pour régler les animations et trouver une image, `FramePreview` / `FrameServer`.

Voir aussi : [Installation](01-Installation.md) · [Options d'enregistrement et de fenêtre RTM](../01-Scènes-et-caméras/Configuration/05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)
