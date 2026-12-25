"""The old streets of Spain, France and Morocco, with the depth of the Italian one: town.py's walls, openings and shade, other carpentry. [spain finish, 19 Dec 2026]
(owner: "proceed on a new test branch for Spain, then develop the shared rocks …, then proceed to France, then Morocco")

    python3.11 tools/blender/town/town_medi.py [eu|as|bc|nb|al|mc …]
        eu  the Basque coast (Hondarribia, Pasaia): painted timber in white walls, wooden balconies in the same paint, a stone manor    → models/town/town-eu.json
        as  an Asturian village (La Vega): rubble stone, glazed galleries, a raised granary                                              → models/town/town-as.json
        bc  a city of 1900 (San Sebastián, Madrid, Paris): cut stone, iron balconies, shops with canvas awnings, zinc roofs with dormers → models/town/town-bc.json
        nb  the north of France (Roubaix): brick terraces, white stone lintels, a corner café                                           → models/town/town-nb.json
        al  the Alps of the Dauphiné (Bourg d'Oisans, Huez): stone below, boards above, deep roofs                                       → models/town/town-al.json
        mc  Morocco (Marrakech, the southern valleys): earth walls, horseshoe doors, souk stalls, towers with brick patterns             → models/town/town-mc.json

Paint: 1 the wall's, 2 doors and shutters, 3 frames, rails and bands (scene "oldTown.trims": the pairs). Axes and everything else: town.py.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
import town_andes as A_
from town import AD, BL, BR, DARK, GLASS, GR, IR, IRON, OAK, O, PL, SL, STONE, STONE2, TI, TILE, WD, Z, ZINC, ZN, awning, balcony, body, cables, chimney, door, downpipe, eaves, flowerbox, glazing, house, ivy, lamp, pot, recess, rows, shutters, steps, surround, wall, window
from town_andes import balcon, frame, porton, reja
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_ = '#ffffff'; CUT = '#b9ad95'; PALE = '#cfc6b2'


def shop(m, o, y, lit=.9, sign=True, tint=2):
    """a shop front in painted wood: pilasters, a sign board over it, the lit room behind"""
    glazing(m, o, y, '#3a2c22', 1, max(2, round(o.w / 1.0)), lit, False); d = o.d
    if m.l == 2: return
    for x in (o.x0 - .1, o.x1 + .1): m.box(x - .1, x + .1, y - .02, y + .07, o.z, o.z1 + .5, W_, WD, skip='bu', paint=tint)
    m.box(o.x0 - .2, o.x1 + .2, y - .02, y + .1, o.z1, o.z1 + .52, W_, WD, skip='b', paint=tint); m.box(o.x0 - .26, o.x1 + .26, y - .02, y + .2, o.z1 + .52, o.z1 + .6, W_, WD, skip='b', paint=tint)
    m.box(o.x0, o.x1, y - d + .02, y - d + .12, o.z, o.z + .5, W_, WD, skip='b', paint=tint)
    if sign and m.l == 0:
        n = max(4, round(o.w / .42)); [m.box(o.x - o.w * .34 + o.w * .68 * i / n, o.x - o.w * .34 + o.w * .68 * i / n + .17 * (.7 + .5 * ((i * 7) % 3) / 2), y + .1, y + .108, o.z1 + .16, o.z1 + .38, '#eadfb8', glow=.12, skip='b') for i in range(n) if i % 5 != 3]


def timber(m, W, zs, xs, y=.035, brace=True, b=.15, col=W_, paint=2):
    """a painted timber frame let into the wall: rails at zs, posts at xs, braces at the ends"""
    if m.l == 2: [m.box(-W / 2, W / 2, 0, .02, z, z + b, col, WD, skip='bud', paint=paint) for z in zs]; return
    for z in zs: m.box(-W / 2, W / 2, 0, y + .02, z, z + b, col, WD, skip='b', paint=paint)
    for z0, z1 in zip(zs, zs[1:]):
        for x in xs: m.box(x - b / 2, x + b / 2, 0, y, z0 + b, z1, col, WD, skip='bud', paint=paint)
        if brace and m.l == 0:
            for x, s in ((xs[0], 1), (xs[-1], -1)): a, c = x + s * .08, x + s * .62; m.face([(a, y - .005, z1), (a + s * .16, y - .005, z1), (c + s * .16, y - .005, z0 + b), (c, y - .005, z0 + b)], (0, 1, 0), col, WD, paint)


def iron(m, x0, x1, z, dp=.55, slab=PALE, h=1.0, brackets=True):
    """a stone balcony with a cast rail: bars, a belly of circles, the top bar"""
    m.box(x0, x1, 0, dp, z - .16, z, slab, GR, skip='b'); m.l == 0 and m.box(x0 + .03, x1 - .03, 0, dp - .06, z - .24, z - .16, slab, GR, skip='bt'); W = x1 - x0
    if brackets and m.l < 2:
        n = max(1, round(W / 2.6))
        for i in range(n + 1): x = x0 + .22 + (W - .44) * i / n; m.box(x - .1, x + .1, 0, dp * .6, z - .5, z - .16, slab, GR, skip='bt'); m.l == 0 and m.box(x - .1, x + .1, 0, dp * .34, z - .72, z - .5, slab, GR, skip='bt')
    e = dp - .05; C = [(x0 + .05, .0), (x0 + .05, e), (x1 - .05, e), (x1 - .05, .0)]
    for (a, c), (b, d) in zip(C, C[1:]):
        L = math.hypot(b - a, d - c); m.bar((a, c, z + h), (b, d, z + h), .026, IRON, 4); m.bar((a, c, z + .08), (b, d, z + .08), .014, IRON, 4)
        if m.l == 2: continue
        m.bar((a, c, z + h - .2), (b, d, z + h - .2), .011, IRON, 3); n = max(2, round(L / (.16 if m.l == 0 else .34)))
        for i in range(n + 1):
            t = i / n; px, py = a + (b - a) * t, c + (d - c) * t; m.bar((px, py, z), (px, py, z + h), .011 if m.l == 0 else .016, IRON, 3)


def stone_window(m, o, y, head=True, lit=None, leaf=2, bars=3, sh=False):
    """a tall window in cut stone: a moulded frame, a little cornice over it"""
    surround(m, o, y, .17, .06, CUT, sill=False, key=m.l == 0 and not head); lit = (.8 if m.r.random() < .14 else 0) if lit is None else lit; glazing(m, o, y, '#d8d4c8', bars, leaf, lit)
    if head and m.l < 2: m.box(o.x0 - .28, o.x1 + .28, y, y + .2, o.z1 + .26, o.z1 + .36, CUT, GR, skip='b'); m.l == 0 and m.box(o.x0 - .2, o.x1 + .2, y, y + .09, o.z1 + .17, o.z1 + .26, CUT, GR, skip='b')
    if sh: shutters(m, o, y, None, True, .17)


def rustic(m, W, ops, z1, step=.52, y=.05, col=CUT):
    """courses of cut blocks with deep joints between them"""
    if m.l: return
    n = int(z1 / step)
    for i in range(n):
        z = z1 - (i + 1) * step; X = -W / 2
        for a, b in sorted((o.x0 - .19, o.x1 + .19) for o in ops if o.z < z + step and o.z1 + .16 > z) + [(W / 2, W / 2)]:
            if a > X + .05: m.box(X, a, 0, y, z + .02, z + step - .02, col, GR, skip='b')
            X = max(X, b)


def mansard(m, W, H, D, xs, h=3.0, slate='#5d656d', top='#8b9297', flat=False):
    """a steep zinc or slate roof with dormers in it"""
    s = .9; m.box(-W / 2 - .02, W / 2 + .02, 0, .62, H - .34, H, CUT, GR, skip='b'); m.box(-W / 2, W / 2, 0, .4, H - .6, H - .34, CUT, GR, skip='b'); m.l == 0 and [m.box(x - .07, x + .07, 0, .34, H - .86, H - .6, CUT, GR, skip='bt') for x in [-W / 2 + .3 + i * .46 for i in range(int((W - .3) / .46))]]
    m.face([(-W / 2, .1, H), (W / 2, .1, H), (W / 2, -s, H + h), (-W / 2, -s, H + h)], (0, 1, .3), slate, SL); m.face([(-W / 2, -s, H + h), (W / 2, -s, H + h), (W / 2, -D, H + h + .7), (-W / 2, -D, H + h + .7)], (0, 0, 1), top, ZN); m.box(-W / 2, W / 2, -s - .06, -s + .08, H + h - .06, H + h + .07, '#767d81', IR, skip='u')
    for x, q in ((-W / 2, -1), (W / 2, 1)): m.face([(x, .1, H), (x, -D, H), (x, -D, H + h + .7), (x, -s, H + h)], (q, 0, 0), CUT, PL)
    for x in xs:
        w, dh, z = 1.15, 1.95, H + .42; o = O(x, z, w - .24, dh - .28, d=.12); m.box(x - w / 2, x + w / 2, -s - .5, .0, z - .1, z + dh, '#d6d0c2', WD, skip='fb'); wall(m, x - w / 2, x + w / 2, z - .1, z + dh, 0, [o], '#d6d0c2', WD, 0); glazing(m, o, 0, '#e6e2d6', 2, 2, .7 if m.r.random() < .2 else 0)
        m.box(x - w / 2 - .12, x + w / 2 + .12, -s - .5, .14, z + dh, z + dh + .1, '#80878b', ZN, skip='b')
    for x in (-W / 2 + .35, W / 2 - .35): m.box(x - .3, x + .3, -D * .5 - 1.4, -D * .5 + .4, H, H + h + 2.0, '#c9b89c', PL, skip='u'); m.l < 2 and [m.bar((x, -D * .5 - 1.1 + i * .42, H + h + 2.0), (x, -D * .5 - 1.1 + i * .42, H + h + 2.4), .1, '#a5694a', 6, .085, GR) for i in range(4)]


# ============================================================================================== eu: the Basque coast
def vigas(m, W, H, D, out=1.05): eaves(m, W, H, D, out, .36, .55, gutter=False, col='#a9644a')


@kit('eu', 7.6, 10.6, 3, things=[['vasi', .4, .4]])
def vasca(m):
    """white walls, the upper floors' timber painted, a balcony at each of them"""
    W, H, D = 7.6, 10.6, 10; G = [O(-2.2, .12, 1.5, 2.7, d=.3), O(1.4, .12, 3.2, 2.5, d=.35)]; F = rows((-2.4, 0, 2.4), 3.9, 1.05, 2.15, d=.18) + rows((-2.4, 0, 2.4), 7.1, 1.05, 2.15, d=.18); body(m, W, H, D, G + F, ground=(3.2, '#a89f8c', BL, 0))
    surround(m, G[0], 0, .2, .05, CUT, sill=False); door(m, G[0], 0, W_, True, paint=2); shop(m, G[1], 0); timber(m, W, (3.35, 6.4, 9.75), (-3.7, -1.2, 1.2, 3.7)); timber(m, W, (3.35,), ())
    for o in F: frame(m, o, 0, .11, .06, sill=False, paint=2); glazing(m, o, 0, '#e9e4d6', 2, 2); shutters(m, o, 0, None, False, .11)
    for z in (3.82, 7.02): balcon(m, -3.5, 3.5, z, .85, None, 'bars', 2.3, pr=2, pb=2, baskets=z > 7)
    vigas(m, W, H, D); lamp(m, -3.5, 2.95, .55)


