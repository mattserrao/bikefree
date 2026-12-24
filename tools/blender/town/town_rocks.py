"""Sydney's older streets [sydney treatment, 23 Dec 2026] (owner: "terraces and The Rocks with proper fronts"): what stands at Millers Point, in The Rocks, at Walsh Bay and along Macquarie Street.

    python3 tools/blender/town/town_rocks.py [name …]        → models/town/town-rk.json

terrasse: three painted terrace houses under one row of iron-lace verandahs, a fin of wall between each two, urns on the parapet · terrasse3: two tall ones with dormers · cottage: a sandstone cottage of the 1820s under a tin hip
bond: a sandstone bond store, its loading doors one over the other under a hoist · gables: three brick gables of a harbour store · shed: a timber shore shed, glazed doors below, boards above · palace: a sandstone palace of the 1880s
and York Street's first five (town_metro.py: sandstone, victorian, woolstore, cornerpub, block70) with corners worth seeing: flank()
Paint: 1 the wall's, 2 the joinery and the iron. Axes and everything else: town.py. The verandahs stand on the house's own ground: the walls are set back behind the front line.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import BR, GLASS, GR, IR, IRON, O, PL, SL, TI, WD, ZN, Vector, body, door, glazing, house, lamp, rows, surround
from town_medi import shop
from town_metro import CREAM, SAND, SAND2, course, parapet, sash, streetawning
W_, TIN, BRK = '#ffffff', '#8d9a98', '#8f5a48'; NAMES = []
def kit(W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); NAMES.append(f.__name__); return f
    return add


def flank(m, W, H, D):
    """what a corner shows of a house: sash windows in stone frames on every floor, a string course, dressed stones at its edge (the old streets' first houses had two shuttered holes there: a blank wall at every side street)"""
    top = H - 1.5; rows_ = [z for z in (1.1, 4.9, 8.5, 12.1, 15.7, 19.3, 22.9) if z + 2.0 < top]; ys = [y for y in (-2.0, -4.8, -7.6, -10.4) if y > -D + 1.2]
    for s in (-1, 1):
        x = s * W / 2; q = lambda a, b, c, d, o, col, mat, paint=0, gloss=0, glow=0, ao=1: m.face([(x + s * o, a, c), (x + s * o, b, c), (x + s * o, b, d), (x + s * o, a, d)], (s, 0, 0), col, mat, paint, gloss, glow, ao=ao)
        for j, z in enumerate(rows_):
            for k, y in enumerate(ys):
                q(y - .72, y + .72, z - .16, z + 2.2, .03, SAND, GR); q(y - .52, y + .52, z, z + 2.0, .035, GLASS, IR, 0, 1, .66 if m.r.random() < .4 else 0)
                if m.l == 2: continue
                m.box(x, x + s * .15, y - .8, y + .8, z - .2, z - .08, SAND, GR); m.box(x, x + s * .17, y - .84, y + .84, z + 2.14, z + 2.34, SAND, GR); m.box(x, x + s * .075, y - .52, y + .52, z + .97, z + 1.05, '#efe9da', WD)
                if m.l == 0: [m.box(x, x + s * .07, y + e - .035, y + e + .035, z, z + 2.0, '#efe9da', WD, skip='bu') for e in (-.49, 0, .49)]
            m.l < 2 and m.box(x, x + s * .09, -D, 0, z - .78, z - .56, SAND, GR) if j else None
        if m.l < 2: m.box(x, x + s * .06, -.55, 0, 0, H - .3, SAND, GR, skip='bu'); m.box(x, x + s * .07, -D, 0, -.6, .55, '#a89a80', GR, skip='u')
T.sides = flank


def back(m, n0, d):
    """what was built since n0 stands d metres behind the front line; under the verandahs the painted wall keeps more of its light than the baked shade would leave it (a white ceiling, a lamp at the door)"""
    for i in range(n0, len(m.f)):
        q = m.f[i]; lift = q[1].y > .9 and all(-.6 < p.y < .2 for p in q[0]) and max(p.z for p in q[0]) < 7.8 and q[5] == 0; m.f[i] = ([p - Vector((0, d, 0)) for p in q[0]], *q[1:7], q[7] * (1.75 if lift else 1), q[8])


def tin(m, x0, x1, y0, z0, y1, z1, col=TIN, under='#cfc6b2'):
    """a corrugated sheet from its eave (y0, z0) up to the wall (y1, z1), striped as verandah roofs are; boards below"""
    n = max(2, round((x1 - x0) / (.55 if m.l == 0 else 1.6 if m.l == 1 else 9)))
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.face([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], (0, .4, 1), col if i % 2 or m.l == 2 else '#c9cbc2', ZN)
    m.face([(x0, y0, z0 - .03), (x1, y0, z0 - .03), (x1, y1, z1 - .03), (x0, y1, z1 - .03)], (0, 0, -1), under, WD)


def lace(m, x0, x1, y, z, h=.62):
    """the iron fringe under a verandah's beam between two posts, a quarter-round bracket at each: strips with gaps, that read as lace"""
    if m.l == 2: m.box(x0, x1, y - .015, y + .015, z - h * .55, z, W_, IR, skip='bu', paint=2); return
    m.box(x0, x1, y - .03, y + .03, z - .07, z, W_, IR, skip='b', paint=2); n = max(4, round((x1 - x0) / (.17 if m.l == 0 else .4))); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + w * i; c = a + w / 2; edge = min(i, n - 1 - i) / (n / 2); d = h * (.55 + .75 * max(0, 1 - edge * 2.6) ** 1.6)
        m.face([(a + w * .12, y, z - .07), (a + w * .88, y, z - .07), (c + w * .2, y, z - d), (c - w * .2, y, z - d)], (0, 1, 0), W_, IR, 2); m.face([(a + w * .12, y - .01, z - .07), (a + w * .88, y - .01, z - .07), (c + w * .2, y - .01, z - d), (c - w * .2, y - .01, z - d)], (0, -1, 0), W_, IR, 2)
        if m.l == 0: m.bar((c, y, z - d), (c, y, z - d - .05), .035, W_, 4, .01, paint=2)
    m.box(x0, x1, y - .012, y + .012, z - .3, z - .265, W_, IR, skip='b', paint=2)


def ironrail(m, x0, x1, y, z, h=.95):
    """a balcony's iron: a rail, a bar at the foot, a panel of scrolls between"""
    m.box(x0, x1, y - .03, y + .03, z + h - .05, z + h, W_, IR, skip='b' if m.l else '', paint=2); m.box(x0, x1, y - .02, y + .02, z + .08, z + .12, W_, IR, skip='b', paint=2)
    if m.l == 2: m.face([(x0, y, z + .12), (x1, y, z + .12), (x1, y, z + h), (x0, y, z + h)], (0, 1, 0), '#9a9a96', IR, 2, ao=.6); return
    n = max(4, round((x1 - x0) / (.135 if m.l == 0 else .3))); w = (x1 - x0) / n
    for i in range(n + 1): x = x0 + w * i; m.face([(x - .012, y, z + .12), (x + .012, y, z + .12), (x + .012, y, z + h - .05), (x - .012, y, z + h - .05)], (0, 1, 0), W_, IR, 2)
    if m.l == 0:
        for i in range(n):      # (a lozenge and a small ring in every gap: at riding distance it is lace)
            c = x0 + w * (i + .5)
            for q, r in ((.5, .062), (.26, .04), (.74, .04)): v = z + .12 + (h - .17) * q; m.face([(c - r, y + .004, v), (c, y + .004, v - r * 1.5), (c + r, y + .004, v), (c, y + .004, v + r * 1.5)], (0, 1, 0), W_, IR, 2)


def urn(m, x, y, z, col=CREAM): m.l < 2 and (m.bar((x, y, z), (x, y, z + .16), .1, col, 6, .06, GR), m.bar((x, y, z + .16), (x, y, z + .52), .07, col, 8 if m.l == 0 else 5, .2, GR), m.bar((x, y, z + .52), (x, y, z + .72), .21, col, 8 if m.l == 0 else 5, .03, GR))
def stack(m, x, y, z, h=1.5, col=BRK): m.box(x - .55, x + .55, y - .34, y + .34, z - 1, z + h, col, BR, skip='u'); m.box(x - .63, x + .63, y - .42, y + .42, z + h, z + h + .14, SAND, GR); m.l < 2 and [m.bar((x + q, y, z + h + .14), (x + q, y, z + h + .55), .12, '#b5654a', 6, .1, GR, caps=True) for q in (-.34, 0, .34)]


@kit(16.8, 11.4, 2)
def terrasse(m):
    """three painted houses in a row, each two windows wide, verandahs of iron lace on both floors"""
    n, w, H, D, dp, F2 = 3, 5.6, 8.2, 11, 1.75, 3.75; W = n * w; tint = ('#ffffff', '#efe6d4', '#f4f2ec'); k0 = len(m.f); G, F = [], []
    for i in range(n): x = -W / 2 + w * (i + .5); G += [O(x - 1.35, .42, 1.15, 2.75, d=.26), O(x + 1.2, .95, 1.5, 2.1, d=.24)]; F += [O(x - 1.3, F2 + .12, 1.15, 2.6, d=.24), O(x + 1.3, F2 + .12, 1.15, 2.6, d=.24)]
    body(m, W, H, D, G + F, W_, IR, 1)
    for i in range(n):
        x = -W / 2 + w * (i + .5); t = tint[i]
        if i: m.box(x - w / 2, x + w / 2, -.005, .012, .3, H - .3, t, PL, skip='budlr') if False else None
        d, v = G[2 * i], G[2 * i + 1]; door(m, d, 0, W_, False, True, 2); surround(m, v, 0, .13, .06, CREAM); sash(m, v, lit=.7 if i != 1 else 0); surround(m, d, 0, .12, .05, CREAM, sill=False)
        for o in F[2 * i:2 * i + 2]: surround(m, o, 0, .12, .05, CREAM, sill=False); sash(m, o, lit=.7 if m.r.random() < .45 else 0)
        m.box(d.x0 - .1, d.x1 + .1, 0, .45, 0, .2, '#a89a80', GR, skip='bu'); m.box(d.x0 - .1, d.x1 + .1, 0, .8, 0, .06, '#a89a80', GR, skip='bu')
    for i in range(n): lamp(m, -W / 2 + w * (i + .5) - .35, 2.75, .45)
    # the parapet: a moulded cornice, a panel over each house with its own small pediment, urns
    m.box(-W / 2 - .02, W / 2 + .02, 0, .3, H - .28, H, CREAM, GR, skip='b'); m.box(-W / 2, W / 2, -.24, .05, H, H + .95, W_, IR, paint=1, skip='u'); m.box(-W / 2, W / 2, -.28, .13, H + .95, H + 1.07, CREAM, GR); m.face([(-W / 2, 0, H + .1), (W / 2, 0, H + .1), (W / 2, -D, H + .1), (-W / 2, -D, H + .1)], (0, 0, 1), '#83807a', ZN)
    for i in range(n):
        x = -W / 2 + w * (i + .5); A = T.arc(2.1, .62, 8 if m.l == 0 else 4); m.face([(x - 1.05, .07, H + 1.05), *[(x + a, .07, H + 1.12 + b) for a, b in A], (x + 1.05, .07, H + 1.05)], (0, 1, 0), CREAM, GR); m.face([(x - 1.05, -.2, H + 1.05), *[(x + a, -.2, H + 1.12 + b) for a, b in A], (x + 1.05, -.2, H + 1.05)], (0, -1, 0), CREAM, GR)
        for (a, b), (c, e) in zip(A, A[1:]): m.l < 2 and m.face([(x + a, .07, H + 1.12 + b), (x + c, .07, H + 1.12 + e), (x + c, -.2, H + 1.12 + e), (x + a, -.2, H + 1.12 + b)], (0, 0, 1), CREAM, GR)
        stack(m, x + w / 2 - .7, -4.5, H + .3)
    for i in range(n + 1): x = -W / 2 + w * i; x = max(-W / 2 + .17, min(W / 2 - .17, x)); m.box(x - .17, x + .17, -.3, .16, H, H + 1.3, CREAM, GR, skip='u'); urn(m, x, -.07, H + 1.3)
    # verandahs between fins of wall
    for i in range(n + 1): x = -W / 2 + w * i; x = max(-W / 2 + .13, min(W / 2 - .13, x)); m.box(x - .13, x + .13, 0, dp - .12, -.4, 7.15, W_, IR, skip='bu', paint=1); m.box(x - .19, x + .19, dp - .34, dp - .04, 0, .5, CREAM, GR, skip='bu') if m.l < 2 else None; m.box(x - .2, x + .2, dp - .36, dp - .02, 3.1, 3.5, CREAM, GR, skip='b') if m.l == 0 else None; m.box(x - .2, x + .2, dp - .36, dp - .02, 6.75, 7.2, CREAM, GR, skip='b') if m.l == 0 else None
    m.box(-W / 2, W / 2, 0, dp, F2 - .24, F2, '#d9cfba', WD, skip='b'); m.box(-W / 2, W / 2, dp - .1, dp, F2 - .3, F2 + .03, W_, WD, skip='b', paint=2)
    for i in range(n):
        a, b = -W / 2 + w * i + .13, -W / 2 + w * (i + 1) - .13
        ironrail(m, a, b, dp - .06, F2, .95); lace(m, a, b, dp - .07, F2 - .28, .55); lace(m, a, b, dp - .07, 7.02, .6); m.box(a, b, dp - .12, dp - .02, 7.0, 7.14, W_, WD, skip='b', paint=2)
        for x in ((a + b) / 2,): m.bar((x, dp - .07, F2), (x, dp - .07, 7.0), .045, W_, 6 if m.l == 0 else 4, paint=2)
        # the front fence, on the pavement's edge
        q = -W / 2 + w * (i + .5) - 1.35; ironrail(m, q + .6, b, dp - .06, .12, .85); ironrail(m, a, q - .6, dp - .06, .12, .85) if q - .6 - a > .3 else None; m.box(a, q - .55, dp - .14, dp, -.3, .14, SAND2, GR, skip='bu'); m.box(q + .55, b, dp - .14, dp, -.3, .14, SAND2, GR, skip='bu')
    tin(m, -W / 2, W / 2, dp + .08, 7.12, 0, 7.75); m.face([(-W / 2, 0, .02), (W / 2, 0, .02), (W / 2, dp, .02), (-W / 2, dp, .02)], (0, 0, 1), '#9a8f7c', SL)
    back(m, k0, dp)


@kit(12.4, 14.6, 3, rare=.1)
def terrasse3(m):
    """two tall houses of the 1880s: three floors, a balcony at the first, a cornice, dormers in a slate roof"""
    n, w, H, D, dp = 2, 6.2, 11.6, 12, 1.5; W = n * w; k0 = len(m.f); G, F = [], []
    for i in range(n): x = -W / 2 + w * (i + .5); G += [O(x - 1.6, .4, 1.2, 2.95, .6, d=.3), O(x + 1.1, .95, 2.1, 2.4, .5, d=.24)]; F += rows((x - 1.5, x + .1, x + 1.7), 4.3, 1.0, 2.5, rise=.5, d=.24) + rows((x - 1.5, x + .1, x + 1.7), 8.05, .95, 2.0, d=.22)
    body(m, W, H, D, G + F, W_, IR, 1)
    for i, o in enumerate(G): surround(m, o, 0, .16, .07, CREAM, sill=i % 2 == 1, key=True); door(m, o, 0, W_, False, True, 2) if i % 2 == 0 else glazing(m, o, 0, '#efe9da', 2, 3, .7)
    for o in F: surround(m, o, 0, .13, .06, CREAM, key=o.rise > 0); sash(m, o)
    for i in range(n): d = G[2 * i]; m.box(d.x0 - .15, d.x1 + .15, 0, .9, -.3, .13, '#a89a80', GR, skip='bu'); m.box(d.x0 - .15, d.x1 + .15, 0, .55, .13, .27, '#a89a80', GR, skip='bu')
    [lamp(m, -W / 2 + w * (i + .5) - .7, 2.9, .5) for i in range(n)]
    course(m, W, 7.45, .26, .16, CREAM); m.box(-W / 2 - .02, W / 2 + .02, 0, .42, H - .34, H, CREAM, GR, skip='b'); m.l == 0 and [m.box(x - .07, x + .07, 0, .32, H - .62, H - .34, CREAM, GR, skip='bt') for x in [-W / 2 + .35 + .62 * i for i in range(int((W - .4) / .62))]]
    m.box(-W / 2, W / 2, 0, dp, 3.95, 4.15, CREAM, GR, skip='b'); m.l < 2 and [m.box(x - .1, x + .1, 0, dp - .2, 3.45, 3.95, CREAM, GR, skip='bt') for x in [-W / 2 + .3 + (W - .6) * i / 4 for i in range(5)]]
    ironrail(m, -W / 2 + .05, W / 2 - .05, dp - .07, 4.15, 1.0); [m.box(x - .05, x + .05, 0, dp - .04, 4.15, 5.2, W_, IR, skip='b', paint=2) for x in (-W / 2 + .06, 0, W / 2 - .06)]
    for i in range(6): x = -W / 2 + .1 + (W - .2) * i / 5; m.bar((x, dp - .07, 4.15), (x, dp - .07, 7.05), .04, W_, 5, paint=2)
    for i in range(5): lace(m, -W / 2 + .1 + (W - .2) * i / 5, -W / 2 + .1 + (W - .2) * (i + 1) / 5, dp - .07, 7.05, .5)
    tin(m, -W / 2, W / 2, dp + .06, 7.05, 0, 7.45)
    # a slate roof with two dormers, a wall of brick at each end
    R = H + 2.7; m.face([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, -4.2, R), (-W / 2, -4.2, R)], (0, .6, 1), '#6d7278', SL); m.face([(-W / 2, -4.2, R), (W / 2, -4.2, R), (W / 2, -D, H), (-W / 2, -D, H)], (0, -.5, 1), '#6d7278', SL)
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.face([(x, 0, H), (x, -4.2, R), (x, -D, H)], (s, 0, 0), W_, IR, 1); m.box(x - s * .3, x, -.2, .1, H, H + .9, W_, IR, paint=1)
    for i in range(n): x = -W / 2 + w * (i + .5); m.box(x - .75, x + .75, -2.6, -.75, H + .35, H + 2.0, W_, IR, skip='bu', paint=1); m.face([(x - .5, -.74, H + .7), (x + .5, -.74, H + .7), (x + .5, -.74, H + 1.8), (x - .5, -.74, H + 1.8)], (0, 1, 0), GLASS, IR, 0, 1, .6 if i else 0); m.face([(x - .95, -.6, H + 1.95), (x, -.6, H + 2.6), (x, -3.6, H + 2.6), (x - .95, -2.9, H + 1.95)], (-.5, 0, 1), '#6d7278', SL); m.face([(x + .95, -.6, H + 1.95), (x, -.6, H + 2.6), (x, -3.6, H + 2.6), (x + .95, -2.9, H + 1.95)], (.5, 0, 1), '#6d7278', SL); m.face([(x - .85, -.72, H + 1.98), (x + .85, -.72, H + 1.98), (x, -.72, H + 2.55)], (0, 1, 0), CREAM, WD)
    [stack(m, x, -4.2, R - .1, 1.1) for x in (0, W / 2 - .65)]; back(m, k0, dp)


