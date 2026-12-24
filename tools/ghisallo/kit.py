#!/usr/bin/env python3
"""The Ghisallo's own models, in numpy (24 Dec 2026): the cyclists' chapel, dry-stone and garden walls in short lengths that go with the road and the ground, gates, hedges, wall ends, a varnished launch on its trestles, the chestnut roaster, old race bikes in a rack.
Three levels each, in the placed models' format; y up, the front −z.   python3 tools/ghisallo/kit.py      → models/ghisallo/lario.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
b64 = lambda a: base64.b64encode(a.tobytes()).decode(); SCALE = 200
mix = lambda a, b, k: rgb(a) * (1 - k) + rgb(b) * k
hexed = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
STONE = ['#a39a88', '#8f8777', '#b0a793', '#978d78', '#857e70', '#aba18a']; MOSS = '#6d7444'; TILE = ['#a8603f', '#9a5236', '#b56d48', '#8f4c34']; LEAF = ['#4f6130', '#5f7038', '#43542a', '#6f7a3c']; IRON = '#2a2d2b'


def stones(m, x0, x1, y0, y1, z, seed, h=.24, w=.44, depth=.05, back=False, tone=STONE, moss=0., both=None):
    """A face of laid stones from x0 to x1, y0 to y1 at z (outward: −z, or +z with back), each standing a little proud of the joints."""
    R = np.random.default_rng(seed); s = 1 if back else -1; n = max(1, round((y1 - y0) / h)); hh = (y1 - y0) / n
    m.quad(*[(a, b, z) for a, b in (((x1, y0), (x0, y0), (x0, y1), (x1, y1)) if not back else ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))], '#5f594d')
    for r in range(n):
        x = x0
        while x < x1 - .02:
            e = min(x1, x + w * R.uniform(.6, 1.5)); e = x1 if x1 - e < w * .35 else e; d = depth * R.uniform(.3, 1); c = rgb(tone[R.integers(len(tone))]) * R.uniform(.86, 1.08); c = c + (rgb(MOSS) - c) * (moss * R.random()); a, b = y0 + r * hh + .012, y0 + (r + 1) * hh - .012; p, q = x + .012, e - .012; Z = z + s * d; i = .03
            f = [(p + i, a + i, Z), (q - i, a + i, Z), (q - i, b - i, Z), (p + i, b - i, Z)]; o = [(p, a, z), (q, a, z), (q, b, z), (p, b, z)]; f, o = (f, o) if back else (f[::-1], o[::-1])
            m.quad(*f, c)
            for k in range(4): m.quad(o[k], o[(k + 1) % 4], f[(k + 1) % 4], f[k], c * (.8 if k in (0, 2) else .92))
            x = e



def rubble(m, x0, x1, y0, y1, z, seed, far, back):
    """Dry stone as a farmer lays it: courses of unequal height that wander, stones of every length with skewed corners."""
    R = np.random.default_rng(seed); s = 1 if back else -1; k = 1 if not far else 1.9; ys = [y0]
    while ys[-1] < y1 - .06: ys.append(min(y1, ys[-1] + R.uniform(.12, .27) * k))
    q = ((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)); m.quad(*(q if not back else (q[1], q[0], q[3], q[2])), '#4a463c'); n = 9; wob = [[0] * (n + 1)] + [[R.uniform(-.03, .03) * (0 < i < n) for i in range(n + 1)] for _ in ys[1:-1]] + [[0] * (n + 1)]; Y = lambda r, x: ys[r] + float(np.interp((x - x0) / (x1 - x0) * n, range(n + 1), wob[r]))
    for r in range(len(ys) - 1):
        x = x0
        while x < x1 - .02:
            e = min(x1, x + R.uniform(.16, .52) * k); e = x1 if x1 - e < .12 else e; j = lambda: R.uniform(.004, .028); a = [(x + j(), Y(r, x) + j()), (e - j(), Y(r, e) + j()), (e - j(), Y(r + 1, e) - j()), (x + j(), Y(r + 1, x) - j())]; d = R.uniform(.02, .07); c = rgb(STONE[R.integers(6)]) * R.uniform(.72, 1.08); c = c + (rgb(MOSS) - c) * (.35 * R.random() ** 3); mx, my = np.mean(a, 0)
            f = [(mx + (u - mx) * .86, my + (v - my) * .80, z + s * d) for u, v in a]; o = [(u, v, z) for u, v in a]; f, o = (f, o) if back else (f[::-1], o[::-1]); m.quad(*f, c)
            for i in range(4): m.quad(o[i], o[(i + 1) % 4], f[(i + 1) % 4], f[i], c * (.74 if i in (0, 2) else .88))
            x = e


def hump(m, x0, x1, y, rz, ry, nx, seed, cols, low=0.):      # a clipped or shaggy green top along x: a half round, lumpy
    R = np.random.default_rng(seed); k = 7; J = R.uniform(.82, 1.16, (nx + 1, k)); J[0], J[-1] = 1, 1; P = [[(x0 + (x1 - x0) * i / nx, y + max(low, math.sin(math.pi * j / (k - 1)) * ry * J[i, j]), -math.cos(math.pi * j / (k - 1)) * rz * J[i, j]) for j in range(k)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(k - 1): c = rgb(cols[R.integers(len(cols))]) * R.uniform(.8, 1.15) * (.72 + .4 * math.sin(math.pi * (j + .5) / (k - 1))); m.quad(P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j], c, both=False)


def muretto(far):      # 3 m of dry-stone wall, .95 high
    m = M(5); L, H, W = 1.67, .95, .26
    if far == 2: m.box(0, -2.2, 0, 2 * L, H + 2.2, .5, '#857d6c'); return m
    if far == 1:      # from 90 m on: patches of stone in two courses and a broken top
        R = np.random.default_rng(3); m.box(0, -2.2, 0, 2 * L, 2.0, 2 * W, '#7d7566')
        for s in (-1, 1):
            for r in range(2):
                for i in range(5): a, b, y0, y1 = -L + L * .4 * i, -L + L * .4 * (i + 1), -.2 + r * .5, .3 + r * .5; q = ((b, y0, s * W), (a, y0, s * W), (a, y1, s * W), (b, y1, s * W)); q = q if s < 0 else (q[1], q[0], q[3], q[2]); m.quad(*q, rgb(STONE[R.integers(6)]) * R.uniform(.62, .84))
        for i in range(4): m.box(-L + L * .5 * (i + .5), .8, 0, L * .5 - .03, .15 + R.uniform(-.04, .05), .6, rgb(STONE[R.integers(6)]) * R.uniform(.84, 1.04))
        return m
    for back in (False, True): m.box(0, -2.2, 0, 2 * L, 2.0, 2 * W, '#7d7566'); rubble(m, -L, L, -.3, H - .13, W if back else -W, 3 + back, far, back)
    R = np.random.default_rng(8); k = 1 if not far else 1.8      # the top: two rows of flat stones, none like the next
    for z0, z1 in ((-.31, R.uniform(-.03, .03)), (.0, .31)):
        x = -L
        while x < L - .01: e = min(L, x + R.uniform(.22, .60) * k); e = L if L - e < .16 else e; m.box((x + e) / 2, H - .16, (z0 + z1) / 2 + R.uniform(-.015, .015), e - x - .02, .15 + R.uniform(-.05, .06), z1 - z0 - .015, rgb(STONE[R.integers(6)]) * R.uniform(.52, .86) + rgb(MOSS) * .1 * R.random(), R.uniform(-.03, .03)); x = e
    m.box(0, H - .2, 0, 2 * L, .06, .5, '#4a463c')
    return m


def giardino(far, green=True):      # 3 m of a villa's garden wall: a stone foot, old ochre plaster, tiles on top, the garden looking over it
    m = M(6); L, H, W = 1.72, 1.85, .2; P = ['#d6b37a', '#d4b077', '#d7b57d']
    for s in (-1, 1):
        for i in range(3 if far < 2 else 1):
            n = 3 if far < 2 else 1; a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n; q = ((b, .5, s * W), (a, .5, s * W), (a, H, s * W), (b, H, s * W)); q = q if s < 0 else (q[1], q[0], q[3], q[2]); m.quad(*q, rgb(P[i]) * (1 if s < 0 else .9))
    if far < 2: [stones(m, -L, L, -.35, .52, s * (W + .02), 21 + s, h=.35 if not far else .7, w=.6 if not far else 1.2, back=s > 0, moss=.3) for s in (-1, 1)]
    else: m.box(0, -.9, 0, 2 * L, 1.42, 2 * W + .06, '#978e7c')
    m.box(0, -2.2, 0, 2 * L, 2.0, 2 * W, '#7d7566'); n = (11, 5, 1)[far]
    for i in range(n):
        a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n; c = rgb(TILE[i % 4])
        for s in (-1, 1): q = ((b, H - .05, s * .34), (a, H - .05, s * .34), (a, H + .17, 0), (b, H + .17, 0)); q = q if s < 0 else (q[1], q[0], q[3], q[2]); m.quad(*q, c * (1.05 if i % 2 else .92)); m.quad(*[(x, y - .05, z) for x, y, z in q][::-1], c * .5)
    if green: m2 = M(7); hump(m2, -L, L, H - .1, .55, .75, (9, 5, 2)[far], 31, LEAF); [m.add([(v[0], v[1], v[2] + .62) for v in m2.V], m2.N, np.array(m2.C), m2.I)]
    return m


def siepe(far):      # 3 m of clipped hedge
    m = M(9); L = 1.64; n = (9, 5, 1)[far]; R = np.random.default_rng(4); H = 1.35; W = .42; ys = [-1.4, .35, .85, 1.2, H] if far < 2 else [-1.4, H]; J = R.uniform(-.05, .05, (n + 1, len(ys))); J[0], J[-1] = 0, 0
    for s in (-1, 1):
        for i in range(n):
            for j in range(len(ys) - 1):
                x = lambda k: -L + 2 * L * k / n; z = lambda k, l: s * (W + J[k, l] - (.10 if l == len(ys) - 1 else 0)); q = [(x(i + 1), ys[j], z(i + 1, j)), (x(i), ys[j], z(i, j)), (x(i), ys[j + 1], z(i, j + 1)), (x(i + 1), ys[j + 1], z(i + 1, j + 1))]; q = q if s < 0 else [q[1], q[0], q[3], q[2]]; m.quad(*q, rgb('#4d5f2e') * R.uniform(.92, 1.06) * (.66 + .4 * j / max(1, len(ys) - 1)))
    for i in range(n): a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n; m.quad((b, H, -W + .1), (a, H, -W + .1), (a, H, W - .1), (b, H, W - .1), rgb('#5d6f36') * 1.1)
    return m


def cancello(far):      # a villa's gate: two rendered piers with stone balls, the iron leaves shut
    m = M(10)
    for x in (-1.24, 1.24): m.box(x, -.2, 0, .62, 2.4, .62, '#d6b47e'); m.box(x, -2.2, 0, .70, 2.65, .70, '#9c9382'); m.box(x, 2.2, 0, .82, .16, .82, '#b5ab97'); m.ball(x, 2.62, 0, .27, '#b0a690', (12, 8, 5)[far])
    n = (13, 7, 0)[far]
    for i in range(n): x = -.86 + 1.72 * i / (n - 1); h = 1.75 + .35 * math.cos(x * 1.1); m.box(x, .1, 0, .035, h, .035, IRON); m.lathe(x, .1 + h, 0, [(.03, 0), (.001, .13)], 4, IRON)
    for y in (.2, 1.0, 1.72): m.box(0, y, 0, 1.86, .05, .045, IRON) if far < 2 else None
    if far == 2: m.quad((.9, .1, 0), (-.9, .1, 0), (-.9, 1.9, 0), (.9, 1.9, 0), '#4c5046', both=True)
    return m


def pilastro(far):      # where a wall begins or ends: a stone pier, its cap in two weathered slopes
    m = M(11); big = 1.9 if far else 1
    if far == 2: m.box(0, -2.2, 0, .78, 3.28, .84, '#a39a88'); return m
    for yaw in range(4):
        q = M(1); stones(q, -.36, .36, -.9, .92, -.36, 40 + yaw, h=.3 * big, w=.42 * big, depth=.04, moss=.25); c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][yaw]; T = lambda v: (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c); m.add([T(v) for v in q.V], [T(v) for v in q.N], np.array(q.C), q.I)
    m.box(0, -2.2, 0, .70, 1.4, .70, '#7d7566'); m.box(0, .92, 0, .88, .12, .88, '#b8ae9a'); m.lathe(0, 1.04, 0, [(.56, 0), (.02, .2)], 4, '#a89e8a'); return m


def barca(far):      # a mahogany launch on two trestles, half its side varnished, the pots beside it
    m = M(12); n = (16, 9, 5)[far]; L = 3.3; Y = .85
    def sec(t):      # half breadth, keel and sheer at t (−1 stern … 1 bow)
        b = .98 * (1 - max(0, t) ** 2.6) ** .75 * (.86 + .14 * min(1, 1 + t)); return b, .10 + .42 * max(0, t) ** 3, .88 + .22 * max(0, t) ** 2
    S = [sec(-1 + 2 * i / n * .995) for i in range(n + 1)]; z = [-L * (-1 + 2 * i / n) for i in range(n + 1)]
    for i in range(n):
        for s in (-1, 1):
            R0 = [(0, S[i][1]), (S[i][0] * .72, S[i][1] + .30), (S[i][0], S[i][2] - .16), (S[i][0], S[i][2])]; R1 = [(0, S[i + 1][1]), (S[i + 1][0] * .72, S[i + 1][1] + .30), (S[i + 1][0], S[i + 1][2] - .16), (S[i + 1][0], S[i + 1][2])]
            for j in range(3):
                shiny = i > n * .45 and j; c = ('#e9e4d6', '#8a3f1c' if shiny else '#a8764a', '#b5662e' if shiny else '#c08a58')[j]; q = [(s * R0[j][0], Y + R0[j][1], z[i]), (s * R1[j][0], Y + R1[j][1], z[i + 1]), (s * R1[j + 1][0], Y + R1[j + 1][1], z[i + 1]), (s * R0[j + 1][0], Y + R0[j + 1][1], z[i])]; m.quad(*(q if s < 0 else q[::-1]), c, gloss=.7 if shiny else .1, both=True)
        open_ = n * .22 < i < n * .62; a, b = S[i], S[i + 1]
        for s in (-1, 1):
            w0 = .62 if open_ else 0; q = [(s * a[0] * w0, Y + a[2] + .03, z[i]), (s * a[0], Y + a[2], z[i]), (s * b[0], Y + b[2], z[i + 1]), (s * b[0] * w0, Y + b[2] + .03, z[i + 1])]; m.quad(*(q if s > 0 else q[::-1]), ('#7c3a1a', '#8f4a22')[i % 2], gloss=.6, both=True)
    m.box(0, Y + .42, .55, 1.25, .28, .55, '#e6dfcd'); m.box(0, Y + .70, .86, 1.25, .42, .12, '#e6dfcd'); m.quad((.75, Y + .98, -.9), (-.75, Y + .98, -.9), (-.62, Y + 1.36, -.62), (.62, Y + 1.36, -.62), '#9fb4ba', gloss=.9, both=True)
    m.quad((S[0][0], Y + S[0][1], z[0]), (-S[0][0], Y + S[0][1], z[0]), (-S[0][0], Y + S[0][2], z[0]), (S[0][0], Y + S[0][2], z[0]), '#a8764a', both=True)
    for q in (-1.6, 1.5):
        m.box(0, .82, q, 1.9, .12, .14, '#8d7350')
        for x in (-.8, .8): m.rod((x, -.4, q - .28), (x * .9, .84, q), .045, .045, 4, '#8d7350'); m.rod((x, -.4, q + .28), (x * .9, .84, q), .045, .045, 4, '#8d7350')
    if far < 2: m.box(-1.75, 0, -1.4, .5, .55, .4, '#a08a62'); [m.lathe(-1.75 + d, .55, -1.4, [(.09, 0), (.09, .2), (.08, .2)], 8, c) for d, c in ((-.12, '#b98a2e'), (.13, '#d8d4c8'))]; m.rod((-1.68, .75, -1.4), (-1.45, .98, -1.5), .014, .014, 4, '#c9a86a')
    return m


def castagne(far):      # the chestnut roaster's stand: a drum on legs with its pan, a striped roof, sacks
    m = M(13); k = (12, 8, 6)[far]
    for x in (-1.15, 1.15):
        for z in (-.7, .7): m.rod((x, -.3, z), (x, 2.35, z), .035, .035, 5, '#6b4a30')
    n = 8 if far < 2 else 2
    for i in range(n):
        a, b = -1.35 + 2.7 * i / n, -1.35 + 2.7 * (i + 1) / n; c = ('#8e2f26', '#ece2cc')[i % 2] if far < 2 else '#bd8a7a'
        for s in (-1, 1): q = [(b, 2.3, s * 1.0), (a, 2.3, s * 1.0), (a, 2.78, 0), (b, 2.78, 0)]; m.quad(*(q if s < 0 else q[::-1]), c, both=True); q = [(b, 2.1, s * 1.0), (a, 2.1, s * 1.0), (a, 2.3, s * 1.0), (b, 2.3, s * 1.0)]; m.quad(*q, c, both=True)
    m.lathe(-.45, .32, -.1, [(.36, 0), (.39, .1), (.39, .62), (.34, .66)], k, '#3a3734'); m.lathe(-.45, .98, -.1, [(.16, 0), (.46, .10), (.44, .10), (.02, .03)], k, '#4a4541'); m.rod((-.2, 1.05, -.3), (.35, 1.22, -.85), .022, .022, 5, '#7a5a3a')
    R = np.random.default_rng(3); [m.ball(-.45 + .3 * math.cos(a) * r, 1.05, -.1 + .3 * math.sin(a) * r, .045, ('#5a2f18', '#6e3c1f', '#40210f')[i % 3], 5) for i, (a, r) in enumerate(zip(R.uniform(0, 6.3, 22), R.uniform(.1, 1, 22)))] if far < 2 else None
    m.quad((-.30, .45, -.485), (-.60, .45, -.485), (-.60, .68, -.485), (-.30, .68, -.485), '#ff9a3a', glow=.9)
    m.box(.55, 0, .1, .9, .8, .7, '#8d6a44'); m.box(.55, .8, .1, 1.0, .05, .8, '#a5805a')
    for x, z in ((.35, -.02), (.72, .1), (.5, .3)): m.lathe(x, .85, z, [(.07, 0), (.10, .2), (.09, .2)], 6, '#e6dcc4')
    for x, z, h in ((1.05, -.95, .62), (1.5, -.6, .54)): m.lathe(x, -.05, z, [(.22, 0), (.28, .2), (.25, h), (.12, h + .06)], k, '#b39a6c'); m.ball(x, h - .02, z, .19, '#5a2f18', k, sy=.5)
    return m


def bike(m, x, z, frame, lean, k):      # an old steel race bike seen from the side, along x
    T = lambda a, b, c=0: (x + a, b, z + c + b * lean); W = lambda a: (T(a, .34), .335)
    for a in (-.5, .5):
        for r, w, c in ((.335, .014, '#241f1b'), (.315, .009, '#c9c6bd')):
            for i in range(k): p, q = i / k * 6.2832, (i + 1) / k * 6.2832; m.rod(T(a + math.cos(p) * r, .34 + math.sin(p) * r), T(a + math.cos(q) * r, .34 + math.sin(q) * r), w, w, 3, c)
        for i in range(0, k, 2): p = i / k * 6.2832; m.rod(T(a, .34), T(a + math.cos(p) * .31, .34 + math.sin(p) * .31), .003, .003, 3, '#a8a69e')
    bb, seat, head, hb = (-.08, .28), (-.22, .80), (.36, .80), (.39, .66)
    for p, q, r in ((bb, seat, .016), (bb, hb, .017), (seat, head, .015), (head, hb, .018), (bb, (-.5, .34), .011), (seat, (-.5, .34), .010), (hb, (.5, .34), .012)): m.rod(T(*p), T(*q), r, r, 5, frame)
    m.rod(T(*seat), T(-.245, .93), .013, .013, 5, '#b9b7ae'); m.box(*T(-.25, .93), .25, .05, .12, '#5a3420'); m.rod(T(*head), T(.37, .91), .013, .013, 5, '#b9b7ae')
    for s in (-1, 1): m.rod(T(.37, .91), T(.40, .91, s * .19), .011, .011, 4, '#b9b7ae'); m.rod(T(.40, .91, s * .19), T(.48, .84, s * .2), .013, .013, 4, '#d9cfb4'); m.rod(T(.48, .84, s * .2), T(.42, .75, s * .2), .013, .013, 4, '#d9cfb4')


def bici(far):      # three champions' bikes of long ago in a rail before the chapel, a wreath over them
    m = M(14); k = (16, 10, 6)[far]
    for z, c in ((-.55, '#7fb0a8'), (0, '#a83a2c'), (.55, '#c9b458')): bike(m, 0, z, c, .06, k)
    m.box(0, 0, 0, .10, .10, 1.7, '#8f8777'); m.box(0, -.3, 0, 2.3, .34, 2.1, '#aca28e')
    for z in (-.85, .85): m.rod((-.95, .04, z), (-.95, 1.05, z), .03, .03, 6, IRON)
    m.rod((-.95, 1.05, -.85), (-.95, 1.05, .85), .03, .03, 6, IRON); return m


def arch(m, x, y, z, r, h, w, col, seg, dz):      # a round arch opening's stone: two piers and the voussoirs, front at z, dz deep
    for s in (-1, 1): m.box(x + s * (r + w / 2), y, z + dz / 2, w, h, dz, col)
    for i in range(seg):
        a, b = math.pi * i / seg, math.pi * (i + 1) / seg; P = lambda t, q: (x + math.cos(t) * q, y + h + math.sin(t) * q); c = rgb(col) * (1.06 if i % 2 else .92); (p0, q0), (p1, q1), (p2, q2), (p3, q3) = P(a, r), P(b, r), P(b, r + w), P(a, r + w)
        m.quad((p0, q0, z), (p3, q3, z), (p2, q2, z), (p1, q1, z), c, both=True); m.quad((p1, q1, z), (p1, q1, z + dz), (p0, q0, z + dz), (p0, q0, z), c * .7, both=True)


def tiles(m, a, b, c, d, n, k):      # a pitched roof a-b the eaves, c-d the ridge (c over b): courses of tiles, n along the slope, k across
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); R = np.random.default_rng(17); nn = np.cross(b - a, d - a); nn /= np.linalg.norm(nn)
    for i in range(n):
        for j in range(k): P = lambda u, v: (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; q = [P(j / k, i / n) + nn * .05, P((j + 1) / k, i / n) + nn * .05, P((j + 1) / k, (i + 1) / n), P(j / k, (i + 1) / n)]; m.quad(*q, rgb(TILE[R.integers(4)]) * R.uniform(.85, 1.1))
    m.quad(a - nn * .12, d - nn * .12, c - nn * .12, b - nn * .12, '#6b4a34'); m.quad(a - nn * .12, b - nn * .12, b + nn * .05, a + nn * .05, '#7a4630')


def santuario(far):
    """The chapel of the Madonna del Ghisallo, a third larger than life: rough stone, a gabled front with its round window over a porch of three arches, tiled roofs, the square bell tower at its right shoulder with the three bells in it."""
    m = M(15); W, H, D, RISE = 9.6, 7.4, 15., 3.0; st = (.34, .6, 0)[far]; seg = (12, 7, 4)[far]; LIGHT = ['#cbbfa6', '#bcae92', '#d6cbb4', '#b3a68c', '#c3b69b']
    def face(x0, x1, y0, y1, z, seed, back=False, yaw=0, ox=0, oz=0):
        q = M(1)
        if st: stones(q, x0, x1, y0, y1, z, seed, h=st, w=st * 1.9, depth=.035, back=back, tone=LIGHT, moss=.08)
        else: q.quad((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), '#c0b49b')
        c, s = math.cos(yaw), math.sin(yaw); T = lambda v: (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c); m.add([np.array(T(v)) + [ox, 0, oz] for v in q.V], [T(v) for v in q.N], np.array(q.C), q.I)
    F = -5.0      # the nave's front wall
    face(-W / 2, W / 2, -2.2, H, F, 60); [face(-D / 2, D / 2, -2.2, H, -W / 2, 61 + s, yaw=s * math.pi / 2, oz=F + D / 2) for s in (-1, 1)]; face(-W / 2, W / 2, -2.2, H, -(F + D), 64, yaw=math.pi)
    for z, s in ((F, 1), (F + D, -1)): q = [(W / 2 * s, H, z), (-W / 2 * s, H, z), (0, H + RISE, z)]; n = (0, 0, -s); m.add(q, [n] * 3, rgb('#c6baa0'), [0, 1, 2])
    e = .55; k = RISE / (W / 2); y0 = H - e * k; n, c = ((14, 22), (6, 8), (1, 1))[far]
    for s in (-1, 1): a, b = (s * (W / 2 + e), y0, F - .5), (s * (W / 2 + e), y0, F + D + .4); r0, r1 = (0, H + RISE + .06, F - .5), (0, H + RISE + .06, F + D + .4); tiles(m, *((b, a, r0, r1) if s < 0 else (a, b, r1, r0)), n, c)
    # the round window, the cross over the gable, the inscription's plain slab
    for r, col, z in ((.95, '#e0d6bf', F - .09), (.68, '#2c3940', F - .12)): V = [(0, H - .55, z)] + [(math.cos(t) * r, H - .55 + math.sin(t) * r, z) for t in np.linspace(0, 2 * math.pi, 2 * seg + 1)]; m.add(V, [(0, 0, -1)] * len(V), rgb(col), [i for j in range(1, 2 * seg + 1) for i in (0, j + 1, j)][:6 * seg], gloss=0)
    for q in (0, math.pi / 2): m.box(0, H - .55 - (.66 if q else .035), F - .14, .07 if q else 1.32, 1.32 if q else .07, .04, '#d9cfb8')
    m.box(0, H + RISE, F - .3, .14, 1.35, .14, '#57524a'); m.box(0, H + RISE + .85, F - .3, .72, .13, .14, '#57524a')
    # the door and its light
    m.box(0, -.1, F - .10, 1.9, 3.3, .12, '#ddd2ba'); m.box(0, -.1, F - .17, 1.5, 3.05, .08, '#5f3a22'); [m.box(x, .25 + j * .95, F - .22, .5, .7, .03, '#734a2c') for x in (-.36, .36) for j in range(3)] if far < 2 else None
    for x in (-3.1, 3.1): m.box(x, 1.0, F - .10, 1.0, 1.5, .1, '#ddd2ba'); m.box(x, 1.1, F - .15, .78, 1.28, .06, '#3a4448', glow=.12)
    for s in (-1, 1):
        for z in (0, 4.3, 7.6): m.box(s * (W / 2 + .05), 3.1, z, .12, 2.5, 1.15, '#ddd2ba'); m.box(s * (W / 2 + .10), 3.25, z, .08, 2.2, .85, '#35424a', glow=.08)
    # the porch: three arches on square stone piers, one at each side, its own tiled roof
    PZ, PH, r, w = F - 3.9, 2.35, 1.22, .42; PW = 3 * (2 * r + w) + w; STN = '#cfc3a9'
    for x in (-(2 * r + w), 0, 2 * r + w): arch(m, x, -.15, PZ, r, PH, w, STN, seg, .5)
    top = PH - .15 + r + w; m.box(0, top - .02, PZ + .25, PW, .55, .5, '#c6baa0')
    for x in (-(2 * r + w), 0, 2 * r + w):      # the wall over the arches
        for i in range(seg): a, b = math.pi * i / seg, math.pi * (i + 1) / seg; R_ = r + w; P = lambda t: (x + math.cos(t) * R_, PH - .15 + math.sin(t) * R_); (x0, q0), (x1, q1) = P(a), P(b); m.quad((x0, q0, PZ + .03), (x0, top, PZ + .03), (x1, top, PZ + .03), (x1, q1, PZ + .03), '#bfb296', both=True)
    for s in (-1, 1): m.box(s * (PW / 2 - w / 2), -.15, F - .3, w, PH + r + w, .5, STN); m.box(s * (PW / 2 - w / 2), top - .02, (PZ + F) / 2, w, .55, F - PZ, '#c6baa0')
    a, b, c, d = (PW / 2 + .4, top + .42, PZ - .45), (-PW / 2 - .4, top + .42, PZ - .45), (-PW / 2 - .4, top + 1.65, F + .05), (PW / 2 + .4, top + 1.65, F + .05); tiles(m, a, b, c, d, *((7, 26), (3, 9), (1, 1))[far])
    m.box(0, -2.2, (PZ + F) / 2 - .2, PW + .9, 2.1, F - PZ + 1.3, '#aca18c'); m.box(0, -2.2, PZ - .9, PW - .6, 1.94, .9, '#b8ad97'); m.quad((PW / 2, -.09, PZ), (-PW / 2, -.09, PZ), (-PW / 2, -.09, F), (PW / 2, -.09, F), '#9c917c')
    # the bell tower
    TX, TZ, TW, TH = W / 2 + 2.0, F + 3.2, 3.9, 14.2
    for q in range(4): face(-TW / 2, TW / 2, -2.2, TH, -TW / 2, 70 + q, yaw=q * math.pi / 2, ox=TX, oz=TZ)
    for y in (4.6, 9.6, TH - .05): m.box(TX, y, TZ, TW + .34, .26, TW + .34, '#d9cfb8')
    B0, B1 = TH + .2, TH + 4.0
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(TX + sx * (TW / 2 - .42), B0, TZ + sz * (TW / 2 - .42), .84, B1 - B0, .84, '#cbbfa6')
    for q in range(4):      # an arch on each side of the bell chamber
        g = M(1); arch(g, 0, B0, -TW / 2, .92, 1.9, .25, '#d6cbb4', seg, .5); g.box(0, B0 + 3.05, -TW / 2 + .25, 2.4, .75, .46, '#c6baa0'); c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]; T = lambda v: (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c); m.add([np.array(T(v)) + [TX, 0, TZ] for v in g.V], [T(v) for v in g.N], np.array(g.C), g.I)
    for x, z, k_ in ((-.75, 0, .8), (.75, 0, .8), (0, .5, 1)): m.lathe(TX + x, B0 + 1.15, TZ + z, [(.52 * k_, 0), (.44 * k_, .12), (.30 * k_, .5), (.24 * k_, .72), (.02, .84)], seg, '#8a6a34', gloss=.6); m.rod((TX + x, B0 + 1.9, TZ + z), (TX + x, B1, TZ + z), .03, .03, 4, IRON)
    m.box(TX, B1, TZ, TW + .5, .3, TW + .5, '#d9cfb8'); E = TW / 2 + .5; top = (TX, B1 + 3.1, TZ); C = [(-E, -E), (E, -E), (E, E), (-E, E)]
    for i in range(4): (x0, z0), (x1, z1) = C[i], C[(i + 1) % 4]; tiles(m, (TX + x1, B1 + .28, TZ + z1), (TX + x0, B1 + .28, TZ + z0), top, top, (6, 3, 1)[far], (9, 4, 1)[far])
    m.ball(TX, B1 + 3.2, TZ, .2, '#8a6a34', 8); m.box(TX, B1 + 3.3, TZ, .1, 1.5, .1, '#57524a'); m.box(TX, B1 + 4.2, TZ, .8, .1, .1, '#57524a'); return m


def legna(far):      # split chestnut stacked to dry between two posts, under a strip of old tin
    m = M(18); R = np.random.default_rng(6); n = (20, 11, 0)[far]; k = 6 if not far else 4
    if far == 2: m.box(0, -.4, 0, 3.6, 1.7, 1.0, '#8a6a48')
    for i in range(n):
        for j in range((8, 5, 0)[far]): r = (.085 if not far else .15) * R.uniform(.8, 1.15); x = -1.7 + 3.4 * (i + .5 * (j % 2)) / n; y = .08 + j * (.155 if not far else .26); c = hexed(mix('#b98d5c', '#7a5636', R.random())); m.lathe(x, y, -.5, [(.001, 0), (r, .002), (r, 1.0), (.001, 1.002)], k, c, axis=(0, 0, 1))
    for x in (-1.85, 1.85): m.rod((x, -.4, 0), (x, 1.65, 0), .05, .05, 5, '#5f4a34')
    m.quad((2.0, 1.42, -.68), (-2.0, 1.42, -.68), (-2.0, 1.6, .68), (2.0, 1.6, .68), '#8a7f74', both=True); m.box(0, -.4, 0, 3.6, .42, .9, '#5a4a38'); return m


def lampione(far):      # a lakeside lamp: a slim cast-iron post, dark green, one lantern
    m = M(16); k = (8, 6, 4)[far]; G = '#26382f'; m.lathe(0, -.3, 0, [(.17, 0), (.17, .45), (.11, .52), (.09, .9), (.055, 1.0), (.045, 3.2), (.08, 3.26), (.04, 3.34)], k, G)
    m.lathe(0, 3.34, 0, [(.001, 0), (.10, .004), (.19, .42)], 4 if far else 6, '#ece2c4'); m.lathe(0, 3.76, 0, [(.24, 0), (.20, .05), (.05, .22), (.001, .34)], 6 if far < 2 else 4, G); return m


def sagrato(far):
    """The chapel's square, 58 m along the road (x) and 34 m deep (z): great worn slabs in courses, a paler band round them, a low wall with stone seats towards the lake (+z) and at both ends."""
    m = M(17); X, Z = 29., 17.; R = np.random.default_rng(12); m.box(0, -2.4, 0, 2 * X, 2.36, 2 * Z, '#8d8371'); n = (24, 12, 1)[far]; TONE = ['#a39985', '#998f7c', '#ada38f', '#928876', '#a89d87']
    for i in range(n):
        z0, z1 = -Z + 1.2 + (2 * Z - 2.4) * i / n, -Z + 1.2 + (2 * Z - 2.4) * (i + 1) / n; x = -X + 1.2
        while x < X - 1.25: e = min(X - 1.2, x + (R.uniform(1.5, 3.0) if far < 2 else 60) * (1 + far)); g = .025 if far < 2 else 0; m.quad((e - g, 0, z0 + g), (x + g, 0, z0 + g), (x + g, 0, z1 - g), (e - g, 0, z1 - g), rgb(TONE[R.integers(5)]) * R.uniform(.93, 1.06)); x = e
    for a, b, c, d in ((-X, X, -Z, -Z + 1.2), (-X, X, Z - 1.2, Z), (-X, -X + 1.2, -Z + 1.2, Z - 1.2), (X - 1.2, X, -Z + 1.2, Z - 1.2)): m.quad((b, .004, c), (a, .004, c), (a, .004, d), (b, .004, d), '#c0b6a1')
    def wall(x0, z0, x1, z1): L = math.hypot(x1 - x0, z1 - z0); yaw = -math.atan2(z1 - z0, x1 - x0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; m.box(cx, -.6, cz, L, 1.32, .42, '#a59b87', yaw); m.box(cx, .72, cz, L + .1, .14, .62, '#c4baa5', yaw)
    wall(-X + .3, Z - .3, X - .3, Z - .3); wall(-X + .3, Z - .3, -X + .3, 2); wall(X - .3, Z - .3, X - .3, 2)
    for x in (-X + .3, -14.5, 0, 14.5, X - .3): m.box(x, -.6, Z - .3, .8, 1.62, .8, '#b3a994'); m.box(x, 1.02, Z - .3, .96, .14, .96, '#c9bfa9'); m.ball(x, 1.36, Z - .3, .24, '#b8ae98', (10, 7, 5)[far])
    for x in (-22, -7.3, 7.3, 22): m.box(x, 0, Z - 1.35, 2.4, .42, .5, '#b3a994'); m.box(x, .42, Z - 1.35, 2.6, .1, .62, '#c9bfa9')
    return m


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); q = V[I] * SCALE; assert np.abs(q).max() < 32000; return {'position': b64(np.round(q).astype('<i2')), 'normal': b64(np.round(N[I] * 127).astype('i1')), 'color': b64(np.clip(C[I], 0, 255).astype('u1')), 'triangles': len(I) // 3}


KIT = {'gh_santuario': santuario, 'gh_secco_muretto': muretto, 'gh_giardino_muretto': giardino, 'gh_siepe_muretto': siepe, 'gh_cancello_muretto': cancello, 'gh_pilastro': pilastro, 'gh_barca': barca, 'gh_castagne': castagne, 'gh_bici': bici, 'gh_lampione': lampione, 'gh_sagrato': sagrato, 'gh_legna': legna}
# small things that stand all along the road have fewer levels: each level is a draw, and two more in the shadows
LEVELS = {'gh_secco_muretto': ((0, ''), (1, '-lod1')), 'gh_giardino_muretto': ((1, ''),), 'gh_siepe_muretto': ((0, ''),), 'gh_pilastro': ((1, ''),), 'gh_lampione': ((0, ''),), 'gh_cancello_muretto': ((1, ''),)}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in LEVELS.get(k, ((0, ''), (1, '-lod1'), (2, '-lod2'))): A[k + tail] = pack(f(l))
    I = json.load(open(os.path.join(ROOT, 'models/italia/kit.json')))      # the Lario villa of the Italian kit, its shutters a plain dark green (their old green took the texture of weathered copper)
    for tail in ('', '-lod1', '-lod2'):
        q = I['assets']['it_villa' + tail]; c = np.frombuffer(base64.b64decode(q['color']), 'u1').reshape(-1, 3).copy(); v = c.astype(int); g = (v[:, 1] > v[:, 0] * 1.12) & (v[:, 1] > v[:, 2] * 1.02); c[g] = (44, 68, 50); P = np.frombuffer(base64.b64decode(q['position']), '<i2') / I['positionScale']; A['gh_villa' + tail] = {'position': b64(np.round(P * SCALE).astype('<i2')), 'normal': q['normal'], 'color': b64(c), 'triangles': q['triangles']}
    p = os.path.join(ROOT, 'models', 'ghisallo', 'lario.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': SCALE, 'note': 'Ghisallo: the chapel, walls and small things of the Lario — tools/ghisallo/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: v['triangles'] for k, v in A.items()})
