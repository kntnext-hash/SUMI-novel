# Windows interface. All coordinates are in the game's 1920 x 1080 layout.
init offset = 80

style ink_cover_button is button:
    xysize (396, 58)
    padding (58, 0, 4, 0)
    background None
    hover_background "ui/ink/leaf_ash.png"
style ink_cover_button_text is text:
    font gui.interface_text_font
    yalign 0.5
    size 30
    kerning 2
    color "#312f2e"
    hover_color "#0f0f0f"
    insensitive_color "#827f79"
style ink_bloom_button is ink_cover_button:
    hover_background "ui/ink/leaf_wine.png"
style ink_bloom_button_text is ink_cover_button_text:
    color "#392d2b"
    hover_color "#6f3540"

screen spring_cover():
    $ finished = persistent.unlocked_reread
    $ shade = "wine" if finished else "ash"
    $ ink = "#362b2c" if finished else "#292826"
    $ accent = "#814452" if finished else "#383737"
    add Solid("#fbf9f3f2") xysize (508, 1080)
    add Solid("#43362e4a") xpos 491 xysize (1, 1080)
    add ("ui/ink/bough_" + shade + ".png") pos (290, 0) zoom 0.79 alpha 0.73
    hbox:
        xpos 245 xanchor 0.5 ypos 91
        text "顔のない" size 71 kerning 7 color ink
        text "春" size 71 kerning 7 color accent
    text "きみの色が見えるまで。" xpos 251 xanchor 0.5 ypos 191 size 26 kerning 4 color ink
    add ("ui/ink/water_" + shade + ".png") xpos 246 xanchor 0.5 ypos 237
    vbox:
        xpos 52
        ypos (276 if finished else 298)
        spacing (0 if finished else 5)
        style_prefix ("ink_bloom" if finished else "ink_cover")
        textbutton _("はじめから") action Start()
        if finished:
            textbutton _("全彩再読") action Start("reread_start")
            textbutton _("最後の選択から") action ShowMenu("ending_revisit")
        textbutton _("ロード") action ShowMenu("load")
        null height (6 if finished else 14)
        textbutton _("CGギャラリー") action ShowMenu("cg_album")
        textbutton _("エンディング一覧") action ShowMenu("ending_records")
        if renpy.loadable("movies/opening.webm"):
            textbutton _("オープニング") action Replay("opening_replay", locked=False)
        null height (6 if finished else 14)
        textbutton _("設定") action ShowMenu("preferences")
        textbutton _("操作方法") action ShowMenu("help")
        textbutton _("作品情報") action ShowMenu("about")
        textbutton _("終了") action Quit(confirm=True)
    add Solid("#49372e4d") xpos 95 ypos 938 xysize (302, 1)
    add studio_art zoom 0.139 xpos 246 xanchor 0.5 ypos 942

style ink_nav_button is button:
    xysize (290, 59)
    background None
    padding (25, 0, 2, 0)
    hover_background Solid("#74474810")
    selected_background Solid("#73434a18")
    selected_foreground Solid("#794551", xsize=4)
    selected_hover_background Solid("#73434a26")
style ink_nav_button_text is text:
    font gui.interface_text_font
    color "#38322f"
    size 27
    kerning 1
    yalign 0.5
    hover_color "#703744"
    selected_color "#713d47"
    insensitive_color "#8b827e"
style ink_link is text:
    font gui.interface_text_font
    size 27
    color "#61333e"
    hover_color "#39141b"
    underline True

screen navigation():
    vbox:
        pos (24, 201)
        spacing 6
        style_prefix "ink_nav"
        if main_menu:
            textbutton _("はじめから") action Start()
            if persistent.unlocked_reread:
                textbutton _("全彩再読") action Start("reread_start")
            textbutton _("CGギャラリー") action ShowMenu("cg_album")
            if renpy.loadable("movies/opening.webm"):
                textbutton _("オープニング") action Replay("opening_replay", locked=False)
        else:
            textbutton _("履歴") action ShowMenu("history")
            textbutton _("セーブ") action ShowMenu("save")
        use ending_navigation
        textbutton _("ロード") action ShowMenu("load")
        textbutton _("設定") action ShowMenu("preferences")
        if _in_replay:
            textbutton _("回想を終了") action EndReplay(confirm=True)
        elif not main_menu:
            textbutton _("タイトルへ") action MainMenu()
        textbutton _("作品情報") action ShowMenu("about")
        textbutton _("操作方法") action ShowMenu("help")
        textbutton _("終了") action Quit(confirm=True)

style ink_scroll_vscrollbar is vscrollbar:
    xsize 12
    base_bar Solid("#4a372a19")
    thumb Solid("#804e55ba")
    hover_thumb Solid("#72404b")
    unscrollable "hide"
style ink_scroll_side is side:
    spacing 21
style ink_scroll_viewport is viewport
style ink_scroll_vpgrid is vpgrid

