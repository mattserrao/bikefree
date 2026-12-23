"""Two city streets of their own [route audit, 23 Dec 2026]: Sydney's York Street and Paris's Rue Lepic, which had borrowed Barcelona's and Italy's houses.

    python3 tools/blender/town/town_metro.py [sy|mm]        → models/town/town-sy.json, town-mm.json

sy: honey sandstone (an office of the 1880s, cut arches), a brick woolstore, a painted Victorian shop row under a street awning hung on rods, a corner
    pub with two iron-lace verandahs, a plain concrete and glass block of the 1970s. mm: plastered houses of five and six floors with grey louvred
    shutters and a zinc roof, a small rail at every window, timber shop fronts; a café; a low old village house.
Paint: 1 the wall's, 2 the joinery, 3 the awnings (scene "oldTown.trims"). Axes and everything else: town.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import BR, GLASS, GR, IR, IRON, O, PL, SL, TI, WD, ZN, awning, body, door, downpipe, eaves, glazing, house, lamp, pot, rows, shutters, surround
from town_medi import mansard, shop
SETS = {}
W_, SAND, SAND2, CREAM, BRK, STEEL = '#ffffff', '#c9a46c', '#b58f5a', '#e6dcc6', '#8a4b38', '#4a5054'
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add


# ============================================================================================== sy
def course(m, W, z, h=.22, p=.12, col=SAND, mat=GR): m.l < 2 and m.box(-W / 2, W / 2, 0, p, z, z + h, col, mat, skip='b')


def parapet(m, W, H, D, col, mat, n, h=1.0, paint=0, pediment=None, name=False):
    """a cornice, a flat roof behind a wall with piers; pediment: a raised middle with a rounded head"""
    m.box(-W / 2 - .02, W / 2 + .02, 0, .5, H - .3, H, col, mat, skip='b', paint=paint); m.box(-W / 2, W / 2, 0, .3, H - .56, H - .3, col, mat, skip='b', paint=paint)
    m.l == 0 and [m.box(x - .07, x + .07, 0, .4, H - .78, H - .54, col, mat, skip='bt', paint=paint) for x in [-W / 2 + .3 + i * .6 for i in range(int((W - .3) / .6))]]
    m.box(-W / 2, W / 2, -.24, .06, H, H + h, col, mat, paint=paint, skip='u'); m.face([(-W / 2, 0, H + .1), (W / 2, 0, H + .1), (W / 2, -D, H + .1), (-W / 2, -D, H + .1)], (0, 0, 1), '#8d8a84', GR)
    if m.l < 2: [m.box(x - .2, x + .2, -.28, .12, H, H + h + .28, col, mat, skip='u', paint=paint) for x in [-W / 2 + .2 + (W - .4) * i / n for i in range(n + 1)]]
    if pediment:
        w = pediment; A = T.arc(w, .75, 8 if m.l == 0 else 4); m.face([(-w / 2, .1, H + h), *[(x, .1, H + h + .55 + y) for x, y in A], (w / 2, .1, H + h)], (0, 1, 0), col, mat, paint)
        m.face([(w / 2, -.24, H + h), *[(x, -.24, H + h + .55 + y) for x, y in A[::-1]], (-w / 2, -.24, H + h)], (0, -1, 0), col, mat, paint); m.l == 0 and m.box(-w * .3, w * .3, .1, .14, H + h + .2, H + h + .6, CREAM, GR, skip='b')


def sash(m, o, y=0, frame='#efe9da', lit=None):
    """a sash window: two panes high, one bar"""
    glazing(m, o, y, frame, 2, 1 if o.w < 1.3 else 2, (.8 if m.r.random() < .2 else 0) if lit is None else lit)


def streetawning(m, W, z=3.55, dp=2.5):
    """Sydney's awning: a flat steel canopy the length of the front, a deep painted fascia, hung on rods"""
    m.box(-W / 2 + .05, W / 2 - .05, .02, dp, z, z + .12, '#d8d4c8', IR, skip='b'); m.box(-W / 2 + .05, W / 2 - .05, dp, dp + .06, z - .16, z + .42, W_, IR, skip='b', paint=2)
    m.face([(-W / 2 + .05, .02, z - .01), (W / 2 - .05, .02, z - .01), (W / 2 - .05, dp, z - .01), (-W / 2 + .05, dp, z - .01)], (0, 0, -1), '#e9e4d6', IR)
    if m.l == 0:
        [m.bar((x, .02, z + 2.1), (x, dp - .15, z + .12), .018, IRON, 3) for x in [-W / 2 + .5 + (W - 1) * i / 3 for i in range(4)]]; n = round(W / .55)
        [m.box(-W * .36 + W * .72 * i / n, -W * .36 + W * .72 * i / n + .24, dp + .06, dp + .07, z + .02, z + .28, '#f0e8cf', glow=.12, skip='b') for i in range(n) if i % 6 != 4]
        [m.box(x - .3, x + .3, dp * .5 - .06, dp * .5 + .06, z - .05, z - .01, '#fff3da', glow=.8, skip='u') for x in (-W * .28, W * .28)]


