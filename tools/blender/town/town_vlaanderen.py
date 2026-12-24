"""Flemish streets: Oudenaarde's stepped gables in brick and pale stone, a scrolled gable, a town house with its cornice; and a hill village's low white houses. [flanders treatment, 24 Dec 2026]

    python3 tools/blender/town/town_vlaanderen.py [vl]
        vl  town: trapgevel, trapgevelsteen, krulgevel, gildehuis, stadshuis, brouwershuis · village: dorpshuis, dorpswit, dorpssteen, dorpscafe      → models/town/town-vl.json

Paint: 1 the wall's (scene "oldTown.walls"), 2 doors, shutters and shop fronts, 3 awnings (scene "oldTown.trims"). Axes and everything else: town.py. Names say what they are, no sign carries a real one."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import BL, BR, GLASS, GR, IR, IRON, O, SL, TI, WD, awning, body, door, downpipe, flowerbox, glazing, house, lamp, pot, rows, shutters, steps, surround
from town_medi import shop
SETS = {}; LM = IR      # (fresh limewash: town.py's plaster has a weathering that reads as mould on a white wall)
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_, BRICK, BRICK2, SAND, SAND2, TILE_, SLATE, TAR, FRAME = '#ffffff', '#a5614a', '#8f4f3c', '#ddd0b4', '#c9ba9a', '#884434', '#4b5056', '#2e2c2b', '#f0ebde'


def cross(m, o, y=0, sur=SAND, sh=False, lit=None):
    """a stone-framed window with a stone cross in it, leaded panes behind"""
    surround(m, o, y, .16, .05, sur, sill=True); glazing(m, o, y, FRAME, 3 if m.l == 0 else 1, 2, (.8 if m.r.random() < .18 else 0) if lit is None else lit)
    if m.l < 2: zc = o.z + (o.h - o.rise) * .62; m.box(o.x - .07, o.x + .07, y - o.d + .03, y - .02, o.z, o.z1 - o.rise * .2, sur, GR, skip='bu'); m.box(o.x0, o.x1, y - o.d + .03, y - .02, zc - .06, zc + .06, sur, GR, skip='blr')
    sh and shutters(m, o, y, 'flat', False, .16)


def back(m, W, H, D, h, col, mat, paint=0, roof=TILE_, rm=TI, inset=.12):
    """the roof behind a gable: its ridge runs back from the street"""
    x = W / 2
    for s in (-1, 1): m.face([(s * x, -.02, H), (s * x, -D, H), (0, -D, H + h), (0, -.02, H + h)], (s * h, 0, x), roof, rm)
    m.face([(-x, -D, H), (x, -D, H), (0, -D, H + h)], (0, -1, 0), col, mat, paint); m.box(-.13, .13, -D, -.1, H + h - .1, H + h + .08, roof, rm, skip='u')


def stepped(m, W, H, h, n, col, mat=BR, paint=0, cope=SAND, ops=(), t=.42, top=1.0):
    """a stepped gable standing a little over its roof: n steps a side, a stone on each, windows in it"""
    dz = (h + .5) / n; X = [W / 2 - (W / 2 - top / 2) * i / n for i in range(n + 1)]
    for i in range(n):
        z0, z1, w = H + dz * i, H + dz * (i + 1), X[i]; cuts = sorted([(o.x0, o.x1) for o in ops if o.z < z1 - .01 and o.z1 > z0 + .01]); a = -w
        for p, q in cuts + [(w, w)]:
            if p > a + .01: m.box(a, p, -t, 0, z0, z1, col, mat, paint=paint, skip='u')
            a = max(a, q)
        for o in ops:
            if o.z1 <= z0 or o.z >= z1: continue
            for u, v in ((z0, min(z1, o.z)), (max(z0, o.z1), z1)): v > u + .01 and m.box(o.x0, o.x1, -t, 0, u, v, col, mat, paint=paint, skip='u')
        nx = X[i + 1] if i < n - 1 else 0
        for s in (-1, 1): m.box(s * w + (s * .06), s * max(nx - .1, 0), -t - .06, .07, z1, z1 + .13, cope, GR)
        if m.l < 2: [m.box(s * w - (s * .28), s * w + s * .02, -.02, .035, z0 + .02, z0 + dz * .45, cope, GR, skip='b') for s in (-1, 1)]
    zt = H + dz * n + .13; m.box(-top * .32, top * .32, -t, .02, zt, zt + .75, col, mat, paint=paint, skip='u'); m.box(-top * .42, top * .42, -t - .05, .08, zt + .75, zt + .88, cope, GR); m.l < 2 and m.bar((0, -t / 2, zt + .88), (0, -t / 2, zt + 1.9), .035, IRON, 5); m.l < 2 and m.ball((0, -t / 2, zt + 1.35), .11, '#c9a24a', 1, 6, 4)


def flank(m, W, H, D, col='#ffffff', h=0, foot=.6, tar=TAR, rows_=None, gable=True):
    """the two ends of a house: the plinth carried round, shuttered windows, one in the gable, wall anchors, so the last house of a row shows no blank wall"""
    for s in (-1, 1):
        x = s * W / 2; q = lambda a, b, c, d, o, col, mat, paint=0, gloss=0: m.face([(x + s * o, a, c), (x + s * o, b, c), (x + s * o, b, d), (x + s * o, a, d)], (s, 0, 0), col, mat, paint, gloss, ao=.92)
        q(-D, 0, -1.6, foot, .03, tar, BL)
        for z in rows_ or ([1.05] + ([3.8] if H > 5.5 else [])):
            for y in (-D * .27, -D * .70):
                q(y - .66, y + .66, z - .12, z + 1.52, .03, SAND, GR); q(y - .5, y + .5, z, z + 1.4, .045, GLASS, IR, 0, 1)
                if m.l < 2: q(y - .03, y + .03, z, z + 1.4, .06, FRAME, WD); q(y - .5, y + .5, z + .9, z + .96, .06, FRAME, WD); [q(y + e * .92 - .27, y + e * .92 + .27, z - .02, z + 1.42, .07, W_, WD, 2) for e in (-1, 1)]; m.box(x, x + s * .14, y - .75, y + .75, z - .2, z - .1, SAND, GR)
        if gable and h: z = H + .35; y = -D / 2; q(y - .5, y + .5, z - .1, z + 1.25, .03, SAND, GR); q(y - .36, y + .36, z, z + 1.1, .045, GLASS, IR, 0, 1); m.l < 2 and (q(y - .03, y + .03, z, z + 1.1, .06, FRAME, WD), q(y - .36, y + .36, z + .6, z + .66, .06, FRAME, WD))
        if rows_ and s > 0:      # (the back too: at a square's corner it is seen)
            for z in rows_:
                for u in (-W * .27, W * .27): p = lambda a, c, e, f, o, col, mat, paint=0, gloss=0: m.face([(u + a, -D - o, e), (u + c, -D - o, e), (u + c, -D - o, f), (u + a, -D - o, f)], (0, -1, 0), col, mat, paint, gloss, ao=.92); p(-.66, .66, z - .12, z + 1.52, .03, SAND, GR); p(-.5, .5, z, z + 1.4, .045, GLASS, IR, 0, 1); m.l < 2 and [p(e * .92 - .27, e * .92 + .27, z - .02, z + 1.42, .07, W_, WD, 2) for e in (-1, 1)]
        m.l == 0 and [m.box(x, x + s * .05, y - .035, y + .035, H - .55, H + .05, IRON, IR) for y in (-D * .14, -D * .48, -D * .86)]


def bands(m, W, zs, col=SAND, p=.05, h=.16): m.l < 2 and [m.box(-W / 2, W / 2, 0, p, z, z + h, col, GR, skip='b') for z in zs]
def plinth(m, W, ops, h=.55, col='#6f6b66'):
    X = -W / 2
    for a, b in sorted((o.x0 - .18, o.x1 + .18) for o in ops if o.z < h) + [(W / 2, W / 2)]: a > X + .02 and m.box(X, a, 0, .06, -1.6, h, col, BL, skip='bu'); X = max(X, b)


@kit('vl', 6.6, 8.6, 3)
def trapgevel(m):
    """a brick stepped gable, stone crosses in its windows"""
    W, H, D, h = 6.6, 8.6, 11, 4.6; d = O(-2.05, .22, 1.15, 2.75, .5, d=.3); g = rows((.15, 1.95), 1.0, 1.25, 2.0, rise=.2, d=.24); F = rows((-1.95, 0, 1.95), 4.35, 1.2, 2.1, rise=.2, d=.24); A = [O(-1.0, 8.3 + .75, 1.0, 1.6, .5, d=.24), O(1.0, 8.3 + .75, 1.0, 1.6, .5, d=.24)]
    flank(m, W, H, D, foot=.5, tar='#6f6b66', rows_=[1.2, 4.4] + ([7.3] if H > 8.3 else []), gable=False)
    body(m, W, H, D, [d, *g, *F], BRICK, BR, 0); plinth(m, W, [d]); [cross(m, o) for o in g + F]; surround(m, d, 0, .2, .07, SAND, sill=False, key=True); door(m, d, 0, W_, False, True, 2); bands(m, W, (3.55, 4.05, 6.75, 7.3)); back(m, W, H, D, h - .4, BRICK, BR); stepped(m, W, H, h, 6, BRICK, ops=A); [cross(m, o) for o in A]; steps(m, -2.05, 1.5, 1); lamp(m, -1.15, 3.3); m.l < 2 and [m.box(x - .05, x + .05, 0, .06, z - .28, z + .28, IRON) for x in (-2.95, 2.95) for z in (7.7, 4.0)]
@kit('vl', 7.4, 8.9, 3, things=[['tavolini', -.2, 1.1], ['tavolini', .3, 1.1]])
def trapgevelsteen(m):
    """the same in pale stone, a café in its foot"""
    W, H, D, h = 7.4, 8.9, 11, 4.8; G = [O(-2.3, .16, 2.1, 2.75, d=.35), O(0, .16, 1.15, 2.75, d=.35), O(2.3, .16, 2.1, 2.75, d=.35)]; F = rows((-2.35, -.8, .8, 2.35), 4.7, 1.05, 2.2, d=.26); A = [O(-1.2, 10.0, .95, 1.7, .47, d=.24), O(1.2, 10.0, .95, 1.7, .47, d=.24)]
    flank(m, W, H, D, foot=.5, tar='#6f6b66', rows_=[1.2, 4.4] + ([7.3] if H > 8.3 else []), gable=False)
    body(m, W, H, D, G + F, W_, GR, 1); [shop(m, o, 0, .85) for o in G]; [cross(m, o, sur=SAND2) for o in F]; bands(m, W, (4.15, 7.35, 8.0), SAND2, .1, .2); back(m, W, H, D, h - .4, W_, GR, 1); stepped(m, W, H, h, 7, W_, GR, 1, SAND2, A); [cross(m, o, sur=SAND2) for o in A]; awning(m, -3.5, 3.5, 3.55, 1.5, .5, 10); lamp(m, 3.35, 3.9)
@kit('vl', 6.2, 9.4, 3)
def krulgevel(m):
    """a white gable with scrolls at its shoulders and a small pediment"""
    W, H, D, h = 6.2, 9.4, 11, 3.6; d = O(1.9, .25, 1.15, 2.8, d=.28); g = rows((-1.75, .05), 1.0, 1.15, 2.1, d=.2); F = rows((-1.8, 0, 1.8), 4.3, 1.1, 2.1, d=.2) + rows((-1.8, 0, 1.8), 7.2, 1.05, 1.55, d=.2); body(m, W, H, D, [d, *g, *F], W_, LM, 1); plinth(m, W, [d]); [(surround(m, o, 0, .13, .05, SAND), glazing(m, o, 0, FRAME, 3, 2, .8 if m.r.random() < .16 else 0)) for o in g + F]; surround(m, d, 0, .2, .07, SAND, sill=False, key=False); door(m, d, 0, W_, False, True, 2)
    flank(m, W, H, D, foot=.5, tar='#6f6b66', rows_=[1.2, 4.4] + ([7.3] if H > 8.3 else []), gable=False)
    m.box(-W / 2 - .05, W / 2 + .05, -.1, .2, H - .1, H + .12, SAND, GR, skip='b'); back(m, W, H, D, h, W_, LM, 1, SLATE, SL); n = (10, 6, 3)[m.l]; P = [(W / 2, H + .12)] + [(W / 2 - 1.75 * (1 - math.cos(math.pi / 2 * i / n)) - .1, H + .12 + 2.5 * math.sin(math.pi / 2 * i / n) ** 1.6) for i in range(n + 1)] + [(1.05, H + 3.6), (0, H + 4.5)]
    for y, s in ((0, 1), (-.4, -1)):
        for (a, p), (b, q) in zip(P, P[1:]): m.face([(-a, y, p), (a, y, p), (b, y, q), (-b, y, q)], (0, s, 0), W_, LM, 1)
    for (a, p), (b, q) in zip(P, P[1:]): [m.face([(s * a, .07, p), (s * a, -.46, p), (s * b, -.46, q), (s * b, .07, q)], (s * (q - p + .01), 0, a - b + .01), SAND, GR) for s in (-1, 1)]
    o = O(0, H + .9, 1.0, 1.7, .5, d=.0); surround(m, o, .0, .14, .06, SAND); m.face([(-.5, .02, H + .9), (.5, .02, H + .9), (.5, .02, H + 2.2), (-.5, .02, H + 2.2)], (0, 1, 0), GLASS, IR, 0, 1); m.box(-1.2, 1.2, -.3, .16, H + 3.5, H + 3.65, SAND, GR, skip='b'); steps(m, 1.9, 1.5, 1)
@kit('vl', 8.2, 10.6, 4, rare=.3)
def gildehuis(m):
    """a guild's house: tall stone windows all across, a high stepped gable, gilded points"""
    W, H, D, h = 8.2, 10.6, 12, 5.6; d = O(0, .3, 1.7, 3.3, .85, d=.4); X = (-3.05, -1.55, 1.55, 3.05); g = rows((-2.55, 2.55), 1.0, 1.9, 2.4, rise=.5, d=.3); F = rows((-3.0, -1.0, 1.0, 3.0), 4.8, 1.4, 2.4, rise=.7, d=.3) + rows((-3.0, -1.0, 1.0, 3.0), 8.0, 1.3, 1.9, d=.26); A = [O(-1.5, 11.4, 1.1, 1.8, .55, d=.24), O(0, 11.4, 1.1, 1.8, .55, d=.24), O(1.5, 11.4, 1.1, 1.8, .55, d=.24)]
    flank(m, W, H, D, foot=.5, tar='#6f6b66', rows_=[1.2, 4.4] + ([7.3] if H > 8.3 else []), gable=False)
    body(m, W, H, D, [d, *g, *F], SAND, BL, 0); plinth(m, W, [d], .7); [cross(m, o, sur=SAND2) for o in g + F]; surround(m, d, 0, .28, .1, SAND2, sill=False, key=True); door(m, d, 0, W_, True, False, 2); bands(m, W, (4.2, 7.45, 10.15), SAND2, .14, .24); [m.box(x - .16, x + .16, 0, .12, 4.4, 10.1, SAND2, GR, skip='bu') for x in (-4.0, -2.0, 0, 2.0, 4.0)] if m.l < 2 else None
    back(m, W, H, D, h - .5, SAND, BL, 0, SLATE, SL); stepped(m, W, H, h, 8, SAND, BL, 0, SAND2, A, .5, 1.2); [cross(m, o, sur=SAND2) for o in A]; steps(m, 0, 2.2, 2); m.l < 2 and [(m.bar((x, .3, 4.9), (x, 1.9, 6.0), .035, '#d8d2c4', 5), m.face([(x, .5, 5.0), (x, 1.8, 5.9), (x, 1.8, 4.5), (x, .5, 3.7)], (1, 0, 0), '#ffffff', WD, 2), m.face([(x + .01, .5, 5.0), (x + .01, 1.8, 5.9), (x + .01, 1.8, 4.5), (x + .01, .5, 3.7)], (-1, 0, 0), '#ffffff', WD, 2)) for x in (-2.0, 2.0)]
