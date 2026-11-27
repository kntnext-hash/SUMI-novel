init 990 python:
    import json as kq_json,os as kq_os
    def menu_probe():
        choice=renpy.get_screen("choice")
        node=renpy.game.script.lookup(renpy.game.context().current)
        with open(kq_os.path.join(config.basedir,"visible-menu.json"),"w",encoding="utf8") as f:
            kq_json.dump(dict(node=str(node),screens=renpy.get_showing_tags(layer="screens") and list(renpy.get_showing_tags(layer="screens")),buttons=[i.caption for i in choice.scope.get("items",())] if choice else [],history=_last_say_what),f,ensure_ascii=False)
    def menu_dest():
        f,n=renpy.get_filename_line()
        return f.endswith("story_end_a.rpy")
testcase km_click_cold:
    advance until screen "main_menu" timeout 120
    assert eval (renpy.can_load("r4-first_final_choice"))
    run FileLoad("r4-first_final_choice", confirm=False, slot=True)
    pause until screen "choice" timeout 30
    pause 1
    $ menu_probe()
    $ renpy.screenshot(kq_os.path.join(config.basedir,"raised-choice.png"))
    click pos (0.50, 0.20)
    pause until eval (menu_dest()) timeout 20
    $ renpy.screenshot(kq_os.path.join(config.basedir,"raised-end-a.png"))

    run MainMenu(confirm=False)
    pause until screen "main_menu" timeout 30
    run FileLoad("r4-first_final_choice", confirm=False, slot=True)
    pause until screen "choice" timeout 30
    pause 0.5
    click pos (0.50, 0.30)
    pause until eval (renpy.get_filename_line()[0].endswith("story_end_r.rpy")) timeout 20
    $ renpy.screenshot(kq_os.path.join(config.basedir,"raised-end-r.png"))
