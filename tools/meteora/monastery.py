"""[meteora treatment, 25 Dec 2026] The monasteries, each built to the head of its own tower (rock_kit.py 'megalo' and 'finger'): origin at the middle of the head, y 0 its floor, front −z.
Plain walls of cream plaster and tawny stone that go on from the cliff, low hipped roofs of tile, galleries of timber over the drop, a church with an eight-sided drum, a winch house with its beam. Lit windows are kept apart (…-glow)."""
import math
import numpy as np
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
PLASTER, CREAM, STONE, STONE2, TILE, TILE2, WOOD, WOOD2, GLASS, BRICK, CYP = '#dccdb0', '#e9dfc8', '#b9a586', '#a39074', '#b0532f', '#a0472a', '#6a4329', '#7f5535', '#2b2f33', '#a8583a', '#2f4128'
tint = lambda c, k: np.clip((rgb(c) if isinstance(c, str) else c) * k, 0, 255)


class At:
    """a turned place: at(x along, y, z back) → the model's own"""
    def __init__(s, x, z, yaw=0): s.x, s.z = x, z; s.c, s.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); s.r = math.radians(yaw)
    def __call__(s, a, y, b): return (s.x + a * s.c - b * s.s, y, s.z + a * s.s + b * s.c)


def face(m, T, a0, a1, y0, y1, b, col, axis='x', out=-1, glow=False):
    """an upright patch: axis x: across the front (b its depth); axis z: down a side (b its place across)"""
    P = [(a0, y0), (a0, y1), (a1, y1), (a1, y0)]; q = [T(u, y, b) if axis == 'x' else T(b, y, u) for u, y in P]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); want = np.subtract(T(0, 0, out), T(0, 0, 0)) if axis == 'x' else np.subtract(T(out, 0, 0), T(0, 0, 0))
    if n @ want < 0: q = q[::-1]
    m.quad(*q, col)
    if glow: m.lit.append(q)


def windows(m, T, w, h, y, d, side, n, rows, seed, wood=False):
    """rows of small deep windows on one side: f front, b back, l left, r right"""
    if m.l == 2: return
    R = np.random.default_rng(seed); L = w if side in 'fb' else d; ax = 'x' if side in 'fb' else 'z'; o = -1 if side in 'fl' else 1; at = {'f': -d / 2, 'b': d / 2, 'l': -w / 2, 'r': w / 2}[side]; st = h / rows
    for r in range(rows):
        for i in range(n):
            u = (i + .5) / n * L - L / 2 + R.uniform(-.15, .15) * L / n; ww, hh = (1.0, 1.45) if r else (.8, 1.1); yy = y + r * st + st * .36; lit = R.uniform() < .42; e = o * .06
            if m.l == 0: face(m, T, u - ww / 2 - .2, u + ww / 2 + .2, yy - .2, yy + hh + .25, at + e, tint(STONE, .92) if not wood else WOOD, ax, o)
            face(m, T, u - ww / 2, u + ww / 2, yy, yy + hh, at + e * 1.7, GLASS, ax, o, glow=lit)
            if m.l == 0: face(m, T, u - .05, u + .05, yy, yy + hh, at + e * 2.3, WOOD2, ax, o)


