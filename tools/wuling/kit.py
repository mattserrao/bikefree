#!/usr/bin/env python3
"""Wuling Pass's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z), three levels each: the concrete houses, stalls and tea house of a Taiwanese mountain village, its temple gate and small temple,
the lodge with red roofs, the national park's station, a viewing deck, the summit's stone, the stone of 3,000 metres, a farmer's cable lift, kerb blocks in black and yellow, a pair of Mikado pheasants, lanterns over the street.
  python3 tools/wuling/kit.py      → models/wuling/wuling.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from castillo.small import blob, limb, tube
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'models/wuling/wuling.json')
FONT = ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 3)      # (only for building the kit: the letters are kept as faces)
GLASS, FRAME, STEEL, DARK, WARM = '#36454e', '#b9bdbb', '#c4c9ca', '#2a2522', '#e8b566'
TIN = {'green': '#4f7a5e', 'red': '#9a4438', 'blue': '#5b7d94'}


class M(M):
    def box(s, x, y, z, w, h, d, col, yaw=0, **o):      # (what stands over the rider's eye has an underside)
        super().box(x, y, z, w, h, d, col, yaw, **o)
        if y > 1.3 and s.l < 2 and max(w, d) > .5: c, n = math.cos(yaw), math.sin(yaw); T = lambda a, b: (x + a * c + b * n, y, z - a * n + b * c); s.quad(T(-w / 2, -d / 2), T(w / 2, -d / 2), T(w / 2, d / 2), T(-w / 2, d / 2), (rgb(col) if isinstance(col, str) else col) * .8)


def turn(m, i0, yaw=0., x=0., y=0., z=0.):
    """What was built since vertex i0, turned about the y axis and moved."""
    c, s = math.cos(yaw), math.sin(yaw)
    for i in range(i0, len(m.V)): a, b, d = m.V[i]; m.V[i] = np.array((a * c + d * s + x, b + y, -a * s + d * c + z)); a, b, d = m.N[i]; m.N[i] = np.array((a * c + d * s, b, -a * s + d * c))
def text(m, t, x, y, z, h, col, down=False):
    """Letters on a front (−z) at x, y (the middle) and z: rows of each letter's picture as flat faces, 4 cm before the board."""
    if m.l > 1: return
    from PIL import Image, ImageDraw, ImageFont
    n = 26 if m.l == 0 else 13; f = ImageFont.truetype(FONT[0], n, index=FONT[1]); k = h / n; N = len(t)
    for j, ch in enumerate(t):
        im = Image.new('L', (n + 4, n + 8), 0); ImageDraw.Draw(im).text((2, 0), ch, 255, font=f); a = np.array(im) > 110; ys, xs = np.nonzero(a)
        if not len(ys): continue
        cy = (ys.min() + ys.max() + 1) / 2; cx = (xs.min() + xs.max() + 1) / 2; ox, oy = (0, ((N - 1) / 2 - j) * h * 1.12) if down else (((N - 1) / 2 - j) * h * (.64 if t.isdigit() else 1.06), 0); live, done = {}, []
        for r in range(a.shape[0] + 1):
            q = np.flatnonzero(np.diff(np.r_[0, a[r].astype(int), 0])) if r < a.shape[0] else []; now = set(zip(q[::2], q[1::2])); done += [(*k_, live.pop(k_), r) for k_ in list(live) if k_ not in now]; [live.setdefault(k_, r) for k_ in now]
        for p, e, r0, r1 in done: face(m, x + ox - (p - cx) * k, x + ox - (e - cx) * k, y + oy - (r1 - cy) * k, y + oy - (r0 - cy) * k, z - .045, col)
def face(m, x0, x1, y0, y1, z, col):
    """A flat face looking to −z."""
    a, b = min(x0, x1), max(x0, x1); m.add([(a, y0, z), (a, y1, z), (b, y1, z), (b, y0, z)], [(0, 0, -1)] * 4, rgb(col), [0, 1, 2, 0, 2, 3])


def ribs(m, x0, x1, za, ya, zb, yb, col, step=.34):
    """A sloping sheet of ribbed tin from (za, ya) down to (zb, yb), both faces."""
    n = max(1, int((x1 - x0) / step)) if m.l == 0 else max(1, int((x1 - x0) / 2.2)) if m.l == 1 else 1
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.quad((a, ya, za), (b, ya, za), (b, yb, zb), (a, yb, zb), rgb(col) * (.90 + .14 * (i % 2) + .03 * math.sin(i * 5.1)), both=True)
def tin_roof(m, w, d, y, rise, col, over=.5, cz=0., x=0.):
    """A plain gabled roof of coloured tin, its ridge along x, closed gables."""
    a, b = x - w / 2 - over, x + w / 2 + over; z0, z1 = cz - d / 2 - over, cz + d / 2 + over; drop = rise * over / (d / 2); ribs(m, a, b, cz, y + rise, z0, y - drop, col); ribs(m, a, b, cz, y + rise, z1, y - drop, col); m.box(x, y + rise - .05, cz, w + 2 * over, .12, .5, rgb(col) * .82)
    for s in (-1, 1): e = x + s * w / 2; m.add([(e, y - .02, cz - d / 2), (e, y - .02, cz + d / 2), (e, y + rise - .03, cz)], [(s, 0, 0)] * 3, rgb('#cfc8b8') * .95, [0, 1, 2] if s < 0 else [0, 2, 1])
    if m.l == 0:
        for z in (z0, z1): m.box(x, y - drop - .10, z, w + 2 * over, .12, .10, '#8d9290')


def window(m, x, y, w, h, z, grille=False, lit=False):
    """An aluminium window in the front face at z: dark panes, a frame, a sill; an old one behind steel bars."""
    m.box(x, y, z - .02, w, h, .08, WARM if lit else GLASS, gloss=.6)
    if m.l > 1: return
    for q in (-w / 2, 0, w / 2): m.box(x + q, y - .03, z - .06, .07, h + .06, .06, FRAME)
    for q in (0, h): m.box(x, y + q - .03, z - .06, w + .1, .07, .06, FRAME)
    m.box(x, y - .14, z - .10, w + .3, .10, .24, '#a9a59a')
    if grille and m.l == 0:
        for k in range(int(w / .16) + 1): m.box(x - w / 2 + k * w / int(w / .16), y - .05, z - .34, .025, h + .1, .025, STEEL)
        for q in (-.05, h * .5, h + .03): m.box(x, y + q, z - .34, w + .06, .03, .03, STEEL)
        for s in (-1, 1): m.box(x + s * w / 2, y - .05, z - .20, .03, .03, .3, STEEL); m.box(x + s * w / 2, y + h, z - .20, .03, .03, .3, STEEL)
def ac(m, x, y, z):
    if m.l < 2: m.box(x, y, z - .22, .85, .58, .36, '#d9dad5'); m.l == 0 and m.lathe(x - .12, y + .29, z - .41, [(.22, 0), (.20, .02), (.01, .02)], 12, '#6b6f70', axis=(0, 0, -1))
def pots(m, xs, y, z, R):
    for x in xs:
        if m.l > 1: return
        c = ('#a65a3c', '#8d8f8a', '#7a4a34')[R.integers(3)]; m.lathe(x, y, z, [(.13, 0), (.19, .32), (.16, .32)], 8, c); blob(m, x, y + .52, z, .26, .30, .24, ('#3f5a2c', '#55703a', '#6b7a3a')[R.integers(3)], 8, 6, lump=.12); R.random() < .5 and blob(m, x + .05, y + .72, z - .08, .13, .10, .12, ('#c8325a', '#e09a34', '#e8dfd2')[R.integers(3)], 6, 5)
def tank(m, x, y, z):
    """A stainless water tank on its stand."""
    for a in (-.45, .45):
        for b in (-.45, .45): m.l < 2 and m.box(x + a, y, z + b, .06, .7, .06, '#8d9290')
    m.lathe(x, y + .7, z, [(.62, 0), (.64, .1), (.64, 1.25), (.55, 1.42), (.2, 1.5), (.01, 1.5)], (16, 10, 6)[m.l], '#c9cfd0', gloss=.7)


def body(m, w, d, h, col, y0=-1.6, back=True):
    """Four walls with windows at the sides and the back, so that no end is blank."""
    m.box(0, y0, 0, w, h - y0, d, col); m.box(0, y0, 0, w + .08, -y0 + .32, d + .08, '#8b877d')
    n = max(1, round(h / 3.1))
    for f in range(n):
        y = f * 3.05 + 1.05
        for s in (-1, 1):
            i = len(m.V)
            for q in ((-d * .22, d * .22) if d > 6 else (0,)): window(m, q, y, 1.1, 1.15, -w / 2, grille=f == 0)
            turn(m, i, s * math.pi / 2)
        if back: i = len(m.V); [window(m, q, y, 1.2, 1.1, -d / 2, grille=f == 0) for q in (-w * .26, w * .26)]; turn(m, i, math.pi)
        if m.l < 2 and f: m.box(0, f * 3.05 - .08, 0, w + .10, .14, d + .10, rgb(col) * .86)


