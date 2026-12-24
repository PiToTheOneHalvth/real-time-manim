# Installation

Cette page vous guide dans l’installation de toutes les dépendances de real-time-manim. real-time-manim fonctionne sous **Windows 10/11**, **macOS** et **Linux** (X11, ou un bureau Wayland via XWayland). Les paquets sont propres à chaque plateforme : les wheels Windows et macOS (Apple Silicon) embarquent la bibliothèque native ; sous Linux, PyPI installe depuis la sdist, qui contient déjà un `vulkan_core.so` x86-64 précompilé (un wheel Linux x86-64 est aussi attaché à chaque GitHub Release) ; sur les autres plateformes ou architectures, on la compile une fois, comme ci-dessous. Python 3.11 ou plus est requis.

Une fois tout ce qui est décrit ici installé, lisez [Démarrage rapide](02-Démarrage-rapide.md) pour effectuer le rendu de votre première animation.

## Liste d’installation

| Dépendance | À quoi cela sert | Requis ? |
| --- | --- | --- |
| Python 3.11+ | L’interpréteur qui exécute real-time-manim | Requis |
| real-time-manim | RTM lui-même (embarque son propre ManimCE 0.21.0 — **ne pas installer manim séparément**) | Requis |
| Vulkan (MoltenVK sur macOS) | Moteur de rendu de RTM | Requis |
| ffmpeg | Assemble les images en un mp4 lors de l’enregistrement | Requis pour l’enregistrement vidéo |
| typst | Backend de compilation des formules `MathTex` (avec lui, pas besoin de LaTeX pour les formules) | Facultatif |
| LaTeX (TeX Live / MacTeX / MiKTeX) | Toujours nécessaire pour les formules textuelles `Tex` ; également nécessaire pour `MathTex` sans typst | Facultatif |

## 1. Installer Python

