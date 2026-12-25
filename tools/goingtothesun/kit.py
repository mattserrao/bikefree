#!/usr/bin/env python3
"""Glacier's own models, in numpy: the great log lodge on Lake McDonald, cabins and a camp store, a boathouse and a jetty with rowing boats, the red open buses, the stone visitor centre on the pass, a log portal, tents, rail fences, boulders of grey and red rock, old snow.
Three levels each, in the placed models' format, front −z (toward the road).      python3 tools/goingtothesun/kit.py      → models/goingtothesun/park.json
Names matter to the engine (js/engine/adopt.js): _coach is painted metal, _stone wears the ground's own rock."""
import importlib.util, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools')]


def load(name, path):
    s = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


LC = load('lc_kit', 'tools/linncove/kit.py')      # (the Blue Ridge's helpers: windows, shingled slopes, hulls, people)
M, hue, R01, window, slope, hull, person, lump, rgb = LC.M, LC.hue, LC.R01, LC.window, LC.slope, LC.hull, LC.person, LC.lump, LC.rgb
from denali.kit import block, wheel
LOG, LOGD, TRIM, SHAKE, SHAKED, STONE, STONED, DOOR = '#6b4a33', '#4a3324', '#e4d9bf', '#6d5a49', '#4b3e34', '#98928a', '#6f6a64', '#7c2f22'
GREENR, GREEND, RED, CANVAS, PLANK, PLANKD = '#4f6b52', '#37503d', '#b3241c', '#d9c9a3', '#a58d70', '#77644f'