@kit('eu', 5.6, 13.2, 4)
def marinera(m):
    """a fisherman's house: tall and narrow, washing out, every balcony in the house's paint"""
    W, H, D = 5.6, 13.2, 10; G = [O(-1.6, .12, 1.1, 2.6, d=.28), O(.95, .12, 2.2, 2.5, d=.32)]; F = [o for z in (3.7, 6.7, 9.7) for o in rows((-1.35, 1.35), z, 1.05, 2.2, d=.18)]; body(m, W, H, D, G + F, ground=(3.1, '#b3a78f', BL, 0)); surround(m, G[0], 0, .17, .05, CUT, sill=False); door(m, G[0], 0, W_, paint=2); shop(m, G[1], 0); awning(m, -.3, 2.2, 3.05, 1.2, .4, 6)
    for o in F: frame(m, o, 0, .12, .06, sill=False, paint=2); glazing(m, o, 0, '#e9e4d6', 2, 2); shutters(m, o, 0, None, False, .12)
    for z in (3.62, 6.62, 9.62): balcon(m, -2.55, 2.55, z, .75, None, 'bars', 2.6, pr=2, pb=2, baskets=z < 5)
    vigas(m, W, H, D, .95); downpipe(m, 2.62, H, .95)
    if m.l < 2: m.bar((-2.2, 1.0, 8.4), (2.2, 1.0, 8.4), .01, '#d8d4c8', 3); [m.face([(x, 1.0, 8.4), (x + w, 1.0, 8.4), (x + w, 1.02, 8.4 - h), (x, 1.02, 8.4 - h)], (0, 1, 0), c, IR, ao=.95) or m.face([(x, .99, 8.4), (x + w, .99, 8.4), (x + w, 1.01, 8.4 - h), (x, 1.01, 8.4 - h)], (0, -1, 0), c, IR, ao=.9) for x, w, h, c in ((-1.9, .7, .8, '#dcdcd4'), (-1.0, .5, .6, '#7f93a8'), (-.2, .9, .9, '#d8cfc0'), (1.0, .5, .7, '#a85a4a'))]


@kit('eu', 11.2, 10.8, 3, rare=.3)
def solariega(m):
    """a stone manor: a round arch of long voussoirs, the family's arms, carved beams under deep eaves"""
    W, H, D = 11.2, 10.8, 11; p = O(0, .12, 2.5, 3.5, 1.25, d=.5); G = [O(-3.9, 1.3, 1.0, 1.3, d=.3), O(3.9, 1.3, 1.0, 1.3, d=.3)]; F = rows((-3.9, 0, 3.9), 5.0, 1.25, 2.3, d=.3) + rows((-3.9, -1.3, 1.3, 3.9), 8.4, .95, 1.4, d=.28); body(m, W, H, D, [p] + G + F, '#b0a58d', BL, 0)
    surround(m, p, 0, .62, .06, CUT, sill=False); door(m, p, 0, OAK, True); [surround(m, o, 0, .2, .05, CUT) or glazing(m, o, 0, '#5a3a26') or reja(m, o, .05) for o in G]
    for o in F[:3]: stone_window(m, o, 0); balcony(m, o.x, 4.95, 2.1, 0, .7, False)
    for o in F[3:]: surround(m, o, 0, .18, .05, CUT); glazing(m, o, 0, '#5a3a26'); shutters(m, o, 0, None, False, .18)
    m.box(1.6, 2.7, 0, .16, 5.6, 7.1, CUT, GR, skip='b'); m.l < 2 and (m.box(1.78, 2.52, .16, .24, 5.85, 6.75, '#a2957a', GR, skip='b'), m.ball((2.15, .2, 6.95), .16, '#a2957a', 1, 7, 4, mat=GR)); m.box(-W / 2, W / 2, 0, .12, 4.35, 4.5, CUT, GR, skip='b'); vigas(m, W, H, D, 1.3); lamp(m, -1.9, 3.1, .6)


@kit('eu', 8.2, 9.6, 3, things=[['tavolini', .22, 1.0], ['tavolini', -.2, 1.0, .05]])
def taberna(m):
    """a pintxos bar: wide open, barrels outside"""
    W, H, D = 8.2, 9.6, 9; G = [O(-2.4, .12, 2.6, 2.75, d=.4), O(.55, .12, 1.2, 2.75, d=.4), O(2.75, .12, 2.0, 2.75, d=.4)]; F = rows((-2.7, 0, 2.7), 4.0, 1.1, 2.1, d=.18) + rows((-2.7, 0, 2.7), 7.0, 1.0, 1.5, d=.18); body(m, W, H, D, G + F); [shop(m, o, 0, .95) for o in G]
    for o in F: frame(m, o, 0, .12, .06, sill=o.z > 6, paint=2); glazing(m, o, 0, '#e9e4d6', 2, 2); shutters(m, o, 0, None, False, .12)
    balcon(m, -3.8, 3.8, 3.92, .8, None, 'bars', 2.5, pr=2, pb=2); awning(m, -3.8, 3.9, 3.55, 1.5, .4, 12); timber(m, W, (6.35, 8.8), (-4.0, -1.35, 1.35, 4.0)); vigas(m, W, H, D)
    for x in (-.5, 3.95):
        if m.l < 2: m.bar((x, .5, 0), (x, .5, .5), .27, '#7a5234', 10 if m.l == 0 else 6, .33, WD); m.bar((x, .5, .5), (x, .5, 1.0), .33, '#7a5234', 10 if m.l == 0 else 6, .27, WD, caps=True)


