# 02-Mobject

> विशेषता सूची · 16 पृष्ठ

| पृष्ठ | विशेषताएँ |
| --- | --- |
| [01-निर्माण-और-कंटेनर](01-निर्माण-कंटेनर-और-add-remove.md) | Mobject · Group · add / remove / add_to_back / insert · इंडेक्सिंग, स्लाइसिंग और इटरेशन |
| [01b-निर्माण-और-कंटेनर-उन्नत](01b-निर्माण-कंटेनर-और-जोड़ें-हटाएँ-उन्नत.md) | get_family / family_members_with_points / split · has_points / has_no_points / get_num_points · set · set_default · reset_points / generate_points / init_colors |
| [02-पोज़िशनिंग](02-स्थिति-निर्धारण.md) | shift · move_to · next_to · to_edge / to_corner · center / align_to |
| [02b-पोज़िशनिंग-उन्नत](02b-स्थिति-निर्धारण-उन्नत.md) | align_on_border · set_coord / set_x / set_y / set_z · arrange · arrange_in_grid · surround / replace · put_start_and_end_on · shift_onto_screen / is_off_screen · space_out_submobjects |
| [03-मापन](03-मापन-आकार-और-स्थितियाँ-पढ़ना.md) | width / height / depth · get_center / get_top / get_bottom / get_left / get_right · get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point · length_over_dim / get_all_points · सेंट्रॉइड और बाउंड्री-बिंदु परिवार + निम्न-स्तरीय सांख्यिकी |
| [04-स्केलिंग-रोटेशन-और-स्ट्रेचिंग](04-स्केलिंग-रोटेशन-और-स्ट्रेचिंग.md) | scale · rotate / rotate_about_origin · flip · stretch / stretch_about_point |
| [04b-स्केलिंग-रोटेशन-और-स्ट्रेचिंग-उन्नत](04b-स्केलिंग-घूर्णन-और-स्ट्रेचिंग-उन्नत.md) | rescale_to_fit · scale_to_fit_* / stretch_to_fit_* · pose_at_angle · apply_function / apply_matrix / apply_complex_function · apply_points_function_about_point · repeat / reverse_points |
| [05-शैली-और-रंग](05-शैली-और-रंग-Mobject-स्तर.md) | set_color · set_color_by_gradient / set_submobject_colors_by_gradient / रेडियल ग्रेडिएंट · fade_to / fade · get_color / match_color / to_original_color · set_z_index / set_z_index_by_z_Point3D · add_background_rectangle |
| [06-प्रतिलिपि-व्युत्पत्ति-और-स्थिति](06-कॉपी-करना-व्युत्पन्न-करना-और-स्थिति.md) | copy · become · save_state / restore · generate_target · interpolate · match_dim_size / match_width / match_height / match_depth · match_coord / match_x / match_y / match_z / match_points / align_points |
| [07-animate-सिंटैक्स](07-animate-सिंटैक्स.md) | .animate · override_animate · add_animation_override / animation_override_for |
| [08-Updaters-Mobject-पर-मेथड्स](08-Updaters-Mobject-पर-मेथड्स.md) | add_updater · remove_updater / clear_updaters · suspend_updating / resume_updating / update · always · get_updaters / get_time_based_updaters / has_time_based_updater / match_updaters |
| [08b-Updater-उपयोगिताएँ](08b-Updater-उपयोगिताएँ-मॉड्यूल-स्तर.md) | always_redraw · always / f_always · always_shift / always_rotate · turn_animation_into_updater / cycle_animation |
| [09-Updater-एनिमेशन](09-अपडेटर-एनिमेशन-क्लासेस-Scene.play-द्वारा-सीधे-चलाए-जाने-वाले.md) | UpdateFromFunc · UpdateFromAlphaFunc · MaintainPositionRelativeTo |
| [10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ](10-ValueTracker-एनिमेट-किए-जा-सकने-वाली-संख्याएँ.md) | ValueTracker निर्माण · get_value / set_value / increment_value · interpolate · ComplexValueTracker |
| [11-स्क्रीन-फ़्रेम-और-बैनर](11-स्क्रीन-फ़्रेम-और-ब्रांडेड-बैनर.md) | ScreenRectangle · FullScreenRectangle · ManimBanner |
| [11b-विविध-API](11b-शेष-API-कम-प्रयोग-होने-वाली-लेकिन-सार्वजनिक.md) | get_image / show / save_image · sort / shuffle / invert · apply_to_family · get_start / get_end / get_start_and_end / get_pieces / point_from_proportion / proportion_from_point · mobject/utils.py रेंडरर बेस-क्लास फ़ैक्टरियाँ |