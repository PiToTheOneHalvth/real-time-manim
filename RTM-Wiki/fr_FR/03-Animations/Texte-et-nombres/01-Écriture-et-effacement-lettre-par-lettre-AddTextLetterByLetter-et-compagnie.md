# Écriture et effacement lettre par lettre : AddTextLetterByLetter et compagnie

Trois classes d’animation qui affichent/masquent un `Text` caractère par caractère. `AddTextLetterByLetter` et `RemoveTextLetterByLetter` ont été vérifiées au rendu (alignées image par image sur les deux moteurs) ; `AddTextWordByWord` est une implémentation amont cassée et est déconseillée (voir ci-dessous).

Pour l’effet machine à écrire avec un curseur, voir [01b-Écrire-avec-un-curseur](01b-Saisie-avec-un-curseur-TypeWithCursor-UntypeWithCursor.md). `Write`/`Unwrite` consistent à « écrire/effacer d’un seul trait » et appartiennent au chapitre de la création et de la suppression, voir [Create et la famille de dessin](../Création-et-suppression/01-Create-et-la-famille-de-dessin-Create-Write-DrawBorderThenFill-ShowPartial.md) et [Suppression inversée](../Création-et-suppression/02-Suppression-inversée-Uncreate-Unwrite-Add.md) ; cette page ne les traite pas.

## Paramètres

### `AddTextLetterByLetter` 

```python
AddTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                      rate_func=linear, time_per_char=0.1, run_time=None,
                      reverse_rate_function=False, introducer=True, **kwargs)
```

Fait **apparaître un `Text` une lettre à la fois** (en l’affichant caractère par caractère plutôt qu’en le faisant apparaître en fondu en douceur) ; `time_per_char` contrôle la vitesse de frappe. Lorsque `run_time` n’est pas passé, il est calculé automatiquement comme `max(1/frame rate, time_per_char) * number of characters`. **Ne prend en charge que `Text`, pas `MathTex`** ; un texte vide lève `ValueError`. **Hérite de** `AddTextLetterByLetter(ShowIncreasingSubsets)` ← `Animation`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text` | `Text` | — | le texte à révéler lettre par lettre (doit être non vide) |
| `suspend_mobject_updating` | `bool` | `False` | s’il faut suspendre les updaters |
| `int_func` | `Callable` | `np.ceil` | la fonction d’arrondi de la progression (`ceil` = afficher dès que la valeur est atteinte) |
| `rate_func` | `Callable` | `linear` | vitesse de frappe uniforme |
| `time_per_char` | `float` | `0.1` | l’intervalle d’affichage minimal par caractère (secondes) |
| `run_time` | `float \| None` | `None` | s’il n’est pas passé, automatiquement = `max(1/frame_rate, time_per_char) * len(text)` |
| `reverse_rate_function` | `bool` | `False` | s’il vaut `True`, il se remplit en sens inverse |
| `introducer` | `bool` | `True` | ajouter à la scène avant la lecture |
| `**kwargs` | — | — | paramètres communs de `ShowIncreasingSubsets`/`Animation` |

> **Retourne** : une instance de `AddTextLetterByLetter`.

En une ligne :

```python
t = Text("Typing...", font_size=48)
win.play(AddTextLetterByLetter(t, time_per_char=0.15))
```

### `RemoveTextLetterByLetter` 

```python
RemoveTextLetterByLetter(text, suspend_mobject_updating=False, int_func=np.ceil,
                         rate_func=linear, time_per_char=0.1, run_time=None,
                         reverse_rate_function=True, introducer=False, remover=True, **kwargs)
