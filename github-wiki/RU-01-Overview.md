> [English](01-Overview) · [简体中文](ZH-01-Overview) · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · **Русский**

# 01 Обзор и архитектура

## Что такое RTM

RTM разделяет роль «режиссёра» ManimCE и роль «растеризатора» Vulkan:

- **ManimCE** владеет моделью данных: `Mobject`, `Animation`, `Scene`, `Camera`, раскладка, цвета, текст, графы.
- **RTM** владеет таймлайном, порядком отрисовки, нативной загрузкой вершин/текстур, рендером Vulkan, обратным чтением и записью.

Поэтому `from real_time_manim import *` по-прежнему выдаёт классы ManimCE; RTM патчит пространство имён при импорте и подключает нативный рендерер к `MLWindow`.

```text
скрипт пользователя
  └─ Scene / Mobject / Animation   (модель данных ManimCE)
       └─ MLWindow                  (окно RTM + нативные привязки)
            ├─ sync / paint          (сторона Python: порядок, проекция, команды)
            └─ vulkan_core.dll/.dylib/.so (нативная сторона: Vulkan)
```

## Компоненты

| Слой | Где | Зона ответственности |
| --- | --- | --- |
| Сцена и таймлайн | `real_time_manim/timeline.py`, `frames.py` | планирование анимаций, адресация кадров, `FrameServer` |
| Окно и отрисовка | `real_time_manim/window/` | `MLWindow`, `sync`, очередь отрисовки, запись |
| Эмиттеры | `real_time_manim/render/` | превращают формы/текст/изображения/mesh в нативные команды |
| Нативный слой | `native/` | инициализация Vulkan, конвейеры, построение вершин, обратное чтение, пост |
| Слой платформы | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## Пять режимов исполнения

| Режим | Точка входа | Особенности |
| --- | --- | --- |
| Живое окно | `MLWindow.play(...)` | идёт по настенным часам, видно процесс рисования |
| Кадр по запросу | `FrameServer.render_frame(t)` | один `construct()`, дальше O(1) |
| Оффлайн-запись | `fast_record_scene` | скрытое окно, обратное чтение по кадрам → ffmpeg |
| Живая запись | `record_scene` | видимое окно, поток рендера сэмплирует кадры |
| Параллельная запись | `jobs=N` | сегменты в нескольких процессах, потом склейка без потерь |

`FramePreview` оборачивает ту же сетку кадров в интерактивный интерфейс прокрутки (слайдер/терминал).

## Дизайн-решения

1. **Адресуемость кадров прежде всего**: сцена становится таймлайном, любой `t` вычисляется напрямую вместо перепроигрывания с нуля.
2. **Один путь отрисовки**: live, still-кадры, запись и параллельные воркеры идут через `sync → paint → native`, поэтому предпросмотр и финальное видео не могут разойтись.
3. **Одно окно на процесс**: нативное состояние Vulkan глобально на процесс (`g_inst` / `g_dev` / `g_swapchain`); несколько окон пока не поддерживаются.
4. **Явный вывод**: размер и частоту задаёт API (`MLWindow(w, h, fps=)` или `width=`/`height=`/`fps=` рекордера), по умолчанию 1920×1080@60; допустимая пара вне проверенной матрицы печатает одно предупреждение.
5. **Совместимость с ManimCE**: `finish()`, `clean_up_from_scene()`, апдейтеры и `z_index` следуют семантике CE настолько близко, насколько возможно.

## Карта кода

```text
real_time_manim/
  __init__.py          # пересборка пространства имён, ленивые точки входа RTM
  record.py            # fast_record_scene / record_scene / параллельное планирование
  frames.py            # FrameServer: собрать один раз, отрендерить любой кадр
  timeline.py          # Timeline: begin/evaluate/render_at/frame_times
  preview.py           # интерактивный предпросмотр (слайдер / терминал)
  window/
    core.py            # привязки DLL, публикация камеры, sync
    paint.py           # по-mobject-ные → нативные эмиттеры Add*
    paint_order.py     # порядок отрисовки CE и _PaintQueue
    play.py            # цикл play, рендер таймлайна, статический слой
    fast_surface.py    # GPU-батч плотной Surface + быстрый жёсткий Rotate
    recording.py       # скриншоты, pipe ffmpeg, жизненный цикл записи
  render/              # эмиссия форм/текста/изображений, затенение, кеши
native/
  vulkan_init.c        # instance/device/swapchain/render pass/конвейеры
  vulkan_draw.c        # повтор команд, загрузка вершин, запись command buffer
  vulkan_texture.c     # конвейер текстур изображений и чередованные draw
  vulkan_post.c        # постобработка bloom/tonemapping
  platform.c/.m/.linux.c        # точки входа платформы, пул форм, обратное чтение
  readback_common.c    # общий Windows/Linux readback ring
  draw_state.c         # общие очереди примитивов + быстрая отправка run
```

> Следующая глава начинается с жизненного цикла `Scene` и `MLWindow`.
