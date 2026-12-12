# Qualité et sortie

Le lot de clés du `config` de manim qui régissent « qualité et sortie » — résolution, fréquence d'images, format, nom du fichier de sortie, ... — sont **pour l'essentiel non câblées** dans RTM : RTM ne passe pas par le moteur de rendu manim, et le format de sortie se donne en Python — c'est le `MLWindow(w, h, fps=)` de la scène (par défaut 1920×1080@60) qui décide ; les `width=`/`height=`/`fps=` de l'enregistreur peuvent le remplacer, et `RTM_RESOLUTION`/`RTM_FPS` définissent une valeur par défaut pour le shell ; le nom du fichier de sortie est donné par `out_path` de la fonction d'enregistrement.

Une seule clé de toute cette page est réellement câblée : `background_color` (couleur d'arrière-plan) ; modifiez-la et l'effet est immédiat — il y a un clip ci-dessous. Deux autres exceptions existent : `seed` agit indirectement, et `renderer` est au contraire une chose qu'il ne faut pas renseigner.

## Paramètres

### Clés de qualité et de sortie de `config` (la plupart ne sont pas câblées ; `seed` / `renderer` : voir le tableau)

**Ce que fait ce code** : dans ManimCE, ce lot de clés contrôle la résolution, la fréquence d'images, le format de sortie, le nom de fichier, etc. ; RTM ne lit pas du tout le chemin qualité et sortie (les écrire dans un script n'a aucun effet à l'écran). Il n'y a que deux exceptions : `seed` fixe indirectement les nombres aléatoires via `Scene.__init__`, et `renderer` est lu par le ManimCE embarqué (donc ne le renseignez pas).

Le tableau ci-dessous indique, point par point, l'état de câblage dans RTM et « qui est responsable de cela ».

| Paramètre | Type | Défaut | Description |
| --- | --- | --- | --- |
| `pixel_width` | `int` | `1920` | non câblé : la largeur de sortie est déterminée par `MLWindow(w, h)` (tout nombre pair de 320 à 7680 px) |
| `pixel_height` | `int` | `1080` | non câblé : la hauteur de sortie, idem ci-dessus |
| `quality` | `str \| None` | `high_quality` | non câblé : vous **pouvez renseigner** `low_quality` / `medium_quality` / `high_quality` / `production_quality` / `fourk_quality`, mais RTM ne modifie pas les paramètres selon le niveau, donc quelle que soit la valeur renseignée, l'image ne change pas (taille/fréquence d'images via `MLWindow(w, h, fps=)`) |
| `frame_rate` | `float` | `60` | non câblé : la fréquence d'images est donnée par `fast_record_scene(fps=...)` ou `MLWindow(..., fps=)` (entier 1–240) |
| `format` | `str \| None` | `mp4` | non câblé : vous **pouvez renseigner** `png` / `gif` / `mp4` / `webm` / `mov`, mais RTM ne produit que du `mp4` ; pour obtenir une image par frame, utilisez `segment=(...)` pour exporter en BMP |
| `output_file` | `str` | `""` | non câblé : le nom du fichier de sortie est donné par `fast_record_scene(out_path=...)` |
| `background_color` | `ManimColor` | `BLACK` | **câblé** : la seule clé qui fonctionne, voir la section ci-dessous |
| `background_opacity` | `float` | `1` | non câblé : vous **pouvez renseigner** 0–1, mais la couleur d'effacement transmise par RTM n'a que des composantes RGB, donc la sortie est toujours opaque |
| `transparent` | `bool` | `False` | non câblé : RTM ne produit pas de fond transparent (renseigner 0 dans la ligne ci-dessus n'aide pas non plus) |
| `save_last_frame` | `bool` | `False` | non câblé : si vous ne voulez qu'une seule image, utilisez `segment=(n, n+1)` pour exporter en BMP |
| `write_to_movie` | `bool` | `True` | non câblé : si vous ne voulez pas écrire de fichier, utilisez `count_only=True` (compter seulement les images, ne rien écrire) |
| `write_all` | `bool` | `False` | non câblé : RTM ne connaît pas la notion de « rendre toutes les scènes du fichier » ; pour effectuer le rendu d'une scène donnée, appelez-la une par une dans votre propre script |
| `save_sections` | `bool` | `False` | non câblé : si vous voulez une sortie par sections, découpez en plusieurs scènes et enregistrez-les séparément |
| `zero_pad` | `int` | `4` | non câblé (nombre de chiffres de remplissage par zéros pour l'indice PNG ; RTM ne produit pas de séquence PNG) |
| `movie_file_extension` | `str` | `.mp4` | non câblé : toujours `.mp4` |
| `from_animation_number` | `int` | `0` | non câblé : pour commencer le rendu à la N-ième animation, commentez les appels `win.play(...)` qui la précèdent |
| `upto_animation_number` | `int` | `-1` | non câblé : idem ci-dessus — pour arrêter le rendu à un point donné, supprimez les appels `win.play(...)` qui le suivent |
| `preview` | `bool` | `False` | non câblé : pour regarder pendant le rendu, utilisez `fast_record_scene(hidden=False)` ou `record_scene` |
| `show_in_file_browser` | `bool` | `False` | non câblé |
| `verbosity` | `str` | `INFO` | non câblé : vous **pouvez renseigner** `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL`, mais le volume de journaux de RTM est régi par `fast_record_scene(verbose=...)` |
| `progress_bar` | `str` | `display` | non câblé : vous **pouvez renseigner** `display`/`leave`/`none`, mais RTM n'imprime qu'une ligne, `[FastRecord] Saved: ...` |
| `disable_caching` | `bool` | `False` | non câblé : RTM n'a pas de cache de film partiel, chaque exécution est un rendu complet |
| `flush_cache` | `bool` | `False` | non câblé (il n'y a pas de cache à vider) |
| `max_files_cached` | `int` | `100` | non câblé (idem ci-dessus) |
| `disable_caching_warning` | `bool` | `False` | non câblé |
| `seed` | `int \| None` | `None` | **agit indirectement** : la valeur par défaut de `random_seed` de `Scene.__init__` est `config.seed` (elle en est reprise lorsqu'elle n'est pas passée explicitement, puis `random.seed(...)` / `np.random.seed(...)`, `manim/scene/scene.py:180,223-224`) — `config.seed = 42` fixe de même les nombres aléatoires. Pour fixer les nombres aléatoires, il reste recommandé de passer explicitement `random_seed=...` (voir [Special Scenes / 01-MovingCameraScene](../Scènes-spéciales/01-MovingCameraScene-panoramique-et-zoom-de-la-caméra.md)) |
| `renderer` | `RendererType` | `cairo` | **ne pas renseigner** : le moteur de rendu de RTM est réellement Vulkan et ne basculera pas vers OpenGL à cause de cela, **mais beaucoup de code ManimCE embarqué le lit** (`Scene.__init__` choisissant le moteur de rendu/`mouse_point`, la sélection de classe `VMobject`, etc.) ; renseigner `opengl` modifie voire casse le comportement, donc ce n'est en aucun cas « sans aucun effet » |
| `dry_run` | `bool` | `False` | non câblé : exécuter le pipeline sans écrire de fichiers = `count_only=True` |
| `save_pngs` | `bool` | `False` | non câblé (**obsolète**) : pour des images frame par frame, utilisez `segment=(...)` |
| `save_as_gif` | `bool` | `False` | non câblé (**obsolète**) : RTM ne produit pas de GIF, convertissez le mp4 vous-même |

Pour modifier la qualité/sortie, les points d'entrée correspondants dans RTM sont les suivants (pour les paramètres détaillés, voir [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)) :

| Ce que vous voulez modifier | À utiliser dans RTM | Description |
| --- | --- | --- |
| Résolution | `MLWindow(w, h)` | tout nombre pair de 320 à 7680 px (surface ≤ 33,2 Mpx) ; hors matrice, une ligne d'indice est imprimée |
| Fréquence d'images | `fast_record_scene(fps=...)` / `MLWindow(..., fps=)` | tout entier de 1 à 240, idem ci-dessus |
| Nom du fichier de sortie | `fast_record_scene(out_path=...)` | indiquez directement le chemin du fichier ; il ne passe pas par le modèle de répertoire `media_dir` |
| Couleur d'arrière-plan | `self.camera.background_color` | l'exemple plus bas dans cette page |
| Volume de journaux | `fast_record_scene(verbose=...)` | `True` imprime une ligne de progression par fenêtre, `False` correspond au mode silencieux |

Ces clés n'ont rien à montrer à l'écran (hormis `background_color`, les modifier ne produit aucune image), donc cette section n'a pas de clip ; la seule chose réellement visible est la couleur d'arrière-plan, voir la section suivante.

> Remarque : écrire ce lot de clés dans un script **ne lève pas d'erreur**, et la grande majorité **n'a pas non plus d'effet** (deux exceptions : `seed` fixe indirectement les nombres aléatoires via la valeur par défaut de `random_seed` de `Scene.__init__` ; `renderer` est au contraire une chose qu'il ne faut **pas renseigner**, le ManimCE embarqué le lit).
>
> Le piège le plus courant est de penser que `config.frame_rate = 30` produira une vidéo à 30 fps — en réalité RTM produit toujours en 60 fps. Si vous voulez une vidéo qui n'est pas à 60 fps, votre seule option est de la convertir vous-même avec ffmpeg après le rendu.
>
> Pour les options de ligne de commande correspondant à ces clés dans ManimCE, voir [04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM](04-Aide-mémoire-de-la-CLI-ManimCE-non-pris-en-charge-par-RTM.md).

### `background_color` / `background_opacity`

```python
self.camera.background_color: ManimColor = BLACK   # couleur d'effacement : RTM la lit à chaque image, en revenant à config.background_color
self.camera.background_opacity: float = 1.0        # enregistré uniquement sur la caméra ; un MP4 opaque ne se fondra pas (cohérent avec ManimCE)
```

| Paramètre                   | Type           | Défaut     | Description                                                                                                                                        |
| -------------------- | ------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `background_color`   | `ManimColor` | `BLACK` | câblé : vous **pouvez renseigner** n'importe quelle couleur manim — `"#12233a"`, `BLUE`, `"#e8e4d8"`, ... ; RTM lit la couleur d'effacement depuis `scene.camera.background_color` à chaque image (en revenant à `config.background_color` si elle n'est pas définie) et la transmet à la couche native |
| `background_opacity` | `float`      | `1`     | non câblé : 0–1 peut être lu et écrit, mais cela ne change pas l'image — CE ne le place que dans le canal alpha de l'image, et l'alpha est supprimé lors de l'écriture de la vidéo opaque, donc les clips finaux des deux moteurs sont en couleur pleine (depuis le 2026-10-19, RTM et CE correspondent image par image, voir [01-Caméra-la-caméra-de-base-Cairo](../Caméras/01-Caméra-la-caméra-de-base-Cairo.md)) |

#### Exemple : modifier `background_color`

La même scène avec seulement `background_color` changé pour une valeur (plus une couleur d'étiquette pour que le texte reste lisible), et la couleur de base de tout l'écran change ; les deux clips sont assemblés, l'un bleu profond et l'autre blanc cassé.

```python
from real_time_manim import Scene, Square, Text, WHITE, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundColorDemo(Scene):
    BG = "#12233a"    # couleur d'arrière-plan : remplacez-la par "#e8e4d8" et relancez, toute la couleur d'effacement suit
    TXT = "#e8e4d8"   # couleur de l'étiquette : un fond clair a besoin d'une couleur sombre pour rester lisible

    def construct(self):
        win = MLWindow(960, 540)   # créer une fenêtre RTM
        win.scene = self   # lier la fenêtre manim nommée "self" à la fenêtre RTM nommée "win"
        self.camera.background_color = self.BG   # transmettre "background_color" à la caméra : c'est la couleur d'effacement
        label = Text("background_color = %s" % self.BG, font_size=38,
                     color=self.TXT).to_edge(UP)   # afficher la couleur d'arrière-plan actuelle à l'écran
        sq = Square(side_length=2.0, color=WHITE).set_fill(WHITE, 0.8).set_stroke(width=4)   # carré blanc : contraste avec l'arrière-plan
        self.add(label)   # placer l'étiquette dans la scène
        win.play(Create(sq), run_time=0.8)   # dessiner le carré blanc
        win.play(sq.animate.scale(1.25), run_time=0.6)   # agrandir légèrement le carré
        win.play(Wait(0.5))   # attendre 0,5 s
        win.close()   # fermer la fenêtre RTM


class BackgroundColorLight(BackgroundColorDemo):
    BG = "#e8e4d8"    # même scène, remplacez simplement "background_color" par du blanc cassé
    TXT = "#12233a"   # repasser l'étiquette en bleu profond
```

Ce que fait ce code : il ouvre une fenêtre RTM et y lie la scène, puis règle `self.camera.background_color` sur du bleu profond — à partir de cette image, la couleur d'effacement de tout l'écran est celle-là.

Ensuite, elle affiche à l'écran une ligne de texte indiquant la couleur actuelle, dessine un carré blanc et l'agrandit légèrement, attend 0,5 s puis s'arrête ; la sous-classe `BackgroundColorLight` remplace seulement `BG` par du blanc cassé (et repasse la couleur de l'étiquette en bleu profond), ce qui produit le second clip de la vidéo.

Ainsi, dans la vidéo, vous voyez la couleur de base passer du bleu profond au blanc cassé sur tout l'écran, tandis que le carré, le texte et l'animation restent exactement identiques — la seule chose qui change est l'unique paramètre, la couleur d'effacement.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/01-Quality-and-Output-background_color.mp4" controls width="560"></video>

> Remarque :
>
> - `background_color` est relu à chaque image, donc le modifier en cours de route prend aussi effet immédiatement (l'exemple le définit une fois au début).
> - Pour les chaînes de couleur, l'hexadécimal `"#rrggbb"` est le plus robuste ; n'oubliez pas de garder les couleurs du texte/des formes en contraste avec l'arrière-plan — dans l'exemple, le fond clair fait passer l'étiquette en bleu profond.
> - Ne comptez pas sur `background_opacity` / `transparent` — la sortie de RTM est toujours un mp4 opaque.

---

Voir aussi : [02-Frame-et-coordonnées](02-Frame-et-coordonnées.md) | [03-Chemins-et-fenêtres](03-Chemins-et-fenêtres.md) | [05-Options-d-enregistrement-et-de-fenêtre-de-RTM](05-Options-d-enregistrement-et-de-fenêtre-de-RTM.md)
