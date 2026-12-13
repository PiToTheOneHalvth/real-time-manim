# Options d’enregistrement et de fenêtre de RTM

RTM n’a pas de ligne de commande `manim` et ne lit pas le `config` de manim : **l’enregistrement** est assuré par les deux fonctions de `real_time_manim.record` (`fast_record_scene` hors ligne à pleine vitesse / `record_scene` en direct et visible), et **la fenêtre, l’image et la fréquence d’images** sont déterminées par `MLWindow(w, h, fps=...)` : par défaut 1920×1080@60, tout nombre pair de côté entre 320 et 7680 px (surface ≤ 33,2 Mpx) et tout entier de 1 à 240 fps sont acceptés. Cette page couvre les paramètres propres à RTM, avec un clip pour chacun.

## Paramètres

### `fast_record_scene(...)` (enregistrement hors ligne rapide)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `scene` | classe `Scene` / instance / callable sans argument | —(requis) | la scène à exécuter. **Peut recevoir** : une classe de scène (le plus courant), une instance de scène, toute fonction sans argument (voir l’exemple) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | le **chemin de fichier** du `.mp4` de sortie (et non un modèle de répertoire) ; les sous-répertoires sont créés automatiquement ; lorsqu’une scène ouvre plusieurs fenêtres, les fenêtres suivantes reçoivent le suffixe `_partN` |
| `fps` | `int \| None` | `None` → 60 | fréquence d’images de sortie, tout entier de 1 à 240. Elle détermine à la fois le `-framerate` de l’encodeur et la grille d’images de `play` ; une valeur hors matrice imprime une ligne d’indication, et une valeur non entière / <1 / >240 lève `OutputFormatError` (voir l’exemple) |
| `hidden` | `bool` | `True` | **Peut recevoir** `True` (la fenêtre ne s’affiche jamais, hors ligne à pleine vitesse) / `False` (afficher une fenêtre pendant le rendu) |
| `count_only` | `bool` | `False` | mode sonde : compter uniquement les images, sans capture, sans rendu GPU, sans écriture de fichiers |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` exporte un **répertoire BMP** par plage d’images (`out_path` devient un répertoire), au lieu d’un seul MP4 |
| `overwrite` | `bool` | `True` | si `False`, un fichier cible déjà existant lève `FileExistsError` |
| `cleanup` | `bool` | `True` | supprimer la sortie transitoire de cette exécution après l’enregistrement ; les caches partagés `media/Tex` / `media/texts` sont conservés. `False` conserve aussi la sortie transitoire de cette exécution |
| `verbose` | `bool` | `True` | indique s’il faut afficher la ligne de progression de chaque fenêtre |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS` change la valeur par défaut) | nombre de processus worker, voir « Enregistrements parallèles » ci-dessous |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | voir « Paramètres d’encodeur » | encodeur et qualité/débit ; par défaut x264 `-crf 18 -preset fast` |

**Retourne** : `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}` ; `files` est la sortie qui existe réellement sur le disque (vide lorsque `count_only`).

**Enregistrements parallèles** (`jobs=N`) répartissent la scène sur plusieurs processus. Chaque worker doit encore reconstruire les mobjects (les scènes manim ne sont pas picklables), mais les données pures coûteuses peuvent être préparées une seule fois : placez-les dans un `@classmethod prepare()` et lisez-les avec `prepared()`. Le parent les calcule une fois et chaque worker charge le pickle.

Pour éviter de passer `jobs=` à chaque appel, définissez la variable d’environnement : `export RTM_JOBS=auto` (ou `RTM_JOBS=4`), et tous les `fast_record_scene` de ce shell la suivent. Un argument explicite l’emporte, y compris `jobs=1` pour forcer une passe unique même si la variable est définie ; une valeur illisible est ignorée au lieu de faire échouer le rendu.

Une passe unique n’utilise qu’un cœur Python plus l’encodeur (~3 cœurs sur une machine à 16 cœurs), donc **le découpage est le seul levier qui utilise plus de cœurs**. Mesuré sur une scène de 1080 images : 14,0 s / 3,4 cœurs en une passe, 8,9 s / 8,5 cœurs avec `RTM_JOBS=auto`.

**Mais n’activez pas `jobs` pour un court clip (mesuré)** : chaque worker doit réimporter et reconstruire la scène (environ 2–4 s), et `jobs="auto"` paie déjà le coût de la sonde (création d’un `FrameServer`, essai de quelques images pour chronométrer) même lorsqu’il finit par décider de ne pas découper. Un film de 4 s / 240 images est donc plus lent :

