# Reading surfaces for the 1920x1080 desktop edition.
# Retain the existing say screen, nonconstant text-window height, artwork
# crops and the portrait path inspected by save and route regression tests.
init offset = 85

style story_adv_window:
    background Frame("ui/read/page.png", 44, 46, 47, 40)

style story_adv_text:
    color "#2e2827"

style choice_button:
    xsize 968
    padding (80, 22, 80, 25)
    background Frame("ui/read/choice.png", 64, 56, 24, 14)
    hover_background Frame("ui/read/choice_on.png", 64, 56, 24, 14)

style choice_button_text:
    size 36
    color "#342b2a"
    idle_color "#342b2a"
    hover_color "#fffcf5"
    textalign 0.5
    xalign 0.5

style choice_vbox:
    spacing 18

style read_rail is button:
    ysize 56
    padding (64, 0, 9, 0)
    background None
    hover_background Solid("#76454b16")
    selected_idle_background Solid("#76454b2e")
    selected_hover_background Solid("#76454b38")

style read_rail_text is text:
    font gui.interface_text_font
    size 25
    layout "nobreak"
    yalign 0.5
    color "#342b2a"
    hover_color "#69383e"
    selected_color "#5d2832"
    selected_bold True
    insensitive_color "#82756f"

init python:
    def read_rail_icon(name, width, active=False):
        mark = "ui/read/" + name + ".png"
        if active:
            return Composite((width, 56), (21, 12), mark,
                (12, 52), Solid("#76454b", xysize=(width - 24, 3)))
        return Composite((width, 56), (21, 12), mark)

screen quick_menu():
    zorder 100
    if quick_menu and not spring_ending():
        $ controls = (("back", _("戻る"), Rollback(), None), ("book", _("履歴"), ShowMenu("history"), None), ("skip", _("スキップ"), Skip(), Skip(fast=True, confirm=True)), ("auto", _("自動送り"), Preference("auto-forward", "toggle"), None), ("save", _("セーブ"), ShowMenu("save"), None), ("load", _("ロード"), ShowMenu("load"), None), ("qsave", _("クイックセーブ"), QuickSave(), None), ("qload", _("クイックロード"), QuickLoad(), None), ("prefs", _("設定"), ShowMenu("preferences"), None))
        fixed:
            xysize (1920, 70)
            yalign 1.0
            add Solid("#fcf8f0fa")
            add Solid("#8a706c84") ysize 1
            hbox:
                anchor (0.5, 0.5)
                pos (0.5, 0.5)
                for index, (glyph, caption, task, secondary) in enumerate(controls):
                    if index in (2, 4, 6, 8):
                        add Solid("#80625f61") xysize (1, 24) yalign 0.5
                    $ span = 92 + 25 * len(caption)
                    textbutton caption:
                        style "read_rail"
                        text_style "read_rail_text"
                        xsize span
                        foreground read_rail_icon(glyph, span)
                        selected_foreground read_rail_icon(glyph, span, True)
                        insensitive_foreground Transform(read_rail_icon(glyph, span), alpha=0.52)
                        action task
                        alternate secondary

screen history():
    tag menu
    predict False
    use game_menu(_("履歴"), scroll="viewport", yinitial=1.0, spacing=0):
        if not _history_list:
            text _("履歴はまだありません。") size 32 color "#534744"
        for entry in _history_list:
            vbox:
                xoffset 42
                xsize 1350
                null height 23
                hbox:
                    spacing 22
                    add "ui/read/point.png" yoffset 8
                    vbox:
                        spacing 8
                        if entry.who:
                            text entry.who size 25 color entry.who_args.get("color", "#76454b") substitute False
                        text renpy.filter_text_tags(entry.what, allow=gui.history_allow_tags):
                            substitute False
                            xsize 1270
                            font gui.text_font
                            size 31
                            color "#342b2a"
                            line_spacing 8
                null height 23
                add Solid("#79695c42") xysize (1342, 1)
        null height 20

init offset = 0
