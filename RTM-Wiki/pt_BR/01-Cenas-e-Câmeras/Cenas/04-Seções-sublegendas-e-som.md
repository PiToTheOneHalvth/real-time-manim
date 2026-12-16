# Seções, sublegendas e som

Do conjunto de três partes de controle de saída de renderização, o RTM suporta **som** e **sublegendas**: `Scene.add_sound` é capturado durante a gravação e mixado na faixa de áudio do MP4; a sublegenda de `win.play(..., subcaption=...)` é gravada em um `.srt` quando a gravação termina.

Seções (`next_section`) e a chamada direta de `Scene.add_subcaption` ainda dependem do gravador de arquivos do manim; o RTM não segue esse caminho, então a chamada não gera erro, mas **não produz nada**. O fim da página lista a API de depuração interativa do OpenGL que não está disponível no RTM.

## Parâmetros

### `Scene.add_sound`

```python
def add_sound(self, sound_file: str, time_offset: float = 0, gain: float | None = None, **kwargs: Any) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `sound_file` | `str` | — | caminho do arquivo de áudio (`.wav` / `.mp3`). Um caminho relativo é resolvido em relação ao **diretório de trabalho**; recomenda-se um caminho absoluto |
| `time_offset` | `float` | `0` | quantos segundos após o **momento atual** a reprodução começa; pode ser negativo |
| `gain` | `float \| None` | `None` | ganho de volume em **dB** (não um multiplicador): `6.0` é cerca de duas vezes mais alto, `-6` metade mais alto, `None`/`0` o volume original |
| `**kwargs` | `Any` | — | repassados: os suportados (p.ex. `gain_to_background` → `gain_during_overlay` do pydub) são aplicados; palavras-chave não suportadas **imprimem um aviso explícito** em vez de serem descartadas silenciosamente |

Insere um segmento de áudio no momento atual (com deslocamento opcional). Durante a gravação o RTM captura cada `add_sound` por meio de um hook `audio_track`, e após a renderização mixa todos os sons em uma única faixa e a integra (mux) ao MP4 produzido com ffmpeg (o fluxo de vídeo não é recodificado).

A janela ao vivo em si não emite som; o som existe apenas na saída da gravação.

#### Exemplo: `Scene.add_sound`

Dois "bipes": o primeiro 0,5 segundo após o início, com ganho de +6 dB; o segundo no instante em que o círculo termina, com o volume original como controle. Ouça onde os sons caem, depois observe o `Indicate` no círculo marcando o tempo.

```python
import os

from real_time_manim import Scene, Circle, ORANGE, Create, Indicate
from real_time_manim.vulkan_bind import MLWindow, Wait

class AddSoundDemo(Scene):
    GAIN = 6.0   #ganho de volume (dB): mude para 0 para o volume original, ou -6 para algo mais baixo

    def construct(self):
        win = MLWindow(1920, 1080)   #cria uma janela RTM
        win.scene = self   #vincula a cena manim chamada "self" à janela RTM chamada "win"
        self.play = win.play   #um método de cena chama self.play internamente, então conecte-o primeiro
        beep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beep.wav")   #o "bipe" do exemplo
        self.add_sound(beep, time_offset=0.5, gain=self.GAIN)   #um bipe 0,7.0s após o início (mais alto)
        dot = Circle(radius=0.9, color=ORANGE)   #um círculo
        self.add(dot)   #coloca o círculo na tela
        win.play(Create(dot), run_time=1.0)   #desenha este círculo ao longo de 1,0.0s
        self.add_sound(beep, time_offset=0, gain=0)   #mais um bipe agora mesmo (em 1,0.0s), sem ganho, como controle
        win.play(Indicate(dot), run_time=0.6)   #Indicate no círculo para enfatizá-lo, marcando o tempo com o segundo som
        win.play(Wait(0.6))   #espera 0,0.6s, deixando espaço para o final do som
        win.close()   #fecha a janela RTM
