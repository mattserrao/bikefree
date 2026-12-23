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


def main():
    A = json.load(open(K.P('models/pittsburgh/street.json')))['assets']; F = {}
    for i, (n, H, sp) in enumerate((('baretree1', 9.5, .62), ('baretree2', 8.2, .75), ('baretree3', 11.5, .56))): F[n] = fartree(70 + i * 7, H, sp)
    F['spruce1'] = farspruce(81, 5.2, 1.55, 8); F['spruce2'] = farspruce(82, 8.5, 2.3, 10); F['spruce3'] = farspruce(83, 3.0, .95, 6)
    for n in ('pretzels', 'hotdogs'): F[n] = A[n][0]
    json.dump({'format': 'street-kit-1', 'note': 'tools/pghoakland/life_kit.py', 'assets': {'rink2': [rink2(0).pack(), rink2(1).pack()], 'citybus': [bus(0).pack(), bus(1).pack()], 'snowplough': [plough(0).pack(), plough(1).pack()]}, 'reach': {'rink2': 260, 'citybus': 330, 'snowplough': 300}, 'foot': {'rink2': 0}, 'glow': {'rink2': [26, '#ffe2b0', 1]}, 'strings': {'rink2': [{'pts': [[round(float(np.cos(a) * 14.9), 2), .47, round(float(np.sin(a) * 14.9), 2)] for a in np.linspace(0, 6.283, 121)], 'every': .36, 'size': .07}]}, 'fars': F}, open(K.P('models/pittsburgh/life.json'), 'w'), separators=(',', ':'))
    for n, q in F.items(): print(n, len(q['i']) * 3 // 4 // 6, 'triangles')


if __name__ == '__main__': main()
