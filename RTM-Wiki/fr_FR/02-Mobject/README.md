# 02-Mobject

> Index des fonctionnalités · 16 pages.

| Page | Fonctionnalités |
| --- | --- |
| [01-Construction-et-Conteneurs](01-Construction-conteneurs-et-ajout-retrait.md) | Mobject · Group · add / remove / add_to_back / insert · indexation, découpage et itération |
| [01b-Construction-et-Conteneurs-Avancé](01b-Construction-conteneurs-et-add-remove-avancé.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-Positionnement](02-Positionnement.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-Positionnement-Avancé](02b-Positionnement-avancé.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-Mesure](03-Mesure-lire-les-tailles-et-les-positions.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · famille de centroïde et de points de bord + statistiques bas niveau |
| [04-Mise-à-l'échelle-Rotation-et-Étirement](04-Mise-à-l-échelle-rotation-et-étirement.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-Mise-à-l'échelle-Rotation-et-Étirement-Avancé](04b-Mise-à-l-échelle-rotation-et-étirement-avancé.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-Style-et-Couleur](05-Style-et-couleur-niveau-Mobject.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / dégradé radial · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-Copie-Dérivation-et-État](06-Copie-dérivation-et-état.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-Syntaxe-animate](07-La-syntaxe-.animate.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-Updaters-méthodes-sur-Mobject](08-Updaters-méthodes-sur-Mobject.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-Utilitaires-d'updater](08b-Utilitaires-d-updater-niveau-module.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-Animations-d'updater](09-Classes-d-animation-updater-jouées-directement-par-Scene.play.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker-des-nombres-animables](10-ValueTracker-des-nombres-animables.md) | construction de ValueTracker · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-Écran-Cadre-et-Bannières](11-Cadres-d-écran-et-bannière-de-marque.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-API-diverses](11b-Le-reste-de-l-API-peu-fréquent-mais-public.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · mobject/utils.py fabriques de classes de base du moteur de rendu |