@kit(9.6, 8.6, 2, rare=.12)
def cottage(m):
    """a sandstone cottage of the 1820s: five plain openings, a tin hip, two brick stacks, a lantern by the door"""
    W, H, D = 9.6, 6.0, 8.5; G = [O(-3.1, .95, 1.15, 1.75, d=.34), O(0, .28, 1.15, 2.45, d=.38), O(3.1, .95, 1.15, 1.75, d=.34)]; F = rows((-3.1, 0, 3.1), 3.75, 1.05, 1.5, d=.32)
    body(m, W, H, D, G + F, '#d6bb8c', GR, 0); door(m, G[1], 0, W_, False, True, 2); surround(m, G[1], 0, .2, .07, SAND, sill=False)
    for o in G[::2] + F: surround(m, o, 0, .17, .04, SAND); sash(m, o, lit=.7 if m.r.random() < .5 else 0); m.l < 2 and [m.box(o.x + s * (o.w / 2 + .38) - .3, o.x + s * (o.w / 2 + .38) + .3, .02, .07, o.z, o.z1, W_, WD, skip='b', paint=2) for s in (-1, 1)]
    m.box(-.9, .9, 0, .5, -.3, .14, '#a89a80', GR, skip='bu'); m.l < 2 and [m.box(s * (W / 2 - .2) - .2, s * (W / 2 - .2) + .2, 0, .05, .3 + j * .62, .62 + j * .62, SAND, GR, skip='b') for s in (-1, 1) for j in range(9)]
    e, z, r = .42, H, H + 2.2; a = (-W / 2 - e, e, z); b = (W / 2 + e, e, z); c = (W / 2 + e, -D - e, z); d = (-W / 2 - e, -D - e, z); p = (-W / 2 + 3.6, -D / 2, r); q = (W / 2 - 3.6, -D / 2, r)
    for P, n in (([a, b, q, p], (0, 1, 1)), ([c, d, p, q], (0, -1, 1)), ([b, c, q], (1, 0, 1)), ([d, a, p], (-1, 0, 1))): m.face(P, n, '#8a5a4a', ZN)
    m.face([a, b, c, d], (0, 0, -1), '#c9bfaa', WD); m.l < 2 and m.box(-W / 2 - e, W / 2 + e, e, e + .1, z - .1, z + .05, '#5a4a40', IR, skip='b'); [stack(m, s * (W / 2 - 1.4), -D / 2, H + 1.0, 1.7) for s in (-1, 1)]; lamp(m, 1.05, 2.6, .5)


