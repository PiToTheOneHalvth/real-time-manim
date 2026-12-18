# Chemins et fenêtres

Dans `config`, les clés qui régissent le **chemin de sortie** (le lot de modèles de répertoires autour de `media_dir`) et la **fenêtre** (position/taille/plein écran de la fenêtre d'aperçu OpenGL) **ne sont absolument pas prises en compte pour le chemin du clip final** dans RTM : la sortie de RTM est exactement l'unique chemin de fichier que vous fournissez (`out_path`), et la fenêtre est régie par `MLWindow(w, h, hidden)`.

**Exception** : `tex_dir` / `text_dir` / `assets_dir` prennent toujours effet pour les **produits intermédiaires** (le répertoire de compilation LaTeX/Typst, le svg de `Text`, le répertoire de recherche des images/audios), et `tex_template` / `tex_template_file` prennent réellement effet (mesuré le 2026-10-17, voir le tableau ci-dessous).

Tout ce que vous voulez faire est possible, seul le point d'entrée a changé — pour la correspondance, voir l'exemple à la fin de cette page, et pour le détail des paramètres, voir [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md).

## Paramètres

### Clés de chemin de sortie de `config` (aide-mémoire C ; le clip final n'est pas pris en compte, les produits intermédiaires utilisent `tex_dir` / `text_dir` / `assets_dir`)

**Ce que cela fait** : dans ManimCE, ce lot de clés assemble des modèles de répertoires comme `media/videos/...` et `media/Tex` ; le **clip final** de RTM ne passe pas par ce modèle — le produit est un fichier unique, `out_path` (plus un répertoire manim `media/` temporaire qui est nettoyé automatiquement après l'enregistrement).

Mais le propre pipeline LaTeX / Text / image de manim tourne toujours, et les clés de répertoire qu'il lit prennent toujours effet.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `media_dir` | `str` | `./media` | sans effet pour le clip final : le modèle de répertoire racine de sortie est inutile, RTM reçoit directement le chemin de fichier `out_path`. Mais `tex_dir` / `text_dir` sont par défaut ses sous-répertoires, donc le changer déplace aussi les produits intermédiaires LaTeX / Text ; notez également que l'assistant de nettoyage `util.clear_media()` ne supprime que `<cwd>/media` (`real_time_manim/util.py:144-166`) et **ne suit pas** `config.media_dir` |
| `video_dir` | `str` | `{media_dir}/videos/{module_name}/{quality}` | sans effet : idem ci-dessus |
| `sections_dir` | `str` | `{video_dir}/sections` | sans effet : pour une sortie par sections, découpez en scènes et enregistrez-les séparément |
| `images_dir` | `str` | `{media_dir}/images/{module_name}` | sans effet |
| `partial_movie_dir` | `str` | `{video_dir}/partial_movie_files/{scene_name}` | sans effet : RTM n'a pas de cache partiel et ne générera pas de films partiels |
| `tex_dir` | `str` | `{media_dir}/Tex` | **prend effet pour les produits intermédiaires** : le répertoire de compilation LaTeX/Typst est exactement `config.get_dir("tex_dir")` (`manim/utils/tex_file_writing.py:105,202,277`, `manim/utils/typst_file_writing.py:84`) ; le changer déplace les fichiers intermédiaires `.tex`/`.svg` (mesuré le 2026-10-17 : après l'avoir réglé sur un répertoire temporaire, les `.tex`/`.svg` de `Tex('a + b')` y sont bien arrivés) ; **seul le chemin de sortie du clip final est sans effet** (RTM n'utilise que `out_path`). Par défaut, il se trouve sous `media/` ; le `cleanup` de l'enregistreur ne le supprime jamais (utilisez `clear_tex_cache()` pour effacer le cache LaTeX) |
| `text_dir` | `str` | `{media_dir}/texts` | **prend effet pour les produits intermédiaires** : le répertoire de cache svg de `Text` est exactement `config.get_dir("text_dir")` (`manim/mobject/text/text_mobject.py:841,1388` ; mesuré le 2026-10-17, `Text('hello rtm')` est arrivé dans le répertoire modifié), idem ci-dessus |
| `log_dir` | `str` | `{media_dir}/logs` | sans effet : RTM n'écrit pas de fichiers journaux, la sortie va au terminal |
| `assets_dir` | `str` | `./` | **prend effet pour le répertoire de recherche** : `get_full_raster_image_path` / `get_full_svg_image_path` (`manim/utils/images.py:27-38`, audio `manim/utils/sounds.py:24` de même) traitent `config.get_dir("assets_dir")` comme l'un des répertoires de recherche par défaut — il essaie d'abord le chemin relatif que vous fournissez tel quel, puis essaie un fichier du même nom sous `assets_dir` (mesuré le 2026-10-17 : après l'avoir changé, un png du même nom dans le nouveau répertoire a pu être trouvé par `ImageMobject`). **Seul le chemin de sortie du clip final est sans effet** |
| `input_file` | `str \| Path` | — | sans effet : RTM n'a pas de concept de « script en cours de rendu » |
| `scene_names` | `list[str]` | `[]` | sans effet : quelle scène rendre = quel `fast_record_scene` vous appelez dans votre propre script |
| `custom_folders` | `str` | `False` | sans effet (la structure de répertoires personnalisée échoue avec `media_dir`) |
| `tex_template` | `TexTemplate` | modèle par défaut | **prend réellement effet** : `config.tex_template` est un véritable objet `TexTemplate` (mesuré le 2026-10-17, `type(...) == TexTemplate`, `hasattr(..., "add_to_preamble") == True`), et RTM passe par le pipeline LaTeX propre à manim (`manim/utils/tex_file_writing.py:56-57,98-99` lit directement `config["tex_template"]`) — mesuré : après l'ajout d'une ligne de commentaire personnalisée au modèle, le `.tex` écrit contient cette ligne |
| `tex_template_file` | `Path` | `""` | **prend réellement effet** : le getter de `tex_template` fait `TexTemplate.from_file(...)` lorsque cette clé n'est pas vide (`manim/_config/utils.py:1811-1820`) ; la définir équivaut à remplacer tout le modèle |
| `plugins` | `list[str]` | `[]` | sans effet : les plugins sont chargés par la ligne de commande manim, et RTM ne passe pas par la ligne de commande |
| `log_to_file` | `bool` | `False` | sans effet |
| `ffmpeg_loglevel` | `str` | `ERROR` | sans effet : RTM démarre ffmpeg lui-même (stderr est directement jeté), cette clé ne peut pas l'atteindre |
| `notify_outdated_version` | `bool` | `True` | sans effet |
| `no_latex_cleanup` | `bool` | `False` | sans effet : le `cleanup` de RTM ne supprime que la sortie transitoire de cette exécution, jamais `media/Tex` ; utilisez `clear_tex_cache()` pour supprimer les intermédiaires LaTeX |
| `preview_command` | `str` | `""` | sans effet : après le rendu, ouvrez votre propre lecteur pour regarder |

> Remarque :
>
> - Le piège le plus courant : « ranger » le fichier de sortie dans le modèle `media_dir` puis chercher `media/videos/xxx/1080p60/` — RTM ne générera tout simplement pas ce chemin ; le fichier est exactement là où votre `out_path` l'indique (les sous-répertoires inexistants sont créés automatiquement).
> - Le `cleanup` de RTM ne supprime que la sortie transitoire de cette exécution ; les caches partagés `media/Tex` et `media/texts` restent en place.

### Clés de fenêtre de `config` (aide-mémoire D, toutes sans effet)

**Ce que cela fait** : dans ManimCE, ce lot de clés configure la fenêtre d'aperçu OpenGL (position, taille, plein écran, commutateurs de débogage) ; la fenêtre de RTM est créée par `MLWindow(w, h, hidden, fps=)`, et la taille/fréquence d'images est exactement celle donnée ici (par défaut 1920×1080@60, tout nombre pair de 320 à 7680 px, tout entier de 1 à 240 fps) ; ce lot de clés lui-même n'est pas câblé.

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `enable_gui` | `bool` | `False` | sans effet (le panneau de contrôle DearPyGUI ; RTM ne l'a pas) |
| `gui_location` | `tuple[int,...]` | `(0,0)` | sans effet |
| `fullscreen` | `bool` | `False` | sans effet : la sortie enregistrée est toujours une image 1920×1080, que la fenêtre soit ou non en plein écran |
| `window_position` | `str` | `UR` | sans effet : RTM ne gère pas la position de la fenêtre (la position d'apparition suit le système) |
| `window_size` | `str \| tuple` | `default` | sans effet : la taille de fenêtre = les deux paramètres de `MLWindow(w, h)` (par défaut 1920×1080, tout nombre pair de 320 à 7680) |
| `window_monitor` | `int` | `0` | sans effet (sur quel moniteur effectuer le rendu) |
| `force_window` | `bool` | `False` | sans effet : pour ouvrir une fenêtre, utilisez `fast_record_scene(hidden=False)` ou `record_scene` |
| `enable_wireframe` | `bool` | `False` | sans effet (débogage en mode filaire) |
| `use_projection_fill_shaders` | `bool` | `False` | sans effet (commutateur de compatibilité des shaders OpenGL ; RTM utilise son propre pipeline de rendu) |
| `use_projection_stroke_shaders` | `bool` | `False` | sans effet (idem ci-dessus) |
| `media_embed` | `bool \| None` | `False` | sans effet (vidéo intégrée Jupyter) |
| `media_width` | `str` | `60%` | sans effet (idem ci-dessus) |

> Remarque : `hidden` est le seul commutateur de visibilité d'une fenêtre RTM (un paramètre de constructeur ou `fast_record_scene(hidden=...)`) ; il influe uniquement sur l'apparition ou non d'une fenêtre sur **votre bureau** — le contenu vidéo enregistré est exactement le même — cela fait l'objet d'une comparaison de clips, voir l'exemple `MLWindow` dans [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md).

### Correspondance côté RTM : les chemins vont dans `out_path`, les fenêtres dans `MLWindow`

| Ce que vous voulez faire | Utiliser dans RTM | Voir |
| --- | --- | --- |
| Spécifier le fichier de sortie | `fast_record_scene(..., out_path="my.mp4")` | l'exemple `out_path` dans [05](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md) |
| Sortir dans un sous-répertoire | `out_path="clips/my.mp4"` (répertoire créé automatiquement) | idem ci-dessus |
| Taille de la fenêtre | `MLWindow(w, h)` (par défaut 1920×1080, tout nombre pair de 320 à 7680) | l'exemple `MLWindow` dans [05](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md) |
| Visibilité de la fenêtre | `fast_record_scene(..., hidden=...)` | idem ci-dessus |
| Regarder pendant le rendu / enregistrement en direct | `record_scene(...)` | l'exemple `record_scene` dans [05](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md) |
| Conserver le répertoire temporaire manim | `fast_record_scene(..., cleanup=False)` | [05](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md) |

#### Exemple : correspondance config -> RTM

Cet exemple ne démontre pas un paramètre unique ; il anime plutôt à l'écran la relation de « qui est aux commandes » des deux tableaux ci-dessus : une ligne pour la clé `config`, une ligne pour le véritable point d'entrée de RTM.

```python
from real_time_manim import Scene, Text, MathTex, VGroup, ORANGE, GREY_B, UP, DOWN, LEFT, RIGHT, Write, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

def arrow_row(left, right, font_size=30, color=GREY_B):
    # left/right stay in Text's code font; the arrow uses MathTex(r"\to"), auto-routed to Typst (no LaTeX needed)
    return VGroup(
        Text(left, font_size=font_size, color=color),
        MathTex(r"\to", font_size=font_size, color=color),
        Text(right, font_size=font_size, color=color),
    ).arrange(RIGHT, buff=0.35)


class ConfigToRtmDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        title = arrow_row("config", "RTM", font_size=42, color=ORANGE).to_edge(UP, buff=0.7)   # title line
        rows = VGroup(
            arrow_row("media_dir / video_dir", "out_path = my.mp4"),
            arrow_row("window_size / window_position", "MLWindow(w, h)"),
            arrow_row("fullscreen / force_window", "hidden"),
            arrow_row("preview", "hidden=False"),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).next_to(title, DOWN, buff=0.8)   # disposer les quatre lignes
        self.add(title)   # placer le titre dans la scène
        win.play(Write(title), run_time=1.3)   # écrire le titre
        for row in rows:   # faire apparaître les lignes de correspondance une à une à l'écran
            win.play(FadeIn(row, shift=UP * 0.15), run_time=0.9)   # faire apparaître une ligne en fondu
        win.play(Wait(1.6))   # attendre 0,1.6 s
        win.close()   # fermer la fenêtre RTM
```

Ce que fait ce code : il écrit d'abord le titre « config → RTM », puis fait apparaître en fondu les quatre lignes de correspondance une à une (les textes gauche/droite gardent la police de code de `Text`, la flèche centrale utilise `MathTex(r"\to")`, que RTM route automatiquement vers son Typst intégré, sans installer LaTeX) :

- les modèles de répertoires deviennent `out_path` ;
- la taille/position de la fenêtre devient `MLWindow(w, h)` ;
- le plein écran/l'ouverture forcée de fenêtre devient `hidden` ;
- l'aperçu après rendu devient `hidden=False`.

Enfin, il attend 0,5 s puis s'arrête. La vidéo est une version condensée de cette page : les clés `config` à gauche sont toutes sans effet, et la droite correspond au véritable point d'entrée de RTM.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/03-Paths-and-Windows-config_to_rtm.mp4" controls width="560"></video>

> Remarque : quand vous ne vous souvenez plus de la correspondance, une phrase suffit — « chemin = `out_path`, fenêtre = `MLWindow`, considérez le reste des clés de config comme inexistant ».
>
> Le `cleanup` de RTM ne supprime que la sortie transitoire de cette exécution ; `media/Tex` et `media/texts` survivent, donc les caches continuent de fonctionner entre les rendus.

Aucune clé `config` de cette page n'a d'effet à l'écran, et la seule chose qui produit un clip est cette animation de correspondance (version RTM de 6,5 s ; les flèches utilisent la composition mathématique Typst, tandis que la vidéo de référence CE montre encore les anciennes flèches texte `->`).

---

Voir aussi : [01-Qualité-et-sortie](01-Qualité-et-sortie.md) | [02-Frame-et-coordonnées](02-Frame-et-coordonnées.md) | [04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM](04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM.md) | [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)
