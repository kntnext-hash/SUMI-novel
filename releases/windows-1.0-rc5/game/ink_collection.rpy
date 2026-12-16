# Paper collection surfaces. Keep the actual file, image and ending records in Ren'Py.
init offset = 85

style album_link is button:
    padding (19, 8)
    background None
    hover_background Solid("#76454b21")
    selected_background Solid("#76454b")
    selected_hover_background Solid("#633139")

style album_link_text is button_text:
    font gui.interface_text_font
    size 28
    color "#483534"
    hover_color "#642d36"
    selected_color "#fffaf5"
    selected_hover_color "#ffffff"
    insensitive_color "#8a827b"
    kerning 1
    align (0.5, 0.5)

style album_tile is button:
    padding (2, 2)
    background Solid("#a9978c")
    insensitive_background Solid("#bfb5a8")
    hover_background Solid("#75343e")

style album_option is album_link:
    padding (32, 18)
    xysize (540, 92)
    background Solid("#fffdfaee")
    hover_background Solid("#76454b")

style album_option_text is album_link_text:
    size 32
    hover_color "#fffaf3"

screen file_slots(title):
    default page_name_value = FilePageNameInputValue(pattern=_("ページ {}"), auto=_("オートセーブ"), quick=_("クイックセーブ"))
    use game_menu(title):
        fixed:
            xysize (1490, 856)
            order_reverse True
            button:
                pos (65, 9)
                xmaximum 900
                ysize 68
                key_events True
                background None
                hover_background Solid("#77454914")
                padding (0, 0)
                action page_name_value.Toggle()
                hbox:
                    spacing 18
                    yalign 0.5
                    add "ui/ink/petals.png" zoom 0.73 yalign 0.5
                    input:
                        value page_name_value
                        font gui.interface_text_font
                        size 35
                        kerning 2
                        color "#3b2c2c"
                        yalign 0.5
                        pixel_width 810
            if FilePageName() not in ("a", "q"):
                text _("ページ名をクリックして変更") color "#685954" size 23 pos (1433, 34) xanchor 1.0
            add Solid("#6b4b455c") pos (65, 77) xysize (1368, 1)

            grid gui.file_slot_cols gui.file_slot_rows:
                pos (65, 100)
                xspacing 30
                yspacing 26
                for i in range(gui.file_slot_cols * gui.file_slot_rows):
                    $ slot = i + 1
                    $ filled = FileLoadable(slot)
                    $ slot_number = FileSlotName(slot, gui.file_slot_cols * gui.file_slot_rows, auto="A", quick="Q", format="%s%02d")
                    button:
                        style "album_tile"
                        xysize (436, 282)
                        action FileAction(slot)
                        key "save_delete" action FileDelete(slot)
                        fixed:
                            add Solid("#fffdf7" if filled else "#faf7ef")
                            add "ui/album/bookmark.png" xpos 10
                            text slot_number xpos 35 xanchor 0.5 ypos 10 size (22 if len(slot_number) < 4 else 17) color "#fffaf0"
                            if filled:
                                add Transform(FileScreenshot(slot), xysize=(344, 194)) pos (70, 15)
                                $ timestamp = FileTime(slot, format=_("{#file_time}%Y / %m / %d   %H:%M"))
                                $ save_caption = FileSaveName(slot)
                                text timestamp size 24 color "#392b2b" pos (70, 215 if save_caption else 224)
                                if save_caption:
                                    text save_caption[:17] size 19 color "#5c4c47" pos (70, 247)
                                if FileNewest(slot):
                                    add "ui/ink/petals.png" pos (24, 236) zoom 0.58
                            else:
                                add "ui/album/book.png" align (0.5, 0.39)
                                text _("空きスロット") size 25 color "#675956" kerning 3 align (0.5, 0.69)

            hbox:
                pos (749, 725)
                xanchor 0.5
                spacing 13
                style_prefix "album"
                textbutton _("前へ") style "album_link" action FilePagePrevious()
                key "save_page_prev" action FilePagePrevious()
                if config.has_autosave:
                    textbutton _("オート") style "album_link" action FilePage("auto")
                if config.has_quicksave:
                    textbutton _("クイック") style "album_link" action FilePage("quick")
                for page in range(1, 10):
                    textbutton "[page]" style "album_link" action FilePage(page)
                textbutton _("次へ") style "album_link" action FilePageNext()
                key "save_page_next" action FilePageNext()

            if config.has_sync:
                if CurrentScreenName() == "save":
                    textbutton _("セーブをアップロード") style "album_link" action UploadSync() pos (749, 798) xanchor 0.5
                else:
                    textbutton _("セーブをダウンロード") style "album_link" action DownloadSync() pos (749, 798) xanchor 0.5