@kit('vl', 9.6, 10.2, 3)
def stadshuis(m):
    """a town house along the street: painted plaster, a cornice, dormers in its roof"""
    W, H, D = 9.6, 10.2, 11; X = (-3.7, -1.85, 0, 1.85, 3.7); d = O(-1.85, .3, 1.3, 2.9, .65, d=.3); g = rows((-3.7, 0, 1.85, 3.7), 1.05, 1.05, 2.1, d=.2); F = rows(X, 4.35, 1.05, 2.15, d=.2) + rows(X, 7.4, 1.0, 1.65, d=.2); body(m, W, H, D, [d, *g, *F], W_, LM, 1); plinth(m, W, [d], .7)
    flank(m, W, H, D, foot=.5, tar='#6f6b66', rows_=[1.2, 4.4] + ([7.3] if H > 8.3 else []), gable=False)
    [(surround(m, o, 0, .13, .05, SAND), glazing(m, o, 0, FRAME, 3, 2, .8 if m.r.random() < .16 else 0)) for o in g + F]; surround(m, d, 0, .2, .07, SAND, sill=False, key=True); door(m, d, 0, W_, False, True, 2); bands(m, W, (3.65, 6.85), SAND, .08, .18); m.box(-W / 2 - .04, W / 2 + .04, -.1, .42, H - .22, H + .1, SAND, GR, skip='b'); long_roof(m, W, H, D, 3.8, SLATE, SL); [dorm(m, x, H + .35, W_, LM, 1, SLATE, SL) for x in (-2.7, 0, 2.7)]; downpipe(m, W / 2 - .16, H, .36); steps(m, -1.85, 1.7, 2); [T.chimney(m, x, -D / 2, H + 3.5) for x in (-4.2, 4.2)]
