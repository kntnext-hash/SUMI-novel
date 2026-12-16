# Desktop preferences. The visible markers follow the action state.
init 70 python:
    from renpy.display.behavior import is_selected as study_selected

screen sheet_heading(caption):
    vbox:
        spacing 15
        hbox:
            spacing 15
            add "ui/ink/petals.png" yalign 0.5 zoom 0.73
            text caption color "#342b2a" size 37 kerning 4 yalign 0.5
        add Solid("#6b4b455c") xysize (536, 1)

screen sheet_row(caption, pref_action, radio=False, state=None):
    $ active = study_selected(pref_action) if state is None else state
    $ glyph = ("picked" if active else "radio") if radio else ("checked" if active else "box")
    button:
        action pref_action
        xysize (536, 64)
        padding (6, 0)
        background None
        hover_background Solid("#74474813")
        hbox:
            yalign 0.5
            spacing 20
            add ("ui/ink/" + glyph + ".png") yalign 0.5
            text caption size 30 kerning 1 color ("#693940" if active else "#332e2c") yalign 0.5

screen sheet_slider(caption, pref_kind, sample=None):
    vbox:
        spacing 9
        hbox:
            xsize 536
            ysize 50
            text caption size 29 color "#342e2c" yalign 0.5
            if sample:
                textbutton _("試聴"):
                    action Play("sound",sample)
                    yalign 0.5
                    xalign 1.0
                    text_size 23
                    text_color "#6e393e"
                    text_hover_color "#201c1a"
                    text_underline True
                    padding (14, 3)
        bar:
            value Preference(pref_kind)
            xysize (536, 42)
            left_bar Transform(Solid("#76454b"), ysize=5, yalign=0.5)
            right_bar Transform(Solid("#b4a99e"), ysize=3, yalign=0.5)
            thumb "ui/ink/knob.png"
            hover_thumb "ui/ink/knob.png"
            thumb_align 0.5
            thumb_offset 12
            left_gutter 12
            right_gutter 12

init offset = 80
screen preferences():
    tag menu
    use game_menu(_("設定")):
        fixed:
            xysize (1490, 838)
            vbox:
                pos (116, 25)
                spacing 24
                use sheet_heading(_("画面表示"))
                vbox:
                    use sheet_row(_("ウィンドウ"), Preference("display", "window"), True, not preferences.fullscreen)
                    use sheet_row(_("全画面"), Preference("display", "fullscreen"), True, preferences.fullscreen)
            vbox:
                pos (826, 25)
                spacing 24
                use sheet_heading(_("スキップ"))
                vbox:
                    use sheet_row(_("未読部分もスキップ"), Preference("skip", "toggle"))
                    use sheet_row(_("選択肢の後も継続"), Preference("after choices", "toggle"))
                    use sheet_row(_("画面切替の演出を省略"), InvertSelected(Preference("transitions", "toggle")))
            vbox:
                pos (116, 384)
                spacing 31
                use sheet_heading(_("文章"))
                use sheet_slider(_("文字速度"), "text speed")
                use sheet_slider(_("自動送りの待ち時間"), "auto-forward time")
            vbox:
                pos (826, 384)
                spacing 31
                use sheet_heading(_("音量"))
                use sheet_slider(_("音楽の音量"), "music volume")
                use sheet_slider(_("効果音の音量"), "sound volume", config.sample_sound)
                use sheet_row(_("すべて消音"), Preference("all mute", "toggle"))

init offset = 0