def hip(m, T, w, d, y, rise, col=TILE, over=.7):
    """a low hipped roof, its tiles in runs of two tones; a closed underside"""
    W, D = w / 2 + over, d / 2 + over; k = min(W, D); a, b = W - k, D - k; ridge = [T(-a, y + rise, -b), T(a, y + rise, b)]; c = [T(-W, y, -D), T(W, y, -D), T(W, y, D), T(-W, y, D)]
    A, B = (T(-a, y + rise, 0), T(a, y + rise, 0)) if W >= D else (T(0, y + rise, -b), T(0, y + rise, b))
    F = ((c[0], c[1], B, A), (c[1], c[2], B, B), (c[2], c[3], A, B), (c[3], c[0], A, A)) if W >= D else ((c[0], c[1], A, A), (c[1], c[2], B, A), (c[2], c[3], B, B), (c[3], c[0], A, B)); n = (10, 4, 1)[m.l]
    for j, (p, q, r, s) in enumerate(F):
        p, q, r, s = (np.array(v, float) for v in (p, q, r, s)); nn = max(1, round(n * np.linalg.norm(q - p) / 14))
        for i in range(nn):
            f, g = i / nn, (i + 1) / nn; P = [p + (q - p) * f, p + (q - p) * g, s + (r - s) * g, s + (r - s) * f]; N = np.cross(P[1] - P[0], P[2] - P[0]) if np.linalg.norm(P[2] - P[1]) > .01 else np.cross(P[1] - P[0], P[3] - P[0])
            if N[1] < 0: P = P[::-1]
            N = N * np.sign(N[1]); N /= np.linalg.norm(N) + 1e-9; m.add(P, [N] * 4, tint(col, .93 + .12 * (i % 2) + .03 * math.sin(i * 5 + j)), [0, 1, 2, 0, 2, 3])
    m.quad(c[0], c[3], c[2], c[1], tint(WOOD, .8), both=True)


def box(m, T, w, d, y0, y1, col, sides='fblr'):
    for q in sides:
        if q in 'fb': face(m, T, -w / 2, w / 2, y0, y1, (-d if q == 'f' else d) / 2, tint(col, 1 if q == 'f' else .97), 'x', -1 if q == 'f' else 1)
        else: face(m, T, -d / 2, d / 2, y0, y1, (-w if q == 'l' else w) / 2, tint(col, .98), 'z', -1 if q == 'l' else 1)
    m.quad(T(-w / 2, y1, -d / 2), T(-w / 2, y1, d / 2), T(w / 2, y1, d / 2), T(w / 2, y1, -d / 2), tint(col, 1.02), both=True)


def house(m, x, z, w, d, h, yaw=0, col=PLASTER, rows=2, foot=7, rise=None, base=True, sides='fblr', seed=0, roof=TILE, y=0):
    """a wing: a stone foot that goes down into the cliff, plaster above, windows, a tiled roof"""
    T = At(x, z, yaw); stone = h * .34 if base else 0; box(m, T, w, d, y - foot, y + stone, STONE); box(m, T, w + .02, d + .02, y + stone, y + h, col); hip(m, T, w, d, y + h, rise or min(w, d) * .24, roof)
    for q in sides: L = w if q in 'fb' else d; windows(m, T, w, h, y, d, q, max(1, round(L / 3.4)), rows, seed + ord(q))
    if m.l == 0: box(m, T, w + .34, d + .34, y + stone - .14, y + stone + .14, STONE2)
    return T


def gallery(m, T, a0, a1, y, b, out=2.2, h=2.7, roof=True):
    """a closed balcony of timber over the drop, on long struts, along the front of T at depth b"""
    w = a1 - a0; c = (a0 + a1) / 2; G = lambda a, yy, k: T(c + a, yy, b + k); Q = type('T', (), {'__call__': lambda s, a, yy, k: G(a, yy, k)})(); Q0 = lambda a, yy, k: G(a, yy, k - out / 2)
    box(m, Q0, w, out, y - .25, y + 1.05, WOOD); box(m, Q0, w, out, y + h - .2, y + h, WOOD)
    if roof: hip(m, Q0, w, out, y + h, .7, TILE2, .35)
    n = max(2, round(w / 1.6))
    if m.l < 2:
        for i in range(n + 1): u = -w / 2 + w * i / n; m.box(*[G(u, y + 1.05, -out + .08)[k] for k in range(3)], .16, h - 1.2, .16, WOOD2)
        face(m, Q0, -w / 2 + .1, w / 2 - .1, y + 1.05, y + h - .2, out / 2 - .15, '#4a3222', 'x', -1, glow=False)
    if m.l == 0:
        for i in range(0, n + 1): u = -w / 2 + w * i / n; m.rod(G(u, y - .2, -out + .15), G(u, y - 2.9, .05), .11, .13, 5, WOOD2)