@kit('sy', 12.6, 18.0, 4)
def sandstone(m):
    """an office of the 1880s: cut sandstone, arches at the street, paired round-headed windows between courses"""
    W, H, D = 12.6, 17.0, 12; X = (-4.4, -1.47, 1.47, 4.4); G = [O(x, .1 if i == 1 else .9, 1.9, 3.5 if i == 1 else 2.7, .95, d=.45) for i, x in enumerate(X)]; F = [o for z, h, r in ((5.1, 2.6, .6), (9.1, 2.4, 0), (12.9, 2.2, .6)) for o in rows(X, z, 1.35, h, rise=r, d=.34)]
    body(m, W, H, D, G + F, SAND, GR, 0, ground=(4.4, SAND2, BR if False else GR, 0))
    for i, o in enumerate(G): surround(m, o, 0, .28, .1, SAND, sill=i != 1, key=True); door(m, o, 0, W_, False, True, 2) if i == 1 else glazing(m, o, 0, '#4a3a2c', 2, 2, .7)
    for o in F: surround(m, o, 0, .2, .08, SAND2, key=o.rise > 0); sash(m, o)
    for z in (4.3, 8.3, 12.2): course(m, W, z, .3, .2)
    if m.l < 2: [m.box(s * (W / 2 - .28) - .28, s * (W / 2 - .28) + .28, 0, .12, 4.6, H - .56, SAND, GR, skip='bu') for s in (-1, 1)]
    parapet(m, W, H, D, SAND, GR, 4, 1.0, pediment=3.4); lamp(m, -2.95, 3.4, .7)


@kit('sy', 13.8, 20.2, 5)
def woolstore(m):
    """a brick warehouse: tall brick piers, wide low-arched windows in bands, a sandstone foot, a hoist beam"""
    W, H, D = 13.8, 19.2, 13; X = (-4.6, 0, 4.6); G = [O(x, .1, 2.9, 3.3, .5, d=.5) for x in X]; F = [O(x + q, 5.0 + 3.6 * f, 1.35, 2.3, .28, d=.32) for f in range(4) for x in X for q in (-.85, .85)]
    body(m, W, H, D, G + F, BRK, BR, 0, ground=(4.2, SAND2, GR, 0))
    for i, o in enumerate(G): surround(m, o, 0, .26, .06, SAND, sill=False, key=True); shop(m, o, 0, .9, i != 1) if o.rise == 0 else glazing(m, o, 0, '#23302c', 2, 3, .85, False)
    for o in F: m.l < 2 and m.box(o.x0 - .08, o.x1 + .08, -.02, .1, o.z - .14, o.z, SAND, GR, skip='b'); sash(m, o, frame='#d9d4c6')
    if m.l < 2: [m.box(x - .34, x + .34, 0, .2, 4.3, H - .56, '#94523d', BR, skip='bu') for x in (-W / 2 + .34, -2.3, 2.3, W / 2 - .34)]
    course(m, W, 4.15, .3, .24); parapet(m, W, H, D, BRK, BR, 3, 1.0)
    if m.l == 0: m.box(-.12, .12, 0, 1.3, H - 1.5, H - 1.25, STEEL, IR, skip='b'); m.bar((0, 1.15, H - 1.5), (0, 1.15, H - 2.5), .02, IRON, 3)


