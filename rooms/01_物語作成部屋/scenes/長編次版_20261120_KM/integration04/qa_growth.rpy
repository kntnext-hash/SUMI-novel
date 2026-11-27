init 999 python:
    config.window_title = "KM hand hair growth QA"
    config.savedir = config.basedir + "/isolated_saves"
    config.save_directory = "km-growth-20261120"
    preferences.text_cps = 0
    config.skip_delay = 0.03
    import json as growth_qa_json
    def growth_capture(name, kind, low, high):
        if not reread and not name.startswith("follow_"):
            image_tag = "cg_hands__2" if kind == "hands" else "cg_hair_wind__3"
            assert isinstance(renpy.get_registered_image(image_tag), KMGrowth)
        value = km_growth_fraction(kind)
        assert low <= value <= high, (name, value, km_growth_location, km_growth_snap)
        renpy.screenshot('C:/Users/che22/Documents/ChatGPT/SUMI/SUMI-novel/rooms/01_物語作成部屋/scenes/長編次版_20261120_KM/integration04/growth_evidence' + "/" + name + ".png")
        record = dict(name=name, fraction=value, location=km_growth_location, phase=km_growth_phase(kind), reread=reread, tags=list(renpy.get_showing_tags(layer="master")))
        with open('C:/Users/che22/Documents/ChatGPT/SUMI/SUMI-novel/rooms/01_物語作成部屋/scenes/長編次版_20261120_KM/integration04/growth_evidence/results.jsonl', "a", encoding="utf-8") as stream: stream.write(growth_qa_json.dumps(record,ensure_ascii=False)+"\n")

label qa_growth_hands:
    $ reread = False
    jump node_C05S06

label qa_growth_hands_full:
    $ reread = True
    jump node_C05S06

label qa_growth_hair:
    $ reread = False
    jump node_C07S04

label qa_growth_hair_full:
    $ reread = True
    jump node_C07S04