| Configuration | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None` (défaut) | 13 ms/image | 18 ms/image | 9 ms/image |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

Le basculement n’a lieu qu’à partir d’un film de 20 s : heavy passe de 20,9 s en une passe à 17,2 s avec `jobs=4` (1,21×). Règle empirique : **< 8 s, utilisez `jobs=None` ; au-delà de 8 s, utilisez `auto` ; pour un long film, ou pour re-rendre plusieurs fois la même scène, utilisez un `jobs=4` fixe.**

**Les paramètres d’encodage n’ont presque aucun effet sur la vitesse** : l’écart entre `crf` 18 (défaut) et 23 reste dans le bruit (clip de 4 s : text 3,24 vs 3,07 s, heavy 4,25 vs 4,41 s), et `preset` vaut `fast` par défaut. Pour comparer la vitesse avec ManimCE, utilisez `RTM_CRF=23` afin de vous aligner sur le 23 codé en dur dans CE, et ne comparez pas le 18 de RTM au 23 de CE.

**Comparer la vitesse avec ManimCE** : utilisez `scripts/bench/compare.py` (chaque cas alterne RTM→CE et prend la médiane de 3 exécutions), ne lancez pas les deux en lots séparés — un même portable peut dériver de ±15 % d’un moment à l’autre. Le `max_inflight_encoders` de CE (variable d’environnement `CE_INFLIGHT`) n’est pas un levier ici : mesuré de 1 à 4, aucun changement (vector 29→30, heavy 105→107, images 133→145 ms/image), car CE est limité par la rastérisation CPU, pas par l’encodage. Mesuré en 1080p60, clip de 4 s, RTM `crf=23` : vector 13 vs 29 (2,2×), heavy 18 vs 105 (5,8×), text 13 vs 25 (1,9×), static 9 vs 19 (2,1×), images 10 vs 133 (13×), images + masque 9 vs 236 (26×).

> Les **images** rendues avec `jobs=N` sont identiques image par image à celles d’une passe unique (`jobs=None`) — vérifié sur 240 et 1080 images, scènes à updater comprises —, mais les deux fichiers `.mp4` ne sont pas identiques octet pour octet : chaque worker encode son propre segment, puis les morceaux sont assemblés avec `-c copy` ; chaque segment démarre sur un IDR et x264 reconstruit ces images un peu différemment. Pour juger si « le moteur de rendu est cohérent », encodez sans perte (`crf=0`, où la reconstruction est l’entrée) et comparez les images ; les commandes précises sont dans `tests/README.md`. Les scènes qui dépendent des effets de bord du `finish()` de chaque animation doivent toujours rester en `jobs=None`.

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # uniquement numpy/dict/list, etc.

    def construct(self):
        data = prepared()                      # renvoie None hors du flux d’enregistrement
        world = shared_prepare("world-v3", build_world)   # également calculé une seule fois
```

`prepared()` renvoie `None` lorsque la scène est exécutée directement (sans enregistreur), donc gardez un repli si elle doit aussi fonctionner seule. `shared_prepare(key, builder, version=...)` est un petit cache inter-processus pour les cas où restructurer en classmethod est peu pratique ; incrémentez `version` lorsque les entrées du builder changent.

#### Exemple : `scene` (classe / instance / callable sans argument)

La même scène enregistrée trois fois avec trois styles de passage différents : passer la classe (RTM construit lui-même une instance et exécute `setup()`+`construct()`), passer une instance, passer une fonction sans argument.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # étiquette du passage : classe / instance / callable sans argument

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée “self” à la fenêtre RTM nommée “win”
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # afficher le style de passage courant à l’écran
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # carré bleu
        self.add(label)   # placer l’étiquette dans la scène
        win.play(Create(sq), run_time=0.8)   # dessiner le carré
        win.play(sq.animate.scale(1.2), run_time=0.6)   # agrandir le carré
        win.play(Wait(0.5))   # attendre 0,5 s
        win.close()   # fermer la fenêtre RTM


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # même scène, passée sous la forme instance


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # même scène, passée sous la forme callable sans argument