@kit('vl', 7.8, 8.0, 2)
def brouwershuis(m):
    """a brewer's brick front with a shop, a hoist beam in its roof"""
    W, H, D = 7.8, 8.0, 10; G = [O(-1.5, .14, 3.4, 2.8, d=.35), O(2.55, .22, 1.3, 2.7, .4, d=.3)]; F = rows((-2.7, -.9, .9, 2.7), 4.4, 1.1, 2.0, rise=.2, d=.22); body(m, W, H, D, G + F, BRICK2, BR, 0); plinth(m, W, G); shop(m, G[0], 0, .85); surround(m, G[1], 0, .18, .06, SAND, sill=False, key=True); door(m, G[1], 0, W_, True, False, 2); [cross(m, o, sh=i in (0, 3)) for i, o in enumerate(F)]; bands(m, W, (3.75, 7.0)); [m.box(-W / 2, W / 2, 0, .06 + .05 * i, H - .42 + .14 * i, H - .3 + .14 * i, SAND if i % 2 else BRICK2, GR if i % 2 else BR, skip='b') for i in range(3)] if m.l < 2 else None
    flank(m, W, H, D, foot=.5, tar='#6f6b66', rows_=[1.2, 4.4] + ([7.3] if H > 8.3 else []), gable=False)
    long_roof(m, W, H, D, 4.4, TILE_, TI); dorm(m, 0, H + .4, BRICK2, BR, 0, TILE_, TI, 1.9, 2.0); m.l < 2 and m.box(-.09, .09, -.4, 1.1, H + 3.0, H + 3.2, '#5a4632', WD); T.chimney(m, 3.0, -D / 2, H + 4.1); awning(m, -3.2, .2, 3.5, 1.3, .45, 6)


