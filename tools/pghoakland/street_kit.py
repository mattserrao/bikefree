#!/usr/bin/env python3
"""[pittsburgh, third polish, 23 Dec 2026] Things that say what they are, and three quiet corners: banners with their district's name, the market gate's board, the bus stop's sign, chalets whose wreaths hang clear of
the eaves; a stone pier where the yellow bridges come ashore; a Christmas-tree sale, a churchyard, a little playground. Same format as tools/pittsburgh_kit.py; loaded last, so what has an older kit's name takes its place
on this lap alone.
  python3 tools/pghoakland/street_kit.py      → models/pittsburgh/streets.json"""
import base64, gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pittsburgh_kit as K
from pittsburgh_kit import M, P, SNOW, IRON, GREEN, GOLD, RED, rgb, two, lamp
from pghoakland.southside_kit import FONT, O_
from pghoakland import downtown_kit as D, magic_more as MM
from pghoakland.magic_kit import Blob, put
A, GLOW, SEEN, FOOT, STRINGS = {}, {}, {}, {}, {}
FONT = {**FONT, 'C': [[(2, 3.4), (1.4, 4), (.6, 4), (0, 3.3), (0, .7), (.6, 0), (1.4, 0), (2, .6)]], 'M': [[(0, 0), (0, 4), (1, 2), (2, 4), (2, 0)]], 'F': [[(2, 4), (0, 4), (0, 0)], [(0, 2.1), (1.5, 2.1)]]}


def word(m, text, x, y, z, k, w, col, glow=0, ax=(1, 0, 0), up=(0, 1, 0), pitch=3.0):      # letters as flat strokes w wide, 2k by 4k each, mitred by a square at every bend; ax: the way the word runs, up: the way it stands
    ax, up = np.array(ax, float), np.array(up, float); o = np.array([x, y, z], float); n = len(text)
    for i, ch in enumerate(text):
        u0 = (i - (n - 1) / 2) * pitch * k - k
        for line in FONT[ch]:
            for (a, b), (c, d) in zip(line, line[1:]):
                p, q = np.array([u0 + a * k, b * k]), np.array([u0 + c * k, d * k]); t = (q - p) / (np.linalg.norm(q - p) + 1e-9); s = np.array([-t[1], t[0]]) * w / 2; p, q = p - t * w * .38, q + t * w * .38; T = lambda v: o + ax * v[0] + up * v[1]; m.quad(T(p - s), T(q - s), T(q + s), T(p + s), col, glow, both=True)


# ---- the banner lamps: the same post, the name of its part of town up its banner, read from either side
def banner(cols, *lines):
    a, b = cols[:2]
    def f(far):
        m = lamp(far); m.rod((0, 3.62, 0), (1.18, 3.62, 0), .02, .02, 4, IRON); m.rod((0, 1.86, 0), (1.18, 1.86, 0), .02, .02, 4, IRON); m.box(.79, 1.88, 0, .74, 1.72, .025, b); m.box(.79, 1.92, 0, .67, 1.64, .032, a)
        for q in (-1, 1):
            for j, t in enumerate(lines):
                n = len(lines); k = min(.072 if n == 1 else .056, 1.5 / (3 * len(t) - 1)); x = .79 + q * ((j - (n - 1) / 2) * 5.6 * k + 2 * k)
                if not far: word(m, t, x, 2.74, q * .02, k, k * .62, b, .12, ax=(0, 1, 0), up=(-q, 0, 0))
                else: m.quad((x - q * 1.3 * k, 2.1, q * .02), (x - q * 2.7 * k, 2.1, q * .02), (x - q * 2.7 * k, 3.38, q * .02), (x - q * 1.3 * k, 3.38, q * .02), b, .1, both=True)
        return m
    return f
for n, t in (('down', ('DOWNTOWN',)), ('shore', ('NORTH', 'SHORE')), ('oak', ('OAKLAND',)), ('south', ('SOUTH', 'SIDE'))): n2 = f'lamp-{n}'; A[n2] = two(banner(K.BANNER[n], *t)); STRINGS[n2] = K.STRINGS['pghlamp']; GLOW[n2] = K.GLOW['pghlamp']; SEEN[n2] = 260; FOOT[n2] = .35


