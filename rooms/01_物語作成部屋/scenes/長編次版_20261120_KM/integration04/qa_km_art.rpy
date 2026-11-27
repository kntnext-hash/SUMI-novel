init 999 python:
    config.window_title = "KM next integration04 QA"
    config.savedir = config.basedir + "/isolated_saves"
    config.save_directory = "km-next-integration04-20261120"
    preferences.text_cps = 0
    config.skip_delay = 0
    import json as km_qa_json
    km_qa_results = []
    def km_qa_capture(name, expected):
        tags = list(renpy.get_showing_tags(layer="master"))
        assert tags == [expected], (name, tags, expected)
        path = 'C:/Users/che22/Documents/ChatGPT/SUMI/SUMI-novel/rooms/01_物語作成部屋/scenes/長編次版_20261120_KM/integration04/evidence' + "/" + name + ".png"
        renpy.screenshot(path)
        km_qa_results.append(dict(name=name, expected=expected, tags=tags, location=km_art_location, reread=reread))
        with open('C:/Users/che22/Documents/ChatGPT/SUMI/SUMI-novel/rooms/01_物語作成部屋/scenes/長編次版_20261120_KM/integration04/evidence/results.json', "w", encoding="utf-8") as stream: km_qa_json.dump(km_qa_results, stream, ensure_ascii=False, indent=2)

label qa_k1_first:
    $ reread = False
    jump node_C06S03

label qa_m1_first:
    $ reread = False
    jump node_C07S04

label qa_cg_rabbit_first:
    $ reread = False
    jump node_C02S04

label qa_cg_train_shoulder_first:
    $ reread = False
    jump node_C04S06

label qa_portrait_first:
    $ reread = False
    jump node_C01S02

label qa_k1_full:
    $ reread = True
    jump node_C06S03

label qa_m1_full:
    $ reread = True
    jump node_C07S04

label qa_cg_rabbit_full:
    $ reread = True
    jump node_C02S04

label qa_cg_train_shoulder_full:
    $ reread = True
    jump node_C04S06

label qa_portrait_full:
    $ reread = True
    jump node_C01S02

