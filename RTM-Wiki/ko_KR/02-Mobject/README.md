# 02-Mobject

> 기능 색인 · 16페이지.

| 페이지 | 기능 |
| --- | --- |
| [01-구성-및-컨테이너](01-구성-컨테이너-추가-제거.md) | Mobject · Group · add / remove / add_to_back / insert · 인덱싱, 슬라이싱 및 반복 |
| [01b-구성-및-컨테이너-고급](01b-구성-컨테이너-추가-제거-고급.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-위치-지정](02-위치-지정.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-위치-지정-고급](02b-위치-지정-고급.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-측정](03-측정-크기와-위치-읽기.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · 중심점 및 경계점 패밀리 + 저수준 통계 |
| [04-크기-조정-회전-및-늘리기](04-확대-축소-회전-늘이기.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-크기-조정-회전-및-늘리기-고급](04b-스케일링-회전-및-늘이기-고급.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-스타일-및-색상](05-스타일과-색상-Mobject-레벨.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / 방사형 그라데이션 · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-복사-파생-및-상태](06-복사-파생-및-상태.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-animate-구문](07-animate-구문.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-업데이터](08-업데이터-Mobject의-메서드.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-업데이터-유틸리티](08b-업데이터-유틸리티-모듈-레벨.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-업데이터-애니메이션](09-업데이터-애니메이션-클래스-Scene.play로-직접-재생.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker-애니메이션-가능한-숫자](10-ValueTracker-애니메이션-가능한-숫자.md) | ValueTracker 생성 · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-화면-프레임-및-배너](11-화면-프레임과-브랜드-배너.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-기타-API](11b-나머지-API-사용-빈도는-낮지만-공개된-것들.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · mobject/utils.py 렌더러 베이스 클래스 팩토리 |