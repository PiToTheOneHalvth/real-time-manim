# 02-Mobject

> Índice de funcionalidades · 16 páginas.

| Página | Funcionalidades |
| --- | --- |
| [01-Construcción-contenedores-y-add-remove](01-Construcción-contenedores-y-add-remove.md) | Mobject · Group · add / remove / add_to_back / insert · indexación, segmentación e iteración |
| [01b-Construcción-contenedores-y-añadir-eliminar-avanzado](01b-Construcción-contenedores-y-añadir-eliminar-avanzado.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-Posicionamiento](02-Posicionamiento.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-Posicionamiento-avanzado](02b-Posicionamiento-avanzado.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-Medición-lectura-de-tamaños-y-posiciones](03-Medición-lectura-de-tamaños-y-posiciones.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · familia de centroide y puntos de frontera + estadísticas de bajo nivel |
| [04-Escalado-rotación-y-estiramiento](04-Escalado-rotación-y-estiramiento.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-Escalado-rotación-y-estiramiento-avanzado](04b-Escalado-rotación-y-estiramiento-avanzado.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-Estilo-y-color-nivel-Mobject](05-Estilo-y-color-nivel-Mobject.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / gradiente radial · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-Copiar-derivar-y-estado](06-Copiar-derivar-y-estado.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-La-sintaxis-.animate](07-La-sintaxis-.animate.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-Updaters-métodos-en-Mobject](08-Updaters-métodos-en-Mobject.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-Utilidades-de-updater-nivel-de-módulo](08b-Utilidades-de-updater-nivel-de-módulo.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-Clases-de-animación-de-updater-reproducidas-directamente-por-Scene.play](09-Clases-de-animación-de-updater-reproducidas-directamente-por-Scene.play.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker-números-animables](10-ValueTracker-números-animables.md) | construcción de ValueTracker · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-Fotogramas-de-pantalla-y-el-banner-de-marca](11-Fotogramas-de-pantalla-y-el-banner-de-marca.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-El-resto-de-la-API-poco-frecuente-pero-público](11b-El-resto-de-la-API-poco-frecuente-pero-público.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · factorías de clases base del renderizador en mobject/utils.py |
