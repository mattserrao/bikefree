"""Weatherboard towns: the timber main streets of the new world and the north. [toolbox regions, 21 Dec 2026]
(owner: the toolbox's missing old towns — Norway, New Zealand, Australia's country towns, the US small town, Hawaii, Patagonia — built on one kit)

    python3.11 tools/blender/town/town_timber.py [wb]
        wb  a cottage behind its veranda, a two-storey house with its gable to the street, a false-front store, a country hotel with a balcony
            on posts, a fjord house (tall, steep, white corner boards), a timber church with its spire          → models/town/town-wb.json

The walls are painted boards (the wood surface, paint 1); doors and frames paint 2; iron roofs, posts and rails paint 3 (scene "oldTown.trims": the
pairs). Each region is a line in tools/old_town.py REGIONS: its paints and which of these houses. Axes and everything else: town.py.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import GLASS, GR, IR, O, PL, STONE, WD, ZN, body, door, glazing, house, lamp, pot, rows
from town_cape import pitched, sink, lace, stoep
from town_medi import shop
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_, TRIM = '#ffffff', '#f2efe6'


def boards(m, W, H, y=.01, step=.22, x0=None):
    """weatherboards: a thin shadowed lip every board up the front (near only)"""
    if m.l: return
    a = -W / 2 if x0 is None else x0
    for i in range(1, int(H / step)): z = i * step; m.box(a, a + W, y, y + .018, z - .012, z, '#d8d2c6', WD, skip='bu', paint=1)


def corners(m, W, H, y=0):
    """white corner boards and a fascia"""
    if m.l == 2: return
    for x in (-W / 2, W / 2 - .16): m.box(x, x + .16, y - .02, y + .05, 0, H, TRIM, WD, skip='b', paint=2)


def framed(m, o, y=0, panes=2):
    """a sash window in a plain painted frame"""
    m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, y - .02, y + .06, o.z - .12, o.z, TRIM, WD, skip='b', paint=2)
    m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, y - .02, y + .06, o.z1, o.z1 + .14, TRIM, WD, skip='b', paint=2)
    glazing(m, o, y, TRIM, panes if m.l == 0 else 1, 2, .7 if m.r.random() < .2 else 0)


def posts(m, x0, x1, y, z0, z1, n):
    for i in range(n + 1): x = x0 + .1 + (x1 - x0 - .2) * i / n; m.bar((x, y, z0), (x, y, z1), .07, W_, 4, paint=3, mat=WD)
    m.box(x0, x1, y - .06, y + .06, z1 - .16, z1, W_, WD, paint=3)


# ============================================================================================== wb
@kit('wb', 10.0, 5.6, 1, things=[['vasi', .4, 1.9]])
def cottage(m):
    """a weatherboard cottage: an iron roof, a veranda on posts, two sashes either side of the door"""
    W, H, D = 10.0, 3.3, 9; d = O(0, .3, 1.0, 2.2, d=.18); F = rows((-2.9, 2.9), .95, 1.1, 1.6, d=.14); body(m, W, H, D, [d] + F, W_, WD, 1); boards(m, W, H); corners(m, W, H)
    [framed(m, o) for o in F]; door(m, d, 0, W_, False, True, 2); pitched(m, W, H, D, W_, ZN, .35, 2.2, W_); stoep(m, W, 1.9, .3, 0, '#8a7a66'); sink(m, -W / 2, W / 2, 0, 2.0, 2.55, 3.05); posts(m, -W / 2, W / 2, 1.9, .3, 2.6, 4)
    T.chimney(m, 3.4, -D / 2, H + 2.0, .8)


@kit('wb', 8.6, 8.4, 2)
def gablehouse(m):
    """a two-storey house with its gable to the street, a bay below, a little porch"""
    W, H, D = 8.6, 5.8, 10; d = O(2.4, .3, 1.0, 2.2, d=.18); F = [O(-1.6, .9, 2.4, 1.6, d=.14)] + rows((-1.6, 2.2), 3.5, 1.0, 1.5, d=.14); body(m, W, H, D, [d] + F, W_, WD, 1); boards(m, W, H); corners(m, W, H)
    [framed(m, o, panes=3 if o.w > 2 else 2) for o in F]; door(m, d, 0, W_, False, True, 2)
    mid = -D / 2; h = 3.0
    for s in (-1, 1): m.face([(s * (W / 2 + .3), .3, H - .1), (s * (W / 2 + .3), -D - .3, H - .1), (0, -D - .3, H + h), (0, .3, H + h)], (s * h, 0, W / 2), W_, ZN, 3)
    m.face([(-W / 2, 0, H), (W / 2, 0, H), (0, 0, H + h)], (0, 1, 0), W_, WD, 1); m.l < 2 and m.box(-.5, .5, .0, .05, H + .7, H + 1.6, GLASS, IR, skip='b')
    sink(m, 1.4, 3.4, 0, 1.4, 2.5, 2.9); posts(m, 1.4, 3.4, 1.3, 0, 2.55, 1)


@kit('wb', 9.0, 7.0, 1, things=[['panca', -.3, 1.6]])
def falsefront(m):
    """a store with its false front: a square parapet higher than the roof, the name board, an awning on posts over the boardwalk"""
    W, H, D = 9.0, 4.2, 12; G = [O(-2.6, .2, 3.0, 2.5, d=.3), O(.6, .2, 1.2, 2.5, d=.28), O(3.0, .2, 2.2, 2.5, d=.3)]; body(m, W, 6.6, D, G, W_, WD, 1); boards(m, W, 6.6); corners(m, W, 6.6)
    shop(m, G[0], 0, .9); shop(m, G[2], 0, .9); door(m, G[1], 0, W_, False, True, 2); m.box(-W / 2, W / 2, 0, .12, 6.5, 6.7, TRIM, WD, skip='b', paint=2)
    m.box(-W / 2 + .6, W / 2 - .6, .02, .08, 4.6, 5.9, '#f2ece0', WD, skip='b', paint=2); m.face([(-W / 2, -.3, H), (W / 2, -.3, H), (W / 2, -D, H + 1.6), (-W / 2, -D, H + 1.6)], (0, .3, 1), W_, ZN, 3)
    m.box(-W / 2, W / 2, -.1, 2.6, -.25, .1, '#8a7258', WD, skip='bu'); sink(m, -W / 2, W / 2, 0, 2.5, 3.3, 3.7); posts(m, -W / 2, W / 2, 2.45, .1, 3.35, 3); lamp(m, -.1, 3.0, .5)


@kit('wb', 14.0, 9.2, 2, rare=.15, things=[['tavolini', -.3, 1.4]])
def hotel(m):
    """a country hotel on the corner: two floors, a balcony on posts the whole front, a hipped iron roof"""
    W, H, D = 14.0, 7.4, 12; G = [O(x, .2, 1.4 if i % 2 else 2.6, 2.6, d=.3) for i, x in enumerate((-5, -2.5, 0, 2.5, 5))]; F = rows((-5, -2.5, 0, 2.5, 5), 4.2, 1.0, 2.0, d=.15); body(m, W, H, D, G + F, W_, WD, 1); boards(m, W, H); corners(m, W, H)
    [shop(m, o, 0, .9) if o.w > 2 else door(m, o, 0, W_, False, True, 2) for o in G]; [framed(m, o) for o in F]
    m.box(-W / 2, W / 2, 0, 2.4, 3.55, 3.75, '#7a6650', WD, skip='b'); posts(m, -W / 2, W / 2, 2.3, .1, 3.6, 5); lace(m, -W / 2, W / 2, 2.3, 3.75, 6.6, 5, rail=True); sink(m, -W / 2, W / 2, 0, 2.5, 6.6, 7.1)
    for s in (-1, 1): m.face([(-W / 2 - .3, s * .3 if s > 0 else -D - .3, H), (W / 2 + .3, s * .3 if s > 0 else -D - .3, H), (W / 2 - 3, -D / 2, H + 2.4), (-W / 2 + 3, -D / 2, H + 2.4)], (0, s * 2.4, D / 2), W_, ZN, 3)
    for s in (-1, 1): m.face([(s * (W / 2 + .3), .3, H), (s * (W / 2 + .3), -D - .3, H), (s * (W / 2 - 3), -D / 2, H + 2.4)], (s, 0, 1), W_, ZN, 3)


@kit('wb', 7.6, 10.2, 2, rare=.1)
def fjordhus(m):
    """a fjord house: tall and narrow, a steep roof, white corner boards and frames on its red, ochre or white boards"""
    W, H, D = 7.6, 5.6, 9; d = O(0, .3, 1.0, 2.2, d=.18); F = rows((-2.2, 2.2), .95, .9, 1.4, d=.14) + rows((-2.2, 0, 2.2), 3.4, .9, 1.4, d=.14); body(m, W, H, D, [d] + F, W_, WD, 1); boards(m, W, H, step=.18); corners(m, W, H)
    [framed(m, o) for o in F]; door(m, d, 0, W_, False, True, 2); pitched(m, W, H, D, '#3a3c3e', ZN, .3, 4.0, W_); m.l < 2 and m.box(-W / 2 - .1, W / 2 + .1, .0, .08, H - .2, H, TRIM, WD, skip='b', paint=2)
    m.box(-.9, .9, 0, 1.4, -.3, .25, '#8a8478', GR, skip='bu'); T.chimney(m, 2.0, -D / 2, H + 3.6, .8)


@kit('wb', 8.0, 14.0, 1, rare=.35)
def kirke(m):
    """a timber church: a steep nave, a square bell tower over the door with its spire"""
    W, H, D = 8.0, 4.6, 16; d = O(0, .3, 1.4, 2.6, d=.25); F = []; body(m, W, H, D, [d], W_, WD, 1); boards(m, W, H); corners(m, W, H); door(m, d, 0, '#6b4a30', False, False, 0)
    pitched(m, W, H, D, '#4a4e52', ZN, .3, 4.2, W_)
    tw = 2.6; m.box(-tw / 2, tw / 2, -.1, tw - .1, 0, H + 4.6, W_, WD, skip='', paint=1); m.l < 2 and [m.box(-.35, .35, tw - .08, tw - .04, H + 3.0, H + 4.0, '#2a2622', IR, skip='b') for _ in (0,)]
    n = 8 if m.l == 0 else 4; top = H + 9.6; base = H + 4.6
    for i in range(4): a, b = i * math.pi / 2 + math.pi / 4, (i + 1) * math.pi / 2 + math.pi / 4; r = tw * .74; m.face([(math.cos(a) * r, tw / 2 - .1 + math.sin(a) * r, base), (math.cos(b) * r, tw / 2 - .1 + math.sin(b) * r, base), (0, tw / 2 - .1, top)], (math.cos((a + b) / 2), math.sin((a + b) / 2), .3), '#4a4e52', ZN, 3)
    m.bar((0, tw / 2 - .1, top), (0, tw / 2 - .1, top + .8), .03, '#2a2622', n)


NOTE = {'wb': 'Weatherboard towns'}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_timber.py')