def church(m, x, z, k, yaw=0, y=0):
    """a cross-in-square church: striped walls, apse, an eight-sided drum with narrow lights, a tiled cap, a cross"""
    T = At(x, z, yaw); bands = 6 if m.l == 0 else 1; h = 6.4 * k
    for i in range(bands): box(m, T, 8.6 * k, 10.5 * k, y + (h * i / bands if i else -8), y + h * (i + 1) / bands, STONE if i % 2 == 0 else tint(BRICK, 1.02))
    hip(m, T, 8.6 * k, 10.5 * k, y + h, 1.7 * k, TILE, .5); T2 = At(*[T(0, 0, 0)[i] for i in (0, 2)], yaw + 90); box(m, T2, 11.5 * k, 4.2 * k, y - 8, y + h * 1.02, STONE); hip(m, T2, 11.5 * k, 4.2 * k, y + h * 1.02, 1.5 * k, TILE, .4)
    seg = 8 if m.l < 2 else 6; cx, _, cz = T(0, 0, 0); m.lathe(cx, y + h, cz, [(2.5 * k, 0), (2.5 * k, 3.5 * k)], seg, CREAM); m.lathe(cx, y + h + 3.5 * k, cz, [(2.95 * k, -.1), (2.95 * k, .12), (2.0 * k, 1.05 * k), (.9 * k, 1.75 * k), (.05, 2.1 * k)], seg, TILE)
    if m.l < 2:
        for i in range(8): a = math.radians(yaw + 22.5 + i * 45); r = 2.5 * k * math.cos(math.pi / 8) + .05; D = At(cx + math.sin(a) * r, cz - math.cos(a) * r, math.degrees(a)); face(m, D, -.28 * k, .28 * k, y + h + .8 * k, y + h + 2.9 * k, 0, GLASS, 'x', -1, glow=i % 2 == 0)
        m.box(cx, y + h + 5.5 * k, cz, .14, 1.5, .14, '#c9a24a'); m.box(cx, y + h + 5.5 * k + .85, cz, .8, .14, .14, '#c9a24a')


def cypress(m, x, z, h, y=0): m.lathe(x, y, z, [(.12, 0), (.18, h * .1), (h * .115, h * .22), (h * .125, h * .42), (h * .09, h * .7), (h * .04, h * .9), (.02, h)], (9, 6, 5)[m.l], CYP)


def winch(m, x, z, yaw, y=0):
    """the net's own house: a tall narrow tower of stone, its cabin of boards out over the drop, the beam and its wheel"""
    T = At(x, z, yaw); box(m, T, 4.6, 5, y - 8, y + 6.4, STONE); C = lambda a, yy, b: T(a, yy, b - 1.9); box(m, C, 4.2, 4.4, y + 3.0, y + 6.4, WOOD); hip(m, C, 4.6, 5.6, y + 6.4, 1.5, TILE); face(m, C, -1.1, 1.1, y + 3.2, y + 5.6, -2.26, '#1d1916', 'x', -1); p = C(0, y + 5.4, -2.2); q = C(0, y + 5.6, -4.6); m.rod(p, q, .16, .14, 6, WOOD2)
    if m.l < 2: [m.rod(C(a, y + 3.0, -2.0), C(a * .8, y - .8, .55), .13, .15, 5, WOOD2) for a in (-1.7, 1.7)]


def terrace(m, x0, x1, z, y=0, h=1.3): m.box((x0 + x1) / 2, y - 2, z, x1 - x0, h + 2, .55, STONE)


def begin(m):
    m.lit = []
    def glow(g):
        for q in m.lit: q = [np.array(v, float) for v in q]; n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n) + 1e-9; g.quad(*[v + n * .035 for v in q], (255, 196, 112))
    m.glow = glow