@kit('eu', 9.6, 8.2, 2, rare=.1)
def caserioa(m):
    """a farmhouse turned to the street by its gable: stone below, timber and white above, a wide cart door"""
    W, H, D = 9.6, 6.4, 11; p = O(-.6, .1, 3.0, 2.9, .6, d=.8); G = [O(3.1, 1.1, 1.0, 1.2, d=.25), O(-3.7, 1.1, .9, 1.2, d=.25)]; F = rows((-3.0, 0, 3.0), 3.9, 1.1, 1.5, d=.16); body(m, W, H, D, [p] + G + F, ground=(3.35, '#a89f8c', BL, 0)); surround(m, p, 0, .3, .05, CUT, sill=False); door(m, p, 0, W_, True, paint=2)
    for o in G: surround(m, o, 0, .17, .05, CUT); glazing(m, o, 0, '#5a3a26')
    for o in F: frame(m, o, 0, .1, .06, paint=2); glazing(m, o, 0, '#e9e4d6', 2, 2); shutters(m, o, 0, None, False, .1)
    timber(m, W, (3.4, 6.25), (-4.7, -1.5, 1.5, 4.7)); pk = H + 2.2
    m.face([(-W / 2, 0, H), (W / 2, 0, H), (0, 0, pk)], (0, 1, 0), W_, PL, 1); m.l < 2 and [m.box(x - .07, x + .07, 0, .04, H, H + (1 - abs(x) / (W / 2)) * 2.2, W_, WD, skip='bud', paint=2) for x in (-2.4, 0, 2.4)]
    for s in (-1, 1):
        e = s * (W / 2 + .7); ze = H - .32; m.face([(0, 1.0, pk + .12), (e, 1.0, ze + .12), (e, -D, ze + .12), (0, -D, pk + .12)], (s, 0, 2), '#a9644a', TI); m.face([(0, 1.0, pk), (e, 1.0, ze), (e, -D, ze), (0, -D, pk)], (-s, 0, -2), '#6b4a36', WD); m.face([(0, 1.0, pk), (e, 1.0, ze), (e, 1.0, ze + .16), (0, 1.0, pk + .16)], (0, 1, 0), W_, WD, 2)
    pot(m, 1.6, .4); pot(m, -2.6, .4, .22)


@kit('eu', 5.2, 11.4, 3)
def estrechaeu(m):
    """one room wide, a glazed oriel"""
    W, H, D = 5.2, 11.4, 9; G = [O(-1.35, .12, 1.15, 2.7, d=.28), O(1.0, .9, 1.5, 1.7, d=.25)]; F = rows((-1.5,), 4.2, 1.0, 2.1, d=.18) + rows((-1.5,), 7.6, 1.0, 2.0, d=.18); body(m, W, H, D, G + F, ground=(3.2, '#b3a78f', BL, 0)); [surround(m, o, 0, .17, .05, CUT, sill=i == 1) for i, o in enumerate(G)]; door(m, G[0], 0, W_, paint=2); glazing(m, G[1], 0)
    for o in F: frame(m, o, 0, .12, .06, paint=2); glazing(m, o, 0, '#e9e4d6', 2, 2); shutters(m, o, 0, None, False, .12)
    mirador(m, .95, 2.5, 3.7, 10.4); vigas(m, W, H, D, 1.0); lamp(m, -.5, 2.95, .5)


def mirador(m, x, w, z0, z1, dp=.8, fh=3.2, col=W_, paint=2, mat=None):
    """a glazed wooden bay, floor over floor (mat: its frame of another stuff)"""
    mat = mat or WD
    m.box(x - w / 2, x + w / 2, 0, dp, z0, z1, col, mat, skip='b' + ('' if m.l == 2 else 'f'), paint=paint); n = max(1, round((z1 - z0) / fh)); h = (z1 - z0) / n; k = max(2, round(w / .62))
    for i in range(n):
        a = z0 + h * i; m.l < 2 and m.box(x - w / 2 - .05, x + w / 2 + .05, 0, dp + .06, a + h - .14, a + h, col, mat, skip='b', paint=paint); m.l < 2 and m.box(x - w / 2, x + w / 2, dp - .05, dp, a, a + .85, col, mat, skip='b', paint=paint); lit = .7 if m.r.random() < .25 else 0
        m.face([(x - w / 2 + .05, dp - .04 if m.l < 2 else dp + .01, a + .85), (x + w / 2 - .05, dp - .04 if m.l < 2 else dp + .01, a + .85), (x + w / 2 - .05, dp - .04 if m.l < 2 else dp + .01, a + h - .14), (x - w / 2 + .05, dp - .04 if m.l < 2 else dp + .01, a + h - .14)], (0, 1, 0), GLASS, IR, 0, 1, lit)
        if m.l < 2:
            for j in range(k + 1): q = x - w / 2 + .03 + (w - .06) * j / k; m.box(q - .03, q + .03, dp - .04, dp + .01, a + .85, a + h - .14, col, mat, skip='but', paint=paint)
            m.l == 0 and m.box(x - w / 2, x + w / 2, dp - .04, dp, a + h * .74, a + h * .74 + .04, col, mat, skip='b', paint=paint)
            for s in (-1, 1): m.face([(x + s * (w / 2 + .004), .12, a + .9), (x + s * (w / 2 + .004), dp - .08, a + .9), (x + s * (w / 2 + .004), dp - .08, a + h - .2), (x + s * (w / 2 + .004), .12, a + h - .2)], (s, 0, 0), GLASS, IR, 0, 1, lit)


# ============================================================================================== as: an Asturian village
@kit('as', 9.0, 6.9, 2, things=[['vasi', .42, .4]])
def casona_as(m):
    """rubble stone, a wooden gallery over the door"""
    W, H, D = 9.0, 6.9, 10; G = [O(-.8, .12, 1.6, 2.5, d=.4), O(-3.2, 1.0, 1.0, 1.2, d=.3), O(2.6, 1.0, 1.0, 1.2, d=.3)]; F = rows((-2.9, 0, 2.9), 3.7, 1.1, 2.1, d=.25); body(m, W, H, D, G + F, '#a0988a', BL, 0); surround(m, G[0], 0, .25, .05, CUT, sill=False); porton(m, G[0], 0, half=True)
    for o in G[1:]: surround(m, o, 0, .2, .05, CUT); glazing(m, o, 0, '#e9e4d6'); reja(m, o, .03)
    for o in F: surround(m, o, 0, .16, .04, CUT, sill=False); porton(m, o, 0)
    balcon(m, -4.3, 4.3, 3.62, 1.1, H - .12, 'turned', 2.2, pr=2, pb=2); vigas(m, W, H, D, 1.35); ivy(m, 3.2, 4.4, 0, 3.2, 260); steps(m, -.8, 1.9, 1)


@kit('as', 7.4, 9.4, 3)
def galeria(m):
    """a village house with a white glazed gallery on the upper floors"""
    W, H, D = 7.4, 9.4, 9; G = [O(-2.2, .12, 1.2, 2.6, d=.28), O(1.2, .12, 2.8, 2.5, d=.35)]; body(m, W, H, D, G + [O(0, 4.0, 5.8, 1.9, d=.1)], ground=(3.1, '#a89f8c', BL, 0)); surround(m, G[0], 0, .18, .05, CUT, sill=False); door(m, G[0], 0, W_, paint=2); shop(m, G[1], 0); mirador(m, 0, 6.6, 3.45, 9.1, .75, 2.8, '#e4e1d6', 0); vigas(m, W, H, D, 1.15); downpipe(m, 3.55, H, 1.15)