@kit(14.6, 17.4, 4)
def bond(m):
    """a bond store: rough sandstone, deep arched windows, in the middle a loading door on every floor under the hoist"""
    W, H, D = 14.6, 15.6, 13; X = (-5.3, -2.75, 2.75, 5.3); G = [O(x, .5, 1.7, 2.9, .6, d=.5) for x in X] + [O(0, .1, 2.5, 3.5, .8, d=.7)]; F = [O(x, 4.95 + 3.6 * f, 1.35, 2.15, .4, d=.45) for f in range(3) for x in X]; L = [O(0, 4.65 + 3.6 * f, 1.9, 2.55, .3, d=.4) for f in range(3)]
    body(m, W, H, D, G + F + L, '#cfae7c', GR, 0, ground=(4.1, '#b89768', GR, 0))
    for i, o in enumerate(G): surround(m, o, 0, .26, .06, SAND, sill=i < 4, key=True); glazing(m, o, 0, '#3a2c22' if i < 4 else '#2c3a34', 2, 2, .7, False)
    for o in F: surround(m, o, 0, .16, .05, SAND); sash(m, o, frame='#e6dcc6')
    for o in L:
        y = -o.d + .03; [m.box(o.x + (s - 1) * o.w / 2 + .03, o.x + s * o.w / 2 - .03, y, y + .07, o.z, o.z1 - .28, W_, WD, skip='b', paint=2) for s in (0, 1)]; m.face([(o.x0, y, o.z), (o.x1, y, o.z), (o.x1, y, o.z1), (o.x0, y, o.z1)], (0, 1, 0), '#ffffff', WD, 2); m.box(o.x0 - .2, o.x1 + .2, 0, .35, o.z - .16, o.z, '#8a7a5e', GR, skip='b')
        if m.l == 0: [m.box(o.x0 + .08, o.x1 - .08, y + .07, y + .09, o.z + h, o.z + h + .07, IRON, IR, skip='b') for h in (.45, 1.7)]
    if m.l < 2: [m.box(x - .3, x + .3, 0, .16, 4.2, H - .5, '#c4a270', GR, skip='bu') for x in (-W / 2 + .3, -1.55, 1.55, W / 2 - .3)]
    course(m, W, 4.05, .28, .2); m.box(-W / 2 - .02, W / 2 + .02, 0, .36, H - .4, H, SAND, GR, skip='b'); m.box(-W / 2, W / 2, -.26, .06, H, H + .7, '#cfae7c', GR, skip='u'); m.face([(-W / 2, 0, H + .1), (W / 2, 0, H + .1), (W / 2, -D, H + .1), (-W / 2, -D, H + .1)], (0, 0, 1), '#8d8a84', GR)
    m.face([(-2.6, .08, H + .5), (2.6, .08, H + .5), (0, .08, H + 2.3)], (0, 1, 0), '#cfae7c', GR); m.face([(-2.6, -.26, H + .5), (2.6, -.26, H + .5), (0, -.26, H + 2.3)], (0, -1, 0), '#cfae7c', GR); [m.face([(s * 2.75, .2, H + .5), (0, .2, H + 2.42), (0, -.34, H + 2.42), (s * 2.75, -.34, H + .5)], (s, 0, 1.4), SAND, GR) for s in (-1, 1)]
    if m.l < 2: m.box(-.11, .11, 0, 1.4, H - .95, H - .7, '#4a3a2c', WD, skip='b'); m.bar((0, 1.25, H - .95), (0, 1.25, H - 3.2), .022, '#7a6a4a', 3); m.box(-.12, .12, 1.13, 1.37, H - 3.4, H - 3.2, IRON, IR)
    lamp(m, -1.65, 3.3, .7); lamp(m, 1.65, 3.3, .7)