def megalo(m):
    """the Great Meteoron: a whole village along a broad head, 124 by 80 m"""
    begin(m); house(m, -46, -27, 26, 13, 13.5, 8, CREAM, 3, 7, seed=1); T = house(m, -20, -33, 27, 12, 11, -2, PLASTER, 2, 7, seed=2); gallery(m, T, -10, 4, 6.4, -6.02); T = house(m, 9, -34, 24, 11, 15, 1, CREAM, 3, 7, seed=3); gallery(m, T, -4, 10, 9.6, -5.52); house(m, 36, -30, 24, 12, 10.5, -8, PLASTER, 2, 7, seed=4)
    house(m, 55, -12, 12, 26, 12.5, -6, CREAM, 3, 7, seed=5); house(m, -58, -6, 11, 24, 10, 5, PLASTER, 2, 7, seed=6); house(m, -36, 24, 34, 12, 9.5, -8, PLASTER, 2, 7, seed=7); house(m, 26, 27, 38, 12, 11, 6, CREAM, 2, 7, seed=8); house(m, -6, 33, 20, 9, 7, 0, STONE, 1, 7, seed=9)
    church(m, -4, -4, 2.0, 0, 5); church(m, 32, -4, 1.25, 90, 4); winch(m, -62, -24, -48); [cypress(m, x, z, h) for x, z, h in ((-30, -8, 15), (-26, 2, 12), (16, -16, 14), (44, 8, 13), (14, 10, 11), (-44, 6, 13))]; terrace(m, -8, 40, 14)


def broad(m):
    """Varlaam and Saint Stephen: long wings, one high, with a garden at the near end"""
    begin(m); T = house(m, -30, -30, 40, 13, 14, 3, CREAM, 3, 7, seed=21); gallery(m, T, -16, -4, 9.0, -6.52); gallery(m, T, 6, 17, 9.0, -6.52); house(m, 4, -34, 22, 12, 9.5, -2, STONE, 2, 7, seed=22); house(m, 26, -31, 16, 14, 17, -4, PLASTER, 4, 7, seed=23); house(m, -56, -10, 12, 26, 11.5, 6, PLASTER, 2, 7, seed=24)
    house(m, 54, -8, 12, 22, 9, -4, CREAM, 2, 7, seed=25); house(m, -30, 26, 40, 11, 10, -5, PLASTER, 2, 7, seed=26); house(m, 22, 29, 30, 11, 8, 5, STONE, 2, 7, seed=27); church(m, -10, -6, 1.7, 0, 5); winch(m, 46, -28, 24); [cypress(m, x, z, h) for x, z, h in ((14, -10, 15), (20, -4, 13), (32, 2, 16), (38, -8, 12), (-28, 4, 13), (28, 12, 11))]; terrace(m, 36, 58, -22)


def spire(m):
    """Holy Trinity: a small cluster round its church, a garden, all of it on one tall finger"""
    begin(m); T = house(m, -9, -20, 24, 10, 9.5, 4, CREAM, 2, 7, seed=41); gallery(m, T, -6, 8, 5.6, -5.02); house(m, 13, -17, 16, 11, 13, -8, PLASTER, 3, 7, seed=42); house(m, -23, -2, 10, 20, 8.5, 6, PLASTER, 2, 7, seed=43); house(m, 21, 4, 10, 18, 9, -4, CREAM, 2, 7, seed=44); house(m, 2, 20, 24, 9, 7.5, 0, STONE, 1, 7, seed=45)
    church(m, 0, -2, 1.4, 0, 4.5); winch(m, -25, -17, -40); [cypress(m, x, z, h) for x, z, h in ((-11, 8, 13), (12, 9, 14), (11, -7, 10))]


def keep(m):
    """Roussanou and Saint Nicholas: one house that fills the whole head, wall flush with cliff, storey on storey"""
    begin(m); T = house(m, -6, -6, 34, 37, 11, 0, STONE, 2, 7, rise=2, seed=61, base=False); T = house(m, -9, -9, 29, 31, 10.5, 0, CREAM, 3, 0, rise=6, seed=62, base=False, y=11); gallery(m, T, -13, 1, 16.4, -15.52, 2.6); gallery(m, At(-9, -9, -90), -12, 4, 16.4, -14.52, 2.4)
    T = house(m, 17, 0, 16, 30, 15, 0, PLASTER, 4, 7, seed=63); gallery(m, T, -7, 7, 10.4, -15.02, 2.4); church(m, 4, 16, 1.2, 0, 12); winch(m, -18, -23.5, 0); cypress(m, 14, 20, 12); cypress(m, -14, 19, 10)


KIT = {'mt_monimegalo': megalo, 'mt_monibroad': broad, 'mt_monispire': spire, 'mt_monikeep': keep}
