"""Madrid: the Gran Vía of the 1920s, the palaces and flats of the Paseo de Recoletos and the Paseo del Prado. [madrid treatment, 24 Dec 2026]
(owner: "give Gran Vía its own character"; his choice: a theatre street of tall pale stone, corner towers, cinema fronts)

    python3 tools/blender/town/town_madrid.py [name …]        → models/town/town-md.json

The street: mdtorre a front with a round temple and a dome on its roof, mdcine a picture palace, mdcolumnas three floors behind giant columns, mdmiradores white glazed bays, mddeco a stepped top with a lantern, mdloggia an arcade
under the eaves, mdhotel a canopy, flags and red blinds, mdgaleria a narrow one. The boulevards: mdpalacete, mdrosa, mdladrillo (brick, horseshoe arches), mdritz (a white hotel, domed ends), mdbanco (a bank with its clock).
Paint: 1 the wall's, 2 the joinery, 3 the cloths' (scene "oldTown.trims"). The signs on the roofs are not here: toolbox/city/sign-wave.js. No names, no real house. Axes and everything else: town.py.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
T.PL = T.GR = T.IR      # (clean stone: see town_leman.py)
import town_medi as T2
T2.PL = T2.GR = T.IR
from town import BR, GLASS, IR, IRON, O, OAK, SL, TI, WD, ZN, awning, body, door, glazing, house, lamp, surround
from functools import partial
from town_medi import iron, mansard, mirador, shop
mirador = partial(mirador, mat=IR)      # (painted iron and wood without a grain: white bays looked streaked)
W_, STONE, CUT, DEEP, FOOT, SLATE, GILT, BRICK = '#ffffff', '#efe5cf', '#ddcfb2', '#b9a988', '#cfc2a6', '#4f5a63', '#c9983a', '#a4583f'
SETS = []
def _ends(m, W, H, D):
    """the ends of a row are seen at every side street: a stone foot, courses, three windows a floor in cut frames, some lit, a balcony on the lower ones"""
    n = 3; fh = 3.3; F = max(1, int((H - 5.6) / fh)); z0 = 5.7
    for s in (-1, 1):
        q = lambda a, b, c, d, o, col, gloss=0, glow=0: m.face([(s * (W / 2 + o), a, c), (s * (W / 2 + o), b, c), (s * (W / 2 + o), b, d), (s * (W / 2 + o), a, d)], (s, 0, 0), col, IR, 0, gloss, glow, ao=.96)
        box = lambda a, b, c, d, o, col: m.box(s * W / 2, s * (W / 2 + o), a, b, c, d, col, IR)
        q(-D, 0, 0, 4.7, .02, FOOT); m.l < 2 and (box(-D, .0, 4.6, 4.95, .22, CUT), box(-D, 0, H - .5, H, .4, CUT), box(-D, 0, 0, .7, .1, DEEP)); m.l == 0 and [q(-D, 0, .75 + .55 * j, .79 + .55 * j, .03, DEEP) for j in range(7)]
        for i in range(n):
            y = -D * (i + .5) / n; q(y - .95, y + .95, .75, 3.9, .04, CUT); q(y - .75, y + .75, .85, 3.7, .06, GLASS, 1, .82 if (i + int(W * 7)) % 3 else 0); m.l < 2 and (q(y - .04, y + .04, .85, 3.7, .09, '#3a2c22'), q(y - .75, y + .75, 2.7, 2.78, .09, '#3a2c22'))
            for f in range(F):
                z = z0 + fh * f; lit = .74 if m.r.random() < .32 else 0; q(y - .84, y + .84, z - .14, z + 2.5, .05, CUT); q(y - .62, y + .62, z, z + 2.3, .07, GLASS, 1, lit)
                if m.l < 2: q(y - .035, y + .035, z, z + 2.3, .10, '#efe9dc'); q(y - .62, y + .62, z + 1.5, z + 1.56, .10, '#efe9dc'); box(y - .95, y + .95, z - .26, z - .12, .26, CUT)
                if m.l == 0 and f % 2 == 0: x = s * (W / 2 + .42); box(y - 1.05, y + 1.05, z - .2, z - .06, .5, CUT); [m.bar((x, y - 1.0, z + h), (x, y + 1.0, z + h), .022, IRON, 4) for h in (.08, .95)]; [m.bar((x, y - 1.0 + 2.0 * k / 9, z), (x, y - 1.0 + 2.0 * k / 9, z + .95), .012, IRON, 3) for k in range(10)]; [m.bar((s * W / 2, y + e, z + .95), (x, y + e, z + .95), .022, IRON, 4) for e in (-1.0, 1.0)]
T.sides = _ends
def kit(W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.append(f.__name__); return f
    return add


def band(m, W, z, h=.2, p=.12, col=CUT, x=0): m.box(x - W / 2, x + W / 2, 0, p, z, z + h, col, IR, skip='b')
def cornice(m, W, H, out=.95, col=CUT, x=0, teeth=True):
    """three steps and a row of brackets under them"""
    band(m, W, H - .95, .3, .16, col, x); band(m, W, H - .34, .34, out, col, x)
    if m.l < 2: band(m, W, H - .5, .16, out * .72, col, x)
    if m.l == 0 and teeth:
        n = round(W / .74); [m.box(x - W / 2 + W * (i + .5) / n - .12, x - W / 2 + W * (i + .5) / n + .12, 0, out * .66, H - .86, H - .5, col, IR, skip='bt') for i in range(n)]
def flatroof(m, W, H, D, rail=True):
    m.face([(-W / 2, 0, H + .06), (W / 2, 0, H + .06), (W / 2, -D, H + .06), (-W / 2, -D, H + .06)], (0, 0, 1), '#a59c8b', IR)
    if not rail: return
    m.box(-W / 2, W / 2, -.34, 0, H, H + .22, CUT, IR, skip='u'); m.box(-W / 2, W / 2, -.36, .04, H + .95, H + 1.12, CUT, IR)
    n = max(2, round(W / 3.4)); [m.box(-W / 2 + (W - .5) * i / n, -W / 2 + .5 + (W - .5) * i / n, -.4, .07, H, H + 1.25, STONE, IR, skip='u') for i in range(n + 1)]
    if m.l == 0: k = round(W / .34); [m.bar((-W / 2 + W * (i + .5) / k, -.16, H + .22), (-W / 2 + W * (i + .5) / k, -.16, H + .95), .085, STONE, 5, .06) for i in range(k)]
    elif m.l == 1: m.box(-W / 2, W / 2, -.22, -.12, H + .22, H + .95, DEEP, IR, skip='tu')
def urn(m, x, z, y=-.16, k=1): Q = [(.2, 0), (.1, .16), (.34, .55), (.36, .8), (.14, 1.0), (.03, 1.35)]; [m.bar((x, y, z + a * k), (x, y, z + b * k), r * k, CUT, 7 if m.l == 0 else 4, q * k, IR) for (r, a), (q, b) in zip(Q, Q[1:])] if m.l < 2 else None
def column(m, x, y, z0, z1, r, col=STONE, n=None):
    n = n or (12, 7, 5)[m.l]; h = z1 - z0; m.box(x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z0, z0 + r * .7, col, IR, skip='u'); m.bar((x, y, z0 + r * .7), (x, y, z1 - r * 1.8), r, col, n, r * .84)
    m.bar((x, y, z1 - r * 1.8), (x, y, z1 - r * .5), r * .84, col, n, r * 1.35); m.box(x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z1 - r * .5, z1, col, IR)
def statue(m, x, y, z, h=2.6, col='#e8dcc2'):
    """a draped figure"""
    n = 8 if m.l == 0 else 5; Q = [(.30, 0), (.25, .35), (.19, .58), (.25, .72), (.22, .82), (.07, .86)]; [m.bar((x, y, z + a * h), (x, y, z + b * h), r * h * .5, col, n, q * h * .5) for (r, a), (q, b) in zip(Q, Q[1:])]; m.ball((x, y, z + h * .93), h * .07, col, 1.15, n, 4)
    if m.l == 0: m.line([(x - .12 * h, y, z + h * .79), (x - .2 * h, y + .06 * h, z + h * .62), (x - .1 * h, y + .13 * h, z + h * .56)], h * .035, col, 5); m.line([(x + .12 * h, y, z + h * .79), (x + .24 * h, y + .04 * h, z + h * .92)], h * .035, col, 5)
def dome(m, x, y, z, r, h, col=SLATE, ribs=True):
    n = (16, 10, 6)[m.l]; k = (6, 4, 3)[m.l]; Q = [(r * math.cos(math.pi / 2 * i / k), h * math.sin(math.pi / 2 * i / k)) for i in range(k + 1)]; Q[-1] = (r * .1, h)
    for (a, p), (b, q) in zip(Q, Q[1:]): m.bar((x, y, z + p), (x, y, z + q), a, col, n, b, SL)
    if ribs and m.l < 2: [m.line([(x + math.cos(t) * a * 1.015, y + math.sin(t) * a * 1.015, z + p) for a, p in Q], .05 * r ** .5, GILT, 4) for t in [math.tau * i / 8 for i in range(8)]]
    m.bar((x, y, z + h), (x, y, z + h + r * .3), r * .16, GILT, 6, r * .1); m.ball((x, y, z + h + r * .42), r * .13, GILT, 1, 7, 4); m.bar((x, y, z + h + r * .5), (x, y, z + h + r * 1.0), .05, GILT, 4, .02)
def tempietto(m, x, y, z, r=2.6, h=4.6, col=STONE):
    """a round temple on the roof: a drum, columns, a ring, its dome"""
    n = (16, 10, 6)[m.l]; m.bar((x, y, z), (x, y, z + 1.3), r * 1.18, CUT, n, r * 1.18, caps=True); k = 8 if m.l < 2 else 5; m.bar((x, y, z + 1.3), (x, y, z + 1.3 + h), r * .66, '#e9c98e' if m.l == 2 else GLASS, n, gloss=.9 if m.l < 2 else 0, glow=.55)
    for i in range(k): t = math.tau * (i + .5) / k; column(m, x + math.cos(t) * r * .96, y + math.sin(t) * r * .96, z + 1.3, z + 1.3 + h, .23, col, 7 if m.l == 0 else 4)
    m.bar((x, y, z + 1.3 + h), (x, y, z + 1.95 + h), r * 1.2, CUT, n, r * 1.26, caps=True); dome(m, x, y, z + 1.95 + h, r * 1.05, r * 1.15)
def win(m, o, sur=CUT, head=0, lit=.34, b=.16, leaf=2, bars=2):
    """a tall window in its cut frame; head: 1 a flat hood, 2 a gable, 3 a round one"""
    surround(m, o, 0, b, .06, sur, sill=True, key=bool(o.rise)); glazing(m, o, 0, '#efe9dc', bars, leaf, .74 if m.r.random() < lit else 0)
    if not head or m.l == 2: return
    a, e, z = o.x0 - .3, o.x1 + .3, o.z1 + .26; m.box(a, e, 0, .3, z, z + .14, sur, IR, skip='b')
    if head == 2: m.face([(a, .28, z + .14), (e, .28, z + .14), (o.x, .28, z + .66)], (0, 1, 0), sur, IR); [m.face([(x, 0, z + .14), (x, .34, z + .14), (o.x, .34, z + .72), (o.x, 0, z + .72)], (s, 0, 1), sur, IR) for x, s in ((a, -1), (e, 1))]
    if head == 3:
        n = 8 if m.l == 0 else 4; P = [(o.x + (e - a) / 2 * math.cos(math.pi * i / n), z + .14 + .52 * math.sin(math.pi * i / n)) for i in range(n + 1)]; m.face([(x, .28, q) for x, q in P], (0, 1, 0), sur, IR); [m.face([(p[0], 0, p[1]), (p[0], .34, p[1]), (q[0], .34, q[1]), (q[0], 0, q[1])], (p[0] + q[0] - 2 * o.x, 0, 1), sur, IR) for p, q in zip(P, P[1:])]
def ground(m, W, n, gate, h=4.1, z=.12, arch=False, gw=2.0):
    bw = W / n; X = [-W / 2 + bw * (i + .5) for i in range(n)]; return X, [O(x, z, gw if i == gate else bw - .9, h, (bw - .9) / 2 if arch and i != gate else gw / 2 if i == gate else 0, d=.5) for i, x in enumerate(X)]
def fronts(m, G, gate, aw=(), tint=2):
    for i, o in enumerate(G):
        if i == gate: surround(m, o, 0, .24, .12, CUT, sill=False, key=True); door(m, o, 0, OAK, False, True)
        elif o.rise: surround(m, o, 0, .22, .09, CUT, sill=False, key=True); glazing(m, o, 0, '#3a2c22', 1, 3, .92, False)
        else: shop(m, o, 0, tint=tint)
        if i in aw: awning(m, o.x0 - .1, o.x1 + .1, o.z1 + .12, 1.5, .5, 8)
def rustic(m, W, z0, z1, ops, h=.5):
    """joints in the stone of the ground floor, between the openings"""
    if m.l: return
    z = z0
    while z < z1 - .1:
        cuts = sorted((o.x0 - .2, o.x1 + .2) for o in ops if o.z - .1 < z < o.z1 + .1); a = -W / 2
        for p, q in [*cuts, (W / 2, W / 2)]:
            if p - a > .12: m.box(a, p, 0, .045, z + .04, min(z1, z + h) - .02, FOOT, IR, skip='b')
            a = max(a, q)
        z += h
def grid(X, z0, fh, n, w=1.35, k=.72, top=None, **o): return [[O(x, z0 + fh * f, w, fh * (k if f < n - 1 or top is None else top), d=.3, **o) for x in X] for f in range(n)]
def flagpole(m, x, z, y=.5, cols=('#b3262a', '#e9b33a', '#b3262a')):
    m.bar((x, .02, z), (x, 2.0, z + 1.5), .035, '#e9e4d6', 5); d = (0, 2.0 / 2.5, 1.5 / 2.5)
    for i, c in enumerate(cols): a, b = (0, .25, .75, 1)[i], (0, .25, .75, 1)[i + 1]; m.face([(x, 2.0 - 1.35 * a, z + 1.5 - 1.0 * a), (x, 2.0 - 1.35 * b, z + 1.5 - 1.0 * b), (x + .12, 2.0 - 1.35 * b - .1, z - .35 - 1.0 * b), (x + .12, 2.0 - 1.35 * a - .1, z - .35 - 1.0 * a)], (1, 0, 0), c, IR); m.face([(x + .004, 2.0 - 1.35 * a, z + 1.5 - 1.0 * a), (x + .004, 2.0 - 1.35 * b, z + 1.5 - 1.0 * b), (x + .124, 2.0 - 1.35 * b - .1, z - .35 - 1.0 * b), (x + .124, 2.0 - 1.35 * a - .1, z - .35 - 1.0 * a)], (-1, 0, 0), c, IR)


# ============================================================================================== the Gran Vía
@kit(17.0, 36.0, 7, rare=.5)
def mdtorre(m):
    """tall and pale, its middle crowned with a round temple and a slate dome ribbed with gold"""
    W, H, D = 17.0, 26.4, 14; X, G = ground(m, W, 5, 2); F = grid(X, 5.7, 3.35, 6, 1.4, .72, .62); body(m, W, H, D, G + sum(F, []), STONE, IR, 1, ground=(4.95, FOOT, IR, 0)); rustic(m, W, .1, 4.7, G); fronts(m, G, 2, (0, 4)); band(m, W, 4.75, .34, .34)
    for f, R in enumerate(F):
        for i, o in enumerate(R): win(m, o, head=(2 if i == 2 else 1) if f == 0 else 0)
        if f in (0, 4): iron(m, -W / 2 + .3, W / 2 - .3, 5.55 + 3.35 * f, .85, CUT)
        else: [iron(m, o.x - 1.0, o.x + 1.0, o.z - .04, .5, CUT, brackets=False) for o in R[1:4]]
    for x in (-5.1, -1.7, 1.7, 5.1): m.box(x - .32, x + .32, 0, .26, 9.0, 18.6, CUT, IR, skip='b'); m.box(x - .46, x + .46, 0, .38, 18.6, 19.0, CUT, IR, skip='b')
    cornice(m, W, H, 1.1); flatroof(m, W, H, D); [urn(m, x, H + 1.25) for x in (-W / 2 + .3, W / 2 - .3)]; tempietto(m, 0, -3.0, H + .2, 2.6, 3.6); [statue(m, s * 4.4, -.2, H + 1.2, 2.5) for s in (-1, 1)]


@kit(21.0, 24.0, 6, rare=.42)
def mdcine(m):
    """a picture palace: a deep canopy edged with bulbs, a painted cloth over the front, three tall arches lit from inside"""
    W, H, D = 21.0, 22.0, 16; dX = (-3.9, -1.3, 1.3, 3.9); G = [O(x, .1, 2.2, 3.1, d=1.1) for x in dX] + [O(x, .12, 4.2, 3.3, d=.5) for x in (-8.0, 8.0)]; A = [O(x, 6.4, 3.0, 11.2, 1.5, d=.55) for x in (-4.3, 0, 4.3)]; S_ = [O(s * 8.6, z, 1.3, 2.2, d=.3) for s in (-1, 1) for z in (6.4, 10.0, 13.6)]
    body(m, W, H, D, G + A + S_, STONE, IR, 1, ground=(4.6, '#3a2a2c', IR, 0)); [glazing(m, o, 0, GILT, 1, 2, .95, False) for o in G[:4]]; [shop(m, o, 0) for o in G[4:]]
    for o in A: surround(m, o, 0, .3, .16, CUT, sill=True, key=True); glazing(m, o, 0, '#5a4a36', 6, 4, .78, False)
    for o in S_: win(m, o, head=1); iron(m, o.x - .95, o.x + .95, o.z - .04, .6, CUT, brackets=False)
    # the canopy
    z = 4.25; m.box(-6.4, 6.4, 0, 3.0, z, z + .9, '#7a1f24', IR, skip='b'); m.face([(-6.2, .1, z - .01), (6.2, .1, z - .01), (6.2, 2.9, z - .01), (-6.2, 2.9, z - .01)], (0, 0, -1), '#ffe0a0', IR, glow=.9); m.box(-6.45, 6.45, 0, 3.05, z + .84, z + .96, GILT, IR, skip='b'); m.box(-6.45, 6.45, 0, 3.05, z - .06, z + .06, GILT, IR, skip='b')
    m.face([(-5.6, 3.02, z + .14), (5.6, 3.02, z + .14), (5.6, 3.02, z + .78), (-5.6, 3.02, z + .78)], (0, 1, 0), '#fff1cf', IR, glow=.85)
    if m.l < 2: [m.ball((-6.3 + 12.6 * i / (30 if m.l == 0 else 14), 3.1, q), .07 if m.l == 0 else .11, '#ffe9b4', 1, 5, 3, glow=1) for i in range(31 if m.l == 0 else 15) for q in (z, z + .9)]
    if m.l == 0: [m.box(-5.2 + i * .62, -4.86 + i * .62, 3.02, 3.04, z + .26, z + .66, '#7a1f24', IR, skip='b') for i in range(17) if i % 6 != 4]
    # the painted cloth: a night at sea, the moon, a ship, two lovers' profiles left out: shapes only
    zc, yc = 18.3, .22
    band(m, 15.0, 17.95, .3, .5); cornice(m, W, H, .9); flatroof(m, W, H, D, False); m.box(-5.5, 5.5, -.5, .1, H, H + 1.5, STONE, IR, skip='u'); m.box(-3.2, 3.2, -.5, .14, H + 1.5, H + 2.6, STONE, IR, skip='u'); band(m, 6.8, H + 2.6, .2, .3)
    if m.l < 2: [statue(m, s * 7.6, -.1, H, 2.4) for s in (-1, 1)]
    m.box(-8.9, 8.9, 0, .2, 18.2, 21.0, '#243a5e', IR, skip='b')      # the frieze of coloured tiles
    if m.l < 2: [m.face([(-8.4 + i * 1.4, .21, 18.4), (-7.3 + i * 1.4, .21, 18.4), (-7.85 + i * 1.4, .21, 20.6)], (0, 1, 0), (GILT, '#c8553a', '#e9dcc0')[i % 3], IR, gloss=.4, glow=.12) for i in range(12)]


@kit(18.6, 28.4, 7)
def mdcolumnas(m):
    """an arcade of shops, three floors behind six giant columns, an attic with statues"""
    W, H, D = 18.6, 26.6, 14; X, G = ground(m, W, 5, 2, 4.3, arch=True, gw=2.2); F = grid(X, 6.1, 3.3, 6, 1.4, .72, .6); body(m, W, H, D, G + sum(F, []), STONE, IR, 1, ground=(5.3, FOOT, IR, 0)); rustic(m, W, .1, 5.1, G); fronts(m, G, 2)
    band(m, W, 5.1, .4, .9); [column(m, x, .52, 5.5, 15.6, .42) for x in [-W / 2 + .5 + (W - 1.0) * i / 5 for i in range(6)]]; band(m, W, 15.6, .8, .98); m.box(-W / 2, W / 2, 0, 1.15, 16.4, 16.62, CUT, IR, skip='b')
    for f, R in enumerate(F):
        for i, o in enumerate(R): win(m, o, head=(3 if i % 2 else 2) if f == 1 else 0, lit=.4)
        if f in (1, 2): [iron(m, o.x - .95, o.x + .95, o.z - .04, .3, CUT, brackets=False) for o in R]
    iron(m, -W / 2 + .3, W / 2 - .3, 16.7, .95, CUT, brackets=False); band(m, W, 22.4, .24, .2); cornice(m, W, H, 1.0); flatroof(m, W, H, D); [statue(m, x, -.16, H + 1.25, 2.1) for x in (-W / 2 + .5, W / 2 - .5)] if m.l < 2 else None


@kit(15.0, 27.6, 7)
def mdmiradores(m):
    """two stacks of white glazed bays and a line of iron balconies between them"""
    W, H, D = 15.0, 25.6, 13; X, G = ground(m, W, 4, 1); F = grid(X, 5.6, 3.3, 6, 1.3, .72, .6); body(m, W, H, D, G + sum(F, []), STONE, IR, 1, ground=(4.9, FOOT, IR, 0)); rustic(m, W, .1, 4.7, G); fronts(m, G, 1, (2, 3)); band(m, W, 4.7, .32, .3)
    for f, R in enumerate(F):
        for i, o in enumerate(R): win(m, o, head=1 if f == 0 else 0) if i in (1, 2) or f == 5 else None
        iron(m, X[1] - 1.1, X[2] + 1.1, 5.45 + 3.3 * f, .75, CUT) if f < 5 else None
    [mirador(m, x, 2.9, 5.3, 21.8, 1.0, 3.3, '#f4efe4', 0) for x in (X[0], X[3])]; [m.box(x - 1.6, x + 1.6, 0, 1.1, 21.8, 22.05, CUT, IR, skip='b') for x in (X[0], X[3])]; cornice(m, W, H, .95); flatroof(m, W, H, D)
    for x in (X[0], X[3]): m.box(x - 1.7, x + 1.7, -3.2, .1, H, H + 2.9, STONE, IR, skip='u'); o = O(x, H + .5, 1.5, 1.9, .75, d=.0); glazing(m, o, .14, '#efe9dc', 1, 2, .7); n = (10, 8, 5)[m.l]; m.bar((x, -1.55, H + 2.9), (x, -1.55, H + 5.2), 1.9, SLATE, 4, .15, SL); m.ball((x, -1.55, H + 5.4), .2, GILT, 1, 6, 4)


@kit(16.0, 33.0, 8, rare=.6)
def mddeco(m):
    """all lines upwards: piers from pavement to sky, a top in three steps, a glass lantern lit at night"""
    W, H, D = 16.0, 27.0, 14; X, G = ground(m, W, 5, 2, 4.4); F = grid(X, 5.7, 3.05, 7, 1.7, .74); body(m, W, H, D, G + sum(F, []), STONE, IR, 1, ground=(5.0, '#5a4a40', IR, 0)); fronts(m, G, 2)
    for R in F:
        for o in R: glazing(m, o, 0, '#4a3f36', 1, 3, .74 if m.r.random() < .42 else 0); m.box(o.x0, o.x1, -.1, .05, o.z - .66, o.z, '#8a5a3a', IR, skip='b')
    for i in range(6): x = -W / 2 + .3 + (W - .6) * i / 5; m.box(x - .42, x + .42, 0, .42, 5.0, H + (1.6 if i in (2, 3) else .7), STONE, IR, skip='b'); m.l < 2 and m.box(x - .16, x + .16, .4, .54, 5.4, H + (2.2 if i in (2, 3) else 1.1), CUT, IR, skip='b')
    band(m, W, 4.7, .34, .6, GILT if m.l == 9 else CUT); flatroof(m, W, H, D, False)
    for w, z0, z1, y in ((10.2, H, H + 3.0, -1.2), (6.2, H + 3.0, H + 5.2, -2.2)):
        m.box(-w / 2, w / 2, -8, y, z0, z1, STONE, IR, skip='u'); n = round(w / 1.5)
        if m.l < 2: [m.box(-w / 2 + w * (i + .5) / n - .1, -w / 2 + w * (i + .5) / n + .1, y, y + .16, z0, z1 + .4, CUT, IR, skip='b') for i in range(n)]
    k = (10, 8, 6)[m.l]; m.bar((0, -4.6, H + 5.2), (0, -4.6, H + 8.2), 1.25, '#ffdf9e', k, 1.05, glow=.9); m.bar((0, -4.6, H + 8.2), (0, -4.6, H + 9.2), 1.35, SLATE, k, .2); m.bar((0, -4.6, H + 9.2), (0, -4.6, H + 12.2), .06, IRON, 4, .03)
    [flagpole(m, x, 8.4) for x in (-3.2, 3.2)] if m.l < 2 else None


@kit(17.4, 28.0, 7)
def mdloggia(m):
    """a cloister in the air: round arches on slim columns under a deep tiled eave"""
    W, H, D = 17.4, 26.0, 14; X, G = ground(m, W, 4, 0); F = grid(X, 5.7, 3.4, 4, 1.45, .72); n = 7; bw = (W - 1.2) / n; L = [O(-W / 2 + .6 + bw * (i + .5), 20.4, bw - .42, 3.9, (bw - .42) / 2, d=1.8) for i in range(n)]
    body(m, W, H, D, G + sum(F, []) + L, STONE, IR, 1, ground=(5.0, FOOT, IR, 0)); rustic(m, W, .1, 4.8, G); fronts(m, G, 0, (1, 2, 3)); band(m, W, 4.8, .34, .3)
    for f, R in enumerate(F):
        for i, o in enumerate(R): win(m, o, head=2 if f == 0 else 1 if f == 1 else 0)
        iron(m, -W / 2 + .3, W / 2 - .3, 5.55 + 3.4 * f, .8, CUT) if f in (0, 3) else [iron(m, o.x - 1.05, o.x + 1.05, o.z - .04, .5, CUT, brackets=False) for o in R]
    band(m, W, 19.7, .4, .5)
    for o in L: surround(m, o, 0, .15, .08, CUT, sill=False); m.face([(o.x0, -1.79, o.z), (o.x1, -1.79, o.z), (o.x1, -1.79, o.z1), (o.x0, -1.79, o.z1)], (0, 1, 0), '#ffcf8a', IR, glow=.42); iron(m, o.x0, o.x1, o.z + .02, .1, CUT, .9, False) if m.l < 2 else None
    T.eaves(m, W, H, D, 1.3, .34, .6, col='#b06a48')


@kit(14.6, 27.0, 7, things=[['vasi', -.14, .8], ['vasi', .14, .8]])
def mdhotel(m):
    """an hotel: a glass canopy, red blinds on every floor, flags, clipped trees at the door"""
    W, H, D = 14.6, 23.6, 13; X, G = ground(m, W, 5, 2, 4.0, gw=2.3); F = grid(X, 5.4, 3.0, 6, 1.25, .74); body(m, W, H, D, G + sum(F, []), STONE, IR, 1, ground=(4.7, FOOT, IR, 0)); rustic(m, W, .1, 4.5, G); fronts(m, G, 2)
    m.box(-2.0, 2.0, 0, 2.4, 4.0, 4.14, IRON, IR, skip='b'); m.face([(-1.9, .1, 3.99), (1.9, .1, 3.99), (1.9, 2.3, 3.99), (-1.9, 2.3, 3.99)], (0, 0, -1), '#ffe2a8', IR, glow=.9); band(m, W, 4.5, .3, .3)
    for f, R in enumerate(F):
        for i, o in enumerate(R):
            win(m, o, lit=.45); iron(m, o.x - .85, o.x + .85, o.z - .04, .5, CUT, brackets=False) if f else None
            if (f * 3 + i) % 7 != 3: awning(m, o.x0 - .1, o.x1 + .1, o.z1 + .1, .9, .6, 3)
    iron(m, -W / 2 + .3, W / 2 - .3, 5.26, .8, CUT); mansard(m, W, H, D, X[::2], 3.0, SLATE, '#8f979c'); [flagpole(m, x, 7.6) for x in (X[1] + 1.45, X[3] - 1.45)] if m.l < 2 else None


@kit(10.2, 25.4, 7)
def mdgaleria(m):
    """a narrow one: one wide bay of glass up its middle, a gable with a clock-round window"""
    W, H, D = 10.2, 23.6, 13; X, G = ground(m, W, 3, 0); F = grid((X[0], X[2]), 5.6, 3.3, 5, 1.25, .72); body(m, W, H, D, G + sum(F, []), STONE, IR, 1, ground=(4.9, FOOT, IR, 0)); rustic(m, W, .1, 4.7, G); fronts(m, G, 0, (1, 2)); band(m, W, 4.7, .32, .3)
    for f, R in enumerate(F): [(win(m, o, head=1 if f == 0 else 0), iron(m, o.x - .95, o.x + .95, o.z - .04, .55, CUT, brackets=m.l == 0)) for o in R]
    mirador(m, 0, 3.6, 5.3, 21.6, 1.0, 3.26, '#3f4a44', 0); cornice(m, W, H, .9); flatroof(m, W, H, D, False); n = 12 if m.l == 0 else 6; P = [(-2.6, H), (2.6, H), *[(2.6 * math.cos(math.pi * i / n), H + .6 + 2.4 * math.sin(math.pi * i / n)) for i in range(n + 1)]]; m.face([(x, .08, z) for x, z in P], (0, 1, 0), STONE, IR, 1); [m.face([(p[0], .2, p[1]), (q[0], .2, q[1]), (q[0], -1.2, q[1]), (p[0], -1.2, p[1])], (p[0] + q[0], 0, 2), CUT, IR) for p, q in zip(P[2:], P[3:])]
    m.face([(.85 * math.cos(math.tau * i / 14), .12, H + 1.3 + .85 * math.sin(math.tau * i / 14)) for i in range(14)], (0, 1, 0), '#ffe2ac', IR, glow=.7)


# ============================================================================================== the boulevards
@kit(22.0, 17.0, 4, rare=.4)
def mdpalacete(m):
    """a banker's palace: a porch of four columns, a gable full of figures, a balustrade"""
    W, H, D = 22.0, 14.2, 14; X = [-W / 2 + W * (i + .5) / 7 for i in range(7)]; G = [O(x, 1.1, 1.5, 2.7, .3, d=.32) if i != 3 else O(x, .3, 2.2, 3.9, 1.1, d=.6) for i, x in enumerate(X)]; F = [O(x, 6.2, 1.5, 2.9, d=.3) for x in X] + [O(x, 11.0, 1.4, 1.5, d=.3) for x in X]
    body(m, W, H, D, G + F, STONE, IR, 1, ground=(5.3, FOOT, IR, 0)); rustic(m, W, .1, 5.1, G); [win(m, o, lit=.4) for i, o in enumerate(G) if i != 3]; surround(m, G[3], 0, .26, .12, CUT, sill=False, key=True); door(m, G[3], 0, OAK, False, True); [win(m, o, head=(2, 3)[i % 2] if i < 7 else 0) for i, o in enumerate(F)]
    band(m, W, 5.1, .36, .3); iron(m, X[0] - 1.1, X[1] + 1.1, 6.05, .8, CUT); iron(m, X[5] - 1.1, X[6] + 1.1, 6.05, .8, CUT); [column(m, x, 1.35, 5.4, 12.9, .42) for x in (-4.5, -1.55, 1.55, 4.5)]; [m.box(x - .6, x + .6, .6, 1.95, -.4, 5.0, FOOT, IR, skip='u') for x in (-4.5, -1.55, 1.55, 4.5)]; m.box(-5.3, 5.3, 0, 2.05, 5.0, 5.4, CUT, IR, skip='b'); m.box(-5.3, 5.3, 0, 2.05, 12.9, 13.9, CUT, IR, skip='b')
    cornice(m, W, H, .9); flatroof(m, W, H, D); m.face([(-5.5, 2.0, H - .2), (5.5, 2.0, H - .2), (0, 2.0, H + 2.5)], (0, 1, 0), STONE, IR); [m.face([(s * 5.7, 2.2, H - .2), (0, 2.2, H + 2.7), (0, -3, H + 2.7), (s * 5.7, -3, H - .2)], (s, 0, 2), CUT, IR) for s in (-1, 1)]
    if m.l < 2: [statue(m, x, 2.0, H, 1.0 + .7 * (1 - abs(x) / 3.4)) for x in (-3.2, -1.7, 0, 1.7, 3.2)]; [urn(m, x, H + 1.2) for x in (-W / 2 + .3, W / 2 - .3)]