# ---- the market: its gate's board, its chalets' wreaths
def gate(far):
    m = D.gate(far)
    for q in (-1, 1): m.box(0, 5.80, q * .17, 7.5, 1.14, .05, '#5e141b'); m.box(0, 5.87, q * .2, 7.32, 1.0, .03, '#f0d9a4'); m.box(0, 5.91, q * .222, 7.24, .92, .03, '#7a1c24'); word(m, 'CHRISTMAS MARKET', 0, 6.12, q * .25, .125, .095, '#ffe9bd', .9, ax=(q, 0, 0), pitch=3.5)
    return m
A['mk_gate'] = two(gate); STRINGS['mk_gate'] = D.GATE[:1] + [{'pts': [[-3.8, 7.02, z], [3.8, 7.02, z], [3.8, 5.74, z], [-3.8, 5.74, z], [-3.8, 7.02, z]], 'every': .16, 'size': .07} for z in (-.3, .3)] + D.GATE[2:]; GLOW['mk_gate'] = [14, '#ffcf8a', 1]; SEEN['mk_gate'] = 340; FOOT['mk_gate'] = 0
class Clear(M):      # (a wreath that hung half inside the eaves board stands clear before it)
    def ring(s, x, y, z, R_, r, *a, **o):
        if R_ < .2: y -= .05; z -= .17; R_ = .2; s.bow(x, y - .17, z - .07, .7)
        super().ring(x, y, z, R_, r, *a, **o)
def chalet(kind):
    g = K.chalet(kind)
    def f(far):
        K.M = Clear
        try: return g(far)
        finally: K.M = M
    return f
for i in range(3): n = f'chalet{i + 1}'; A[n] = two(chalet(i))


# ---- three snowmen wait for a bus: now the sign says so, to who comes and to who has passed
def snowbus(far):
    m = MM.busstop(far); m.box(1.9, 2.42, .245, .64, .3, .05, '#f7f5f0', glow=.25, snow=.04)
    for q in (-1, 1): word(m, 'BUS', 1.9, 2.49, .245 + q * .03, .04, .03, '#1f4f8a', 0, ax=(q, 0, 0), pitch=3.6) if not far else None
    m.lathe(1.9, 2.75, .30, [(.3, 0), (.3, .05), (.005, .055)], 16 if not far else 8, '#1f4f8a', .15, axis=(0, 0, 1)); return m
A['snowbus'] = two(snowbus); SEEN['snowbus'] = 190; FOOT['snowbus'] = .5


# ---- where the yellow bridges come ashore: a stone pier with a moulded cope round what holds the chain's end, a sunk panel, a wreath to the road
STONE, STONE2, STONE3 = '#8f8c88', '#7f7c79', '#a5a19b'
def pier(L, W, H):      # along the road L, W deep, its top H over the deck; the front −z
    def f(far):
        m = M(410); m.box(0, -1.4, 0, L, 1.4 + H, W, STONE); m.box(0, -.02, 0, L + .22, .34, W + .22, STONE2, snow=.03); m.box(0, H - .1, 0, L + .3, .16, W + .3, STONE3); m.box(0, H + .06, 0, L + .5, .2, W + .5, STONE3, snow=.12); m.box(0, H + .3, 0, L * .62, .24, W * .62, STONE, snow=.14)
        if not far:
            for z in (-1, 1): m.box(0, .5, z * (W / 2 + .005), L - .5, .07, .06, STONE3); m.box(0, H - .32, z * (W / 2 + .005), L - .5, .07, .06, STONE3); [m.box(x, .5, z * (W / 2 + .005), .07, H - .8, .06, STONE3) for x in (-L / 2 + .28, L / 2 - .28)]; m.quad(*[(x, y, z * (W / 2 + .012)) for x, y in ((-L / 2 + .3, .56), (L / 2 - .3, .56), (L / 2 - .3, H - .32), (-L / 2 + .3, H - .32))], STONE2, both=True)
        m.ring(0, (H + .3) / 2 + .1, -W / 2 - .12, .46, .11, 16 if not far else 8, GREEN, lump=.3); m.bow(0, (H + .3) / 2 - .28, -W / 2 - .26, 1.3); return m
    return f


