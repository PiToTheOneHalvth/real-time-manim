# Utiliser les LLM et les agents

real-time-manim est un projet jeune : les LLM généralistes (ChatGPT, Claude, etc.) n'ont presque rien à son sujet dans leurs données d'entraînement — mais RTM est lui-même **le modèle de données de ManimCE + une fenêtre Vulkan**, donc un modèle capable d'écrire du ManimCE connaît déjà 90 % du travail. La pièce manquante n'est que la couche RTM. Cette page vous apprend à fournir cette couche au modèle : avec le bon contexte, le code RTM qu'il écrit fonctionne généralement du premier coup.

## 1. Ce que votre modèle sait et ne sait pas

| Il sait déjà | Il ne sait pas (spécifique à RTM) |
| --- | --- |
| Toutes les classes, animations et couleurs de ManimCE (RTM embarque ManimCE 0.21.0 — le namespace est identique) | La couche fenêtre : `MLWindow`, `win.play`, `win.scene`, `win.close` |
| Écrire du Python, lire les tracebacks | RTM n'a **pas de CLI manim** — on effectue le rendu via `fast_record_scene` |
| Tout ce que contiennent les tutoriels Manim génériques | Les règles RTM : sortie par défaut 1920×1080@60 (configurable), Vulkan, routage typst |

En résumé : **ne le faites pas réapprendre ManimCE — comblez seulement la couche RTM**. La voici.

## 2. Collez-lui ce bloc de contexte

Pour n'importe quel modèle (chat web, Claude Code, Codex — tous fonctionnent), collez ce bloc avant la première requête. L'anglais est recommandé — les documents de référence destinés aux agents sont en anglais :

```text
You are writing real-time-manim (RTM) code. RTM is a Vulkan real-time rendering
backend for ManimCE: it bundles ManimCE 0.21.0 and re-exports the whole namespace,
so every ManimCE class/animation works — but the driving layer is different.

Hard facts (do not contradict these):
- Import name: real_time_manim (underscores). Never write real-time-manim (the
  pip package name, hyphens) in an import. Always import real_time_manim first.
- There is NO manim CLI. Render from Python:
    fast_record_scene(SceneClass, "out.mp4")   # offline, no window, frame-exact
    record_scene(SceneClass, "out.mp4")        # visible window, wall-clock
- Every scene must create an MLWindow inside construct():
    win = MLWindow(1920, 1080)   # 1920x1080@60 est la valeur par défaut ; w, h, fps= pour autre chose
    win.scene = self           # REQUIRED binding
    win.play(...)              # playback goes through the window, not self.play
    win.close()                # REQUIRED, or nothing is flushed
- Output defaults to 1920x1080 @ 60 fps and is set in Python: the scene's
  MLWindow(w, h, fps=...) owns the format (any even 320-7680 px side, integer
  1-240 fps, area <= 33.2 Mpx); a recorder only overrides it when you pass
  width=/height=/fps=. There are still no -ql/-qm quality flags, no --fps and
  no transparent output; manim.cfg is mostly not read.
- MathTex compiles via Typst when the typst extra is installed (no LaTeX needed);
  Tex always needs LaTeX.
- Reference (read before coding, in this order): RTM-Wiki/agent/README.md first,
  setup.md when the machine is new, perf.md before adding jobs= or optimising,
  debug.md when a frame looks wrong, then the domain file (runtime, scene-camera,
  mobject, animation-transform, animation-motion, geometry, text, coords-charts,
  three-d, graph-vector, utils), then gotchas.md for errors, patterns.md for recipes.
```

### Explication