@kit('as', 8.6, 4.4, 1, rare=.35)
def horreo(m):
    """a granary on stone mushrooms, its boards grey with age, a cart bay under it"""
    W, H, D = 8.6, 4.9, 8; wall(m, -W / 2, W / 2, -1.6, .5, -1.0, [], '#8f887a', BL, 0)
    for x in (-3.3, 3.3):
        for y in (-1.2, -7.0): m.bar((x, y, -.5), (x, y, 2.0), .34, '#9a9284', 4, .24, GR); m.bar((x, y, 2.0), (x, y, 2.18), .62, '#8f887a', 8, .62, GR, caps=True)
    m.box(-3.8, 3.8, -7.5, -.75, 2.18, 2.5, '#6b5540', WD); n = 15 if m.l == 0 else 7
    for i in range(n): x = -3.6 + 7.2 * i / n; g = m.r.uniform(.85, 1.12); m.box(x + .015, x + 7.2 / n - .015, -1.0, -.9, 2.5, 4.4, tuple(min(1, v * g) for v in T.rgb('#7d6650')), WD, skip='b')
    m.box(-3.6, 3.6, -7.3, -1.0, 2.5, 4.4, '#75604a', WD, skip='f'); balcon(m, -3.8, 3.8, 2.5, .9, 4.4, 'turned', 1.9, pr=2, pb=2, baskets=False) if 0 else None
    m.l < 2 and [m.line([(x, -.82, 4.3), (x + .1, -.8, 3.6)], .07, '#d9a441', 5) for x in [-3.0 + i * .5 for i in range(13)]]; pk = 6.3
    for q, N in (([(-4.6, 0.0, 4.3), (4.6, 0.0, 4.3), (1.2, -4.1, pk), (-1.2, -4.1, pk)], (0, 1, 1)), ([(-4.6, -8.2, 4.3), (4.6, -8.2, 4.3), (1.2, -4.1, pk), (-1.2, -4.1, pk)], (0, -1, 1)), ([(-4.6, 0, 4.3), (-4.6, -8.2, 4.3), (-1.2, -4.1, pk)], (-1, 0, 1)), ([(4.6, 0, 4.3), (4.6, -8.2, 4.3), (1.2, -4.1, pk)], (1, 0, 1))): m.face(q, N, '#a9644a', TI); m.face([(x, y, z - .14) for x, y, z in q], tuple(-v for v in N), '#6b4a36', WD)
    m.box(-2.4, .6, -6.0, -3.0, 0, .8, '#8a6a44', WD); steps(m, 2.6, 1.0, 4, -1.6, side=False)


# ============================================================================================== bc: a city of 1900
def urban(m, W, H, D, n, gf, floors, flats=(), run=(1, -1), roof=True, gate=None, head=True, pale=W_, sh=False, aw=None, attic=True):
    """n bays between cut-stone courses; balconies end to end on the floors in `run`, single ones on the others"""
    X = [-W / 2 + W * (i + .5) / n for i in range(n)]; bw = W / n; gate = n // 2 if gate is None else gate; fh = (H - gf - .5) / floors
    G = [O(x, *((1.25, 1.15, 2.0) if i in flats else (.12, 1.7 if i == gate else bw - .62, 3.15 if i == gate else 2.85)), .6 if i == gate else 0, d=.4) for i, x in enumerate(X)]; F = [[O(x, gf + fh * f + .22, 1.12, fh * (.74 if f < floors - 1 or not attic else .6), d=.26) for x in X] for f in range(floors)]
    body(m, W, H, D, G + sum(F, []), pale, PL, 1, ground=(gf, CUT, GR, 0)); rustic(m, W, G, gf - .25); m.box(-W / 2, W / 2, 0, .24, gf - .22, gf, CUT, GR, skip='b')
    for i, o in enumerate(G):
        if i == gate: surround(m, o, 0, .2, .08, CUT, sill=False, key=True); door(m, o, 0, W_, False, True, 2)
        elif i in flats: surround(m, o, 0, .18, .07, CUT, key=True); glazing(m, o, 0, '#d8d4c8', 2, 2); reja(m, o, .04)
        else: shop(m, o, 0)
    run = {r % floors for r in run}
    for f, R in enumerate(F):
        z = gf + fh * f
        for o in R:
            stone_window(m, o, 0, head and f < floors - 1, sh=sh)
            if f not in run and f < floors - (1 if attic else 0): iron(m, o.x - .85, o.x + .85, o.z - .02, .42, brackets=m.l == 0)
            elif f not in run and m.l < 2: m.bar((o.x0, .04, o.z + .42), (o.x1, .04, o.z + .42), .02, IRON, 4)
        if f in run: iron(m, -W / 2 + .12, W / 2 - .12, z + .2, .7)
        elif f and m.l < 2: m.box(-W / 2, W / 2, 0, .1, z - .06, z + .1, CUT, GR, skip='b')
    for s in (-1, 1): m.l == 0 and [m.box(s * W / 2 - s * (.42 if j % 2 else .28), s * W / 2, 0, .05, gf + j * .5 + .02, gf + j * .5 + .48, CUT, GR, skip='b') for j in range(int((H - gf - .9) / .5))]
    if roof: mansard(m, W, H, D, X if n < 4 else X[::1])
    else:
        m.box(-W / 2 - .02, W / 2 + .02, 0, .7, H - .36, H, CUT, GR, skip='b'); m.box(-W / 2, W / 2, 0, .42, H - .66, H - .36, CUT, GR, skip='b'); m.l == 0 and [m.box(x - .08, x + .08, 0, .5, H - .9, H - .62, CUT, GR, skip='bt') for x in [-W / 2 + .3 + i * .52 for i in range(int((W - .3) / .52))]]
        m.box(-W / 2, W / 2, -.12, .12, H, H + .85, pale, PL, paint=1); m.face([(-W / 2, 0, H + .1), (W / 2, 0, H + .1), (W / 2, -D, H + .1), (-W / 2, -D, H + .1)], (0, 0, 1), '#9a9284', GR); m.l < 2 and [m.box(x - .16, x + .16, -.16, .16, H, H + 1.15, CUT, GR, skip='u') for x in [-W / 2 + .16 + (W - .32) * i / n for i in range(n + 1)]]
    for i in (aw or ()): awning(m, X[i] - bw / 2 + .2, X[i] + bw / 2 - .2, 3.65, 1.5, .45, 7)
    return X, F


@kit('bc', 13.2, 18.4, 5, things=[['colonnino', -.45, 1.9]])
def ensanche(m): urban(m, 13.2, 18.4, 12, 4, 4.3, 4, gate=1, flats=(0, 2, 3)); lamp(m, -.1, 3.5, .7)
@kit('bc', 10.2, 20.6, 6, things=[['tavolini', -.3, 1.0], ['tavolini', .32, 1.0]])
def cafegran(m): urban(m, 10.2, 20.6, 12, 3, 4.4, 5, run=(1, -2), gate=1, aw=(0, 2))
@kit('bc', 14.4, 22.8, 6)
def granvia(m): X, F = urban(m, 14.4, 22.8, 13, 4, 4.8, 5, run=(0, -1), roof=False, gate=0); mirador(m, X[1] + 1.8, 4.6, 8.4, 19.0, .9, 3.55, PALE, 0)
@kit('bc', 9.0, 16.8, 5)
def balcones(m): urban(m, 9.0, 16.8, 11, 3, 4.1, 4, run=(), roof=False, gate=2, flats=(0,), sh=True, head=False)
@kit('bc', 11.4, 17.2, 5)
def hotelito(m): X, F = urban(m, 11.4, 17.2, 12, 3, 4.2, 4, run=(0,), gate=1, sh=True, flats=(0, 2)); m.l < 2 and [m.face([(X[1] + q, .1, 4.6), (X[1] + q, 1.3, 4.4), (X[1] + q, 1.3, 4.9), (X[1] + q, .1, 5.2)], (1 if q > 0 else -1, 0, 0), W_, IR, 3) for q in (-1.3, 1.3)]


