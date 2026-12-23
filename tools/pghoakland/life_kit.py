#!/usr/bin/env python3
"""[pittsburgh showcase, second polish, 22 Dec 2026] What LIFE adds to the Oakland lap's street kit.
"fars": better far models for things the first kit has (js/world/toolbox/city/tokyo-street.js loadStreetKit): a tree keeps its outline and its twigs from afar, a cart its body, a spruce its height.
  python3 tools/pghoakland/life_kit.py      → models/pittsburgh/life.json"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pittsburgh_kit as K
from pittsburgh_kit import M, rgb, SNOW


def fartree(seed, H, spread, bark='#5b4d45'):
    """baretree's own limbs at their own thickness: three-sided boughs, and every last twig as one blade seen from both sides."""
    T = K.grow(seed, H, spread); k = H / max(q[1][1] for q in T); T = [(a * k, b * k, r0, r1, lv) for a, b, r0, r1, lv in T]; m = M(seed); i = 0
    m.lathe(0, 0, 0, [(H * .045, 0), (H * .029, H * .02), (H * .0225, H * .06)], 5, bark)
    while i < len(T):
        a, b, r0, r1, lv = T[i]; i += 1
        if lv < 3: m.rod(a, b, r0, r1, (5, 4, 3)[lv], bark); continue
        if i < len(T) and T[i][4] == lv and np.allclose(T[i][0], b): b = T[i][1]; i += 1      # (a twig's two joints as one)
        d = b - a; d /= np.linalg.norm(d); w = np.cross(d, [.3, .9, .2] if i % 2 else [.9, .1, -.4]); w /= np.linalg.norm(w) + 1e-9; n = np.cross(w, d); n *= np.sign(n[1]) or 1; g = rgb(bark)
        for q in (1, -1): m.add([a - w * r0 * 1.05, a + w * r0 * 1.05, b], [n * q] * 3, g, [0, 1, 2] if np.dot(np.cross(2 * w, b - a), n * q) > 0 else [0, 2, 1])
    m.snowtop(.95, .28); return m.pack()


def farspruce(seed, H, W, layers):
    """spruce's own tiers, fewer boughs to each."""
    m = M(seed); m.lathe(0, 0, 0, [(H * .022, 0), (H * .014, H * .2)], 5, '#4a3a30'); arms = 7
    for j in range(layers):
        t = j / layers; y0 = H * (.07 + .88 * t); r = W * (1 - t) ** .92 + .08; drop = H * .95 / layers * 1.35; off = m.R.uniform(0, 6.28); m.lathe(0, y0 - drop * .25, 0, [(r * .62, 0), (.03, drop * 1.1)], 6, '#1d3a27')
        for i in range(arms):
            a = off + i / arms * 6.283; u = np.array([np.cos(a), 0, np.sin(a)]); v = np.array([-u[2], 0, u[0]]); rr = r * m.R.uniform(.92, 1.08); wd = rr * 6.283 / arms * .6; hh = y0 + drop * .5
            p = [u * .05 + [0, hh, 0], u * rr * .55 + v * wd * .75 + [0, hh - drop * .38, 0], u * rr + [0, hh - drop * .82, 0], u * rr * .55 - v * wd * .75 + [0, hh - drop * .38, 0], u * rr * .55 + [0, hh - drop * .24, 0]]; g = rgb('#28502f') * m.R.uniform(.8, 1.15); nn = u * .5 + [0, .85, 0]
            m.add(p, [nn, nn + v * .4, nn, nn - v * .4, nn], [g, g, g * .8, g, rgb(SNOW) * .97], [0, 4, 1, 1, 4, 2, 2, 4, 3, 3, 4, 0]); m.add([p[0], p[1], p[2], p[3]], [-nn] * 4, g * .45, [0, 1, 2, 0, 2, 3])
    return m.pack()


def rink2(far, r=14.8):
    """The ice round the great tree: a wide ring with low boards, a green swag along them, so that the skaters are seen over it."""
    m = M(55); s = 56 if not far else 32; m.lathe(0, .1, 0, [(r - .25, 0, '#c9dcec'), (11.6, .001, '#dcebf6'), (9.2, .002, '#cfe0ee'), (6, .003, '#e6f1f8')], s, '#d2e4f0', 0, .8); m.lathe(0, 0, 0, [(r, 0), (r, .46), (r - .1, .5), (r - .22, .46), (r - .22, .1)], s, '#f0f2f4'); m.lathe(0, .36, 0, [(r + .04, 0), (r + .08, .08), (r + .04, .16)], s, K.GREEN); return m