def logs(m, x0, x1, z0, z1, y0, y1, far, n=None, side=True):
    """A block of squared logs with pale chinking."""
    if far == 2: m.box((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, LOG); return
    m.box((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0 - .16, y1 - y0, z1 - z0 - .16, '#b9a88a'); n = n or max(2, round((y1 - y0) / (.34 if far == 0 else .7))); h = (y1 - y0) / n
    for k in range(n):
        y, c = y0 + k * h, hue(LOG, LOGD, R01(k) * .8)
        for z, s in ((z0, -1), (z1, 1)): m.box((x0 + x1) / 2, y, z, x1 - x0 + .1, h * .86, .16, c)
        for x in ((x0, x1) if side else ()): m.box(x, y, (z0 + z1) / 2, .16, h * .86, z1 - z0 + .1, hue(LOG, LOGD, R01(k + 3) * .8))


def field(m, x0, x1, z0, z1, y0, y1, far, seed=1):
    """A wall of field stones."""
    m.box((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, STONED)
    if far: return
    r = np.random.default_rng(seed)
    for z, s in ((z0, -1), (z1, 1)):
        y = y0
        while y < y1 - .1:
            h, x = min(r.uniform(.28, .5), y1 - y), x0
            while x < x1 - .05: w = min(r.uniform(.4, .95), x1 - x); m.box(x + w / 2, y + .02, z, w - .05, h - .05, .14 + .05 * r.random(), hue(STONE, STONED, r.random() * .8)); x += w
            y += h


def rail(m, x0, x1, y, z, far, h=.95):
    for q in (.12, h): m.box((x0 + x1) / 2, y + q - .05, z, x1 - x0, .09, .10, LOGD)
    n = (int((x1 - x0) / .34), int((x1 - x0) / .9), 0)[far]
    for k in range(n): m.box(x0 + (k + .5) * (x1 - x0) / n, y + .12, z, .07, h - .12, .06, hue(LOG, LOGD, .3))


def gable(m, x, z, w, d, y, rise, far, col=SHAKE, dark=SHAKED, clip=.16, over=.7, wall=LOG):
    """A roof whose ridge runs from front to back, its gable toward the road, the point clipped; a half-timbered front."""
    zf, zb = z - over, z + d; c = rise * clip; k = w / 2 * clip; e = .45; H = y + rise
    for s in (-1, 1): slope(m, (x + s * (w / 2 + e), y - e * rise / (w / 2), zb), (x + s * (w / 2 + e), y - e * rise / (w / 2), zf), (x + s * 0, H, zf + k * 1.4), (x, H, zb), col, dark, far, 9)
    slope(m, (x + k + .1, H - c - .1, zf - .05), (x - k - .1, H - c - .1, zf - .05), (x - .02, H + .02, zf + k * 1.5), (x + .02, H + .02, zf + k * 1.5), col, dark, far, 3)
    P = [(x - w / 2, y, z), (x + w / 2, y, z), (x + k, H - c, z), (x - k, H - c, z)]; m.quad(P[1], P[0], P[3], P[2], wall, both=True)
    for s in (-1, 1): m.rod((x + s * (w / 2 + e), y - e * rise / (w / 2) - .05, zf), (x + s * k, H - c - .05, zf), .13, .13, 5, TRIM)
    if far < 2:
        for t in (-.28, 0, .28): m.box(x + t * w, y, z - .06, .16, rise * (1 - abs(t) * 2) - c * (t == 0) - .1, .08, LOGD)


def lodge(far):      # three storeys of dark logs over a stone foot, four gables, balconies along the whole front, red geraniums
    m = M(4); W, D = 36., 12.; z0, z1 = -D / 2, D / 2; field(m, -W / 2, W / 2, z0, z1, -1.6, 3.1, far); logs(m, -W / 2, W / 2, z0, z1, 3.1, 8.9, far)
    slope(m, (W / 2 + 1, 8.2, z0 - 1.0), (-W / 2 - 1, 8.2, z0 - 1.0), (-W / 2 + 2.5, 13.4, 0), (W / 2 - 2.5, 13.4, 0), SHAKE, SHAKED, far, 14); slope(m, (-W / 2 - 1, 8.2, z1 + 1.0), (W / 2 + 1, 8.2, z1 + 1.0), (W / 2 - 2.5, 13.4, 0), (-W / 2 + 2.5, 13.4, 0), SHAKE, SHAKED, far, 14)
    for s in (-1, 1): slope(m, (s * (W / 2 + 1), 8.2, z0 - 1), (s * (W / 2 + 1), 8.2, z1 + 1), (s * (W / 2 - 2.5), 13.4, .02), (s * (W / 2 - 2.5), 13.4, -.02), SHAKE, SHAKED, far, 12)
    for x, w, r, out in ((-12.4, 7.0, 4.6, 1.5), (0, 9.4, 6.0, 2.6), (12.4, 7.0, 4.6, 1.5)):
        logs(m, x - w / 2, x + w / 2, z0 - out, z0 + 1, 3.1, 8.9, far); field(m, x - w / 2, x + w / 2, z0 - out, z0 + 1, -1.6, 3.1, far, int(x) + 40); gable(m, x, z0 - out, w, 6.5 + out, 8.9, r, far)
        for y in (3.9, 6.6): [window(m, x + q * w, y, z0 - out - .09, 1.05, 1.5, far, -1, 0, TRIM) for q in ((-.3, 0, .3) if w > 8 else (-.24, .24))]
        window(m, x, 9.9, z0 - out - .1, 1.3, 1.5, far, -1, 0, TRIM)
    for a, b in ((-W / 2, -15.9), (-8.9, -4.7), (4.7, 8.9), (15.9, W / 2)):      # between the gables: balconies on both floors
        for y in (3.1, 5.9): m.box((a + b) / 2, y - .16, z0 - .8, b - a, .16, 1.6, PLANKD); rail(m, a, b, y, z0 - 1.55, far); not far and [m.ball(x, y + .72, z0 - 1.68, .19, '#c4302a', 6, sy=.8) for x in np.arange(a + .3, b - .1, .42)]
        for x in (a + .1, b - .1): m.box(x, -1.4, z0 - 1.5, .24, 9.6, .24, LOGD)
        n = max(1, int((b - a) / 2))
        for k in range(n): x = a + (k + .5) * (b - a) / n; [window(m, x, y, z0 - .09, .95, 1.5, far, -1, 0, TRIM) for y in (3.7, 6.5)]
    for x in (-15, -9.5, -6, 6, 9.5, 15): window(m, x, .7, z0 - .09, 1.2, 1.5, far, -1, 0, TRIM)
    m.box(0, 0, z0 - 3.9, 6.4, .22, 3.0, STONE); m.box(0, 3.0, z0 - 3.9, 7.0, .24, 3.2, LOGD); rail(m, -3.4, 3.4, 3.2, z0 - 5.4, far)      # the porch
    for x in (-3, -1.2, 1.2, 3): m.rod((x, 0, z0 - 5.2), (x, 3.05, z0 - 5.2), .21, .18, (10, 7, 5)[far], LOG)
    m.box(0, .2, z0 - 2.68, 2.1, 2.5, .12, DOOR); m.box(0, -.4, z0 - 6.0, 5.4, .45, 1.2, STONE)
    for z in (z1 + .05,): [window(m, x, y, z, 1.0, 1.4, far, 1, 0, TRIM) for y in (.8, 3.9, 6.6) for x in np.arange(-15.5, 16, 3.1)]
    for s in (-1, 1): [window(m, s * (W / 2 + .09), y, z, 1.0, 1.4, far, s, 1, TRIM) for y in (.8, 3.9, 6.6) for z in (-3.5, 0, 3.5)]
    for x, z in ((-6.6, 1.2), (6.6, 1.2)): field(m, x - .9, x + .9, z - .65, z + .65, 10, 15.6, far, 7); m.box(x, 15.6, z, 2.0, .22, 1.5, STONE)
    return m


def cottage(roof, dark, trim='#cfc6b2'):
    def f(far):
        was = LC.SHAKE, LC.SHAKED, LC.LOG, LC.LOGD; LC.SHAKE, LC.SHAKED, LC.LOG, LC.LOGD = roof, dark, '#7a5a41', '#553d2c'; m = LC.cabin(far); LC.SHAKE, LC.SHAKED, LC.LOG, LC.LOGD = was
        window(m, 0, .9, 2.75, 1.0, 1.0, far, 1, 0, trim); [window(m, s * 3.86, .9, .2, .9, .95, far, s, 1, trim) for s in (-1,)]; return m
    return f


def store(far):      # the camp store: a long low house of logs, a porch along its front, canoes on the wall, a bench, a tub of flowers
    m = M(5); W, D = 15., 8.; z0 = -D / 2; field(m, -W / 2 - .05, W / 2 + .05, z0 - .05, -z0 + .05, -1.4, .5, far, 3); logs(m, -W / 2, W / 2, z0, -z0, .5, 3.4, far); R = 3.3
    for s in (-1, 1): x = s * (W / 2 - .02); m.add([(x, 3.4, z0), (x, 3.4, -z0), (x, 3.4 + R * .95, 0)], [(s, 0, 0)] * 3, rgb(LOGD), [0, 1, 2, 0, 2, 1])
    slope(m, (-W / 2 - .7, 3.0, -z0 + .7), (W / 2 + .7, 3.0, -z0 + .7), (W / 2 + .7, 3.4 + R, 0), (-W / 2 - .7, 3.4 + R, 0), GREENR, GREEND, far, 10); slope(m, (W / 2 + .7, 2.55, z0 - 3.0), (-W / 2 - .7, 2.55, z0 - 3.0), (-W / 2 - .7, 3.4 + R, 0), (W / 2 + .7, 3.4 + R, 0), GREENR, GREEND, far, 13)
    m.box(0, -.1, z0 - 1.4, W, .22, 2.9, PLANKD)
    for x in np.linspace(-W / 2 + .3, W / 2 - .3, 6): m.rod((x, -1.2, z0 - 2.6), (x, 2.7, z0 - 2.6), .14, .12, (9, 6, 5)[far], LOG)
    m.box(0, 2.45, z0 - 2.6, W, .2, .2, LOGD); m.box(-.2, .1, z0 - .06, 2.0, 2.2, .1, DOOR); [window(m, x, .95, z0 - .09, 1.7, 1.3, far, -1, 0, TRIM) for x in (-5.6, -3.1, 3.0, 5.6)]; [window(m, s * (W / 2 + .09), 1.1, z, 1.1, 1.2, far, s, 1, TRIM) for s in (-1, 1) for z in (-1.8, 1.8)]; [window(m, x, 1.1, -z0 + .09, 1.1, 1.2, far, 1, 0, TRIM) for x in (-5, -1.7, 1.7, 5)]
    m.box(0, 2.75, z0 - 3.05, 5.2, .85, .12, '#4c3322'); m.box(0, 2.87, z0 - 3.12, 4.8, .06, .03, TRIM); m.box(0, 3.42, z0 - 3.12, 4.8, .06, .03, TRIM)
    for k, (x, s) in enumerate(((-1.5, .34), (-.6, .5), (.4, .62), (1.4, .44))): m.add([(x - s * 1.1, 2.95, z0 - 3.13), (x + s * 1.1, 2.95, z0 - 3.13), (x, 2.95 + s * .75, z0 - 3.13)], [(0, 0, -1)] * 3, rgb('#e9e2cf'), [0, 1, 2, 0, 2, 1])      # (its sign: four white peaks, no words)
    for x, c in ((-6.6, '#b8261c'), (6.7, '#2f6a4a')):
        q = M(1); hull(q, 4.4, .8, .34, c, '#caa06c', (9, 7, 4)[far], (7, 5, 4)[far]); V = np.array(q.V); N = np.array(q.N); T = lambda A: np.c_[A[:, 0], A[:, 2] * .97 + A[:, 1] * .2, -A[:, 1] * .97 + A[:, 2] * .2]; m.add(T(V) + [x, 2.15, z0 - 3.0], T(N), np.array(q.C), q.I)
    for x in (-4.4, 4.3): m.box(x, .42, z0 - .75, 1.9, .07, .5, PLANK); m.box(x, .1, z0 - .75, 1.6, .33, .1, PLANKD); m.box(x, .5, z0 - .46, 1.9, .5, .07, PLANK)
    for x in (-2.0, 1.7): m.lathe(x, .1, z0 - 2.0, [(.3, 0), (.36, .45)], 8, '#7a5a3c'); [m.ball(x + dx, .68, z0 - 2.0 + dz, .17, c, 6) for dx, dz, c in ((-.16, 0, '#d84a3a'), (.16, .05, '#e8b23a'), (0, -.16, '#e9e2ef'), (.02, .15, '#d84a3a'))]
    return m


def boathouse(far):      # red-brown boards on piles, its doors toward the lake (+z)
    m = M(6); W, D, H = 7., 11., 3.0
    m.box(0, -.1, 0, W, .2, D, PLANKD); m.box(0, .1, 0, W, H, D, '#7a4030'); n = (14, 0, 0)[far]
    for s in (-1, 1): [m.box(-W / 2 + (k + .5) * W / n, .1, s * (D / 2 + .02), .05, H, .05, '#5c2f24') for k in range(n)]; [m.box(s * (W / 2 + .02), .1, -D / 2 + (k + .5) * D / 20, .05, H, .05, '#5c2f24') for k in range(20 if far == 0 else 0)]
    for s in (-1, 1): z = s * (D / 2); m.add([(-W / 2, H + .1, z), (W / 2, H + .1, z), (0, H + 2.7, z)], [(0, 0, s)] * 3, rgb('#7a4030'), [0, 1, 2, 0, 2, 1])
    for s in (-1, 1): slope(m, (s * (W / 2 + .5), H - .27, D / 2 + .5), (s * (W / 2 + .5), H - .27, -D / 2 - .5), (0, H + 2.8, -D / 2 - .5), (0, H + 2.8, D / 2 + .5), GREENR, GREEND, far, 9)
    m.box(0, .1, D / 2 + .04, 4.6, 2.6, .1, '#2a221e'); m.box(0, .1, -D / 2 - .05, 1.1, 2.1, .1, TRIM); [window(m, x, 1.1, -D / 2 - .06, .9, 1.0, far, -1, 0, TRIM) for x in (-2.2, 2.2)]; [window(m, s * (W / 2 + .05), 1.1, z, .9, 1.0, far, s, 1, TRIM) for s in (-1, 1) for z in (-3.4, 0, 3.4)]
    for x in (-3, 0, 3): [m.rod((x, -2.6, z), (x, 0, z), .16, .15, 6, PLANKD) for z in (-1, 2, 5)]
    return m


def jetty(far):      # a long jetty out into the lake (+z), rowing boats tied along it
    m = M(3); n = (46, 14, 2)[far]
    for k in range(n): m.box(0, .5, -2 + (k + .5) * 24 / n, 2.4, .07, 24 / n * (.9 if far == 0 else 1), hue(PLANK, PLANKD, R01(k) * .8))
    for z in np.arange(0, 22.5, 3.6): [m.rod((x, -2.4, z), (x, 1.15, z), .12, .11, 6, PLANKD) for x in (-1.15, 1.15)]
    for x, z, c in ((-2.4, 5.5, '#3f7a5a'), (2.4, 8.5, '#e9e2cf'), (-2.4, 12.2, '#b8261c'), (2.4, 15.6, '#2f5a7c'), (-2.4, 18.6, '#e0a83a')):
        q = M(1); hull(q, 4.2, 1.35, .5, c, '#caa06c', (11, 7, 4)[far], (9, 5, 4)[far]); m.add(np.array(q.V) + [x, -.02, z], q.N, np.array(q.C), q.I); [m.box(x, .30, z + d, 1.05, .05, .26, '#d9b98a') for d in (-.9, .5)]
    return m


def bus(far):      # a red open touring bus of the 1930s, front −z: long bonnet, black wings, canvas rolled back, four rows of people
    m = M(2); R, W = RED, 1.12; yf = .62; prof = [(-W, yf), (-W * 1.03, 1.15), (-W, 1.62)]
    for s in (-1, 1): m.quad((s * W, yf, -1.5), (s * W, yf, 3.7), (s * W * 1.02, 1.66, 3.7), (s * W * 1.02, 1.66, -1.5), R, gloss=.5, both=True); m.box(s * (W + .02), 1.18, 1.1, .05, .07, 5.2, '#161616'); [m.box(s * (W + .03), .70, z, .03, .92, .03, '#7d1712') for z in (-.45, .75, 1.95, 3.1)]
    m.quad((-W, yf, 3.7), (W, yf, 3.7), (W * 1.02, 1.66, 3.7), (-W * 1.02, 1.66, 3.7), R, gloss=.5, both=True); m.box(0, .55, 1.1, 2.2, .1, 5.2, '#241c18')
    c = [(-.62, .72), (-.64, 1.2), (-.42, 1.48), (0, 1.56), (.42, 1.48), (.64, 1.2), (.62, .72)]
    for (a, b), (d, e) in zip(c, c[1:]): m.quad((a * .8, b * .94, -3.35), (d * .8, e * .94, -3.35), (d * 1.25, e * 1.04, -1.5), (a * 1.25, b * 1.04, -1.5), R, gloss=.6, both=True)
    m.box(0, .68, -3.40, .94, .80, .08, '#c9ccca', gloss=.8); [m.box(x, .74, -3.45, .03, .68, .03, '#3a3c3c') for x in ((-.3, -.15, 0, .15, .3) if far < 2 else ())]; m.box(0, .44, -3.62, 2.0, .12, .10, '#c9ccca', gloss=.8)
    for s in (-1, 1):
        P = [(-3.75, .52), (-3.6, .92), (-3.2, 1.05), (-2.75, .96), (-2.35, .62), (-1.4, .50)]; [m.quad((s * .62, b, a), (s * 1.16, b, a), (s * 1.16, e, d), (s * .62, e, d), '#181818', gloss=.7, both=True) for (a, b), (d, e) in zip(P, P[1:])]; m.box(s * .98, .44, .1, .34, .06, 3.0, '#181818')
        P = [(1.75, .56), (1.95, .94), (2.4, 1.10), (2.9, .98), (3.2, .60)]; [m.quad((s * .95, b, a), (s * 1.22, b, a), (s * 1.22, e, d), (s * .95, e, d), '#181818', gloss=.7, both=True) for (a, b), (d, e) in zip(P, P[1:])]
        m.ball(s * .55, 1.12, -3.42, .16, '#e6e2d2', (10, 7, 5)[far], gloss=.9); wheel(m, s * 1.02, .46, -3.1, .46, .20, far); wheel(m, s * 1.05, .46, 2.45, .46, .26, far)
    m.quad((-.98, 1.60, -1.45), (.98, 1.60, -1.45), (.92, 2.18, -1.22), (-.92, 2.18, -1.22), '#8fb0ba', gloss=.9, both=True); [m.rod((s * .98, 1.60, -1.45), (s * .92, 2.2, -1.22), .035, .035, 4, R) for s in (-1, 1)]; m.rod((-.92, 2.2, -1.22), (.92, 2.2, -1.22), .035, .035, 4, R)
    m.lathe(-1.05, 1.88, 3.5, [(.02, 0), (.24, .02), (.26, 1.05), (.24, 2.08), (.02, 2.1)], (9, 6, 5)[far], CANVAS, axis=(1, 0, 0))      # the roof, rolled up behind the last row
    r = np.random.default_rng(5); C = ('#e8dcc2', '#2f6f9f', '#d8a23a', '#c8c4ba', '#3f8a5a', '#d8652a', '#7a4f9a', '#f2efe6')
    for i, z in enumerate((-.95, .2, 1.35, 2.5)):
        m.box(0, 1.0, z + .28, 2.0, .7, .12, '#4a3326')
        for j, x in enumerate((-.66, 0, .66)):
            if far == 2: m.box(x, 1.2, z, .4, .95, .3, C[(i * 3 + j) % 8]); continue
            c1 = C[(i * 3 + j * 5) % 8]; m.lathe(x, 1.22, z, [(.17, 0), (.21, .28), (.20, .56), (.08, .66)], 8, c1); m.ball(x, 2.03, z - .01, .125, ('#e2b48e', '#c98f66', '#8a5a3c')[(i + j) % 3], 8); (i + j) % 2 and m.lathe(x, 2.09, z - .01, [(.24, 0), (.13, .03), (.12, .13), (.01, .15)], 8, ('#e9dcc0', '#b3402c', '#3a4a5a')[(i * 2 + j) % 3]) or m.ball(x, 2.09, z + .03, .125, ('#4a3222', '#1d1612', '#c9a15a')[(i + 2 * j) % 3], 7, sy=.8)
    return m.shade(.8, .8)


def visitor(far):      # Logan Pass: low walls of the mountain's stone, a great leaning roof of weathered boards, a band of glass under it, a terrace
    m = M(8); W, D = 25., 13.; z0 = -D / 2; field(m, -W / 2, W / 2, z0, -z0, -1.8, 2.5, far, 11); m.box(0, 2.5, 0, W - .5, 1.5, D - .5, '#2e3c46', gloss=.8)
    for x in np.arange(-W / 2 + 1, W / 2, 2.1): [m.box(x, 2.5, s * (D / 2 - .2), .22, 1.9, .22, LOGD) for s in (-1, 1)]
    slope(m, (W / 2 + 1.6, 3.0, z0 - 2.4), (-W / 2 - 1.6, 3.0, z0 - 2.4), (-W / 2 - 1.6, 7.6, 2.6), (W / 2 + 1.6, 7.6, 2.6), '#77695a', '#54493f', far, 15); slope(m, (-W / 2 - 1.6, 3.6, -z0 + 1.6), (W / 2 + 1.6, 3.6, -z0 + 1.6), (W / 2 + 1.6, 7.6, 2.6), (-W / 2 - 1.6, 7.6, 2.6), '#77695a', '#54493f', far, 9)
    for s in (-1, 1): x = s * (W / 2 - .1); m.add([(x, 3.4, z0), (x, 3.9, -z0), (x, 7.4, 2.6)], [(s, 0, 0)] * 3, rgb('#6a5746'), [0, 1, 2, 0, 2, 1]); m.rod((s * (W / 2 + 1.6), 2.9, z0 - 2.4), (s * (W / 2 + 1.6), 7.5, 2.6), .16, .16, 5, LOGD)
    m.box(-3, .1, z0 - .08, 3.0, 2.2, .12, '#2e3c46', gloss=.8); m.box(-3, 0, z0 - .12, .12, 2.3, .1, LOGD); field(m, 6.5, 8.6, 1.6, 3.4, 6, 9.4, far, 5)
    m.box(0, -.35, z0 - 3.4, W, .4, 6.4, '#a39c90'); field(m, -W / 2, -5.4, z0 - 6.8, z0 - 6.3, -1.4, .75, far, 21); field(m, -.6, W / 2, z0 - 6.8, z0 - 6.3, -1.4, .75, far, 22); m.box(-3, -.75, z0 - 7.2, 4.6, .4, 1.6, '#938c82')
    m.rod((9.5, 0, z0 - 4.6), (9.5, 9.2, z0 - 4.6), .07, .05, 7, '#d9d9d4'); m.ball(9.5, 9.26, z0 - 4.6, .11, '#d8b24a', 7)
    for k in range(7): m.quad((9.55, 9.0 - k * .2, z0 - 4.6), (12.4, 8.85 - k * .2, z0 - 4.3), (12.4, 8.65 - k * .2, z0 - 4.3), (9.55, 8.8 - k * .2, z0 - 4.6), ('#b22234', '#f2efe6')[k % 2], both=True)
    m.quad((9.55, 9.01, z0 - 4.62), (10.8, 8.94, z0 - 4.49), (10.8, 8.14, z0 - 4.49), (9.55, 8.2, z0 - 4.62), '#3c3b6e', both=True); m.quad((9.55, 9.01, z0 - 4.58), (10.8, 8.94, z0 - 4.45), (10.8, 8.14, z0 - 4.45), (9.55, 8.2, z0 - 4.58), '#3c3b6e', both=True)
    return m


def portal(far):      # the way into the park, across the road: two piers of field stone, posts and beams of whole logs, a carved goat's head of a sign without words
    m = M(9)
    for s in (-1, 1):
        x = s * 6.6; field(m, x - .95, x + .95, -.95, .95, -1.2, 2.2, far, 30 + s); m.box(x, 2.2, 0, 2.15, .2, 2.15, STONE); [m.rod((x + d, 2.3, 0), (x + d, 6.3, 0), .26, .22, (10, 7, 5)[far], LOG) for d in (-.4, .4)]; m.rod((x - s * .5, 4.0, 0), (x - s * 2.6, 6.05, 0), .15, .15, 7, LOG)
    m.rod((-8.4, 6.3, 0), (8.4, 6.3, 0), .30, .27, (12, 8, 5)[far], LOG); m.rod((-7.6, 7.2, 0), (7.6, 7.2, 0), .22, .20, (10, 7, 5)[far], LOG); [m.rod((x, 6.4, 0), (x, 7.2, 0), .13, .13, 6, LOGD) for x in np.linspace(-6.8, 6.8, 9)]
    for z in (-.34, .34):
        q = -1 if z < 0 else 1; m.box(0, 4.85, z * .5, 5.4, 1.15, .14, '#4c3322'); [m.box(0, y, z * .5 + q * .08, 5.1, .06, .04, TRIM) for y in (4.96, 5.88)]
        for x, s_ in ((-1.7, .5), (-.75, .78), (.35, .95), (1.55, .62)): m.add([(x - s_ * .95, 5.05, z * .5 + q * .10), (x + s_ * .95, 5.05, z * .5 + q * .10), (x, 5.05 + s_ * .8, z * .5 + q * .10)], [(0, 0, q)] * 3, rgb('#e9e2cf'), [0, 1, 2, 0, 2, 1])
    [m.rod((x, 6.1, 0), (x, 5.95, 0), .03, .03, 4, '#2a2a2a') for x in (-2.3, 2.3)]; return m


def camp(far):      # a site among the trees: two canvas tents, a table, a ring of stones with logs round it
    m = M(7)
    for x, z, c, w in ((-3.4, 1.4, CANVAS, 1.0), (3.6, 2.0, '#8aa08a', .9)):
        a = [(x - 1.6 * w, 0, z - 1.8), (x, 2.3 * w, z - 1.8), (x + 1.6 * w, 0, z - 1.8)]; b = [(p[0], p[1], p[2] + 3.8) for p in a]; [m.quad(a[i], a[i + 1], b[i + 1], b[i], c, both=True) for i in (0, 1)]; m.add(b, [(0, 0, 1)] * 3, rgb(c) * .85, [0, 1, 2, 0, 2, 1]); m.add([a[0], a[1], (x - .5, 0, z - 1.8)], [(0, 0, -1)] * 3, rgb(c) * .92, [0, 1, 2, 0, 2, 1]); m.add([a[2], a[1], (x + .5, 0, z - 1.8)], [(0, 0, -1)] * 3, rgb(c) * .92, [0, 1, 2, 0, 2, 1]); m.add([(x - .5, .01, z - 1.75), (x + .5, .01, z - 1.75), a[1]], [(0, 0, -1)] * 3, rgb('#4a4034'), [0, 1, 2, 0, 2, 1]); m.rod((x, 0, z - 1.85), (x, 2.45 * w, z - 1.85), .04, .04, 5, LOGD)
    table(m, 0, 3.2); s = (9, 7, 5)[far]
    for k in range(9 if far < 2 else 4): a = k / (9 if far < 2 else 4) * 6.283; lump(m, (.62 * math.cos(a), .10, -1.4 + .62 * math.sin(a)), (.2, .16, .18), 50 + k, s, STONE, None, .1)
    [m.rod((x, .2, z), (x + dx, .22, z + dz), .2, .19, s, LOG) for x, z, dx, dz in ((-1.8, -2.4, .3, 1.8), (1.0, -2.9, 1.0, 1.6))]; m.box(0, .02, -1.4, .7, .08, .7, '#2b2623'); return m


def table(m, x, z):
    [m.box(x, .74, z + k * .19 - .28, 1.9, .05, .17, PLANK) for k in range(4)]; [m.box(x, .44, z + s * .72, 1.9, .05, .26, PLANK) for s in (-1, 1)]; [m.box(x + s * .7, 0, z, .09, .74, .09, PLANKD) or m.box(x + s * .7, .36, z, .09, .08, 1.6, PLANKD) for s in (-1, 1)]


def picnic(far): m = M(3); table(m, 0, 0); return m


def jackleg(far, L=6.0):      # the prairie's fence: crossed poles, no post hole, four rails; along x
    m = M(3)
    for x in (-L / 2, 0): [m.rod((x, -.2, s * .75), (x, 1.35, -s * .18), .075, .06, (7, 5, 4)[far], hue(PLANK, PLANKD, .4)) for s in (-1, 1)]
    for y, z in ((.32, -.52), (.68, -.34), (1.04, -.16), (.45, .46)): m.rod((-L / 2 - .15, y, z), (L / 2 + .15, y + .04, z), .06, .05, (7, 5, 4)[far], hue(PLANK, PLANKD, y * .5))
    return m


def panel(far):      # a wayside board under its little roof
    m = M(3); [m.rod((x, 0, 0), (x, 2.2, 0), .08, .08, 6, LOG) for x in (-.8, .8)]; m.box(0, .85, 0, 1.5, .95, .07, '#4c3322'); m.box(0, .92, -.045, 1.36, .80, .02, '#d9e0d2'); m.add([(-.6, .98, -.06), (.1, .98, -.06), (-.25, 1.45, -.06)], [(0, 0, -1)] * 3, rgb('#7d8a86'), [0, 1, 2, 0, 2, 1]); m.add([(-.1, .98, -.062), (.6, .98, -.062), (.2, 1.35, -.062)], [(0, 0, -1)] * 3, rgb('#58706a'), [0, 1, 2, 0, 2, 1])
    [slope(m, (s * 1.05 * -1, 2.05, s * .5), (s * 1.05, 2.05, s * .5), (s * 1.05, 2.45, 0), (s * -1.05, 2.45, 0), SHAKE, SHAKED, far, 3) for s in (-1, 1)]; return m


def rock(kind):
    def f(far):      # a: one grey block and its splinters; b: red argillite in slabs; c: a big grey one, split
        s = (26, 16, 10)[far]; m = M(kind + 3)
        if kind == 0: block(m, (0, .7, 0), (1.7, 1.25, 1.4), 4, s, '#8f8b85'); block(m, (2.0, .1, .6), (.6, .42, .5), 34, max(8, s - 10), '#85817b')
        elif kind == 1: [block(m, (dx, y, dz), (a, .34, b), 11 + i, s, c) for i, (dx, y, dz, a, b, c) in enumerate(((0, .15, 0, 1.9, 1.4, '#8d6a5e'), (.2, .62, .1, 1.6, 1.15, '#7f6158'), (-.1, 1.05, -.05, 1.15, .9, '#957267'), (2.1, .05, -.6, .7, .5, '#8d6a5e')))]
        else: block(m, (-.5, 1.5, 0), (2.6, 2.4, 2.1), 21, s, '#8a867f'); block(m, (2.4, .7, .5), (1.4, 1.2, 1.3), 23, s, '#918c84'); block(m, (-3.2, .1, 1.0), (.8, .55, .7), 25, max(8, s - 10), '#86827a')
        return m.shade(1.0, .72)
    return f


def snow(kind):      # what is left of the winter: a smooth low back, a melted rim with grit in it; it goes down into the grass all round
    A, B, H = ((9., 5., .42), (15., 6., .55), (6., 4., .34))[kind]
    def f(far):
        m = M(kind); n, k = (14, 8, 4)[far], (44, 24, 12)[far]; V, C = [], []; W = '#f3f7fb'
        for j in range(n + 1):
            t = j / n
            for i in range(k):
                a = 6.28318 * i / k; e = 1 + .16 * math.sin(3 * a + kind * 2) + .09 * math.sin(7 * a + 1.3) + .04 * math.sin(13 * a); x, z = A * t * e * math.cos(a), B * t * e * math.sin(a); y = H * (1 - t ** 2.4) ** .8 + .10 * math.sin(x * .55 + kind) * math.sin(z * .8) * (1 - t) - (.55 if t == 1 else 0) + .02 * math.sin(x * 2.3) * math.sin(z * 2.9)
                V.append((x, y, z)); g = max(0, (t - .72) / .28) * (.5 + .5 * math.sin(9 * a + 2 * math.sin(5 * a))) * .55; C.append(rgb(hue(W, '#9b958c', min(.55, g))))
        V = np.array(V); C = np.array(C); I = []
        for j in range(n):
            for i in range(k): a, b, c, d = j * k + i, j * k + (i + 1) % k, (j + 1) * k + i, (j + 1) * k + (i + 1) % k; I += [a, b, c, b, d, c]
        N = np.zeros_like(V)
        for a, b, c in np.array(I).reshape(-1, 3): q = np.cross(V[b] - V[a], V[c] - V[a]); q = q if q[1] > 0 else -q; N[[a, b, c]] += q
        m.add(V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), C, I); return m
    return f


KIT = {'gs_lodge': lodge, 'gs_cottage': cottage(GREENR, GREEND), 'gs_cottageb': cottage('#7c4a3a', '#5a352a'), 'gs_store': store, 'gs_boathouse': boathouse, 'gs_jetty': jetty, 'gs_coach': bus, 'gs_visitor': visitor, 'gs_portal': portal, 'gs_camp': camp, 'gs_picnic': picnic, 'gs_jackleg': jackleg, 'gs_panel': panel, 'gs_canoe': LC.canoe(True),
       'gs_stonea': rock(0), 'gs_stoneb': rock(1), 'gs_stonec': rock(2), 'gs_snowa': snow(0), 'gs_snowb': snow(1), 'gs_snowc': snow(2)}
if __name__ == '__main__': LC.write('goingtothesun/park.json', KIT, 'Going-to-the-Sun Road: the lodge, cabins, boats, red buses, the pass — tools/goingtothesun/kit.py')