testcase growth:
    advance until screen "main_menu" timeout 120
    run Start("qa_growth_hands")
    advance until eval km_growth_location == ('story_ch05.rpy', 224, 0) timeout 60
    pause 0.1
    $ growth_capture("hands_seed", "hands", 0, 0)
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 0) timeout 60
    pause 0.05
    $ growth_capture("hands_start", "hands", 0, 0.4)
    pause 3.8
    $ growth_capture("hands_finish", "hands", 1, 1)
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 1) timeout 30
    pause 0.1
    $ growth_capture("hands_next", "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hands")
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 0) timeout 60
    pause 1.3
    $ growth_capture("hands_middle", "hands", 0.2, 0.95)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hands")
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 0) timeout 60
    pause 0.15
    $ assert 0 < km_growth_fraction("hands") < 1
    $ renpy.save("growth_hands")
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 1) timeout 30
    $ renpy.load("growth_hands")
    pause 0.4
    $ assert km_growth_location == ('story_ch05.rpy', 225, 0)
    $ growth_capture("hands_loaded_middle", "hands", 1, 1)
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 1) timeout 30
    run Rollback()
    pause 0.3
    $ assert km_growth_location == ('story_ch05.rpy', 225, 0)
    $ growth_capture("hands_rollback", "hands", 1, 1)
    run Rollback()
    pause 0.3
    $ assert km_growth_location == ('story_ch05.rpy', 224, 0)
    $ growth_capture("hands_rollback_seed", "hands", 0, 0)
    run Rollback()
    pause 0.3
    $ assert km_growth_location == ('story_ch05.rpy', 215, 0)
    $ growth_capture("hands_rollback_before", "hands", 0, 0)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hands_full")
    advance until eval km_growth_location == ('story_ch05.rpy', 225, 0) timeout 60
    pause 0.1
    $ assert reread
    $ growth_capture("hands_full", "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hair")
    advance until eval km_growth_location == ('story_ch07.rpy', 159, 0) timeout 60
    pause 0.1
    $ growth_capture("hair_seed", "hair", 0, 0)
    advance until eval km_growth_location == ('story_ch07.rpy', 159, 1) timeout 60
    pause 0.05
    $ growth_capture("hair_start", "hair", 0, 0.4)
    pause 3.8
    $ growth_capture("hair_finish", "hair", 1, 1)
    advance until eval km_growth_location == ('story_ch07.rpy', 160, 0) timeout 30
    pause 0.1
    $ growth_capture("hair_next", "hair", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hair")
    advance until eval km_growth_location == ('story_ch07.rpy', 159, 1) timeout 60
    pause 1.3
    $ growth_capture("hair_middle", "hair", 0.2, 0.95)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hair")
    advance until eval km_growth_location == ('story_ch07.rpy', 159, 1) timeout 60
    pause 0.15
    $ assert 0 < km_growth_fraction("hair") < 1
    $ renpy.save("growth_hair")
    advance until eval km_growth_location == ('story_ch07.rpy', 160, 0) timeout 30
    $ renpy.load("growth_hair")
    pause 0.4
    $ assert km_growth_location == ('story_ch07.rpy', 159, 1)
    $ growth_capture("hair_loaded_middle", "hair", 1, 1)
    advance until eval km_growth_location == ('story_ch07.rpy', 160, 0) timeout 30
    run Rollback()
    pause 0.3
    $ assert km_growth_location == ('story_ch07.rpy', 159, 1)
    $ growth_capture("hair_rollback", "hair", 1, 1)
    run Rollback()
    pause 0.3
    $ assert km_growth_location == ('story_ch07.rpy', 159, 0)
    $ growth_capture("hair_rollback_seed", "hair", 0, 0)
    run Rollback()
    pause 0.3
    $ assert km_growth_location == ('story_ch07.rpy', 150, 0)
    $ growth_capture("hair_rollback_before", "hair", 0, 0)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hair_full")
    advance until eval km_growth_location == ('story_ch07.rpy', 159, 1) timeout 60
    pause 0.1
    $ assert reread
    $ growth_capture("hair_full", "hair", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hands")
    advance until eval km_growth_location == ('story_ch05.rpy', 224, 0) timeout 60
    $ preferences.skip_unseen = False
    $ config.skip_delay = 0.3
    run Skip()
    pause 0.65
    $ growth_capture("hands_skip", "hands", 1, 1)
    $ config.skipping = None
    $ config.skip_delay = 0.03
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_growth_hair")
    advance until eval km_growth_location == ('story_ch07.rpy', 159, 0) timeout 60
    $ preferences.skip_unseen = False
    $ config.skip_delay = 0.3
    run Skip()
    pause 0.65
    $ growth_capture("hair_skip", "hair", 1, 1)
    $ config.skipping = None
    $ config.skip_delay = 0.03
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_bath_print__3")
    advance until eval km_growth_location == ('story_ch08.rpy', 9, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_bath_print__3']
    $ growth_capture('follow_cg_bath_print__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_bento_jan__3")
    advance until eval km_growth_location == ('story_ch10.rpy', 57, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_bento_jan__3']
    $ growth_capture('follow_cg_bento_jan__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_bridge_ask__3")
    advance until eval km_growth_location == ('story_ch10.rpy', 218, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_bridge_ask__3']
    $ growth_capture('follow_cg_bridge_ask__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_can_pause__3")
    advance until eval km_growth_location == ('story_ch08.rpy', 222, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_can_pause__3']
    $ growth_capture('follow_cg_can_pause__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_can_reply__3")
    advance until eval km_growth_location == ('story_ch08.rpy', 230, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_can_reply__3']
    $ growth_capture('follow_cg_can_reply__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_choco__4")
    advance until eval km_growth_location == ('story_ch11.rpy', 105, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_choco__4']
    $ growth_capture('follow_cg_choco__4', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_ear_blush__2")
    advance until eval km_growth_location == ('story_ch06.rpy', 104, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_ear_blush__2']
    $ growth_capture('follow_cg_ear_blush__2', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_first_face__4")
    advance until eval km_growth_location == ('story_ch10.rpy', 254, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_first_face__4']
    $ growth_capture('follow_cg_first_face__4', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_garden_joined__3")
    advance until eval km_growth_location == ('story_ch08.rpy', 257, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_garden_joined__3']
    $ growth_capture('follow_cg_garden_joined__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_garden_plan__3")
    advance until eval km_growth_location == ('story_ch08.rpy', 247, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_garden_plan__3']
    $ growth_capture('follow_cg_garden_plan__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_gift__3")
    advance until eval km_growth_location == ('story_ch09.rpy', 197, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_gift__3']
    $ growth_capture('follow_cg_gift__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_glove__3")
    advance until eval km_growth_location == ('story_ch09.rpy', 248, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_glove__3']
    $ growth_capture('follow_cg_glove__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_hair_wind__2")
    advance until eval km_growth_location == ('story_ch07.rpy', 147, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_hair_wind__2']
    $ growth_capture('follow_cg_hair_wind__2', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_lattice__3")
    advance until eval km_growth_location == ('story_ch08.rpy', 113, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_lattice__3']
    $ growth_capture('follow_cg_lattice__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_screen_portrait__3")
    advance until eval km_growth_location == ('story_ch07.rpy', 174, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_screen_portrait__3']
    $ growth_capture('follow_cg_screen_portrait__3', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_sleeve_find__2")
    advance until eval km_growth_location == ('story_ch07.rpy', 119, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_sleeve_find__2']
    $ growth_capture('follow_cg_sleeve_find__2', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_solo__4")
    advance until eval km_growth_location == ('story_ch11.rpy', 170, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_solo__4']
    $ growth_capture('follow_cg_solo__4', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_table_drink__2")
    advance until eval km_growth_location == ('story_ch06.rpy', 95, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_table_drink__2']
    $ growth_capture('follow_cg_table_drink__2', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_follow_cg_wet_shoes__2")
    advance until eval km_growth_location == ('story_ch06.rpy', 236, 0) timeout 60
    pause 0.2
    $ assert list(renpy.get_showing_tags(layer="master")) == ['cg_wet_shoes__2']
    $ growth_capture('follow_cg_wet_shoes__2', "hands", 1, 1)
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30

label qa_follow_cg_bath_print__3:
    $ reread = False
    jump node_C08S01

label qa_follow_cg_bento_jan__3:
    $ reread = False
    jump node_C10S03

label qa_follow_cg_bridge_ask__3:
    $ reread = False
    jump node_C10S07

label qa_follow_cg_can_pause__3:
    $ reread = False
    jump node_C08S06

label qa_follow_cg_can_reply__3:
    $ reread = False
    jump node_C08S06

label qa_follow_cg_choco__4:
    $ reread = False
    jump node_C11S04

label qa_follow_cg_ear_blush__2:
    $ reread = False
    jump node_C06S03

label qa_follow_cg_first_face__4:
    $ reread = False
    jump node_C10S07

label qa_follow_cg_garden_joined__3:
    $ reread = False
    jump node_C08S07

label qa_follow_cg_garden_plan__3:
    $ reread = False
    jump node_C08S07

label qa_follow_cg_gift__3:
    $ reread = False
    jump node_C09S06

label qa_follow_cg_glove__3:
    $ reread = False
    jump node_C09S07

label qa_follow_cg_hair_wind__2:
    $ reread = False
    jump node_C07S04

label qa_follow_cg_lattice__3:
    $ reread = False
    jump node_C08S03

label qa_follow_cg_screen_portrait__3:
    $ reread = False
    jump node_C07S04

label qa_follow_cg_sleeve_find__2:
    $ reread = False
    jump node_C07S04

label qa_follow_cg_solo__4:
    $ reread = False
    jump node_C11S06

label qa_follow_cg_table_drink__2:
    $ reread = False
    jump node_C06S03

label qa_follow_cg_wet_shoes__2:
    $ reread = False
    jump node_C06S06