@kit(16.2, 13.2, 3)
def gables(m):
    """a harbour store of the 1840s: three bays of brick on a sandstone foot, each with its own steep gable and its loading doors"""
    n, w, H, D = 3, 5.4, 8.2, 12; W = n * w; G, F = [], []
    for i in range(n): x = -W / 2 + w * (i + .5); G += [O(x, .1, 2.5, 3.1, .7, d=.5)]; F += [O(x, 4.35, 1.6, 2.4, .35, d=.36), O(x - 1.75, 4.75, .8, 1.5, .25, d=.3), O(x + 1.75, 4.75, .8, 1.5, .25, d=.3)]
    body(m, W, H, D, G + F, BRK, BR, 0, ground=(3.75, '#cbac7c', GR, 0))
    for o in G: surround(m, o, 0, .26, .06, SAND, sill=False, key=True); glazing(m, o, 0, '#2c3a34', 2, 3, .7, False)
    for i, o in enumerate(F):
        surround(m, o, 0, .15, .05, SAND, key=i % 3 == 0)
        if i % 3: sash(m, o)
        else: m.face([(o.x0, -o.d + .03, o.z), (o.x1, -o.d + .03, o.z), (o.x1, -o.d + .03, o.z1), (o.x0, -o.d + .03, o.z1)], (0, 1, 0), W_, WD, 2); m.box(o.x - .03, o.x + .03, -o.d + .03, -o.d + .09, o.z, o.z1, '#3a2c22', WD, skip='b') if m.l < 2 else None; m.box(o.x0 - .15, o.x1 + .15, 0, .3, o.z - .14, o.z, SAND, GR, skip='b')
    course(m, W, 3.7, .26, .16)
    for i in range(n):
        x = -W / 2 + w * (i + .5); R = H + 4.3; m.face([(x - w / 2, 0, H), (x + w / 2, 0, H), (x, 0, R)], (0, 1, 0), BRK, BR); m.face([(x - w / 2, -D, H), (x + w / 2, -D, H), (x, -D, R)], (0, -1, 0), BRK, BR)
        for s in (-1, 1): m.face([(x + s * w / 2, 0, H), (x, 0, R), (x, -D, R), (x + s * w / 2, -D, H)], (s, 0, 1), '#6f6a66', SL); m.box(0, 0, 0, 0, 0, 0, SAND, GR) if False else m.face([(x + s * (w / 2 + .02), .14, H - .05), (x, .14, R + .1), (x, .14, R + .42), (x + s * (w / 2 + .02), .14, H + .3)], (0, 1, 0), SAND, GR); m.face([(x + s * (w / 2 + .02), .14, H + .3), (x, .14, R + .42), (x, -.3, R + .42), (x + s * (w / 2 + .02), -.3, H + .3)], (s, 0, 1), SAND, GR)
        o = O(x, H + .55, 1.1, 1.7, .55, d=.02); m.face([(o.x0, .02, o.z), (o.x1, .02, o.z), *[(a, .02, z) for a, z in reversed(o.top(8 if m.l == 0 else 4))]], (0, 1, 0), GLASS, IR, 0, 1, .7 if i == 1 else 0); surround(m, o, 0, .16, .07, SAND, key=True)
        if m.l == 0: m.box(x - .09, x + .09, 0, 1.2, R - 1.55, R - 1.35, '#4a3a2c', WD, skip='b'); m.bar((x, 1.05, R - 1.55), (x, 1.05, R - 3.4), .02, '#7a6a4a', 3); [m.box(o.x + q - .02, o.x + q + .02, .02, .05, o.z, o.z1 - .1, '#e6dcc6', WD, skip='b') for q in (-.18, .18)]
    for i in range(n + 1): x = max(-W / 2 + .3, min(W / 2 - .3, -W / 2 + w * i)); m.l < 2 and m.box(x - .3, x + .3, 0, .16, 3.95, H + .3, '#7d4c3f', BR, skip='bu')
    lamp(m, -w / 2, 3.1, .7); lamp(m, w / 2, 3.1, .7)