Téléchargez et installez **Python 3.11 ou une version ultérieure** depuis [python.org](https://www.python.org/downloads/), en cochant « Add Python to PATH » pendant l’installation (Windows).

Vérifiez dans un terminal :

```bash
python3 --version
```

S’il affiche une version (3.11 ou ultérieure), continuez.

## 2. Créer un environnement virtuel (recommandé)

Nous recommandons de donner à chaque projet real-time-manim son propre environnement virtuel afin que ses paquets n’entrent pas en conflit avec d’autres projets :

```bash
python3 -m venv .venv   # créer l’environnement virtuel dans le répertoire du projet
```

Activez-le avant chaque utilisation (le terminal de VS Code vous proposera de l’activer pour vous) :

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. Installer real-time-manim

```bash
pip install real-time-manim            # juste le paquet
pip install "real-time-manim[typst]"   # paquet + typst (recommandé : formules MathTex sans LaTeX)
```

L’extra `[typst]` installe aussi `typst>=0.14`, après quoi `MathTex` fonctionne immédiatement. Vous n’avez besoin de LaTeX que si vous utilisez `Tex` (formules textuelles sur toute la ligne).

### Vulkan sur Windows

Le wheel Windows embarque `vulkan_core.dll` — **vous n’avez pas besoin d’un SDK Vulkan séparé**. Les pilotes Vulkan proviennent de votre pilote GPU : mettez simplement à jour le pilote graphique NVIDIA / AMD / Intel vers la dernière version. Vous n’avez besoin du SDK Vulkan que si vous souhaitez compiler vous-même les parties natives de RTM (`native/build.ps1`).

### Vulkan sur macOS (MoltenVK)

macOS ne dispose pas de Vulkan natif ; RTM fonctionne via **MoltenVK** (une couche de traduction Vulkan → Metal) :

```bash
brew install molten-vk   # installer MoltenVK avec Homebrew
```

PyPI publie un wheel macOS arm64 (Apple Silicon) précompilé, que `pip install` utilise directement. Sur un Mac Intel ou avec une balise de plateforme non reconnue, pip peut se rabattre sur la sdist : la sdist fournit les sources natives plus un `vulkan_core.dylib` arm64 précompilé, si bien qu’Apple Silicon peut compiler le wheel localement ; sur un Mac Intel, recompilez le `vulkan_core.dylib` x86_64 avec `bash native/build_mac.sh` avant l’installation. Sur Apple Silicon, si cette compilation échoue, réessayez avec cette variable d’environnement :

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

La compilation de la bibliothèque native depuis les sources se fait avec `bash native/build_mac.sh` (uniquement nécessaire pour le développement du dépôt).

### Vulkan sous Linux (X11/XCB)

Le moteur de rendu Linux ouvre une fenêtre X11 via XCB (un bureau Wayland fonctionne via XWayland). Installez le chargeur Vulkan et la bibliothèque cliente X :

```bash
# Debian / Ubuntu
sudo apt install libvulkan1 libxcb1

# Fedora
sudo dnf install vulkan-loader libxcb

# Arch
sudo pacman -S vulkan-icd-loader libxcb
```

Il n’y a pas encore de wheel Linux sur PyPI : `pip install` utilise la sdist, qui embarque déjà un `vulkan_core.so` x86-64 précompilé, donc l’installation des bibliothèques d’exécution ci-dessus suffit — aucune étape de compilation. Chaque GitHub Release attache aussi un wheel Linux x86-64. Ne compilez la bibliothèque partagée que sur une autre architecture ou lorsque vous travaillez sur le moteur de rendu lui-même :

```bash
sudo apt install build-essential libvulkan-dev libxcb1-dev   # compilateur + en-têtes
bash native/build_linux.sh --install                          # -> real_time_manim/vulkan_core.so
```

`native/build_linux.sh` est équivalent à `build.ps1` / `build_mac.sh` : il compile les mêmes sources avec `cc -fPIC -shared`, en liant `-lvulkan -lxcb`, et le produit se trouve dans `dist/release/vulkan_core.so` (avec `--install`, il est copié dans le répertoire du paquet). Les shaders SPIR-V sont fournis avec le dépôt ; aucun compilateur de shaders n’est nécessaire.

**Une session de bureau est indispensable.** Sur une machine sans écran — serveur, conteneur, session SSH seule — la fenêtre n’a nulle part où s’accrocher et RTM signale directement l’erreur :

```
RuntimeError: no X11 display: DISPLAY is unset, so the renderer cannot open a window.
real-time-manim needs a desktop session; on a headless machine run it under Xvfb ...
```

Pour exporter des images sans tête, utilisez Xvfb :

```bash
Xvfb :99 -screen 0 1920x1080x24 &
DISPLAY=:99 python scene.py
```

Remarque sur le GPU : le pilote Vulkan vient de votre pilote graphique (Mesa ou le paquet du constructeur) ; un pilote logiciel (Mesa `lavapipe`) fonctionne aussi — c’est ainsi que la CI du projet rend des images sur des machines sans GPU.

## 4. Installer ffmpeg (nécessaire pour l’enregistrement vidéo)

Lors de l’enregistrement, RTM s’appuie sur ffmpeg pour assembler les images en un mp4 ; ffmpeg doit donc être dans votre `PATH` :

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows : winget, ou téléchargez depuis le site officiel et ajoutez-le au PATH
winget install ffmpeg
```

```bash
# Linux
sudo apt install ffmpeg
```

Vérifiez :

```bash
ffmpeg -version
```

## 5. (Facultatif) Installer LaTeX

Avec typst installé, `MathTex` (formules en ligne) n’a pas besoin de LaTeX ; mais `Tex` (texte de formule sur toute la ligne) **nécessite toujours** LaTeX :

| Plateforme | Mode d’installation | Taille |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui` (ou le BasicTeX léger) | Volumineux (plusieurs Go) |
| Windows | Installez [TeX Live](https://tug.org/texlive/) ou MiKTeX | Volumineux |

Si vous n’écrivez pas de `Tex` et utilisez uniquement `MathTex` + typst, passez cette section.

## 6. Vérifier l’installation

Enregistrez le code ci-dessous sous `main.py` et exécutez-le ; s’il produit un mp4, toute la chaîne fonctionne :

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # créer une fenêtre RTM
        win.scene = self   # lier la scène à la fenêtre
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # faire apparaître le texte en fondu sur 1 seconde
        win.close()   # fermer la fenêtre

fast_record_scene(Hello, "hello.mp4")# exporter vers hello.mp4 dans le répertoire du projet
```

```bash
python main.py
```

Si cela fonctionne, `hello.mp4` apparaît dans le répertoire du projet et la console affiche `[FastRecord] Saved: ...`.

## Erreurs courantes

| Erreur | Cause | Solution |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll / .so / .dylib not found...` | Bibliothèque native manquante | Windows / Linux : réinstallez le paquet (sous Linux vous pouvez aussi exécuter `bash native/build_linux.sh --install`) ; macOS : exécutez `bash native/build_mac.sh`, puis réinstallez |
| `RuntimeError: Vulkan_Init failed` | Échec de l’initialisation du périphérique/pilote Vulkan | Mettez à jour le pilote GPU (macOS : vérifiez que `brew install molten-vk` a réussi) |
| `[Record] ffmpeg not found` | ffmpeg n’est pas dans le PATH | Installez ffmpeg comme à la section 4 |
| `latex error converting to dvi` | Vous avez utilisé `Tex`/`MathTex` sans LaTeX | Installez LaTeX, ou installez typst pour `MathTex` (section 3) |

> Remarque : real-time-manim **fournit** ManimCE 0.21.0 — n’installez pas `manim` séparément, et n’importez pas `manim` avant `import real_time_manim` (cela ferait utiliser à RTM la copie externe de manim). Importez toujours depuis `real_time_manim`.

---

Voir aussi : [Démarrage rapide](02-Démarrage-rapide.md) · [Méthodes d’enregistrement](03-Méthodes-d-enregistrement.md)