@kit(13.6, 23.2, 6)
def mdrosa(m):
    """painted flats: white frames, a stack of white glass bays, a slate roof"""
    W, H, D = 13.6, 19.6, 12; X, G = ground(m, W, 4, 1, 3.6); F = grid(X, 5.0, 3.15, 5, 1.2, .72, .58); body(m, W, H, D, G + sum(F, []), W_, IR, 1, ground=(4.4, FOOT, IR, 0)); rustic(m, W, .1, 4.2, G); fronts(m, G, 1, (2, 3)); band(m, W, 4.2, .3, .24, STONE)
    for f, R in enumerate(F):
        for i, o in enumerate(R):
            if i == 3 and f < 4: continue
            win(m, o, STONE, head=1 if f < 2 else 0); iron(m, o.x - .9, o.x + .9, o.z - .04, .55, STONE, brackets=False)
    mirador(m, X[3], 2.5, 4.8, 17.3, .95, 3.13, '#f6f1e6', 0); [m.box(s * W / 2 - s * (.6 if j % 2 else .4), s * W / 2, 0, .06, 4.6 + j * .5, 5.06 + j * .5, STONE, IR, skip='b') for s in (-1, 1) for j in range(28)] if m.l == 0 else None; cornice(m, W, H, .8, STONE); mansard(m, W, H, D, X[::2], 2.9, SLATE, '#8f979c')


