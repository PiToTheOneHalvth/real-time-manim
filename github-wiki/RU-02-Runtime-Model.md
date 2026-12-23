> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · **Русский**

# 02 Модель исполнения

## Жизненный цикл Scene

RTM никогда не запускает `Scene.render()` ManimCE; рекордеры ведут явный жизненный цикл:

```text
scene.setup()
scene.construct()
scene.tear_down()
```

Реализация — `record.scene_lifecycle()`. Вы пишете только `construct()`, и внутри неё:

1. создаёте `MLWindow`;
2. привязываете сцену: `win.scene = self`;
3. кладёте статику через `self.add(...)`;
4. анимируете или ждёте через `win.play(...)`;
5. завершаете `win.close()` (при записи он же заканчивает кодирование).

`MLWindow` ведёт реестр, разрешающий ровно одно живое окно на процесс; второе создаётся с исключением сразу, потому что нативное состояние Vulkan глобально на процесс.

## Инициализация окна

`MLWindow.__init__` делает примерно следующее:

- находит и грузит `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so` через `ctypes.CDLL`;
- привязывает экспортируемые функции (`Vulkan_Init`, `AddRect`, `AddImageQuad`, `AddMesh...`);
- вызывает `Vulkan_InitEx(w, h, hidden)` — создать instance/surface/device/swapchain;
- при неудаче вызывает `Vulkan_Shutdown()` до выброса, чтобы не оставить полуинициализированного состояния.

`with MLWindow(...) as win:` вызывает `close()` при выходе из блока; есть и подстраховка `atexit`, но ручную fast-запись до конца доводит и ошибки кодировщика показывает именно явный `close()`.

## Два режима play()

У `MLWindow` есть класс-level `_schedule_mode`:

### Живой режим (по умолчанию)

`win.play(*animations, run_time=...)`:

1. вычисляет длительности и то, замерзает ли `Wait`;
2. строит `Timeline` для этой группы анимаций;
3. цикл по кадрам: `timeline.evaluate(t)` → `sync(scene)` → `tick()`;
4. в конце выполняет `finish()` / `clean_up_from_scene()` каждой анимации;
5. двигает `_cursor`.

### Режим планирования (`FrameServer` / воркеры)

`FrameServer` временно ставит `_schedule_mode = True` и запускает `construct()`:

- `win.play(...)` **не рисует**; только добавляет анимацию в `win._sched`;
- `_cursor` накапливается, получается глобальный таймлайн;
- после возврата `construct()` `window.build_timeline()` один раз вызывает `finalize()`;
- дальше `render_frame(t)` делает только `evaluate` + отрисовку.

Отсюда и взялось «один construct, любой кадр».

```text
живой:       play → Timeline → на каждый кадр evaluate + sync + tick
планирование: play → _sched (только запись) → build_timeline() → FrameServer.render_frame(t)
```

## sync / tick на кадр

`MLWindow.sync(scene)` — точка входа на стороне Python для каждого кадра. Она:

- публикует камеру (`camera_state`: центр кадра, высота, поворот, фокусное расстояние, источник света);
- публикует цвет фона;
- решает, можно ли переиспользовать статический слой;
- собирает корни сцены и считает порядок отрисовки;
- отправляет эксплицитные mesh / `MeshMobject` из сцены;
- передаёт примитивы painter в список нативных команд.

`tick()` дергает нативный `Vulkan_Tick`: записать command buffer, отправить, present (или обратное чтение).

## Камера и 2D/3D

- У 2D-сцен нет матрицы поворота: проекция аффинная, порядок отрисовки откатывается к документному + `z_index`.
- 3D-сцены (`ThreeDCamera` / `set_camera_orientation`) публикуют матрицу поворота: эмиттеры проецируют в пространство камеры, порядок сортируется по глубине камеры.
- `fixed_in_frame_mobjects` игнорируют поворот и остаются в экранных координатах (субтитры, заголовки).

## Порядок close()

`close()` сначала останавливает поток записи / fast record, потом `Vulkan_Shutdown()`. Порядок не опционален: выключить Vulkan, когда поток записи ещё читает swapchain, — краш.

`record._AutoRecord` вставляет `_finish_fast_record()` / `stop_record()` перед настоящим `close()`, поэтому обычный `win.close()` внутри записываемой сцены доводит кодирование до конца сам.

## Ключевые файлы

- `real_time_manim/window/core.py`: конструирование окна, привязки DLL, `sync`
- `real_time_manim/window/play.py`: цикл play, рендер таймлайна
- `real_time_manim/window/recording.py`: `close`, жизненный цикл записи
- `real_time_manim/record.py`: `scene_lifecycle`
- `real_time_manim/frames.py`: режим планирования и `FrameServer`
