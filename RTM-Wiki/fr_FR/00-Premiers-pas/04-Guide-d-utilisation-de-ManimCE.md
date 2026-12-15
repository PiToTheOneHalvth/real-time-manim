# Guide d'utilisation de ManimCE

Si vous avez déjà écrit des animations avec **ManimCE** (la ligne de commande `manim`), cette page associe chaque fonction à son équivalent dans real-time-manim. **RTM n'a pas de commande `manim`, pas de flags en ligne de commande, et ne lit pas `manim.cfg`.**

## Migration express (trois étapes)

1. Remplacez l'import `from manim import ...` par `from real_time_manim import ...` (RTM embarque un ManimCE 0.21.0 complet — les formes, les couleurs et les animations s'utilisent **exactement de la même façon**) ;
2. Ajoutez deux lignes au début de chaque `construct` : `win = MLWindow(1920, 1080)` et `win.scene = self`, plus `win.close()` à la fin ;
3. Remplacez le rendu en ligne de commande par `fast_record_scene(SceneName, out_path="xxx.mp4")`.

## Tableau de correspondance des fonctions

| ManimCE | RTM | Remarques |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | La ligne de commande n'existe pas du tout ; le rendu passe par des fonctions |
| `from manim import *` | `from real_time_manim import *` | Le même espace de noms (RTM embarque ManimCE) |
| `self.play(...)` | `win.play(...)` | Dans RTM, la lecture passe par la fenêtre ; `self.play` fonctionne aussi une fois la fenêtre liée, mais les méthodes de scène qui appellent `self.play` en interne (comme `move_camera`) nécessitent d'abord `self.play = win.play` |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` est importé depuis `real_time_manim.vulkan_bind` (également disponible via `from real_time_manim import *` au niveau supérieur) |
| `-ql / -qm / -qh / -qp / -qk` | aucun | RTM ne distingue pas les niveaux de qualité : la taille passe par `MLWindow(w, h)`, la fréquence d'images par `fps=` |
| `--fps 30` | `fast_record_scene(..., fps=30)` | entier 1–240, appliqué tel quel |
| `-o name` | `out_path="xxx.mp4"` | Passez directement un chemin de fichier se terminant par `.mp4` |
| `--format png` / `-s` (enregistrer la dernière image) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | Enregistrez n'importe quelle image en PNG en O(1) ; exportez un segment sous forme de répertoire de BMP |
| `--save_sections` / `next_section` | aucun (ne produit aucun fichier) | Découpez en plusieurs scènes et enregistrez chacune, ou découpez avec ffmpeg |
| `--renderer cairo/opengl` | aucun | RTM utilise toujours Vulkan ; pas de choix |
| `-a, --write_all` | appelez chacune vous-même | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | Compte seulement les images ; ne capture rien, n'écrit aucun fichier |
| `-t, --transparent` | aucun | La sortie n'est jamais transparente (fond noir) |
| `manim.cfg` | quasiment pas lu | Seules quelques clés comptent : `background_color` (la couleur de fond, modifiable — voir [Qualité et sortie](../01-Scènes-et-caméras/Configuration/01-Qualité-et-sortie.md)), `seed`, chemins tex |
| `Scene.render()` / file_writer | n'existe pas | RTM exécute lui-même `setup() → construct() → tear_down()` |
| `MathTex(...)` | même nom | Si typst est installé, la compilation passe par Typst — **aucun besoin de LaTeX** ; sans typst, retour à LaTeX |
| `Tex(...)` | même nom | Nécessite toujours LaTeX |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | L'aperçu interactif est remplacé par la fenêtre d'aperçu d'image |
| `self.add_sound(...)` | même nom | Fonctionne ; `gain` est en **dB**, pas un multiplicateur |
| magie Jupyter `%%manim` | aucun | Exécutez les scripts directement, sans magie |

Pour une référence rapide ligne par ligne de chaque flag, voir [Aide-mémoire de la CLI ManimCE](../01-Scènes-et-caméras/Configuration/04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM.md).

## Forme minimale d'une scène

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # crée une fenêtre RTM (par défaut 1920×1080@60 ; w, h, fps= pour choisir autre chose)
        win.scene = self   # lie la scène à la fenêtre (obligatoire)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # dessine le carré en 1.7 seconde
        win.play(sq.animate.scale(1.5), run_time=1.0)   # agrandit le carré
        win.play(Wait(0.5))   # attend 0.5 seconde
        win.close()   # ferme la fenêtre (obligatoire, sinon la vidéo n'est jamais écrite sur le disque)

fast_record_scene(MyScene, "my_scene.mp4")# exporte vers my_scene.mp4 dans le répertoire du projet
```

Notez les deux règles absolues : sans `win.scene = self`, `play` échoue immédiatement ; sans `win.close()`, l'encodage vidéo ne se termine jamais et le fichier peut être vide.

## Correspondance des erreurs

| Ce que vous avez fait | Ce que vous verrez | Correction |
| --- | --- | --- |
| `import manim` avant `import real_time_manim` | `RuntimeWarning` (les identités de classes proviennent du manim externe) | Importez toujours `real_time_manim` en premier |
| Passé un Mobject brut à `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Enveloppez-le dans `FadeIn`/`Create`/`Write`, ou faites d'abord `self.add(...)` |
| Oublié `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Liez-la dans `construct` |
| Oublié `win.close()` | Fichier de sortie vide/incomplet | Appelez `win.close()` à la fin |
| Mis un paramètre inconnu dans `play` | Avertissement affiché : `unsupported keyword(s) ... ignored` | Ne passez que `run_time`/`rate_func` ; donnez tout le reste aux constructeurs d'animation |
| Utilisé `next_section` pour découper en sections | Rien ne sort | Découpez en scènes ou coupez avec ffmpeg |
| Appelé `Scene.render()` | Personne ne l'appelle ; aucune sortie | Utilisez `fast_record_scene` / `record_scene` |
| `MathTex` signale `latex error converting to dvi` | Pas de LaTeX et la voie typst a échoué | Installez `real-time-manim[typst]`, ou vérifiez l'échappement de la formule (écrivez-la comme une chaîne brute) |

---

Voir aussi : [Démarrage rapide](02-Démarrage-rapide.md) · [Aide-mémoire de la CLI ManimCE](../01-Scènes-et-caméras/Configuration/04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM.md) · [Options d'enregistrement et de fenêtre RTM](../01-Scènes-et-caméras/Configuration/05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)