def shop(name, w, floors, wall, tin, sign, seed, goods='tea'):
    """A concrete house with a shop under an arcade: signs, a balcony, a tin room on its roof, a water tank."""
    def f(m):
        R = np.random.default_rng(seed); d, H = 9.4, 3.05 * floors + .25; a = 1.9      # (the arcade's depth)
        i = len(m.V); body(m, w, d - a, H, wall); turn(m, i, 0, 0, 0, a / 2)
        # the storeys over the arcade
        m.box(0, 3.0, -d / 2 + a / 2, w, H - 3.0, a + .02, wall); z = -d / 2
        for s in (-1, 1): m.box(s * (w / 2 - .22), -1.6, z + .22, .44, 4.7, .44, rgb(wall) * .94)
        m.box(0, -1.6, z + a / 2, w, 1.72, a + .5, '#96928a')
        # the shop: a lit room behind a roller shutter half up
        zz = z + a - .03; m.box(0, .12, zz, w - .5, 2.6, .06, '#3a2c22'); m.box(0, .5, zz - .04, w - 1.0, 1.75, .06, '#c99a56'); m.box(0, 2.35, zz - .10, w - .5, .5, .10, '#a7aba9')
        if m.l < 2:
            for q in range(3): m.box(0, .75 + q * .55, zz - .12, w - 1.2, .05, .22, '#6b4a30')
            for q in range(3):
                for k in range(int((w - 1.4) / .34)): m.box(-w / 2 + .85 + k * .34, .80 + q * .55, zz - .14, .22, .26 + .1 * ((k * 7 + q) % 3) / 2, .18, ('#b5342a', '#d8a13a', '#4f7a5e', '#e6d9bc', '#7a4a34')[(k * 3 + q * 2 + seed) % 5])
            counter(m, w, z + .9, goods, R)
        # the sign across, and one that stands out over the road
        board, ink = sign[1]; m.box(0, 2.36, z - .10, w - .95, .70, .16, board); text(m, sign[0], 0, 2.71, z - .18, .50, ink)
        m.box(w / 2 - .32, 3.95, z - .72, .20, 2.15, .85, sign[2][0])
        for s in (-1, 1): i = len(m.V); text(m, sign[2][2], 0, 0, 0, .56, sign[2][1], down=True); turn(m, i, s * math.pi / 2, w / 2 - .32 - s * .10, 5.02, z - .72)
        # above: balcony or windows
        for q in range(1, floors):
            y = q * 3.05 + (1.05 if q == 1 else .95); bal = q == 1 + (seed % 2) and floors > 2 or floors == 2 and seed % 2
            if bal:
                m.box(-.35, y - 1.0, z - .5, w - 1.6, .14, 1.0, rgb(wall) * .9)
                if m.l < 2:
                    for k in range(int((w - 1.6) / .15)): m.l == 0 and m.box(-.35 - (w - 1.6) / 2 + k * .15, y - .86, z - .97, .025, .86, .025, STEEL)
                    m.box(-.35, y - .02, z - .97, w - 1.6, .05, .06, STEEL); m.box(-.35, y - .86, z - .97, w - 1.6, .05, .05, STEEL); pots(m, [-.35 + p for p in (-1.4, -.6, .5)], y - .86, z - .72, R)
                window(m, -.35, y - .78, 2.2, 1.95, z, lit=True)
            else: window(m, -w * .22, y, 1.6, 1.35, z, grille=q == 1, lit=(seed + q) % 2 == 0); window(m, w * .16, y, 1.5, 1.35, z, lit=(seed + q) % 3 == 0); q > 1 and ac(m, w * .16, y - .95, z)
        # the roof: a room of tin set back, the tank, a parapet
        if tin:
            m.box(0, H - .05, 1.1, w - .5, 1.9, d - 3.6, '#b8b6ab'); i = len(m.V); tin_roof(m, w - .3, d - 3.2, H + 1.8, 1.0, TIN[tin], cz=1.1); window(m, 0, H + .6, 1.8, .95, 1.1 - (d - 3.6) / 2)
            for s in (-1, 1): m.box(s * (w / 2 - .08), H - .05, -d / 2 + 1.4, .16, .75, 2.8, rgb(wall) * .92)
            m.box(0, H - .05, -d / 2 + .08, w, .75, .16, rgb(wall) * .92); tank(m, -w * .28, H, -d / 2 + 1.3)
        else: m.box(0, H - .05, -d / 2 + .08, w, .9, .16, rgb(wall) * .92); m.box(0, H - .05, d / 2 - .08, w, .9, .16, rgb(wall) * .92); [m.box(s * (w / 2 - .08), H - .05, 0, .16, .9, d, rgb(wall) * .92) for s in (-1, 1)]; tank(m, w * .2, H, 1.6)
        for s in (-1, 1): lantern(m, s * w * .30, 2.95, z + .75, .24)
    return f


def lantern(m, x, y, z, r=.3):
    """A round red lantern hung by its top at y."""
    if m.l > 1: m.box(x, y - r * 1.7, z, r * 1.7, r * 1.6, r * 1.7, '#c22a22'); return
    m.lathe(x, y - r * 1.95, z, [(r * .34, 0, '#d8a13a'), (r * .40, r * .16, '#d8a13a'), (r * .84, r * .42, '#b8241e'), (r, r * .95, '#d5352a'), (r * .84, r * 1.5, '#b8241e'), (r * .40, r * 1.76, '#d8a13a'), (r * .3, r * 1.95, '#d8a13a')], (12, 8)[m.l], '#d5352a')
    if m.l == 0: m.box(x, y - r * 2.75, z, .05, r * .8, .05, '#d8a13a')


FRUIT = {'peach': '#e79a7a', 'pear': '#d2c06a', 'apple': '#b5342a', 'cabbage': '#8fb060', 'plum': '#6a2a44', 'mandarin': '#e08a2a', 'tomato': '#c8402a'}
def crates(m, x, y, z, w, kinds, R):
    """A sloping bench of open boxes heaped with fruit, its front low."""
    n = len(kinds); c = w / n
    for j in range(2 if m.l < 2 else 1):
        for i, k in enumerate(kinds):
            X, Y, Z = x - w / 2 + c * (i + .5), y + .55 + .32 * j, z + .62 * j; m.box(X, Y, Z, c * .94, .20, .56, ('#8a6a44', '#c9b48a')[(i + j) % 2]); col = FRUIT[kinds[(i + j) % n]]; big = .125 if kinds[(i + j) % n] == 'cabbage' else .085
            if m.l == 0:
                for q in range(3 if big > .1 else 4):
                    for p in range(3): blob(m, X - c * .36 + (q + .5) * c * .72 / (3 if big > .1 else 4) + R.uniform(-.02, .02), Y + .22 + R.uniform(0, .04), Z - .18 + p * .18, big, big * .92, big, rgb(col) * R.uniform(.86, 1.1), 6, 5)
            else: m.box(X, Y + .18, Z, c * .82, .12, .46, col)
    m.box(x, y, z + .3, w, .56, 1.0, '#7a5c3e'); m.box(x, y, z + .62, w, .86, .5, '#7a5c3e')
def counter(m, w, z, goods, R):
    if goods == 'fruit': crates(m, -.2, .12, z - .55, w - 1.7, ('peach', 'pear', 'cabbage', 'apple', 'mandarin')[:4 if w < 6 else 5], R)
    else: m.box(-.3, .12, z, w * .5, .82, .55, '#6b4a30'); [m.lathe(-.3 + q, .94, z, [(.13, 0), (.15, .2), (.09, .3), (.05, .34)], 8, c) for q, c in ((-.9, '#4f5f4a'), (-.45, '#8a3a2a'), (.1, '#d8c8a0'), (.6, '#4a3a30'))]


