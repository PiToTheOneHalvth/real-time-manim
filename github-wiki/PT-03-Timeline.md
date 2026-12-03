> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · **Português** · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 Timeline e endereçamento de quadros

## Por que uma timeline

O Manim tradicional avança o `Scene.play` quadro a quadro contra o relógio real enquanto os `Mobject`s mutam no lugar. Pular para o quadro N significa repassar do 0 — o que torna gravação, preview e trabalho paralelo lentos.

O `Timeline` do RTM representa a cena como entradas de animação num único eixo de tempo global:

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # o quadro dos 1.5 s, direto
```

O requisito é que `interpolate(alpha)` seja uma **função pura de alpha**: o `begin()` captura cópias de início/fim, e depois qualquer alpha recalcula o estado.

## Estrutura de dados

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: start + run_time da última entrada
  _prepared: True depois do finalize()
  _baseline: snapshot do estado autoral da cena (só schedule escalonado precisa)
  _start_snapshots: estado no begin() de cada animação
  _frozen_windows: faixas [start, end) do freeze_current_frame do CE
```

## finalize()

O `finalize()` roda uma vez, e a ordem importa:

1. **Decidir se precisa de baseline**: se as entradas não começam todas no 0 (a timeline global do `FrameServer` / `jobs=N`), primeiro tire um snapshot completo de `scene.mobjects`.
2. `begin()` das entradas **em ordem crescente de start**; antes de cada uma, avance as anteriores até o start delas, para que uma animação em cadeia (termina A, começa B) veja o estado final de A, não o estado inicial da cena.
3. Registre o snapshot inicial de cada animação, para o seek poder voltar ao estado "ainda não começou".
4. Resolva a semântica frozen/stepped do `Wait` e monte os `_frozen_windows`.

O baseline é a correção do #122: o `begin()` pode chamar `interpolate(0)` e escrever em mobjects que não são seus; sem baseline, essas escrituras contaminam todos os quadros anteriores.

## evaluate(t)

O `evaluate(t)` só muda o estado da cena; ele nunca desenha:

- **primeira chamada / para frente**: a cena já carrega o estado do quadro anterior, basta avançar as entradas começadas na ordem de início.
- **seek para trás / primeiro passo escalonado**: restaure o baseline e depois devolva as entradas "ainda não começadas" aos seus snapshots iniciais (em ordem decrescente de início, para que a mais antiga escreva por último).
- **janela congelada**: não acione updaters; a imagem segura, mas o `_last_t` continua avançando e o primeiro quadro depois da janela recebe o dt do anterior.
- **updaters**: `drive_animation_updaters` primeiro avança a cópia da própria animação, depois interpola os mobjects — igual ao `Scene.update_to_time` do CE.
- **hooks de finish**: com `finish_hooks=True`, a entrada executa `finish()` uma vez depois de finda e mantém o estado final, para que coisas como `Blink` não sejam reinterpoladas.

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # muda o estado da cena
  ├─ sync(scene)          # enfileira esse estado como comandos nativos
  ├─ tick()               # grava o command buffer, submete, apresenta
  └─ request_readback()   # opcional: copia este quadro para staging antes do present
```

A ordem não pode ser invertida: o `sync` precisa enfileirar o estado de `t` antes que o `tick` o desenhe. Uma versão inicial tinha isso ao contrário, e a leitura de volta após `render_at(t)` devolvia o quadro anterior.

## frame_times(fps)

O `Timeline.frame_times` monta a lista de tempos a partir da **grade local de quadros de cada play**:

- entradas com o mesmo `start` formam um grupo;
- cada grupo usa a regra de contagem do CE (`ce_frame_count`);
- waits congelados contam com `int()`, para que `round(duration*fps)` nunca discorde do playback de quadro único.

Assim um índice de quadro significa a mesma coisa no `FramePreview`, no `FrameServer`, no `record_mp4` e nos workers paralelos.

## FrameServer

```python
fs = FrameServer(MyScene)      # um construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # renderizar + ler de volta
fs.save_frame(1.5, "f.png")
fs.close()
```

O `FrameServer` esconde a janela por padrão; `show_frame(t)` revela. O `save_frame_async` joga a codificação/escrita PNG para um pool de threads, deixando na main apenas a leitura de volta da GPU.

## Animações com estado

Estas não são funções puras de alpha:

- acumulativas (`Rotate`, `Rotating`, `SpeedModifier`, `ChangeSpeed`, ...);
- animações com updaters próprios;
- `interpolate_mobject` sob medida que depende de estado externo (contadores de módulo, `Story.state(t)`, ...).

O `Timeline.add` marca-as `stateful`; o `strict=True` as recusa de cara. O `FrameServer` continua funcionando, mas a semântica de um seek arbitrário fica a cargo da animação. Animações próprias devem guardar estado numa cópia do mobject ou manter o `interpolate(alpha)` sem efeitos colaterais.

## Arquivos-chave

- `real_time_manim/timeline.py`: `Timeline`, `finalize`, `evaluate`, `render_at`, `frame_times`
- `real_time_manim/frames.py`: `FrameServer`, `grab`, `save_frame`
- `real_time_manim/window/play.py`: o laço `play` ao vivo
