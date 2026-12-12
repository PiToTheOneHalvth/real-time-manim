# Opções de Gravação e Janela do RTM

O RTM não tem linha de comando `manim` e não lê o `config` do manim: a **gravação** é feita pelas duas funções em `real_time_manim.record` (`fast_record_scene` offline em velocidade máxima / `record_scene` ao vivo e visível) e a **janela, o quadro e a taxa de quadros** são determinados por `MLWindow(w, h, fps=...)`: padrão 1920×1080@60, e qualquer lado par de 320–7680 px (área ≤ 33,2 Mpx) e qualquer inteiro de 1 a 240 fps são aceitos. Esta página cobre os parâmetros centrais do próprio RTM, com um clipe para cada um.

## Parâmetros

### `fast_record_scene(...)` (gravação rápida offline)

```python
def fast_record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                      hidden=True, count_only=False, segment=None, overwrite=True,
                      cleanup=True, verbose=True, jobs=None, encoder=None,
                      crf=None, preset=None, bitrate=None, threads=None,
                      vaapi_device=None, device=None) -> dict:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `scene` | classe `Scene` / instância / callable sem argumentos | — (obrigatório) | a cena a executar. **Pode preencher**: uma classe de cena (mais comum), uma instância de cena, qualquer função que não receba argumentos (ver exemplo) |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | o **caminho do arquivo** do `.mp4` de saída (não um template de diretório); subdiretórios são criados automaticamente; quando uma cena abre várias janelas, as janelas posteriores recebem `_partN` anexado |
| `fps` | `int \| None` | `None` → 60 | taxa de quadros de saída, qualquer inteiro de 1 a 240. Ela também define o `-framerate` do codificador e a grade de quadros do play; um valor fora da matriz imprime uma linha de aviso, e valor não inteiro / <1 / >240 gera `OutputFormatError` (ver exemplo) |
| `hidden` | `bool` | `True` | **Pode preencher** `True` (a janela nunca aparece, offline em velocidade máxima) / `False` (abre uma janela durante a renderização) |
| `count_only` | `bool` | `False` | modo de sondagem: apenas conta quadros, sem captura, sem renderização na GPU, sem arquivos gravados |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` exporta um **diretório BMP** por intervalo de quadros (`out_path` se torna um diretório), em vez de um único MP4 |
| `overwrite` | `bool` | `True` | quando `False`, um arquivo de destino que já existe gera `FileExistsError` |
| `cleanup` | `bool` | `True` | remove a saída transitória desta execução após a gravação; os caches compartilhados `media/Tex` / `media/texts` sobrevivem. `False` mantém também a saída transitória desta execução |
| `verbose` | `bool` | `True` | se deve imprimir a linha de progresso de cada janela |
| `jobs` | `int \| "auto" \| None` | `None` (`RTM_JOBS` muda o padrão) | processos worker, ver "Gravações paralelas" |
| `encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` | — | ver "Parâmetros do codificador" | codificador e qualidade/taxa; padrão x264 `-crf 18 -preset fast` |

**Retorna**: `dict` — `{"out_path": ..., "windows": [...], "files": [...], "with_audio": [...]}`; `files` é a saída que realmente existe no disco (vazio quando `count_only`).

**Gravações paralelas** (`jobs=N`) executam a cena em vários processos. Cada worker ainda precisa reconstruir os mobjects (cenas manim não são picklable), mas dados puros caros podem ser preparados uma vez: coloque-os em um `@classmethod prepare()` e leia com `prepared()`. O processo pai calcula uma vez e cada worker carrega o pickle.

Para não passar `jobs=` em cada chamada, defina a variável de ambiente: `export RTM_JOBS=auto` (ou `RTM_JOBS=4`), e todo `fast_record_scene` daquele shell passa a segui-la. Um argumento explícito tem prioridade, incluindo `jobs=1` para forçar uma passada com a variável definida; um valor ilegível é ignorado em vez de falhar.

Uma passada usa um núcleo de Python mais o codificador (~3 núcleos numa máquina de 16), então **dividir é o único interruptor que usa mais núcleos**. Medido numa cena de 1080 quadros: 14,0 s / 3,4 núcleos numa passada, 8,9 s / 8,5 núcleos com `RTM_JOBS=auto`.

**Mas não ligue `jobs` em clipes curtos (medido)**: cada worker precisa reimportar e reconstruir a cena (uns 2–4 s), e o `jobs="auto"` já paga o custo da sondagem mesmo quando no fim decide "não dividir" (monta um `FrameServer` e roda alguns quadros para cronometrar). Por isso um clipe de 4 s / 240 quadros fica mais lento:

| Configuração | vector | heavy | static |
| --- | --- | --- | --- |
| `jobs=None` (padrão) | 13 ms/quadro | 18 ms/quadro | 9 ms/quadro |
| `jobs="auto"` | 14 | 20 | 12 |
| `jobs=4` | 16 | 19 | 15 |

Só por volta de 20 s de clipe a conta vira: heavy em processo único 20,9 s → `jobs=4` 17,2 s (1,21×). Regra de bolso: **< 8 s use `jobs=None`; acima de 8 s use `auto`; clipes longos, ou o mesmo cenário re-renderizado várias vezes, pedem `jobs=4` fixo.**

