#!/usr/bin/env python3
"""[sacalobra treatment, 26 Dec 2026] Sa Calobra's great rock, sculpted: the two walls of the gap at km 2.24 (one leans over the road, one goes up in ledges for the goats), the horn inside the knot's loop, combs of fluted limestone beside the bare road, an arch of rock in the mouth of the cove.
Local axes: x east, y up, z south, metres; three grains each.      python3 tools/sacalobra/rock_kit.py      → models/sacalobra/rock.bin.gz (after ground.py; the scene's sculptedRock)"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from sacalobra import land, way as W
from sacalobra.ground import PATH, sampler
import vik.rock_kit as V
S = land.S; OUT = os.path.join(W.ROOT, 'models/sacalobra/rock.bin.gz'); GAP = land.GAP; LEDGE, STEP = 1.35, 2.1      # how far each bed of the right wall stands back from the one below: from the road, and at the end that faces the rider who comes
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
CREAM, GREY, SHADE, RUST, INK, PLANT = map(rgb, ('#ddd4bf', '#aaa598', '#827b6d', '#bd9a74', '#5b574f', '#76793f'))
V.ll = lambda x, y: (W.LA + y / W.K, W.LO + x / W.KX)      # (its File places a rock by metres east and north of the route's middle)
SKIN = '_wornrock'


def comb(q, y, seed, k=1.):
    """what rain does to bare limestone: narrow upright flutes with sharp ribs, broad buttresses, a few beds"""
    a = q / 2.3 + .7 * noise(q, y * .5, 13, seed); rib = 1 - (2 * np.abs((a % 1) - .5)) ** 1.15; b = q / 5.3 + noise(q, y * .5, 20, seed + 1); big = 1 - np.abs((b % 1) * 2 - 1) ** 2
    bed = ((y + 1.6 * noise(q, y * 0, 30, seed + 2)) / 4.6) % 1; return k * (1.05 * (rib - .5) + 1.0 * (big - .5) + 1.7 * noise(q, y * .6, 17, seed + 3) - 1.2 * S(.13, 0, bed) + .6 * noise(q, y * 1.5, 4.5, seed + 4))


def paint(e, u, n, m, seed, foot):
    """cream where the sun has bleached it, grey faces, rust under the overhangs, dark runs of water; tufts where it lies flat"""
    q = e * .8 + n * .6; t1, t2, t3 = noise(e, u + n, 23, seed), noise(q, u * .2, 5, seed + 1), noise(e + n, u * 3, 9, seed + 2); C = GREY + (CREAM - GREY) * np.clip(.62 + .9 * t1 + .35 * t2, 0, 1)[:, None]
    C = C + (RUST - C) * (S(-.05, -.5, m[:, 1]) * .55 + S(.18, .42, t3) * .22)[:, None]; C = C + (INK - C) * (S(.20, .42, t2) * S(.55, .15, np.abs(m[:, 1])) * .50)[:, None]; C = C + (SHADE - C) * (S(foot + 1.6, foot, u) * .5)[:, None]
    return C + (PLANT - C) * (S(.80, .94, m[:, 1]) * S(.0, .3, t3 + .1) * .75)[:, None]


def solid(F, name, x, z, y, field, box, cells, seed, foot=0., skin=SKIN, land=None):
    """a rock given as a field (under 0: inside) over metres east, up, south of (x, z) on the plan, y over the sea"""
    from skimage.measure import marching_cubes
    r = F.rock(name + skin, x, -z, y); (x0, x1), (y0, y1), (z0, z1) = box
    for c in cells:
        gx, gy, gz = np.arange(x0, x1 + c, c), np.arange(y0, y1 + c, c), np.arange(z0, z1 + c, c); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); D = field(X, Y, Z)
        for k in (0, -1): D[k] = np.maximum(D[k], .5); D[:, k] = np.maximum(D[:, k], .5); D[:, :, k] = np.maximum(D[:, :, k], .5)
        A, I, _, _ = marching_cubes(D, 0., spacing=(c, c, c), gradient_direction='ascent'); A += [x0, y0, z0]; I = I[:, [0, 2, 1]]; f = np.cross(A[I[:, 1]] - A[I[:, 0]], A[I[:, 2]] - A[I[:, 0]]);
        if land is not None:      # (what lies in the hill behind is never seen: it isn't stored)
            deep = land(A[:, 0] + x, A[:, 2] + z) - y - A[:, 1] > .9; I = I[~deep[I].all(1)]; keep = np.unique(I); new = np.zeros(len(A), int); new[keep] = np.arange(len(keep)); A, I = A[keep], new[I]; f = np.cross(A[I[:, 1]] - A[I[:, 0]], A[I[:, 2]] - A[I[:, 0]])
        m = np.zeros_like(A); [np.add.at(m, I[:, k], f) for k in range(3)]; m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9
        # hollows lie in their own shade, ribs are bleached: read off the mesh, a metre and a half round each corner
        N = np.zeros_like(A); k = np.zeros(len(A)); mean = A
        for _ in range(max(1, round(1.6 / c))):
            N = np.zeros_like(A); k = np.zeros(len(A))
            for a, b in ((0, 1), (1, 2), (2, 0)):
                for p, q in ((a, b), (b, a)): np.add.at(N, I[:, p], mean[I[:, q]]); np.add.at(k, I[:, p], 1)
            mean = N / np.maximum(k, 1)[:, None]
        hollow = ((mean - A) * m).sum(1) / c; shade = np.clip(1 - 1.5 * hollow, .52, 1.)
        F.level(r, A, paint(A[:, 0] + x, A[:, 1], A[:, 2] + z, m, seed, foot) * shade[:, None], I=I)


def gap(F):
    """both walls follow the road's own line: u metres along, r to its right"""
    for name, sd in (('left', -1), ('right', 1)):
        cx, cz = W.plan(GAP, sd * 13); y0 = W.ele(GAP); H = 25. if sd < 0 else 29.; half = 30. if sd < 0 else 34.
        def f(X, Y, Z, sd=sd, H=H, half=half):
            r, m, side, road = W.near(X + cx, Z + cz); u, d, y = m - GAP, r * side * sd, Y + y0 - road; ends = np.maximum(np.abs(u + 3 * sd) - half + .16 * np.maximum(y, 0) - 4 * noise(Y, u * 0, 12, 7 + sd), 0)
            face = (4.9 - 2.0 * S(7, 21, y)) if sd < 0 else (5.0 + LEDGE * np.floor(np.maximum(y - 1.0, 0) / 5.2)); face = face + .035 * u * u / 10 * S(16, 30, np.abs(u))      # (the walls open out like a funnel at both ends)
            top = H + 5 * noise(u, d, 15, 21 + sd) - .010 * u * u - .35 * np.maximum(0, d - 12) * (sd < 0); back = (17 if sd < 0 else 26) - .12 * np.maximum(y, 0) + 3 * noise(u, y, 14, 25 + sd)
            rough = comb(u, y, 31 + 10 * sd) * S(.2, 2.2, y); out = np.where(d < 11, face - np.minimum(rough, 1.0 if sd > 0 else .8) * .9 - d, -9.); return np.maximum.reduce([np.minimum(out, 40), y - top, d - back, (np.abs(u + 3 * sd) - half) + .16 * np.maximum(y, 0) + 2 * noise(y, d, 9, 27 + sd) if sd < 0 else np.maximum(u - half + 3 + .16 * np.maximum(y, 0), -u - 37 + STEP * np.floor(np.maximum(y - 1., 0) / 5.2)) + .5 * noise(y, d, 4, 27) + .35 * noise(u, d, 2.2, 28), np.where(d < 3.4, 5., -9.)])
        solid(F, f'gap{name}', cx, cz, y0, f, ((-42, 42), (-14 if sd < 0 else -5, 36), (-42, 42)), (.62, 1.35, 3.4), 40 + sd)
        if sd > 0: goats(lambda m, d, y: f(np.full(len(y), W.plan(m, d)[0] - cx), W.ele(m) + y - y0, np.full(len(y), W.plan(m, d)[1] - cz)))