def hull(m, prof, z0, z1, col, gloss=.6, glow=0):
    """A body: an outline across the road [(x, y), …] (round it left to right over the top), drawn from z0 to z1, closed at both ends."""
    n = len(prof)
    for i in range(n - 1): (x0, y0), (x1, y1) = prof[i], prof[i + 1]; m.quad((x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0), SNOW if y0 == y1 and y0 > 2 else col, glow, gloss if not (y0 == y1 and y0 > 2) else 0)
    for z, q in ((z0, -1), (z1, 1)):
        c = (0, sum(y for _, y in prof) / n); P = [(c[0], c[1], z)] + [(x, y, z) for x, y in prof] + [(prof[0][0], prof[0][1], z)]; k = len(P) - 1; m.add(P, [(0, 0, q)] * len(P), rgb(col), [j for i in range(1, k) for j in ((0, i, i + 1) if q < 0 else (0, i + 1, i))], glow, gloss)
def wheel(m, x, y, z, r, w, far):
    s = 14 if not far else 8; m.lathe(x - w / 2, y, z, [(r * .5, -.001), (r, 0), (r, w), (r * .5, w + .001)], s, '#17191c', axis=(1, 0, 0)); m.lathe(x + (w / 2 if x > 0 else -w / 2), y, z, [(r * .55, 0), (.02, .02 if x > 0 else -.02)], s, '#8d949b', gloss=.6, axis=(1, 0, 0))
def bus(far):
    """A city bus: cream over blue, one lit band of windows, snow along its roof. Its front −z."""
    m = M(61); W, H, L = 1.24, 2.95, 5.4; hull(m, [(-W, .42), (-W, 1.15)], -L, L, '#2a4f8f', .7); hull(m, [(W, 1.15), (W, .42)], -L, L, '#2a4f8f', .7)
    hull(m, [(-W, 1.15), (-W, H - .35), (-W + .12, H - .1), (-W + .35, H), (W - .35, H), (W - .12, H - .1), (W, H - .35), (W, 1.15)], -L, L, '#e9e2cf', .7); m.quad((W, .42, -L), (-W, .42, -L), (-W, 1.15, -L), (W, 1.15, -L), '#2a4f8f', 0, .6); m.quad((-W, .42, L), (W, .42, L), (W, 1.15, L), (-W, 1.15, L), '#2a4f8f', 0, .6)
    for x in (-1, 1):
        n = 7
        for i in range(n):
            a, b = -L + .55 + i * (2 * L - 1.0) / n, -L + .55 + (i + 1) * (2 * L - 1.0) / n - .12; X = x * (W + .012); q = [(X, 1.3, a), (X, 1.3, b), (X, 2.42, b), (X, 2.42, a)]; m.quad(*(q if x < 0 else q[::-1]), '#ffd79a' if i % 3 != 1 else '#f6c27c', .55, .3)
        for z in (-3.5, 3.1): wheel(m, x * 1.08, .5, z, .5, .3, far)
        m.box(x * .85, .62, -L - .03, .3, .16, .06, '#fff3d6', glow=1); m.box(x * .95, .7, L + .02, .18, .3, .05, '#ff3a2a', glow=.8)
    m.quad((1.02, 1.3, -L - .012), (-1.02, 1.3, -L - .012), (-1.02, 2.35, -L - .012), (1.02, 2.35, -L - .012), '#8a7a60', .2, .8); m.quad((.8, 2.45, -L - .02), (-.8, 2.45, -L - .02), (-.8, 2.76, -L - .02), (.8, 2.76, -L - .02), '#ffb03a', .9); m.quad((-.8, 1.6, L + .012), (.8, 1.6, L + .012), (.8, 2.4, L + .012), (-.8, 2.4, L + .012), '#f6c27c', .45, .4); m.box(0, H, 0, 2 * W - .75, .1, 2 * L - .5, SNOW)
    return m