@kit(18.0, 13.4, 2)
def shed(m):
    """a shore shed of the 1910s: a sandstone kerb, tall glazed doors, boards above in cream and green, a broad gable with a clock-round window"""
    W, H, D = 18.0, 8.6, 12; X = [-7.2, -3.6, 0, 3.6, 7.2]; G = [O(x, .1, 2.9, 3.3, d=.3) for x in X]; F = [O(x, 5.1, 2.6, 2.0, d=.2) for x in X]
    body(m, W, H, D, G + F, W_, IR, 1, ground=(4.0, '#5f7a6a', IR, 0))
    for i, o in enumerate(G): glazing(m, o, 0, '#efe9da', 2, 4, .7, False); surround(m, o, 0, .16, .06, CREAM, sill=False)
    for o in F: surround(m, o, 0, .14, .06, CREAM); glazing(m, o, 0, '#efe9da', 2, 3, .7 if m.r.random() < .5 else 0, False)
    if m.l == 0:
        for z in [4.35 + .3 * i for i in range(int((H - 4.4) / .3))]:      # (weatherboards: a thin line of shade each)
            q = -W / 2
            for o in [o for o in F if o.z - .2 < z < o.z1 + .2] + [None]: b = o.x0 - .2 if o else W / 2; m.box(q, b, 0, .025, z, z + .05, '#d9d3c2', IR, skip='blr', paint=1); q = o.x1 + .2 if o else 0
    if m.l < 2: [m.box(x - .17, x + .17, 0, .14, 0, H - .1, '#3f5a4a', IR, skip='bu') for x in [-W / 2 + .17, -5.4, -1.8, 1.8, 5.4, W / 2 - .17]]
    m.box(-W / 2, W / 2, 0, .2, 3.95, 4.25, CREAM, IR, skip='b'); R = H + 4.2
    m.face([(-W / 2, 0, H), (W / 2, 0, H), (0, 0, R)], (0, 1, 0), W_, IR, 1); m.face([(-W / 2, -D, H), (W / 2, -D, H), (0, -D, R)], (0, -1, 0), W_, IR, 1)
    for s in (-1, 1): m.face([(s * (W / 2 + .5), .7, H - .24), (0, .7, R + .1), (0, -D - .3, R + .1), (s * (W / 2 + .5), -D - .3, H - .24)], (s, 0, 2), '#7f8a88', ZN); m.face([(s * (W / 2 + .5), .7, H - .3), (0, .7, R + .04), (0, -D - .3, R + .04), (s * (W / 2 + .5), -D - .3, H - .3)], (-s, 0, -2), '#cfc6b2', WD); m.face([(s * (W / 2 + .5), .72, H - .5), (0, .72, R - .16), (0, .72, R + .14), (s * (W / 2 + .5), .72, H - .2)], (0, 1, 0), CREAM, IR)
    n = 14 if m.l == 0 else 8; import math; c = H + 1.75; P = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
    m.face([(.98 * a, .07, c + .98 * b) for a, b in P], (0, 1, 0), CREAM, IR); m.face([(.78 * a, .09, c + .78 * b) for a, b in P], (0, 1, 0), GLASS, IR, 0, 1, .7)
    if m.l == 0: m.box(-.03, .03, .09, .12, c - .78, c + .78, CREAM, IR, skip='b'); m.box(-.78, .78, .09, .12, c - .03, c + .03, CREAM, IR, skip='b')
    if m.l < 2: [m.face([(s * a, .1, H + .1), (s * (a + .28), .1, H + .1), (s * (a + .28) * .3, .1, H + .1 + (R - H) * .62), (s * a * .3, .1, H + .1 + (R - H) * .62)], (0, 1, 0), '#3f5a4a', IR) for s in (-1, 1) for a in (4.2,)]
    lamp(m, -5.4, 3.5, .7); lamp(m, 1.8, 3.5, .7)


