# Keep generated story line numbers stable for saves, portraits, sound and CG cues.
image bg_train__1c = "images/BG_train__1C.webp"
image bg_train__full = "images/BG_train__FULL.webp"
image bg_shop__full = Transform("images/BG_shop.png", xysize=(1920,1080))
image bg_shop__3 = Transform("images/BG_shop.png", xysize=(1920,1080), matrixcolor=SaturationMatrix(0.0))
image bg_landing__full = Transform("images/BG_landing.png", xysize=(1920,1080))
image bg_landing__3 = Transform("images/BG_landing.png", xysize=(1920,1080), matrixcolor=SaturationMatrix(0.0))

init 150 python:
    spring_places = {}
    for spring_id, windows in {
        'ch02': [(66,66,'sumi_room','0')],
        'ch04': [(45,53,'room_jun','1b'), (78,99,'home_entry','0'), (100,105,'home_kitchen','1b'),
                 (115,123,'station','2'), (124,128,'market','1b'), (206,218,'train','1c'),
                 (231,234,'train','1c'), (235,237,'station','2')],
        'ch05': [(177,210,'stairs','1c'), (246,251,'home_kitchen','1c'), (252,252,'home_entry','0'), (253,264,'sumi_room','1b')],
        'ch06': [(34,34,'home_kitchen','1c')],
        'ch07': [(10,14,'home_entry','0'), (15,20,'room_jun','2')],
        'ch09': [(61,73,'room_dec','3'), (74,79,'sumi_room','3'), (80,92,'shop','3'), (93,93,'sumi_room','3')],
        'ch10': [(99,126,'landing','3')],
        'ch11': [(28,28,'station','3'), (220,234,'room_feb','full')],
        'ch12': [(18,18,'home_entry','5'), (19,30,'bridge_mar','5'), (85,92,'school_corridor','full'),
                 (93,93,'room_mar','5'), (94,94,'school_corridor','full')],
        'end_b': [(73,75,'sumi_room','5')],
        'end_c': [(160,167,'home_entry','5'),(168,171,'home_kitchen','5'),(172,172,'sumi_room','5'),
                  (182,183,'crossing','5'), (184,188,'touka_kitchen','5'), (189,192,'touka_room','5')],
        'end_d': [(126,155,'sumi_room','5')]
    }.items():
        for first_line, last_line, place_name, stage_id in windows:
            for spring_line in range(first_line, last_line + 1):
                spring_places[("story_" + spring_id + ".rpy", spring_line)] = ("bg_" + place_name + "__", stage_id)
    def spring_place(event, interact=True, **kwargs):
        if event != "begin" or not interact:
            return
        source, line, part, count = adv_original_location(*renpy.get_filename_line())
        place = spring_places.get((source,line))
        if place:
            target = place[0] + ("full" if reread else place[1])
            if not renpy.showing(target):
                renpy.scene()
                renpy.show(target)
    config.all_character_callbacks.append(spring_place)

    def spring_ending():
        box = renpy.get_screen("say")
        return box and box.scope.get("what") == "―― 終 ――"

    def spring_ending_name():
        source = renpy.get_filename_line()[0].replace("\\", "/").split("/")[-1]
        return next((title for key, title in ending_titles if source == "story_end_" + key.lower() + ".rpy"), "")

transform spring_reveal:
    alpha 0.0
    ease 0.8 alpha 1.0

transform spring_roll:
    ypos 1090
    linear 32.0 ypos -1920

