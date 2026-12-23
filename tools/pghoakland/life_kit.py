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


def main():
    A = json.load(open(K.P('models/pittsburgh/street.json')))['assets']; F = {}
    for i, (n, H, sp) in enumerate((('baretree1', 9.5, .62), ('baretree2', 8.2, .75), ('baretree3', 11.5, .56))): F[n] = fartree(70 + i * 7, H, sp)
    F['spruce1'] = farspruce(81, 5.2, 1.55, 8); F['spruce2'] = farspruce(82, 8.5, 2.3, 10); F['spruce3'] = farspruce(83, 3.0, .95, 6)
    for n in ('pretzels', 'hotdogs'): F[n] = A[n][0]
    json.dump({'format': 'street-kit-1', 'note': 'tools/pghoakland/life_kit.py', 'assets': {'rink2': [rink2(0).pack(), rink2(1).pack()]}, 'reach': {'rink2': 260}, 'foot': {'rink2': 0}, 'glow': {'rink2': [26, '#ffe2b0', 1]}, 'strings': {'rink2': [{'pts': [[round(float(np.cos(a) * 14.9), 2), .47, round(float(np.sin(a) * 14.9), 2)] for a in np.linspace(0, 6.283, 121)], 'every': .36, 'size': .07}]}, 'fars': F}, open(K.P('models/pittsburgh/life.json'), 'w'), separators=(',', ':'))
    for n, q in F.items(): print(n, len(q['i']) * 3 // 4 // 6, 'triangles')


if __name__ == '__main__': main()