def long_roof(m, W, H, D, h, col, mat, out=.42):
    """a steep roof along the street, its ends closed"""
    y = -D / 2; x = W / 2 + .02
    for a, b in ((out, 1), (-D - out, -1)): m.face([(-x, a, H - .05), (x, a, H - .05), (x, y, H + h), (-x, y, H + h)], (0, b * h, D / 2), col, mat); m.face([(-x, a, H - .1), (x, a, H - .1), (x, a - b * (out + .1), H + .06), (-x, a - b * (out + .1), H + .06)], (0, 0, -1), '#7a5a44', WD)
    for s in (-1, 1): m.face([(s * W / 2, 0, H - .05), (s * W / 2, -D, H - .05), (s * W / 2, y, H + h - .08)], (s, 0, 0), '#a5614a', BR)
    m.box(-x, x, y - .16, y + .16, H + h - .1, H + h + .09, col, mat, skip='u'); m.l < 2 and m.box(-x, x, out - .02, out + .1, H - .16, H - .04, '#59605f', T.ZN, skip='b')
def dorm(m, x, z, wall, mat, paint, col, rm, w=1.25, h=1.5):
    m.box(x - w / 2, x + w / 2, -3.2, -.25, z - .3, z + h, wall, mat, paint=paint, skip='bu'); m.face([(x - w / 2, -.25, z + h), (x + w / 2, -.25, z + h), (x, -.25, z + h + w * .5)], (0, 1, 0), wall, mat, paint)
    for s in (-1, 1): m.face([(x + s * (w / 2 + .12), -.1, z + h - .1), (x + s * (w / 2 + .12), -3.4, z + h - .1), (x, -3.4, z + h + w * .5 + .06), (x, -.1, z + h + w * .5 + .06)], (s, 0, .9), col, rm)
    m.face([(x - w * .3, -.23, z + .15), (x + w * .3, -.23, z + .15), (x + w * .3, -.23, z + h - .1), (x - w * .3, -.23, z + h - .1)], (0, 1, 0), GLASS, IR, 0, 1); m.l < 2 and [m.box(a, b, -.24, -.18, z + .08, z + h - .04, FRAME, WD, skip='b') for a, b in ((x - w * .36, x - w * .28), (x + w * .28, x + w * .36), (x - .03, x + .03))]


