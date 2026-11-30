# 02-Mobject

> Указатель функций · 16 страниц.

| Страница | Функции |
| --- | --- |
| [01-Создание-контейнеры-и-add-remove](01-Создание-контейнеры-и-add-remove.md) | Mobject · Group · add / remove / add_to_back / insert · индексация, срезы и итерация |
| [01b-Конструирование-контейнеры-и-добавление-удаление-продвинутый-уровень](01b-Конструирование-контейнеры-и-добавление-удаление-продвинутый-уровень.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-Позиционирование](02-Позиционирование.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-Позиционирование-продвинутое](02b-Позиционирование-продвинутое.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-Измерение-чтение-размеров-и-позиций](03-Измерение-чтение-размеров-и-позиций.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · семейство centroid и boundary-point + низкоуровневая статистика |
| [04-Масштабирование-вращение-и-растяжение](04-Масштабирование-вращение-и-растяжение.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-Масштабирование-вращение-и-растяжение-продвинутый-уровень](04b-Масштабирование-вращение-и-растяжение-продвинутый-уровень.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-Стиль-и-цвет-уровень-Mobject](05-Стиль-и-цвет-уровень-Mobject.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / radial gradient · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-Копирование-порождение-и-состояние](06-Копирование-порождение-и-состояние.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-Синтаксис-.animate](07-Синтаксис-.animate.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-Updaters-методы-Mobject](08-Updaters-методы-Mobject.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-Утилиты-updater-уровень-модуля](08b-Утилиты-updater-уровень-модуля.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-Классы-анимаций-с-updater-проигрываются-напрямую-через-Scene.play](09-Классы-анимаций-с-updater-проигрываются-напрямую-через-Scene.play.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker-анимируемые-числа](10-ValueTracker-анимируемые-числа.md) | Создание ValueTracker · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-Экранные-рамки-и-фирменный-баннер](11-Экранные-рамки-и-фирменный-баннер.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-Остальная-часть-API-редко-используемые-но-публичные](11b-Остальная-часть-API-редко-используемые-но-публичные.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · фабрики базовых классов рендерера в mobject/utils.py |