# ============================================================================================== nb: the north of France
BRICK, CHALK = '#9a5a44', '#d3cabb'
def maison(m, W, H, D, ops_g, F, dark=False, base='#6f6a64'):
    c = '#84483a' if dark else BRICK; body(m, W, H, D, ops_g + F, c, BR, 0); m.box(-W / 2, W / 2, 0, .04, -1.6, .45, base, GR, skip='bu') if not [o for o in ops_g if o.z < .4] else None
    for o in F: lintel(m, o)
    m.box(-W / 2, W / 2, 0, .07, 3.25, 3.45, CHALK, GR, skip='b'); m.l < 2 and [m.box(-W / 2, W / 2, 0, .05 + .05 * i, H - .5 + .16 * i, H - .36 + .16 * i, c if i % 2 else CHALK, BR if i % 2 else GR, skip='b') for i in range(3)]
    eaves(m, W, H, D, .38, .85, .6, gutter=True, col='#8a4f3e')


def lintel(m, o, sh=False):
    if m.l < 2: m.box(o.x0 - .16, o.x1 + .16, -.02, .05, o.z1, o.z1 + .26, CHALK, GR, skip='b'); m.box(o.x0 - .1, o.x1 + .1, -.02, .12, o.z - .12, o.z, CHALK, GR, skip='b'); m.box(o.x - .12, o.x + .12, 0, .08, o.z1 - .02, o.z1 + .32, CHALK, GR, skip='b')
    glazing(m, o, 0, '#e6e2d6', 2, 2, .8 if m.r.random() < .16 else 0); sh and shutters(m, o, 0, None, False, .1)


@kit('nb', 5.4, 7.4, 2)
def brique(m):
    """a worker's house in a row: door, window, two above"""
    W, H, D = 5.4, 7.4, 8; d = O(-1.6, .2, 1.0, 2.6, .25, d=.22); g = O(.95, 1.0, 1.35, 1.75, d=.2); F = rows((-1.5, 1.0), 4.1, 1.05, 1.8, d=.2); maison(m, W, H, D, [d, g], F); surround(m, d, 0, .16, .05, CHALK, sill=False); door(m, d, 0, W_, paint=2); lintel(m, g, True); steps(m, -1.6, 1.2, 1); downpipe(m, 2.58, H, .38); pot(m, .2, .3, .2, .3, .5)


@kit('nb', 6.2, 10.0, 3)
def bourgeois(m):
    """a better house: three floors, bands of white stone, a little balcony"""
    W, H, D = 6.2, 10.0, 9; d = O(-1.9, .3, 1.15, 2.7, .57, d=.3); g = rows((.35, 1.95), 1.1, 1.05, 1.8, d=.22); F = rows((-1.9, .35, 1.95), 4.1, 1.0, 1.95, d=.22) + rows((-1.9, .35, 1.95), 7.2, .95, 1.6, d=.22); maison(m, W, H, D, [d] + g, F, True); surround(m, d, 0, .2, .07, CHALK, sill=False, key=True); door(m, d, 0, W_, False, True, 2); [lintel(m, o) for o in g]; steps(m, -1.9, 1.4, 2); m.l < 2 and [m.box(-W / 2, W / 2, 0, .025, z, z + .12, CHALK, GR, skip='b') for z in (1.0, 2.1, 4.9, 5.5, 7.8, 8.3)]; iron(m, -.35, 2.65, 4.05, .5, CHALK)


@kit('nb', 8.4, 7.8, 2, things=[['tavolini', .25, 1.0], ['bici', -.4, .4]])
def estaminet(m):
    """a café on the corner of the cobbles"""
    W, H, D = 8.4, 7.8, 9; G = [O(-2.6, .12, 2.4, 2.65, d=.35), O(0, .12, 1.1, 2.65, d=.35), O(2.6, .12, 2.4, 2.65, d=.35)]; F = rows((-2.7, 0, 2.7), 4.3, 1.1, 1.85, d=.2); maison(m, W, H, D, G, F); [shop(m, o, 0, .95) for o in G]; awning(m, -3.9, 3.9, 3.2, 1.3, .35, 12); m.l < 2 and [m.box(x - .04, x + .04, .0, .9, 4.9, 4.96, IRON) for x in (4.0,)]; m.l < 2 and m.box(3.96, 4.04, .25, .95, 4.1, 4.86, W_, WD, paint=2)


@kit('nb', 12.0, 8.6, 2, rare=.4)
def filature(m):
    """a spinning mill's street front: tall iron windows between brick piers"""
    W, H, D = 12.0, 8.6, 12; X = [-4.8, -2.4, 0, 2.4, 4.8]; F = [O(x, 1.2, 1.6, 2.5, .3, d=.25) for x in X] + [O(x, 5.0, 1.6, 2.5, .3, d=.25) for x in X]; body(m, W, H, D, F, '#84483a', BR, 0); [m.box(x - .2, x + .2, 0, .14, -1.6, H, BRICK, BR, skip='bu') for x in (-6 + .2, -3.6, -1.2, 1.2, 3.6, 5.8)]
    for o in F: surround(m, o, 0, .14, .04, CHALK); glazing(m, o, 0, '#39463f', 5, 4, .5 if m.r.random() < .2 else 0, False)
    m.box(-W / 2, W / 2, 0, .24, H - .3, H + .1, CHALK, GR, skip='b'); m.l < 2 and [m.face([(a, -.4, H + .1), (a, -D, H + .1), (a, -D + 0, H + .1), (a, -.4, H + 2.0)], (-1, 0, 0), '#84483a', BR) for a in (-6, 0)]
    for a in (-6, 0): m.face([(a, -.2, H + .1), (a + 6, -.2, H + .1), (a + 3, -.2, H + 2.1)], (0, 1, 0), '#84483a', BR); m.face([(a, -.2, H + .1), (a + 3, -.2, H + 2.1), (a + 3, -D, H + 2.1), (a, -D, H + .1)], (-1, 0, 1), '#8a4f3e', TI); m.face([(a + 6, -.2, H + .1), (a + 3, -.2, H + 2.1), (a + 3, -D, H + 2.1), (a + 6, -D, H + .1)], (1, 0, 1), '#8a4f3e', TI)


# ============================================================================================== al: the Alps of the Dauphiné
def toit(m, W, H, D, out=1.5, h=2.6, col='#7d7670'):
    """a deep roof with its gable to the street, boards and a carved edge under it"""
    pk = H + h; m.face([(-W / 2, 0, H), (W / 2, 0, H), (0, 0, pk)], (0, 1, 0), '#8a6444', WD); n = int(W / .3); m.l == 0 and [m.box(-W / 2 + i * .3, -W / 2 + i * .3 + .03, 0, .03, H, H + max(.05, (1 - abs(-W / 2 + i * .3) / (W / 2)) * h), '#5f4430', WD, skip='bud') for i in range(1, n)]
    for s in (-1, 1):
        e = s * (W / 2 + .95); ze = H - .95 * h / (W / 2); m.face([(0, out, pk + .2), (e, out, ze + .2), (e, -D, ze + .2), (0, -D, pk + .2)], (s, 0, 1.5), col, SL); m.face([(0, out, pk), (e, out, ze), (e, -D, ze), (0, -D, pk)], (-s, 0, -1.5), '#6b4a36', WD); m.face([(0, out, pk - .06), (e, out, ze - .06), (e, out, ze + .2), (0, out, pk + .2)], (0, 1, 0), '#7a5436', WD)
        if m.l < 2: [m.box(s * W / 2 * q - .09, s * W / 2 * q + .09, 0, out - .1, H + h * (1 - q) - .32, H + h * (1 - q) - .08, '#5f4330', WD, skip='b') for q in (.92, .5)]