def plough(far):
    """The city's snow plough: an orange truck, its blade before it, a bed of salt, two lamps turning on the roof."""
    m = M(62); O = '#e07a1c'; hull(m, [(-1.1, .75), (-1.15, 1.5), (-1.0, 2.55), (-.8, 2.7), (.8, 2.7), (1.0, 2.55), (1.15, 1.5), (1.1, .75)], -2.3, -.7, O, .7); hull(m, [(-1.0, .75), (-1.0, 1.5), (-.85, 1.62), (.85, 1.62), (1.0, 1.5), (1.0, .75)], -3.3, -2.3, O, .7); m.quad((.92, 1.7, -2.33), (-.92, 1.7, -2.33), (-.84, 2.5, -2.33), (.84, 2.5, -2.33), '#a08a62', .2, .8)
    for x in (-1, 1): q = [(x * 1.13, 1.62, -2.05), (x * 1.13, 1.62, -.95), (x * 1.05, 2.42, -.95), (x * 1.05, 2.42, -2.05)]; m.quad(*(q if x < 0 else q[::-1]), '#c9a468', .3, .6); m.box(x * .72, 1.05, -3.33, .26, .2, .06, '#fff3d6', glow=1); m.box(x * .5, 2.7, -1.3, .24, .2, .24, '#ff9a1a', glow=1); [wheel(m, x * .98, .5, z, .5, .34, far) for z in (-2.5, 1.3, 2.4)]
    hull(m, [(-1.2, 1.1), (-1.25, 2.1), (1.25, 2.1), (1.2, 1.1)], -.5, 3.3, '#4c555e', .4); m.lathe(0, 2.05, 1.4, [(1.15, 0), (.8, .35), (.05, .6)], 10 if not far else 6, '#e6e3dc'); m.box(0, .7, 0, 1.0, .3, 6.2, '#23272b')
    n = 6
    for i in range(n):      # (the blade: a curl of steel, set across the way, throwing to its right)
        a, b = -.9 + i * .3, -.9 + (i + 1) * .3; ya, yb, za, zb = .1 + i / n * .95, .1 + (i + 1) / n * .95, -4.0 - .32 * np.cos(a * 1.4), -4.0 - .32 * np.cos(b * 1.4); m.quad((-1.55, ya, za - .3), (1.55, ya, za + .3), (1.55, yb, zb + .3), (-1.55, yb, zb - .3), '#d9b23a' if i % 5 else '#9aa1a8', 0, .5, both=True)
    m.box(0, .45, -3.6, .9, .2, .8, '#23272b'); return m


def lit_edge(m, x, y, z0, z1, far, cols=('#ffcf7a',)):
    """A string of lamps along a car's edge, as bars of light with a gap between them: read as a line from the bridge, as lamps close by."""
    n = max(2, int((z1 - z0) / (1.1 if not far else 2.2)))
    for i in range(n): a = z0 + (z1 - z0) * (i + .5) / n; m.box(x, y, a, .13, .13, (z1 - z0) / n * .55, cols[i % len(cols)], glow=1)
def truck(m, far):
    for z in (-4.5, 4.5):
        m.box(0, .42, z, 2.1, .3, 3.0, '#15171a')
        for dz in (-.95, .95):
            for x in (-1.0, 1.0): m.lathe(x - .07, .46, z + dz, [(.02, 0), (.46, 0), (.46, .14), (.02, .14)], 12 if not far else 6, '#2b2e33', gloss=.4, axis=(1, 0, 0))
