# Guide d'utilisation de ManimGL

Si vous avez déjà écrit des animations avec **ManimGL** (la version interactive `manimgl` de 3b1b), cette page fait correspondre ses fonctions à leurs équivalents dans real-time-manim. RTM est un **moteur de rendu en temps réel** comme manimGL (manimGL utilise OpenGL ; RTM utilise Vulkan et est environ 1,9 à 2,8 fois plus rapide), mais le modèle d'interaction est complètement différent : RTM n'a **pas de ligne de commande `manimgl`, pas d'`embed` en cours d'animation et pas de rechargement du code à chaud** — l'interaction est remplacée par la « fenêtre d'aperçu d'image ».

## Table de correspondance des fonctions

| ManimGL | RTM | Remarques |
| --- | --- | --- |
| `manimgl scene.py` (ouvre une fenêtre et joue l'animation) | exécute directement le `construct` du script, ou `FramePreview(S).run()` | Dans RTM la fenêtre est créée par `MLWindow` à l'intérieur de `construct` |
| `manimgl scene.py -w` (écrit la vidéo) | `fast_record_scene(S, out_path="out.mp4")` | Rendu hors ligne rapide, image exacte |
| `manimgl scene.py -w -o` (ouverture automatique après écriture) | ouvrez vous-même le mp4 | Pas d'ouverture automatique |
| options de qualité `-l / -m / -h` | aucune | RTM n'a pas de paliers : par défaut 1920×1080@60 ; choisissez une autre taille ou fréquence avec `MLWindow(w, h, fps=)` ou `fast_record_scene(..., width=, height=, fps=)` |
| `self.embed()` (passer dans un REPL Python en cours d'animation) | aucune | Pour « s'arrêter sur une image », utilisez le défilement de `FramePreview` |
| boîte de saisie contextuelle de `self.wait()` | `p` (play) / `s` (enregistrer PNG) / `q` (quitter) de `FramePreview` | Pas de boîte de saisie dans la scène |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | Conservé ; mais ne prend effet que pendant la lecture en avant (risqué lors du défilement) |
| Rechargement du code à chaud (édition en direct) | aucun | Modifiez, puis relancez le script |
| magie IPython `%%manim -w` | aucune | Exécutez les scripts directement, sans magie |
| `config.renderer = "opengl"` | aucun | RTM est toujours en Vulkan ; pas de choix |
| `-s, --skip_animations` (sauter à la fin) | `FrameServer.save_frame(fs.duration, path)` | N'importe quelle image en O(1), y compris la dernière |
| panneau `gui` (widgets pyqt) | aucun | La seule barre de contrôle est celle de l'aperçu d'image (zone de texte / curseur) |
| `self.add_sound(...)` | même nom | Fonctionne ; `gain` est en **dB** |
| `from manimlib import *` | `from real_time_manim import *` | L'espace de noms de RTM est **ManimCE 0.21.0**, pas `manimlib` de manimGL — les noms de classes et d'animations sont pour la plupart identiques ; là où les détails diffèrent, CE l'emporte |

## Forme minimale d'une scène

Dans manimGL, `construct` appelle `self.play(...)` directement ; dans RTM il y a un objet fenêtre supplémentaire :

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM (par défaut 1920×1080@60 ; w, h, fps= pour choisir autre chose)
        win.scene = self   # lie la scène à la fenêtre (obligatoire)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # fait apparaître un cercle en fondu sur 1.7 seconde
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # déplace le cercle vers la droite
        win.play(Wait(0.5))   # attend 0,0.5 seconde
        win.close()   # ferme la fenêtre (obligatoire, sinon la vidéo n'est jamais écrite sur le disque)

fast_record_scene(MyScene, "my_scene.mp4")# exporte vers my_scene.mp4 dans le répertoire du projet
```

Comme dans manimGL, les animations sont des fonctions pures de `alpha` (le temps), donc n'importe quelle image peut être calculée instantanément — le point d'entrée a simplement changé, passant de « rechargement du code + `embed` » au défilement de l'[aperçu d'image](03-Méthodes-d-enregistrement.md).

## Correspondance des erreurs

| Ce que vous avez fait | Ce que vous verrez | Correction |
| --- | --- | --- |
| `import manimlib` ou `import manim` avant `import real_time_manim` | `RuntimeWarning` (les identités de classes proviennent de la copie externe) | Importez toujours `real_time_manim` en premier |
| Utilisé `self.embed()` / `interactive_embed` | L'attribut n'existe pas | Utilisez `FramePreview` pour trouver des images |
| Oublié `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Liez-la à l'intérieur de `construct` |
| Oublié `win.close()` | Fichier de sortie vide/incomplet | Appelez `win.close()` à la fin |
| Passé un Mobject nu à `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Enveloppez-le dans `FadeIn`/`Create`, ou faites d'abord `self.add(...)` |
| Utilisé des classes réservées à `manimlib` de manimGL | Non importable, ou comportement différent | Écrivez les noms de classes de ManimCE 0.21.0 (c'est ce qu'est l'espace de noms de RTM) |

---

Voir aussi : [Démarrage rapide](02-Démarrage-rapide.md) · [Méthodes d'enregistrement](03-Méthodes-d-enregistrement.md) · [Guide d'utilisation de ManimCE](04-Guide-d-utilisation-de-ManimCE.md)