# ---- a Christmas-tree sale: posts with bulbs strung between them, rows of firs on their stands, some still in their nets, a painted board
def salepost(far): m = M(420); m.rod((0, 0, 0), (0, 3.7, 0), .06, .045, 6 if not far else 4, '#6b4a30'); m.lathe(0, 3.7, 0, [(.07, 0), (.01, .06)], 6, SNOW); return m
A['ts_post'] = two(salepost); SEEN['ts_post'] = 200; FOOT['ts_post'] = 0
def bulbs(L):      # a line of bulbs from this post to the next, along +x
    return [{'pts': [[round(L * t, 2), round(3.6 - 4 * .55 * t * (1 - t), 2), 0] for t in np.linspace(0, 1, 11)], 'every': .55, 'size': .12, 'scheme': 'warm'}]
for n, L in (('ts_line', 9),): A[n] = two(salepost); STRINGS[n] = bulbs(L); GLOW[n] = [9, '#ffd59a', .7]; SEEN[n] = 260; FOOT[n] = 0
def cutfir(m, x, z, h, far, net=False):      # a cut fir on a cross of wood
    m.box(x, 0, z, .7, .07, .1, '#7a5636'); m.box(x, 0, z, .1, .07, .7, '#7a5636'); m.rod((x, 0, z), (x, h * .3, z), .05, .04, 5, '#5a4030'); s, n = (9, 6) if not far else (6, 3)
    if net: m.lathe(x, .22, z, [(.02, 0), (.16, .15), (.21, h * .4), (.13, h * .75), (.01, h * .95)], s, '#2f5a3c'); return
    for j in range(n):
        t = j / n; r = (1 - t) ** .9 * h * .27 + .05; y = .3 + (h - .3) * t; m.lathe(x, y, z, [(r, 0, '#1a3524'), (r * .93, .05, '#2f5a3e'), (r * .34, (h - .3) / n * 1.35, '#234a31')], s, '#234a31')
        if not far: m.lathe(x, y + .045, z, [(r * .94, 0, SNOW), (r * .62, (h - .3) / n * .55, '#c9d8d4')], s, SNOW)
def firrow(far):      # six of them, no two alike
    m = M(421); [cutfir(m, x, .25 * np.sin(x * 3), h, far) for x, h in ((-4.6, 2.3), (-2.8, 1.8), (-1.1, 2.6), (.7, 2.0), (2.5, 2.4), (4.4, 1.7))]; return m.snowtop(.62, .25)
A['ts_firs'] = two(firrow); SEEN['ts_firs'] = 190; FOOT['ts_firs'] = 0
def nets(far):      # the ones already sold lean on a rail in their nets; a saw-horse, a sledge to take one home
    m = M(422); [m.box(x, 0, .3, .08, 1.15, .08, '#7a5636') for x in (-1.9, 0, 1.9)]; m.box(0, 1.1, .3, 4.0, .08, .1, '#7a5636', snow=.04)
    for i, x in enumerate(np.linspace(-1.7, 1.7, 7)): a = np.array([x, .02, -.45]); b = np.array([x + .12 * np.sin(i * 2), 1.9 + .3 * np.sin(i * 1.7), .36]); d = b - a; m.lathe(*a, [(.03, 0), (.17, .3), (.2, .9), (.11, 1.6), (.01, float(np.linalg.norm(d)))], 7 if not far else 5, ['#2f5a3c', '#35634a', '#28503a'][i % 3], axis=d)
    return m
A['ts_nets'] = two(nets); SEEN['ts_nets'] = 130; FOOT['ts_nets'] = .4
def board(far):      # "TREES", in white on green between two posts
    m = M(423); [m.box(x, 0, 0, .12, 2.7, .12, '#6b4a30', snow=.05) for x in (-1.5, 1.5)]; m.box(0, 1.45, 0, 3.1, 1.05, .08, '#24533a', snow=.07); [word(m, 'TREES', 0, 1.7, q * .05, .135, .1, '#fff3da', .45, ax=(q, 0, 0), pitch=3.2) for q in (-1, 1)]; return m
