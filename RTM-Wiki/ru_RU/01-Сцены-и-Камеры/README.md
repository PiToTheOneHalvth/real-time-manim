# 01-Сцены-и-Камеры

> Индекс функций · 17 страниц.

## Специальные сцены

| Страница | Функции |
| --- | --- |
| [01-MovingCameraScene-панорамирование-и-масштабирование-камеры](Специальные-сцены/01-MovingCameraScene-панорамирование-и-масштабирование-камеры.md) | MovingCameraScene · self.camera.frame |
| [02-ThreeDScene-3D-сцена](Специальные-сцены/02-ThreeDScene-3D-сцена.md) | ThreeDScene · set_camera_orientation / move_camera · begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation · add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects · SpecialThreeDScene |
| [03-ZoomedScene-сцена-увеличения-картинка-в-картинке](Специальные-сцены/03-ZoomedScene-сцена-увеличения-картинка-в-картинке.md) | ZoomedScene · ZoomedScene.activate_zooming · get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor |
| [04-VectorScene](Специальные-сцены/04-VectorScene.md) | VectorScene · add_plane / add_axes · add_vector / get_vector · write_vector_coordinates, label_vector, get_vector_label · get_basis_vectors / get_basis_vector_labels · vector_to_coords · lock_in_faded_grid / coords_to_vector / show_ghost_movement |
| [05-LinearTransformationScene](Специальные-сцены/05-LinearTransformationScene.md) | LinearTransformationScene · apply_matrix / apply_inverse / apply_transposed_matrix / apply_inverse_transpose · apply_nonlinear_transformation / apply_function · add_title / get_unit_square / add_unit_square · add_vector / write_vector_coordinates / add_transformable_label |

## Сцены

| Страница | Функции |
| --- | --- |
| [01-Основы-сцены](Сцены/01-Основы-сцены.md) | Scene · Scene.setup · Scene.render · Scene.camera |
| [02-Отображение-содержимого-добавление-удаление-и-z-порядок](Сцены/02-Отображение-содержимого-добавление-удаление-и-z-порядок.md) | Scene.add · Scene.remove · Scene.clear · bring_to_front · Scene.replace |
| [03-Проигрывание-и-ожидание-семейство-play-wait](Сцены/03-Проигрывание-и-ожидание-семейство-play-wait.md) | Scene.play · Wait · Scene.add_updater · Scene.validate_run_time |
| [04-Разделы-субтитры-и-звук](Сцены/04-Разделы-субтитры-и-звук.md) | Scene.add_sound · Scene.next_section · Scene.add_subcaption · interactive_embed |

## Камеры

| Страница | Функции |
| --- | --- |
| [01-Camera-базовая-камера-Cairo](Камеры/01-Camera-базовая-камера-Cairo.md) | Camera · Camera.background_color / Camera.background_opacity · Camera.is_in_frame · Camera.use_z_index · чтение пикселей и ручной захват |
| [02-MovingCamera-подвижная-камера](Камеры/02-MovingCamera-подвижная-камера.md) | MovingCamera · MovingCamera.frame_height / frame_width / frame_center · MovingCamera.auto_zoom |
| [03-ThreeDCamera-3D-камера](Камеры/03-ThreeDCamera-3D-камера.md) | ThreeDCamera · параметры вида ThreeDCamera · ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects · ThreeDCamera.project_point / project_points · ThreeDCamera.capture_mobjects |

## Конфигурация

| Страница | Функции |
| --- | --- |
| [01-Качество-и-вывод](Конфигурация/01-Качество-и-вывод.md) | config · background_color |
| [02-Кадр-и-координаты](Конфигурация/02-Кадр-и-координаты.md) | frame_width · top |
| [03-Пути-и-окна](Конфигурация/03-Пути-и-окна.md) | config · out_path |
| [04-Шпаргалка-по-CLI-ManimCE-не-поддерживается-в-RTM](Конфигурация/04-Шпаргалка-по-CLI-ManimCE-не-поддерживается-в-RTM.md) | параметры рендеринга main · глобальные флаги / флаги вывода / флаги удобства и подкоманды · команды manim ↔ вызовы RTM |
| [05-Параметры-записи-и-окна-RTM](Конфигурация/05-Параметры-записи-и-окна-RTM.md) | fast_record_scene(...) · record_scene(...) · MLWindow(w, h, hidden) · MLWindow.enable_fast_record(...) |
