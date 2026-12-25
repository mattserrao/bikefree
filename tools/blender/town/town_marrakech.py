"""Marrakech's own architecture, with the depth and the surfaces of the other old towns (town.py): garden walls, gates that stand over the road, red arcades, the covered market, cafés round the great square, the blue villa. [marrakech treatment, 25 Dec 2026]

    python3 tools/blender/town/town_marrakech.py [name …]  → models/town/town-mk.json      (then python3 tools/pack_town.py models/town/town-mk.json)

A gate or a market roof is built as two halves, one on each side of the street: each half's pier or shop stands behind its front (y 0), its arch or roof reaches out over the street to y = S, the street's middle. So a stretch of scene
"oldTown" that holds one must be exactly as long as the model is wide, on a straight piece of road, its front S metres from the middle, and "even": true (js/world/toolbox/city/old-town.js). Paint: 1 the wall's, 2 doors, 3 cloth."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import AD, BL, BR, DARK, GLASS, GR, IR, O, PL, SL, TI, WD, Z, awning, body, cables, door, glazing, house, lamp, pot, recess, rows, surround, wall
from town_andes import reja
from town_medi import EARTH, creneaux, horseshoe, iron, moucharabieh
NAMES = []
W_ = '#ffffff'; CREAM, TURQ, DEEP, SAF, RED, COB, YEL, PALE, REED, LOG = '#ead9bd', '#2f8f8a', '#1f5f6a', '#d99a2b', '#a8322a', '#1f3fae', '#f0c02a', '#dcc6a4', '#a88a56', '#6b4a30'
def kit(W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); NAMES.append(f.__name__); return f
    return add


def half(S, z0, rise, kind='round', n=14, back=0.):
    """the half arch over the street: [(y, z)] from the pier (y 0) to the crown over the middle (y S); 'horse': it draws in a little at its foot, 'point': two arcs that meet in a tip"""
    P = []
    for i in range(n + 1):
        t = i / n
        if kind == 'round': y, z = S * t, z0 + rise * math.sqrt(max(0, 1 - (1 - t) ** 2))
        elif kind == 'point': R = 1.45 * S; y = S * t; z = z0 + math.sqrt(max(0, R * R - (R - y) ** 2)) * (rise / math.sqrt(max(1e-6, R * R - (R - S) ** 2)))
        else: a = math.pi * (1 - .16) * (t * .5) + math.pi * .08 * (1 - t) - math.pi * .08 * (1 - t) * 2; y = S - (S + .55) * math.cos(a) / math.cos(-math.pi * .08) * 1.0; z = z0 + rise * (math.sin(a) + math.sin(math.pi * .08)) / (1 + math.sin(math.pi * .08)); y = max(-.0, y) if i else 0
        P.append((y, z))
    P[-1] = (S, P[-1][1]); return P


def gate(m, T_, S, H, P, D=6., col=W_, mat=PL, paint=1, soffit=None, pier=0., top=True, step=True):
    """a slab T_ metres thick along the road: a pier D deep behind y 0 and a wall over the arch P out to the middle; its two faces look up and down the street"""
    X = T_ / 2; n = len(P); z1 = P[0][1]
    for s in (-1, 1):
        x = s * X; q = (s, 0, 0)
        for a, b in ((-1.6, .9), (.9, z1 * .55), (z1 * .55, z1), (z1, H)): m.face([(x, -D, a), (x, 0, a), (x, 0, b), (x, -D, b)], q, col, mat, paint)
        for (y0, a), (y1, b) in zip(P, P[1:]): m.face([(x, y0, a), (x, y1, b), (x, y1, H), (x, y0, H)], q, col, mat, paint)
    m.face([(-X, 0, -1.6), (X, 0, -1.6), (X, 0, z1), (-X, 0, z1)], (0, 1, 0), col, mat, paint); m.face([(-X, -D, -1.6), (X, -D, -1.6), (X, -D, H), (-X, -D, H)], (0, -1, 0), col, mat, paint)
    for (y0, a), (y1, b) in zip(P, P[1:]): m.face([(-X, y0, a), (X, y0, a), (X, y1, b), (-X, y1, b)], (0, S - (y0 + y1) / 2, -(1 + a - z1)), soffit or col, mat, 0 if soffit else paint)
    m.face([(-X, -D, H), (X, -D, H), (X, S, H), (-X, S, H)], (0, 0, 1), col, mat, paint)
    if top:
        k = max(3, round((S + D) / (1.15 if m.l < 2 else 2.3)))
        for i in range(k):
            y = -D + (i + .5) * (S + D) / k; w = (S + D) / k * .6
            for x0, x1 in ((-X, -X + .45), (X - .45, X)): m.box(x0, x1, y - w / 2, y + w / 2, H, H + .55, col, mat, skip='u', paint=paint); step and m.l < 2 and m.box(x0, x1, y - w * .25, y + w * .25, H + .55, H + .95, col, mat, skip='u', paint=paint)


def band(m, X, P, d0, d1, out, col, S, mat=GR, paint=0, teeth=0):
    """a carved ring round the arch on both faces, d0 to d1 from its edge, standing out so far; teeth: every other stone darker"""
    if m.l == 2 and out < .1: return
    c = S; zc = P[0][1]; Q = []
    for i, (y, z) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; t = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*t) or 1; nn = (-t[1] / L, t[0] / L)
        if i == len(P) - 1: nn = (0, 1)
        if i == 0: nn = (-1, 0)
        Q.append(((y + nn[0] * d0, z + nn[1] * d0), (y + nn[0] * d1, z + nn[1] * d1)))
    Q.insert(0, ((Q[0][0][0], .3), (Q[0][1][0], .3)))
    for s in (-1, 1):
        x = s * (X + out)
        for i, ((a, b), (c_, d)) in enumerate(zip(Q, Q[1:])):
            k = col if not teeth or i % 2 else teeth; m.face([(x, *a), (x, *b), (x, *d), (x, *c_)], (s, 0, 0), k, mat, paint)
            if m.l == 0: e = s * X; m.face([(x, *b), (x, *d), (e, *d), (e, *b)], (0, (b[0] + d[0]) / 2 - S, .5), k, mat, paint); m.face([(x, *a), (x, *c_), (e, *c_), (e, *a)], (0, S - (a[0] + c_[0]) / 2, -.5), k, mat, paint)


def putlog(m, x0, x1, z0, z1, y, step=1.35):
    if m.l < 2: [m.box(x + .3 * (j % 2) - .07, x + .3 * (j % 2) + .07, y, y + .012, z - .07, z + .07, '#241a14', IR, skip='blrtu') for j, z in enumerate(T_range(z0, z1, 1.15)) for x in T_range(x0, x1, step)]
def T_range(a, b, s): n = max(1, int((b - a) / s)); return [a + s * (i + .5) for i in range(n)]
def side_holes(m, X, y0, y1, z0, z1):
    if m.l < 2: [m.box(s * X, s * (X + .012), y - .07, y + .07, z - .07, z + .07, '#241a14', IR, skip='bftu') for s in (-1, 1) for j, z in enumerate(T_range(z0, z1, 1.2)) for y in T_range(y0 + .3 * (j % 2), y1, 1.3)]


def lantern(m, x, y, z, r=.2, h=.55, drop=.8, col='#ffcf7a', metal='#6b4a26'):
    """a brass lantern on its chain: six panes of coloured light"""
    n = 6 if m.l == 0 else 4; m.l < 2 and m.bar((x, y, z), (x, y, z - drop), .014, metal, 3); q = z - drop
    m.bar((x, y, q - .16), (x, y, q), r * .95, metal, n, .03); m.bar((x, y, q - .16 - h), (x, y, q - .16), r * .7, col, n, r, glow=1); m.l < 2 and m.bar((x, y, q - .16 - h - .1), (x, y, q - .16 - h), .03, metal, n, r * .74)
    if m.l == 0: [m.bar((x + math.cos(math.tau * i / n) * r * .72, y + math.sin(math.tau * i / n) * r * .72, q - .16 - h), (x + math.cos(math.tau * i / n) * r * 1.02, y + math.sin(math.tau * i / n) * r * 1.02, q - .16), .014, metal, 3) for i in range(n)]


# ---------------------------------------------------------------------------------------------------------------- walls
@kit(9.0, 3.4, 1)
def mkclos(m):
    """a garden's wall, red earth, a pale coping, a niche"""
    W, H, D = 9.0, 3.2, .6; wall(m, -W / 2, W / 2, -1.6, H, 0, [], W_, PL, 1, splits=[.5]); m.face([(-W / 2, -D, -1.6), (W / 2, -D, -1.6), (W / 2, -D, H), (-W / 2, -D, H)], (0, -1, 0), W_, PL, 1); m.box(-W / 2, W / 2, -D - .08, .08, H, H + .16, PALE, PL, skip='lr')
    k = 9 if m.l < 2 else 5
    for i in range(k): x = -W / 2 + (i + .5) * W / k; m.box(x - W / k * .3, x + W / k * .3, -D + .1, 0, H + .16, H + .6, W_, PL, skip='u', paint=1); m.l == 0 and m.box(x - W / k * .14, x + W / k * .14, -D + .1, 0, H + .6, H + .86, W_, PL, skip='u', paint=1)
    m.box(-W / 2, W / 2, 0, .06, -1.6, .5, '#e9d5c4', PL, skip='blr', paint=1)


