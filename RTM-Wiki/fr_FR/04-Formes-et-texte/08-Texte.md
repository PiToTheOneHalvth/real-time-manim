# Texte

Les trois classes de texte `Text` / `MarkupText` / `Paragraph`, plus `register_font` (enregistrer temporairement un fichier de police). Un exemple pour chacune des quatre.

> **`remove_invisible_chars` n'est pas disponible** : la version actuelle n'exporte pas cette fonction depuis `real_time_manim` (`from real_time_manim import remove_invisible_chars` lève d'emblée une `ImportError`) ; si vous devez supprimer des caractères invisibles, filtrez vous-même par glyphe.

## Paramètres

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text` | `str` | requis | le contenu du texte ; `\n` pour un saut de ligne |
| `font` | `str` | `""` (police par défaut) | nom de la famille de polices ; l'exemple utilise `"Arial"` |
| `font_size` | `float` | `48` | taille de police ; l'exemple utilise 40 / 34 |
| `weight` | `str` | `"NORMAL"` | graisse de la police ; l'exemple utilise `"BOLD"` |
| `slant` | `str` | `"NORMAL"` | inclinaison (italique) ; l'exemple utilise `"ITALIC"` |
| `color` | `ManimColor \| None` | `None` | couleur globale ; l'exemple utilise `TEAL` |
| `line_spacing` | `float` | `-1` (automatique) | interligne ; l'exemple utilise `1.2` |
| `t2c` | `dict \| None` | `None` | sous-chaîne → couleur (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | sous-chaîne → police / graisse / inclinaison |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | remplissage et contour |

#### Exemple : police / taille de police / graisse / inclinaison / interligne / couleur par sous-chaîne

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   #write the title
        cap_line = Text("", font_size=24, color=GREY_B).to_edge(DOWN)   #bottom caption (changes per step)
        self.add(cap_line)
        t1 = Text("Hello RTM").move_to([0, 1.5, 0])   #param "text"
        cap_line.become(Text('Text("Hello RTM")', font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t1), run_time=1.2)

        # —— défaut : une seule ligne de texte ——

        # —— police / taille de police / graisse / inclinaison ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.45, 0])   #param "font / font_size / weight / slant"
        cap_line.become(Text('font="Arial"  weight=BOLD  slant=ITALIC',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t2), run_time=1.3)

        # —— color / line_spacing : couleur globale et interligne de deux lignes ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -0.75, 0])   #param "color / line_spacing"
        cap_line.become(Text("color=TEAL,  line_spacing=1.2", font_size=24,
                             color=GREY_B).to_edge(DOWN))
        win.play(Write(t3), run_time=1.3)

        # —— t2c : colorer individuellement une sous-chaîne donnée ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -1.95, 0])   #param "t2c"
        cap_line.become(Text('t2c={"red": RED, "green": GREEN, "blue": BLUE}',
                             font_size=24, color=GREY_B).to_edge(DOWN))
        win.play(Write(t4), run_time=1.3)
        win.play(Wait(1.6))   #hold to view the result
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 2 : MarkupText —— texte balisé Pango ==========================
```

Ce que fait ce code : chacune des quatre lignes de texte illustre un groupe de paramètres.

- La première ligne est le texte par défaut.
- La deuxième fixe à la fois `font="Arial"`, `font_size=40`, `weight="BOLD"` et `slant="ITALIC"`.
- La troisième est un texte sur deux lignes, avec `color=TEAL` et `line_spacing=1.2` pour montrer l'interligne.
- La quatrième utilise `t2c` pour colorer respectivement en rouge, vert et bleu les mots `red`/`green`/`blue`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> Remarque : les clés de `t2c`/`t2f`/`t2w`/`t2s` sont des **sous-chaînes** et sont mises en correspondance dans l'ordre d'apparition ; `line_spacing=-1` signifie « automatique », donc seul un nombre positif explicite est traité comme un multiplicateur.

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text` | `str` | requis | texte balisé Pango ; l'exemple n'utilise que `<b>` / `<i>` |
| `font_size` | `float` | `48` | taille de police ; l'exemple utilise 36 / 32 / 30 |
| `color` | `ManimColor \| None` | `None` | couleur globale ; l'exemple utilise `TEAL` |
| `line_spacing` | `float` | `-1` | interligne ; l'exemple utilise `1.4` |
| `font` / `weight` / `slant` | `str` | défaut / `NORMAL` | identiques à `Text` |
| `justify` | `bool` | `False` | justification Pango sur les deux marges (multi-lignes) |
| `gradient` | `Iterable[color] \| None` | `None` | dégradé de couleur sur toute la chaîne |
| `height` / `width` | `int \| None` | `None` | encadrer le texte dans la taille donnée (`should_center` contrôle le centrage) |
| `tab_width` | `int` | `4` | espaces par `\t` |
| `warn_missing_font` | `bool` | `True` | avertir lorsque `font` n'est pas chargeable |

#### Exemple : `<b>`/`<i>` / couleur globale / interligne

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— syntaxe de balisage : <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # le paramètre "text" (balisage Pango)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=1.5)

        # —— color / font_size : la couleur globale et la taille de police (les couleurs du balisage l'emportent) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # les paramètres "color / font_size"
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=1.5)

        # —— line_spacing / justify : plusieurs lignes et alignement ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # le paramètre "line_spacing"
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=1.5)
        win.play(Wait(1.6))   # pause pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 3 : Paragraph —— plusieurs blocs de texte, alignés ligne par ligne ===
```

Ce que fait ce code : la première ligne utilise les balises `<b>` et `<i>` pour le gras et l'italique ; la deuxième colore toute la chaîne en `TEAL` ; la troisième est un texte sur deux lignes que `line_spacing=1.4` écarte.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> Remarque : RTM analyse le balisage via le chemin Pango→SVG, et **les attributs tels que `<span foreground=…>` échouent à l'analyse** (`ElementTree.ParseError: no element found`, ce qui explique que l'exemple n'utilise que `<b>`/`<i>`) ; pour colorer un élément isolément, donnez une `color` à toute la chaîne, ou utilisez `t2c` sur `Text`.

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `*text` | `str...` | requis | chaque argument positionnel est un bloc ; l'exemple utilise 3 blocs / 2 blocs |
| `line_spacing` | `float` | `-1` | espacement entre blocs ; l'exemple utilise `0.6` |
| `alignment` | `str \| None` | `None` | alignement du bloc entier (`left`/`center`/`right`) ; l'exemple utilise `"left"` / `"center"` |
| `**kwargs` | `Any` | — | transmis au texte (`font_size` / `color` / `font`) ; l'exemple utilise `color=ORANGE, font="Arial"` |

#### Exemple : trois blocs alignés à gauche / espacement entre blocs 0.6 / couleur et police transmises

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— chaque argument positionnel est un bloc ; alignment contrôle le bloc entier ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32,
                       line_spacing=1.0).move_to([-0.6, 0.9, 0])   # les paramètres "*text / alignment"
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=1.5)

        # —— line_spacing : espacement entre les blocs ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # le paramètre "line_spacing"
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=1.5)

        # —— **kwargs transmis : couleur / police ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # les paramètres "**kwargs (color / font)"
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=1.5)
        win.play(Wait(1.6))   # pause pour voir le résultat
        win.close()   # fermer la fenêtre RTM