@kit(16.4, 21.0, 5, rare=.45)
def mdladrillo(m):
    """red brick after the Moorish fashion: horseshoe arches, bands of pale stone, blue tiles under the eave"""
    W, H, D = 16.4, 18.4, 13; X, G = ground(m, W, 5, 2, 3.7, gw=2.2); F = grid(X, 5.3, 3.5, 4, 1.35, .74, .62, rise=.67); body(m, W, H, D, G + sum(F, []), BRICK, BR, 0, ground=(4.6, FOOT, IR, 0)); rustic(m, W, .1, 4.4, G); fronts(m, G, 2, (0, 4)); band(m, W, 4.4, .3, .24, STONE)
    for f, R in enumerate(F):
        for o in R: surround(m, o, 0, .24, .09, '#e9dcc0', sill=True, key=True); glazing(m, o, 0, '#4a3226', 2, 2, .74 if m.r.random() < .35 else 0); iron(m, o.x - .95, o.x + .95, o.z - .04, .55, STONE, brackets=False)
        band(m, W, 5.0 + 3.5 * f, .16, .07, '#e9dcc0'); band(m, W, 6.9 + 3.5 * f, .16, .05, '#e9dcc0') if m.l < 2 and f < 3 else None
    m.box(-W / 2, W / 2, 0, .1, H - 1.7, H - .7, '#2f5f8a', IR, skip='b', gloss=.4); n = 24 if m.l == 0 else 8; m.l < 2 and [m.box(-W / 2 + W * (i + .5) / n - .16, -W / 2 + W * (i + .5) / n + .16, .1, .13, H - 1.46, H - .94, '#e9dcc0', IR, skip='b') for i in range(n)]; T.eaves(m, W, H, D, 1.1, .36, .5, col='#a85f45')


