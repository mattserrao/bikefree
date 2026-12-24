"""[letras treatment, 23 Dec 2026] Alto de Letras's own parts: each file has apply(S, api) and is called by dress(), after the scene's metres have become metres ridden (tools/colombia_scenes.py, main).
Order of work after a change of the raw land: tools/build_terrain_grid.py letras → ground.py → cover.py → tools/settle.py letras → tools/colombia_scenes.py letras. Models: kit.py."""

import copy

# level ground cut or filled beside the road: (metre, side, half its length, how deep, how far above the road)
SHELVES = [
    (6085, 'right', 8, 10, 0), (16235, 'right', 8, 10, 0), (27640, 'right', 8, 10, 0), (34060, 'right', 8, 10, 0),
    (1150, 'right', 24, 34, .5), (2260, 'right', 16, 18, 0), (3090, 'right', 26, 30, 0), (4420, 'right', 16, 16, 0), (5520, 'right', 24, 32, .3), (7500, 'right', 22, 34, -.3), (9340, 'left', 28, 32, .6),
    (10600, 'right', 78, 26, .3), (10600, 'left', 78, 24, .4), (11760, 'right', 15, 14, .1), (12830, 'left', 24, 28, .3), (13990, 'left', 20, 24, .3), (14335, 'right', 26, 26, .1), (15080, 'left', 20, 26, .4), (15900, 'left', 24, 24, .2),
    (17030, 'left', 26, 30, .8), (18100, 'right', 28, 34, 0), (20075, 'right', 24, 28, 0), (21050, 'left', 26, 28, 0), (23290, 'right', 16, 22, .5), (25550, 'right', 26, 24, .3), (26080, 'right', 18, 12, 0),
    (28150, 'right', 10, 14, 1.2), (31265, 'left', 18, 15, .1), (33070, 'right', 24, 34, .5), (35440, 'right', 40, 44, -.35), (36040, 'left', 18, 14, .1), (37330, 'left', 24, 28, 0), (38260, 'right', 20, 26, .4)]
FALLS = [(8240, 'left'), (22350, 'left'), (24720, 'right'), (26620, 'right'), (29330, 'right')]      # white water down the bank
BROOK = 8540      # the bridge over the Santa Helena
CUTS = [(24600, 24880), (26470, 26780), (30390, 30740)] + [(m - 26, m + 26) for m, _ in FALLS]      # where the rock stands bare beside the road


def dress(S, api):
    S = copy.deepcopy(S)      # (its lists and tables are shared with the other routes of the country, and those built on them)
    from . import light, forest, moor, events, life
    for part in (light, forest, moor, events, life): part.apply(S, api)
    return S
