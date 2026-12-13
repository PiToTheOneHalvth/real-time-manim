# Sections, sous-titres et son

Sur les trois contrôles de sortie de rendu, RTM prend en charge le **son** et les **sous-titres** : `Scene.add_sound` est capturé pendant l'enregistrement et mixé dans la piste audio du MP4 ; le sous-titre de `win.play(..., subcaption=...)` est écrit dans un `.srt` à la fin de l'enregistrement.

Les sections (`next_section`) et l'appel direct à `Scene.add_subcaption` dépendent encore de l'écrivain de fichiers de manim ; RTM n'emprunte pas ce chemin, l'appel ne lève donc aucune erreur mais **ne produit rien**. La fin de la page liste l'API de débogage interactif OpenGL qui n'est pas disponible sous RTM.

## Paramètres

### `Scene.add_sound`

```python
def add_sound(self, sound_file: str, time_offset: float = 0, gain: float | None = None, **kwargs: Any) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `sound_file` | `str` | — | chemin du fichier audio (`.wav` / `.mp3`). Un chemin relatif est résolu par rapport au **répertoire de travail** ; un chemin absolu est recommandé |
| `time_offset` | `float` | `0` | nombre de secondes après le **moment courant** où la lecture commence ; peut être négatif |
| `gain` | `float \| None` | `None` | gain de volume en **dB** (et non un multiplicateur) : `6.0` correspond à environ deux fois plus fort, `-6` à moitié moins fort, `None`/`0` au volume d'origine |
| `**kwargs` | `Any` | — | transmis : ceux pris en charge (par exemple `gain_to_background` → `gain_during_overlay` de pydub) sont appliqués ; les mots-clés non pris en charge **affichent un avertissement explicite** au lieu d'être ignorés silencieusement |

Insère un segment audio au moment courant (avec un décalage facultatif). Pendant l'enregistrement, RTM capture chaque `add_sound` via un hook `audio_track`, puis, après le rendu, mixe tous les sons en une seule piste et l'intègre au MP4 produit avec ffmpeg (le flux vidéo n'est pas réencodé).

La fenêtre live elle-même n'émet aucun son ; le son n'existe que dans la sortie enregistrée.

#### Exemple : `Scene.add_sound`

Deux « bips » : le premier à 0,5 seconde, avec un gain de +6 dB ; le second à l'instant où le cercle se termine, au volume d'origine comme témoin. Écoutez où tombent les sons, puis observez l'`Indicate` sur le cercle garder le rythme.

```python
import os

from real_time_manim import Scene, Circle, ORANGE, Create, Indicate
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddSoundDemo(Scene):
    GAIN = 6.0   #volume gain (dB): change it to 0 for the original volume, or -6 for something quieter

    def construct(self):
        win = MLWindow(1920, 1080)   #create an RTM window
        win.scene = self   #bind the manim scene named "self" to the RTM window named "win"
        self.play = win.play   #a scene method calls self.play internally, so wire it up first
        beep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beep.wav")   #the demo "beep"
        self.add_sound(beep, time_offset=0.5, gain=self.GAIN)   #beep once 0.5s in (louder)
        dot = Circle(radius=0.9, color=ORANGE)   #a circle
        self.add(dot)   #put the circle on screen
        win.play(Create(dot), run_time=1.0)   #draw this circle over 1.0s
        self.add_sound(beep, time_offset=0, gain=0)   #beep once more right now (at 1.0s), with no gain, as a control
        win.play(Indicate(dot), run_time=0.6)   #Indicate the circle to emphasize it, keeping time with the second sound
        win.play(Wait(0.6))   #wait 0.6s, leaving room for the sound's tail
        win.close()   #close the RTM window
