#!/usr/bin/env python3
"""[pico de águila treatment, 23 Dec 2026] Pico de Águila's own models (y up, the front −z; three levels each), and the few of the region's it borrows, in one file:
the eagle on its rock over the finish, arches of guadua (the valley's giant bamboo) with their boards, thatched shelters, the lookout, what a Sunday on the Río Pance needs, garden walls and a gatehouse, club bicycles, pennants.
  python3 tools/picodeaguila/kit.py      → models/picodeaguila/domingo.json"""
import gzip, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M as Base, ROOT, SCALE, rgb
GUADUA, GUADUA2, NODE, THATCH, THATCH2, WHITE, TILE, ROCK, ROCK2, WOOD, DARK = '#b99a55', '#a5894a', '#7d6636', '#a48a58', '#8a7246', '#eee8da', '#a8593a', '#77766c', '#8b887c', '#6b4c33', '#2a2522'
FLAG = ('#f4c81a', '#1d3f9a', '#c8202c'); FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


class M(Base):
    def cane(s, a, b, r=.07, seed=0):
        """A pole of guadua: straw-coloured, a dark ring at each joint."""
        a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); n = max(1, int(L / .55)) if s.l == 0 else 1; seg = (7, 5, 4)[s.l]; prof = [(r, 0, GUADUA)]
        for i in range(1, n): y = L * i / n; c = (GUADUA, GUADUA2)[(i + seed) % 2]; prof += [(r, y - .03, c), (r * 1.13, y, NODE), (r, y + .03, c)]
        s.lathe(*a, prof + [(r * .97, L, GUADUA2)], seg, GUADUA, axis=b - a)
    def frustum(s, x, y, z, r0, r1, h, col, seg=12, wob=0):
        s.lathe(x, y, z, [(r0, 0), (r1, h), (1e-3, h)], seg if s.l == 0 else max(5, seg // 2), col)
    def cone(s, x, y, z, r, h, seg=14):
        """A roof of palm thatch: shaggy courses, one over another."""
        n = (5, 3, 1)[s.l]; q = (seg, 9, 6)[s.l]
        for i in range(n): a, b = i / n, (i + 1) / n; s.lathe(x, y + h * a, z, [(r * (1 - a) + .05, -.12), (r * (1 - a) + .02, .02), (max(.03, r * (1 - b)), h / n)], q, (THATCH, THATCH2)[i % 2])
        s.lathe(x, y - .10, z, [(r - .3, 0), (.05, h * .92)], q, '#5b4a30')
    def gable(s, x0, x1, z0, z1, y0, y1, col=THATCH, col2=THATCH2):
        """Two shaggy slopes over a ridge along x."""
        n = (4, 2, 1)[s.l]; zm = (z0 + z1) / 2
        for z in (z0, z1): s.quad((x0 + .03, y0 - .07, z), (x1 - .03, y0 - .07, z), (x1 - .03, y1 - .07, zm), (x0 + .03, y1 - .07, zm), rgb(col2) * .62, both=True)
        for q, z in ((0, z0), (1, z1)):
            for i in range(n):
                a, b = max(-.02, i / n - .05), (i + 1) / n; P = lambda k, x: (x, y0 + (y1 - y0) * k, z + (zm - z) * k); up = .05; c = (col, col2)[i % 2]
                p = [P(a, x0), P(a, x1), P(b, x1), P(b, x0)]; p = [(v[0], v[1] + (up if j < 2 else 0), v[2]) for j, v in enumerate(p)]; s.quad(*(p if q else p[::-1]), rgb(c), both=True)
    def words(s, text, y, h, wide, col, z=.09, both=True, x=0):
        """Painted letters standing a finger off a board: runs of a drawn line of text."""
        res = (26, 18, 0)[s.l]
        if not res: return
        f = ImageFont.truetype(FONT, res); w = int(f.getlength(text)) + 4; im = Image.new('L', (w, int(res * 1.35)), 0); ImageDraw.Draw(im).text((2, 0), text, font=f, fill=255); a = np.array(im) > 110; ys = np.nonzero(a.any(1))[0]; a = a[ys[0]:ys[-1] + 1]; H, W_ = a.shape; k = min(h / H, wide / W_)
        for j in range(H):
            i = 0
            while i < W_:
                if not a[j, i]: i += 1; continue
                e = i
                while e < W_ and a[j, e]: e += 1
                y0, y1 = y + (H / 2 - j - 1) * k, y + (H / 2 - j) * k; u, v = (i - W_ / 2) * k, (e - W_ / 2) * k
                s.quad((x - u, y0, -z), (x - v, y0, -z), (x - v, y1, -z), (x - u, y1, -z), rgb(col), both=False)      # (read from the front, −z: its left is +x)
                if both: s.quad((x + u, y0, z), (x + v, y0, z), (x + v, y1, z), (x + u, y1, z), rgb(col))
                i = e
    def rock(s, x, y, z, a, b, c, col=ROCK, seed=0):
        s.solid(lambda u, v: (lambda t, p: (x + a * math.sin(p) * math.cos(t) * (1 + .10 * math.sin(3 * t + seed) + .06 * math.sin(5 * t + 2 * seed)), y + b * (1 - math.cos(p)) / 2 * (1 + .06 * math.sin(2 * t + seed)), z + c * math.sin(p) * math.sin(t) * (1 + .08 * math.sin(2 * t + seed * 1.7))))(u * 6.28318, .25 + v * 2.75), 14, 8, col, .05, seed)


# ------------------------------------------------------------------------------------------------ the eagle
BROWN, BROWN2, LIGHT, GOLD = '#4a3423', '#5e4430', '#8a6a48', '#d9a42c'


def feather(m, a, d, L, w, col, up=(0, 0, 1)):
    """One long feather from a along d: a thin blade, broad past its middle."""
    a, d = np.array(a, float), np.array(d, float); d /= np.linalg.norm(d); q = np.cross(d, up); q /= np.linalg.norm(q) + 1e-9; n = np.cross(q, d) * .035
    p = [a - q * w * .35, a + d * L * .62 - q * w * .5, a + d * L, a + d * L * .62 + q * w * .5, a + q * w * .35]; c = rgb(col)
    for k in (1, -1): f = [v + n * k for v in p]; m.quad(f[0], f[1], f[3], f[4], c * (1 if k > 0 else .85), both=True); m.quad(f[1], f[2], f[2] + n * .01, f[3], c * .82, both=True)


def eagle(m):
    # its rock, with a plinth's lettering of its own: none; two boulders and moss
    m.rock(0, -1.2, .2, 2.7, 3.3, 2.1, ROCK, 1); m.rock(-1.7, -1.2, -.7, 1.5, 2.2, 1.3, ROCK2, 4); m.rock(1.9, -1.1, .3, 1.3, 1.8, 1.2, '#6d6c62', 7)
    y = 2.0; spine = lambda v: np.array([0, y + .2 + 3.5 * v, .75 - 1.35 * v + .35 * math.sin(v * 3.1)])
    # the body: leaning forward, deep in the chest, feathered darker down the back
    rx = lambda v: .22 + .86 * math.sin(max(0, min(1, v * .93 + .04)) * 3.14159) ** .75
    m.solid(lambda u, v: (lambda p, r: (p[0] + r * math.cos(u * 6.28318), p[1], p[2] + r * 1.12 * math.sin(u * 6.28318)))(spine(v), rx(v)), 20, 14, BROWN, .10, 2)
    if m.l < 2:
        for i in range(5):
            for j in range(9 if m.l == 0 else 5): t = -1.1 + 2.2 * j / (8 if m.l == 0 else 4); v = .30 + i * .13; p = spine(v); r = rx(v) * 1.03; feather(m, (p[0] + r * math.sin(t), p[1] + .25, p[2] - r * 1.12 * math.cos(t)), (math.sin(t) * .12, -1, -.05), .62, .34, (BROWN2, LIGHT)[(i + j) % 3 == 0], (math.sin(t), 0, -math.cos(t)))
    # neck and head, golden at the nape; the beak, hooked
    h = np.array([0, y + 4.05, -.85]); m.solid(lambda u, v: (.52 * math.sin(.35 + v * 2.6) * math.cos(u * 6.28318), h[1] - .55 + 1.15 * v, h[2] + .15 - .25 * v + .58 * math.sin(.35 + v * 2.6) * math.sin(u * 6.28318)), 16, 9, LIGHT, .08, 5)
    m.solid(lambda u, v: ((1 - .92 * v) * .19 * math.cos(u * 6.28318), h[1] + .10 - .40 * v ** 2.4 + (1 - .92 * v) * .20 * math.sin(u * 6.28318), h[2] - .36 - .60 * v + .12 * v ** 3), 9, 7, GOLD, .04, 3)
    for q in (-1, 1): m.ball(q * .33, h[1] + .24, h[2] - .33, .085, '#1a1412', 6); m.quad((q * .40, h[1] + .40, h[2] - .10), (q * .20, h[1] + .33, h[2] - .56), (q * .20, h[1] + .38, h[2] - .56), (q * .40, h[1] + .47, h[2] - .10), rgb(BROWN), both=True)
    # legs and talons on the rock, the tail behind
    for q in (-1, 1):
        m.solid(lambda u, v, q=q: (q * .48 + (.40 - .20 * v) * math.cos(u * 6.28318), y + 1.35 - 1.05 * v, .25 - .25 * v + (.42 - .22 * v) * math.sin(u * 6.28318)), 10, 5, BROWN2, .08, 6)
        for k in (-1, 0, 1): m.rod((q * .48, y + .28, 0), (q * .48 + k * .24, y + .02, -.52), .10, .05, 6, GOLD)
    for k in range(7 if m.l < 2 else 4): t = (k - 3) / 3 if m.l < 2 else (k - 1.5) / 1.5; feather(m, (t * .28, y + .75, 1.05), (t * .38, -.62, .95), 2.15, .46, (BROWN, BROWN2)[k % 2], (0, 1, .4))
    # the wings, lifted: an arm from shoulder to wrist, long fingers beyond it, two shorter rows over them
    for q in (-1, 1):
        A = [np.array(p, float) for p in ((q * .72, y + 3.35, -.05), (q * 2.2, y + 5.05, .35), (q * 3.75, y + 5.75, .10), (q * 4.3, y + 6.0, -.05))]
        for a, b, r0, r1 in zip(A, A[1:], (.46, .33, .22), (.33, .22, .12)): m.rod(a, b, r0, r1, (9, 6, 4)[m.l], BROWN2)
        n = (9, 6, 4)[m.l]
        for k in range(n): t = k / (n - 1); a = A[2] + (A[3] - A[2]) * (1 - t); ang = 1.18 - t * 1.95; feather(m, a, (q * math.cos(ang), math.sin(ang), .10 + .05 * k), 3.1 - .75 * abs(t - .35), .46 * 9 / (n + 0) if n < 9 else .46, (BROWN, '#3b2a1d')[k % 2])
        for (a, b), n0, L in (((A[1], A[2]), 8, 2.35), ((A[0], A[1]), 6, 2.0)):
            c = (n0, n0 // 2 + 1, 3)[m.l]
            for k in range(c): t = (k + .5) / c; p = a + (b - a) * t; feather(m, p, (q * (.42 - .30 * (1 - t)), -.95, .22), L, .50 * n0 / c, (BROWN2, BROWN)[k % 2])
        if m.l < 2:
            for (a, b), n0, L in (((A[2], A[3]), 4, 1.3), ((A[1], A[2]), 7, 1.15), ((A[0], A[1]), 6, 1.0)):
                for k in range(n0): t = (k + .5) / n0; p = a + (b - a) * t + np.array([0, .06, -.16]); feather(m, p, (q * .40, -.85, .04), L, .46, (LIGHT, '#74573a')[k % 2])


# ------------------------------------------------------------------------------------------------ guadua: arches, shelters, the lookout
def arch(text, sub=None, board='#1f5a3c', ink='#f6e9c4', wide=5.6, flags=True):
    def f(m):
        for q in (-1, 1):
            for dx, dz in ((0, 0), (.62, 0), (.31, .45)): m.cane((q * (wide + dx), -1.4, dz), (q * (wide + dx * .8), 6.9, dz * .5), .085, int(dx * 9))
            for y in (.9, 2.4, 3.9): m.cane((q * wide, y, 0), (q * (wide + .55), y + 1.3, 0), .05); m.cane((q * wide, y + 1.3, 0), (q * (wide + .31), y, .42), .05)
            m.cane((q * wide, 3.9, 0), (q * (wide - 1.7), 5.55, 0), .07); m.lathe(q * (wide + .3), -.2, .15, [(.75, -1.0), (.70, .55), (.55, .62)], (10, 7, 5)[m.l], ROCK2)
        for y in (5.55, 6.75): m.cane((-wide - .5, y, 0), (wide + .5, y, 0), .085)
        n = (12, 8, 4)[m.l]
        for i in range(n):
            x0, x1 = -wide + 2 * wide * i / n, -wide + 2 * wide * (i + 1) / n
            if min(abs(x0), abs(x1)) > wide * .80 or m.l == 2: m.cane((x0, 5.55 if i % 2 else 6.75, .10), (x1, 6.75 if i % 2 else 5.55, .10), .045)
        m.gable(-wide - .9, wide + .9, -.95, .95, 6.82, 7.75)
        w = wide * 1.7; m.box(0, 5.50, 0, w, 1.32, .14, board)
        for y in (5.5, 6.72): m.box(0, y, 0, w + .12, .10, .20, WOOD)
        m.words(text, 6.32 if sub else 6.16, .62 if sub else .78, w - .5, ink, z=.13)
        if sub: m.words(sub, 5.80, .34, w - .8, '#f4c81a', z=.13)
        if flags and m.l < 2:
            for q in (-1, 1): flagpole(m, q * (wide + .3), 7.2, .1, 2.6, .9)
    return f


def flagpole(m, x, y, z, H, w):
    m.rod((x, y, z), (x, y + H, z), .035, .025, 5, '#d8d8d2'); n = (6, 3, 2)[min(2, m.l)]; h = w * .66
    for i in range(n):
        a, b = i / n, (i + 1) / n; za, zb = z + .10 * math.sin(a * 5.2) * a, z + .10 * math.sin(b * 5.2) * b
        for t0, t1, c in ((.5, 1, FLAG[0]), (.25, .5, FLAG[1]), (0, .25, FLAG[2])): m.quad((x + a * w, y + H - h + h * t0, za), (x + b * w, y + H - h + h * t0, zb), (x + b * w, y + H - h + h * t1, zb), (x + a * w, y + H - h + h * t1, za), rgb(c), both=True)


def table(m, x, z, w=1.9, col=WOOD):
    m.box(x, .70, z, w, .07, .8, col)
    for q in (-1, 1): m.box(x, .42, z + q * .72, w, .06, .30, col); m.cane((x + q * w * .36, -.3, z - .75), (x + q * w * .36, .72, z), .045); m.cane((x + q * w * .36, -.3, z + .75), (x + q * w * .36, .72, z), .045)


def kiosk(m):      # a round thatched shelter, its table and benches
    n = 6
    for k in range(n): a = (k + .5) / n * 6.28318; m.cane((2.35 * math.cos(a), -1.0, 2.35 * math.sin(a)), (2.25 * math.cos(a), 2.55, 2.25 * math.sin(a)), .08, k)
    m.frustum(0, -2.6, 0, 3.0, 2.7, 2.7, '#a08a70', 16); m.cone(0, 2.45, 0, 3.35, 2.2, 18); m.box(0, .72, 0, 1.7, .08, 1.2, WOOD); m.cane((0, .1, 0), (0, .75, 0), .10)
    for q in (-1, 1): m.box(0, .5, q * 1.05, 1.8, .07, .34, WOOD); m.box(-.6, .1, q * 1.05, .1, .42, .3, WOOD); m.box(.6, .1, q * 1.05, .1, .42, .3, WOOD)
    if m.l == 0:
        for x, z, c in ((-.4, .2, '#d8522c'), (.3, -.25, '#e9e4d8'), (.55, .3, '#3f8a4c'), (-.1, -.1, '#e9e4d8')): m.frustum(x, .80, z, .09, .10, .12, c, 8)


def fonda(sign, board, wall, roof=(THATCH, THATCH2)):
  def f(m):      # an open eating house under one long roof: a counter with pots, tables, a board
    X, Z = 5.6, 3.1; m.box(0, -1.3, 0, 2 * X + .8, 1.42, 2 * Z + .8, '#9c8468')
    for x in (-X, -X / 3, X / 3, X):
        for z in (-Z, Z): m.cane((x, .1, z), (x, 2.75, z), .09, int(x)); m.cane((x, 1.9, z), (x, 2.75, z - math.copysign(.8, z)), .05)
    for z in (-Z, Z): m.cane((-X - .6, 2.75, z), (X + .6, 2.75, z), .08)
    m.gable(-X - 1.0, X + 1.0, -Z - 1.0, Z + 1.0, 2.45, 5.0, *roof)
    for x in (-X - .3, X + .3): m.quad((x, 2.8, -Z), (x, 2.8, Z), (x, 4.75, .05), (x, 4.75, -.05), rgb('#b08d52'), both=True)
    m.box(0, .1, Z - .35, 2 * X, 2.1, .14, wall); m.box(-2.6, .12, 1.7, 4.6, .95, .7, '#2f6f86'); m.box(-2.6, 1.05, 1.7, 4.8, .07, .85, WOOD)
    for i, x in enumerate((-4.2, -3.3, -2.4, -1.5)): m.frustum(x, 1.12, 1.75, .26, .28, .30, ('#8d9296', '#6d7074', '#b6bbbd', '#54585c')[i], 10)
    for x, z in ((-3.7, -1.4), (-.7, -1.4), (2.4, -1.4), (3.8, .9)): table(m, x, z)
    m.box(0, 2.42, -Z - 1.12, 4.8, .62, .08, board); m.words(sign, 2.73, .32, 4.4, '#fbeec8', z=Z + 1.18, both=False)
    if m.l == 0:
        for i in range(9): x = -X + .6 + i * 1.3; m.frustum(x, 2.35, -Z, .14, .17, .20, TILE, 7); m.ball(x, 2.62, -Z, .22, ('#4d7a38', '#c8456a', '#5f8a3c')[i % 3], 7)


  return f


def lookout(m):      # a deck of guadua out over the slope, a rail, two posts of thatch, a bench
    X, Z = 6.0, 3.2; m.box(0, -.02, 0, 2 * X, .14, 2 * Z, '#94733f')
    if m.l == 0:
        for i in range(24): m.box(-X + .25 + i * .5, .115, 0, .44, .03, 2 * Z, ('#a5834a', '#96753f', '#ad8c52')[i % 3])
    for x in np.linspace(-X + .2, X - .2, 5):
        for z in (-Z + .2, 0, Z - .2): m.cane((x, -4.6, z), (x, 0, z), .10)
        m.cane((x, 0, Z - .12), (x, 1.12, Z - .12), .06); m.cane((x, -3.0, Z - .2), (x, 0, 0), .06)
    for q in (-1, 1): m.cane((q * (X - .12), 0, -Z + .4), (q * (X - .12), 1.12, -Z + .4), .06); [m.cane((q * (X - .12), y, -Z + .4), (q * (X - .12), y, Z - .12), .045) for y in (.55, 1.08)]
    for y in (.38, .73, 1.08): m.cane((-X + .1, y, Z - .12), (X - .1, y, Z - .12), .05)
    m.box(-3.2, .12, Z - .9, 2.6, .40, .42, WOOD); m.box(2.9, .12, Z - .9, 2.6, .40, .42, WOOD)


# ------------------------------------------------------------------------------------------------ a Sunday at the river
def boulders(m):
    for i, (x, z, a, b, c) in enumerate(((0, 0, 1.6, 1.5, 1.2), (2.4, .8, 1.0, 1.0, .9), (-2.3, .5, 1.2, 1.1, 1.0), (1.0, -1.7, .8, .75, .7), (-1.1, -1.8, .6, .5, .55), (3.6, -.7, .6, .5, .5), (-3.7, -.8, .7, .7, .6))[:(7, 7, 4)[m.l]]): m.rock(x, -.55, z, a, b + .4, c, (ROCK2, '#9a968a', ROCK)[i % 3], i * 1.3)
def pot(m):      # a great pot on its stones, the fire under it, logs to sit on, on a trodden floor
    m.frustum(0, -2.6, 0, 3.4, 2.9, 2.62, '#8a7458', 18)
    for k in range(3): a = k / 3 * 6.283; m.rock(.42 * math.cos(a), -.15, .42 * math.sin(a), .22, .42, .2, '#5f5c55', k)
    for k in range(5): a = k * 1.26; m.rod((.8 * math.cos(a), .05, .8 * math.sin(a)), (.12 * math.cos(a), .16, .12 * math.sin(a)), .05, .04, 5, '#4a3526')
    m.lathe(0, .30, 0, [(.02, 0), (.36, .02), (.44, .22), (.42, .50), (.46, .53), (.40, .52), (.38, .42)], (14, 9, 6)[m.l], '#3d4044'); m.lathe(0, .72, 0, [(.40, 0), (.01, .01)], 10, '#d2a63c')
    if m.l < 2: m.rod((.1, .7, 0), (.45, 1.35, .15), .02, .02, 4, WOOD)
    for a in (.4, 2.6, 4.4): c, s_ = math.cos(a), math.sin(a); m.lathe(1.9 * c - .8 * s_, .14, 1.9 * s_ + .8 * c, [(.01, 0), (.19, .01), (.18, 1.6), (.01, 1.61)], 8, '#7a5b3e', axis=(s_, 0, -c))
def tubes(m):      # tyre tubes to let, a hand-painted board
    for i, (x, z) in enumerate(((-1.2, 0), (0, .1), (1.2, 0))):
        for k in range((4, 3, 2)[m.l]): m.ring(x, .14 + k * .27, z, .42, .15, (16, 10, 7)[m.l], '#24262a' if (i + k) % 3 else '#2f6fa8', axis=(0, 1, .02), sides=(7, 5, 4)[m.l])
    for q in (-1, 1): m.cane((q * 1.1, -.4, .7), (q * 1.1, 2.0, .7), .05)
    m.box(0, 1.2, .62, 2.4, .75, .06, '#f3ead2'); m.words('NEUMÁTICOS', 1.58, .34, 2.1, '#1d5a8a', z=-.575, both=False)
def kites(m):      # kites for sale: a rack of them, tails hanging
    for q in (-1, 1): m.cane((q * 1.7, -.5, 0), (q * 1.7, 2.5, 0), .05)
    for y in (1.2, 2.4): m.cane((-1.8, y, 0), (1.8, y, 0), .04)
    C = ('#d8322a', '#f4c81a', '#2f7fc0', '#3f9a4a', '#e8722c', '#a03f90', '#f4f1e8')
    for i, (x, y) in enumerate(((-1.25, 1.95), (-.42, 2.0), (.42, 1.95), (1.25, 2.0), (-.85, .85), (0, .8), (.85, .85))):
        k = .42; p = [(x, y + k, -.08), (x + k * .72, y + k * .15, -.10), (x, y - k, -.08), (x - k * .72, y + k * .15, -.10)]; c, d = rgb(C[i]), rgb(C[(i + 3) % 7]); mid = (x, y + k * .15, -.12)
        for a, b, cc in ((0, 1, c), (1, 2, d), (2, 3, c), (3, 0, d)): m.add([p[a], p[b], mid, p[b], p[a], mid], [(0, 0, -1)] * 3 + [(0, 0, 1)] * 3, cc, [0, 1, 2, 3, 4, 5])
        if m.l == 0: [m.box(x + .04 * math.sin(j * 1.7), y - k - .16 - j * .16, -.08, .09, .05, .02, C[(i + j) % 7]) for j in range(5)]
def hammock(m):
    for q in (-1, 1): m.cane((q * 1.9, -.6, 0), (q * 1.75, 1.9, 0), .075)
    n = (10, 6, 4)[m.l]; Y = lambda t: 1.55 - .95 * (1 - (2 * t - 1) ** 2); W_ = lambda t: .10 + .52 * math.sin(max(.02, min(.98, t)) * 3.14159) ** .6
    for i in range(n): a, b = i / n, (i + 1) / n; xa, xb = -1.75 + 3.5 * a, -1.75 + 3.5 * b; m.quad((xa, Y(a), -W_(a)), (xb, Y(b), -W_(b)), (xb, Y(b), W_(b)), (xa, Y(a), W_(a)), rgb(('#c8432c', '#f0dfb0', '#2f6f86')[i % 3]), both=True)
def footbridge(m):      # a hanging bridge over the river: 30 m between its posts, planks, ropes
    L = 15.; sag = lambda x, k=1.: -k * (1 - (x / L) ** 2); n = (30, 14, 6)[m.l]
    for i in range(n): a, b = -L + 2 * L * i / n, -L + 2 * L * (i + (.86 if m.l == 0 else 1)) / n; m.quad((a, sag(a), .7), (b, sag(b), .7), (b, sag(b), -.7), (a, sag(a), -.7), rgb(('#8f6f45', '#7d5f3a', '#9a7a4c')[i % 3]), both=True)
    for q in (-.75, .75):
        c = (12, 6, 3)[m.l]
        for i in range(c): a, b = -L + 2 * L * i / c, -L + 2 * L * (i + 1) / c; m.rod((a, 2.5 + sag(a, 1.5), q), (b, 2.5 + sag(b, 1.5), q), .04, .04, 4, '#4b4038'); (m.rod((a, sag(a), q), (a, 2.5 + sag(a, 1.5), q), .02, .02, 3, '#4b4038') if m.l < 2 else None)
        for x in (-L, L): m.cane((x, -4, q), (x, 3.2, q), .14); m.rod((x, 2.5, q), (x + math.copysign(3.2, x), -.4, q), .03, .03, 4, '#4b4038')
    for x in (-L, L): m.cane((x, 3.0, -1), (x, 3.0, 1), .08)


# ------------------------------------------------------------------------------------------------ Alto Pance's gardens, the club
def gardenwall(paint, flower):
    def f(m):      # 8 m of a garden's wall: rendered, a cap of tiles, bougainvillea over it
        m.box(0, -1.6, 0, 8.02, 3.75, .26, paint); m.box(0, -1.6, 0, 8.03, 1.95, .36, '#8f8172'); n = (20, 8, 1)[m.l]
        for i in range(n): x = -4 + 8 * (i + .5) / n; m.quad((x - 4 / n, 2.12, -.32), (x + 4 / n, 2.12, -.32), (x + 4 / n, 2.36, 0), (x - 4 / n, 2.36, 0), rgb(TILE) * (.9 + .2 * (i % 2)), both=True); m.quad((x + 4 / n, 2.12, .32), (x - 4 / n, 2.12, .32), (x - 4 / n, 2.36, 0), (x + 4 / n, 2.36, 0), rgb(TILE) * (.86 + .2 * (i % 2)), both=True)
        R = np.random.default_rng(5)
        dark = rgb(flower) * .7; dark = '#%02x%02x%02x' % tuple(int(v) for v in dark)
        for i in range((40, 14, 6)[m.l]): x = R.uniform(-3.9, 3.9); d = .5 + .5 * math.sin(x * 1.3 + 1); (m.ball(x, 2.32 + R.uniform(-.75, .22) * d, -.12 - R.uniform(0, .26), R.uniform(.16, .34) * (1, 1.5, 2.1)[m.l], (flower, '#4c6f34', '#3f6230', '#55783a', dark)[i % 5], (6, 5, 5)[m.l], sy=.75) if d > .3 else None)
    return f
def hedge(m):      # 8 m of clipped hedge in flower
    R = np.random.default_rng(11); n = (18, 8, 0)[m.l]; m.box(0, -1.4, 0, 8.02, 2.9, .75, '#36552a')
    for i in range(n * (4 if m.l == 0 else 2)): x, y = -4 + 8 * R.random(), R.uniform(.1, 1.62); m.ball(x, y, R.choice((-.38, .0, .38)), R.uniform(.30, .46) * (1, 1.4, 1.9)[m.l], ('#3f6230', '#4c6f34', '#365528', '#5a7d3a')[i % 4], (6, 5, 5)[m.l], sy=.8)
    for i in range((22, 8, 0)[m.l]): m.ball(-4 + 8 * R.random(), R.uniform(.5, 1.8), -.66, .10, ('#e0503c', '#f2c12e', '#f4f1e8')[i % 3], 5)
def coffee(seed):
  def f(m):      # 10 m of a coffee row: uneven glossy bushes, one missing, one just planted, red with fruit here and there
    R = np.random.default_rng(seed); n = 8
    if m.l == 2:      # (seen from 400 m and more: five plain cones)
        for i in range(5): m.lathe(-4 + 2 * i, -.2, 0, [(.85, 0, '#23401f'), (.80, .9, '#2f5629'), (.02, 1.9, '#4c7a38')], 4, '#2f5629')
        return
    for i in range(n):
        x = -5 + 10 * (i + .5) / n + R.uniform(-.18, .18); z = R.uniform(-.16, .16); g = R.random(); q = (8, 6, 5)[m.l]
        if g < .10: continue
        k = .5 if g < .22 else R.uniform(.82, 1.18); r = .60 * k ** .7; h = 1.75 * k; c = ('#2d5128', '#35602c', '#294a26', '#3d6a31', '#446f33')[int(R.integers(5))]; T = R.uniform(-.12, .12, 2)
        m.lathe(x, -.35, z, [(.10, 0, '#5b4a30'), (r * .75, .30, '#23401f'), (r * 1.06, h * .40, c), (r * 1.0, h * .66, c), (r * .70, h * .88, '#46723a'), (.05, h, '#5b8a42')], q, c, axis=(T[0], 1, T[1]))
        if m.l == 0:
            for a in R.uniform(0, 6.28, 5): y = R.uniform(.45, .85) * h - .35; m.ball(x + r * .82 * math.cos(a), y, z + r * .82 * math.sin(a), r * R.uniform(.30, .44), ('#3d6a31', '#4c7a38', '#2d5128')[int(R.integers(3))], 6, sy=.8)
            for a in R.uniform(3.4, 6.0, 4): m.ball(x + r * 1.02 * math.cos(a), .35 + .5 * R.random(), z + r * 1.02 * math.sin(a), .06, ('#c8322a', '#8f1f1c', '#d8702c')[int(a) % 3], 4)
  return f
def heliconia(m):      # broad leaves in a clump, red and yellow bracts standing out of them
    R = np.random.default_rng(3)
    for i in range((13, 9, 6)[m.l]):
        a = i * 2.4 + R.uniform(-.3, .3); L = R.uniform(1.3, 2.3); o = R.uniform(.25, .7); w = R.uniform(.16, .24) * (1, 1.2, 1.7)[m.l]; c, s_ = math.cos(a), math.sin(a); q = [(.05, 0), (.35 * o, L * .55), (o, L * .92), (o * 1.75, L * .86)]; col = rgb(('#4d6a35', '#58763c', '#41602f', '#6a8446')[i % 4])
        for j, ww in zip(range(3), ((.3, .8), (.8, 1.), (1., .15))): (r0, y0), (r1, y1) = q[j], q[j + 1]; m.quad((r0 * c - w * ww[0] * s_, y0 - .2, r0 * s_ + w * ww[0] * c), (r1 * c - w * ww[1] * s_, y1 - .2, r1 * s_ + w * ww[1] * c), (r1 * c + w * ww[1] * s_, y1 - .2, r1 * s_ - w * ww[1] * c), (r0 * c + w * ww[0] * s_, y0 - .2, r0 * s_ - w * ww[0] * c), col * (.85 + .1 * j), both=True)
    for i in range((4, 3, 2)[m.l]):
        a = i * 1.9 + .7; x, z = .35 * math.cos(a), .35 * math.sin(a); m.rod((x, -.2, z), (x * 1.6, 1.5, z * 1.6), .02, .02, 4, '#4c8a3c')
        for j in range(4): y = 1.2 + j * .16; d = .16 * (1 - j * .15) * (1 if j % 2 else -1); m.quad((x * 1.55 - .03, y, z * 1.55), (x * 1.55 + .03, y, z * 1.55), (x * 1.55 + d, y + .13, z * 1.55 + d * .4), (x * 1.55 + d * .8, y + .05, z * 1.55 + d * .4), rgb(('#d8322a', '#e8722c')[j % 2]), both=True)
def gatehouse(m):      # the way into a walled estate: a small house, a roof over the drive, a barrier
    m.box(-3.4, -1.2, .2, 3.0, 4.1, 3.0, WHITE); m.box(-3.4, .7, -1.32, 1.9, 1.15, .08, '#33454e'); m.box(-3.4, -1.2, .2, 3.1, 1.75, 3.1, '#9a7a5a'); m.box(5.0, -1.2, .2, .8, 4.6, .8, WHITE)
    m.gable(-5.6, 6.2, -2.6, 3.0, 3.05, 4.7, TILE, '#97492f'); m.box(.3, 2.85, .2, 11.0, .22, 4.6, '#6e523a')
    n = (10, 5, 3)[m.l]; [m.box(-1.5 + 6.1 * (i + .5) / n, 1.0, -.9, 6.1 / n, .12, .10, ('#d8322a', '#f4f1e8')[i % 2]) for i in range(n)]; m.box(-1.6, -.3, -.9, .25, 1.5, .25, '#d8a22c')
def bicycle(m, x, z, yaw, col):
    c, s_ = math.cos(yaw), math.sin(yaw); T = lambda a, y, q=0: (x + a * c + q * s_, y, z - a * s_ + q * c); seg = (18, 10, 7)[m.l]
    for a in (-.5, .5): m.ring(*T(a, .34), .33, .018, seg, '#1d1f22', axis=(s_, 0, c), sides=(5, 4, 3)[m.l])
    J = {'bb': (-.08, .28), 'seat': (-.22, .80), 'head': (.36, .82), 'fork': (.5, .34), 'back': (-.5, .34)}
    for a, b in (('bb', 'seat'), ('seat', 'head'), ('bb', 'head'), ('head', 'fork'), ('bb', 'back'), ('seat', 'back')): m.rod(T(*J[a]), T(*J[b]), .022, .02, 5, col)
    m.box(*T(-.25, .90), .26, .05, .13, DARK, yaw); m.rod(T(.36, .82), T(.40, .96), .018, .018, 4, DARK); m.rod(T(.40, .96, -.2), T(.40, .96, .2), .016, .016, 4, DARK)
def bikes(m):      # the club's bicycles, leaning on a rail of guadua
    for q in (-1, 1): m.cane((q * 2.3, -.4, .28), (q * 2.3, .95, .28), .06)
    m.cane((-2.5, .92, .28), (2.5, .92, .28), .055)
    for i, col in enumerate(('#d8322a', '#1f5fa8', '#f0efe8', '#f4c81a', '#23262b')): bicycle(m, -1.9 + i * .95, -.05, .95, col)
def pennants(m):      # a line of small flags right across a road, 13 m, hung at 6 m
    n = (24, 24, 12)[m.l]; Y = lambda x: 6.3 - .75 * (1 - (x / 6.5) ** 2)
    for i in range(n):
        a, b = -6.5 + 13 * i / n, -6.5 + 13 * (i + 1) / n; m.rod((a, Y(a), 0), (b, Y(b), 0), .012, .012, 3, '#e8e4da'); x = (a + b) / 2; w = .19 * 24 / n; p = [(x - w, Y(x) - .01, 0), (x + w, Y(x) - .01, 0), (x, Y(x) - .52, .06 * math.sin(i))]
        m.add([*p, *p[::-1]], [(0, 0, -1)] * 3 + [(0, 0, 1)] * 3, rgb((*FLAG, '#f4f1e8', '#3f9a4a')[i % 5]), [0, 1, 2, 3, 4, 5])
    for q in (-1, 1): m.cane((q * 6.5, -1.2, 0), (q * 6.5, 6.4, 0), .06)
def mural(kind):
    def f(m):      # a painted end wall, 7.4 m wide: hills and a sun over the river; a fish; coffee on the hill
        W, H = 3.7, 5.2; z = -.12; sky, far, near, low = {'pance': ('#8fc7d8', '#4f8a86', '#2f6b48', '#2f7f9a'), 'rio': ('#f0c86a', '#d8803c', '#8a4a3c', '#1f6f8a'), 'cafe': ('#e9dcb8', '#7fa05a', '#3f6b34', '#8a4a30')}[kind]
        m.box(0, -6.5, 0, 2 * W + .3, H + 6.9, .16, '#e6dcc6'); P = lambda x, y, d=0: (x, y, z - d * 4.5); hills = lambda x, a, b, s: a + b * math.sin(x * .9 + s) + b * .5 * math.sin(x * 2.1 + s * 2); n = (26, 13, 6)[m.l]
        m.quad(P(W, .1), P(-W, .1), P(-W, H), P(W, H), rgb(sky)); R = 1.05; k = (20, 12, 8)[m.l]
        disc = lambda x, y, r, d, c, sy=1.: m.add([P(x, y, d), *[P(x + r * math.cos(i / k * 6.28318), y + r * sy * math.sin(i / k * 6.28318), d) for i in range(k)]], [(0, 0, -1)] * (k + 1), rgb(c), [t for i in range(k) for t in (0, (i + 1) % k + 1, i + 1)])
        disc(1.3, 3.75, R, .01, '#f4c81a' if kind != 'rio' else '#f4efe0')
        for d, c, a, b, s_ in ((.02, far, 2.7, .55, .4), (.03, near, 1.7, .40, 2.2), (.04, low, .85, .16, 4.)):
            for i in range(n): x0, x1 = W - 2 * W * i / n, W - 2 * W * (i + 1) / n; m.quad(P(x0, .1, d), P(x1, .1, d), P(x1, hills(x1, a, b, s_), d), P(x0, hills(x0, a, b, s_), d), rgb(c))
        if kind == 'pance':
            for q in (-1, 1): m.add([P(-1.2, 3.1, .06), P(-1.2 + q * .9, 3.75, .06), P(-1.2 + q * 2.0, 3.45, .06), P(-1.2 + q * .8, 3.3, .06)], [(0, 0, -1)] * 4, rgb('#3a2a20'), ([0, 1, 2, 0, 2, 3] if q < 0 else [0, 2, 1, 0, 3, 2]))
            disc(-1.2, 3.18, .26, .07, '#f2ede0')
        if kind == 'rio': disc(-.6, 1.75, 1.15, .06, '#e8e0cc', .42); m.add([P(.35, 1.75, .06), P(1.15, 2.3, .06), P(1.15, 1.2, .06)], [(0, 0, -1)] * 3, rgb('#e8e0cc'), [0, 1, 2]); disc(-1.25, 1.85, .09, .07, '#1a1a1a')
        if kind == 'cafe':
            for i in range(9): x, y = -2.9 + i * .72, 1.75 + .55 * math.sin(i * 2.3); disc(x, y, .20, .06, ('#c8322a', '#d8522c', '#7a1f1c')[i % 3]); disc(x + .22, y + .24, .24, .055, '#2f5a2c', .5)
    return f
def roadstone(m):      # the summit's stone, its height cut in it
    m.rock(0, -.6, 0, 1.55, 2.6, .55, ROCK2, 3); m.box(0, .62, -.50, 1.9, .86, .5, '#e9e2cf'); m.words('1662 m', 1.07, .40, 1.6, '#1f4a34', z=.82, both=False)


KIT = {'pa_aguila': eagle, 'pa_arco_cima': arch('PICO DE ÁGUILA', '1662 METROS'), 'pa_arco_pance': arch('PANCE', 'TIERRA DE RÍOS', board='#1f4f86'), 'pa_arco_salida': arch('DOMINGO DE RÍO', 'CALI – PICO DE ÁGUILA', board='#a8322a'),
       'pa_kiosco': kiosk, 'pa_fonda': fonda('SANCOCHO DE GALLINA', '#c8432c', '#e8d9b0'), 'pa_fondab': fonda('TRUCHA Y PATACÓN', '#1f5a86', '#cfe0dc', (TILE, '#97492f')), 'pa_mirador': lookout, 'pa_piedras': boulders, 'pa_olla': pot, 'pa_neumaticos': tubes, 'pa_cometas': kites, 'pa_hamaca': hammock, 'pa_puente': footbridge,
       'pa_muro': gardenwall('#efe6d2', '#c2407c'), 'pa_murob': gardenwall('#d9b27c', '#b83a78'), 'pa_porteria': gatehouse, 'pa_seto': hedge, 'pa_cafetal': coffee(4), 'pa_cafetalb': coffee(9), 'pa_cafetalc': coffee(23), 'pa_heliconia': heliconia, 'pa_bicis': bikes, 'pa_banderines': pennants, 'pa_mojon': roadstone, 'pa_mural_pance': mural('pance'), 'pa_mural_rio': mural('rio'), 'pa_mural_cafe': mural('cafe')}
BORROW = ('co_chiva', 'co_fonda', 'co_parador', 'co_finca', 'co_fincab', 'co_fincac', 'co_fruta', 'co_obleas', 'co_iglesiapadua', 'co_portadafinca', 'co_camioneta', 'co_bandera')


def main():
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:16}', *T)
    src = json.load(open(os.path.join(ROOT, 'models/colombia/letras.json'))); assert src.get('positionScale', 1) == SCALE, src.get('positionScale')
    for n in BORROW:
        for t in ('', '-lod1', '-lod2'):
            if n + t in src['assets']: A[n + t] = src['assets'][n + t]
    out = os.path.join(ROOT, 'models/picodeaguila/domingo.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Pico de Águila (23 Dec 2026) — tools/picodeaguila/kit.py; co_*: models/colombia/letras.json', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