def goats(inside):
    """where sixty goats stand on the ledges, and each one's way down: (metre, metres right of the road, height over the sea)"""
    G = np.random.default_rng(9); out = []; tries = 0
    while len(out) < 60 and tries < 4000:
        tries += 1
        k0 = int(G.choice([1, 2, 3, 4, 5], p=[.16, .22, .24, .22, .16])); d = G.uniform(5.4 + LEDGE * k0, 24); path = []
        for k in range(k0, 0, -1):
            m = GAP - 37 + STEP * (k - .55) + G.uniform(-.25, .25); d = max(5.0 + LEDGE * (k - .4), d - G.uniform(1.2, 3.4)); q = 5.2 * k + 3.2 - .06 * np.arange(107); i = np.nonzero(inside(m, d, q) <= 0)[0]; y = float(q[i[0]]) if len(i) else float(q[-1])
            path.append([round(m, 1), round(d, 2), round(W.ele(m) + y + .02, 2)])
        path.append([round(GAP - 40.5 + G.uniform(-1.5, .5), 1), round(max(3.6, d - G.uniform(1., 2.4)), 2), round(W.ele(GAP - 40) + .03, 2)])
        if any(math.hypot(path[0][1] - q[0][1], (path[0][2] - q[0][2]) * .6) < (1.15 if tries < 1500 else .7) for q in out): continue
        out.append(path)
    out.sort(key=lambda p: -len(p)); json.dump(out, open(os.path.join(W.ROOT, 'tools/sacalobra/goats.json'), 'w'), separators=(',', ':')); print('goats', len(out))


