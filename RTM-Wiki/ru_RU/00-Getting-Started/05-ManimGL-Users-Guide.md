# Руководство для пользователей ManimGL

Если вы раньше создавали анимации с помощью **ManimGL** (интерактивной версии `manimgl` от 3b1b), эта страница сопоставляет его функции их аналогам в real-time-manim. RTM — это **движок рендеринга в реальном времени**, как и manimGL (manimGL использует OpenGL; RTM использует Vulkan и работает в 1.8–2.8× быстрее), но модель взаимодействия полностью иная: в RTM **нет командной строки `manimgl`, нет `embed` посреди анимации и нет горячей перезагрузки кода** — взаимодействие заменено «окном предпросмотра кадров».

## Таблица сопоставления функций

| ManimGL | RTM | Примечания |
| --- | --- | --- |
| `manimgl scene.py` (открывает окно и проигрывает анимацию) | запустить `construct` скрипта напрямую или `FramePreview(S).run()` | В RTM окно создаётся через `MLWindow` внутри `construct` |
| `manimgl scene.py -w` (запись видео) | `fast_record_scene(S, out_path="out.mp4")` | Офлайн быстрый рендеринг, точность до кадра |
| `manimgl scene.py -w -o` (автооткрытие после записи) | открыть mp4 самостоятельно | Автооткрытия нет |
| флаги качества `-l / -m / -h` | нет | Единственное качество — 1920×1080@60 |
| `self.embed()` (погружение в Python REPL посреди анимации) | нет | Чтобы «остановиться на кадре», используйте прокрутку в `FramePreview` |
| всплывающее поле ввода в `self.wait()` | `p` (воспроизведение) / `s` (сохранить PNG) / `q` (выход) в `FramePreview` | Нет поля ввода внутри сцены |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | Сохранено; но действует только при воспроизведении вперёд (небезопасно при прокрутке) |
| Горячая перезагрузка кода (live edit) | нет | Отредактируйте и перезапустите скрипт |
| магия IPython `%%manim -w` | нет | Запускайте скрипты напрямую, без магии |
| `config.renderer = "opengl"` | нет | RTM всегда на Vulkan; выбора нет |
| `-s, --skip_animations` (перейти к концу) | `FrameServer.save_frame(fs.duration, path)` | Любой кадр за O(1), включая последний |
| панель `gui` (виджеты pyqt) | нет | Единственная панель управления — панель предпросмотра кадров (текстовое поле / слайдер) |
| `self.add_sound(...)` | то же имя | Работает; `gain` задаётся в **дБ** |
| `from manimlib import *` | `from real_time_manim import *` | Namespace RTM — это **ManimCE 0.21.0**, а не `manimlib` от manimGL — имена классов и анимаций в основном совпадают; там, где детали различаются, побеждает CE |

## Минимальная структура сцены

В manimGL `construct` вызывает `self.play(...)` напрямую; в RTM появляется один дополнительный объект окна:

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # создать окно RTM (размер принудительно приводится к 1920×1080)
        win.scene = self   # привязать сцену к окну (обязательно)
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.0)   # плавно показать круг за 1 секунду
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.0)   # сдвинуть круг вправо
        win.play(Wait(0.5))   # подождать 0.5 секунды
        win.close()   # закрыть окно (обязательно, иначе видео не попадёт на диск)

fast_record_scene(MyScene, "my_scene.mp4")# экспорт в my_scene.mp4 в каталоге проекта
```

Как и в manimGL, анимации — это чистые функции от `alpha` (времени), поэтому любой кадр можно вычислить мгновенно — просто точка входа сменилась с «горячей перезагрузки кода + `embed`» на скраббер [предпросмотра кадров](03-Recording-Methods.md).

## Сопоставление ошибок

| Что вы сделали | Что вы увидите | Как исправить |
| --- | --- | --- |
| `import manimlib` или `import manim` перед `import real_time_manim` | `RuntimeWarning` (идентичность классов берётся из внешней копии) | Всегда импортируйте `real_time_manim` первым |
| Использовали `self.embed()` / `interactive_embed` | Атрибут не существует | Используйте `FramePreview`, чтобы находить кадры |
| Забыли `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Привяжите его внутри `construct` |
| Забыли `win.close()` | Пустой/неполный выходной файл | Вызовите `win.close()` в конце |
| Передали чистый Mobject в `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Оберните его в `FadeIn`/`Create` или сначала вызовите `self.add(...)` |
| Использовали классы, доступные только в `manimlib` от manimGL | Не импортируется или ведёт себя иначе | Используйте имена классов ManimCE 0.21.0 (именно таков namespace RTM) |

---

См. также: [Быстрый старт](02-Quickstart.md) · [Способы записи](03-Recording-Methods.md) · [Руководство для пользователей ManimCE](04-ManimCE-Users-Guide.md)