@kit(9.0, 3.6, 1)
def mkclaustra(m):
    """the same wall opened in three arches: one looks through it at the trees"""
    W, H, D = 9.0, 3.4, .6; A = [O(x, .7, 1.9, 2.1, .95, 'a', d=D) for x in (-2.9, 0, 2.9)]; wall(m, -W / 2, W / 2, -1.6, H, 0, A, W_, PL, 1, splits=[.5]); n = m.l
    U = [-W / 2] + [v for o in A for v in (o.x0, o.x1)] + [W / 2]      # (its back, with the same holes)
    for a, b in zip(U[::2], U[1::2]): m.face([(a, -D, -1.6), (b, -D, -1.6), (b, -D, H), (a, -D, H)], (0, -1, 0), W_, PL, 1)
    for o in A:
        m.face([(o.x0, -D, -1.6), (o.x1, -D, -1.6), (o.x1, -D, o.z), (o.x0, -D, o.z)], (0, -1, 0), W_, PL, 1); P = o.top((12, 6, 4)[m.l]); [m.face([(a, -D, p), (b, -D, q), (b, -D, H), (a, -D, H)], (0, -1, 0), W_, PL, 1) for (a, p), (b, q) in zip(P, P[1:])]; surround(m, o, 0, .16, .05, CREAM, sill=True)
        if m.l < 2: [m.bar((o.x0 + o.w * i / 5, -.3, o.z), (o.x0 + o.w * i / 5, -.3, o.z1 - (.5 if i in (1, 4) else .08)), .022, '#2a2320', 4) for i in range(1, 5)]
    m.box(-W / 2, W / 2, -D - .08, .1, H, H + .18, PALE, PL, skip='lr'); m.l < 2 and m.box(-W / 2, W / 2, -D, 0, H + .18, H + .34, TURQ, TI, skip='lru', gloss=.3)