@kit('al', 10.0, 9.6, 3)
def chalet(m):
    """stone below, boards and two flowered balconies above"""
    W, H, D = 10.0, 7.2, 11; G = [O(-.2, .12, 1.4, 2.4, d=.4), O(-3.2, .9, 1.4, 1.4, d=.3), O(3.1, .9, 1.4, 1.4, d=.3)]; F = rows((-3.2, 0, 3.2), 3.5, 1.2, 2.0, d=.16) + rows((-1.6, 1.6), 6.2 - .1, 1.1, 1.0, d=.14); body(m, W, H, D, G + F[:3] + F[3:], '#8a6444', WD, 0, ground=(3.0, '#a39b8d', BL, 0)); surround(m, G[0], 0, .2, .05, CUT, sill=False); door(m, G[0], 0, OAK)
    for o in G[1:]: surround(m, o, 0, .16, .05, CUT); glazing(m, o, 0, '#e6e2d6'); shutters(m, o, 0, None, False, .16)
    for o in F: frame(m, o, 0, .1, .06, sill=False, paint=2); glazing(m, o, 0, '#e6e2d6', 2, 2, .8 if m.r.random() < .25 else 0); shutters(m, o, 0, None, False, .1)
    balcon(m, -4.9, 4.9, 3.42, 1.15, None, 'turned', 2.4, col='#8a6444', pr=0, pb=0); toit(m, W, H, D); steps(m, -.2, 1.8, 1); flowerbox(m, -1.6, .25, 6.0, 1.2); flowerbox(m, 1.6, .25, 6.0, 1.2); lamp(m, 1.1, 2.7, .5)


@kit('al', 12.6, 12.4, 4, things=[['tavolini', -.3, 1.2], ['tavolini', .3, 1.2]])
def hotelalp(m):
    """a ski village's hotel: three floors of balconies over a lit terrace"""
    W, H, D = 12.6, 9.9, 12; X = (-4.6, -1.55, 1.55, 4.6); G = [O(x, .12, 2.3, 2.5, d=.4) for x in X]; F = [O(x, z, 1.5, 2.05, d=.2) for z in (3.6, 6.8) for x in X]; body(m, W, H, D, G + F, ground=(3.1, '#a39b8d', BL, 0)); [shop(m, o, 0, .95, i != 1) for i, o in enumerate(G)]
    for o in F: frame(m, o, 0, .1, .05, sill=False, paint=2); glazing(m, o, 0, '#6b4a36', 1, 2, .8 if m.r.random() < .3 else 0); shutters(m, o, 0, None, False, .1)
    [balcon(m, -6.1, 6.1, z, 1.2, None, 'turned' if z < 5 else 'x', 3.0, col='#8a6444', pr=0, pb=0) for z in (3.5, 6.7)]; toit(m, W, H, D, 1.8, 2.7)


@kit('al', 7.6, 8.8, 3)
def dauphine(m):
    """a valley town's house: rendered, plain shutters, a slate roof hipped to the street"""
    W, H, D = 7.6, 8.8, 9; G = [O(-2.3, .12, 1.2, 2.5, d=.3), O(1.2, .12, 3.0, 2.6, d=.35)]; F = rows((-2.4, 0, 2.4), 4.0, 1.05, 1.75, d=.22) + rows((-2.4, 0, 2.4), 6.9, 1.0, 1.4, d=.22); body(m, W, H, D, G + F); surround(m, G[0], 0, .18, .05, CUT, sill=False); door(m, G[0], 0, W_, paint=2); shop(m, G[1], 0); [window(m, o, 0, sur=CUT, louvre=False, box=o.z < 5) for o in F]; m.box(-W / 2, W / 2, 0, .06, 3.3, 3.45, CUT, GR, skip='b'); eaves(m, W, H, D, .8, .8, .5, col='#6f7276'); awning(m, -.4, 2.8, 3.25, 1.2, .35, 7); cables(m, W, 3.6, -3.4)


@kit('al', 8.4, 6.6, 2, rare=.25)
def grange(m):
    """a barn of rubble and boards, hay behind the slats"""
    W, H, D = 8.4, 4.4, 10; p = O(.6, .1, 2.8, 2.7, .5, d=.5); w = O(-2.8, 1.1, .7, .8, d=.3); body(m, W, H, D, [p, w], '#978f81', BL, 0); surround(m, p, 0, .25, .04, CUT, sill=False); door(m, p, 0, '#6b5036', False); surround(m, w, 0, .14, .04, CUT); glazing(m, w, 0); toit(m, W, H, D, 1.2, 2.4, '#857c72'); m.l < 2 and m.box(-3.9, -1.9, .1, .9, 0, 1.1, '#8a6a48', WD); pot(m, 2.8, .4)


# ============================================================================================== mc: Morocco
EARTH = '#ffffff'
def creneaux(m, W, H, D, step=.62, h=.42, stepped=False):
    """the top of an earth wall: a roll, then merlons"""
    m.box(-W / 2 - .03, W / 2 + .03, -.4, .1, H - .34, H - .2, EARTH, PL, paint=1); m.box(-W / 2, W / 2, -.4, .03, H - .2, H, EARTH, PL, paint=1); m.face([(-W / 2, 0, H - .25), (W / 2, 0, H - .25), (W / 2, -D, H - .25), (-W / 2, -D, H - .25)], (0, 0, 1), EARTH, AD, 1)
    if m.l < 2:
        n = int(W / step)
        for i in range(n):
            x = -W / 2 + (i + .5) * W / n; w = W / n * .58; m.box(x - w / 2, x + w / 2, -.36, .02, H, H + h * (.6 if stepped else 1), EARTH, PL, skip='u', paint=1)
            if stepped: m.box(x - w * .24, x + w * .24, -.36, .02, H + h * .6, H + h, EARTH, PL, skip='u', paint=1)


def horseshoe(m, o, y, b=.28, tiles=False):
    """a carved frame round a pointed or round arch, set in a square panel"""
    if m.l == 2: return
    m.box(o.x0 - b - .12, o.x1 + b + .12, y, y + .05, o.z1 + .42, o.z1 + .62, '#c9b394', PL, skip='b'); [m.box(x - .06, x + .06, y, y + .05, o.z, o.z1 + .62, '#c9b394', PL, skip='bu') for x in (o.x0 - b - .06, o.x1 + b + .06)]; surround(m, o, y, .16, .04, '#d8c6a6', sill=False)
    if tiles and m.l == 0: n = round((o.w + 2 * b) / .24); [m.box(o.x0 - b + i * (o.w + 2 * b) / n, o.x0 - b + (i + .82) * (o.w + 2 * b) / n, y + .05, y + .058, o.z1 + .46, o.z1 + .59, ('#2f6f7a', '#e6dcc8', '#2f6a4a')[i % 3], gloss=.5, skip='b') for i in range(n)]


def moucharabieh(m, o, y, out=.45):
    """a turned-wood screen standing out of the wall"""
    m.box(o.x0 - .12, o.x1 + .12, y, y + out, o.z - .12, o.z1 + .12, W_, WD, skip='b', paint=2)
    if m.l == 2: return
    m.box(o.x0 - .2, o.x1 + .2, y, y + out + .1, o.z1 + .12, o.z1 + .2, W_, WD, skip='b', paint=2); e = y + out + .006; n = round(o.w / .17); k = round(o.h / .17); m.face([(o.x0, e, o.z), (o.x1, e, o.z), (o.x1, e, o.z1), (o.x0, e, o.z1)], (0, 1, 0), DARK, IR, 0, 0, .25)
    if m.l == 0: [m.bar((o.x0 + o.w * i / n, e + .012, o.z), (o.x0 + o.w * i / n, e + .012, o.z1), .014, W_, 3, mat=WD, paint=2) for i in range(n + 1)]; [m.bar((o.x0, e + .012, o.z + o.h * i / k), (o.x1, e + .012, o.z + o.h * i / k), .014, W_, 3, mat=WD, paint=2) for i in range(k + 1)]


@kit('mc', 8.4, 6.4, 2, things=[['vasi', .42, .4]])
def riad(m):
    """a town house that shows the street one fine door"""
    W, H, D = 8.4, 6.4, 9; d = O(-.6, .12, 1.5, 2.9, .9, 'p', d=.5); G = [O(2.8, 2.0, .6, .8, d=.25)]; F = [O(-2.8, 4.0, .75, 1.1, d=.2), O(1.2, 3.9, .8, 1.2, .4, d=.2)]; b = O(3.0, 3.85, 1.2, 1.35); body(m, W, H, D, [d] + G + F); horseshoe(m, d, 0, tiles=True); door(m, d, 0, W_, True, paint=2); [reja(m, o, .02) or glazing(m, o, 0, '#6b4a36') or surround(m, o, 0, .12, .03, '#c9b394') for o in G + F]; moucharabieh(m, b, 0); creneaux(m, W, H, D, stepped=True); lamp(m, 1.1, 3.0, .5); pot(m, -1.9, .35); pot(m, .7, .35, .2)


