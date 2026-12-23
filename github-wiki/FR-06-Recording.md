> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · **Français** · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 Enregistrement et parallélisme

## Trois chemins d'enregistrement

| Entrée | Fenêtre | Source d'images | Pour quoi |
| --- | --- | --- | --- |
| `fast_record_scene` | cachée | lecture retour GPU par image → pipe ffmpeg | le plus rapide, rendus en lot |
| `record_scene` | visible | un fil de rendu échantillonne l'image présentée | regarder / interactif |
| `FrameServer` + `save_frame` | cachée | `render_at(t)` à la demande + PNG | photos, vignettes, plans |

Les trois partagent `sync → paint → tick`, donc la sortie est identique.

## Le flux de fast_record_scene

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() crée la MLWindow
  ├─ _AutoRecord englobe close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # evaluate + sync + tick par image
  │    └─ lecture de chaque image → stdin ffmpeg
  └─ close() → _finish_fast_record() → ffmpeg finalise
```

`fast_record_scene` prend le nombre d'images dans `Timeline.frame_times(fps)`, pas dans `round(duration*fps)`, pour que les bords de play coïncident avec la lecture image par image.

`count_only=True` construit et chronomètre la scène sans écrire de fichier ; `segment=(start, end)` exporte un répertoire BMP au lieu d'un MP4.

## Le pipe ffmpeg

- l'enregistrement ouvre un sous-processus ffmpeg et verse les pixels du tampon staging directement sur stdin ;
- fast record lit les pixels BGRA via l'anneau readback zero-copy partagé sous Windows/Linux ; macOS utilise VideoToolbox par défaut (`RTM_MAC_VT=0` force le pipe x264) et les enregistrements cachés sautent le present par défaut (`RTM_NO_PRESENT=0` désactive) ; l'ancien chemin BGR24/BMP n'est qu'un repli ;
- les arguments d'encodage vivent dans `window/recording.py::fast_pipe_ffmpeg_args` ;
- les encodeurs matériels sont opt-in : `encoder=` / `RTM_VIDEO_ENCODER` (`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`) ; réglez avec `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` ;
- `ffmpeg` doit être dans le `PATH`, sinon l'erreur est explicite.

`_finish_fast_record` ferme stdin et attend la sortie de l'encodeur ; l'ordre de `close()` garantit que l'encodage finit avant le démontage Vulkan.

## FrameServer

```python
fs = FrameServer(MyScene)       # un construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # rendre + lire en retour
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # encodage/écriture PNG sur pool de fils
fs.flush()
fs.close()
```

- la fenêtre est cachée par défaut ;
- `render_at` rend une image isolée, sans dépendre de la précédente ;
- `save_frame_async` utilise une file bornée plus un pool de fils, ne laissant sur le fil principal que la lecture GPU.

## Parallélisme jobs=N

### Planification

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # seules les classes Scene importables
  ├─ sonde FrameServer(scene)     # un construct, lire n_frames
  ├─ vérifier qu'une seule fenêtre existe
  └─ renvoyer {jobs, scene_ref, n_frames}
```

`jobs` ne s'applique qu'aux fenêtres cachées sans `count_only` ni `segment` ; instances, lambdas et classes définies dans une fonction retombent sur un seul processus.

### Découpage

`_record_worker.frame_block(n_frames, jobs, index)` découpe la plage d'images en blocs contigus : les `n_frames % jobs` premiers workers reçoivent une image de plus, et la concaténation redonne exactement la séquence complète.

Chaque worker :

1. importe la scène dans son propre processus ;
2. crée sa propre `MLWindow` cachée ;
3. repasse `construct()` via `FrameServer(scene)` ;
4. ne rend que sa plage d'images ;
5. écrit `seg_XXX.mp4` ;
6. le père assemble les segments sans perte par concat ffmpeg.

### prepare partagé

Chaque worker doit quand même reconstruire les mobjects (ils ne sont pas picklables), mais les données pures coûteuses peuvent n'être calculées qu'une fois :

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # calculé une fois dans le père, chargé ici
        grid = shared_prepare("grid-v2", build_grid)
```

- le père exécute `prepare()` une fois et écrit le pickle ;
- les workers le chargent via `prepared()` ;
- `shared_prepare(key, builder, version=...)` est un cache disque générique avec verrou inter-processus ;
- `RTM_PREPARE_DIR` peut désigner un cache persistant.

## Audio et sous-titres

Les workers écrivent les repères `add_sound` et les entrées `play(subcaption=...)` dans `.sounds.json` / `.subcaptions.json` ; le père fait le multiplexage audio et génère le SRT après l'assemblage.

## Contraintes d'enregistrement

- une `MLWindow` par processus ; le parallélisme veut dire plusieurs processus, pas plusieurs fenêtres.
- les workers `jobs=N` n'exécutent pas le `finish()` / `clean_up_from_scene()` de chaque animation ; si votre scène dépend de ces effets, utilisez `jobs=None`.
- fast record respecte le `width=`/`height=`/`fps=` demandé ; par défaut 1920×1080 à 60 fps.
- `cleanup=True` ne retire que la sortie transitoire de cette exécution, jamais les caches partagés `media/Tex` / `media/texts`.

## Fichiers clés

- `real_time_manim/record.py` : `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py` : blocs d'images et encodage par worker
- `real_time_manim/prepare.py` : `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py` : pipe ffmpeg, `_AutoRecord`
