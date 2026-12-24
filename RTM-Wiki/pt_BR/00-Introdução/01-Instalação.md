# Instalação

Esta página orienta você na instalação de todas as dependências do real-time-manim. O real-time-manim roda em **Windows 10/11**, **macOS** e **Linux** (X11, ou um desktop Wayland via XWayland). Os pacotes são específicos por plataforma: os wheels do Windows e do macOS (Apple Silicon) já trazem a biblioteca nativa; no Linux, o PyPI instala a partir do sdist, que já contém um `vulkan_core.so` x86-64 pré-compilado (um wheel Linux x86-64 também é anexado a cada GitHub Release); outras plataformas ou arquiteturas compilam uma vez, como abaixo. Requer Python 3.11 ou mais novo.

Depois que tudo aqui estiver instalado, leia o [Início rápido](02-Guia-de-início-rápido.md) para renderizar sua primeira animação.

## A lista de instalação

| Dependência | Para que serve | Obrigatória? |
| --- | --- | --- |
| Python 3.11+ | O interpretador que executa o real-time-manim | Obrigatória |
| real-time-manim | O próprio RTM (vem com seu próprio ManimCE 0.21.0 — **não instale o manim separadamente**) | Obrigatória |
| Vulkan (MoltenVK no macOS) | O motor de renderização do RTM | Obrigatória |
| ffmpeg | Compõe os quadros em um mp4 durante a gravação | Obrigatória para gravação de vídeo |
| typst | Backend de compilação das fórmulas `MathTex` (com ele você não precisa de LaTeX para fórmulas) | Opcional |
| LaTeX (TeX Live / MacTeX / MiKTeX) | Sempre necessário para fórmulas de texto `Tex`; também necessário para `MathTex` sem typst | Opcional |

## 1. Instalar o Python

