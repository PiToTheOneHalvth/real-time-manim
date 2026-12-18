# Circumscribe et Focus (Circumscribe, FocusOn, Wiggle)

Trois animations d'attention : un cadre temporaire dessiné autour d'un objet, une lueur qui rétrécit vers un point focal, et une rapide « secousse » d'un objet.

## Paramètres

### `Circumscribe`

```python
Circumscribe(mobject, shape=Rectangle, fade_in=False, fade_out=False, time_width=0.3,
             buff=SMALL_BUFF, color=PURE_YELLOW, run_time=1, stroke_width=DEFAULT_STROKE_WIDTH, **kwargs)
```

**Dessine un cadre temporaire autour de l'objet, puis l'efface** ; **notez que `shape` attend une classe, pas une instance**.

Les deux versions valident `shape` différemment :

- La **version CE** n'accepte que `Rectangle` / `Circle` et lève `ValueError("shape should be either Rectangle or Circle.")` pour toute autre valeur.
- **La version propre à RTM ne lève pas d'exception** : `shape is Rectangle` passe par `SurroundingRectangle`, et **tout le reste est traité comme un `Circle`** (passer un `Dot` ou équivalent dessine silencieusement un cercle).

**Hérite de** `Circumscribe(Succession)` ← `AnimationGroup` ← `Animation` (la chaîne propre à RTM est isomorphe à celle de CE).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet entouré |
| `shape` | `type[Rectangle] \| type[Circle]` | `Rectangle` | la **classe** de forme du cadre (`Rectangle` ou `Circle`) |
| `fade_in` | `bool` | `False` | le cadre apparaît en fondu (et le sens du dessin est inversé) |
| `fade_out` | `bool` | `False` | le cadre disparaît en fondu |
| `time_width` | `float` | `0.3` (défaut sentinelle) | désormais raccordé (2026-10-16, test `tests/test_gap_indication_fade.py`) : lorsqu'il est passé **explicitement** (y compris un `0.3` explicite), la branche sans fondu bascule vers la sémantique de faisceau de `ShowPassingFlash` (seule une courte portion de largeur `time_width` est éclairée à chaque image) ; **lorsqu'il n'est pas passé, il conserve l'ancien dessin progressif par `Create`** (les rendus existants sont inchangés image par image ; le défaut est identifié par un objet sentinelle et `signature` affiche toujours `0.3`) ; la branche `fade_in`/`fade_out=True` **ignore** ce paramètre (les deux exemples de cette page empruntent la branche avec fondu) |
| `buff` | `float` | `SMALL_BUFF` | l'espace entre le cadre et l'objet |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | la couleur du cadre. La version propre à RTM met `None` comme défaut et se rabat en interne sur le **`YELLOW`** de manim (dans les tons crème) |
| `run_time` | `float` | `1` | la durée totale (en mode fondu, elle est répartie également entre les deux moitiés) |
| `stroke_width` | `float` | `DEFAULT_STROKE_WIDTH (=4)` | l'épaisseur du trait du cadre |
| `**kwargs` | … | — | transmis à la `Succession` interne et à ses sous-animations |

> **Renvoie** : une instance de `Circumscribe`.

En une ligne :

```python
lbl = Tex("Circumscribe").scale(2)
win.play(Circumscribe(lbl, Circle, fade_out=True))
```

### `FocusOn`

```python
FocusOn(focus_point, opacity=0.2, color=GREY, run_time=2, **kwargs)
```

