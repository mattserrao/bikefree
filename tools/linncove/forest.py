"""The woods in October, chapter by chapter. The planter's names stay the packs' (sugar, elm, redoak …), which the Classic world draws in their fall colours; the engine grows
its own trees for them (js/engine/routes.js "linncove", trees)."""
TULIP, SUGAR, RED, OAK, DARK = ('elm0', 'elm1'), ('sugar0', 'sugar1'), ('scarlet0', 'scarlet1'), ('redoak0', 'redoak1'), ('ahemlock0', 'ahemlock1')


def loose(a, b, lo, hi, every, sp, gap=.1, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def apply(S, api):
    pass