testcase km_art:
    advance until screen "main_menu" timeout 120
    run Start("qa_k1_first")
    advance until eval km_art_location == ('story_ch06.rpy', 103) timeout 60
    pause 0.5
    $ km_qa_capture('k1_first_before', 'cg_table_drink__2')
    advance until eval km_art_location == ('story_ch06.rpy', 104) timeout 60
    pause 0.5
    $ km_qa_capture('k1_first_start', 'cg_ear_blush__2')
    advance until eval km_art_location == ('story_ch06.rpy', 115) timeout 60
    pause 0.5
    $ km_qa_capture('k1_first_last', 'cg_ear_blush__2')
    advance until eval km_art_location == ('story_ch06.rpy', 124) timeout 60
    pause 0.5
    $ km_qa_capture('k1_first_clear', 'bg_cafe__2')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_m1_first")
    advance until eval km_art_location == ('story_ch07.rpy', 117) timeout 60
    pause 0.5
    $ km_qa_capture('m1_first_call_before_reply', 'bg_field__2')
    advance until eval km_art_location == ('story_ch07.rpy', 118) timeout 60
    pause 0.5
    $ km_qa_capture('m1_first_reply', 'bg_field__2')
    advance until eval km_art_location == ('story_ch07.rpy', 119) timeout 60
    pause 0.5
    $ km_qa_capture('m1_first_start', 'cg_sleeve_find__2')
    advance until eval km_art_location == ('story_ch07.rpy', 122) timeout 60
    pause 0.5
    $ km_qa_capture('m1_first_last', 'cg_sleeve_find__2')
    advance until eval km_art_location == ('story_ch07.rpy', 123) timeout 60
    pause 0.5
    $ km_qa_capture('m1_first_clear', 'bg_field__2')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_cg_rabbit_first")
    advance until eval km_art_location == ('story_ch02.rpy', 139) timeout 60
    pause 0.5
    $ km_qa_capture('cg_rabbit_first_show', 'cg_rabbit__1a')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_cg_train_shoulder_first")
    advance until eval km_art_location == ('story_ch04.rpy', 223) timeout 60
    pause 0.5
    $ km_qa_capture('cg_train_shoulder_first_show', 'cg_train_shoulder__1c')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_portrait_first")
    advance until eval km_art_location == ('story_ch01.rpy', 55) timeout 60
    pause 0.5
    $ km_qa_capture('portrait_first_before', 'bg_room_apr__0')
    advance until eval km_art_location == ('story_ch01.rpy', 58) timeout 60
    pause 0.5
    $ km_qa_capture('portrait_first_recognition', 'bg_room_apr__0')
    advance until eval km_art_location == ('story_ch01.rpy', 64) timeout 60
    pause 0.5
    $ km_qa_capture('portrait_first_cg', 'cg_seat_intro__0')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_k1_full")
    advance until eval km_art_location == ('story_ch06.rpy', 103) timeout 60
    pause 0.5
    $ km_qa_capture('k1_full_before', 'cg_table_drink__full')
    advance until eval km_art_location == ('story_ch06.rpy', 104) timeout 60
    pause 0.5
    $ km_qa_capture('k1_full_start', 'cg_ear_blush__full')
    advance until eval km_art_location == ('story_ch06.rpy', 115) timeout 60
    pause 0.5
    $ km_qa_capture('k1_full_last', 'cg_ear_blush__full')
    advance until eval km_art_location == ('story_ch06.rpy', 124) timeout 60
    pause 0.5
    $ km_qa_capture('k1_full_clear', 'bg_cafe__full')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_m1_full")
    advance until eval km_art_location == ('story_ch07.rpy', 117) timeout 60
    pause 0.5
    $ km_qa_capture('m1_full_call_before_reply', 'bg_field__full')
    advance until eval km_art_location == ('story_ch07.rpy', 118) timeout 60
    pause 0.5
    $ km_qa_capture('m1_full_reply', 'bg_field__full')
    advance until eval km_art_location == ('story_ch07.rpy', 119) timeout 60
    pause 0.5
    $ km_qa_capture('m1_full_start', 'cg_sleeve_find__full')
    advance until eval km_art_location == ('story_ch07.rpy', 122) timeout 60
    pause 0.5
    $ km_qa_capture('m1_full_last', 'cg_sleeve_find__full')
    advance until eval km_art_location == ('story_ch07.rpy', 123) timeout 60
    pause 0.5
    $ km_qa_capture('m1_full_clear', 'bg_field__full')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_cg_rabbit_full")
    advance until eval km_art_location == ('story_ch02.rpy', 139) timeout 60
    pause 0.5
    $ km_qa_capture('cg_rabbit_full_show', 'cg_rabbit__full')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_cg_train_shoulder_full")
    advance until eval km_art_location == ('story_ch04.rpy', 223) timeout 60
    pause 0.5
    $ km_qa_capture('cg_train_shoulder_full_show', 'cg_train_shoulder__full')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    run Start("qa_portrait_full")
    advance until eval km_art_location == ('story_ch01.rpy', 55) timeout 60
    pause 0.5
    $ km_qa_capture('portrait_full_before', 'bg_room_apr__full')
    advance until eval km_art_location == ('story_ch01.rpy', 58) timeout 60
    pause 0.5
    $ km_qa_capture('portrait_full_recognition', 'bg_room_apr__full')
    advance until eval km_art_location == ('story_ch01.rpy', 64) timeout 60
    pause 0.5
    $ km_qa_capture('portrait_full_cg', 'cg_seat_intro__full')
    run MainMenu(confirm=False)
    advance until screen "main_menu" timeout 30
    $ assert len(km_qa_results) == 28