Un effet de « focus » où **une grande lueur rétrécit jusqu'au point cible** et laisse un petit point lumineux (en interne, il construit d'abord un grand `Dot` de rayon = rayon de l'écran, puis le transforme en un petit point attaché à la cible) ; il est retiré automatiquement lorsqu'il termine (`remover=True`). **Hérite de** `FocusOn(Transform)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `focus_point` | `Point3DLike \| Mobject` | — (requis) | le point focal ; lorsqu'un mobject est fourni, son centre est utilisé |
| `opacity` | `float` | `0.2` | l'opacité de la lueur après la mise au point |
| `color` | `ParsableManimColor` | `GREY` | la couleur de la lueur |
| `run_time` | `float` | `2` | la durée |
| `**kwargs` | … | — | paramètres communs de `Transform`/`Animation` |

> **Renvoie** : une instance de `FocusOn`.

En une ligne :

```python
win.play(FocusOn(Dot(color=PURE_YELLOW).shift(DOWN)))
```

### `Wiggle`

```python
Wiggle(mobject, scale_value=1.1, rotation_angle=0.01 * TAU, n_wiggles=6,
       scale_about_point=None, rotate_about_point=None, run_time=2, **kwargs)
```

L'objet **se met légèrement à l'échelle et oscille de gauche à droite `n_wiggles` fois** sur place, puis revient à la normale (en utilisant la `wiggle` rate function), comme si on lui « donnait une secousse » ; la différence avec `ApplyWave` est que `Wiggle` fait osciller l'objet entier tandis que `ApplyWave` propage une onde à travers son intérieur. **Hérite de** `Wiggle(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (requis) | l'objet secoué |
| `scale_value` | `float` | `1.1` | le facteur d'agrandissement temporaire |
| `rotation_angle` | `float` | `0.01*TAU (=3.6°)` | l'angle d'une oscillation |
| `n_wiggles` | `int` | `6` | le nombre d'oscillations |
| `scale_about_point` | `Point3DLike \| None` | `None` | le centre de mise à l'échelle ; `None` utilise le centre de l'objet |
| `rotate_about_point` | `Point3DLike \| None` | `None` | le centre de rotation ; `None` utilise le centre de l'objet |
| `run_time` | `float` | `2` | la durée |
| `**kwargs` | … | — | paramètres communs de `Animation` |

> **Renvoie** : une instance de `Wiggle`.

En une ligne :

```python
win.play(Wiggle(Tex("Wiggle").scale(3)))
```

#### Exemple : les deux cadres Circumscribe / FocusOn / Wiggle démontrés point par point

Le clip de la page montre Circumscribe (rectangle) → Circumscribe (cercle) → FocusOn → Wiggle dans cet ordre, un segment chacun, avec chaque paramètre étiqueté à l'écran.

```python
from real_time_manim import (
    GREEN,
    GREY_B,
    PURE_YELLOW,
    PURPLE,
    SMALL_BUFF,
    TEAL,
    TAU,
    DOWN,
    UP,
    Circle,
    Dot,
    FocusOn,
    Rectangle,
    Scene,
    Text,
    VGroup,
    Wiggle,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Circumscribe,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ à la fin du fichier


class Page_02_Circumscribe_and_Focus(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # paramètre win.scene

        title = Text("Circumscribe / FocusOn / Wiggle",
                     font_size=36, color=GREEN).to_edge(UP)   #le titre n'utilise que de l'ASCII : le repli de police reste fiable dans les deux moteurs
        win.play(Write(title), run_time=1.5)

        lbl = Text("Circumscribe", font_size=46, color=GREEN).shift(DOWN * 1.6)

        # —— étape 1 : Circumscribe(shape=Rectangle, fade_out=True) ——
        s1a = Text("Circumscribe(lbl, shape=Rectangle, fade_in=False,", font_size=28, color=GREY_B)
        s1b = Text("    fade_out=True, time_width=0.3, buff=SMALL_BUFF,", font_size=28, color=GREY_B)
        s1c = Text("    color=PURE_YELLOW, run_time=2.5, stroke_width=6)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig1), run_time=1.0)
        cs1 = Circumscribe(
            lbl,                                     # paramètre mobject ✓
            shape=Rectangle,                         # paramètre shape=Rectangle (une classe, pas une instance) ✓
            fade_in=False,                           # paramètre fade_in=False ✓
            fade_out=True,                           # paramètre fade_out=True ✓ (défaut False : le cadre disparaît en fondu)
            time_width=0.3,                          # paramètre time_width=0.3 (ici fade_out=True : la branche avec fondu ignore ce paramètre)
            buff=SMALL_BUFF,                         # paramètre buff=SMALL_BUFF ✓
            color=PURE_YELLOW,                       # paramètre color=PURE_YELLOW ✓
            run_time=2.5,                            # paramètre run_time=1.6 ✓ (le mode fondu le répartit également entre les deux moitiés)
            stroke_width=6,                          # paramètre stroke_width=6 ✓ (défaut 4)
        )
        # ajoute le libellé lbl à la scène à la main (le .mobject de Circumscribe vaut None et ne porte aucun texte) ;
        # depuis 2026-10-16, le cadre _frame est aussi amené automatiquement dans la scène par la « présentation groupée des sous-animations » de la couche de lecture,
        # donc le self.add ici devient un repli idempotent ; clean_up_from_scene retire toujours _frame lorsqu'il termine.
        self.add(lbl, cs1._frame)
        win.play(cs1)
        if cs1._frame in self.mobjects:
            self.remove(cs1._frame)
        win.play(FadeOut(sig1), run_time=0.9)

        # —— étape 2 : Circumscribe(shape=Circle, fade_in=True) ——
        s2a = Text("Circumscribe(lbl, shape=Circle, fade_in=True,", font_size=30, color=GREY_B)
        s2b = Text("    buff=0.18, color=TEAL, stroke_width=6, run_time=2.5)", font_size=30, color=GREY_B)
        sig2 = VGroup(s2a, s2b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(sig2), run_time=0.9)
        cs2 = Circumscribe(
            lbl,                                     # paramètre mobject ✓
            shape=Circle,                            # paramètre shape=Circle ✓ (défaut Rectangle)
            fade_in=True,                            # paramètre fade_in=True ✓ (défaut False : le cadre apparaît en fondu)
            buff=0.18,                               # paramètre buff=0.18 ✓ (défaut SMALL_BUFF)
            color=TEAL,                              # paramètre color=TEAL ✓ (défaut PURE_YELLOW)
            stroke_width=6,                          # paramètre stroke_width=6 ✓
            run_time=2.5,                            # paramètre run_time=1.6 ✓
        )
        self.add(cs2._frame)
        win.play(cs2)
        if cs2._frame in self.mobjects:
            self.remove(cs2._frame)
        win.play(FadeOut(sig2), FadeOut(lbl), run_time=0.9)

        # —— étape 3 : FocusOn(focus_point, opacity, color, run_time) ——
        s3a = Text("FocusOn(dot, opacity=0.4,", font_size=32, color=GREY_B)
        s3b = Text("         color=PURPLE, run_time=2.3)", font_size=32, color=GREY_B)
        sig3 = VGroup(s3a, s3b).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        dot = Dot(radius=0.1, color=PURPLE).next_to(sig3, DOWN, buff=1.2)
        win.play(FadeIn(sig3), run_time=0.9)
        self.add(dot)
        win.play(
            FocusOn(
                dot,                                   # paramètre focus_point (passer un mobject → son centre) ✓
                opacity=0.4,                           # paramètre opacity=0.4 ✓ (défaut 0.2)
                color=PURPLE,                          # paramètre color=PURPLE ✓ (défaut GREY)
                run_time=2.3,                          # paramètre run_time=1.4 ✓ (défaut 2)
            ),
        )
        win.play(FadeOut(sig3), FadeOut(dot), run_time=0.9)

        # —— étape 4 : Wiggle(mobject, scale_value, rotation_angle, n_wiggles,
        #                   scale_about_point, rotate_about_point, run_time) ——
        s4a = Text("Wiggle(wig, scale_value=1.35, rotation_angle=0.03*TAU,", font_size=28, color=GREY_B)
        s4b = Text("        n_wiggles=4, scale_about_point=None,", font_size=28, color=GREY_B)
        s4c = Text("        rotate_about_point=None, run_time=2.5)", font_size=28, color=GREY_B)
        sig4 = VGroup(s4a, s4b, s4c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.35)
        wig = Text("Wiggle", font_size=52, color=GREEN).next_to(sig4, DOWN, buff=0.9)
        win.play(FadeIn(sig4), run_time=0.9)
        self.add(wig)
        win.play(
            Wiggle(
                wig,                                   # paramètre mobject ✓
                scale_value=1.35,                      # paramètre scale_value=1.35 ✓ (défaut 1.1)
                rotation_angle=0.03 * TAU,             # paramètre rotation_angle=0.03*TAU ✓ (défaut 0.01*TAU)
                n_wiggles=4,                           # paramètre n_wiggles=4 ✓ (défaut 6)
                scale_about_point=None,                # paramètre scale_about_point=None ✓ (utilise le centre de l'objet)
                rotate_about_point=None,               # paramètre rotate_about_point=None ✓ (utilise le centre de l'objet)
                run_time=2.5,                          # paramètre run_time=1.6 ✓ (défaut 2)
            ),
        )
        win.play(FadeOut(sig4), FadeOut(wig), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_Circumscribe_and_Focus,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-Circumscribe-and-Focus.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : il écrit le titre, place un texte vert « Circumscribe », puis démontre quatre segments.

- Segment 1 : un cadre rectangulaire jaune est dessiné puis disparaît en fondu (`fade_out=True`), entourant le texte.
- Segment 2 : un cadre circulaire sarcelle apparaît en fondu puis est effacé (`fade_in=True` + `shape=Circle`).
- Segment 3 : une grande lueur violette rétrécit jusqu'à un petit point (`FocusOn`, `opacity=0.4`).
- Segment 4 : le texte « Wiggle » est agrandi de 1,35× dans son ensemble et oscille 4 fois avant de revenir à la normale.

`self.add(lbl, cs1._frame)` fait entrer le **libellé** dans la scène (le `.mobject` de `Circumscribe` vaut `None` et ne porte aucun texte), tandis que le cadre interne est présenté automatiquement par la couche de lecture (le commentaire du code en explique la raison).

<video src="../../../en_US/03-Animations/Emphasis-and-Highlights/assets/RTM output/02-Circumscribe-and-Focus.mp4" controls width="560"></video>

> Remarque :
>
> - `shape` attend une **classe** (`Rectangle` / `Circle`), pas une instance ; lorsque vous passez **toute autre classe**, la **version CE lève `ValueError`** tandis que **la version propre à RTM ne lève pas d'exception** (tout ce qui n'est pas `Rectangle` dessine un cercle en tant que `Circle`, voir le tableau des paramètres).
> - le `.mobject` de `Circumscribe` vaut `None` et **ne porte pas le texte entouré**, donc l'exemple ajoute le libellé à la scène à la main avec `self.add(lbl, ...)` ; depuis la « présentation groupée des sous-animations » du 2026-10-16 (où `_ensure_animated_present` parcourt une couche des mobjects des `animations`), le cadre interne `_frame` est aussi amené automatiquement dans la scène, si bien que `self.add(cs1._frame)` est devenu un **repli idempotent** — le rendu est identique que vous l'ajoutiez ou non, et `clean_up_from_scene` efface `_frame` lorsqu'il termine.
> - `FocusOn` se retire lorsqu'il termine (`remover=True`), il n'est donc pas nécessaire de lui appliquer `FadeOut`.

Voir aussi : [Indicate et Flash](01-Indicate-et-Flash-Indicate-Flash-Blink.md), [Balayages et ondes](01b-Balayages-et-ondes-ShowPassingFlash-ApplyWave.md), [La famille Grow](../Croissance/01-Grow-la-famille-Grow-depuis-un-point-un-centre-un-bord.md)