screen cg_album():
    tag menu
    default page = 0
    default selected = None
    default variant = 0
    default enlarged = False
    if selected is None:
        $ total = len(cg_album_entries)
        $ pages = (total + 11) // 12
        $ unlocked = sum(1 for _key, _rows in cg_album_entries if viewed_cg_stages(_rows))
        add Solid("#f5f2ea")
        hbox:
            pos (155, 57)
            spacing 21
            add "ui/ink/petals.png" yalign 0.5
            text _("CGギャラリー") color "#342b2a" size 48 kerning 3
        text _("閲覧できる絵　[unlocked] / [total]") color "#724047" size 30 kerning 1 pos (1765, 81) xanchor 1.0
        add Solid("#6b4b455c") pos (155, 152) xysize (1610, 1)
        grid 4 3:
            pos (155, 193)
            xspacing 22
            yspacing 23
            for index in range(page * 12, page * 12 + 12):
                if index < total:
                    $ viewed = viewed_cg_stages(cg_album_entries[index][1])
                    button:
                        style "album_tile"
                        xysize (386, 220)
                        action [SetScreenVariable("selected", index), SetScreenVariable("variant", 0)]
                        sensitive bool(viewed)
                        fixed:
                            if viewed:
                                add Solid("#fffdf6")
                                add Transform(viewed[0][1], xysize=(368, 207)) align (0.5, 0.5)
                                if len(viewed) > 1:
                                    add Solid("#332929de") pos (318, 170) xysize (57, 41)
                                    text ("×%d" % len(viewed)) color "#fffdf6" size 22 pos (347, 190) anchor (0.5, 0.5)
                            else:
                                add Solid("#eee9df")
                                add "ui/album/lock.png" align (0.5, 0.35)
                                text _("未開放") size 24 color "#655953" kerning 3 align (0.5, 0.72)
                else:
                    null width 386 height 220
        add Solid("#6b4b455c") pos (155, 940) xysize (1610, 1)
        hbox:
            pos (960, 992)
            anchor (0.5, 0.5)
            spacing 54
            textbutton _("前へ") style "album_link" action SetScreenVariable("page", page - 1) sensitive page > 0
            text "[page + 1] / [pages]" size 30 color "#392d2b" yalign 0.5
            textbutton _("次へ") style "album_link" action SetScreenVariable("page", page + 1) sensitive page < pages - 1
        textbutton _("戻る") style "album_link" pos (136, 992) yanchor 0.5 action Return()
    else:
        $ viewed = viewed_cg_stages(cg_album_entries[selected][1])
        if not viewed or variant >= len(viewed):
            timer 0.01 action [SetScreenVariable("selected", None), SetScreenVariable("enlarged", False)]
        elif enlarged:
            button:
                xysize (1920, 1080)
                padding (0, 0)
                action SetScreenVariable("enlarged", False)
                add Transform(viewed[variant][1], xysize=(1920, 1080))
            key "game_menu" action SetScreenVariable("enlarged", False)
        else:
            add Solid("#25201f")
            button:
                xysize (1632, 918)
                padding (0, 0)
                xalign 0.5
                action SetScreenVariable("enlarged", True)
                add Transform(viewed[variant][1], xysize=(1632, 918))
            add Solid("#f9f6ef") pos (0, 918) xysize (1920, 162)
            hbox:
                pos (960, 997)
                anchor (0.5, 0.5)
                spacing 36
                for i, (stage, path) in enumerate(viewed):
                    $ caption = _("全彩再読") if stage == "FULL" else _("初周") if len([s for s, p in cg_album_entries[selected][1] if s != "FULL"]) == 1 else _("初周") + " " + stage
                    textbutton caption style "album_link" action SetScreenVariable("variant", i) selected variant == i
            textbutton _("一覧へ") style "album_link" pos (135, 997) yanchor 0.5 action SetScreenVariable("selected", None)
            textbutton _("全画面で見る") style "album_link" pos (1785, 997) anchor (1.0, 0.5) action SetScreenVariable("enlarged", True)
            key "game_menu" action SetScreenVariable("selected", None)

