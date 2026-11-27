init 90 python:
    import types,sys
    ctl=sys.modules.setdefault("_extra_legacy_controls",types.ModuleType("_extra_legacy_controls"))
    ctl.where=None
    def ctl_say(event,**kwargs):
        if event=="begin":
            ctl.where=renpy.get_filename_line()
    config.all_character_callbacks.append(ctl_say)
testcase legacy_slots:
    advance until screen "main_menu" timeout 120
    run Start("node_C12S06")
    advance until screen "choice" timeout 90
    run FileSave("branch", page="legacy", confirm=False)
    pause until eval (renpy.can_load("legacy-branch")) timeout 8
    run MainMenu(confirm=False)
    pause until screen "main_menu" timeout 30
    run Start("node_C07S01")
    advance until eval (ctl.where and ctl.where[0].endswith("story_ch07.rpy") and ctl.where[1]==21) timeout 60
    run FileSave("removed", page="legacy", confirm=False)
    pause until eval (renpy.can_load("legacy-removed")) timeout 8