A['ts_board'] = two(board); SEEN['ts_board'] = 240; FOOT['ts_board'] = .3; GLOW['ts_board'] = [5, '#ffdcae', .5]; STRINGS['ts_board'] = [{'pts': [[-1.6, 2.6, -.07], [1.6, 2.6, -.07], [1.6, 1.4, -.07], [-1.6, 1.4, -.07], [-1.6, 2.6, -.07]], 'every': .22, 'size': .07, 'scheme': 'warm'}]


# ---- a churchyard: old stones leaning a little, snow on their heads, a lantern on some; an arched gate in its wall
def stones(far):
    m = M(430); R = np.random.default_rng(6)
    for i in range(9):
        x = -5.2 + (i % 5) * 2.6 + R.uniform(-.3, .3); z = (i // 5) * 2.6 + R.uniform(-.3, .3); h = R.uniform(.62, 1.0); w = R.uniform(.46, .62); c = ['#8b8a86', '#77787a', '#9a958c', '#6d7072'][i % 4]; k0 = len(m.V); kind = i % 3; m.box(x, 0, z, w + .22, .12, .34, c)
        if kind == 2: m.box(x, .1, z, .14, h + .35, .12, c); m.box(x, .1 + h * .72, z, w, .14, .12, c, snow=.05); m.box(x, .1 + h + .35, z, .16, .04, .14, SNOW)
        else:
            m.box(x, .1, z, w, h * .8, .14, c); n = 7 if not far else 4; E = [(np.cos(a) * w / 2, h * .8 + .1 + np.sin(a) * w / 2 * (1 if kind else .55)) for a in np.linspace(0, np.pi, n)]
            for (a, b), (d, e) in zip(E, E[1:]): [m.quad((x, h * .8 + .1, z + q * .07), (x + a, b, z + q * .07), (x + d, e, z + q * .07), (x + d, e, z + q * .07), c, both=True) for q in (-1, 1)]; m.quad((x + a, b, z - .07), (x + d, e, z - .07), (x + d, e, z + .07), (x + a, b, z + .07), SNOW, both=True); m.quad((x + a * 1.04, b + .05, z - .1), (x + d * 1.04, e + .05, z - .1), (x + d * 1.04, e + .05, z + .1), (x + a * 1.04, b + .05, z + .1), SNOW, both=True)
        lean = R.uniform(-.06, .06); m.V[k0:] = [np.array([v[0] + lean * v[1], v[1], v[2] + lean * .5 * v[1]]) for v in m.V[k0:]]
        if i in (1, 4, 7): m.box(x + .1, .02, z - .42, .16, .22, .16, '#ffcf8a', glow=.9); m.box(x + .1, .24, z - .42, .2, .04, .2, IRON)
    return m.shade(.8, .75)
A['cy_stones'] = two(stones); SEEN['cy_stones'] = 170; FOOT['cy_stones'] = .3; GLOW['cy_stones'] = [6, '#ffc27a', .55]
def lychgate(far):      # two posts, a small steep roof, a lantern under it, half-open gates
    m = M(431); wd = '#5b4332'; [m.box(x, 0, z, .2, 2.5, .2, wd) for x in (-1.25, 1.25) for z in (-.55, .55)]; [m.box(0, 2.42, z, 2.9, .16, .16, wd) for z in (-.55, .55)]
    for q in (-1, 1): a, b, c, d = (-1.75, 2.45, q * 1.05), (1.75, 2.45, q * 1.05), (1.75, 3.65, 0), (-1.75, 3.65, 0); m.quad(a, b, c, d, '#4a3a30', both=True); up = lambda p: (p[0], p[1] + .13, p[2]); m.quad(*map(up, (a, b, c, d)), SNOW, both=True); m.quad(a, b, up(b), up(a), SNOW, both=True)
    for x in (-1.5, 1.5): m.add([(x, 2.55, -.9), (x, 2.55, .9), (x, 3.6, 0)], [(np.sign(x), 0, 0)] * 3, rgb(wd), [0, 1, 2, 0, 2, 1])
    m.box(0, 2.02, 0, .2, .3, .2, '#ffd9a0', glow=1); m.box(0, 2.32, 0, .26, .05, .26, IRON); [m.box(q * (1.15 - .3), .15, -.55 - .3, .06, .06, .06, IRON) for q in (-1, 1)]
    for q in (-1, 1): [m.box(q * (1.12 - t * .25), .12, -.6 - t * .95, .04, 1.05, .04, IRON) for t in np.linspace(0, 1, 7 if not far else 4)]; [m.rod((q * 1.12, y, -.6), (q * .87, y, -1.55), .025, .025, 4, IRON) for y in (.25, 1.08)]
    m.ring(0, 2.95, -1.02, .3, .08, 14 if not far else 7, GREEN, lump=.3); return m
A['cy_gate'] = two(lychgate); SEEN['cy_gate'] = 220; FOOT['cy_gate'] = 0; GLOW['cy_gate'] = [7, '#ffd9a0', .9]


# ---- a playground under snow: swings, a slide, a climbing dome
def swings(far):
    m = M(440); c = '#b8302a'; s = 7 if not far else 4
    for x in (-2.1, 2.1): [m.rod((x, 0, z), (x, 2.5, 0), .05, .05, s, c) for z in (-1, 1)]
    m.rod((-2.2, 2.5, 0), (2.2, 2.5, 0), .055, .055, s, c); m.box(0, 2.54, 0, 4.3, .05, .1, SNOW)
    for x, a in ((-.95, .1), (.95, -.16)): z = 2.0 * np.sin(a); y = 2.5 - 2.0 * np.cos(a); [m.rod((x + e, 2.5, 0), (x + e, y, z), .012, .012, 3, '#8d959c') for e in (-.22, .22)]; m.box(x, y - .03, z, .5, .05, .24, '#2c5a8c', snow=.06)
    return m
def slide(far):
    m = M(441); c = '#2c6a9a'; [m.box(x, 0, z, .08, 2.6 if z > .9 else 1.7, .08, '#c9902c') for x in (-.45, .45) for z in (1.0, 1.9)]; m.box(0, 1.62, 1.45, 1.0, .08, 1.0, '#c9902c', snow=.09); [m.box(0, y, 2.05 + (1.6 - y) * .32, .8, .06, .1, '#c9902c', snow=.02) for y in (.3, .65, 1.0, 1.35)]; [m.rod((x, 0, 2.6), (x, 1.68, 1.95), .035, .035, 4, '#c9902c') for x in (-.42, .42)]
    Z = [(1.0, 1.66), (.5, 1.45), (-.9, .62), (-1.8, .24), (-2.4, .2)]
    for (a, b), (d, e) in zip(Z, Z[1:]): m.quad((-.36, b, a), (.36, b, a), (.36, e, d), (-.36, e, d), c, 0, .5, both=True); m.quad((-.3, b + .05, a), (.3, b + .05, a), (.3, e + .05, d), (-.3, e + .05, d), SNOW, both=True); [m.quad((x, b - .02, a), (x, e - .02, d), (x, e + .24, d), (x, b + .24, a), c, 0, .5, both=True) for x in (-.37, .37)]
    for q in (-1, 1): m.quad((-.75, 2.45, 1.45 + q * .75), (.75, 2.45, 1.45 + q * .75), (.75, 3.15, 1.45), (-.75, 3.15, 1.45), SNOW, both=True)
    return m
def dome(far):
    m = M(442); R, n = 1.5, 10; pt = lambda j, i: np.array([np.cos((i + .5 * (j % 2)) / n * 6.283) * R * np.cos(j * .42), .02 + R * np.sin(j * .42), np.sin((i + .5 * (j % 2)) / n * 6.283) * R * np.cos(j * .42)])
    for j in range(3):
        for i in range(n): a = pt(j, i); [m.rod(a, b, .026, .026, 4 if not far else 3, '#d9a13a' if j % 2 else '#3f8a5a') for b in (pt(j + 1, i), pt(j + 1, i - 1 + 0 if j % 2 == 0 else i + 1)) + ((pt(j, i + 1),) if j else ())]
    m.lathe(0, 1.38, 0, [(.45, 0), (.2, .12), (.01, .14)], 9, SNOW); return m
for n, f in (('pl_swings', swings), ('pl_slide', slide), ('pl_dome', dome)): A[n] = two(f); SEEN[n] = 180; FOOT[n] = .35


# ---- the carriage's horse on its own legs, a red blanket, bells
def horse_body():
    B = Blob(.11); B.ball((0, 1.42, .1), (.33, .36, .74)).ball((0, 1.46, .62), (.35, .37, .36)).ball((0, 1.42, -.52), (.31, .38, .34)).limb([(0, 1.62, -.62, .25), (0, 1.98, -.98, .17), (0, 2.18, -1.1, .14)]).ball((0, 2.16, -1.2), (.12, .15, .2)).limb([(0, 2.1, -1.26, .11), (0, 1.84, -1.52, .075)]).ball((0, 1.8, -1.55), (.075, .08, .09))
    B.both(lambda q: B.limb([(q * .16, 1.3, -.6, .14), (q * .16, .72, -.62, .07), (q * .16, .1, -.6 + q * .1, .055)]).limb([(q * .17, 1.36, .66, .2), (q * .17, .8, .82, .085), (q * .17, .1, .72 - q * .08, .06)]).ball((q * .07, 2.38, -1.12), (.035, .09, .04))); return B
def horse(far):
    m = put(M(450), horse_body().mesh(.085 if not far else .16), ['#6b4128'], 0, .45); s = 9 if not far else 5
    for k, v in enumerate(m.V):      # its blanket, gold at the hem
        if abs(v[2] - .16) < .47 and v[1] > 1.16: m.C[k] = rgb('#c9973a' if v[1] < 1.25 or abs(v[2] - .16) > .41 else '#8f1a22')
    for i in range(8 if not far else 4): t = i / (7 if not far else 3); m.ball(0, 2.36 - t * .62, -1.02 + t * .46, .085, '#1f1714', 6, sy=1.2)
    m.lathe(0, .62, 1.06, [(.03, 0), (.09, .2), (.08, .7), (.03, .95)], s, '#1f1714'); [m.lathe(x, 0, z, [(.085, 0), (.06, .12)], s, '#1d1714') for x, z in ((-.16, -.7), (.16, -.5), (-.17, .8), (.17, .64))]
    m.ring(0, 1.62, -.66, .3, .05, 16 if not far else 8, '#8f1a22', axis=(0, .72, -.69)); [m.ball(.3 * np.cos(a), 1.62 + .3 * np.sin(a) * .69, -.66 + .3 * np.sin(a) * .72 - .05, .035, GOLD, 6, .2, .9) for a in np.linspace(3.4, 6.0, 7)]
    for x in (-.36, .36): m.rod((x, 1.32, -.75), (x, 1.12, 1.75), .028, .028, 5, '#3a2418')
    for q in (-1, 1): m.ball(q * .1, 2.2, -1.28, .025, '#101216', 5)
    return m
A['horse_on'] = two(horse); SEEN['horse_on'] = 230; FOOT['horse_on'] = .5


def main():
    A['br_pier'] = two(pier(3.6, 1.3, 2.3)); SEEN['br_pier'] = 280; FOOT['br_pier'] = 0
    out = P('models/pittsburgh/streets.json'); json.dump({'format': 'street-kit-2', 'note': "Signs, piers, quiet corners: tools/pghoakland/street_kit.py", 'assets': A, 'strings': STRINGS, 'glow': GLOW, 'reach': SEEN, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in A.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles')
    b = open(out, 'rb').read(); print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, mtime=0)) // 1024, 'KB gzipped')


if __name__ == '__main__': main()
