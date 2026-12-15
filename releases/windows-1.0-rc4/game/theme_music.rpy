# Keep title music independent so story saves can never inherit a queued title.
init 30 python:
    config.has_music = True
    config.main_menu_music = "audio/spring_afterglow_original.wav"
    renpy.music.register_channel("spring_score", mixer="music", loop=True)
    config.main_menu_stop_channels.append("spring_score")

    def spring_theme_at_label(name, abnormal):
        if name in ("start", "reread_start", "opening_replay", "ending_revisit_begin") or name.startswith("node_"):
            renpy.music.stop(channel="music", fadeout=0.6)
            renpy.music.stop(channel="spring_score", fadeout=1.2)

    def spring_theme_at_say(event, interact=True, **kwargs):
        if event != "begin" or not interact:
            return
        source, original, part, count = adv_original_location(*renpy.get_filename_line())
        if not source.startswith("story_"):
            return
        ending = source.startswith("story_end_") and renpy.last_say().what == "―― 終 ――"
        if ending:
            renpy.music.stop(channel="spring_score", fadeout=1.2)
            renpy.music.play(config.main_menu_music, channel="music", loop=True, fadein=2.0)
            return
        renpy.music.stop(channel="music", fadeout=0)
        cue = spring_score_map.get((source, original))
        if not cue or renpy.is_skipping():
            renpy.music.stop(channel="spring_score", fadeout=0.12 if renpy.is_skipping() else 1.2)
            return
        track, volume = cue
        # Re-evaluate every page, including the second half of a split paragraph.
        # if_changed prevents a restart during regular advance and rollback.
        if renpy.music.get_playing("spring_score") != track:
            renpy.music.play(track, channel="spring_score", loop=True, fadein=0.72,
                             fadeout=0.45, if_changed=True, relative_volume=volume)

    config.label_callbacks.append(spring_theme_at_label)
    config.all_character_callbacks.append(spring_theme_at_say)

init 130 python:
    # Resolve on startup from actual Say nodes. Production and split-page
    # statements retain their original identities and old save compatibility.
    def spring_build_score_map():
        anchors = [
            ('story_ch01.rpy', '「おはよう」', '鞄の口で、イヤホンのコードが弁当の包みに引っか', 'paper', 0.82),
            ('story_ch01.rpy', '二本の電線のあいだだけ、空が青かった。', '代わりに、明日透花さんに会ったら伝えようと思っ', 'blue', 0.78),
            ('story_ch03.rpy', 'ずっと遠くの、水のひらくところが青かった。銀紙', 'せっかく見つけた色の話を、わたしはしなかった。', 'blue', 0.72),
            ('story_ch04.rpy', '五羽が一列で、少しずつわたしに背を向けるように', '「こっち」', 'candy', 0.94),
            ('story_ch04.rpy', '車窓の外に、もう刈られた麦畑があった。平らに走', '改札の上を、それが届くには足りるくらいの声で言', 'threads', 0.78),
            ('story_ch05.rpy', '透花の指に色があった。親指の根元の少し奥、熱の', '透花が小さく笑うのが、つないだ手の骨にも、かす', 'threads', 0.8),
            ('story_ch07.rpy', '気づいたらシャッターを押していた。ピンを手のひ', 'わたしの欲しかったのは、一枚だけ自分が人より先', 'blue', 0.85),
            ('story_ch08.rpy', '「すごく仲良かったんだね」', '「向こうはもう覚えてないと思う」', 'key', 0.87),
            ('story_ch10.rpy', '「昨日ごめん。わたし、『そうじゃないよ』って、', '「家の写真も、わたしが待ってって言った。待って', 'key', 0.84),
            ('story_ch10.rpy', 'わたしは、この子が好きだ。', '今日は透花が一歩下がってわたしを先に行かせた。', 'threads', 0.94),
            ('story_ch11.rpy', '花の形をしたにんじんが、橙色だった。', 'ひとりでこうしているわたしの上を、昼休みが好き', 'answer', 0.81),
            ('story_ch12.rpy', '差し出された一冊の糸は栗色だった。わたしは手に', 'ほどけた紐を鞄のポケットに押し込んで、透花は裏', 'candy', 0.79),
            ('story_end_r.rpy', 'ポケットの底で鍵の頭に指が当たった。うちに入る', 'わたしが声をかけた人の顔を見られないことを、透', 'key', 0.83),
            ('story_end_s.rpy', '「もう一回、嫌いって言われるのは嫌だった」', '言い終わる前に透花が腕を回した。鞄の持ち手を胸', 'threads', 0.89),
            ('story_end_a.rpy', '小さいとき、澄ちゃんがクレヨンで紙に描いた花は', '今日は、私の名前を呼んでまたねと言ってくれた。', 'paper', 0.98),
            ('story_end_b.rpy', '席に戻ると、彼女は一冊を外結びにして、余ってい', '私は外へ出るための靴に足を入れた。澄ちゃんは先', 'candy', 0.86),
            ('story_end_c.rpy', 'ハナちゃん。', '画面を伏せて食卓に下りた。明日、うんと濃く紅茶', 'blue', 0.77),
            ('story_end_d.rpy', '「私と付き合って。夏祭りのあと帰したくなかった', '透花の指が、わたしの左手を包んだ。わたしも握り', 'answer', 0.96),
            ('story_end_d.rpy', '「夕ご飯もいっしょがいい」', '土手のてっぺんは風がよく通った。理由があってま', 'threads', 0.88),
        ]
        sources = {row[0] for row in anchors}
        text_by_source = {f: [] for f in sources}
        for statement in renpy.game.script.all_stmts:
            if isinstance(statement, renpy.ast.Say):
                f = statement.filename.replace(chr(92), "/").rsplit("/", 1)[-1]
                if f in sources:
                    text_by_source[f].append((statement.linenumber, statement.what))
        mapping = {}
        for f, first, last, code, volume in anchors:
            start, stop = ({line for line, what in text_by_source[f] if what.startswith(prefix)}
                           for prefix in (first, last))
            if len(start) != 1 or len(stop) != 1 or min(start) > min(stop):
                renpy.log("Unresolved music cue in {} at {}".format(f, first))
                continue
            for line in range(min(start), min(stop) + 1):
                mapping[(f, line)] = ("audio/score_" + code + ".wav", volume)
        return mapping

    spring_score_map = spring_build_score_map()

