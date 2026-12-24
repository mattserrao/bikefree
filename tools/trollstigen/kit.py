#!/usr/bin/env python3
"""Trollstigen's own models: the troll peaks as one closed rock (peaks.py).
  python3 tools/trollstigen/kit.py      → models/trollstigen/troll.json      (after tools/trollstigen/ground.py: it stands on that land)"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'falls'))
from pittsburgh_kit import M, rgb
from trollstigen import peaks, way
SCALE, BIG = 50, 20      # (the mountains are kept at a twentieth of their size: a kit holds 655 m)
b64 = lambda a, t: base64.b64encode(np.ascontiguousarray(a.astype(t)).tobytes()).decode()


def packed(V, N, C): return {'position': b64(np.round(V * SCALE), np.int16), 'normal': b64(np.round(N * 127), np.int8), 'color': b64(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


S_ = lambda b: np.clip((b - .3) / .4, 0, 1)


def summits(cell=22, tall=120):
    from citylib.grid_edit import Grid
    from scipy import ndimage
    G = Grid(os.path.join(ROOT, 'routes/scenes/trollstigen-terrain.grid.bin.gz')); H = G.H; assert 'tools/trollstigen/ground.py' in H['provenance'].get('edits', []), 'shape the ground first: tools/trollstigen/ground.py'; c = G.coarse; out = []; R = np.random.default_rng(9)
    def land(x, z): la, lo = way.LA - z / way.K, way.LO + x / way.KX; return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1, mode='nearest')
    def patch(x0, x1, z0, z1, cell):
        gx, gz = np.meshgrid(np.arange(x0, x1, cell), np.arange(z0, z1, cell), indexing='ij'); gx = gx + R.uniform(-.25, .25, gx.shape) * cell; gz = gz + R.uniform(-.25, .25, gx.shape) * cell; h, _, up = peaks.rock(gx, gz); g = land(gx, gz); drop = 1 - up; h = np.where(drop > .8, np.minimum(h, g + 240 * np.clip((1.35 - drop) / .55, 0, 1) - 40 * np.clip((drop - 1.2) / .2, 0, 1)), h); P = np.dstack([gx, np.maximum(h, g - 90), gz]); T = []
        for i in range(gx.shape[0] - 1):
            for j in range(gx.shape[1] - 1):
                I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                if all(h[q] < g[q] - 20 for q in I): continue
                a, b, d, e = (P[q] for q in I); T += [(a, e, b), (b, e, d)] if abs(a[1] - d[1]) > abs(b[1] - e[1]) else [(a, d, b), (a, e, d)]
        while T:
            t = T.pop(); L = [abs(t[k][1] - t[(k + 1) % 3][1]) for k in range(3)]; k = int(np.argmax(L))
            if L[k] < tall: out.append(t); continue
            a, b, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; m = (a + b) / 2; T += [(a, m, d), (m, b, d)]
    patch(-3300, -900, 3300, 6300, cell)
    for x0, x1, z0, z1 in ((100, 1050, 1050, 2950), (-480, 1500, -260, 980), (150, 950, 3820, 5520)): patch(x0, x1, z0, z1, 17)
    A = np.array(out); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; mid = A.mean(1); x, y, z = mid.T; h, cr, up = peaks.rock(x, z); steep = np.hypot(n[:, 0], n[:, 2]) / (np.abs(n[:, 1]) + 1e-6); assert (n[:, 1] > 0).mean() > .98
    PAL = np.array([rgb(q) for q in ('#50565a', '#5f6568', '#6f7474', '#474c50')]); p = A.reshape(-1, 3); X, Y, Z = p.T; _, crv, _ = peaks.rock(X, Z); stripe = np.sin(X * .031 + np.sin(Z * .017) * 2) * np.cos(Z * .029 + 1); w = np.clip((stripe + 1) * 1.5, 0, 2.999); wi = w.astype(int); bed = np.abs(((Y + .06 * X) / 52) % 1 - .5) * 2
    C = (PAL[wi] * (1 - (w - wi))[:, None] + PAL[wi + 1] * (w - wi)[:, None]) * (1 - .32 * crv[:, None]) * (.86 + .22 * S_(bed))[:, None]; white = np.repeat((steep < .95) & (y > 1230) | (steep < 1.8) & (cr > .5) & (y > 1330), 3); C[white] = rgb('#eef3f8')      # (coloured by the corner, so no face stands out on its own)
    V = (A - np.array([peaks.BISPEN[0], 0, peaks.BISPEN[1]])).reshape(-1, 3) / BIG; assert np.abs(V).max() * SCALE < 32767; p = A.reshape(-1, 3); e = 9.; gx = (peaks.rock(p[:, 0] + e, p[:, 2])[0] - peaks.rock(p[:, 0] - e, p[:, 2])[0]) / (2 * e); gz = (peaks.rock(p[:, 0], p[:, 2] + e)[0] - peaks.rock(p[:, 0], p[:, 2] - e)[0]) / (2 * e)      # (its own slope in every corner, half and half with the face's: big faces no longer stand out like cut glass)
    s = np.c_[-np.clip(gx, -9, 9), np.ones(len(p)), -np.clip(gz, -9, 9)]; s /= np.linalg.norm(s, axis=1, keepdims=True); f = np.repeat(n, 3, 0); q = s * .68 + f * .32; q /= np.linalg.norm(q, axis=1, keepdims=True); return packed(V, q, C)


from kit import lump, cards, pack, hexed, mix      # Falls Creek's helpers (tools/falls/kit.py)
ROCK, ROCKD, MOSS, MOSSL, HAY, HAYD, POLE = '#666b67', '#535956', '#4f6a2c', '#7d9640', '#a89a55', '#7f7a3c', '#8a7a62'


def trollhead(far):      # front −z: a giant that the sun caught, up to his chin in the hillside: brow, nose, a crooked mouth, birch and moss for hair. 8 m high
    m = M(6); s = (24, 15, 9)[far]; L = lambda at, size, seed, a=ROCK, top=None, r=.09, t=.5: lump(m, at, size, seed, s, a, top, r, topfrom=t)
    L((0, 3.3, 1.5), (3.5, 4.3, 3.3), 23, ROCK, MOSS, .10, .45); L((0, 5.25, -1.05), (3.0, .85, 1.15), 25, ROCK, MOSS, .10, .55); L((-1.25, 3.05, -1.35), (1.05, .85, .8), 26); L((1.3, 3.0, -1.35), (1.1, .8, .8), 27)      # skull, brow, cheeks
    L((.05, 3.6, -2.35), (.72, 1.55, 1.0), 28, hexed(mix(ROCK, '#8d918a', .35))); L((.12, 2.65, -2.95), (.98, .78, .85), 29, hexed(mix(ROCK, '#8d918a', .4)))      # the nose, its heavy tip
    L((0, 1.62, -1.65), (1.75, .34, .75), 31, hexed(mix(ROCK, ROCKD, .2))); L((.1, 1.05, -1.55), (1.55, .36, .8), 32, ROCK); L((.1, .15, -1.15), (2.1, .95, 1.3), 33, ROCK, MOSS, .1, .7)      # lips, chin
    m.box(-.2, 1.30, -2.02, 2.5, .16, .5, '#1d2120')
    for x in (-1.12, 1.18): lump(m, (x, 4.32, -1.72), (.66, .40, .42), 34, s, '#1f2423', None, .03); lump(m, (x + .04, 4.26, -1.98), (.30, .19, .20), 35, s, '#8b8f86', None, .02)      # the eyes, half shut
    for x in (-1, 1): L((x * 3.45, 3.6, .7), (.55, 1.15, .9), 36 + x, ROCK, MOSS)      # ears
    if far < 2:
        for k in range(26 if not far else 12): a = k * 2.4; r = .5 + 2.4 * ((k * .618) % 1); x, z = math.cos(a) * r, 1.3 + math.sin(a) * r * .8; y = 3.3 + 4.3 * math.sqrt(max(.05, 1 - (x / 3.5) ** 2 - ((z - 1.5) / 3.3) ** 2)) * .97; cards(m, [(x, y, z), (x * 1.08, y + .5, z), (x * 1.2, y + .78, z - .1)], [.10, .16, .03], hexed(mix(MOSS, MOSSL, (k % 4) / 4)))
        for k in range(9): x = -1.5 + k * .38; cards(m, [(x, .95, -2.2), (x + .06, .2, -2.3), (x + .02, -.6 - .3 * (k % 3), -2.2)], [.14, .11, .02], hexed(mix(MOSS, MOSSL, (k % 3) / 3)), (0, 0, -1))      # a beard of moss
    return m


def hesje(far):      # hay hung to dry on wires between poles, as it was done here: a green-gold wall ten metres long, along x
    m = M(4); L = 10.0; n = 40 if not far else 16 if far == 1 else 6
    for i in range(6): x = -L / 2 + i * L / 5; m.rod((x, -.4, 0), (x + .03, 1.95, 0), .05, .04, 6 if not far else 4, POLE)
    for e in (-1, 1): m.rod((e * L / 2, 1.7, 0), (e * (L / 2 + 1.1), -.3, 0), .045, .04, 5, POLE)
    R = np.random.default_rng(2); rows = 5 if far < 2 else 2
    for r in range(rows):
        y1 = 1.82 - r * 1.62 / rows
        for i in range(n):
            x = -L / 2 + (i + .5) * L / n; d = 1.62 / rows * R.uniform(1.15, 1.75); w = L / n * .72
            for sd in (-1, 1): c = hexed(mix(HAY, HAYD, R.uniform(0, 1)) * R.uniform(.82, 1.1)); m.add([(x - w, y1, sd * .05), (x + w, y1 - .02, sd * .05), (x + w * R.uniform(.6, 1.1), y1 - d, sd * R.uniform(.15, .27)), (x - w * R.uniform(.6, 1.1), y1 - d * .94, sd * R.uniform(.15, .27))], [(0, .35, sd * .94)] * 4, rgb(c), [0, 1, 2, 0, 2, 3] if sd < 0 else [0, 2, 1, 0, 3, 2])
    return m


def rod_(far):      # a fishing rod leaning out over the water, and the angler's basket
    m = M(3); m.rod((0, .95, 0), (0, 2.7, -3.4), .018, .006, 5, '#3a332c'); m.rod((0, 2.7, -3.4), (0, -1.6, -5.2), .006, .006, 3, '#d8dcdc'); m.box(.75, 0, .2, .42, .32, .30, '#9c7b4c', .2); return m


def stein(far):      # a block as big as a hut, come down off the wall long ago: moss and blueberry on its back
    m = M(8); s = (24, 14, 8)[far]; lump(m, (0, 2.0, 0), (4.0, 2.9, 3.0), 7, s, ROCK, MOSS, .20, topfrom=.42); lump(m, (3.9, .7, 1.2), (1.6, 1.2, 1.4), 11, s, ROCK, MOSS, .2, topfrom=.5); lump(m, (-3.4, .4, -1.6), (1.2, .9, 1.1), 13, s, ROCK, MOSS, .2, topfrom=.5); return m


def ved(far):      # birch logs stacked at the forest's edge, two metres high, along x
    m = M(9); R = np.random.default_rng(4); sg = (9, 6, 4)[far]; n = 0
    for r in range(6):
        for k in range(12 - r):
            if far == 2 and (r + k) % 2: continue
            x = -2.9 + r * .26 + k * .52; y = .22 + r * .42; q = .235 * R.uniform(.85, 1.1); z = R.uniform(-.12, .12); m.rod((x, y, -1.5 + z), (x, y, 1.5 + z), q, q * .95, sg, '#cfc8b8' if (k * 7 + r) % 5 else '#8a7a68')
            for e in (-1, 1): a = np.linspace(0, 2 * np.pi, sg, endpoint=False); V = [(x, y, z + e * 1.505)] + [(x + np.cos(t) * q, y + np.sin(t) * q, z + e * 1.5) for t in a]; m.add(V, [(0, 0, e)] * len(V), rgb('#c79a62'), [i for t in range(sg) for i in ((0, 1 + t, 1 + (t + 1) % sg) if e > 0 else (0, 1 + (t + 1) % sg, 1 + t))])
    return m


def bridge(old, far):      # the fjord kit's arch and piers, darker; its row of upright blocks gives way to a wall of laid stone with a cap, like the road's own; the walkers' flags as dark as the road
    get = lambda k, t: np.frombuffer(base64.b64decode(old[k]), t).reshape(-1, 3, 3); V, N, C = get('position', np.int16), get('normal', np.int8), get('color', np.uint8).astype(float) * .60; top = V[:, :, 1].max(1) / SCALE; flag = (V[:, :, 1].min(1) / SCALE > -.06) & (top < .06)
    V = V.copy(); V[flag, :, 1] -= int(.44 * SCALE)      # (under the deck's slab, which runs with the road)
    C[flag] = C[flag] * .30 + rgb('#3b3c3b') * .70; keep = top < .30; V, N, C = V[keep], N[keep], C[keep]; m = M(8); R = np.random.default_rng(8); COL = ['#656866', '#717370', '#5b5f5d', '#7b7c76', '#6c6b64']
    for X, z in ((17, 8.1), (12.5, -5.5)):
        m.box(0, -.12, z, 2 * X, .92, .40, '#3d403e')
        for j in range(3):
            x = -X
            while x < X - .05: w = min(X - x, float(R.uniform(.45, 1.0)) * (1 + far)); m.box(x + w / 2, -.12 + j * .30, z, w - .035, .27, .50 + float(R.uniform(0, .05)), COL[int(R.integers(5))]); x += w
        x = -X
        while x < X - .05: w = min(X - x, float(R.uniform(.9, 1.5)) * (1 + far)); m.box(x + w / 2, .78, z, w - .02, .16, .66, COL[int(R.integers(5))]); x += w
    q = pack(m); raw = lambda k, a: base64.b64encode(np.ascontiguousarray(a).tobytes() + base64.b64decode(q[k])).decode(); n = len(V) + q['triangles']
    return {'position': raw('position', V), 'normal': raw('normal', N), 'color': raw('color', np.round(C).astype(np.uint8)), 'triangles': n, 'osTrim': base64.b64encode(bytes(n * 3)).decode()}


KIT = {'tr_fallstein_crag': stein, 'tr_ved': ved, 'tr_fallshode_crag': trollhead, 'tr_hesje': hesje, 'tr_stang': rod_}

if __name__ == '__main__':
    A = {'tr_troll_crag': summits()}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    # the bridge at Stigfossen in the wall's own dark stone (the fjord kit's, whose blocks shone like new concrete)
    old = json.load(open(os.path.join(ROOT, 'models/norge/troll.json')))['assets']
    for far, tail in enumerate(('', '-lod1')): A['tr_stigbru' + tail] = bridge(old['no_stigbru' + tail], far)
    # the farms' walls in lichened grey, moss along the top (the fjord kit's stood cream in the low sun)
    for tail in ('', '-lod1', '-lod2'):
        if 'no_steingard' + tail not in old: continue
        q = dict(old['no_steingard' + tail]); C = np.frombuffer(base64.b64decode(q['color']), np.uint8).reshape(-1, 3).astype(float); N = np.frombuffer(base64.b64decode(q['normal']), np.int8).reshape(-1, 3); g = C.mean(1, keepdims=True); C = (C * .5 + g * .5) * .58; up = N[:, 1] > 80; C[up] = C[up] * .45 + rgb('#5d6b34') * .55; q['color'] = b64(np.round(C), np.uint8); A['tr_steingard' + tail] = q
    p = os.path.join(ROOT, 'models/trollstigen'); os.makedirs(p, exist_ok=True); p = os.path.join(p, 'troll.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'GENERATED by tools/trollstigen/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(p) // 1024, 'KB')