def stall(kind, seed, cloth):
    """A roadside stand: a tin roof on steel posts, striped awning, crates to the front, a cloth sign, bulbs on a wire."""
    def f(m):
        R = np.random.default_rng(seed); w, d = 6.4, 3.4
        for x in (-w / 2, 0, w / 2):
            for z, h in ((-d / 2, 2.55), (d / 2, 2.95)): m.box(x, -.7, z, .09, h + .7, .09, '#8d9290')
        ribs(m, -w / 2 - .4, w / 2 + .4, d / 2 + .3, 3.05, -d / 2 - .3, 2.60, TIN[cloth], .30); m.box(0, -2.6, 0, w + .3, 2.68, d + .2, '#8b877d'); m.box(0, .08, d / 2 - .02, w, 2.2, .05, '#b9b4a4'); [m.box(s * w / 2, .08, d / 4 + .1, .05, 2.2, d / 2, '#b9b4a4') for s in (-1, 1)]
        n = 16 if m.l == 0 else 8 if m.l == 1 else 2; a, b = ('#c8402a', '#efe6d2') if kind == 'fruit' else ('#4f7a5e', '#efe6d2')
        for i in range(n): x0, x1 = -w / 2 - .4 + (w + .8) * i / n, -w / 2 - .4 + (w + .8) * (i + 1) / n; m.quad((x0, 2.62, -d / 2 - .3), (x1, 2.62, -d / 2 - .3), (x1, 2.12, -d / 2 - 1.05), (x0, 2.12, -d / 2 - 1.05), a if i % 2 else b, both=True)
        t, ink, board = {'fruit': ('高山水果', '#fff4dc', '#a8322a'), 'tea': ('高山茶', '#f6e6b0', '#2f5a48'), 'soup': ('熱湯 小吃', '#fff4dc', '#a8322a')}[kind]; m.box(0, 2.72, -d / 2 - .36, 3.6, .72, .10, board); text(m, t, 0, 3.08, -d / 2 - .42, .52, ink)
        if kind == 'fruit': crates(m, 0, .08, -d / 2 - .1, w - .5, ('peach', 'pear', 'cabbage', 'apple', 'plum', 'tomato'), R)
        else:
            m.box(0, .08, -d / 2 + .15, w - 1.0, .84, .6, '#7a5236'); m.box(0, .92, -d / 2 + .12, w - .9, .06, .74, '#9a6a44')
            for k in range((9, 5, 0)[m.l]): x = -w / 2 + 1.0 + k * (w - 2.0) / max(1, (8, 4, 1)[m.l]); m.lathe(x, .98, -d / 2 + .15, [(.16, 0), (.18, .22), (.10, .30), (.04, .36)], 8, ('#4f6a50', '#a8322a', '#d9c79a', '#3f4a50')[k % 4]) if kind == 'tea' else m.lathe(x, .98, -d / 2 + .15, [(.24, 0), (.26, .28), (.22, .30), (.01, .22)], 10, ('#b9bfc0', '#c9a070')[k % 2])
            if m.l < 2:
                for x in (-1.4, .2, 1.7): m.lathe(x, .08, .5, [(.30, 0), (.42, .36), (.38, .36), (.01, .28)], 12, '#b08a50'); blob(m, x, .42, .5, .34, .10, .34, '#3a4a26', 9, 5, lump=.1)
        for k in range(6 if m.l == 0 else 0): m.ball(-w / 2 + .6 + k * (w - 1.2) / 5, 2.28, -d / 2 + .1, .075, '#fff0c0', 6)
        for s in (-1, 1): lantern(m, s * (w / 2 + .1), 2.5, -d / 2 - .4, .26)
    return f


def swallow(m, w, d, y, h, col, trim, lift=.8, cz=0., x=0.):
    """A temple roof: curved slopes of glazed tile, eaves that rise to the corners, a ridge with swallow tails."""
    nu, nv = ((22, 6), (12, 3), (6, 2))[m.l]; P = lambda u, v, s: (x + u * w / 2 * (1 - .10 * (1 - v)), y + h * (1 - v) ** 1.55 + lift * abs(u) ** 3.2 * (.35 + .65 * v), cz + s * d / 2 * v)
    for s in (-1, 1):
        for i in range(nu):
            for j in range(nv):
                u0, u1, v0, v1 = -1 + 2 * i / nu, -1 + 2 * (i + 1) / nu, j / nv, (j + 1) / nv; k = rgb(col) * (.88 + .17 * (i % 2) - .06 * v0)
                m.quad(P(u0, v0, s), P(u1, v0, s), P(u1, v1, s), P(u0, v1, s), k, both=True)
        if m.l < 2: limb(m, [P(-1 + 2 * i / 8, 1, s) for i in range(9)], [.10] * 9, trim, 6)
    limb(m, [(x + u * w / 2 * .92, y + h + .08 + lift * 1.15 * abs(u) ** 3.0 + (0 if abs(u) < .99 else .28), cz) for u in np.linspace(-1, 1, 11)], [.05] + [.17] * 9 + [.05], trim, 8 if m.l == 0 else 5)
    if m.l == 0:
        for u in (-.62, -.3, .3, .62): blob(m, x + u * w / 2, y + h + .42 + lift * abs(u) ** 3, cz, .13, .24, .12, '#d8a13a', 7, 6)
        blob(m, x, y + h + .62, cz, .26, .30, .26, '#d8a13a', 10, 8); m.lathe(x, y + h + .85, cz, [(.10, 0), (.03, .5)], 6, '#d8a13a')
def beam_paint(m, x0, x1, y, z, h=.5):
    """The beam under the eaves: green and blue fields with gold between."""
    n = (10, 5, 1)[m.l]; m.box((x0 + x1) / 2, y, z, x1 - x0, h, .42, '#a8322a')
    for i in range(n): a = x0 + (x1 - x0) * (i + .08) / n; b = x0 + (x1 - x0) * (i + .92) / n; m.box((a + b) / 2, y + h * .18, z, b - a, h * .64, .48, ('#2f6a5a', '#33598a')[i % 2]); m.l == 0 and m.box((a + b) / 2, y + h * .38, z, (b - a) * .5, h * .24, .52, '#d8a13a')
def gate(m):
    """The village's gate over the road: four red columns, three roofs of orange tile; 9 m clear between the middle ones."""
    X = (-7.6, -4.9, 4.9, 7.6)
    for i, x in enumerate(X):
        r = .42 if i in (1, 2) else .33; H = 7.2 if i in (1, 2) else 5.2; m.box(x, -1.5, 0, 1.5, 2.35, 1.5, '#a9a497'); m.box(x, .85, 0, 1.24, .22, 1.24, '#c4bfb0'); m.lathe(x, 1.05, 0, [(r * 1.12, 0, '#c9b48a'), (r * 1.12, .24, '#c9b48a'), (r, .30), (r * .94, H - 1.05)], (16, 10, 6)[m.l], '#a82c24')
        if m.l == 0: m.ring(x, 2.0, 0, r * 1.04, .06, 14, '#d8a13a', (0, 1, 0)); m.ring(x, H - .6, 0, r * 1.0, .06, 14, '#d8a13a', (0, 1, 0))
    beam_paint(m, -5.4, 5.4, 6.2, 0, .62); beam_paint(m, -5.3, 5.3, 7.4, 0, .5)
    for s in (-1, 1): beam_paint(m, *sorted((s * 4.6, s * 8.0)), 4.6, 0, .5); m.box(s * 6.25, 5.1, 0, 3.0, .5, .3, '#efe4c8')
    m.box(0, 6.82, 0, 9.4, .58, .3, '#efe4c8')
    for z in ((-.24, .24) if m.l < 2 else (0,)): m.box(0, 6.62, z, 4.0, 1.05, .12, '#1f3a34'); m.box(0, 6.58, z * .9, 4.3, 1.13, .10, '#d8a13a')
    text(m, '大禹嶺', 0, 7.14, -.30, .92, '#f2cf72'); i = len(m.V); text(m, '一路平安', 0, 7.14, -.30, .78, '#f2cf72'); turn(m, i, math.pi)
    swallow(m, 13.0, 3.6, 7.9, 1.35, '#c4642a', '#2f6a5a', 1.0)
    for s in (-1, 1): swallow(m, 4.4, 2.8, 5.55, 1.0, '#c4642a', '#2f6a5a', .6, x=s * 6.55)
    for s in (-1, 1): lantern(m, s * 2.6, 6.2, 0, .42)
