# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <b>Русский</b></p>

**Бэкенд рендеринга в реальном времени для [ManimCE](https://www.manim.community/),
ускоренный Vulkan.** RTM управляет собственной моделью `Mobject` / `Animation` из ManimCE через
нативный конвейер Vulkan, поэтому одну и ту же сцену можно смотреть **вживую**, мгновенно
переходить к любому кадру и записывать в MP4 в несколько раз быстрее стандартного рендерера.

**PyPI:** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **Начните здесь:** [сайт проекта](https://team-axioviva.github.io/real-time-manim_website/) —
> обзор, демо и интерактивный граф wiki; [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki)
> — разбор на уровне исходного кода.
> Полное руководство на русском: [`RTM-Wiki/ru_RU/`](../RTM-Wiki/ru_RU/README.md).
>
> **ИИ-агентам:** начните с [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md) — весь API
> сжат в один справочник, удобный для grep, плюс [`gotchas.md`](../RTM-Wiki/agent/gotchas.md),
> [`patterns.md`](../RTM-Wiki/agent/patterns.md) и [`llms.txt`](../llms.txt).
> Делаете фильм? [`runbook.md`](../RTM-Wiki/agent/runbook.md) — проверенный пайплайн.
> На новой машине [`setup.md`](../RTM-Wiki/agent/setup.md) задаёт порядок проверки
> (дисплей, GPU, ffmpeg, шрифты) и секундный рендер, который доказывает все четыре пункта.
> Используете установленный пакет, а не клон? `python -m real_time_manim` печатает тот индекс,
> `--full` — весь wiki одним файлом, `--path` — каталог с ними; в Python те же файлы доступны через
> `real_time_manim.agent_docs()` и `real_time_manim.llms()`.

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## Установка

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # опционально: Typst-бэкенд в процессе
```

Пакет wheel содержит бинарник платформы (`vulkan_core.dll` в Windows, `vulkan_core.dylib` на Apple
Silicon); нативная сборка не нужна.
Нужны GPU/драйвер с Vulkan и `ffmpeg` в `PATH` для записи. **macOS** также требует MoltenVK во
время выполнения (`brew install molten-vk`); на Intel Mac dylib можно собрать командой
`bash native/build_mac.sh`.

**Linux** общается с X11 через XCB, поэтому рабочий стол XWayland тоже подходит. wheel-сборок для
Linux на PyPI пока нет; sdist содержит заранее собранную x86-64 `vulkan_core.so`, поэтому
`pip install` работает после установки библиотек времени выполнения К каждому GitHub Release также приложен Linux x86-64 wheel.

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # для запуска (Debian/Ubuntu)
pip install real-time-manim
python -c "import real_time_manim"            # дымовой тест

# необязательно: пересобрать для другой архитектуры или из исходников
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

На машине **без рабочего стола** (сервер, контейнер, чистый SSH-сеанс) подключаться не к чему, и
возникает `RuntimeError: no X11 display ...`. Для экспорта кадров без дисплея запускайте под Xvfb
(`Xvfb :99 & DISPLAY=:99 python scene.py`).

---

## Быстрый старт

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # по умолчанию 1920x1080@60; w, h, fps= задают другой формат
        win.scene = self              # обязательно
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # обязательно: выгружает буферы и завершает кодировщик

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow` также является контекстным менеджером: `with MLWindow(...) as win:` закрывает окно
при выходе из блока.

> **Отдельно устанавливать ManimCE и делать `import manim` не нужно.** RTM включает ManimCE
> **0.21.0** и реэкспортирует всё пространство имён. Импортируйте `real_time_manim`, а не
> `manim`, иначе идентичность классов расщепится.

---

## Эталонный фильм

Домашний эталон — 38,8-секундный короткометражный ролик 1920×1080 @ 60 fps: главный кадр
комплексной плоскости → 3D-срез кватернионов, выточенный из контура → сечение 4D-гиперплоскостью →
финальная карточка. Его структура, палитра и правила темпа — в агентских документах
[`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md) и
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md). RTM — библиотека, а не хост демо:
пакет не содержит демонстрационных фильмов в `real_time_manim/`.

---

## Возможности

- **Окно в реальном времени** — 1920×1080 @ 60 fps, без шага экспорта между кодом и картинкой.
- **Быстрая запись** — примерно **1,9–2,8×** быстрее ManimCE Cairo. Статические корни
  запекаются в одну текстуру на play, а `Wait` кодируется без перерисовки сцены.
  Если оба движка настроены на свой лучший режим (CE `max_inflight_encoders`, RTM `jobs`), те же нагрузки на 16-ядерном ноутбуке дают **1.7–7.3×** — см. таблицу *Best of each* на странице производительности.
- **Параллельные кадры** — `jobs="auto"` делит длинную сцену между воркерами; `prepare()` /
  `shared_prepare()` не дают повторять дорогую подготовку в каждом воркере.
- **Точный переход по кадрам** — любой кадр подготовленной сцены за O(1), через `FrameServer` /
  `FramePreview`.
- **3D с тестом глубины** — `MeshMobject` / `MeshBatch` / `MeshGroup` используют буфер глубины
  GPU, поэтому пересекающиеся и перекрывающие друг друга поверхности обрабатываются попиксельно.
  Затенение Manim, запечённое на CPU, или нативный материал с освещением.
- **Постобработка** — опциональные нативные bloom и тонмаппинг ACES/Reinhard.
- **Полный ManimCE** — существующие сцены работают без изменений, включая код с
  `from manim import ...`.
- **Математика без LaTeX** — `MathTex` обрабатывается встроенным **Typst**-бэкендом
  (`RTM_TYPST=0` отключает).

**Новое в 2.0.14:** поддержка Linux — нативный бэкенд X11/XCB, `native/build_linux.sh`,
загрузчик `vulkan_core.so` и понятная `RuntimeError`, когда нет дисплея. Размер вывода и частоту
кадров теперь можно настраивать (по умолчанию 1920×1080 @ 60 fps; значения вне проверенной
матрицы принимаются с предупреждением), отрисовка текста/изображений и поворот плотных `Surface`
получили быстрые GPU-пути, а `FramePreview` теперь использует строгую прямоугольную монохромную
панель (режим slider или input, квадратные элементы, белый прозрачный знак RTM и постоянно
видимая подпись `SAVE → <out_dir>`). Поведение Windows и macOS не изменилось.

---

## 3D и постобработка

`MeshMobject` — настоящий mobject Manim, поэтому `shift`, `rotate` и `.animate` двигают сетку:

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # освещение в стиле Manim
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- Статическая сетка: `win.set_mesh(MeshBatch.from_surface(surf))` после
  `surf.set_shade_in_3d(False)`. Это снимок в мировом пространстве; не добавляйте Surface через
  `add`.
- Нативный материал: `MeshMobject.from_surface(surf, lit=True)` плюс
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`.
  `shade=True` и `lit=True` исключают друг друга.
- Bloom/tonemap: `win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`;
  `set_post(False)` выключает, `RTM_POST=1` включает везде.
- `from_surface()` запекает только непрозрачные квады; у сетки нет попиксельной сортировки
  прозрачности. `MeshBatch.MAX_QUADS = 131072`, одна нативная сетка на кадр.

---

## Три способа вывода

| вывод | API | примечания |
| --- | --- | --- |
| **Живое окно** | `MLWindow` | рендер и просмотр в реальном времени; без файла |
| **MP4** | `fast_record_scene` / `record_scene` | скрыто офлайн (быстрее всего) или видимо в реальном времени; `jobs=N` делит кадры |
| **PNG-кадры** | `FrameServer` / `FramePreview` | любой кадр в любой `t` за O(1), или скраббинг таймлайна |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. Живое окно
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4: скрыто/офлайн (быстрее всего), параллельно или видимо/в реальном времени
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. PNG-кадры: один, список времён или интерактивный скраббинг
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

Рекордеры принимают подкласс / экземпляр `Scene` или callable без аргументов и возвращают
`{out_path, windows, files, with_audio}`. `jobs="auto"` делит только импортируемые сцены с одним
окном и не менее 480 кадрами (8 с при 60 fps); тяжёлую подготовительную логику без побочных эффектов выносите в
`prepare()`, чтобы все воркеры делили её результат.

### Параметры кодировщика

Оба рекордера принимают одинаковые настройки кодека; значения по умолчанию — та же команда, которой
записан каждый опубликованный клип (x264 `-crf 18 -preset fast`), поэтому вызов без аргументов
побайтово совпадает с прежним.

| аргумент | переменная | по умолчанию | |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | любой H.264-кодировщик ffmpeg: `h264_vaapi`, `h264_nvenc`, `h264_qsv`, `h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | качество 0–51 (CRF x264 / CQ NVENC / QP VAAPI); на железе заменяет битрейт |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | пресет скорости x264 / NVENC |
| `bitrate` | `RTM_VIDEO_BITRATE` | `12M` на железе | управление битрейтом вместо числа качества |
| `threads` | — | по умолчанию кодировщика | ограничение пула потоков кодировщика |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | первый `/dev/dri/renderD*` | render-узел для `*_vaapi` |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # аппаратное кодирование Linux
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

На встроенном Intel Arc при 1080p60, когда меняется каждый кадр, `h264_vaapi` кодирует кадр за
**5,3 мс** против **14,2 мс** у x264 при сопоставимом качестве и тратит в 6 раз меньше CPU. Одна сцена
обычно упирается в рендер, так что аппаратный путь покупает в основном запас CPU (и ядра для
`jobs=N`); по умолчанию остаётся x264. VAAPI нужен драйвер iHD от Intel (`intel-media-driver`);
недоступный кодировщик показывает собственную ошибку ffmpeg, а не молча откатывается.

В **macOS** путь fast record по умолчанию использует VideoToolbox вместо pipe ffmpeg: кадр кодирует
медиадвижок (без чтения 1080p и без pipe), а скрытая запись ещё и пропускает present окна
(`RTM_NO_PRESENT`). Замеры на M4: текст 10 / статика 8 мс/кадр против 10 / 8 у CE, вывод детерминирован.
`RTM_MAC_VT=0` включает x264 pipe (где действуют опции выше); `RTM_VT_BITRATE` (целое в бит/с, по
умолчанию `12000000`, то есть 12 Мбит/с) задаёт цель медиадвижка. Сборка без `Vulkan_VTStart`
автоматически откатывается на pipe.

### Выбор GPU

RTM предпочитает **дискретную GPU** и печатает выбранную карту
(`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`), поэтому гибридная
машина больше не записывает случайно на встроенную графику. Выбрать другую можно через `device=` у
`MLWindow`, `fast_record_scene`, `record_scene` или `FrameServer` либо через `RTM_VULKAN_DEVICE`:
индекс (`0`), тип (`"discrete"` / `"integrated"`) или часть имени (`"5080"`). Спецификация без
совпадений перечисляет устройства и завершается ошибкой, а не молча берёт другую карту.

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # по имени
MLWindow(1920, 1080, device=0)                          # по индексу
record_scene(MyScene, "live.mp4", device="discrete")    # по типу
```

---

## Ограничения

- Вывод **по умолчанию 1920×1080 @ 60 fps** и настраивается: `MLWindow(w, h, fps=...)`,
  `fast_record_scene(..., width=, height=, fps=)`, `RTM_RESOLUTION=WxH`, `RTM_FPS=N`. Принимается любая
  чётная сторона 320–7680 px (площадь ≤ 33,2 Mpx) и любое целое 1–240 fps; допустимая комбинация вне
  матрицы печатает одно предупреждение, абсурдное значение вызывает `OutputFormatError`. Вне 16:9
  `config.frame_width` следует за соотношением пикселей (`8 * w / h`).
- **Одно окно на процесс**; `win.scene = self` и `win.close()` обязательны (`atexit` — лишь
  резервный вариант, он не может сообщить об ошибках кодировщика).
- CLI `manim` нет — RTM это библиотека: `MLWindow`, рекордеры, `FrameServer`, `FramePreview`,
  `Timeline`.

---

## Контакты

Сообщения об ошибках и запросы функций: [открыть issue](https://github.com/Team-Axioviva/real-time-manim/issues).
Email: **axioviva@gmail.com**.

---

## Лицензия

[MIT](../LICENSE). ManimCE, Vulkan и Typst принадлежат своим проектам.

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