@kit('mc', 9.2, 4.9, 1, things=[['vasi', -.46, .4]])
def souk(m):
    """three stalls under a reed roof: carpets, pots, lamps and spice in front of them"""
    W, H, D = 9.2, 4.9, 8; G = [O(x, .3, 2.4, 2.5, d=1.5) for x in (-3.0, 0, 3.0)]; body(m, W, H, D, G); R = m.r
    for k, o in enumerate(G):
        recess(m, o, W, '#8a6444', WD, 0); m.box(o.x0, o.x1, -o.d, .0, .1, .3, '#8a7a64', GR)
        for s in (-1, 1): x = o.x + s * o.w / 2; m.box(x - .05, x + .05, 0, .62, o.z, o.z1, W_, WD, skip='b', paint=2)
        if m.l == 2: continue
        if k == 0: [m.box(o.x0 + .12 + i * .55, o.x0 + .58 + i * .55, -.12, -.08, .7, 2.6, c, WD) or (m.l == 0 and [m.box(o.x0 + .16 + i * .55, o.x0 + .54 + i * .55, -.08, -.074, z, z + .09, c2, skip='b') for z in (.9, 1.3, 1.7, 2.1, 2.4)]) for i, (c, c2) in enumerate((('#8f2f26', '#d9a441'), ('#b5522e', '#2a3a5a'), ('#2f4a6a', '#d8c6a6'), ('#7a3a5a', '#d9a441')))]
        elif k == 1: [m.bar((o.x0 + .3 + i * .45, -.3 - .5 * j, .3 + .5 * j), (o.x0 + .3 + i * .45, -.3 - .5 * j, .62 + .5 * j), .17, R.choice(('#b5653a', '#2f6f86', '#c98a4a', '#3a6a4a')), 8 if m.l == 0 else 5, .11, GR, caps=True, gloss=.3) for i in range(5) for j in range(3)]
        else: [m.bar((o.x0 + .35 + i * .42, -.25, .3), (o.x0 + .35 + i * .42, -.25, .62), .17, '#a08a64', 8 if m.l == 0 else 5, .2, WD) or m.bar((o.x0 + .35 + i * .42, -.25, .62), (o.x0 + .35 + i * .42, -.25, .92), .19, c, 8 if m.l == 0 else 5, .01, GR) for i, c in enumerate(('#b53a1e', '#d9962a', '#7a5a2a', '#c9b02a', '#8a3a2a'))]; m.l < 2 and [m.ball((o.x0 + .4 + i * .5, -.4, 2.35 - .12 * (i % 2)), .13, '#d9a04a', 1.4, 7, 4, gloss=.6, glow=.5) for i in range(4)]
    for i in range(34 if m.l == 0 else 9): n = 34 if m.l == 0 else 9; x = -W / 2 + .1 + (W - .2) * i / n; m.face([(x, .0, 3.35), (x + W / n * (.86 if m.l == 0 else 1), .0, 3.35), (x + W / n * (.86 if m.l == 0 else 1), 1.5 + R.uniform(-.12, .12), 3.0), (x, 1.5 + R.uniform(-.12, .12), 3.0)], (0, .2, 1), R.choice(('#a08a5a', '#8f7a4e', '#b09a68')), WD); m.face([(x, .0, 3.34), (x + W / n, .0, 3.34), (x + W / n, 1.45, 2.99), (x, 1.45, 2.99)], (0, -.2, -1), '#6f5c3a', WD)
    [m.bar((x, 1.35, 0), (x, 1.35, 3.02), .05, '#6b4a30', 5, mat=WD) for x in (-4.4, -1.5, 1.5, 4.4)]; creneaux(m, W, H, D)


@kit('mc', 5.4, 9.8, 3, rare=.35)
def tighremt(m):
    """a tower of packed earth, narrower to the top, its crown in patterns of raised brick"""
    W, H, D = 5.4, 9.8, 6; d = O(0, .1, 1.2, 2.3, d=.5); F = [O(-1.2, 4.2, .5, .8, d=.3), O(1.2, 4.2, .5, .8, d=.3), O(0, 6.2, .5, .8, d=.3)]; body(m, W, H, D, [d] + F, EARTH, AD, 1); frame(m, d, 0, .14, .05, sill=False, paint=2); door(m, d, 0, W_, True, paint=2); [m.face([(o.x0, -.28, o.z), (o.x1, -.28, o.z), (o.x1, -.28, o.z1), (o.x0, -.28, o.z1)], (0, 1, 0), DARK) or reja(m, o, .0) for o in F]
    if m.l < 2:
        for z in (7.3, 7.9, 8.5):
            n = 9 if m.l == 0 else 5
            for i in range(n):
                x = -W / 2 + .4 + (W - .8) * i / (n - 1); m.box(x - .15, x + .15, 0, .06, z, z + .14, EARTH, AD, skip='b', paint=1); m.l == 0 and i < n - 1 and m.box(x + .17, x + .31, 0, .06, z + .18, z + .34, EARTH, AD, skip='b', paint=1)
    for s in (-1, 1): x = s * (W / 2 - .35); m.box(x - .42, x + .42, -.5, .16, -1.6, H + .2, EARTH, AD, skip='u', paint=1); m.box(x - .3, x + .3, -.45, .1, H + .2, H + .8, EARTH, AD, skip='u', paint=1); m.l < 2 and m.box(x - .14, x + .14, -.35, .02, H + .8, H + 1.15, EARTH, AD, skip='u', paint=1)
    m.box(-W / 2, W / 2, -.4, .06, H - .1, H + .1, EARTH, AD, paint=1); m.face([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, -D, H), (-W / 2, -D, H)], (0, 0, 1), EARTH, AD, 1)


@kit('mc', 12.0, 8.0, 2, things=[['tavolini', -.3, .9], ['tavolini', .05, .9], ['tavolini', .34, .9]])
def arcades(m):
    """the new town's arcade: four arches to walk under, shutters above"""
    W, H, D = 12.0, 8.0, 10; X = (-4.5, -1.5, 1.5, 4.5); A = [O(x, .05, 2.3, 3.5, 1.15, d=2.4) for x in X]; F = rows(X, 4.9, 1.1, 1.8, d=.2); body(m, W, H, D, A + F); m.face([(-W / 2, -2.4, 0), (W / 2, -2.4, 0), (W / 2, 0, 0), (-W / 2, 0, 0)], (0, 0, 1), '#9a8a74', GR)
    for i, o in enumerate(A): recess(m, o, W, '#8a6444', WD, 0); m.l < 2 and (m.face([(o.x0 + .2, -2.36, .5), (o.x1 - .2, -2.36, .5), (o.x1 - .2, -2.36, 2.6), (o.x0 + .2, -2.36, 2.6)], (0, 1, 0), GLASS, IR, 0, 1, .85), surround(m, o, 0, .18, .04, '#d8c6a6', sill=False))
    for o in F: window(m, o, 0, sur='#d8c6a6'); iron(m, o.x - .8, o.x + .8, o.z - .02, .45, '#cbb695')
    creneaux(m, W, H, D, 1.0, .5); cables(m, W, 4.3, -5.6)


