#!/usr/bin/env python3
"""Sleepy Hollow's own models, in numpy, three levels each: the open plank bridge, the white stone church. y up, front −z. [sleepy hollow, 28 Dec 2026]
  python3 tools/sleepyhollow/kit.py      → models/sleepyhollow/hollow.json"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, q) for q in ('tools', 'tools/falls', 'tools/pghoakland', 'tools/linncove')]
from pittsburgh_kit import M
import importlib.util
_s = importlib.util.spec_from_file_location('lc_kit', os.path.join(ROOT, 'tools/linncove/kit.py')); lc = importlib.util.module_from_spec(_s); _s.loader.exec_module(lc)
PLANK, PLANKD, BEAM, STONE, STONED, WALL, WALLD, SHAKE, TRIM, LIT = '#a08c70', '#85735a', '#6e5c46', '#8f8b84', '#6b6862', '#e4dfd0', '#c9c2b0', '#5c5348', '#f1ede0', '#ffc46a'
LONG, WIDE = 24.0, 6.4      # the bridge: its deck is what is ridden on (scene road.floorM leaves the road out)


def bridge(far):
    m = M(7); n = (80, 40, 1)[far]; w = LONG / n
    for i in range(n): k = lc.R01(i); m.box(0, -.12 + .012 * (k - .5) * (far == 0), -LONG / 2 + w * (i + .5), WIDE + .25 * (k - .5) * (far == 0), .12, w * (.955 if far < 2 else 1), lc.hue(PLANK, PLANKD, k))
    for z in (-1, 1):      # a stretch of split logs laid across the soft ground at both ends, where the earth road is left out; its last ones dip under the road
        for i in range(26 if far == 0 else 13 if far == 1 else 2): L_ = 7.8; c = (26 if far == 0 else 13 if far == 1 else 2); d = L_ / c; k = lc.R01(i + 40); m.box(.05 * (k - .5), -.42, z * (LONG / 2 + d * (i + .5)), WIDE + .5 * k, .40 - .012 * k * (far == 0) - .05 * max(0, (i + .5) / c - .62), d * .97, lc.hue('#8a6a48', '#6a5038', k))
    for x in (-2.7, -.9, .9, 2.7): m.box(x, -.52, 0, .28, .40, LONG - .4, BEAM)
    for x in (-1, 1):
        N = 9
        for i in range(N): z = -LONG / 2 + .5 + (LONG - 1) * i / (N - 1); m.box(x * (WIDE / 2 + .02), -.5, z, .20, 1.72, .20, BEAM, yaw=.04 * (lc.R01(i + 3) - .5)); m.rod((x * (WIDE / 2 + .75), -.5, z), (x * (WIDE / 2 + .08), .75, z), .06, .05, 5, BEAM) if i % 2 and far < 2 else None
        for y, h in ((1.02, .15), (.52, .13)): m.box(x * (WIDE / 2 - .10), y, 0, .09, h, LONG - .5, PLANK)
    R = np.random.default_rng(12)
    for z in (-1, 1):      # field stone at both banks, down into the brook's bed; a log lies on it under the planks
        o = z * (LONG / 2 - .9); m.box(0, -4.7, o, WIDE + .2, 3.95, 1.3, '#3a362f'); m.box(0, -.78, o, WIDE + .3, .26, 1.5, BEAM)
        for j in range(9 if far < 2 else 0):
            for x0, y0, wide, ax in ((0, 0, WIDE + .5, 0), (-WIDE / 2 - .1, 0, 1.5, 1), (WIDE / 2 + .1, 0, 1.5, 1)):
                x = -wide / 2
                while x < wide / 2 - .1: w = min(R.uniform(.5, 1.0), wide / 2 - x + .05); c = x + w / 2; m.box(*((c, -.80 - .43 * (j + 1), o - z * .72) if not ax else (x0, -.80 - .43 * (j + 1), o + c)), *((w * .97, .42, .34) if not ax else (.34, .42, w * .97)), lc.hue('#7c7466', '#575148', R.random()), yaw=R.uniform(-.05, .05)); x += w
    return m


def church(far):
    """rough white walls, a gambrel roof of shakes, an open eight-sided belfry with its vane at the west end; the door looks at −z"""
    m = M(9); W, L, H = 10.4, 16.5, 5.4; x, z = W / 2, L / 2; m.box(0, -2.5, 0, W + .5, 2.9, L + .5, STONE); m.box(0, 0, 0, W, H, L, WALL)
    P = [(-x - .45, H - .15), (-x * .60, H + 3.3), (0, H + 5.0), (x * .60, H + 3.3), (x + .45, H - .15)]
    for (a, b), (c, d) in zip(P, P[1:]): m.quad((a, b, z + .45), (c, d, z + .45), (c, d, -z - .45), (a, b, -z - .45), SHAKE, both=True)
    for s in (-1, 1):
        Q = [(-x, H), (-x * .60, H + 3.25), (0, H + 4.9), (x * .60, H + 3.25), (x, H)]
        for (a, b), (c, d) in zip(Q, Q[1:]): m.quad((a, H, s * z), (c, H, s * z), (c, d, s * z), (a, b, s * z), WALLD if far < 2 else WALL, both=True)
        for i in range(3):
            q = -z + L * (i + .8) / 3.4; m.box(s * (x + .02), 1.5, q, .10, 2.7, 1.5, LIT, glow=1); m.lathe(s * (x + .02), 4.2, q, [(.75, -.05), (.75, .05)], 14, LIT, glow=1, axis=(1, 0, 0)) if far < 2 else None
            if far == 0: [m.box(s * (x + .09), 1.5, q + d, .06, 3.2, .06, TRIM) for d in (-.75, -.25, .25, .75)]; [m.box(s * (x + .09), 1.5 + h, q, .06, .06, 1.5, TRIM) for h in (.0, .9, 1.8, 2.7)]
    for q in (-2.6, 2.6):      # the east end, which the chase rides towards: two tall windows and a round one
        m.box(q, 1.2, z + .03, 2.1, 3.7, .10, '#6a5c4a'); m.box(q, 1.4, z + .07, 1.7, 3.3, .10, LIT, glow=1); m.box(q, 1.4, z + .13, .10, 3.3, .05, '#5a4a38'); m.box(q, 3.0, z + .13, 1.7, .10, .05, '#5a4a38')
    m.lathe(0, H + 1.2, z + .02, [(1.15, -.05), (1.15, .06)], 16, '#6a5c4a', axis=(0, 0, 1)); m.lathe(0, H + 1.2, z + .06, [(.92, -.05), (.92, .06), (.01, .06)], 16, LIT, glow=1, axis=(0, 0, 1))
    m.box(0, 0, -z - .06, 2.0, 3.0, .14, '#5a2f22'); m.box(0, 3.0, -z - .06, 2.0, .7, .12, LIT, glow=1); m.box(0, 0, -z - 1.0, 3.2, .3, 2.0, STONE); y = H + 4.0; o = -z + 2.2
    m.box(0, y - .4, o, 2.5, 1.6, 2.5, WALL); s = 8
    for i in range(s): a = i / s * 6.2832; m.rod((math.cos(a) * 1.05, y + 1.2, o + math.sin(a) * 1.05), (math.cos(a) * 1.05, y + 3.0, o + math.sin(a) * 1.05), .09, .09, 5, TRIM)
    m.lathe(0, y + 1.1, o, [(1.3, 0), (1.3, .15)], s, TRIM); m.lathe(0, y + 2.95, o, [(1.5, 0), (1.35, .15), (.95, .9), (.45, 2.1), (.06, 3.4)], s, SHAKE); m.lathe(0, y + 1.9, o, [(.05, .55), (.24, .42), (.32, .1), (.46, -.12)], 10, '#7a6a3c'); m.rod((0, y + 6.2, o), (0, y + 7.6, o), .04, .03, 5, '#c9a24a'); m.box(0, y + 7.0, o, .05, .38, 1.1, '#c9a24a'); return m


def lit(m):
    """the lit panes of a model alone (what the app draws bright: <asset>-glow), a hair outside the wall they sit in"""
    k = [q[0] > 90 for q in m.K]; m.I[:] = [i for t in range(0, len(m.I), 3) for i in m.I[t:t + 3] if k[m.I[t]]]; m.V[:] = [(v[0] * 1.012, v[1], v[2]) for v in m.V]; u = sorted(set(m.I)); at = {q: i for i, q in enumerate(u)}
    for name in 'VNCK': L = getattr(m, name); L[:] = [L[q] for q in u]
    m.I[:] = [at[i] for i in m.I]; return m


KIT = {'sh_bridge': bridge, 'sh_church': church}
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.modules.pop('street_kit', None); import street_kit as K; E = K.EXTRA; A = {n: (lambda f: lambda far: f(min(1, far)))(E[n]) for n in ('tn_loco', 'tn_coach', 'tn_carriage')}; A.update({n + '-glow': (lambda f: lambda far: lit(f(1)))(E[n]) for n in ('tn_loco', 'tn_coach')}); lc.write('sleepyhollow/town.json', A, 'Sleepy Hollow about 1900: the evening train and a carriage — tools/sleepyhollow/town_kit.py')
    lc.write('sleepyhollow/hollow.json', KIT, 'Sleepy Hollow about 1900: the plank bridge, the old church — tools/sleepyhollow/kit.py')
