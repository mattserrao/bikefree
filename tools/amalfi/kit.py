#!/usr/bin/env python3
"""The Amalfi Coast's own models, in numpy (24 Dec 2026): the watchtowers, the fishermen's houses and the diving platform of the Fiordo di Furore, beaches of parasols, the lemon stall and the potter's, the chestnut pergolas over the lemon terraces, Praiano's tiled dome,
Ravello's garden over the gulf with its two small domes, a rowing gig of the old republics' regatta, a wedding. Three levels where a thing is seen from far; y up, the front −z.      python3 tools/amalfi/kit.py      → models/amalfi/costiera.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M as Base, rgb as _rgb
from amalfi.towns import dome, tower, face, b64, UP
rgb = lambda c: _rgb(c) if isinstance(c, str) else np.asarray(c, float)
class M(Base):      # (colours as numbers too, not only as '#rrggbb')
    def lathe(s, x, y, z, prof, seg, col, *a, **o): h = lambda c: c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255)); Base.lathe(s, x, y, z, [(q[0], q[1], h(q[2])) if len(q) > 2 else q for q in prof], seg, h(col), *a, **o)


SCALE = 150; STONE = ['#b7aa92', '#a5987f', '#c3b79f', '#9b8e76', '#ada087']; TILE = ['#b8694a', '#a85c40', '#c4785a', '#9c5238']; WOOD = '#7a5636'; LEAF = ['#3f5a2a', '#4d6b31', '#35502a', '#5b7a3a']; LEMON = '#f2d233'


def figure(m, x, y, z, turn, top, legs, skin='#c9926c', hair='#2e2018', far=0, arm=.25, skirt=False):
    """A person standing, seen from a few metres."""
    n = (8, 5, 4)[far]; c, s = math.cos(turn), math.sin(turn); T = lambda a, b: (x + a * c + b * s, z - a * s + b * c)
    if skirt: m.lathe(x, y, z, [(.42, 0), (.30, .55), (.15, 1.02)], n, legs)
    else: [m.lathe(T(q, 0)[0], y, T(q, 0)[1], [(.07, 0), (.095, .85)], n, legs) for q in (-.10, .10)]
    m.lathe(x, y + (.98 if skirt else .84), z, [(.15, 0), (.20, .40), (.16, .56), (.05, .62)], n, top); m.ball(x, y + 1.62, z, .125, skin, n); m.ball(x, y + 1.67, z + .015, .128, hair, n, sy=.82)
    for q in (-1, 1): a, b = T(q * .20, 0), T(q * (.20 + arm), -.14); m.rod((a[0], y + 1.36, a[1]), (b[0], y + .86, b[1]), .045, .04, 5, skin)


def rough(m, x0, x1, y0, y1, z, seed, f, h=.42, w=.75, batter=0.):
    """A face of rough stones on the wall that looks along f (z: how far out)."""
    R = np.random.default_rng(seed); r = np.cross(UP, f); n = max(1, round((y1 - y0) / h)); hh = (y1 - y0) / n
    for i in range(n):
        x = x0; ya, yb = y0 + i * hh, y0 + (i + 1) * hh
        while x < x1 - .02:
            e = min(x1, x + w * R.uniform(.6, 1.5)); e = x1 if x1 - e < w * .4 else e; P = lambda a, y: r * a + f * (z - batter * (y - y0)) + UP * y; m.quad(P(x + .02, ya + .02), P(e - .02, ya + .02), P(e - .02, yb - .02), P(x + .02, yb - .02), rgb(STONE[R.integers(5)]) * R.uniform(.86, 1.06)); x = e


AX = [np.array(v, float) for v in ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))]
def torre(far):      # a square watchtower of the coast: battered walls, a string course, a crown of battlements
    m = M(3); H, W = 11.5, 4.4; m.lathe(0, -7, 0, [(W * 1.62, 0), (W * 1.36, H + 7)], 4, '#988b74'); k = (1, 1.9, 0)[far]
    q = M(2)
    if k: [rough(q, -W * 1.09, W * 1.09, -7, H, W * 1.24, 5 + i, f, .55 * k, 1.0 * k, .028) for i, f in enumerate(AX)]
    m = M(3); [m.quad(*[tuple(np.cross(UP, f) * a + f * (W * 1.22 - .028 * (y + 7)) + UP * y) for a, y in ((-W * 1.22, -7), (W * 1.22, -7), (W * 1.09, H), (-W * 1.09, H))], '#a5987f') for f in AX]
    m.add(q.V, q.N, np.array(q.C), q.I) if k else None; m.box(0, H, 0, W * 2.36, .45, W * 2.36, '#cabfa7'); m.box(0, H + .45, 0, W * 2.26, .9, W * 2.26, '#b3a68d')
    for f in AX:
        for i in (-3, -1, 1, 3): p = np.cross(UP, f) * i * W * .30 + f * (W * 1.01); m.box(p[0], H + 1.35, p[2], 1.05, 1.0, 1.05, '#b7aa92')
        face(m, f * W * 1.18 + UP * 5.6, f, .8, 1.5, '#2f2a24', .02)
    face(m, AX[0] * W * 1.24 + UP * 0, AX[0], 1.5, 2.6, '#4a3626', .10); return m


def pitched(m, x, y, z, w, d, h, tone):
    for s in (-1, 1): m.quad((x - w / 2, y, z + s * d / 2), (x + w / 2, y, z + s * d / 2), (x + w / 2, y + h, z), (x - w / 2, y + h, z), rgb(tone) * (1.04 if s < 0 else .9), both=True)
    for s in (-1, 1): m.quad((x + s * w / 2, y, z - d / 2), (x + s * w / 2, y, z + d / 2), (x + s * w / 2, y + h, z + .01), (x + s * w / 2, y + h, z - .01), '#efe4cc', both=True)


def monazzeni(far):      # the fishermen's houses stacked in the fjord: small white and coloured cells with arches, stairs between them, vaulted roofs
    m = M(9); R = np.random.default_rng(4); L = [(-7.5, 0, 0, 6.5, 6, 3.6, '#f4eee2'), (-.5, 0, 1.2, 7, 6, 3.4, '#e9a98c'), (6.6, 0, .4, 6.2, 6, 4.2, '#f0cf96'), (-5, 3.6, 4.6, 6.4, 6, 3.6, '#e7b6a8'), (2.2, 3.4, 5.4, 6.6, 6, 3.8, '#f6f1e6'), (-1.6, 7.2, 9.4, 6.2, 5.6, 3.5, '#efd9b8'), (5.6, 7.2, 9.8, 5.4, 5.4, 3.6, '#df9a78')]
    for i, (x, y, z, w, d, h, c) in enumerate(L):
        m.box(x, y - 4, z, w, h + 4, d, c); f = AX[0]; q = np.array([x, y, z - d / 2])
        for a in (-w * .27, w * .27): face(m, q + [a, 0, 0], f, 1.7, 2.1, '#3a342e' if (i + (a > 0)) % 3 else '#2f6a7a', .05); far < 2 and m.lathe(x + a, y + 2.1, z - d / 2 - .05, [(.85, 0), (.001, .02)], 14, '#3a342e' if (i + (a > 0)) % 3 else '#2f6a7a', axis=(0, 0, -1))
        n = (6, 4, 3)[far]; Z = [(-math.cos(math.pi * j / n) * d / 2, math.sin(math.pi * j / n) * 1.15) for j in range(n + 1)]
        for j in range(n): m.quad((x + w / 2, y + h + Z[j][1], z + Z[j][0]), (x - w / 2, y + h + Z[j][1], z + Z[j][0]), (x - w / 2, y + h + Z[j + 1][1], z + Z[j + 1][0]), (x + w / 2, y + h + Z[j + 1][1], z + Z[j + 1][0]), rgb('#ece5d6') * (.88 + .14 * math.sin(math.pi * (j + .5) / n)), both=True)
        for s in (-1, 1): [m.quad((x + s * w / 2, y + h, z + Z[j][0]), (x + s * w / 2, y + h, z + Z[j + 1][0]), (x + s * w / 2, y + h + Z[j + 1][1], z + Z[j + 1][0]), (x + s * w / 2, y + h + Z[j][1] + .001, z + Z[j][0]), c, both=True) for j in range(n)]
    for i in range(12): m.box(10.6, i * .3 - 3, -1 + i * .75, 1.5, 3.3, .8, '#cfc4ae')
    m.box(0, -4, -4.6, 24, 4.0, 3.6, '#bdb199'); return m


def trampolino(far):      # the contest's platform on the bridge: two frames on the pavement, a floor that stands out over the drop, a blue skirt, flags; its front −z looks over the edge
    m = M(12); STEEL = '#b9c0c4'
    for x in (-1.9, 1.9):
        for z in (1.15, 1.78): m.box(x, -.1, z, .11, 3.1, .11, STEEL); m.box(x, -.1, z, .34, .13, .34, '#8f979c')
        m.rod((x, .25, 1.15), (x, 2.7, 1.78), .035, .035, 5, STEEL); m.rod((x, 1.72, 1.15), (x, 2.95, -1.6), .055, .055, 6, STEEL)
    m.rod((-1.9, .3, 1.78), (1.9, 2.8, 1.78), .03, .03, 5, STEEL)
    m.box(0, 2.95, 0, 4.2, .16, 3.9, '#e9edf0'); m.box(0, 3.11, 0, 4.0, .03, 3.7, '#2f74b5'); m.box(0, 2.42, -1.92, 4.2, .62, .05, '#1f5fa8'); m.box(0, 2.42, 1.92, 4.2, .5, .05, '#1f5fa8'); m.box(0, 3.12, -2.0, 1.2, .08, 1.2, '#f1f3f4')
    for x in (-2.05, 2.05): m.box(x, 4.0, .5, .06, .06, 2.8, STEEL); m.box(x, 3.57, .5, .05, .05, 2.8, STEEL); [m.box(x, 3.1, z, .06, .96, .06, STEEL) for z in (-.9, .5, 1.9)]
    m.box(0, 4.0, 1.9, 4.1, .06, .06, STEEL)
    for i in range(12): m.box(2.24 + i * .26, 2.86 - i * .245, 1.46, .29, .05, .62, '#8f979c')
    for z in (1.13, 1.79): m.rod((2.02, 3.02, z), (5.24, -.02, z), .055, .055, 5, STEEL); m.rod((2.1, 4.0, z), (5.2, 1.0, z), .03, .03, 5, STEEL); [m.rod((x, 3.02 - (x - 2.02) * .944, z), (x, 4.0 - (x - 2.02) * .944 - .02, z), .025, .025, 4, STEEL) for x in (2.12, 3.6, 5.12)]
    for x, c in ((-2.05, ('#2a8f4a', '#f3f3ee', '#c8322b')), (2.05, ('#1f5fa8', '#f1c232', '#1f5fa8'))):
        m.box(x, 3.1, 1.5, .07, 4.4, .07, '#e6e6e2')
        for k in range(3): m.quad((x, 6.2, 1.5 - .5 * k), (x, 6.2, 1.5 - .5 * (k + 1)), (x + .10 * (k + 1), 7.4, 1.5 - .5 * (k + 1)), (x + .10 * k, 7.4, 1.5 - .5 * k), c[k], both=True)
    figure(m, -1.3, 3.14, .7, .4, '#c98f68', '#c8322b', far=far); figure(m, 1.3, 3.14, .9, -.5, '#1f3a5a', '#e6e2d8', far=far); return m


def lido(far):      # a row of six parasols with two beds each, laid along the shore
    m = M(14); n = (10, 7, 5)[far]
    for i in range(6):
        x = -6.5 + i * 2.6; c = ('#e8873a', '#f3e8d2')[i % 2]; m.box(x, -.6, 0, .06, 2.9, .06, '#efe9dc')
        for k in range(n): a, b = 6.2832 * k / n, 6.2832 * (k + 1) / n; m.quad((x + 1.25 * math.cos(b), 2.05, 1.25 * math.sin(b)), (x + 1.25 * math.cos(a), 2.05, 1.25 * math.sin(a)), (x + .01 * math.cos(a), 2.62, .01 * math.sin(a)), (x + .01 * math.cos(b), 2.62, .01 * math.sin(b)), rgb(c) * (1 if k % 2 else .92), both=True)
        if far < 2: [(m.box(x + s * .62, .28, -.1, .55, .07, 1.7, '#f4efe4'), m.box(x + s * .62, -.4, -.1, .5, .68, 1.5, '#8a6a48')) for s in (-1, 1)]
    return m


def lemons(m, x, y, z, w, d, n, seed, big=.085):
    R = np.random.default_rng(seed)
    for _ in range(n): m.ball(x + R.uniform(-w, w) / 2, y + R.uniform(0, .10), z + R.uniform(-d, d) / 2, big * R.uniform(.9, 1.25), rgb(LEMON) * R.uniform(.88, 1.04), 6, sy=1.2)


def limoni(far):      # the lemon stall: crates under a striped awning, a board, garlands of lemons, the grower
    m = M(16); W = 1.9
    for x in (-W, W): m.box(x, 0, -.7, .08, 2.5, .08, WOOD); m.box(x, 0, 1.0, .08, 2.9, .08, WOOD)
    for i in range(8): a, b = -W - .2 + i * .525, -W - .2 + (i + 1) * .525; m.quad((b, 2.35, -1.15), (a, 2.35, -1.15), (a, 2.95, 1.1), (b, 2.95, 1.1), ('#f4ecd8', '#e6c22e')[i % 2], both=True); m.quad((b, 2.10, -1.17), (a, 2.10, -1.17), (a, 2.35, -1.15), (b, 2.35, -1.15), ('#f4ecd8', '#e6c22e')[i % 2], both=True)
    for j, (y, z) in enumerate(((.45, -.75), (.75, -.15), (1.05, .45))):
        m.box(0, 0, z, 3.6, y, .52, '#8f6a42')
        for i in range(4): x = -1.35 + i * .9; m.box(x, y, z, .82, .20, .50, '#b98d58'); m.box(x, y + .19, z, .74, .03, .42, '#5b4a2c'); lemons(m, x, y + .24, z, .62, .34, (14, 6, 2)[far], 7 * j + i, .075 if not far else .12) if (i + j) % 4 != 3 else lemons(m, x, y + .24, z, .6, .3, (4, 3, 1)[far], i, .15)
    R = np.random.default_rng(3)
    for i in range((16, 8, 4)[far]): x = -W + 2 * W * i / (15, 7, 3)[far]; y = 2.02 - .16 * math.sin(math.pi * ((i * .27) % 1)); m.ball(x, y, -1.12, .08, LEMON, 6, sy=1.25); m.ball(x + .08, y + .12, -1.10, .09, LEAF[i % 4], 5, sy=.5)
    figure(m, 1.1, 0, 1.0, 3.0, '#f1ece0', '#3a4a6a', far=far); return m


def ceramiche(far):      # the potter's wall: painted plates and jars on a white wall, more on the ground before it
    m = M(18); m.box(0, -1.2, 0, 6.2, 3.7, .35, '#f5f0e4'); m.box(0, 2.5, 0, 6.5, .14, .7, TILE[0]); R = np.random.default_rng(6); C = ['#2f78b8', '#e3c04a', '#2f8a5c', '#d8683a', '#3aa0a8', '#f1ead8']
    for j in range(3):
        for i in range(8):
            x, y = -2.7 + i * .77, .62 + j * .68; a, b = C[R.integers(5)], C[R.integers(6)]; r = .28 * R.uniform(.8, 1.1); m.lathe(x, y, -.19, [(r, 0, b), (r * .82, .03, a), (r * .45, .02, b), (.001, .02, a)], (14, 8, 5)[far], a, axis=(0, 0, -1), gloss=.6)
    for i in range(6): x = -2.6 + i * 1.02 + R.uniform(-.15, .15); k = R.uniform(.7, 1.25); a, b = C[R.integers(5)], C[R.integers(6)]; m.lathe(x, 0, -.75 - .25 * (i % 2), [(.14 * k, 0, a), (.27 * k, .25 * k, b), (.25 * k, .5 * k, a), (.12 * k, .66 * k, b), (.17 * k, .76 * k, a)], (12, 8, 5)[far], a, gloss=.6)
    return m


def pergola(far):      # 6 m of a lemon terrace: chestnut poles and cross poles, the dark leaves over them, lemons hanging under
    m = M(20); R = np.random.default_rng(9); L, D = 3.05, 2.3
    for x in (-L + .1, 0, L - .1):
        for z in (-D, 0, D): m.rod((x, -1.6, z), (x + R.uniform(-.06, .06), 2.55, z), .05, .04, 5, WOOD)
    if far < 2: [m.rod((-L, 2.5 + R.uniform(-.03, .03), z), (L, 2.5, z), .035, .035, 4, '#8d6a46') for z in np.linspace(-D, D, 6)]; [m.rod((x, 2.56, -D - .2), (x, 2.56, D + .2), .035, .035, 4, WOOD) for x in (-L + .1, 0, L - .1)]
    n = (92, 34, 12)[far]
    for i in range(n):
        x, z, s = R.uniform(-L, L), R.uniform(-D, D) * 1.05, R.uniform(.42, .78) * (1, 1.45, 2.3)[far]; m.ball(x, 2.72 + R.uniform(-.22, .35), z, s, rgb(LEAF[R.integers(4)]) * R.uniform(.8, 1.15), 5 if far else 6, sy=.42)
    for i in range((46, 16, 0)[far]): m.ball(R.uniform(-L, L), 2.18 + R.uniform(-.12, .18), R.uniform(-D, D), .105 if not far else .15, rgb(LEMON) * R.uniform(.9, 1.05), 5, sy=1.25)
    return m


def chiesa(far):      # Praiano's church: a plain white front with a scroll gable, a tiled dome, a small belfry
    m = M(22); m.box(0, -3, 8, 11, 12.5, 17, '#f3ecdc'); m.box(0, -3, -.4, 12, 13.6, .8, '#f6f1e4'); [m.box(x, -3, -.9, .9, 13.2, .5, '#e6dac0') for x in (-5.4, -2.1, 2.1, 5.4)]; m.box(0, 10.4, -.6, 12.6, .5, 1.3, '#e6dac0')
    P = [(-6, 10.9), (-4.2, 11.5), (-3.2, 13.6), (-1.6, 14.4), (0, 15.6), (1.6, 14.4), (3.2, 13.6), (4.2, 11.5), (6, 10.9)]
    for (a, b), (c, d) in zip(P, P[1:]): m.quad((c, 10.9, -.8), (a, 10.9, -.8), (a, b + .001, -.8), (c, d + .001, -.8), '#f3ecdc', both=True)
    face(m, np.array([0, 0, -1.0]), AX[0], 2.2, 3.8, '#6b4a30', .02); m.lathe(0, 8.2, -1.02, [(1.15, 0, '#d9cba9'), (.85, .04, '#54656e'), (.001, .05, '#54656e')], 14, '#54656e', axis=(0, 0, -1)); dome(m, 0, 9.4, 10, 4.3, 2.4, (18, 12, 8)[far]); tower(m, 7.6, 0, 6, 3.2, 17, 0); m.box(0, -3, -3, 9, 3.05, 3.4, '#cdbfa5'); return m


def rufolo(far):      # Ravello's garden over the gulf: a terrace on a high wall, beds of flowers, a stone rail, and below its edge the two small domes everyone knows
    m = M(24); R = np.random.default_rng(12); W, D = 17, 9; m.box(0, -26, 0, 2 * W, 26, 2 * D, '#a89b83'); m.box(0, -.02, 0, 2 * W, .06, 2 * D, '#c9bca2'); far < 2 and [rough(m, -w_, w_, -8, .0, z + .02, 3 + i, f, .9, 1.9) for i, (f, w_, z) in enumerate(((AX[2], W, D), (AX[1], D, W), (AX[3], D, W)))]
    for x, z, w, d in ((-9.5, -3.4, 11, 4.2), (9.5, -3.4, 11, 4.2), (-9.5, 3.4, 11, 4.2), (9.5, 3.4, 11, 4.2)):
        m.box(x, 0, z, w, .26, d, '#5b7a3a'); m.box(x, 0, z, w - .7, .34, d - .7, '#4d6b31'); cols = ['#d8486a', '#e8c62e', '#c23a2e', '#f4efe6', '#a24ab0']
        for i in range((90, 30, 10)[far]): a, b = R.uniform(-.46, .46), R.uniform(-.42, .42); m.ball(x + a * w, .40, z + b * d, (.16, .27, .45)[far], cols[int((abs(a) * 7 + abs(b) * 5)) % 5], 5, sy=.7)
    for i in range((34, 17, 9)[far]): x = -W + .4 + (2 * W - .8) * i / (33, 16, 8)[far]; m.lathe(x, 0, -D + .3, [(.09, 0), (.13, .3), (.07, .55), (.11, .8)], 6, '#d9cdb4')
    m.box(0, .8, -D + .3, 2 * W, .16, .36, '#e2d7bf'); [m.box(s * (W - .3), 0, 0, .36, .95, 2 * D, '#cdbfa5') for s in (-1, 1)]
    for x in (-4.6, 4.6): m.box(x, -30, -D - 7.5, 5, 26, 5, '#d9cba9'); m.lathe(x, -4, -D - 7.5, [(2.5, 0), (2.5, 1.7), (2.8, 1.75), (2.75, 2.0), (2.4, 2.9), (1.5, 3.9), (.02, 4.5)], (16, 10, 7)[far], '#a79a84'); [face(m, np.array([x, -7.4, -D - 7.5]) + f * 2.5, f, 1.1, 2.4, '#3c362f', .05) for f in AX]
    m.box(0, -30, -D - 8.5, 5, 23, 8, '#cdbf9f')
    for x, z, H in ((-14.5, -6.2, 13.5), (13.6, 6.0, 11.0)):      # the umbrella pines
        m.rod((x, 0, z), (x + .5, H * .62, z), .42, .28, (8, 6, 4)[far], '#7a5238'); T = [(math.cos(a) * r_, math.sin(a) * r_) for r_, n_ in ((0, 1), (2.4, 6), (4.6, 10)) for a in [6.2832 * k / n_ + r_ for k in range(n_)]]
        for i, (a, b) in enumerate(T): far < 2 and m.rod((x + .5, H * .60, z), (x + .5 + a * .8, H * .84, z + b * .8), .12, .05, 4, '#7a5238'); m.ball(x + .5 + a, H * (.90 + .03 * (i % 3)) - .06 * math.hypot(a, b) ** 1.4, z + b, 1.75 * R.uniform(.85, 1.2), rgb(['#3f5a2a', '#48652f', '#36502a'][i % 3]) * R.uniform(.9, 1.12), (8, 6, 5)[far], sy=.5)
    return m


def gig(far):      # a rowing galleon of the regatta: eight at the oars and one at the helm, a gilded bow; the bow −z
    m = M(26); L = 6.6; n = (14, 8, 5)[far]; S = [(1.0 * (1 - abs(t) ** 2.8) * .72 + .02, .02 + .5 * abs(t) ** 4, .62 + .75 * abs(t) ** 3) for t in np.linspace(-1, 1, n + 1)]; z = np.linspace(L, -L, n + 1); BLUE = '#1f5fa8'
    for i in range(n):
        for s in (-1, 1):
            a, b = S[i], S[i + 1]; m.quad((0, a[1] - .2, z[i]), (0, b[1] - .2, z[i + 1]), (s * b[0], b[2] - .25, z[i + 1]), (s * a[0], a[2] - .25, z[i]), '#f2ede2', both=True); m.quad((s * a[0], a[2] - .25, z[i]), (s * b[0], b[2] - .25, z[i + 1]), (s * b[0] * 1.03, b[2], z[i + 1]), (s * a[0] * 1.03, a[2], z[i]), BLUE, both=True)
        m.quad((-S[i][0], .22, z[i]), (S[i][0], .22, z[i]), (S[i + 1][0], .22, z[i + 1]), (-S[i + 1][0], .22, z[i + 1]), '#b98d58', both=True)
    m.lathe(0, 1.2, -L - .1, [(.12, 0), (.30, .3), (.22, .75), (.05, 1.2)], 7, '#e0b24a', gloss=.6); m.box(0, 1.1, L - .2, .5, .9, .2, '#e0b24a')
    for i in range(8):
        zz = 3.6 - i * 1.02; s = 1 if i % 2 else -1; m.lathe(-s * .16, .45, zz, [(.17, 0), (.21, .4), (.06, .62)], 6, '#f3f3ee'); m.ball(-s * .16, 1.22, zz, .125, '#b98260', 6); m.ball(-s * .16, 1.27, zz, .127, '#2e2018', 6, sy=.8); m.rod((-s * .1, .85, zz - .35), (s * 3.5, .12, zz - .1), .03, .03, 4, '#e9d9b0'); m.box(s * 3.6, .02, zz - .1, .8, .05, .2, BLUE, .1 * s)
    m.lathe(0, .6, 4.8, [(.17, 0), (.21, .4), (.06, .62)], 6, BLUE); m.ball(0, 1.38, 4.8, .125, '#b98260', 6); return m


def sposi(far):      # a wedding at the garden wall: an arch of flowers, the two of them, a photographer, a small table
    m = M(28); R = np.random.default_rng(5)
    for i in range((44, 18, 8)[far]): a = math.pi * i / (43, 17, 7)[far]; m.ball(1.5 * math.cos(a), 1.35 + 1.35 * math.sin(a) if 0 < i else .2, .9, R.uniform(.13, .21) * (1, 1.6, 2.4)[far], ['#f6f1ea', '#f0c9cf', '#5b7a3a', '#f6f1ea'][i % 4], (8, 6, 5)[far])
    for x in (-1.5, 1.5): [m.ball(x, .15 + .24 * j, .9, .19, ['#f6f1ea', '#5b7a3a', '#f0c9cf'][j % 3], 5) for j in range(6)]
    figure(m, -.32, 0, .2, .5, '#fbf8f2', '#fbf8f2', skirt=True, hair='#5a3520', far=far); m.lathe(-.32, 0, .45, [(.62, 0), (.3, .6), (.12, 1.2)], 9, '#fdfbf6'); figure(m, .34, 0, .15, -.4, '#23304a', '#23304a', far=far); figure(m, 1.6, 0, -2.6, 3.4, '#5a5a56', '#2f2f2c', far=far, arm=.05); m.box(1.5, 1.45, -2.35, .2, .14, .14, '#1b1b1b'); return m


def arcade(m, x, y, z0, w, h, e, n, wall, far):      # a loggia's front: piers, round arches with a paler edge, their depth, a floor and a ceiling behind
    b = w / n; r = .95; sp = y + 2.2; K = (8, 4)[far]; top = y + h; w_ = rgb(wall); P = lambda a, Y, z: (a, Y, z)
    for s in (-1, 1): X = x + s * w / 2; m.quad(P(X, y, z0), P(X, y, z0 + e), P(X, top, z0 + e), P(X, top, z0), w_ * .96, both=True)
    m.quad(P(x - w / 2, y + .02, z0), P(x + w / 2, y + .02, z0), P(x + w / 2, y + .02, z0 + e), P(x - w / 2, y + .02, z0 + e), '#b7a78c', both=True); m.quad(P(x - w / 2, sp + r + .06, z0), P(x + w / 2, sp + r + .06, z0), P(x + w / 2, sp + r + .06, z0 + e), P(x - w / 2, sp + r + .06, z0 + e), w_ * .72, both=True)
    for k in range(n):
        c = x - w / 2 + b * (k + .5); Q = [(c - r * math.cos(math.pi * i / K), sp + r * math.sin(math.pi * i / K)) for i in range(K + 1)]
        for p, q in ((c - b / 2, c - r), (c + r, c + b / 2)): m.quad(P(q, y, z0), P(p, y, z0), P(p, top, z0), P(q, top, z0), wall, both=True)
        for (a0, y0), (a1, y1) in zip(Q, Q[1:]): m.quad(P(a1, y1, z0), P(a0, y0, z0), P(a0, top, z0), P(a1, top, z0), wall, both=True); m.quad(P(a0, y0, z0), P(a1, y1, z0), P(a1, y1, z0 + .55), P(a0, y0, z0 + .55), w_ * .84, both=True)
        for s in (-1, 1): m.quad(P(c + s * r, y, z0), P(c + s * r, sp, z0), P(c + s * r, sp, z0 + .55), P(c + s * r, y, z0 + .55), w_ * .86, both=True)
        if far == 0: [m.box((q + p) / 2, sp - .12, z0 - .03, q - p + .12, .14, .12, '#f3ead6') for p, q in ((c - b / 2, c - r), (c + r, c + b / 2))]


def villa(far, walls=('#f4eee2', '#efe3cc'), dome_=False, tile=False, seed=1):      # a house or a small hotel let into the cliff: floors stepping back, each with its arcade, a terrace with a rail, awnings, flowers over the edge
    m = M(30 + seed); R = np.random.default_rng(seed); f = AX[0]; W = 23.; y = -.4; z0 = 0.; BOU = ['#c22a72', '#d8488a', '#a8205e', '#5b7a3a']
    m.box(0, -3, 9.5, W, 2.7, 19, '#a89b83')
    for i, (w, h, back) in enumerate(((W, 4.0, 3.2), (W * .84, 3.7, 3.4), (W * .62, 3.5, 0))):
        x = (0, -1.2, 1.4)[i] * (1 if seed % 2 else -1); d = 13 - z0; n = int(w / 3.3); open_ = (i + seed) % 3 != 2 and far < 2; e = 1.35 if open_ else 0; m.box(x, y, z0 + e + (d - e) / 2, w, h, d - e, walls[i % 2]); open_ and arcade(m, x, y, z0, w, h, e, n, walls[i % 2], far); m.box(x, y + h - .25, z0 + d / 2 - .1, w + .3, .28, d + .2, '#e2d6bd')
        for k in range(n):
            q = np.array([x + w * ((k + .5) / n - .5), y, z0])
            if open_: qq = q + [0, 0, 1.35]; face(m, qq + UP * (0 if k % 3 else .8), f, 1.25, 2.25 if k % 3 else 1.5, '#e9dfca', .03); face(m, qq + UP * (0 if k % 3 else .9), f, 1.0, 2.1 if k % 3 else 1.3, '#4b3a2b' if k % 3 == 1 else '#2f4a52', .06)
            elif (i + seed) % 3 != 2: face(m, q, f, 1.9, 2.25, '#4a4038', .04); far < 2 and m.lathe(q[0], y + 2.25, z0 - .04, [(.95, 0), (.001, .02)], (12, 7, 4)[far], '#4a4038', axis=(0, 0, -1)); far == 0 and face(m, q + [0, 0, 0], f, 1.15, 2.2, '#2c3a40' if k % 3 else '#2f6a7a', .07)
            else: face(m, q + UP * .8, f, 2.1, 1.9, '#3f6a4a' if seed % 2 else '#2f5a7a', .04); face(m, q + UP * .8, f, 1.05, 1.9, '#2f3336', .08)
        for s in (-1, 1): face(m, np.array([x + s * w / 2, y + 1.0, z0 + 2.4]), np.array([s, 0, 0.]), 1.2, 1.7, '#3c4a48', .05)
        if i < 2:      # the terrace on this floor's roof
            Y = y + h; zz = z0 + .15; m.box(x, Y + .85, zz, w, .12, .16, '#f3ecdc')
            for k in range((int(w / .55), int(w / 1.1), 0)[far]): m.box(x - w / 2 + (k + .5) * w / (int(w / .55), int(w / 1.1), 1)[far], Y, zz, .12, .86, .10, '#efe6d3')
            far == 2 and m.box(x, Y, zz, w, .86, .08, '#e6dcc6')
            for k in range((13, 11, 7)[far]):      # (the bougainvillea falls over the rail in strands: thick above, thin below, a little green in it)
                a = R.random(); c0 = x + w * (a - .5) * .96; fall = R.uniform(.8, 2.3); c = BOU[(k + seed) % 3]
                if far == 2: m.ball(c0, Y + .5 - fall * .4, zz - .2, .7, c, 5, sy=.9); continue
                for j in range((24, 10)[far]): t = R.random() ** 1.25; m.ball(c0 + R.normal() * .62 * (1 - .55 * t), Y + .95 - fall * t + R.uniform(-.1, .1), zz - .16 - .22 * math.sin(math.pi * min(1, t + .15)) + R.uniform(-.09, .09), R.uniform(.12, .22) * (1, 1.6)[far], rgb(c if R.random() < .84 else BOU[3]) * R.uniform(.66, 1.12), 4, sy=.8)
            for k in range(2): xx = x + w * (.28 * (k * 2 - 1)); c = '#e8873a' if seed % 2 else '#2f78b8'; m.box(xx, Y, zz + 1.6, .07, 2.3, .07, '#efe9dc'); m.lathe(xx, Y + 2.1, zz + 1.6, [(1.5, 0), (.02, .6)], (10, 7, 5)[far], c)
        z0 += back; y += h
    if dome_: dome(m, 1.0, y, 8.2, 3.2, 1.0, (16, 10, 7)[far])
    elif tile: pitched(m, 1.4 * (1 if seed % 2 else -1), y, 9.8, W * .64, 7.4, 1.7, TILE[0])
    else: m.box(1.4 * (1 if seed % 2 else -1), y, 9.6, 6.5, 2.4, 5, walls[1])
    return m


def pino(far):      # an umbrella pine that leans out from the rock over the wall
    m = M(40); R = np.random.default_rng(8); H = 12.5; P = [(0, -4, 0), (.2, 3, .1), (-.5, 7.2, .2), (-1.6, 9.6, .1)]
    for (a, b), (r0, r1) in zip(zip(P, P[1:]), ((.46, .38), (.38, .28), (.28, .20))): m.rod(a, b, r0, r1, (9, 6, 4)[far], '#7e5539')
    T = [(math.cos(a) * r_, math.sin(a) * r_) for r_, n_ in ((0, 1), (2.3, 6), (4.6, 11)) for a in [6.2832 * k / n_ + r_ for k in range(n_)]]
    for i, (a, b) in enumerate(T):
        far < 2 and m.rod(P[-1] if i % 2 else P[-2], (-1.6 + a * .8, H - .9, b * .8), .13, .05, 4, '#7e5539')
        for k in range((3, 2, 1)[far]): m.ball(-1.6 + a + R.uniform(-.8, .8), H + .35 * R.random() - .05 * math.hypot(a, b) ** 1.4, b + R.uniform(-.8, .8), (1.15, 1.45, 1.9)[far] * R.uniform(.85, 1.2), rgb(['#3f5a2a', '#4a672c', '#36502a', '#557237'][R.integers(4)]) * R.uniform(.88, 1.12), (8, 6, 5)[far], sy=.52)
    return m


def bouganville(far):      # flowers that pour down the bank: 6 m of them, green underneath
    m = M(44); R = np.random.default_rng(14); C = ['#c22a72', '#d8488a', '#a8205e', '#e06a9c', '#5b7a3a', '#4d6b31']
    for i in range((620, 140, 26)[far]):
        x = R.uniform(-3.1, 3.1); t = R.random() ** .8; y = .1 + 4.2 * t * (.75 + .25 * math.cos(x * .9)); m.ball(x, y, .2 + y * .34 + R.uniform(-.2, .25), R.uniform(.09, .21) * (1, 2.2, 5)[far], rgb(C[min(5, int(R.random() * (5.7 if t < .8 else 6)))]) * R.uniform(.62, 1.14), 4, sy=.8)
    return m


def bandiere(far):      # a tall feather flag of the contest, blue and white, a wave on it
    m = M(50); m.rod((0, -1, 0), (0, 4.6, 0), .045, .03, 6, '#d9dde0'); P = [(0, 1.2, .75), (0, 2.6, .95), (0, 3.8, .85), (0, 4.5, .35)]
    for i, ((_, y0, w0), (_, y1, w1)) in enumerate(zip(P, P[1:])): b = .10 * (i + 1); m.quad((0, y0, 0), (.06 + b * .6, y0, w0), (.06 + b, y1, w1), (0, y1, 0), ('#1f5fa8', '#f3f3ee', '#1f5fa8')[i], both=True)
    return m


def canopy(m, x0, x1, z0, z1, y, far, seed):      # a chestnut pergola over lemons: poles, cross poles, small leaves in drifts, fruit under them
    R = np.random.default_rng(seed); nx = max(2, round((x1 - x0) / 3) + 1)
    for x in np.linspace(x0 + .15, x1 - .15, nx):
        for z in (z0, (z0 + z1) / 2, z1): m.rod((x, y - .2, z), (x + R.uniform(-.05, .05), y + 2.5, z), .05, .042, 5 if far == 0 else 4, WOOD)
        far < 2 and m.rod((x, y + 2.48, z0 - .25), (x, y + 2.48, z1 + .2), .035, .035, 4, WOOD)
    if far < 2: [m.rod((x0, y + 2.42, z), (x1, y + 2.42, z), .03, .03, 4, '#8d6a46') for z in np.linspace(z0, z1, 5)]
    A = (x1 - x0) * (z1 - z0); n = int(A * (3.9, 1.25, .5)[far]); big = (1.32, 2.1, 3.2)[far]
    for i in range(n): x, z = R.uniform(x0, x1), R.uniform(z0 - .2, z1 + .1); m.ball(x, y + 2.62 + .16 * math.sin(x * 1.9 + seed) + R.uniform(-.16, .24), z, R.uniform(.20, .40) * big, rgb(LEAF[R.integers(4)]) * R.uniform(.78, 1.2), (5, 5, 4)[far], sy=.55)
    for i in range(int(A * (1.0, .35, 0)[far])): m.ball(R.uniform(x0, x1), y + 2.24 + R.uniform(-.16, .1), R.uniform(z0 - .15, z1), .095 if not far else .14, rgb(LEMON) * R.uniform(.9, 1.05), 5, sy=1.25)


def fascia(far, seed=1):      # 12 m of lemon terraces cut into the slope: a dry wall, a pergola on its earth, a second wall and pergola above
    m = M(60 + seed); R = np.random.default_rng(seed); W = 6.02; f = AX[0]; a, b = 1.75, 4.15
    m.box(0, -3, 2.75, 2 * W, 3 + a, 5.3, '#8f826b'); m.box(0, -3, 8.6, 2 * W, 3 + b, 6.4, '#8f826b')
    for y0, y1, z in ((-.6, a + .16, 0.), (a - .1, b + .16, -5.36)):
        if far < 2: rough(m, -W, W, y0, y1, z - .07 if z else .0, seed + int(y1 * 10), f, .30 * (1, 1.8)[far], .62 * (1, 1.8)[far], .03)
        m.box(0, y1, -z + .2, 2 * W, .10, .5, '#b7aa90')
        if far < 2:      # (its ends are laid stone too)
            for s in (AX[1], AX[3]): lo, hi = (0, 5.3) if not z else (5.4, 11.7); rough(m, *((lo, hi) if s[0] < 0 else (-hi, -lo)), y0, y1 - .1, W + .02, seed + 7, s, .30 * (1, 1.8)[far], .62 * (1, 1.8)[far], 0)
    m.box(0, a, 2.9, 2 * W, .05, 4.7, '#6f6238'); m.box(0, b, 8.7, 2 * W, .05, 6.2, '#6f6238')
    canopy(m, -W, W, .75, 4.6, a, far, seed); canopy(m, -W, W, 6.1, 10.6, b, far, seed + 5)
    for x in np.linspace(-W + 1, W - 1, (5, 4, 0)[far]): m.rod((x, a, 2.6), (x + .15, a + 2.5, 2.7), .09, .06, 5, '#6b5238'); m.rod((x + .6, b, 8), (x + .5, b + 2.5, 8.1), .09, .06, 5, '#6b5238')
    c = ['#4d6b31', '#c22a72']
    for k in range((150, 80, 8)[far]): x = R.uniform(-W, W); u = math.sin(x * 1.1 + seed * 2); u > .1 and m.ball(x, a + .25 - R.random() ** 1.3 * 1.3 * u, -.08 + R.uniform(-.1, .1), R.uniform(.08, .16) * (1, 1.35, 3)[far], rgb(c[int(R.random() < (.55 if x > 1 else .12))]) * R.uniform(.7, 1.12), 4, sy=.85)
    return m


def bar(far):      # a little bar let into the rock at a bend: a white front with two arches, a striped awning, three tables under parasols, lemons in pots
    m = M(70); W = 5.; f = AX[0]; n = (12, 8, 6)[far]; m.box(0, -2, 5.2, 2 * W, 2.0, 11, '#b3a68d'); m.box(0, 0, 8.0, 2 * W, 4.3, 5.4, '#f5efe2'); m.box(0, 4.3, 8.0, 2 * W + .3, .35, 5.7, '#e2d6bd'); m.box(-1.6, 4.65, 8.6, 5.2, 2.7, 4, '#eec9a6'); m.box(-1.6, 7.35, 8.6, 5.5, .25, 4.3, '#e2d6bd')
    for x in (-3.1, .2): q = np.array([x, 0, 5.3]); face(m, q, f, 1.9, 2.3, '#4a3a2c', .03); m.lathe(x, 2.3, 5.27, [(.95, 0), (.001, .02)], n, '#4a3a2c', axis=(0, 0, -1)); far < 2 and face(m, q, f, 1.3, 2.3, '#e3b56a', .06)
    face(m, np.array([3.4, 1.0, 5.3]), f, 1.9, 1.5, '#2f6a7a', .03); face(m, np.array([3.4, 1.05, 5.3]), f, .95, 1.4, '#e3b56a', .06)
    for x in (-3.1, -.1): face(m, np.array([x, 5.4, 6.6]), f, 1.2, 1.5, '#2f6a7a', .03); face(m, np.array([x, 5.45, 6.6]), f, .6, 1.4, '#3a4044', .06)
    k = 14
    for i in range(k): a, b = -W + 2 * W * i / k, -W + 2 * W * (i + 1) / k; c = ('#f4ecd8', '#2f78b8')[i % 2]; m.quad((b, 2.75, 3.5), (a, 2.75, 3.5), (a, 3.5, 5.3), (b, 3.5, 5.3), c, both=True); m.quad((b, 2.45, 3.49), (a, 2.45, 3.49), (a, 2.75, 3.5), (b, 2.75, 3.5), c, both=True)
    for i, (x, z) in enumerate(((-3.3, 1.7), (0, 2.0), (3.2, 1.6))):
        m.lathe(x, 0, z, [(.24, 0), (.05, .06), (.045, .72), (.42, .73), (.42, .77), (.001, .775)], n, '#e9e4d6'); m.rod((x, .7, z), (x, 2.5, z), .03, .03, 5, '#efe9dc')
        for j in range(8): a, b = 6.2832 * j / 8, 6.2832 * (j + 1) / 8; m.quad((x + 1.35 * math.cos(b), 2.2, z + 1.35 * math.sin(b)), (x + 1.35 * math.cos(a), 2.2, z + 1.35 * math.sin(a)), (x + .01 * math.cos(a), 2.75, z + .01 * math.sin(a)), (x + .01 * math.cos(b), 2.75, z + .01 * math.sin(b)), ('#e8873a', '#f3e8d2', '#e3c04a')[i] if j % 2 else '#f3e8d2', both=True)
        for s in (-1, 1): m.box(x + s * .85, .42, z, .42, .05, .42, '#2f78b8'); m.box(x + s * 1.05, .45, z, .05, .45, .42, '#2f78b8'); far < 2 and [m.box(x + s * .85 + u, 0, z + w_, .04, .43, .04, '#2f5a7a') for u in (-.18, .18) for w_ in (-.18, .18)]
    for x in (-4.6, 4.6): m.lathe(x, 0, .9, [(.26, 0), (.38, .55), (.42, .6)], n, '#b8694a'); m.rod((x, .5, .9), (x, 1.35, .9), .04, .03, 5, WOOD); R = np.random.default_rng(int(x + 9)); [m.ball(x + R.uniform(-.4, .4), 1.7 + R.uniform(-.35, .4), .9 + R.uniform(-.4, .4), R.uniform(.16, .28) * (1, 1.5, 2)[far], rgb(LEAF[j % 4]) * R.uniform(.85, 1.15), 5) for j in range((40, 14, 6)[far])]; [m.ball(x + .45 * math.cos(j * 2.1), 1.5 + .09 * j, .9 + .45 * math.sin(j * 2.1), .09, LEMON, 5) for j in range((8, 5, 0)[far])]
    return m
BAR = [[-3.3 + .8, 0, 1.7, 270, 'c'], [-3.3 - .8, 0, 1.7, 90, 'c'], [.8, 0, 2.0, 270, 'c'], [-.8, 0, 2.0, 90, 'c'], [4.0, 0, 1.6, 270, 'c'], [-1.7, 0, 3.0, 20, 's'], [1.5, 0, .9, 0, 's'], [2.1, 0, .95, 340, 's']]


def tavoli(far):      # one café table on a narrow pavement, a chair at each end, glasses and a lemon on it
    m = M(80); n = (12, 7, 5)[far]; m.lathe(0, 0, 0, [(.22, 0), (.05, .05), (.04, .71), (.36, .72), (.36, .76), (.001, .765)], n, '#e9e4d6'); m.lathe(.12, .76, .05, [(.035, 0), (.045, .14)], 6, '#e0a83a'); m.lathe(-.14, .76, -.06, [(.035, 0), (.045, .14)], 6, '#c8552a'); m.ball(0, .80, .15, .05, LEMON, 6)
    for s in (-1, 1): m.box(s * .72, .42, 0, .40, .05, .40, '#8a5a34'); m.box(s * .90, .45, 0, .05, .45, .40, '#8a5a34'); [m.box(s * .72 + u, 0, w, .04, .43, .04, '#5e3e26') for u in (-.17, .17) for w in (-.17, .17)]
    return m
TAV = [[.68, 0, 0, 270, 'c'], [-.68, 0, 0, 90, 'c']]


def edicola(far):      # a roadside shrine: a white niche with a painted-tile Madonna, a small tiled roof, candles, flowers in jars
    m = M(90); R = np.random.default_rng(4); f = AX[0]; m.box(0, -1, .5, 2.2, 4.2, 1.0, '#f6f1e4'); m.box(0, 1.0, -.12, 2.0, .14, .5, '#e2d6bd'); m.box(0, -1, -.05, 1.9, 2.0, .3, '#efe6d3'); pitched(m, 0, 3.2, .5, 2.7, 1.6, .6, TILE[0]); far < 2 and face(m, np.array([0, 1.25, 0]), f, 1.36, 1.5, '#e3c04a', .01)
    for i in range(6):
        for j in range(6): x, y = -.5 + i * .2, 1.35 + j * .2; d = math.hypot((x) * 1.5, y - 1.8); face(m, np.array([x, y - .0, 0]), f, .19, .19, '#2f5fa0' if d < .42 else '#cfe0ea' if d < .62 else ('#8fb4d0', '#a8c6da')[(i + j) % 2], .03)
    m.lathe(0, 2.06, -.035, [(.11, 0), (.001, .01)], 10, '#d9a884', axis=(0, 0, -1)); m.lathe(0, 2.06, -.032, [(.20, 0), (.001, .001)], 12, '#e8c04a', axis=(0, 0, -1))
    for i in range(7): x = -.8 + i * .27; m.lathe(x, 1.14, -.2, [(.035, 0), (.035, .10 + .05 * (i % 3))], 6, '#c8322b' if i % 2 else '#f6f1e4'); m.ball(x, 1.30 + .05 * (i % 3), -.2, .025, '#ffd873', 5)
    for x in (-.75, .75): m.lathe(x, 0, -.45, [(.13, 0), (.19, .25), (.13, .4)], 8, '#2f78b8'); [m.ball(x + R.uniform(-.24, .24), .52 + R.uniform(-.08, .3), -.45 + R.uniform(-.2, .2), R.uniform(.06, .11) * (1, 1.2, 2.5)[far], ['#d8486a', '#f4efe6', '#e8c62e', '#4d6b31'][j % 4], 5) for j in range((34, 24, 5)[far])]
    return m


def ringhiera(far):      # 6 m of the sea front's rail: white stone posts, two iron bars between them, slats
    m = M(95); W = 3.0; m.box(0, -2.2, 0, 2 * W, 2.35, .42, '#d9ceb8')
    for x in (-W + .01, 0): m.box(x, .1, 0, .34, 1.0, .34, '#f3ead6'); m.box(x, 1.1, 0, .44, .10, .44, '#e6dac0')
    for y in (.32, 1.0): m.box(0, y, 0, 2 * W, .05, .05, '#2f5a7a')
    for i in range((40, 20, 0)[far]): m.box(-W + 2 * W * (i + .5) / (40, 20, 1)[far], .32, 0, .03 if not far else .05, .7, .03, '#2f5a7a')
    return m


def muro(far, seed=3):      # 6 m of a garden wall on the way into Ravello: old stone under a coping, lemon boughs and flowers over it
    m = M(97); R = np.random.default_rng(seed); W = 3.02; m.box(0, -2.5, .22, 2 * W, 4.7, .44, '#8f826b'); f = AX[0]
    for s, z in ((AX[0], 0.), (AX[2], .46)): far < 2 and rough(m, -W, W, -1.2, 2.18, z, seed + int(z * 9), s, .32 * (1, 1.8)[far], .66 * (1, 1.8)[far], .0)
    m.box(0, 2.2, .22, 2 * W, .13, .62, '#cbbfa7')
    for i in range((190, 120, 14)[far]):
        x = R.uniform(-W, W); u = .5 + .5 * math.sin(x * 1.05 + 1); t = R.random() ** 1.4
        if u > .35: m.ball(x, 2.62 - 1.35 * t * u + R.uniform(-.1, .3), .16 - .32 * min(1, t * 3) + R.uniform(-.12, .3), R.uniform(.11, .22) * (1, 1.25, 3)[far], rgb(LEAF[R.integers(4)] if x < .3 or R.random() < .3 else ['#c22a72', '#d8488a', '#a8205e'][R.integers(3)]) * R.uniform(.75, 1.15), 4, sy=.8)
    for i in range((14, 6, 0)[far]): x = R.uniform(-W, 0); m.ball(x, 2.35 + R.uniform(-.5, .25), -.22, .09, LEMON, 6, sy=1.2)
    return m


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); q = V[I] * SCALE; assert np.abs(q).max() < 32700; return {'position': b64((np.round(q / 3) * 3).astype('<i2')), 'normal': b64((np.round(N[I] * 8) * 15).astype('i1')), 'color': b64(np.clip(np.round(C[I] / 5) * 5, 0, 255).astype('u1')), 'triangles': len(I) // 3}


KIT = {'am_torre': torre, 'am_monazzeni_boathouse': monazzeni, 'am_trampolino_pier': trampolino, 'am_lido_beach': lido, 'am_limoni_stall': limoni, 'am_ceramiche': ceramiche, 'am_pergola': pergola, 'am_chiesa': chiesa, 'am_rufolo': rufolo, 'am_gig_boat': gig, 'am_sposi': sposi, 'am_villa': villa, 'am_villa_blu': lambda l: villa(l, ('#f7f3ea', '#eef0ee'), True, False, 2), 'am_villa_rosa': lambda l: villa(l, ('#e7b6a0', '#f0d2b4'), False, True, 5), 'am_villa_terra': lambda l: villa(l, ('#dd9a78', '#f3ead8'), False, True, 7), 'am_pino_tree': pino, 'am_bandiere': bandiere, 'am_bouganville': bouganville, 'am_fascia': fascia, 'am_bar': bar, 'am_tavoli': tavoli, 'am_edicola': edicola, 'am_ringhiera': ringhiera, 'am_muro': muro}
PEOPLE = {'am_bar': BAR, 'am_tavoli': TAV}
if __name__ == '__main__':
    import gzip; A = {}
    for k, f in KIT.items():
        for l, tail in ((0, ''), (1, '-lod1'), (2, '-lod2')): A[k + tail] = {**pack(f(l)), **({'people': PEOPLE[k]} if k in PEOPLE else {})}
    p = os.path.join(ROOT, 'models/amalfi/costiera.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': SCALE, 'note': 'The Amalfi Coast: towers, the fjord’s houses, lemons, ceramics, Ravello’s garden (tools/amalfi/kit.py)', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'KB,', len(gzip.compress(open(p, 'rb').read(), 6, mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items()})
