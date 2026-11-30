# 02-Mobjects

> Funktionsindex · 16 Seiten.

| Seite | Funktionen |
| --- | --- |
| [01-Konstruktion-und-Container](01-Construction-and-Containers.md) | Mobject · Group · add / remove / add_to_back / insert · Indizierung, Slicing und Iteration |
| [01b-Konstruktion-und-Container-Fortgeschritten](01b-Construction-and-Containers-Advanced.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-Positionierung](02-Positioning.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-Positionierung-Fortgeschritten](02b-Positioning-Advanced.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-Messung](03-Measurement.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · Schwerpunkt- und Randpunkt-Familie + niedrigstufige Statistiken |
| [04-Skalierung-Rotation-und-Streckung](04-Scaling-Rotation-and-Stretching.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-Skalierung-Rotation-und-Streckung-Fortgeschritten](04b-Scaling-Rotation-and-Stretching-Advanced.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-Stil-und-Farbe](05-Style-and-Color.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / radialer Farbverlauf · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-Kopieren-Ableiten-und-Zustand](06-Copying-Deriving-and-State.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-animate-Syntax](07-animate-Syntax.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-Updater](08-Updaters.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-Updater-Dienstprogramme](08b-Updater-Utilities.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-Updater-Animationen](09-Updater-Animations.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker](10-ValueTracker.md) | ValueTracker-Konstruktion · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-Bildschirm-Frame-und-Banner](11-Screen-Frame-and-Banners.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-Verschiedene-APIs](11b-Misc-APIs.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · mobject/utils.py Fabriken für Renderer-Basisklassen |