def temple(m):
    """The mountain god's small temple: a stone terrace, a red front, a double roof, an incense burner before it."""
    m.box(0, -2.0, 0, 11.6, 2.5, 9.6, '#a9a497'); m.box(0, .5, 0, 11.2, .12, 9.2, '#c4bfb0')
    for k in range(3): m.box(0, -.25 + .25 * k - .6, -5.0 - .32 * (2 - k), 4.2, .85, .5, '#b6b0a2')
    m.box(0, .6, 1.2, 8.6, 3.5, 5.2, '#b5483a'); m.box(0, .6, 1.2, 8.7, .9, 5.3, '#a9a497')
    for x in (-4.1, -1.7, 1.7, 4.1): m.lathe(x, .6, -3.2, [(.34, 0, '#c4bfb0'), (.34, .25, '#c4bfb0'), (.26, .3), (.25, 3.5)], (14, 9, 6)[m.l], '#a82c24')
    beam_paint(m, -4.8, 4.8, 3.75, -3.2, .5); m.box(0, .6, -1.45, 2.4, 2.7, .08, '#3a1f18'); m.box(0, .9, -1.5, 1.7, 1.9, .06, '#e0a24a')
    for s in (-1, 1): m.box(s * 2.75, 1.5, -1.44, 1.5, 1.6, .10, '#2f6a5a'); m.l < 2 and [m.box(s * 2.75 + q, 1.55, -1.52, .07, 1.5, .06, '#d8a13a') for q in (-.5, -.25, 0, .25, .5)]
    m.box(0, 3.32, -3.50, 2.6, .62, .10, '#1f3a34'); text(m, '山神廟', 0, 3.63, -3.57, .46, '#f2cf72')
    swallow(m, 11.2, 5.4, 4.2, 1.2, '#c4642a', '#2f6a5a', .8, cz=-1.6); m.box(0, 4.5, 1.0, 7.4, 1.4, 4.0, '#b5483a'); swallow(m, 10.4, 6.6, 5.7, 1.7, '#c4642a', '#2f6a5a', .95, cz=.9)
    m.lathe(0, .6, -4.1, [(.32, 0), (.24, .2), (.46, .45), (.50, .85), (.42, .9), (.01, .8)], (14, 9, 6)[m.l], '#8a6a3a')
    for k in range(5 if m.l == 0 else 0): m.box(-.16 + k * .08, 1.4, -4.1, .02, .45, .02, '#b5342a')
    for s in (-1, 1): lantern(m, s * 2.9, 3.7, -3.2, .34)
def strings(m):
    """Red lanterns on two lines over the road, hung between poles."""
    for z in (-3.4, 3.4):
        for s in (-1, 1): m.lathe(s * 6.9, -1, z, [(.10, 0), (.08, 7.4)], 7, '#7a4a34'); m.box(s * 6.9, 6.35, z, .20, .14, .20, '#d8a13a')
        P = [(x, 6.3 - 1.0 * (1 - (x / 6.9) ** 2), z) for x in np.linspace(-6.9, 6.9, 13)]; m.l < 2 and limb(m, P, [.022] * 13, '#3a2c26', 4)
        for x in (-5.1, -3.05, -1.0, 1.0, 3.05, 5.1): lantern(m, x, 6.26 - 1.0 * (1 - (x / 6.9) ** 2), z, .36)


def tea_house(m):
    """A house of dark cypress with a deep porch: paper lamps, benches, a hipped roof of grey tile."""
    W, D = 10, 7; m.box(0, -1.6, 0, W + 2.4, 2.0, D + 3.0, '#8b877d'); m.box(0, .4, .5, W, 2.9, D - 1.0, '#6a4a34')
    if m.l < 2:
        for k in range(int(W / .5) + 1): m.box(-W / 2 + k * .5, .4, .5 - (D - 1) / 2 - .02, .06, 2.9, .05, '#523626')
    for x in (-3.4, -1.15, 1.15, 3.4): m.box(x, .95, .5 - (D - 1) / 2 - .05, 1.8, 1.7, .06, '#ecd9ac'); m.l == 0 and [m.box(x + q, .95, .5 - (D - 1) / 2 - .09, .04, 1.7, .04, '#523626') for q in (-.6, -.3, 0, .3, .6)]; m.l == 0 and [m.box(x, .95 + q, .5 - (D - 1) / 2 - .09, 1.8, .04, .04, '#523626') for q in (.42, .85, 1.28)]
    for s in (-1, 1): i = len(m.V); [window(m, q, 1.25, 1.2, 1.2, -W / 2, lit=q > 0) for q in (-1.2, 1.6)]; turn(m, i, s * math.pi / 2, 0, 0, .5)
    i = len(m.V); [window(m, q, 1.25, 1.3, 1.2, -(D - 1) / 2) for q in (-2.8, 2.8)]; turn(m, i, math.pi, 0, 0, .5)
    for x in (-W / 2 - .3, -1.9, 1.9, W / 2 + .3): m.box(x, .4, -D / 2 - .7, .20, 2.75, .20, '#523626')
    hip(m, W + 2.4, D + 3.4, 3.15, 2.3, '#4d5250', cz=-.1); m.box(0, 3.0, -D / 2 - .7, W + .8, .2, .2, '#523626'); m.box(0, 2.35, -D / 2 - .84, 2.8, .6, .08, '#3a2a20'); text(m, '高山茶屋', 0, 2.65, -D / 2 - .89, .46, '#ecd9ac')
    for x in (-3.4, 3.4): m.box(x, .4, -D / 2 - .3, 1.7, .42, .5, '#8a6a4a')
    for x in (-3.6, 3.6): lantern(m, x, 2.95, -D / 2 - .7, .28)
def hip(m, w, d, y, h, col, cz=0., x=0., k=.36):
    """A hipped roof with a little curve, its ridge along x."""
    r = w * k; a, b = d / 2, w / 2; n = (5, 3, 1)[m.l]; f = lambda v: (1 - v) ** 1.18
    for s in (-1, 1):
        for j in range(n):
            v0, v1 = j / n, (j + 1) / n; c = rgb(col) * (1.05 - .05 * (j % 2)); X = lambda v: r + (b - r) * v
            m.quad((x - X(v0), y + h * f(v0), cz + s * a * v0), (x + X(v0), y + h * f(v0), cz + s * a * v0), (x + X(v1), y + h * f(v1), cz + s * a * v1), (x - X(v1), y + h * f(v1), cz + s * a * v1), c, both=True)
            m.quad((x + s * X(v0), y + h * f(v0), cz - a * v0), (x + s * X(v0), y + h * f(v0), cz + a * v0), (x + s * X(v1), y + h * f(v1), cz + a * v1), (x + s * X(v1), y + h * f(v1), cz - a * v1), c * .93, both=True)
        if m.l < 2:
            for q in (-1, 1): limb(m, [(x + s * (r + (b - r) * v), y + h * f(v) + .04, cz + q * a * v) for v in (0, .33, .66, 1)], [.10, .10, .10, .08], rgb(col) * .8, 5)
    m.box(x, y + h - .03, cz, 2 * r + .3, .2, .3, rgb(col) * .8); m.box(x, y - .10, cz, w - .1, .12, d - .1, '#8a7a64')


def lodge(m):
    """The great lodge below the pass: pale tile on a stone foot, red posts along two galleries, a middle hall and two lower wings under curved roofs of orange glazed tile."""
    WALL, RED, TILE, TRIM = '#ddd8ca', '#a5382c', '#b8662c', '#2f6a5a'; m.box(0, -3, 0, 31, 3.5, 13, '#8b877d')
    def block(x, w, d, h, z):
        m.box(x, .5, z, w, h, d, WALL); n = max(3, round(w / 3.1)); zf = z - d / 2
        for y in (.9, 4.0):
            if y + 2.5 > h + .5: continue
            for q in range(n): cx = x - w / 2 + (q + .5) * w / n; m.box(cx, y, zf - .04, w / n - .9, 2.0, .10, WARM if (q * 7 + int(y)) % 3 else GLASS, gloss=.5); m.l == 0 and [m.box(cx + p, y, zf - .10, .07, 2.0, .06, '#5a3a28') for p in (-.45, 0, .45)]
        i = len(m.V); [window(m, q, y, 1.4, 1.4, -w / 2 - .02) for q in (-1.9, 1.9) for y in (1.4, 4.4) if y + 1.5 < h]; k = len(m.V); turn(m, i, math.pi / 2, x, 0, z)
        i = len(m.V); [window(m, q, y, 1.4, 1.4, -w / 2 - .02) for q in (-1.9, 1.9) for y in (1.4, 4.4) if y + 1.5 < h]; turn(m, i, -math.pi / 2, x, 0, z)
        i = len(m.V); [window(m, -w / 2 + (q + .5) * w / n, y, 1.5, 1.4, -d / 2 - .02) for q in range(n) for y in (1.4, 4.4) if y + 1.5 < h]; turn(m, i, math.pi, x, 0, z)
        for q in range(n + 1): m.lathe(x - w / 2 + q * w / n, .5, zf - 1.7, [(.24, 0, '#c4bfb0'), (.24, .2, '#c4bfb0'), (.16, .25), (.16, h)], (10, 7, 5)[m.l], RED)
        if h > 5: m.box(x, 3.55, zf - .95, w + .3, .2, 1.9, '#c4bfb0'); m.box(x, 4.55, zf - 1.72, w, .08, .08, RED); m.l < 2 and [m.box(x - w / 2 + (q + .5) * w / (n * 5), 3.75, zf - 1.72, .05, .8, .05, RED) for q in range(n * 5)]
        beam_paint(m, x - w / 2 - .2, x + w / 2 + .2, h + .15, zf - 1.7, .42); m.box(x, h + .45, z - .85, w + .3, .16, d + 2.2, '#7a5a44'); swallow(m, w + 2.6, d + 4.2, h + .6, 2.6 if h > 5 else 2.0, TILE, TRIM, .7, z - .85, x)
    block(-10.3, 9.4, 7.6, 3.5, .8); block(10.3, 9.4, 7.6, 3.5, .8); block(0, 11.6, 9.4, 6.6, .4)
    m.box(0, 3.72, -6.25, 5.0, .78, .12, '#1f3a34'); text(m, '合歡山莊', 0, 4.11, -6.33, .58, '#f2cf72')
    for k in range(3): m.box(0, -.25 + .25 * k - .6, -7.0 - .32 * (2 - k), 5.2, .85, .5, '#b6b0a2')