@kit('sy', 10.8, 13.6, 3, things=[['cestino', .46, 3.1]])
def victorian(m):
    """a painted shop row of the 1870s: two shops under the street awning, moulded windows, urns and a pediment"""
    W, H, D = 10.8, 12.2, 12; G = [O(-3.7, .12, 2.9, 2.85, d=.45), O(-1.25, .1, 1.1, 2.7, d=.4), O(1.25, .1, 1.1, 2.7, d=.4), O(3.7, .12, 2.9, 2.85, d=.45)]; X = (-4.0, -1.33, 1.33, 4.0); F = rows(X, 5.2, 1.15, 2.35, rise=.575, d=.26) + rows(X, 8.9, 1.1, 2.0, d=.26)
    body(m, W, H, D, G + F, W_, PL, 1, ground=(3.9, '#7a3f34', BR, 0)); shop(m, G[0], 0); shop(m, G[3], 0); door(m, G[1], 0, W_, False, True, 2); door(m, G[2], 0, W_, False, True, 2); streetawning(m, W)
    for o in F: surround(m, o, 0, .18, .09, CREAM, key=o.rise > 0); sash(m, o)
    course(m, W, 4.7, .24, .16, CREAM); course(m, W, 8.25, .26, .2, CREAM); parapet(m, W, H, D, W_, PL, 4, .9, 1, pediment=3.0)
    if m.l == 0: [m.bar((x, -.08, H + 1.18), (x, -.08, H + 1.7), .16, CREAM, 8, .26, GR, caps=True) for x in (-W / 2 + .2, W / 2 - .2)]


@kit('sy', 12.0, 13.0, 3, rare=.3, things=[['tavolini', -.3, 1.2]])
def cornerpub(m):
    """a pub: glazed tiles at the street, two floors of verandah with iron lace, a corrugated roof"""
    W, H, D = 12.0, 12.2, 12; G = [O(-4.2, .9, 2.0, 2.0, d=.3), O(-1.5, .1, 1.5, 2.9, d=.4), O(1.5, .9, 2.0, 2.0, d=.3), O(4.3, .9, 1.9, 2.0, d=.3)]; X = (-4.2, -1.4, 1.4, 4.2); F = rows(X, 4.2, 1.1, 2.5, d=.24) + rows(X, 8.0, 1.1, 2.5, d=.24)
    body(m, W, H, D, G + F, W_, PL, 1, ground=(1.0 if False else 3.7, '#2f5a4a', TI if False else GR, 0)); door(m, G[1], 0, W_, True, True, 2); [glazing(m, o, 0, '#3a2c22', 2, 2, .85) for i, o in enumerate(G) if i != 1]
    for o in F: sash(m, o); m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, 0, .05, o.z1, o.z1 + .16, CREAM, GR, skip='b')
    P = [-W / 2 + .2 + (W - .4) * i / 4 for i in range(5)]; dp = 2.2
    for z, top in ((3.75, 7.5), (7.5, 11.1)):
        m.box(-W / 2, W / 2, 0, dp, z - .2, z, '#d8d0be', WD, skip='b'); m.bar((-W / 2 + .1, dp - .06, z + 1.0), (W / 2 - .1, dp - .06, z + 1.0), .035, W_, 4, paint=2)
        for x in P: m.bar((x, dp - .08, z), (x, dp - .08, top - .2), .055, W_, 6 if m.l == 0 else 4, paint=2)
        if m.l < 2: m.box(-W / 2 + .1, W / 2 - .1, dp - .1, dp - .06, top - .62, top - .2, W_, WD, skip='bu', paint=2)
        if m.l == 0:
            n = int(W / .2); [m.bar((-W / 2 + .1 + i * .2, dp - .06, z + .06), (-W / 2 + .1 + i * .2, dp - .06, z + 1.0), .014, W_, 3, paint=2) for i in range(n)]
            for a, b in zip(P, P[1:]): [m.line([(q, dp - .08, top - .62 - .5), (q + s * .16, dp - .08, top - .62 - .16), (q + s * .5, dp - .08, top - .62)], .03, W_, 4, paint=2) for q, s in ((a, 1), (b, -1))]
    m.face([(-W / 2 - .1, dp + .15, 11.05), (W / 2 + .1, dp + .15, 11.05), (W / 2 + .1, 0, 11.75), (-W / 2 - .1, 0, 11.75)], (0, .3, 1), '#8f9a94', ZN); m.face([(-W / 2 - .1, dp + .15, 11.03), (W / 2 + .1, dp + .15, 11.03), (W / 2 + .1, 0, 11.7), (-W / 2 - .1, 0, 11.7)], (0, 0, -1), '#d8d0be', WD)
    parapet(m, W, H, D, W_, PL, 4, .8, 1); lamp(m, -.35, 3.0, .6)