@kit(17.6, 21.0, 4, rare=.15)
def palace(m):
    """a sandstone palace of the 1880s: an arcade at the street, tall windows between columns, a balustrade, a mansard with round eyes"""
    W, H, D = 17.6, 17.4, 14; X = [-6.6, -3.3, 0, 3.3, 6.6]; G = [O(x, .1 if i == 2 else .75, 2.1, 3.9 if i == 2 else 3.25, 1.05, d=.6) for i, x in enumerate(X)]; F = rows(X, 5.5, 1.5, 3.0, rise=.75, d=.4) + rows(X, 10.0, 1.4, 2.5, d=.36) + rows([x + q for x in X for q in (-.62, .62)], 13.9, .8, 1.9, rise=.4, d=.3)
    body(m, W, H, D, G + F, '#d8bf92', GR, 0, ground=(4.9, SAND2, GR, 0))
    for i, o in enumerate(G): surround(m, o, 0, .3, .1, SAND, sill=i != 2, key=True); door(m, o, 0, W_, False, True, 2) if i == 2 else glazing(m, o, 0, '#3a2c22', 2, 2, .7)
    for o in F: surround(m, o, 0, .17, .08, SAND2, key=o.rise > 0); sash(m, o)
    for z in (4.75, 9.3, 13.2): course(m, W, z, .34, .28)
    P = [-W / 2 + .45, -4.95, -1.65, 1.65, 4.95, W / 2 - .45]
    for x in P:
        if m.l == 2: m.box(x - .22, x + .22, 0, .2, 5.1, 9.3, SAND, GR, skip='bu'); continue
        for a, b in ((5.1, 9.3), (9.64, 13.2)): m.box(x - .32, x + .32, 0, .42, a, a + .3, SAND, GR, skip='b'); m.bar((x, .17, a + .3), (x, .17, b - .3), .2, '#dcc79e', 9 if m.l == 0 else 5, .17, GR); m.box(x - .3, x + .3, 0, .42, b - .32, b, SAND, GR, skip='b')
    m.box(-W / 2 - .04, W / 2 + .04, 0, .62, H - .34, H, SAND, GR, skip='b'); m.l == 0 and [m.box(x - .08, x + .08, 0, .5, H - .66, H - .34, SAND, GR, skip='bt') for x in [-W / 2 + .3 + .62 * i for i in range(int((W - .4) / .62))]]
    m.box(-W / 2, W / 2, .1, .34, H + .85, H + 1.05, SAND, GR); m.box(-W / 2, W / 2, .1, .34, H, H + .14, SAND, GR, skip='u'); [m.box(x - .28, x + .28, .06, .4, H, H + 1.2, SAND, GR, skip='u') for x in P]
    if m.l < 2: [m.bar((x, .22, H + .14), (x, .22, H + .85), .09, SAND, 5 if m.l == 0 else 4, .06, GR) for x in [-W / 2 + .5 + .42 * i for i in range(int((W - .8) / .42))]] if m.l == 0 else m.face([(-W / 2, .2, H + .1), (W / 2, .2, H + .1), (W / 2, .2, H + .9), (-W / 2, .2, H + .9)], (0, 1, 0), '#b7a482', GR)
    a, z = 1.5, H + 3.1; m.face([(-W / 2, -.4, H), (W / 2, -.4, H), (W / 2, -.4 - a, z), (-W / 2, -.4 - a, z)], (0, 1, .4), '#5f686e', SL); m.face([(-W / 2, -.4 - a, z), (W / 2, -.4 - a, z), (W / 2, -D, z), (-W / 2, -D, z)], (0, 0, 1), '#777c80', ZN); [m.face([(s * W / 2, -.4, H), (s * W / 2, -.4 - a, z), (s * W / 2, -D, z), (s * W / 2, -D, H)], (s, 0, 0), '#5f686e', SL) for s in (-1, 1)]
    for x in X: m.box(x - .62, x + .62, -1.6, -.35, H + .7, H + 2.4, SAND, GR, skip='b'); m.face([(x - .36, -.33, H + 1.1), (x + .36, -.33, H + 1.1), (x + .36, -.33, H + 2.05), (x - .36, -.33, H + 2.05)], (0, 1, 0), GLASS, IR, 0, 1, .7 if m.r.random() < .4 else 0)
    lamp(m, -1.65, 3.7, .75); lamp(m, 1.65, 3.7, .75)


