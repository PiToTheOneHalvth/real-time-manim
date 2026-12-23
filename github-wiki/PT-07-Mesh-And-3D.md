> [English](07-Mesh-And-3D) · [简体中文](ZH-07-Mesh-And-3D) · [繁體中文](TW-07-Mesh-And-3D) · [日本語](JA-07-Mesh-And-3D) · [한국어](KO-07-Mesh-And-3D) · [हिन्दी](HI-07-Mesh-And-3D) · [Español](ES-07-Mesh-And-3D) · **Português** · [Français](FR-07-Mesh-And-3D) · [Deutsch](DE-07-Mesh-And-3D) · [Русский](RU-07-Mesh-And-3D)

# 07 Malhas e 3D

## Por que existem as malhas

O painter é um pipeline 2D que cobre na ordem de submissão. Para uma superfície que se auto-interseca, uma borda que cruza o próprio canto, ou células de grade coplanares, só ordenar não decide por pixel o que está na frente. O caminho de malha do RTM entrega a geometria ao buffer de profundidade da GPU:

```text
malha (escreve profundidade)
  ↓
painter (teste de profundidade, sem escrita)
  ↓
texto / imagens / overlays 2D
```

## Duas formas de guardar um MeshBatch

### Quads explícitos

```python
batch = MeshBatch()
batch.append(quads, colors)
```

- `quads`: `(Q, 4, 3)`, posições dos quatro cantos em espaço de mundo;
- `colors`: `(Q, 4, 4)`, RGBA por canto.

### Vértices únicos + índices

```python
batch = MeshBatch()
batch.append_indexed(vertices, quads, colors)
```

- `vertices`: `(N, 3)` vértices únicos;
- `quads`: `(Q, 4)` índices inteiros;
- os cantos compartilhados são projetados uma vez, reunidos por quad.

O `MeshBatch.from_surface(surface)` assa um `Surface` comum num batch indexado; o `MeshMobject.from_surface(...)` transforma a malha num mobject de cena, então `shift/rotate/scale/.animate` a movem de verdade.

**Caminho rápido de `Surface` densa (2.0.14):** raízes `Surface` densas podem ser agrupadas na GPU por `window/fast_surface.py` (`AddMesh`), e um `Rotate` rígido atualiza um único array contínuo de faces (`manim/animation/rotation.py`); caminhos não rígidos ou customizados usam o Transform padrão.

## Submissão indexada nativa

O caminho nativo atual submete **4 vértices + 6 índices uint32** por quad:

```text
AddMeshIndexed(vertex_count, x,y,z,rgba, index_count, indices)
```

O caminho antigo submetia 6 vértices desenrolados; indexar elimina duplicatas e sobe a capacidade para:

- `MAX_MESH_VERTS = 524,288`
- caminho indexado: `131,072` quads
- fallback de seis vértices: `87,381` quads

O `MeshGroup(*batches)` / `win.set_mesh([a, b])` funde batches independentes na única malha nativa do quadro; a ordem da lista é a ordem de desenho. Muda posse e ordem, não a capacidade total.

## Várias malhas e a cena

- `win.set_mesh(batch)`: malha explícita de nível de quadro, não segue as transformações da cena.
- `MeshMobject`: mobject de cena; o `sync` coleta cada `MeshMobject` (inclusive aninhados) e os funde com os batches explícitos na única malha do quadro.
- `MeshGroup`: fusão de vários batches; cada batch ainda pode atualizar seus próprios arrays independentemente.

## Malhas iluminadas

Dois caminhos mutuamente excludentes:

### Assadura em CPU

```python
MeshMobject.from_surface(surf, shade=True)
```

- assa o sombreamento de duas faces do ManimCE em cores por canto;
- re-sombreia quando a geometria se move e a luz do mundo muda;
- não depende do `win.set_mesh_light`.

### Iluminação em GPU

```python
MeshBatch.from_surface(surf, lit=True)
# ou MeshBatch(lit=True).append(quads, colors)
win.set_mesh_light(ambient=0.3, diffuse=0.8, specular=0.25, shininess=24)
```

- os vértices carregam normais: `x,y,z,nx,ny,nz,r,g,b,a`;
- o estágio de fragmento faz Lambert + Blinn-Phong;
- `ambient=1, diffuse=0, specular=0` fica pixel-idêntico ao resultado sem iluminação;
- o `append_indexed(normals=...)` aceita normais suaves por vértice `(N,3)` ou normais planas por canto `(Q,4,3)`.

## Profundidade do painter

Texto, matemática e imagem ficam sempre por cima por padrão. Para deixar uma primitiva 3D ocluída pelas malhas:

```python
label.set_shade_in_3d(True)
img.set_shade_in_3d(True)
```

A unidade de desenho mapeia sua profundidade para o intervalo `[0,1]` da malha e participa do teste; conteúdo 2D não marcado mantém profundidade 0 e a semântica de overlay.

## Profundidade automática

Com `RTM_AUTO_DEPTH=1`, o `depth_mesh.py` tenta desviar para o canal de profundidade raízes `Surface` "opacas, sombreadas planas, sem traço visível"; se qualquer condição falhar, o quadro inteiro recai no painter, para evitar erro de ordem entre objetos.

## Limites

- só quads; para triângulos use um quad degenerado ou passe pelo `from_surface`.
- sem ordenação de transparência por pixel; faces translúcidas coplanares se misturam na ordem de submissão.
- uma malha nativa por quadro; acima da capacidade o `append` levanta `ValueError`, e escrever direto nos arrays públicos corta para quads inteiros com um único `RuntimeWarning`.
- a posse por batch do `MeshGroup` não muda o orçamento do quadro; o total continua topado em `131,072` quads.
- `lit=True` e `shade=True` não se misturam na mesma malha.

## Arquivos-chave

- `real_time_manim/mesh.py`: `MeshBatch`, `MeshGroup`, `from_surface`, construção indexada/iluminada
- `real_time_manim/mesh_mobject.py`: `MeshMobject`, transformações de cena
- `real_time_manim/window/depth_mesh.py`: `RTM_AUTO_DEPTH`
- `real_time_manim/window/fast_surface.py`: lote GPU de Surface densa + Rotate rígido rápido
- `native/vulkan_draw.c`, `native/platform.c`: `AddMesh*` e o pipeline lit
