# Установка

Эта страница проведёт вас через установку всех зависимостей real-time-manim. real-time-manim поддерживает **Windows 10/11** и **macOS** (сборки для Linux нет) и требует Python 3.11 или новее.

После того как всё перечисленное здесь будет установлено, прочитайте [Быстрый старт](02-Quickstart.md), чтобы отрендерить свою первую анимацию.

## Список для установки

| Зависимость | Для чего нужна | Обязательна? |
| --- | --- | --- |
| Python 3.11+ | Интерпретатор, который запускает real-time-manim | Обязательна |
| real-time-manim | Сам RTM (поставляется со своим ManimCE 0.21.0 — **не устанавливайте manim отдельно**) | Обязательна |
| Vulkan (MoltenVK на macOS) | Движок рендеринга RTM | Обязательна |
| ffmpeg | Компонует кадры в mp4 при записи | Обязательна для видеозаписи |
| typst | Бэкенд компиляции для формул `MathTex` (с ним LaTeX для формул не нужен) | Опциональна |
| LaTeX (TeX Live / MacTeX / MiKTeX) | Всегда нужен для текстовых формул `Tex`; также нужен для `MathTex` без typst | Опциональна |

## 1. Установка Python

Скачайте и установите **Python 3.11 или новее** с [python.org](https://www.python.org/downloads/), отметив «Add Python to PATH» во время установки (Windows).

Проверьте в терминале:

```bash
python3 --version
```

Если он выводит версию (3.11 или новее), продолжайте.

## 2. Создание виртуального окружения (рекомендуется)

Мы рекомендуем создавать для каждого проекта real-time-manim собственное виртуальное окружение, чтобы его пакеты не конфликтовали с другими проектами:

```bash
python3 -m venv .venv   # создать виртуальное окружение в каталоге проекта
```

Активируйте его перед каждым использованием (терминал VS Code предложит активировать его за вас):

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS
source .venv/bin/activate
```

## 3. Установка real-time-manim

```bash
pip install real-time-manim            # только пакет
pip install "real-time-manim[typst]"   # пакет + typst (рекомендуется: формулы MathTex без LaTeX)
```

Дополнение `[typst]` также устанавливает `typst>=0.14`, после чего `MathTex` работает из коробки. LaTeX нужен только если вы используете `Tex` (текстовые формулы на всю строку).

### Vulkan на Windows

Колесо для Windows включает `vulkan_core.dll` — **отдельный Vulkan SDK вам не нужен**. Драйверы Vulkan поставляются вместе с драйвером вашей видеокарты: просто обновите драйвер графики NVIDIA / AMD / Intel до последней версии. Vulkan SDK нужен только если вы хотите собрать нативные части RTM самостоятельно (`native/build.ps1`).

### Vulkan на macOS (MoltenVK)

В macOS нет нативного Vulkan; RTM работает через **MoltenVK** (слой трансляции Vulkan → Metal):

```bash
brew install molten-vk   # установить MoltenVK с помощью Homebrew
```

PyPI публикует готовое колесо для macOS arm64, которое `pip install` использует напрямую. Если pip переключается на sdist (Intel Mac или несовпадающий тег платформы), sdist содержит нативные исходники плюс готовый `vulkan_core.dylib` и собирает колесо локально. На Apple Silicon, если эта сборка завершается неудачей, повторите попытку с этой переменной окружения:

```bash
MACOSX_DEPLOYMENT_TARGET=12 python3 -m pip install real-time-manim
```

Сборка нативной библиотеки из исходников: `bash native/build_mac.sh` (нужна только для разработки репозитория).

## 4. Установка ffmpeg (нужна для видеозаписи)

При записи RTM полагается на ffmpeg для компоновки кадров в mp4, поэтому ffmpeg должен быть в вашем `PATH`:

```bash
# macOS
brew install ffmpeg
```

```bash
# Windows: winget или скачайте с официального сайта и добавьте в PATH
winget install ffmpeg
```

Проверьте:

```bash
ffmpeg -version
```

## 5. (Опционально) Установка LaTeX

С установленным typst для `MathTex` (встроенные формулы) LaTeX не нужен; но `Tex` (текст формулы на всю строку) **всегда** требует LaTeX:

| Платформа | Как установить | Размер |
| --- | --- | --- |
| macOS | `brew install --cask mactex-no-gui` (или лёгкий BasicTeX) | Большой (несколько ГБ) |
| Windows | Установите [TeX Live](https://tug.org/texlive/) или MiKTeX | Большой |

Если вы не пишете `Tex` и используете только `MathTex` + typst, пропустите этот раздел.

## 6. Проверка установки

Сохраните приведённый ниже код как `main.py` и запустите его; если получится mp4, вся цепочка работает:

```python
from real_time_manim import *

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM
        win.scene = self   # привязать сцену к окну
        text = Text("Hello, real-time-manim!")
        win.play(FadeIn(text), run_time=1.0)   # плавно показать текст за 1 секунду
        win.close()   # закрыть окно

fast_record_scene(Hello, "hello.mp4")# экспортировать в hello.mp4 в каталоге проекта
```

```bash
python main.py
```

Если всё работает, в каталоге проекта появляется `hello.mp4`, а консоль выводит `[FastRecord] Saved: ...`.

## Частые ошибки

| Ошибка | Причина | Исправление |
| --- | --- | --- |
| `FileNotFoundError: vulkan_core.dll not found...` | Отсутствует нативная библиотека | Windows: переустановите колесо; macOS: выполните `bash native/build_mac.sh`, затем переустановите |
| `RuntimeError: Vulkan_Init failed` | Не удалась инициализация устройства/драйвера Vulkan | Обновите драйвер видеокарты (macOS: убедитесь, что `brew install molten-vk` прошёл успешно) |
| `[Record] ffmpeg not found` | ffmpeg отсутствует в PATH | Установите ffmpeg, как в разделе 4 |
| `latex error converting to dvi` | Использован `Tex`/`MathTex` без LaTeX | Установите LaTeX или установите typst для `MathTex` (раздел 3) |

> Примечание: real-time-manim **поставляется** с ManimCE 0.21.0 — не выполняйте `pip install manim` отдельно и не выполняйте `import manim` до `import real_time_manim` (это заставит RTM использовать внешнюю копию manim). Всегда импортируйте из `real_time_manim`.

---

См. также: [Быстрый старт](02-Quickstart.md) · [Способы записи](03-Recording-Methods.md)