# Indicate et Flash (Indicate, Flash, Blink)

Trois animations qui attirent brièvement l’œil du spectateur sur un objet : une mise en avant par mise à l’échelle et teinte (`Indicate`), une étincelle rayonnante (`Flash`) et un clignotement allumé/éteint (`Blink`).

## Paramètres

### `Indicate`

```python
Indicate(mobject, scale_factor=1.2, color=PURE_YELLOW, rate_func=there_and_back, **kwargs)
```

**Agrandit brièvement l’objet, le teinte d’une couleur de mise en avant, puis le ramène à la normale** (`rate_func=there_and_back` garantit le mouvement « va puis revient ») ; c’est l’animation « attirez l’attention ici » la plus couramment utilisée. **Hérite de** `Indicate(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l’objet mis en avant |
| `scale_factor` | `float` | `1.2` | le facteur d’échelle pendant la mise en avant |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | la couleur pendant la mise en avant (restaurée à la couleur d’origine une fois terminé). La version propre à RTM utilise par défaut le **`YELLOW`** de manim (`#F7D96F`, crème plutôt que jaune pur) — les deux versions ont des couleurs par défaut différentes ; passez une valeur explicitement pour les faire correspondre |
| `rate_func` | `RateFunction` | `there_and_back` | la courbe de progression aller-retour |
| `run_time` | `float` | `1.0` (fixe) | le `kwargs.pop('run_time')` du constructeur **est purement et simplement ignoré** : `Indicate(sq, run_time=3)` n’a aucun effet et vaut toujours `1.0` ; pour changer la durée, vous ne pouvez la passer qu’**au niveau du play** (`win.play(Indicate(...), run_time=1.4)` la surcharge via setattrs) |
| `**kwargs` | … | — | paramètres communs d’`Animation` (`reverse_rate_function`, `name`, …). L’`Indicate` propre à RTM **n’est pas une sous-classe de `Transform`**, donc passer quelque chose comme `path_arc` n’a aucun effet (c’est avalé par `**kwargs`) |

> **Retourne** : une instance d’`Indicate`.

En une ligne :

```python
win.play(Indicate(Tex("Indicate").scale(3)))
```

### `Flash`

```python
Flash(point, line_length=0.2, num_lines=12, flash_radius=0.1, line_stroke_width=3,
      color=PURE_YELLOW, time_width=1, run_time=1.0, **kwargs)
```