# ---------------------------------------------------------------------------------- the villages on the hills: low, white or brick
def low(m, W, H, D, d, F, white=True, h=3.9, foot=.7):
    body(m, W, H, D, [d] + F, W_ if white else BRICK, LM if white else BR, 1 if white else 0); plinth(m, W, [d], foot, TAR if white else '#4c4946'); long_roof(m, W, H, D, h, TILE_, TI); flank(m, W, H, D, h=h, foot=foot, tar=TAR if white else '#4c4946'); m.l < 2 and not white and [m.box(-W / 2, W / 2, 0, .05 + .04 * i, H - .36 + .12 * i, H - .26 + .12 * i, SAND if i % 2 else BRICK, GR if i % 2 else BR, skip='b') for i in range(3)]; downpipe(m, W / 2 - .15, H, .36)
def pane(m, o, sh=True): surround(m, o, 0, .1, .03, SAND); glazing(m, o, 0, FRAME, 2, 2, .8 if m.r.random() < .14 else 0); sh and shutters(m, o, 0, 'flat', False, .1)
@kit('vl', 9.4, 3.7, 1)
def dorpshuis(m):
    """a long low white house, green shutters, its door in the middle"""
    W, H, D = 9.4, 3.7, 8; d = O(.5, .15, 1.05, 2.3, d=.25); F = rows((-3.5, -1.5, 2.5), 1.0, 1.0, 1.45, d=.2); low(m, W, H, D, d, F); [pane(m, o) for o in F]; surround(m, d, 0, .12, .04, SAND, sill=False); door(m, d, 0, W_, paint=2); [dorm(m, x, H + .55, W_, LM, 1, TILE_, TI) for x in (-2.4, 2.4)]; T.chimney(m, -3.6, -D / 2, H + 3.6); T.chimney(m, 4.0, -D / 2, H + 3.6); pot(m, -.4, .3, .22, .32, .6); pot(m, 1.4, .3, .22, .32, .6)
