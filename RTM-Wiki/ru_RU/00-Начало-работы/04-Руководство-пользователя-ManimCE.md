# Руководство пользователя ManimCE

Если вы раньше создавали анимации с помощью **ManimCE** (командной строки `manim`), эта страница сопоставляет каждую функцию её аналогу в real-time-manim. **В RTM нет команды `manim`, нет флагов командной строки, и она не читает `manim.cfg`.**

## Самая быстрая миграция (три шага)

1. Измените импорт с `from manim import ...` на `from real_time_manim import ...` (RTM поставляется с полным ManimCE 0.21.0 — фигуры, цвета и анимации используются **точно так же**);
2. Добавьте две строки в начало каждого `construct`: `win = MLWindow(1920, 1080)` и `win.scene = self`, а также `win.close()` в конце;
3. Замените рендеринг из командной строки на `fast_record_scene(SceneName, out_path="xxx.mp4")`.

## Таблица соответствия функций

| ManimCE | RTM | Примечания |
| --- | --- | --- |
| `manim -qh scene.py Hello` | `fast_record_scene(Hello, out_path="out.mp4")` | Командной строки нет вообще; рендеринг выполняется через функции |
| `from manim import *` | `from real_time_manim import *` | То же пространство имён (RTM поставляется с ManimCE) |
| `self.play(...)` | `win.play(...)` | В RTM воспроизведение идёт через окно; `self.play` тоже работает после привязки окна, но методы сцены, которые внутри вызывают `self.play` (например, `move_camera`), требуют сначала `self.play = win.play` |
| `self.wait(1)` | `win.play(Wait(1))` | `Wait` импортируется из `real_time_manim.vulkan_bind` (также доступен в верхнеуровневом `from real_time_manim import *`) |
| `-ql / -qm / -qh / -qp / -qk` | нет | RTM не делит вывод на уровни качества: размер задаётся через `MLWindow(w, h)`, частота кадров — через `fps=` |
| `--fps 30` | `fast_record_scene(..., fps=30)` | Целое число 1–240, так и делайте |
| `-o name` | `out_path="xxx.mp4"` | Передайте путь к файлу, оканчивающийся на `.mp4`, напрямую |
| `--format png` / `-s` (сохранить последний кадр) | `FrameServer.save_frame(t, path)` / `segment=(a, b)` | Сохранить любой кадр как PNG за O(1); экспортировать сегмент как каталог BMP |
| `--save_sections` / `next_section` | нет (файлы не создаются) | Разбейте на несколько сцен и запишите каждую, или нарежьте с помощью ffmpeg |
| `--renderer cairo/opengl` | нет | RTM всегда использует Vulkan; выбора нет |
| `-a, --write_all` | вызывайте каждую самостоятельно | `fast_record_scene(A); fast_record_scene(B)` |
| `--dry_run` | `count_only=True` | Только подсчитывает кадры; ничего не захватывает и не пишет файлов |
| `-t, --transparent` | нет | Вывод никогда не бывает прозрачным (чёрный фон) |
| `manim.cfg` | по большей части не читается | Значимы лишь несколько ключей: `background_color` (цвет фона, изменяемый — см. [Качество и вывод](../01-Сцены-и-Камеры/Конфигурация/01-Качество-и-вывод.md)), `seed`, пути к tex |
| `Scene.render()` / file_writer | не существует | RTM сам выполняет `setup() → construct() → tear_down()` |
| `MathTex(...)` | то же имя | При установленном typst компилируется через Typst — **LaTeX не нужен**; без typst откатывается на LaTeX |
| `Tex(...)` | то же имя | Всегда требует LaTeX |
| `--enable_gui` / `-p --preview` | `FramePreview(S).run()` / `hidden=False` | Интерактивный предпросмотр заменён окном предпросмотра кадров |
| `self.add_sound(...)` | то же имя | Работает; `gain` задаётся в **дБ**, а не множителем |
| магия Jupyter `%%manim` | нет | Запускайте скрипты напрямую, без магии |

Построчную краткую справку по каждому флагу см. в [Шпаргалке по ManimCE CLI](../01-Сцены-и-Камеры/Конфигурация/04-Шпаргалка-по-CLI-ManimCE-не-поддерживается-в-RTM.md).

## Минимальная структура сцены

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # создаёт окно RTM (по умолчанию 1920×1080@60; через w, h, fps= можно выбрать другие)
        win.scene = self   # привязывает сцену к окну (обязательно)
        sq = Square(color=BLUE).set_fill(BLUE, 0.5)
        win.play(Create(sq), run_time=1.0)   # рисует квадрат за 1.7 секунду
        win.play(sq.animate.scale(1.5), run_time=1.0)   # увеличивает квадрат
        win.play(Wait(0.5))   # ждёт 0.5 секунды
        win.close()   # закрывает окно (обязательно, иначе видео никогда не попадёт на диск)

fast_record_scene(MyScene, "my_scene.mp4")# экспорт в my_scene.mp4 в каталоге проекта
```

Обратите внимание на два жёстких правила: без `win.scene = self` вызов `play` сразу завершается ошибкой; без `win.close()` кодирование видео никогда не завершится и файл может оказаться пустым.

## Соответствие ошибок

| Что вы сделали | Что вы увидите | Исправление |
| --- | --- | --- |
| `import manim` перед `import real_time_manim` | `RuntimeWarning` (идентичности классов берутся из внешнего manim) | Всегда импортируйте `real_time_manim` первым |
| Передали голый Mobject в `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | Оберните его в `FadeIn`/`Create`/`Write`, или сначала `self.add(...)` |
| Забыли `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | Привяжите внутри `construct` |
| Забыли `win.close()` | Пустой/незавершённый выходной файл | Вызовите `win.close()` в конце |
| Указали неизвестный параметр в `play` | Выводится предупреждение: `unsupported keyword(s) ... ignored` | Передавайте только `run_time`/`rate_func`; всё остальное передавайте конструкторам анимаций |
| Использовали `next_section` для разбиения на секции | Ничего не выходит | Разбейте на сцены или нарежьте с помощью ffmpeg |
| Вызвали `Scene.render()` | Никто его не вызывает; нет вывода | Используйте `fast_record_scene` / `record_scene` |
| `MathTex` сообщает `latex error converting to dvi` | Нет LaTeX, и маршрут через typst не удался | Установите `real-time-manim[typst]` или проверьте экранирование формулы (запишите её как необработанную строку) |

---

См. также: [Быстрый старт](02-Быстрый-старт.md) · [Шпаргалка по ManimCE CLI](../01-Сцены-и-Камеры/Конфигурация/04-Шпаргалка-по-CLI-ManimCE-не-поддерживается-в-RTM.md) · [Опции записи и окна RTM](../01-Сцены-и-Камеры/Конфигурация/05-Параметры-записи-и-окна-RTM.md)