```

Ce que fait ce code : dès le début, il enregistre le premier « bip » (`time_offset=0.5` signifie qu'il retentit 0,5 seconde à partir de maintenant, `gain=6.0` est nettement plus fort), puis dessine un cercle sur 1 seconde. À l'instant où le cercle se termine, il enregistre le second « bip » (sans gain), immédiatement suivi d'un `Indicate` qui fait grossir et rétrécir le cercle pour garder le rythme de ce son, et enfin il attend 0,6 seconde pour terminer.

Le MP4 enregistré porte sa propre piste audio, et les deux « bips » tombent à 0,5 s et 1,0 s.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/04-Subcaptions-and-Sound-sound.mp4" controls width="560"></video>

> Remarque : `gain` est en **dB** ; `1.5` n'est que légèrement plus fort, écrivez autour de `6.0` pour une différence perceptible.
>
> L'horodatage de RTM est « la position courante de la timeline enregistrée » (avancée après chaque `win.play`), donc l'endroit où vous placez `add_sound` est l'endroit où le son tombe ; la fenêtre de prévisualisation live n'émet aucun son — écoutez avec un lecteur après l'export.
>
> L'audio de démonstration `beep.wav` se trouve dans `../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM code/beep.wav` ; le chemin relatif de `add_sound` est résolu par rapport au **répertoire de travail**, donc les deux versions s'exécutent depuis leur propre répertoire de code.

### `Scene.next_section`

```python
def next_section(self, name: str = "unnamed", section_type: str = DefaultSectionType.NORMAL, skip_animations: bool = False) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `name` | `str` | `"unnamed"` | nom de la section (non unique), à l'origine utilisé pour les noms de fichiers/index de sortie |
| `section_type` | `str` | `DefaultSectionType.NORMAL` (`"default.normal"`) | une étiquette de type pour que des tiers (par exemple des outils de présentation) la reconnaissent |
| `skip_animations` | `bool` | `False` | sauter le rendu de toutes les animations de cette section |

**L'appel est inoffensif mais ne produit rien** : la sortie par section dépend de l'option de ligne de commande `--save_sections` et de `sections_dir` (l'écrivain de fichiers de manim rend chaque section dans son propre clip), et RTM n'a pas de ligne de commande `manim` et n'exécute aucun écrivain de fichiers, donc `next_section` ne fait qu'enregistrer un marqueur de section en mémoire et rien n'est écrit à la fin.

Pour découper une longue vidéo, écrivez une scène par section, rendez chacune avec `fast_record_scene`, puis assemblez/découpez-les avec ffmpeg. Pas de vidéo.

### `Scene.add_subcaption` / `play(..., subcaption=...)`

```python
def add_subcaption(self, content: str, duration: float = 1, offset: float = 0) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `content` | `str` | — | texte du sous-titre |
| `duration` | `float` | `1` | durée d'affichage du sous-titre (secondes) |
| `offset` | `float` | `0` | décalage de l'heure de début (secondes) |

Les deux chemins aboutissent à la même table de sous-titres en mémoire et exportent automatiquement un `.srt` :

* `win.play(..., subcaption=..., subcaption_duration=..., subcaption_offset=...)` : chronométré à partir de « l'heure de début de ce play + `subcaption_offset` » ; si `subcaption_duration` est omis, il prend la durée réelle de ce play.
* `self.add_subcaption(...)` (depuis le 2026-10-18) : chronométré à partir de **la position courante de la timeline enregistrée** + `offset` ; si `duration` est omis, il vaut 1 seconde par défaut — ce qui correspond à la sémantique de manim.

À la fin de l'enregistrement (branché sur `audio_track.apply_sounds`), un `.srt` de même nom est écrit à côté du mp4 de sortie automatiquement (le fichier n'est écrit que s'il y a réellement des sous-titres ; vérifié de bout en bout : les horodatages des deux chemins de cue, appel direct + play, tombent correctement à 0,5 s au lieu de l'ancien t=0). Pas de vidéo.

### Débogage interactif : `interactive_embed` / `embed` / `set_key_function`

```python
def interactive_embed(self) -> None:
def embed(self) -> None:
def set_key_function(self, char: str, func: Callable[[], Any]) -> None:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `char` | `str` | — | le caractère de la touche |
| `func` | `Callable[[], Any]` | — | la fonction exécutée lorsque cette touche est pressée |

Tous renvoient rien. Ce groupe est la fonctionnalité de débogage interactif du moteur de rendu OpenGL :

- `interactive_embed` ouvre un shell IPython + une prévisualisation live
- `embed` intègre IPython dans la fenêtre de prévisualisation
- `set_key_function` lie une seule touche

RTM émet les images avec sa propre fenêtre Vulkan et sa Timeline, n'a pas de tel lien interactif, et aucune des trois n'est disponible. Pour bricoler en regardant, écrivez une petite scène et utilisez `fast_record_scene` pour la rendre en quelques secondes. Pas de vidéo.

---

Voir aussi : [Play and wait](03-Lecture-et-attente-la-famille-play-wait.md) · [Bases de la scène](01-Bases-de-la-scène.md) · [Méthodes d'enregistrement](../../00-Premiers-pas/03-Méthodes-d-enregistrement.md) · [Démarrage rapide](../../00-Premiers-pas/02-Démarrage-rapide.md)