**Os parâmetros de codificação quase não afetam a velocidade**: a diferença de tempo entre `crf` 18 (padrão) e 23 fica dentro do ruído (clipe de 4 s: text 3,24 vs 3,07 s, heavy 4,25 vs 4,41 s), e o `preset` padrão é `fast`. Ao comparar velocidade com o ManimCE, use `RTM_CRF=23` para alinhar com o 23 fixo do CE — não compare o 18 do RTM com o 23 do CE.

**Comparar velocidade com o ManimCE**: use `scripts/bench/compare.py` (para cada caso, alterna RTM→CE e pega a mediana de 3 execuções); não rode em duas levas — o mesmo notebook varia ±15% de um momento para outro. O `max_inflight_encoders` do CE (variável `CE_INFLIGHT`) não é alavanca aqui: de 1→4 não houve mudança medida (vector 29→30, heavy 105→107, imagem 133→145 ms/quadro), porque o CE está preso na rasterização de CPU, não na codificação. Medido em 1080p60, clipe de 4 s, RTM `crf=23`: vector 13 vs 29 (2,2×), heavy 18 vs 105 (5,8×), text 13 vs 25 (1,9×), static 9 vs 19 (2,1×), imagem 10 vs 133 (13×), imagem+máscara 9 vs 236 (26×).

> Um clipe com `jobs=N` renderiza **os mesmos quadros** que uma passada (`jobs=None`) — verificado quadro a quadro com 240 e 1080, incluindo cenas com updater —, mas os dois `.mp4` não são idênticos byte a byte: cada worker codifica o seu segmento e as partes são unidas com `-c copy`, então cada segmento começa num IDR e o x264 reconstrói esses quadros de forma ligeiramente diferente. Para julgar se o *renderizador* concorda, codifique sem perdas (`crf=0`, onde a reconstrução é a entrada) e compare quadros; os comandos estão em `tests/README.md`. Cenas que dependem dos efeitos de `finish()` de cada animação devem continuar com `jobs=None`.

```python
from real_time_manim import Scene, prepared, shared_prepare

class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}      # apenas numpy/dicts/lists

    def construct(self):
        data = prepared()                      # None fora de uma gravação
        world = shared_prepare("world-v3", build_world)   # também uma vez
```

`prepared()` retorna `None` quando a cena é executada diretamente (sem gravador), então mantenha um fallback se a cena também precisar rodar sozinha. `shared_prepare(key, builder, version=...)` é um pequeno cache entre processos para casos em que reestruturar em um classmethod é inconveniente; incremente `version` quando as entradas do builder mudarem.

#### Exemplo: `scene` (classe / instância / callable sem argumentos)

A mesma cena gravada três vezes com três estilos de passagem diferentes: passe a classe (o RTM constrói uma instância por conta própria e executa `setup()`+`construct()`), passe uma instância, passe uma função que não recebe argumentos.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class SceneFormDemo(Scene):
    TAG = "scene = class"   # estilo de passagem: classe / instância / callable sem argumentos

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        label = Text(self.TAG, font_size=40, color=YELLOW).to_edge(UP)   # mostra o estilo de passagem atual na tela
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # quadrado azul
        self.add(label)   # coloca o rótulo na cena
        win.play(Create(sq), run_time=0.8)   # desenha o quadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # aumenta o quadrado
        win.play(Wait(0.5))   # espera 0,5s
        win.close()   # fecha a janela RTM


class SceneFormInstance(SceneFormDemo):
    TAG = "scene = instance"   # mesma cena, alterada para a forma de instância


class SceneFormCallable(SceneFormDemo):
    TAG = "scene = callable"   # mesma cena, alterada para a forma de callable sem argumentos


def run_callable():
    SceneFormCallable().construct()   # forma de callable sem argumentos: uma função que não recebe argumentos, executa a cena até o fim


