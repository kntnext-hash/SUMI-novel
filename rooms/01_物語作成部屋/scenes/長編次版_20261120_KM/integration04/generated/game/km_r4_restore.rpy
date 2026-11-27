# The r4 Windows ZIP shipped game .rpy without game .rpyc. On a clean install
# anonymous statement names include a new compile timestamp. Translate only
# signed, already-deserialized saves, immediately before Ren'Py searches the
# rollback log; by after_load the original checkpoint may already be gone.
init 80 python hide:
    import hashlib
    import json
    import os
    from collections import defaultdict
    from renpy.rollback import RollbackLog

    by_text = defaultdict(list)
    with renpy.file("km_r4_pages.json") as stream:
        table = json.load(stream)
        source_hashes = table.pop("@sources")
        rewrites = {tuple(row) for row in table.pop("@revised")}
        menus = {(f, key): line for f, key, line in table.pop("@menus")}
        for source, rows in table.items():
            for digest, node, number, target in rows:
                by_text[source, digest].append((node, number, target))
                if node == "C01S01" and number == 1:
                    first_page = (node, number, target)

    by_location = {}
    for name, stmt in renpy.game.script.namemap.items():
        if isinstance(stmt, (renpy.ast.Say, renpy.ast.Call, renpy.ast.Menu)):
            by_location[os.path.basename(stmt.filename), stmt.linenumber] = name

    native_unfreeze = getattr(RollbackLog.unfreeze, "_km_native_unfreeze", RollbackLog.unfreeze)
    source_check = []

    def matching_sources():
        if not source_check:
            for path, expected in source_hashes.items():
                with renpy.file(path) as stream:
                    content = stream.read().replace(b"\r\n", b"\n")
                if hashlib.sha256(content).hexdigest() != expected:
                    source_check.append(False)
                    break
            else:
                source_check.append(True)
        return source_check[0]

    def explain_rewrite():
        if renpy.session.pop("km_r4_rewritten", False):
            renpy.notify("新版で書き直された同じ段落から再開しました。")
    config.after_load_callbacks.append(explain_rewrite)

    def repair(log, roots, label=None):
        if not log.log:
            return native_unfreeze(log, roots, label)
        records = log.log
        last = records[-1].context.current
        if not isinstance(last, tuple) or renpy.game.script.has_label(last):
            return native_unfreeze(log, roots, label)
        source = os.path.basename(last[0]) if isinstance(last[0],str) else ""
        if not (source.startswith("story_") or source == "adv_passages.rpy"):
            return native_unfreeze(log, roots, label)

        if not matching_sources():
            renpy.notify("旧版セーブの対応表と本文が一致しません。完全な配布版で読み込んでください。")
            return
        # Undo only the saved text variable in a local cursor. Each rb.stores
        # entry holds its value before that interaction; roots holds the last.
        after = roots.get("store._last_say_what")
        locations = []
        last_key = None
        first_scene = any(rb.context.current == "start" for rb in records)
        for index in range(len(records)-1, -1, -1):
            rb = records[index]
            before = rb.stores.get("store", {})
            old = rb.context.current
            options = []
            if isinstance(old,tuple) and isinstance(old[0],str):
                filename = os.path.basename(old[0])
                if "_last_say_what" in before or index == len(records)-1:
                    if isinstance(after, str):
                        fingerprint = hashlib.sha256(after.encode("utf-8")).hexdigest()
                        options = by_text.get((filename,fingerprint), [])
                        if index == len(records)-1:
                            last_key = (filename, fingerprint)
                        save_menu = "_game_menu_screen" in before and "_menu" in before and "_window" in before
                        if ("_window_next" in before or save_menu) and "_last_say_what" not in before:
                            # Menus retain the last spoken text. A real r4
                            # choice save has a new anonymous id immediately
                            # after that hard say checkpoint in the same file.
                            options = []
                            prev = records[index-1] if index else None
                            prior = prev.context.current if prev else None
                            line = menus.get((filename, fingerprint))
                            if line and prev and prev.hard_checkpoint and isinstance(prior,tuple) and len(old)==len(prior)==3 and old[:2]==prior[:2] and old[2]==prior[2]+1:
                                options = [("menu", 0, (filename, line))]
                    elif first_scene and filename=="story_ch01.rpy" and "_last_say_what" in before and before["_last_say_what"] is None:
                        # Saving while the very first say is opening can leave
                        # the root text unset; the start checkpoint is explicit.
                        options = [first_page]
            locations.append((rb, options))
            if "_last_say_what" in before:
                after = before["_last_say_what"]
        locations.reverse()

        def pick(index, options):
            if len(options) == 1:
                return options[0]
            if options:
                # An adjacent, unique passage in the same authored node
                # disambiguates repeated replies without crossing a branch.
                for direction in (-1,1):
                    j = index + direction
                    if 0 <= j < len(locations):
                        other = locations[j][1]
                        if len(other)==1:
                            matches = [r for r in options if r[0]==other[0][0] and r[1]==other[0][1]-direction]
                            if len(matches)==1:
                                return matches[0]
            return None

        updates=[]
        for i,(rb, options) in enumerate(locations):
            chosen=pick(i,options)
            target=by_location.get(tuple(chosen[2])) if chosen and chosen[2] else None
            if target is not None:
                updates.append((rb.context,target))
                if i == len(locations)-1 and last_key and (*last_key, chosen[0], chosen[1]) in rewrites:
                    renpy.session["km_r4_rewritten"] = True
            elif i==len(locations)-1:
                if chosen and chosen[2] is None:
                    renpy.notify("この段落は新版で削除されています。別のセーブを選んでください。")
                else:
                    renpy.notify("この旧版セーブの本文位置を特定できません。別のセーブを選んでください。")
                renpy.log("KM: unresolved r4 checkpoint; original slot unchanged.")
                return
        for context,target in updates:
            context.current=target
        return native_unfreeze(log, roots, label)

    repair._km_native_unfreeze = native_unfreeze
    RollbackLog.unfreeze = repair
