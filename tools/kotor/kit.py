#!/usr/bin/env python3
"""Kotor's own models, in numpy (24 Dec 2026): the walls and the gate the ride leaves by, the cats that sleep on them, the road-keeper's house and an old carriage, a spring, a shepherd's stone hut, beehives, olive terraces, a painter at his easel, a goat on the parapet, a donkey under hams,
the café on the edge, the church on its island, a lantern boat. Three levels where a thing is seen from far; y up, the front −z.      python3 tools/kotor/kit.py      → models/kotor/boka.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from amalfi import kit as AM
from amalfi.kit import M, AX, UP, rgb, face, figure, pack, b64
STONE = ['#c2bdae', '#b9b4a5', '#c8c3b5', '#b3ae9f', '#bdb8a9']; COPE = '#d6d2c6'; TILE = ['#b0623f', '#9c5236', '#c07350', '#8f4a32']; WOOD = '#6b4c32'; GREEN = '#35557a'; LEAF = AM.LEAF
Rng = np.random.default_rng


def rough(m, x0, x1, y0, y1, z, seed, f, h=.42, w=.8, batter=0., hole=None):
    """A face of laid stones on the wall that looks along f; hole(x, y): no stone there."""
    R = Rng(seed); r = np.cross(UP, f); n = max(1, round((y1 - y0) / h)); hh = (y1 - y0) / n
    for i in range(n):
        x = x0; ya, yb = y0 + i * hh, y0 + (i + 1) * hh
        while x < x1 - .02:
            e = min(x1, x + w * R.uniform(.6, 1.5)); e = x1 if x1 - e < w * .4 else e
            if not (hole and hole((x + e) / 2, (ya + yb) / 2)): P = lambda a, y: r * a + f * (z - batter * (y - y0)) + UP * y; m.quad(P(x + .015, ya + .015), P(e - .015, ya + .015), P(e - .015, yb - .015), P(x + .015, yb - .015), rgb(STONE[R.integers(5)]) * R.uniform(.88, 1.06))
            x = e


def block(m, x, z, w, d, y0, y1, seed, far, h=.45, core='#a7a294', sides=(0, 1, 2, 3)):
    """A stone body: a core and laid stones on its faces."""
    m.box(x, y0, z, w, y1 - y0, d, core)
    if far > 1: return
    k = (1, 1.9)[far]; q = M(1)
    for s in sides: f = AX[s]; hw = (w if s % 2 == 0 else d) / 2; rough(q, -hw, hw, y0, y1, (d if s % 2 == 0 else w) / 2 + .03, seed + s, f, h * k, h * 1.9 * k)
    V = np.array(q.V) + [x, 0, z]; m.add(V, q.N, np.array(q.C), q.I)


def hip(m, x, y, z, w, d, h, over=.45, far=0, tone=0):
    """A hipped roof of clay tiles, in courses."""
    W, D = w / 2 + over, d / 2 + over; rl = max(0, W - D); n = (9, 4, 1)[far]; R = Rng(3 + tone); P = lambda sx, sz, t: (x + sx * (W + (rl - W) * t if W > D else W * (1 - t)), y + h * t, z + sz * (D * (1 - t) if W > D else D + (max(0, D - W) - D) * t))
    for i in range(n):
        a, b = i / n, (i + 1) / n; c = lambda: rgb(TILE[R.integers(4)]) * R.uniform(.92, 1.06); L = -.05 if far < 2 else 0
        lo = lambda p: (p[0], p[1] + L * 0, p[2])
        m.quad(lo(P(1, -1, a)), lo(P(-1, -1, a)), P(-1, -1, b), P(1, -1, b), c()); m.quad(P(-1, 1, a), P(1, 1, a), P(1, 1, b), P(-1, 1, b), c()); m.quad(P(1, 1, a), P(1, -1, a), P(1, -1, b), P(1, 1, b), c()); m.quad(P(-1, -1, a), P(-1, 1, a), P(-1, 1, b), P(-1, -1, b), c())
    m.box(x, y - .12, z, 2 * W, .14, 2 * D, '#8b5a40')


def door(m, x, y, z, w, h, col=GREEN, arch=False, f=0, frame=True):
    q = np.array([x, y, z], float)
    if frame: face(m, q - [0, .0, 0], AX[f], w + .36, h + .2, COPE, .05)
    face(m, q, AX[f], w, h, col, .08); r = np.cross(UP, AX[f])
    for t in (-.25, .25): face(m, q + r * w * t, AX[f], w * .38, h * .86, tuple(rgb(col) * .82), .09)


def window(m, x, y, z, w=.8, h=1.2, f=0, col=GREEN, lit=False):
    q = np.array([x, y, z], float); r = np.cross(UP, AX[f]); face(m, q - UP * .12, AX[f], w + .3, h + .26, COPE, .05); face(m, q, AX[f], w, h, '#f2c270' if lit else '#2a3238', .07)
    for s in (-1, 1): face(m, q + r * s * (w * .78), AX[f], w * .5, h, col, .10)


def merlons(m, x0, x1, y, z, d, far, step=2.3):
    n = max(1, round((x1 - x0) / step)); s = (x1 - x0) / n
    for i in range(n): m.box(x0 + (i + .5) * s, y, z, s * .56, 1.05, d, STONE[i % 5]); far < 2 and m.box(x0 + (i + .5) * s, y + 1.05, z, s * .62, .12, d + .1, COPE)


def zid(far, L=12.05, H=8.6):      # 12 m of the town wall
    m = M(3); block(m, 0, 1.1, L, 2.2, -7, H, 11, far, .62, sides=(0, 2)); m.box(0, H, .2, L, .28, .75, COPE); m.box(0, H, 2.1, L, .22, .5, COPE); merlons(m, -L / 2, L / 2, H + .28, .2, .7, far); m.box(0, H - 1.3, -.06, L, .22, .16, COPE); return m


def kula(far, H=12.4, w=7.4):      # a square tower of the wall
    m = M(4); block(m, 0, 0, w, w, -7, H, 21, far, .66); m.box(0, H, 0, w + .7, .5, w + .7, COPE); m.box(0, H + .5, 0, w + .4, .9, w + .4, STONE[1])
    for s in range(4):
        f = AX[s]; r = np.cross(UP, f)
        for t in (-1, 0, 1): p = r * t * w * .37 + f * (w / 2 - .1); m.box(p[0], H + 1.4, p[2], 1.25, 1.1, 1.25, STONE[(s + t) % 5])
        face(m, f * (w / 2) + UP * (H * .55), f, .5, 1.6, '#26241f', .06)
    return m


def vrata(far):      # the gate over the road: an arch 9.6 m wide between two towers, a blank tablet over it, a lamp in the vault
    m = M(5); R = Rng(6); half, spring, d0, d1, top = 4.8, 4.3, -2.6, 2.6, 11.2; hole = lambda x, y: abs(x) < half + .1 and y < spring + math.sqrt(max(0, 1 - (x / (half + .1)) ** 2)) * 3.1; n = (16, 10, 6)[far]
    arc = [(half * math.cos(math.pi * i / n), spring + 3.0 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for z, f in ((d0, 0), (d1, 2)):
        s = -1 if f == 0 else 1
        for (a, b), (c, d) in zip(arc, arc[1:]): m.quad((a, b, z), (c, d, z), (c, top, z), (a, top, z), '#aaa597', both=True)      # (over the arch)
        if far < 2: rough(m, -half - .1, half + .1, spring, top, abs(z) + .02, 31 + f, AX[f], .55 * (1, 1.8)[far], 1.0 * (1, 1.8)[far], 0, hole)
        for i in range(n * (2 if far < 1 else 1)):      # the arch's own stones
            k = n * (2 if far < 1 else 1); t0, t1 = math.pi * (i + .03) / k, math.pi * (i + .97) / k; q = lambda t, r: ((half + r) * math.cos(t), spring + (3.0 + r) * math.sin(t), z + s * .10); m.quad(q(t0, 0), q(t1, 0), q(t1, .8), q(t0, .8), rgb(COPE) * R.uniform(.88, 1.02), both=True)
        for x in (-1, 1): m.box(x * (half + .4), -3, z + s * .06, .8, spring + 3, .14, COPE)
    for (a, b), (c, d) in zip(arc, arc[1:]): m.quad((c, d, d0), (a, b, d0), (a, b, d1), (c, d, d1), rgb('#8f8a7c') * R.uniform(.9, 1.05), both=True)
    m.box(0, top, 0, 2 * half + .4, .45, d1 - d0 + .7, COPE); merlons(m, -half, half, top + .45, d0 + .15, .8, far); merlons(m, -half, half, top + .45, d1 - .15, .8, far)
    for s in (-1, 1): block(m, s * (half + 2.9), 0, 5.0, 7.0, -7, top + 1.6, 40 + s, far, .62); m.box(s * (half + 2.9), top + 1.6, 0, 5.5, .45, 7.5, COPE); [m.box(s * (half + 2.9) + a * 1.9, top + 2.05, b * 2.9, 1.15, 1.05, 1.15, STONE[(a + b) % 5]) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; far < 2 and [face(m, np.array([s * (half + 2.9), 5.6, 3.5 * q]), AX[0 if q < 0 else 2], .55, 1.8, '#26241f', .06) for q in (-1, 1)]
    m.box(0, 8.55, d0 - .16, 2.6, 1.7, .2, COPE); m.box(0, 8.75, d0 - .28, 2.0, 1.3, .1, '#b9b4a6')
    for s in (-1, 1):      # two iron lanterns, two long pennants
        for z in (d0 - .75, d1 + .75): m.rod((s * (half + .5), 4.9, z * .8), (s * (half + .5), 5.0, z * 1.05), .05, .05, 5, '#26282a'); m.lathe(s * (half + .5), 4.05, z * 1.05, [(.02, 0), (.20, .12), (.26, .7), (.06, .95)], 6, '#ffd48a', 1.0)
        m.quad((s * (half + 2.9) - .6, 9.6, d0 - 1.1), (s * (half + 2.9) + .6, 9.6, d0 - 1.1), (s * (half + 2.9) + .5, 6.4, d0 - 1.05), (s * (half + 2.9) - .5, 6.4, d0 - 1.05), '#b8252a', both=True); m.box(s * (half + 2.9), 9.55, d0 - 1.1, 1.5, .1, .1, '#c9a24a')
    return m


def cat(m, x, y, z, yaw, c, pose, k=1.):
    ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a, b, d: (x + (a * ca + d * sa) * k, y + b * k, z + (-a * sa + d * ca) * k); c2 = tuple(np.clip(rgb(c) * 1.12, 0, 255))
    if pose == 'sit':
        m.lathe(*T(0, 0, 0), [(.12 * k, 0), (.15 * k, .10 * k), (.10 * k, .30 * k), (.05 * k, .38 * k)], 8, c); m.ball(*T(0, .44, -.05), .095 * k, c2, 8); m.rod(T(.10, .03, .08), T(.34, .05, .02), .03 * k, .02 * k, 5, c); hx = (0, .52, -.05)
        for s in (-1, 1): m.rod(T(s * .05, .28, -.08), T(s * .055, 0, -.12), .03 * k, .03 * k, 5, c2)
    elif pose == 'loaf': m.ball(*T(0, .11, .02), .17 * k, c, 9, sy=.72); m.ball(*T(0, .22, -.17), .09 * k, c2, 8); m.rod(T(.10, .06, .16), T(.18, .05, -.10), .032 * k, .025 * k, 5, c); hx = (0, .30, -.17)
    else:      # (stretched out along the wall, the head up, a paw and the tail over the edge)
        for a, r, up in ((-.18, .125, .12), (-.04, .115, .10), (.10, .125, .11), (.22, .145, .13)): m.ball(*T(a, up, .02), r * k, c, 9, sy=.88)
        m.ball(*T(-.33, .22, -.03), .095 * k, c2, 9); m.rod(T(-.22, .13, 0), T(-.31, .19, -.02), .075 * k, .07 * k, 7, c); m.rod(T(.33, .10, .02), T(.52, .02, -.10), .03 * k, .026 * k, 5, c); m.rod(T(.52, .02, -.10), T(.55, -.22, -.20), .026 * k, .016 * k, 5, c); m.rod(T(-.24, .07, -.08), T(-.26, -.16, -.19), .032 * k, .03 * k, 5, c2); m.rod(T(.20, .06, -.10), T(.02, .035, -.17), .035 * k, .03 * k, 5, c2); hx = (-.33, .30, -.03)
    for s in (-1, 1): m.rod(T(hx[0] + s * .05, hx[1] - .02, hx[2]), T(hx[0] + s * .06, hx[1] + .07, hx[2]), .035 * k, .004, 4, c)


def macke(far):      # a low wall in the first sun, and Kotor's cats on it (a good deal over life size)
    m = M(8); block(m, 0, .35, 5.6, .7, -1.5, 1.02, 61, far, .3); m.box(0, 1.02, .35, 5.8, .14, .9, COPE); k = 2.0
    for x, yaw, c, p in ((-2.2, .3, '#d8822e', 'sit'), (-1.0, .0, '#3a3634', 'loaf'), (.45, .1, '#cfc4ae', 'lie'), (1.75, -.4, '#8d8478', 'sit'), (2.45, .2, '#c77a34', 'loaf')): cat(m, x, 1.16, .3, yaw, c, p, k if far < 2 else k * 1.05)
    return m


def cestar(far):      # the road-keeper's house: two rooms of grey stone, a hipped roof, an arched door, green shutters, a bench, his barrow
    m = M(10); block(m, 0, 0, 10.4, 6.4, -4, 4.5, 71, far, .44); hip(m, 0, 4.5, 0, 10.4, 6.4, 2.3, .5, far); door(m, 0, .1, -3.2, 1.25, 2.4); [window(m, x, 1.35, -3.2, .85, 1.3, lit=x < 0) for x in (-3.2, 3.2)]; [window(m, s * 5.2, 1.35, 0, .8, 1.2, 1 if s > 0 else 3) for s in (-1, 1)]
    m.box(2.9, 5.2, .6, .8, 2.3, .8, STONE[1]); m.box(2.9, 7.5, .6, 1.0, .16, 1.0, COPE); m.box(-3.2, 0, -4.1, 2.4, .10, .5, WOOD) if far > 1 else [m.box(-3.2, .42, -4.0, 2.4, .08, .45, WOOD), m.box(-4.2, 0, -4.0, .2, .42, .4, STONE[2]), m.box(-2.2, 0, -4.0, .2, .42, .4, STONE[2])]
    m.box(1.9, 2.5, -3.32, 1.7, .5, .08, '#f0ead8'); m.box(1.9, 2.56, -3.37, 1.5, .38, .02, '#1f4f7a')
    if far < 2:
        for x in (-1.1, 1.1, 4.5): m.lathe(x, 0, -3.8, [(.18, 0), (.26, .42), (.22, .46)], 9, '#a8573a'); [m.ball(x + dx, .62 + dy, -3.8 + dz, .17, c, 5) for dx, dy, dz, c in ((-.1, 0, 0, LEAF[1]), (.12, .08, .05, LEAF[3]), (0, .22, -.05, '#c8322b'), (.1, .2, .1, '#d8486a'))]
        R = Rng(5); [m.ball(-5.0 + R.uniform(-.2, .9), R.uniform(.3, 4.2), -3.32 - R.uniform(0, .15), R.uniform(.15, .3), rgb(LEAF[R.integers(4)]) * R.uniform(.85, 1.1), 5) for _ in range((70, 30)[far])]
    return m


def wheel(m, x, y, z, r, far, col='#4a3626', axis=(1, 0, 0), spokes=10):
    m.ring(x, y, z, r, .055, (20, 12, 8)[far], col, axis, 4); m.ball(x, y, z, .12, '#2c2722', 6)
    if far < 2: [m.rod((x, y, z), (x, y + math.cos(t) * r, z + math.sin(t) * r), .03, .025, 4, col) for t in np.linspace(0, 2 * math.pi, spokes, endpoint=False)]


def kocija(far):      # the mail coach this road was built for, 1884, put out to grass
    m = M(12); c = '#7c2a24'; y0 = .95; P = [(-1.25, y0 + .25), (-1.05, y0), (1.05, y0), (1.25, y0 + .25), (1.38, y0 + 1.0), (1.3, y0 + 1.75), (-1.3, y0 + 1.75), (-1.38, y0 + 1.0)]      # (z, y): its side
    for s in (-1, 1):
        X = s * .78
        for (a, b), (d, e) in zip(P[1:-1], P[2:]): m.quad((X, P[0][1], P[0][0]), (X, b, a), (X, e, d), (X, e, d), c, both=True)
        m.box(X + s * .02, y0 + .95, 0, .05, .66, .62, '#20262a'); [m.box(X + s * .02, y0 + 1.0, q * .85, .05, .56, .46, '#20262a') for q in (-1, 1)]; m.box(X + s * .03, y0 + .12, 0, .04, .76, .72, '#94382e'); [wheel(m, s * .98, r, z, r, far) for r, z in ((.68, 1.35), (.52, -1.55))]
    for (a, b), (d, e) in zip(P, P[1:] + P[:1]): m.quad((-.78, b, a), (.78, b, a), (.78, e, d), (-.78, e, d), '#6a231e' if b < y0 + 1.6 else '#2a2624', both=True)
    m.box(0, y0 + 1.75, 0, 1.75, .1, 2.8, '#2a2624'); m.box(0, y0 + .45, -1.75, 1.3, .12, .55, '#4a3626'); m.box(0, y0 + .5, -1.55, 1.3, .5, .1, '#4a3626'); [m.box(x, y0 + 1.85, z, .7, .42, .55, k) for x, z, k in ((-.35, .5, '#7a5636'), (.4, .3, '#4a5a3a'), (0, -.6, '#8a6a44'))]
    [m.rod((s * .25, .62, -1.9), (s * .3, .25, -4.4), .05, .04, 5, '#4a3626') for s in (-1, 1)]; [m.lathe(s * .95, y0 + 1.1, -1.25, [(.05, 0), (.11, .1), (.11, .3), (.03, .42)], 6, '#e8b95a', .5) for s in (-1, 1)]; return m


def izvor(far):      # a roadside spring: a niche of dressed stone, water from an iron spout, a long trough, moss
    m = M(14); block(m, 0, .9, 6.4, 1.8, -3, 3.1, 81, far, .38); m.box(0, 3.1, .8, 6.8, .22, 2.2, COPE); m.box(0, 3.32, .8, 3.2, .75, 1.5, STONE[2]); m.box(0, 4.07, .8, 3.5, .18, 1.8, COPE); n = 12; face(m, np.array([0, .3, -.02]), AX[0], 1.9, 1.5, '#5a5a50', .06)
    for i in range(n): a, b = math.pi * i / n, math.pi * (i + 1) / n; m.quad((.95 * math.cos(a), 1.8 + .9 * math.sin(a), -.09), (.95 * math.cos(b), 1.8 + .9 * math.sin(b), -.09), (0, 1.8, -.09), (0, 1.8, -.09), '#5a5a50', both=True); m.quad(*[((.95 + r) * math.cos(t), 1.8 + (.9 + r) * math.sin(t), -.12) for t, r in ((a, 0), (b, 0), (b, .28), (a, .28))], COPE, both=True)
    m.rod((0, 1.35, 0), (0, 1.32, -.5), .05, .05, 6, '#3a3c3c'); m.rod((0, 1.30, -.5), (0, .60, -.62), .035, .06, 6, '#d6eaf0')
    for z, w in ((-1.32, .16), (-.22, .16)): m.box(0, -.4, z, 4.8, 1.0, w, STONE[0])
    [m.box(s * 2.4, -.4, -.77, .18, 1.0, 1.26, STONE[2]) for s in (-1, 1)]; m.box(0, -.2, -.77, 4.7, .68, 1.0, '#3c6a70', gloss=.9); m.quad((2.0, .5, -1.0), (1.0, .5, -1.0), (1.0, .5, -.5), (2.0, .5, -.5), '#8fc0c4')
    if far < 2: R = Rng(3); [m.ball(R.uniform(-3, 3), R.choice([.0, .62, 3.2]) + R.uniform(-.05, .1), -1.35 if R.random() < .6 else -.05, R.uniform(.07, .16), rgb('#5b7a3a') * R.uniform(.8, 1.2), 4, sy=.6) for _ in range((90, 40)[far])]
    return m


def koliba(far):      # a shepherd's round hut of dry stone, its roof laid in rings; a low pen wall
    m = M(16); R = Rng(9); n = (26, 16, 9)[far]; k = (15, 8, 4)[far]; prof = lambda t: (2.9 * (1 - .06 * t * 2.2), 2.3 * t * 1.0) if t < .5 else (2.72 * (1 - ((t - .5) * 2) ** 1.5) + .35, 1.15 + (t - .5) * 2 * 3.1)
    for j in range(k):
        (r0, y0), (r1, y1) = prof(j / k), prof((j + 1) / k); y0 = -2 if j == 0 else y0
        for i in range(n):
            a, b = 2 * math.pi * (i + .5 * (j % 2)) / n, 2 * math.pi * (i + 1 + .5 * (j % 2)) / n; e = R.uniform(-.05, .07) * (far < 2); m.quad(*[(math.sin(t) * (r + e), y, -math.cos(t) * (r + e)) for t, r, y in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))], rgb(STONE[R.integers(5)]) * R.uniform(.82, 1.05), both=True)
        if j: m.lathe(0, y0 - .02, 0, [(r0 - .3, 0), (r0 + .06, 0), (r0 + .06, .05)], n, '#8f8b7e')
    m.lathe(0, 4.2, 0, [(.42, 0), (.40, .25), (.01, .5)], 8, STONE[3]); face(m, np.array([0, -.2, -2.62]), AX[0], 1.15, 1.9, '#1f1d1a', .30); m.box(0, 1.65, -2.95, 1.9, .28, .5, COPE); [m.box(s * .75, -1, -2.92, .36, 2.7, .5, STONE[2]) for s in (-1, 1)]
    for a in np.linspace(.6, 2.3, (13, 7, 5)[far]): x, z = 3.2 + 4.2 * math.sin(a), -4.2 * math.cos(a) + .4; m.box(x, -1.5, z, (1.05, 1.9, 2.6)[far], 2.5 + R.uniform(-.12, .12), .62, STONE[R.integers(5)], yaw=-a + R.uniform(-.1, .1))
    return m


def kosnice(far):      # beehives in many colours on a stone shelf
    m = M(18); block(m, 0, .3, 8.6, 1.5, -2, .42, 91, far, .28); R = Rng(2)
    for i, c in enumerate(('#e0b33a', '#4a86b0', '#e9e2d0', '#8a7ab0', '#d0603a', '#7fb0c4', '#e9d27a', '#b04a3e')): x = -3.7 + i * 1.06; two = i % 3 != 1; m.box(x, .42, .3, .74, .62, .8, c); two and m.box(x, 1.06, .3, .74, .52, .8, tuple(rgb(c) * .93)); h = 1.58 if two else 1.04; m.box(x, h, .3, .9, .10, .96, '#9aa0a0'); m.box(x, .50, -.13, .42, .07, .04, '#241f1a'); far < 2 and R.random() < .6 and m.box(x + .1, h + .1, .3, .36, .18, .3, STONE[i % 5])
    return m


def slikar(far):      # a painter at his easel, and on the canvas the two bays as the rider sees them now
    m = M(20); k = 1.25; E = lambda x, y, z: (x * k, y * k, z * k)
    for a, b in (((-.55, 0, -.25), (-.08, 2.15, .1)), ((.55, 0, -.25), (.08, 2.15, .1)), ((0, 0, .75), (0, 2.1, .12))): m.rod(E(*a), E(*b), .045, .035, 5, '#8a6440')
    m.box(0, .82 * k, -.17 * k, 1.5 * k, .06 * k, .12 * k, '#8a6440'); W, y0, H = .82, .88, 1.08; z = lambda y: -.17 + .16 * (y - .88) / 1.2      # (it leans back; its painted side −z, toward the road)
    Q = lambda x0, x1, ya, yb, c, d=.02: m.quad(E(x1, ya, z(ya) - d), E(x0, ya, z(ya) - d), E(x0, yb, z(yb) - d), E(x1, yb, z(yb) - d), c, both=True)
    Q(-W - .05, W + .05, y0 - .04, y0 + H + .04, '#f3efe4', 0); Q(-W, W, y0 + .62, y0 + H, '#8fc0e0'); Q(-W, W, y0 + .56, y0 + .64, '#f2dcae', .022); Q(-W, W, y0 + .20, y0 + .57, '#2f78a8', .024)
    tri = lambda a, b, c, col, d: m.quad(*[E(x, y0 + y, z(y0 + y) - d) for x, y in (a, b, c, c)], col, both=True)
    tri((-W, .56), (.1, .56), (-.42, .82), '#7d93ac', .026); tri((-.1, .56), (W, .56), (.45, .86), '#6f87a4', .027); tri((-W, .16), (-.05, .50), (-W, .60), '#4d7046', .03); tri((-.32, .24), (.40, .50), (-.02, .66), '#5f7f4a', .031); tri((.25, .16), (W, .16), (W, .74), '#b9b2a0', .032); Q(-W, W, y0, y0 + .20, '#c9b98e', .034); Q(-W, W, y0 + .13, y0 + .16, '#5d5348', .036); Q(.10, .26, y0 + .33, y0 + .36, '#ffffff', .036)
    x, z0, g = 1.42 * k, -.62 * k, 1.2; n = (9, 7, 5)[far]      # (he stands beside it, one arm out to the canvas with the brush, the palette in the other)
    [m.lathe(x + s * .11 * g, 0, z0, [(.08 * g, 0), (.10 * g, .86 * g)], n, '#3d4a5c') for s in (-1, 1)]; m.lathe(x, .84 * g, z0, [(.17 * g, 0), (.22 * g, .40 * g), (.17 * g, .56 * g), (.06 * g, .62 * g)], n, '#4a78a8'); m.ball(x, 1.63 * g, z0, .13 * g, '#c9926c', n + 1); m.lathe(x, 1.68 * g, z0, [(.31 * g, 0), (.30 * g, .03 * g), (.16 * g, .05 * g), (.13 * g, .17 * g), (.01, .2 * g)], 12, '#d9b86a')
    m.rod((x - .20 * g, 1.36 * g, z0), (x - .46 * g, 1.28 * g, z0 + .06), .055 * g, .05 * g, 6, '#4a78a8'); m.rod((x - .46 * g, 1.28 * g, z0 + .06), (x - .72 * g, 1.42 * g, z0 + .22), .045 * g, .04 * g, 6, '#c9926c'); m.rod((x - .72 * g, 1.42 * g, z0 + .22), (x - .93 * g, 1.50 * g, z0 + .34), .015, .012, 4, '#6b4c32')
    m.rod((x + .20 * g, 1.36 * g, z0), (x + .30 * g, 1.02 * g, z0 - .10), .055 * g, .05 * g, 6, '#4a78a8'); m.rod((x + .30 * g, 1.02 * g, z0 - .10), (x + .10 * g, 1.02 * g, z0 - .36), .045 * g, .04 * g, 6, '#c9926c'); m.lathe(x + .05 * g, 1.03 * g, z0 - .42, [(.24 * g, 0), (.24 * g, .02), (.01, .021)], 10, '#c79a62'); [m.ball(x + dx, 1.06 * g, z0 - .42 + dz, .045, c, 5) for dx, dz, c in ((-.12, .05, '#c8322b'), (.05, .13, '#e0b33a'), (.18, 0, '#2f78a8'), (.04, -.13, '#ffffff'))]; m.box(-.95 * k, 0, -.2 * k, .5, .45, .4, '#7a5636'); [m.lathe(-.95 * k + x, .45, -.2 * k, [(.04, 0), (.04, .14)], 6, c) for x, c in ((-.14, '#c8322b'), (0, '#e0b33a'), (.14, '#2f78a8'))]; return m


def beast(m, L, H, w, c, c2, legs, far, head, ears=.2, neck=(.5, .45)):
    """A four-legged body along z, its head at −z: length, height at the shoulder, width."""
    n = (10, 7, 5)[far]; b = H * .62; m.rod((0, b, -L * .42), (0, b * .98, L * .42), w * .52, w * .56, n, c); [m.ball(0, b * q, z, w * r, c, n) for z, r, q in ((-L * .42, .54, 1.02), (L * .42, .58, .99), (0, .60, .94))]
    for s in (-1, 1):
        for z in (-L * .40, L * .40): m.rod((s * w * .30, b * .9, z), (s * w * .32, b * .42, z + .04 * L), w * .19, w * .10, n - 2, c); m.rod((s * w * .32, b * .44, z + .04 * L), (s * w * .32, .0, z), w * .10, w * .085, n - 2, legs)
    hz, hy = -L * .42 - neck[0] * H, b + neck[1] * H; m.rod((0, b * 1.05, -L * .40), (0, hy, hz), w * .36, w * .23, n, c); m.rod((0, hy + .02 * H, hz + .03 * H), (0, hy - head * .55, hz - head * .85), w * .26, w * .15, n, c); m.ball(0, hy, hz, w * .27, c, n); m.ball(0, hy - head * .55, hz - head * .85, w * .16, c2, n)
    return hy, hz


def jarac(far):      # a billy goat standing on the parapet, ringed horns against the sky (its wall is the road's own)
    m = M(22); hy, hz = beast(m, 1.35, 1.25, .62, '#e6dfd0', '#5a4636', '#4a3a2e', far, .42)
    for s in (-1, 1):
        P = [(s * (.07 + .10 * t + .10 * t * t), hy + .10 + .62 * math.sin(t * 2.0), hz + .02 + .62 * t ** 1.4) for t in np.linspace(0, 1, 8)]; [m.rod(a, b, .062 * (1 - .10 * i), .062 * (1 - .10 * (i + 1)), 6, ['#6d5c46', '#59493a'][i % 2]) for i, (a, b) in enumerate(zip(P, P[1:]))]; m.rod((s * .13, hy + .02, hz + .03), (s * .36, hy - .10, hz + .06), .05, .015, 5, '#cfc4b0'); m.ball(s * .115, hy + .03, hz - .13, .028, '#1c1814', 5)
    m.rod((0, hy - .25, hz - .30), (0, hy - .55, hz - .22), .06, .01, 6, '#cfc4b0'); m.ring(0, hy - .28, hz + .20, .19, .025, 10, '#8a3a2a', (0, .6, -1)); m.ball(0, hy - .50, hz + .13, .07, '#c9a24a', 7, gloss=.6); m.rod((0, .92, .60), (0, 1.12, .78), .06, .03, 5, '#e6dfd0'); m.box(0, -.9, 0, .1, .1, .1, '#a7a294'); return m


def magarac(far):      # a donkey under two baskets of hams, his man asleep against the wall beside him
    m = M(24); hy, hz = beast(m, 1.65, 1.5, .72, '#7f766c', '#d8cfc0', '#6a6259', far, .55, neck=(.34, .42)); b = 1.5 * .62
    for s in (-1, 1): m.rod((s * .10, hy + .1, hz + .06), (s * .22, hy + .62, hz + .12), .075, .02, 6, '#6a6259'); m.ball(s * .14, hy + .02, hz - .16, .032, '#1c1814', 5); m.lathe(s * .66, b - .28, .02, [(.26, 0), (.34, .30), (.36, .62), (.30, .60)], 10, '#a8824e'); [(m.ball(s * .66 + dx, b + .42 + dy, dz, .17, '#9a4a34', 7, sy=1.4), m.rod((s * .66 + dx, b + .55 + dy, dz), (s * .66 + dx * 1.3, b + .95 + dy, dz * 1.3), .035, .03, 5, '#efe6d2')) for dx, dy, dz in ((-.10, 0, -.14), (.12, .04, .12), (.02, .08, -.02))]
    m.box(0, b + .36, .02, 1.0, .10, .75, '#8a3a2a'); m.box(0, b + .46, .02, .70, .05, .60, '#d9b86a'); m.rod((0, b + .2, .75), (0, b - .55, .92), .035, .02, 5, '#6a6259'); m.ball(0, b - .6, .93, .07, '#3a332c', 5)
    block(m, 1.9, .9, 2.4, .7, -1.2, 1.0, 95, far, .3); x, z = 1.8, .30; m.box(x, .0, z, .52, .28, .42, '#3d4a5c'); m.lathe(x, .26, z + .08, [(.22, 0), (.25, .35), (.16, .58)], 9, '#e9e4d6'); m.ball(x, 1.0, z + .02, .135, '#c9926c', 8); m.lathe(x, 1.0, z - .02, [(.30, 0), (.28, .03), (.15, .06), (.02, .16)], 12, '#d9b86a'); [m.rod((x + s * .13, .2, z - .15), (x + s * .18, .10, z - 1.0), .10, .07, 6, '#3d4a5c') for s in (-1, 1)]; [m.ball(x + s * .18, .13, z - 1.08, .09, '#3a2c22', 6) for s in (-1, 1)]; return m


def suncobran(m, x, z, r, c, far, y=2.35, both=2):
    m.rod((x, 0, z), (x, y + .5, z), .035, .03, 6, '#e8e2d4'); n = (12, 8, 6)[far]
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m.quad((x + r * math.cos(a), y, z + r * math.sin(a)), (x + r * math.cos(b), y, z + r * math.sin(b)), (x, y + .55, z), (x, y + .55, z), c if both == 1 or i % 2 else '#f3eee0', both=True)


def kafe(far):      # the café on the edge: a terrace on a stone foot, a glass and timber front, parasols, tables at the rail. The road's side −z
    m = M(26); W, D = 22, 9.5; block(m, 0, D / 2, W, D, -14, -.02, 101, far, .6); m.box(0, -.02, D / 2, W + .3, .10, D + .3, '#c4b79c'); m.box(-6.4, .08, 4.4, 8.6, 3.2, 5.4, '#efe9dc'); m.box(-6.4, 3.28, 4.1, 10.0, .22, 7.2, '#5d5148'); far < 2 and [m.box(-10.2 + i * .92, 3.5, 4.1, .12, .08, 7.0, '#7a6a5c') for i in range(10)]
    for i in range(4): m.box(-9.4 + i * 2.05, .35, 1.66, 1.75, 2.55, .06, '#ffd9a0' if i % 2 else '#f2c98c', glow=.30); m.box(-9.4 + i * 2.05 - 1.0, .08, 1.64, .12, 3.0, .12, '#5d5148')
    m.box(-6.4, 2.95, 1.45, 6.2, .55, .12, '#1f4f7a'); m.box(-6.4, 3.02, 1.38, 5.8, .40, .02, '#f0ead8'); [m.box(-6.4 + x, 3.10, 1.36, w, .24, .02, '#1f4f7a') for x, w in ((-1.9, .5), (-1.1, .7), (-.1, .8), (.9, .5), (1.8, .8))]
    for i in range((12, 12, 4)[far]): x = -W / 2 + .3 + i * (W - .6) / ((12, 12, 4)[far] - 1); m.box(x, .08, D - .1, .10, 1.0, .10, '#5d5148')
    m.box(0, 1.02, D - .1, W, .09, .14, '#8a6440'); m.box(0, .55, D - .1, W, .05, .06, '#5d5148'); [m.box(s * (W / 2 - .05), 1.02, D * .72, .14, .09, D * .5, '#8a6440') for s in (-1, 1)]
    for x, z, c in ((.6, 2.6, '#c8322b'), (4.6, 2.4, '#1f4f7a'), (8.6, 2.6, '#c8322b'), (1.6, 6.7, '#1f4f7a'), (5.6, 6.8, '#c8322b'), (9.4, 6.7, '#1f4f7a')):
        suncobran(m, x, z, 1.75, c, far); m.lathe(x + .1, .08, z, [(.06, 0), (.05, .68), (.52, .72), (.52, .76), (.01, .77)], 10, '#efe9dc')
        if far < 2: [(m.box(x + dx, .50, z + dz, .44, .06, .44, '#8a6440'), m.box(x + dx * 1.24, .50, z + dz * 1.24, .44 if dz else .06, .5, .06 if dz else .44, '#8a6440'), m.box(x + dx, .08, z + dz, .3, .42, .3, '#5d5148')) for dx, dz in ((.95, 0), (-.95, 0), (0, .95), (0, -.95))]
    return m


def otok(far):      # the church on its island: a stone quay round it, a white church under a blue-green dome, a round bell tower, the keeper's house, cypresses
    m = M(28); n = (40, 26, 14)[far]; R = Rng(8); rx, rz = 46, 25; ring = lambda k, y: [(math.cos(t) * rx * k * (1 + .05 * math.sin(3 * t)), y, math.sin(t) * rz * k * (1 + .05 * math.sin(3 * t))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    A, B, C = ring(1.06, -4), ring(1.0, 1.5), ring(.97, 1.5)
    for i in range(n): j = (i + 1) % n; m.quad(A[i], A[j], B[j], B[i], rgb(STONE[R.integers(5)]) * R.uniform(.85, 1), both=True); m.quad(B[i], B[j], (0, 1.52, 0), (0, 1.52, 0), '#c9c2ae', both=True)
    m.lathe(0, 0, 0, [(.1, 0), (.1, .1)], 4, STONE[0]); W = '#efe9da'
    m.box(0, 1.5, 0, 25, 9.5, 12.5, W); hip(m, 0, 11.0, 0, 25, 12.5, 3.4, .6, far); m.box(8.4, 1.5, 0, 9.6, 14, 9.6, W); m.lathe(8.4, 15.5, 0, [(4.7, 0), (4.7, 1.9), (4.95, 2.0), (4.8, 2.3), (4.2, 4.0), (3.0, 5.5), (1.3, 6.5), (.5, 6.75), (.5, 7.8), (.05, 8.7)], (24, 14, 8)[far], '#4f8f8a'); m.lathe(8.4, 15.4, 0, [(4.72, 0), (4.72, 1.95)], (24, 14, 8)[far], W)
    m.lathe(-15.5, 1.5, 2, [(2.7, 0), (2.5, 17.5), (3.0, 17.7), (3.0, 18.2)], (18, 12, 7)[far], W); m.lathe(-15.5, 19.7, 2, [(2.2, 0), (2.2, 3.6), (2.6, 3.8), (2.5, 4.2), (1.5, 5.8), (.2, 6.7), (.05, 8.0)], (16, 10, 7)[far], '#4f8f8a'); m.lathe(-15.5, 19.68, 2, [(2.22, 0), (2.22, 3.62)], (16, 10, 7)[far], W)
    if far < 2: [face(m, np.array([-15.5, 20.4, 2]) + AX[s] * 2.05, AX[s], 1.1, 2.4, '#2a2a28', .2) for s in range(4)]; [face(m, np.array([x, 4.4, -6.25]), AX[0], 1.3, 3.4, '#2a3238', .06) for x in (-9, -4.5, 0)]; [face(m, np.array([x, 4.4, 6.25]), AX[2], 1.3, 3.4, '#2a3238', .06) for x in (-9, -4.5, 0)]; [face(m, np.array([8.4 + AX[s][0] * 4.8, 11.6, AX[s][2] * 4.8]), AX[s], 1.5, 1.9, '#2a3238', .06) for s in range(4)]
    m.box(25, 1.5, 6, 11, 6.2, 8, '#e2d3b4'); hip(m, 25, 7.7, 6, 11, 8, 2.3, .5, far, 1); far < 2 and [window(m, 25 + x, 4.6, 2, .9, 1.5) for x in (-3, 0, 3)]
    for x, z, h in ((-27, -5, 13), (-31, 2, 15), (-24, 10, 12), (20, -10, 14), (33, -7, 12), (36, 2, 13), (15, 13, 11)): m.lathe(x, 1.5, z, [(.3, 0), (1.3, 1.2), (1.75, h * .35), (1.2, h * .7), (.05, h)], (9, 7, 5)[far], '#35502e')
    m.box(0, .3, -24.5, 14, 1.2, 5, STONE[2]); return m


def fenjer(far):      # a lantern boat of Boat Night: a dark hull, a tall frame of bare laths (its lamps are drawn by boat-night.js)
    m = M(30); L = 5.2; P = [(-L, .0, .95), (-L * .62, .85, .62), (0, 1.15, .55), (L * .7, .95, .62), (L, .55, .80)]
    for (z0, w0, y0), (z1, w1, y1) in zip(P, P[1:]):
        for s in (-1, 1): m.quad((s * w0, y0, z0), (s * w1, y1, z1), (s * w1 * .55, -.35, z1), (s * w0 * .55, -.35, z0), '#2b3a46', both=True); m.quad((s * w0, y0, z0), (s * w1, y1, z1), (s * w1 * .98, y1 + .14, z1), (s * w0 * .98, y0 + .14, z0), '#c9b98e', both=True)
        m.quad((-w0, y0 - .3, z0), (w0, y0 - .3, z0), (w1, y1 - .3, z1), (-w1, y1 - .3, z1), '#6b4c32', both=True)
    m.rod((0, .3, 0), (0, 6.4, 0), .06, .04, 5, '#8a6440'); [m.rod((0, 6.3, 0), (0, .8, z), .02, .02, 4, '#8a6440') for z in (-L * .95, L * .9)]; [figure(m, x, .35, z, t, c, '#2a3140', far=min(2, far + 1)) for x, z, t, c in ((.3, 2.2, 1.6, '#e9e4d6'), (-.3, 3.2, -1.2, '#b8252a'), (0, -2.0, .4, '#1f4f7a'))]; return m


def jedro(far):      # a sailing boat with a full white sail, a red one in front
    m = M(32); L = 5.4; P = [(-L, .0, 1.05), (-L * .5, 1.15, .85), (.6, 1.5, .8), (L * .95, 1.15, .85)]
    for (z0, w0, y0), (z1, w1, y1) in zip(P, P[1:]):
        for s in (-1, 1): m.quad((s * w0, y0, z0), (s * w1, y1, z1), (s * w1 * .5, -.4, z1), (s * w0 * .5, -.4, z0), '#f4f2ec', both=True)
        m.quad((-w0, y0 - .05, z0), (w0, y0 - .05, z0), (w1, y1 - .05, z1), (-w1, y1 - .05, z1), '#b08a5a', both=True)
    m.box(0, .8, .6, 1.4, .5, 2.6, '#efe9dc'); m.rod((0, .6, -.6), (0, 14.2, -.4), .08, .05, 5, '#d8d4ca'); k = (6, 4, 2)[far]
    for i in range(k):      # (bellied sails)
        t0, t1 = i / k, (i + 1) / k; q = lambda t, e: (.55 * math.sin(math.pi * min(1, .15 + t)) * (1 if e else .1) * (1 - t * .6), 1.6 + 12.2 * t, -.45 + (4.9 * (1 - t) ** .85 if e else .05)); m.quad(q(t0, 0), q(t0, 1), q(t1, 1), q(t1, 0), '#fbf9f2', both=True); q = lambda t, e: (.45 * math.sin(math.pi * min(1, .2 + t)) * (1 - e) * .8, 1.3 + 11.0 * t, -.75 - (4.4 * (1 - t) if e else .55 * (1 - t))); m.quad(q(t0, 0), q(t0, 1), q(t1, 1), q(t1, 0), '#c8322b', both=True)
    return m


def terasa(far, seed=1):      # 14 m of old olive terraces: three dry walls one behind the other, earth and herbs on them, a young olive or two
    m = M(50 + seed); R = Rng(seed); W = 7.0; T = (1, 1.9, 1)[far]
    for i in range(3):
        z, y0, y1 = i * 3.4, i * 1.25, (i + 1) * 1.25; m.box(0, -3, z + 1.75 + (1.6 if i == 2 else 0), 2 * W - .1, 3 + y1 - .06, 3.4 + (3.2 if i == 2 else 0), '#a59f90')
        if far < 2: q = M(2); rough(q, -W, W, (y0 if i else -.8), y1, -z, seed * 7 + i, AX[0], .30 * T, .62 * T, .03); m.add(q.V, q.N, np.array(q.C), q.I); [rough(m, *((z, z + 3.4) if s[0] < 0 else (-z - 3.4, -z)), (y0 if i else -.8), y1, W, seed * 9 + i, s, .30 * T, .62 * T) for s in (AX[1], AX[3])]
        m.box(0, y1 - .05, z + 1.85, 2 * W - .5, .06, 3.0, '#77704a')
        for k in range((46, 22, 5)[far]): m.ball(R.uniform(-W + .5, W - .5), y1 + .08, z + R.uniform(.6, 3.1), R.uniform(.16, .34) * (1, 1.4, 2.6)[far], rgb(['#7d8450', '#8f8a56', '#66743f', '#9a8fb0'][R.integers(4)]) * R.uniform(.85, 1.1), 5, sy=.75)
        for x in ((-4.2, 3.4), (-.6, 5.6), (-3.0, 2.4))[i]:
            m.rod((x, y1 - .1, z + 1.8), (x + .25, y1 + 1.3, z + 1.7), .15, .09, 6, '#7a6a58'); m.rod((x + .25, y1 + 1.2, z + 1.7), (x - .5, y1 + 2.0, z + 1.9), .08, .05, 5, '#7a6a58')
            for k in range((26, 14, 5)[far]): a, r = R.uniform(0, 6.28), 1.15 * math.sqrt(R.random()); m.ball(x + .1 + r * math.cos(a), y1 + 2.0 + R.uniform(-.5, .75) * (1.2 - r * .5), z + 1.8 + r * math.sin(a), R.uniform(.30, .5) * (1, 1.25, 1.9)[far], rgb(['#7c8a62', '#8b9872', '#6b7a54'][R.integers(3)]) * R.uniform(.85, 1.12), 5, sy=.8)
    return m


def ograda(far):      # Amalfi's garden wall under its flowers, its two ends laid too
    m = AM.KIT['am_muro'](far); far < 2 and [rough(m, *((0, .44) if s[0] < 0 else (-.44, 0)), -1.2, 2.18, 3.03, 5, s, .32, .4) for s in (AX[1], AX[3])]; return m


def stog(far):      # a haystack round its pole, raked in layers, the weathered straw of last year on top
    m = M(38); R = Rng(6); n = (18, 12, 8)[far]; P = [(1.75, -.3), (2.05, .5), (2.1, 1.3), (1.85, 2.2), (1.4, 3.1), (.85, 4.0), (.3, 4.7), (.05, 4.9)]; k = (4, 2, 1)[far]; Q = [(P[i][0] + (P[i + 1][0] - P[i][0]) * j / k + (.07 if j % 2 else 0), P[i][1] + (P[i + 1][1] - P[i][1]) * j / k) for i in range(len(P) - 1) for j in range(k)] + [P[-1]]
    for (r0, y0), (r1, y1) in zip(Q, Q[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m.quad(*[(math.sin(t) * r, y, -math.cos(t) * r) for t, r, y in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))], rgb('#8f7f52') * (1.12 - .06 * y0) * R.uniform(.86, 1.1), both=True)
    m.rod((0, 4.5, 0), (0, 5.9, 0), .07, .05, 5, '#6b4c32'); [m.rod((s * .5, 4.45, 0), (s * 1.35, 2.7, -.75), .05, .04, 4, '#6b4c32') for s in (-1, 1)]; return m


def tvrdjava(far):      # the old fort over the road: two storeys of dressed stone with a drum at each end, gun ports, an arched gate, half its parapet gone
    m = M(40); H = 9.5; block(m, 0, 5, 26, 10, -4, H, 111, far, .5); m.box(0, H, 5, 26.6, .4, 10.6, COPE); m.box(0, 4.7, -.12, 26, .32, .3, COPE)
    for s, h in ((-1, H + 2.2), (1, H + .4)):
        n = (26, 16, 10)[far]; r = 5.2; X = s * 13; m.lathe(X, -4, 3.2, [(r + .35, 0), (r, h + 4)], n, '#a7a294'); R = Rng(7 + s); rows = (22, 11, 0)[far]
        for j in range(rows):
            for i in range(n): a, b = 2 * math.pi * (i + .5 * (j % 2)) / n, 2 * math.pi * (i + .97 + .5 * (j % 2)) / n; y0, y1 = h * j / rows, h * (j + .96) / rows; m.quad(*[(X + math.sin(t) * (r + .30 - .28 * y / h), y, 3.2 - math.cos(t) * (r + .30 - .28 * y / h)) for t, y in ((a, y0), (b, y0), (b, y1), (a, y1))], rgb(STONE[R.integers(5)]) * R.uniform(.94, 1.05), both=True)
        m.lathe(X, h, 3.2, [(r + .35, 0), (r + .35, .45), (r - .6, .46), (.05, .47)], n, COPE)
        for t in (-.9, -.3, .3, .9): x, z = X + math.sin(t) * (r + .16), 3.2 - math.cos(t) * (r + .16); [m.box(x, y, z, 1.1, .75, .30, '#23221f', yaw=-t) for y in (2.4, 6.6)]
        if s < 0: [m.box(X + math.sin(t) * (r - .1), h + .45, 3.2 - math.cos(t) * (r - .1), 1.5, 1.1, .8, STONE[i % 5], yaw=-t) for i, t in enumerate(np.linspace(-2.2, 1.6, 7))]; m.rod((X, h, 3.2), (X, h + 7.5, 3.2), .09, .06, 6, '#d8d4ca'); m.quad((X, h + 7.3, 3.2), (X + 3.4, h + 7.0, 2.9), (X + 3.4, h + 5.0, 2.9), (X, h + 5.2, 3.2), '#b8252a', both=True)
    [m.box(x, H + .4, .5, 1.6, y, .9, STONE[i % 5]) for i, (x, y) in enumerate(((-6.5, 1.2), (-4.1, 1.2), (-1.7, .9), (.7, 1.2), (3.1, .5)))]; n = 14
    m.box(0, -.5, -.10, 4.0, 3.6, .3, '#1f1e1b'); [m.quad((2.0 * math.cos(math.pi * i / n), 3.1 + 1.5 * math.sin(math.pi * i / n), -.26), (2.0 * math.cos(math.pi * (i + 1) / n), 3.1 + 1.5 * math.sin(math.pi * (i + 1) / n), -.26), (0, 3.1, -.26), (0, 3.1, -.26), '#1f1e1b', both=True) for i in range(n)]
    for i in range(n): a, b = math.pi * i / n, math.pi * (i + 1) / n; m.quad(*[((2.0 + r) * math.cos(t), 3.1 + (1.5 + r) * math.sin(t), -.32) for t, r in ((a, 0), (b, 0), (b, .5), (a, .5))], rgb(COPE) * (.9 if i % 2 else 1), both=True)
    [m.box(s * 2.25, -.5, -.2, .5, 3.6, .3, COPE) for s in (-1, 1)]; [m.box(x, 6.2, -.08, 1.2, 1.7, .25, '#23221f') for x in (-6.2, -3.1, 0, 3.1, 6.2)]; [m.box(x, 1.7, -.08, 1.5, .7, .25, '#23221f') for x in (-6.4, 6.4)]
    if far < 2: R = Rng(12); [m.box(R.uniform(4, 11), -.2, R.uniform(-3.4, -.8), R.uniform(.5, 1.1), R.uniform(.35, .8), R.uniform(.5, .9), STONE[R.integers(5)], yaw=R.uniform(0, 3)) for _ in range(9)]
    return m


def dizalica(far):      # the quarry the parapets came from: a timber derrick over cut blocks, a saw frame, a cart on two rails
    m = M(42); R = Rng(5); c = '#7a5636'; m.rod((0, -.5, 6), (0, 15, 6), .34, .22, 8, c); m.rod((0, 1.2, 6), (-9.5, 12.2, 2.4), .24, .14, 7, c); [m.rod((0, 14.8, 6), q, .035, .035, 4, '#3a3c3c') for q in ((-9.5, 12.2, 2.4), (9, 0, 9), (4, 0, -1), (-8, 1, 11))]; m.rod((-9.5, 12.2, 2.4), (-9.3, 4.4, 2.4), .03, .03, 4, '#3a3c3c'); m.box(-9.3, 2.9, 2.4, 2.4, 1.5, 1.5, STONE[2], yaw=.3); m.lathe(-1.1, .9, 5.6, [(.55, 0), (.55, 1.6)], 10, '#4a3626', axis=(1, 0, 0)); m.box(-.3, 0, 5.6, 2.6, .9, 1.1, c)
    for x, y, z, w, h, d in ((4.0, 0, 3.0, 3.2, 1.7, 2.0), (7.4, 0, 3.4, 2.8, 1.5, 1.9), (5.4, 1.7, 3.2, 2.8, 1.4, 1.8), (-5.4, 0, 6.5, 3.4, 1.8, 2.2), (8.6, 0, 6.8, 3.4, 2.1, 2.4), (-9.6, 0, 7.4, 3.0, 1.5, 2.0), (2.8, 0, 8.4, 3.0, 1.6, 2.0), (9.6, 0, .6, 1.8, 1.1, 1.3)): m.box(x, y - .3, z, w, h + .3, d, rgb(STONE[R.integers(5)]) * R.uniform(.98, 1.08), yaw=R.uniform(-.14, .14))
    [m.box(-3.5, .02, z, 13, .10, .10, '#5d5a55') for z in (-.4, .5)]; far < 2 and [m.box(x, -.02, .05, .22, .08, 1.7, c) for x in np.linspace(-9.5, 2.5, 13)]; m.box(-4.6, .55, .05, 2.6, .22, 1.3, c); [m.lathe(-4.6 + a, .32, .05 + b, [(.30, 0), (.30, .1)], 9, '#2c2722', axis=(0, 0, 1)) for a in (-.9, .9) for b in (-.55, .45)]; m.box(-4.6, .77, .05, 1.9, 1.0, 1.0, STONE[2])
    return m


def krecana(far):      # a lime kiln: a squat round tower of rough stone with a black mouth, wood stacked beside it
    m = M(44); R = Rng(3); n = (24, 16, 9)[far]; k = (13, 7, 3)[far]; H = 6.4; r = lambda y: 4.2 - 1.05 * (max(0, y) / H) ** 1.2
    for j in range(k):
        y0, y1 = H * j / k - (2 if j == 0 else 0), H * (j + 1) / k
        for i in range(n): a, b = 2 * math.pi * (i + .5 * (j % 2)) / n, 2 * math.pi * (i + 1 + .5 * (j % 2)) / n; e = R.uniform(-.07, .07); m.quad(*[(math.sin(t) * (r(y) + e), y, 4 - math.cos(t) * (r(y) + e)) for t, y in ((a, y0), (b, y0), (b, y1), (a, y1))], rgb(STONE[R.integers(5)]) * R.uniform(.78, 1.0) * (1 - .25 * (j / k > .8)), both=True)
    m.lathe(0, H, 4, [(r(H) + .1, 0), (r(H) + .1, .35), (r(H) - .7, .36), (r(H) - .8, -1.2), (.05, -1.2)], n, '#8a8578'); m.box(0, -.3, .15, 1.7, 1.9, .5, '#1a1815'); [m.box(s * 1.15, -.5, .02, .6, 2.6, .8, COPE) for s in (-1, 1)]; m.box(0, 2.0, .02, 2.9, .55, .8, COPE); m.box(0, -.1, -.12, 1.3, .5, .1, '#e8752a', glow=.8)
    for j in range((5, 3, 2)[far]):
        for i in range((9, 7, 4)[far]): m.lathe(6 + i * .36, .18 + j * .33, .6, [(.17, 0), (.17, 1.5)], 6, tuple(rgb('#8a6440') * R.uniform(.8, 1.1)), axis=(0, 0, 1))
    m.box(-5.6, -.2, 1.2, 2.6, .8, 1.9, '#eceae2'); m.ball(-5.6, .55, 1.2, 1.0, '#f4f2ea', 9, sy=.5); return m


def autobus(far):      # the old mountain bus, cream over blue, waiting at its stop: a round nose, roof rack with baskets
    m = M(46); L, w = 4.3, 1.18; B, C = '#2f5f96', '#efe6cc'; m.box(0, .55, 0, 2 * w, .95, 2 * L, B); m.box(0, 1.5, .1, 2 * w - .04, 1.25, 2 * L - .3, C); m.box(0, 1.46, 0, 2 * w + .06, .09, 2 * L + .06, '#d8d4ca'); n = 6
    for i in range(n): a, b = math.pi * i / n, math.pi * (i + 1) / n; m.quad((w * math.cos(a), 2.75 + .38 * math.sin(a), -L + .1), (w * math.cos(b), 2.75 + .38 * math.sin(b), -L + .1), (w * math.cos(b), 2.75 + .38 * math.sin(b), L), (w * math.cos(a), 2.75 + .38 * math.sin(a), L), C, both=True); [m.quad((w * math.cos(a), 2.75 + .38 * math.sin(a), z), (w * math.cos(b), 2.75 + .38 * math.sin(b), z), (0, 2.75, z), (0, 2.75, z), C, both=True) for z in (-L + .1, L)]
    m.lathe(0, 1.0, -L + .1, [(1.0, 0), (.92, .55), (.6, .85), (.05, .95)], 12, B, axis=(0, 0, -1)); [m.ball(s * .85, 1.05, -L - .35, .19, '#fff0c8', 9, glow=.4) for s in (-1, 1)]; m.box(0, .5, -L - .75, 2.1, .16, .14, '#d8d4ca')
    [m.box(s * .56, 1.72, -L + .22, 1.0, .82, .06, '#26323a', gloss=.8) for s in (-1, 1)]
    for s in (-1, 1):
        [m.box(s * w, 1.72, -2.7 + i * 1.18, .06, .78, .96, '#26323a', gloss=.8) for i in range(6)]
        for z in (-2.6, 2.5): m.lathe(s * (w - .28), .48, z, [(.48, 0), (.48, .3), (.2, .32), (.05, .32)], 14, '#1f1f20', axis=(s, 0, 0)); m.lathe(s * (w + .03), .48, z, [(.2, 0), (.05, .03)], 10, '#d8d4ca', axis=(s, 0, 0))
    [m.rod((s * .8, 3.2, -2.6), (s * .8, 3.2, 3.6), .03, .03, 4, '#5d5a55') for s in (-1, 1)]; [m.box(x, 3.05, z, a, h, b, c) for x, z, a, h, b, c in ((-.3, -1.6, .9, .5, .7, '#a8824e'), (.4, -.4, .7, .4, 1.0, '#7a3a2a'), (-.2, 1.0, 1.0, .55, .8, '#4a5a3a'), (.3, 2.4, .8, .45, .7, '#a8824e'))]
    m.rod((2.6, 0, -3.6), (2.6, 2.6, -3.6), .05, .05, 6, '#5d5a55'); m.box(2.6, 2.2, -3.6, .7, .7, .06, '#2f5f96'); m.box(2.6, 2.32, -3.64, .46, .3, .03, '#efe6cc'); return m


def sirana(far):      # a cheese cave: a stone front let into the rock, an old door, wheels of cheese on shelves outside, milk churns
    m = M(48); block(m, 0, 1.2, 8.0, 2.4, -2, 3.9, 121, far, .42); m.box(0, 3.9, 1.1, 8.4, .22, 2.8, COPE); door(m, -1.6, 0, 0, 1.6, 2.5, '#6b4c32'); m.box(-1.6, 2.72, -.1, 2.6, .35, .3, COPE)
    m.box(1.9, 2.55, -.75, 3.6, .08, 1.7, '#8a5f3c'); [m.box(1.9 + s * 1.65, 0, -.8, .12, 2.55, .12, WOOD) for s in (-1, 1)]
    for j, y in enumerate((.5, 1.2, 1.9)): m.box(1.9, y, -.4, 3.2, .06, .62, '#8a6440'); [m.lathe(1.9 - 1.25 + i * .62, y + .06, -.42, [(.26, 0), (.27, .1), (.26, .2), (.01, .21)], (12, 8, 6)[far], ('#e6c878', '#d9b45c', '#efdca0')[(i + j) % 3]) for i in range(5)]
    for x in (-3.4, -2.9): m.lathe(x, 0, -.6, [(.20, 0), (.22, .5), (.13, .62), (.16, .74), (.01, .75)], 10, '#b4b8ba', gloss=.6)
    return m


def cilimi(far):      # carpets hung out to air on two lines, a table with folded ones
    m = M(50); P = [(-6, 0), (-2, .1), (2, -.1), (6, 0)]; [m.rod((x, -1, z), (x, 2.7, z), .07, .06, 6, WOOD) for x, z in P]; COL = (('#a8322b', '#e6c878'), ('#2f5f96', '#efe6cc'), ('#c77a34', '#6a2a24'), ('#7a2f4a', '#e0b33a'), ('#38657a', '#d9c9a0'), ('#b8452f', '#26323a'))
    for i, (a, b) in enumerate(COL):
        x = -5.0 + i * 2.0 + (.25 if i % 2 else 0); w, h = 1.55, 2.05; m.quad((x + w / 2, .45, -.12), (x - w / 2, .45, -.12), (x - w / 2, .45 + h, 0), (x + w / 2, .45 + h, 0), a, both=True)
        for t in (.12, .30, .5, .70, .88): m.quad((x + w * .46, .45 + h * (t - .035), -.16 + .12 * t), (x - w * .46, .45 + h * (t - .035), -.16 + .12 * t), (x - w * .46, .45 + h * (t + .035), -.16 + .12 * t), (x + w * .46, .45 + h * (t + .035), -.16 + .12 * t), b, both=True)
    [m.rod((P[i][0], 2.52, P[i][1]), (P[i + 1][0], 2.52, P[i + 1][1]), .02, .02, 4, '#d8d4ca') for i in range(3)]; return m


def zastave(far):      # a string of small flags between two poles, over a crowded bend
    return AM.KIT['am_bandiere'](far)


def trpezari(far):      # a long table under a vine at a tavern in Njeguši: hams, cheese, bread, wine
    m = M(34); R = Rng(4); W = 3.6
    for x in (-W, 0, W):
        for z in (-1.7, 1.7): m.rod((x, -1, z), (x, 2.6, z), .07, .055, 5, WOOD)
    [m.rod((-W - .3, 2.62, z), (W + .3, 2.62, z), .05, .05, 5, WOOD) for z in (-1.7, 0, 1.7)]
    for i in range((110, 46, 14)[far]): m.ball(R.uniform(-W, W) * 1.04, 2.78 + R.uniform(-.1, .22), R.uniform(-1.9, 1.9), R.uniform(.3, .52) * (1, 1.4, 2.3)[far], rgb(['#5b7a3a', '#6c8c44', '#4d6b31'][R.integers(3)]) * R.uniform(.85, 1.15), 5, sy=.4)
    if far < 2: [m.ball(R.uniform(-W, W), 2.42, R.uniform(-1.4, 1.4), .13, '#4a2a52', 5, sy=1.5) for _ in range(16)]; [(m.rod((x, 2.6, 1.2), (x, 2.3, 1.2), .012, .012, 3, '#d8cfc0'), m.ball(x, 2.0, 1.2, .15, '#9a4a34', 7, sy=1.9)) for x in np.linspace(-3, 3, 7)]
    m.box(0, .72, -.1, 6.4, .08, 1.0, '#8a6440'); [m.box(x, 0, -.1, .12, .72, .8, WOOD) for x in (-2.8, 0, 2.8)]; [m.box(0, .42, z, 6.2, .06, .34, '#8a6440') for z in (-1.0, .8)]; [m.box(x, 0, z, .1, .42, .3, WOOD) for x in (-2.6, 2.6) for z in (-1.0, .8)]
    if far < 2:
        for i, x in enumerate(np.linspace(-2.8, 2.8, 9)): (m.lathe(x, .80, -.1, [(.20, 0), (.20, .09), (.01, .10)], 10, '#f0dfa8') if i % 3 == 0 else m.ball(x, .86, -.1, .13, '#a8573a' if i % 3 == 1 else '#c99a5a', 7, sy=.6)); m.lathe(x + .22, .80, .15, [(.05, 0), (.05, .2), (.02, .28), (.02, .36)], 6, '#2f4a32')
    return m


def pec(far):      # a pile of firewood under a tin roof, a chopping block
    m = M(36); R = Rng(3); n = (13, 9, 4)[far]; h = (6, 4, 2)[far]
    [m.box(s * 2.7, -1, .2, .16, 3.1 - .2 * (z > 0), .16, WOOD) for s in (-1, 1) for z in (0, 1)]; m.box(0, 2.05, .4, 6.0, .10, 2.0, '#8f9698')
    for j in range(h):
        for i in range(n): x = -2.45 + 4.9 * (i + .5 * (j % 2)) / n; r = 2.45 / n * .95; m.lathe(x, .2 + (j + .5) * 1.75 / h - .1, -.35, [(r, 0), (r, 1.3)], 7 if far < 2 else 5, tuple(rgb('#8a6440') * R.uniform(.8, 1.1)), axis=(0, 0, 1)); face(m, np.array([x, .2 + (j + .5) * 1.75 / h - .1 - r * .8, -.35]), AX[0], r * 1.5, r * 1.6, tuple(rgb('#d9b98a') * R.uniform(.9, 1.05)), .02)
    m.lathe(3.8, 0, -.6, [(.38, 0), (.36, .6), (.01, .61)], 9, '#a8824e'); m.rod((3.8, .6, -.6), (4.3, 1.2, -.5), .03, .03, 5, '#8a6440'); return m


KIT = {'ko_zid': zid, 'ko_kula_tower': kula, 'ko_vrata': vrata, 'ko_macke': macke, 'ko_cestar': cestar, 'ko_kocija': kocija, 'ko_izvor': izvor, 'ko_koliba': koliba, 'ko_kosnice': kosnice, 'ko_slikar': slikar, 'ko_jarac': jarac, 'ko_magarac': magarac, 'ko_kafe': kafe, 'ko_otok': otok, 'ko_fenjer_boat': fenjer, 'ko_jedro_boat': jedro, 'ko_trpeza': trpezari, 'ko_drva': pec,
       'ko_masline': terasa, 'ko_maslineb': lambda l: terasa(l, 4), 'ko_pergola': AM.KIT['am_pergola'], 'ko_ograda': ograda, 'ko_tvrdjava_gate': tvrdjava, 'ko_dizalica': dizalica, 'ko_krecana': krecana, 'ko_autobus': autobus, 'ko_sirana': sirana, 'ko_cilimi': cilimi, 'ko_stog': stog}
if __name__ == '__main__':
    import gzip; A = {}; names = sys.argv[1:] or list(KIT)
    for k, f in KIT.items():
        for l, tail in ((0, ''), (1, '-lod1'), (2, '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models/kotor/boka.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': AM.SCALE, 'note': 'Kotor: the town wall and its gate, the bends, the bay, Njeguši (tools/kotor/kit.py)', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'KB,', len(gzip.compress(open(p, 'rb').read(), 6, mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items() if '-lod' not in k})