def nightloco(far):
    """The freight's engine by night: a long hood with a rounded roof, a cab with its lamps on, one great headlamp and two low ones, gold along its flanks. Its front −z."""
    m = M(75); G = '#1f4a33'; m.box(0, .82, 0, 2.95, .36, 16.4, '#17191c'); hull(m, [(-1.05, 1.18), (-1.05, 3.1), (-.75, 3.62), (.75, 3.62), (1.05, 3.1), (1.05, 1.18)], -3.6, 7.9, G, .5, .12); hull(m, [(-1.4, 1.18), (-1.4, 3.5), (-1.05, 4.05), (1.05, 4.05), (1.4, 3.5), (1.4, 1.18)], -6.3, -3.6, G, .5, .12); hull(m, [(-1.1, 1.18), (-1.1, 2.45), (-.8, 2.75), (.8, 2.75), (1.1, 2.45), (1.1, 1.18)], -8.0, -6.3, G, .5, .12)
    m.quad((1.0, 2.9, -6.33), (.12, 2.9, -6.33), (.12, 3.6, -6.33), (1.0, 3.6, -6.33), '#ffdf9a', .75); m.quad((-.12, 2.9, -6.33), (-1.0, 2.9, -6.33), (-1.0, 3.6, -6.33), (-.12, 3.6, -6.33), '#ffdf9a', .75)
    for x in (-1, 1):
        q = [(x * 1.412, 2.5, -5.9), (x * 1.412, 2.5, -4.1), (x * 1.412, 3.45, -4.1), (x * 1.412, 3.45, -5.9)]; m.quad(*(q if x < 0 else q[::-1]), '#ffdf9a', .8); m.box(x * 1.07, 2.05, 2.1, .03, .28, 11.2, '#e2b54a', glow=.25, gloss=.5); lit_edge(m, x * 1.1, 3.16, -3.4, 7.8, far); lit_edge(m, x * 1.5, 1.05, -7.9, 7.9, far)
        m.ball(x * .95, 1.35, -8.05, .17, '#fff6da', 8, 1)
        for z in (-7.2, 7.4): m.rod((x * 1.42, 1.18, z), (x * 1.42, 2.2, z), .03, .03, 4, '#e2b54a')
    m.ball(0, 3.86, -6.3, .34, '#fffaf0', 12 if not far else 8, 1); m.box(0, 3.2, 7.95, .5, .2, .06, '#ff3a2a', glow=.9); m.ring(0, 1.98, -8.06, .48, .13, 16 if not far else 8, '#2f6b3f', lump=.3); m.bow(0, 1.62, -8.2, 1.5); truck(m, far); return m.snowtop(.9, .6)
def nightbox(col, cols):
    """A box car with its doors, ribs and a line of lamps along the roof and the sill."""
    def f(far):
        m = M(76); m.box(0, .82, 0, 2.8, .3, 13, '#17191c'); hull(m, [(-1.45, 1.12), (-1.45, 3.75), (-1.1, 4.0), (1.1, 4.0), (1.45, 3.75), (1.45, 1.12)], -6.4, 6.4, col, .3, .13)      # (a little light of its own: the lamps on it fall on it)
        for x in (-1, 1):
            m.box(x * 1.47, 1.25, 0, .06, 2.4, 2.9, '#%02x%02x%02x' % tuple(int(v * .72) for v in rgb(col)))
            if not far:
                for z in (-5.6, -4.2, -2.8, 2.8, 4.2, 5.6): m.box(x * 1.47, 1.2, z, .05, 2.5, .09, col)
            lit_edge(m, x * 1.5, 3.7, -6.3, 6.3, far, cols); lit_edge(m, x * 1.5, 1.05, -6.3, 6.3, far)
        truck(m, far); return m.snowtop(.95, .6)
    return f
def nighthop(far):
    """A coal car, heaped, its rim in lamps."""
    m = M(77); m.box(0, .82, 0, 2.8, .3, 13, '#17191c')
    for x in (-1, 1): q = [(x * 1.45, 1.6, -6.3), (x * 1.45, 1.6, 6.3), (x * 1.45, 3.3, 6.3), (x * 1.45, 3.3, -6.3)]; m.quad(*(q if x < 0 else q[::-1]), '#7a4a3c', .13, .2, both=True); q = [(x * .6, 1.0, -4.2), (x * .6, 1.0, 4.2), (x * 1.45, 1.6, 6.3), (x * 1.45, 1.6, -6.3)]; m.quad(*(q if x < 0 else q[::-1]), '#4a2f2a', both=True); lit_edge(m, x * 1.5, 3.25, -6.3, 6.3, far); [m.box(x * 1.48, 1.5, -5.4 + i * 1.8, .08, 1.8, .14, '#47302b') for i in range(7 if not far else 0)]
    for z in (-6.3, 6.3): m.box(0, 1.5, z, 2.9, 1.8, .08, '#5b3a34')
    hull(m, [(-1.4, 3.05), (-.8, 3.62), (.1, 3.8), (.9, 3.55), (1.4, 3.05)], -6.2, 6.2, '#23262b', .3); truck(m, far); return m.snowtop(.8, .8)