if __name__ == "__main__" and ("scene_forms" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(SceneFormDemo, out_path="scene_class.mp4", verbose=True)   # classe: a forma mais comum
    fast_record_scene(SceneFormInstance(), out_path="scene_instance.mp4", verbose=True)   # instância: construa você mesmo e passe
    fast_record_scene(run_callable, out_path="scene_callable.mp4", verbose=True)   # callable sem argumentos: todo o fluxo é escrito por você
```

O que este código faz: as três subclasses apenas trocam o rótulo para `scene = class` / `scene = instance` / `scene = callable`, e o conteúdo da cena é exatamente o mesmo; então três chamadas `fast_record_scene` a gravam nas três formas **classe, instância, callable sem argumentos**, e os três clipes produzidos correspondem aos três painéis do vídeo.

Quando você passa uma classe, o RTM constrói uma instância para você e executa `setup()`+`construct()`; quando você passa uma instância, ele executa a que você forneceu; quando você passa uma função, ele apenas a chama, e o que ela executa depende inteiramente dela (no exemplo é `SceneFormCallable().construct()`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-scene_forms.mp4" controls width="560"></video>

> Nota: quando você passa um callable sem argumentos, o RTM **não** chama `setup()` por você — se sua cena depende de `setup()` (por exemplo, a caixa de enquadramento do `MovingCameraScene` é construída em `setup()`), passe uma classe/instância ou chame-o você mesmo na função. Para o uso cotidiano, basta passar a classe.

#### Exemplo: `out_path` (caminho de saída)

`out_path` é simplesmente "onde o arquivo cai": dê o caminho do arquivo diretamente, subdiretórios inexistentes são criados automaticamente, e ele não passa pelo conjunto de templates de diretório `media_dir`.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class OutPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        label = Text("out_path = clips/demo.mp4", font_size=38,
                     color=YELLOW).to_edge(UP)   # mostra o caminho de saída na tela
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # quadrado azul
        self.add(label)   # coloca o rótulo na cena
        win.play(Create(sq), run_time=0.8)   # desenha o quadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # aumenta o quadrado
        win.play(Wait(0.5))   # espera 0,5s
        win.close()   # fecha a janela RTM


if __name__ == "__main__" and ("out_path" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(OutPathDemo, out_path="clips/demo.mp4", verbose=True)   # out_path fornece o caminho do arquivo diretamente, subdiretórios são criados automaticamente
```

O que este código faz: o conteúdo da cena é o mesmo do exemplo anterior, exceto que a chamada tem `out_path="clips/demo.mp4"` — a saída cai diretamente em `demo.mp4` sob o subdiretório `clips/`, e `clips/` é criado automaticamente se não existir.

O vídeo incorporado na página é este próprio arquivo (finalmente publicado, seguindo a convenção de nomes, como `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4`).

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-out_path.mp4" controls width="560"></video>

> Nota:
>
> - Quando `out_path` não é passado, ele grava em `~/Downloads/output.mp4` por padrão, e é fácil encher acidentalmente o diretório de downloads da área de trabalho — é melhor fornecer um caminho explícito sempre.
> - Em uma cena com várias janelas, a segunda janela grava `xxx_part2.mp4`; não deixe que isso colida com um nome de arquivo que você mesmo forneceu.

#### Exemplo: `fps` (taxa de quadros configurável)

A mesma cena pede `fps=30` e `fps=60` e grava um clipe para cada: **os dois saem na taxa pedida** — 30 fps dá 57 quadros, 60 fps dá 114 quadros, e a duração dos dois é 1,90 s. A grade de quadros (`ce_frame_count`) também é montada nessa taxa, então o avanço de `scene.time` e o ritmo da animação acompanham a taxa de quadros — não é o clipe de 60 fps acelerado ou desacelerado.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class FpsDemo(Scene):
    FPS = 30   #taxa pedida: com 30 sai mesmo 30 fps (a contagem de quadros é metade da de 60 fps)

    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        label = Text("fps = %d" % self.FPS, font_size=40, color=YELLOW).to_edge(UP)   # mostra a taxa de quadros solicitada na tela
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # quadrado azul
        self.add(label)   # coloca o rótulo na cena
        win.play(Create(sq), run_time=0.8)   # desenha o quadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # aumenta o quadrado
        win.play(Wait(0.5))   # espera 0,5s
        win.close()   # fecha a janela RTM


class FpsDemo60(FpsDemo):
    FPS = 60   #o mesmo cenário, pedindo 60 fps


if __name__ == "__main__" and ("fps" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(FpsDemo, out_path="fps_30.mp4", fps=30, verbose=True)   #fps=30: sai a 30 fps (a grade de quadros também vira 30)
    fast_record_scene(FpsDemo60, out_path="fps_60.mp4", fps=60, verbose=True)   #fps=60: o mesmo cenário, 114 quadros
```

O que este código faz: os dois clipes só diferem em `fps=30` / `fps=60` na chamada (a cena apenas imprime o número no rótulo). A diferença está toda na linha do tempo: o de 30 fps tem 57 quadros em 1,90 s e o de 60 fps tem 114, com a mesma velocidade de movimento na tela.

30 fps (1920×1080, 57 quadros):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-30.mp4" controls width="560"></video>

60 fps (1920×1080, 114 quadros):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-fps-60.mp4" controls width="560"></video>

> Nota: inteiros fora da matriz (por exemplo 75) ainda renderizam, apenas imprimindo uma linha `[rtm] 75 fps is outside the tested rates ...`; valor não inteiro, <1 ou >240 gera `OutputFormatError`, não vira 60 em silêncio.

#### Exemplo: `count_only` / `segment` / `overwrite` / `cleanup` / `verbose` (sem clipe)

Esses cinco parâmetros mudam "se grava, onde grava, se sobrescreve, se mantém o diretório temporário, se fala"; o conteúdo da imagem é exatamente o mesmo (pode nem produzir um vídeo), então são fornecidos apenas o código e a saída medida, sem vídeo. A sondagem abaixo está no script de demonstração; execute `python 05-RTM-Record-and-Window-Options.py probes` para reproduzi-la:

```python
if __name__ == "__main__" and "probes" in sys.argv[1:]:
    result = fast_record_scene(FpsDemo, out_path="probe_count.mp4", count_only=True, verbose=True)   # count_only: apenas conta quadros, sem captura e sem arquivo
    print("count_only return value: ", result)   # out_path é retornado como de costume, mas o arquivo não está no disco
    fast_record_scene(FpsDemo, out_path="probe_bmp", segment=(0, 30), verbose=True)   # segment: exporta um diretório BMP por intervalo de quadros, não um MP4
    fast_record_scene(FpsDemo, out_path="probe_clean.mp4", cleanup=False, verbose=True)   # cleanup=False: mantém a saída transitória desta execução
    try:
        fast_record_scene(FpsDemo, out_path="probe_clean.mp4", overwrite=False, verbose=True)   # overwrite=False: erro se o destino já existir
    except FileExistsError as exc:
        print("overwrite=False error: ", exc)   # FileExistsError: o destino já existe
    fast_record_scene(FpsDemo, out_path="probe_quiet.mp4", verbose=False)   # verbose=False: não imprime linhas de progresso
```

Saída medida (em ordem):

| Parâmetro | Comportamento medido |
| --- | --- |
| `count_only=True` | imprime `[FastRecord] Count: 114 frames`, não grava arquivos; o `files` do valor de retorno é uma lista vazia |
| `segment=(0, 30)` | imprime `[FastRecord] BMP mode (0, 30)` e `[FastRecord] BMP: 30 frames in ...`; o diretório contém `frame_000000.bmp` ~ `frame_000029.bmp` |
| `cleanup=False` | a saída transitória desta execução permanece no lugar (por padrão apenas ela é removida; caches compartilhados sempre sobrevivem) |
| `overwrite=False` | quando o destino já existe, gera `FileExistsError: target already exists: ... (pass overwrite=True to replace it)` |
| `verbose=False` | não imprime linhas de progresso como `[record] window #1 -> ...` / `[FastRecord] ...` |

> Nota:
>
> - `segment` exporta uma **sequência BMP** (não comprimida, ocupa muito espaço em disco); use-a para se conectar a uma cadeia de ferramentas quadro a quadro; se você só quer saber "quantos quadros esta animação tem", use `count_only=True`, que é o mais rápido.
> - A proteção de `overwrite=False` só verifica se o arquivo existe, não compara conteúdo — é bem adequada para evitar sobrescritas em scripts em lote.

### `record_scene(...)` (gravação ao vivo com janela visível)

```python
def record_scene(scene, out_path=None, *, fps=None, width=None, height=None,
                 overwrite=True, cleanup=True, verbose=True, encoder=None,
                 crf=None, preset=None, bitrate=None, threads=None,
                 vaapi_device=None, device=None) -> dict:
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `scene` | classe `Scene` / instância / callable sem argumentos | — (obrigatório) | a cena a executar, as três formas são as mesmas de `fast_record_scene` |
| `out_path` | `str \| None` | `None` → `~/Downloads/output.mp4` | o caminho do arquivo `.mp4` de saída, igual ao acima |
| `fps` | `int \| None` | `None` → a taxa da própria janela (padrão 60) | taxa de captura, qualquer inteiro de 1 a 240; uma taxa não testada só avisa uma vez |
| `overwrite` | `bool` | `True` | igual a `fast_record_scene` |
| `cleanup` | `bool` | `True` | igual a `fast_record_scene` |
| `verbose` | `bool` | `True` | igual a `fast_record_scene` |
| `encoder` etc. | — | ver "Parâmetros do codificador" | igual a `fast_record_scene` (o pipeline ao vivo também vai direto para o ffmpeg) |

A única diferença em relação a `fast_record_scene` é uma coisa: **a janela precisa estar visível**; a animação toca em tempo real e uma thread em segundo plano captura a tela enquanto assiste (por baixo dos panos é `win.start_record(...)` ... `win.stop_record()`). Serve para situações em que você renderiza enquanto mostra para alguém; para produção de clipes em lote, `fast_record_scene` é muito mais rápido.

#### Exemplo: `record_scene`

A mesma animação passa pela gravação ao vivo: uma janela visível aparece, ela toca até o fim pelo relógio de parede, e uma thread em segundo plano captura a tela e compõe um mp4.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class RecordSceneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela RTM
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        label = Text("record_scene = live window", font_size=38,
                     color=YELLOW).to_edge(UP)   # gravação ao vivo: a janela fica visível
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # quadrado azul
        self.add(label)   # coloca o rótulo na cena
        win.play(Create(sq), run_time=0.8)   # desenha o quadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # aumenta o quadrado
        win.play(Wait(0.5))   # espera 0,5s
        win.close()   # fecha a janela RTM


if __name__ == "__main__" and ("record_scene" in sys.argv[1:] or not sys.argv[1:]):
    record_scene(RecordSceneDemo, out_path="record_scene.mp4", fps=60, verbose=True)   # gravação ao vivo com janela visível: abre uma janela, executa em tempo real
```

O que este código faz: o conteúdo da cena é o mesmo de antes (o rótulo é trocado para `record_scene = live window`), mas a gravação passa por `record_scene` — você verá a janela realmente aparecer e tocar a animação até o fim, o console imprime `[Record] Recording to ... at 60 fps`, e ao final ele reporta `Captured N frames in X.Xs (... fps), encoding ...`.

A temporização do vídeo de saída corresponde à reprodução real.

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-record_scene.mp4" controls width="560"></video>

> Nota: a **contagem de quadros da gravação ao vivo não tem garantia de alinhamento com a renderização offline** — ela segue o relógio de parede (incluindo o tempo de inicialização/finalização da janela), e a velocidade de captura também é limitada pelo desempenho da máquina (nesta máquina, medida em cerca de 6,5 quadros/segundo de captura; o clipe é reorganizado para 60fps pela duração real, então a imagem fica um pouco tremida mas o ritmo está correto: 130 quadros / 2,17s, em comparação com os 114 quadros / 1,90s offline).
>
> Para saída reproduzível em nível de quadro, use `fast_record_scene`.

### Parâmetros do codificador (`encoder` / `crf` / `preset` / `bitrate` / `threads` / `vaapi_device`)

As duas funções de gravação aceitam o mesmo conjunto de parâmetros de codificação, e os padrões são a origem de todos os números e de todos os clipes deste manual: **x264 `-crf 18 -preset fast`**. Sem passar nenhum deles, o comando do ffmpeg fica byte a byte igual ao de antes.

| Parâmetro | Variável de ambiente | Padrão | Descrição |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | qualquer codificador H.264 do ffmpeg: `h264_vaapi` (iGPU/dGPU no Linux), `h264_nvenc` (NVIDIA), `h264_qsv` (Intel QSV), `h264_videotoolbox` (macOS) |
| `crf` | `RTM_VIDEO_CRF` | `18` | qualidade 0–51 (menor é melhor): o CRF do x264, o CQ do NVENC, o QP do VAAPI, o global_quality do QSV. Em codificador de hardware, use isto no lugar da taxa de bits |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | faixa de velocidade do x264 / NVENC (`ultrafast` … `veryslow`); codificadores sem essa opção a ignoram |
| `bitrate` | `RTM_VIDEO_BITRATE` | padrão do hardware `12M` | usar taxa de bits em vez de qualidade; o `-bufsize` recebe o dobro da taxa |
| `threads` | — | o codificador escolhe | limita as threads de codificação; com `jobs=N` em paralelo é calculado como `(cpu - jobs) / jobs` |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | o primeiro `/dev/dri/renderD*` | nó de renderização dos `*_vaapi`; se a máquina não tiver, gera `ValueError` e sugere voltar para `libx264` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   #codificação por hardware no Linux
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")   #NVIDIA ao vivo
```

Medido (iGPU Intel Arc, 1080p60, imagem mudando a cada quadro): o `h264_vaapi` codifica um quadro em **5,3 ms**, e o x264 na mesma qualidade leva **14,2 ms** — 6× menos tempo de CPU (com `crf=20`, PSNR 47 dB em relação à fonte). Mas um cenário do RTM normalmente bate primeiro no limite de renderização, então a codificação por hardware principalmente poupa CPU e libera núcleos para `jobs=N`; o padrão continua x264, e os clipes e dados de benchmark existentes não mudam.

> O VAAPI exige o driver iHD da Intel instalado no sistema (`intel-media-driver`), senão o ffmpeg reporta `Failed to initialise VAAPI connection`. Quando o codificador não está disponível, o erro é do próprio ffmpeg (`Unknown encoder ...`), e **não há recuo silencioso para o x264**.

### macOS: VideoToolbox (padrão)

No macOS, a gravação offline **já não passa pelo pipeline do ffmpeg por padrão**: o quadro vai direto da GPU para o VideoToolbox (AVAssetWriter), sem readback em 1080p e sem pipe; a gravação oculta também pula o present da janela (`RTM_NO_PRESENT`, ligado por padrão no macOS). Medido num M4 (1080p60, 240 quadros, 5 vezes):

| Cenário | CE 0.21 | RTM padrão (VT) | pipe forçado (`RTM_MAC_VT=0`) |
| --- | ---: | ---: | ---: |
| text | 10 ms/quadro | **10** | 12 |
| static | 8 | **8** | 8 |

- **`RTM_MAC_VT=0`** volta ao pipeline x264; os "parâmetros do codificador" acima só valem para o pipeline, não para o VT.
- **`RTM_VT_BITRATE`** (padrão `12000000`) define a taxa de bits alvo do media engine.
- Se a build não tiver `Vulkan_VTStart` (dylib antiga) ou a máquina não tiver codificador de hardware, **cai automaticamente** para o pipeline, sem erro.
- Verificação de regressão: `python scripts/bench/mac_vt_verify.py` (hold congelado de 240 quadros, framemd5 igual com e sem present, pipe byte a byte igual).

### Chaves de execução (diagnóstico / camada estática / aviso de compilação)

Estas chaves não entram na assinatura das funções: são variáveis de ambiente, e qualquer valor não vazio as ativa:

| Variável de ambiente | Padrão | Efeito |
| --- | --- | --- |
| `RTM_DIAGNOSTICS` | não definida | não vazia: imprime uma linha de estatísticas ao fim de cada `play` (ver abaixo) |
| `RTM_NO_STATIC_LAYER` | não definida (camada estática ligada) | não vazia: desliga a camada estática e redesenha tudo a cada quadro |
| `RTM_NO_PRESENT` | liga sozinha na gravação oculta + macOS | `1` / `0` força ligar ou desligar (X11 e Windows não forçam) |
| `RTM_WAIT_POPUP` | `1` | `0`: desliga a janelinha de espera da compilação de fórmulas |
| `RTM_WAIT_POPUP_DELAY` | `0.35` | quanto esperar antes de a janelinha aparecer (segundos) |
| `RTM_WAIT_ICON` | `wait.ico` embutido | ícone personalizado da janelinha |
| `RTM_LANG` | segue o sistema | idioma da janelinha: `zh` / `en` / `ja` / `ko` |

#### `RTM_DIAGNOSTICS=1`: uma linha por `play`

```text
[rtm] play 1: 240f 1.79s | static=on mesh=0v tex_uploads=0 post=off
```

| Campo | Significado |
| --- | --- |
| `240f` / `1.79s` | quadros e tempo de parede deste `play` |
| `static=on` / `off` | se a camada estática valeu neste trecho |
| `mesh=0v` | vértices do maior lote de malha 3D deste trecho |
| `tex_uploads` | quantas texturas foram enviadas neste trecho |
| `post=off` | se o brilho / tonemap (`set_post`) estava ligado |

É o caminho mais direto para achar "qual trecho está lento": renderização lenta, olhe `static`; textura trocando muito, olhe `tex_uploads`; cena 3D, olhe `mesh`.

#### Camada estática (ligada por padrão, desliga com `RTM_NO_STATIC_LAYER`)

Na gravação offline oculta (`fast_record_scene`, `hidden=True` por padrão), sempre que um `play` consegue provar que uma parte **não vai mudar** (sem updater, sem malha 3D, sem câmera personalizada / imagem de câmera), o RTM a assa numa imagem e, nos quadros seguintes, redesenha só os mobjects que se movem. No `RTM_DIAGNOSTICS`, `static=on` indica que ela está atuando.

**O que é assado é sempre o trecho "antes da primeira raiz que se move"**: a camada estática é desenhada uma vez como fundo, então objetos estáticos que vêm depois de um objeto que se move (por exemplo um painel de título por cima da animação) não entram no bake e continuam sendo desenhados depois, na ordem original — a mesma regra do sufixo `static_mobjects` do ManimCE. Um `static=off` também pode ser só a ausência desse prefixo estático.

Benchmark de static nesta máquina (1200 quadrados + 8 rótulos + um quadrado girando, 240 quadros): **15 ms/quadro**; com `RTM_NO_STATIC_LAYER=1` desligada, **70 ms/quadro**.

> Ligar e desligar **não dá exatamente os mesmos bytes**: comparando quadro a quadro com codificação sem perdas (`encoder="ffv1"`), neste cenário cerca de **0,15%** dos pixels diferem (a maior diferença fica em torno de 20 níveis), todos nos pontos onde a borda antialiasada de um objeto que se move se sobrepõe à borda antialiasada de um objeto estático — a camada estática resolve o conteúdo estático numa imagem e depois compõe, e a ordem dessas duas camadas de AA não é reproduzível. O `static_image` do ManimCE faz o mesmo, então não é um desvio exclusivo do RTM. O md5 do `mp4` muda por inteiro porque o codificador propaga esse resíduo — não use o md5 como medida de diferença de renderização. Para reproduzir estritamente um arquivo existente, regrave com `RTM_NO_STATIC_LAYER=1`.

### `MLWindow(w, h, hidden, device)` (janela e quadro)

```python
def __init__(self, w=None, h=None, hidden=None, *, fps=None, device=None):
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `w` | `int \| None` | `None` → 1920 | largura de saída (pixels). Qualquer par de 320–7680 é aceito; ímpar, <320, >7680 ou área >33,2 Mpx gera `OutputFormatError` |
| `h` | `int \| None` | `None` → 1080 | altura de saída, idem; `w*h` define `config.frame_width = frame_height * w / h` |
| `fps` | `int \| None` | `None` → 60 | taxa de quadros de saída, inteiro 1–240 (argumento nomeado) |
| `hidden` | `bool \| None` | `None` → segue o atributo de classe `_hidden_default` | **Pode preencher** `True` (constrói como janela oculta) / `False` / `None` (segue o padrão). Normalmente não é passado diretamente: `fast_record_scene(hidden=...)` já o definiu para você |
| `device` | `int \| str \| None` | `None` → automático | qual placa usar, ver "Escolher a placa" abaixo |

#### Escolher a placa (`device` / `RTM_VULKAN_DEVICE`)

O padrão **prefere a placa dedicada**: em máquina com gráficos híbridos ele não pega mais em silêncio a primeira enumerada (normalmente a integrada). Na inicialização da janela ele imprime a placa usada:

```text
[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]
```

| Forma | Significado |
| --- | --- |
| omitido / `None` / `"auto"` | prefere `discrete`; sem ela, o dispositivo com mais VRAM |
| `0`, `1` … | índice de `vkEnumeratePhysicalDevices` |
| `"discrete"` / `"integrated"` / `"virtual"` / `"cpu"` | o dispositivo com mais VRAM desse tipo |
| `"5080"`, `"nvidia"`, `"radeon"` | **substring do nome**, sem diferenciar maiúsculas de minúsculas |

`MLWindow`, `fast_record_scene`, `record_scene` e `FrameServer` aceitam `device=`, e também dá para definir direto a variável `RTM_VULKAN_DEVICE`. **Se não casar com nada, ele lista todos os dispositivos e dá erro**, não troca de placa em silêncio:

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   #por nome
MLWindow(1920, 1080, device=0)                          #por índice
record_scene(MyScene, "live.mp4", device="discrete")    #por tipo
```

**Especificação de saída**: o padrão é `1920×1080@60` (`SUPPORTED_WIDTH/HEIGHT/FPS` são apenas valores padrão, não limites). O tamanho e a taxa pedidos são respeitados; a validação fica concentrada em `real_time_manim/output_format.py`: lados pares de 320–7680 px, área ≤ 33,2 Mpx, taxa inteira de 1–240; combinações válidas fora da matriz imprimem uma linha de aviso, e valores absurdos geram `OutputFormatError` nomeando a regra. Fora de 16:9, `config.frame_width` segue a razão de pixels (`8 * w / h`), então os pontos de `to_edge`/`to_corner` caem como no ManimCE.

Depois que a janela é criada, `win.scene = self` vincula a cena manim a ela, `win.play(...)` conduz a reprodução, e `win.close()` finaliza (quando **envolvido pelo auxiliar de gravação**, ele também encerra a codificação no caminho: `record._AutoRecord` executa `_finish_fast_record()` / `stop_record()` antes do `MLWindow.close()` real, veja a seção `enable_fast_record` nesta página).

#### Exemplo: `w` / `h` / `hidden` (um grupo de parâmetros fortemente relacionados)

Os dois clipes pedem um tamanho cada (960×540 / 1080×1080), e a saída é exatamente esses dois tamanhos — a janela deixa de participar da decisão do tamanho de saída, e mostrar ou ocultar só influi em a janela aparecer ou não na área de trabalho. O trecho 1:1 também demonstra a nova regra de proporção: `frame_width` vira 8, e a centralização e o ponto de `to_edge(UP)` batem com o ManimCE.

```python
import sys

from real_time_manim import Scene, Square, Text, BLUE, YELLOW, UP, Create
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene, record_scene

class MLWindowDemo(Scene):
    SIZE = "MLWindow(1920, 1080)  hidden=True"   #parâmetros da janela: tamanho + se está oculta
    W, H = 960, 540   #tamanho da janela: pede quanto, sai quanto (lados pares, 320–7680)

    def construct(self):
        win = MLWindow(self.W, self.H)   # cria uma janela RTM: "w" / "h" são exatamente estes dois parâmetros
        win.scene = self   # vincula a janela manim chamada "self" à janela RTM chamada "win"
        label = Text(self.SIZE, font_size=38, color=YELLOW).to_edge(UP)   # mostra este conjunto de parâmetros de janela na tela
        sq = Square(side_length=1.8, color=BLUE).set_fill(BLUE, 0.5).set_stroke(width=4)   # quadrado azul
        self.add(label)   # coloca o rótulo na cena
        win.play(Create(sq), run_time=0.8)   # desenha o quadrado
        win.play(sq.animate.scale(1.2), run_time=0.6)   # aumenta o quadrado
        win.play(Wait(0.5))   # espera 0,5s
        win.close()   # fecha a janela RTM


class MLWindowBig(MLWindowDemo):
    SIZE = "MLWindow(1080, 1080)"   #muda para 1:1: a largura do quadro vira 8 conforme a razão de pixels (frame_width = 8 * w / h)
    W, H = 1080, 1080   #saída quadrada: to_edge(UP) / centralização continuam iguais aos do ManimCE


if __name__ == "__main__" and ("mlwindow" in sys.argv[1:] or not sys.argv[1:]):
    fast_record_scene(MLWindowDemo, out_path="mlwin_small.mp4", hidden=True, verbose=True)   #hidden=True: a janela nunca aparece (use sempre em tamanhos que não cabem na tela)
    fast_record_scene(MLWindowBig, out_path="mlwin_big.mp4", hidden=True, verbose=True)   #saída 1:1: a posição dos elementos centrais é decidida por frame_width
```

O que este código faz: `MLWindowDemo` pede `MLWindow(1920, 1080)` e `MLWindowBig` pede `MLWindow(1080, 1080)`; as duas gravações usam `hidden=True` (offline em velocidade máxima, sem popup), e o rótulo escreve na tela o tamanho pedido.

960×540 (16:9):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-540.mp4" controls width="560"></video>

1080×1080 (1:1, `frame_width` = 8):

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/05-RTM-Record-and-Window-Options-mlwindow-1080.mp4" controls width="560"></video>

> Nota:
>
> - O tamanho de uma janela visível (`hidden=False`) é decidido pelo gerenciador de janelas: tamanhos que não cabem na tela são reescritos por ele, e a gravação escala do drawable real de volta para o tamanho pedido; para tamanhos grandes exatos use `hidden=True`.
> - Com `hidden=False` a janela rouba o foco, e fecha automaticamente após a gravação.

### `MLWindow.set_post(...)` (bloom / tonemap)

```python
def set_post(self, enabled=True, *, bloom=None, threshold=None, knee=None,
             exposure=None, radius=None, tonemap=None)
```

Ativa o passe de pós-processamento nativo para esta janela. Tudo é opcional; um parâmetro que você omitir mantém seu valor atual.

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `enabled` | `bool` | `True` | `False` pula a cópia e todos os passes de pós-processamento; a imagem então é exatamente o caminho sem pós-processamento |
| `bloom` | `float` | `0.6` | quanto de realce desfocado é adicionado (`0` desativa o brilho) |
| `threshold` | `float` | `0.82` | luma acima do qual um pixel alimenta o passe de brilho |
| `knee` | `float` | `0.12` | largura do soft-knee em torno de `threshold` |
| `exposure` | `float` | `1.0` | multiplicador antes da curva de tom |
| `radius` | `float` | `1.6` | raio do desfoque em texels de meia resolução |
| `tonemap` | `str` | `"none"` | `"none"`, `"aces"` ou `"reinhard"` |

```python
class BloomDemo(Scene):
    def construct(self):
        win = MLWindow()
        win.scene = self
        win.set_post(bloom=0.9, threshold=0.65, tonemap="aces")
        self.add(Circle(radius=1.2, color=WHITE, fill_opacity=1, stroke_width=0))
        win.play(Wait(1.0))
        win.close()
```

Notas:

- O passe é executado após a cena ser resolvida e antes da leitura de volta/apresentação, então `win.screenshot(...)`, `fast_record_scene` e `record_scene` todos o incluem.
- `set_post(bloom=0, tonemap="none")` é idêntico em pixels a deixar o pós-processamento desligado.
- `tonemap="aces"` é um grade real (branco 255 se torna ~204 e os tons médios sobem). Compense com `exposure` quando usá-lo em uma cena já clara; `"none"` mantém a imagem base intacta e apenas adiciona o brilho.
- O custo é uma cópia em resolução cheia mais passes em resolução de um quarto; medido em 1080p, fica dentro do ruído do tempo de quadro.
- Sem código: `RTM_POST=1` (ou `RTM_POST=aces`) o ativa para todas as janelas; `RTM_POST_BLOOM`, `RTM_POST_THRESHOLD`, `RTM_POST_KNEE`, `RTM_POST_EXPOSURE`, `RTM_POST_RADIUS` e `RTM_POST_TONEMAP` substituem os valores.

### `MLWindow.enable_fast_record(...)` (o ponto de entrada de gravação de baixo nível)

```python
def enable_fast_record(self, path, fps=None, segment=None, hidden=True,
                       count_only=False, encoder=None, crf=None, preset=None,
                       bitrate=None, threads=None, vaapi_device=None):
```

| Parâmetro | Tipo | Padrão | Descrição |
| --- | --- | --- | --- |
| `path` | `str` | — (obrigatório) | o caminho de saída MP4 (modo pipe), ou o diretório de quadros BMP no modo `segment` |
| `fps` | `int \| None` | `None` → 60 | taxa de quadros; inteiro 1–240, e um valor fora da matriz imprime uma linha de aviso |
| `segment` | `tuple \| None` | `None` | `(start_frame, end_frame)` → modo de diretório BMP |
| `hidden` | `bool` | `True` | oculta a janela (no win32 `ShowWindow(SW_HIDE)`) |
| `count_only` | `bool` | `False` | apenas conta quadros: sem captura, sem renderização na GPU |

Dentro de `fast_record_scene`, isto é exatamente o que é chamado após criar um `MLWindow`; **a finalização da codificação é feita pelo `close` envolvido pelo `record._AutoRecord` instalado por `fast_record_scene` / `record_scene`, que primeiro chama `_finish_fast_record()` (ou `stop_record()`), e então executa o `MLWindow.close()` real** (`record.py:181-186`, `window/recording.py:217-221`).

Para o uso cotidiano, `fast_record_scene` basta; use esta camada apenas quando precisar controlar a janela diretamente. A contraparte de baixo nível da gravação ao vivo é `win.start_record(path, fps=60)` ... `win.stop_record()` (este par é o que `record_scene` usa).

Esta seção não tem clipe: cada um de seus parâmetros compartilha o nome e o significado de `fast_record_scene`, e o efeito na tela está nos exemplos correspondentes acima.

> Nota: usar esta camada diretamente significa que você é responsável pela finalização — o `MLWindow.close()` em si **não faz a finalização da codificação da gravação**, e **chamar `enable_fast_record(...)` + `win.close()` manualmente não finaliza**; você deve chamar o interno `win._finish_fast_record()` (API interna, não necessária em cenas normais). Se você esquecer (passando por `fast_record_scene`, isso significa esquecer `win.close()`), o pipe do ffmpeg não é fechado, e o vídeo fica incompleto / não existe.
>
> Além disso, os nomes de arquivo BMP gravados no modo `segment` começam em `frame_000000.bmp`; ordene-os conforme necessário.

**Resumo**: três coisas produzem um clipe — passe a cena para `fast_record_scene` (ou `record_scene` se quiser uma janela visível), dê o arquivo para `out_path`, e o formato (largura, altura, taxa de quadros) vem de `MLWindow(w, h, fps=...)` ou dos `width=/height=/fps=` da função de gravação; todo outro hábito de `config`/linha de comando deve ser abandonado.

A cor de fundo é a única chave de config conectada, veja [01-Qualidade-e-Saída](01-Qualidade-e-Saída.md).

Status dos clipes: `scene_forms` 342 quadros / 5,70s, `out_path` 114 quadros / 1,90s, `fps-30` 57 quadros / 1,90s (30 fps), `fps-60` 114 quadros / 1,90s, `mlwindow-540` e `mlwindow-1080` 114 quadros / 1,90s cada; `record_scene` 130 quadros / 2,17s. Os dois clipes de fps ficam alinhados quadro a quadro e só diferem no número de quadros — que é justamente a prova de que a taxa foi realmente adotada.

---

Veja também: [01-Qualidade-e-Saída](01-Qualidade-e-Saída.md) | [03-Caminhos-e-Janelas](03-Caminhos-e-Janelas.md) | [04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM](04-Folha-de-consulta-da-CLI-do-ManimCE-não-suportada-pelo-RTM.md)