def run_callable():
    SceneFormCallable().construct()   # forme callable sans argument : une fonction sans argument exécute la scène jusqu’au bout


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # classe : la forme la plus courante
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # instance : la construire soi-même et la passer
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # callable sans argument : tout le flux est écrit par vous
```

Ce que fait ce code : les trois sous-classes échangent seulement l’étiquette contre `scene = class` / `scene = instance` / `scene = callable`, et le contenu de la scène est exactement le même ; ensuite trois appels à `fast_record_scene` l’enregistrent sous les trois formes **classe, instance, callable sans argument**, et les trois clips produits correspondent aux trois panneaux de la vidéo.

Lorsque vous passez une classe, RTM construit une instance pour vous et exécute `setup()`+`construct()` ; lorsque vous passez une instance, il exécute celle que vous fournissez ; lorsque vous passez une fonction, il l’appelle simplement, et ce qu’elle exécute dépend entièrement d’elle (dans l’exemple, c’est `SceneFormCallable().construct()`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> Remarque : lorsque vous passez un callable sans argument, RTM **n’appelle pas** `setup()` pour vous — si votre scène dépend de `setup()` (par exemple la boîte de cadrage de `MovingCameraScene` est construite dans `setup()`), passez une classe/instance ou appelez-la vous-même dans la fonction. Pour un usage courant, passez simplement la classe.

#### Exemple : `out_path` (chemin de sortie)

`out_path` est simplement « où le fichier atterrit » : donnez directement le chemin du fichier, les sous-répertoires inexistants sont créés automatiquement, et il ne passe pas par l’ensemble de modèles de répertoires `media_dir`.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée “self” à la fenêtre RTM nommée “win”
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # afficher le chemin de sortie à l’écran
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # carré bleu
        self.add(label)   # placer l’étiquette dans la scène
        win.play(Create(sq), run_time=0.8)   # dessiner le carré
        win.play(sq.animate.scale(1.2), run_time=0.6)   # agrandir le carré
        win.play(Wait(0.5))   # attendre 0,5 s
        win.close()   # fermer la fenêtre RTM


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path donne directement le chemin du fichier, les sous-répertoires sont créés automatiquement
```

Ce que fait ce code : le contenu de la scène est le même que dans l’exemple précédent, sauf que l’appel contient `out_path="clips/demo.mp4"` — la sortie atterrit directement dans `demo.mp4` sous le sous-répertoire `clips/`, et `clips/` est créé automatiquement s’il n’existe pas.