def station(m):
    """The park's station at Xiaofengkou: a long stone-footed house under a brown hipped roof, a porch of round logs, a glazed corner."""
    W, D = 19, 9; m.box(0, -2, 0, W + 2, 2.4, D + 3, '#8b877d'); m.box(0, .4, .4, W, 3.5, D, '#d6cbb4'); m.box(0, .4, .4, W + .12, 1.15, D + .12, '#77736a')
    for q in (-7.4, -4.4, 4.4, 7.4): window(m, q, 1.75, 2.0, 1.45, -D / 2 + .4, lit=q in (-4.4, 7.4))
    m.box(0, .4, -D / 2 + .34, 3.6, 2.6, .1, WARM); m.l < 2 and [m.box(q, .4, -D / 2 + .26, .09, 2.6, .08, '#6b4a30') for q in (-1.8, -.6, .6, 1.8)]
    for x in (-9.6, -5.6, -2.3, 2.3, 5.6, 9.6): m.lathe(x, .4, -D / 2 - 1.4, [(.20, 0), (.17, 3.4)], (10, 7, 5)[m.l], '#7a5a3e')
    m.box(0, 3.62, -D / 2 - 1.4, W + .8, .26, .26, '#6b4a30'); hip(m, W + 2.8, D + 4.6, 3.95, 3.2, '#6b4438', cz=-.2); m.box(0, 5.0, -D / 2 - .6, 5.4, .1, 3.4, '#6b4438')
    i = len(m.V); tin_roof(m, 3.6, 5.6, 4.2, 1.9, '#6b4438', .4); turn(m, i, math.pi / 2, 0, 0, -D / 2 - .5); m.box(0, 3.55, -D / 2 - 2.35, 4.6, .82, .12, '#3a2a20'); text(m, '合歡山管理站', 0, 3.96, -D / 2 - 2.42, .54, '#f2e6c8')
    for s in (-1, 1): i = len(m.V); [window(m, q, 1.75, 1.7, 1.45, -W / 2) for q in (-2, 1.6)]; turn(m, i, s * math.pi / 2, 0, 0, .4)
    i = len(m.V); [window(m, q, 1.75, 1.8, 1.3, -D / 2) for q in (-7, -3.5, 0, 3.5, 7)]; turn(m, i, math.pi, 0, 0, .4)
def police(m, name='關原'):
    """The post at Guanyuan: two storeys, pale tile, a porch, a green tin roof."""
    body(m, 10, 7.5, 6.3, '#d9d8c8'); tin_roof(m, 10, 7.5, 6.3, 1.9, TIN['green'], .6)
    for q in (-3.4, 3.4): window(m, q, 1.05, 1.9, 1.4, -3.75, grille=True); window(m, q, 4.1, 1.9, 1.4, -3.75, lit=q > 0)
    window(m, 0, 4.1, 2.0, 1.4, -3.75); m.box(0, .1, -3.80, 2.6, 2.45, .08, WARM); m.box(0, 2.9, -4.7, 5.0, .22, 2.2, '#b9b4a4'); [m.box(x, -1.2, -5.55, .3, 4.1, .3, '#b9b4a4') for x in (-2.2, 2.2)]; m.box(0, 3.12, -5.7, 4.2, .72, .12, '#2f5a48'); text(m, name, 0, 3.48, -5.78, .54, '#f6e6b0'); m.box(0, -1.2, -4.8, 5.4, 1.3, 2.6, '#8b877d')


def deck(w):
    """A viewing deck of grey cypress, its rail open; it stands on posts, its front (−z) over the drop."""
    def f(m):
        d = 5.0; n = int(w / .24) if m.l == 0 else int(w / 1.2) if m.l == 1 else 1
        for i in range(n): m.box(-w / 2 + (i + .5) * w / n, .02, 0, w / n * (.92 if m.l == 0 else 1), .09, d, rgb('#97856c') * (.9 + .16 * ((i * 7) % 5) / 4))
        m.box(0, -.22, 0, w, .22, d, '#6b5a46')
        for x in np.linspace(-w / 2 + .2, w / 2 - .2, max(2, int(w / 3))):
            for z in (-d / 2 + .2, d / 2 - .3): m.box(x, -5.5, z, .24, 5.3, .24, '#5d4e3e')
        def rail(a, b, z=None):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / 1.6)); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0]); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for i in range(k + 1): m.box(a[0] + (b[0] - a[0]) * i / k, .1, a[1] + (b[1] - a[1]) * i / k, .11, 1.08, .11, '#7a674f')
            for y, t in ((1.12, .09), (.78, .05), (.46, .05)): m.box(cx, y, cz, L, t, .07, '#86725a', yaw)
        rail((-w / 2, -d / 2), (w / 2, -d / 2)); [rail((s * w / 2, -d / 2), (s * w / 2, d / 2 - .4)) for s in (-1, 1)]
        for x in ((-w * .25, w * .25) if m.l < 2 else ()): m.box(x, .55, -.6, 1.9, .08, .45, '#8a7358'); [m.box(x + q, .1, -.6, .1, .46, .4, '#6b5a46') for q in (-.75, .75)]
    return f
def summit(m):
    """The stone of the pass: a tall slab of grey marble on a stepped foot, its name cut in red, a wreath of low stones."""
    m.box(0, -1.2, 0, 7.4, 1.6, 4.4, '#8a867b'); m.box(0, .4, 0, 5.2, .35, 3.0, '#a19c8f'); m.box(0, .75, 0, 4.0, .30, 2.0, '#b0ab9d')
    m.solid(lambda u, v: (lambda a, k: (1.62 * k * np.sign(math.cos(a)) * abs(math.cos(a)) ** .35, 1.0 + 4.6 * v + (.16 * math.sin(a * 2 + 1) if v > .93 else 0), .52 * k * np.sign(math.sin(a)) * abs(math.sin(a)) ** .35))(u * math.tau, 1 - .10 * v - .05 * math.sin(v * 9)), 28, 14, '#b9b7ae', .05, 3)
    for s, z in ((0, -.555),): m.box(0, 1.75, -.40, 2.2, 3.4, .30, '#c6c4ba'); text(m, '武嶺', 0, 3.85, z, 1.18, '#a8241c', down=True); text(m, '3275', 0, 2.12, z, .62, '#2a2522')
    i = len(m.V); m.box(0, 1.75, -.40, 2.2, 3.4, .30, '#c6c4ba'); text(m, '武嶺', 0, 3.65, -.555, 1.18, '#a8241c', down=True); turn(m, i, math.pi)
    for k in range(9): a = k * .698; blob(m, 3.1 * math.cos(a), .42, 1.75 * math.sin(a), .42, .30, .36, ('#8f8b80', '#7a776e', '#a09c90')[k % 3], 8, 6, lump=.12, seed=k)
def stone3000(m):
    """The stone at 3,000 metres."""
    m.box(0, -1, 0, 2.8, 1.25, 1.5, '#8a867b'); m.solid(lambda u, v: (lambda a, k: (1.0 * k * np.sign(math.cos(a)) * abs(math.cos(a)) ** .4, .2 + 2.7 * v, .34 * k * np.sign(math.sin(a)) * abs(math.sin(a)) ** .4))(u * math.tau, 1 - .16 * v ** 3), 20, 9, '#a5a49c', .06, 5); m.box(0, .7, -.27, 1.5, 1.9, .16, '#e9e4d6'); text(m, '3000', 0, 1.95, -.355, .52, '#a8241c'); text(m, '公尺', 0, 1.18, -.355, .46, '#2a2522')
