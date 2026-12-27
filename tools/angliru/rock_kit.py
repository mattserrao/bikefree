#!/usr/bin/env python3
"""[angliru treatment, 26 Dec 2026] The Angliru's limestone, sculpted: towers beside the upper road, each a great spire with smaller ones pressed to it, fluted by the rain; El Aviru, a fin of rock across the road with a gate one rides through; the wall over the end of the Cueña where the goats stand on their ledges.
The fields are cut as Sa Calobra's (tools/sacalobra/rock_kit.py: solid, comb).      python3 tools/angliru/rock_kit.py      → models/angliru/rock.bin.gz, goats.json (after ground.py; the scene's sculptedRock)"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from angliru import plan as P, way as W
from paine.ground import noise
import sacalobra.rock_kit as SC
import vik.rock_kit as V
S, comb = SC.S, SC.comb; OUT = os.path.join(W.ROOT, 'models/angliru/rock.bin.gz'); SKIN = '_vrachoskarst'
V.ll = lambda x, y: (W.LA + y / W.K, W.LO + x / W.KX)      # (its File places a rock by metres east and north of the route's middle)
rgb = SC.rgb; CREAM, GREY, SHADE, RUST, INK, PLANT = map(rgb, ('#e6e0d0', '#bdb9ae', '#8f8b80', '#c0a585', '#6d6a63', '#7d8446'))


def paint(e, u, n, m, seed, foot):
    """pale where the sun has bleached it, grey faces, a little rust under the overhangs, thin dark runs of water, turf where it lies flat"""
    q = e * .8 + n * .6; t1, t2, t3 = noise(e, u + n, 23, seed), noise(q, u * .2, 5, seed + 1), noise(e + n, u * 3, 9, seed + 2); C = GREY + (CREAM - GREY) * np.clip(.55 + .9 * t1 + .35 * t2, 0, 1)[:, None]
    C = C + (RUST - C) * (S(-.05, -.5, m[:, 1]) * .40 + S(.22, .46, t3) * .14)[:, None]; C = C + (INK - C) * (S(.22, .44, t2) * S(.55, .15, np.abs(m[:, 1])) * .40)[:, None]; C = C + (SHADE - C) * (S(foot + 1.4, foot, u) * .35)[:, None]
    return C + (PLANT - C) * (S(.78, .93, m[:, 1]) * S(-.1, .25, t3 + .1) * .8)[:, None]
SC.paint = paint


def tower(F, name, m, right, R, H, seed, n):
    """a great spire, smaller ones round it, all leaning a little together; level beds run through them and their feet have grown into one"""
    x, z = W.plan(m, right); a = np.arange(0, 6.28, .5); g = float(np.min(W.ground(x + R * np.cos(a), z + R * np.sin(a)))); y0 = min(g, float(W.ground(x, z))); G = np.random.default_rng(seed); lx, lz = G.uniform(-.09, .09, 2); Q = [(0, 0, 1., .60)]
    for i in range(n): t = 6.283 * (i + G.uniform(-.25, .25)) / n + seed; k = G.uniform(.42, .80); Q.append((math.cos(t) * R * G.uniform(.55, .85), math.sin(t) * R * G.uniform(.55, .85), k, G.uniform(.30, .46)))
    side = 1 if right > 0 else -1; hx, hz = W.FX[W.idx(m)], W.FZ[W.idx(m)]
    def f(X, Y, Z):
        D = np.full(X.shape, 99.)
        for px, pz, k, w in Q:
            h = H * k; t = np.clip(Y / h, -.3, 1.4); r = R * w * (1.02 - .50 * np.clip(t, 0, 1) ** 1.25) * np.sqrt(np.clip(1 - np.clip((t - .80) / .24, 0, 1) ** 2, 0, 1)) + .20 * R * S(.25, 0, t) - 9. * np.maximum(t - 1.03, 0); d = np.hypot(X - px - lx * Y, Z - pz - lz * Y) - r; b = np.clip(.5 + .5 * (D - d) / 1.6, 0, 1); D = D * (1 - b) + d * b - 1.6 * b * (1 - b)
        an = np.arctan2(Z, X) * R; D = D - comb(an, Y, seed, .34 + .012 * H) * S(1.15, .8, Y / H) * S(-2, 2, Y); r_ = W.near(X + x, Z + z)[0]; return np.maximum(D, 5.4 + .4 * S(3, 0, Y) - r_)      # (never nearer to the road's middle than 5.4 m)
    SC.solid(F, name, x, z, y0, f, ((-R * 1.75, R * 1.75), (-4.5, H * 1.1), (-R * 1.75, R * 1.75)), (.55, 1.15, 2.5), seed, skin=SKIN)


def gate(F):
    """El Aviru: the fin comes out of the hill on the right, passes over the road and stands on the slope to the left on a pillar of its own"""
    m0 = P.GATE; x, z = W.plan(m0, 2.); y0 = W.ele(m0); hl = 1 if W.hill(m0) == 'right' else -1
    def f(X, Y, Z):
        r, m, side, road = W.near(X + x, Z + z); u, d, y = m - m0, r * side * hl, Y + y0 - road; lean = u - .10 * y - 1.2 * noise(y, d, 16, 5); thick = 5.4 - .13 * np.maximum(y, 0) + 1.1 * noise(d, y, 13, 6); D = np.abs(lean) - thick
        top = 12.6 + .52 * np.clip(d + 6, -4, 30) - .10 * np.maximum(-d - 6, 0) ** 1.6 + 2.2 * noise(d, d * 0, 13, 7) + .7 * noise(d, u, 5, 8); D = np.maximum(D, (y - top) * .7); D = np.maximum(D, -d - 14.5 + .42 * np.maximum(y, 0) + 1.4 * noise(y, u, 9, 9)); D = np.maximum(D, d - 27)      # (low on its own pillar, higher and higher towards the hill)
        dd = d - .16 * np.maximum(y - 2, 0) - .5 * noise(y, y * 0, 7, 10); w = 4.95 - .10 * np.maximum(y, 0); hole = np.where(y < 4.2, np.abs(dd) - w, np.hypot(dd, (y - 4.2) * .86) - w + .10 * (y - 4.2)); hole = np.minimum(hole, np.maximum(np.abs(d) - 4.6, y - 5.4)); return np.maximum(D - comb(d + u, y, 11, .55) * S(.5, 3, y) * S(0, 2.5, top - y), -hole + .25 * comb(u * 1.3, y, 12, .5))
    SC.solid(F, 'aviru', x, z, y0, f, ((-31, 31), (-13, 27), (-31, 31)), (.62, 1.25, 2.6), 13, skin=SKIN)


WALL, LEDGE, STEP = P.WALL, 1.5, 3.7
def goatwall(F):
    """the hill's foot in steps of rock: ledge over ledge, broken by clefts; it begins and ends in the grass"""
    a, b = WALL; mid, half = (a + b) / 2, (b - a) / 2; cx, cz = W.plan(mid, 16); y0 = W.ele(mid); H = 17.
    def f(X, Y, Z):
        r, m, side, road = W.near(X + cx, Z + cz); u, d, y = m - mid, r * side, Y + y0 - road; k = np.clip(1 - (np.abs(u + 4 * noise(y, u * 0, 11, 3)) / half) ** 4, 0, 1); face = 5.5 + LEDGE * np.floor(np.maximum(y - .6, 0) / STEP) + 1.6 * noise(u, y * 0, 22, 4) + 4.5 * (1 - k); g = W.ground(X + cx, Z + cz) - road
        top = np.minimum(H * k ** .5 + 2.5 * noise(u, d, 14, 5), g + 1.5 + 2.2 * S(12, 6, d)); D = np.where(d > 1, face - d - np.clip(comb(u, y, 21, .55), -.8, .8), 5.); return np.maximum.reduce([D, y - top, d - face - 13, np.abs(u) - half + 1.2 * noise(y, d, 6, 6)])
    ex = max(abs(W.plan(q, s)[0] - cx) for q in (a, mid, b) for s in (3, 34)) + 3; ez = max(abs(W.plan(q, s)[1] - cz) for q in (a, mid, b) for s in (3, 34)) + 3; lo = W.ele(a) - y0 - 2; hi = W.ele(b) - y0 + H + 3
    SC.solid(F, 'cabres', cx, cz, y0, f, ((-ex, ex), (lo, hi), (-ez, ez)), (.8, 1.6, 3.4), 23, skin=SKIN); goats(lambda m, d, y: f(np.array([W.plan(q, e)[0] for q, e in zip(m, d)]) - cx, W.ele(mid) * 0 + y - y0, np.array([W.plan(q, e)[1] for q, e in zip(m, d)]) - cz))