```

O que este código faz: logo no início registra o primeiro "bipe" (`time_offset=0.5` significa que soa 0,5 segundo a partir de agora, `gain=6.0` é perceptivelmente mais alto), depois desenha um círculo ao longo de 1 segundo. No instante em que o círculo termina registra o segundo "bipe" (sem ganho), imediatamente seguido de `Indicate` aumentando e diminuindo o círculo para marcar o tempo com esse som, e por fim espera 0,6 segundo para encerrar.

O MP4 gravado carrega sua própria faixa de áudio, e os dois "bipes" caem em 0,5 s e 1,0 s.

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/04-Subcaptions-and-Sound-sound.mp4" controls width="560"></video>

> Nota: `gain` está em **dB**; `1.5` é apenas um pouco mais alto, use em torno de `6.0` para uma diferença perceptível.
>
> O timestamp do RTM é "a posição atual da linha do tempo gravada" (avançado após cada `win.play`), então onde você coloca `add_sound` é onde o som cai; a janela de pré-visualização ao vivo não reproduz som — ouça com um player após exportar.
>
> O áudio de exemplo `beep.wav` fica em `../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM code/beep.wav`; o caminho relativo de `add_sound` é resolvido em relação ao **diretório de trabalho**, então ambas as versões rodam a partir do próprio diretório de código.

### `Scene.next_section`

```python
def next_section(self, name: str = "unnamed", section_type: str = DefaultSectionType.NORMAL, skip_animations: bool = False) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `name` | `str` | `"unnamed"` | nome da seção (não único), originalmente usado para nomes/índices dos arquivos de saída |
| `section_type` | `str` | `DefaultSectionType.NORMAL` (`"default.normal"`) | uma tag de tipo para terceiros (p.ex. ferramentas de apresentação) reconhecerem |
| `skip_animations` | `bool` | `False` | pula a renderização de todas as animações desta seção |

**A chamada é inofensiva, mas não produz nada**: a saída de seções depende da opção de linha de comando `--save_sections` e de `sections_dir` (o gravador de arquivos do manim renderiza cada seção em seu próprio clipe), e o RTM não tem linha de comando `manim` e não executa gravador de arquivos, então `next_section` apenas registra um marcador de seção em memória e nada é escrito ao final.

Para dividir um vídeo longo, escreva uma cena por seção, renderize cada uma com `fast_record_scene` e junte/corte-as com ffmpeg. Sem vídeo.

### `Scene.add_subcaption` / `play(..., subcaption=...)`

```python
def add_subcaption(self, content: str, duration: float = 1, offset: float = 0) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `content` | `str` | — | texto da sublegenda |
| `duration` | `float` | `1` | por quanto tempo a sublegenda aparece (segundos) |
| `offset` | `float` | `0` | deslocamento do tempo de início (segundos) |

Ambos os caminhos caem na mesma tabela de sublegendas em memória e exportam um `.srt` automaticamente:

* `win.play(..., subcaption=..., subcaption_duration=..., subcaption_offset=...)`: cronometrado a partir de "o tempo de início deste play + `subcaption_offset`"; se `subcaption_duration` for omitido, usa a duração real deste play.
* `self.add_subcaption(...)` (desde 2026-10-18): cronometrado a partir de **a posição atual da linha do tempo gravada** + `offset`; se `duration` for omitido, o padrão é 1 segundo — correspondendo à semântica do manim.

Quando a gravação termina (enganchada em `audio_track.apply_sounds`) um `.srt` de mesmo nome é gravado ao lado do mp4 de saída automaticamente (o arquivo só é gravado quando realmente existem sublegendas; verificado de ponta a ponta: os timestamps de ambos os caminhos de cue, chamada direta + play, caem corretamente em 0,5 s em vez do antigo t=0). Sem vídeo.

### Depuração interativa: `interactive_embed` / `embed` / `set_key_function`

```python
def interactive_embed(self) -> None:
def embed(self) -> None:
def set_key_function(self, char: str, func: Callable[[], Any]) -> None:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `char` | `str` | — | o caractere da tecla |
| `func` | `Callable[[], Any]` | — | a função executada quando essa tecla é pressionada |

Todas retornam nada. Este grupo é o recurso de depuração interativa do renderizador OpenGL:

- `interactive_embed` abre um shell IPython + pré-visualização ao vivo
- `embed` incorpora o IPython dentro da janela de pré-visualização
- `set_key_function` vincula uma única tecla

O RTM emite quadros com sua própria janela Vulkan e Timeline, não tem tal vínculo interativo, e nenhuma das três está disponível. Para mexer enquanto observa, escreva uma pequena cena e use `fast_record_scene` para renderizá-la em segundos. Sem vídeo.

---

Veja também: [Play e espera](03-Play-e-wait-a-família-play-wait.md) · [Noções básicas de Scene](01-Fundamentos-de-cena.md) · [Métodos de gravação](../../00-Introdução/03-Métodos-de-gravação.md) · [Início rápido](../../00-Introdução/02-Guia-de-início-rápido.md)