screen spring_end():
    add "images/BG_bridge_spring__FULL.webp" xysize (1920, 1080)
    add Solid("#fffaf3df")
    fixed:
        xysize (1920, 1920)
        at spring_roll
        vbox:
            xalign 0.5
            spacing 42
            text "顔のない春" size 86 kerning 16 xalign 0.5 color "#282329"
            text "きみの色が見えるまで。" size 30 kerning 5 xalign 0.5 color "#514047"
            add "ui/ink/water_wine.png" xalign 0.5
            $ title = spring_ending_name()
            text "「[title]」" size 44 xalign 0.5 color "#282329"
            null height 62
            vbox:
                xalign 0.5
                spacing 6
                text "企画・制作" size 25 kerning 5 color "#784650" xalign 0.5
                add studio_art zoom 0.30 xalign 0.5
            for role, value in (("美術・制作支援", "ImageGen  ／  Codex"), ("音楽", "「春の余白」ほか　／　Codex"), ("録音素材", "Freesound   ·   OpenGameArt   ·   BigSoundBank"), ("書体・ゲームエンジン", "Noto Serif CJK JP   ·   Ren'Py")):
                vbox:
                    xalign 0.5
                    spacing 10
                    text role size 25 kerning 5 color "#784650" xalign 0.5
                    text value size 36 color "#282329" xalign 0.5
            add "ui/ink/sprig.png" xalign 0.5
            text "最後までお読みいただき、ありがとうございました。" color "#34292c" size 32 xalign 0.5
            text "―― 終 ――" color "#282329" size 40 xalign 0.5
    text "クリックでタイトルへ" size 23 color "#523943" pos (1850, 1028) anchor (1.0, 0.5)
    timer 32.0 action Return()

screen spring_cover():
    $ finished = persistent.unlocked_reread
    $ ink = "#332a30" if finished else "#282828"
    $ line_color = "#966460" if finished else "#626262"
    add Solid("#faf8f2f2") xsize 440 ysize 1080
    add Solid("#43362e47") xpos 423 xsize 1 ysize 1080
    vbox:
        xpos 64
        ypos 60
        spacing 13
        text "顔のない春" size 57 kerning 7 color ink
        text "きみの色が見えるまで。" size 25 kerning 2 color line_color
    add Solid(line_color) xpos 66 ypos 215 xysize (74, 2)
    vbox:
        xpos 46
        ypos (248 if finished else 261)
        spacing (1 if finished else 4)
        style_prefix "spring"
        textbutton "はじめから" action Start()
        if finished:
            textbutton "全彩再読" action Start("reread_start")
            textbutton "最後の選択から" action ShowMenu("ending_revisit")
        textbutton "ロード" action ShowMenu("load")
        null height 16
        textbutton "CGギャラリー" action ShowMenu("cg_album")
        textbutton "エンディング一覧" action ShowMenu("ending_records")
        if renpy.loadable("movies/opening.webm"):
            textbutton "オープニング" action Replay("opening_replay", locked=False)
        null height 16
        textbutton "設定" action ShowMenu("preferences")
        textbutton "操作方法" action ShowMenu("help")
        textbutton "作品情報" action ShowMenu("about")
        textbutton "終了" action Quit(confirm=True)
    add Solid("#49372e4d") xpos 66 ypos 921 xysize (292, 1)
    add studio_art zoom 0.146 xpos 212 xanchor 0.5 ypos 930

style spring_button is button:
    xysize (345, 56)
    padding (21, 3)
    background None
    hover_background Solid("#3e3935")
style spring_button_text is text:
    font gui.interface_text_font
    size 29
    kerning 2
    yalign 0.5
    color "#282727"
    hover_color "#ffffff"

init 45:
    style quick_button:
        background Solid("#faf8f3f7")
        padding (17, 9)
        hover_background Solid("#373432")
        selected_background Solid("#4e4946")
    style quick_button_text:
        size 26
        idle_color "#312e2a"
        hover_color "#ffffff"
        selected_color "#ffffff"
        insensitive_color "#77736e"
    style quick_menu:
        spacing 2
        yoffset -3
    style choice_button:
        xsize 960
        padding (50, 24)
        hover_background Solid("#302d2bf7")
    style choice_button_text:
        size 36
        idle_color "#24211e"
        hover_color "#ffffff"
    style choice_vbox:
        spacing 16
    style navigation_button_text:
        size 28
        idle_color "#32302c"
        selected_color "#673f38"
        hover_color "#151310"
    style navigation_button:
        padding (14, 7)
    style game_menu_title:
        color "#282522"