**Fait rayonner un anneau de courtes lignes clignotantes** vers l’extérieur depuis un point (chaque ligne est un `ShowPassingFlash`, combinés par un `AnimationGroup`) ; `point` peut être un point de coordonnées ou un mobject (son centre est alors pris automatiquement). **Hérite de** `Flash(AnimationGroup)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `point` | `Point3DLike \| Mobject` | — (requis) | le centre du flash |
| `line_length` | `float` | `0.2` | la longueur de chaque ligne |
| `num_lines` | `int` | `12` | le nombre de lignes |
| `flash_radius` | `float` | `0.1` | la distance du centre au début des lignes |
| `line_stroke_width` | `int` | `3` | la largeur de ligne |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | la couleur des lignes |
| `time_width` | `float` | `1` | la largeur du faisceau transmise à `ShowPassingFlash` |
| `run_time` | `float` | `1.0` | la durée |
| `**kwargs` | … | — | stockés comme `animation_config` et transmis au `ShowPassingFlash` de chaque ligne (par ex. `rate_func=rush_from`) |

> **Retourne** : une instance de `Flash`.

En une ligne :

```python
win.play(Flash(Dot(color=PURE_YELLOW).shift(DOWN), num_lines=30, color=RED))
```

### `Blink`

```python
Blink(mobject, time_on=0.5, time_off=0.5, blinks=1, hide_at_end=False, **kwargs)
```

Fait **clignoter** l’objet : affiché de façon répétée pendant `time_on` secondes / masqué pendant `time_off` secondes, `blinks` fois ; souvent combiné avec `TypeWithCursor` pour un curseur clignotant (voir [01b-Saisie-avec-un-curseur-TypeWithCursor-UntypeWithCursor](../Texte-et-nombres/01b-Saisie-avec-un-curseur-TypeWithCursor-UntypeWithCursor.md)). **Hérite de** `Blink(Succession)` ← `AnimationGroup` ← `Animation`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l’objet qui clignote |
| `time_on` | `float` | `0.5` | la durée de visibilité à chaque fois |
| `time_off` | `float` | `0.5` | la durée de masquage à chaque fois |
| `blinks` | `int` | `1` | le nombre de clignotements |
| `hide_at_end` | `bool` | `False` | si `True`, il reste masqué à la fin |
| `run_time` | `float` | calculé à partir de `time_on`/`time_off`/`blinks` | `kwargs.pop('run_time')` **est purement et simplement ignoré** : la durée réelle vaut toujours `blinks × (time_on + time_off)` (`hide_at_end=False` ajoute un `time_on` de plus) ; passer `run_time=` dans le constructeur n’a aucun effet |
| `**kwargs` | … | — | transmis à la `Succession` interne (sauf `run_time`, voir la ligne ci-dessus) |

> **Retourne** : une instance de `Blink`.

En une ligne :

```python
win.play(Blink(Text("Blinking").scale(1.5), blinks=3))
```

#### Exemple : Indicate / Flash / Blink démontrés point par point

Le clip de la page démontre Indicate → Flash → Blink dans cet ordre, un segment chacun, avec chaque paramètre étiqueté à l’écran.

```python
from real_time_manim import (
    BLUE,
    DARK_GRAY,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    Dot,
    Flash,
    Scene,
    Square,
    Text,
    VGroup,
    rush_from,
    there_and_back,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    Indicate,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ à la fin du fichier


class Page_01_Indicate_and_Flash(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # paramètre win.scene

        title = Text("Indicate / Flash / Blink",
                     font_size=38, color=GREEN).to_edge(UP)   # le titre n’utilise que de l’ASCII : le repli de police reste fiable dans les deux moteurs
        win.play(Write(title), run_time=1.5)

        # —— étape 1 : Indicate(mobject, scale_factor, color, rate_func, **kwargs) ——
        s1a = Text("Indicate(sq, scale_factor=1.6,", font_size=32, color=GREY_B)
        s1b = Text("          color=RED, rate_func=there_and_back)", font_size=32, color=GREY_B)
        sig1 = VGroup(s1a, s1b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        sq = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.5).next_to(sig1, DOWN, buff=0.7)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            Indicate(
                sq,                                      # paramètre mobject ✓
                scale_factor=1.6,                        # paramètre scale_factor=1.6 ✓ (défaut 1.2)
                color=RED,                               # paramètre color=RED ✓ (défaut PURE_YELLOW)
                rate_func=there_and_back,                # paramètre rate_func ✓ (explicite : va puis revient)
            ),
            run_time=2.3,                                # paramètre **kwargs(run_time) : surchargé au niveau du play ✓
        )
        win.play(FadeOut(sig1), FadeOut(sq), run_time=1.0)

        # —— étape 2 : Flash(point, line_length, num_lines, flash_radius,
        #                   line_stroke_width, color, time_width, run_time, **kwargs) ——
        s2a = Text("Flash(dot, line_length=0.3, num_lines=30,", font_size=30, color=GREY_B)
        s2b = Text("        flash_radius=0.18, line_stroke_width=5,", font_size=30, color=GREY_B)
        s2c = Text("        color=RED, time_width=1.5, rate_func=rush_from)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        dot = Dot(radius=0.12, color=DARK_GRAY).next_to(sig2, DOWN, buff=1.0)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        win.play(
            Flash(
                dot,                                     # paramètre point (passage d’un mobject → son centre) ✓
                line_length=0.3,                         # paramètre line_length=0.3 ✓ (défaut 0.2)
                num_lines=30,                            # paramètre num_lines=30 ✓ (défaut 12)
                flash_radius=0.18,                       # paramètre flash_radius=0.18 ✓ (défaut 0.1)
                line_stroke_width=5,                     # paramètre line_stroke_width=5 ✓ (défaut 3)
                color=RED,                               # paramètre color=RED ✓ (défaut PURE_YELLOW)
                time_width=1.5,                          # paramètre time_width=1.5 ✓ (défaut 1)
                run_time=2.0,                            # paramètre run_time=1.2 ✓ (défaut 1.0)
                rate_func=rush_from,                     # paramètre **kwargs → transmis au ShowPassingFlash de chaque ligne ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig2), FadeOut(dot), run_time=1.0)

        # —— étape 3 : Blink(mobject, time_on, time_off, blinks, hide_at_end, **kwargs) ——
        s3a = Text("Blink(txt, time_on=0.35, time_off=0.25,", font_size=32, color=GREY_B)
        s3b = Text("        blinks=3, hide_at_end=True)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        txt = Text("Blinking", font_size=48, color=GREEN).next_to(sig3, DOWN, buff=0.9)
        win.play(FadeIn(sig3, shift=DOWN), run_time=1.0)
        self.add(txt)                                  # Blink n’introduit pas l’objet : ajoutez-le d’abord à la scène, sinon il ne peut pas clignoter
        win.play(
            Blink(
                txt,                                     # paramètre mobject ✓
                time_on=0.35,                            # paramètre time_on=0.35 ✓ (défaut 0.5)
                time_off=0.25,                           # paramètre time_off=0.25 ✓ (défaut 0.5)
                blinks=3,                                # paramètre blinks=3 ✓ (défaut 1)
                hide_at_end=True,                        # paramètre hide_at_end=True ✓ (défaut False : reste masqué à la fin)
            ),
        )
        win.play(FadeOut(sig3), run_time=1.0)

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Indicate_and_Flash,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Indicate-and-Flash.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : il ouvre une fenêtre RTM, y lie la scène, écrit d’abord le titre, puis démontre trois segments.

- Segment 1 : une légende de paramètres et un carré bleu apparaissent en fondu, puis `Indicate` agrandit le carré de 1,6×, le teinte en rouge et le ramène à la normale.
- Segment 2 : un point gris foncé, depuis le centre duquel `Flash` fait rayonner 30 lignes courtes (`rate_func=rush_from` fait jaillir les rayons vers l’extérieur).
- Segment 3 : le texte vert « Blinking » est d’abord ajouté à la scène avec `self.add`, puis clignote 3 fois avec `time_on=0.35` / `time_off=0.25` ; `hide_at_end=True` le maintient masqué une fois terminé.

Chaque segment fait disparaître en fondu sa légende et son objet lorsqu’il se termine ; à la fin, le titre est retiré et la fenêtre fermée.

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/01-Indicate-and-Flash.mp4" controls width="560"></video>

> Remarque :
>
> - `Blink` **ne fait pas entrer l’objet dans la scène** — oubliez d’abord le `self.add(txt)` et vous obtenez un écran noir sans rien qui clignote (l’exemple est sauvé précisément par cette ligne).
> - N’oubliez pas de laisser une courbe **aller-retour** comme `there_and_back` sur le `rate_func` d’`Indicate` : la moitié « retour » fait partie de son rôle ; passez à une courbe à sens unique et l’objet s’arrête dans l’état agrandi et teinté.
> - Les `**kwargs` de `Flash` sont transmis directement au `ShowPassingFlash` de chaque ligne ; pour modifier le rythme des rayons, placez `rate_func` à l’intérieur de `Flash(...)`.
> - `Blink` a pour valeur par défaut `hide_at_end=False`, donc l’objet est toujours là après le clignotement ; passez `True` pour « disparaître une fois terminé ».

Voir aussi : [Circumscribe et Focus](02-Circumscribe-et-Focus-Circumscribe-FocusOn-Wiggle.md), [Balayages et ondes](01b-Balayages-et-ondes-ShowPassingFlash-ApplyWave.md), [La famille Grow](../Croissance/01-Grow-la-famille-Grow-depuis-un-point-un-centre-un-bord.md)