def nightincline(col):
    """The Monongahela Incline's car as it is: three cabins in steps up the slope on one frame, all windows, a line of light along each roof. Uphill is −z."""
    def f(far):
        m = M(78); rise = 1.75; L = 2.9
        for k in range(3):
            z, y = 2.9 - k * L, k * rise; m.box(0, y, z, 3.0, .28, L, '#23262a'); m.box(0, y + .28, z, 2.94, .85, L - .04, col, gloss=.5); m.box(0, y + 2.2, z, 2.94, .3, L - .04, col, gloss=.5); m.box(0, y + 2.5, z, 3.3, .16, L + .3, '#e8e2d2', snow=.14)
            for x in (-1, 1):
                q = [(x * 1.44, y + 1.13, z - L / 2 + .1), (x * 1.44, y + 1.13, z + L / 2 - .1), (x * 1.44, y + 2.2, z + L / 2 - .1), (x * 1.44, y + 2.2, z - L / 2 + .1)]; m.quad(*(q if x < 0 else q[::-1]), '#ffe0a0', 1); [m.box(x * 1.46, y + 1.13, z + d, .06, 1.07, .14, col) for d in (-L / 2 + .07, -.48, .48, L / 2 - .07)]; m.box(x * 1.68, y + 2.42, z, .1, .1, L + .3, '#ffc860', glow=1)
            for e in (-1, 1): Z = z + e * (L / 2 - .01); q = [(-1.35, y + 1.13, Z), (1.35, y + 1.13, Z), (1.35, y + 2.2, Z), (-1.35, y + 2.2, Z)]; m.quad(*(q if e > 0 else q[::-1]), '#ffe0a0', 1); [m.box(x, y + 1.13, Z + e * .02, .12, 1.07, .06, col) for x in (-1.38, 0, 1.38)]
        for x in (-1.1, 1.1): m.quad((x, 0, 4.35), (x, 0, 4.3), (x, 2 * rise, -4.3), (x, -1.1, 4.35), '#2a2d31', both=True); m.rod((x, -1.1, 4.35), (x, 2 * rise - .9, -4.35), .16, .16, 5, '#2a2d31')
        return m
    return f


def nightboat(far):
    """A towboat seen from a bridge at night: a red hull, three white decks stepped up to a glass wheelhouse, each with its row of small warm windows and a line of lamps, two stacks, two loaded barges before it with lamps at their corners. Its front −z."""
    m = M(80); W = '#ece8dd'; m.box(0, 0, 9, 8.4, 1.7, 21, '#6b2a26'); m.box(0, 1.7, 9, 8.8, .16, 21.4, '#3a2f2c', snow=.06)
    for y, z, w, d, n in ((1.86, 9.4, 6.6, 14, 8), (4.3, 8.0, 5.6, 9.4, 5)):
        m.box(0, y, z, w, 2.3, d, W); m.box(0, y + 2.3, z, w + 1.1, .14, d + 1.1, '#d8d2c4', snow=.12)
        for q in (-1, 1):
            for i in range(n):
                a = z - d / 2 + (i + .5) * d / n; x = q * (w / 2 + .015); p = [(x, y + .95, a - .32), (x, y + .95, a + .32), (x, y + 1.75, a + .32), (x, y + 1.75, a - .32)]; m.quad(*(p if q < 0 else p[::-1]), '#ffd890' if (i * 5 + n) % 4 else '#5a5348', .85 if (i * 5 + n) % 4 else 0)
            lit_edge(m, q * (w / 2 + .5), y + 2.24, z - d / 2 - .4, z + d / 2 + .4, 1)
        for i in range(3): a = (i - 1) * w / 3.4; m.quad((a + .4, y + .95, z - d / 2 - .015), (a - .4, y + .95, z - d / 2 - .015), (a - .4, y + 1.75, z - d / 2 - .015), (a + .4, y + 1.75, z - d / 2 - .015), '#ffd890', .8)
    m.box(0, 6.74, 6.2, 4.0, .8, 3.8, W); m.box(0, 7.54, 6.2, 3.7, 1.15, 3.5, '#c9a468', glow=.22, gloss=.7); m.box(0, 8.69, 6.2, 4.7, .16, 4.5, '#d8d2c4', snow=.14)
    for x in (-1.9, -.65, .65, 1.9): [m.box(x, 7.54, 6.2 + e * 1.78, .13, 1.15, .1, W) for e in (-1, 1)]
    for z in (-1.7, -.6, .6, 1.7): [m.box(e * 1.88, 7.54, 6.2 + z, .1, 1.15, .13, W) for e in (-1, 1)]
    m.rod((0, 8.85, 6.6), (0, 11.4, 6.6), .07, .04, 5, '#cfd3d6'); m.ball(0, 11.5, 6.6, .16, '#fff6da', 6, 1); m.ball(1.2, 9.1, 4.6, .24, '#fff6da', 6, 1); m.ball(-2.5, 8.3, 6.2, .14, '#ff3a2a', 6, 1); m.ball(2.5, 8.3, 6.2, .14, '#4ade6a', 6, 1)
    for q in (-1.7, 1.7): m.lathe(q, 6.7, 11.4, [(.5, 0), (.5, 2.7), (.56, 2.75), (.56, 3.0), (.42, 3.05)], 10 if not far else 6, '#23282b'); m.lathe(q, 8.7, 11.4, [(.52, 0), (.52, .35)], 10 if not far else 6, '#b3202a')
    for k in range(2):
        z = -14 - k * 27; m.box(0, 0, z, 9, 2.1, 26, '#5a4038'); m.box(0, 2.1, z, 9.1, .18, 26, '#46332d', snow=.05); hull(m, [(-3.7, 2.2), (-2.4, 3.1), (.2, 3.5), (2.6, 3.0), (3.7, 2.2)], z - 12, z + 12, '#2c2b2c', .1)
        for q in (-1, 1): [m.ball(q * 4.35, 2.75, z + e * 12.4, .17, '#ffe0a0', 6, 1) for e in (-1, 0, 1)]
    return m.snowtop(.8, .55)
