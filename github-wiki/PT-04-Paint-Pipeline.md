> [English](04-Paint-Pipeline) · [简体中文](ZH-04-Paint-Pipeline) · [繁體中文](TW-04-Paint-Pipeline) · [日本語](JA-04-Paint-Pipeline) · [한국어](KO-04-Paint-Pipeline) · [हिन्दी](HI-04-Paint-Pipeline) · [Español](ES-04-Paint-Pipeline) · **Português** · [Français](FR-04-Paint-Pipeline) · [Deutsch](DE-04-Paint-Pipeline) · [Русский](RU-04-Paint-Pipeline)

# 04 Fila de desenho e ordem

## O sync() não anda pelo self.mobjects desenhando

A ordem de desenho do ManimCE não é a simples ordem de documento. O `MLWindow.sync(scene)` primeiro coleta "o que desenhar neste quadro, em que ordem" numa fila diferida e depois a esvazia:

```text
sync(scene)
  ├─ publica câmera / fundo
  ├─ decide se a camada estática pode ser reutilizada
  ├─ expande as raízes mobject da cena
  ├─ empilha cada unidade de desenho na _PaintQueue pelas regras do CE
  ├─ submete as malhas (batches explícitos + MeshMobject na cena)
  └─ queue.flush() → emissores → lista de comandos nativa
```

## Regras de ordem do CE

O `paint_order.depth_key()` espelha o `ThreeDCamera.get_mobjects_to_display`:

- mobject com `shade_in_3d=False` recebe profundidade `inf` (sempre acima do conteúdo 3D);
- objetos 3D usam `get_z_index_reference_point()` (ou o centro de um `z_index_group`) escalado pela terceira linha da matriz de rotação da câmera;
- cena 2D não tem matriz de rotação, então toda profundidade é `inf` e a ordem de documento vence.

A `_PaintQueue` ordena por uma chave de quatro partes:

```text
(depth_key, z_index, family_preorder, visit_order)
```

A ordenação estável garante:

1. maior profundidade de câmera (mais perto) desenha depois;
2. em profundidade igual decide `z_index`;
3. depois a ordem de família aplanada do CE;
4. por último a ordem de visita.

## Unidades de desenho

Uma "unidade" não precisa ser um mobject:

- o `Text` pode se dividir em várias unidades por glifo ou por linha;
- um contêiner pode ser partido para que filhos de raízes diferentes se intercalem por profundidade;
- os `fixed_in_frame_mobjects` pulam a ordenação por profundidade e ficam no espaço da tela;
- Squares / Polygons planos usam emissão em lote (`_send_quad_batch` / `_send_polygon_batch`) quando se qualificam.

## Emissores → lista de comandos nativa

Cada unidade acaba chamando um emissor em `render/`, que acrescenta um comando nativo:

| Emissor Python | Entrada nativa | Comando |
| --- | --- | --- |
| rect / circle / line / ellipse | `AddRect` / `AddCircle` / ... | `CMD_*` |
| preenchimento polygon / bezier | `AddPolygon` / `AddBezierPath` | `CMD_POLYGON` / `CMD_BEZIER` |
| linha poligonal / tracejada | `AddLineStripF` / `AddDashedLine` | `CMD_LINE_STRIP` / ... |
| glifo de texto | em geral polygon / bezier | como acima |
| imagem | `AddImageQuad` | `CMD_IMAGE` |
| malha | `AddMesh` / `AddMeshIndexed` / `...Lit` | canal de malha à parte |

A lista de comandos registra a **ordem de submissão**; a repetição nativa constrói os vértices nessa ordem, e por isso a regra do painter — "o que vem depois cobre" — se mantém.

## A camada estática

Se nenhuma raiz deste quadro tem updaters, o `play.py` pode assar as raízes que "nunca se mexem" numa textura:

1. renderize as raízes estáticas num alvo offscreen;
2. submeta o resultado como um único image quad;
3. o `sync` pula os ids dessas raízes e só desenha o dinâmico.

Regras:

- qualquer updater na cena ou num mobject → desativa a assadura (updaters podem escrever em outros objetos, a decisão estática não é confiável);
- mudança de fundo ou de câmera invalida a camada e assa de novo;
- a camada estática é pixel, não geometria: não participa da profundidade das malhas e é desenhada como overlay do painter.

## Malhas vs. painter

O nativo desenha primeiro as malhas (teste + escrita de profundidade), depois o painter:

```text
malha (teste e escrita de profundidade)
  ↓
primitivos painter (teste, sem escrita)
  ↓
imagens / texto em overlay
```

- o `win.set_mesh(batch)` explícito, os `MeshMobject`s da cena e o caminho `Surface` automático viram todos malha.
- primitivos painter ficam por cima por padrão; só as unidades com `shade_in_3d=True` mapeiam sua profundidade para o intervalo `[0,1]` da malha e participam da oclusão.
- texto/matemática/imagens 2D mantêm profundidade 0 e a semântica de sempre "acima do conteúdo 3D".

## Transparência e ordem

- o blending alpha do painter depende da ordem de submissão, então a fila precisa ordenar de forma estável.
- malha não tem ordenação de transparência por pixel: faces translúcidas coplanares ainda se misturam na ordem de submissão; se precisar de ordem exata, parta o batch ou evite coplanaridade.
- assar um conjunto de raízes em pixels congela a ordem interna; use só com conteúdo determinístico.

## Arquivos-chave

- `real_time_manim/window/paint_order.py`: `depth_key`, `_PaintQueue`, batching
- `real_time_manim/window/paint.py`: emissores concretos e emissão em lote
- `real_time_manim/window/core.py`: `sync`, camada estática, submissão de malhas
- `real_time_manim/window/play.py`: preparo da camada estática e laço de play