screen ending_records():
    tag menu
    use game_menu(_("エンディング一覧")):
        fixed:
            xysize (1490, 856)
            $ completed = set(persistent.completed_endings or ())
            $ completed_count = len(completed)
            hbox:
                pos (114, 32)
                spacing 18
                add "ui/ink/petals.png" zoom 0.73 yalign 0.5
                text _("読了した結末　[completed_count] / 4") size 37 color "#342b2a" kerning 3
            add Solid("#6b4b455c") pos (114, 109) xysize (1252, 1)
            vbox:
                pos (114, 128)
                spacing 12
                for code, title in ending_titles:
                    fixed:
                        xysize (1252, 107)
                        $ read = code in completed
                        if read:
                            add Solid("#fffdf7cf")
                            add "ui/album/bookmark.png" xpos 25
                            text code color "#fffaf0" size 25 pos (50, 10) xanchor 0.5
                            text title size 35 kerning 2 pos (126, 53) yanchor 0.5 color "#392b2d"
                            text _("読了") color "#76454b" size 25 kerning 4 pos (1198, 53) anchor (1.0, 0.5)
                        else:
                            text code color "#6b5b56" size 26 pos (50, 53) anchor (0.5, 0.5)
                            add "ui/album/lock.png" zoom 0.6 pos (126, 53) yanchor 0.5
                            if code == "D":
                                text _("恋人として想いを伝える結末") size 27 pos (184, 53) yanchor 0.5 color "#665953"
                            text _("未読") color "#665953" size 25 kerning 4 pos (1198, 53) anchor (1.0, 0.5)
                        add Solid("#6b4b453d") pos (0, 106) xysize (1252, 1)
            if persistent.unlocked_reread and not completed:
                text _("旧版のクリア記録を引き継いでいます。\n各エンディングの読了記録は、次に読み終えたときに追加されます。") size 26 color "#544741" pos (114, 612)
            if persistent.unlocked_reread:
                textbutton _("最後の選択から") action ShowMenu("ending_revisit") style "album_option" pos (740, 710) xanchor 0.5

screen ending_revisit():
    tag menu
    use game_menu(_("最後の選択から")):
        fixed:
            xysize (1490, 856)
            if persistent.unlocked_reread:
                hbox:
                    pos (114, 62)
                    spacing 18
                    add "ui/ink/petals.png" zoom 0.73 yalign 0.5
                    text _("第12章の最後の選択に戻ります。") size 36 color "#342b2a" kerning 2
                add Solid("#6b4b455c") pos (114, 145) xysize (1252, 1)
                text _("恋人として想いを伝え合う結末へも、ここから読み進められます。") color "#423532" size 30 pos (114, 202)
                text _("セーブデータは上書きされません。") size 26 color "#665953" pos (114, 275)
                hbox:
                    pos (740, 425)
                    xanchor 0.5
                    spacing 44
                    textbutton _("初周の色彩で読む") style "album_option" action Start("ending_revisit_first")
                    textbutton _("全彩再読で読む") style "album_option" action Start("ending_revisit_full")
            else:
                text _("物語を一度読み終えると利用できます。") color "#423532" pos (114, 100)

init offset = 0
