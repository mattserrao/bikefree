#!/usr/bin/env python3
"""[shimanami treatment, 24 Dec 2026] What is made for Shimanami, as a street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/paris/street_kit.py): Imabari's castle at half again its size (keep, turrets, gate house,
rampart in lengths of 10 m with its plastered wall, corners), a timber bridge over the moat, quays; harbour things: octopus pots, nets, drying fish, a cat; carp streamers; an honesty stall of citrus; lamp posts; flooded paddies.
A model's front is −z; y up; metres; the castle's walls count from the sea (y 0).     python3 tools/shimanami/kit.py [-v]      → models/shimanami/street.json"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT, GLOW = {}, {}, {}, {}
STONE, PLASTER, TILE, WOOD, DARK, IRON, GOLD, WARM = '#a8a091', '#f4f0e6', '#4d565e', '#5a4130', '#2c2622', '#2b3032', '#d9a93a', '#ffe2ae'


def thing(name, reach=120, foot=.6, glow=None):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; glow and GLOW.__setitem__(name, glow); return fn
    return f


def tri(m, a, b, c, col, both=True):
    a, b, c = (np.array(q, float) for q in (a, b, c)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-9; m.add([a, b, c], [n] * 3, rgb(col), [0, 1, 2])
    if both: m.add([a, b, c], [-n] * 3, rgb(col), [0, 2, 1])


def up(m, a, b, c, d, col, gloss=.12):      # a piece of roof, seen from above whichever way its corners run
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); n = np.cross(b - a, d - a); n = -n if n[1] < 0 else n; n /= np.linalg.norm(n) + 1e-9; m.add([a, b, c, d], [n] * 4, rgb(col), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], 0, gloss)


def skirt(m, W, D, w, d, y, rise, far, lift=.9, col=TILE, soffit=PLASTER, low=.35):
    """a hipped ring of tiles from its eaves (W × D at y) up to the wall above it (w × d at y + rise): the slope hollow, the corners turned up, a white underside"""
    rows = 5 if not far else 2
    for ax in range(4):
        L, l = (W, w) if ax % 2 == 0 else (D, d); E, e = (D / 2, d / 2) if ax % 2 == 0 else (W / 2, w / 2); n = max(6, round(L / (.62 if not far else 2.6)))
        turn = lambda x, y_, z: ((x, y_, -z), (z, y_, x), (-x, y_, z), (-z, y_, -x))[ax]
        def at(i, t): s = -1 + 2 * i / n; h = L / 2 + (l / 2 - L / 2) * t; return turn(s * h, y + rise * (low * t + (1 - low) * t * t) + lift * abs(s) ** 3.5 * (1 - t) ** 1.5, E + (e - E) * t)
        for i in range(n):
            c = tint(col, 1.0 + (.05 if i % 2 else -.05))
            for k in range(rows): a, b = k / rows, (k + 1) / rows; up(m, at(i, a), at(i + 1, a), at(i + 1, b), at(i, b), c)
            p, q = at(i, 0), at(i + 1, 0); m.quad((p[0], p[1] - .34, p[2]), (p[0], p[1], p[2]), (q[0], q[1], q[2]), (q[0], q[1] - .34, q[2]), tint(col, 1.3), both=True)      # (the tile ends)
            if not far or i % 2 == 0:
                j = i + (1 if not far else 2); q = at(min(j, n), 0); a, b = at(i, 1), at(min(j, n), 1); m.quad((p[0], p[1] - .32, p[2]), (q[0], q[1] - .32, q[2]), (b[0], y - .5, b[2]), (a[0], y - .5, a[2]), soffit, both=True)
        if True:      # the ridge down each corner
            c = [at(0, t) for t in np.linspace(0, 1, 5 if not far else 3)]
            for a, b in zip(c, c[1:]): m.rod((a[0], a[1] + .12, a[2]), (b[0], b[1] + .12, b[2]), .24, .22, 5 if not far else 3, tint(col, .8))


def gable(m, x, y, z, w, h, deep, side, far, col=TILE):
    """a triangular gable standing on a roof, looking along side ((0, −1): front)"""
    fx, fz = side; T = lambda u, v, q: (x + u * -fz - q * fx, y + v, z + u * fx - q * fz); a, b, c = T(-w / 2, 0, 0), T(w / 2, 0, 0), T(0, h, 0); tri(m, T(-w * .42, .1, .25), T(w * .42, .1, .25), T(0, h * .86, .25), PLASTER)
    for s in (-1, 1):
        n = 5 if not far else 1; prof = [(s * w / 2 * (1 - t) * (1 + .12 * t), h * (t * .75 + .25 * t * t)) for t in np.linspace(0, 1, n + 1)]
        for (u0, v0), (u1, v1) in zip(prof, prof[1:]): up(m, T(u0, v0, -.35), T(u1, v1, -.35), T(u1, v1, deep), T(u0, v0, deep), tint(col, 1.05)); m.quad(T(u0, v0 - .42, -.36), T(u0, v0, -.36), T(u1, v1, -.36), T(u1, v1 - .42, -.36), tint(PLASTER, .93), both=True)
    m.rod(T(0, h + .1, -.5), T(0, h + .1, deep), .22, .22, 5 if not far else 3, tint(col, .8)); not far and m.box(*T(0, h * .30, .1), w * .10, h * .22, .3, DARK, yaw=0 if fz else math.pi / 2)


def windows(m, W, D, y, h, far, step=3.1, w=1.0):
    for ax in range(4):
        L, E = (W, D / 2) if ax % 2 == 0 else (D, W / 2); n = max(2, int((L - 2.4) / step)); turn = lambda x, y_, z: ((x, y_, -z), (z, y_, x), (-x, y_, z), (-z, y_, -x))[ax]
        for i in range(n):
            x = (i - (n - 1) / 2) * step; q = lambda a, b, u, v, c, o: m.quad(turn(a, u, E + o), turn(a, v, E + o), turn(b, v, E + o), turn(b, u, E + o), c, both=True); q(x - w / 2 - .16, x + w / 2 + .16, y - .16, y + h + .16, tint(PLASTER, .86), .02); q(x - w / 2, x + w / 2, y, y + h, '#3a3431', .04)
            if not far: [q(x - w / 2 + (k + .5) * w / 4 - .06, x - w / 2 + (k + .5) * w / 4 + .06, y, y + h, tint(PLASTER, .92), .07) for k in range(4)]


def hall(m, W, D, y, h, far, step=3.1, wh=1.7):      # a storey: plaster, a band of timber at its foot and head, barred windows
    m.box(0, y, 0, W, h, D, PLASTER); m.box(0, y + h * .86, 0, W + .16, .22, D + .16, tint(PLASTER, .8)); m.box(0, y, 0, W + .2, .35, D + .2, tint(PLASTER, .78)); windows(m, W, D, y + h * .34, min(wh, h * .42), far, step)


def crown(m, W, D, y, rise, far, w=None, lift=1.0, tip=GOLD):      # the top roof: hipped below, a gable to each end above
    w = w or W * .62; d = D * .46; skirt(m, W, D, w, d, y, rise * .42, far, lift=lift); y1, R = y + rise * .42, rise * .58
    for s in (-1, 1):
        n = 5 if not far else 2; pr = [(s * d / 2 * (1 - t), R * (t * .8 + .2 * t * t)) for t in np.linspace(0, 1, n + 1)]; k = max(4, round(w / (.62 if not far else 2.6)))
        for (z0, v0), (z1, v1) in zip(pr, pr[1:]):
            for i in range(k): a, b = -w / 2 - .5 + (w + 1) * i / k, -w / 2 - .5 + (w + 1) * (i + 1) / k; up(m, (a, y1 + v0, z0), (b, y1 + v0, z0), (b, y1 + v1, z1), (a, y1 + v1, z1), tint(TILE, 1.06 if i % 2 else .96))
        tri(m, (s * w / 2, y1 - .1, -d / 2), (s * w / 2, y1 - .1, d / 2), (s * w / 2, y1 + R * .96, 0), PLASTER)
    m.box(0, y1 + R - .1, 0, w + 1.5, .75, .6, tint(TILE, .85))
    if tip is None: [m.box(s * (w / 2 + .62), y1 + R - .25, 0, .22, 1.15, .8, tint(TILE, .7)) for s in (-1, 1)]; return
    for s in (-1, 1):      # the pair of golden dolphins on the ridge
        x = s * (w / 2 + .3); c = [(x, y1 + R + .55, 0), (x - s * .25, y1 + R + 1.15, 0), (x - s * .05, y1 + R + 1.75, 0), (x + s * .35, y1 + R + 2.3, 0)]
        for (a, b), r in zip(zip(c, c[1:]), (.40, .30, .18)): m.rod(a, b, r, r * .72, 6 if not far else 4, GOLD)
        m.quad((x + s * .35, y1 + R + 2.2, -.5), (x + s * .75, y1 + R + 2.95, -.42), (x + s * .75, y1 + R + 2.95, .42), (x + s * .35, y1 + R + 2.2, .5), GOLD, both=True)


def bulge(t): return (1 - t) ** 1.75      # the batter: steep at the top, running out at the foot (t: 0 foot, 1 top)
def stones(m, x0, x1, y0, y1, out, far, R, face=lambda x, y, z: (x, y, z), top=0., cut=None):
    """a wall of fitted stones, x0 … x1, from y0 to y1, its foot `out` metres in front (−z) of its top; cut(t) → (x from, x to)"""
    H = y1 - y0; z = lambda y: top - out * bulge((y - y0) / H); n = 11 if not far else 4; y = y0; rows = np.linspace(y0, y1, n + 1)
    for a, b in zip(rows, rows[1:]):
        u, v = cut((a - y0) / H) if cut else (x0, x1); g, h_ = cut((b - y0) / H) if cut else (x0, x1); m.quad(face(u, a, z(a)), face(g, b, z(b)), face(h_, b, z(b)), face(v, a, z(a)), '#5f5a50', both=True)
        x = u; k = 0
        while x < v - .05:
            w = R.uniform(.9, 1.9) * (1 if not far else 2.4); e = min(v, x + w); e = v if v - e < .5 else e; c = tint(STONE, R.uniform(.80, 1.16) * (.74 if a < 1.1 else 1)); j = .05 if not far else 0; q = .10 if not far else .04; f = lambda s: g + (h_ - g) * ((s - u) / max(v - u, .01))
            j1, j2 = (R.uniform(-.09, .09), R.uniform(-.09, .09)) if not far else (0, 0)
            m.quad(face(x + j, a + j + j1 * .5, z(a) - q), face(f(x + j), b - j, z(b) - q), face(f(e - j), b - j, z(b) - q), face(e - j, a + j + j2 * .5, z(a) - q), c, both=False); x = e; k += 1


TOP, SEA = 7.8, -3.4
def parapet(m, x0, x1, far, R, z=.9, face=lambda x, y, z: (x, y, z), top=TOP):      # the plastered wall on a rampart, tiles on it
    B = lambda x, y, zz, w, h, d, c: [m.quad(*[face(x + a * w / 2, y + b * h, zz + e * d / 2) for a, b, e in q], c, both=True) for q in (((-1, 0, -1), (-1, 1, -1), (1, 1, -1), (1, 0, -1)), ((-1, 0, 1), (1, 0, 1), (1, 1, 1), (-1, 1, 1)), ((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)))]
    mid, w = (x0 + x1) / 2, x1 - x0; B(mid, top - .1, z, w, .45, .8, tint(STONE, 1.05)); B(mid, top + .3, z, w, 1.9, .42, PLASTER)
    n = round(w / (.5 if not far else 2.5))
    for i in range(n):
        a, b = x0 + w * i / n, x0 + w * (i + 1) / n
        for s in (-1, 1): up(m, face(a, top + 2.14, z + s * .72), face(b, top + 2.14, z + s * .72), face(b, top + 2.62, z), face(a, top + 2.62, z), tint(TILE, 1.07 if i % 2 else .95))
    B(mid, top + 2.55, z, w, .22, .26, tint(TILE, .8))
    if not far: [m.quad(*[face(x + a, top + 1.05 + b, z - .23) for a, b in ((-.13, 0), (-.13, .5), (.13, .5), (.13, 0))], '#4a443d', both=True) for x in np.arange(x0 + 1.25, x1, 2.5)]


@thing('jokaku', 1500, 0)
def jokaku(far):      # 10 m of rampart
    m = M(3); R = np.random.default_rng(5); stones(m, -5, 5, SEA, TOP, 3.4, far, R); up(m, (-5, TOP - .06, 0), (5, TOP - .06, 0), (5, TOP - .3, 12), (-5, TOP - .3, 12), '#7f8c52', 0); parapet(m, -5, 5, far, R); return m
@thing('jokaku1', 1500, 0)
def jokaku1(far):
    m = M(4); R = np.random.default_rng(17); stones(m, -5, 5, SEA, TOP, 3.4, far, R); up(m, (-5, TOP - .06, 0), (5, TOP - .06, 0), (5, TOP - .3, 12), (-5, TOP - .3, 12), '#7f8c52', 0); parapet(m, -5, 5, far, R); return m
@thing('sumi', 1500, 0)
def sumi(far):      # an outer corner: its faces look −z and +x, long stones laid crosswise up the edge
    m = M(5); R = np.random.default_rng(9); H = TOP - SEA; o = lambda t: 3.4 * bulge(t)
    stones(m, 0, 0, SEA, TOP, 3.4, far, R, cut=lambda t: (-.1, o(t) + .01)); stones(m, 0, 0, SEA, TOP, 3.4, far, R, face=lambda x, y, z: (-z, y, -x), cut=lambda t: (-.1, o(t) + .01))
    n = 13 if not far else 6
    for i in range(n):
        t = i / n; y = SEA + H * t; e = o(t + .5 / n) + .16; a, b = (2.5, 1.15) if i % 2 else (1.15, 2.5); m.box(e - a / 2, y + .03, -e + b / 2, a, H / n - .05, b, tint('#bdb6a6', R.uniform(.92, 1.08) * (.76 if y < .8 else 1)))
    return m
@thing('ishigaki', 700, 0)
def ishigaki(far):      # 8 m of low stone bank with a dressed coping: the moat's outer side, harbour quays (its top 1.85 over the sea)
    m = M(6); R = np.random.default_rng(12); stones(m, -4, 4, -3.0, 1.55, .7, far, R)
    for i in range(4 if not far else 1): w = 8 / (4 if not far else 1); m.box(-4 + w * (i + .5), 1.5, .35, w - .04, .42, 1.1, tint('#c3bcac', R.uniform(.94, 1.06)))
    m.quad((-4, 1.72, .9), (-4, 1.70, 6.6), (4, 1.70, 6.6), (4, 1.72, .9), '#b3ac9e', both=True); return m


@thing('tenshu', 9000, 0)
def tenshu(far):      # the keep: five storeys on their own stone base, half again as large as it is
    m = M(7); R = np.random.default_rng(2); W, D = 30, 25; H = 7.5
    for ax in range(4):
        L, E = (W, D / 2) if ax % 2 == 0 else (D, W / 2); turn = lambda x, y, z, ax=ax, E=E: ((x, y, -(E - z)), ((E - z), y, x), (-x, y, (E - z)), (-(E - z), y, -x))[ax]
        stones(m, 0, 0, -1.5, H, 2.6, far, R, face=turn, cut=lambda t, L=L: (-L / 2 - 2.6 * bulge(t), L / 2 + 2.6 * bulge(t)))
    y = H; S_ = [(29, 24, 5.6), (25, 20, 4.9), (20.5, 16, 4.6), (16, 12, 4.3), (12, 9, 4.4)]
    for i, (w, d, h) in enumerate(S_):
        hall(m, w, d, y, h, far, 3.1 if i < 3 else 2.7); y += h
        if i < 4: a, b, _ = S_[i + 1]; rise = 2.7; skirt(m, w + 4.0, d + 4.0, a, b, y - .5, rise, far); y += rise - .5
        # gables, turn about: the long sides, then the ends
        if i in (0, 2): [gable(m, s * (w * .23 if i == 0 else 0), y - 2.3, q * (d / 2 + 1.35), 9.4 if i == 0 else 8.6, 4.3 if i == 0 else 3.9, 4.6, (0, q), far) for q in (-1, 1) for s in ((-1, 1) if i == 0 else (0,))]
        if i in (1,): [gable(m, q * (w / 2 + 1.35), y - 2.3, 0, 9.5, 4.4, 4.6, (q, 0), far) for q in (-1, 1)]
    m.box(0, y - 3.4, 0, 14.2, .25, 11.2, WOOD)      # the top floor's gallery and its rail
    for q, L, a in ((-5.55, 14, 0), (5.55, 14, 0), (-7.05, 11, 1), (7.05, 11, 1)): [m.box(0 if not a else q, y - 3.15 + k, q if not a else 0, L if not a else .12, .12, .12 if not a else L, '#6b4a34') for k in (.5, 1.0)]
    crown(m, 16.4, 13.2, y - .4, 6.2, far); return m
@thing('honmaru', 9000, 0)
def honmaru(far):      # the terrace under the keep: 56 × 48 m of fitted stone, 7 m high, a plastered wall round its edge
    m = M(12); R = np.random.default_rng(21); W, D, H = 56, 48, 7.0
    for ax in range(4):
        L, E = (W, D / 2) if ax % 2 == 0 else (D, W / 2); turn = lambda x, y, z, E=E, ax=ax: ((x, y, -(E - z)), ((E - z), y, x), (-x, y, (E - z)), (-(E - z), y, -x))[ax]
        stones(m, 0, 0, -1, H, 2.4, far, R, face=turn, cut=lambda t, L=L: (-L / 2 - 2.4 * bulge(t), L / 2 + 2.4 * bulge(t))); parapet(m, -L / 2, L / 2, far, R, face=turn, top=H)
    up(m, (-W / 2, H, -D / 2), (W / 2, H, -D / 2), (W / 2, H, D / 2), (-W / 2, H, D / 2), '#b9b09c', 0); return m
@thing('yagura', 2600, 0)
def yagura(far):      # a corner turret of two storeys (its floor: y 0)
    m = M(8); hall(m, 13, 11, 0, 4.4, far, 2.9); skirt(m, 16.2, 14.2, 10, 8, 4.1, 2.0, far, lift=.7); hall(m, 10, 8, 6.0, 3.9, far, 2.7); gable(m, 0, 4.5, -6.3, 7, 3.0, 3.0, (0, -1), far); gable(m, 6.7, 4.5, 0, 6, 2.7, 3.0, (1, 0), far); crown(m, 13.4, 11.4, 9.6, 4.6, far); return m
@thing('yaguramon', 1800, 0)
def yaguramon(far):      # the gate house: a white storey carried over great timber doors
    m = M(9)
    for x in (-5.6, -2.6, 2.6, 5.6): m.box(x, 0, -2.6, .9, 5, .9, WOOD); m.box(x, 0, 2.6, .8, 5, .8, WOOD)
    m.box(0, 4.3, -2.6, 13.6, .9, 1.0, WOOD); m.box(0, 4.3, 2.6, 13.6, .8, .9, WOOD); [m.box(s * 4.1, 0, -2.4, 2.4, 4.4, .4, '#4a3628') for s in (-1, 1)]; [m.box(s * 2.45, .1, .6, .22, 4.1, 4.4, '#54402f') for s in (-1, 1)]
    if not far: [m.box(s * 4.1, .5 + k * .95, -2.63, 2.4, .12, .06, IRON) for s in (-1, 1) for k in range(4)]
    k0 = len(m.V); hall(m, 18, 7.4, 5.2, 4.2, far, 2.6); crown(m, 21.4, 11, 9.1, 4.8, far, w=16); return m
@thing('hashi', 1200, 0)
def hashi(far):      # a timber bridge over the moat, 48 m along z, its deck arching from 1.9 over the sea; along +z it climbs to the gate
    m = M(10); L = 48; n = 24 if not far else 8; Y = lambda t: 1.95 + 2.6 * math.sin(math.pi * min(t, .5)) ** 1.0 + (0 if t < .5 else (t - .5) * 2 * 3.0)
    for i in range(n):
        a, b = i / n, (i + 1) / n; za, zb = a * L, b * L; up(m, (-3.1, Y(a), za), (3.1, Y(a), za), (3.1, Y(b), zb), (-3.1, Y(b), zb), tint('#9a7a58', 1.06 if i % 2 else .94), 0)
        for s in (-1, 1):
            m.quad((s * 3.15, Y(a) - .8, za), (s * 3.15, Y(a), za), (s * 3.15, Y(b), zb), (s * 3.15, Y(b) - .8, zb), WOOD, both=True); [m.rod((s * 3.0, Y(a) + k, za), (s * 3.0, Y(b) + k, zb), .09, .09, 5 if not far else 3, '#6b4a34') for k in (.55, 1.1)]
            if i % 3 == 0: m.box(s * 3.0, Y(a) - .2, za, .3, 1.75, .3, '#5a3d2b'); m.lathe(s * 3.0, Y(a) + 1.55, za, [(.16, 0), (.2, .16), (.13, .34), (.01, .52)], 7 if not far else 4, '#6f8f7a')
            if i % 4 == 2: m.rod((s * 2.5, -3.2, za), (s * 2.3, Y(a) - .4, za), .3, .27, 7 if not far else 4, '#54402f')
        if i % 4 == 2: m.box(0, Y(a) - 1.2, za, 6, .4, .4, '#54402f')
    return m


# ---------- the town and its harbour
@thing('andon', 320, .4, [3.3, '#ffdca0', .8, 3])
def andon(far):      # a street lamp: a dark post, a paper lantern in a wooden frame under its own small roof
    m = M(20); m.lathe(0, 0, 0, [(.17, 0), (.17, .4), (.075, .5), (.06, 3.0)], 8 if not far else 5, DARK); m.box(0, 3.0, 0, .46, .62, .46, '#fff0cf', glow=.35)
    if not far: [m.box(a * .23, 2.96, b * .23, .05, .72, .05, WOOD) for a in (-1, 1) for b in (-1, 1)]; [m.box(0, y, 0, .5, .05, .5, WOOD) for y in (2.96, 3.6)]
    skirt(m, .95, .95, .12, .12, 3.72, .26, 1, lift=.05, soffit=WOOD, low=.8); return m
@thing('koinobori', 900, 0)
def koinobori(far):      # carp streamers on a line between two poles, 34 m along x, over the water
    m = M(21); L = 34; Y = lambda x: 8.6 + 2.2 * (x / (L / 2)) ** 2
    for s in (-1, 1): m.lathe(s * L / 2, 0, 0, [(.15, 0), (.08, 11)], 8 if not far else 4, '#e9e4d8'); m.ball(s * L / 2, 11.1, 0, .22, GOLD, 7 if not far else 4)
    xs = np.linspace(-L / 2, L / 2, 18 if not far else 7); [m.rod((a, Y(a), 0), (b, Y(b), 0), .03, .03, 4 if not far else 3, '#d8d2c4') for a, b in zip(xs, xs[1:])]
    for i, (c, k) in enumerate((('#22303f', 1.25), ('#c8322c', 1.05), ('#2f66a8', .95), ('#e2882a', .85), ('#3f8a56', .85), ('#d04a78', .8), ('#22303f', 1.2), ('#c8322c', 1.0), ('#2f66a8', .9))):
        x = -14.2 + i * 3.55; y = Y(x); n = 8 if not far else 4; s = 10 if not far else 5; R = [.30, .40, .42, .38, .32, .24, .16, .10, .10]; pts = [(x + .12 * math.sin(j * 1.3 + i), y - .35 - (j / n) * 1.9 * k * (.85 + .1 * math.sin(i)), .55 * k * j / n + (j / n) ** 2 * 1.4 * k) for j in range(n + 1)]
        for j in range(n): r0, r1 = (np.interp(q / n, np.linspace(0, 1, 9), R) * k for q in (j, j + 1)); m.rod(pts[j], pts[j + 1], r0, r1, s, '#f3efe6' if j == 0 else c if j % 2 else tint(c, 1.35))
        a = pts[-1]; m.quad((a[0] - .08, a[1], a[2]), (a[0] - .5 * k, a[1] - .6 * k, a[2] + .3), (a[0], a[1] - .32 * k, a[2] + .2), (a[0] + .08, a[1], a[2]), c, both=True); m.quad((a[0] + .08, a[1], a[2]), (a[0] + .5 * k, a[1] - .6 * k, a[2] + .3), (a[0], a[1] - .32 * k, a[2] + .2), (a[0] - .08, a[1], a[2]), c, both=True)
        not far and [m.ball(x + q * .36 * k, y - .62, .12, .10 * k, '#ffffff', 6) or m.ball(x + q * .42 * k, y - .62, .12, .055 * k, '#15181a', 5) for q in (-1, 1)]
    return m
@thing('takotsubo', 160, .4)
def takotsubo(far):      # octopus pots stacked on the quay, their rope beside them
    m = M(22); s = 9 if not far else 5; R = m.R
    for k, (n, y) in enumerate(((6, 0), (5, .40), (4, .80))):
        for i in range(n):
            for j in range(2 if k < 2 else 1): m.lathe(-1.3 + (i + k * .5) * .48, y + .21, -.2 + j * .52 + k * .2, [(.05, 0), (.19, .07), (.21, .26), (.15, .42), (.17, .50), (.12, .49), (.10, .2)], s, tint('#b0683f', R.uniform(.8, 1.15)), axis=(0, .12, -1))
    m.ring(1.95, .1, .1, .30, .09, 14 if not far else 7, '#d9a24a', axis=(0, 1, 0)); m.ring(1.95, .27, .1, .26, .09, 14 if not far else 7, '#c98f3a', axis=(0, 1, 0)); return m
@thing('ami', 160, .4)
def ami(far):      # nets hung to dry over a bar, floats in a heap
    m = M(23); [m.rod((x, 0, 0), (x, 2.0, 0), .06, .05, 6 if not far else 4, '#8d8a80') for x in (-2.2, 0, 2.2)]; m.rod((-2.4, 2, 0), (2.4, 2, 0), .05, .05, 5, '#8d8a80'); n = 12 if not far else 4
    for i in range(n): a, b = -2.2 + 4.4 * i / n, -2.2 + 4.4 * (i + 1) / n; f = lambda x: .55 + .25 * math.sin(x * 2.7); [m.quad((a, 2.02, 0), (b, 2.02, 0), (b, f(b), s * .42), (a, f(a), s * .42), tint(('#2f7f78', '#3a6f9a')[i // 4 % 2], .9 + .2 * (i % 2)), both=True) for s in (-1, 1)]
    for i in range(9 if not far else 4): m.ball(-1.9 + (i % 5) * .42 + .1 * (i // 5), .17 + .26 * (i // 5), -.85 + .1 * (i % 3), .17, ('#e8762a', '#f0c23a')[i % 3 == 0], 8 if not far else 5)
    return m
@thing('himono', 150, .3)
def himono(far):      # fish opened out to dry on racks
    m = M(24)
    for z, t in ((-.5, .55), (.75, .55)):
        [m.rod((x, 0, z), (x, 1.0, z + t * .4), .035, .035, 5 if not far else 3, WOOD) for x in (-1.5, 1.5)]; m.quad((-1.6, .55, z - .4), (1.6, .55, z - .4), (1.6, 1.15, z + .45), (-1.6, 1.15, z + .45), '#7d9a8c', both=True)
        for i in range(8 if not far else 4):
            for j in range(2): x = -1.35 + i * (2.7 / (7 if not far else 3)); y0 = .60 + j * .29; z0 = z - .36 + j * .41; m.quad((x - .11, y0, z0 - .03), (x - .05, y0 + .23, z0 + .30), (x + .05, y0 + .23, z0 + .30), (x + .11, y0, z0 - .03), ('#d9b089', '#e2c4a2', '#c99a74')[(i + j) % 3], both=True)
    return m
def cat(m, x, y, z, c, far, a=0, sit=True):
    s = 8 if not far else 5; T = lambda u, v, w: (x + u * math.cos(a) + w * math.sin(a), y + v, z - u * math.sin(a) + w * math.cos(a)); q = lambda A, B, r0, r1, col=c: m.rod(T(*A), T(*B), r0, r1, s, col)
    if sit: m.ball(*T(0, .13, .05), .135, c, s, sy=1.0); q((0, .14, .04), (0, .33, -.03), .125, .075); q((-.045, .16, -.09), (-.045, 0, -.12), .03, .03, '#f4f0e8'); q((.045, .16, -.09), (.045, 0, -.12), .03, .03, '#f4f0e8'); h = (0, .41, -.05); q((.08, .03, .14), (.20, .03, .02), .03, .02)
    else: m.ball(*T(0, .09, 0), .11, c, s, sy=.85); m.ball(*T(.14, .09, 0), .12, c, s, sy=.8); h = (-.17, .13, -.04); q((.24, .05, .02), (.10, .03, -.15), .03, .02)
    m.ball(*T(*h), .088, c, s); [tri(m, T(h[0] + e * .075, h[1] + .04, h[2]), T(h[0] + e * .015, h[1] + .07, h[2]), T(h[0] + e * .06, h[1] + .145, h[2]), tint(c, .9)) for e in (-1, 1)]; m.ball(*T(h[0], h[1] - .025, h[2] - .07), .038, '#f6f1e8', 5)
    not far and [m.ball(*T(h[0] + e * .034, h[1] + .015, h[2] - .077), .013, '#2a3a20', 4) for e in (-1, 1)]
@thing('neko', 150, 0)
def neko(far):      # the harbour's cats, on and round an upturned crate
    m = M(25); m.box(0, 0, 0, 1.1, .5, .7, '#3a72a8'); not far and [m.box(-.45 + i * .15, .08, -.36, .05, .34, .02, '#2c5a88') for i in range(7)]; k = 1.5; cat(m, -.2, .5, 0, '#d98a3a', far, .4); cat(m, .95, 0, -.25, '#efe9de', far, -.5); cat(m, -1.0, 0, -.1, '#3b3a3c', far, .2, sit=False); cat(m, 1.6, 0, .4, '#b9b2a6', far, 2.4)
    m.V = [np.array(v) * (1.45, 1.45, 1.45) for v in m.V]; return m
@thing('mikan', 200, .4)
def mikan(far):      # an honesty stall: citrus in nets and boxes under a tin roof, a coin box, a painted fruit for a sign
    m = M(26); s = 8 if not far else 5; [m.box(x, 0, z, .1, 2.2 if z < 0 else 1.95, .1, WOOD) for x in (-1.5, 1.5) for z in (-.6, .6)]; m.quad((-1.9, 2.35, -1.05), (1.9, 2.35, -1.05), (1.9, 1.95, 1.0), (-1.9, 1.95, 1.0), '#7f9aa6', both=True); m.box(0, .72, 0, 3.0, .07, 1.1, '#a98560'); m.box(0, .3, .1, 3.0, .06, .9, '#a98560'); m.box(0, .3, .62, 3.1, 1.65, .05, '#b99570')
    for b in range(4):
        x = -1.1 + b * .73; m.box(x, .79, -.1, .64, .2, .74, '#c9a878')
        for i in range(12 if not far else 3): m.ball(x - .22 + (i % 4) * .145 if not far else x - .15 + i * .15, 1.03 + .05 * (i % 3), -.36 + (i // 4) * .22 if not far else -.1, .085 if not far else .14, ('#f39422', '#f7a838', '#ee8416')[i % 3] if b != 2 else '#f2d23c', s if not far else 4)
    m.lathe(0, 2.85, -1.0, [(.55, 0), (.55, .07), (.01, .08)], 18 if not far else 9, '#f39422', axis=(0, 0, -1)); [m.quad((q * .02, 3.32, -1.09), (q * .42, 3.62, -1.09), (q * .5, 3.42, -1.09), (q * .2, 3.26, -1.09), '#4f8a3a', both=True) for q in (-1, 1)]; m.box(0, 2.3, -.98, .08, .5, .08, WOOD); m.box(1.32, .79, -.45, .26, .3, .2, '#c8322c'); return m
@thing('suiden', 420, 0)
def suiden(far):      # a flooded paddy, 24 × 15 m: still water that takes the sky, low earth banks, the first rows of seedlings
    m = M(27); W, D = 24, 15; m.quad((-W / 2, .10, -D / 2), (-W / 2, .10, D / 2), (W / 2, .10, D / 2), (W / 2, .10, -D / 2), '#6f8794', gloss=1)
    for x, z, w, d in ((0, -D / 2, W + .8, .8), (0, D / 2, W + .8, .8), (-W / 2, 0, .8, D), (W / 2, 0, .8, D)): m.box(x, -.5, z, w, .74, d, '#6d7a40')
    if not far:
        for j in range(16):
            for i in range(30): x, z = -W / 2 + 1.1 + i * .75, -D / 2 + 1 + j * .87; q = m.R.uniform(-.09, .09); [m.quad((x + q - .012, .08, z), (x + q - .012 + u, .36, z + v), (x + q + .012 + u, .36, z + v), (x + q + .012, .08, z), '#7fb04a', both=True) for u, v in ((-.07, .03), (.07, -.03))]
    return m

def kadoya(far, seed, wall, cloth, kind):
    """a corner house, 4.8 m of street front and 10.4 m deep, dressed on its three open sides: lattice and shop curtains below, white plaster and slatted windows above, a pent roof between, a hipped roof of tiles. Its front (−z) stands on z 0"""
    m = M(seed); W, D = 4.8, 10.4; cz = D / 2; lath = '#4a372a'; k0 = len(m.V)
    m.box(0, 0, 0, W, 2.9, D, '#6a5646'); m.box(0, 2.9, 0, W, 2.5, D, wall); m.box(0, -.6, 0, W + .12, .95, D + .12, '#8f897c')
    for ax in range(4):
        L, E = (W, D / 2) if ax % 2 == 0 else (D, W / 2); T = lambda x, y, z, ax=ax: ((x, y, -z), (z, y, x), (-x, y, z), (-z, y, -x))[ax]; q = lambda a, b, u, v, c, o, g=0: m.quad(T(a, u, E + o), T(a, v, E + o), T(b, v, E + o), T(b, u, E + o), c, g, both=True)
        n = 1 if ax % 2 == 0 else 3; w = L / n
        for i in range(n):
            x = -L / 2 + w * (i + .5); open_ = (i + ax + kind) % 3 != 1 or n == 1
            q(x - w / 2 + .2, x + w / 2 - .2, .45, 2.35, '#2a231e' if open_ else '#8d6f50', .03)
            if open_:
                q(x - w / 2 + .3, x + w / 2 - .3, .5, 1.5, '#d8b98a', .035, .10); z_ = '#3b2d24'
                if not far:
                    for j in range(int((w - .6) / .16)): a = x - w / 2 + .3 + j * .16; q(a, a + .06, .45, 2.35, lath, .07) if n > 1 or a < -.2 or a > .9 else None
                c = 3 if n == 1 else 0
                for j in range(c): a = x - .95 + j * .64; q(a, a + .6, 1.72, 2.5, cloth, .30); q(a + .2, a + .4, 1.98, 2.24, '#f4efe4', .31)
            else:
                if not far: [q(x - w / 2 + .2, x + w / 2 - .2, .45 + j * .24, .48 + j * .24, '#6b533c', .05) for j in range(8)]
            # above: a slatted window in white plaster
            u = min(w - .9, 2.2); q(x - u / 2 - .09, x + u / 2 + .09, 3.55, 4.85, '#54402f', .03); q(x - u / 2, x + u / 2, 3.64, 4.76, '#2c2925', .04)
            if not far: [q(x - u / 2 + j * .2, x - u / 2 + j * .2 + .085, 3.64, 4.76, '#8a6a4c', .07) for j in range(int(u / .2) + 1)]
        q(-L / 2, L / 2, 2.55, 2.72, lath, .05); q(-L / 2, L / 2, 5.18, 5.38, lath, .05); [q(s * L / 2 - .09, s * L / 2 + .09, .3, 5.3, lath, .045) for s in (-1, 1)]
    skirt(m, W + 1.9, D + 1.9, W + .05, D + .05, 2.62, .62, far, lift=.06, soffit='#5a4536', low=.9); skirt(m, W + 1.6, D + 1.6, .5, D - W + .5, 5.32, 2.15, far, lift=.14, soffit='#5a4536', low=.85); m.box(0, 7.36, 0, .5, .34, D - W + .9, tint(TILE, .8))
    for i in range(k0, len(m.V)): m.V[i] = np.array(m.V[i], float) + (0, 0, cz)
    if kind != 1: m.box(1.55, 0, -.55, .5, .42, .4, '#7a5a3f'); m.ball(1.55, .62, -.55, .3, '#5f7f3c', 7 if not far else 4); m.lathe(-1.9, 2.0, -.35, [(.08, 0), (.17, .08), (.19, .25), (.17, .42), (.08, .5)], 9 if not far else 5, '#d8402e' if kind == 0 else '#f4ead2', .12)
    return m
@thing('kadoya0', 520, 0)
def kadoya0(far): return kadoya(far, 31, '#f3eee2', '#22355a', 0)
@thing('kadoya1', 520, 0)
def kadoya1(far): return kadoya(far, 32, '#e6d9bf', '#2f5f4a', 1)
@thing('kadoya2', 520, 0)
def kadoya2(far): return kadoya(far, 33, '#f0eadf', '#8a2f2a', 2)
@thing('dobei', 260, 0)
def dobei(far):      # 4 m of a temple's wall: stone foot, white plaster between posts, tiles on top (its face −z)
    m = M(34); m.box(0, -.5, 0, 4, .95, .55, '#9a9486'); m.box(0, .45, 0, 4, 1.45, .3, '#efe8da'); [m.box(x, .45, 0, .13, 1.5, .36, '#4a372a') for x in (-1.93, -.66, .66, 1.93)]
    n = 12 if not far else 3
    for i in range(n): a, b = -2 + 4 * i / n, -2 + 4 * (i + 1) / n; [up(m, (a, 1.92, s * .52), (b, 1.92, s * .52), (b, 2.32, 0), (a, 2.32, 0), tint(TILE, 1.07 if i % 2 else .95)) for s in (-1, 1)]
    m.box(0, 2.24, 0, 4, .18, .2, tint(TILE, .8)); m.box(0, 1.86, 0, 4, .08, .9, '#5a4536'); return m

# ---------- the islands' houses, standing free: tiled roofs, dark boards below or pale walls, sliding windows (front −z, the front wall on z 0)
def ie(far, seed, W, D, wall, board, roof, floors=2, kind=0):
    m = M(seed); cz = D / 2; H = 5.5 if floors > 1 else 3.0; wood = '#5b4635'; k0 = len(m.V)
    m.box(0, -1.9, 0, W + .16, 2.0, D + .16, '#7d776c'); m.box(0, .1, 0, W + .1, .32, D + .1, '#a39c8e'); m.box(0, .4, 0, W, H - .4, D, wall)
    if board: m.box(0, .4, 0, W + .07, 1.9 if floors > 1 else 1.0, D + .07, board)
    for ax in range(4):
        L, E = (W, D / 2) if ax % 2 == 0 else (D, W / 2); T = lambda x, y, z, ax=ax: ((x, y, -z), (z, y, x), (-x, y, z), (-z, y, -x))[ax]; q = lambda a, b, u, v, c, o, g=0, s=0: m.quad(T(a, u, E + o), T(a, v, E + o), T(b, v, E + o), T(b, u, E + o), c, g, s, both=True)
        for f in range(floors):
            y = .55 + f * 2.75; n = max(1, int(L / 3.6)); w = L / n
            for i in range(n):
                x = -L / 2 + w * (i + .5)
                if ax == 0 and f == 0 and i == (kind % n): continue
                u = (min(w - 1.1, 2.1) if ax in (0,) else min(w - 1.4, 1.5)) / 2; lo, hi = (y, y + 1.95) if (ax == 0 and f == 0) else (y + .75, y + 1.9)
                q(x - u - .08, x + u + .08, lo - .08, hi + .08, '#d9d6ce' if kind == 3 else wood, .06); q(x - u, x + u, lo, hi, '#8d9a98' if (i + f + kind) % 3 else '#e9dfc6', .075, .02, .5); q(x - .035, x + .035, lo, hi, '#c9c6be' if kind == 3 else wood, .09)
                if not far: [q(x - u, x + u, lo + (hi - lo) * v - .018, lo + (hi - lo) * v + .018, '#c9c6be' if kind == 3 else wood, .09) for v in (.33, .66)]; [q(x + e * u / 2 - .018, x + e * u / 2 + .018, lo, hi, '#c9c6be' if kind == 3 else wood, .09) for e in (-1, 1)]; q(x + u + .1, x + u + .62, lo - .02, hi + .02, tint(wall, .82), .10) if u + .62 < w / 2 else None
    n = max(1, int(W / 3.6)); x = -W / 2 + W / n * (kind % n + .5)      # the way in: a sliding door under its own small roof
    m.box(x, .1, -D / 2 - .35, 2.1, .3, .7, '#a9a398'); m.quad((x - .85, .4, -D / 2 - .1), (x - .85, 2.35, -D / 2 - .1), (x + .85, 2.35, -D / 2 - .1), (x + .85, .4, -D / 2 - .1), '#7a5a3f', both=True)
    if not far: [m.quad((x - .8 + j * .2, .5, -D / 2 - .12), (x - .8 + j * .2, 2.25, -D / 2 - .12), (x - .74 + j * .2, 2.25, -D / 2 - .12), (x - .74 + j * .2, .5, -D / 2 - .12), '#4a372a', both=True) for j in range(9)]
    for s in (-1, 1): m.box(x + s * 1.05, .1, -D / 2 - 1.2, .12, 2.5, .12, wood); up(m, (x + s * 1.5, 2.55, -D / 2 - 1.6), (x + s * 1.5, 2.55, -D / 2 + .1), (x, 3.15, -D / 2 + .1), (x, 3.15, -D / 2 - 1.6), roof)
    if floors > 1 and kind != 3: skirt(m, W + 1.7, D + 1.7, W, D, 2.72, .55, far, lift=.05, col=roof, soffit='#7b6a58', low=.9)
    crown(m, W + 1.9, D + 1.9, H + .02, D * .33, far, w=W * .70, lift=.10, tip=None)
    for i in range(k0, len(m.V)): m.V[i] = np.array(m.V[i], float) + (0, 0, cz)
    if roof != TILE:      # its own colour of tiles
        a, b = rgb(TILE), rgb(roof)
        for i in range(k0, len(m.V)):
            c = np.array(m.C[i], float); r = c / np.maximum(a, 1)
            if r.max() - r.min() < .06 and .6 < r.mean() < 1.45: m.C[i] = np.clip(b * r.mean(), 0, 255)
    return m
BOARD, SILVER, BROWN, BLUE = '#4a4038', '#7b8389', '#8a5540', '#47688a'
IE = {'ie0': (8.4, 7.2, '#ece4d2', None, TILE, 2, 0), 'ie1': (11, 8, '#efe8d8', BOARD, SILVER, 2, 1), 'ie2': (13.5, 8.6, '#e6dcc6', BOARD, TILE, 1, 2), 'ie3': (10, 8, '#e4dfd4', None, BLUE, 2, 3), 'ie4': (9.4, 7.6, '#f1ebde', BOARD, BROWN, 2, 0)}
for _k, (_n, _a) in enumerate(IE.items()): thing(_n, 420, 0)(lambda far, a=_a, k=_k: ie(far, 60 + k, *a))
@thing('kura', 420, 0)
def kura(far):      # a storehouse: thick white walls, the lower part in dark tiles laid crosswise with white joints
    m = M(70); W, D, H = 6.4, 5.4, 5.2; m.box(0, -1.6, D / 2, W + .2, 2.0, D + .2, '#96908a'); m.box(0, .4, D / 2, W, H - .4, D, '#f4f0e6'); m.box(0, .4, D / 2, W + .08, 1.7, D + .08, '#4b5157')
    if not far:
        for s, ax in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
            L = W if ax == 0 else D; n = int(L / .62)
            for i in range(n):
                for j in range(2):
                    x = -L / 2 + (i + .5) * L / n; y = .82 + j * .8; h = .40; P_ = lambda u, v: ((x + u, y + v, D / 2 + s * (D / 2 + .06)) if ax == 0 else (s * (W / 2 + .06), y + v, D / 2 + x + u))
                    for a, b in (((-.3, 0), (0, h)), ((0, h), (.3, 0)), ((.3, 0), (0, -h)), ((0, -h), (-.3, 0))): m.quad(P_(a[0], a[1] - .035), P_(a[0], a[1] + .035), P_(b[0], b[1] + .035), P_(b[0], b[1] - .035), '#f4f0e6', both=True)
    m.box(0, .5, -.12, 1.7, 2.3, .3, '#3a332d'); m.box(0, 3.5, -.1, .9, .8, .25, '#3a332d'); k = len(m.V); crown(m, W + 1.5, D + 1.5, H, 2.2, far, w=W * .7, lift=.08, tip=None)
    for i in range(k, len(m.V)): m.V[i] = np.array(m.V[i], float) + (0, 0, D / 2)
    return m
@thing('naya', 360, 0)
def naya(far):      # a farmer's open shed: posts, a rusty tin roof, crates of citrus, a net
    m = M(71); W, D = 7.5, 5; m.box(0, -1.2, D / 2, W, 1.25, D, '#9d968a'); [m.box(x, 0, z, .16, 2.9 if z < 1 else 2.4, .16, '#5b4635') for x in (-W / 2 + .1, 0, W / 2 - .1) for z in (.1, D - .1)]; m.box(0, 0, D - .05, W, 2.4, .08, '#7d6650'); [m.box(s * (W / 2 - .05), 0, D / 2, .08, 2.45, D, '#8a7058') for s in (-1, 1)]
    n = 15 if not far else 4
    for i in range(n): a, b = -W / 2 - .5 + (W + 1) * i / n, -W / 2 - .5 + (W + 1) * (i + 1) / n; up(m, (a, 3.05, -.7), (b, 3.05, -.7), (b, 2.45, D + .5), (a, 2.45, D + .5), tint('#8f5a42', 1.12 if i % 2 else .9))
    for i in range(9 if not far else 4): c = (i % 3, i // 3) if not far else (i % 2, i // 2); m.box(-2.6 + c[0] * .75, c[1] * .36, 2.2, .7, .33, .5, ('#e8a23a', '#3f7fb0', '#d9d4c4')[(i * 2) % 3])
    m.box(1.8, 0, 2.6, 2.2, .9, 1.1, '#5f8a6a'); return m

def hatake(far, seed, a, b, kind):      # vegetables in rows, 24 × 15 m
    m = M(seed); W, D = 24, 15; m.box(0, -.7, 0, W, .82, D, '#7a6248')
    for j in range(15):
        z = -D / 2 + .6 + j * .98; m.quad((-W / 2 + .3, .13, z - .3), (-W / 2 + .3, .25, z), (W / 2 - .3, .25, z), (W / 2 - .3, .13, z - .3), '#6d553c', both=True); m.quad((-W / 2 + .3, .25, z), (-W / 2 + .3, .13, z + .3), (W / 2 - .3, .13, z + .3), (W / 2 - .3, .25, z), '#7f6750', both=True); c = a if j // 5 != 1 else b
        if far: m.box(0, .2, z, W - .8, .28, .34, c); continue
        for i in range(26):
            x = -W / 2 + .7 + i * .9 + m.R.uniform(-.1, .1); r = m.R.uniform(.20, .30)
            for q in range(5 if kind == 0 else 4): t = q * 1.2566 + i; u, v = math.cos(t) * r, math.sin(t) * r; m.quad((x - v * .4, .22, z + u * .4), (x + u - v * .5, .36 + .1 * kind, z + v + u * .5), (x + u * 1.3, .50 + .22 * kind, z + v * 1.3), (x + v * .4, .22, z - u * .4), tint(c, m.R.uniform(.85, 1.18)), both=True)
    return m
@thing('hatake', 420, 0)
def hatake0(far): return hatake(far, 81, '#6f9a45', '#4f7f3f', 0)
@thing('hatake1', 420, 0)
def hatake1(far): return hatake(far, 82, '#8fb054', '#7f9f5f', 1)
def niwa_(far, seed, c):      # 3 m of garden edge: a low wall of stone, a clipped hedge behind it
    m = M(seed); m.box(0, -1.1, 0, 3.02, 1.65, .32, '#a39c8f'); m.box(0, .55, 0, 3.02, .09, .42, '#bdb6a8')
    if far: m.box(0, .5, .42, 3.0, .85, .6, c); return m
    n = 26
    for i in range(n * 3): x, y, z = m.R.uniform(-1.5, 1.5), m.R.uniform(.62, 1.38), .42 + m.R.uniform(-.36, .36); a = m.R.uniform(0, 3.14); u, v = math.cos(a) * .22, math.sin(a) * .22; m.add([(x - u, y - .10, z - v), (x + u, y - .06, z + v), (x + u * .8, y + .15, z + v * .8), (x - u * .8, y + .12, z - v * .8)], [(0, .75, -.65)] * 4, rgb(tint(c, m.R.uniform(.8, 1.25))), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    m.box(0, .5, .42, 2.98, .80, .56, tint(c, .72)); return m
@thing('niwa', 260, 0)
def niwa(far): return niwa_(far, 83, '#4d7038')
@thing('niwa1', 260, 0)
def niwa1(far): return niwa_(far, 84, '#6a7f3a')
@thing('sanmon', 420, 0)
def sanmon(far):      # a temple's gate: four posts, open doors, a tiled gable roof
    m = M(85); [m.box(x, 0, z, .34, 3.6, .34, WOOD) for x in (-1.9, 1.9) for z in (-.9, .9)]; m.box(0, 3.3, -.9, 4.6, .36, .36, WOOD); m.box(0, 3.3, .9, 4.6, .36, .36, WOOD); [m.box(s * 1.75, .1, .1, .12, 2.9, 1.5, '#6b4a34') for s in (-1, 1)]; [m.box(s * 4.1, 0, 0, 4.2, 1.9, .28, '#efe8da') or m.box(s * 4.1, 1.9, 0, 4.2, .24, .8, tint(TILE, .95)) for s in (-1, 1)]
    k0 = len(m.V); crown(m, 6.0, 4.0, 3.62, 1.9, far, w=4.4, lift=.18, tip=None); m.box(0, -.4, 0, 4.4, .5, 2.6, '#a8a194'); return m
@thing('hondo', 900, 0)
def hondo(far):      # a temple's hall: a wide sweeping roof over dark posts and white bays, steps before it (front −z, on z 0)
    m = M(86); W, D, H = 15, 12, 4.6; cz = D / 2; m.box(0, -1, 0, W + 3, 1.7, D + 3, '#a8a194'); m.box(0, .7, 0, W, H, D, '#efe8da')
    for ax in range(4):
        L, E = (W, D / 2) if ax % 2 == 0 else (D, W / 2); T = lambda x, y, z, E=E, ax=ax: ((x, y, -z), (z, y, x), (-x, y, z), (-z, y, -x))[ax]; q = lambda a, b, u, v, c, o: m.quad(T(a, u, E + o), T(a, v, E + o), T(b, v, E + o), T(b, u, E + o), c, both=True); n = 5 if ax % 2 == 0 else 4; w = L / n
        for i in range(n + 1): x = -L / 2 + i * w; q(x - .17, x + .17, .7, 5.3, WOOD, .12)
        q(-L / 2, L / 2, 4.7, 5.05, WOOD, .14); q(-L / 2, L / 2, .7, 1.05, WOOD, .1)
        for i in range(n):
            x = -L / 2 + (i + .5) * w
            if ax == 0 or i % 2: q(x - w / 2 + .3, x + w / 2 - .3, 1.05, 3.9, '#5a4130', .05); [q(x - w / 2 + .3 + j * (w - .6) / 8, x - w / 2 + .38 + j * (w - .6) / 8, 1.05, 3.9, '#8a6a4c', .08) for j in range(0 if far else 9)]
    [m.box(0, -.9 + i * .28, -D / 2 - 3.4 + i * .42, 4.4, .9, .5, '#bdb6a8') for i in range(5)]; crown(m, W + 5, D + 5, 5.35, 6.0, far, w=W * .72, lift=.75, tip=None); gable(m, 0, 5.6, -D / 2 - 1.5, 6, 2.2, 4, (0, -1), far)
    for i in range(len(m.V)): m.V[i] = np.array(m.V[i], float) + (0, 0, cz)
    return m
@thing('sanju', 2400, 0)
def sanju(far):      # a pagoda of three storeys, its ringed spire of bronze
    m = M(87); y = .9; m.box(0, -1, 0, 8.4, 1.9, 8.4, '#a8a194')
    for i, (w, h) in enumerate(((6.2, 3.4), (5.2, 2.5), (4.4, 2.4))):
        m.box(0, y, 0, w, h, w, '#efe8da'); [m.box(a * (w / 2 - .1), y, b * (w / 2 - .1), .36, h, .36, '#9a3f2c') for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; m.box(0, y + h - .5, 0, w + .5, .34, w + .5, '#9a3f2c'); m.box(0, y, 0, w + 1.0, .16, w + 1.0, '#9a3f2c'); [m.box(a * w * .0, y + .3, s * (w / 2 + .02), 1.3, h * .55, .1, '#5a4130') for s in (-1, 1) for a in (0,)]; y += h
        nw = (5.2, 4.4, .5)[i]; skirt(m, w + 4.0, w + 4.0, nw, nw, y - .15, 1.35 if i < 2 else 2.3, far, lift=.55, soffit='#8a4a38'); y += 1.2 if i < 2 else 2.0
    m.lathe(0, y, 0, [(.45, 0), (.45, .4), (.12, .5), (.09, 5.4), (.01, 6)], 8 if not far else 5, '#7f8a6a'); [m.ring(0, y + 1.1 + k * .45, 0, .42 - k * .02, .06, 12 if not far else 6, '#7f8a6a', axis=(0, 1, 0), sides=3) for k in range(8)]; return m

def fruit(m, x, y, z, r, far):      # a citrus tree: a dark heart, glossy leaves turned every way, fruit
    if far: m.ball(x, y + r * .95, z, r, '#3f6a30', 5, sy=.92); [m.ball(x + math.cos(a) * r * .85, y + r * (.8 + .3 * math.sin(a * 3)), z + math.sin(a) * r * .85, .13, '#f39422', 4) for a in (4, 4.8, 5.6)]; return
    m.rod((x, y - .1, z), (x, y + r * .5, z), .09, .07, 5, '#6b5540'); m.ball(x, y + r * .95, z, r * .80, '#2c4d24', 7, sy=.9); n = 78
    for i in range(n):
        a, e = i * 2.39996, math.acos(1 - 1.7 * (i + .5) / n); d = np.array([math.sin(e) * math.cos(a), math.cos(e) * .92, math.sin(e) * math.sin(a)]); c = np.array([x, y + r * .95, z]) + d * r * m.R.uniform(.84, 1.06); u = np.cross(d, [.2, 1, .1]); u /= np.linalg.norm(u) + 1e-9; v = np.cross(u, d); w = r * .24; q = m.R.uniform(-1, 1); u, v = u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q)
        m.add([c - u * w * .6, c + v * w + d * .05, c + u * w * .6, c - v * w * .6], [d + [0, .3, 0]] * 4, rgb(tint('#4b7a38', m.R.uniform(.78, 1.28))), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], 0, .25)
    for i in range(10): a, h = i * 2.4, m.R.uniform(.45, 1.45); s = math.sqrt(max(.05, 1 - (h - .95) ** 2)); m.ball(x + math.cos(a) * r * s * 1.0, y + r * h, z + math.sin(a) * r * s * 1.0, .085, ('#f39422', '#f7a838')[i % 2], 6)
@thing('mikanbata', 520, 0)
def mikanbata(far):      # 18 m of citrus terraces on a hillside: three dry-stone walls, a step of earth and a row of trees on each (front −z)
    m = M(88); R = np.random.default_rng(14)
    for k, z in enumerate((0, 4.6, 9.2)):
        y = 1.15 + k * 1.5; h = y - (k * 1.5 - .4 if k else -1.6); n = 3 if k else 4
        m.quad((-9.05, y - h, z), (-9.05, y, z + .22), (9.05, y, z + .22), (9.05, y - h, z), '#6a6458', both=True)
        for j in range(n if not far else 2):
            x = -9.05; hh = h / (n if not far else 2)
            while x < 9.0:
                w = min(R.uniform(.5, 1.05) * (1 if not far else 3), 9.05 - x); t0, t1 = j / (n if not far else 2), (j + 1) / (n if not far else 2); m.quad((x + .03, y - h + t0 * h + .02, z + .22 * t0 - .06), (x + .03, y - h + t1 * h - .02, z + .22 * t1 - .06), (x + w - .03, y - h + t1 * h - .02, z + .22 * t1 - .06), (x + w - .03, y - h + t0 * h + .02, z + .22 * t0 - .06), tint('#a89f8c', R.uniform(.82, 1.14))); x += w
        up(m, (-9.05, y - .03, z + .15), (9.05, y - .03, z + .15), (9.05, y + .1, z + 4.7), (-9.05, y + .1, z + 4.7), '#7d8a4a', 0)
        for s in (-1, 1): m.quad((s * 9.05, y - h, z), (s * 9.05, y, z + .2), (s * 9.05, y, z + 4.8), (s * 9.05, y - h, z + 4.8), '#8f8776', both=True)
        for i in range(6 if not far else 5): fruit(m, -7.5 + i * (3.0 if not far else 3.75) + R.uniform(-.25, .25), y, z + 2.2 + R.uniform(-.3, .3), R.uniform(1.05, 1.35), far)
    return m
@thing('kidomon', 900, 0)
def kidomon(far):      # the old town's gate over the road: heavy posts, a barred upper storey, a tiled roof, two lanterns (the way through 9.6 m wide, 5 m high)
    m = M(89)
    for s in (-1, 1):
        for z in (-1.1, 1.1): m.box(s * 5.35, -.5, z, .55, 6.2, .55, WOOD)
        m.box(s * 5.35, -.6, 0, 1.2, 1.0, 3.2, '#a39c8f'); m.box(s * 5.35, .4, 0, .2, 4.4, 1.9, '#6b4a34'); m.box(s * 7.4, -.6, 0, 3.6, 2.7, .4, '#efe8da'); m.box(s * 7.4, 2.1, 0, 3.7, .26, .95, tint(TILE, .95)); m.lathe(s * 4.3, 3.95, -1.35, [(.14, 0), (.34, .12), (.38, .5), (.34, .88), (.14, 1.0)], 12 if not far else 6, '#fff0cf', .25)
    m.box(0, 5.1, -1.1, 11.6, .55, .5, WOOD); m.box(0, 5.1, 1.1, 11.6, .55, .5, WOOD); m.box(0, 5.65, 0, 11.2, 1.7, 2.3, '#efe8da'); n = 22 if not far else 0
    for z in (-1.17, 1.17): m.box(0, 5.8, z, 9.6, 1.3, .06, '#3a302a'); [m.box(-4.7 + i * 9.4 / 21, 5.8, z * 1.03, .12, 1.3, .06, '#8a6a4c') for i in range(n)]
    crown(m, 13.4, 5.2, 7.3, 2.6, far, w=10.4, lift=.35, tip=None); return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('kei', 'hatch', 'truck', 'scooter', 'bikes', 'jihans', 'bench', 'post', 'satsuki', 'toro', 'busstop', 'hanami')}
    for n, f in EXTRA.items(): A[n] = two(f)
    d = {'format': T['format'], 'note': 'Shimanami: tools/shimanami/kit.py', 'sheet': '../nippon/' + T['sheet'] if '/' not in T['sheet'] else T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/shimanami/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f)
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