La vidéo intégrée à la page est ce fichier lui-même (finalement publié selon la convention de nommage sous `assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> Remarque :
>
> - Lorsque `out_path` n’est pas passé, l’écriture se fait par défaut dans `~/Downloads/output.mp4`, et il est facile de remplir accidentellement le répertoire des téléchargements du bureau — il vaut mieux donner explicitement un chemin à chaque fois.
> - Dans une scène à plusieurs fenêtres, la deuxième fenêtre écrit `xxx_part2.mp4` ; évitez qu’elle entre en conflit avec un nom de fichier que vous avez fourni.

#### Exemple : `fps` (fréquence d’images configurable)

La même scène demande `fps=30` et `fps=60` et enregistre un clip à chaque fois : **les deux clips sont produits à la fréquence demandée** — 30 fps donne 57 images et 60 fps en donne 114, pour une durée de 1,90 s dans les deux cas. La grille d’images (`ce_frame_count`) suit aussi cette fréquence, donc l’avancement de `scene.time` et le rythme de l’animation suivent la fréquence d’images ; il ne s’agit pas d’un ralenti ou d’une accélération du film à 60 fps.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   # fréquence demandée : 30 produit réellement 30 fps (moitié du nombre d’images de 60 fps)

    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée “self” à la fenêtre RTM nommée “win”
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # afficher la fréquence demandée à l’écran
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # carré bleu
        self.add(label)   # placer l’étiquette dans la scène
        win.play(Create(sq), run_time=0.8)   # dessiner le carré
        win.play(sq.animate.scale(1.2), run_time=0.6)   # agrandir le carré
        win.play(Wait(0.5))   # attendre 0,5 s
        win.close()   # fermer la fenêtre RTM


class FpsDemo60(FpsDemo):
    FPS = 60   # même scène, demande 60 fps


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   # fps=30 : produire à 30 fps (la grille d’images passe aussi à 30)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   # fps=60 : même scène, 114 images
```

Ce que fait ce code : les deux clips ne diffèrent que par `fps=30` / `fps=60` dans l’appel (la scène se contente d’afficher le nombre sur l’étiquette). Toute la différence est sur la ligne de temps : le clip à 30 fps ne fait que 57 images en 1,90 s, celui à 60 fps en fait 114, et l’action se déroule à la même vitesse à l’écran.

30 fps (1920×1080, 57 images) :

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps (1920×1080, 114 images) :

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> Remarque : un entier hors matrice (par exemple 75) est tout de même rendu, avec seulement une ligne `[rtm] 75 fps is outside the tested rates ...` ; une valeur non entière, <1 ou >240 lève `OutputFormatError`, et n’est pas silencieusement ramenée à 60.

#### Exemple : `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (sans clip)

Ces cinq paramètres changent « s’il faut enregistrer, où enregistrer, s’il faut écraser, s’il faut conserver le répertoire temporaire, s’il faut parler » ; le contenu de l’image est exactement le même (il se peut même qu’aucune vidéo ne soit produite), donc seuls le code et la sortie mesurée sont donnés, sans vidéo. La sonde ci-dessous se trouve dans le script de démonstration ; exécutez `python 05-RTM-Record-and-Window-Options.py probes` pour la reproduire :

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only : compter uniquement les images, sans capture ni fichier
    print("count_only return value: ", result)   # out_path est renvoyé comme d’habitude, mais le fichier n’est pas sur le disque
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment : exporter un répertoire BMP par plage d’images, pas un MP4
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False : conserver la sortie transitoire de cette exécution
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False : erreur si la cible existe déjà
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError : la cible existe déjà
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False : ne pas afficher les lignes de progression
```

Sortie mesurée (dans l’ordre) :

| Paramètre | Comportement mesuré |
| --- | --- |
| `count_only=True` | affiche `[FastRecord] Count: 114 frames`, n’écrit aucun fichier ; `files` dans la valeur de retour est une liste vide |
| `segment=(0, 30)` | affiche `[FastRecord] BMP mode (0, 30)` et `[FastRecord] BMP: 30 frames in ...` ; le répertoire contient `frame_000000.bmp` ~ `frame_000029.bmp` |
| `cleanup=False` | la sortie transitoire de cette exécution reste sur place (par défaut, seule elle est supprimée ; les caches partagés survivent toujours) |
| `overwrite=False` | lorsque la cible existe déjà, lève `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` |
| `verbose=False` | n’affiche pas les lignes de progression comme `[record] window #1 -> ...` / `[FastRecord] ...` |

> Remarque :
>
> - `segment` exporte une **séquence BMP** (non compressée, consomme beaucoup d’espace disque) ; utilisez-la pour vous connecter à une chaîne d’outils image par image ; si vous voulez seulement savoir « combien d’images cette animation contient », utilisez `count_only=True`, qui est le plus rapide.
> - La protection de `overwrite=False` ne regarde que l’existence du fichier, elle ne compare pas le contenu — elle est bien adaptée pour éviter les écrasements dans les scripts par lots.

### `record_scene(...)` (enregistrement en direct avec fenêtre visible)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `scene` | classe `Scene` / instance / callable sans argument | —(requis) | la scène à exécuter, les trois formes sont identiques à `fast_record_scene` |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | le chemin du fichier `.mp4` de sortie, identique à ci-dessus |
| `fps` | `int \| None` | `None` → fréquence d’images de la fenêtre elle-même (60 par défaut) | fréquence d’images de capture, tout entier de 1 à 240 ; une fréquence non testée n’avertit qu’une fois |
| `overwrite` | `bool` | `True` | identique à `fast_record_scene` |
| `cleanup` | `bool` | `True` | identique à `fast_record_scene` |
| `verbose` | `bool` | `True` | identique à `fast_record_scene` |
| `encoder` etc. | — | voir « Paramètres d’encodeur » | identique à `fast_record_scene` (le pipeline en direct envoie lui aussi directement à ffmpeg) |

La seule différence avec `fast_record_scene` est une chose : **la fenêtre doit être visible** ; l’animation est lue en temps réel et un thread en arrière-plan capture l’écran pendant qu’on regarde (sous le capot, c’est `win.start_record(...)` … `win.stop_record()`). Cela convient aux situations où vous effectuez le rendu tout en le montrant à quelqu’un ; pour la production de clips par lots, `fast_record_scene` est bien plus rapide.

#### Exemple : `record_scene`

La même animation passe par l’enregistrement en direct : une fenêtre visible s’affiche, elle est lue jusqu’au bout selon l’horloge murale, et un thread en arrière-plan capture l’écran et compose un mp4.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée “self” à la fenêtre RTM nommée “win”
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # enregistrement en direct : la fenêtre est visible
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # carré bleu
        self.add(label)   # placer l’étiquette dans la scène
        win.play(Create(sq), run_time=0.8)   # dessiner le carré
        win.play(sq.animate.scale(1.2), run_time=0.6)   # agrandir le carré
        win.play(Wait(0.5))   # attendre 0,5 s
        win.close()   # fermer la fenêtre RTM


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # enregistrement en direct avec fenêtre visible : afficher une fenêtre, exécuter en temps réel
```

Ce que fait ce code : le contenu de la scène est le même qu’avant (l’étiquette est remplacée par `record_scene = live window`), mais l’enregistrement passe par `record_scene` — vous verrez la fenêtre s’afficher réellement et jouer l’animation jusqu’au bout, la console affiche `[Record] Recording to ... at 60 fps`, et à la fin elle rapporte `Captured N frames in X.Xs (... fps), encoding ...`.

La durée de la vidéo de sortie correspond à la lecture réelle.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> Remarque : le **nombre d’images de l’enregistrement en direct n’est pas garanti de s’aligner sur le rendu hors ligne** — il se base sur l’horloge murale (y compris le démarrage et la finalisation de la fenêtre), et la vitesse de capture est aussi limitée par les performances de la machine (sur cette machine, mesurée à environ 6,5 images/seconde de capture ; le clip est réarrangé à 60 fps selon la durée réelle, donc l’image est un peu saccadée mais le rythme est correct : 130 images / 2,17 s, contre 114 images / 1,90 s hors ligne).
>
> Pour une sortie reproductible au niveau de l’image, utilisez `fast_record_scene`.

### Paramètres d’encodeur (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

Les deux fonctions d’enregistrement acceptent le même jeu de paramètres d’encodage, et leurs valeurs par défaut sont à l’origine de toutes les données et de tous les clips de la documentation : **x264 `-crf 18 -preset fast`**. Lorsqu’aucun n’est passé, la commande ffmpeg est identique octet pour octet à la précédente.

| Paramètre | Variable d’environnement | Défaut | Description |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | tout encodeur H.264 de ffmpeg : `h264_vaapi` (iGPU/dGPU Linux), `h264_nvenc` (NVIDIA), `h264_qsv` (Intel QSV), `h264_videotoolbox` (macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | qualité 0–51 (plus petit = meilleur) : CRF de x264, CQ de NVENC, QP de VAAPI, global_quality de QSV. Avec un encodeur matériel, il remplace le débit |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | palier de vitesse x264 / NVENC (`ultrafast` … `veryslow`) ; ignoré par les encodeurs qui n’ont pas cette option |
| `bitrate` | `RTM_VIDEO_BITRATE` | `12M` par défaut en matériel | utiliser le débit plutôt que la qualité ; `-bufsize` vaut 2 fois le débit |
| `threads` | — | choisi par l’encodeur | limiter le nombre de threads d’encodage ; en parallèle avec `jobs=N`, calculé automatiquement selon `(cpu - jobs) / jobs` |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | premier `/dev/dri/renderD*` | nœud de rendu de `*_vaapi` ; s’il n’y en a pas sur la machine, lève `ValueError` et suggère de revenir à `libx264` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # encodage matériel Linux
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   # temps réel NVIDIA
```

Mesuré (iGPU Intel Arc, 1080p60, image changeant à chaque frame) : `h264_vaapi` encode une image en **5,3 ms**, x264 à qualité équivalente demande **14,2 ms**, soit 6 fois moins de temps CPU (PSNR 47 dB par rapport à la source avec `crf=20`). Mais une scène RTM unique est généralement limitée d’abord par le rendu, donc l’encodage matériel économise surtout du CPU et libère des cœurs pour `jobs=N` ; par défaut, c’est toujours x264, et les clips et mesures existants ne changent pas.

> VAAPI nécessite le pilote iHD d’Intel installé sur le système (`intel-media-driver`), sinon ffmpeg signale `Failed to initialise VAAPI connection`. Lorsque l’encodeur n’est pas disponible, c’est l’erreur de ffmpeg lui-même qui remonte (`Unknown encoder ...`) ; **aucun repli silencieux vers x264**.

### macOS : VideoToolbox (par défaut)

Sous macOS, l’enregistrement hors ligne **ne passe plus par le pipeline ffmpeg par défaut** : les images sont confiées directement par le GPU à VideoToolbox (AVAssetWriter), sans relecture 1080p ni pipeline ; l’enregistrement caché saute en même temps la présentation de la fenêtre (`RTM_NO_PRESENT`, activé par défaut sous macOS). Mesuré sur M4 (1080p60, 240 images, 5 fois) :

| Scène | CE 0.21 | RTM défaut (VT) | pipe forcé (`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 ms/image | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** revient au pipeline x264 ; les « Paramètres d’encodeur » ci-dessus ne s’appliquent qu’au pipeline et n’ont aucun effet sur VT.
- **`RTM_VT_BITRATE`** (défaut `12000000`) définit le débit cible du moteur multimédia.
- Si la build ne contient pas `Vulkan_VTStart` (ancienne dylib) ou si la machine n’a pas d’encodeur matériel, **repli automatique** vers le pipeline, sans erreur.
- Contrôle de régression : `python scripts/bench/mac_vt_verify.py` (maintien figé de 240 images, framemd5 identique avec/sans présentation, pipe identique octet pour octet).

### Interrupteurs d’exécution (diagnostic / couche d’images fixes / invite de compilation)

Ces interrupteurs n’entrent pas dans la signature des fonctions : définissez directement les variables d’environnement ; une valeur non vide les active :

| Variable d’environnement | Défaut | Rôle |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | non défini | non vide : imprime une ligne de statistiques à la fin de chaque `play` (voir ci-dessous) |
| `RTM_NO_STATIC_LAYER` | non défini (couche d’images fixes active) | non vide : désactive la couche d’images fixes et redessine tout à chaque image |
| `RTM_NO_PRESENT` | activé automatiquement en enregistrement caché + macOS | `1` / `0` force l’activation ou la désactivation (sous X11 et Windows, pas de forçage par défaut) |
| `RTM_WAIT_POPUP` | `1` | `0` : désactive la fenêtre d’attente de compilation des formules |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | délai avant l’apparition de la fenêtre d’attente (secondes) |
| `RTM_WAIT_ICON` | `wait.ico` intégré | icône personnalisée de la fenêtre d’attente |
| `RTM_LANG` | suit le système | langue de la fenêtre d’attente : `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1` : une ligne par `play`

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| Champ | Signification |
| --- | --- |
| `240f` / `1.79s` | nombre d’images et temps mural de ce `play` |
| `static=on` / `off` | la couche d’images fixes a-t-elle pris effet pendant ce segment |
| `mesh=0v` | nombre de sommets du plus grand lot de maillage 3D de ce segment |
| `tex_uploads` | nombre de textures nouvellement téléversées pendant ce segment |
| `post=off` | le halo / le mappage de tons (`set_post`) est-il activé |

C’est le moyen le plus direct de localiser « quel segment est lent » : regardez `static` si le rendu est lent, `tex_uploads` si les textures changent souvent, et `mesh` pour une scène 3D.

#### Couche d’images fixes (active par défaut, `RTM_NO_STATIC_LAYER` la désactive)

Dans l’enregistrement hors ligne caché (`fast_record_scene`, `hidden=True` par défaut), dès qu’un `play` peut prouver qu’une partie **ne changera pas** (pas d’updater, pas de maillage 3D, pas de caméra personnalisée / image de caméra), RTM la cuit en une seule image et ne redessine ensuite à chaque image que les mobjects qui bougent. `static=on` dans `RTM_DIAGNOSTICS` indique qu’elle fonctionne.

**Ce qui est cuit est toujours « ce qui précède la première racine mobile »** : la couche d’images fixes est dessinée une fois comme arrière-plan, donc un objet statique placé derrière un objet mobile (par exemple un panneau de titre posé sur l’animation) n’entre pas dans la cuisson et reste dessiné ensuite dans l’ordre d’origine — cela correspond à la règle des suffixes `static_mobjects` de ManimCE. `static=off` peut aussi simplement signifier qu’il n’y a pas un tel préfixe statique.

Référence static sur cette machine (1200 carrés + 8 étiquettes + un carré en rotation, 240 images) : **15 ms/image**, et **70 ms/image** après désactivation avec `RTM_NO_STATIC_LAYER=1`.

> Activer ou désactiver **n’est pas identique octet pour octet** : en comparant image par image avec un encodage sans perte (`encoder="ffv1"`), environ **0,15 %** des pixels diffèrent sur cette scène (écart maximal d’environ 20 niveaux), tous situés là où « le bord antialiasé d’un objet mobile recouvre le bord antialiasé d’un objet statique » — la couche d’images fixes résout d’abord le contenu statique en une image puis le compose, et l’ordre de ces deux couches AA ne peut pas être reproduit. Le `static_image` de ManimCE fait de même, donc ce n’est pas un écart propre à RTM. Le md5 du `mp4` diffère globalement parce que l’encodeur propage ce résidu, donc ne l’utilisez pas comme mesure de la différence de rendu. Pour reproduire strictement un fichier existant, réenregistrez avec `RTM_NO_STATIC_LAYER=1`.

### `MLWindow(w, h, hidden, device)` (fenêtre et image)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | largeur de sortie (pixels). Tout nombre pair de 320 à 7680 est accepté ; un nombre impair, <320, >7680 ou une surface >33,2 Mpx lève `OutputFormatError` |
| `h` | `int \| None` | `None` → 1080 | hauteur de sortie, idem ci-dessus ; `w*h` détermine `config.frame_width = frame_height * w / h` |
| `fps` | `int \| None` | `None` → 60 | fréquence d’images de sortie, entier de 1 à 240 (paramètre nommé) |
| `hidden` | `bool \| None` | `None` → suit l’attribut de classe `_hidden_default` | **Peut recevoir** `True` (construire comme fenêtre cachée) / `False` / `None` (suivre le défaut). Généralement non passé directement : `fast_record_scene(hidden=...)` l’a déjà défini pour vous |
| `device` | `int \| str \| None` | `None` → automatique | quelle carte graphique utiliser, voir « Choix de la carte graphique » ci-dessous |

#### Choix de la carte graphique (`device` / `RTM_VULKAN_DEVICE`)

Par défaut, **la carte discrète est privilégiée** : sur une machine à graphiques hybrides, RTM ne prend plus silencieusement la première carte énumérée (souvent l’iGPU). À l’initialisation de la fenêtre, la carte réellement utilisée est imprimée :

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| Forme | Signification |
| --- | --- |
| non passé / `None` / `"auto"` | privilégier `discrete`, sinon l’appareil avec le plus de mémoire vidéo |
| `0`, `1` … | indice de `vkEnumeratePhysicalDevices` |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | l’appareil de ce type avec le plus de mémoire vidéo |
| `"5080"`, `"nvidia"`, `"radeon"` | **sous-chaîne insensible à la casse** du nom de l’appareil |

`MLWindow`, `fast_record_scene`, `record_scene` et `FrameServer` acceptent tous `device=`, et vous pouvez aussi définir directement la variable d’environnement `RTM_VULKAN_DEVICE`. **Si aucune correspondance n’est trouvée, tous les appareils sont listés et une erreur est levée** ; RTM ne change pas silencieusement de carte :

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # par nom
MLWindow(1920, 1080, device=0)                          # par indice
record_scene(MyScene, "live.mp4", device="discrete")    # par type
```

**Spécifications de sortie** : par défaut `1920×1080@60` (`SUPPORTED_WIDTH/HEIGHT/FPS` ne sont que des valeurs par défaut, pas des limites). La taille et la fréquence demandées sont appliquées telles quelles ; la validation est centralisée dans `real_time_manim/output_format.py` : côté pair de 320 à 7680 px, surface ≤ 33,2 Mpx, fréquence entière de 1 à 240 ; une combinaison légale hors matrice imprime une ligne d’indication, et une valeur aberrante lève `OutputFormatError` en nommant la règle. Hors 16:9, `config.frame_width` suit le rapport d’aspect en pixels (`8 * w / h`), donc les positions de `to_edge`/`to_corner` correspondent à ManimCE.

Une fois la fenêtre créée, `win.scene = self` y lie la scène manim, `win.play(...)` pilote la lecture, et `win.close()` effectue la finalisation (lorsque **la fenêtre est enveloppée par l’assistant d’enregistrement**, elle termine aussi l’encodage au passage : `record._AutoRecord` exécute `_finish_fast_record()` / `stop_record()` avant le vrai `MLWindow.close()`, voir la section `enable_fast_record` de cette page).

#### Exemple : `w` / `h` / `hidden` (un groupe de paramètres fortement liés)

Les deux clips demandent chacun une taille (960×540 / 1080×1080), et la sortie fait exactement ces tailles — la fenêtre ne participe plus à la détermination de la taille de sortie, et la visibilité n’affecte que l’apparition ou non d’une fenêtre sur le bureau. Le segment 1:1 démontre aussi la nouvelle règle de rapport d’aspect : `frame_width` devient 8, et le centrage ainsi que la position de `to_edge(UP)` correspondent à ManimCE.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   # paramètres de fenêtre : taille + caractère caché
    W, H = 960, 540   # taille de fenêtre : produite exactement comme demandé (côté pair, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # créer une fenêtre RTM : “w” / “h” sont exactement ces deux paramètres
        win.scene = self   # lier la fenêtre manim nommée “self” à la fenêtre RTM nommée “win”
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # afficher ce jeu de paramètres de fenêtre à l’écran
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # carré bleu
        self.add(label)   # placer l’étiquette dans la scène
        win.play(Create(sq), run_time=0.8)   # dessiner le carré
        win.play(sq.animate.scale(1.2), run_time=0.6)   # agrandir le carré
        win.play(Wait(0.5))   # attendre 0,5 s
        win.close()   # fermer la fenêtre RTM


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   # passer en 1:1 : la largeur de l’image suit le rapport d’aspect en pixels (frame_width = 8 * w / h)
    W, H = 1080, 1080   # sortie carrée : to_edge(UP) / le centrage correspondent toujours à ManimCE


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   # hidden=True : la fenêtre ne s’affiche jamais (à utiliser pour les tailles qui ne tiennent pas à l’écran)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   # sortie 1:1 : la position des éléments centrés dépend de frame_width
```

Ce que fait ce code : `MLWindowDemo` demande `MLWindow(1920, 1080)` et `MLWindowBig` demande `MLWindow(1080, 1080)` ; les deux segments utilisent `hidden=True` (hors ligne à pleine vitesse, sans fenêtre), et l’étiquette inscrit la taille demandée à l’écran.

960×540 (16:9) :

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080 (1:1, `frame_width` = 8) :

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> Remarque :
>
> - La taille d’une fenêtre visible (`hidden=False`) est déterminée par le gestionnaire de fenêtres : une taille qui ne tient pas à l’écran est réécrite par lui, et l’enregistrement la remet à l’échelle de la taille demandée d’après la taille réelle du drawable ; pour une grande taille exacte, utilisez `hidden=True`.
> - Avec `hidden=False`, la fenêtre prend le focus, et elle se ferme automatiquement après l’enregistrement.

### `MLWindow.set_post(...)` (halo / mappage de tons)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

Active la passe de post-traitement native pour cette fenêtre. Tout est optionnel ; un paramètre omis conserve sa valeur actuelle.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` saute la copie et toutes les passes de post-traitement ; l’image est alors exactement celle du chemin sans post-traitement |
| `bloom` | `float` | `0.6` | quantité de hautes lumières floues ajoutée (`0` désactive le halo) |
| `threshold` | `float` | `0.82` | luminance au-dessus de laquelle un pixel alimente la passe des hautes lumières |
| `knee` | `float` | `0.12` | largeur du genou doux autour de `threshold` |
| `exposure` | `float` | `1.0` | multiplicateur avant la courbe de tonalité |
| `radius` | `float` | `1.6` | rayon de flou en texels de demi-résolution |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` ou `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

Remarques :

- La passe s’exécute après la résolution de la scène et avant la capture/affichage, donc `win.screenshot(...)`, `fast_record_scene` et `record_scene` l’incluent tous.
- `set_post(bloom=0, tonemap="none")` est identique au pixel près à la désactivation du post-traitement.
- `tonemap="aces"` est un véritable étalonnage (le blanc 255 devient ~204 et les tons moyens remontent). Compensez avec `exposure` lorsque vous l’utilisez sur une scène déjà lumineuse ; `"none"` laisse l’image de base intacte et ajoute seulement le halo.
- Le coût est une copie en pleine résolution plus des passes en quart de résolution ; mesuré en 1080p, il reste dans le bruit du temps par image.
- Sans code : `RTM_POST=1` (ou `RTM_POST=aces`) l’active pour chaque fenêtre ; `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS` et `RTM_POST_TONEMAP` remplacent les valeurs.

### `MLWindow.enable_fast_record(...)` (le point d’entrée d’enregistrement de bas niveau)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `path` | `str` | —(requis) | le chemin de sortie MP4 (mode pipe), ou le répertoire d’images BMP en mode `segment` |
| `fps` | `int \| None` | `None` → 60 | fréquence d’images ; entier de 1 à 240, une ligne d’indication est imprimée hors matrice |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → mode répertoire BMP |
| `hidden` | `bool` | `True` | masquer la fenêtre (sous win32 `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | compter uniquement les images : sans capture, sans rendu GPU |

Dans `fast_record_scene`, c’est exactement ce qui est appelé après la création d’un `MLWindow` ; **la finalisation de l’encodage est effectuée par le `close` enveloppé par le `record._AutoRecord` installé par `fast_record_scene` / `record_scene`, qui appelle d’abord `_finish_fast_record()` (ou `stop_record()`), puis exécute le vrai `MLWindow.close()`** (`record.py:181-186`, `window/recording.py:217-221`).

Pour un usage courant, `fast_record_scene` suffit ; n’utilisez cette couche que lorsque vous devez contrôler directement la fenêtre. L’équivalent bas niveau de l’enregistrement en direct est `win.start_record(path, fps=60)` … `win.stop_record()` (c’est cette paire qu’utilise `record_scene`).

Cette section n’a pas de clip : chacun de ses paramètres partage le nom et la signification de `fast_record_scene`, et l’effet à l’écran se trouve dans les exemples correspondants ci-dessus.

> Remarque : utiliser directement cette couche signifie que vous êtes responsable de la finalisation — `MLWindow.close()` lui-même **n’effectue aucune finalisation d’encodage d’enregistrement**, et **appeler `enable_fast_record(...)` + `win.close()` à la main ne termine pas l’encodage** ; vous devez appeler le `win._finish_fast_record()` interne (API interne, non nécessaire dans les scènes normales). Si vous l’oubliez (en passant par `fast_record_scene`, cela signifie oublier `win.close()`), le pipe ffmpeg n’est pas fermé, et la vidéo est incomplète / n’existe pas.
>
> De plus, les noms de fichiers BMP écrits en mode `segment` commencent à `frame_000000.bmp` ; triez-les selon vos besoins.

**Résumé** : trois choses produisent un clip — passer la scène à `fast_record_scene` (ou `record_scene` si vous voulez une fenêtre visible), donner le fichier à `out_path`, et définir le format (largeur, hauteur, fréquence d’images) avec `MLWindow(w, h, fps=...)` ou les `width=`/`height=`/`fps=` de la fonction d’enregistrement ; abandonnez toutes les autres habitudes de `config`/ligne de commande.

La couleur d’arrière-plan est la seule clé de `config` câblée, voir [01-Qualité-et-sortie](01-Qualité-et-sortie.md).

État des clips : `scene_forms` 342 images / 5,70 s, `out_path` 114 images / 1,90 s, `fps-30` 57 images / 1,90 s (30 fps), `fps-60` 114 images / 1,90 s, `mlwindow-540` et `mlwindow-1080` 114 images / 1,90 s chacun ; `record_scene` 130 images / 2,17 s. Les images des deux clips fps sont alignées image par image, seul le nombre d’images diffère — c’est précisément la preuve que la fréquence d’images est réellement prise en compte.

---

Voir aussi : [01-Qualité-et-Sortie](01-Qualité-et-sortie.md) | [03-Chemins-et-Fenêtres](03-Chemins-et-fenêtres.md) | [04-Aide-mémoire-CLI-ManimCE](04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM.md)