@kit(27.0, 27.0, 6, rare=.15)
def mdritz(m):
    """a white hotel of 1910: a domed round tower at each end, awnings, a terrace of lamps over the door"""
    W, H, D = 27.0, 19.0, 15; X = [-8.4 + 2.8 * i for i in range(7)]; G = [O(x, .5, 1.6, 3.3, .8, d=.35) if i != 3 else O(x, .1, 2.4, 3.8, 1.2, d=.5) for i, x in enumerate(X)]; F = [[O(x, 5.4 + 3.2 * f, 1.3, 2.35, d=.28) for x in X] for f in range(4)]; w = '#f7f3ea'
    body(m, W, H, D, G + sum(F, []), w, IR, 0, ground=(4.6, '#ece4d2', IR, 0)); [win(m, o, w, lit=.8) for i, o in enumerate(G) if i != 3]; surround(m, G[3], 0, .24, .12, w, sill=False, key=True); door(m, G[3], 0, OAK, False, True); m.box(-2.6, 2.6, 0, 2.6, 4.2, 4.4, w, IR, skip='b'); band(m, W, 4.45, .3, .3, w); m.face([(-2.4, .1, 4.19), (2.4, .1, 4.19), (2.4, 2.5, 4.19), (-2.4, 2.5, 4.19)], (0, 0, -1), '#ffe2a8', IR, glow=.9); [column(m, x, 2.2, 0, 4.2, .16, w, 6) for x in (-2.3, 2.3)]
    for f, R in enumerate(F):
        for i, o in enumerate(R): win(m, o, w, head=(3 if i % 2 else 2) if f == 0 else 0, lit=.5); iron(m, o.x - .95, o.x + .95, o.z - .04, .6, w, brackets=False); f in (0, 2) and awning(m, o.x0 - .1, o.x1 + .1, o.z1 + .1, .85, .55, 3)
    cornice(m, W, H, .9, w); mansard(m, W, H, D, X[1:6:2], 3.2, SLATE, '#8f979c')
    for s in (-1, 1):
        x, n, r = s * 11.7, (16, 10, 7)[m.l], 2.7; m.bar((x, -.7, -.5), (x, -.7, H + 1.2), r, w, n, r)
        for f in range(6):
            z = 1.0 + 3.55 * f
            for t in (.35, .5, .65): a = math.pi * t; m.face([(x + math.cos(a + d) * (r + .05), -.7 + math.sin(a + d) * (r + .05), q) for d, q in ((-.2, z), (.2, z), (.2, z + 2.2), (-.2, z + 2.2))], (math.cos(a), math.sin(a), 0), GLASS, IR, 0, 1, .74 if m.r.random() < .5 else 0)
            m.l < 2 and m.bar((x, -.7, z - .55), (x, -.7, z - .33), r + .14, '#ece4d2', n, r + .14, caps=True)
        m.bar((x, -.7, H + 1.2), (x, -.7, H + 1.7), r + .4, w, n, r + .5, caps=True); dome(m, x, -.7, H + 1.7, r * 1.02, 3.6)
    [flagpole(m, x, 9.2) for x in (-1.4, 1.4)] if m.l < 2 else None


