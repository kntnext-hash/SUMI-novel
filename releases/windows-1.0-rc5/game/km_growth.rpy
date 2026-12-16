# Authored template. build_growth.py supplies the image/anchor contract.
default km_growth_location = None
default km_growth_epoch = 0.0
default km_growth_snap = True
default km_growth_loading = False

init 120 python:
    import time as km_growth_clock

    def km_growth_sync(snap=False):
        global km_growth_location, km_growth_epoch, km_growth_snap
        source, line, part, count = adv_original_location(*renpy.get_filename_line())
        key = (source, line, part)
        if key != km_growth_location:
            km_growth_location = key
            km_growth_epoch = km_growth_clock.monotonic()
            km_growth_snap = bool(snap or reread or renpy.is_skipping() or renpy.in_rollback())
        elif snap:
            km_growth_snap = True

    def km_growth_begin(event, interact=True, **kwargs):
        global km_growth_loading
        if event == "begin" and interact:
            km_growth_sync(km_growth_loading)
            km_growth_loading = False

    def km_growth_loaded():
        global km_growth_snap, km_growth_loading
        km_growth_snap = True
        km_growth_loading = True

    config.all_character_callbacks.append(km_growth_begin)
    config.after_load_callbacks.append(km_growth_loaded)

    def km_growth_phase(kind):
        spec = km_growth_contract[kind]
        key = km_growth_location
        if key is None:
            return "complete"
        if key[0] != spec["source"]:
            return "complete"
        here = (key[1], key[2])
        if here < tuple(spec["discover"]):
            return "before"
        if here < tuple(spec["spread"]):
            return "seed"
        if here == tuple(spec["spread"]):
            return "spread"
        return "complete"

    def km_growth_fraction(kind):
        phase = km_growth_phase(kind)
        if phase in ("before", "seed"):
            return 0.0
        if phase == "complete" or km_growth_snap or renpy.is_skipping() or renpy.in_rollback() or not preferences.transitions:
            return 1.0
        return min(1.0, max(0.0, (km_growth_clock.monotonic() - km_growth_epoch) / km_growth_contract[kind]["seconds"]))

    class KMGrowth(renpy.Displayable):
        def __init__(self, kind, before, seed, final, ramp, **kwargs):
            super(KMGrowth, self).__init__(**kwargs)
            self.kind = kind
            self.before = renpy.displayable(before)
            self.seed = renpy.displayable(seed)
            self.final = renpy.displayable(final)
            self.transition = renpy.display.transition.ImageDissolve(ramp, 1.0, ramplen=64, old_widget=self.seed, new_widget=self.final)

        def visit(self):
            return [self.before, self.seed, self.final, self.transition]

        def per_interact(self):
            renpy.redraw(self, 0)

        def render(self, width, height, st, at):
            phase = km_growth_phase(self.kind)
            fraction = km_growth_fraction(self.kind)
            if phase == "before":
                child, elapsed = self.before, st
            elif phase == "seed":
                child, elapsed = self.seed, st
            elif fraction >= 1.0:
                child, elapsed = self.final, st
            else:
                child, elapsed = self.transition, fraction
                renpy.redraw(self, 1.0 / 60.0)
            return renpy.render(child, width, height, elapsed, elapsed)