def crag(seed, H, n):
    """Slate breaking out of a ridge: a pile of tilted plates, each with its own broken outline, the upper ones smaller, their feet deep in the ground."""
    def f(m):
        R = np.random.default_rng(seed); k = (n, max(4, n * 2 // 3), max(3, n // 2))[m.l]; tilt = .42 + .1 * R.random(); tx, tz = math.cos(.5), math.sin(.5)
        for i in range(k):
            q = i / max(1, k - 1); g = np.random.default_rng(seed * 50 + round(q * 40)); r = H * (1.25 - .85 * q) * g.uniform(.8, 1.15); cx, cz = H * (.34 - .55 * q) + g.uniform(-.2, .2) * H, g.uniform(-.28, .28) * H; y = -H * .55 + H * 1.05 * q; th = H * g.uniform(.17, .27); N = 8 if m.l == 0 else 6; a0 = g.uniform(0, 6.28); c = rgb(('#6b6d6a', '#5a5c5b', '#7b7a72', '#636560', '#70706a')[i % 5])
            P = [(cx + math.cos(a0 + j * math.tau / N) * r * g.uniform(.72, 1.12), cz + math.sin(a0 + j * math.tau / N) * r * .66 * g.uniform(.72, 1.12)) for j in range(N)]; up = lambda p, o: (p[0], y + o + tilt * (-(p[0] - cx) * tx + (p[1] - cz) * tz) * .75, p[1]); T = [up(p, th) for p in P]; F = [up(((p[0] - cx) * .93 + cx, (p[1] - cz) * .93 + cz), -.35 * th if i else -H * 1.6) for p in P]
            for j in range(N): w = (j + 1) % N; m.quad(F[j], T[j], T[w], F[w], c * g.uniform(.74, .96), both=m.l < 1)
            ct = up((cx, cz), th * 1.12); [m.quad(ct, T[(j + 1) % N], T[j], ct, c * g.uniform(1.0, 1.16)) if False else m.add([ct, T[(j + 1) % N], T[j]], [(tilt * tx * .6, .85, -tilt * tz * .6)] * 3, c * g.uniform(1.0, 1.14), [0, 1, 2]) for j in range(N)]
    return f
def pavilion(m):
    """A six-sided shelter for walkers: red posts, a curved roof of green tile, benches between the posts."""
    r = 3.1; P = [(math.cos(k * math.pi / 3) * r, math.sin(k * math.pi / 3) * r) for k in range(6)]; m.lathe(0, -2.0, 0, [(4.4, 0), (4.4, 2.35), (4.0, 2.42), (.01, 2.42)], 6 if m.l else 12, '#a19c8f'); n = (6, 4, 2)[m.l]
    for i, (x, z) in enumerate(P):
        m.lathe(x, .4, z, [(.26, 0, '#c4bfb0'), (.26, .22, '#c4bfb0'), (.17, .25), (.16, 3.1)], (10, 7, 5)[m.l], '#a82c24'); a, b = P[i], P[(i + 1) % 6]
        yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0]); mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; m.box(mx, 3.25, mz, r, .30, .24, '#2f6a5a', yaw); i != 4 and m.l < 2 and (m.box(mx, .82, mz, r - .3, .08, .42, '#8a6a4a', yaw), m.box(mx, .4, mz, .12, .42, .3, '#7a5a3e', yaw), m.box(mx, 1.25, mz, r - .3, .07, .07, '#a82c24', yaw))
    prof = lambda v: (4.75 * v, 3.5 + 2.1 * (1 - v) ** 1.7); E = lambda k, v: (math.cos(k * math.pi / 3) * prof(v)[0], prof(v)[1] + .42 * v ** 3, math.sin(k * math.pi / 3) * prof(v)[0])
    for k in range(6):
        for j in range(n):
            v0, v1 = j / n, (j + 1) / n; m.quad(E(k, v0), E(k + 1, v0), E(k + 1, v1), E(k, v1), rgb('#3f7a62') * (1.04 - .08 * (j % 2)), both=True)
        m.l < 2 and limb(m, [E(k, v) for v in (.03, .3, .6, .85, 1)], [.08, .09, .09, .09, .06], '#c4642a', 6)
    m.lathe(0, 5.5, 0, [(.34, 0), (.18, .25), (.32, .5), (.22, .8), (.02, 1.3)], 10, '#d8a13a')
def weather(m):
    """The weather station on the ridge: a white house with a round radar head, a mast with its cups, a white screen."""
    m.box(0, -2, 0, 9, 2.4, 7, '#8b877d'); m.box(0, .4, 0, 8, 3.4, 6, '#e6e4dc'); m.box(0, 3.8, 0, 8.5, .3, 6.5, '#b9b6ac'); [window(m, q, 1.4, 1.5, 1.3, -3.0) for q in (-2.4, 0, 2.4)]
    for s in (-1, 1): i = len(m.V); window(m, 0, 1.4, 1.6, 1.3, -4.0); turn(m, i, s * math.pi / 2)
    m.lathe(-1.6, 4.1, .3, [(1.5, 0), (1.5, 1.5)], (16, 10, 6)[m.l], '#d3d2ca'); m.ball(-1.6, 7.2, .3, 2.0, '#f2f1ec', (18, 12, 8)[m.l]); m.box(2.9, 4.1, 0, .16, 7.5, .16, '#c8402a'); m.l < 2 and [m.box(2.9, 4.1 + q * 1.5, 0, .19, .75, .19, '#f2f1ec') for q in range(5)]; m.box(2.9, 11.2, 0, 1.6, .07, .07, '#8d9290'); [m.ball(2.9 + s * .8, 11.3, 0, .16, '#2a2522', 7) for s in (-1, 1)]
def timber(m):
    """What the loggers left: a stack of great cypress logs held by stakes, moss on its top."""
    for j in range(3):
        for i in range(4 - j): z = (i - (3 - j) / 2) * 1.12; m.lathe(-3.2, .5 + j * .96, z, [(.01, 0, '#b98a5a'), (.54, .0, '#a87848'), (.55, .02, '#6a4e3a'), (.52, 6.4, '#5e4636'), (.50, 6.42, '#a87848'), (.01, 6.42, '#b98a5a')], (14, 9, 6)[m.l], '#6a4e3a', axis=(1, 0, 0))
    for x in (-2.2, 2.2):
        for z in (-2.35, 2.35): m.box(x, -.8, z, .18, 3.0, .18, '#7a674f')
    if m.l < 2: [blob(m, x, 2.95 - .5 * abs(z), z, .8, .14, .45, '#5f7a34', 9, 5, lump=.2) for x, z in ((-1.8, 0), (.6, .3), (2.0, -.3), (-.3, -1.0))]
def blocks(m):
    """Six metres of the road's edge: low kerb blocks painted black and yellow, gaps between them for the rain."""
    for k in range(3):
        x = -2 + 2 * k; m.box(x, -.5, 0, 1.55, 1.06, .34, '#d9d6cc')
        if m.l == 2: m.box(x - .2, -.02, 0, .8, .50, .36, '#8a7430')
        else: [m.box(x + q, -.02, 0, .30, .50, .36, c) for q, c in ((-.52, '#e0ab2a'), (-.21, '#26262a'), (.10, '#e0ab2a'), (.41, '#26262a'))]
def apron(m):
    """Six metres of old concrete between the road and the houses, five wide, falling away from the road as the ground does there: slabs with joints, a covered drain along the road."""
    R = np.random.default_rng(11); y = lambda z: .035 - .068 * (z + 2.6); S = lambda x0, x1, z0, z1, up, c: m.quad((x0, y(z0) + up, z0), (x0, y(z1) + up, z1), (x1, y(z1) + up, z1), (x1, y(z0) + up, z0), c)
    S(-3.02, 3.02, -2.6, 2.6, 0, '#85827a'); [m.quad((s * 3.02, y(-2.6), -2.6), (s * 3.02, y(2.6), 2.6), (s * 3.02, -1.4, 2.6), (s * 3.02, -1.4, -2.6), '#7f7c73', both=True) for s in (-1, 1)]; [m.quad((-3.02, y(z), z), (3.02, y(z), z), (3.02, -1.4, z), (-3.02, -1.4, z), '#7f7c73', both=True) for z in (-2.6, 2.6)]
    if m.l == 2: return
    for i in range(3):
        for j in range(2): S(-2.985 + 2 * i, -1.015 + 2 * i, -2.13 + 2.35 * j, .19 + 2.35 * j, .022, rgb('#96938a') * (.93 + .10 * R.random()))
    for k in range(10 if m.l == 0 else 3): n = 10 if m.l == 0 else 3; S(-3 + (k + .03) * 6 / n, -3 + (k + .97) * 6 / n, -2.56, -2.18, .02, '#77756d')
def floor(m):
    """Level slabs from the old concrete on to the houses."""
    R = np.random.default_rng(12); m.box(0, -1.4, 0, 6.04, 1.38, 4.4, '#85827a')
    if m.l < 2: [m.quad((-2.985 + 2 * i, 0, -2.18 + 2.2 * j), (-2.985 + 2 * i, 0, -.02 + 2.2 * j), (-1.015 + 2 * i, 0, -.02 + 2.2 * j), (-1.015 + 2 * i, 0, -2.18 + 2.2 * j), rgb('#96938a') * (.93 + .10 * R.random())) for i in range(3) for j in range(2)]