def sledge(far):
    """A wooden sledge: two curled runners, three slats, a rope."""
    m = M(79)
    for q in (-1, 1): m.box(q * .2, 0, .08, .045, .07, 1.0, '#7a3a22'); m.box(q * .2, .07, -.3, .04, .14, .05, '#7a3a22'); m.box(q * .2, .07, .4, .04, .14, .05, '#7a3a22'); m.rod((q * .2, .04, -.4), (q * .2, .26, -.6), .025, .02, 4, '#7a3a22')
    for x in (-.17, 0, .17): m.box(x, .2, .04, .14, .035, 1.05, '#c08a4c')
    m.rod((-.2, .26, -.6), (.2, .26, -.6), .015, .015, 4, '#7a3a22'); return m


def main():
    A = json.load(open(K.P('models/pittsburgh/street.json')))['assets']; F = {}
    for i, (n, H, sp) in enumerate((('baretree1', 9.5, .62), ('baretree2', 8.2, .75), ('baretree3', 11.5, .56))): F[n] = fartree(70 + i * 7, H, sp)
    F['spruce1'] = farspruce(81, 5.2, 1.55, 8); F['spruce2'] = farspruce(82, 8.5, 2.3, 10); F['spruce3'] = farspruce(83, 3.0, .95, 6)
    for n in ('pretzels', 'hotdogs'): F[n] = A[n][0]
    json.dump({'format': 'street-kit-1', 'note': 'tools/pghoakland/life_kit.py', 'assets': {'rink2': [rink2(0).pack(), rink2(1).pack()], 'citybus': [bus(0).pack(), bus(1).pack()], 'snowplough': [plough(0).pack(), plough(1).pack()], **{n: [f(0).pack(), f(1).pack()] for n, f in (('nightloco', nightloco), ('nightbox1', nightbox('#8a2a2a', ('#ffcf7a',))), ('nightbox2', nightbox('#2f4f7a', ('#ff5a3a', '#ffcf7a', '#4ade6a', '#ffcf7a'))), ('nighthop', nighthop), ('incline3', nightincline('#b3202a')), ('sledge', sledge), ('nightboat', nightboat))}}, 'reach': {'rink2': 260, 'citybus': 330, 'snowplough': 300, 'nightloco': 420, 'nightbox1': 420, 'nightbox2': 420, 'nighthop': 420, 'incline3': 900, 'sledge': 90, 'nightboat': 700}, 'foot': {'rink2': 0, **{n: 0 for n in ('nightboat', 'nightloco', 'nightbox1', 'nightbox2', 'nighthop', 'incline3')}}, 'glow': {'rink2': [26, '#ffe2b0', 1]}, 'strings': {'rink2': [{'pts': [[round(float(np.cos(a) * 14.9), 2), .47, round(float(np.sin(a) * 14.9), 2)] for a in np.linspace(0, 6.283, 121)], 'every': .36, 'size': .07}]}, 'fars': F}, open(K.P('models/pittsburgh/life.json'), 'w'), separators=(',', ':'))
    for n, q in F.items(): print(n, len(q['i']) * 3 // 4 // 6, 'triangles')


if __name__ == '__main__': main()
