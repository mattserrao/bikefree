#!/usr/bin/env python3
"""[eriecanal treatment, 25 Dec 2026] What stands along the Erie Canal, as one street kit (js/world/toolbox/roadside/road-kit.js; helpers: tools/skaneateles/kit.py, tools/linncove/kit.py): the stone aqueduct, the canal village (warehouse, mill,
octagon house, cobblestone house, brick shops), the lock with its keeper's house, the low bridge, the festival's boats and stalls, the canal store, a covered bridge, pumpkins, a feed mill; Skaneateles' farms, fences and houses with them.
  python3 tools/eriecanal/kit.py [-v]      → models/eriecanal/street.json (one draw), models/eriecanal/boats.json (what moves)      a model's front is −z; y up; metres"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools')]
from skaneateles import kit as K
from skaneateles.kit import L, M, two, rgb, tint, face, write, window, column, slope, person, hue, R01, clap, corners, gable, hip, leafs, chimney, rowwin, sidewin, flag, WHITE, CREAM, SHADE, STONE, STONED, SLATE, SLATED, BRICK, BRICKD, RED, REDD, LEAF, WOOD
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT, GLOW, BOATS = {}, {}, {}, {}, {}
PUMP, PUMPD, STRAW, GREEN, GREEND, CANAL, IRON, TIMBER, TIMBERD, GRAVEL = '#e07a1c', '#b85a12', '#d8b45c', '#2f5a42', '#24443a', '#33463f', '#3a4a44', '#8a7050', '#6e573d', '#a59a84'
LIME = ('#b9b09c', '#ada38e', '#c4bba6', '#a39a86', '#b3a88f')      # the canal's own limestone
FEST = ['#c8322a', '#e8a82a', '#2f6fa0', '#3f8a5a', '#f3f1ea', '#d8642a']


def thing(name, reach=110, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
def boat(name):
    def f(fn): BOATS[name] = fn; return fn
    return f
def also(*names, **reach):      # Skaneateles' own models, as they are
    for n in names: EXTRA[n] = K.EXTRA[n]; REACH[n] = reach.get(n, K.REACH[n]); FOOT[n] = K.FOOT[n]


# ------------------------------------------------------------------------------------------------ stone
def ashlar(m, x0, x1, y0, y1, z, sd, far, seed=0, course=.62, block=1.5, cols=LIME):      # a wall of squared blocks looking along ±z, the joints a shade darker
    if far or x1 - x0 < .05: return m.quad(*([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)] if sd < 0 else [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]), cols[seed % 5])
    n = max(1, round((y1 - y0) / course)); h = (y1 - y0) / n; m.quad(*([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)] if sd < 0 else [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]), '#8f8674')
    for j in range(n):
        k = max(1, round((x1 - x0) / block)); w = (x1 - x0) / k; o = (j % 2) * w * .5; e = z + sd * .035
        for i in range(-(j % 2), k):
            a, b = max(x0, x0 + o + i * w) + .025, min(x1, x0 + o + (i + 1) * w) - .025
            if b - a > .08: y, t = y0 + j * h + .02, y0 + (j + 1) * h - .02; c = hue(cols[(seed + i * 3 + j * 7) % 5], '#d2c8b0' if (i * 5 + j * 3 + seed) % 7 == 0 else cols[(i + j + seed) % 5], .5); m.quad(*([(b, y, e), (a, y, e), (a, t, e), (b, t, e)] if sd < 0 else [(a, y, e), (b, y, e), (b, t, e), (a, t, e)]), c)


@thing('aqueduct', 2600, 0)
def aqueduct(far):
    """y 0: the towpath; x along the ride, +z its right. Seven arches of limestone carry the path (z +4.9 to −7.4) and beyond it the timber trunk with the canal's water (z −7.6 to −20.4)."""
    m = M(90); n, span, pier = 7, 12.4, 2.8; X = (n * span + (n + 1) * pier) / 2; Z1, Z0 = 4.9, -20.6; spring, rise, foot, top = -8.2, 6.0, -17.5, -1.35; k = 18 if not far else 9; arc = lambda a: [(a + span * j / k, spring + rise * math.sqrt(max(0, 1 - (2 * j / k - 1) ** 2))) for j in range(k + 1)]
    for sd, z in ((1, Z1), (-1, Z0)):
        for i in range(n + 1): a = -X + i * (span + pier); ashlar(m, a, a + pier, foot, spring, z, sd, far, i); ashlar(m, a, a + pier, spring, top, z, sd, far, i + 2)
        for i in range(n):
            a = -X + pier + i * (span + pier); A = arc(a); c0 = a + span / 2
            for j, ((x0, y0), (x1, y1)) in enumerate(zip(A, A[1:])):      # the spandrel, in slices, each in courses
                lo = max(y0, y1); m.quad(*([(x0, y0, z), (x1, y1, z), (x1, top, z), (x0, top, z)] if sd > 0 else [(x1, y1, z), (x0, y0, z), (x0, top, z), (x1, top, z)]), '#8f8674' if not far else LIME[(i + j) % 5])
                if not far:
                    y = top; q = 0
                    while y - .62 > lo + .75: m.quad(*[(u, v, z + sd * .035) for u, v in ([(x0 + .02, y - .6), (x1 - .02, y - .6), (x1 - .02, y - .02), (x0 + .02, y - .02)] if sd > 0 else [(x1 - .02, y - .6), (x0 + .02, y - .6), (x0 + .02, y - .02), (x1 - .02, y - .02)])], hue(LIME[(j + q * 3 + i) % 5], '#d2c8b0', .3 * ((j + q) % 3 == 0))); y -= .62; q += 1
                # the ring of voussoirs, a little proud
                f = lambda x, y, r: (c0 + (x - c0) * r, spring + (y - spring) * r + (0 if r == 1 else .0)); p, q_, r_, s_ = f(x0, y0, 1), f(x1, y1, 1), f(x1, y1, 1 + .8 / (span / 2)), f(x0, y0, 1 + .8 / (span / 2)); e = z + sd * .12
                m.quad(*[(u, v, e) for u, v in ((p, q_, r_, s_) if sd > 0 else (q_, p, s_, r_))], hue('#cbc1aa', '#b5ab96', (j % 2) * .8)); m.quad((p[0], p[1], z), (q_[0], q_[1], z), (q_[0], q_[1], e), (p[0], p[1], e), '#a89e88', both=True)
            m.box(c0, spring + rise - .05, z + sd * .10, .9, 1.25, .34, '#d6ccb6')
        m.box(0, top, z - sd * .05, 2 * X, .5, .6, '#d0c6b0'); m.box(0, top - .28, z - sd * .1, 2 * X, .3, .45, '#bcb29c')
    for i in range(n):      # under the arches
        a = -X + pier + i * (span + pier); A = [(a, foot)] + arc(a) + [(a + span, foot)]
        for j, ((x0, y0), (x1, y1)) in enumerate(zip(A, A[1:])): m.quad((x1, y1, Z1), (x0, y0, Z1), (x0, y0, Z0), (x1, y1, Z0), hue('#a0967f', '#8b826e', .5 + .5 * math.sin(j * 2.3)), both=True)
    for i in range(1, n):      # cutwaters, rounded, with stone caps
        x = -X + i * (span + pier) + pier / 2
        for z in (Z1, Z0): m.lathe(x, foot, z, [(pier / 2 + .18, 0), (pier / 2 + .18, 2), (pier / 2, 2.4), (pier / 2, spring - foot - 1.2), (pier / 2 + .2, spring - foot - 1.1), (pier / 2 + .2, spring - foot - .75), (.05, spring - foot + .5)], 14 if not far else 7, '#b5ab95')
    for sx in (-1, 1):      # the ends run on into the banks, with wing walls that step down
        ashlar(m, *sorted((sx * X, sx * (X + 16))), foot, top, Z1, 1, far, 3); ashlar(m, *sorted((sx * X, sx * (X + 16))), foot, top, Z0, -1, far, 4); m.box(sx * (X + 8), top - 1.2, -7.9, 16, 1.15, Z1 - Z0 - .3, '#a89e88')
        for j in range(5): m.box(sx * (X + 16.6 + j * 1.3), foot, Z1 - .5 + j * .5, 1.4, top - foot - .2 - j * 1.9, 1.2, LIME[j % 5]); m.box(sx * (X + 16.6 + j * 1.3), foot, Z0 + .5 - j * .5, 1.4, top - foot - .2 - j * 1.9, 1.2, LIME[(j + 2) % 5])
    # the towpath and its rail of squared timber
    m.box(0, top + .2, (Z1 - 7.4) / 2 + .1, 2 * X + 32, -top - .30, Z1 + 7.2, '#8f8068'); m.box(0, -.10, (Z1 - 7.4) / 2, 2 * X + 32, .06, Z1 + 7.0, GRAVEL)
    L_ = X + 16; q = 2.6 if not far else 7.8
    for i in range(int(2 * L_ / q) + 1): x = -L_ + i * q; m.box(x, -.3, 4.45, .20, 1.55, .20, TIMBERD)
    for y in (.42, .82): m.box(0, y, 4.42, 2 * L_, .13, .08, TIMBER)
    m.box(0, 1.16, 4.45, 2 * L_, .13, .26, '#9a8262')
    # the trunk: planks between upright ribs, its water, a walkway on the far wall
    for z, sd in ((-7.7, 1), (-20.2, -1)):
        m.box(0, -3.0, z, 2 * X + 8, 3.32, .30, TIMBER); m.box(0, .32, z, 2 * X + 8, .12, .62, '#a08a68')
        if not far:
            for y in np.arange(-2.7, .3, .42): m.box(0, y, z + sd * .16, 2 * X + 8, .045, .03, TIMBERD)
        for i in range(int((2 * X) / (3.8 if not far else 7.6)) + 1): m.box(-X + i * (3.8 if not far else 7.6), -3.1, z + sd * .3, .32, 3.45, .34, TIMBERD)
    [m.box(sx * (X + 4.4), -3.4, z, 1.1, 4.2, 1.0, '#c4bba6') for sx in (-1, 1) for z in (-7.7, -20.2)]; m.box(0, -3.2, -13.95, 2 * X + 8, .4, 12.6, TIMBERD)      # (its water is the canal's own, one sheet from bank to bank: water.py)
    return m