def goats(inside):
    """where the goats stand on the ledges and each one's way down: (metre, metres right of the road, height over the sea)"""
    G = np.random.default_rng(9); out = []; tries = 0; a, b = WALL
    while len(out) < 34 and tries < 6000:
        tries += 1; k0 = int(G.choice([1, 2, 3, 4], p=[.2, .3, .3, .2])); m0 = m = G.uniform(a + 26, b - 40); path = []
        for k in range(k0, 0, -1):
            d = 5.5 + LEDGE * (k - .35) + 1.0; m -= G.uniform(.6, 2.2); q = W.ele(m) + STEP * k + 3.2 - .06 * np.arange(110); i = np.nonzero(inside(np.full(110, m), np.full(110, d), q) <= 0)[0]
            if not len(i): break
            path.append([round(m, 1), round(d, 2), round(float(q[i[0]]) + .02, 2)])
        if len(path) < k0 or any(math.hypot(path[0][0] - q[0][0], (path[0][2] - q[0][2]) * .5) < 1.5 for q in out): continue
        path.append([round(m - 1.6, 1), 3.0, round(W.ele(m - 1.6) + .03, 2)]); out.append(path)
    out.sort(key=lambda p: p[0][0]); json.dump(out, open(os.path.join(W.ROOT, 'tools/angliru/goats.json'), 'w'), separators=(',', ':')); print('goats', len(out), 'tries', tries)


if __name__ == '__main__':
    F = V.File(); [tower(F, *q) for q in P.TOWERS]; gate(F); goatwall(F); F.save(OUT)