Baixe e instale o **Python 3.11 ou superior** em [python.org](https://www.python.org/downloads/), marcando "Add Python to PATH" durante a instalação (Windows).

Verifique em um terminal:

```bash
python3 --version
```

Se ele imprimir uma versão (3.11 ou superior), siga em frente.

## 2. Criar um ambiente virtual (recomendado)

Recomendamos dar a cada projeto real-time-manim seu próprio ambiente virtual, para que seus pacotes não entrem em conflito com outros projetos:

```bash
python3 -m venv .venv   # cria o ambiente virtual no diretório do projeto
```

Ative-o antes de cada uso (o terminal do VS Code oferecerá ativá-lo para você):

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. Instalar o real-time-manim

```bash
pip install real-time-manim            # apenas o pacote
pip install "real-time-manim[typst]"   # pacote + typst (recomendado: fórmulas MathTex sem LaTeX)
```

O extra `[typst]` também instala `typst>=0.14`, após o que `MathTex` funciona sem configuração adicional. Você só precisa de LaTeX se usar `Tex` (fórmulas de texto em linha inteira).

### Vulkan no Windows

O wheel do Windows inclui `vulkan_core.dll` — **você não precisa de um Vulkan SDK separado**. Os drivers Vulkan vêm do driver da sua GPU: basta atualizar o driver de vídeo NVIDIA / AMD / Intel para a versão mais recente. Você só precisa do Vulkan SDK se quiser compilar as partes nativas do RTM por conta própria (`native/build.ps1`).

### Vulkan no macOS (MoltenVK)

O macOS não tem Vulkan nativo; o RTM roda através do **MoltenVK** (uma camada de tradução Vulkan → Metal):

```bash
brew install molten-vk   # instala o MoltenVK com o Homebrew
```

O PyPI publica um wheel macOS arm64 (Apple Silicon) pré-compilado, que o `pip install` usa diretamente. Em um Mac Intel ou com uma tag de plataforma não correspondente, o pip pode recorrer ao sdist: o sdist traz os fontes nativos mais um `vulkan_core.dylib` arm64 pré-compilado, então o Apple Silicon consegue compilar o wheel localmente; em um Mac Intel, reconstrua o `vulkan_core.dylib` x86_64 com `bash native/build_mac.sh` antes de instalar. Em Apple Silicon, se essa compilação falhar, tente novamente com esta variável de ambiente:

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

Compilar a biblioteca nativa a partir do código-fonte é `bash native/build_mac.sh` (necessário apenas para desenvolvimento do repositório).

### Vulkan no Linux (X11/XCB)

O renderizador Linux abre uma janela X11 via XCB, então qualquer ambiente de desktop funciona — um desktop Wayland também, através do XWayland.
Primeiro instale o Vulkan loader e a biblioteca cliente do X:

```bash
# Debian / Ubuntu
sudo apt install libvulkan1 libxcb1

# Fedora
sudo dnf install vulkan-loader libxcb

# Arch
sudo pacman -S vulkan-icd-loader libxcb
```

Ainda não há wheel Linux no PyPI: o `pip install` usa o sdist, que já traz um `vulkan_core.so` x86-64 pré-compilado, então instalar as bibliotecas de runtime acima basta — não há etapa de compilação. Cada GitHub Release também anexa um wheel Linux x86-64. Compile o objeto compartilhado apenas em outra arquitetura, ou ao mexer no próprio renderizador:

```bash
sudo apt install build-essential libvulkan-dev libxcb1-dev   # compilador + cabeçalhos
bash native/build_linux.sh --install                          # -> real_time_manim/vulkan_core.so
```

`native/build_linux.sh` é equivalente a `build.ps1` / `build_mac.sh`: compila os mesmos arquivos-fonte com `cc -fPIC -shared`,
liga `-lvulkan -lxcb`, e o produto sai em `dist/release/vulkan_core.so` (com `--install` ele é copiado para o diretório do pacote).
Os shaders SPIR-V já acompanham o repositório, então não é preciso um compilador de shaders.

**É obrigatória uma sessão de desktop.** Numa máquina sem display — servidor, contêiner, sessão apenas SSH — a janela não tem onde se pendurar e o RTM dá erro na hora:

```
RuntimeError: no X11 display: DISPLAY is unset, so the renderer cannot open a window.
real-time-manim needs a desktop session; on a headless machine run it under Xvfb ...
```

Para exportar quadros sem cabeça, use o Xvfb:

```bash
Xvfb :99 -screen 0 1920x1080x24 &
DISPLAY=:99 python scene.py
```

Sobre a GPU: o driver Vulkan vem do driver da sua placa (Mesa ou do fabricante); um driver por software (Mesa `lavapipe`) também roda,
e é assim que o CI do projeto renderiza quadros em máquinas sem GPU.


## 4. Instalar o ffmpeg (necessário para gravação de vídeo)

Ao gravar, o RTM depende do ffmpeg para compor os quadros em um mp4, portanto o ffmpeg deve estar no seu `PATH`:

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget, ou baixe do site oficial e adicione ao PATH
winget install ffmpeg
```

```bash
# Linux
sudo apt install ffmpeg
```

Verifique:

```bash
ffmpeg -version
```

## 5. (Opcional) Instalar o LaTeX

Com o typst instalado, o `MathTex` (fórmulas inline) não precisa de LaTeX; mas o `Tex` (texto de fórmula em linha inteira) **sempre** precisa de LaTeX:

| Plataforma | Como instalar | Tamanho |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui` (ou o leve BasicTeX) | Grande (vários GB) |
| Windows | Instale o [TeX Live](https://tug.org/texlive/) ou MiKTeX | Grande |

Se você não escreve `Tex` e usa apenas `MathTex` + typst, pule esta seção.

## 6. Verificar a instalação

Salve o código abaixo como `main.py` e execute-o; se ele produzir um mp4, toda a cadeia funciona:

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # cria uma janela do RTM
        win.scene = self   # vincula a cena à janela
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # faz o texto aparecer em 1.0 segundo
        win.close()   # fecha a janela

fast_record_scene(Hello, "hello.mp4")# exporta para hello.mp4 no diretório do projeto
```

```bash
python main.py
```

Se funcionar, `hello.mp4` aparece no diretório do projeto e o console imprime `[FastRecord] Saved: ...`.

## Erros comuns

| Erro | Causa | Correção |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll / .so / .dylib not found...` | Biblioteca nativa ausente | Windows / Linux: reinstale o pacote (no Linux você também pode rodar `bash native/build_linux.sh --install`); macOS: execute `bash native/build_mac.sh` e reinstale |
| `RuntimeError: Vulkan_Init failed` | Falha na inicialização do dispositivo/driver Vulkan | Atualize o driver da GPU (macOS: confirme que `brew install molten-vk` foi concluído com sucesso) |
| `[Record] ffmpeg not found` | O ffmpeg não está no PATH | Instale o ffmpeg conforme a seção 4 |
| `latex error converting to dvi` | Usou `Tex`/`MathTex` sem LaTeX | Instale o LaTeX, ou instale o typst para `MathTex` (seção 3) |

> Nota: o real-time-manim **vem com** o ManimCE 0.21.0 — não faça `pip install manim` separadamente e não faça `import manim` antes de `import real_time_manim` (isso faz o RTM usar a cópia externa do manim). Sempre importe de `real_time_manim`.

---

Veja também: [Início rápido](02-Guia-de-início-rápido.md) · [Métodos de gravação](03-Métodos-de-gravação.md)