def plaza(m):
    """The place at the end of the road: thirty metres of pale slabs, a low wall along the drop with gaps to look through."""
    n = (10, 5, 2)[m.l]; w, d = 30, 31; m.box(0, -5, 0, w, 4.92, d, '#7f7c73'); R = np.random.default_rng(5)
    for i in range(n):
        for j in range(n): m.box(-w / 2 + (i + .5) * w / n, -.09, -d / 2 + (j + .5) * d / n, w / n - (.05 if m.l < 2 else 0), .10, d / n - (.05 if m.l < 2 else 0), rgb('#a39f94') * (.92 + .12 * R.random()))
    z0, z1 = d / 2, d / 2 + 3.4; m.quad((-w / 2, .008, z0), (-w / 2, -.55, z1), (w / 2, -.55, z1), (w / 2, .008, z0), '#8f8c82')      # (a ramp down to the road and the verge in place of a step)
    [m.quad((x, .008, z0), (x, -.55, z1), (x, -1.6, z1), (x, -1.6, z0), '#7f7c73', both=True) for x in (-w / 2, w / 2)]
    for sd in (-1, 1): m.box(sd * (w / 2 - .3), -.8, -2.5, .5, 1.42, d - 6, '#8f8b80'); m.box(sd * (w / 2 - .3), .62, -2.5, .66, .12, d - 5.8, '#b0ab9d')
    for k in range(9): x = -13.2 + k * 3.3; m.box(x, -.8, -d / 2 + .3, 2.7, 1.42, .5, '#8f8b80'); m.box(x, .62, -d / 2 + .3, 2.85, .12, .66, '#b0ab9d')
def tub(m):
    """A stone tub with a rhododendron in flower."""
    m.lathe(0, -.3, 0, [(.75, 0), (.95, 1.0), (1.02, 1.05), (.86, 1.05), (.01, 1.0)], (12, 8, 6)[m.l], '#a9a497'); R = np.random.default_rng(4); blob(m, 0, 1.35, 0, 1.0, .72, 1.0, '#33492a', 14, 9, lump=.10)
    for k in range((90, 34, 10)[m.l]): a = k * 2.39996; y = 1 - 1.25 * (k + .5) / (90, 34, 10)[m.l]; r = math.sqrt(max(0, 1 - y * y)); q = (.13, .2, .38)[m.l]; blob(m, math.cos(a) * r * 1.03, 1.35 + y * .74, math.sin(a) * r * 1.03, q, q * .8, q, ('#d2577f', '#e48aa8', '#c23f6c', '#f0b8c8')[R.integers(4)], 5, 4)
def bench(m):
    m.box(0, .42, 0, 2.2, .09, .52, '#8a7358'); [m.box(s * .8, -.1, 0, .22, .52, .46, '#a19c8f') for s in (-1, 1)]
