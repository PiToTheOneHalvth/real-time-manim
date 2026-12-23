> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · **Português** · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 Modelo de execução

## Ciclo de vida da Scene

O RTM nunca dirige o `Scene.render()` do ManimCE; os gravadores executam um ciclo de vida explícito:

```text
scene.setup()
scene.construct()
scene.tear_down()
```

A implementação está em `record.scene_lifecycle()`. Você escreve apenas o `construct()`, e dentro dele:

1. crie uma `MLWindow`;
2. vincule a cena com `win.scene = self`;
3. coloque o conteúdo estático com `self.add(...)`;
4. anime ou espere com `win.play(...)`;
5. finalize com `win.close()` (que, gravando, também encerra a codificação).

O `MLWindow` mantém um registro que permite exatamente uma janela viva por processo; a segunda lança imediatamente, porque o estado Vulkan nativo é global ao processo.

## Inicialização da janela

O `MLWindow.__init__` faz aproximadamente o seguinte:

- localiza e carrega `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` com `ctypes.CDLL`;
- vincula as funções exportadas (`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`);
- chama `Vulkan_InitEx(w, h, hidden)` para criar instância/superfície/dispositivo/swapchain;
- em falha, chama `Vulkan_Shutdown()` antes de lançar, para não deixar estado meio inicializado.

`with MLWindow(...) as win:` chama `close()` ao sair do bloco; existe também uma rede de segurança `atexit`, mas o que termina uma fast record manual e traz os erros do codificador à tona é o `close()` explícito.

## Os dois modos do play()

O `MLWindow` tem um `_schedule_mode` de nível de classe:

### Modo ao vivo (padrão)

`win.play(*animations, run_time=...)`:

1. resolve as durações e se o `Wait` congela;
2. constrói um `Timeline` para esse grupo de animações;
3. loop por quadros: `timeline.evaluate(t)` → `sync(scene)` → `tick()`;
4. no fim executa `finish()` / `clean_up_from_scene()` de cada animação;
5. avança o `_cursor`.

### Modo de agendamento (`FrameServer` / workers)

O `FrameServer` sobe `_schedule_mode = True` momentaneamente e roda `construct()`:

- `win.play(...)` **não desenha**; só acrescenta a animação a `win._sched`;
- o `_cursor` acumula e forma uma timeline global;
- quando o `construct()` retorna, `window.build_timeline()` chama `finalize()` uma vez;
- dali em diante, `render_frame(t)` faz apenas `evaluate` + desenho.

É daí que vem "construct uma vez, qualquer quadro".

```text
ao vivo:      play → Timeline → por quadro evaluate + sync + tick
agendamento:  play → _sched (só registra) → build_timeline() → FrameServer.render_frame(t)
```

## sync / tick por quadro

`MLWindow.sync(scene)` é o ponto de entrada por quadro do lado Python. Ele:

- publica a câmera (`camera_state`: centro do quadro, altura, rotação, distância focal, fonte de luz);
- publica a cor de fundo;
- decide se a camada estática pode ser reutilizada;
- coleta as raízes da cena e calcula a ordem de desenho;
- submete as malhas explícitas / `MeshMobject`s encontradas na cena;
- entrega os primitivos painter à lista de comandos nativa.

O `tick()` dispara o `Vulkan_Tick` nativo: gravar o command buffer, submeter, apresentar (ou ler de volta).

## Câmera e 2D/3D

- Cenas 2D não têm matriz de rotação: a projeção é afim e a ordem de desenho recai em ordem de documento + `z_index`.
- Cenas 3D (`ThreeDCamera` / `set_camera_orientation`) publicam uma matriz de rotação: os emissores projetam no espaço da câmera e a ordem é ordenada pela profundidade de câmera.
- `fixed_in_frame_mobjects` ignoram a rotação e ficam no espaço da tela (legendas, títulos).

## Ordem do close()

O `close()` primeiro para a thread de gravação / fast record e só então chama `Vulkan_Shutdown()`. A ordem não é opcional: desligar o Vulkan enquanto a thread de gravação ainda lê a swapchain quebra.

O `record._AutoRecord` injeta `_finish_fast_record()` / `stop_record()` antes do `close()` de verdade, então um simples `win.close()` dentro de uma cena gravada já finaliza a codificação.

## Arquivos-chave

- `real_time_manim/window/core.py`: construção da janela, ligações de DLL, `sync`
- `real_time_manim/window/play.py`: laço de play, renderização da timeline
- `real_time_manim/window/recording.py`: `close`, ciclo de gravação
- `real_time_manim/record.py`: `scene_lifecycle`
- `real_time_manim/frames.py`: modo de agendamento e `FrameServer`