@kit(25.0, 24.0, 5, rare=.1)
def mdbanco(m):
    """a bank like a fortress: a stone foot, figures carrying a balcony, columns two floors high, a clock over the roof"""
    W, H, D = 25.0, 18.2, 15; X = [-W / 2 + W * (i + .5) / 7 for i in range(7)]; G = [O(x, .9, 1.7, 3.6, .85, d=.6) if i != 3 else O(x, .1, 2.8, 5.0, 1.4, d=.9) for i, x in enumerate(X)]; F = [O(x, 7.2, 1.6, 3.3, .8, d=.4) for x in X] + [O(x, 12.2, 1.5, 2.3, d=.35) for x in X]
    body(m, W, H, D, G + F, STONE, IR, 1, ground=(6.2, FOOT, IR, 0)); rustic(m, W, .1, 5.9, G, .62)
    for i, o in enumerate(G):
        if i == 3: surround(m, o, 0, .34, .2, CUT, sill=False, key=True); door(m, o, 0, '#4a3a22', True, False)
        else: surround(m, o, 0, .24, .1, CUT, key=True); glazing(m, o, 0, '#3a3024', 3, 2, .74 if i % 2 else 0); m.l < 2 and [m.bar((o.x0 + o.w * j / 6, .02, o.z), (o.x0 + o.w * j / 6, .02, o.z1 - .3), .025, IRON, 3) for j in range(1, 6)]
    [win(m, o, head=0, lit=.45) for o in F]; band(m, W, 5.9, .5, .55); xs = [-W / 2 + W * i / 7 for i in range(8)]; [column(m, max(-W / 2 + .5, min(W / 2 - .5, x)), .6, 6.4, 15.0, .46) for x in xs]; band(m, W, 15.0, .9, 1.1); iron(m, -W / 2 + .3, W / 2 - .3, 6.44, .5, CUT, .9, False)
    for s in (-1, 1): statue(m, s * 2.3, .75, 1.0, 4.6); m.box(s * 2.3 - .8, s * 2.3 + .8, 0, 1.5, -.4, 1.0, FOOT, IR, skip='bu')
    m.box(-3.3, 3.3, 0, 1.7, 5.6, 6.4, CUT, IR, skip='b'); cornice(m, W, H, 1.1); flatroof(m, W, H, D); m.box(-2.6, 2.6, -2.4, .3, H, H + 4.4, STONE, IR, skip='u'); band(m, 5.8, H + 4.4, .3, .7); n = 18 if m.l == 0 else 10
    m.face([(1.75 * math.cos(math.tau * i / n), .32, H + 2.5 + 1.75 * math.sin(math.tau * i / n)) for i in range(n)], (0, 1, 0), GILT, IR); m.face([(1.5 * math.cos(math.tau * i / n), .35, H + 2.5 + 1.5 * math.sin(math.tau * i / n)) for i in range(n)], (0, 1, 0), '#fff0cc', IR, glow=.95); m.l < 2 and (m.bar((0, .4, H + 2.5), (.0, .4, H + 3.6), .06, '#2a2420', 4), m.bar((0, .4, H + 2.5), (-.75, .4, H + 2.2), .08, '#2a2420', 4)); dome(m, 0, -1.05, H + 4.7, 1.9, 1.9); [statue(m, s * 3.9, -.2, H + 1.2, 2.6) for s in (-1, 1)]