@kit('vl', 7.2, 5.9, 2)
def dorpswit(m):
    W, H, D = 7.2, 5.9, 8; d = O(-2.3, .15, 1.05, 2.4, .3, d=.25); F = rows((.1, 2.2), 1.0, 1.05, 1.5, d=.2) + rows((-2.3, .1, 2.2), 3.75, 1.0, 1.4, d=.2); low(m, W, H, D, d, F, h=3.5); [pane(m, o) for o in F]; surround(m, d, 0, .14, .04, SAND, sill=False); door(m, d, 0, W_, paint=2); T.chimney(m, 2.7, -D / 2, H + 3.2); m.l < 2 and [flowerbox(m, o.x, .16, o.z + .02, o.w) for o in F[:2]]; lamp(m, -1.3, 2.9)
@kit('vl', 6.6, 6.1, 2)
def dorpssteen(m):
    W, H, D = 6.6, 6.1, 8; d = O(2.0, .15, 1.05, 2.4, d=.25); F = rows((-2.1, -.1), 1.0, 1.1, 1.55, rise=.15, d=.2) + rows((-2.1, 0, 2.1), 3.85, 1.0, 1.45, rise=.15, d=.2); low(m, W, H, D, d, F, False, 3.5); [pane(m, o, i < 2) for i, o in enumerate(F)]; surround(m, d, 0, .14, .04, SAND, sill=False); door(m, d, 0, W_, paint=2); bands(m, W, (3.2,)); T.chimney(m, -2.5, -D / 2, H + 3.2); steps(m, 2.0, 1.3, 1)
