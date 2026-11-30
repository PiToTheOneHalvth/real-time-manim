# 02-Mobjects

> 機能索引 · 16ページ。

| ページ | 機能 |
| --- | --- |
| [01-構築とコンテナ.md](01-Construction-and-Containers.md) | Mobject · Group · add / remove / add_to_back / insert · インデックス、スライス、反復処理 |
| [01b-構築とコンテナ-上級.md](01b-Construction-and-Containers-Advanced.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-配置.md](02-Positioning.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-配置-上級.md](02b-Positioning-Advanced.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-計測.md](03-Measurement.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · 重心と境界点ファミリー + 低水準統計 |
| [04-拡大縮小・回転・伸縮.md](04-Scaling-Rotation-and-Stretching.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-拡大縮小・回転・伸縮-上級.md](04b-Scaling-Rotation-and-Stretching-Advanced.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-スタイルとカラー.md](05-Style-and-Color.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / 放射状グラデーション · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-コピー・派生・状態.md](06-Copying-Deriving-and-State.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-animate-構文.md](07-animate-Syntax.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-Updaters.md](08-Updaters.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-Updater-ユーティリティ.md](08b-Updater-Utilities.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-Updater-アニメーション.md](09-Updater-Animations.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker.md](10-ValueTracker.md) | ValueTracker 構築 · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-スクリーン・フレーム・バナー.md](11-Screen-Frame-and-Banners.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-その他API.md](11b-Misc-APIs.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · mobject/utils.py レンダラー基底クラスファクトリ |