#!/usr/bin/env python3
"""[fidelity budget, 30 Dec 2026] The gardens below St Paul's, a street kit (helpers: tools/london/kit.py; placed by tools/london/garden.py): the ride passes them at km 4.1-4.3 on its left and at km 8.06-8.31 on its right, where a bare dark slope lay between the pavement's lawn and the cathedral.
  lg_garden three lawns, one over the other between walls of pale stone, a broad flight of steps up their middle to the south door, clipped trees, hedges, beds, two fountains, lamps: x and z in metres from the foot of the steps (x east, z south), y above the sea
  python3 tools/london/garden_kit.py      → models/london/garden.json"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import london.kit as L
from london.kit import M, P, keep, light, lx
L.ASSETS.clear(); L.REACH.clear(); L.FOOT.clear(); L.GLOW.clear()
WALL, COPE, PAVE, STEP = '#aaa190', '#c9c1af', '#b9b09e', '#c4bcaa'; TURF, TURF2, HEDGE, LEAF, LEAF2 = '#5f8240', '#6b8d47', '#35532c', '#456a35', '#55793c'
BLOOM = ('#c8465a', '#e8c24a', '#f0ece2', '#8a5ab0', '#e0803c'); WATER = '#7fb4bc'
# the terraces from below: top, front (z), back (z), west, east; the last one is the churchyard's stone. The slope under them lies at 5.2 to 6.4 m
T = [(6.9, 0, -44, -152, 60), (9.9, -44, -88, -118, 58), (13.1, -88, -134, -100, 56), (16.35, -134, -190, -106, 108)]
RISE = 2.3      # (each lawn leans towards the road: level ones lay above a rider's eye, and only their walls showed)
PATH = [(47, 4.62), (40, 4.74), (30, 5.02), (20, 5.24), (12, 5.36), (6.5, 5.4)]      # the walk from the pavement: metres south of the steps, the ground's height there
HALF = 8.0      # half the steps' width


def rail(m, x0, x1, y, z, far, side=0):      # a parapet along x (or, side, along z at x = z's place)
    B = (lambda a, b, y0, y1, w, c: lx(m, z - w, z + w, y0, y1, a, b, c)) if side else (lambda a, b, y0, y1, w, c: lx(m, a, b, y0, y1, z - w, z + w, c))
    B(x0, x1, y, y + .84, .13, WALL); B(x0, x1, y + .84, y + 1.02, .24, COPE); n = max(1, round((x1 - x0) / 7))      # (solid: balusters are thinner than a pixel from the road, and flicker)
    for i in range(n + 1): p = x0 + (x1 - x0) * i / n; B(max(x0, p - .32), min(x1, p + .32), y, y + 1.2, .3, COPE)


def flat(m, x0, x1, z0, z1, y, col): m.quad((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0), col)      # (looks up)


def clipped(m, x, y, z, k, far, kind):
    m.lathe(x, y, z, [(.16 * k, 0), (.12 * k, 1.9 * k)], 5, '#5a4a38')
    if kind: m.lathe(x, y + 1.2 * k, z, [(1.5 * k, 0), (1.62 * k, .5 * k), (1.1 * k, 2.4 * k), (.5 * k, 4.2 * k), (.05, 5.2 * k)], 9 if not far else 6, LEAF if (int(x) + int(z)) % 2 else LEAF2)
    else: m.ball(x, y + 3.4 * k, z, 1.9 * k, LEAF2 if (int(x) + int(z)) % 2 else LEAF, 10 if not far else 7, sy=.92)


def lamp(m, x, y, z): m.lathe(x, y, z, [(.26, 0), (.2, .4), (.08, .9), (.07, 3.6)], 6, '#1d2023'); m.ball(x, y + 3.9, z, .34, '#fff0cf', 8, 1)


def garden(far):
    m = M(31); prev = 5.0
    for i, (y, zf, zb, w, e) in enumerate(T):
        stone = i == 3; low = prev - (3.0 if i == 0 else .4)
        # ---- its walls: the front on either side of the steps, the flanks down to the slope, the back where the next one is narrower
        for a, b in ((w, -HALF - 1.2), (HALF + 1.2, e)):
            lx(m, a, b, low, y - .02, zf - .5, zf, WALL); lx(m, a, b, y - .5, y - .02, zf, zf + .16, COPE); rail(m, a, b, y, zf - .25, far)
            if not far: [lx(m, x - .5, x + .5, low, y - .5, zf, zf + .14, '#b3aa99') for x in np.arange(a + 5, b - 3, 10)]; [lx(m, a, b, q, q + .05, zf, zf + .03, '#938a79') for q in np.arange(prev + .7, y - .6, .7)]
        for x in (w, e): lx(m, x - .3, x + .3, 2.0, y - .02, zb, zf, WALL); rail(m, zb, zf, y, x, far, side=1)
        lx(m, w, e, 2.0, y - .04, zb - .3, zb, WALL)
        # ---- its floor: a walk behind the balustrade and up the middle, lawns either side
        flat(m, w, e, zb, zf, y, PAVE)
        if stone:
            for s in (-1, 1):
                for k in range(4): x = s * (20 + 22 * k); clipped(m, x, y, zf - 14, 1.15, far, 0); lx(m, x - 1.6, x + 1.6, y, y + .5, zf - 15.6, zf - 12.4, COPE); flat(m, x - 1.35, x + 1.35, zf - 15.35, zf - 12.65, y + .52, HEDGE)
                [lamp(m, s * (31 + 22 * k), y, zf - 8) for k in range(3)]
        else:
            for a, b in ((w + 3.4, -HALF - 5), (HALF + 5, e - 3.4)):
                z0, z1 = zb + 4.6, zf - 5.4; Y = lambda z: y + .06 + RISE * (z1 - z) / (z1 - z0); C0, C1 = (TURF, TURF2) if i % 2 else (TURF2, TURF)
                k = 6; [m.quad((a, Y(q0), q0), (a, Y(q1), q1), (b, Y(q1), q1), (b, Y(q0), q0), C1 if j % 2 else C0) for j in range(k) for q0, q1 in ((z0 + (z1 - z0) * j / k, z0 + (z1 - z0) * (j + 1) / k),)]      # (mown in stripes)
                for x in (a, b): m.quad((x, y, z1), (x, y, z0), (x, Y(z0), z0), (x, Y(z1), z1), COPE, both=True)
                m.quad((a, y, z0), (b, y, z0), (b, Y(z0), z0), (a, Y(z0), z0), COPE, both=True); lx(m, a - .2, b + .2, y, y + .16, z1, z1 + .3, COPE)
                n = max(2, round((b - a) / 11.5)); lay = lambda x0, x1, za, zb_, up, c: (m.quad((x0, Y(za) + up, za), (x0, Y(zb_) + up, zb_), (x1, Y(zb_) + up, zb_), (x1, Y(za) + up, za), c), m.quad((x0, Y(zb_), zb_), (x1, Y(zb_), zb_), (x1, Y(zb_) + up, zb_), (x0, Y(zb_) + up, zb_), c))
                for k in range(n + 1): x = a + 2.4 + (b - a - 4.8) * k / n; clipped(m, x, Y(z1 - 2.4) - .1, z1 - 2.4, .8, far, 1); clipped(m, x, Y(z0 + 2.6) - .1, z0 + 2.6, 1.05, far, 0)
                lay(a + .6, b - .6, z0 + .3, z0 + 1.5, 1.2, HEDGE); c = (a + b) / 2
                # flowers: long low swathes, one colour each; on the middle lawn a fountain between them
                R = np.random.default_rng(i * 7 + int(c) + 900); wide = b - a > 26 and i == 1; parts = [(a + 5, c - 10.5), (c + 10.5, b - 5)] if wide else [(a + 5, b - 5)]
                for p, q in parts:
                    for r, (za, col) in enumerate(((z0 + 9.5, BLOOM[(i * 2) % 5]), (z0 + 14.5, BLOOM[(i * 2 + 1) % 5]), (z0 + 19.5, BLOOM[(i * 2 + 3) % 5]))):
                        lay(p, q, za, za + 2.7, .16, '#3f5c30'); st = 1.7 if not far else 3.4
                        for x in np.arange(p + .5, q - .3, st):
                            for v in ((.8, 1.9) if not far else (1.3,)): g = R.uniform(.55, .78) * (1 if not far else 1.9); m.ball(x + R.uniform(-.25, .25), Y(za + v) + .22 + g * .3, za + v + R.uniform(-.2, .2), g, col if R.uniform() > .12 else BLOOM[2], 5 if not far else 4, sy=.62)
                if wide:
                    mid = (z0 + z1) / 2; top = Y(z0 + 9); m.lathe(c, y, mid, [(8.2, 0), (8.2, top - y + .5), (7.5, top - y + .52), (7.4, top - y + .3)], 28 if not far else 14, COPE); m.lathe(c, top + .34, mid, [(7.4, 0), (.02, .02)], 28 if not far else 14, WATER, .22, .8)
                    m.lathe(c, top + .3, mid, [(.5, 0), (.35, 1.5), (2.2, 2.1), (2.3, 2.25), (.1, 2.2)], 14, COPE); m.lathe(c, top + 2.4, mid, [(.4, 0), (.28, 2.4), (.6, 3.9), (.05, 4.5)], 8, '#e4f2f2', .42)
                    for q in range(10 if not far else 0): t = q * .6283; [m.rod((c + math.cos(t) * r0, top + h0, mid + math.sin(t) * r0), (c + math.cos(t) * r1, top + h1, mid + math.sin(t) * r1), .1, .14, 4, '#dfeff0') for r0, h0, r1, h1 in ((2.2, 2.4, 3.6, 2.9), (3.6, 2.9, 4.9, 2.0), (4.9, 2.0, 5.6, .4))]
            for s in (-1, 1): lamp(m, s * (HALF + 2.6), y, zf - 3.4); lamp(m, s * (HALF + 2.6), y, zb + 6.5)
        # ---- the steps up to it, before the wall, between low cheeks
        n = max(1, round((y - prev) / .165)) if i else 14; d = .5; base = prev if i else 5.35; h = (y - base) / n; z0 = zf + n * d
        for k in range(n if not far else (n + 1) // 2): kk = 1 if not far else 2; lx(m, -HALF, HALF, base - .6, base + h * (k + 1) * kk, zf, z0 - d * k * kk, STEP if k % 2 else '#bab29f')
        for s in (-1, 1):
            x = s * (HALF + .6); m.quad(*[(x + s * .6, *q) for q in ((base - .8, z0 + 1), (base + .9, z0 + 1), (y + 1.1, zf - .6), (base - .8, zf - .6))], WALL, both=True); m.quad(*[(x - s * .6, *q) for q in ((base - .8, z0 + 1), (base + .9, z0 + 1), (y + 1.1, zf - .6), (base - .8, zf - .6))], WALL, both=True)
            m.quad((x - .7, base + .92, z0 + 1), (x + .7, base + .92, z0 + 1), (x + .7, y + 1.12, zf - .6), (x - .7, y + 1.12, zf - .6), COPE, both=True); lx(m, x - .9, x + .9, base - .8, base + 1.5, z0 + .6, z0 + 2.2, COPE); m.ball(x, base + 2.0, z0 + 1.4, .62, COPE, 8)
        prev = y
    for (za, ya), (zb, yb) in zip(PATH, PATH[1:]): m.quad((-5, yb + .14, zb), (-5, ya + .14, za), (5, ya + .14, za), (5, yb + .14, zb), PAVE); [m.quad((s * 5, ya - .5, za), (s * 5, yb - .5, zb), (s * 5, yb + .14, zb), (s * 5, ya + .14, za), COPE, both=True) for s in (-1, 1)]
    for s in (-1, 1): [lamp(m, s * 5.8, next(p[1] for p in PATH if p[0] <= z) - .1, z) for z in (16, 30)]
    # after dark: lamps at the foot of every wall, brighter up the middle
    light(m, lambda x, y, z: .17 + .22 * max(0, 1 - min(abs(abs(x) - 9), 16) / 16), 0, '#ffd9a0', .16, 20)
    return m


def main():
    keep('lg_garden', garden, 1500, [60, '#ffdcae', .55]); out = P('models/london/garden.json')
    json.dump({'format': 'street-kit-2', 'note': "London, the gardens below St Paul's: tools/london/garden_kit.py", 'assets': L.ASSETS, 'glow': L.GLOW, 'reach': L.REACH, 'foot': L.FOOT}, open(out, 'w'), separators=(',', ':'))
    from pack_kit import pack; pack(out); print(os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main()