@kit(9.0, 2.5, 1)
def mkblue(m):
    """the blue garden's wall: cobalt, a white line, yellow pots along its top"""
    W, H, D = 9.0, 2.3, .5; wall(m, -W / 2, W / 2, -1.6, H, 0, [], COB, PL, 0, splits=[.4]); m.face([(-W / 2, -D, -1.6), (W / 2, -D, -1.6), (W / 2, -D, H), (-W / 2, -D, H)], (0, -1, 0), COB, PL); m.box(-W / 2, W / 2, -D - .06, .06, H, H + .13, '#e9e6dc', PL, skip='lr')
    for i, x in enumerate((-3.4, 0, 3.4)):
        m.bar((x, -.25, H + .13), (x, -.25, H + .6), .2, (YEL, '#e9e6dc', '#e88a2a')[i], 10 if m.l == 0 else 5, .3, GR); m.leaves(46, lambda R: (x + R.gauss(0, .24), -.25 + R.gauss(0, .24), H + .72 + abs(R.gauss(0, .3))), ('#4f7a3a', '#5f8a42', '#3f6a34', '#d85a8a'), .13, (0, .3, 1))
    for x in (-1.7, 1.7): o = O(x, .55, 1.0, 1.15, .5, 'a', d=.18); m.l < 2 and (m.box(x - .62, x + .62, 0, .05, .45, 1.9, YEL, PL, skip='b'), m.box(x - .48, x + .48, .02, .06, .58, 1.76, '#16307f', PL, skip='b'))


# ---------------------------------------------------------------------------------------------------------------- gates over the road (halves)
@kit(6.4, 12.4, 1)
def mktour(m):
    """one of a gate's two great towers, square, its top in raised brick"""
    W, H, D = 6.4, 11.2, 6.4; wall(m, -W / 2, W / 2, -1.6, H, 0, [], EARTH, PL, 1, splits=[1.2, 3.4, 5.6, 7.8]); [m.face([(x, 0, -1.6), (x, -D, -1.6), (x, -D, H), (x, 0, H)], (q, 0, 0), EARTH, PL, 1) for x, q in ((-W / 2, -1), (W / 2, 1))]; m.face([(-W / 2, -D, -1.6), (W / 2, -D, -1.6), (W / 2, -D, H), (-W / 2, -D, H)], (0, -1, 0), EARTH, PL, 1); m.face([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, -D, H), (-W / 2, -D, H)], (0, 0, 1), EARTH, PL, 1)
    creneaux(m, W, H, D, .9, .3, stepped=True)
    for q in (-1, 1): [m.box(q * (W / 2 - .36), q * W / 2, y - .32, y + .32, H, H + .6, EARTH, PL, skip='u', paint=1) for y in (-5.6, -4.2, -2.8, -1.4)]
    m.box(-W / 2 - .06, W / 2 + .06, -D - .06, .08, H - 1.5, H - 1.25, PALE, PL)
    if m.l < 2:
        for x in (-1.9, 0, 1.9): o = O(x, H - 4.2, 1.1, 2.1, .55, 'a', d=.2); surround(m, o, 0, .12, .05, '#d8b898', sill=False); m.face([(o.x0, .012, o.z), (o.x1, .012, o.z), (o.x1, .012, o.z1 - .5), (o.x0, .012, o.z1 - .5)], (0, 1, 0), '#7c4632', PL)
        putlog(m, -W / 2 + .3, W / 2 - .3, 1.2, H - 4.6, 0); side_holes(m, W / 2, -D + .3, -.3, 1.2, H - 1.7)
        for q in (-1, 1): m.face([(q * (W / 2 + .012), -4.2, H - 4.2), (q * (W / 2 + .012), -2.2, H - 4.2), (q * (W / 2 + .012), -2.2, H - 2.3), (q * (W / 2 + .012), -4.2, H - 2.3)], (q, 0, 0), '#7c4632', PL)


@kit(5.0, 11.4, 1)
def mkpointe(m):
    """Bab el Khemis over the road: a tall pointed arch in red earth, a pale carved frame"""
    S, X, H = 7.0, 2.5, 10.2; P = half(S, 4.4, 4.6, 'point', (16, 9, 6)[m.l]); gate(m, 5.0, S, H, P, D=5.5, soffit='#b98a6a'); band(m, X, P, .05, .55, .10, PALE, S, teeth='#a86a4c'); band(m, X, P, .75, .95, .06, '#d8b898', S)
    for s in (-1, 1): x = s * (X + .07); [m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (s, 0, 0), PALE, GR) for y0, y1, z0, z1 in ((-1.5, -1.3, .3, 9.6), (-1.5, S, 9.4, 9.6))]
    side_holes(m, X, -5.2, -1.7, 1.2, 9.0); lantern(m, 0, S - .9, 8.6, .3, .8, 1.2)


@kit(3.6, 10.6, 1)
def mkronde(m):
    """a royal gate over the road: one wide round arch, a white line, a roof of green tiles, two lanterns"""
    S, X, H = 7.0, 1.8, 8.6; P = half(S, 3.0, 4.3, 'round', (16, 9, 6)[m.l]); gate(m, 3.6, S, H, P, D=4.6, soffit='#d9b79a', top=False); band(m, X, P, .04, .42, .08, '#efe4d0', S); band(m, X, P, .60, .74, .06, TURQ, S, TI)
    m.box(-X - .1, X + .1, -4.7, S, H, H + .22, '#efe4d0', PL, skip='')
    for s in (-1, 1): m.face([(s * (X + .55), -5.1, H + .22), (s * (X + .55), S, H + .22), (0, S, H + 1.35), (0, -5.1, H + 1.35)], (s * 1.1, 0, 2.3), '#2f7a58', TI, gloss=.35); m.face([(s * (X + .55), -5.1, H + .2), (s * (X + .55), S, H + .2), (s * X, S, H + .2), (s * X, -5.1, H + .2)], (0, 0, -1), '#8a5a3a', WD)
    m.face([(-X - .55, -5.1, H + .22), (X + .55, -5.1, H + .22), (0, -5.1, H + 1.35)], (0, -1, 0), '#efe4d0', PL); lantern(m, 0, S - 2.2, 6.9, .28, .75, .9); m.l < 2 and side_holes(m, X, -4.3, -1.0, 1.4, 7.0)
    if m.l == 0: [m.bar((s * (X + .5), -5.0 + (S + 5.0) * i / 20, H + .27), (0, -5.0 + (S + 5.0) * i / 20, H + 1.4), .07, '#38886a', 4, mat=TI) for s in (-1, 1) for i in range(21)]