@kit('sy', 15.0, 27.5, 7, rare=.35)
def block70(m):
    """an office of the 1970s: a recessed glass foot behind columns, bands of glass between precast fins"""
    W, H, D = 15.0, 26.6, 14; G = [O(0, .1, 13.6, 3.7, d=1.1)]; body(m, W, H, D, G + [O(0, 5.3 + 3.55 * f, 14.2, 2.2, d=.3) for f in range(6)], '#cfc6b4', GR, 0); glazing(m, G[0], 0, STEEL, 1, 8, .9, False)
    for f in range(6):
        o = O(0, 5.3 + 3.55 * f, 14.2, 2.2, d=.3); m.face([(o.x0, -.28, o.z), (o.x1, -.28, o.z), (o.x1, -.28, o.z1), (o.x0, -.28, o.z1)], (0, 1, 0), '#33464f', IR, gloss=1)
        if m.l < 2: [m.box(-7.1 + 14.2 * i / 6 + .1, -7.1 + 14.2 * (i + 1) / 6 - .1, -.26, -.25, o.z + .1, o.z1 - .1, '#ffe6b8', IR, skip='b', glow=.55) for i in range(6) if m.r.random() < .22]
    if m.l < 2: n = 12 if m.l == 0 else 6; [m.box(-W / 2 + .2 + (W - .4) * i / n - .11, -W / 2 + .2 + (W - .4) * i / n + .11, -.1, .34, 4.4, H - .2, '#ded6c4', GR, skip='bu') for i in range(n + 1)]; [m.box(x - .34, x + .34, -.7, -.02, 0, 3.9, '#c3b9a6', GR, skip='tu') for x in (-4.6, 0, 4.6)]
    m.box(-W / 2, W / 2, -.3, .3, 3.95, 4.5, '#c3b9a6', GR, skip='b'); parapet(m, W, H, D, '#cfc6b4', GR, 1, .7)


# ============================================================================================== mm
ZINC2 = '#8b9297'
def garde(m, o, h=.95):
    """the small cast rail across a French window"""
    if m.l == 2: return
    m.bar((o.x0, .06, o.z + h), (o.x1, .06, o.z + h), .024, IRON, 4); m.bar((o.x0, .06, o.z + .12), (o.x1, .06, o.z + .12), .014, IRON, 3)
    if m.l == 0: n = max(4, round(o.w / .12)); [m.bar((o.x0 + o.w * i / n, .06, o.z + .12), (o.x0 + o.w * i / n, .06, o.z + h), .01, IRON, 3) for i in range(n + 1)]; m.line([(o.x + .26 * s, .06, o.z + .5 + .2 * t) for s, t in ((-1, 0), (0, 1), (1, 0), (0, -1), (-1, 0))], .014, IRON, 3)


