"""What is laid along the ridden line, as models of their own in pieces of about 90 m: the vaults of the two sunk streets with their mouths, the walls of the open cuts, little bridges, the town's pavement over it all, retaining walls, parapets, kerbs, the old dam. A piece keeps the compass: x east, z south, y the height over the sea less BASE; PIECES says where each stands. [guanajuato, 28 Dec 2026, after tools/monaco/ways.py]"""
import math
import numpy as np
from .forms import *
from . import land, light, rd
from .rd import K, CANDLE0, CANDLE1, DAM, END, GARDENS, LOOKOUT, MARKET, MID0, MID1, PASEO, RAVINE, RIDGE, ROOF, S, SUNK, THEATRE, UNDER0, UNDER1, at, height, off, over, way, within
PIECES, pieces = {}, {}
BASE = 2000.0
HALF, WIDE, QTOP, TW = 3.25, 3.5, .16, 6.4      # the carriageway's half width in the old streets (6.5 m: the owner, second round) and out of them, the pavement's height, half the width between the tunnel's walls


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h - BASE, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, glow=0, gloss=0, near=True, far=True):      # a face that looks the way it should, however its corners were named
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); n = n if np.abs(n).max() > 1e-6 else np.cross(np.subtract(c, a), np.subtract(d, a)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if (far if f else near): m.quad(*q, col, glow, gloss)
def cell(kind, p, size=90):
    k = (kind, int(p[0] // size), int(p[1] // size))
    if k not in pieces: pieces[k] = Piece(f'{kind}{k[1]}_{k[2]}'.replace('-', 'n'), (k[1] + .5) * size, (k[2] + .5) * size)
    return pieces[k]
UP = (0, 1, 0)
E3 = lambda v: (v[0], 0, -v[1])
side = lambda sd: (lambda m: E3(rd.right(m) * sd))
RND = np.random.default_rng(1741)


def band(kind, a, b, d0, d1, h0, h1, col, step=3.0, want=UP, **k):
    """a strip along the road from d0 to d1 m right of it, h0 and h1 over the road there (numbers, or functions of the metre giving a height over the sea)"""
    M = np.r_[np.arange(a, b - .01, step), b]; H = lambda h, m: h(m) if callable(h) else height(m) + h
    for m0, m1 in zip(M, M[1:]):
        c = cell(kind, at((m0 + m1) / 2)); w = want(m0) if callable(want) else want; col_ = col(m0) if callable(col) else col
        c.look(w, c.P(off(m0, d0), H(h0, m0)), c.P(off(m1, d0), H(h0, m1)), c.P(off(m1, d1), H(h1, m1)), c.P(off(m0, d1), H(h1, m0)), col_, **k)
stone = lambda col, k=.10: (lambda m: tint(col, 1 - k + 2 * k * RND.choice((0, .25, .5, .75, 1))))


# ---- the vaults: from the floor to the crown, half the profile (d from the middle, height), and what makes each stretch its own
def profile(kind, n=7):
    if kind == 'round': s = 2.5; return [(TW, 0), (TW, 1.25), (TW, s)] + [(TW * math.cos(t), s + 3.75 * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)[1:]]
    if kind == 'pointed': s = 2.2; P = [(TW * (1 - u) ** .86, s + 4.7 * math.sin(u * math.pi / 2) ** .92) for u in np.linspace(0, 1, n)]; return [(TW, 0), (TW, 1.1), (TW, s)] + P[1:]
    if kind == 'hall': w = TW + 1.6; s = 3.0; return [(w, 0), (w, 1.4), (w, s)] + [(w * math.cos(t), s + 3.9 * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)[1:]]
    if kind == 'rough': return [(TW + .3, 0), (TW - .1, 1.2), (TW + .25, 2.6), (TW - .55, 4.0), (TW - 1.7, 5.2), (TW - 3.3, 6.1), (TW - 5.0, 6.5), (0, 6.75)]
# from, to, vault, stone, the ribs' colour and how often they come, the lamps' glow on the stone
u_ = lambda k: UNDER0 + (MID0 - UNDER0) * k
c_ = lambda k: CANDLE0 + (CANDLE1 - CANDLE0) * k
VAULTS = [(UNDER0, u_(.34), 'round', '#9a8468', '#c4a184', 21, .10), (u_(.34), u_(.66), 'rough', '#86705a', None, 0, .09), (u_(.66), MID0, 'round', '#a07a60', '#d0b094', 12, .10), (MID1, UNDER1, 'pointed', '#a08a6c', '#c9a988', 15, .11),
          (CANDLE0, c_(.30), 'rough', '#6e5c4e', None, 0, .07), (c_(.30), c_(.62), 'hall', '#8a6a52', '#c4a184', 18, .13), (c_(.62), CANDLE1, 'pointed', '#7a6252', '#b08c6c', 24, .12)]
SLITS = [(u_(.12) + 40 * i, u_(.12) + 40 * i + 9) for i in range(0, 10, 2)] + [(MID1 + 70, MID1 + 80), (MID1 + 150, MID1 + 161)]      # where the crown is open to the sky, up between the houses' foundations
VMAX = max(v[1] for v in profile('pointed'))


FLAG = .16      # a face's gloss that marks it as paving in slabs (kit-stone.js)
WARM = np.array((1.06, .97, .84))      # what candlelight does to a stone's own colour
def warm(col, e): c = rgb(col) if isinstance(col, str) else np.asarray(col, float); t = np.clip(np.asarray(e) * 1.6, 0, 1)[..., None]; return c * (1 - t + t * WARM)
def lamps():
    """every light under the vaults: metre, right, height, strength, softness. life.py stands the things themselves in the same places"""
    L = [(m, sd * (TW - .46 + x), 3.05, 1.7 if m > CANDLE0 else 3.6, .34) for m, sd, x in LANTERNS] + [(m, sd * d, .34, .42 if m > CANDLE0 else .9, .22) for m, sd, d in NESTS]
    L += [(m + s_ * e, sd * d, h, k, .8) for m, s_, *_ in MOUTHS for sd in (-1, 1) for e, d, h, k in ((2.2, 6.2, .5, 1.1), (6, 4.4, 3.4, 9.0))]      # (what falls in from the lamplit street)
    for m, d, h, n in CANDLES: L.append((m, d, QTOP + h + .06, .10 * n, .16))
    return L
def spread(a, e, gap, x=0): return [(float(m), 1 if i % 2 else -1, x) for i, m in enumerate(np.arange(a, e, gap))]
LANTERNS = spread(UNDER0 + 4, MID0 - 2, 11) + spread(MID1 + 5, UNDER1 - 2, 11) + spread(CANDLE0 + 4, c_(.30) - 4, 30) + spread(c_(.30) + 6, c_(.62) - 3, 26, 1.57) + spread(c_(.62) + 6, CANDLE1 - 3, 33)      # (few in the tunnel of candles: the dark between makes the light)
NESTS = [(m, sd, TW - .55) for a, e in ((UNDER0 + 6, MID0 - 4), (MID1 + 6, UNDER1 - 4)) for m, sd, _ in spread(a, e, 12.5)] + [(m, sd, TW + (1.5 if c_(.30) < m < c_(.62) else 0) - .55) for m, sd, _ in spread(CANDLE0 + 3, CANDLE1 - 13, 8.5)]
CANDLES = []      # (metre, right, height, how many flames in one: candles() lays them)
BOUNCE = []
def glowing(m, d, h, n):
    """the light on places under a vault: straight, and from stone to stone"""
    e = light.direct(m, d, h, n); m = np.atleast_1d(m)
    for a, b, B in BOUNCE:
        k = (m >= a) & (m <= b)
        if k.any(): e[k] += B.at(m[k], np.atleast_1d(d)[k], np.atleast_1d(h)[k])
    return e + .010
def sheet(c, M, D, H, N, col, gloss, near=True, far=True, k=None):
    """a sheet of stone through places given as (metres along) x (places across), lit corner by corner. N: which way each place faces (along, right, up)"""
    n, w = M.shape; e = glowing(M.ravel(), D.ravel(), H.ravel(), N.reshape(-1, 3)); V = [c.P(off(m, d), height(m) + h) for m, d, h in zip(M.ravel(), D.ravel(), H.ravel())]; g = light.code(e); C = warm(col, e) * (1 if k is None else k.ravel()[:, None])
    mm = M.ravel(); r = np.array([rd.right(m) for m in mm]); u = np.array([way(m) for m in mm]); f = N.reshape(-1, 3); nn = np.c_[f[:, 0] * u[:, 0] + f[:, 1] * r[:, 0], f[:, 2], -(f[:, 0] * u[:, 1] + f[:, 1] * r[:, 1])]; I = []
    for i in range(n - 1):
        for j in range(w - 1): a, b, p, q = i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j; x = np.cross(np.subtract(V[b], V[a]), np.subtract(V[p], V[a])); I += [a, b, p, a, p, q] if float(x @ (nn[a] + nn[p])) >= 0 else [a, p, b, a, q, p]
    for fa, m_ in c.m.items():
        if (far if fa else near): i0 = len(m_.V); m_.add(V, nn, np.clip(C, 0, 255), I, 0, gloss); m_.K[i0:] = [(int(round(255 * q)), 0, round(255 * gloss), 0) for q in g]
def vaults():
    for a, b, kind, col, rib, gap, glow in VAULTS:
        P = profile(kind); step = 4.0; M = np.r_[np.arange(a, b - .5, step), b]; wild = kind == 'rough'; B = light.Bounce(a, b, P); BOUNCE.append((a, b, B))
        lo = [0, .32, .75, 1.3, 1.95]; J = np.array([[(0 if j in (0, len(P) - 1) else (RND.random() - .5) * (.55 if wild else .06), 0 if j in (0, len(P) - 1) else (RND.random() - .5) * (.4 if wild else .05)) for j in range(len(P))] for _ in (0, 1) for _i in M]).reshape(2, len(M), len(P), 2); PP = np.array(P, float)
        def place(sd, mi, j):      # metre index and place on the profile, both with fractions: straight lines between the stone's own corners, so fine and coarse sheets meet
            Q = PP + J[0 if sd < 0 else 1]; i = min(int(mi), len(M) - 2); f = mi - i; q = min(int(j), len(P) - 2); t = j - q; e = Q[i] * (1 - f) + Q[i + 1] * f; return e[q] * (1 - t) + e[q + 1] * t
        foot_ = [j for j in np.linspace(0, 2, 6)]; crown = [2 + v for v in range(len(P) - 2)]
        for sd in (-1, 1):
            for js, sub, coarse in ((foot_, 6, 3), (crown, 3, 1)):
                for i in range(len(M) - 1):
                    hole = any(x < (M[i] + M[i + 1]) / 2 < y for x, y in SLITS); c = cell('tu', at((M[i] + M[i + 1]) / 2))
                    for fine in (True, False):
                        n_ = max(1, round(sub * (M[i + 1] - M[i]) / step)) if fine else 1; js_ = js if fine else js[::coarse] if js is not crown else js
                        if js_[-1] != js[-1]: js_ = [*js_, js[-1]]
                        if hole: js_ = [j for j in js_ if j + 1 >= len(P) or P[min(len(P) - 1, int(j))][0] >= 2.3 or j <= 2]
                        T = np.linspace(0, 1, n_ + 1); G_ = np.array([[place(sd, i + t, j) for j in js_] for t in T]); mm = np.repeat((M[i] + T * (M[i + 1] - M[i]))[:, None], len(js_), 1); jj = np.array(js_)
                        if len(js_) < 2: continue
                        E_ = np.array([[place(sd, i + t, min(len(P) - 1, j + .3)) - place(sd, i + t, max(0, j - .3)) for j in js_] for t in T]); L_ = np.hypot(E_[..., 0], E_[..., 1]) + 1e-9; nd, nh = -np.abs(E_[..., 1]) / L_, np.where(E_[..., 1] == 0, -1, E_[..., 0] / L_ * np.sign(E_[..., 1] + 1e-9)); nd = np.where(jj >= len(P) - 1, 0, nd); nh = np.where(jj >= len(P) - 1, -1, nh)
                        sheet(c, mm, sd * G_[..., 0], G_[..., 1], np.stack([np.zeros_like(nd), sd * nd, nh], -1), col, RUB if wild or kind == 'hall' or js is foot_ else CUT, near=fine, far=not fine)
            w = 1.6 if kind == 'hall' else .3 if wild else 0
            for i in range(len(M) - 1):      # the pavement, to the wall, and its kerb
                c = cell('tu', at((M[i] + M[i + 1]) / 2))
                for fine in (True, False):
                    T = np.linspace(M[i], M[i + 1], (max(1, round(6 * (M[i + 1] - M[i]) / step)) if fine else 1) + 1); d = np.linspace(HALF, TW + w, (6 if w < 1 else 8) if fine else 2); m_, d_ = np.meshgrid(T, d, indexing='ij'); up = np.zeros((*m_.shape, 3)); up[..., 2] = 1
                    sheet(c, m_, sd * d_, np.full_like(m_, QTOP + .026), up, '#8d7760', FLAG, near=fine, far=not fine); h_ = np.repeat(np.array([[-.05, QTOP + .026]]), len(T), 0); k_ = np.zeros((*h_.shape, 3)); k_[..., 1] = -sd; sheet(c, np.repeat(T[:, None], 2, 1), np.full_like(h_, sd * HALF), h_, k_, '#b39c80', CUT, near=fine, far=not fine)
        if rib:
            for m in np.arange(a + gap / 2, b - 1.2, gap):
                if any(x - 1 < m < y + 1 for x, y in SLITS): continue
                ribs(m, P, rib, glow)
def collars():      # where one vault meets the next: a ring of cut stone that shuts the step between them, seen from both sides
    for (a, b, ka, *_), (c0, _b, kb, *_) in zip(VAULTS, VAULTS[1:]):
        if abs(b - c0) > .5: continue
        c = cell('tu', at(b)); u = E3(way(b))
        for kind, e in ((ka, -1), (kb, 1)):
            P = [(max(0, d - .12), h - (.12 if h > 3 else 0)) for d, h in profile(kind)]
            for sd in (-1, 1):
                for (d0, h0), (d1, h1) in zip(P, P[1:]):
                    o = lambda d, h: (d * 1.5, 2 + (h - 2) * 1.6 if h > 2 else h); q = lambda p, z: c.P(off(b + z, sd * p[0]), height(b) + p[1])
                    c.look(tuple(-e * np.array(u)), q((d0, h0), -e * .02), q((d1, h1), -e * .02), q(o(d1, h1), -e * .02), q(o(d0, h0), -e * .02), CANT, glow=.15, gloss=CUT)
def ribs(m, P, col, glow, w=.7, deep=.32):
    c = cell('tu', at(m)); P = [(P[0][0], 0), (P[0][0], .45), (P[0][0], 1.0), *P[2:]] if P[1][0] == P[0][0] else P; J = np.array(P); t = lambda d, h: deep * (1 if h < 2.6 else d / P[0][0]); q = np.array([(max(0, d - t(d, h)), h - (0 if h < 2.6 else deep * (1 - d / P[0][0]))) for d, h in P]); e = np.gradient(q, axis=0); L = np.hypot(*e.T) + 1e-9; k = tint(col, .95 + .1 * RND.random())
    for sd in (-1, 1):
        N = np.zeros((2, len(P), 3)); N[..., 1] = -sd * np.abs(e[:, 1]) / L; N[..., 2] = e[:, 0] / L; N[:, -1] = (0, 0, -1); mm = np.array([[m - w / 2] * len(P), [m + w / 2] * len(P)]); sheet(c, mm, sd * np.repeat(q[None, :, 0], 2, 0), np.repeat(q[None, :, 1], 2, 0), N, k, CUT)
        for s_ in (-1, 1): A = np.zeros((2, len(P), 3)); A[..., 0] = s_; sheet(c, np.full((2, len(P)), m + s_ * w / 2), sd * np.stack([q[:, 0], J[:, 0]]), np.stack([q[:, 1], J[:, 1]]), A, tint(k, .9), CUT, far=False)


def shafts():
    """over each opening in the crown: stone walls up to the street, a little bridge across, green hanging down"""
    for a, b in SLITS:
        for sd in (-1, 1): band('tu', a, b, sd * 2.6, sd * 2.6, 5.6, ROOF + .9, stone('#a08a70', .04), want=side(-sd), gloss=RUB); band('tu', a, b, sd * 2.6, sd * 2.95, ROOF + .9, ROOF + .9, CANT); band('tu', a, b, sd * 2.95, sd * 2.95, ROOF, ROOF + .9, '#b59c80', want=side(sd))
        for m, e in ((a, 1), (b, -1)): cross(m, -2.6, 2.6, 5.9, ROOF + .9, '#94806a', e); cross(m - e * .35, -2.95, 2.95, ROOF, ROOF + .9, '#b59c80', -e)
        for d in np.linspace(-2.2, 2.2, 7): vine(cell('tu', at(a)), off(a + .25, d), height(a) + ROOF + .6, 1.2 + 1.6 * RND.random())
def cross(m, d0, d1, h0, h1, col, sg, kind='tu', glow=0):      # a wall across the road, seen from sg (1: by those who come out of it)
    c = cell(kind, at(m)); w = E3(way(m) * sg); h = height(m); c.look(w, c.P(off(m, d0), h + h0), c.P(off(m, d1), h + h0), c.P(off(m, d1), h + h1), c.P(off(m, d0), h + h1), col, glow=glow)
def vine(c, p, h, long, col=None):
    n = max(8, int(long * 26))      # many small leaves and bracts, thick at the rim, thin at the trail's end
    for i in range(n): t = (i / n) ** 1.35; e = .25 * (1 - .74 * t); q = (p[0] + RND.normal() * e, p[1] + RND.normal() * e * .8); x, y, z = c.P(q, h + .10 - t * long + (RND.random() - .5) * .22); bloom = RND.random() < (.62 if col is None else .5) * (1 - .35 * t); c.m[False].ball(x, y, z, .082 + .07 * RND.random() * (1 - .5 * t), tint((col or [MAGENTA, '#c83a7a', '#8a1f5a'][i % 3]) if bloom else LEAF, .68 + .5 * RND.random()), 4)
    x, y, z = c.P(p, h - long); c.m[True].box(x, y, z, .4, long, .4, LEAF)


MOUTHS = [(UNDER0, -1, 'round', CANT), (MID0, 1, 'round', '#b98a6c'), (MID1, -1, 'pointed', CANT), (UNDER1, 1, 'pointed', '#c9a988'), (CANDLE0, -1, 'rough', '#a88c70'), (CANDLE1, 1, 'pointed', '#d2ad88')]
def mouths():
    """the stone face round each mouth: an arch of long stones over the vault, a wall to both sides, a coping, a lantern"""
    for m, sg, kind, col in MOUTHS:
        P = profile(kind, 9); P = P if kind != 'rough' else profile('round', 9); c = cell('tu', at(m)); h = height(m); W_, top = 15.0, ROOF + 1.0; e = m + sg * .25; w = E3(way(m) * sg); Q = lambda d, y, o=0.: c.P(off(e + sg * o, d), h + y)
        for sd in (-1, 1):
            c.look(w, Q(sd * TW, 0), Q(sd * W_, 0), Q(sd * W_, top), Q(sd * TW, top), tint(col, .9), glow=.02, gloss=CUT)
            for (d0, h0), (d1, h1) in zip(P, P[1:]):
                d0_, d1_ = min(d0, TW), min(d1, TW); c.look(w, Q(sd * d0_, h0), Q(sd * d1_, h1), Q(sd * d1_, top), Q(sd * d0_, top), tint(col, .92), gloss=CUT)
                n = np.array((d0 + d1, h0 + h1 - 4.8)); n = n / (np.hypot(*n) + 1e-6); k = lambda d, y, t: (min(d, TW) + t * (max(n[0], 0) if y > 2.6 else 1), y + t * (max(n[1], 0) if y > 2.6 else 0))      # the ring of the arch, stones light and dark in turn
                for r in range(2): f = r / 2; s0, s1 = (d0 + (d1 - d0) * f, h0 + (h1 - h0) * f), (d0 + (d1 - d0) * (f + .5), h0 + (h1 - h0) * (f + .5)); a0, a1, b1, b0 = k(*s0, 0), k(*s1, 0), k(*s1, .85), k(*s0, .85); c.look(w, *(Q(sd * p, y, .10) for p, y in (a0, a1, b1, b0)), tint(PALE, (1.0, .86)[r]), glow=.05); c.look(np.subtract(Q(0, 2.4), Q(sd * a0[0], a0[1])), Q(sd * a0[0], a0[1], .10), Q(sd * a1[0], a1[1], .10), Q(sd * a1[0], a1[1], -.6), Q(sd * a0[0], a0[1], -.6), tint(PALE, .62), glow=.17, gloss=CUT)
        c.look(w, Q(-W_, top - .1, .14), Q(W_, top - .1, .14), Q(W_, top + .22, .14), Q(-W_, top + .22, .14), PALE); c.look(UP, Q(-W_, top + .22, .14), Q(W_, top + .22, .14), Q(W_, top + .22, -.5), Q(-W_, top + .22, -.5), PALE); c.look(tuple(-np.array(w)), Q(-W_, ROOF - .1, -.45), Q(W_, ROOF - .1, -.45), Q(W_, top + .22, -.45), Q(-W_, top + .22, -.45), tint(col, .95))


def deck():
    """the street over the sunk ones: paving from wall to wall, so that from the lookout it is a street like others"""
    for a, b in ((UNDER0, MID0), (MID1, UNDER1), (CANDLE0, CANDLE1)):
        for m0 in np.arange(a, b - .1, 3.0):
            m1 = min(b, m0 + 3); hole = any(x < (m0 + m1) / 2 < y for x, y in SLITS); c = stone('#a39684', .06)
            for d0, d1 in ((-15, -2.95), (-2.95, 2.95), (2.95, 15)):
                if hole and d0 == -2.95: continue
                band('dk', m0, m1, d0, d1, ROOF, ROOF, c, step=3.0)
def cuts():
    """the open cut between the first two vaults and the ways down: high walls, houses standing on them, bridges from side to side"""
    top = lambda m: height(m) + over(m)
    for a, b in ((SUNK[0][0], UNDER0), (MID0, MID1), (UNDER1, SUNK[0][1]), (SUNK[1][0], CANDLE0), (CANDLE1, SUNK[1][1])):
        for sd in (-1, 1):
            f = side(-sd); lv = [0, .5, 1]
            for i in range(2): band('wl', a, b, sd * (TW + .1), sd * (TW + .1), lambda m, i=i: height(m) + max(.12, over(m)) * lv[i], lambda m, i=i: height(m) + max(.12, over(m)) * lv[i + 1], stone('#a08468', .04), want=f, step=4, gloss=RUB)
            band('wl', a, b, sd * TW, sd * TW, lambda m: top(m) - .30, lambda m: top(m) + .95, stone('#c2a688', .03), want=f, step=2.5, gloss=CUT); band('wl', a, b, sd * (TW - .06), sd * (TW + .5), lambda m: top(m) + .95, lambda m: top(m) + .95, PALE, step=2.5); band('wl', a, b, sd * (TW + .42), sd * (TW + .42), lambda m: top(m) - .3, lambda m: top(m) + .95, '#b59c80', want=side(sd), step=2.5); band('wl', a, b, sd * (TW + .42), sd * 15, lambda m: top(m) - .04, lambda m: top(m) - .04, stone('#a39684', .05), step=2.5)
    for m in (SUNK[0][0], SUNK[0][1], SUNK[1][0], SUNK[1][1]):      # a pier where each wall begins
        for sd in (-1, 1): c = cell('wl', at(m)); x, y, z = c.P(off(m, sd * (TW + .22)), height(m) - .3); r = rd.right(m); [(q.box(x, y, z, .86, 1.75, .9, '#c2a688', yaw=math.atan2(r[1], r[0]), gloss=CUT), q.box(x, y + 1.75, z, 1.04, .14, 1.08, PALE, yaw=math.atan2(r[1], r[0])), q.lathe(x, y + 1.89, z, [(.34, 0), (.40, .16), (.30, .42), (0, .52)], 8, '#b8845c')) for q in c.m.values()]
    for m, w, col in ((MID0 + 14, 2.6, '#c4a184'), (MID0 + 33, 4.2, '#b87a5a'), (MID0 + 50, 2.2, '#c9b08e'), (UNDER1 + 14, 3.0, '#c4a184')): bridge(m, w, col)
def bridge(m, w, col, h=None):
    h = over(m) if h is None else h
    if h < 6: return
    c = cell('wl', at(m)); y0 = height(m); Q = lambda d, y, e: c.P(off(m + e, d), y0 + y); u = way(m); A = np.linspace(-TW - .2, TW + .2, 11); arch_ = lambda d: h - .55 - 1.9 * (d / TW) ** 2
    for d0, d1 in zip(A, A[1:]):
        for sg in (-1, 1): c.look(E3(u * sg), Q(d0, arch_(d0), sg * w / 2), Q(d1, arch_(d1), sg * w / 2), Q(d1, h + .95, sg * w / 2), Q(d0, h + .95, sg * w / 2), tint(col, .96 + .06 * RND.random()), gloss=CUT); c.look(E3(-u * sg), Q(d0, h, sg * (w / 2 - .25)), Q(d1, h, sg * (w / 2 - .25)), Q(d1, h + .95, sg * (w / 2 - .25)), Q(d0, h + .95, sg * (w / 2 - .25)), tint(col, .9)); c.look(UP, Q(d0, h + .95, sg * w / 2), Q(d1, h + .95, sg * w / 2), Q(d1, h + .95, sg * (w / 2 - .25)), Q(d0, h + .95, sg * (w / 2 - .25)), PALE)
        c.look((0, -1, 0), Q(d0, arch_(d0), -w / 2), Q(d1, arch_(d1), -w / 2), Q(d1, arch_(d1), w / 2), Q(d0, arch_(d0), w / 2), tint(col, .62)); c.look(UP, Q(d0, h, -w / 2), Q(d1, h, -w / 2), Q(d1, h, w / 2), Q(d0, h, w / 2), '#a39684')
    for d in np.linspace(-TW + .8, TW - .8, 5): vine(c, off(m - w / 2 - .12, d), y0 + h + .9, .5 + .9 * RND.random(), [MARI, MAGENTA][int(d > 0)])


def edge(m, sd):      # what stands at the back of the open road's pavement here: a "wall" where the ground rises, a "parapet" where it falls away, or nothing
    a = 5 * math.floor(m / 5); g = [land.ground(*off(q, sd * 13)) - height(q) for q in (a, a + 5)]; return 'wall' if min(g) > 1.6 else 'parapet' if min(-g[0], -g[1]) > 1.3 and not K(200) < a < K(700) else None
def retaining():
    """beside the open road: a wall where the ground rises or falls away, a parapet where it falls. Measured on the land itself"""
    for sd in (-1, 1):
        G = {}
        for m in np.arange(0, END, 5): p = off(m, sd * 13); G[m] = land.ground(*p) - height(m)
        for m in np.arange(0, END - 5, 5):
            if over(m) > .2 or over(m + 5) > .2 or m < K(60): continue
            r = min(G[m], G.get(m + 5, G[m])); f = min(-G[m], -G.get(m + 5, G[m])); d = sd * WALK(m, sd)
            if r > 1.6: t0, t1 = (min(5.2, G[k] * .62) for k in (m, m + 5)); T = lambda t: (lambda q: height(q) + t[0] + (t[1] - t[0]) * (q - m) / 5); wall(m, m + 5, d, sd, T((t0, t1)), -1)
            elif f > 1.3 and not K(200) < m < K(700): parapet(m, m + 5, d, sd, min(14, max(-G[m], -G.get(m + 5, 0)) + 3))
def WALK(m, sd): return 7.15 if within(m, TOWN) else 5.6
TOWN = [(0, SUNK[0][0]), (SUNK[0][1], K(2330)), (K(7000), SUNK[1][0]), (SUNK[1][1], END)]
def wall(a, b, d, sd, top, face, col='#a88c6e'):
    f = side(-sd); lo = lambda m: height(m) - .1
    for i in range(3): band('wl', a, b, d, d, lambda m, i=i: lo(m) + (top(m) - lo(m)) * i / 3, lambda m, i=i: lo(m) + (top(m) - lo(m)) * (i + 1) / 3, stone(col, .05), want=f, step=4, gloss=RUB)
    band('wl', a, b, d - sd * .08, d + sd * .5, top, top, PALE, step=2.5); band('wl', a, b, d - sd * .08, d - sd * .08, lambda m: top(m) - .16, top, tint(PALE, .92), want=f, step=2.5); band('wl', a, b, d + sd * .5, d + sd * 4.5, top, lambda m: top(m) + .5, '#8c7a56', step=5)
def parapet(a, b, d, sd, deep, col='#b89c7c'):
    f = side(-sd); band('wl', a, b, d, d, -.1, .78, stone(col, .03), want=f, step=2.5, gloss=CUT); band('wl', a, b, d - sd * .07, d + sd * .47, .78, .78, PALE, step=2.5); band('wl', a, b, d - sd * .07, d - sd * .07, .64, .78, tint(PALE, .92), want=f, step=2.5, far=False)
    for i in range(3): band('wl', a, b, d + sd * .42, d + sd * .42, -deep + (deep + .78) * i / 3, -deep + (deep + .78) * (i + 1) / 3, stone('#9a8468', .05), want=side(sd), step=5, gloss=RUB)


def dam():
    """the old dam: a stepped stone wall with buttresses, a walk with a balustrade on it, a little pavilion; water behind"""
    (x0, y0), (x1, y1) = land.DAMWALL; A, B = np.array((x0, y0), float), np.array((x1, y1), float); u = N8(B - A); n_ = np.array((u[1], -u[0])); n_ = n_ if n_[0] < 0 else -n_; L_ = math.dist(A, B); c = cell('dm', (A + B) / 2, 400); t = land.WATER + 1.5; P = lambda s, o, h: c.P(A + u * s + n_ * o, h); f = E3(n_)
    for s in np.arange(-10, L_ + 10, 3.0):
        for i, (o0, o1, h0, h1) in enumerate(((5.4, 4.2, t - 15, t - 10), (4.2, 3.0, t - 10, t - 5.4), (3.0, 2.0, t - 5.4, t - 1.4), (2.3, 2.3, t - 1.4, t))): c.look(f, P(s, o0, h0), P(s + 3, o0, h0), P(s + 3, o1, h1), P(s, o1, h1), tint('#a98a6a', (.8, .9, 1.0, 1.12)[i] * (.92 + .16 * RND.random())))
        c.look(UP, P(s, 2.3, t), P(s + 3, 2.3, t), P(s + 3, -2.0, t), P(s, -2.0, t), '#cdb898'); c.look(tuple(-np.array(f)), P(s, -2.0, t - 5), P(s + 3, -2.0, t - 5), P(s + 3, -2.0, t), P(s, -2.0, t), '#b89c7c')
        for o in (2.1, -1.8):
            c.look(f, P(s, o + .1, t), P(s + 3, o + .1, t), P(s + 3, o + .1, t + .95), P(s, o + .1, t + .95), tint(PALE, .9)); c.look(tuple(-np.array(f)), P(s, o - .1, t), P(s + 3, o - .1, t), P(s + 3, o - .1, t + .95), P(s, o - .1, t + .95), tint(PALE, .86)); c.look(UP, P(s, o + .16, t + .95), P(s + 3, o + .16, t + .95), P(s + 3, o - .16, t + .95), P(s, o - .16, t + .95), PALE)
    yaw = math.atan2(u[1], u[0])
    for s in np.arange(4, L_, 10):
        for M_ in c.m.values(): x, y, z = P(s, 3.2, t - 14); M_.box(x, y, z, 1.5, 13.4, 2.4, '#b89876', yaw=yaw); x, y, z = P(s, 2.1, t + .9); M_.box(x, y, z, .5, .35, .5, PALE, yaw=yaw); M_.ball(x, y + .55, z, .26, PALE, 7)
    # the water: one dark sheet to the brim
    from shapely.geometry import box as bx
    G = land.LAKE.buffer(4)
    for i in np.arange(840, 1090, 20.):
        for j in np.arange(-1570, -1410, 20.):
            g = G.intersection(bx(i, j, i + 20, j + 20))
            if g.is_empty or g.area < 1: continue
            q = c.P((i, j), land.WATER); 
            for M_ in c.m.values(): M_.quad(c.P((i, j + 20), land.WATER), c.P((i, j), land.WATER), c.P((i + 20, j), land.WATER), c.P((i + 20, j + 20), land.WATER), '#24505a', 0, .9) if False else None


KERB = HALF - .05
def joins():      # where the open street's own kerb runs out under the walls' pavement, a hand's breadth into the road: ours swells over it and falls back
    for a, b in ((SUNK[0][0] - 3, SUNK[0][0] + 15), (SUNK[0][1] - 15, SUNK[0][1] + 3), (SUNK[1][0] - 1, SUNK[1][0] + 17), (CANDLE1 - .5, 8445)):
        M = np.linspace(a, b, 13); I = KERB - .10 * np.minimum(1, 2.2 * np.sin(np.pi * np.linspace(0, 1, 13)))
        for sd in (-1, 1):
            for m0, m1, i0, i1 in zip(M, M[1:], I, I[1:]): c = cell('wl', at(m0)); q = lambda m, d, h: c.P(off(m, sd * d), height(m) + h); H = QTOP + .034; c.look(UP, q(m0, i0, H), q(m1, i1, H), q(m1, 4.9, H), q(m0, 4.9, H), '#a19482', gloss=FLAG); c.look(side(-sd)(m0) if callable(side(-sd)) else side(-sd), q(m0, i0, -.06), q(m1, i1, -.06), q(m1, i1, H), q(m0, i0, H), '#c2b49e')
def climbers():      # bougainvillea over the rims of the open cuts, marigolds before the second tunnel
    for a, b, col in ((SUNK[0][0] + 16, UNDER0 - 2, None), (MID0 + 3, MID1 - 3, None), (UNDER1 + 3, SUNK[0][1] - 14, None), (SUNK[1][0] + 16, CANDLE0 - 2, MARI)):
        for sd in (-1, 1):
            m = a + RND.random() * 4
            while m < b:
                top = height(m) + over(m)
                if over(m) > 2.2:
                    for j in range(4): vine(cell('cd', at(m)), off(m + j * .62, sd * (TW - .16)), top + .95, min(over(m) - .8, 1.0 + (2.8 if col is None else 1.6) * RND.random() * (1 - abs(j - 1.5) * .22)), col)
                m += 5.5 + 5 * RND.random()


def kerbs():
    for sd in (-1, 1): band('wl', CANDLE1, 8442, sd * KERB, sd * 7.1, QTOP + .02, QTOP + .02, stone('#a19482', .05), gloss=FLAG, step=2.5); band('wl', CANDLE1, 8442, sd * KERB, sd * KERB, -.05, QTOP + .02, '#c2b49e', want=side(-sd), step=2.5)      # (from there the avenue's own kerb runs over the line and round again: road.py)
    for a, b in ((SUNK[0][0], UNDER0), (MID0, MID1), (UNDER1, SUNK[0][1]), (SUNK[1][0], CANDLE0)):
        for sd in (-1, 1): band('wl', a, b, sd * KERB, sd * (TW + .1), QTOP + .02, QTOP + .02, stone('#a19482', .05), gloss=FLAG); band('wl', a, b, sd * KERB, sd * KERB, -.05, QTOP + .02, '#c2b49e', want=side(-sd))


def lay():
    """the candles of the second tunnel, in drifts along the walls: a tall one in the middle, small ones round it, dark between; drifts nearer and nearer to each other towards the square"""
    for a, b, gap, n in ((CANDLE0 + 6, c_(.30), 6.4, 6), (c_(.30), c_(.62), 5.0, 8), (c_(.62), CANDLE1 - 1, 3.3, 8)):
        for sd in (-1, 1):
            m = a + (gap / 2 if sd > 0 else 0)
            while m < b:
                wide = 1.6 if c_(.30) < m < c_(.62) else 0; long = .55 + .5 * RND.random()
                for i in range(n): t = RND.normal() * long; x = min(b, max(a, m + t)); CANDLES.append((float(x), float(sd * (TW + wide - .22 - .62 * RND.random())), float((.12 + .16 * RND.random()) + (.34 * RND.random() * math.exp(-(t / .5) ** 2))), 1))
                m += gap * (.8 + .4 * RND.random())
def forecourts():
    """slabs from the pavement to the house doors where the map has only a field: the lookout's houses, the villas, the foot of the garden's beds"""
    for a, b, sds, d1 in ((LOOKOUT - 340, LOOKOUT + 92, (1,), 13.4), (K(5832), K(6998), (-1, 1), 10.9), (K(5262), K(5832), (-1, 1), 6.75)):
        for sd in sds:
            d0 = 5.18 if sds == (1,) else WIDE + .27; band('wl', a, b, sd * d0, sd * d1, QTOP + .05, QTOP + .05, stone('#ab9a82', .04), gloss=FLAG); band('wl', a, b, sd * (d0 - .24), sd * d0, QTOP - .06, QTOP + .05, stone('#ab9a82', .04), gloss=FLAG); [cross(m, sd * d0, sd * d1, -.9, QTOP + .05, '#9a8468', s_) for m, s_ in ((a, -1), (b, 1))]
            d1 > 7 and band('wl', a, b, sd * d1, sd * d1, -1.2, QTOP + .015, '#9a8468', want=side(sd), gloss=RUB)
def gutters():
    """out of town: a strip of old setts along both kerbs, so the road is a country road between stones and not a sheet of asphalt"""
    for sd in (-1, 1):
        for i in range(3): d = WIDE - .02 - .24 * i; band('gu', LOOKOUT - 326, K(6990), sd * d, sd * (d - .23), .03, .03, stone(['#b3a48c', '#a4957e', '#b0a088'][i], .11), step=1.1, gloss=CUT, far=False)
        band('gu', LOOKOUT - 326, K(6990), sd * (WIDE - .02), sd * (WIDE - .73), .04, .04, '#a89a84', step=3, gloss=CUT, near=False)
def fieldwalls():
    """along the ridge: a low wall of field stones on both sides, open where a path goes in, or the road lay bare between the flowers"""
    for a in np.arange(K(3310), K(5240), 46.0):
        for sd in (-1, 1):
            q = a + (23 if sd > 0 else 0); b = min(q + 40.5, K(5250))
            if any(edge(m, sd) for m in np.arange(q, b + 1, 5)): b = next((m for m in np.arange(q, b + 1, 5) if edge(m, sd)), b)
            if b - q < 6: continue
            T = lambda m: height(m) + .74 + .05 * math.sin(m * .9 + sd)
            band('wl', q, b, sd * 5.72, sd * 5.72, lambda m: height(m) - .3, T, stone('#a08a6e', .10), want=side(-sd), step=2.6, gloss=RUB); band('wl', q, b, sd * 6.2, sd * 6.2, lambda m: height(m) - 1.4, T, stone('#94806a', .10), want=side(sd), step=2.6, gloss=RUB); band('wl', q, b, sd * 5.66, sd * 6.26, T, T, stone('#c0ab8c', .12), step=2.6, gloss=RUB)
            for e, g in ((q, -1), (b, 1)): c = cell('wl', at(e)); c.look(E3(way(e) * g), c.P(off(e, sd * 5.72), height(e) - .3), c.P(off(e, sd * 6.2), height(e) - .3), c.P(off(e, sd * 6.2), T(e)), c.P(off(e, sd * 5.72), T(e)), '#a08a6e', gloss=RUB)
def candles():
    """the second tunnel: candles along both walls, thicker and thicker towards the square, petals strewn along the kerbs, garlands from rib to rib"""
    for a, b, gap, n in ((CANDLE0 + 6, c_(.30), 5.0, 3), (c_(.30), c_(.62), 3.4, 4), (c_(.62), CANDLE1 - 1, 1.7, 5)):
        for m in np.arange(a, b, gap):
            for sd in (-1, 1):
                c = cell('cd', at(m))
                for j in range(6 if gap > 3 else 7): p = off(m + RND.random() * gap, sd * (HALF + .25 + 1.5 * RND.random())); x, y, z = c.P(p, height(m) + QTOP + .012); r = .03 + .045 * RND.random(); a_ = RND.random() * 6; c.m[False].quad(*[(x + r * math.cos(a_ + q), y, z - r * math.sin(a_ + q) * .7) for q in (0, 1.57, 3.14, 4.71)], [MARI, MARI2][j % 2], .10)
    for i, (m, d, h, _) in enumerate(CANDLES): c = cell('cd', at(m)); x, y, z = c.P(off(m, d), height(m) + QTOP); candle(c.m[False], x, y, z, h, .034 + .022 * RND.random(), i % 3 > 0, 1.0); i % 3 == 0 and c.m[True].box(x, y, z, .13, h + .14, .13, '#ffc060', glow=1)
    for m in np.arange(c_(.62) + 6, CANDLE1 - 4, 8.0):      # garlands of marigold, wall to wall under the crown
        c = cell('cd', at(m)); n = 26
        for i in range(n + 1): t = i / n * 2 - 1; d = t * 5.4; h = 4.05 - 1.1 * (1 - abs(t) ** 2.2) + 1.0 * (1 - t * t) * 1.2; x, y, z = c.P(off(m, d), height(m) + h); c.m[False].ball(x, y, z, .15, [MARI, MARI2, '#e8761a'][i % 3], 5, .16); i % 4 == 0 and c.m[True].box(x, y - .1, z, 1.6, .24, .24, MARI, yaw=math.atan2(rd.right(m)[1], rd.right(m)[0]), glow=.16)


def build():
    lay(); light.sources(lamps()); vaults(); collars(); shafts(); mouths(); deck(); cuts(); retaining(); dam(); kerbs(); joins(); climbers(); candles(); forecourts(); fieldwalls(); gutters(); A = {}
    for k, p in pieces.items(): A[f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n')] = (p.m[False], p.m[True])
    print('  pieces', len(A), 'triangles near', sum(len(a.I) // 3 for a, _ in A.values()), 'far', sum(len(b.I) // 3 for _, b in A.values())); return A
