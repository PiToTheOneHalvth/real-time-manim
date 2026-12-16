# Saisie avec un curseur : TypeWithCursor / UntypeWithCursor

L'effet machine à écrire où un mobject curseur suit la fin au fur et à mesure que chaque caractère est tapé, et sa version en lecture inversée.

## Paramètres

### `TypeWithCursor`

```python
TypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
               time_per_char=0.1, run_time=None, **kwargs)
```

Tape caractère par caractère pendant que **un curseur suit la fin**, en se déplaçant vers la droite au fur et à mesure que les caractères sont tapés (`buff` contrôle l'espacement) ; une fois terminé, vous pouvez choisir de laisser ou de masquer le curseur. Souvent combiné avec `Blink` pour un effet de saisie complet (voir [01-Indicate-et-Flash-Indicate-Flash-Blink](../Mise-en-valeur-et-points-forts/01-Indicate-et-Flash-Indicate-Flash-Blink.md)).

**Hérite de** `TypeWithCursor(ShowIncreasingSubsets) ← Animation`. Avec `run_time=None`, il est calculé automatiquement comme `time_per_char × number of characters` (le 0.14×9=1.26 s dans les commentaires de l'exemple correspond exactement à cela).

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text` | `Text` | — | le texte en cours de saisie |
| `cursor` | `Mobject` | — (requis, pas de défaut) | le curseur (par exemple un rectangle fin / underscore) ; il est temporairement repositionné pendant l'animation |
| `buff` | `float` | `0.1` | l'espace entre le curseur et le dernier caractère |
| `keep_cursor_y` | `bool` | `True` | `True` maintient l'ordonnée y du curseur au centre de tout le texte, sinon il suit le centre du caractère courant |
| `leave_cursor_on` | `bool` | `True` | s'il faut conserver le curseur après la fin de l'animation (`False` le masque) |
| `time_per_char` | `float` | `0.1` | l'intervalle par caractère (détermine également la durée automatique lorsque `run_time=None`) |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | le passer explicitement remplace la valeur automatique |
| `rate_func` | `Callable` | `smooth` (`Animation` par défaut) | la version propre de RTM **ne possède pas** le défaut `linear` de `AddTextLetterByLetter` de CE |
| `reverse_rate_function` | `bool` | `False` | inversion (transmise à `Animation` via `**kwargs`, **pas un paramètre explicite**) |
| `introducer` | `bool` | `False` (`Animation` par défaut) | la version propre de RTM **ne le fixe pas** (elle passe par le défaut `False` d'`Animation` et peut recevoir `True` explicitement, comme le fait l'exemple) |
| `**kwargs` | — | — | paramètres communs d'`Animation` (`suspend_mobject_updating`, …). La version RTM ne possède pas les défauts `int_func` / `suspend_mobject_updating=False` de `AddTextLetterByLetter` de CE |

> **Retourne** : une instance de `TypeWithCursor`.

En une ligne :

```python
text = Text("Inserting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
win.play(TypeWithCursor(text, cursor))
win.play(Blink(cursor, blinks=2))
```

### `UntypeWithCursor` 

```python
UntypeWithCursor(text, cursor, buff=0.1, keep_cursor_y=True, leave_cursor_on=True,
                 time_per_char=0.1, run_time=None, **kwargs)
```

**Saisie inversée** avec un curseur (les caractères disparaissent un à un depuis la fin, le curseur suivant le mouvement), retiré de la scène une fois terminé — pour la prise où « cette saisie est supprimée ». **Hérite de** `UntypeWithCursor(Animation)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text` | `Text` | — | le texte effacé caractère par caractère |
| `cursor` | `VMobject` | — (**requis, pas de défaut**) | dans la version propre de RTM, `cursor` est le **second paramètre positionnel obligatoire**, sans défaut `None` |
| `buff` | `float` | `0.1` | l'espace entre le curseur et le dernier caractère |
| `keep_cursor_y` | `bool` | `True` | verrouille l'ordonnée y du curseur |
| `leave_cursor_on` | `bool` | `True` | s'il faut conserver le curseur une fois terminé |
| `time_per_char` | `float` | `0.1` | l'intervalle par caractère |
| `run_time` | `float \| None` | `None` (→ `time_per_char × number of characters`) | le passer explicitement remplace la valeur automatique |
| `reverse_rate_function` / `remover` | — | — | la version propre de RTM **ne possède aucun de ces deux paramètres** (ni `introducer`) ; la direction inverse est codée en dur dans la classe (`index = n - floor(alpha*n)`), donc `remover`/`introducer` ne peuvent être transmis qu'à travers `**kwargs` à `Animation`, et `clean_up_from_scene` est le `pass` de la classe de base, donc elle ne retire en réalité rien de la scène une fois terminé. Seule la version de ManimCE possède ces deux paramètres explicites |
| `**kwargs` | — | — | paramètres communs d'`Animation` (`rate_func`, etc.) |

> **Retourne** : une instance d'`UntypeWithCursor`.

En une ligne :

```python
text = Text("Deleting", color=PURPLE).scale(1.5).to_edge(LEFT)
cursor = Rectangle(color=GREY_A, fill_color=GREY_A, fill_opacity=1,
                   height=1.1, width=0.5).move_to(text[0])
self.add(text)
win.play(UntypeWithCursor(text, cursor))
```

#### Exemple : TypeWithCursor / UntypeWithCursor démontrés point par point

Le clip de la page illustre TypeWithCursor (y compris le curseur clignotant deux fois après la fin) → UntypeWithCursor dans cet ordre, un segment chacun, avec chaque paramètre étiqueté à l'écran.

```python
import os

from real_time_manim import (
    GREEN,
    GREY_B,
    PURPLE,
    RED,
    DOWN,
    UP,
    Rectangle,
    Scene,
    Text,
    VGroup,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Blink,
    FadeIn,
    FadeOut,
    TypeWithCursor,
    UntypeWithCursor,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ en fin de fichier


class Page_01b_Typing_with_a_Cursor(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # paramètre win.scene

        title = Text("TypeWithCursor / UntypeWithCursor",
                     font_size=34, color=GREEN).to_edge(UP)   #le titre n'utilise que de l'ASCII : le repli de police reste fiable dans les deux moteurs
        win.play(Write(title), run_time=1.5)

        # —— étape 1 : TypeWithCursor(text, cursor, buff, keep_cursor_y,
        #                           leave_cursor_on, time_per_char, ...) ——
        s1a = Text("TypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s1b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s1c = Text("    time_per_char=0.14, reverse_rate_function=False,",
                   font_size=28, color=GREY_B)
        s1d = Text("    introducer=True)", font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c, s1d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt01 = Text("Inserting", color=PURPLE, font_size=52).next_to(sig1, DOWN, buff=0.6)
        cur01 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,   # couleur du curseur : définie à la création du curseur
                          height=1.0, width=0.14).move_to(txt01[0])
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            TypeWithCursor(
                txt01,                                # paramètre text ✓
                cur01,                                # paramètre cursor ✓ (un curseur rectangulaire fin, RED)
                buff=0.12,                            # paramètre buff=0.12 ✓ (défaut 0.1 : l'espace entre le curseur et le dernier caractère)
                keep_cursor_y=True,                   # paramètre keep_cursor_y=True ✓ (y verrouillé au centre de tout le texte)
                leave_cursor_on=True,                 # paramètre leave_cursor_on=True ✓ (le curseur reste une fois terminé)
                time_per_char=0.14,                   # paramètre time_per_char=0.14 ✓ (défaut 0.1)
                reverse_rate_function=False,          # paramètre reverse_rate_function=False ✓
                introducer=True,                      # paramètre introducer=True ✓ (ajouté à la scène avant lecture)
            ),
            Wait(2.5),                                # un peu plus long que le run_time automatique (=0.14*9=1.26s) pour que la dernière image atteigne alpha 1
        )
        win.play(                                     # exemple de la page : faire clignoter le curseur deux fois après la saisie
            Blink(
                cur01,                                # paramètre mobject ✓
                time_on=0.3,                          # paramètre time_on=0.3 ✓
                time_off=0.3,                         # paramètre time_off=0.3 ✓
                blinks=2,                             # paramètre blinks=2 ✓
            ),
            run_time=2.0,
        )
        win.play(FadeOut(sig1), FadeOut(txt01), FadeOut(cur01), run_time=1.0)

        # —— étape 2 : UntypeWithCursor(text, cursor, ..., reverse_rate_function=True,
        #                             introducer=False, remover=True) ——
        s2a = Text("UntypeWithCursor(txt, cursor,", font_size=28, color=GREY_B)
        s2b = Text("    buff=0.12, keep_cursor_y=True, leave_cursor_on=True,",
                   font_size=28, color=GREY_B)
        s2c = Text("    time_per_char=0.14, reverse_rate_function=True,",
                   font_size=28, color=GREY_B)
        s2d = Text("    introducer=False, remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.3)
        txt02 = Text("Deleting", color=PURPLE, font_size=52).next_to(sig2, DOWN, buff=0.6)
        cur02 = Rectangle(color=RED, fill_color=RED, fill_opacity=1,
                          height=1.0, width=0.14).move_to(txt02[0])
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(txt02, cur02)                        # paramètre introducer=False → ajouté à la scène à la main d'abord
        win.play(
            UntypeWithCursor(
                txt02,                                # paramètre text ✓
                cur02,                                # paramètre cursor ✓
                buff=0.12,                            # paramètre buff ✓ (hérité de TypeWithCursor)
                keep_cursor_y=True,                   # paramètre keep_cursor_y ✓
                leave_cursor_on=True,                 # paramètre leave_cursor_on ✓
                time_per_char=0.14,                   # paramètre time_per_char=0.14 ✓
                reverse_rate_function=True,           # paramètre reverse_rate_function=True ✓ (contrairement au False du parent)
                introducer=False,                     # paramètre introducer=False ✓ (contrairement au True du parent)
                remover=True,                         # paramètre remover=True ✓ (retiré de la scène une fois terminé)
            ),
            Wait(2.5),                                # comme ci-dessus : étirer la durée pour que la dernière image atteigne alpha 1
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01b_Typing_with_a_Cursor,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01b-Typing-with-a-Cursor.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : deux segments, un pour la saisie en avant et un pour la suppression en inverse.

- Le premier segment est une machine à écrire : un fin curseur rectangulaire rouge est attaché au début de « Inserting » ; `TypeWithCursor` le tape caractère par caractère avec `time_per_char=0.14` pendant que le curseur se déplace vers la droite derrière lui (`buff=0.12` laisse un espace) ; une fois la saisie terminée, le curseur reste (`leave_cursor_on=True`) et `Blink` le fait clignoter deux fois ; `Wait(1.6)` étire ce temps au-delà de la durée automatique (0.14×9=1.26 s) pour que la dernière image atteigne la progression 1.
- Le second segment se joue en inverse : « Deleting » et le curseur sont d'abord ajoutés à la scène via `self.add` (`introducer=False`) ; `UntypeWithCursor` efface les caractères depuis la fin un à un tandis que le curseur est tiré en arrière avec eux, et tout le texte est retiré de la scène une fois terminé.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01b-Typing-with-a-Cursor.mp4" controls width="560"></video>

> Remarque :
>
> - Le curseur n'est qu'un mobject ordinaire, donc **sa couleur/épaisseur sont définies à sa création** (l'exemple utilise un rectangle rouge fin) ; la signature de l'animation n'a pas de paramètre de couleur.
> - L'`introducer` d'`UntypeWithCursor` n'est **pas un paramètre explicite** dans la version propre de RTM (il atteint `Animation` via `**kwargs`, avec `False` par défaut) — sans un `self.add(text, cursor)` au préalable, l'objet n'est pas dans la scène et l'animation tourne dans le vide.
> - Si vous voulez que le rythme de frappe soit déterministe, ne compressez pas une animation qui porte sa propre durée totale, comme `Blink`, avec un `run_time` au niveau du play : les deux gèrent la « sémantique raccourcie » différemment et la phase de clignotement dérive (le `Blink(..., run_time=1.2)` de l'exemple est exactement ce cas, voir la note de comparaison).

Non démontré :

- la « couleur » du curseur n'est pas dans la signature de l'animation — `cursor` n'est qu'un mobject, et sa couleur est définie à la création du rectangle (l'exemple utilise RED, l'exemple de la page utilise GREY_A).
- `UntypeWithCursor(reverse_rate_function=...)` / `(remover=...)` — la version propre de RTM **ne possède aucun de ces paramètres** (la direction inverse est codée en dur dans la classe, et `remover` ne le retire pas de la scène même s'il est passé).
- les paramètres communs restants dans `**kwargs` n'ont aucun effet visuel.

Voir aussi : [Écriture et effacement](01-Écriture-et-effacement-lettre-par-lettre-AddTextLetterByLetter-et-compagnie.md) · [Animations de nombres](02-Animations-de-nombres-ChangingDecimal-ChangeDecimalToValue.md)