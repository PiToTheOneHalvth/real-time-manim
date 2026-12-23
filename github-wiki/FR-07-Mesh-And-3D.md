> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · [Português](PT-07-Mesh-And-3D) · **Français** · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 Maillages et 3D

## Pourquoi des maillages

Le painter est un pipeline 2D qui recouvre dans l'ordre de soumission. Pour une surface qui s'auto-intersecte, un bord qui croise son propre côté ou des cellules de grille coplanaires, trier seul ne décide pas par pixel ce qui est devant. Le chemin maillage de RTM remet la géométrie au tampon de profondeur du GPU :

```text
maillage (écriture de profondeur)
  ↓
painter (test, sans écriture)
  ↓
texte / images / surimpressions 2D
```

## Deux façons de stocker un MeshBatch

### Quads explicites

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads` : `(Q, 4, 3)`, positions monde des quatre coins ;
- `colors` : `(Q, 4, 4)`, RGBA par coin.

### Sommets uniques + indices

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices` : `(N, 3)` sommets uniques ;
- `quads` : `(Q, 4)` indices entiers ;
- les coins partagés se projettent une fois, puis se ramassent par quad.

`MeshBatch.from_surface(surface)` cuit un `Surface` ordinaire en batch indexé ; `MeshMobject.from_surface(...)` fait du maillage un mobject de scène, d'où `shift/rotate/scale/.animate` qui le déplacent vraiment.

**Chemin rapide `Surface` dense (2.0.14) :** les racines `Surface` denses peuvent être groupées GPU via `window/fast_surface.py` (`AddMesh`), et un `Rotate` rigide met à jour un seul tableau continu de faces (`manim/animation/rotation.py`) ; les chemins non rigides ou personnalisés gardent le Transform standard.

## Soumission indexée native

Le chemin natif actuel soumet **4 sommets + 6 indices uint32** par quad :

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

L'ancien chemin soumettait 6 sommets dépliés ; l'indexation supprime les doublons et monte la capacité à :

- `MAX_MESH_VERTS = 524,288`
- chemin indexé : `131,072` quads
- repli six-sommets : `87,381` quads

`MeshGroup(*batches)` / `win.set_mesh([a, b])` fusionnent des batchs indépendants dans l'unique maillage natif de l'image ; l'ordre de la liste est l'ordre de dessin. Cela change la propriété et l'ordre, pas la capacité totale.

## Plusieurs maillages et la scène

- `win.set_mesh(batch)` : maillage explicite de niveau image qui ne suit pas les transformations de la scène.
- `MeshMobject` : mobject de scène ; `sync` ramasse chaque `MeshMobject` (y compris imbriqués) et les fusionne avec les batchs explicites dans l'unique maillage de l'image.
- `MeshGroup` : une fusion de plusieurs batchs ; chaque batch peut continuer à mettre à jour ses tableaux séparément.

## Maillages éclairés

Deux chemins exclusifs l'un de l'autre :

### Cuisson CPU

```python
MeshMobject.from_surface(surf, shade=True)
```

- cuit l'ombrage double face de ManimCE dans des couleurs par coin ;
- re-ombrage quand la géométrie bouge et que la lumière du monde change ;
- ne dépend pas de `win.set_mesh_light`.

### Éclairage GPU

```python
MeshBatch.from_surface(surf, lit=True)
# ou MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- les sommets portent les normales : `x,y,z,nx,ny,nz,r,g,b,a` ;
- l'étage fragment fait Lambert + Blinn-Phong ;
- `ambient=1, diffuse=0, specular=0` est identique au pixel près au rendu non éclairé ;
- `append_indexed(normals=...)` accepte les normales douces par sommet `(N,3)` comme planes par coin `(Q,4,3)`.

## Profondeur du painter

Texte, maths et images passent devant par défaut. Pour qu'un primitif 3D soit occlusé par les maillages :

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

Son unité de rendu mappe la profondeur dans la plage `[0,1]` du maillage et participe au test ; le contenu 2D non marqué garde la profondeur 0 et la sémantique de surimpression.

## Profondeur automatique

Avec `RTM_AUTO_DEPTH=1`, `depth_mesh.py` essaie de basculer vers le canal de profondeur les racines `Surface` « opaques, plates, sans tracé visible » ; à la moindre condition manquante, toute l'image retombe en painter pour éviter les erreurs d'ordre entre objets.

## Limites

- quads seulement ; pour des triangles, utilisez un quad dégénéré ou passez par `from_surface`.
- pas de tri de transparence par pixel ; les faces translucides coplanaires se mélangent dans l'ordre de soumission.
- un maillage natif par image ; `append` lève `ValueError` au-delà de la capacité, et écrire directement dans les tableaux publics tronque aux quads entiers avec un seul `RuntimeWarning`.
- la propriété par batch de `MeshGroup` ne change pas le budget d'image : le total reste plafonné à `131,072` quads.
- `lit=True` et `shade=True` ne se mélangent pas sur un même maillage.

## Fichiers clés

- `real_time_manim/mesh.py` : `MeshBatch`, `MeshGroup`, `from_surface`, construction indexée/éclairée
- `real_time_manim/mesh_mobject.py` : `MeshMobject`, transformations de scène
- `real_time_manim/window/depth_mesh.py` : `RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py` : batch GPU Surface dense + Rotate rigide rapide
- `native/vulkan_draw.c`, `native/platform.c` : `AddMesh*` et le pipeline lit
