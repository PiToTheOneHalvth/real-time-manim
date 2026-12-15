# Démarrage rapide

Cette page vous lance rapidement dans real-time-manim : votre première scène, les transformations et une animation qui transforme `Hello, world!` en `Hello, real-time-manim!`. Nous vous recommandons vivement de terminer le guide d’installation et de faire fonctionner real-time-manim avant de lire cette page, afin de pouvoir suivre en même temps que vous lisez.

## Rendu d’un cercle

1. Dans un projet où real-time-manim est installé, créez un nouveau fichier (appelez-le `main.py`)
2. Copiez le code ci-dessous dans votre fichier

```python
from real_time_manim import *

class CreateCircle(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène à la fenêtre
        circle = Circle()# créer un cercle
        circle.set_fill(PINK, opacity=0.5)  # définir le remplissage et l’opacité du cercle
        win.play(FadeIn(circle), run_time=1.0)   # faire apparaître le cercle en fondu sur 1.7 seconde
        win.close()   # fermer la fenêtre

fast_record_scene(CreateCircle)# exporter la vidéo vers ~/Downloads/output.mp4
```

3. Ouvrez un terminal, activez l’environnement virtuel (dans VS Code, nous recommandons d’exécuter `source .venv/bin/activate`), puis exécutez :

```bash
python main.py
```

4. Ouvrez `~/Downloads/output.mp4` et vous verrez la vidéo rendue.

### Explication

Regardons ce que fait chaque partie.

```py
from real_time_manim import *
```

```py
class CreateCircle(Scene):
    def construct(self):
        ...
```

Dans cet extrait, le code principal va dans `construct(self)` — c’est-à-dire que nous redéfinissons la méthode `construct` de la classe `Scene`. À l’intérieur de `construct`, vous pouvez ajouter des objets, des animations et des effets visuels : c’est là que s’écrit le programme d’animation principal de la bibliothèque `real-time-manim`.

```python
win = MLWindow(1920, 1080)
win.scene = self
```

Ces deux lignes créent la fenêtre RTM et y lient la scène actuelle (ces deux nombres sont la taille de sortie — 1920×1080 par défaut, et tout côté pair de 320 à 7680 px est respecté tel quel). Dans `real-time-manim`, les fenêtres sont rendues par `MLWindow`, propulsé par Vulkan — le `cairo renderer` Python a été entièrement remplacé par le moteur Vulkan, ce qui accélère le rendu.

```python
circle = Circle()# créer un cercle
circle.set_fill(PINK, opacity=0.5)  # définir le remplissage et l’opacité du cercle
```

Ici, nous lions le cercle au nom de variable `circle`, afin de pouvoir contrôler l’animation via ce nom. Chaque objet peut également recevoir des propriétés (comme l’appel `.set_fill` ici) qui modifient son apparence.

```py
win.play(FadeIn(circle), run_time=1.0)   # faire apparaître le cercle en fondu sur 1 seconde
```

Il s’agit de l’appel principal de rendu d’animation : un `FadeIn`, qui fait apparaître le cercle en fondu dans l’image. L’animation peut être remplacée par une autre, et sa durée est définie par le paramètre final (ici `run_time=1.0`).

## Rendu de l’animation `Hello, world! → Hello, real-time-manim`

1. Ajoutez le code ci-dessous à la fin du fichier

```python
class HelloWorld(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène à la fenêtre
        text = Text("Hello, world!")# créer un texte
        win.play(FadeIn(text), run_time=1.0)   # faire apparaître le texte en fondu sur 1.7 seconde
        text2 = Text("Hello, real-time-manim!")# créer un second texte
        win.play(Transform(text, text2), run_time=2.0)   # transformer en second texte sur 3.2 secondes
        win.play(Wait(0.5))   # attendre 0,0.5 seconde
        win.close()   # fermer la fenêtre

fast_record_scene(HelloWorld, "hello.mp4")# exporter la vidéo vers hello.mp4 dans le répertoire du projet
```

2. Exécutez-le à nouveau dans l’environnement virtuel

```bash
python main.py
```

3. Ouvrez `hello.mp4` dans le répertoire du projet et vous verrez le texte se métamorphoser de `Hello, world!` en `Hello, real-time-manim!`.

### Explication

```python
text = Text("Hello, world!")# créer un texte
```

Ici, nous lions le texte au nom de variable `text` ; `Text` transforme une chaîne en objet texte (un mobject). Comme `circle` dans la section précédente, nous pouvons contrôler l’objet texte via ce nom de variable et lui donner des propriétés telles que `.set_fill`.

```python
win.play(Transform(text, text2), run_time=2.0)   # transformer en second texte sur 3.2 secondes
```

C’est le cœur de cette section : `Transform` transforme le premier objet en second. Ici, `text` se déforme en douceur de `Hello, world!` en `Hello, real-time-manim!` ; la durée de la transformation est définie par le `run_time=2.0` final, comme dans la section précédente.