@kit('vl', 11.0, 6.2, 2, rare=.2, things=[['tavolini', -.32, 1.3], ['tavolini', .05, 1.3], ['bici', .42, .5]])
def dorpscafe(m):
    """the inn on the cobbles: wide windows, an awning, a hanging sign, benches"""
    W, H, D = 11.0, 6.2, 9; d = O(0, .15, 1.3, 2.5, d=.3); G = [O(-3.0, .7, 2.7, 1.95, d=.25), O(3.0, .7, 2.7, 1.95, d=.25)]; F = rows((-4.1, -2.05, 0, 2.05, 4.1), 3.95, 1.0, 1.45, d=.2); low(m, W, H, D, d, G + F, h=3.9); [pane(m, o) for o in F]; [(surround(m, o, 0, .14, .06, SAND), glazing(m, o, 0, '#2f4a3a', 1, 4, .9, False)) for o in G]; surround(m, d, 0, .16, .06, SAND, sill=False); door(m, d, 0, W_, False, True, 2); awning(m, -4.6, 4.6, 3.45, 1.6, .5, 12); T.chimney(m, -4.4, -D / 2, H + 3.6); T.chimney(m, 4.4, -D / 2, H + 3.6)
    m.l < 2 and (m.bar((-5.2, .05, 5.3), (-5.2, 1.15, 5.3), .03, IRON, 5), m.box(-5.23, -5.17, .35, 1.1, 4.4, 5.2, W_, WD, paint=2), m.box(-5.25, -5.15, .5, .95, 4.6, 5.0, '#e8c95a', WD))


NOTE = {'vl': 'Flemish streets, town and village'}
if __name__ == '__main__':
    for k in sys.argv[1:2] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_vlaanderen.py', sys.argv[2:])