# ------------------------------------------------------------------------------------------------ boats
def scow(m, Lz, B, H, col, far, bow=.20):      # a canal boat's hull, blunt and flat: from z −Lz/2 (its bow) to +Lz/2, water at y 0
    n = (13, 9, 6)[far]; S = []
    for i in range(n): t = i / (n - 1); e = min(1, t / bow, (1 - t) / .10); w = B / 2 * (.35 + .65 * math.sqrt(max(0, 1 - (1 - e) ** 2))); S.append((w, H + .35 * (1 - min(1, t / bow)) ** 2 + .15 * max(0, 1 - (1 - t) / .1), -Lz / 2 + Lz * t))
    for (w0, h0, z0), (w1, h1, z1) in zip(S, S[1:]):
        for sx in (-1, 1):
            q = lambda w, h, z, k=1: (sx * w * k, h, z)
            for a, b, c in ((-.5, .30, tint(col, .62)), (.30, None, col)): m.quad(q(w0, a, z0, .94 if a < 0 else 1), q(w1, a, z1, .94 if a < 0 else 1), q(w1, b if b else h1, z1), q(w0, b if b else h0, z0), c, gloss=.35, both=True)
            m.quad(q(w0, h0 - .16, z0, 1.02), q(w1, h1 - .16, z1, 1.02), q(w1, h1 + .05, z1, 1.03), q(w0, h0 + .05, z0, 1.03), '#f0e6cc', both=True)
        m.quad((-w0, h0 - .08, z0), (w0, h0 - .08, z0), (w1, h1 - .08, z1), (-w1, h1 - .08, z1), '#b99a6a', both=True)
    for (w, h, z), sd in ((S[0], -1), (S[-1], 1)): m.quad((-w, -.5, z), (w, -.5, z), (w, h, z), (-w, h, z), col, both=True)
    return S
def pumpkin(m, x, y, z, r, far, col=PUMP, face_=0):
    s = (14, 9, 6)[far]; m.lathe(x, y, z, [(.05, .06 * r), (r * .72, .05 * r), (r * .98, r * .45), (r, r * .8), (r * .84, r * 1.25), (r * .4, r * 1.45), (.04, r * 1.36)], s, hue(col, PUMPD, R01(int(x * 7 + z * 3) & 255) * .4)); m.rod((x, y + r * 1.34, z), (x + .1 * r, y + r * 1.72, z), .12 * r, .08 * r, 5, '#6a7a34')
    if face_ and not far:
        f = lambda a, b: (x + a * r, y + r * b, z - r * 1.02); m.add([f(-.5, .95), f(-.15, .95), f(-.33, 1.2)], [(0, 0, -1)] * 3, rgb('#2a160a'), [0, 1, 2, 0, 2, 1]); m.add([f(.15, .95), f(.5, .95), f(.33, 1.2)], [(0, 0, -1)] * 3, rgb('#2a160a'), [0, 1, 2, 0, 2, 1]); m.quad(f(-.55, .7), f(.55, .7), f(.35, .42), f(-.35, .42), '#2a160a', both=True)