@kit(4.4, 11.6, 1)
def mkahmar(m):
    """Bab Ahmar over the road: the widest and reddest, a low round arch that holds the sun"""
    S, X, H = 7.6, 2.2, 9.4; P = half(S, 2.2, 5.6, 'round', (18, 10, 6)[m.l]); gate(m, 4.4, S, H, P, D=7., col='#d9a48c', soffit='#9a4a34'); band(m, X, P, .05, .5, .1, '#d8a88a', S, teeth='#8a3f2c'); side_holes(m, X, -6.7, -.8, 1.2, 8.2)
    m.box(-X - .12, X + .12, -7.1, S, H - .75, H - .5, PALE, PL)


@kit(7.0, 12.4, 1)
def mkagnaou(m):
    """Bab Agnaou over the road: blue-grey stone, ring within ring round a horseshoe arch, storks on its shoulder"""
    S, X, H = 6.0, 3.5, 10.8; G1, G2, G3 = '#9aa3a8', '#7d878e', '#b7b3a6'; P = half(S, 3.6, 4.3, 'round', (18, 10, 6)[m.l]); gate(m, 7.0, S, H, P, D=7., col=G1, mat=BL, paint=0, soffit=G2, top=True)
    for d0, d1, o, c, t in ((.04, .5, .10, G3, G2), (.58, .98, .18, G2, G1), (1.06, 1.5, .26, G3, '#8f7f70'), (1.58, 1.78, .34, G2, 0)): band(m, X, P, d0, d1, o, c, S, teeth=t)
    for s in (-1, 1):
        x = s * (X + .36)
        for y0, y1, z0, z1, c in ((-2.4, -2.1, .3, H - .4, G3), (-2.4, S, H - .75, H - .4, G3), (-2.9, -2.6, .3, H - .1, G2), (-2.9, S, H - .3, H - .05, G2)): m.box(s * X, x, y0, y1, z0, z1, c, GR, skip='l' if s > 0 else 'r')
        if m.l < 2: [m.ball((s * (X + .3), y, 8.4), .34, G3, 1, 8, 4) for y in (-1.3,)]
        lantern(m, s * (X + .9), -1.0, 5.6, .24, .6, .3)
    if m.l < 2: m.leaves(90, lambda R: (R.gauss(1.2, .55), -4.6 + R.gauss(0, .55), H + 1.0 + R.gauss(0, .14)), ('#6b5640', '#8a7050', '#57452f'), .36, (0, .2, 1))


# ---------------------------------------------------------------------------------------------------------------- red arcades
def roof(m, W, H, D): m.face([(-W / 2, 0, H - .05), (W / 2, 0, H - .05), (W / 2, -D, H - .05), (-W / 2, -D, H - .05)], (0, 0, 1), '#c08a6c', PL)      # (seen when the camera rises)
def goods(m, o, k, D):
    """what a craftsman's shop has out: 0 lamps, 1 rugs, 2 pottery, 3 leather, 4 brass, 5 baskets"""
    R = m.r; y = -D + .25; x0, x1 = o.x0 + .15, o.x1 - .15; w = x1 - x0
    m.face([(x0, -D + .03, .3), (x1, -D + .03, .3), (x1, -D + .03, 3.0), (x0, -D + .03, 3.0)], (0, 1, 0), '#6b4426', WD, 0, 0, .5)
    if m.l == 2: return
    if k == 0:
        for i in range(12 if m.l == 0 else 5): x, z = x0 + R.random() * w, R.uniform(1.5, 3.0); m.ball((x, y + R.uniform(0, .7), z), R.uniform(.12, .22), R.choice(('#ffc45a', '#ff9a4a', '#ffd98a', '#e86a4a', '#6ac0b0')), 1.2, 6 if m.l == 0 else 4, 4, glow=1)
    elif k == 1:
        for i in range(3): a = x0 + w * i / 3; c = R.choice(('#a8322a', '#c9672f', '#7a2a3a', '#2a4a6a', '#d9a441')); m.box(a + .04, a + w / 3 - .04, y, y + .04, .35, 2.9, c, WD); m.l == 0 and [m.box(a + .1, a + w / 3 - .1, y + .04, y + .046, z, z + .1, R.choice(('#ead9bd', '#1f2a3a', '#d9a441')), skip='b') for z in (.6, 1.0, 1.5, 2.0, 2.45)]
    elif k == 2: [m.bar((x0 + .2 + i * w / 5, y + .1 + .3 * j, .05 + .5 * (2 - j)), (x0 + .2 + i * w / 5, y + .1 + .3 * j, .42 + .5 * (2 - j)), .13, R.choice(('#2f6f9a', '#b5653a', '#2f7a5a', '#e0d0b0', '#c9942a')), 8 if m.l == 0 else 5, .19, GR, caps=True, gloss=.4) for i in range(5) for j in range(3)]
    elif k == 3: [m.box(x0 + (i + .15) * w / 6, x0 + (i + .85) * w / 6, y + .1, y + .28, z, z + .34, R.choice(('#8a4a26', '#b5722e', '#5a2e1a', '#d9a441', '#a8322a')), WD) for i in range(6) for z in (.5, 1.15, 1.8, 2.45)]
    elif k == 4: [m.ball((x0 + .2 + i * w / 5, y + .1 + .28 * j, .25 + .55 * (2 - j)), .17, '#d9a441', .7, 7 if m.l == 0 else 5, 4, gloss=.8, glow=.25) for i in range(5) for j in range(3)]
    else: [m.bar((x0 + .2 + i * w / 4.4, y + .15 + .35 * j, .05 + .45 * (1 - j)), (x0 + .2 + i * w / 4.4, y + .15 + .35 * j, .45 + .45 * (1 - j)), .2, R.choice(('#c9a45a', '#a8803a', '#d9bc7a', '#b5482a')), 8 if m.l == 0 else 5, .26, WD) for i in range(5) for j in range(2)]