def portal(m):
    """The old tunnel's front: a wall of cut stone with a moulding and a name plate, its arch as wide as the bore."""
    H, X, R, SP = 11.0, 15.0, 4.75, 2.9; n = (18, 12, 8)[m.l]; A = [(R * math.cos(t), SP + R * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; C = '#8d8a80'; rg = np.random.default_rng(3); row = (22, 11, 4)[m.l]; hh = (H + 1.5) / row
    for r in range(row):      # courses of stone, cut to the arch
        y0, y1 = -1.5 + r * hh, -1.5 + (r + 1) * hh; ym = (y0 + y1) / 2; w = R + .62 if ym < SP else math.sqrt(max(0, (R + .62) ** 2 - (ym - SP) ** 2)); cnt = (11, 5, 2)[m.l]
        for sd in (-1, 1):
            for q in range(cnt):
                x0, x1 = w + (X - w) * q / cnt, w + (X - w) * (q + 1) / cnt; k = rgb(C) * (.84 + .26 * rg.random()) * (1 - .18 * (ym < .4) - .10 * (ym > 8.6)); k = k * np.array((.93, 1.0, .84)) if rg.random() < .16 + .3 * (ym < 1.5) else k; g = .025 if m.l == 0 else 0; a, b = sorted((sd * x0, sd * x1)); face(m, a + g, b - g, y0 + g, y1 - g, -.60, k)
    for sd in (-1, 1): face(m, *sorted((sd * (R + .1), sd * X)), -1.5, SP, -.57, '#5f5d56')      # (the joints)
    for i in range(n):
        (x0, y0), (x1, y1) = A[i], A[i + 1]; o = lambda x, y, r: (x * r / R, SP + (y - SP) * r / R)
        a0, a1, b0, b1 = o(x0, y0, R + .75), o(x1, y1, R + .75), (x0, y0), (x1, y1); m.quad((*b0, -.72), (*b1, -.72), (*a1, -.72), (*a0, -.72), rgb('#a8a498') * (.92 + .14 * (i % 2)), both=True); m.quad((*b0, -.72), (*b1, -.72), (*b1, 3.9), (*b0, 3.9), '#7c796f', both=True)
        t0, t1 = max(a0[1], a1[1]), H; m.l < 9 and m.quad((a0[0], a0[1] - .1, -.575), (a1[0], a1[1] - .1, -.575), (a1[0], H, -.575), (a0[0], H, -.575), rgb(C) * .93, both=True)
    for sd in (-1, 1): m.box(sd * (R + .375), -1.5, -.36, .75, SP + 1.5, .72, '#a8a498'); m.box(sd * (R + .375), -1.5, 1.95, .74, SP + 1.55, 3.9, '#7c796f')
    m.box(0, H - .1, .3, 2 * X + .5, .55, 2.2, '#a8a498'); m.box(0, H - .5, -.5, 2 * X + .2, .4, .6, '#97948a'); m.box(0, 8.15, -.70, 6.2, 1.15, .22, '#d8d2c2'); text(m, '大禹嶺隧道', 0, 8.72, -.84, .80, '#7a2a20')
    for sd in (-1, 1): m.box(sd * X, -1.5, 2.2, .8, H + 1.4, 6.0, '#8d8a80')      # (its ends, back into the hill)


def retain(H, seed):
    """Six metres of a retaining wall as Taiwan's mountain roads have them: cut stones laid on the slant, a cap, drain holes, moss."""
    def f(m):
        rg = np.random.default_rng(seed); L = 3.3; lean = .10; n, c = ((12, max(3, round(H / .55))), (6, max(2, round(H / 1.1))), (2, 1))[m.l]; z = lambda y: -.35 + lean * y; m.quad((-L, -1.4, z(-1.4) + .03), (-L, H, z(H) + .03), (L, H, z(H) + .03), (L, -1.4, z(-1.4) + .03), '#59574f', both=True)
        for r in range(c):
            y0, y1 = -.2 + (H + .2) * r / c, -.2 + (H + .2) * (r + 1) / c
            for q in range(n):
                off = .5 * (r % 2); x0, x1 = -L + 2 * L * (q + off) / n, -L + 2 * L * (q + 1 + off) / n; x1 = min(x1, L)
                if x1 - x0 < .05: continue
                k = rgb('#84827a') * (.80 + .30 * rg.random()); k = k * (np.array((.90, 1.0, .78)) if rg.random() < .5 * (1 - r / c) + .1 else 1) * (1 - .16 * (r == 0)); g = .03 if m.l == 0 else 0; m.quad((x0 + g, y0 + g, z(y0)), (x0 + g, y1 - g, z(y1)), (x1 - g, y1 - g, z(y1)), (x1 - g, y0 + g, z(y0)), k)
        m.box(0, H, z(H) + .42, 2 * L, .22, 1.0, '#a19d92'); m.l == 0 and [m.box(x, 1.0, z(1.0) - .02, .12, .12, .10, '#2a2926') for x in (-2, 0, 2)]
    return f


def yard(m):
    """A forecourt of pale slabs, thirty metres by twelve."""
    n = (10, 5, 2)[m.l]; R = np.random.default_rng(9); m.box(0, -2.5, 0, 30, 2.42, 12, '#7f7c73')
    for i in range(n):
        for j in range(max(1, n * 2 // 5)): k = max(1, n * 2 // 5); m.box(-15 + (i + .5) * 30 / n, -.09, -6 + (j + .5) * 12 / k, 30 / n - (.05 if m.l < 2 else 0), .10, 12 / k - (.05 if m.l < 2 else 0), rgb('#a39f94') * (.92 + .12 * R.random()))
def cableway(m):
    """A farmer's goods lift: a timber trestle, a drum engine under a tin roof, wires going off down the slope, a crate of cabbages on its hook."""
    for s in (-1, 1): limb(m, [(s * 1.5, -1.5, -.6), (s * .35, 5.6, 0)], [.13, .11], '#7a674f', 7); limb(m, [(s * 1.5, -1.5, 1.4), (s * .35, 5.6, .2)], [.13, .11], '#7a674f', 7)
    m.box(0, 5.5, .1, 1.7, .22, .5, '#5d4e3e'); m.box(0, 2.4, .2, 2.0, .14, .14, '#7a674f'); m.lathe(0, 5.3, -.3, [(.34, 0), (.24, .06), (.34, .12)], 12, '#5b5f60', axis=(1, 0, 0))
    for x in (-.12, .22): limb(m, [(x, 5.55, -.3), (x, 5.0, -9), (x, 3.2, -24), (x, .2, -40), (x, -4.5, -58)], [.03] * 5, '#3a3d3e', 4)
    m.box(-.12, 3.05, -9.2, .05, 1.9, .05, '#3a3d3e'); m.box(-.12, 2.25, -9.2, 1.5, .85, 1.1, '#9a7a50')
    for k in range(9 if m.l == 0 else 4): blob(m, -.12 + (k % 3 - 1) * .42, 3.15 + .1 * (k // 6), -9.2 + (k // 3 - 1) * .34, .24, .22, .22, rgb('#8fb060') * (.9 + .05 * (k % 4)), 7, 5, lump=.1)
    i = len(m.V); [m.box(x, -1, z, .1, 3.3, .1, '#8d9290') for x in (-1.4, 1.4) for z in (-1, 1)]; ribs(m, -1.8, 1.8, 1.3, 2.7, -1.4, 2.25, TIN['blue']); m.box(0, .1, .1, 1.5, .9, .8, '#a8322a'); m.lathe(-.9, .55, .1, [(.45, 0), (.45, .5)], 12, '#5b5f60', axis=(1, 0, 0)); m.box(0, -1.2, 0, 3.4, 1.25, 2.8, '#8b877d'); turn(m, i, 0, 3.4, 0, 1.2)
    for k in range(3 if m.l < 2 else 0): m.box(3.0 + k * .7, .05, -1.2, .62, .4, .5, '#9a7a50'); [blob(m, 2.85 + k * .7 + q * .3, .5, -1.2, .17, .16, .17, '#8fb060', 6, 5) for q in (0, 1)]
def pheasants(m):
    """A Mikado pheasant and his hen: he blue-black, white bars across a long tail, a red face; half over life size, or nobody sees them."""
    def bird(x, z, yaw, cock):
        i = len(m.V); B = '#1c2440' if cock else '#7a5c3e'; k = 1.55 if cock else 1.3
        blob(m, 0, .28 * k, 0, .14 * k, .15 * k, .25 * k, B, 12, 9); limb(m, [(0, .34 * k, -.13 * k), (0, .45 * k, -.22 * k), (0, .51 * k, -.24 * k)], [.105 * k, .062 * k, .05 * k], B, 9); blob(m, 0, .53 * k, -.26 * k, .05 * k, .052 * k, .065 * k, '#b5241c' if cock else B, 9, 7); limb(m, [(0, .53 * k, -.31 * k), (0, .505 * k, -.375 * k)], [.018 * k, .004], '#c9b48a', 5)
        n = 9 if cock else 5; L = 1.1 if cock else .42
        for j in range(n): a, b = j / n, (j + 1) / n; w = lambda t: .085 * k * (1 - .8 * t); y = lambda t: (.32 - .10 * t + .22 * t * t) * k; q = lambda t: (.20 + L * t) * k; m.quad((-w(a), y(a), q(a)), (w(a), y(a), q(a)), (w(b), y(b), q(b)), (-w(b), y(b), q(b)), ('#eef0ee' if j % 2 else '#171c30') if cock else ('#8a6a48' if j % 2 else '#5a432e'), both=True)
        if cock and m.l < 2: [m.box(s * .135 * k, .29 * k, .06 * k, .012, .025 * k, .20 * k, '#eef0ee') for s in (-1, 1)]
        for s in (-1, 1): m.box(s * .05 * k, -.08, 0, .022, .24 * k, .022, '#6a645a')
        turn(m, i, yaw, x, 0, z)
    bird(0, 0, 1.2, True); bird(.9, .8, .3, False); bird(-1.0, 1.1, 2.4, False)
def tea_break(m):
    """A scooter on its stand, two helmets on the seat, a cloth on the wall with a flask and cups."""
    for z in (-.62, .62): m.ring(0, .27, z, .20, .075, 16, '#1f2022', (1, 0, 0), 7); m.lathe(-.05, .27, z, [(.13, 0), (.13, .1)], 10, '#b9bfc0', axis=(1, 0, 0))
    limb(m, [(0, .38, -.50), (0, .72, -.46), (0, 1.02, -.36)], [.10, .15, .10], '#d9dfe0', 9); m.box(0, .26, .05, .32, .12, .75, '#3a3d3e'); blob(m, 0, .58, .50, .19, .24, .42, '#d9dfe0', 12, 8); blob(m, 0, .82, .42, .16, .07, .40, '#2a2522', 12, 7); m.rod((-.32, 1.06, -.36), (.32, 1.06, -.36), .022, .022, 6, '#2a2522'); [m.rod((s * .26, 1.06, -.36), (s * .32, 1.32, -.38), .01, .01, 5, '#2a2522') for s in (-1, 1)]; [m.ball(s * .33, 1.36, -.38, .06, '#5b6a70', 8) for s in (-1, 1)]
    for z, c in ((.28, '#c8402a'), (.62, '#e0ab2a')): m.ball(0, 1.0, z, .15, c, 12)
    m.box(-2.4, -.6, .2, 2.8, 1.05, .55, '#8a867b'); m.box(-2.4, .45, .2, 1.3, .02, .5, '#a8322a'); m.lathe(-2.6, .47, .2, [(.065, 0), (.065, .27), (.05, .30), (.05, .36), (.01, .37)], 10, '#4f7a5e'); [m.lathe(-2.3 + q, .47, .15, [(.035, 0), (.045, .07), (.01, .05)], 8, '#efe6d2') for q in (0, .16)]


S1 = ('山產水果', ('#a8322a', '#fff4dc'), ('#e0ab2a', '#7a1f18', '水果')); S2 = ('高山茶行', ('#2f5a48', '#f6e6b0'), ('#a8322a', '#fff4dc', '烏龍茶')); S3 = ('雲海民宿', ('#33598a', '#ffffff'), ('#efe6d2', '#a8322a', '民宿')); S4 = ('大禹嶺小吃', ('#e0ab2a', '#7a1f18'), ('#2f5a48', '#f6e6b0', '牛肉麵'))
KIT = {'wl_shop': shop('a', 6.4, 2, '#d9cdb4', 'green', S1, 3, 'fruit'), 'wl_shopb': shop('b', 5.8, 3, '#cdd4cb', None, S2, 4), 'wl_shopc': shop('c', 7.0, 3, '#dcc3ac', 'red', S3, 5), 'wl_shopd': shop('d', 6.0, 2, '#cfcabf', 'blue', S4, 8, 'fruit'), 'wl_stall': stall('fruit', 3, 'green'), 'wl_stallb': stall('tea', 4, 'red'), 'wl_stallc': stall('soup', 5, 'blue'),
       'wl_gate': gate, 'wl_temple': temple, 'wl_strings': strings, 'wl_tea': tea_house, 'wl_lodge': lodge, 'wl_station': station, 'wl_police': police, 'wl_policeb': lambda m: police(m, '大禹嶺'), 'wl_deck': deck(9), 'wl_deckb': deck(18), 'wl_summit': summit, 'wl_three': stone3000, 'wl_crag': crag(3, 3.6, 7), 'wl_cragb': crag(8, 4.6, 9), 'wl_cragc': crag(14, 2.8, 6), 'wl_pavilion': pavilion, 'wl_weather': weather, 'wl_timber': timber, 'wl_block': blocks, 'wl_apron': apron, 'wl_apronw': floor, 'wl_portal': portal, 'wl_ret': retain(4.4, 1), 'wl_retb': retain(4.4, 2), 'wl_retlow': retain(2.6, 3), 'wl_rettall': retain(7.4, 4), 'wl_plaza': plaza, 'wl_yard': yard, 'wl_tub': tub, 'wl_bench': bench, 'wl_cable': cableway, 'wl_mikado': pheasants, 'wl_break': tea_break}


def main():
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:12}', *T)
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Wuling Pass (wuling treatment, 24 Dec 2026) — tools/wuling/kit.py', 'assets': A}, open(OUT, 'w'), separators=(',', ':'))
    print(os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