def lepic(m, W, n, floors, gf=3.8, fh=3.0, door_=None, shops=(), sh=True, roof='zinc', D=11, aw=None, head=False):
    """a plastered Paris house: n windows wide, French windows with louvred shutters and a small rail, thin courses, a painted timber shop front"""
    H = gf + fh * floors; X = [-W / 2 + W * (i + .5) / n for i in range(n)]; bw = W / n; door_ = n - 1 if door_ is None else door_
    G = [O(x, .1, 1.35, 2.75, d=.34) if i == door_ else O(x, .1, bw - .5, 2.75, d=.4) if i in shops else O(x, 1.1, 1.1, 1.75, d=.28) for i, x in enumerate(X)]; F = [[O(x, gf + fh * f + .3, 1.08, 2.15 if f < floors - 1 else 1.8, d=.26) for x in X] for f in range(floors)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, base=None)
    for i, o in enumerate(G):
        if i == door_: surround(m, o, 0, .16, .05, CREAM, sill=False); door(m, o, 0, W_, False, True, 2)
        elif i in shops: shop(m, o, 0)
        else: surround(m, o, 0, .12, .04, CREAM); glazing(m, o, 0, '#e6e2d6', 2, 2)
    for f, R in enumerate(F):
        for o in R:
            surround(m, o, 0, .12, .035, CREAM, sill=False, key=False); glazing(m, o, 0, '#ece8dc', 3, 2, .8 if m.r.random() < .16 else 0); sh and shutters(m, o, 0, 'flat' if m.r.random() < .85 else None, True, .12); garde(m, o)
            head and m.l < 2 and m.box(o.x0 - .2, o.x1 + .2, 0, .16, o.z1 + .14, o.z1 + .26, CREAM, GR, skip='b')
        m.l < 2 and m.box(-W / 2, W / 2, 0, .07, gf + fh * f - .02, gf + fh * f + .12, CREAM, GR, skip='b')
    if roof == 'zinc': mansard(m, W, H, D, X if n < 4 else X[::2] + X[-1:], 2.6, ZINC2, '#9aa1a5')
    else: eaves(m, W, H, D, .4, .6, .6, gutter=True, col='#8f5f48')
    downpipe(m, W / 2 - .12, H, .1)
    for i in (aw or ()): awning(m, X[i] - bw / 2 + .15, X[i] + bw / 2 - .15, 3.35, 1.5, .4, 8)


@kit('mm', 8.8, 21.4, 6)
def immeuble(m): lepic(m, 8.8, 3, 5, shops=(0, 1), head=True)
@kit('mm', 6.2, 18.4, 5)
def etroite(m): lepic(m, 6.2, 2, 4, shops=(0,))
@kit('mm', 11.2, 18.4, 5, things=[['tavolini', -.3, .95], ['tavolini', .05, .95]])
def bistrot(m): lepic(m, 11.2, 4, 4, door_=3, shops=(0, 1, 2), aw=(0, 1, 2)); lamp(m, W_ and 4.0, 3.1, .5)
@kit('mm', 7.6, 10.4, 3, rare=.25, things=[['vasi', .3, .4]])
def montmartroise(m): lepic(m, 7.6, 3, 2, gf=3.4, fh=2.9, door_=1, roof='tile')
@kit('mm', 10.0, 21.4, 6)
def rapport(m): lepic(m, 10.0, 3, 5, gf=4.0, door_=1, shops=(0, 2), sh=False, head=True)


NOTE = {'sy': "Sydney's York Street", 'mm': "Paris, Montmartre's Rue Lepic"}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_metro.py')