# ============================================================================================== the writers' quarter
def castizo(m, W, H, n, gf, floors, gate, doors=(), box=(), col=W_, galleries=False):
    D = 12; X, G = ground(m, W, n, gate, gf - .95, gw=1.7); fh = (H - gf - .3) / floors; F = [[O(x, gf + .35 + fh * f, 1.15, fh * (.76 if f < floors - 1 else .62), d=.3) for x in X] for f in range(floors)]; body(m, W, H, D, G + sum(F, []), col, IR, 1, ground=(gf, FOOT, IR, 0)); rustic(m, W, .1, gf - .2, G, .46)
    for i, o in enumerate(G):
        if i == gate: surround(m, o, 0, .22, .1, CUT, sill=False, key=True); door(m, o, 0, W_, True, False, 2)
        else: shop(m, o, 0); i in doors and awning(m, o.x0 - .1, o.x1 + .1, o.z1 + .12, 1.4, .5, 8)
    band(m, W, gf - .16, .24, .2)
    for f, R in enumerate(F):
        for i, o in enumerate(R):
            surround(m, o, 0, .15, .05, STONE, sill=False); glazing(m, o, 0, '#efe9dc', 2, 2, .74 if m.r.random() < .36 else 0); T.shutters(m, o, 0, m.r.choice(('flat', 'flat', 'half')), True, .15)
            if f < floors - 1 or galleries: iron(m, o.x - .95, o.x + .95, o.z - .02, .6, CUT, brackets=m.l == 0); (i + f * 2) % 3 in box and T.flowerbox(m, o.x, .66, o.z + .5, 1.3)
        f and m.l < 2 and band(m, W, gf + fh * f, .12, .08)
    return D