def arcade(m, W, H, n, wares, up=2, col=W_):
    """n horseshoe arches with a walk under them and shops at its back; above, small windows, a wooden screen, a canopy of green tiles, merlons"""
    D = 9; b = W / n; X = [-W / 2 + (i + .5) * b for i in range(n)]; A = [O(x, .06, b - 1.0, 3.7, (b - 1.0) / 2, 'a', d=2.6) for x in X]; F = [O(x, 5.25, .85, 1.5, .42, 'a', d=.22) for x in X]; body(m, W, H, D, A + F, col, PL, 1); m.face([(-W / 2, -2.6, .06), (W / 2, -2.6, .06), (W / 2, 0, .06), (-W / 2, 0, .06)], (0, 0, 1), '#b98a70', SL)
    for i, o in enumerate(A): recess(m, o, W, '#c98f70', PL, 0); surround(m, o, 0, .2, .06, CREAM, sill=False, foot=True); goods(m, o, wares[i % len(wares)], 2.6); m.l < 2 and lantern(m, o.x, -.9, o.z1 - .1, .2, .5, .5)
    if m.l < 2:
        for i, x in enumerate(X): w = b * .36; n_ = 7 if m.l == 0 else 4; [m.face([(x - w + 2 * w * j / n_, .02, 4.35), (x - w + 2 * w * (j + 1) / n_, .02, 4.35), (x - w + 2 * w * (j + .5) / n_, .02, 4.62)], (0, 1, 0), (TURQ, SAF, DEEP)[j % 3], PL, gloss=.4) for j in range(n_)]
    for i, o in enumerate(F):
        if i % 3 == 1: moucharabieh(m, O(o.x, 5.1, 1.5, 1.6), 0, .5)
        else: glazing(m, o, 0, '#6b4a36', lit=.7 if (i + n) % 2 else 0); surround(m, o, 0, .13, .04, CREAM); reja(m, o, .03)
    z = H - .75; m.box(-W / 2, W / 2, 0, .1, z - .5, z - .32, CREAM, PL, skip='blr'); m.face([(-W / 2, 0, z + .28), (W / 2, 0, z + .28), (W / 2, .95, z - .12), (-W / 2, .95, z - .12)], (0, .4, .95), '#2f7a58', TI, gloss=.35); m.face([(-W / 2, 0, z + .2), (W / 2, 0, z + .2), (W / 2, .93, z - .18), (-W / 2, .93, z - .18)], (0, -.4, -.95), '#7a4e32', WD)
    if m.l == 0: k = round(W / .34); [m.bar((-W / 2 + (i + .5) * W / k, 0, z + .31), (-W / 2 + (i + .5) * W / k, .97, z - .09), .06, '#38886a', 4, mat=TI) for i in range(k)]; k = round(W / 1.0); [m.box(-W / 2 + (i + .5) * W / k - .06, -W / 2 + (i + .5) * W / k + .06, 0, .7, z - .32, z - .14, '#6b4a30', WD) for i in range(k)]
    creneaux(m, W, H, D, 1.05, .45, stepped=True); roof(m, W, H, D)


@kit(12.6, 8.6, 2)
def mkarcA(m): arcade(m, 12.6, 8.2, 3, (0, 2, 1))
@kit(9.0, 8.2, 2)
def mkarcB(m): arcade(m, 9.0, 7.6, 2, (3, 4))
@kit(16.4, 9.0, 2)
def mkarcC(m): arcade(m, 16.4, 8.6, 4, (5, 0, 1, 2))
@kit(7.0, 10.6, 3, rare=.15)
def mkriad(m):
    """an inn: a tall studded door under a carved porch, two floors of screens"""
    W, H, D = 7.0, 10.2, 9; d = O(0, .1, 2.0, 3.4, 1.0, 'a', d=.6); F = [O(x, z, .8, 1.5, .4, 'a', d=.22) for z in (5.0, 7.6) for x in (-2.3, 2.3)]; body(m, W, H, D, [d] + F, W_, PL, 1); horseshoe(m, d, 0, tiles=True); door(m, d, 0, W_, True, paint=2); [(glazing(m, o, 0, '#6b4a36', lit=.7), surround(m, o, 0, .13, .04, CREAM), reja(m, o, .03)) for o in F]; moucharabieh(m, O(0, 5.0, 1.9, 1.8), 0, .7); moucharabieh(m, O(0, 7.6, 1.5, 1.5), 0, .5); creneaux(m, W, H, D, stepped=True); roof(m, W, H, D)
    for s in (-1, 1): lantern(m, s * 1.7, .45, 4.0, .22, .55, .35); m.l < 2 and m.box(s * 1.7 - .03, s * 1.7 + .03, 0, .5, 3.98, 4.04, '#3a2a20'); pot(m, s * 1.9, .5, .32, .55, 1.3)
    m.leaves(420, lambda R: (R.uniform(1.2, 3.4), .06 + abs(R.gauss(0, .16)), 4.6 - abs(R.gauss(0, 1.1))), ('#b53a6a', '#c9467a', '#d85a8a', '#4f6a38', '#5d7a42'), .15, (0, 1, .2))