# ===== Exemple 4 : register_font —— enregistrer temporairement un fichier de police ========
```

Ce que fait ce code : en haut à gauche se trouvent trois blocs de texte avec `alignment="left"` ; les deux du dessous resserrent `line_spacing` à 0.6 et passent en alignement centré ; le deuxième bloc de droite transmet `color=ORANGE` et `font="Arial"` à tout le bloc via `**kwargs`.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> Remarque : `alignment` aligne le **bloc entier**, et non chaque bloc indépendamment ; l'espacement entre les blocs se contrôle avec `line_spacing`, pas avec `\n` (`\n` devient un saut de ligne à l'intérieur du même bloc).

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | requis | chemin du fichier de police ; l'exemple utilise `C:\Windows\Fonts\arial.ttf` |

**Gestionnaire de contexte** : enregistrer dans un bloc `with register_font(path):` signifie qu'un `Text` construit à l'intérieur du bloc peut utiliser la police par son nom de famille.

#### Exemple : enregistrement dans un bloc `with` + réutilisation hors du bloc + repli sans enregistrement

```python
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène manim nommée « self » à la fenêtre RTM nommée « win »
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # titre de la page
        win.play(Write(title), run_time=0.9)   # écrire le titre

        # —— utilisation : enregistrer un fichier de police dans un bloc with ; un Text construit dans le bloc peut utiliser ce nom de famille ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # le paramètre "font_file" : chemin du fichier de police
        with register_font(font_file):   # le paramètre "font_file"
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=1.5)

        # —— même nom de famille hors du bloc : déjà dans le cache de polices, la mise en page fonctionne donc encore ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=1.5)

        # —— cas de contrôle sans enregistrement : une famille absente du système avertit et se rabat sur la police par défaut ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=1.5)
        win.play(Wait(1.6))   # pause pour voir le résultat
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : à l'intérieur de `with register_font(r"C:\Windows\Fonts\arial.ttf"):` une ligne est mise en page avec `font="Arial"` ; après la sortie du bloc `with`, le même nom de famille se met encore en page (le cache de polices le connaît déjà) ; la dernière ligne omet `font` et utilise la police par défaut comme témoin—ce qui montre que ce qui est enregistré est la correspondance entre nom de famille et fichier.

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> Remarque : l'enregistrement prend effet par le **nom de famille contenu dans le fichier de police** (et non par le nom du fichier) ; le bloc `with` ne conditionne que le moment de l'enregistrement, pas l'utilisation ultérieure (le résultat est mis en cache au sein du même processus), si bien qu'un autre processus doit enregistrer à nouveau. L'exemple utilise le chemin de police Windows `C:\Windows\Fonts\arial.ttf` ; sous macOS utilisez par exemple `/System/Library/Fonts/Supplemental/Arial.ttf` et sous Linux pointez vers votre fichier Arial ou Liberation Sans installé (par exemple `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf`).

---

Voir aussi : [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [Conteneurs et groupement](06-Conteneurs-VGroup-et-regroupement.md)