@kit(9.6, 20.4, 5)
def mdcastizo(m): D = castizo(m, 9.6, 17.4, 3, 4.2, 4, 0, (1, 2), (0, 1)); T.eaves(m, 9.6, 17.4, D, .85, .4, .5, col='#b06a48'); lamp(m, -1.6, 3.3, .7)
@kit(12.8, 22.6, 5)
def mdbalcones(m): D = castizo(m, 12.8, 19.2, 4, 4.4, 4, 2, (0, 3), (1,)); cornice(m, 12.8, 19.2, .7); mansard(m, 12.8, 19.2, D, [-4.8, -1.6, 1.6, 4.8], 2.6, '#8a5a48', '#a5694a'); lamp(m, 0, 3.4, .7)
@kit(11.0, 19.0, 4, things=[['tavolini', -.3, 1.1], ['tavolini', .3, 1.1]])
def mdtaberna(m):
    """a tavern faced in painted tiles, its wooden front dark red"""
    W = 11.0; D = castizo(m, W, 16.0, 3, 4.4, 3, 0, (), (2, 0)); m.box(X0 := -W / 2 + 3.6, W / 2 - .15, 0, .06, 3.55, 4.15, '#7a1f24', IR, skip='b'); n = 12 if m.l == 0 else 5
    if m.l < 2: [m.box(X0 + .2 + i * 6.8 / n, X0 + .2 + (i + .8) * 6.8 / n, .06, .08, 3.68, 4.02, ('#2f5f8a', GILT, '#e9dcc0')[i % 3], IR, skip='b', gloss=.4, glow=.1) for i in range(n)]
    T.eaves(m, W, 16.0, D, .85, .4, .5, col='#a85f45'); lamp(m, 1.9, 3.4, .8)
@kit(8.4, 23.0, 5)
def mdestrecha(m): D = castizo(m, 8.4, 20.0, 2, 4.2, 5, 0, (1,), (0,), galleries=True); T.eaves(m, 8.4, 20.0, D, .8, .4, .5, col='#b06a48')


if __name__ == '__main__':
    T.write('models/town/town-md.json', SETS, 'Madrid: the Gran Vía and the boulevards: tools/blender/town/town_madrid.py', [a for a in sys.argv[1:] if a in SETS])
    sys.path.insert(0, os.path.join(T.ROOT, 'tools')); from pack_town import pack; pack(os.path.join(T.ROOT, 'models/town/town-md.json'))