screen game_menu(title, scroll=None, yinitial=0.0, spacing=0):
    add gui.main_menu_background xysize (1920,1080)
    add Solid("#f6f3ebf2")
    add Solid("#fffdf69b") xysize (336,1080)
    add Solid("#74534b38") xpos 335 xysize (1,1080)
    text "顔のない春" pos (49,54) size 38 kerning 8 color "#3b3230"
    add "ui/ink/water_wine.png" zoom 0.67 pos (46,123)
    use navigation
    hbox:
        pos (392,37)
        spacing 22
        add "ui/ink/sprig.png" zoom 0.69 yalign 0.5
        text title size 43 kerning 4 color "#392d30" yalign 0.5
    add Solid("#6045383a") xpos 393 ypos 115 xysize (1447,1)
    fixed:
        pos (340,130)
        xysize (1500,875)
        if scroll == "viewport":
            viewport:
                style_prefix "ink_scroll"
                yinitial yinitial
                scrollbars "vertical"
                mousewheel True
                draggable True
                pagekeys True
                side_yfill True
                vbox:
                    spacing spacing
                    transclude
        elif scroll == "vpgrid":
            vpgrid:
                style_prefix "ink_scroll"
                cols 1
                yinitial yinitial
                scrollbars "vertical"
                mousewheel True
                draggable True
                pagekeys True
                side_yfill True
                spacing spacing
                transclude
        else:
            transclude
    add Solid("#74474838") pos (48,932) xysize (232,1)
    button:
        action Return()
        pos (25,957)
        xysize (287,70)
        padding (22,0)
        background None
        hover_background Solid("#74474816")
        hbox:
            spacing 19
            yalign 0.5
            add "ui/ink/back.png" yalign 0.5
            text _("戻る") size 29 kerning 3 color "#6c3d46" yalign 0.5
    if main_menu:
        key "game_menu" action ShowMenu("main_menu")

style ink_tab_button is button:
    background Solid("#6e454a0d")
    hover_background Solid("#6e454a21")
    selected_background Solid("#75424b")
    padding (30,11)
    xminimum 204
style ink_tab_button_text is text:
    size 26
    font gui.interface_text_font
    xalign 0.5
    color "#533637"
    hover_color "#44212a"
    selected_color "#fffaf2"

screen help():
    tag menu
    default device = "keyboard"
    use game_menu(_("操作方法"),scroll="viewport"):
        vbox:
            xoffset 78
            spacing 13
            xsize 1330
            style_prefix "help"
            null height 16
            hbox:
                spacing 8
                style_prefix "ink_tab"
                textbutton _("キーボード") action SetScreenVariable("device","keyboard")
                textbutton _("マウス") action SetScreenVariable("device","mouse")
                if GamepadExists():
                    textbutton _("ゲームパッド") action SetScreenVariable("device","gamepad")
            null height 12
            if device == "keyboard":
                use keyboard_help
            elif device == "mouse":
                use mouse_help
            elif device == "gamepad":
                use gamepad_help

style help_label:
    xsize 295
    right_padding 47
style help_label_text:
    color "#713944"
    size 26
    textalign 0.0
    xalign 0.0
style help_text:
    size 26
    color "#312c2a"
    xmaximum 1080
    line_spacing 4

screen about():
    tag menu
    use game_menu(_("作品情報"),scroll="viewport"):
        vbox:
            xoffset 75
            xsize 1330
            spacing 22
            null height 1
            hbox:
                spacing 60
                add studio_art zoom 0.194 yalign 0.5
                vbox:
                    yalign 0.5
                    spacing 13
                    text "[config.name!t]" size 38 color "#372c2b"
                    text _("バージョン [config.version!t]") size 24 kerning 2 color "#73404a"
            add Solid("#71453555") xysize (1320,1)
            text "[gui.about!t]" size 26 color "#38312f" line_spacing 6
            text _("Made with {a=https://www.renpy.org/}Ren'Py{/a} [renpy.version_only].\n\n[renpy.license!t]") size 24 color "#423936" line_spacing 5
            null height 32

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    add Solid("#1e192187")
    frame:
        background Solid("#fffdf6")
        xalign 0.5
        yalign 0.5
        xminimum 860
        xmaximum 1470
        padding (75,39,75,65)
        vbox:
            xalign 0.5
            spacing 31
            add "ui/ink/water_wine.png" xalign 0.5
            text _(message) color "#342c2c" textalign 0.5 size 32 line_spacing 8 xalign 0.5
            hbox:
                xalign 0.5
                spacing 32
                style_prefix "ink_tab"
                textbutton _("はい") action yes_action
                textbutton _("いいえ") action no_action
    key "game_menu" action no_action

style notify_frame:
    background Solid("#443538ed")
    padding (35,16)
    xpos 32
    ypos 32
style notify_text:
    color "#fffaf2"
    size 26
style skip_frame:
    background Solid("#68404ae8")
    padding (32,15)
    xpos 32
    ypos 32
style skip_text:
    color "#fffaf2"
    size 25
style hyperlink_text:
    color "#7e3949"
    hover_color "#4a2028"
    underline True
init offset = 0
