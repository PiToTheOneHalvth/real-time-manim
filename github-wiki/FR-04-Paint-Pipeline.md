> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · [Português](PT-04-Paint-Pipeline) · **Français** · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 File de rendu et ordonnancement

## sync() ne parcourt pas self.mobjects en dessinant

L'ordre de rendu de ManimCE n'est pas le simple ordre documentaire. `MLWindow.sync(scene)` rassemble d'abord « quoi dessiner cette image, et dans quel ordre » dans une file différée, puis la vide :

```text
sync(scene)
  ├─ publie caméra / fond
  ├─ décide si la couche statique est réutilisable
  ├─ déploie les racines mobject de la scène
  ├─ empile chaque unité de rendu dans _PaintQueue selon les règles CE
  ├─ soumet les maillages (batchs explicites + MeshMobject de la scène)
  └─ queue.flush() → émetteurs → liste de commandes natives
```

## Règles d'ordre de CE

`paint_order.depth_key()` reproduit `ThreeDCamera.get_mobjects_to_display` :

- un mobject `shade_in_3d=False` reçoit la profondeur `inf` (toujours au-dessus du contenu 3D) ;
- les objets 3D utilisent `get_z_index_reference_point()` (ou le centre d'un `z_index_group`) en produit scalaire avec la troisième ligne de la matrice de rotation caméra ;
- une scène 2D n'a pas de matrice de rotation, donc toute profondeur vaut `inf` et l'ordre documentaire gagne.

`_PaintQueue` trie sur une clé à quatre parts :

```text
(depth_key, z_index, family_preorder, visit_order)
```

Le tri stable garantit :

1. plus grande profondeur caméra (plus près) se dessine après ;
2. à profondeur égale, `z_index` décide ;
3. puis l'ordre de famille aplati CE ;
4. enfin l'ordre de visite.

## Unités de rendu

Une « unité » n'est pas forcément un mobject :

- `Text` peut se scinder en plusieurs unités par glyphe ou par ligne ;
- un conteneur peut être coupé pour que des enfants de racines différentes s'entrelacent par profondeur ;
- `fixed_in_frame_mobjects` court-circuitent le tri par profondeur et restent en espace écran ;
- les Square / Polygon à plat utilisent l'émission par lot (`_send_quad_batch` / `_send_polygon_batch`) quand ils le peuvent.

## Émetteurs → liste de commandes natives

Chaque unité finit par appeler un émetteur de `render/`, qui ajoute une commande native :

| Émetteur Python | Entrée native | Commande |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| remplissage polygon / bezier | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| ligne brisée / pointillés | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| glyphe de texte | généralement polygon / bezier | idem |
| image | `AddImageQuad` | `CMD_IMAGE` |
| maillage | `AddMesh` / `AddMeshIndexed` / `...Lit` | canal maillages à part |

La liste de commandes enregistre l'**ordre de soumission** ; la relecture native construit les sommets dans cet ordre, ce qui préserve la règle du painter : ce qui est dessiné après recouvre.

## La couche statique

Si aucune racine de cette image n'a d'updater, `play.py` peut cuire les racines « qui ne bougent jamais » dans une texture :

1. rendre les racines statiques dans une cible hors écran ;
2. soumettre le résultat comme une seule image quad ;
3. `sync` saute alors leurs ids et ne dessine que le dynamique.

Règles :

- le moindre updater, sur la scène ou un mobject → la cuisson se désactive (un updater peut écrire ailleurs, la décision « statique » n'est pas fiable) ;
- un changement de fond ou de caméra invalide la couche et la fait recuire ;
- la couche statique est des pixels, pas de la géométrie : elle ne participe pas à la profondeur des maillages et se pose en calque painter.

## Maillages contre painter

Le natif dessine d'abord les maillages (test + écriture de profondeur), puis le painter :

```text
maillage (test et écriture de profondeur)
  ↓
primitives painter (test, sans écriture)
  ↓
images / texte en surimpression
```

- `win.set_mesh(batch)` explicite, les `MeshMobject` de la scène et la route `Surface` automatique finissent tous en maillage.
- Les primitives painter passent devant par défaut ; seules les unités `shade_in_3d=True` mappe leur profondeur dans la plage `[0,1]` du maillage et participent à l'occlusion.
- Texte/math/images 2D gardent la profondeur 0 et conservent le « toujours au-dessus du 3D » historique.

## Transparence et ordre

- Le blend alpha du painter dépend de l'ordre de soumission, la file doit donc trier de façon stable.
- Les maillages n'ont pas de tri de transparence par pixel : les faces translucides coplanaires se mélangent dans l'ordre de soumission ; pour un ordre exact, coupez le batch ou évitez la coplanarité.
- Cuire un jeu de racines en pixels gèle leur ordre interne ; à réserver au contenu déterministe.

## Fichiers clés

- `real_time_manim/window/paint_order.py` : `depth_key`, `_PaintQueue`, batching
- `real_time_manim/window/paint.py` : émetteurs concrets et émission par lot
- `real_time_manim/window/core.py` : `sync`, couche statique, soumission des maillages
- `real_time_manim/window/play.py` : préparation de la couche statique et boucle de play