```

La lecture inversée de la classe parente — **disparaît une lettre à la fois** et est retirée de la scène une fois terminée. La seule différence avec la classe parente réside dans les valeurs par défaut, que la signature montre déjà. **Hérite de** `RemoveTextLetterByLetter(AddTextLetterByLetter)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text` | `Text` | — | le texte retiré lettre par lettre |
| `suspend_mobject_updating` | `bool` | `False` | s’il faut suspendre les updaters |
| `int_func` | `Callable` | `np.ceil` | la fonction d’arrondi de la progression |
| `rate_func` | `Callable` | `linear` | uniforme |
| `time_per_char` | `float` | `0.1` | l’intervalle par caractère (secondes) |
| `run_time` | `float \| None` | `None` | calculé automatiquement comme pour la classe parente |
| `reverse_rate_function` | `bool` | `True` | lire en sens inverse (contrairement au `False` de la classe parente) |
| `introducer` | `bool` | `False` | non ajouté à la scène avant la lecture (contrairement au `True` de la classe parente) |
| `remover` | `bool` | `True` | retirer de la scène une fois terminé |
| `**kwargs` | — | — | paramètres communs de `ShowIncreasingSubsets`/`Animation` |

> **Retourne** : une instance de `RemoveTextLetterByLetter`.

En une ligne :

```python
t = Text("Vanishing")
self.add(t)
win.play(RemoveTextLetterByLetter(t))
```

### `AddTextWordByWord` (implémentation amont cassée, déconseillée)

```python
AddTextWordByWord(text_mobject, run_time=None, time_per_char=0.06, **kwargs)
```

Elle est censée apparaître « un mot à la fois », mais la source amont est annotée `# TODO, this is broken...` et sa docstring dit aussi *currently broken* : le découpage en mots d’un `Text` simple ne produit rien, donc elle affiche une image statique — le même résultat ; c’est un bug amont, pas une lacune de RTM. **Déconseillé dans les nouveaux scripts** ; pour un effet mot par mot, utilisez le découpage de `Text` au niveau des lignes, plus `LaggedStart(FadeIn)`. **Hérite de** `AddTextWordByWord(Succession)`.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `text_mobject` | `Text` | — | le texte révélé mot par mot |
| `run_time` | `float \| None` | `None` | la durée totale (calculée à partir de la séquence interne si elle n’est pas passée) |
| `time_per_char` | `float` | `0.06` | l’intervalle par mot |
| `**kwargs` | — | — | paramètres communs de `Succession`/`AnimationGroup` |

> **Retourne** : une instance de `AddTextWordByWord` (construction déconseillée).

#### Exemple : AddTextLetterByLetter / RemoveTextLetterByLetter démontrés élément par élément

Le clip de la page montre AddTextLetterByLetter → RemoveTextLetterByLetter dans cet ordre, un segment chacun, avec chaque paramètre étiqueté à l’écran.

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    RED,
    DOWN,
    UP,
    AddTextLetterByLetter,
    RemoveTextLetterByLetter,
    Scene,
    Text,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401  utilisé par __main__ à la fin du fichier