def bunting(m, a, b, sag, n, far, seed=0, h=.34):
    a, b = np.array(a, float), np.array(b, float); n = n if not far else max(3, n // 2); at = lambda t: a + (b - a) * t - [0, 4 * sag * t * (1 - t), 0]; u = (b - a) / np.linalg.norm(b - a)
    for i in range(n): p, q = at(i / n), at((i + 1) / n); m.rod(p, q, .012, .012, 3, '#e8e0cc'); c = (p + q) / 2; w = np.linalg.norm(q - p) * .36; nrm = np.cross(u, [0, 1, 0]); m.add([c - u * w, c + u * w, c - [0, h * (1.5 if far else 1), 0]], [nrm] * 3, rgb(FEST[(i + seed) % 6]), [0, 1, 2, 0, 2, 1])


def packet(far):      # the packet boat: 24 m, a long white cabin with green shutters, a flat roof full of passengers, the steersman aft; its bow at −z
    m = M(91); scow(m, 24, 4.5, 1.15, '#8f2a22', far); m.box(0, 1.0, .8, 3.7, 1.75, 16.6, '#f3efe2'); m.box(0, 2.75, .8, 4.1, .14, 17.2, '#7a5f3e'); m.box(0, 2.68, .8, 4.2, .09, 17.3, GREEN)
    for sx in (-1, 1):
        for k in range(9): z = -6.6 + k * 1.86; m.box(sx * 1.86, 1.42, z, .05, .92, .78, '#33454f', gloss=.7); [m.box(sx * 1.87, 1.38, z + s * .60, .05, 1.0, .36, GREEN) for s in (-1, 1)]; far or m.box(sx * 1.89, 1.86, z, .03, .05, .78, WHITE)
        for k in range(7): m.rod((sx * 1.95, 2.85, -7.4 + k * 2.75), (sx * 1.95, 3.55, -7.4 + k * 2.75), .03, .025, 4, WHITE)
        m.box(sx * 1.95, 3.5, .8, .06, .06, 16.6, WHITE)
        if far < 2: bunting(m, (sx * 2.02, 3.5, -7.4), (sx * 2.02, 3.5, .8), .25, 14, min(far, 1), 1, .3); bunting(m, (sx * 2.02, 3.5, .8), (sx * 2.02, 3.5, 9), .25, 14, min(far, 1), 3, .3)
    m.box(0, 1.1, 9.1, 3.6, .1, 3.4, '#a88a5c'); m.rod((0, 1.6, 9.8), (.5, 1.95, 12.8), .05, .04, 5, TIMBERD); m.rod((0, 1.1, 11.6), (0, 3.9, 11.9), .05, .04, 5, '#c9a878'); flag(m, 0, 2.7, 11.95, 1.7, min(1, far)); m.rod((0, 1.4, -11.2), (0, 2.2, -11.2), .09, .09, 6, TIMBERD)
    person(m, .5, 9.9, .1, far, '#24405e', '#3a4454', STRAW, y=1.2, arms=((-.2, 1.0, -.3), (.2, 1.0, .35))); C = ('#c8443a', '#e8c04a', '#3f78b0', '#f0e8d8', '#6f9a5a', '#a85a8a', '#e87a3a')
    for k in range(13): x, z = (-1.1, 1.1)[k % 2], -6.9 + k * 1.2; m.box(x, 2.9, z + .15, .7, .42, .5, '#9a7a50'); person(m, x, z, (1.5, -1.5)[k % 2] if k % 3 else 0, far, C[k % 7], '#4a5a70', ('#efe6cc', STRAW, '#24405e')[k % 3], sit=1, y=3.0, arms=((-.2, .7, -.35), (.3, 1.35, -.15) if k % 4 == 1 else (.2, .7, -.35)))
    if far < 2: [write(m, 'SAL OF CAMILLUS', 0, 0, 0, .01, WHITE)] if 0 else None
    for sx in (-1, 1): m.box(sx * 1.9, 2.42, 1, .03, .26, 9, GREEN)
    [pumpkin(m, x, 1.15, z, .34, far) for x, z in ((-1, -9.3), (.1, -9.7), (1, -9.2))]; return m
boat('ec_packet')(packet)


def lineboat(col, cargo, sign):
    def f(far):      # a freight boat dressed for the festival: low cabins at bow and stern, an open hold between
        m = M(92); far = min(far, 2); scow(m, 21, 4.6, 1.35, col, far); q = min(far, 1)
        for z, w in ((7.4, 3.6), (-7.6, 2.6)): m.box(0, 1.2, z, 3.5, 1.35, w, '#f0ead8'); m.box(0, 2.5, z, 3.9, .12, w + .5, GREEN); [m.box(sx * 1.77, 1.6, z + d, .05, .6, .7, '#33454f', gloss=.7) for sx in (-1, 1) for d in ((-.9, .9) if w > 3 else (0,))]
        m.box(0, 1.15, -.1, 3.7, .5, 11.4, '#8a6a44')
        if cargo == 'pumpkins': [pumpkin(m, -1.35 + (k % 5) * .68 + (k // 5 % 2) * .2, 1.55 + (.42 if 2 < k // 5 < 14 and 0 < k % 5 < 4 else 0), -5.2 + (k // 5) * .62, .38 + .1 * R01(k), min(2, far + 1), (PUMP, '#e8922a', '#d86a18', '#e8dcc0')[k % 4 if k % 11 else 3]) for k in range(85 if far < 1 else 40 if far < 2 else 16)]
        elif cargo == 'hay': [m.box(-1.15 + i * 1.15, 1.6 + j * .5, -4.9 + k * 1.1, 1.1, .48, 1.04, hue(STRAW, '#b89a48', R01(i * 7 + j * 3 + k))) for j in range(3 if q == 0 else 2) for k in range(j, 10 - j) for i in range(3)]; [person(m, x, z, y, far, c, '#3f5878', STRAW, sit=1, y=2.95, arms=((-.24, .6, -.3), (.3, 1.4, -.2))) for x, z, y, c in ((-.7, -2, 1.5, '#c8322a'), (.6, 0, -1.5, '#f0e8d8'), (-.6, 1.6, 1.4, '#3f78b0'))]
        elif cargo == 'band':
            m.box(0, 1.65, -.1, 4.0, .16, 11.0, '#b0906a'); [m.rod((sx * 1.85, 1.8, z), (sx * 1.85, 4.3, z), .05, .05, 5, WHITE) for sx in (-1, 1) for z in (-5, -1.7, 1.7, 5)]
            for k in range(11): a, b = -5.5 + k, -4.5 + k; m.quad((-2.3, 4.2, a), (-2.3, 4.2, b), (0, 5.0, b), (0, 5.0, a), FEST[0] if k % 2 else '#f3f1ea', both=True); m.quad((2.3, 4.2, a), (2.3, 4.2, b), (0, 5.0, b), (0, 5.0, a), FEST[0] if k % 2 else '#f3f1ea', both=True); [m.quad((sx * 2.3, 3.92, a), (sx * 2.3, 3.92, b), (sx * 2.3, 4.2, b), (sx * 2.3, 4.2, a), '#f3f1ea' if k % 2 else FEST[0], both=True) for sx in (-1, 1)]
            for k, (z, c) in enumerate(((-4, '#f3efe2'), (-2.2, '#24405e'), (-.4, '#f3efe2'), (1.4, '#24405e'), (3.2, '#f3efe2'))): person(m, (.5, -.5)[k % 2], z, -1.57, far, c, '#24303c', STRAW, y=1.81, arms=((-.1, 1.15, -.45), (.25, 1.0, -.4))); m.lathe((.5, -.5)[k % 2] + .5, 2.85, z, [(.05, 0), (.07, .3), (.22, .55)], 8, '#d8a83a', gloss=.6, axis=(1, .35, 0)) if k != 2 else m.lathe((.5, -.5)[k % 2] + .75, 2.0, z, [(.4, 0), (.42, .05), (.42, .6), (.4, .65), (.01, .66)], 12, '#c8322a')
        for sx in (-1, 1): bunting(m, (sx * 1.7, 2.6, -8.8), (sx * 1.95, 4.0 if cargo != 'band' else 4.25, -5.4), .1, 6, q, 1); bunting(m, (sx * 1.9, 3.2 if cargo != 'band' else 4.2, 5.4), (sx * 1.7, 2.6, 9), .1, 6, q, 2)
        if q == 0:
            for sx in (-1, 1): m.box(sx * 2.32, .62, -.1, .03, .5, 7.2, '#f0e6cc')
        return m
    return f
for n, a in (('boatpumpkin', ('#2f5a42', 'pumpkins', '')), ('boathay', ('#24405e', 'hay', '')), ('boatband', ('#a83228', 'band', ''))): thing(n, 420, 0)(lineboat(*a))
thing('boatpacket', 460, 0)(packet)


@thing('pumpkinracer', 220, 0)
def pumpkinracer(far, c='#c8322a'):      # the regatta: a hollowed giant pumpkin, waterline at y 0, somebody paddling in it
    m = M(93); s = 16 if not far else 9; R_, V = 1.05, []; m.lathe(0, -.45, 0, [(.3, 0), (.9, .12), (1.08, .5), (1.1, .8), (.95, 1.12), (.72, 1.2), (.66, 1.1), (.6, .7)], s, PUMP); [m.rod((math.cos(a) * 1.03, -.3, math.sin(a) * 1.03), (math.cos(a) * .82, .72, math.sin(a) * .82), .05, .04, 4, PUMPD) for a in np.linspace(0, 6.28, 9 if not far else 5)[:-1]]
    person(m, 0, .1, 0, far, c, '#4a5a70', '#f0e6cc', sit=1, y=-.05, arms=((-.55, .95, -.3), (.35, 1.2, -.3))); m.rod((-1.35, .35, -.3), (.75, 1.35, -.3), .025, .025, 5, '#d9b98a'); m.box(-1.45, .22, -.3, .36, .34, .04, '#c8322a'); return m
@thing('pumpkinracerb', 220, 0)
def pumpkinracerb(far): return pumpkinracer(far, '#2f6fa0')
@thing('rowers', 220, 0)
def rowers(far): m = L.canoe(False)(far); person(m, 0, -1.2, 0, far, '#e8a82a', '#4a5a70', STRAW, sit=1, y=-.18, arms=((-.45, .8, -.2), (.2, .9, -.35))); person(m, 0, 1.2, 0, far, '#3f8a5a', '#4a5a70', '#24405e', sit=1, y=-.18, arms=((-.2, .8, -.35), (.45, .8, -.2))); return m


# ------------------------------------------------------------------------------------------------ the canal's works
@thing('lock', 560, 0)
def lock(far):
    """A stone lock; y 0 the towpath, x along the ride, +z the canal's far side; the near coping at z 0. Chamber 34 × 5.6 m between the gates, a boat low in it."""
    m = M(94); X, W = 21., 5.6; T, F, H_ = .16, -3.4, -2.35
    for z, sd in ((-1.35, 1), (W + 1.35, -1)): m.box(0, F, z, 2 * X, T - F - .32, 2.7, '#8f8674'); m.box(0, T - .32, z, 2 * X + .3, .34, 2.95, '#cdc3ae'); ashlar(m, -X, X, F, T - .32, z + sd * 1.36, sd, far, 5); ashlar(m, -X, X, F, T - .32, z - sd * 1.36, -sd, far, 6); [m.box(x, T + .02, z, .03, .012, 2.95, '#8f8674') for x in (np.arange(-X, X, 1.5) if not far else ())]
    for sx in (-1, 1): m.box(sx * (X - .3), F, W / 2, .7, 2.55, W, '#7f7768')
    m.box(0, H_ - .1, W / 2, 2 * X - 9, .08, W - .02, '#24382f', gloss=.9); [m.box(sx * (X - 1.9), -.86, W / 2, 4.2, .06, W - .02, '#24382f', gloss=.9) for sx in (-1, 1)]
    for sx, x in ((-1, -X + 3.9), (1, X - 4.2)):      # two leaves that meet in a blunt V, their white-ended balance beams over the coping
        for sd, z0 in ((-1, 0), (1, W)):
            a, b = np.array([x, 0, z0]), np.array([x - 1.0, 0, W / 2]); d = b - a; ln = np.linalg.norm(d); yaw = math.atan2(-d[2], d[0]); c = (a + b) / 2; m.box(c[0], F + .3, c[2], ln, 3.55, .28, TIMBERD, yaw=yaw)
            if not far: [m.box(c[0], y, c[2], ln + .04, .16, .36, TIMBER, yaw=yaw) for y in (-2.8, -1.9, -1.0, -.1)]
            e = a - d / ln * 5.2; q = (a * .6 + b * .4 + e) / 2 + (e - b) * .1; m.box((e[0] + b[0]) / 2, .75, (e[2] + b[2]) / 2, 8.0, .36, .36, '#f0ece0', yaw=yaw); m.box(e[0], .72, e[2], .9, .42, .42, '#24303c', yaw=yaw); m.box(a[0], T, a[2], .42, .8, .42, TIMBERD, yaw=yaw); m.rod((c[0], .3, c[2]), (c[0], 1.7, c[2]), .04, .04, 5, IRON); m.box(c[0], 1.65, c[2], .7, .06, .06, IRON, yaw=yaw)
    for x in (-15, -5, 5, 15): [m.lathe(x, T, z, [(.16, 0), (.13, .1), (.12, .45), (.18, .5), (.17, .6), (.01, .64)], 9 if not far else 6, '#3a3f3c') for z in (-1.9, W + 1.9)]
    q = M(1); fn = lineboat('#2f5a42', 'pumpkins', '')(min(1, far)); R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]); V = np.array(fn.V) @ R.T + [0, H_, W / 2]; m.add(V, np.array(fn.N) @ R.T, np.array(fn.C), fn.I); return m
@thing('lockhouse', 620, 0)
def lockhouse(far):      # the lock keeper's house: small, white, green shutters, a porch with pumpkins, his board
    m = M(95); W, D, H = 9.4, 7.0, 4.3; m.box(0, -1.6, 0, W + .3, 1.95, D + .3, STONE); clap(m, 0, .35, 0, W, H, D, '#f3f1ea', far, .3); corners(m, 0, .35, 0, W, H, D); gable(m, 0, .35 + H, 0, W, D, 2.9, '#f3f1ea', '#5b6266', far, .5, 9, front=False); chimney(m, -3.2, 5.6, .3, 3.0); z = -D / 2
    rowwin(m, (-3.2, 3.2), 1.1, z, 1.0, 1.7, far, -1, shut=GREEN); rowwin(m, (-3.2, 0, 3.2), 3.35, z, .9, .9, far, -1); rowwin(m, (-3, 0, 3), 1.1, D / 2, 1.0, 1.7, far, 1, shut=GREEN); [sidewin(m, sd * W / 2, y, (-1.8, 1.8), .95, 1.6 if y < 2 else 1.3, far, sd, shut=GREEN) for sd in (-1, 1) for y in (1.1, 3.6)]
    m.box(0, .35, z - .06, 1.15, 2.4, .1, WHITE); m.box(0, .35, z - .1, .95, 2.2, .1, GREEN); m.box(0, -.4, z - 1.2, 6.4, .72, 2.4, '#a89a80'); [column(m, x, .32, z - 2.2, 2.55, .11, 1 + min(1, far)) for x in (-3, -1, 1, 3)]; slope(m, (-3.5, 2.85, z - 2.6), (3.5, 2.85, z - 2.6), (3.5, 3.5, z), (-3.5, 3.5, z), '#5b6266', '#454b4f', far, 5); m.box(0, 2.72, z - 2.3, 6.8, .22, .16, WHITE)
    m.box(0, 2.28, z - 2.42, 3.0, .46, .06, GREEND); write(m, 'LOCK 50', 0, 2.36, z - 2.47, .32, '#f4e6b8', most=2.7); [pumpkin(m, x, .32, z - 1.9, r, far, face_=1) for x, r in ((-2.3, .3), (2.2, .36), (2.75, .24))]; [K.flowerbox(m, x, .9, z - .2, 1.2, far) for x in (-3.2, 3.2)]; return m


@thing('lowbridge', 900, 0)
def lowbridge(far):
    """The low bridge: a farm lane's iron bowstring over the canal and the towpath, square across the ride. y 0 the towpath, x along the ride, z 0 its middle, +z to its right: deck from the right bank (z +9) over the path and the water to z −25."""
    m = M(96); Y, Z1, Z0, W = 4.55, 8.6, -24.6, 4.6; Lz = Z1 - Z0; c = '#2f5a48'; cd = '#24483a'; m.box(0, Y, (Z1 + Z0) / 2, W, .22, Lz + 2.5, TIMBERD); n = 16 if not far else 8
    for sx in (-1, 1):
        x = sx * W / 2; m.box(x, Y - .32, (Z1 + Z0) / 2, .28, .5, Lz + .4, cd); A = [(Z0 + Lz * k / n, Y + .2 + 4.1 * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]
        for (z0, y0), (z1, y1) in zip(A, A[1:]): m.rod((x, y0, z0), (x, y1, z1), .17, .17, 6 if not far else 4, c)
        for k, (z, y) in enumerate(A[1:-1]): m.rod((x, Y, z), (x, y, z), .045, .045, 4, c)
        for k in range(1, n - 1): (z0, y0), (z1, y1) = A[k], A[k + 1]; far or (m.rod((x, Y, z0), (x, y1, z1), .025, .025, 3, c), m.rod((x, y0, z0), (x, Y, z1), .025, .025, 3, c))
        for y in (.55, 1.0): m.box(x - sx * .12, Y + y, (Z1 + Z0) / 2, .06, .07, Lz + 2.5, WHITE)
        bunting(m, (x + sx * .22, Y + 1.0, Z0 + 2), (x + sx * .22, Y + 1.0, (Z1 + Z0) / 2), .35, 18, far, sx + 1, .42); bunting(m, (x + sx * .22, Y + 1.0, (Z1 + Z0) / 2), (x + sx * .22, Y + 1.0, Z1 - 1), .35, 18, far, sx + 3, .42)
    for z in (-8, -4, 0): m.rod((-W / 2, Y + 4.0 - abs(z + 8) * .1, z), (W / 2, Y + 4.0 - abs(z + 8) * .1, z), .06, .06, 5, c)
    for z, sd in ((Z1, 1), (Z0, -1)):      # abutments of the canal's stone, a ramp of earth held by it
        m.box(0, -2.6, z + sd * 1.7, W + 2.2, Y + 2.5, 3.4, '#8f8674'); [ashlar(m, -W / 2 - 1.1, W / 2 + 1.1, -2.6, Y - .1, z + s, k, far, 7) for s, k in ((sd * 0 - sd * .01, -sd),)]
        for sx in (-1, 1): x = sx * (W / 2 + 1.12); [m.quad((x, y0, z), (x, y0, z + sd * 3.4), (x, y0 + .58, z + sd * 3.4), (x, y0 + .58, z), LIME[(j + sx) % 5], both=True) for j, y0 in enumerate(np.arange(-2.6, Y - .5, .62))]
        m.box(0, Y - .12, z + sd * 1.6, W + 2.6, .34, 3.7, '#cdc3ae')
        a, b, w = z + sd * 3.3, z + sd * 20.5, W / 2 + .9; m.quad((-w, Y - .1, a), (w, Y - .1, a), (w + 1.5, -.6, b), (-w - 1.5, -.6, b), '#7a7c3e', both=True); m.quad((-1.7, Y - .04, a), (1.7, Y - .04, a), (1.7, -.5, b), (-1.7, -.5, b), GRAVEL, both=True)      # the lane down, a grassy ramp
        for sx in (-1, 1): m.quad((sx * w, Y - .1, a), (sx * (w + 5.2), -2, a), (sx * (w + 1.5), -2, b), (sx * (w + 1.5), -.6, b), '#6f7239', both=True)
    for s, z_ in ((-1, 0),):      # its board, on the side the rider comes from
        x = -W / 2 - .34; m.box(x, Y - .38, .1, .08, .82, 4.6, '#f3efe2'); far or lettersx(m, 'LOW BRIDGE', x - .05, Y - .20, .1, .52, '#24303c', -1, 4.2); far or lettersx(m, 'LOW BRIDGE', x + .10 + W + .68, Y - .20, .1, .52, '#24303c', 1, 4.2); m.box(-x, Y - .38, .1, .08, .82, 4.6, '#f3efe2')
    C = ('#c8322a', '#f3efe2', '#2f6fa0', '#e8a82a', '#3f8a5a', '#a85a8a')
    for k, z in enumerate((5.6, 4.2, 2.2, .9, -.6, -2.6, -4.0, -6.4, -9, -11.5)): person(m, -1.55, z, 1.57, far, C[k % 6], '#3f4a5a', (STRAW, '#24405e', '#f0e6cc')[k % 3], y=Y + .22, arms=((-.35, 1.65, -.25), (.3, 1.7, -.2)) if k % 3 != 1 else ((-.2, 1.0, -.4), (.2, 1.0, -.4)))
    return m
def lettersx(m, t, x, y, z, h, col, sd, most):      # letters on a wall that looks along ±x
    q = M(1); write(q, t, 0, y, 0, h, col, most=most); c = np.array(q.C)
    if len(q.V): V = np.array(q.V); m.add(np.c_[np.full(len(V), x), V[:, 1], z + (-V[:, 0] if sd < 0 else V[:, 0])] * 1.0 if sd > 0 else np.c_[np.full(len(V), x), V[:, 1], z - V[:, 0]], [(sd, 0, 0)] * len(V), c, q.I + [k for t_ in range(0, len(q.I), 3) for k in (q.I[t_], q.I[t_ + 2], q.I[t_ + 1])])


@thing('quay', 200, 0)
def quay(far):      # 10 m of a stone landing along the water: its top at y 0, the water side −z... its back (+z) in the bank
    m = M(97); m.box(0, -2.2, 0, 10.02, 1.95, 1.3, '#8f8674'); ashlar(m, -5, 5, -2.2, -.26, .66, 1, far, 3); ashlar(m, -5, 5, -2.2, -.26, -.66, -1, far, 4); m.box(0, -.28, 0, 10.02, .30, 1.6, '#cdc3ae'); [m.lathe(x, 0, .2, [(.15, 0), (.12, .4), (.18, .46), (.01, .56)], 8 if not far else 5, '#3a3f3c') for x in (-2.5, 2.5)]; return m
@thing('landing', 180, 0)
def landing(far):      # a small plank stage over the reeds, a boy fishing with a willow pole, his dog
    m = M(98); m.box(0, -.12, 0, 5.2, .12, 2.2, TIMBER); [m.rod((x, -2.2, z), (x, .5 if z > 0 else .1, z), .09, .09, 6, TIMBERD) for x in (-2.4, 0, 2.4) for z in (-1, 1)]; T = person(m, .4, .5, 3.14, far, '#e8c04a', '#3f5a80', STRAW, sit=1, y=-.35, arms=((-.2, .75, -.4), (.15, .8, -.45))); m.rod((.3, .55, .95), (.9, 2.3, 4.6), .03, .012, 4, '#b8925e'); m.rod((.9, 2.3, 4.6), (.9, -.8, 4.9), .006, .006, 3, '#f0ece0'); m.ball(.9, -.78, 4.9, .09, '#d8322a', 6)
    m.box(-1.3, .02, .1, .5, .34, .36, '#8a6a44'); far or (L.lump(m, (-1.0, .3, .8), (.13, .26, .16), 31, 10, '#c99a62', None, .04), L.lump(m, (-1.0, .68, .9), (.10, .10, .13), 32, 10, '#c99a62', None, .03), m.ball(-1.0, .66, 1.05, .04, '#2a1c12', 5)); return m
@thing('cattails', 130, 0)
def cattails(far):      # a clump of cattails and reeds
    m = M(99); R = m.R
    for k in range(26 if not far else 9):
        x, z, h = (R.random() - .5) * 2.6, (R.random() - .5) * 1.1, 1.3 + .8 * R.random(); a = R.random() * 6.28; w = .035 * (1 if not far else 2.6); dx, dz = math.cos(a), math.sin(a); c = hue('#8f8a48', '#c2a860', R.random()); m.add([(x - dz * w, -.5, z + dx * w), (x + dz * w, -.5, z - dx * w), (x + dx * .22, h, z + dz * .22)], [(dx * .5, .5, dz * .5)] * 3, rgb(c), [0, 1, 2, 0, 2, 1])
        if k % 3 == 0: m.rod((x, 0, z), (x + .05, h + .05, z), .012, .01, 3, '#9a8a4a'); m.rod((x + .05, h, z), (x + .06, h + .24, z), .045 * (1 if not far else 1.6), .045 * (1 if not far else 1.6), 5, '#5a3620')
    return m


# ------------------------------------------------------------------------------------------------ Camillus
def brickface(m, w, H, d, col, far, step=.5):
    dk = tint(col, .84)
    for k in range(1, int(H / step) if not far else 0): y = k * step; [m.box(0, y, sd * (d / 2), w + .012, .045, .012, dk) for sd in (-1, 1)]; [m.box(sd * w / 2, y, 0, .012, .045, d + .012, dk) for sd in (-1, 1)]
@thing('warehouse', 900, 0)
def warehouse(far):      # the canal warehouse at the basin: three floors of brick, tall doors one over another on every floor, a hoist, its name painted across the gable
    m = M(100); W, D, H, col = 15., 11.5, 9.6, '#9c4c38'; m.box(0, -2.5, 0, W + .3, 3.0, D + .3, STONE); m.box(0, .4, 0, W, H, D, col); brickface(m, W, H, D, col, far); gable(m, 0, .4 + H, 0, W, D, 4.6, col, '#5b6266', far, .5, 9)
    for sd in (-1, 1):
        z = sd * D / 2
        for f in range(3): m.box(0, .6 + f * 3.1, z + sd * .05, 2.3, 2.5, .12, GREEND); m.box(0, .6 + f * 3.1, z + sd * .10, .06, 2.5, .1, '#c9b48a'); rowwin(m, (-5.4, -3, 3, 5.4), 1.1 + f * 3.1, z, 1.05, 1.7, far, sd, shut=GREEND); [m.box(x, 2.92 + f * 3.1, z + sd * .06, 1.5, .22, .16, '#d6ccb6') for x in (-5.4, -3, 3, 5.4)]
        m.box(0, 11.4, z + sd * .05, 1.7, 1.8, .12, GREEND); m.box(0, 13.35, z + sd * .9, .3, .3, 2.2, TIMBERD); m.rod((0, 13.3, z + sd * 1.8), (0, 8.2, z + sd * 1.8), .025, .025, 4, '#c9b48a'); [m.lathe(x, 7.4, z + sd * 1.8, [(.26, 0), (.33, .4), (.26, .8)], 9, '#9a7448') for x in (-.32, .32)]
        m.box(0, 9.62, z + sd * .06, 11.6, 1.15, .06, '#efe6cf'); q = M(1); write(q, 'CANAL WAREHOUSE', 0, 9.84, -.1, .78, '#24303c', most=11); V = np.array(q.V); far or m.add(V * [-sd, 1, 0] + [0, 0, z + sd * .10], [(0, 0, sd)] * len(V), np.array(q.C), q.I + [k for t in range(0, len(q.I), 3) for k in (q.I[t], q.I[t + 2], q.I[t + 1])])
    [sidewin(m, sd * W / 2, 1.1 + f * 3.1, (-4, -1.4, 1.4, 4), 1.05, 1.7, far, sd, shut=GREEND) for sd in (-1, 1) for f in range(3)]; m.box(0, .02, -D / 2 - 1.5, W - 1, .4, 3.0, TIMBER)
    for x, y, c in ((-5.6, 0, 0), (-4.8, 0, 0), (-5.2, .82, 0), (4.6, 0, 0)): m.lathe(x, .42 + y, -D / 2 - 1.6, [(.27, 0), (.35, .42), (.27, .84), (.01, .85)], 10 if not far else 6, '#9a7448')
    [m.box(x, .42, -D / 2 - 1.5, .9, .8, .9, '#c9a878') for x in (3, 5.8)]; [m.box(3.2, 1.22, -D / 2 - 1.5, .8, .7, .8, '#b8925e')]; return m
@thing('gristmill', 900, 0)
def gristmill(far, name='CAMILLUS MILLS', col='#9c3a2c'):      # the grist mill: cobblestone below, red boards above, a tall roof with a sack hoist; its wheel turns by itself (millwheel, on its −x end)
    m = M(101); W, D, H = 14., 10.5, 7.4; m.box(0, -3.5, 0, W + .3, 6.6, D + .3, STONE); cobble(m, W + .3, D + .3, .1, 3.0, far); clap(m, 0, 3.1, 0, W, H, D, col, far, .34); corners(m, 0, 3.1, 0, W, H, D); gable(m, 0, 3.1 + H, 0, W, D, 4.6, col, '#6a6259', far, .6, 10); z = -D / 2
    for f in range(2): rowwin(m, (-4.7, -2.2, 2.2, 4.7), 4.0 + f * 3.3, z, 1.1, 1.8, far, -1); rowwin(m, (-4, 0, 4), 4.0 + f * 3.3, D / 2, 1.1, 1.8, far, 1); [sidewin(m, sd * W / 2, 4.0 + f * 3.3, (-3, 0, 3), 1.1, 1.8, far, sd) for sd in (-1, 1)]; m.box(0, 3.5 + f * 3.4, z - .06, 1.9, 2.5, .1, WHITE); m.box(0, 3.55 + f * 3.4, z - .1, 1.65, 2.3, .1, REDD)
    m.box(0, .1, z - .25, 2.2, 2.7, .1, WHITE); m.box(0, .1, z - .3, 1.95, 2.5, .1, REDD); m.box(0, 12.3, z - 1.1, 1.6, 1.5, 2.2, col); hip(m, 0, 13.8, z - 1.1, 1.6, 2.2, 1.0, '#6a6259', 1, .3, .02, .02, 3); m.box(0, 10.45, z - .08, 9.0, 1.1, .08, '#f3efe2'); far or write(m, name, 0, 10.66, z - .14, .74, '#24303c', most=8.5); m.box(-W / 2 - 1.6, 5.2, -1, .5, .3, 9, TIMBERD); return m
@thing('amboymill', 900, 0)
def amboymill(far): return gristmill(far, 'AMBOY MILLS', '#d9cba6')
@thing('millwheel', 900, 0)
def millwheel(far):      # and its wheel, made round 0, 0, 0 in the x-y plane
    m = M(102); R_, n = 3.2, 18 if not far else 10
    for z in (-.75, .75):
        m.ring(0, 0, z, R_, .11, n * 2 if not far else n, TIMBERD, sides=4); m.ring(0, 0, z, R_ - .5, .07, n * 2 if not far else n, TIMBERD, sides=4); [m.rod((0, 0, z), (math.cos(a) * R_, math.sin(a) * R_, z), .09, .07, 4, TIMBER) for a in np.linspace(0, 6.283, 9)[:-1]]
    for k in range(n): a = 6.283 * k / n; p = lambda r, da, z: (math.cos(a + da) * r, math.sin(a + da) * r, z); m.quad(p(R_ - .55, .12, -.8), p(R_ - .55, .12, .8), p(R_ + .1, 0, .8), p(R_ + .1, 0, -.8), '#7a6244', both=True)
    m.rod((0, 0, -1.6), (0, 0, 1.6), .2, .2, 8, '#4a3a2a'); return m
def cobble(m, W, D, y0, y1, far, r=.105):      # rows of small round cobbles laid in lime, the pride of the canal country
    if far: return
    for j in range(int((y1 - y0) / .26)):
        y = y0 + .14 + j * .26
        for ax, L_, o in ((0, W, D / 2), (0, W, -D / 2), (1, D, W / 2), (1, D, -W / 2)):
            n = int(L_ / .30)
            for i in range(n):
                u = -L_ / 2 + (i + .5) * L_ / n; s = math.copysign(.05, o); c = hue('#a9a08c', ('#8f7a68', '#7d8078', '#b5a07e')[(i * 7 + j * 3) % 3], .3 + .5 * R01(i * 13 + j)); e, f = o + s, .115
                P_ = [(u - f, y - .09), (u + f, y - .09), (u + f, y + .09), (u - f, y + .09)]; Q = [(a, b, o + s * .1) if not ax else (o + s * .1, b, a) for a, b in P_]; t = (u, y, e + s) if not ax else (e + s, y, u); N = (0, 0, math.copysign(1, o)) if not ax else (math.copysign(1, o), 0, 0)
                m.add([*Q, t], [np.array(N) * .6 + np.array([(-1, 1)[k in (1, 2)] * .5 if not ax else 0, (-1, 1)[k > 1] * .5, (-1, 1)[k in (1, 2)] * .5 if ax else 0]) for k in range(4)] + [N], rgb(c), [q for k in range(4) for q in (k, (k + 1) % 4, 4, k, 4, (k + 1) % 4)][:24])
@thing('cobblehouse', 620, 0)
def cobblehouse(far):      # a cobblestone house of 1840: rows of round stones, squared quoins, white Greek trim
    m = M(103); W, D, H = 11.6, 9.0, 6.4; m.box(0, -1.8, 0, W, 2.0 + H, D, '#c2b8a2'); cobble(m, W, D, .3, H - .1, far); [m.box(sx * W / 2, y, sz * D / 2, .75, .48, .75, '#cdc3ae') for sx in (-1, 1) for sz in (-1, 1) for y in (np.arange(.2, H - .3, .52) if not far else ())]; m.box(0, H, 0, W + .5, .75, D + .5, WHITE); gable(m, 0, H + .75, 0, W, D, 2.7, WHITE, '#5b6266', far, .6, 9, front=False); z = -D / 2 - .08
    rowwin(m, (-4, -2, 2, 4), 1.0, z, 1.05, 1.9, far, -1, shut=GREEN); rowwin(m, (-4, -2, 0, 2, 4), 3.9, z, 1.0, 1.6, far, -1, shut=GREEN); rowwin(m, (-3.6, 0, 3.6), 1.0, -z, 1.05, 1.9, far, 1); rowwin(m, (-3.6, 0, 3.6), 3.9, -z, 1.0, 1.6, far, 1); [sidewin(m, sd * (W / 2 + .08), y, (-2.4, 2.4), 1.0, 1.8, far, sd) for sd in (-1, 1) for y in (1.0, 3.9)]
    [column(m, x, .3, z - .9, 2.9, .17, 1 + min(1, far)) for x in (-1.1, 1.1)]; m.box(0, 3.2, z - .5, 3.2, .55, 1.5, WHITE); m.box(0, .3, z, 1.5, 2.6, .12, WHITE); m.box(0, .3, z - .05, 1.05, 2.3, .1, '#8f2a22'); m.box(0, -.3, z - .8, 3.2, .6, 1.8, '#cdc3ae'); chimney(m, W / 2 - 1, H + 1.0, 0, 3.4); chimney(m, -W / 2 + 1, H + 1.0, 0, 3.4); return m
@thing('octagon', 760, 0)
def octagon(far):      # the octagon house on its rise: eight cream walls, a porch all round, a glass cupola
    m = M(104); R_, H = 6.6, 7.4; C = lambda r, k: (r * math.cos(math.pi / 8 + k * math.pi / 4) / math.cos(math.pi / 8), r * math.sin(math.pi / 8 + k * math.pi / 4) / math.cos(math.pi / 8)); col = '#efe2bd'
    def ring(r0, r1, y0, y1, c, up=False):
        for k in range(8): (a, b), (e, f), (g, h), (i, j) = C(r0, k), C(r0, k + 1), C(r1, k), C(r1, k + 1); m.quad((a, y0, b), (e, y0, f), (i, y1, j), (g, y1, h), c, both=True)
    ring(R_ + .15, R_ + .15, -2, .6, STONE); ring(R_, R_, .6, .6 + H, col); ring(R_ + 2.6, R_, .55, .55, '#a89a80'); ring(R_ + 2.6, R_ + 2.6, -1.2, .55, STONE)
    ring(R_ + 2.9, R_, 3.5, 4.2, '#7a8184'); ring(R_ + 2.9, R_ + 2.9, 3.25, 3.52, WHITE); ring(R_ + 2.7, R_, 3.3, 3.3, '#d8e2e4'); ring(R_ + .05, R_ + .05, H - .15, H + .6, WHITE); ring(R_ + .75, R_ + .75, H + .45, H + .72, WHITE); ring(R_ + .75, 1.9, H + .72, H + 2.0, '#7a8184'); ring(1.7, 1.7, H + 1.9, H + 3.9, WHITE); ring(2.2, .05, H + 3.9, H + 5.1, '#7a8184'); ring(2.2, 2.2, H + 3.7, H + 3.92, WHITE)
    for k in range(8):
        a, b = C(1, k), C(1, k + 1); n = np.array([(a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2]); n /= np.linalg.norm(n); u = np.array([-n[2], 0, n[0]]); f = lambda s, y, r: tuple(n * r + u * s + [0, y, 0]); w = lambda s, y0, ww, hh, r, c, g=0: m.quad(f(s - ww / 2, y0, r), f(s + ww / 2, y0, r), f(s + ww / 2, y0 + hh, r), f(s - ww / 2, y0 + hh, r), c, gloss=g, both=True)
        for y0, hh in ((1.2, 1.9), (4.75, 1.8)):
            for s in (-1.45, 1.45): w(s, y0 - .12, 1.36, hh + .32, R_ + .04, WHITE); w(s, y0, 1.05, hh, R_ + .07, '#33454f', .6); far or (w(s, y0 + hh * .48, 1.05, .06, R_ + .09, WHITE), w(s - .85, y0 - .05, .42, hh + .1, R_ + .06, GREEN), w(s + .85, y0 - .05, .42, hh + .1, R_ + .06, GREEN))
        w(0, H + 2.15, 1.0, 1.4, 1.75, '#33454f', .7); c = C(R_ + 2.4, k); column(m, c[0], .55, c[1], 2.75, .12, 1 + min(1, far)); p = f(0, .55, R_ + 2.45); column(m, p[0], .55, p[2], 2.75, .12, 1 + min(1, far))
        for y in (.75, 1.35): q, r = C(R_ + 2.45, k), C(R_ + 2.45, k + 1); m.rod((q[0], y, q[1]), (r[0], y, r[1]), .04, .04, 4, WHITE) if k not in (5,) else None
    m.box(0, .6, -R_ - .1, 1.3, 2.5, .1, WHITE); m.box(0, .6, -R_ - .16, 1.0, 2.25, .08, GREEN); [m.box(0, -.6 + j * .29, -R_ - 3.9 + j * .32, 2.6, .3, .36, '#cdc3ae') for j in range(4)]; chimney(m, 2.6, H + 1.2, 1.5, 2.6); [pumpkin(m, x, .55, -R_ - 2.1, r, far, face_=1) for x, r in ((-1.9, .34), (1.8, .38), (2.5, .25))]; return m
SH = [('ca', 9.2, 3, '#9c4a36', '#e6dcc4', '#2f5a42', 'CANAL HOUSE', 'mansard', 0), ('cb', 7.4, 2, '#e9dfc4', '#5a3a2a', '#8f2a22', 'BOATS AND ROPE', 'gable', 1), ('cc', 8.6, 3, '#b0644a', '#f0e6d0', '#24405e', 'MULE BARN CAFE', 'cornice', 0), ('cd', 7.0, 2, '#7f98a0', '#f3f1ea', '#c8642a', 'CIDER', 'gable', 1), ('ce', 9.8, 3, '#8a3f30', '#d8cbb0', '#2f5a42', 'HARDWARE', 'cornice', 0), ('cf', 7.8, 2, '#f0ece0', '#2f5a4a', '#24405e', 'BAKERY', 'gable', 1), ('cg', 8.2, 3, '#c9b27c', '#5a3a2a', '#8f2a22', 'PRINTER', 'cornice', 0)]
WIDE = {q[0]: q[1] for q in SH}
for i, (n, w, fl, c, t, a, nm, rf, bd) in enumerate(SH): thing(n, 620, 0)(K.shop(w, fl, c, t, a, nm, 40 + i, roof=rf, boards=bool(bd)))
@thing('church', 900, 0)
def church(far):      # the village church, front −z: white boards, a pillared porch, a square tower in stages, a tall spire
    m = M(105); W, D, H = 11., 17., 7.2; col = '#f3f1ea'; m.box(0, -2, 0, W + .3, 2.7, D + .3, STONE); clap(m, 0, .7, 0, W, H, D, col, far, .3); corners(m, 0, .7, 0, W, H, D, WHITE, .5); gable(m, 0, .7 + H, 0, W, D, 3.6, col, '#5b6266', far, .6, 10); z = -D / 2; [sidewin(m, sd * W / 2, 1.9, (-5.6, -1.9, 1.9, 5.6), 1.3, 4.0, far, sd) for sd in (-1, 1)]
    [column(m, x, .7, z - 2.0, 6.4, .34, min(2, far)) for x in (-4.4, -1.6, 1.6, 4.4)]; m.box(0, 7.1, z - 1.2, W + .5, .9, 2.6, WHITE); m.add([(-W / 2 - .4, 8.0, z - 2.5), (W / 2 + .4, 8.0, z - 2.5), (0, 11.5, z - 2.5)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2, 0, 2, 1]); [slope(m, (sx * (W / 2 + .6), 7.9, a), (sx * (W / 2 + .6), 7.9, b), (0, 11.7, b), (0, 11.7, a), '#5b6266', '#454b4f', 1, 3) for sx in (-1, 1) for a, b in ((z - 2.7, z + .2),)]
    m.box(0, .1, z - 1.8, W, .62, 3.8, '#cdc3ae'); m.box(0, -.4, z - 4.0, W - 1, .8, 1.2, '#cdc3ae'); [(m.box(x, .7, z - .06, 1.7, 3.4, .1, WHITE), m.box(x, .7, z - .1, 1.35, 3.1, .1, GREEND)) for x in (-3, 0, 3)]; y = 9.6
    for w, h in ((4.2, 4.4), (3.2, 3.4), (2.3, 2.0)): m.box(0, y, z + 2.4, w, h, w, col); m.box(0, y + h, z + 2.4, w + .6, .3, w + .6, WHITE); [(m.box(0, y + .7, z + 2.4 + sd * w / 2, w * .42, h * .62, .1, '#4a565c'), m.box(sd * w / 2, y + .7, z + 2.4, .1, h * .62, w * .42, '#4a565c')) for sd in (-1, 1)]; y += h + .3
    m.lathe(0, y, z + 2.4, [(1.35, 0), (1.2, .3), (.05, 9.2)], 8, '#5b6266'); m.ball(0, y + 9.4, z + 2.4, .22, '#d8b04a', 8, gloss=.8); return m
@thing('blacksmith', 520, 0)
def blacksmith(far): m = K.sugarhouse(far, 'BLACKSMITH'); [m.ring(x, .62, -5.5, .55, .06, 14 if not far else 8, '#6a4a30', (0, .15, 1), 4) for x in (-3.2, -2.4)]; m.box(3.0, 0, -6.4, .5, .7, .5, TIMBERD); m.box(3.0, .7, -6.4, .75, .28, .3, '#3a3f42'); return m
@thing('porchdress', 160, 0)
def porchdress(far):      # corn shocks and pumpkins at a gate
    m = M(106); shock(m, -.9, 0, 2.1, far); [pumpkin(m, x, 0, z, r, far, face_=k == 1) for k, (x, z, r) in enumerate(((-.1, -.5, .38), (.55, -.3, .44), (1.15, -.55, .3), (.8, .3, .3)))]; m.box(.3, 0, .55, 1.0, .48, .6, STRAW); return m
def shock(m, x, z, h, far):      # a shock of corn stalks bound at the waist
    for k in range(22 if not far else 8): a = k * 2.4; r = .55; w = .05 * (1 if not far else 2.4); c = hue('#c9a862', '#9a7f42', m.R.random()); t = (x + math.cos(a) * .38, h + .25 * m.R.random(), z + math.sin(a) * .38); b = (x + math.cos(a) * r, 0, z + math.sin(a) * r); mid = (x + math.cos(a) * .13, h * .55, z + math.sin(a) * .13); [m.rod(p, q, w, w * .7, 3, c) for p, q in ((b, mid), (mid, t))]
    m.ring(x, h * .55, z, .2, .035, 9 if not far else 5, '#7a5f34', (0, 1, 0), 3)


# ------------------------------------------------------------------------------------------------ the festival
def stall(far, c, sign, goods):
    m = M(107); m.box(0, 0, .1, 4.6, .95, 2.2, '#a5835a'); m.box(0, .95, -.95, 4.9, .09, .75, '#c9ab78'); [m.box(-2.2 + k * .55, .06, -1.02, .04, .86, .04, '#7f6242') for k in range(9 if not far else 0)]; [m.rod((x, 0, z), (x, 2.9 if z < 0 else 3.2, z), .055, .055, 5, WHITE) for x in (-2.35, 2.35) for z in (-1.35, 1.35)]; n = 9
    for k in range(n): a, b = -2.7 + 5.4 * k / n, -2.7 + 5.4 * (k + 1) / n; q = c if k % 2 else '#f6f2e6'; m.quad((b, 2.72, -2.1), (a, 2.72, -2.1), (a, 3.45, 1.5), (b, 3.45, 1.5), q, both=True); m.quad((b, 2.38, -2.12), (a, 2.38, -2.12), (a, 2.72, -2.12), (b, 2.72, -2.12), q, both=True)
    m.box(0, 3.0, -2.0, 4.0, .72, .08, GREEND); write(m, sign, 0, 3.17, -2.06, .40, '#f4e6b8', most=3.7); bunting(m, (-2.7, 2.6, -2.2), (2.7, 2.6, -2.2), .22, 12, far, 2, .26)
    for k in range(12 if not far else 5):
        x, z = -2.0 + (k % 6) * .8 if not far else -2 + k, -1.05 + (k // 6) * .3
        if goods == 'pie': m.lathe(x, 1.04, z, [(.2, 0), (.24, .08), (.2, .11), (.01, .13)], 9, ('#c98a3a', '#8a3a2a', '#d8a04a')[k % 3])
        elif goods == 'cider': m.lathe(x, 1.04, z, [(.12, 0), (.14, .2), (.06, .3), (.06, .38), (.01, .39)], 7, '#b8742a', gloss=.6)
        elif goods == 'pumpkin': pumpkin(m, x, 1.02, z, .19, 1)
        else: m.box(x, 1.04, z, .4, .22, .26, FEST[k % 6])
    person(m, .8, .4, 0, far, '#f0ead8', '#4a5a70', c, y=.0, arms=((-.25, 1.15, -.5), (.25, 1.15, -.5))); person(m, -.9, .5, 0, far, '#3f78b0', '#4a5a70', '#f0e6cc', y=.0, arms=((-.25, 1.15, -.5), (.35, 1.7, -.3))); return m
for n, c, s, g in (('stallpie', '#c8322a', 'APPLE PIE', 'pie'), ('stallcider', '#d8842a', 'HOT CIDER', 'cider'), ('stallpumpkin', '#2f6a4a', 'PUMPKINS', 'pumpkin'), ('stalltoy', '#2f6fa0', 'CANAL BOOKS', 'x')): thing(n, 280, .3)(lambda far, c=c, s=s, g=g: stall(far, c, s, g))
@thing('festarch', 520, 0)
def festarch(far):      # the festival's gate over the path: two barges' oars, no... two tall posts of corn and pumpkins, a painted board between them, high over the riders
    m = M(108); X = 5.2
    for sx in (-1, 1): m.box(sx * X, -.3, 0, .34, 6.4, .34, TIMBERD); shock(m, sx * X, 0, 2.5, far); [pumpkin(m, sx * X + dx, 0, dz, r, far, face_=r > .5) for dx, dz, r in ((-.6, -.8, .52), (.65, -.7, .4), (.1, -1.15, .34), (.75, .5, .36))]; m.box(sx * (X - .75), 5.3, 0, 1.7, .16, .16, TIMBERD, yaw=0)
    m.box(0, 5.15, 0, 2 * X + 1.0, 1.35, .22, '#24405e'); m.box(0, 5.02, 0, 2 * X + 1.2, .14, .3, '#e8c04a'); m.box(0, 6.5, 0, 2 * X + 1.2, .14, .3, '#e8c04a'); write(m, 'CANAL FESTIVAL', 0, 5.45, -.13, .86, '#f4e6b8', most=9.4); bunting(m, (-X, 4.9, -.2), (0, 4.9, -.2), .35, 12, far, 0, .4); bunting(m, (0, 4.9, -.2), (X, 4.9, -.2), .35, 12, far, 3, .4); return m
@thing('flagline', 220, 0)
def flagline(far):      # 12 m of little flags between two poles beside the path
    m = M(109); [m.rod((x, -.2, 0), (x, 3.7, 0), .045, .035, 5, WHITE) for x in (-6,)]; bunting(m, (-6, 3.6, 0), (6, 3.6, 0), .7, 20, far, 1, .4); return m
@thing('mule', 160, .5)
def mule(far):      # a mule in a straw hat, resting at the rail
    m = M(110); s = 10 if not far else 6; c, d, p = '#5e4634', '#3e2e24', '#cdb79a'; lump = lambda at, r, k, col=c: L.lump(m, at, r, k, s, col, None, .03)
    lump((0, 1.12, .1), (.33, .36, .78), 21); lump((0, 1.22, -.45), (.27, .36, .34), 22); lump((0, 1.2, .68), (.30, .34, .32), 23); m.rod((0, 1.35, -.6), (0, 1.86, -1.02), .20, .13, s, c); lump((0, 1.93, -1.16), (.135, .15, .22), 24); m.rod((0, 1.9, -1.2), (0, 1.68, -1.50), .115, .085, s, c); lump((0, 1.66, -1.53), (.09, .085, .09), 25, p)
    for x in (-.17, .17):
        for z in (-.5, .72): m.rod((x, 1.0, z), (x * 1.05, .5, z + .03), .105, .062, 6, c); m.rod((x * 1.05, .5, z + .03), (x * 1.05, .07, z), .055, .045, 6, d); m.box(x * 1.05, 0, z - .02, .12, .08, .16, '#1f1814')
        m.rod((x * .5, 2.02, -1.08), (x * 1.15, 2.42, -1.0), .055, .012, 5, c); m.ball(x * .75, 1.97, -1.28, .024, '#120c08', 5, gloss=.8)
    m.lathe(0, 2.06, -1.12, [(.34, 0), (.35, .02), (.17, .05), (.15, .19), (.01, .21)], 14 if not far else 8, STRAW); m.lathe(0, 2.10, -1.12, [(.172, 0), (.165, .05)], 12, '#c8322a'); m.rod((0, 1.3, .98), (0, .7, 1.08), .035, .05, 5, d); m.ring(0, 1.42, -.72, .24, .055, 12, '#8f2a22', (0, .75, -.66), 5); m.box(0, 1.46, .1, .5, .05, .7, '#8f2a22'); m.rod((-1.0, 0, -1.7), (-1.0, 1.1, -1.7), .06, .06, 5, TIMBERD); m.rod((1.0, 0, -1.7), (1.0, 1.1, -1.7), .06, .06, 5, TIMBERD); m.rod((-1.1, 1.0, -1.7), (1.1, 1.0, -1.7), .05, .05, 5, TIMBER); return m
@thing('giantpumpkin', 620, .2)
def giantpumpkin(far):      # the festival's prize pumpkin, as high as a house's door and a half, on a wagon of straw, a grinning face
    m = M(111); s = 28 if not far else 14; m.box(0, .5, 0, 5.4, .3, 4.0, '#8f2a22'); [m.ring(x, .55, z, .5, .11, 14, '#33302c', (0, 0, 1), 5) for x in (-1.9, 1.9) for z in (-2.05, 2.05)]; [m.box(-2.3 + .9 * k, .8, -1.75, .85, .4, .5, STRAW) for k in range(6)]; R_ = 2.35; V0 = len(m.V); prof = [(R_ * math.sin(t) ** .8 + .01, 1.0 + R_ * .82 - R_ * .82 * math.cos(t)) for t in np.linspace(.12, 3.0, 13 if not far else 8)]; m.lathe(0, 0, .1, prof, s, PUMP)
    for i in range(V0, len(m.V)): v = m.V[i]; a = math.atan2(v[2] - .1, v[0]); r = math.hypot(v[0], v[2] - .1); f = 1 - .07 * (abs(math.sin(a * 7)) < .32); m.V[i] = np.array([v[0] * f, v[1], .1 + (v[2] - .1) * f]); m.C[i] = np.array(rgb(PUMP)) * (.82 + .2 * abs(math.sin(a * 7)))
    m.rod((0, 4.75, .1), (.35, 5.6, .1), .3, .18, 8, '#6a7a34'); z = lambda x, y: .1 - math.sqrt(max(.1, (R_ * 1.035) ** 2 - x * x - ((y - 2.93) * 1.2) ** 2)) - .05; T = lambda P_, c: m.add([(x, y, z(x, y)) for x, y in P_], [(0, 0, -1)] * len(P_), rgb(c), [q for k in range(1, len(P_) - 1) for q in (0, k, k + 1, 0, k + 1, k)], glow=.35)
    T([(-1.15, 3.2), (-.45, 3.2), (-.8, 3.85)], '#f2b63a'); T([(.45, 3.2), (1.15, 3.2), (.8, 3.85)], '#f2b63a'); T([(-.16, 2.8), (.16, 2.8), (0, 3.1)], '#f2b63a')
    for k in range(6): a, b = -1.2 + k * .4, -.8 + k * .4; f = lambda x: 2.05 + .32 * (x / 1.2) ** 2; T([(a, f(a)), (b, f(b)), (b, f(b) + (.42 if k % 2 else .26)), (a, f(a) + (.26 if k % 2 else .42))], '#f2b63a')
    return m


# ------------------------------------------------------------------------------------------------ the canal park, the hamlets, the farms
@thing('store', 760, 0)
def store(far):      # the canal store (a copy of the one of 1856): white boards, a two-storey porch along the front, goods for the boats, its long board
    m = M(112); W, D, H = 17., 9.4, 6.6; z = -D / 2; m.box(0, -1.8, 0, W + .3, 2.2, D + .3, STONE); clap(m, 0, .4, 0, W, H, D, '#f3f1ea', far, .3); corners(m, 0, .4, 0, W, H, D); gable(m, 0, .4 + H, 0, W, D, 3.4, '#f3f1ea', '#5f5a52', far, .6, 10, front=False); m.box(0, -.2, z - 1.7, W, .6, 3.4, '#a08a68'); m.box(0, 3.55, z - 1.7, W, .2, 3.4, '#a08a68'); slope(m, (-W / 2 - .4, 6.25, z - 3.8), (W / 2 + .4, 6.25, z - 3.8), (W / 2 + .4, 7.1, z), (-W / 2 - .4, 7.1, z), '#5f5a52', '#4a463f', far, 5)
    xs = [-8.2, -4.9, -1.6, 1.6, 4.9, 8.2]; [(m.box(x, .4, z - 3.25, .2, 3.2, .2, WHITE), m.box(x, 3.75, z - 3.25, .18, 2.6, .18, WHITE)) for x in xs]; K.balustrade(m, (-W / 2 + .3, z - 3.25), (W / 2 - .3, z - 3.25), 3.75, min(1, far), .95); m.box(0, 6.2, z - 3.3, W + .5, .22, .2, WHITE)
    rowwin(m, (-6.6, -3.4, 3.4, 6.6), 1.05, z, 1.5, 2.0, far, -1, shut=GREEN); rowwin(m, (-6.6, -3.4, 0, 3.4, 6.6), 4.35, z, 1.05, 1.75, far, -1, shut=GREEN); [rowwin(m, (-6, -2, 2, 6), y, D / 2, 1.05, 1.75, far, 1, shut=GREEN) for y in (1.1, 4.35)]; [sidewin(m, sd * W / 2, y, (-2.7, 0, 2.7), 1.05, 1.75, far, sd, shut=GREEN) for sd in (-1, 1) for y in (1.1, 4.35)]; m.box(0, .4, z - .06, 2.3, 2.7, .1, WHITE); [m.box(x, .4, z - .1, .95, 2.45, .1, GREEN) for x in (-.5, .5)]
    m.box(0, 3.0, z - 3.42, 11.2, .92, .1, GREEND); write(m, 'CANAL STORE', 0, 3.2, z - 3.49, .60, '#f4e6b8', most=10); chimney(m, -5.5, 8.2, .6, 3.0); bunting(m, (-8.2, 6.1, z - 3.4), (0, 6.1, z - 3.4), .5, 16, far, 0, .4); bunting(m, (0, 6.1, z - 3.4), (8.2, 6.1, z - 3.4), .5, 16, far, 2, .4)
    for x, k in ((-7.4, 0), (-6.7, 0), (-7.05, 1), (5.6, 0), (6.3, 0)): m.lathe(x, .4 + k * .8, z - 2.5, [(.27, 0), (.34, .4), (.27, .8), (.01, .81)], 10 if not far else 6, '#9a7448')
    [m.box(x, .4, z - 2.4, .95, .5, .6, '#b8925e') for x in (-3.4, -2.3, 3.0)]; [pumpkin(m, x, .9 if k < 3 else .4, z - 2.4, .26, far) for k, x in enumerate((-3.4, -2.3, 3.0, 3.9, 4.4))]; [m.ring(x, 2.3, z - .12, .3, .05, 12, '#c9b48a', sides=4) for x in (-1.75, 1.75)]; m.rod((-9.6, 0, z - 3.6), (-9.6, 9.6, z - 3.6), .07, .05, 6, WHITE); flag(m, -9.6, 7.9, z - 3.6, 2.6, far); return m
@thing('coveredbridge', 900, 0)
def coveredbridge(far):
    """A red covered bridge the road runs through, along x; y 0 the road. 27 m; 7.9 m clear, 5.4 m high under its beams; lattice inside, windows under the eaves, a white-framed portal at each end."""
    m = M(113); X, Z, H = 13.5, 4.35, 5.5; c, d = '#9c3226', '#7c281e'
    for sd in (-1, 1):
        z = sd * Z; m.box(0, -1.4, z + sd * .12, 2 * X, 1.5, .5, TIMBERD); m.box(0, .1, z + sd * .12, 2 * X, 3.1, .12, c); m.box(0, H - .5, z + sd * .12, 2 * X, .55, .12, c); [m.quad(*[(u, v, z + sd * .055) for u, v in ((-X, a), (X, a), (X, b), (-X, b))], TIMBERD if j % 2 else '#7a6146', both=True) for j, (a, b) in enumerate(((.1, .72), (.72, 1.34), (1.34, 1.96), (1.96, 2.58), (2.58, 3.2)))]; [m.box(-X + (k + .5) * 2 * X / 60, .1, z + sd * .19, .05, 3.1, .03, d) for k in range(60 if not far else 0)]
        for k in range(10): m.box(-X + k * 3.0, .1, z, .26, H - .1, .26, TIMBERD)
        for k in range(9): a = -X + k * 3.0; far or [m.rod((a, y0, z - sd * .06), (a + 3.0, y1, z - sd * .06), .09, .09, 4, TIMBER) for y0, y1 in ((.2, H - .5), (H - .5, .2))]
        a, b = (-X - 1.2, X + 1.2) if sd > 0 else (X + 1.2, -X - 1.2); slope(m, (a, H - .35, sd * (Z + 1.1)), (b, H - .35, sd * (Z + 1.1)), (b, H + 3.0, 0), (a, H + 3.0, 0), '#6f675c', '#5a5349', far, 9); far or m.quad((a, H - .42, sd * (Z + 1.1)), (b, H - .42, sd * (Z + 1.1)), (b, H + 2.9, 0), (a, H + 2.9, 0), '#6a5238', both=True)
    [m.box(-X + k * 3.0, H - .15, 0, .24, .26, 2 * Z, TIMBERD) for k in range(10)]; [far or [m.rod((-X + k * 3.0, H, sd * Z), (-X + k * 3.0, H + 2.8, 0), .08, .08, 4, TIMBERD) for sd in (-1, 1)] for k in range(10)]
    for sx in (-1, 1):
        x = sx * X; m.add([(x, H - .1, -Z - .2), (x, H - .1, Z + .2), (x, H + 2.95, 0)], [(sx, 0, 0)] * 3, rgb(c), [0, 1, 2, 0, 2, 1]); [m.box(x, -.2, sd * (Z + .1), .3, H + .1, .75, WHITE) for sd in (-1, 1)]; m.box(x + sx * .05, H - .35, 0, .3, .5, 2 * Z + .9, WHITE)
        for sd in (-1, 1): m.quad((x + sx * 1.2, H - .62, sd * (Z + 1.15)), (x + sx * 1.2, H + 2.78, 0), (x + sx * 1.2, H + 3.1, 0), (x + sx * 1.2, H - .3, sd * (Z + 1.15)), WHITE, both=True)
        far or lettersx(m, 'AMBOY 1839', x + sx * .06, H + .55, 0, .62, '#f4e6b8', sx, 4.6)
        m.box(sx * (X + 1.5), -5.5, 0, 3.4, 5.35, 2 * Z + 3.2, '#a89e88'); ashlar(m, *sorted((sx * (X - .2), sx * (X + 3.2))), -5.5, -.2, Z + 1.62, 1, far, 2); ashlar(m, *sorted((sx * (X - .2), sx * (X + 3.2))), -5.5, -.2, -Z - 1.62, -1, far, 3)
    for sd in (-1, 1): m.box(0, -.4, sd * 3.92, 2 * X + 5.4, .56, .82, '#7a6146'); m.box(0, .10, sd * 3.50, 2 * X + 5.4, .16, .16, '#8a7050')      # a raised plank walk on each side, out over the abutments: no grass indoors
    return m
@thing('feedmill', 900, 0)
def feedmill(far):      # the feed mill beside the railway in Warners: a tall boarded elevator, sheds, a sign
    m = M(114); c = '#b9b2a2'; m.box(0, -1, 0, 9.2, 1.4, 9.2, STONED); clap(m, 0, .4, 0, 9, 14.5, 9, c, far, .4); gable(m, 0, 14.9, 0, 9, 9, 2.6, c, '#7a8184', far, .4, 5); clap(m, 0, 16.2, 0, 4.4, 3.8, 6, c, far, .4); gable(m, 0, 20, 0, 4.4, 6, 1.5, c, '#7a8184', far, .3, 4); [sidewin(m, sd * 4.5, y, (0,), 1.0, 1.4, far, sd) for sd in (-1, 1) for y in (5, 9.5)]; rowwin(m, (0,), 9.5, -4.5, 1.0, 1.4, far, -1); rowwin(m, (0,), 17.3, -3, .9, 1.2, far, -1)
    for sx, w in ((-1, 11), (1, 8)): x = sx * (4.5 + w / 2); m.box(x, -1, 1, w, 1.5, 7.4, STONED); clap(m, x, .5, 1, w, 4.2, 7.2, '#a5382b' if sx < 0 else c, far, .4); gable(m, x, 4.7, 1, w, 7.2, 2.2, '#a5382b' if sx < 0 else c, '#7a8184', far, .4, 5, front=False); m.box(x, .5, 1 - 3.66, 3.0, 3.2, .1, WHITE); m.box(x, .55, 1 - 3.72, 2.7, 3.0, .1, GREEND)
    m.box(0, 11.6, -4.6, 7.4, 1.5, .1, '#f3efe2'); far or write(m, 'WARNERS FEED', 0, 11.9, -4.68, .92, '#8f2a22', most=6.9); [m.box(-9 + k * .8, .5, -3.2, .7, .4 + .35 * (k % 3), .8, '#d8cba8') for k in range(6)]; m.rod((3.4, 14, -4.6), (8, 5.2, -2.7), .22, .22, 6, '#9aa0a0'); return m
@thing('crossbuck', 260, .3)
def crossbuck(far):      # the railway crossing's white cross and lamps
    m = M(115); m.rod((0, -.2, 0), (0, 4.0, 0), .07, .06, 6, '#d8d6cc'); [m.box(0, 3.35, -.10, 1.7, .24, .05, '#f6f4ea', yaw=0) if 0 else m.add([(math.cos(a) * r - math.sin(a) * w, 3.45 + math.sin(a) * r + math.cos(a) * w, -.11) for r, w in ((-.9, -.12), (.9, -.12), (.9, .12), (-.9, .12))], [(0, 0, -1)] * 4, rgb('#f6f4ea'), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2]) for a in (.62, -.62)]; m.box(0, 2.3, 0, 1.3, .08, .08, '#33302c'); [m.lathe(x, 2.34, -.1, [(.24, 0), (.24, .06), (.13, .07), (.01, .08)], 12, '#2a2826', axis=(0, 0, -1)) for x in (-.52, .52)]; [m.lathe(x, 2.34, -.16, [(.12, 0), (.01, .03)], 9, '#b8261c', axis=(0, 0, -1), glow=.2) for x in (-.52, .52)]; return m
@boat('ec_driver')
def driver(far):      # the boy who drives the mules, astride the last one; y 0 its back, looking to −z
    m = M(131); s = 10 if not far else 6; m.lathe(0, -.04, 0, [(.17, 0), (.155, .22), (.19, .42), (.17, .52), (.06, .58)], s, '#c8402e'); m.ball(0, .73, -.02, .115, '#c98f6a', s); m.lathe(0, .79, -.02, [(.30, 0), (.31, .02), (.135, .05), (.12, .16), (.01, .18)], s + 4, STRAW); m.lathe(0, .825, -.02, [(.138, 0), (.132, .045)], s, '#24405e')
    for q in (-1, 1): m.rod((q * .09, .03, -.04), (q * .36, -.22, -.24), .095, .07, 7, '#3f4f68'); m.rod((q * .36, -.22, -.24), (q * .37, -.62, -.12), .066, .05, 7, '#3f4f68'); m.box(q * .37, -.70, -.17, .10, .10, .25, '#3a2a1e'); m.rod((q * .19, .44, 0), (q * .24, .20, -.20), .052, .042, 6, '#c8402e'); m.rod((q * .24, .20, -.20), (q * .08, .14, -.42), .038, .032, 6, '#c98f6a'); m.rod((q * .07, .40, -.15), (q * .08, .0, -.17), .02, .02, 4, '#5a4632')
    m.rod((.08, .14, -.42), (.42, .85, -.75), .010, .006, 4, '#6a4a30'); return m
@thing('canalhead', 420, 0)
def canalhead(far):      # where the canal ends: a stone wall across it, 15.4 m along x, its top at y 0, the water side −z; a white rail, tubs of asters, the year
    m = M(132); m.box(0, -2.6, .35, 15.4, 2.35, 1.6, '#8f8674'); ashlar(m, -7.7, 7.7, -2.6, -.26, -.46, -1, far, 5); m.box(0, -.28, .35, 15.5, .30, 1.9, '#cdc3ae')
    for i in range(8): m.box(-7.2 + i * 2.057, 0, .9, .12, 1.05, .12, WHITE)
    for y in (.5, .98): m.box(0, y, .9, 14.5, .09, .07, WHITE)
    for x in (-6.2, 6.2): m.lathe(x, 0, .1, [(.38, 0), (.46, .5), (.40, .52)], 12 if not far else 6, TIMBER); [m.ball(x + .26 * math.cos(k * 2.4), .62 + .1 * (k % 3), .1 + .26 * math.sin(k * 2.4), .17, ('#8a6ab8', '#d89a2a', '#c8402e')[k % 3], 6) for k in range(9 if not far else 4)]
    m.box(0, .25, .84, 3.8, .85, .08, GREEND); far or write(m, 'ERIE CANAL 1825', 0, .50, .79, .38, '#f4e6b8', most=3.4); return m
@thing('rails', 420, 0)
def rails(far):      # 12 m of single track away from the road (+z), sleepers and ballast
    m = M(116); m.box(0, -.95, 6, 3.4, 1.02, 12, '#8d857a'); [m.box(0, .06, .3 + k * .6, 2.5, .13, .24, '#5a4a3a') for k in range(20 if not far else 0)]; [m.box(x, .16 if not far else .1, 6, .08, .14, 12, '#7a6a5c', gloss=.4) for x in (-.72, .72)]; return m
@thing('railcross', 160, 0)
def railcross(far):      # where the line crosses the road: planks and two bright rails, square across; y 0 the road
    m = M(121); [m.box(x, -.1, 0, w, .115, 9.4, c) for x, w, c in ((-1.35, .95, '#6a5642'), (0, 1.15, '#75604a'), (1.35, .95, '#6a5642'))]; [m.box(x, -.1, 0, .09, .135, 9.4, '#b9b2a8', gloss=.7) for x in (-.74, .74)]; return m
@thing('pumpkinfield', 420, 0)
def pumpkinfield(far):      # 6 × 3 m of a pumpkin field: low yellowing leaves, orange everywhere
    m = M(117); R = m.R
    for k in range(34 if not far else 12): x, z = (R.random() - .5) * 5.8, (R.random() - .5) * 2.8; a = R.random() * 6.28; w = .20 * (1 if not far else 1.8); y = .16 + .12 * R.random(); c = hue('#6a7a34', '#a08a3a', R.random()); m.add([(x + math.cos(a + t) * w, y + .04 * math.cos(t * 2), z + math.sin(a + t) * w) for t in (0, 1.57, 3.14, 4.71)], [(0, 1, 0)] * 4, rgb(c), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    [pumpkin(m, -2.5 + (k % 6) * 1.0 + .4 * R.random(), -.07, -1.1 + (k // 6) * .95 + .3 * R.random(), .20 + .16 * R.random(), min(2, far + 1), (PUMP, '#e8922a', '#d86a18')[k % 3]) for k in range(16 if not far else 9)]; return m
@thing('drycorn', 420, 0)
def drycorn(far):      # standing corn in October: the same rows gone to straw
    m = K.corn(far); C = np.array(m.C); g = C[:, 1] > C[:, 0] * 1.02; lum = C.mean(1, keepdims=True) / 96.; C[g] = (np.array([206, 172, 104]) * lum)[g]; m.C = list(np.clip(C, 40, 235)); return m
@thing('hedge', 260, 0)
def hedge(far):      # clipped beech turning bronze
    m = K.hedge(far); C = np.array(m.C); lum = C.mean(1, keepdims=True) / C.mean(); m.C = list(np.clip(np.array([128, 104, 48]) * (.35 + .65 * lum) + (m.R.random((len(C), 1)) - .5) * 34 * [1.2, .8, .3], 20, 235)); return m
@thing('scarecrow', 220, .3)
def scarecrow(far): m = M(118); m.rod((0, -.2, 0), (0, 1.9, 0), .05, .05, 5, TIMBERD); m.rod((-.95, 1.5, 0), (.95, 1.5, 0), .04, .04, 5, TIMBERD); m.rod((0, .75, 0), (0, 1.6, 0), .24, .28, 9, '#a8322a'); [m.rod((s * .2, 1.52, 0), (s * .85, 1.44, 0), .11, .09, 7, '#a8322a') for s in (-1, 1)]; [m.rod((s * .12, .8, 0), (s * .16, .15, 0), .11, .10, 7, '#3f5878') for s in (-1, 1)]; [m.rod((s * .85, 1.44, 0), (s * 1.08, 1.36 + .05 * k, .05 * k), .02, .01, 3, STRAW) for s in (-1, 1) for k in range(4)]; m.ball(0, 1.86, 0, .19, '#dcc896', 9); m.lathe(0, 1.97, 0, [(.36, 0), (.36, .03), (.18, .05), (.13, .3), (.01, .32)], 11, '#6a4a2a'); return m
@thing('shocks', 320, .5)
def shocks(far): m = M(119); [shock(m, x, z, 2.2, far) for x, z in ((-2.6, 0), (.2, .7), (2.9, -.3))]; [pumpkin(m, x, 0, z, .3, min(2, far + 1)) for x, z in ((-1.2, -.6), (1.5, -.5), (-1.6, .5))]; return m
@thing('ciderbarn', 760, 0)
def ciderbarn(far): m = K.sugarhouse(far, 'CIDER PRESS'); [m.lathe(x, .1 + k * .82, -6.0, [(.28, 0), (.36, .42), (.28, .84), (.01, .85)], 10 if not far else 6, '#9a7448') for x, k in ((-3.0, 0), (-2.2, 0), (-2.6, 1), (3.0, 0))]; return m
@thing('overlook', 420, 0)
def overlook(far):      # the hilltop's lookout: a deck of planks with a rail, y 0 its floor, open to −z... its back to the road (+z)
    m = M(120); m.box(0, -.18, 0, 12, .18, 5, TIMBER); [m.rod((x, -4, z), (x, 1.05, z), .10, .10, 6, TIMBERD) for x in (-5.9, -3, 0, 3, 5.9) for z in (-2.4,)]; [m.box(0, y, -2.4, 12, .1, .1, TIMBER) for y in (.45, .98)]; [m.box(sx * 5.95, y, 0, .1, .1, 4.9, TIMBER) for sx in (-1, 1) for y in (.45, .98)]; return m


also('silos', 'dairybarn', 'hayrack', 'farmstand', 'appletree', 'applecrates', 'windpump', 'startroad', 'sugarhouse', 'goldbale', 'picket', 'stonewall', 'boardfence', 'postfence', 'gate', 'lamp', 'bench', 'mailboxes', 'flagpole', 'templehouse', 'heron', 'hydrangeas', 'canoedog', 'marquee', 'buckets')


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/eriecanal/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'The Erie Canal: tools/eriecanal/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    L.write(P('models/eriecanal/boats.json'), {n: f for n, f in BOATS.items()}, 'The Erie Canal’s boats: tools/eriecanal/kit.py')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()}); print({n: [len(f(q).I) // 3 for q in (0, 1, 2)] for n, f in BOATS.items()})


if __name__ == '__main__': main()
