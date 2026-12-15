# Blocs de code

`Code` restitue un morceau de source dans un bloc de code **avec coloration syntaxique** (basé sur Pygments, 50 jeux de couleurs), pour afficher du code à l’écran. Un exemple pour chacune des deux fonctions.

> **Deux façons de le construire** : `code_string=` prend directement la chaîne source (chaque exemple l’utilise), tandis que `code_file=` prend un chemin de fichier (et lit le fichier) ; choisissez l’une des deux. Si `language` est omis, il est déduit de l’extension du fichier, donc avec la construction par chaîne, il vaut mieux l’écrire explicitement.

## Paramètres

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | lit un fichier comme source ; une alternative à `code_string` |
| `code_string` | `str \| None` | `None` | donne directement la chaîne source (l’exemple l’utilise ; `\n` pour un saut de ligne, `\t` pour une indentation) |
| `language` | `str \| None` | `None` | le nom du langage pour la coloration syntaxique (`"python"`, `"javascript"`…) ; s’il est omis, il est déduit de l’extension du fichier |
| `formatter_style` | `str \| Style` | `"vim"` | le jeu de couleurs ; l’exemple utilise `"vim"` / `"monokai"` ; voir `Code.get_styles_list()` pour les options |
| `tab_width` | `int` | `4` | largeur de tabulation (sur combien de caractères s’étend un `\t`) ; l’exemple utilise `8` |
| `add_line_numbers` | `bool` | `True` | indique s’il faut afficher les numéros de ligne |
| `line_numbers_from` | `int` | `1` | le numéro de la première ligne ; l’exemple commence à `10` |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | le style d’arrière-plan : `rectangle` est un bloc de couleur uni, `window` ressemble à une fenêtre avec une barre de titre |
| `background_config` | `dict \| None` | `None` | style transmis au rectangle d’arrière-plan (par ex. `{"stroke_color": TEAL, "fill_opacity": 0.3}`) |
| `paragraph_config` | `dict \| None` | `None` | configuration transmise au `Paragraph` interne (par ex. la police) |

Renvoie un `Code` (un `VGroup` : l’arrière-plan et chaque ligne de texte), que vous pouvez `scale`/`move_to` dans son ensemble, ou dont vous pouvez récupérer les sous-objets par ligne pour les colorer individuellement.

#### Exemple : langage / numéros de ligne / tabulations / style d’arrière-plan / jeu de couleurs / les deux configs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— code_string + language : tab_width=4 par défaut, numéros de ligne affichés, arrière-plan rectangle ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # les paramètres "code_string / language"
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=1.5)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # le paramètre "tab_width"
                  add_line_numbers=True, line_numbers_from=10)   # les paramètres "add_line_numbers / line_numbers_from"
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        cap2 = Text("tab_width=8, numbering from 10", font_size=18, color=GREY_B).next_to(c2, UP, buff=0.3)
        win.play(Write(c2), FadeIn(cap2), run_time=1.3)
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style : un arrière-plan de style fenêtre et un jeu de couleurs ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # le paramètre "background"
                  formatter_style="monokai")   # le paramètre "formatter_style"
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        cap3 = Text('background="window"', font_size=18, color=GREY_B).next_to(c3, DOWN, buff=0.3)
        win.play(Write(c3), FadeIn(cap3), run_time=1.3)

        # —— background_config / paragraph_config : transmission des styles ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # le paramètre "background_config"
                  paragraph_config={"font": "monospace"})   # le paramètre "paragraph_config"
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=1.2)
        win.play(Wait(1.6))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : Code.get_styles_list —— les jeux de couleurs disponibles =====
```

Ce que fait ce code : chacun des quatre blocs de code illustre un groupe de paramètres.

- Le premier est le plus simple `language="python"` (tabulations de largeur 4 par défaut, numéros de ligne affichés, arrière-plan rectangle).
- Celui en bas à gauche définit `tab_width` à 8 et commence les numéros de ligne à 10.
- Celui en bas à droite associe `background="window"` à `formatter_style="monokai"`, montrant clairement la base de style fenêtre et le jeu de couleurs sombre.
- Le dernier bloc transmet à la fois `background_config` (contour bleu-vert, remplissage à 0.3) et `paragraph_config` (police monospace).

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> Remarque : indentez les lignes dans `code_string` soit avec des espaces, soit avec `\t` — les mélanger donne l’impression que `tab_width` « ne fonctionne pas » ; `background="window"` ajoute une barre de titre et prend plus de hauteur que `rectangle`, donc laissez un peu de place supplémentaire lors de la mise en page.

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| (aucun paramètre) | — | — | renvoie le nom de chaque jeu de couleurs disponible (actuellement 50, comme `vim`, `monokai`, `friendly`…) |

C’est une **méthode de classe** : appelez-la directement avec `Code.get_styles_list()` ; elle renvoie une liste de chaînes, indiquant ce que `formatter_style` accepte.

#### Exemple : lister les 6 premiers + le même code dans trois jeux de couleurs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée "self" à la fenêtre RTM nommée "win"
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        styles = Code.get_styles_list()   # la méthode "get_styles_list()" : renvoie le nom de chaque jeu de couleurs disponible
        # —— les six premiers noms apparaissent à l’écran un par un (ce qui montre aussi qu’il y en a bien plus que les quelques habituels) ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=1.3)

        # —— le même bloc de code dans trois styles, pour voir la différence d’un coup d’œil ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # le paramètre "formatter_style"
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=1.2)
        win.play(Wait(1.6))   # attendre pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : à gauche, les 6 premiers noms issus de `get_styles_list()` sont disposés en colonne, avec le total (actuellement 50) en dessous ; à droite, le même morceau de Python est rendu avec trois valeurs de `formatter_style`, `vim`, `monokai` et `friendly`, de sorte que la différence de jeu de couleurs soit évidente au premier coup d’œil.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> Remarque : la liste renvoyée par `get_styles_list()` change avec la version de Pygments ; exécutez donc la méthode une fois pour confirmer qu’un nom existe avant de le coder en dur ; l’exemple n’affiche que les 6 premiers pour éviter de remplir tout l’écran.

---

Voir aussi : [Text](08-Texte.md) · [LaTeX](09-LaTeX.md) · [Tableaux](14-Tableaux.md)