- La première ligne établit la relation RTM–ManimCE : le modèle traite RTM non pas comme une bibliothèque inconnue, mais comme « la pile qu'il connaît déjà + une couche fenêtre » ;
- Les « Hard facts » sont toutes des contraintes fortes (voir [Méthodes d'enregistrement](03-Méthodes-d-enregistrement.md) et les tableaux de paramètres de chaque chapitre) — avec elles, le modèle n'inventera pas un `manim -qh` inexistant ;
- Le dernier paragraphe est une liste de lecture : lire la référence avant de coder vaut mieux que les essais-erreurs.

## 3. Orientez-le vers le wiki des agents

Le dépôt contient toute une **référence condensée en anglais destinée aux agents** : `RTM-Wiki/agent/`, 20 pages. C'est essentiellement une réorganisation de ce manuel, avec trois pages de contenu supplémentaire :

| Fichier | Contenu |
| --- | --- |
| `README.md` | Modèle mental, différences avec ManimCE, règles, points d'entrée, modes d'exécution, caches, carte des fichiers, carte du manuel (**à lire en premier**) |
| `setup.md` | La machine elle-même : installation par plateforme, affichage/Xvfb, choix du GPU, ffmpeg, polices, variables d'environnement, recettes CI, et une sonde qui le prouve en une seconde |
| `debug.md` | Comment lire les produits : images fixes, planches-contacts, curseur pour le mouvement, `count_only`/`segment`, traces de variables d'environnement, tableau des symptômes visuels |
| `perf.md` | Ce qui est rapide : pourquoi la valeur par défaut est plus rapide que `jobs` en dessous de 8 secondes, mesh vs painter, modèle de coût des images/du texte, `RTM_DIAGNOSTICS` |
| `runtime.md` | Installation, exécution, `MLWindow`, enregistrement, images arbitraires, `Timeline` |
| `scene-camera.md` | Cycle de vie de la scène, play/wait, ajout à l'écran, scènes spéciales, caméras, config |
| `mobject.md` / `animation-transform.md` / `animation-motion.md` / `geometry.md` / `text.md` / `coords-charts.md` / `three-d.md` / `graph-vector.md` / `utils.md` | Références par domaine (correspondant aux chapitres 01–08 de ce manuel) |
| `gotchas.md` | Catalogue d'erreurs : erreur → cause → correction |
| `patterns.md` | Recettes copiables-collables |
| `runbook.md` / `filmcraft.md` / `style.md` | Faire un film pour un public : pipeline, savoir-faire, valeurs de style quantifiées |

Trois façons de le lui fournir :

1. **L'agent s'exécute dans le dépôt** (Claude Code / Codex / Hermes) : ne faites rien — le `AGENTS.md` à la racine du dépôt le dirige vers `RTM-Wiki/agent/README.md` ;
2. **L'agent n'a que le paquet, pas le dépôt** : `python -m real_time_manim` imprime l'index, `--full` imprime le texte complet assemblé, `--path` imprime le répertoire ; en Python, utilisez `real_time_manim.llms()` ;
3. **Chat web où l'on ne peut coller qu'un bloc** : donnez-lui `llms-full.txt` (tout le wiki des agents en un seul fichier, environ 750 Ko), ou le bloc de la section 2.

## 4. Le squelette de scène minimal

Faites partir l'agent de ce squelette plutôt que d'écrire à partir de zéro :

```python
from real_time_manim import *

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM (par défaut 1920×1080@60 ; w, h, fps= pour choisir autre chose)
        win.scene = self   # lie la scène à la fenêtre (obligatoire)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # dessine le carré en 1.7 seconde
        win.play(Wait(0.5))   # attend 0.5 seconde
        win.close()   # ferme la fenêtre (obligatoire, sinon rien n'est vidé sur disque)

fast_record_scene(MyScene, "out.mp4")# exporte vers out.mp4 dans le répertoire du projet
```

### Explication

- Le squelette se résume à quatre choses : **créer la fenêtre, lier la scène, jouer, fermer** — sans `win.scene = self`, `play` échoue immédiatement ; sans `win.close()`, le fichier peut être vide ;
- `fast_record_scene` effectue le rendu hors ligne : pas de fenêtre, image exacte, quelques secondes par exécution (voir [Méthodes d'enregistrement](03-Méthodes-d-enregistrement.md)).

## 5. Erreurs fréquentes des agents

| Il a écrit | Ce que vous verrez | Ce qu'il faut lui répondre |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `command not found` | RTM n'a pas de CLI ; utilisez `fast_record_scene(Hello, "out.mp4")` |
| `from manim import *` / `import manimlib` | `RuntimeWarning` (identités de classes issues de la copie externe) | Toujours `import real_time_manim` en premier |
| `import real-time-manim` | `SyntaxError` | Le nom d'import est `real_time_manim` (underscores) |
| Oubli de `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Le lier à l'intérieur de `construct` |
| Oubli de `win.close()` | Fichier de sortie vide/incomplet | Appeler `win.close()` à la fin |
| Mobject nu passé à `win.play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | L'envelopper dans `FadeIn`/`Create`/`Write` |
| Flags `-ql` / `--fps 30` / `-t` | Ils n'existent pas | Le format se donne en Python : `MLWindow(1280, 720, fps=30)` ou `fast_record_scene(..., width=1280, height=720, fps=30)` |
| Une API RTM inventée qui n'existe pas | `AttributeError` | Faites-lui lire d'abord le fichier `RTM-Wiki/agent/` correspondant, ou grep dans le code source |

## 6. Flux de travail : laissez-le exécuter le code lui-même

`fast_record_scene` n'ouvre aucune fenêtre et effectue le rendu en quelques secondes, donc la boucle « écrire → exécuter → lire l'erreur → corriger » est très rapide :

1. Collez le bloc de la section 2 + votre demande (un agent capable de lire le dépôt doit d'abord lire `AGENTS.md`) ;
2. Laissez-le exécuter `python xxx.py` lui-même (Claude Code / Codex peuvent lancer des commandes) ;
3. En cas d'échec, recollez le traceback tel quel — il sait le lire, et les entrées de `gotchas.md` correspondront ;
4. Un chat web ne peut pas exécuter de code : c'est vous qui l'exécutez et recollez le traceback — même résultat.

---

Voir aussi : [Installation](01-Installation.md) · [Démarrage rapide](02-Démarrage-rapide.md) · [Méthodes d'enregistrement](03-Méthodes-d-enregistrement.md) · [Guide pour les utilisateurs de ManimCE](04-Guide-d-utilisation-de-ManimCE.md)
