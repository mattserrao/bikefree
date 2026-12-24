#!/usr/bin/env python3
"""[tokyo treatment, 24 Dec 2026] Tokyo's own models, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py): the clock house on the great crossing, the white keep in its
floodlights, the bullet train, and what dresses the squares by the moat: planted beds in granite, low stone lamps, a print in its frame, a cat, a heron. All of it invented or simplified; no maker's name anywhere.
  python3 tools/tokyo/kit.py [-v]      → models/tokyo/street.json      a model's front is −z; y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
def thing(name, reach=110, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f


def up(m, pts, y0, y1, col, glow=0, gloss=0):
    """an upright wall round a plan (its corners anticlockwise seen from above, x to the right, z to the back)"""
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]): m.quad((a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b), col, glow, gloss)
def flat(m, pts, y, col, glow=0):
    c = np.mean(pts, 0)
    for (a, b), (e, d) in zip(pts, pts[1:] + pts[:1]): m.quad((a, y, b), (e, y, d), (c[0], y, c[1]), (c[0], y, c[1]), col, glow) if False else m.add([(a, y, b), (e, y, d), (c[0], y, c[1])], [(0, 1, 0)] * 3, rgb(col), [0, 1, 2], glow)
def grow(pts, d): c = np.mean(pts, 0); return [(x + np.sign(x - c[0]) * d, z + np.sign(z - c[1]) * d) for x, z in pts]
def slab(m, pts, y0, y1, d, col, glow=0): q = grow(pts, d); up(m, q, y0, y1, col, glow); flat(m, q, y1, col, glow)


# ---------------------------------------------------------------------------------------------------------------- the clock house: pale stone, a rounded front, four floors of tall lit windows, a clock on every side of its tower
STONE, TRIM, ROOM, SHOP, COPPER, IRON = '#d9c9a9', '#c2b08e', '#ffd59a', '#ffe9c6', '#5f8a7c', '#2b2a28'
@thing('tk_clockhouse', 900, 0, [30, '#ffdca8', 1.2])
def clockhouse(far):
    m = M(1); n = 5 if not far else 2; arc = [(-9 + 5 * (1 - math.cos(t)), -4 - 5 * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)]; plan = [*arc, *[(-x, z) for x, z in arc[::-1]], (9, 9), (-9, 9)]; plan = plan[::-1]
    up(m, plan, 0, 21.1, STONE, .10)
    def bays(y0, y1, w0, col, glow, head=False):
        for (a, b), (c, d) in zip(plan, plan[1:] + plan[:1]):
            L = math.hypot(c - a, d - b); k = max(1, round(L / 3.4)); ux, uz = (c - a) / L, (d - b) / L; nx, nz = -uz, ux
            if nx * (a + c) / 2 + nz * (b + d) / 2 < 0: nx, nz = -nx, -nz
            for i in range(k):
                q = L * (i + .5) / k; w = min(w0, L / k * .74) / 2; T = lambda s, y, o: (a + ux * (q + s) + nx * o, y, b + uz * (q + s) + nz * o)
                warm = tint(col, .82 + .18 * m.R.random()); m.quad(T(-w, y0, .05), T(w, y0, .05), T(w, y1, .05), T(-w, y1, .05), warm, glow * (.75 + .25 * m.R.random()), both=False)
                m.quad(T(w, y0, .05), T(-w, y0, .05), T(-w, y1, .05), T(w, y1, .05), warm, glow)
                if not far:
                    for s in (-w, 0, w): m.box(*T(s, y0, .08), .09, y1 - y0, .09, IRON, yaw=-math.atan2(uz, ux))
                    m.box(*T(0, y0 + (y1 - y0) * .68, .08), 2 * w, .08, .09, IRON, yaw=-math.atan2(uz, ux)); m.box(*T(0, y1, .12), 2 * w + .5, .34, .3, TRIM, yaw=-math.atan2(uz, ux)); m.box(*T(0, y0 - .22, .14), 2 * w + .3, .22, .34, TRIM, yaw=-math.atan2(uz, ux))
    bays(.7, 5.0, 3.0, SHOP, 1.0)
    for i in range(3): bays(7.7 + i * 4.3, 10.7 + i * 4.3, 1.9, ROOM, .85)
    for y0, y1, d in ((0, .55, .12), (5.7, 6.5, .45), (19.7, 20.2, .3), (20.2, 21.1, .85), (21.1, 22.2, .1)): slab(m, plan, y0, y1, d, TRIM, .12)
    if not far:      # the awnings' line over the shops, small lamps in the cornice's shade
        for x in np.linspace(-6.6, 6.6, 7): m.box(x, 6.52, -8.2 if abs(x) < 4.5 else -6.6, .5, .16, .3, '#fff0d0', glow=1)
    sq = lambda r: [(-r, r), (r, r), (r, -r), (-r, -r)][::-1]; Y = 22.2
    up(m, sq(5.6), Y, Y + 1.6, STONE, .22); slab(m, sq(5.6), Y + 1.6, Y + 2.2, .4, TRIM, .2); up(m, sq(4.9), Y + 2.2, Y + 12.4, STONE, .30); slab(m, sq(4.9), Y + 12.4, Y + 13.2, .7, TRIM, .2)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box(i * 4.9, Y + 2.2, j * 4.9, .9, 10.4, .9, TRIM, glow=.2); m.lathe(i * 5.0, Y + 13.2, j * 5.0, [(.42, 0), (.3, .5), (.36, .7), (.02, 1.7)], 6, TRIM)
    for k in range(4):
        a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, y, z: (x * ca + z * sa, y, -x * sa + z * ca); cy = Y + 7.3; KR = 1.5; T0 = T; T = lambda x, y, z: T0(x * KR, cy + (y - cy) * KR, z - 1.3); s = 24 if not far else 10
        for R, z, col, g in ((3.0, -3.66, '#8a6a34', .25), (2.72, -3.70, '#fff6e2', 1)):
            for i in range(s): t, u = i / s * 2 * math.pi, (i + 1) / s * 2 * math.pi; m.add([T(0, cy, z), T(math.cos(t) * R, cy + math.sin(t) * R, z), T(math.cos(u) * R, cy + math.sin(u) * R, z)], [T(0, 0, -1)] * 3, rgb(col), [0, 1, 2, 0, 2, 1], g)
        for i in range(12): t = i / 12 * 2 * math.pi; r0, r1, w = (2.0 if i % 3 == 0 else 2.2), 2.52, (.13 if i % 3 == 0 else .07); c, q = math.cos(t), math.sin(t); m.quad(T(c * r0 - q * w, cy + q * r0 + c * w, -3.74), T(c * r0 + q * w, cy + q * r0 - c * w, -3.74), T(c * r1 + q * w, cy + q * r1 - c * w, -3.74), T(c * r1 - q * w, cy + q * r1 + c * w, -3.74), '#1c1b1a', both=True)
        for t, L, w in ((math.radians(90 + 22), 1.45, .15), (math.radians(90 - 60), 2.15, .10)): c, q = math.cos(t), math.sin(t); m.quad(T(-q * w, cy + c * w, -3.77), T(q * w, cy - c * w, -3.77), T(c * L + q * w * .4, cy + q * L - c * w * .4, -3.77), T(c * L - q * w * .4, cy + q * L + c * w * .4, -3.77), '#1c1b1a', both=True)
    z = Y + 13.2; m.lathe(0, z, 0, [(5.7, 0), (5.1, 1.0), (3.6, 1.7), (3.3, 3.1), (3.5, 3.3), (2.7, 4.4), (1.3, 5.3), (.45, 5.9), (.35, 7.2), (.02, 9.0)], 8 if far else 16, COPPER, .16); m.ball(0, z + 7.2, 0, .42, '#ffe2a0', 8, glow=1)
    return m


# ---------------------------------------------------------------------------------------------------------------- the keep: a stone foot, three white floors in the floodlights, grey roofs with lifted corners
WALL, TILE, TILE2, WOOD, ROCK = '#f4f0e6', '#3b4652', '#566370', '#2a2622', '#8f8878'
def roof(m, w, d, y, out, rise, top, far):
    """a skirt of tiles from the eaves (out beyond the wall, its corners lifted) up to a smaller plan `top` (half sizes)"""
    W, D = w / 2 + out, d / 2 + out; n = 8 if not far else 2
    for k in range(4):
        a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h, z: (x * ca + z * sa, h, -x * sa + z * ca); A, B = (W, D) if k % 2 == 0 else (D, W); U, V_ = top if k % 2 == 0 else top[::-1]
        for j in range(3 if not far else 1):
            t0, t1 = (j / 3, (j + 1) / 3) if not far else (0, 1); g = lambda t: 1 - (1 - t) ** 1.0; h = lambda t: rise * (t ** 1.5)
            for i in range(n):
                f0, f1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; lift = lambda f, t: .75 * abs(f) ** 4 * (1 - t) ** 2
                q = lambda f, t: T(f * (A + (U - A) * g(t)), y + h(t) + lift(f, t), -(B + (V_ - B) * g(t))); m.quad(q(f1, t0), q(f0, t0), q(f0, t1), q(f1, t1), TILE if j % 2 else tint(TILE, 1.12), .05, .2)
        for i in range(n): f0, f1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; e = lambda f: .75 * abs(f) ** 4; m.quad(T(f1 * A, y - .32 + e(f1), -B), T(f0 * A, y - .32 + e(f0), -B), T(f0 * A, y + e(f0), -B), T(f1 * A, y + e(f1), -B), '#cdbb9c', .22); m.quad(T(f0 * A, y - .32 + e(f0), -B), T(f1 * A, y - .32 + e(f1), -B), T(f1 * (w / 2 if k % 2 == 0 else d / 2), y - .2, -(d / 2 if k % 2 == 0 else w / 2)), T(f0 * (w / 2 if k % 2 == 0 else d / 2), y - .2, -(d / 2 if k % 2 == 0 else w / 2)), '#cfc6b2', .35)
def white(m, w, d, y, h, far, lit=.62):
    """a floor: plaster, brighter towards the lamps at its foot, a dark row of slats"""
    s = 7 if not far else 3; W, D = w / 2, d / 2; Q = [(-W, -D), (-W, D), (W, D), (W, -D)][::-1]
    for i in range(s): t = i / s; up(m, Q, y + h * t, y + h * (i + 1) / s, ('#ffdca6', '#f2d2a4', '#dfc4a0', '#c9b49b', '#b3a596', '#9f9792', '#8d898e')[round(t * 6)], lit * .68 * (1 - .80 * t))      # (warm at its foot, where the lamps are; the shade of the eaves at its top)
    up(m, [(x * 1.004, z * 1.004) for x, z in Q], y, y + h * .16, WOOD)
    for k in range(4):
        a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h_, z: (x * ca + z * sa, h_, -x * sa + z * ca); A, B = (W, D) if k % 2 == 0 else (D, W); n = max(2, round(A * 2 / 3.4))
        for i in range(n): x = -A + 2 * A * (i + .5) / n; m.quad(T(x + .55, y + h * .42, -B - .03), T(x - .55, y + h * .42, -B - .03), T(x - .55, y + h * .76, -B - .03), T(x + .55, y + h * .76, -B - .03), '#ffcf8a' if (i + k) % 3 else WOOD, .7 if (i + k) % 3 else 0)
        for i in range(n if not far else 0):
            for o in (-.3, 0, .3): x = -A + 2 * A * (i + .5) / n + o; m.quad(T(x + .07, y + h * .42, -B - .06), T(x - .07, y + h * .42, -B - .06), T(x - .07, y + h * .76, -B - .06), T(x + .07, y + h * .76, -B - .06), '#c9b697', .2)
def gable(m, w, y, h, z, k):      # a small triangular gable on a roof's front
    ca = 1 if k == 0 else -1; T = lambda x, a, b: (x * ca, a, b * ca); m.add([T(w / 2, y, z), T(-w / 2, y, z), T(0, y + h, z)], [T(0, 0, -1)] * 3, rgb('#d8c4a2'), [0, 1, 2], .30); m.quad(T(w / 2 + .5, y - .2, z - .35), T(0, y + h + .35, z - .35), T(0, y + h + .6, z + 3), T(w / 2 + .6, y, z + 3), TILE, .05, both=True); m.quad(T(-w / 2 - .5, y - .2, z - .35), T(0, y + h + .35, z - .35), T(0, y + h + .6, z + 3), T(-w / 2 - .6, y, z + 3), TILE2, .05, both=True)
@thing('tk_keep', 1200, 0, [34, '#fff0d2', 1.1])
def keep(far):
    m = M(2); R = m.R; n, k = (9, 6) if not far else (3, 2); half = lambda t: 11.4 + 3.6 * (1 - t) ** 1.8      # the foot: courses of cut stone, battered
    for q in range(4):
        a = q * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h, z: (x * ca + z * sa, h, -x * sa + z * ca)
        for j in range(k):
            t0, t1 = j / k, (j + 1) / k
            for i in range(n): o = (j % 2) * .5; f0, f1 = max(-1, -1 + 2 * (i - o) / n + .0), min(1, -1 + 2 * (i + 1 - o) / n) if i + 1 < n else 1; m.quad(T(f1 * half(t0), t0 * 10, -half(t0)), T(f0 * half(t0), t0 * 10, -half(t0)), T(f0 * half(t1), t1 * 10, -half(t1)), T(f1 * half(t1), t1 * 10, -half(t1)), tint(ROCK, .78 + .4 * R.random()), .06 + .20 * (1 - t0))
    y = 10
    for w, d, h, lit in ((20, 20, 5.4, .66), (15.4, 15.4, 4.6, .58), (11, 11, 4.4, .52)):
        white(m, w, d, y, h, far, lit); nw = {20: 15.4, 15.4: 11}.get(w); y += h
        if nw: roof(m, w, d, y, 2.1, 2.5, (nw / 2, nw / 2), far); [gable(m, 6.4 if w == 20 else 4.6, y + .5, 2.9, -(w / 2 + .6), s) for s in (0, 1)]; y += 2.3
    roof(m, 11, 11, y, 2.2, 2.6, (5.2, 2.4), far); z = y + 2.6; m.quad((5.2, z, -2.4), (-5.2, z, -2.4), (-5.2, z + 2.6, 0), (5.2, z + 2.6, 0), TILE, .06, .2); m.quad((-5.2, z, 2.4), (5.2, z, 2.4), (5.2, z + 2.6, 0), (-5.2, z + 2.6, 0), TILE2, .06, .2)
    for s in (-1, 1): m.add([(s * 5.1, z, -2.3), (s * 5.1, z, 2.3), (s * 5.1, z + 2.5, 0)], [(s, 0, 0)] * 3, rgb(WALL), [0, 1, 2, 0, 2, 1], .5); m.lathe(s * 4.9, z + 2.7, 0, [(.42, 0), (.5, .5), (.22, 1.1), (.34, 1.6), (.02, 2.0)], 6, '#e8bc50', .55, .8)
    m.box(0, z + 2.5, 0, 10.6, .45, .6, '#2c353e'); return m


# ---------------------------------------------------------------------------------------------------------------- the bullet train: 25 m a car, white over blue, its windows lit; a long nose at each end
WHITE, BLUE = '#f3f6f8', '#1d55a8'
def body(m, z0, z1, f0=(1, 1, 0), f1=(1, 1, 0), glow=.12):
    """a length of it; f: (how wide, how high, how low its roof line sits forward) at each end"""
    prof = [(1.45, .55), (1.69, 1.0), (1.69, 2.35), (1.5, 3.1), (1.0, 3.55), (.35, 3.68)]; S = [(-x, y) for x, y in prof[::1]] + [(x, y) for x, y in prof[::-1]]
    for (a, b), (c, d) in zip(S, S[1:]):
        g = lambda p, q, f, z: (p * f[0], .55 + (q - .55) * f[1], z); blue = max(b, d) < 1.05 or False; m.quad(g(a, b, f0, z0), g(c, d, f0, z0), g(c, d, f1, z1), g(a, b, f1, z1), BLUE if blue else WHITE, glow, .6, both=True)
def stripe(m, z0, z1, y0, y1, col, glow, x=1.705):
    for s in (-1, 1): m.quad((s * x, y0, z0), (s * x, y0, z1), (s * x, y1, z1), (s * x, y1, z0), col, glow, both=True)
def under(m, z0, z1): m.box(0, .05, (z0 + z1) / 2, 2.7, .55, z1 - z0 - .3, '#2a2e33')
@thing('tk_shin_mid', 700, 0)
def shin_mid(far):
    m = M(3); body(m, -12.4, 12.4); under(m, -12.4, 12.4); stripe(m, -12.4, 12.4, 1.28, 1.5, BLUE, .15)
    if far: stripe(m, -11, 11, 1.85, 2.4, '#ffe9c0', .95)
    else: [stripe(m, z - .5, z + .5, 1.85, 2.42, '#ffe9c0', 1) for z in np.arange(-10.2, 10.3, 1.36)]; [stripe(m, z - .4, z + .4, .75, 2.55, '#dfe6ea', .1, 1.715) for z in (-11.6, 11.6)]
    for z in (-12.45, 12.45): m.box(0, .6, z, 2.7, 2.8, .1, '#23272b')
    return m
def nose(sgn):
    def f(far):
        m = M(4); body(m, 1.5, 12.4); under(m, -6, 12.4); st = [(1.5, 1, 1), (-1.5, .99, .97), (-4, .95, .84), (-6.5, .88, .62), (-9, .76, .40), (-11, .58, .25), (-12.4, .30, .14)]
        for (a, u, v), (b, p, q) in zip(st, st[1:]): body(m, b, a, (p, q, 0), (u, v, 0), .14)
        stripe(m, 1.5, 12.4, 1.28, 1.5, BLUE, .15); stripe(m, 2.2, 11, 1.85, 2.42, '#ffe9c0', .95)
        m.quad((.72, 2.72, -4.35), (-.72, 2.72, -4.35), (-.82, 3.42, -2.0), (.82, 3.42, -2.0), '#1a222b', .05, .9, both=True)      # the cab's window
        for s in (-1, 1): m.ball(s * .92, 1.42, -9.25, .27, '#fff6dc' if sgn < 0 else '#ff3b30', 8, glow=1)
        if sgn > 0:
            for i in range(len(m.V)): m.V[i] = np.array([-m.V[i][0], m.V[i][1], -m.V[i][2]]); m.N[i] = np.array([-m.N[i][0], m.N[i][1], -m.N[i][2]])
        return m
    return f
thing('tk_shin_nose', 700, 0)(nose(-1)); thing('tk_shin_tail', 700, 0)(nose(1))


# ---------------------------------------------------------------------------------------------------------------- the squares
GRANITE, GRAVEL, MOSS, AZ, LEAF = '#b3aca0', '#9d978b', '#4d6b3a', '#d8578a', '#3f6236'
def bed(kind):
    """a planted bed 9 × 3.6 m: a granite kerb one can sit on, moss and raked gravel, clipped azaleas, three stones, a light at their feet"""
    def f(far):
        m = M(20 + kind); R = m.R; L, W = 4.5, 1.8
        for z in (-W, W): m.box(0, 0, z, 2 * L + .4, .46, .4, GRANITE)
        for x in (-L, L): m.box(x, 0, 0, .4, .46, 2 * W, GRANITE)
        m.quad((-L, .36, W), (L, .36, W), (L, .36, -W), (-L, .36, -W), MOSS)
        if not far: m.quad((-L + .4, .375, W - .3), (L * .1, .375, W - .3), (L * .3, .375, -W + .3), (-L + .4, .375, -W + .3), GRAVEL)
        for i in range(6 if not far else 3): x = -L + 1 + (2 * L - 2) * i / (5 if not far else 2); r = .55 + .3 * R.random(); z = R.uniform(-.8, .8); m.ball(x, .42, z, r, AZ if (i + kind) % 3 == 0 else LEAF, 9 if not far else 5, sy=.72, glow=.05)
        if not far:
            for i in range(34): a, x0 = R.uniform(0, 6.28), -L + 1 + (2 * L - 2) * R.integers(0, 6) / 5; m.ball(x0 + math.cos(a) * .55, .62 + R.uniform(0, .3), math.sin(a) * .5, .07, '#f08ab0', 4, glow=.12)
        for x, r, h in ((-2.6 + kind, .5, 1.25), (-1.9 + kind, .42, .7), (1.7, .5, .55)): m.lathe(x, .3, .3, [(r, 0), (r * .95, h * .5), (r * .55, h * .92), (.02, h)], 6, tint('#7c7870', .85 + .3 * R.random()), .04)
        for x in (-3.4, 0, 3.4): m.box(x, .4, -W + .5, .22, .12, .22, '#ffe0a8', glow=1)
        return m
    return f
for k in range(3): thing(f'tk_bed{k}', 190, .7, [8, '#ffd9a0', .55])(bed(k))
@thing('tk_andon', 220, .5, [11, '#ffd296', .9, 1.1])
def andon(far):      # a low square lamp of granite and paper
    m = M(30); m.box(0, 0, 0, .62, .22, .62, GRANITE); m.box(0, .22, 0, .42, .95, .42, '#ffe3b0', glow=.95); m.box(0, 1.17, 0, .66, .13, .66, tint(GRANITE, .85))
    if not far:
        for i in (-1, 1):
            for j in (-1, 1): m.box(i * .21, .22, j * .21, .07, .95, .07, '#3a3630')
        for k in range(1, 3): m.box(0, .22 + .32 * k, 0, .45, .035, .45, '#3a3630')
    return m
@thing('tk_print', 200, .3, [7, '#ffe2b4', .5])
def printed(far):      # a print in a wide frame on the arches' brick, a lamp over it: a wave of blue and a red sun, drawn here
    m = M(31); m.box(0, 0, 0, 3.0, 1.75, .12, '#2a2622'); z = -.075; m.quad((1.4, .1, z), (-1.4, .1, z), (-1.4, 1.65, z), (1.4, 1.65, z), '#f0e2c2', .5)
    k = 28 if not far else 7; w = 2.8 / k
    for j, (y0, amp, f, col) in enumerate(((.98, .20, 5.2, '#8fb4cc'), (.74, .22, 4.1, '#4a82b4'), (.50, .17, 6.3, '#234f86'))):      # three swells one before the other, each with a pale crest
        g = lambda i: y0 + amp * math.sin(i / k * f + j * 1.9) + amp * .35 * math.sin(i / k * f * 2.3 + j)
        for i in range(k): x = 1.4 - i * w; zz = z - .01 - j * .008; m.quad((x, .1, zz), (x - w, .1, zz), (x - w, g(i + 1), zz), (x, g(i), zz), col, .45); m.quad((x, g(i) - .05, zz - .004), (x - w, g(i + 1) - .05, zz - .004), (x - w, g(i + 1), zz - .004), (x, g(i), zz - .004), '#f4efdf', .5)
    m.lathe(-.75, 1.36, z - .006, [(.2, 0), (.001, .002)], 14, '#c8372c', .5, axis=(0, 0, -1)); m.box(0, 1.9, -.25, 2.2, .07, .16, '#fff0cc', glow=1); return m
@thing('tk_cat', 90, .5)
def cat(far):      # white with a dark patch, sitting, looking at the road
    m = M(32); c = '#f2efe8'; m.lathe(0, 0, .05, [(.17, 0), (.2, .12), (.15, .32), (.09, .44)], 9, c, .08); m.ball(0, .53, -.05, .125, c, 9, glow=.08)
    for s in (-1, 1): m.lathe(s * .07, .61, -.04, [(.045, 0), (.004, .1)], 4, '#3a3532'); m.ball(s * .045, .55, -.165, .018, '#ffd25a', 5, glow=.9); m.lathe(s * .08, 0, -.12, [(.045, 0), (.04, .22)], 5, c, .08)
    m.ball(.05, .26, .1, .135, '#3a3532', 8); m.rod((.12, .04, .2), (.3, .06, -.05), .035, .025, 5, '#3a3532'); return m
@thing('tk_heron', 160, .4)
def heron(far):      # grey, on one leg
    m = M(33); m.rod((0, 0, 0), (0, .62, .02), .016, .016, 4, '#8a7a4a'); m.rod((.06, .55, 0), (.09, .36, -.1), .014, .012, 4, '#8a7a4a'); m.lathe(0, .60, .28, [(.02, -.42), (.13, -.2), (.17, .1), (.09, .38), (.01, .5)], 8, '#93a0ac', .08, axis=(0, .62, -.78))
    for a, b, r in (((0, .96, -.02), (0, 1.16, -.16), .05), ((0, 1.16, -.16), (0, 1.36, -.04), .04), ((0, 1.36, -.04), (0, 1.52, -.1), .035)): m.rod(a, b, r, r * .85, 5, '#dfe4e6')
    m.ball(0, 1.55, -.13, .06, '#f0f2f2', 6, glow=.08); m.rod((0, 1.55, -.18), (0, 1.51, -.44), .02, .004, 4, '#d8a23a'); m.rod((0, 1.59, -.1), (0, 1.54, .14), .014, .003, 3, '#20242a'); return m

@thing('tk_plate', 240, 0)
def plate(far):      # the bridge's sign: blue enamel, a white rim, an arrow for the way under it
    m = M(40); m.box(0, 0, 0, 2.7, 1.35, .08, '#f2f4f4', glow=.25); z = -.05; m.quad((1.24, .11, z), (-1.24, .11, z), (-1.24, 1.24, z), (1.24, 1.24, z), '#1f55a5', .35)
    z = -.06; m.quad((.12, .25, z), (-.12, .25, z), (-.12, .75, z), (.12, .75, z), '#f6f8f8', .5); m.add([(.36, .72, z), (-.36, .72, z), (0, 1.12, z)], [(0, 0, -1)] * 3, rgb('#f6f8f8'), [0, 1, 2], .5); return m
def kasa(col, k):
    def f(far):      # an open umbrella, held a little aslant over someone's head
        m = M(41 + k); n = 8; t = .13 * (1 if k % 2 else -1); top = np.array([t * .9, 2.34, 0]); rim = [np.array([math.cos(i / n * 6.2832) * .56 + t * .5, 2.05 + math.cos(i / n * 6.2832) * -t * .4, math.sin(i / n * 6.2832) * .56]) for i in range(n + 1)]
        for a, b in zip(rim, rim[1:]):
            q = (a + b) / 2 - top; nn = np.array([q[0], .6, q[2]]); nn /= np.linalg.norm(nn); m.add([a, b, top], [nn] * 3, rgb(col), [0, 2, 1], .04, .5); m.add([a, b, top], [-nn] * 3, rgb(col) * .55, [0, 1, 2], .02)
        m.rod((0, 1.12, 0), tuple(top + [0, .07, 0]), .011, .009, 4, '#3a3f45'); return m
    return f
for k, col in enumerate(('#e9eef2', '#22345a', '#a8323a', '#2f3338', '#cfdbe4')): thing(f'tk_kasa{k}', 130, 0)(kasa(col, k))
def lanterns(k):      # over the street from lamp to lamp: paper lanterns, white and red by turns, on two wires
    def f(far):
        m = M(50 + k); W = 11.2; n = 15; w = lambda t: 7.7 - 4 * t * (1 - t) * .9
        for s in range(10 if not far else 4): N_ = 10 if not far else 4; a, b = s / N_, (s + 1) / N_; m.rod((-W + 2 * W * a, w(a), 0), (-W + 2 * W * b, w(b), 0), .014, .014, 3, '#2a2c2e')
        for i in range(n):
            t = (i + .5) / n; r = .30; x, y = -W + 2 * W * t, w(t) - .42; red = (i + k) % 3 == 0; m.lathe(x, y, 0, [(.13, -.36), (.27, -.24), (r, 0), (.27, .24), (.13, .36)], 9 if not far else 5, '#ff6a4c' if red else '#ffe9cf', .92)
            if not far: m.lathe(x, y, 0, [(.13, .36), (.12, .42)], 7, '#2a2422'); m.lathe(x, y, 0, [(.12, -.42), (.13, -.36)], 7, '#2a2422')
        for q in (-1, 1): m.rod((q * W, 0, 0), (q * W, 7.8, 0), .06, .05, 6, '#2f3436')
        return m
    return f
for k in range(3): thing(f'tk_lanterns{k}', 420, 0, [15, '#ffc29a', .55, 6.4])(lanterns(k))


def plain(L):      # the signals' street sign without its one printed name, which hung at every corner of the city
    import base64; B = lambda k, t: np.frombuffer(base64.b64decode(L[k]), t).copy(); u = B('u', np.uint16).reshape(-1, 2); c = B('c', np.uint8).reshape(-1, 4); m = u.any(1); u[m] = 0; c[m, :3] = (24, 74, 150); return {**L, 'u': base64.b64encode(u.tobytes()).decode(), 'c': base64.b64encode(c.tobytes()).decode()}


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}; A['signal'] = [plain(L) for L in T['assets']['signal']]
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Tokyo, second kit: tools/tokyo/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/tokyo'), exist_ok=True); out = P('models/tokyo/street.json'); open(out, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(out)
    b = open(out, 'rb').read(); print(len(A), 'things,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
