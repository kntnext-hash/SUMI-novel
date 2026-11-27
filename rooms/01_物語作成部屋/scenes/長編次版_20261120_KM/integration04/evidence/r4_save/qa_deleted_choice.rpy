init 99 python:
    import os as r4os, zipfile as r4zip, json as r4json
    def r4_test_restore(slot):
        with r4zip.ZipFile(r4os.path.join(config.basedir, slot)) as archive:
            roots, log=renpy.loadsave.loads(archive.read("log"))
        log.unfreeze(roots, label="_after_load")
    def r4_write_report(name):
        with open(r4os.path.join(config.basedir,name+".json"),"w",encoding="utf8") as out:
            r4json.dump(dict(choice=renpy.get_screen("choice") is not None,menu=renpy.get_screen("main_menu") is not None),out)
testcase r4_deleted_and_choice:
    advance until screen "main_menu" timeout 90
    run Function(r4_test_restore,"legacy-removed-LT1.save")
    pause 0.5
    assert screen "main_menu"
    assert screen "notify"
    $ r4_write_report("removed")
    run Function(r4_test_restore,"legacy-branch-LT1.save")
    pause until screen "choice" timeout 30
    assert screen "choice"
    $ r4_write_report("branch")
    run MainMenu(confirm=False)
    pause until screen "main_menu" timeout 30
    run Function(r4_test_restore,"formal-choice.save")
    pause until screen "choice" timeout 30
    assert screen "choice"
    $ r4_write_report("formal_menu")