@kit('mc', 7.6, 5.2, 2)
def dar(m):
    """a plain house: washed wall, two doors, a roof terrace with a reed screen and a dish"""
    W, H, D = 7.6, 4.6, 8; G = [O(-2.2, .1, 1.1, 2.4, d=.3), O(1.6, .1, 2.2, 2.4, d=.3)]; F = [O(-.3, 1.5, .8, .9, d=.2), O(2.9, 3.2, .6, .7, d=.2), O(-2.4, 3.2, .6, .7, d=.2)]; body(m, W, H, D, G + F); frame(m, G[0], 0, .1, .04, sill=False, paint=2); door(m, G[0], 0, W_, True, paint=2); o = G[1]; m.face([(o.x0, -.28, o.z), (o.x1, -.28, o.z), (o.x1, -.28, o.z1), (o.x0, -.28, o.z1)], (0, 1, 0), '#8f9a96', ZN, 0, .2)
    for o in F: surround(m, o, 0, .1, .03, '#d8c6a6'); glazing(m, o, 0, '#6b4a36'); reja(m, o, .03)
    creneaux(m, W, H, D, .9, .25); m.box(-1.6, 3.2, -3.4, -3.3, H, H + 1.6, '#a08a5a', WD); m.l < 2 and (m.bar((-2.8, -1.2, H - .2), (-2.8, -1.2, H + 1.0), .03, '#8a8d8c', 4), m.ball((-2.8, -1.1, H + 1.1), .38, '#d8d8d2', .5, 8, 4)); pot(m, -.9, .35); m.leaves(300, lambda R: (2.2 + R.gauss(0, .9), .1 + abs(R.gauss(0, .12)), H - .2 - abs(R.gauss(0, .8))), ('#b53a6a', '#c9467a', '#d85a8a', '#4f6a38', '#5d7a42'), .14, (0, 1, .2)); cables(m, W, 3.0, -3.4)


@kit('mc', 6.8, 5.6, 1, rare=.3)
def jnane(m):
    """a garden wall with palms and bougainvillea over it"""
    W, H, D = 6.8, 3.6, 8; g = O(-1.2, .1, 1.6, 2.5, .8, 'p', d=.45); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], EARTH, AD, 1); horseshoe(m, g, 0); door(m, g, 0, W_, True, paint=2); creneaux(m, W, H, .4, .55, .38); m.face([(-W / 2, -.45, -1.6), (W / 2, -.45, -1.6), (W / 2, -.45, H), (-W / 2, -.45, H)], (0, -1, 0), EARTH, AD, 1)
    m.leaves(520, lambda R: (R.uniform(-.2, 3.3), .05 + abs(R.gauss(0, .16)), H + .3 - abs(R.gauss(0, 1.0))), ('#b53a6a', '#c9467a', '#d85a8a', '#a83a7a', '#4f6a38', '#5d7a42'), .16, (0, 1, .2))
    for x, y, h in ((-2.2, -2.6, 8.4), (1.6, -3.4, 7.2)):
        m.bar((x, y, -.4), (x + .25, y, h), .2, '#8a7558', 7 if m.l == 0 else 4, .15, WD); R = random.Random(int(h * 7))
        for i in range((22, 12, 7)[m.l]):
            a = math.tau * i / (22, 12, 7)[m.l] + R.random() * .3; e = R.uniform(-.2, .9); L = R.uniform(2.0, 2.7); c = (x + .25, y, h); P = [(c[0] + math.cos(a) * L * t * math.cos(e * .6), c[1] + math.sin(a) * L * t * math.cos(e * .6), c[2] + L * (e * t * .9 - 1.0 * t * t)) for t in (0, .35, .7, 1)]; s = (-math.sin(a) * .3, math.cos(a) * .3)
            for (p, q, w0, w1) in zip(P, P[1:], (.15, 1, .8), (1, .8, .05)): m.face([(p[0] - s[0] * w0, p[1] - s[1] * w0, p[2] - .12 * w0), (q[0] - s[0] * w1, q[1] - s[1] * w1, q[2] - .12 * w1), q, p], (0, 0, 1), '#5d7440', IR, smooth=[Z] * 4); m.face([(p[0] + s[0] * w0, p[1] + s[1] * w0, p[2] - .12 * w0), (q[0] + s[0] * w1, q[1] + s[1] * w1, q[2] - .12 * w1), q, p], (0, 0, 1), '#6f864c', IR, smooth=[Z] * 4)



@kit('mc', 11.6, 7.6, 1)
def rempart(m):
    """twelve metres of the red ramparts: packed earth in lifts a metre high, the holes the scaffolding left, merlons"""
    W, H, D = 11.6, 7.6, 2.4; R = m.r; n = 8 if m.l == 0 else 4
    wall(m, -W / 2, W / 2, -1.6, H, 0, [], EARTH, PL, 1, splits=[.6, 1.7, 2.8, 3.9, 5.0, 6.1]); m.face([(-W / 2, -D, -1.6), (W / 2, -D, -1.6), (W / 2, -D, H), (-W / 2, -D, H)], (0, -1, 0), EARTH, PL, 1); [m.face([(x, 0, -1.6), (x, -D, -1.6), (x, -D, H), (x, 0, H)], (q, 0, 0), EARTH, PL, 1) for x, q in ((-W / 2, -1), (W / 2, 1))]; m.face([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, -D, H), (-W / 2, -D, H)], (0, 0, 1), EARTH, PL, 1)
    if m.l < 2:
        for j, z in enumerate((1.15, 2.25, 3.35, 4.45, 5.55, 6.65)):
            for i in range(n):
                x = -W / 2 + (i + .5 + .25 * (j % 2)) * W / n + R.uniform(-.12, .12)
                if abs(x) < W / 2 - .2 and R.random() < .86: m.box(x - .08, x + .08, .001, .012, z - .08, z + .08, '#241a14', IR, skip='blrtu')
    k = 11
    for i in range(k if m.l < 2 else 6): q = k if m.l < 2 else 6; x = -W / 2 + (i + .5) * W / q; w = W / q * .6; m.box(x - w / 2, x + w / 2, -.5, 0, H, H + .62, EARTH, PL, skip='u', paint=1); m.l < 2 and m.face([(x - w / 2, 0, H + .62), (x + w / 2, 0, H + .62), (x, -.1, H + .95), (x, -.1, H + .95)][:3], (0, 1, .3), EARTH, PL, 1)
    m.l < 2 and m.face([(-W / 2, .55, 0), (W / 2, .55, 0), (W / 2, 0, .75), (-W / 2, 0, .75)], (0, 1, 1), '#e0cdb8', AD, 1)


@kit('mc', 6.4, 9.8, 1, rare=.5)
def bastion(m):
    """one of the wall's square towers, standing forward of it"""
    W, H, D = 6.4, 9.8, 5; y = .9; wall(m, -W / 2 + .3, W / 2 - .3, -1.6, H, y, [], EARTH, PL, 1, splits=[1.2, 3.2, 5.2, 7.2]); [m.face([(x, y, -1.6), (x, -D, -1.6), (x, -D, H), (x, y, H)], (q, 0, 0), EARTH, PL, 1) for x, q in ((-W / 2 + .3, -1), (W / 2 - .3, 1))]; m.face([(-W / 2 + .3, y, H), (W / 2 - .3, y, H), (W / 2 - .3, -D, H), (-W / 2 + .3, -D, H)], (0, 0, 1), EARTH, PL, 1)
    m.box(-W / 2 + .2, W / 2 - .2, -D, y + .08, H - 1.1, H - .9, '#f0e6dc', PL, skip='b', paint=1); [m.box(x - .42, x + .42, y - .5, y, H, H + .8, EARTH, PL, skip='u', paint=1) for x in (-2.4, -.8, .8, 2.4)]
    if m.l < 2: [m.box(x - .08, x + .08, y, y + .012, z - .08, z + .08, '#241a14', IR, skip='blrtu') for z in (1.2, 2.3, 3.4, 4.5, 5.6, 6.7, 7.8) for x in (-2, -.7, .7, 2)]; m.box(-.13, .13, y, y + .012, 5.9, 6.9, '#241a14', IR, skip='blrtu'); m.leaves(60, lambda R: (R.gauss(0, .5), -1.5 + R.gauss(0, .5), H + 1.0 + R.gauss(0, .12)), ('#6b5640', '#8a7050', '#57452f'), .34, (0, .2, 1))


NOTE = {'eu': 'A town of the Basque coast', 'as': 'An Asturian village', 'bc': 'A city of 1900', 'nb': 'The north of France', 'al': 'The Alps of the Dauphiné', 'mc': 'Morocco'}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_medi.py')
