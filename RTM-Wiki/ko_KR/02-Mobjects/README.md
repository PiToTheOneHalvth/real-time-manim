# 02-Mobjects

> 기능 색인 · 16페이지.

| 페이지 | 기능 |
| --- | --- |
| [01-구성-및-컨테이너](01-Construction-and-Containers.md) | Mobject · Group · add / remove / add_to_back / insert · 인덱싱, 슬라이싱 및 반복 |
| [01b-구성-및-컨테이너-고급](01b-Construction-and-Containers-Advanced.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-위치-지정](02-Positioning.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-위치-지정-고급](02b-Positioning-Advanced.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-측정](03-Measurement.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · 중심점 및 경계점 패밀리 + 저수준 통계 |
| [04-크기-조정-회전-및-늘리기](04-Scaling-Rotation-and-Stretching.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-크기-조정-회전-및-늘리기-고급](04b-Scaling-Rotation-and-Stretching-Advanced.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-스타일-및-색상](05-Style-and-Color.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / 방사형 그라데이션 · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-복사-파생-및-상태](06-Copying-Deriving-and-State.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-animate-구문](07-animate-Syntax.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-업데이터](08-Updaters.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-업데이터-유틸리티](08b-Updater-Utilities.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-업데이터-애니메이션](09-Updater-Animations.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker](10-ValueTracker.md) | ValueTracker 생성 · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-화면-프레임-및-배너](11-Screen-Frame-and-Banners.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-기타-API](11b-Misc-APIs.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · mobject/utils.py 렌더러 베이스 클래스 팩토리 |