class Page_01_Writing_and_Unwriting(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # paramètres w=1280 / h=720 / hidden=True
        win.scene = self                          # paramètre win.scene

        title = Text("AddTextLetterByLetter / RemoveTextLetterByLetter",
                     font_size=34, color=GREEN).to_edge(UP)   # le titre n’utilise que de l’ASCII : le repli de police reste fiable dans les deux moteurs
        win.play(Write(title), run_time=1.5)

        # —— étape 1 : AddTextLetterByLetter(...) ——
        s1a = Text("AddTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s1b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.25,",
                   font_size=28, color=GREY_B)
        s1c = Text("    run_time=3.7, reverse_rate_function=False, introducer=True)",
                   font_size=28, color=GREY_B)
        sig1 = VGroup(s1a, s1b, s1c).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        a01 = Text("Typing...", font_size=50, color=BLUE).next_to(sig1, DOWN, buff=0.9)
        win.play(FadeIn(sig1, shift=DOWN), run_time=1.0)
        win.play(
            AddTextLetterByLetter(
                a01,                                   # paramètre text ✓ (seul Text est pris en charge)
                suspend_mobject_updating=False,        # paramètre suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # paramètre int_func=np.ceil ✓ (affiché dès que la valeur est atteinte)
                rate_func=linear,                      # paramètre rate_func=linear ✓ (vitesse de frappe uniforme)
                time_per_char=0.25,                    # paramètre time_per_char=0.25 ✓ (défaut 0.1)
                run_time=3.7,                          # paramètre run_time=2.4 ✓ (s’il n’est pas passé, il est calculé à partir du nombre de caractères)
                reverse_rate_function=False,           # paramètre reverse_rate_function=False ✓
                introducer=True,                       # paramètre introducer=True ✓ (ajouté à la scène avant la lecture)
            ),
        )
        win.play(Wait(0.8))
        win.play(FadeOut(sig1), FadeOut(a01), run_time=1.0)

        # —— étape 2 : RemoveTextLetterByLetter(...) ——
        s2a = Text("RemoveTextLetterByLetter(txt, suspend_mobject_updating=False,",
                   font_size=28, color=GREY_B)
        s2b = Text("    int_func=np.ceil, rate_func=linear, time_per_char=0.2,",
                   font_size=28, color=GREY_B)
        s2c = Text("    run_time=3.2, reverse_rate_function=True, introducer=False,",
                   font_size=28, color=GREY_B)
        s2d = Text("    remover=True)", font_size=28, color=GREY_B)
        sig2 = VGroup(s2a, s2b, s2c, s2d).arrange(DOWN, buff=0.08).next_to(title, DOWN, buff=0.4)
        b01 = Text("Vanishing", font_size=50, color=RED).next_to(sig2, DOWN, buff=0.7)
        win.play(FadeIn(sig2, shift=DOWN), run_time=1.0)
        self.add(b01)                                  # paramètre introducer=False → ajouté d’abord à la scène à la main
        win.play(
            RemoveTextLetterByLetter(
                b01,                                   # paramètre text ✓
                suspend_mobject_updating=False,        # paramètre suspend_mobject_updating=False ✓
                int_func=np.ceil,                      # paramètre int_func=np.ceil ✓
                rate_func=linear,                      # paramètre rate_func=linear ✓
                time_per_char=0.2,                     # paramètre time_per_char=0.2 ✓
                run_time=3.2,                          # paramètre run_time=2.0 ✓
                reverse_rate_function=True,            # paramètre reverse_rate_function=True ✓ (contrairement au False du parent)
                introducer=False,                      # paramètre introducer=False ✓ (contrairement au True du parent)
                remover=True,                          # paramètre remover=True ✓ (retiré de la scène une fois terminé)
            ),
        )
        win.play(FadeOut(sig2), run_time=1.0)
        win.play(Wait(0.8))

        win.play(FadeOut(title), run_time=1.0)
        win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_01_Writing_and_Unwriting,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Writing-and-Unwriting.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

Ce que fait ce code : il écrit d’abord le titre, puis démontre deux segments de frappe.

- Segment 1 : le « Typing... » bleu apparaît caractère par caractère avec `time_per_char=0.25` (`run_time=2.4` remplace la durée automatique).
- Segment 2 : le « Vanishing » rouge est d’abord ajouté à la scène avec `self.add` (`introducer=False` ne l’introduit pas automatiquement), puis disparaît caractère par caractère depuis la fin avec `reverse_rate_function=True` ; `remover=True` retire tout le texte de la scène une fois terminé.

Une fois le code exécuté dans la console, vous pouvez le vérifier : le nombre de caractères de chaque segment × `time_per_char` donne son rythme.

<video src="../../../en_US/03-Animations/Text-and-Numbers/assets/RTM output/01-Writing-and-Unwriting.mp4" controls width="560"></video>

> Remarque :
>
> - `RemoveTextLetterByLetter` utilise `introducer=False` par défaut : **sans un `self.add(...)` préalable, l’objet n’est pas du tout dans la scène** et l’animation tourne dans le vide ; la classe parente `AddTextLetterByLetter` fait l’inverse (`introducer=True` l’introduit automatiquement).
> - Les deux classes **ne prennent en charge que `Text`** ; leur passer un `MathTex` ne fonctionne pas.
> - Pour `run_time`, si vous voulez une « frappe uniforme », donnez-lui une valeur suffisante en fonction de `time_per_char * nombre de caractères` ; donnez-lui trop peu et les caractères apparaissent entassés les uns contre les autres.