# ---------------------------------------------------------------------------------------------------------------- the covered market (S = 6.0)
def booth(m, k, S=6.0, W=6.0, reeds=True, h=5.4):
    """one bay of the market: a shop open to the street, full of one trade, and half the reed roof over the lane"""
    R = m.r; H = h; o = O(0, .25, W - 1.0, 3.0, d=2.2); u = O(0, 3.9, 1.4, .9, .45, 'a', d=.25); body(m, W, H, 7, [o, u], W_, PL, 1); recess(m, o, W, '#7a4e32', WD, 0); glazing(m, u, 0, '#6b4a36', lit=.7); y = -2.2
    roof(m, W, H, 7)
    m.box(-W / 2 + .4, W / 2 - .4, -.25, .5, .0, .55, '#8a5a36', WD, skip='bu'); l = m.l; n = 8 if l == 0 else 5
    m.face([(o.x0, y + .02, .3), (o.x1, y + .02, .3), (o.x1, y + .02, 3.2), (o.x0, y + .02, 3.2)], (0, 1, 0), '#6b4426', WD, 0, 0, .55)
    for s in (-1, 1): m.box(s * (W / 2 - .52) - .09, s * (W / 2 - .52) + .09, 0, .16, .25, 3.35, W_, WD, skip='b', paint=2)
    m.box(-W / 2 + .3, W / 2 - .3, 0, .2, 3.25, 3.55, W_, WD, skip='b', paint=2)
    if l < 2:
        if k == 0:      # lamps
            for i in range(26 if l == 0 else 9): x, z = R.uniform(-2.3, 2.3), R.uniform(1.0, 3.1); c = R.choice(('#ffc45a', '#ffb04a', '#ffe0a0', '#ff8a4a', '#e8584a', '#58c0b0', '#7a8af0')); m.ball((x, R.uniform(-1.8, .3), z), R.uniform(.12, .27), c, R.choice((1, 1.4, .8)), n, 4, glow=1)
        elif k == 1:      # spices: cones in tubs
            for j in range(3):
                for i in range(6): x = -2.1 + i * .84; q = (x, .28 - j * .62, .55 + j * .42); c = R.choice(('#c8401e', '#e0962a', '#8a5a2a', '#d9b82a', '#7a2a22', '#6a7a3a', '#e0c89a')); m.bar((q[0], q[1], q[2] - .5 if j == 0 else q[2] - .3), q, .3, '#8a6a42', n, .33, WD); m.bar(q, (q[0], q[1], q[2] + .46), .31, c, n, .01, GR)
        elif k == 2:      # rugs, hung and piled
            for i, x in enumerate((-2.0, -1.0, 0, 1.0, 2.0)): c, c2 = R.choice((('#a8322a', '#ead9bd'), ('#c9672f', '#2a3a5a'), ('#2a4a6a', '#d9a441'), ('#7a2a3a', '#d9a441'), ('#d9a441', '#7a2a22'))); yy = .12 if i in (0, 4) else -1.2; m.box(x - .44, x + .44, yy, yy + .05, .6, 3.2, c, WD); l == 0 and [m.box(x - .36, x + .36, yy + .05, yy + .056, z, z + .12, c2, skip='b') for z in (.8, 1.25, 1.75, 2.3, 2.8)]
            [m.box(-1.9 + i * 1.3, -.8 + i * 1.3, -.7, .4, .55 + .13 * j, .67 + .13 * j, R.choice(('#a8322a', '#c9672f', '#2a4a6a', '#ead9bd', '#7a2a3a')), WD) for i in range(3) for j in range(6)]
        elif k == 3:      # slippers in rows
            for j in range(6 if l == 0 else 3):
                for i in range(12 if l == 0 else 6): w = 4.4 / (12 if l == 0 else 6); m.box(-2.2 + i * w + .04, -2.2 + (i + .8) * w, .2 - j * .28, .46 - j * .28, .6 + j * .38, .7 + j * .38, ('#e0b02a', '#c8402a', '#2f6f9a', '#e9e0cc', '#7a3a6a', '#2f7a5a')[(i // 2 + j) % 6], WD)
        elif k == 4:      # pottery: bowls, tagines
            for j in range(4):
                for i in range(7 if l == 0 else 4): x = -2.2 + i * (4.4 / (6 if l == 0 else 3)); z = .55 + j * .5; yy = .25 - j * .5; c = R.choice(('#2f6f9a', '#2f7a5a', '#c9672f', '#e9e0cc', '#c9942a', '#8a3a2a')); m.bar((x, yy, z), (x, yy, z + .1), .2, c, n, .26, GR, gloss=.5); m.bar((x, yy, z + .1), (x, yy, z + .44), .23, c, n, .03, GR, gloss=.5)
        elif k == 5:      # brass trays and teapots
            for i in range(9 if l == 0 else 5): x, z = -2.2 + i * (.55 if l == 0 else 1.1), 2.1 + .55 * (i % 2); m.bar((x, -.4, z), (x, -.34, z), .3, '#e0aa4a', 12 if l == 0 else 6, .3, caps=True, gloss=.85, glow=.3)
            [m.ball((-2.1 + i * .7, .1 - .5 * j, .8 + .45 * j), .19, '#d9a441', .9, n, 4, gloss=.85, glow=.25) for i in range(7) for j in range(2)]
        for i in range(3 if l == 0 else 2): lantern(m, -1.6 + 1.6 * i, .75, 3.7, .19, .46, .3 + .2 * (i % 2), R.choice(('#ffc45a', '#ff9a4a', '#ffe0a0')))
    if reeds:      # trunks across the lane, reed mats on them with gaps where the light falls through; it rises to the middle
        zr = lambda y: H - .25 + 1.35 * y / S; [m.bar((x, -.4, zr(-.4) - .1), (x, S, zr(S) - .1), .1, LOG, 6 if l == 0 else 4, mat=WD) for x in (-W / 2 + .6, 0, W / 2 - .6)]; q = (22, 11, 6)[l]
        for i in range(q):
            y0 = .05 + (S - .05) * i / q; y1 = y0 + (S - .05) / q * (.74 if l < 2 else .8); c = R.choice((REED, '#957846', '#b99a64', '#8a6c3e')); a, b = -W / 2, W / 2
            if l == 0 and R.random() < .22: a, b = (a, R.uniform(-1, 1)) if R.random() < .5 else (R.uniform(-1, 1), b)
            m.face([(a, y0, zr(y0)), (b, y0, zr(y0)), (b, y1, zr(y1)), (a, y1, zr(y1))], (0, 0, 1), c, WD); m.face([(a, y0, zr(y0) - .03), (b, y0, zr(y0) - .03), (b, y1, zr(y1) - .03), (a, y1, zr(y1) - .03)], (0, 0, -1), '#7a6238', WD)
        for x, d in ((-1.5, .9), (1.5, 1.5)): lantern(m, x, S - .7, zr(S) - .2, .3, .72, d, ('#ffc45a', '#ffb04a', '#ffdf9a')[k % 3])
        l == 0 and lantern(m, 0, 2.6, zr(2.6) - .2, .2, .5, .5, '#ff9a5a')
    m.box(-W / 2, W / 2, -.5, .06, H - .2, H + .1, PALE, PL, skip='lr')
for _k in range(6):
    def _f(m, k=_k): booth(m, k)
    _f.__name__ = f'mksouk{_k}'; globals()[_f.__name__] = kit(6.0, 5.4, 1)(_f)


@kit(1.6, 8.6, 1)
def mksoukend(m):
    """the market's mouth: an earth wall across the lane with a horseshoe arch"""
    S, X, H = 6.0, .8, 7.6; P = half(S, 2.8, 3.5, 'round', (16, 9, 6)[m.l]); gate(m, 1.6, S, H, P, D=4., soffit='#b98a6a'); band(m, X, P, .04, .4, .08, CREAM, S, teeth='#2f7a6a'); band(m, X, P, .5, .62, .06, SAF, S)
    for s in (-1, 1): lantern(m, s * 1.2, -.5, 4.6, .22, .55, .3); m.l < 2 and m.box(s * .8, s * 1.25, -.53, -.47, 4.57, 4.63, '#3a2a20')


# ---------------------------------------------------------------------------------------------------------------- cafés round the square
def cafe(m, W, H, seed):
    """three floors open to the square: lit café below, a terrace of parasols on each floor above, a string of bulbs along every rail"""
    D = 9; n = round(W / 3.4); X = [-W / 2 + (i + .5) * W / n for i in range(n)]; A = [O(x, .1, W / n - .7, 3.1, .7, 'a', d=1.8) for x in X]; body(m, W, 4.2, D, A, W_, PL, 1); R = m.r
    for o in A: recess(m, o, W, '#c98f70', PL, 0); glazing(m, O(o.x, o.z, o.w, o.h, o.rise, 'a', d=1.78), 0, '#5a3a26', 1, 3, lit=.9, curtain=False); surround(m, o, 0, .16, .05, CREAM, sill=False)
    awning(m, -W / 2 + .3, W / 2 - .3, 3.95, 1.7, .5, 12)
    z = 4.2; back = -3.2; F = [O(x, z + .1, 1.3, 2.4, .6, 'a', d=.25) for x in X]
    def shifted(y0, z0, z1, ops):      # the upper floor stands back behind its terrace
        U = sorted({-W / 2, W / 2, *[v for o in ops for v in (o.x0, o.x1)]})
        for a, b in zip(U, U[1:]):
            op = next((o for o in ops if o.x0 - 1e-3 < (a + b) / 2 < o.x1 + 1e-3), None)
            for c, d in ([(z0, z1)] if not op else [(op.z1, z1)]): m.face([(a, y0, c), (b, y0, c), (b, y0, d), (a, y0, d)], (0, 1, 0), W_, PL, 1)
        for o in ops: m.face([(o.x0, y0 - .1, o.z), (o.x1, y0 - .1, o.z), (o.x1, y0 - .1, o.z1), (o.x0, y0 - .1, o.z1)], (0, 1, 0), '#ffcf8a', IR, 0, 0, .8); m.l < 2 and m.box(o.x - .04, o.x + .04, y0 - .1, y0 - .04, o.z, o.z1, '#4a3222', WD)
    floors = [(z, back)] + ([(z + 3.2, back - 2.6)] if H > 9 else [])
    for fz, fy in floors:
        ops = [O(x, fz + .1, 1.3, 2.3) for x in X]; shifted(fy, fz, fz + 3.2, ops); [m.face([(x, fy, fz), (x, -D, fz), (x, -D, fz + 3.2), (x, fy, fz + 3.2)], (s, 0, 0), W_, PL, 1) for x, s in ((-W / 2, -1), (W / 2, 1))]; m.face([(-W / 2, -D, fz), (W / 2, -D, fz), (W / 2, -D, fz + 3.2), (-W / 2, -D, fz + 3.2)], (0, -1, 0), W_, PL, 1)
        e = fy + 3.1 if fy > -4 else fy + 2.5; m.face([(-W / 2, -D, fz + .04), (W / 2, -D, fz + .04), (W / 2, 0 if fz == z else fy + 2.6, fz + .04), (-W / 2, 0 if fz == z else fy + 2.6, fz + .04)], (0, 0, 1), '#b98a70', SL)
        for i in range(12 if m.l == 0 else 5): q = 12 if m.l == 0 else 5; x = -W / 2 + (i + .5) * W / q; m.box(x - W / q * .3, x + W / q * .3, e - .16, e, fz, fz + .82, W_, PL, skip='u', paint=1)
        m.box(-W / 2, W / 2, e - .2, e + .04, fz + .82, fz + .95, CREAM, PL)
        if m.l < 2:
            for i in range(round(W / .7)): x = -W / 2 + .35 + i * .7; m.ball((x, e + .1, fz + 1.55 + .16 * math.cos(i * 1.4)), .06, '#ffe2a4', 1, 5, 3, glow=1)
            for i in range(max(2, round(W / 4))): x = -W / 2 + 2 + i * (W - 4) / max(1, round(W / 4) - 1); c = ('#efe4d0', '#c8502e', '#2f7a6a')[(i + seed) % 3]; m.bar((x, e - 1.3, fz), (x, e - 1.3, fz + 2.3), .03, '#6b4a30', 4); m.bar((x, e - 1.3, fz + 2.05), (x, e - 1.3, fz + 2.55), 1.35, c, 8, .05, WD); m.bar((x, e - 1.3, fz + .7), (x, e - 1.3, fz + .74), .45, '#8a5a36', 7, .45, WD, caps=True)
    top = floors[-1][0] + 3.2; fy = floors[-1][1]; m.box(-W / 2, W / 2, -D, fy + .06, top, top + .12, CREAM, PL); k = round(W / 1.05)
    for i in range(k): x = -W / 2 + (i + .5) * W / k; m.box(x - .32, x + .32, fy - .34, fy + .02, top + .12, top + .62, W_, PL, skip='u', paint=1)
    [m.box(x - .05, x + .05, 0, .05, 0, 4.2, CREAM, PL, skip='bu') for x in (-W / 2 + .05, W / 2 - .05)]
@kit(13.6, 11.4, 3)
def mkcafeA(m): cafe(m, 13.6, 11, 0)
@kit(10.2, 8.2, 2)
def mkcafeB(m): cafe(m, 10.2, 8, 1)


# ---------------------------------------------------------------------------------------------------------------- the blue villa, the potters' house
@kit(18.0, 9.6, 2)
def mkvilla(m):
    """the villa in the blue garden: cobalt cubes, yellow frames, a studio of glass, a green pergola before it"""
    m.box(-9, 9, -11, 0, -1.6, 4.4, COB, PL, skip='uf'); G = [O(x, .5, 1.5, 2.9, .75, 'a', d=.4) for x in (-6.6, -3.9)] + [O(1.2, .4, 6.4, 3.0, d=.5)] + [O(7.0, .5, 1.5, 2.9, .75, 'a', d=.4)]; wall(m, -9, 9, -1.6, 4.4, 0, G, COB, PL, 0, splits=[.4])
    for o in (G[0], G[1], G[3]): surround(m, o, 0, .22, .07, YEL, sill=False); glazing(m, o, 0, '#2f8a5a', 2, 2, lit=.7)
    glazing(m, G[2], 0, '#2f8a5a', 2, 7, lit=.75, curtain=False); m.box(-2.3, 4.7, 0, .1, 3.42, 3.62, YEL, PL, skip='b')
    m.box(-3.4, 6.2, -10, -1.6, 4.4, 8.6, COB, PL, skip='u'); [m.box(x - .75, x + .75, -1.6, -1.5, 5.4, 7.4, YEL, PL, skip='b') or m.box(x - .55, x + .55, -1.55, -1.46, 5.6, 7.2, '#ffd58a', IR, skip='b', glow=.7) for x in (-1.8, 1.4, 4.6)]
    for x0, x1, y0, y1, z in ((-9.1, 9.1, -11.1, .1, 4.4), (-3.5, 6.3, -10.1, -1.5, 8.6)): m.box(x0, x1, y0, y1, z, z + .16, '#e9e6dc', PL)
    for i in range(6): x = -8.4 + i * 3.36; m.bar((x, .55, -.2), (x, .55, .55), .3, (YEL, '#e88a2a', '#e9e6dc')[i % 3], 10 if m.l == 0 else 5, .42, GR); m.leaves(60, lambda R: (x + R.gauss(0, .3), .55 + R.gauss(0, .3), .8 + abs(R.gauss(0, .55))), ('#4f7a3a', '#5f8a42', '#3f6a34'), .16, (0, .3, 1))
    m.leaves(700, lambda R: (-9 + abs(R.gauss(0, 1.5)), .1 + abs(R.gauss(0, .2)), 4.6 - abs(R.gauss(0, 1.3))), ('#b53a8a', '#d85aa0', '#c9467a', '#4f7a3a'), .16, (0, 1, .2)); m.leaves(500, lambda R: (6.2 + R.gauss(0, 1.1), -1.4 + abs(R.gauss(0, .2)), 8.5 - abs(R.gauss(0, 1.1))), ('#b53a8a', '#d85aa0', '#c9467a', '#4f7a3a'), .17, (0, 1, .2))


if __name__ == '__main__': T.write('models/town/town-mk.json', NAMES, 'Marrakech: tools/blender/town/town_marrakech.py', sys.argv[1:])
