> [English](06-Recording) · [简体中文](ZH-06-Recording) · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · **Português** · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 Gravação e paralelismo

## Três caminhos de gravação

| Entrada | Janela | Fonte de quadros | Para quê |
| --- | --- | --- | --- |
| `fast_record_scene` | oculta | leitura de volta GPU por quadro → pipe ffmpeg | o mais rápido, renders em lote |
| `record_scene` | visível | a thread de render amostra o quadro apresentado | assistir / interativo |
| `FrameServer` + `save_frame` | oculta | `render_at(t)` sob demanda + PNG | stills, miniaturas, storyboards |

Os três compartilham `sync → paint → tick`, então a saída é idêntica.

## O fluxo do fast_record_scene

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() cria o MLWindow
  ├─ _AutoRecord envolve o close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # evaluate + sync + tick por quadro
  │    └─ leitura de cada quadro → stdin do ffmpeg
  └─ close() → _finish_fast_record() → ffmpeg fecha
```

O `fast_record_scene` pega a contagem de quadros de `Timeline.frame_times(fps)`, não de `round(duration*fps)`, então as bordas de play batem com o playback de um quadro.

`count_only=True` monta e cronometra a cena sem escrever arquivo; `segment=(start, end)` exporta um diretório BMP em vez de MP4.

## O pipe do ffmpeg

- a gravação abre um subprocesso ffmpeg e escreve os pixels do buffer staging direto no stdin;
- fast record lê pixels BGRA pelo anel readback zero-copy compartilhado em Windows/Linux; macOS usa VideoToolbox por padrão (`RTM_MAC_VT=0` força o pipe x264) e gravações ocultas pulam o present por padrão (`RTM_NO_PRESENT=0` desliga); o velho caminho BGR24/BMP é apenas fallback;
- os argumentos do codificador moram em `window/recording.py::fast_pipe_ffmpeg_args`;
- codificadores de hardware são opt-in: `encoder=` / `RTM_VIDEO_ENCODER` (`h264_nvenc`, `h264_qsv`, `h264_vaapi`, `h264_videotoolbox`); ajuste com `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`;
- `ffmpeg` precisa estar no `PATH`, senão o erro é explícito.

O `_finish_fast_record` fecha o stdin e espera o codificador sair; a ordem do `close()` garante que a codificação termina antes de desmontar o Vulkan.

## FrameServer

```python
fs = FrameServer(MyScene)       # um construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # renderizar + ler de volta
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # codificação/escrita PNG em pool de threads
fs.flush()
fs.close()
```

- a janela é oculta por padrão;
- o `render_at` renderiza um quadro isolado, sem depender do anterior;
- o `save_frame_async` usa fila limitada mais pool de threads, deixando na main apenas a leitura de volta da GPU.

## Paralelismo jobs=N

### Planejamento

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # só classes Scene importáveis
  ├─ sonda com FrameServer(scene) # um construct, lê n_frames
  ├─ verifica se há uma única janela
  └─ devolve {jobs, scene_ref, n_frames}
```

`jobs` só vale para janela oculta sem `count_only` nem `segment`; instância, lambda e classe definida dentro de função caem de volta para processo único.

### Blocos

O `_record_worker.frame_block(n_frames, jobs, index)` corta a faixa de quadros em blocos contíguos: os primeiros `n_frames % jobs` workers ganham um quadro extra, e a concatenação dá exatamente a sequência completa.

Cada worker:

1. importa a cena no próprio processo;
2. cria sua própria `MLWindow` oculta;
3. roda `FrameServer(scene)` para fazer `construct()` de novo;
4. renderiza apenas a sua faixa de quadros;
5. escreve `seg_XXX.mp4`;
6. o processo pai junta os segmentos sem perdas com concat do ffmpeg.

### prepare compartilhado

Cada worker ainda reconstrói os mobjects (não são picklable), mas o dado puro caro pode ser calculado uma vez:

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # picklable

    def construct(self):
        data = prepared()                   # calculado uma vez no pai, carregado aqui
        grid = shared_prepare("grid-v2", build_grid)
```

- o pai roda `prepare()` uma vez e grava o pickle;
- os workers carregam via `prepared()`;
- `shared_prepare(key, builder, version=...)` é um cache em disco genérico com trava entre processos;
- `RTM_PREPARE_DIR` pode apontar para um cache persistente.

## Áudio e legendas

Os workers escrevem os cues do `add_sound` e as entradas `play(subcaption=...)` em `.sounds.json` / `.subcaptions.json`; o pai faz o mux do áudio e gera o SRT depois da concatenação.

## Restrições da gravação

- um `MLWindow` por processo; paralelismo significa múltiplos processos, não múltiplas janelas.
- workers de `jobs=N` não executam o `finish()` / `clean_up_from_scene()` de cada animação; cena que depende desses efeitos use `jobs=None`.
- o fast record respeita o `width=`/`height=`/`fps=` pedido; o padrão é 1920×1080 a 60 fps.
- `cleanup=True` apaga só a saída transitória desta execução, nunca os caches compartilhados `media/Tex` / `media/texts`.

## Arquivos-chave

- `real_time_manim/record.py`: `fast_record_scene`, `record_scene`, `_parallel_plan`, `_fast_record_parallel`
- `real_time_manim/_record_worker.py`: blocos de quadros e codificação por worker
- `real_time_manim/prepare.py`: `prepared`, `shared_prepare`
- `real_time_manim/window/recording.py`: pipe do ffmpeg, `_AutoRecord`