def teeth(F, name, m, right, R, H, seed, h, n=5, cells=(.48, 1.0, 2.2), turn=0.):
    """a comb of pinnacles that lean on each other: broad at the foot, sharp at the top"""
    x, z = W.plan(m, right); g = float(min(h([x + a * R * .7], [z + b * R * .7])[0] for a in (-1, 0, 1) for b in (-1, 0, 1))); G = np.random.default_rng(seed); P = [(0, 0, 1., .8)] + [(G.uniform(-1., 1.), G.uniform(-.6, .6), G.uniform(.38, .88), G.uniform(.30, .55)) for _ in range(n + 5)]; ca, sa = math.cos(turn), math.sin(turn)
    def f(X, Y, Z):
        a, b = X * ca + Z * sa, -X * sa + Z * ca; D = np.full(X.shape, 99.)
        for px, pz, k, w in P: t = np.clip(Y / (H * k), 0, 1.3); D = np.minimum(D, np.hypot(a - px * R, (b - pz * R) * 1.7) - R * w * (np.maximum(1 - t ** 1.15, -.3)) - .22 * R * S(.2, 0, t))
        return D - comb(np.arctan2(b, a) * R * .8, Y, seed, .42 + .03 * H) * S(1.1, .75, Y / H)
    solid(F, name, x, z, g, f, ((-R * 1.7, R * 1.7), (-2.6, H * 1.12), (-R * 1.7, R * 1.7)), cells, seed, skin='_wornrock')


# combs of rock beside the road: metre, metres to its right, how wide, how high
COMBS = [(1716, 11.5, 4.6, 7), (3270, 12, 4.8, 8), (4420, -11.5, 4.4, 7), (5520, 12, 5.2, 9), (7130, 13.5, 5.4, 11), (9215, 13, 5.6, 11), (5905, 12, 4.8, 8)]      # (none among the stacked legs: from above they stood there like anthills)
# faces of bare rock along the road where a smooth bank was: from, to, side, metres from the road, how high over it, grain
FACES = [(118, 262, 1, 19, 28, 1.1), (4735, 4905, -1, 12.5, 19, .95), (9735, 9885, -1, 12.5, 21, .95)]


def face(F, name, m0, m1, sd, d0, H, c0, seed, h):
    """the foot of the hill cut back to a fluted wall: upright towards the road, its top running into the slope behind"""
    P = np.array([W.plan(m, sd * r) for m in np.arange(m0 - 6, m1 + 7, 6) for r in (d0 - 4, d0 + 19)]); lo, hi = P.min(0), P.max(0); cx, cz = (lo + hi) / 2; ex, ez = (hi - lo) / 2 + 3; mid = (m0 + m1) / 2; half = (m1 - m0) / 2; y0 = W.ele(mid)
    def f(X, Y, Z):
        r, m, side, road = W.near(X + cx, Z + cz); u, d, y = m - mid, r * side * sd, Y + y0 - road; g = h((X + cx).ravel(), (Z + cz).ravel()).reshape(X.shape) - road
        k = np.clip(1 - (np.abs(u + 5 * noise(y, u * 0, 11, seed)) / half) ** 4, 0, 1); a = d0 + 2.2 * noise(u, u * 0, 34, seed + 2) + .10 * np.maximum(y, 0) + 5 * (1 - k); top = (H + 5 * noise(u, d, 19, seed + 1)) * k ** .5
        top = top + (g + .6 - top) * S(5, 15, d - a); inn = np.where((d > a - 5) & (d < a + 5), a - comb(u, y, seed + 5) * 1.05 - d, np.where(d < a, 5., -9.)); return np.maximum.reduce([inn, y - top, d - a - 16, np.abs(u) - half])
    solid(F, name, cx, cz, y0, f, ((-ex, ex), (-17, H + 9), (-ez, ez)), (c0, c0 * 2, c0 * 4.5), seed, land=h)


def islet(F):
    """in the mouth of the cove: a fin of rock with a gate the water goes through"""
    x, z = land.ISLET
    def f(X, Y, Z):
        a, b = X * .80 + Z * .60, -X * .60 + Z * .80; top = 19 - .016 * a * a + 2.2 * noise(a, a * 0, 9, 81); wall = np.maximum(np.abs(b) - 6.2 + .20 * np.maximum(Y, 0) - 1.4 * S(3, 0, Y), Y - top); wall = np.maximum(wall, np.abs(a) - 25 + .35 * Y); gate = np.where(Y < 6, np.abs(a + 3) - 5.6, np.hypot(a + 3, (Y - 6) * 1.1) - 5.6); return np.maximum(wall + comb(a, Y, 83, .6), -(gate + .5 * noise(b, Y, 6, 84)))
    solid(F, 'islet', x, z, 0, f, ((-29, 29), (-5, 24), (-29, 29)), (.95, 1.7, 3.2), 85)


if __name__ == '__main__':
    h = sampler(Grid(PATH)); F = V.File(); gap(F); islet(F)
    teeth(F, 'horn', 9430, land.HORN[0], land.HORN[1], land.HORN[2], 61, h, 6, (.6, 1.2, 2.6), .5)
    for i, (m, r, R, H) in enumerate(COMBS): teeth(F, f'comb{i}', m, r, R, H, 100 + i * 7, h, turn=math.radians(90 - W.head(m)))
    for i, q in enumerate(FACES): face(F, f'face{i}', *q, 300 + 17 * i, h)
    F.save(OUT)
