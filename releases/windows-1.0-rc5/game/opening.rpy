# One source at every size. Preserve the supplied transparent margins.
define studio_art = "ui/kurokagi_games.png"

transform studio_fade:
    alpha 0.0
    ease 0.38 alpha 1.0
    pause 1.74
    ease 0.40 alpha 0.0

screen studio_intro():
    modal True
    add Solid("#faf9f6")
    add studio_art zoom 0.57 align (0.5, 0.5) at studio_fade
    key "dismiss" action Return(True)
    key "game_menu" action Return(True)
    timer 2.55 action Return(False)

label splashscreen:
    call screen studio_intro
    if not _return and renpy.loadable("movies/opening.webm"):
        $ renpy.movie_cutscene("movies/opening.webm")
    return

label opening_replay:
    if renpy.loadable("movies/opening.webm"):
        $ renpy.movie_cutscene("movies/opening.webm")
    $ renpy.end_replay()
    return