@kit(15.6, 21.4, 3)
def market(m):
    """one length of the great market building: shops under round arches, above them a tall arch on clustered columns filled with windows, a cornice, a small wall of arches"""
    W, H, D = 15.6, 19.0, 15; X = (-5.2, 0, 5.2); G = [O(x, .1, 4.0, 4.7, 1.6, d=.5) for x in X]; F = [O(x, 6.2, 3.9, 7.6, 1.95, d=.85) for x in X] + rows([x + q for x in X for q in (-1.3, 0, 1.3)], 15.1, .85, 1.9, rise=.42, d=.3)
    body(m, W, H, D, G + F, '#d2b27c', GR, 0, ground=(5.4, '#c6a56e', GR, 0))
    for o in G: surround(m, o, 0, .34, .12, SAND, sill=False, key=True); glazing(m, o, 0, '#2a3a34', 1, 3, .95, False); m.l < 2 and m.box(o.x0, o.x1, -.4, -.2, 3.0, 3.5, '#24402e', WD, skip='b')
    for o in F[:3]:
        surround(m, o, 0, .36, .14, SAND, key=True); y = -o.d + .02; m.face([(o.x0, y, o.z), (o.x1, y, o.z), (o.x1, y, o.z1), (o.x0, y, o.z1)], (0, 1, 0), '#bf9f68', GR, ao=.8)
        for q in (-1.22, 0, 1.22):
            for z, h in ((6.6, 2.6), (9.9, 2.6)): p = O(o.x + q, z, .92, h, .46, d=.02); m.face([(p.x0, y + .03, p.z), (p.x1, y + .03, p.z), *[(a, y + .03, b) for a, b in reversed(p.top(6 if m.l == 0 else 3))]], (0, 1, 0), GLASS, IR, 0, 1, .7 if m.r.random() < .6 else 0)
            if m.l == 0: m.bar((o.x + q + .61, y + .16, 6.4), (o.x + q + .61, y + .16, 12.4), .1, SAND, 6) if q < 1 else None
        m.l < 2 and m.box(o.x0, o.x1, y, y + .3, 9.3, 9.7, SAND, GR, skip='b')
    for o in F[3:]: surround(m, o, 0, .16, .07, SAND2, sill=False); sash(m, o)
    for z, h in ((5.3, .5), (14.3, .5)): course(m, W, z, h, .34)
    P = (-W / 2 + .3, -2.6, 2.6, W / 2 - .3)
    for x in P:
        if m.l == 2: m.box(x - .3, x + .3, 0, .3, 5.8, H, SAND, GR, skip='bu'); continue
        for q in (-.24, .24): m.bar((x + q, .2, 5.9), (x + q, .2, 11.4), .15, '#dcc08c', 7 if m.l == 0 else 4, .14, GR)
        m.box(x - .48, x + .48, 0, .46, 11.4, 11.8, SAND, GR, skip='b'); m.box(x - .3, x + .3, 0, .3, 14.8, H - .3, SAND, GR, skip='bu')
    m.box(-W / 2, W / 2, 0, .6, H - .4, H, SAND, GR, skip='b'); m.box(-W / 2, W / 2, -.2, .1, H, H + 1.3, '#d2b27c', GR, skip='u'); m.box(-W / 2, W / 2, -.26, .18, H + 1.3, H + 1.5, SAND, GR); [m.box(x - .5, x + .5, -.4, .3, H, H + 2.3, SAND, GR, skip='u') for x in P]
    if m.l == 0: [m.box(-W / 2 + .7 + .9 * i, -W / 2 + 1.1 + .9 * i, .1, .12, H + .3, H + 1.0, '#8f7547', GR, skip='b') for i in range(int((W - 1) / .9))]
    z = H + 2.4; m.face([(-W / 2, -.3, H), (W / 2, -.3, H), (W / 2, -5, z), (-W / 2, -5, z)], (0, .6, 1), '#6d8f7f', ZN); m.face([(-W / 2, -5, z), (W / 2, -5, z), (W / 2, -D, z), (-W / 2, -D, z)], (0, 0, 1), '#6d8f7f', ZN); [m.face([(s * W / 2, -.3, H), (s * W / 2, -5, z), (s * W / 2, -D, z), (s * W / 2, -D, H)], (s, 0, 0), '#c6a56e', GR) for s in (-1, 1)]
    lamp(m, -2.6, 3.9, .8); lamp(m, 2.6, 3.9, .8)


if __name__ == '__main__': T.write('models/town/town-rk.json', NAMES + ['sandstone', 'victorian', 'woolstore', 'cornerpub', 'block70'], 'Sydney’s older streets: tools/blender/town/town_rocks.py', sys.argv[1:]); sys.path.insert(0, os.path.join(T.ROOT, 'tools')); import pack_town; pack_town.pack(os.path.join(T.ROOT, 'models/town/town-rk.json'))
