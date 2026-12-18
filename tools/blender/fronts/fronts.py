"""The front row: the regions' own houses for the map's buildings nearest the road (models/fronts/<set>.json), and their list for the game
(js/world/toolbox/city/front-models.js: sizes, floors, colours). [route polish 4, 17 Dec 2026] The owner: "New Blender models by region".

    python3 tools/blender/fronts/fronts.py [set …]        (a Python with the Blender module: pip install bpy)
    python3 tools/blender/fronts/fronts.py --sheet         a picture of each set (out/fronts/<set>.png; Cycles, slow)

The game (js/world/toolbox/roadside/front-row.js) puts one where a footprint near the road fits it, stretched by at most a fifth.
cls: house (1–3 floors, in the country and villages), town (a street's house, 3–9 floors), shop, tower (10 floors and up; its height is stretched to the
map's). corner: the side ('R' right, 'L' left) whose corner is cut, for a street's end. row: it can stand wall to wall with its neighbours.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontlib import *

SETS, META = {}, {}
def model(st, name, W, D, floors, cls='house', tints=(), row=False, w=1.):
    def deco(fn): SETS.setdefault(st, {})[name] = fn; META[name] = dict(set=st, size=[W, D], floors=floors, cls=cls, tints=list(tints), row=row, w=w); return fn
    return deco
def st(**k): return {**DEF, **k}
WH = '#f3eee2'

# ================================================================ Australia: brick and iron, deep verandas, iron lace
AU = st(wall='#b06a4c', cell='brick', fx=1, frame='#f5f1e6', sur=None, sill='#e8e0cf', lintel='#e8e0cf', bars=(1, 2), door='#2f5f48', base='#8d8478', curtain=.7, rail='lace', railc='#f5f1e6')
BRICK = ['#ffffff', '#e9c9b8', '#d8b2a0', '#f5dcc8']
IRON = '#8c9795'


@model('au', 'fr_au_cottage', 11, 11, 1, tints=BRICK)
def _(m):
    S = st(**{**AU, 'fh': 3.4}); H, F = body(m, 10, 9, S, ['WdW'], ['w.w'], ['wdw'], y=-1); hip(m, 10, 9, H, .62, .35, '#7d8a88', 0, 4, y=-1)
    veranda(m, -5.2, 5.2, 3.5, 2.0, 2.75, .45, 5, IRON, WH, lace=WH, rail=('lace', WH)); [chimney(m, x, -2, H, H + 3.3, '#a5654a') for x in (-3.4, 3.2)]
    S2 = st(**{**AU, 'wall': '#f0e6cf', 'cell': 'plaster', 'fx': 0}); m.l < 2 and m.quad([(-1.5, 3.52, H + .2), (1.5, 3.52, H + .2), (0, 3.52, H + 1.55)], (0, 1, 0), S2['wall'], 'plaster'); pots(m, (-4.4, 4.4), 4.9, .3); tank(m, 5.9, -4, 0, '#8d9794', .8, 1.9)


@model('au', 'fr_au_federation', 15, 13, 1, tints=BRICK, w=1.3)
def _(m):
    S = st(**{**AU, 'fh': 3.5, 'win': (1.2, 1.8, .7)}); H, F = body(m, 14, 10, S, ['..dW'], ['ww.'], ['wdWw'], y=-1.5)
    wing = st(**{**S, 'wall': '#b06a4c'}); hw, _f = body(m, 5, 4, wing, ['W'], ['.'], ['.'], x=-4, y=4.2); gable(m, 4, 5, H, 1.0, st(**{**S, 'wall': '#efe2c6', 'cell': 'plaster', 'fx': 0}), .45, 'y', '#a8503a', 'pantile', 0, x=-4, y=4.0)
    hip(m, 14, 10, H, .75, .5, '#a8503a', y=-1.5); m.l == 0 and [m.box(-4 + k * .55 - .05, -4 + k * .55 + .05, 6.18, 6.28, H, H + 2.4 - abs(k) * .55, '#6b4a33') for k in range(-3, 4)]
    veranda(m, -1.4, 7.2, 3.5, 2.2, 2.8, .5, 5, '#a8503a', WH, lace=WH, rail=('wood', WH), fx=0, cell='pantile'); [chimney(m, x, -2.5, H + 1, H + 4.6, '#a5654a', .7) for x in (-2, 4)]; pots(m, (6.6,), 5.2, .3)


@model('au', 'fr_au_queenslander', 13, 12, 2, tints=['#ffffff', '#dfe8e4', '#f2e3bd', '#cfdfe6', '#e6d2c6'])
def _(m):
    S = st(**{**AU, 'wall': '#eeeadd', 'cell': 'none', 'fx': 2, 'base': None, 'lintel': None, 'sur': '#fbf8ee', 'fh': 3.2, 'ground': 2.4, 'door': '#7a3b2c'}); H, F = body(m, 12, 9.5, S, ['g.v', 'wdW'], ['.v', 'www'], ['..', 'www'], y=-1); hip(m, 12, 9.5, H, .7, .5, '#9aa3a0', 0, 4, y=-1)
    veranda(m, -6, 6, 3.75, 2.1, H - .55, .4, 6, '#9aa3a0', WH, '#7d6a50', lace=WH, rail=('wood', WH), fz=2.42)
    if m.l < 2: [m.box(-.8, .8, 5.85 + i * .3, 6.15 + i * .3, 2.2 - i * .24, 2.32 - i * .24, '#8f7a5c') for i in range(9)]; [m.bar((x, 5.9, 3.3), (x, 8.4, 1.0), .035, WH, 4) for x in (-.8, .8)]


@model('au', 'fr_au_terrace', 12, 12, 2, 'town', ['#ffffff', '#f0dcc0', '#d9e2e0', '#e6c9b6', '#d6d2c8'], True)
def _(m):
    S = st(**{**AU, 'wall': '#e9e0cc', 'cell': 'plaster', 'fh': 3.5, 'sur': '#fbf7ec', 'lintel': None, 'tall': (1.15, 2.5, .05), 'win': (1.1, 1.9, .65)}); H, F = body(m, 12, 10, S, ['dwdw', 'tttt'], '', ['wwww', 'wwww'], y=-1, party=True)
    m.box(-6, 6, 3.7, 4.05, H, H + 1.2, S['wall'], 'plaster', 1); m.box(-6.1, 6.1, 3.6, 4.25, H + 1.1, H + 1.3, WH); shed(m, 11.9, 9.8, H - .3, .9, S, 0, IRON, 0, 4, y=-1.1)
    for x in (-6, 0, 6): m.box(x - .16, x + .16, 3.6, 6.2, -.8, H + 1.7, S['wall'], 'plaster', 1); m.l < 2 and m.ball((x, 4.6, H + 1.9), .24, WH)
    if m.l == 0: [m.ball((x, 3.95, H + 1.6), .22, WH) for x in (-4.5, -3, -1.5, 1.5, 3, 4.5)]; [m.quad([(x - .9, 4.26, H + 1.28), (x + .9, 4.26, H + 1.28), (x, 4.26, H + 1.95)], (0, 1, 0), WH) for x in (-3, 3)]
    for a, b in ((-5.84, -.16), (.16, 5.84)):
        veranda(m, a, b, 4, 1.9, H - .35, .4, 3, '#7d8a88', WH, '#8f7a5c', WH, ('lace', WH), fz=3.5); m.l < 2 and m.box(a, b, 4, 5.9, 3.3, 3.5, WH); m.l == 0 and [m.quad([(a + k * .24, 5.84, 3.3), (a + k * .24 + .22, 5.84, 3.3), (a + k * .24 + .11, 5.84, 3.02)], s, WH) for k in range(23) for s in ((0, 1, 0), (0, -1, 0))]
        m.l < 2 and [m.bar((x, 5.82, 0), (x, 5.82, 3.3), .06, WH, 6) for x in (a + .1, (a + b) / 2, b - .1)]; railing(Face(m, (a, 5.9, 0), (1, 0, 0), (0, 1, 0), 0), dict(rail='iron', railc='#2b2c2e'), 1.2, b - a, 0, 0, False)
    [chimney(m, x, -1, H, H + 2.6, '#b06a4c', .7) for x in (-5.6, 5.6)]


@model('au', 'fr_au_shop', 10, 13, 2, 'shop', ['#ffffff', '#f0dcc0', '#d9e2e0', '#e6c9b6', '#f3e6a8'], True, 1.3)
def _(m):
    S = st(**{**AU, 'wall': '#e6d6b8', 'cell': 'plaster', 'fh': 3.4, 'ground': 3.6, 'sur': '#fbf7ec', 'lintel': None, 'win': (1.1, 1.7, .75)}); H, F = body(m, 10, 13, S, ['s', 'wWw'], '', ['dw', 'ww'], party=True); shed(m, 9.9, 12.8, H - .2, .8, S, 0, IRON, 0, 4)
    m.box(-5, 5, 6.1, 6.5, H, H + 1.1, S['wall'], 'plaster', 1); m.box(-2.2, 2.2, 6.1, 6.5, H + 1.1, H + 1.9, S['wall'], 'plaster', 1); m.box(-5.1, 5.1, 6.0, 6.75, H + .95, H + 1.12, WH); m.box(-2.3, 2.3, 6.0, 6.7, H + 1.85, H + 2.0, WH); m.l < 2 and m.box(-5.05, 5.05, 6.5, 6.7, 3.5, 3.75, WH)
    slab(m, (-5, 9.2, 3.1), (5, 9.2, 3.1), (5, 6.5, 3.35), (-5, 6.5, 3.35), (0, .1, 1), '#7d8a88', 0, 4, .1); m.l < 2 and m.box(-5, 5, 9.1, 9.22, 2.85, 3.2, '#2f5f48'); m.l == 0 and [m.quad([(x - .13, 9.24, 2.93), (x + .13, 9.24, 2.93), (x + .13, 9.24, 3.12), (x - .13, 9.24, 3.12)], (0, 1, 0), '#f2ead6') for x in (-1.5, -1.1, -.7, .1, .5, .9, 1.3)]; m.l < 2 and [m.bar((x, 6.5, H - .6), (x, 9.0, 3.3), .03, '#2b2c2e', 4) for x in (-4.4, 0, 4.4)]


@model('au', 'fr_au_sandstone', 16, 14, 4, 'town', ['#ffffff', '#f2dfc2', '#e2d6c6'], True, 1.3)
def _(m):
    S = st(wall='#d8b583', cell='sandstone', fx=1, fh=3.7, ground=4.3, win=(1.25, 2.1, .75), tall=(1.3, 2.5, .2), bars=(1, 2), frame='#efe8d6', sur='#e6cfa6', surW=.18, sill='#e6cfa6', string='#e6cfa6', cornice='#e6cfa6', door='#2c4a3c', shop='#2c4a3c', base='#b8946a', baseH=.5, curtain=.6)
    H, F = body(m, 16, 14, S, ['sDs', 'AAAAA', 'wwwww', 'wwwww'], ['....', 'w.w.', 'w.w.', 'w.w.'], ['wdww', 'wwww', 'wwww', 'wwww'], party=True); flat(m, 16, 14, H, S, 1.0, cap='#e6cfa6')
    if m.l < 2:
        m.quad([(-2.6, 7.05, H + 1), (2.6, 7.05, H + 1), (0, 7.05, H + 2.3)], (0, 1, 0), S['wall'], 'sandstone', 1); m.quad([(-2.6, 6.8, H + 1), (2.6, 6.8, H + 1), (0, 6.8, H + 2.3)], (0, -1, 0), S['wall']); [m.box(x - .3, x + .3, 6.95, 7.12, 4.3, H - .3, '#e6cfa6', 'sandstone' if m.l == 0 else 0) for x in (-7.7, -4.75, -1.6, 1.6, 4.75, 7.7)]; [m.ball((x, 6.9, H + 1.45), .32, '#e6cfa6', 7, 1.3) for x in (-7.6, 7.6)]


@model('au', 'fr_au_deco', 19, 14, 4, 'town', ['#ffffff', '#f4ddd0', '#dfe6dc', '#f0e6bf'], False)
def _(m):
    S = st(wall='#ece2cc', cell='plaster', fx=1, fh=3.2, win=(1.5, 1.5, .85), wide=(2.6, 1.5, .85), bars=(2, 3), frame='#4d7a80', sur=None, sill='#4d7a80', rail='solid', railc='#e4d8be', door='#4d7a80', base='#a5654a', baseH=.9, curtain=.7); H, F = body(m, 19, 14, S, ['WwDwW', 'bWwWb', 'bWwWb', 'bWwWb'], ['w.w', 'www', 'www', 'www'], ['wwdww', 'wwwww', 'wwwww', 'wwwww']); flat(m, 19, 14, H, S, .9)
    m.box(-1.3, 1.3, 6.9, 7.35, 2.9, H + 2.4, '#e4d8be', 'plaster', 1); m.l < 2 and [m.box(x - .12, x + .12, 7.35, 7.5, 2.9, H + 2.9, '#4d7a80') for x in (-.6, 0, .6)]; m.l < 2 and m.box(-2, 2, 7, 8.4, 2.6, 2.8, '#e4d8be'); tank(m, 5, -3, H, '#8d9794')


@model('au', 'fr_au_pub', 18, 14, 2, 'shop', ['#ffffff', '#f0dcc0', '#d9e2e0'])
def _(m):
    S = st(**{**AU, 'fh': 3.6, 'tall': (1.15, 2.5, .05), 'lintel': '#e8e0cf', 'win': (1.2, 1.9, .6)}); H, F = body(m, 18, 12, S, ['wwDwdw', 'tttttt'], ['www', 'www'], ['wwdww', 'wwwww'], y=-1); hip(m, 18, 12, H, .6, .5, '#8a3f30', 0, 4, y=-1); [chimney(m, x, -2, H + 1, H + 4.2, '#a5654a', .8) for x in (-5, 5)]
    veranda(m, -9, 9, 5, 2.4, H - .4, .45, 8, '#8a3f30', WH, '#8f7a5c', WH, ('lace', WH), fz=3.6); m.l < 2 and m.box(-9, 9, 5, 7.4, 3.35, 3.6, WH); m.l < 2 and [m.bar((-8.9 + 17.8 * i / 7, 7.3, 0), (-8.9 + 17.8 * i / 7, 7.3, 3.4), .08, WH, 6) for i in range(8)]; m.l < 2 and (m.box(-2.6, 2.6, 7.4, 7.5, 3.75, 4.45, '#2c4a3c'), [m.box(x - .14, x + .14, 7.5, 7.52, 3.92, 4.28, '#f2d98a') for x in (-1.6, -1.1, -.6, .1, .6, 1.1, 1.6)])


@model('au', 'fr_au_office', 20, 16, 7, 'town', ['#ffffff', '#e6ddd0', '#d6dadb', '#e8cdb4'], True, 1.2)
def _(m):
    S = st(wall='#cfc4b0', cell='sandstone', fx=1, fh=3.5, ground=4.4, win=(2.3, 2.3, .75), bars=(2, 1), frame='#3a4348', sur=None, sill='#b9ae9a', door='#3a4348', shop='#2b3236', base=None, curtain=.35, string=None, cornice='#b9ae9a', rev=.35); H, F = body(m, 20, 16, S, ['sDs', *['wwwwww'] * 6], ['.ww', *['www'] * 6], ['wdww', *['wwww'] * 6], party=True); flat(m, 20, 16, H, S, 1.1); m.box(-5, 4, -5, 3, H, H + 3, '#8d9294'); m.l < 2 and m.box(-10, 10, 8, 10.2, 4.05, 4.3, '#3a4348'); m.l < 2 and [m.box(x - .22, x + .22, 8, 8.35, 4.4, H - .4, '#b9ae9a') for x in (-9.75, -6.4, -3.2, 0, 3.2, 6.4, 9.75)]


# ================================================================ New Zealand: weatherboard, iron roofs, schist
NZW = ['#ffffff', '#dfe8e4', '#e8ddc6', '#cfd8dc', '#d9e0cc', '#c98f7c']
NZ = st(wall='#efeade', cell='none', fx=2, frame='#fbf8ee', sur='#fbf8ee', sill='#fbf8ee', door='#8a3f30', bars=(1, 2), curtain=.7, base='#8d8478', baseH=.35)


@model('nz', 'fr_nz_villa', 12, 12, 1, tints=NZW, w=1.3)
def _(m):
    S = st(**{**NZ, 'fh': 3.5, 'win': (1.1, 1.9, .65)}); H, F = body(m, 11.5, 9, S, ['..dw'], ['w.w'], ['wdw'], y=-1.5); body(m, 4.6, 3.6, S, ['ww'], ['.'], x=-3.45, y=4.2); hip(m, 11.5, 9, H, .75, .35, '#a0433a', 0, 4, y=-1.5); gable(m, 3.6, 4.6, H, .95, S, .4, 'y', '#a0433a', 0, 4, x=-3.45, y=4.1)
    veranda(m, -1.1, 5.9, 3, 2.1, 2.8, .45, 4, '#a0433a', WH, lace=WH, rail=('wood', WH)); m.l == 0 and [m.quad([(-3.45 + s * .2, 6.42, H + 2.15), (-3.45 + s * 2.6, 6.42, H - .25), (-3.45 + s * 2.6, 6.42, H - .6), (-3.45 + s * .2, 6.42, H + 1.8)], (0, 1, 0), WH) for s in (-1, 1)]; chimney(m, 2.5, -2, H + 1, H + 3.7)


@model('nz', 'fr_nz_bach', 11, 8, 1, tints=NZW)
def _(m):
    S = st(**{**NZ, 'fh': 2.7, 'wide': (2.8, 1.7, .5), 'bars': (1, 1), 'sur': '#3c4448', 'frame': '#3c4448', 'door': '#d9893a'}); H, F = body(m, 11, 7, S, ['WdW'], ['w'], ['wvw'], y=-.5); shed(m, 11, 7, H, 1.1, S, .6, '#5d6a6c', 0, 4, y=-.5); veranda(m, -5.5, 5.5, 3, 1.6, 3.3, .15, 4, '#5d6a6c', '#6b5138', '#9c7d55', fz=.35, pw=.16); m.bar((3.6, -1, H), (3.6, -1, H + 2.4), .12, '#3c4448', 6)


@model('nz', 'fr_nz_schist', 16, 11, 2, tints=['#ffffff', '#f0e8dc', '#e4e0da'])
def _(m):
    S = st(wall='#a29a88', cell='stone', fx=1, fh=2.9, win=(1.4, 1.5, .8), wide=(2.6, 1.9, .4), frame='#3c4448', sur='#5d4a38', sill='#5d4a38', bars=(2, 1), door='#5d4a38', barn='#6b5138', curtain=.3); H, F = body(m, 11, 9, S, ['Wd', 'wW'], ['.w', 'ww'], ['wd', 'ww'], x=-2.5); gable(m, 11, 9, H, .75, S, .6, 'x', '#4c5558', 0, 4, x=-2.5)
    S2 = st(**{**S, 'wall': '#8a6b4a', 'cell': 'none', 'fx': 3, 'fh': 2.8}); h, _f = body(m, 5, 8, S2, ['g'], ['w'], ['w'], x=5.5, y=-.5); gable(m, 8, 5, h, .75, S2, .5, 'y', '#4c5558', 0, 4, x=5.5, y=-.5); chimney(m, -7.6, 0, 0, H + 4.5, '#a29a88', 1.3, 'stone', False)


@model('nz', 'fr_nz_lodge', 21, 13, 2, tints=['#ffffff', '#e8ddc6', '#d6dcd8'])
def _(m):
    S = st(**{**NZ, 'wall': '#c9b693', 'fx': 3, 'fh': 3.0, 'frame': '#3c4448', 'sur': '#3c4448', 'wide': (2.6, 1.7, .6), 'rail': 'wood', 'railc': '#5d4a38', 'bars': (1, 1), 'base': '#a29a88', 'baseH': .9}); H, F = body(m, 21, 11, S, ['WwDwW', 'B'], ['w.w', 'w.w'], ['wwdww', 'wwwww'], y=-.6); gable(m, 21, 11, H, .7, S, .8, 'x', '#4c5558', 0, 4, y=-.6); gable(m, 11, 6, H, .95, S, .6, 'y', '#4c5558', 0, 4, y=.2, rows='w'); chimney(m, 7, -1, H + 1.5, H + 5, '#a29a88', 1.1, 'stone', False)


# ================================================================ South Africa: Cape Dutch gables, stoeps, white walls
ZAT = ['#ffffff', '#fdf3df', '#f2e6d2', '#e9d9c2', '#e8e6dc']
ZA = st(wall='#f6f3ea', cell='plaster', fx=1, frame='#f6f3ea', sur=None, shut='#2f5f48', door='#2f5f48', bars=(2, 3), sill='#e8e2d2', base=None)


def dutch(m, x, y, H, w, h, S, n=(0, 1, 0), t=.45):
    """A curly Cape gable over the front wall."""
    p = [(-.5, 0), (-.5, .12), (-.43, .2), (-.36, .26), (-.36, .42), (-.31, .52), (-.22, .58), (-.2, .74), (-.13, .86), (0, .93)]; P = p + [(-a, b) for a, b in p[-2::-1]]; q = [(x + a * w, b * h + H) for a, b in P]; k = len(q)
    for i in range(len(p) - 1): (a, b), (c, d) = q[i], q[i + 1]; (e, f), (g, j) = q[k - 1 - i], q[k - 2 - i]; [m.quad([(a, yy, b), (e, yy, f), (g, yy, j), (c, yy, d)], (0, s, 0), S['wall'], S['cell'], S['fx']) for yy, s in ((y, 1), (y - t, -1))] if abs(d - b) > 1e-4 else None
    for (a, b), (c, d) in zip(q, q[1:]): m.quad([(a, y + .06, b), (c, y + .06, d), (c, y - t - .06, d), (a, y - t - .06, b)], (a - x + (c - x), 0, 1.2), WH); m.l == 0 and m.quad([(a, y + .06, b), (c, y + .06, d), (c, y + .06, d - .16), (a, y + .06, b - .16)], (0, 1, 0), WH)


@model('za', 'fr_za_capedutch', 19, 10, 1, tints=ZAT, w=1.2)
def _(m):
    S = st(**{**ZA, 'fh': 3.3, 'win': (1.2, 1.9, .6)}); H, F = body(m, 19, 8, S, ['wwwDwww'], ['ww'], ['wwdww'], y=-1); gable(m, 19, 8, H, 1.0, S, .35, 'x', '#7d6c50', 0, 5, y=-1, ridge=False); dutch(m, 0, 3.12, H, 5.2, 4.6, S); [dutch(m, 0, 0, 0, 0.01, .01, S)]
    Fg = Face(m, (0, 3.12, 0), (1, 0, 0), (0, 1, 0), 0); m.l < 2 and (Fg.q(-.5, .5, H + .7, H + 1.9, .02, GLASS, 0, 40, 255), Fg.bx(-.62, .62, H + .6, H + .7, 0, .07, WH), Fg.bx(-.03, .03, H + .7, H + 1.9, 0, .05, WH)); m.box(-9.5, 9.5, 3, 4.7, -.9, .3, '#b8a890', 0, 0, 'bu'); steps(m, 0, 4.7, 2, 2.4)
    [(m.box(sx * 9.5 - .2, sx * 9.5 + .2, -5.1, 3.1, H, H + .01, S['wall']), chimney(m, sx * 9, -1, H + 3, H + 5.2, '#f6f3ea', .8, 'plaster', False)) for sx in (-1, 1)]; pots(m, (-8, -2.4, 2.4, 8), 4.3, .3)


@model('za', 'fr_za_cottage', 12, 10, 1, tints=ZAT + ['#e9c9b0', '#c8dbe0'])
def _(m):
    S = st(**{**ZA, 'fh': 3.1}); H, F = body(m, 11.5, 7.5, S, ['wdw'], ['w'], ['wdw'], y=-1); gable(m, 11.5, 7.5, H, .62, S, .3, 'x', '#98a09c', 0, 4, y=-1); veranda(m, -5.75, 5.75, 2.75, 2.0, 2.55, .35, 5, '#6d8a7c', WH, '#a5654a', None, None, fz=.3); chimney(m, 5.2, -1, H + 1.5, H + 4, '#f6f3ea', .9, 'plaster', False); pots(m, (-3, 3), 4.2, .3)


@model('za', 'fr_za_karoo', 15, 12, 1, tints=ZAT + ['#e2b99a'])
def _(m):
    S = st(**{**ZA, 'fh': 3.5, 'win': (1.1, 1.9, .65), 'shut': '#3f6f86', 'door': '#3f6f86', 'cornice': '#efe8d8', 'quoins': '#efe8d8'}); H, F = body(m, 15, 9.5, S, ['wwdww'], ['ww'], ['wwdw'], y=-1.2); flat(m, 15, 9.5, H, S, .9, '#98a09c', y=-1.2); veranda(m, -7.5, 7.5, 3.55, 2.2, 2.7, .45, 6, '#98a09c', WH, '#9c8468', WH, ('iron', WH), fz=.35); tank(m, 8.3, -4, 0, '#98a09c', .9, 2.2)


@model('za', 'fr_za_villa', 18, 13, 2, tints=['#ffffff', '#e8e6e0', '#d8d2c6'], w=1.2)
def _(m):
    S = st(**{**ZA, 'shut': None, 'fh': 3.1, 'wide': (3.2, 2.2, .15), 'win': (1.2, 1.5, .8), 'frame': '#33383c', 'bars': (1, 1), 'rail': 'glass', 'railc': '#b4bab8', 'door': '#8a6b4a', 'barn': '#8a6b4a', 'curtain': .3}); H, F = body(m, 18, 11, S, ['gdWW', 'wWWW'], ['w.w', 'ww.'], ['wWd', 'wWW'], y=-1); flat(m, 18, 11, H, S, .5, y=-1); m.box(-9.3, 9.3, 4, 6.3, 2.95, 3.2, '#f6f3ea', 'plaster', 1); railing(Face(m, (-9.2, 6.2, 0), (1, 0, 0), (0, 1, 0), 0), S, 0, 18.4, 3.2, 0, False); m.box(-9.4, 9.4, 3.8, 5.4, H + .1, H + .32, '#f6f3ea', 'plaster', 1); [m.box(x - .18, x + .18, 5.8, 6.16, -.8, 2.95, '#a29a88', 'stone', 0, 'tu') for x in (-4.4, 0, 9)]; tank(m, -5, -3, H, '#8d9794', .5, 1)


@model('za', 'fr_za_flats', 21, 13, 3, 'town', ['#ffffff', '#f4ead6', '#e6ddd0'])
def _(m):
    S = st(**{**ZA, 'shut': None, 'fh': 2.95, 'rail': 'solid', 'railc': '#efe8d8', 'frame': '#6b6f72', 'bars': (2, 1), 'wide': (2.2, 1.4, .9), 'barn': '#c9c4b8'}); H, F = body(m, 21, 13, S, ['sggD', 'bWbWb', 'bWbWb'], ['.w', 'ww', 'ww'], ['wdwww', 'wwwww', 'wwwww']); hip(m, 21, 13, H, .35, .5, '#a8503a')


# ================================================================ Italy: stucco, green shutters, low tiled roofs
ITT = ['#ffffff', '#f6d7a0', '#f0b98a', '#e79a72', '#f7e6b8', '#e8c9a8', '#f2c9b4']
IT = st(wall='#f2e7d0', cell='plaster', fx=1, shut='#3f6148', sur='#f3ead6', sill='#e2d8c2', base='#b5a78e', door='#5b4030', archDoor=True, frame='#efe8d8', railc='#2f3133', curtain=.55)
TILE = '#b8664a'


@model('it', 'fr_it_casa', 8, 9, 3, 'town', ITT, True, 1.4)
def _(m): H, F = body(m, 8, 9, IT, ['dw', 'ww', 'ww'], ['.', '.w', '.w'], ['wd', 'ww', 'ww'], party=True); gable(m, 8, 9, H, .34, IT, .45, 'x', TILE, endover=.08); chimney(m, 2, -1, H + .8, H + 2.1, '#c9a98a', .6, 'plaster'); pipe(m, 3.85, 4.56, H); pots(m, (-3.4, -.6), 4.9)


@model('it', 'fr_it_palazzina', 13, 11, 3, 'town', ITT)
def _(m): S = st(**{**IT, 'string': '#e8dcc2', 'cornice': '#e8dcc2', 'quoins': '#e2d5ba'}); H, F = body(m, 13, 11, S, ['wdww', 'wbbw', 'wwww'], ['w.w', 'w.w', 'w.w'], ['wdw', 'www', 'www']); hip(m, 13, 11, H, .36, .6, TILE); chimney(m, 3, 1, H + .7, H + 2.4, '#c9a98a', .7, 'plaster'); chimney(m, -4, -2, H + .5, H + 2, '#c9a98a', .6, 'plaster'); pipe(m, -6.4, 5.56, H)


@model('it', 'fr_it_bottega', 10, 10, 3, 'shop', ITT, True, 1.2)
def _(m): S = st(**{**IT, 'shop': '#5b3a2c', 'awn': ('#efe6d2', '#3f6148'), 'ground': 3.4, 'string': '#e8dcc2'}); H, F = body(m, 10, 10, S, ['sd', 'wbw', 'www'], ['.', 'w.', 'w.'], ['dw', 'ww', 'ww'], party=True); gable(m, 10, 10, H, .34, S, .5, 'x', TILE, endover=.08); chimney(m, -2.5, -1.5, H + .9, H + 2.3, '#c9a98a', .6, 'plaster')


@model('it', 'fr_it_cascina', 17, 9, 2, tints=['#ffffff', '#f2e2c6', '#e6d6c0'])
def _(m):
    S = st(**{**IT, 'wall': '#c2ab86', 'cell': 'sandstone', 'shut': '#7a5238', 'sur': '#b0623f', 'surW': .16, 'base': None, 'quoins': '#b0623f'}); H, F = body(m, 11.5, 9, S, ['wda', 'www'], ['w.', 'ww'], ['wdw', 'www'], x=-2.75); gable(m, 11.5, 9, H, .42, S, .45, 'x', TILE, x=-2.75, rows='v')
    S2 = st(**{**S, 'quoins': None}); h, _f = body(m, 5.5, 8, S2, ['g'], ['w'], ['.'], x=5.75, y=-.5); shed(m, 5.5, 8, h, 1.2, S2, .35, TILE, 'pantile', 0, x=5.75, y=-.5, front=False); chimney(m, -5, 1, H + .9, H + 3, '#b0623f', .8); pots(m, (-7.6, -4.6, -.2), 4.95); m.l < 2 and [m.box(2.2 - i * .3, 2.5 - i * .3, 4.5, 5.6, -.5, .2 + i * .2, '#b5a78e', 'stone' if m.l == 0 else 0, 0, 'bu') for i in range(0)]


@model('it', 'fr_it_casale', 12, 9, 2, tints=ITT, row=True, w=1.3)
def _(m): S = st(**{**IT, 'fh': 2.95}); H, F = body(m, 12, 9, S, ['wdwD', 'wwww'], ['.w', 'w.'], ['wdw', 'www'], party=True); gable(m, 12, 9, H, .38, S, .5, 'x', TILE, endover=.12, rows='v'); chimney(m, 3.2, 1, H + .7, H + 2.4, '#c9a98a', .7, 'plaster'); pots(m, (-5, -3.2, .6), 4.9); m.l < 2 and [m.box(-4.6, -.6, 5.6, 5.72, 2.35, 2.45, '#6b4a33'), *[m.box(x - .05, x + .05, 4.5, 5.9, 2.45, 2.53, '#6b4a33') for x in (-4.4, -3.4, -2.4, -1.4, -.7)], *[m.bar((x, 5.65, 0), (x, 5.65, 2.4), .06, '#6b4a33', 5) for x in (-4.5, -.7)]]; m.l == 0 and [oct8(m, (-4.4 + i * .28, 5.1 + (i % 3) * .3, 2.62), .3, ('#4f7a3a', '#6b8f42', '#587f38')[i % 3]) for i in range(14)]


@model('it', 'fr_it_villa', 19, 12, 2, tints=ITT, w=.9)
def _(m):
    S = st(**{**IT, 'fh': 3.4, 'cornice': '#efe4cc', 'string': '#efe4cc', 'rail': 'iron'}); H, F = body(m, 19, 10, S, ['wwADAww', 'wwbbbww'], ['ww', 'ww'], ['wwdww', 'wwwww'], y=-.8); hip(m, 19, 10, H, .38, .6, TILE, y=-.8); body(m, 4.5, 4.5, st(**{**S, 'fh': 2.2, 'cornice': '#efe4cc', 'string': None}), ['.', '.', '.', 'ww'], ['.', '.', '.', 'ww'], ['.', '.', '.', 'ww'], y=-1.5); hip(m, 4.5, 4.5, 8.8, .4, .45, TILE, y=-1.5); steps(m, 0, 4.2, 3, 3.2); pots(m, (-2.2, 2.2, -8.8, 8.8), 4.7)


@model('it', 'fr_it_condominio', 21, 13, 4, 'town', ITT)
def _(m): S = st(**{**IT, 'sur': None, 'archDoor': False, 'shutw': 'leaf', 'rail': 'solid', 'railc': '#e8dcc2', 'shop': '#54606a', 'awn': ('#c86f4a', '#efe6d2'), 'ground': 3.5}); H, F = body(m, 21, 13, S, ['sDs', 'bwbbwb', 'bwbbwb', 'bwbbwb'], ['.ww', 'www', 'www', 'www'], ['wwdww', 'wwwwww', 'wwwwww', 'wwwwww']); hip(m, 21, 13, H, .3, .7, TILE); [dish(m, x, 0, H + 1.6) for x in (-4, 5)]


# ================================================================ France: south (shutters, génoise), north (brick), Paris
FRT = ['#ffffff', '#f7e3bd', '#f0cfa2', '#ecd9c2', '#f3d2b4', '#e6ddca']
FR = st(wall='#f0e4cb', cell='plaster', fx=1, shut='#7f9fa8', shutw='plank', sur='#e6dcc6', sill='#d8ccb4', base='#b5a78e', door='#5f7f8a', frame='#efe8d8', bars=(2, 3))


@model('fr', 'fr_fr_village', 9, 9, 2, tints=FRT, row=True, w=1.4)
def _(m): H, F = body(m, 9, 9, FR, ['wdw', 'www'], ['.', 'w'], ['wd', 'ww'], party=True); m.l < 2 and m.box(-4.5, 4.5, 4.5, 4.75, H - .22, H, '#c98a64'); gable(m, 9, 9, H, .4, FR, .4, 'x', '#c2764f', endover=.08); chimney(m, 3.2, -.5, H + 1, H + 2.8, '#c9a98a', .7, 'plaster'); pots(m, (-1.2, 1.2), 4.85)


@model('fr', 'fr_fr_mas', 17, 9, 2, tints=['#ffffff', '#f2e6cc', '#e6d9c4'])
def _(m):
    S = st(**{**FR, 'wall': '#cdb791', 'cell': 'stone', 'sur': '#e0cfa8', 'shut': '#8fa58c', 'base': None, 'quoins': '#e0cfa8'}); H, F = body(m, 11.5, 8.6, S, ['wdw', 'www'], ['w.', '.w'], ['wdw', 'www'], x=-2.75); gable(m, 11.5, 8.6, H, .42, S, .35, 'x', '#c2764f', x=-2.75); S2 = st(**{**S, 'quoins': None, 'fh': 3.2}); h, _f = body(m, 5.5, 7.6, S2, ['a'], ['w'], ['.'], x=5.75, y=-.5); gable(m, 5.5, 7.6, h, .42, S2, .35, 'x', '#c2764f', x=5.75, y=-.5); chimney(m, -8, 0, H + 1.2, H + 3.2, '#cdb791', .9, 'stone'); pots(m, (-6, -4.2, -1.3), 4.75)


@model('fr', 'fr_fr_bastide', 12, 10, 2, tints=FRT, row=True, w=1.2)
def _(m): S = st(**{**FR, 'fh': 3.1, 'quoins': '#e0cfa8', 'shutw': 'leaf', 'shut': '#8fa58c', 'door': '#6f8a78'}); H, F = body(m, 12, 10, S, ['wdww', 'wwww'], ['w.', '.w'], ['wdw', 'www'], party=True); m.l < 2 and m.box(-6, 6, 5, 5.25, H - .22, H, '#c98a64'); hip(m, 12, 10, H, .42, .4, '#c2764f'); chimney(m, -3, 0, H + 1.4, H + 3.2, '#c9a98a', .8, 'plaster'); steps(m, -1.4, 5, 2, 1.6); pots(m, (-2.6, 3.4), 5.4)


@model('fr', 'fr_fr_boutique', 9, 10, 3, 'shop', FRT, True, 1.1)
def _(m): S = st(**{**FR, 'shop': '#3d5a7a', 'awn': ('#f2ead8', '#b8483a'), 'ground': 3.3, 'string': '#e6dcc6'}); H, F = body(m, 9, 10, S, ['sd', 'wbw', 'www'], '', ['dw', 'ww', 'ww'], party=True); gable(m, 9, 10, H, .42, S, .4, 'x', '#c2764f', endover=.08); chimney(m, -3, 0, H + 1, H + 3, '#c9a98a', .7, 'plaster')


@model('fr', 'fr_fr_chalet', 13, 11, 3, tints=['#ffffff', '#f2e6cc'], w=.6)
def _(m):
    S = st(**{**FR, 'shut': '#7a4a30', 'shutw': 'plank', 'sur': '#7a5238', 'flowers': True, 'rail': 'wood', 'railc': '#7a5238', 'door': '#7a4a30', 'base': '#a29a88', 'baseH': 1.1}); H, F = body(m, 13, 11, S, ['wdWw', 'B', 'wbw'], ['w.w', 'ww', 'w.'], ['wd', 'ww', 'ww'], H=8.2); gable(m, 11, 13, 8.2, .52, st(**{**S, 'wall': '#8a6040', 'cell': 'none', 'fx': 5}), 1.1, 'y', '#6f6a62', 'slate', rows='w'); chimney(m, 3, -1, 9, 12.4, '#a29a88', .8, 'stone', False)


@model('fr', 'fr_fr_residence', 21, 12, 4, 'town', FRT, w=.8)
def _(m): S = st(**{**FR, 'sur': None, 'bars': (2, 1), 'rail': 'iron', 'railc': '#5f6a70', 'door': '#5f6a70', 'shut': '#c9bda4'}); H, F = body(m, 21, 12, S, ['bwDwb', 'bwwbwb', 'bwwbwb', 'bwwbwb'], ['w.w', 'w.w', 'w.w', 'w.w'], ['wwdww', 'wwwww', 'wwwww', 'wwwww']); hip(m, 21, 12, H, .38, .5, '#c2764f')


NB = st(wall='#a85e46', cell='brick', fx=1, sur=None, lintel='#e6dfd0', sill='#e6dfd0', frame='#f4f1e8', bars=(2, 2), door='#3f5a48', base='#6f6a62', curtain=.85, shut=None)
NBT = ['#ffffff', '#f2d6c6', '#dcb8a8', '#efe0c8', '#c99a86']


@model('nord', 'fr_nd_maison', 8, 9, 2, tints=NBT, row=True, w=1.4)
def _(m): S = st(**{**NB, 'string': '#e6dfd0'}); H, F = body(m, 8, 9, S, ['dW', 'ww'], ['.', '.'], ['wd', 'ww'], party=True); gable(m, 8, 9, H, .95, S, .3, 'x', '#b0563c', endover=.04); dormer(m, 0, 3.2, H + .35, 1.5, 1.2, st(**{**S, 'wall': '#efe9da', 'cell': 'none', 'fx': 0}), '#b0563c'); chimney(m, 3.6, 0, H + 3, H + 5.2, '#a85e46', .7)


@model('nord', 'fr_nd_ferme', 18, 9, 1, tints=NBT)
def _(m): S = st(**{**NB, 'shut': '#3f5a48', 'shutw': 'plank', 'base': '#33302e', 'baseH': .7, 'wall': '#efe6d6', 'cell': 'plaster', 'barn': '#3f5a48'}); H, F = body(m, 18, 8, S, ['wdwwgg'], ['w.'], ['wdww'], y=-.3); gable(m, 18, 8, H, 1.0, S, .35, 'x', '#b0563c', y=-.3, rows='v'); chimney(m, -6.5, -.3, H + 3, H + 5.2, '#a85e46', .8); chimney(m, 1, -.3, H + 3, H + 5, '#a85e46', .7); [dormer(m, x, 2.9, H + .5, 1.4, 1.1, st(**{**S, 'shut': None}), '#b0563c') for x in (-4, 5)]


@model('nord', 'fr_nd_estaminet', 10, 10, 2, 'shop', NBT, True)
def _(m): S = st(**{**NB, 'shop': '#7a2f2a', 'ground': 3.4, 'string': '#e6dfd0', 'sur': '#e6dfd0'}); H, F = body(m, 10, 10, S, ['sd', 'www'], '', ['dw', 'ww'], party=True); gable(m, 10, 10, H, .9, S, .3, 'x', '#4c5258', 'slate', endover=.04); [dormer(m, x, 3.7, H + .35, 1.4, 1.2, st(**{**S, 'wall': '#efe9da', 'cell': 'none', 'fx': 0}), '#4c5258', 'slate') for x in (-2.4, 2.4)]; chimney(m, -4.6, 0, H + 3.4, H + 5.8, '#a85e46', .8)


@model('nord', 'fr_nd_villa', 12, 11, 2, tints=NBT)
def _(m): S = st(**{**NB, 'quoins': '#e6dfd0', 'bars': (2, 2)}); H, F = body(m, 12, 10, S, ['WdW', 'www'], ['w.w', '.ww'], ['wdw', 'www'], y=-.4); hip(m, 12, 10, H, .85, .45, '#4c5258', 'slate', y=-.4); dormer(m, 0, 3.6, H + .4, 1.7, 1.4, st(**{**S, 'wall': '#efe9da', 'cell': 'none', 'fx': 0, 'quoins': None}), '#4c5258', 'slate'); chimney(m, 4.5, -.4, H + 1.5, H + 5, '#a85e46', .8); steps(m, 0, 4.6, 2, 1.8)


PAT = ['#ffffff', '#f4ead6', '#ece2d2', '#f7efe0']
PA = st(wall='#e2d6bc', cell='sandstone', fx=1, fh=3.2, ground=4.2, win=(1.15, 1.9, .65), tall=(1.2, 2.45, .05), sur='#eadfc8', surW=.16, string='#eadfc8', cornice='#eadfc8', frame='#efe9dc', bars=(2, 3), shop='#22384a', awn=('#7a2430', '#7a2430'), door='#22384a', archDoor=True, railc='#23262a', sill='#eadfc8', base='#b8ab92', slab='#e2d6bc', curtain=.8)


@model('paris', 'fr_pa_haussmann', 15, 14, 6, 'town', PAT, True, 1.3)
def _(m): H, F = body(m, 15, 14, PA, ['sD', 'wwwww', 'B', 'wwwww', 'wwwww', 'B'], '', ['wdww', 'wwww', 'wwww', 'wwww', 'wwww', 'wwww'], party=True); mansard(m, 15, 14, H, PA, n=5)


@model('paris', 'fr_pa_angle', 22, 14, 6, 'town', PAT, False, 1.1)
def _(m): S = st(**{**PA, 'shop': '#5b2a24', 'awn': ('#2f4a3a', '#2f4a3a')}); H, F = body(m, 22, 14, S, ['sDs', 'wwwwwww', 'B', 'wbwwwbw', 'wwwwwww', 'B'], ['.ww', 'www', 'www', 'www', 'www', 'www'], ['wdwww', 'wwwww', 'wwwww', 'wwwww', 'wwwww', 'wwwww']); mansard(m, 22, 14, H, S, n=7)


@model('paris', 'fr_pa_faubourg', 10, 12, 5, 'town', ['#ffffff', '#f4ead6', '#e6dccb', '#f3ddc2'], True)
def _(m): S = st(**{**PA, 'cell': 'plaster', 'wall': '#eadfc9', 'shut': '#d8d2c4', 'fh': 2.95, 'ground': 3.7, 'shop': '#3f5a48', 'awn': None, 'archDoor': False}); H, F = body(m, 10, 12, S, ['sd', 'www', 'www', 'www', 'www'], '', ['dw', 'ww', 'ww', 'ww', 'ww'], party=True); gable(m, 10, 12, H, .75, S, .2, 'x', '#8f999e', 0, 4, endover=.04, ridge=False); [dormer(m, x, 5.2, H + .3, 1.4, 1.3, st(**{**S, 'shut': None}), '#8f999e', 0, fx=4) for x in (-2.4, 2.4)]; chimney(m, 4.4, 0, H + 3, H + 6, '#c7b79d', .9, 'plaster')


# ================================================================ Spain: northern stone and galleries, Mallorcan stone, Madrid
EST = ['#ffffff', '#f6e3b8', '#f0c99a', '#e9d8c2', '#f2d9c8']
ES_ = st(wall='#f2ead8', cell='plaster', fx=1, shut='#5c3a28', shutw='plank', sur='#cdbb9a', surW=.18, sill='#cdbb9a', base='#a3957c', door='#5c3a28', bars=(2, 2), rail='wood', railc='#5c3a28')


@model('es', 'fr_es_caserio', 14, 12, 3, tints=['#ffffff', '#f4ead6'], w=1.2)
def _(m):
    S = st(**{**ES_, 'shut': '#8a2f28', 'door': '#8a2f28', 'barn': '#8a2f28', 'quoins': '#b8a888', 'railc': '#8a2f28', 'flowers': True}); H, F = body(m, 14, 12, S, ['wgw', 'wbbw', 'wWw'], ['w.w', 'w.w', '.w.'], ['wd', 'ww', 'ww'], H=7.6); gable(m, 12, 14, 7.6, .4, S, .9, 'y', TILE, rows='v')
    if m.l == 0: [m.box(x - .09, x + .09, 6.0, 6.08, 6.1, 7.9, '#8a2f28') for x in (-5.8, -4.4, 4.4, 5.8)]; [m.box(-6.8, 6.8, 6.0, 6.08, z, z + .16, '#8a2f28') for z in (6.0, 7.5)]


@model('es', 'fr_es_casona', 12, 10, 2, tints=EST)
def _(m): S = st(**{**ES_, 'quoins': '#b8a888'}); H, F = body(m, 12, 9, S, ['wDw', 'B'], ['w.', 'ww'], ['wdw', 'www'], y=-.5); gable(m, 12, 9, H, .38, S, .9, 'x', TILE, y=-.5, endover=.35); chimney(m, 3.5, -1, H + .9, H + 2.8, '#b8a888', .8, 'stone'); pots(m, (-2, 2), 4.4)


@model('es', 'fr_es_piedra', 13, 9, 2, tints=['#ffffff', '#f2e2c2', '#e2d2b8'])
def _(m): S = st(**{**ES_, 'wall': '#cdb083', 'cell': 'sandstone', 'shut': '#3f6148', 'shutw': 'leaf', 'base': None, 'archDoor': True, 'door': '#4d3626'}); H, F = body(m, 13, 9, S, ['wDw', 'wwww'], ['w.', '.w'], ['wdw', 'www']); gable(m, 13, 9, H, .36, S, .35, 'x', '#c2805a', endover=.1); chimney(m, -4.5, 0, H + 1, H + 2.8, '#cdb083', .8, 'sandstone'); pots(m, (-5.8, -1.6, 1.6, 5.8), 4.85)


@model('es', 'fr_es_tienda', 10, 10, 3, 'shop', EST, True)
def _(m): S = st(**{**ES_, 'shop': '#6b3a2c', 'awn': ('#c23b30', '#f2d98a'), 'ground': 3.4, 'rail': 'iron', 'railc': '#2b2c2e'}); H, F = body(m, 10, 10, S, ['sd', 'bwb', 'www'], '', ['dw', 'ww', 'ww'], party=True); gable(m, 10, 10, H, .38, S, .5, 'x', TILE, endover=.06)


@model('es', 'fr_es_bloque', 20, 13, 5, 'town', ['#ffffff', '#f2dcc2', '#e2c2a8', '#d8dcd8'])
def _(m): S = st(**{**ES_, 'wall': '#e6d3b8', 'shut': None, 'sur': None, 'bars': (2, 1), 'frame': '#8f8a80', 'rail': 'iron', 'railc': '#54606a', 'awn': ('#2f5f48', '#f2ead8'), 'shop': '#54606a', 'ground': 3.6, 'fh': 2.9}); H, F = body(m, 20, 13, S, ['sDs', 'bwwbwwb', 'bwwbwwb', 'bwwbwwb', 'bwwbwwb'], ['.w.', 'w.w', 'w.w', 'w.w', 'w.w'], ['wwdww', 'wwwww', 'wwwww', 'wwwww', 'wwwww']); flat(m, 20, 13, H, S, .9, cap='#cfc6b4'); m.box(-3, 2, -4, 1, H, H + 2.6, S['wall'], 'plaster', 1)


MDT = ['#ffffff', '#f2c9a2', '#f4dfb0', '#e6b598', '#efe0cc']
MD = st(wall='#ecdcc0', cell='plaster', fx=1, fh=3.4, ground=4.2, tall=(1.15, 2.5, .05), sur='#f4ecda', surW=.2, string='#f4ecda', cornice='#f4ecda', bars=(2, 3), shop='#3a2a22', awn=('#8a2430', '#8a2430'), door='#3a2a22', railc='#23262a', base='#a3957c', slab='#f4ecda', curtain=.8, archDoor=True)


@model('madrid', 'fr_md_balcones', 15, 14, 5, 'town', MDT, True, 1.3)
def _(m): H, F = body(m, 15, 14, MD, ['sD', 'bbbbb', 'bbbbb', 'bbbbb', 'wwwww'], '', ['wdww', 'wwww', 'wwww', 'wwww', 'wwww'], party=True); hip(m, 15, 14, H, .35, .6, TILE); chimney(m, 4, 0, H + 1, H + 3.2, '#c9a98a', .8)


@model('madrid', 'fr_md_mirador', 23, 15, 6, 'town', MDT, False, 1.2)
def _(m):
    S = st(**{**MD, 'rail': 'iron'}); H, F = body(m, 23, 15, S, ['sDs', 'bbbbbbb', 'bwbbbwb', 'bwbbbwb', 'bwbbbwb', 'wwwwwww'], ['.ww', 'www', 'www', 'www', 'www', 'www'], ['wwdww', *['wwwwww'] * 5]); flat(m, 23, 15, H, S, 1.1, cap='#f4ecda')
    for x in (-8.2, 8.2):
        G = st(**{**MD, 'wall': '#f6f1e4', 'cell': 'none', 'fx': 0, 'ground': None, 'sur': None, 'string': '#e2d8c2', 'cornice': None, 'base': None, 'win': (.95, 2.3, .6), 'fh': 3.4}); F1 = Face(m, (x - 1.5, 8.5, 0), (1, 0, 0), (0, 1, 0), 3)
        m.box(x - 1.5, x + 1.5, 7.4, 8.5, 4.2, 17.8, '#f6f1e4'); m.box(x - 1.7, x + 1.7, 7.4, 8.7, 17.8, 18.1, '#e2d8c2')
        for f in range(4): z = 4.2 + f * 3.4; [(F1.q(u, u + .8, z + .9, z + 3, .02, GLASS, 0, 30 + f * 9 + int(u * 10), 255), m.l == 0 and (F1.q(u + .38, u + .42, z + .9, z + 3, .035, '#f6f1e4'), F1.q(u, u + .8, z + 2.2, z + 2.26, .035, '#f6f1e4'))) for u in (.15, 1.1, 2.05)]; m.l < 2 and F1.bx(0, 3, z + 3.2, z + 3.35, 0, .08, '#e2d8c2')


# ================================================================ Greece: the mainland's houses and blocks; the Cyclades' white cubes
GRT = ['#ffffff', '#f7e2b0', '#f2c9a0', '#e9d9c6', '#d9e2e4', '#f0d2c4']
GR = st(wall='#f4efe2', cell='plaster', fx=1, shut='#4a6f86', sur='#f9f5ea', sill='#e2dccb', base='#b5a78e', door='#4a6f86', bars=(2, 2), railc='#e8e6de', frame='#f4f1e8')


@model('gr', 'fr_gr_spiti', 11, 10, 2, tints=GRT, w=1.3)
def _(m): H, F = body(m, 11, 9, GR, ['wdw', 'bwb'], ['w.w', 'w.w'], ['wdw', 'www'], y=-.5); hip(m, 11, 9, H, .38, .55, TILE, y=-.5); chimney(m, 2.8, -1.5, H + .8, H + 2.5, '#f4efe2', .6, 'plaster'); pots(m, (-4.8, -1.2, 1.2, 4.8), 4.5); m.l < 2 and m.box(3.2, 5.2, -4.5, -2.5, H, H + .1, '#f4efe2')


@model('gr', 'fr_gr_neoclassic', 12, 10, 2, 'town', ['#ffffff', '#f2d08c', '#e8b48a', '#f0dcc0'], True)
def _(m): S = st(**{**GR, 'fh': 3.6, 'cornice': '#f9f5ea', 'string': '#f9f5ea', 'quoins': '#f9f5ea', 'tall': (1.15, 2.5, .05), 'railc': '#2b2c2e', 'win': (1.1, 1.9, .7), 'door': '#5b4030'}); H, F = body(m, 12, 10, S, ['wwDww', 'wwbww'], ['ww', 'ww'], ['wdw', 'www'], party=True); flat(m, 12, 10, H, S, .6); hip(m, 11.2, 9.2, H, .32, 0, TILE); m.l < 2 and (m.quad([(-2.4, 5.05, H + .6), (2.4, 5.05, H + .6), (0, 5.05, H + 1.7)], (0, 1, 0), '#f9f5ea'), m.quad([(-2.4, 4.8, H + .6), (2.4, 4.8, H + .6), (0, 4.8, H + 1.7)], (0, -1, 0), '#f9f5ea')); m.l == 0 and [m.bar((x, 5, H + .6), (x, 5, H + 1.1), .12, '#c2805a', 5) for x in (-5.8, -3.6, 3.6, 5.8)]


@model('gr', 'fr_gr_polykatoikia', 17, 13, 4, 'town', ['#ffffff', '#f4ecd8', '#eae2d6', '#f2e0c2'], True, 1.4)
def _(m):
    S = st(**{**GR, 'shut': None, 'fh': 3.0, 'ground': 3.7, 'rail': 'solid', 'railc': '#f4efe2', 'shop': '#54606a', 'awn': ('#e8d9b0', '#c98a4a'), 'frame': '#8a6b4a', 'bars': (2, 1), 'sur': None}); H, F = body(m, 17, 13, S, ['sDs', 'B', 'B', 'B'], ['.w', 'ww', 'ww', 'ww'], ['wdww', 'wwww', 'wwww', 'wwww'], party=True); flat(m, 17, 13, H, S, .5); m.box(-3, 3, -5, 1, H, H + 2.8, S['wall'], 'plaster', 1); [tank(m, x, -2, H, '#d8d8d2', .4, .9) for x in (-6, 5)]
    if m.l < 2: [m.quad([(x, 6.6, z + 2.8), (x + 3.6, 6.6, z + 2.8), (x + 3.6, 8.3, z + 1.7), (x, 8.3, z + 1.7)], (0, 1, 1), c) or m.quad([(x, 6.58, z + 2.78), (x + 3.6, 6.58, z + 2.78), (x + 3.6, 8.28, z + 1.68), (x, 8.28, z + 1.68)], (0, -1, -1), shade(c, .7)) for x, z, c in ((-7.5, 3.7, '#d9b06a'), (2.2, 3.7, '#5f8a6a'), (-2, 6.7, '#d9b06a'), (3.6, 9.7, '#c98a4a'))]; m.l == 0 and [ac(m, x, 6.5, z) for x, z in ((-1.2, 6.0), (6.6, 8.9), (-6.8, 9.1))]


@model('gr', 'fr_gr_petra', 13, 9, 2, tints=['#ffffff', '#f0e6d2', '#e2d8c8'])
def _(m): S = st(**{**GR, 'wall': '#b8a68a', 'cell': 'stone', 'shut': '#7a4a30', 'door': '#7a4a30', 'sur': '#cdbb9a', 'base': None, 'rail': 'wood', 'railc': '#7a4a30', 'quoins': '#cdbb9a'}); H, F = body(m, 13, 9, S, ['wdw', 'wbw'], ['w.', 'ww'], ['wd', 'ww']); hip(m, 13, 9, H, .42, .5, '#a8705a'); chimney(m, 4, 0, H + .8, H + 2.8, '#b8a68a', .8, 'stone'); pots(m, (-1.6, 1.6), 4.9)


@model('gr', 'fr_gr_taverna', 14, 10, 1, 'shop', GRT)
def _(m):
    S = st(**{**GR, 'fh': 3.4, 'wide': (2.6, 1.9, .55)}); H, F = body(m, 14, 7.5, S, ['WDW'], ['w'], ['wdw'], y=-1.3); hip(m, 14, 7.5, H, .4, .4, TILE, y=-1.3); veranda(m, -7, 7, 2.45, 3.0, 2.8, .25, 5, '#8a6b4a', '#4a6f86', '#b5a78e', fx=5, fz=.15, pw=.16); m.l == 0 and [(m.box(x - .45, x + .45, 3.6, 4.5, .85, .91, '#4a6f86'), m.bar((x, 4.05, .15), (x, 4.05, .85), .05, '#f4f1e8', 5), [m.box(x + a - .2, x + a + .2, 3.85, 4.25, .55, .61, '#4a6f86') for a in (-.8, .8)], [m.box(x + a * 1.25 - .02, x + a * 1.25 + .02, 3.85, 4.25, .15, 1.05, '#4a6f86') for a in (-.8, .8)]) for x in (-5, -2.2, 2.2, 5)]


CYT = ['#ffffff', '#fffaf0', '#f6f2ea', '#f3e2c8']
CY = st(wall='#f8f6f0', cell='plaster', fx=1, shut='#2f6fa8', shutw='plank', sur=None, sill=None, door='#2f6fa8', frame='#2f6fa8', bars=(2, 2), win=(.95, 1.15, 1.05), fh=2.9, rail='solid', railc='#f8f6f0', rev=.22)


@model('cyc', 'fr_cy_kyvos', 8, 8, 2, tints=CYT, row=True, w=1.4)
def _(m):
    H, F = body(m, 8, 7, CY, ['wd', '.w'], ['w', '.'], ['wd', 'w'], y=-.5, H=5.9); flat(m, 8, 7, 5.9, CY, .5, '#efece4', y=-.5); m.box(-4, 0, 3, 4.6, -.8, 2.95, CY['wall'], 'plaster', 1, 'b'); [m.box(.2 + i * .36, .56 + i * .36, 3, 4, -.6, 2.7 - i * .27, CY['wall'], 'plaster' if m.l == 0 else 0, 1, 'bu') for i in range(9)] if m.l < 2 else None; m.box(-4, 0, 4.4, 4.6, 2.95, 3.7, CY['wall'], 0, 1)
    chimney(m, 2.5, -2, 5.9, 7.4, '#f8f6f0', .55, 'plaster'); pots(m, (-3.5, 3.8), 4.95)


@model('cyc', 'fr_cy_kamara', 12, 9, 1, tints=CYT)
def _(m):
    H, F = body(m, 12, 8, st(**{**CY, 'fh': 3.2}), ['wdAdw'], ['w'], ['wdw'], y=-.5); n = 8
    for k, x in enumerate((-4, 0, 4)):   # three vaults
        P = [(x - 2 * math.cos(math.pi * i / n), H + 1.3 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for a, b in zip(P, P[1:]): m.quad([(a[0], 3.6, a[1]), (b[0], 3.6, b[1]), (b[0], -4.6, b[1]), (a[0], -4.6, a[1])], ((a[0] + b[0]) / 2 - x, 0, (a[1] + b[1]) / 2 - H + .1), CY['wall'], 'plaster', 1); [m.quad([(a[0], y, H), (b[0], y, H), (b[0], y, b[1]), (a[0], y, a[1])], (0, s, 0), CY['wall'], 'plaster', 1) for y, s in ((3.6, 1), (-4.6, -1))]
        F0 = Face(m, (x, 3.6, 0), (1, 0, 0), (0, 1, 0), 0); m.l < 2 and F0.q(-.4, .4, H + .25, H + .85, .03, GLASS, 0, 50 + k * 13, 255)
    m.box(-6, 6, 3.5, 5, -.8, .25, '#e8e4da', 0, 0, 'bu'); pots(m, (-5.5, -1.6, 1.6, 5.5), 4.6, .25)


@model('cyc', 'fr_cy_xenonas', 17, 11, 2, tints=CYT)
def _(m): S = st(**{**CY, 'fh': 3.1, 'tall': (1.2, 2.2, .05)}); H, F = body(m, 17, 9, S, ['dwdwd', 'B'], ['w.', 'ww'], ['wdww', 'wwww'], y=-1); flat(m, 17, 9, H, S, .5, '#efece4', y=-1); m.box(4, 8.5, -5.5, 0, H, H + 2.6, S['wall'], 'plaster', 1); F1 = Face(m, (4, 0, 0), (1, 0, 0), (0, 1, 0), 0); F1.q(1.6, 2.6, H + .05, H + 2.1, .03, '#2f6fa8'); pots(m, (-7.6, -3.4, 3.4, 7.6), 4.2)


@model('cyc', 'fr_cy_pyrgos', 12, 10, 3, 'town', tints=CYT, row=True, w=1.3)
def _(m):
    S = st(**{**CY, 'fh': 3.0, 'tall': (1.1, 2.1, .05)}); H, F = body(m, 12, 10, S, ['wdwd', 'bwwb', 'wbw'], ['w.', '.w', 'w.'], ['wdw', 'www', 'ww']); flat(m, 12, 10, H, S, .6, '#efece4'); m.box(1.5, 6, -5, 0, H, H + 2.4, S['wall'], 'plaster', 1); chimney(m, -4, -2, H, H + 1.8, '#f8f6f0', .6, 'plaster'); pots(m, (-5.4, -.2, 5.4), 5.4)
    m.l < 2 and [m.box(x - .35, x + .35, 5, 5.5, 0, .45, '#e8e4da') for x in (-3.4,)]


@model('cyc', 'fr_cy_ekklisaki', 8, 10, 1, tints=['#ffffff'], w=.35)
def _(m):
    S = st(**{**CY, 'fh': 3.6, 'archDoor': True}); H, F = body(m, 6.5, 8, S, ['D'], ['v'], ['.'], y=-.5); flat(m, 6.5, 8, H, S, .35, '#efece4', y=-.5); n = 12 if m.l == 0 else 8; B = '#2f78b8'; y0 = -1.2; m.bar((0, y0, H), (0, y0, H + 1.1), 2.1, S['wall'], n, 1)
    R = lambda i, j: (2.25 * math.cos(2 * math.pi * i / n) * math.cos(math.pi / 2 * j / 5), y0 + 2.25 * math.sin(2 * math.pi * i / n) * math.cos(math.pi / 2 * j / 5), H + 1.1 + 2.1 * math.sin(math.pi / 2 * j / 5))
    for i in range(n):
        for j in range(5): q = [R(i, j), R(i + 1, j), R(i + 1, j + 1), R(i, j + 1)]; m.quad(q if j < 4 else q[:3], (q[0][0], q[0][1] - y0, j * .6 + .2), B)
    m.box(-.05, .05, y0 - .05, y0 + .05, H + 3.1, H + 4.2, WH); m.box(-.35, .35, y0 - .05, y0 + .05, H + 3.7, H + 3.82, WH); m.box(-1.2, -.8, 3.1, 3.5, H + .3, H + 1.9, S['wall'], 0, 1); m.box(.8, 1.2, 3.1, 3.5, H + .3, H + 1.9, S['wall'], 0, 1); m.box(-1.2, 1.2, 3.1, 3.5, H + 1.9, H + 2.3, S['wall'], 0, 1); m.l < 2 and m.ball((0, 3.3, H + 1.4), .3, '#b08a4a', 7)


# ================================================================ Norway: painted boards, steep roofs, white trim
NOT = ['#b8423a', '#f4f1e6', '#e6c25a', '#8fa6ac', '#6f8a78', '#c98f5a', '#f4f1e6']
NO = st(wall='#f6f4ee', cell='none', fx=2, sur='#fbf9f2', surW=.14, sill='#fbf9f2', frame='#fbf9f2', bars=(2, 3), door='#3f5a68', base='#8d8c86', baseH=.5, curtain=.9, fh=2.7, win=(1.05, 1.3, .9))


def corners(m, W, D, H, c='#fbf9f2', x=0, y=0):
    if m.l < 2: [m.box(x + a * W / 2 - .09, x + a * W / 2 + .09, y + b * D / 2 - .09, y + b * D / 2 + .09, .3, H, c) for a in (-1, 1) for b in (-1, 1)]


@model('no', 'fr_no_hus', 11, 9, 2, tints=NOT, w=1.4)
def _(m): H, F = body(m, 11, 8, NO, ['wwdw', 'wwww'], ['w.w', 'w.w'], ['wdw', 'www'], y=-.3, H=4.6); corners(m, 11, 8, 4.6, y=-.3); gable(m, 11, 8, 4.6, .95, NO, .45, 'x', '#4a4e50', 'slate', y=-.3, rows='w', edge='#fbf9f2'); chimney(m, 1, -.3, 7.6, 9.3, '#a5654a', .7, pot=False); steps(m, 1.35, 3.7, 3, 1.5)


@model('no', 'fr_no_sveits', 12, 11, 2, tints=NOT)
def _(m):
    H, F = body(m, 10, 9, NO, ['wdw', 'www'], ['w.w', 'www'], ['wdw', 'www'], y=-1); corners(m, 10, 9, H, y=-1); gable(m, 9, 10, H, .8, NO, .7, 'y', '#9a4a3a', 'pantile', y=-1, rows='w', edge='#fbf9f2'); veranda(m, -2.4, 2.4, 3.5, 2.0, 2.7, .25, 4, '#9a4a3a', '#fbf9f2', '#8d8c86', '#fbf9f2', ('wood', '#fbf9f2'), fx=0, cell='pantile'); chimney(m, 0, -2.5, H + 3, H + 5.2, '#a5654a', .7, pot=False)


@model('no', 'fr_no_laave', 15, 10, 1, tints=['#b8423a', '#a83a34', '#c4514a', '#f4f1e6'], w=.6)
def _(m): S = st(**{**NO, 'fx': 3, 'barn': '#f4f1e6', 'fh': 4.6, 'win': (.9, .8, 1.4), 'bars': (2, 2)}); H, F = body(m, 15, 10, S, ['wgw'], ['ww'], ['w.w']); corners(m, 15, 10, H); gable(m, 15, 10, H, .8, S, .4, 'x', '#7d8588', 0, 4, rows='w'); m.l == 0 and [m.bar((-1.2, 5.06, .2), (1.2, 5.06, 2.4), .05, '#b8423a', 4), m.bar((1.2, 5.06, .2), (-1.2, 5.06, 2.4), .05, '#b8423a', 4)]


@model('no', 'fr_no_garasje', 8, 7, 1, tints=NOT, w=.7)
def _(m): S = st(**{**NO, 'barn': '#eae8e0', 'fh': 2.75}); H, F = body(m, 8, 7, S, ['gg'], ['.'], ['w']); corners(m, 8, 7, H); gable(m, 7, 8, H, .6, S, .4, 'y', '#4a4e50', 'slate', edge='#fbf9f2', rows='v')


@model('no', 'fr_no_landhandel', 16, 10, 2, 'shop', NOT)
def _(m): S = st(**{**NO, 'fh': 3.0, 'shop': '#3f5a68', 'rail': 'wood'}); H, F = body(m, 16, 10, S, ['sdw', 'wwwww'], ['w.w', 'w.w'], ['wdww', 'wwww']); corners(m, 16, 10, H); gable(m, 16, 10, H, .7, S, .5, 'x', '#4a4e50', 'slate', rows='w', edge='#fbf9f2'); gable(m, 10, 5, H, 1.0, S, .4, 'y', '#4a4e50', 'slate', y=.15, rows='w', edge='#fbf9f2'); chimney(m, 5, 0, H + 2.8, H + 5, '#a5654a', .7, pot=False)


@model('no', 'fr_no_hytte', 10, 8, 1, tints=['#ffffff', '#d8c8b0'], w=.7)
def _(m):
    S = st(**{**NO, 'wall': '#6b4a30', 'sur': '#8a2f28', 'frame': '#f4f1e6', 'sill': '#8a2f28', 'door': '#8a2f28', 'base': '#8d8c86', 'baseH': .7, 'fh': 2.6}); H, F = body(m, 10, 6.5, S, ['wdw'], ['w'], ['ww'], y=-.6); gable(m, 10, 6.5, H, .5, S, .7, 'x', '#5f7a3c', 0, 0, y=-.6, rows='v', edge='#4d3626', ridge=False); chimney(m, 2, -.6, H + 1, H + 2.6, '#8d8c86', .9, 'stone', False); m.l == 0 and [m.ball((m.r.uniform(-5, 5), m.r.uniform(-3, 2) - .3, H + 1.75 - abs(m.r.uniform(0, 2)) * .5), .28, '#6f8a46', 5, .5) for _ in range(14)]; m.box(-5, 5, 2.65, 4, -.8, .25, '#8f7a5c', 0, 5, 'bu')


# ================================================================ the Alps: stone below, larch above, wide eaves, flowers
ALT = ['#ffffff', '#f0dcc2', '#dcbf9c', '#c9a27c']
AL = st(wall='#f2ede0', cell='plaster', fx=0, shut='#3f6148', shutw='leaf', sur=None, sill='#8a6040', door='#6b4a30', frame='#f4f1e8', base='#9a958a', baseH=.8, rail='wood', railc='#8a6040', flowers=True, bars=(2, 2), curtain=.9, fh=2.75)
WOOD = st(**{**AL, 'wall': '#9c7048', 'cell': 'none', 'fx': 2, 'sur': '#c9a27c', 'sill': '#6b4a30', 'base': None})


def chalet(m, W, D, lo, up, side, H, pitch=.42, roof='#7d6a58', cell='slate', over=1.3, x=0, y=0, fxr=0):
    h0 = len(lo) * AL['fh']; body(m, W, D, AL, lo, [side[0]] * len(lo), ['w.w'] * len(lo), x=x, y=y); n = len(up); z = h0
    mm = M(m.l); mm.r = m.r; mm.pane = 60; body(mm, W + .16, D + .16, WOOD, up, [side[-1]] * n, ['www'] * n, x=x, y=y, H=H - h0, foot=0)   # the larch floors, lifted onto the stone
    for p, nn, c, cl, fx, s in mm.f: m.f.append(([q + Vector((0, 0, h0)) for q in p], nn, c, cl, fx, s))
    r = gable(m, D, W, H, pitch, WOOD, over, 'y', roof, cell, fxr, x=x, y=y, rows='w', edge='#6b4a30', ridge=False)
    if m.l == 0: [m.box(x + a * W * .5 - .12, x + a * W * .5 + .12, y - D / 2 - over * .8, y + D / 2 + over * .8, H + (1 - abs(a)) * W / 2 * pitch - .42, H + (1 - abs(a)) * W / 2 * pitch - .2, '#6b4a30') for a in (-1, -.5, 0, .5, 1)]
    return r


@model('al', 'fr_al_chalet', 11, 10, 2, tints=ALT, w=1.5)
def _(m): r = chalet(m, 11, 10, ['wdw'], ['B', 'wbw'], ['w.w', 'ww'], 6.8); chimney(m, 2.5, -2, 7.5, 10.2, '#9a958a', .8, 'stone', False); m.l < 2 and [m.box(-5.4 + i * .42, -5.05 + i * .42, 5.1, 5.5, .0, 1.3, c) for i, c in enumerate(('#a5855c', '#b89668', '#9a7a50', '#b08c5e'))]


@model('al', 'fr_al_bauernhaus', 17, 11, 3, tints=ALT)
def _(m): chalet(m, 17, 11, ['wwdWw'], ['B', 'wwbww'], ['w.w', 'w.w'], 7.6, .4); chimney(m, 4, -2, 8.5, 11.6, '#9a958a', .9, 'stone', False); chimney(m, -4, -2, 8.5, 11.2, '#9a958a', .8, 'stone', False)


@model('al', 'fr_al_stadel', 8, 7, 1, tints=ALT, w=.6)
def _(m): S = st(**{**WOOD, 'wall': '#7a5638', 'fx': 3, 'fh': 3.6, 'base': '#9a958a', 'baseH': 1.0, 'barn': '#5b3f28', 'flowers': False}); H, F = body(m, 8, 7, S, ['g'], ['v'], ['.']); gable(m, 7, 8, H, .5, S, .9, 'y', '#8d8c86', 'slate', rows='', ridge=False)


@model('al', 'fr_al_steinhaus', 9, 8, 2, 'house', ['#ffffff', '#f2e6cc', '#f0d8bc', '#e6e0d2'], True, 1.2)
def _(m): S = st(**{**AL, 'fx': 1, 'sur': '#d8d0bc', 'shut': '#8a3a30', 'flowers': True}); H, F = body(m, 9, 8, S, ['wdw', 'www'], ['w', 'w'], ['wd', 'ww'], party=True); gable(m, 9, 8, H, .75, S, .6, 'x', '#7d6a58', 'slate', endover=.15); chimney(m, 2.6, -.5, H + 1.8, H + 4, '#9a958a', .7, 'stone', False)


@model('al', 'fr_al_gasthof', 20, 13, 4, 'town', ['#ffffff', '#f7e6c2', '#f2d2b0', '#e6e2d6'])
def _(m):
    S = st(**{**AL, 'fx': 1, 'sur': '#e6dcc6', 'shut': '#8a3a30', 'archDoor': True, 'fh': 2.9}); H, F = body(m, 20, 13, S, ['wWDWw', 'wwwwww', 'B', 'wwwwww'], ['w.w', 'www', 'www', 'www'], ['wdww', 'wwwww', 'wwwww', 'wwwww'], H=11.2); gable(m, 13, 20, 11.2, .42, WOOD, 1.2, 'y', '#7d6a58', 'slate', rows='w', edge='#6b4a30', ridge=False); chimney(m, 5, -3, 12.5, 16, '#e6dcc6', .9, 'plaster', False)


@model('al', 'fr_al_vigneron', 12, 10, 3, 'town', ['#ffffff', '#f7e6c2', '#f2d9c0', '#e9e2d2'], True)
def _(m): S = st(**{**AL, 'fx': 1, 'wall': '#efe6d0', 'sur': '#cfc6ae', 'surW': .2, 'sill': '#cfc6ae', 'shut': '#4f7358', 'flowers': True, 'archDoor': True, 'barn': '#5b4030', 'rail': 'iron', 'railc': '#2b2c2e', 'quoins': '#cfc6ae', 'fh': 2.95}); H, F = body(m, 12, 10, S, ['Dwg', 'wwww', 'wwww'], ['.w', '.w', '.w'], ['wd', 'www', 'www'], party=True); gable(m, 12, 10, H, .8, S, .6, 'x', '#a8664a', endover=.1); [dormer(m, x, 3.9, H + .3, 1.5, 1.2, st(**{**S, 'quoins': None, 'shut': None}), '#a8664a') for x in (-3, 3)]; chimney(m, 0, -1.5, H + 2.6, H + 5, '#cfc6ae', .8, 'plaster')


@model('al', 'fr_al_residence', 21, 13, 4, 'town', ['#ffffff', '#f0e6d2', '#e2ddd0'], w=.8)
def _(m): S = st(**{**AL, 'fx': 1, 'shut': None, 'flowers': True, 'bars': (2, 1), 'frame': '#8a6040', 'rail': 'wood', 'fh': 2.85}); H, F = body(m, 21, 13, S, ['gwDwg', 'B', 'B', 'B'], ['w.w', 'w.w', 'w.w', 'w.w'], ['wdwww', 'wwwww', 'wwwww', 'wwwww']); gable(m, 21, 13, H, .5, S, 1.0, 'x', '#7d6a58', 'slate', rows='w', edge='#6b4a30'); chimney(m, 5, 1, H + 2, H + 5, '#e6dcc6', .9, 'plaster', False)


# ================================================================ Japan: grey tiles in two steps, white plaster and dark boards; small town blocks
JPT = ['#ffffff', '#f4ead6', '#e2ddd0', '#d6cab8']
JW = '#4d3a2c'
JP = st(wall='#ece6d8', cell='plaster', fx=1, sur=None, sill=None, frame=JW, bars=(2, 3), door=JW, win=(1.5, 1.3, .9), wide=(2.5, 1.5, .7), base='#8d8c86', baseH=.35, rev=.1, curtain=.8, fh=2.8, rail='wood', railc=JW)
KAW = '#5a636a'


def irimoya(m, W, D, H, S, x=0, y=0, p=.5, over=.9, col=KAW):
    """The Japanese hip-and-gable: a skirt roof all round, a gable on it; ridge tiles."""
    hw, hd = W / 2 + over, D / 2 + over; inn = over + 1.1; a, b = hw - inn, hd - inn; z0, z1 = H - over * p * .6, H - over * p * .6 + inn * p; t = .16
    E = [(x - hw, y - hd, z0), (x + hw, y - hd, z0), (x + hw, y + hd, z0), (x - hw, y + hd, z0)]; T = [(x - a, y - b, z1), (x + a, y - b, z1), (x + a, y + b, z1), (x - a, y + b, z1)]
    for i, n in enumerate(((0, -p, 1), (p, 0, 1), (0, p, 1), (-p, 0, 1))):
        j = (i + 1) % 4; m.quad([E[i], E[j], T[j], T[i]], n, col, 'pantile'); m.l < 2 and m.quad([E[i], E[j], tuple(Vector(E[j]) - Vector((0, 0, t))), tuple(Vector(E[i]) - Vector((0, 0, t)))], (n[0], n[1], 0), shade(col, .7)); m.l == 0 and m.bar(E[i], T[i], .11, shade(col, .85), 5)
    m.l < 2 and m.quad([tuple(Vector(e) - Vector((0, 0, t))) for e in E], (0, 0, -1), '#8a6f52')
    r = gable(m, 2 * a - .5, 2 * b, z1 - .02, p * 1.15, st(**{**S, 'wall': '#ece6d8', 'cell': 'none', 'fx': 0}), .3, 'x', col, 'pantile', x=x, y=y, edge=shade(col, .6)); m.l < 2 and [(m.box(x + s * (a - .1) - .3, x + s * (a - .1) + .1 * s + .2, y - .16, y + .16, r - .02, r + .5, shade(col, .7)), m.box(x - a, x + a, y - .14, y + .14, r, r + .24, shade(col, .75))) for s in (-1, 1)]
    return r


def skirt(m, W, D, z, d=1.2, p=.42, x=0, y=0, col=KAW, sides='fblr'):
    """A lower roof round the ground floor."""
    for k, q, n in (('f', [(-W / 2 - d, D / 2 + d, z), (W / 2 + d, D / 2 + d, z), (W / 2, D / 2, z + d * p + .1), (-W / 2, D / 2, z + d * p + .1)], (0, p, 1)), ('b', [(-W / 2 - d, -D / 2 - d, z), (W / 2 + d, -D / 2 - d, z), (W / 2, -D / 2, z + d * p + .1), (-W / 2, -D / 2, z + d * p + .1)], (0, -p, 1)), ('l', [(-W / 2 - d, -D / 2 - d, z), (-W / 2 - d, D / 2 + d, z), (-W / 2, D / 2, z + d * p + .1), (-W / 2, -D / 2, z + d * p + .1)], (-p, 0, 1)), ('r', [(W / 2 + d, -D / 2 - d, z), (W / 2 + d, D / 2 + d, z), (W / 2, D / 2, z + d * p + .1), (W / 2, -D / 2, z + d * p + .1)], (p, 0, 1))):
        if k in sides: slab(m, *[(a + x, b + y, c) for a, b, c in q], n, col, 'pantile', 0, .12)


def boards(m, F, L, z0, z1, c=JW, skip=()):
    if m.l < 2: [F.q(a, b, z0, z1, .025, c, 0, 5) for a, b in skip or [(0, L)]]


@model('jp', 'fr_jp_minka', 12, 10, 2, tints=JPT, w=1.5)
def _(m):
    H, F = body(m, 10.5, 8, JP, ['Wdw', 'WW'], ['w.', 'w.w'], ['wd', 'ww'], y=-.3, H=5.5); boards(m, F[1], 8, 0, 1.7); boards(m, F[3], 8, 0, 1.7); skirt(m, 10.5, 8, 2.75, 1.1, y=-.3); irimoya(m, 10.5, 8, 5.5, JP, y=-.3); m.l < 2 and m.box(-5.2, -.6, 3.7, 4.6, .3, .42, '#9c8058')
    if m.l == 0: [m.ball((x, 4.6, .45), r, '#4f7a3a', 7, .8) for x, r in ((4.6, .55), (5.3, .4))]; ac(m, 4.4, -4.65, .4)


@model('jp', 'fr_jp_noka', 16, 10, 1, tints=JPT)
def _(m):
    S = st(**{**JP, 'fh': 3.0}); H, F = body(m, 14, 7.5, S, ['WWdw'], ['w'], ['wdw'], y=-.4); skirt(m, 14, 7.5, 2.7, 1.2, y=-.4, sides='f'); irimoya(m, 14, 7.5, 3.9, S, y=-.4, p=.62); body(m, 14, 7.5, st(**{**S, 'fh': 1.0}), ['.'], ['.'], ['.'], y=-.4, H=4.1, foot=0) if m.l == 2 else m.box(-7, 7, -4.15, 3.35, 3.0, 4.0, S['wall'], 'plaster', 1, 'tu'); m.l < 2 and m.box(-6.9, 1.5, 3.35, 4.4, .3, .42, '#9c8058'); m.l == 0 and [m.ball((x, 5, .5), .55, '#4f7a3a', 7, .8) for x in (4.5, 5.6, -7.4)]


@model('jp', 'fr_jp_machiya', 7, 12, 2, 'shop', JPT, True, 1.3)
def _(m):
    S = st(**{**JP, 'wall': '#e2d8c2', 'fh': 2.9, 'wide': (4.6, 1.0, 1.1)}); H, F = body(m, 6.9, 11, S, ['dW', 'W'], '', ['wd', 'w'], y=-.5, H=5.3, party=True); gable(m, 6.9, 11, 5.3, .45, S, .7, 'x', KAW, 'pantile', y=-.5, endover=.05); skirt(m, 6.9, 11, 2.75, 1.2, y=-.5, sides='f'); Fr = Face(m, (-3.45, 5, 0), (1, 0, 0), (0, 1, 0), 6.9)
    if m.l < 2: [Fr.q(.15 + i * .16, .21 + i * .16, .25, 2.5, .05, JW) for i in range(0 if m.l else 42) if not 8 < i < 14]; [Fr.q(.9 + i * .13, .95 + i * .13, 3.9, 5.0, .05, JW) for i in range(0 if m.l else 40)]; [m.box(-1.6 + i * .52, -1.14 + i * .52, 5.55, 5.58, 1.75, 2.5, '#2f3f6a') for i in range(3)]; m.l == 0 and m.ball((2.7, 5.9, 2.3), .26, '#c23b30', 7, 1.25)


@model('jp', 'fr_jp_gendai', 9, 9, 2, tints=['#ffffff', '#e9e2d4', '#cfd4d6', '#d8c2a4', '#b8aea0'], w=1.1)
def _(m):
    S = st(**{**JP, 'frame': '#5a5f62', 'bars': (2, 1), 'door': '#6b4a33', 'rail': 'solid', 'railc': '#ece6d8', 'fx': 1, 'barn': '#b4b8ba', 'sill': '#d8d8d2'}); H, F = body(m, 9, 8.5, S, ['dWw', 'bw'], ['.w', 'w.'], ['wv', 'ww'], y=-.2); gable(m, 9, 8.5, H, .45, S, .45, 'x', '#6a5148', 'slate', y=-.2); ac(m, 3.6, 4.05, .15); ac(m, -2, -4.8, 3.2); m.l < 2 and m.box(-4.5, -2.4, 4.05, 5.2, 2.45, 2.58, '#5a5f62')


@model('jp', 'fr_jp_manshon', 18, 11, 4, 'town', ['#ffffff', '#f0dfc8', '#d9c2aa', '#dfe2e2'], True, 1.2)
def _(m):
    S = st(**{**JP, 'wall': '#e6ddd0', 'cell': 'plaster', 'frame': '#8d9294', 'bars': (2, 1), 'rail': 'solid', 'railc': '#f2ede2', 'ground': 3.3, 'shop': '#54606a', 'tall': (1.7, 2.0, .06), 'fh': 2.85, 'base': None}); H, F = body(m, 18, 10, S, ['sDs', 'B', 'B', 'B'], ['.', 'w', 'w', 'w'], ['wdwww', 'dwdwd', 'dwdwd', 'dwdwd'], y=-.5, party=True); flat(m, 18, 10, H, S, .8, y=-.5); tank(m, 5, -2, H, '#d8d8d2', 1, 1.8)
    if m.l == 0: [ac(m, x, 4.5, z + .05) for z in (3.3, 6.15, 9) for x in (-6.4, -.4, 5.6)]; [m.box(x, x + .7, 5.2, 5.25, z + .95, z + 1.75, c) for x, z, c in ((-7, 3.3, '#d9e2e8'), (-5.6, 6.15, '#e8c9c2'), (1.2, 6.15, '#f2f0ea'), (3.4, 9, '#c9d6b8'))]


@model('jp', 'fr_jp_shoten', 10, 10, 3, 'shop', ['#ffffff', '#f0e2ca', '#dfe2e2', '#e8cdb8'], True)
def _(m):
    S = st(**{**JP, 'wall': '#e9e2d4', 'frame': '#5a5f62', 'bars': (2, 1), 'shop': '#2f5f78', 'awn': ('#2f6f5a', '#f2ead8'), 'ground': 3.2, 'fh': 2.8, 'base': None, 'wide': (3.2, 1.5, .8)}); H, F = body(m, 10, 10, S, ['s', 'WW', 'WW'], '', ['dw', 'ww', 'ww'], party=True); flat(m, 10, 10, H, S, .7); m.l < 2 and (m.box(4.0, 4.35, 5, 5.95, 3.6, 8.2, '#c23b30'), [m.box(3.98, 4.37, 5.2, 5.75, 3.9 + i * 1.05, 4.6 + i * 1.05, '#f7f3e8') for i in range(4)]); ac(m, -3.5, 5, 3.3)


def sign_tower(m, x, y0, y1, z0, z1, cs):
    """The blade signs up a Tokyo front: a lit box a floor."""
    if m.l == 2: return m.box(x - .18, x + .18, y0, y1, z0, z1, cs[0])
    n = max(2, int((z1 - z0) / 1.5)); h = (z1 - z0) / n
    for i in range(n):
        c = cs[i % len(cs)]; z = z0 + i * h; m.box(x - .16, x + .16, y0, y1, z + .05, z + h - .05, c, 0, 9)
        if m.l == 0: [m.box(x - .18, x + .18, y0 + .25, y1 - .25, z + .25 + j * (h - .5) / 3, z + .25 + (j + .62) * (h - .5) / 3, '#f7f3e8' if c != '#f2ead8' else '#b8322c') for j in range(3)]


@model('jp', 'fr_jp_biru', 13, 14, 8, 'town', ['#ffffff', '#e6d2c2', '#d2d8da', '#e0d6c0', '#c8b8ae'], True, 1.2)
def _(m): S = st(**{**JP, 'wall': '#d8d0c4', 'frame': '#4a5054', 'bars': (2, 1), 'shop': '#33383c', 'ground': 3.8, 'fh': 3.25, 'base': None, 'win': (1.9, 1.7, .85), 'wide': (3.2, 1.7, .85), 'rev': .2, 'string': '#bdb4a6'}); H, F = body(m, 13, 13, S, ['sD', *['WWW'] * 7], ['.', *['.w'] * 7], ['dw', *['ww'] * 7], y=-.5, party=True); flat(m, 13, 13, H, S, 1.2, y=-.5); tank(m, 3, -3, H, '#d8d8d2', 1.1, 2); sign_tower(m, 6.2, 6, 7.1, 4.4, 17, ('#c23b30', '#f2ead8', '#2f5fa8', '#d9a441', '#2f7a5a')); m.l < 2 and m.box(-6.5, 6.5, 6, 6.12, H - .1, H + 1.2, '#4a5054')


@model('jp', 'fr_jp_pencil', 8, 13, 7, 'town', ['#ffffff', '#e6d2c2', '#c9d2d6', '#b89a86', '#e8e2d2'], True, 1.2)
def _(m): S = st(**{**JP, 'wall': '#c9c2b8', 'frame': '#3a3f43', 'bars': (2, 1), 'shop': '#7a2f2a', 'ground': 3.6, 'fh': 3.2, 'base': None, 'wide': (2.6, 1.9, .7), 'rail': 'solid', 'railc': '#e6e0d4'}); H, F = body(m, 8, 12, S, ['s', *['WW'] * 6], '', ['d', *['ww'] * 6], y=-.5, party=True); flat(m, 8, 12, H, S, .9, y=-.5); sign_tower(m, -3.7, 5.5, 6.5, 4.0, 15, ('#f2ead8', '#c23b30', '#e2b83c', '#3a6f9a')); sign_tower(m, 3.7, 5.5, 6.2, 4.0, 10, ('#2f7a5a', '#f2ead8', '#c23b30')); m.l < 2 and m.box(-1, 2.5, -4, 0, H, H + 2.6, '#b4b0a8')


# ================================================================ Morocco: earth walls, flat roofs, ironwork and carved bands
MAT = ['#ffffff', '#f6d8b8', '#eec2a2', '#f2e2c8', '#e2b496']
MA = st(wall='#c98a66', cell='plaster', fx=1, sur='#efe0c6', surW=.16, sill=None, frame='#3f5a68', bars=(3, 3), door='#3f6f7a', barn='#3f6f7a', win=(.9, 1.2, 1.15), fh=3.1, railc='#2b2c2e', base=None, curtain=.2, rev=.24)


def merlons(m, W, D, H, c, x=0, y=0, big=True):
    if m.l < 2:
        for a in (-1, 1):
            for b in (-1, 1): m.box(x + a * (W / 2 - .3) - .3, x + a * (W / 2 - .3) + .3, y + b * (D / 2 - .3) - .3, y + b * (D / 2 - .3) + .3, H, H + .55, c, 0, 1); m.box(x + a * (W / 2 - .3) - .16, x + a * (W / 2 - .3) + .16, y + b * (D / 2 - .3) - .16, y + b * (D / 2 - .3) + .16, H + .55, H + .95, c, 0, 1)


@model('ma', 'fr_ma_dar', 11, 10, 2, tints=MAT, w=1.4)
def _(m): H, F = body(m, 11, 10, MA, ['wdw', 'www'], ['w.', '.w'], ['.d', 'ww']); flat(m, 11, 10, H, MA, .7, '#b88462'); merlons(m, 11, 10, H + .75, '#c98a66'); m.l == 0 and [m.bar((x, 4.9, H + .1), (x, 5.5, H + .02), .07, '#6b4a33', 5) for x in (-3.5, 0, 3.5)]; m.l < 2 and m.box(-5.6, 5.6, 4.95, 5.08, H - .15, H + .05, '#efe0c6')


@model('ma', 'fr_ma_kasbah', 15, 13, 3, tints=['#ffffff', '#f0cfae', '#e6bd9c'])
def _(m):
    S = st(**{**MA, 'sur': None, 'win': (.6, .95, 1.4), 'bars': (2, 2), 'archDoor': True, 'wall': '#b9785a', 'door': '#6b4a33'}); H, F = body(m, 14, 12, S, ['wDw', 'wwww'], ['.w', 'ww'], ['.', 'ww']); flat(m, 14, 12, H, S, .8, '#a8704f')
    for x in (-6.2, 6.2):
        for y in (-5.2, 5.2):
            w0, w1, h = 2.0, 1.6, 9.6
            for (a, b), n in ((((-1, 1), (1, 1)), (0, 1, .04)), (((-1, -1), (1, -1)), (0, -1, .04)), (((-1, -1), (-1, 1)), (-1, 0, .04)), (((1, -1), (1, 1)), (1, 0, .04))): m.quad([(x + a[0] * w0, y + a[1] * w0, -.8), (x + b[0] * w0, y + b[1] * w0, -.8), (x + b[0] * w1, y + b[1] * w1, h), (x + a[0] * w1, y + a[1] * w1, h)], n, S['wall'], 'plaster', 1)
            m.quad([(x - w1, y - w1, h), (x + w1, y - w1, h), (x + w1, y + w1, h), (x - w1, y + w1, h)], (0, 0, 1), '#a8704f'); merlons(m, 2 * w1, 2 * w1, h, '#b9785a', x, y)
            if m.l == 0 and y > 0: F0 = Face(m, (x, y + 1.72, 0), (1, 0, 0), (0, 1, 0), 0); [F0.q(-1.2 + i * .6, -.85 + i * .6, z, z + .5, .03, '#6b3f2c') for z in (6.3, 7.5) for i in range(5)]; [F0.q(-1.35, 1.35, z, z + .12, .03, '#e2b48c') for z in (6.0, 7.05, 8.25)]


@model('ma', 'fr_ma_hanout', 12, 11, 2, 'shop', MAT, True, 1.2)
def _(m): S = st(**{**MA, 'ground': 3.6, 'barn': '#3f7a8a', 'sur': '#efe0c6'}); H, F = body(m, 12, 9, S, ['ggg', 'wbbw'], '', ['dw', 'ww'], y=-1, party=True); flat(m, 12, 9, H, S, .7, '#b88462', y=-1); [m.box(x - .28, x + .28, 5.0, 5.5, -.8, 3.3, MA['wall'], 'plaster', 1) for x in (-5.7, -1.9, 1.9, 5.7)]; m.box(-6, 6, 3.5, 5.5, 3.15, 3.6, MA['wall'], 'plaster', 1); m.l < 2 and m.box(-6.05, 6.05, 5.5, 5.58, 3.45, 3.62, '#efe0c6')


@model('ma', 'fr_ma_imara', 19, 13, 4, 'town', MAT, False)
def _(m): S = st(**{**MA, 'ground': 3.9, 'shop': '#3f6f7a', 'awn': ('#e8d9b0', '#b8593a'), 'shut': None, 'win': (1.1, 1.5, .9), 'string': '#efe0c6', 'cornice': '#efe0c6', 'rail': 'solid', 'railc': '#d89c78', 'fh': 3.1, 'curtain': .5}); H, F = body(m, 19, 13, S, ['sDs', 'bwbwb', 'bwbwb', 'bwbwb'], ['.w', 'ww', 'ww', 'ww'], ['wdww', 'wwww', 'wwww', 'wwww']); flat(m, 19, 13, H, S, .9, '#b88462'); [dish(m, x, 2, H) for x in (-6, -2, 4)]


@model('ma', 'fr_ma_adobe', 13, 8, 1, tints=MAT)
def _(m): S = st(**{**MA, 'wall': '#b9805e', 'sur': None, 'win': (.7, .8, 1.3)}); H, F = body(m, 13, 8, S, ['wdw.w'], ['w'], ['d.']); flat(m, 13, 8, H, S, .45, '#a8704f'); m.box(2.5, 6.5, -4, 0, H, H + 2.5, S['wall'], 'plaster', 1); m.l == 0 and [m.bar((-6 + i * 1.5, 3.9, H - .25), (-6 + i * 1.5, 4.45, H - .25), .08, '#6b4a33', 5) for i in range(9)]


# ================================================================ the Andes: adobe on stone, clay tiles, painted balconies; raw brick with its bars up
ANT = ['#ffffff', '#f6e2b8', '#f2d2b0', '#e9dcc8', '#dfe6e8']
AN = st(wall='#f2ecdd', cell='plaster', fx=1, sur=None, sill='#8a6040', frame='#2f6a9a', bars=(2, 3), door='#2f6a9a', barn='#2f6a9a', base='#9a8a70', baseH=1.0, rail='wood', railc='#2f6a9a', shut=None, win=(1.0, 1.25, 1.0), fh=2.9, shop='#2f6a9a')


@model('an', 'fr_an_adobe', 12, 8, 2, tints=ANT, row=True, w=1.5)
def _(m): H, F = body(m, 12, 8, AN, ['wdwg', 'wbbw'], ['w', '.'], ['.d', 'ww'], party=True); gable(m, 12, 8, H, .45, AN, .65, 'x', '#b0623f', endover=.15); pots(m, (-2.8,), 4.4); m.l == 0 and (m.ball((-2.2, 0, H + 2.2), .16, '#b0623f', 5), m.ball((-1.8, 0, H + 2.2), .16, '#b0623f', 5), m.bar((-2, 0, H + 1.9), (-2, 0, H + 2.7), .03, '#4d3626', 4))


@model('an', 'fr_an_campo', 10, 7, 1, tints=ANT + ['#c99a70', '#c99a70'])
def _(m): S = st(**{**AN, 'wall': '#efe2cc', 'fh': 2.7, 'door': '#4f7a5a', 'frame': '#4f7a5a'}); H, F = body(m, 10, 6.5, S, ['wdw'], ['.'], ['d.']); gable(m, 10, 6.5, H, .5, S, .5, 'x', '#a8623f'); pots(m, (3.6,), 3.6); m.l < 2 and m.box(-4.6, -2.4, 3.25, 3.8, 0, .5, '#9a8a70', 'stone' if m.l == 0 else 0)


@model('an', 'fr_an_ladrillo', 9, 10, 3, 'town', ['#ffffff', '#f2d6c2', '#e2c2ae'], True, 1.2)
def _(m):
    S = st(**{**AN, 'wall': '#b5694a', 'cell': 'brick', 'frame': '#54606a', 'door': '#54606a', 'barn': '#54606a', 'base': None, 'lintel': '#a8a398', 'sill': '#a8a398', 'bars': (2, 1), 'rail': 'iron', 'ground': 3.0}); H, F = body(m, 9, 10, S, ['gd', 'WW', 'WW'], ['.', '.', '.'], ['d.', 'ww', 'w.'], party=True); m.box(-4.5, 4.5, -5, 5, H, H + .25, '#a8a398'); [m.box(x - .18, x + .18, y - .18, y + .18, H, H + 1.3, '#a8a398') for x in (-4.3, 0, 4.3) for y in (-4.8, 4.8)]
    if m.l < 2: [m.box(x - .14, x + .14, 5, 5.03, 0, H, '#a8a398') for x in (-4.36, 4.36)]; [m.box(-4.5, 4.5, 5, 5.04, z, z + .28, '#a8a398') for z in (2.85, 5.75)]
    if m.l == 0: [m.bar((x + a, y + b, H + 1.3), (x + a, y + b, H + 2.3), .015, '#6b4a3a', 3) for x in (-4.3, 0, 4.3) for y in (-4.8, 4.8) for a, b in ((-.1, -.1), (.1, .1), (.1, -.1))]
    tank(m, 2, -2, H + .25, '#2e3236', .6, 1.3)


@model('an', 'fr_an_bodega', 11, 9, 2, 'shop', ANT + ['#e9a27c', '#a8cfc2'], True)
def _(m): S = st(**{**AN, 'ground': 3.2, 'awn': ('#c8463a', '#f2d98a'), 'shop': '#8a3a30'}); H, F = body(m, 11, 9, S, ['sd', 'wbw'], '', ['dw', 'ww'], party=True); gable(m, 11, 9, H, .42, S, .6, 'x', '#b0623f', endover=.12)


@model('an', 'fr_an_hospedaje', 18, 11, 3, 'town', ANT)
def _(m): S = st(**{**AN, 'ground': 3.3, 'awn': None, 'base': '#9a8a70', 'shop': '#6b4a33', 'door': '#6b4a33', 'frame': '#6b4a33', 'railc': '#6b4a33'}); H, F = body(m, 18, 11, S, ['sDs', 'bwbwb', 'wbwbw'], ['.w', 'ww', 'ww'], ['wdww', 'wwww', 'wwww']); hip(m, 18, 11, H, .4, .7, '#b0623f'); tank(m, -4, -5.0, H, '#2e3236')


# ================================================================ Colombia's coffee country: white walls, bright wood, deep galleries
COT = ['#ffffff', '#fdf3df', '#f2f2ec']
CO = st(wall='#f6f2e8', cell='plaster', fx=1, sur='#b8382c', surW=.16, sill='#b8382c', frame='#f2c230', bars=(2, 3), door='#b8382c', barn='#2f6a9a', base='#b8382c', baseH=.9, rail='wood', railc='#b8382c', fh=3.0, tall=(1.1, 2.2, .06))


@model('co', 'fr_co_finca', 16, 11, 1, tints=COT, w=1.2)
def _(m): H, F = body(m, 14, 7.5, CO, ['tdwdt'], ['w.'], ['wdw'], y=-1.2); hip(m, 14, 7.5, H, .5, .3, '#b0623f', y=-1.2); veranda(m, -7.6, 7.6, 2.55, 2.2, 2.45, .65, 7, '#b0623f', '#b8382c', '#8a5a40', None, ('wood', '#b8382c'), fx=0, cell='pantile', fz=.35, pw=.16); pots(m, (-6, -2.2, 2.2, 6), 4.3, .35)


@model('co', 'fr_co_pueblo', 11, 10, 2, 'town', COT + ['#f7dca0', '#bfe0d2'], True, 1.3)
def _(m): S = st(**{**CO, 'sur': '#2f7a5a', 'sill': '#2f7a5a', 'door': '#2f7a5a', 'base': '#2f7a5a', 'railc': '#c8463a', 'frame': '#f6f2e8'}); H, F = body(m, 11, 10, S, ['dwD', 'B'], ['.', 'w'], ['wd', 'ww'], party=True); gable(m, 11, 10, H, .45, S, 1.2, 'x', '#b0623f', endover=.1)


# ================================================================ City blocks [18 Dec 2026]: towers, wide blocks, narrow plots, corners
def corner(st_, name, W, D, floors, cls, tints, w=1.):
    """A corner house and its mirror image: the cut corner (and the side street) on the right ('R', +X) or the left."""
    def deco(fn):
        for h, f in (('R', fn), ('L', flip(fn))): SETS.setdefault(st_, {})[name + '_' + h.lower()] = f; META[name + '_' + h.lower()] = dict(set=st_, size=[W, D], floors=floors, cls=cls, tints=list(tints), row=True, w=w, corner=h)
        return fn
    return deco


SYT = ['#ffffff', '#f2dfc2', '#e6ddd6', '#e8cdb4', '#d6dadb']
SAND = st(wall='#d0b384', cell='sandstone', fx=1, fh=3.6, ground=4.8, win=(1.5, 2.1, .8), frame='#4a3f34', bars=(1, 2), sur='#dcc59c', surW=.2, sill='#dcc59c', cornice='#dcc59c', string='#dcc59c', shop='#2b3236', door='#3a2e26', base='#a08a66', rev=.35, curtain=.3, awn=('#1f3f5a', '#1f3f5a'))
CONC = st(wall='#c9c4ba', cell='none', fx=1, fh=3.4, ground=4.8, frame='#33393d', shop='#2b3236', door='#2b3236', sur=None, sill=None, base=None, rev=.35, curtain=0, rail='glass', railc='#4a5358')


@model('sydney', 'fr_sy_glass', 24, 22, 14, 'tower', ['#ffffff', '#e9e2d4', '#cfd8dc'], True, 1.2)
def _(m): tower(m, 24, 22, 14, st(**{**CONC, 'wall': '#aeb9bd'}), (8, 7), 3.5, base=SAND, pier=.22, span=.75, glass='#4f7384', deep=.18)


@model('sydney', 'fr_sy_grid', 22, 20, 19, 'tower', SYT, True, 1.2)
def _(m): tower(m, 22, 20, 19, CONC, (7, 6), 3.4, base=CONC, pier=.7, span=1.1, glass='#4d6470', deep=.45)


@model('sydney', 'fr_sy_fins', 26, 24, 26, 'tower', ['#ffffff', '#d8e2e6', '#e6d8c4'], True, 1.)
def _(m): tower(m, 26, 24, 26, st(**{**CONC, 'wall': '#8fa0a6'}), (8, 7), 3.5, base=st(**{**CONC, 'wall': '#d6d0c4'}), pier=.3, span=.55, glass='#3f6274', deep=.5, crown=4)


@model('sydney', 'fr_sy_flats', 24, 18, 10, 'tower', ['#ffffff', '#f0dcc0', '#d9e2e0', '#e6c9b6', '#cfd4d6'], True, 1.2)
def _(m): tower(m, 24, 17, 10, st(**{**CONC, 'wall': '#e4ddd0'}), (6, 4), 3.1, base=st(**{**AU, 'cell': 'brick', 'wall': '#a5644a', 'ground': 4.2, 'shop': '#2b3236', 'lintel': None, 'awn': None}), pier=.6, span=.5, glass='#566a74', deep=.2, balc=1.5, setb=1.7)


@model('sydney', 'fr_sy_deco', 20, 18, 9, 'town', ['#ffffff', '#f4ddd0', '#e9e2d4', '#e6c9b6'], True, 1.2)
def _(m):
    S = st(**{**SAND, 'wall': '#c98f68', 'cell': 'brick', 'fh': 3.5}); H, F = body(m, 20, 18, dict(S, cornice=None), ['sDs', 'wwwwwww'], ['.ww', 'wwww'], ['wdwww', 'wwwww'], party=True); G = st(**{**CONC, 'wall': '#c98f68', 'cell': 'brick', 'frame': '#3a3f43'})
    for i, A in enumerate(faces(m, rect(19.6, 17.6))): h = gridwall(A, G, H, 7, (7, 6)[i % 2], 3.5, pier=1.15, span=1.2, glass='#5a6a70', deep=.4)
    z = lid(m, rect(19.6, 17.6), H + h, par=1.1, S=G, cap='#e2cda6'); m.l < 2 and [m.box(x - .6, x + .6, 8.7, 9.4, H, z + 1.4, '#e2cda6', 'sandstone' if m.l == 0 else 0, 1) for x in (-5.6, 0, 5.6)]; m.box(-4, 4, -5, 3, z - 1, z + 2, '#b98a6a', 0, 1)


@model('sydney', 'fr_sy_warehouse', 30, 20, 5, 'town', ['#ffffff', '#e9c9b8', '#d8b2a0', '#f5dcc8'], True, 1.2)
def _(m):
    S = st(**{**AU, 'fh': 3.7, 'ground': 4.2, 'win': (1.6, 2.2, .75), 'bars': (3, 3), 'rev': .35, 'cornice': '#d2bf98', 'string': '#d2bf98', 'shop': '#2f3b36', 'base': '#b9a37c', 'curtain': .1, 'rail': 'iron'}); H, F = body(m, 30, 20, S, ['sdsDs', *['wwwwwwww'] * 4], ['ww.ww', *['wwwww'] * 4], ['wgwgww', *['wwwwwww'] * 4], party=True); flat(m, 30, 20, H, S, .9, cap='#d2bf98')
    m.l < 2 and [m.box(x - .35, x + .35, 10, 10.3, 0, H - .4, S['wall'], 'brick' if m.l == 0 else 0, 1) for x in (-15 + .4, -7.4, 0, 7.4, 14.6)]; [gable(m, 7.2, 18, H + .2, .35, S, .1, 'y', IRON, 0, 4, x=x, ridge=False) for x in (-9.5, 0, 9.5)]


@model('sydney', 'fr_sy_row', 5.4, 13, 2, 'house', ['#ffffff', '#f0dcc0', '#d9e2e0', '#e6c9b6', '#d6d2c8', '#b9c7cc'], True, 1.4)
def _(m):
    S = st(**{**AU, 'wall': '#e9e0cc', 'cell': 'plaster', 'fh': 3.5, 'sur': '#fbf7ec', 'lintel': None, 'tall': (1.15, 2.5, .05), 'win': (1.2, 1.9, .65)}); H, F = body(m, 5.4, 11, S, ['dw', 'tt'], '', ['dw', 'ww'], y=-1, party=True)
    m.box(-2.7, 2.7, 4.2, 4.55, H, H + 1.2, S['wall'], 'plaster', 1); m.box(-2.75, 2.75, 4.1, 4.75, H + 1.1, H + 1.3, WH); shed(m, 5.3, 10.8, H - .3, .9, S, 0, IRON, 0, 4, y=-1.1); chimney(m, 2.2, -1, H, H + 2.6, '#a5654a', .7)
    for x in (-2.7, 2.7): m.box(x - .14, x + .14, 4.1, 6.4, -.8, H + 1.6, S['wall'], 'plaster', 1); m.l < 2 and m.ball((x, 5.1, H + 1.8), .22, WH)
    veranda(m, -2.5, 2.5, 4.5, 1.8, H - .5, .4, 3, IRON, WH, '#cfc6b4', WH, ('lace', WH), fz=3.5); veranda(m, -2.5, 2.5, 4.5, 1.8, 3.1, .2, 2, '#cfc6b4', WH, '#b8b0a0', WH, None, fx=0, fz=.2)


@model('sydney', 'fr_sy_narrow', 9, 15, 4, 'town', SYT + ['#e9b79a'], True, 1.3)
def _(m):
    S = st(**{**SAND, 'wall': '#b87252', 'cell': 'brick', 'ground': 4.3, 'fh': 3.5, 'tall': (1.2, 2.4, .1)}); H, F = body(m, 9, 15, S, ['sd', 'wtw', 'www', 'www'], '', ['dw', 'ww', 'ww', 'ww'], party=True); z = flat(m, 9, 15, H, S, 1.1, cap='#dcc59c'); m.l < 2 and (m.quad([(-2.6, 7.5, z), (2.6, 7.5, z), (0, 7.5, z + 1.3)], (0, 1, 0), '#dcc59c'), m.quad([(-2.6, 7.2, z), (2.6, 7.2, z), (0, 7.2, z + 1.3)], (0, -1, 0), '#dcc59c'))


@model('sydney', 'fr_sy_slim', 13, 18, 9, 'town', SYT, True, 1.3)
def _(m):
    S = st(**{**SAND, 'wall': '#d6c8ae', 'fh': 3.5}); H, F = body(m, 13, 18, dict(S, cornice=None), ['sD', 'wwww'], '', ['dw', 'www'], party=True)
    for i, A in enumerate(faces(m, rect(12.7, 17.7))): h = gridwall(A, st(**{**S, 'frame': '#3a3f43'}), H, 7, (4, 5)[i % 2], 3.5, pier=.9, span=1.1, glass='#566a72', deep=.35)
    lid(m, rect(12.7, 17.7), H + h, par=1.1, S=S, cap='#dcc59c'); m.box(-3, 3, -5, 2, H + h - .5, H + h + 2.6, '#b9a98c', 0, 1)


@corner('sydney', 'fr_sy_corner', 17, 15, 3, 'town', SYT, 1.3)
def _(m):
    S = st(**{**SAND, 'ground': 4.2, 'fh': 3.5, 'tall': (1.2, 2.5, .05), 'railc': '#2b2c2e', 'awn': ('#7a2a2e', '#7a2a2e')}); H, P, F = cbody(m, 17, 15, 3.4, S, ['sds', 'wwwww', 'wwwww'], ['D', 'b', 'w'], ['sw', 'wwww', 'wwww'], ['wdw', 'wwww', 'wwww']); z = lid(m, P, H, par=1.1, S=S, cap='#dcc59c'); A = F[1]; A.bx(.3, A.L - .3, z, z + 1.1, -.3, .05, S['wall'], 'sandstone', 1, True); m.box(-5, 0, -4, 1, H, H + 2.2, '#b9a37c')


@corner('sydney', 'fr_sy_cornerblock', 22, 20, 8, 'town', SYT, 1.2)
def _(m):
    H, P, F = cbody(m, 22, 20, 4, dict(SAND, cornice=None), ['sDs', 'wwwwww'], ['D', 'W'], ['sws', 'wwwww'], ['wdww', 'wwwww'])
    for A, nb in zip(F, (6, 2, 5, 6, 5)): h = gridwall(A, SAND, H, 6, nb, 3.6, pier=1.2, span=1.15, glass='#56666c', deep=.4)
    z = lid(m, P, H + h, par=1.3, S=SAND, cap='#dcc59c'); m.l < 2 and [A.bx(-.2, A.L + .2, H + h - .2, H + h + .25, .3, .75, '#dcc59c') for A in F[:3]]; m.box(-6, 2, -6, 2, z - 1.2, z + 2, '#b9a37c')


# Tokyo: office towers, a wide department store, a corner with its signs
JC = st(wall='#cfccc4', cell='none', fx=1, fh=3.5, ground=4.6, frame='#3a3f43', shop='#2b3033', door='#2b3033', sur=None, sill=None, base=None, curtain=0, rail='glass', railc='#4a5358')
JCT = ['#ffffff', '#e6ddd0', '#cfd8dc', '#d9c8bc', '#c4c8c6']


@model('tokyo', 'fr_to_office', 22, 20, 12, 'tower', JCT, True, 1.3)
def _(m): tower(m, 22, 20, 12, JC, (7, 6), 3.6, base=JC, pier=.35, span=1.0, glass='#4f6a78', deep=.22, setb=.5)


@model('tokyo', 'fr_to_glass', 26, 22, 18, 'tower', ['#ffffff', '#d8e2e6', '#e2ddd0'], True, 1.)
def _(m): tower(m, 26, 22, 18, st(**{**JC, 'wall': '#9aa6ab'}), (9, 7), 3.7, base=st(**{**JC, 'wall': '#b4aea2'}), pier=.16, span=.6, glass='#456a7c', deep=.16, setb=1, crown=3.4)


@model('tokyo', 'fr_to_depato', 32, 22, 8, 'town', ['#ffffff', '#f2e6d2', '#e6d2c2', '#dfe2e2'], True, 1.1)
def _(m):
    S = st(**{**JC, 'wall': '#e2dacb', 'cell': 'sandstone', 'ground': 4.8}); z = tower(m, 32, 22, 8, S, (10, 6), 3.8, base=S, pier=.9, span=1.7, glass='#5f727a', deep=.4, setb=.3)
    m.l < 2 and [(m.box(x - .55, x + .55, 10.9, 12.2, 9, 25, c), m.l == 0 and [m.box(x - .57, x + .57, 11.2, 11.9, 10 + i * 2, 11.4 + i * 2, '#f7f3e8') for i in range(7)]) for x, c in ((-15.2, '#b8322a'), (15.2, '#2f5fa8'))]; m.box(-9, 9, 10.9, 11.3, 27.2, 30.2, '#c23b30'); m.l < 2 and [m.box(-7.4 + i * 3, -5.4 + i * 3, 11.3, 11.36, 27.9, 29.5, '#f7f3e8') for i in range(5)]


@corner('tokyo', 'fr_to_kado', 16, 15, 8, 'town', JCT, 1.2)
def _(m):
    S = st(**{**JC, 'wall': '#ded6c8', 'ground': 4.2, 'cell': 'plaster'}); P = cutrect(16, 15, 3.5); H, P, F = cbody(m, 16, 15, 3.5, S, ['sD'], ['D'], ['sw'], ['wdw'])
    for A, nb in zip(F, (4, 1, 4, 4, 4)): h = gridwall(A, S, H, 7, nb, 3.4, pier=.6, span=1.15, glass='#54707c', deep=.3)
    z = lid(m, P, H + h, par=1, S=S); tank(m, -3, -3, H + h, '#d8d8d2', 1.2, 2.2); A = F[1]; m.l < 2 and [(A.bx(.5, A.L - .5, z0, z0 + 2.4, .32, .7, c), m.l == 0 and A.q(.9, A.L - .9, z0 + .5, z0 + 1.9, .72, '#f7f3e8')) for z0, c in ((8, '#b8322a'), (15, '#2f5fa8'), (21, '#e2b83c'))]


# Japan: the narrow house of the old streets
@model('jp', 'fr_jp_nagaya', 4.6, 11, 2, 'house', JPT, True, 1.5)
def _(m):
    S = st(**{**JP, 'wall': '#ddd2ba', 'fh': 2.9, 'wide': (2.6, 1.5, .7)}); H, F = body(m, 4.55, 10, S, ['dw', 'W'], '', ['d', 'w'], y=-.5, H=5.2, party=True); gable(m, 4.55, 10, 5.2, .45, S, .6, 'x', KAW, 'pantile', y=-.5, endover=.04); skirt(m, 4.55, 10, 2.75, 1.0, y=-.5, sides='f'); Fr = Face(m, (-2.275, 4.5, 0), (1, 0, 0), (0, 1, 0), 4.55)
    m.l == 0 and [Fr.q(.75 + i * .14, .8 + i * .14, 3.4, 5.0, .05, JW) for i in range(22)]; m.l == 0 and ([Fr.q(2.3 + i * .16, 2.36 + i * .16, .3, 2.4, .05, JW) for i in range(13)], ac(m, -1.6, -5.85, 3), m.bar((2.0, 5.0, 0), (2.0, 5.0, .4), .2, '#6b5a4a', 7), m.ball((2.0, 5.0, .65), .3, '#4f7a3a'))


# Paris: the narrow house, the corner
@model('paris', 'fr_pa_etroit', 6.5, 11, 5, 'town', ['#ffffff', '#f4ead6', '#e6dccb', '#f3ddc2'], True, 1.2)
def _(m): S = st(**{**PA, 'cell': 'plaster', 'wall': '#eadfc9', 'shut': '#d8d2c4', 'fh': 2.95, 'ground': 3.7, 'shop': '#5b2a24', 'awn': ('#7a2430', '#7a2430'), 'archDoor': False}); H, F = body(m, 6.5, 11, S, ['s', 'ww', 'ww', 'ww', 'ww'], '', ['dw', 'ww', 'ww', 'ww', 'ww'], party=True); gable(m, 6.5, 11, H, .8, S, .2, 'x', '#8f999e', 0, 4, endover=.04, ridge=False); dormer(m, 0, 4.8, H + .3, 1.5, 1.3, st(**{**S, 'shut': None}), '#8f999e', 0, fx=4); chimney(m, 2.8, 0, H + 3, H + 6, '#c7b79d', .8, 'plaster')


@corner('paris', 'fr_pa_coin', 18, 16, 6, 'town', PAT, 1.4)
def _(m):
    H, P, F = cbody(m, 18, 16, 3.6, PA, ['sDs', 'wwwww', 'B', 'wwwww', 'wwwww', 'B'], ['D', 'b', 't', 'b', 'b', 't'], ['sw', 'wwww', 'B', 'wwww', 'wwww', 'B'], ['wdw', *['wwww'] * 5]); z = capped(m, P, H, 2.6, .9, '#5d6870', 'slate', .1, .9, '#8f999e', 0)
    if m.l < 2:
        for A, n in zip(F[:3], (4, 1, 3)):
            for i in range(n): u = A.L * (i + .5) / n; m.pane += 1; A.bx(u - .7, u + .7, H + .15, H + 2, -1.1, -.05, '#d9d2c2'); A.q(u - .45, u + .45, H + .4, H + 1.75, -.03, GLASS, 0, 8 + m.pane * 31 % 240, 255); A.bx(u - .8, u + .8, H + 2, H + 2.14, -1.2, .06, '#8f999e')
    [m.box(x - .3, x + .3, -2, 1.5, H + 2, H + 4.9, '#c7b79d', 'plaster' if m.l == 0 else 0) for x in (-7.5, 3)]


# Madrid: the wide block of the Gran Vía, the corner with its turret
@model('madrid', 'fr_md_granvia', 27, 20, 8, 'town', MDT, True, 1.3)
def _(m):
    S = st(**{**MD, 'wall': '#e6d8be', 'cell': 'sandstone', 'ground': 5, 'shop': '#2b2420'}); H, F = body(m, 27, 20, dict(S, cornice=None), ['sDss', 'bwbbbwb'], ['.ww', 'wwww'], ['wwdww', 'wwwwww'], party=True)
    for i, A in enumerate(faces(m, rect(26.7, 19.7))): h = gridwall(A, st(**{**S, 'frame': '#5a4a3a'}), H, 6, (8, 6)[i % 2], 3.4, pier=1.25, span=1.15, glass='#5a6a70', deep=.4, balc=0)
    z = lid(m, rect(26.7, 19.7), H + h, par=1.2, S=S, cap='#f4ecda'); m.l < 2 and m.box(-13.9, 13.9, 9.6, 10.9, H + h - .3, H + h + .2, '#f4ecda'); Fr = Face(m, (-13.35, 9.85, 0), (1, 0, 0), (0, 1, 0), 26.7)
    m.l < 2 and [balcony(Fr, dict(S, slab='#f4ecda'), a, b, H + f * 3.4 + 1.0, 1.2) for f in (0, 2, 5) for a, b in ((3.6, 9.8), (16.9, 23.1))]; m.box(-5, 5, -2, 6, z - 1.2, z + 3, S['wall'], 0, 1); m.l < 2 and capped(m, rect(10, 8, 0, 2), z + 3, 1.4, 2.5, TILE, 'pantile', .4, .6)


@corner('madrid', 'fr_md_esquina', 19, 17, 6, 'town', MDT, 1.4)
def _(m):
    H, P, F = cbody(m, 19, 17, 4, MD, ['sDs', 'bbbbb', 'bwbwb', 'bwbwb', 'bwbwb', 'wwwww'], ['D', 'B', 'B', 'B', 'B', 't'], ['sw', 'bbbb', 'bwwb', 'bwwb', 'bwwb', 'wwww'], ['wdw', *['wwww'] * 5]); z = capped(m, P, H, 1.6, 4, TILE, 'pantile', .6, .5); c = (9.5 - 2.6, 8.5 - 2.6); n = 10 if m.l == 0 else 6
    m.bar((*c, H - .5), (*c, H + 4.2), 2.2, '#f4ecda', n); R = 2.5; [m.quad([(c[0] + R * math.cos(2 * math.pi * i / n), c[1] + R * math.sin(2 * math.pi * i / n), H + 4.2), (c[0] + R * math.cos(2 * math.pi * (i + 1) / n), c[1] + R * math.sin(2 * math.pi * (i + 1) / n), H + 4.2), (*c, H + 7.4)], (math.cos(2 * math.pi * (i + .5) / n), math.sin(2 * math.pi * (i + .5) / n), .7), '#5d6870', 'slate') for i in range(n)]
    if m.l < 2: A = F[1]; [A.q(u - .45, u + .45, H + 1, H + 3.2, .62, GLASS, 0, 40 + int(u * 20), 255) for u in (A.L / 2,)]


# Athens: the corner block, a wider block; Greece: the narrow house
@model('athens', 'fr_at_polykatoikia', 24, 16, 6, 'town', ['#ffffff', '#f4ecd8', '#eae2d6', '#f2e0c2', '#e2dcd2'], True, 1.3)
def _(m):
    S = st(**{**GR, 'shut': None, 'fh': 3.0, 'ground': 4.0, 'rail': 'solid', 'railc': '#f4efe2', 'shop': '#54606a', 'awn': ('#2f5f7a', '#f0ead8'), 'frame': '#8a6b4a', 'bars': (2, 1), 'sur': None}); H, F = body(m, 24, 16, S, ['sDss', *['B'] * 5], ['.w', *['www'] * 5], ['wdww', *['wwwwww'] * 5], party=True); flat(m, 24, 16, H, S, .5); m.box(-8, 8, -6, 4, H, H + 2.9, S['wall'], 'plaster' if m.l == 0 else 0, 1); m.box(-8.6, 8.6, -6.6, 5.6, H + 2.9, H + 3.1, '#e2ddd0'); [tank(m, x, -4, H, '#d8d8d2', .4, .9) for x in (-10, 10)]
    if m.l < 2: [(m.quad([(x, 8.1, z + 2.8), (x + 4, 8.1, z + 2.8), (x + 4, 9.8, z + 1.7), (x, 9.8, z + 1.7)], (0, 1, 1), c), m.quad([(x, 8.08, z + 2.78), (x + 4, 8.08, z + 2.78), (x + 4, 9.78, z + 1.68), (x, 9.78, z + 1.68)], (0, -1, -1), shade(c, .7))) for x, z, c in ((-11, 4, '#d9b06a'), (3, 4, '#5f8a6a'), (-3, 7, '#d9b06a'), (6, 10, '#c98a4a'), (-10, 13, '#5f8a6a'), (1, 13, '#d9b06a'))]


@corner('athens', 'fr_at_gonia', 17, 15, 5, 'town', ['#ffffff', '#f4ecd8', '#eae2d6', '#f2e0c2'], 1.3)
def _(m):
    S = st(**{**GR, 'shut': None, 'fh': 3.0, 'ground': 4.0, 'rail': 'solid', 'railc': '#f4efe2', 'shop': '#54606a', 'awn': ('#b8593a', '#f0ead8'), 'frame': '#8a6b4a', 'bars': (2, 1), 'sur': None}); H, P, F = cbody(m, 17, 15, 3, S, ['sd', *['B'] * 4], ['D', *['B'] * 4], ['sw', *['B'] * 4], ['wdw', *['wwww'] * 4]); lid(m, P, H, par=.5, S=S); m.box(-5, 2, -5, 1, H, H + 2.8, S['wall'], 'plaster' if m.l == 0 else 0, 1); tank(m, 4, -4, H, '#d8d8d2', .4, .9)


@model('gr', 'fr_gr_steno', 5.4, 9, 2, tints=GRT, row=True, w=1.4)
def _(m): H, F = body(m, 5.4, 9, GR, ['dw', 'b'], ['.', '.w'], ['wd', 'ww'], party=True); gable(m, 5.4, 9, H, .36, GR, .4, 'x', TILE, endover=.06); pots(m, (-2.3, .2), 4.9); m.l == 0 and ac(m, 1.9, 4.5, H - .9)


# Italy: the narrow house, the palazzo, the corner
@model('it', 'fr_it_stretta', 5, 9, 3, 'house', ITT, True, 1.5)
def _(m): H, F = body(m, 5, 9, IT, ['d', 'ww', 'w'], '', ['d', 'w', 'w'], party=True); gable(m, 5, 9, H, .34, IT, .45, 'x', TILE, endover=.05); pipe(m, 2.35, 4.56, H); pots(m, (-1.6, 1.5), 4.9)


@model('it', 'fr_it_palazzo', 25, 15, 4, 'town', ['#ffffff', '#f0dcc0', '#e6c4a0', '#f2d9b8'], True, 1.2)
def _(m): S = st(**{**IT, 'wall': '#dcc09a', 'shut': None, 'cell': 'sandstone', 'fh': 4.0, 'ground': 4.6, 'win': (1.3, 2.1, .9), 'wide': (2.3, 3.2, .2), 'sur': '#e9d8b8', 'surW': .24, 'string': '#e9d8b8', 'cornice': '#e9d8b8', 'base': '#b59c78', 'curtain': .4}); H, F = body(m, 25, 15, S, ['AADAA', 'wwwwwww', 'wwwwwww', 'wwwwwww'], ['.w', *['ww'] * 3], ['wdww', *['wwwww'] * 3], party=True); hip(m, 25, 15, H, .33, .9, TILE); m.l < 2 and m.box(-1.6, 1.6, 7.5, 7.7, 4.6, 4.9, '#e9d8b8')


@corner('it', 'fr_it_angolo', 12, 12, 3, 'town', ITT, 1.3)
def _(m): S = st(**{**IT, 'shop': '#5b4030', 'awn': ('#8a5a36', '#8a5a36'), 'ground': 3.6}); H, P, F = cbody(m, 12, 12, 2.2, S, ['sd', 'www', 'www'], ['w', 't', 'w'], ['ww', 'www', 'www'], ['wd', 'ww', 'ww']); capped(m, P, H, 1.1, 2.8, TILE, 'pantile', .5, .5); chimney(m, -3, -2, H + 1, H + 2.6, '#c9a98a', .6, 'plaster')


# France: the narrow house and the corner café; Morocco and the Andes: the narrow house
@model('fr', 'fr_fr_etroite', 5.2, 9, 2, tints=FRT, row=True, w=1.4)
def _(m): S = st(**{**FR}); H, F = body(m, 5.2, 9, S, ['dw', 'ww'], '', ['d', 'w'], party=True); gable(m, 5.2, 9, H, .5, S, .35, 'x', TILE, endover=.05); chimney(m, 2.1, 0, H + 1.4, H + 3.3)


@corner('fr', 'fr_fr_cafe', 12, 11, 3, 'shop', FRT, 1.2)
def _(m): S = st(**{**FR, 'shop': '#7a2a2e', 'awn': ('#8a2430', '#f2ead8'), 'ground': 3.5}); H, P, F = cbody(m, 12, 11, 2.4, S, ['s', 'www', 'www'], ['D', 't', 'w'], ['sw', 'www', 'www'], ['dw', 'ww', 'ww']); capped(m, P, H, 1.6, 2.6, TILE, 'pantile', .35, .5); chimney(m, -3.5, -2, H + 1.2, H + 3.4)


@model('ma', 'fr_ma_zanqa', 5.4, 9, 2, tints=MAT, row=True, w=1.4)
def _(m): H, F = body(m, 5.4, 9, MA, ['dw', 'ww'], '', ['d', 'w'], party=True); flat(m, 5.4, 9, H, MA, .7, '#b88462'); m.l < 2 and m.box(-2.7, 2.7, 4.5, 4.6, H - .15, H + .05, '#efe0c6'); dish(m, 1, -2, H)


@corner('ma', 'fr_ma_rokn', 15, 13, 3, 'town', MAT, 1.2)
def _(m): S = st(**{**MA, 'ground': 3.8, 'shop': '#3f6f7a', 'awn': ('#e8d9b0', '#b8593a'), 'string': '#efe0c6', 'cornice': '#efe0c6', 'rail': 'solid', 'railc': '#d89c78', 'curtain': .5}); H, P, F = cbody(m, 15, 13, 2.8, S, ['sds', 'bwwb', 'bwwb'], ['D', 't', 't'], ['sw', 'www', 'www'], ['wdw', 'www', 'www']); lid(m, P, H, '#b88462', .9, S); dish(m, -3, 0, H)


@model('an', 'fr_an_angosta', 5.5, 8, 2, tints=ANT, row=True, w=1.4)
def _(m): S = st(**{**AN}); H, F = body(m, 5.5, 8, S, ['dw', 'ww'], '', ['d', 'w'], party=True); flat(m, 5.5, 8, H, S, .3); m.l == 0 and [m.bar((x, y, H), (x, y, H + .9), .05, '#7a5a44', 4) for x in (-2.4, 2.4) for y in (-3.6, 3.6)]


# ---------------------------------------------------------------- build
def build(names):
    keep = {}
    js = os.path.join(ROOT, 'js/world/toolbox/city/front-models.js')
    if os.path.exists(js): t = open(js).read(); keep = json.loads(t[t.index('= {') + 2:t.rindex(';')])
    for s in names or SETS:
        stats = export(f'models/fronts/{s}.json', {n: f for n, f in SETS[s].items() if META[n].get('corner') != 'L'}, 'tools/blender/fronts/fronts.py')
        for n in SETS[s]:   # (a left corner is the right one mirrored: the game does that, the file has one)
            if META[n].get('corner') == 'L': stats[n] = stats[n[:-2] + '_r']; META[n]['mirror'] = n[:-2] + '_r'
        for n in [k for k, v in keep.items() if v['set'] == s]: del keep[n]
        for n, (tri, h) in stats.items(): keep[n] = {**META[n], 'h': h, 'tri': tri}
    order = [n for s in SETS for n in SETS[s] if n in keep]
    open(js, 'w').write('// Generated by tools/blender/fronts/fronts.py — the regions’ front-row houses: the set (models/fronts/<set>.json), the plan’s size (m: along the\n// road, deep), floors, kind, colours (a house takes one; the walls only), row (stands wall to wall), w (how often), height, triangles by distance.\nexport const FRONT_MODELS = {\n' + ',\n'.join(f'  {json.dumps(n)}: {json.dumps(keep[n])}' for n in order) + '\n};\n')


def sheet(names):
    """A look at the sets without the game: every model of a set in a row, lit by a sun (Cycles)."""
    for s in names or SETS:
        bpy.ops.wm.read_factory_settings(use_empty=True); x = 0; sc = bpy.context.scene; mat = bpy.data.materials.new('v'); mat.use_nodes = True; nt = mat.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(a.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Base Color']); tw = 0; ms = list(SETS[s].items())
        for i, (n, fn) in enumerate(ms):
            m = M(0, sum(map(ord, n))); fn(m); W, D = META[n]['size']; x += W / 2 + 1.5; t = rgb((META[n]['tints'] or ['#ffffff'])[i % max(1, len(META[n]['tints']))]); vs, fs, cs = [], [], []
            for p, nn, c, cell, fx, st_ in m.f: k = len(vs); vs += [(q.x + x, q.y, q.z) for q in p]; fs.append(range(k, k + len(p))); cc = tuple(u * v for u, v in zip(c, t)) if 1 <= fx <= 3 else c; cs += [(*cc, 1)] * len(p)
            me = bpy.data.meshes.new(n); me.from_pydata(vs, [], [list(f) for f in fs]); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); [setattr(at.data[k], 'color', c) for k, c in enumerate(cs)]; me.materials.append(mat); sc.collection.objects.link(bpy.data.objects.new(n, me)); x += W / 2 + 1.5
        pl = bpy.data.meshes.new('g'); pl.from_pydata([(-80, -80, 0), (x + 80, -80, 0), (x + 80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', pl))
        sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.5; so = bpy.data.objects.new('s', sun); so.rotation_euler = (.75, .5, 2.6); sc.collection.objects.link(so); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .72, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
        cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = x + 4; co = bpy.data.objects.new('c', cam); d = Vector((-.28, -1, -.28)).normalized(); co.location = Vector((x / 2, 0, 5)) - d * 120; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(co); sc.camera = co
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2; sc.render.resolution_x = 2200; sc.render.resolution_y = int(2200 * 24 / (x + 4)); sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.join(ROOT, f'out/fronts/{s}.png'); bpy.ops.render.render(write_still=True); print('sheet', s)


if __name__ == '__main__':
    a = sys.argv[1:]; (sheet if '--sheet' in a else build)([x for x in a if not x.startswith('--')])
