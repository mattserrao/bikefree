#!/usr/bin/env python3
"""[central park, 19 Dec 2026] What stands along the Park Drive, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw).
The park's own pieces come from the Blender kits models/nyc/{edges,alive,stone,frontrow}.json; what any city has (a team car, the race motorbike, bicycles,
café tables, hydrants) from Tokyo's street kit, as the owner asked ("many models can be borrowed from there").
  python3 tools/centralpark_kit.py      → models/nyc/park-street.json"""
import base64, json, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
# name in the kit: (asset, what its bright parts are): 'globe' lights cream glass, 'paint' takes a colour, 'gloss' shines
PARK = {
    'edges': {'parklamp': ('nyc_lamp', 'globe'), 'parkrail': ('nyc_fence_rail', ''), 'parkhoop': ('nyc_fence_hoop', '')},
    'alive': {'parkbench': ('nyc_bench', ''), 'parkbin': ('nyc_bin', ''), 'parkrecycle': ('nyc_bin_rec', ''), 'parksign': ('nyc_sign', ''), 'citibike': ('nyc_dock', ''), 'pretzels': ('nyc_cart_pretzel', ''), 'hotdogs': ('nyc_cart_hotdog', ''),
              'icecream': ('nyc_cart_icecream', ''), 'carriage': ('nyc_carriage', ''), 'horse': ('nyc_horse', ''), 'horse2': ('nyc_horse_b', ''), 'pedicab': ('nyc_pedicab', ''), 'parkscart': ('nyc_parkscart', ''),
              'erratic1': ('nyc_erratic_a', ''), 'erratic2': ('nyc_erratic_b', ''), 'erratic3': ('nyc_erratic_c', '')},
    'stone': {'schist1': ('nyc_rock_a', 'pale'), 'schist2': ('nyc_rock_b', 'pale'), 'schist3': ('nyc_rock_c', 'pale'), 'schist4': ('nyc_rock_d', 'pale'), 'schist5': ('nyc_rock_e', 'pale'), 'parapet': ('nyc_parapet', '')},
    'frontrow': {'watertank': ('nyc_fr_tank', '')},
}
CITY = ['teamcar', 'motobike', 'bikes', 'cafe', 'cones', 'shokasen', 'planter', 'sedan', 'suv', 'hatch', 'bus', 'shitsugaiki', 'kobune']
b64 = lambda a: base64.b64encode(a.tobytes()).decode()


def lod(a, scale, what):
    p = np.frombuffer(base64.b64decode(a['position']), np.int16).reshape(-1, 3) / scale; m = np.frombuffer(base64.b64decode(a['normal']), np.int8).reshape(-1, 3); c = np.frombuffer(base64.b64decode(a['color']), np.uint8).reshape(-1, 3)
    if a.get('index'): i = np.frombuffer(base64.b64decode(a['index']), np.uint16); p, m, c = p[i], m[i], c[i]
    p = p * (-1, 1, -1) * (.62 if what == 'small' else 1); m = (m.astype(np.int16) * (-1, 1, -1)).astype(np.int8)      # (these kits face +z, a street kit's things −z)
    if what == 'pale': c = np.clip(c.astype(float) * (1.62, 1.58, 1.6), 0, 255).astype(np.uint8)      # (schist shines in the sun: mica)
    n = len(p); s = min(400, int(32000 / max(.1, np.abs(p).max()))); k = np.zeros((n, 4), np.uint8)
    if what == 'globe': k[(c.min(1) > 150), 0] = 150
    V = np.concatenate([np.round(p * s).astype(np.int16), np.zeros((n, 1), np.int16), m.astype(np.int16), c.astype(np.int16), k.astype(np.int16)], 1); U, idx = np.unique(V, axis=0, return_inverse=True); idx = idx.reshape(-1); assert len(U) < 65536
    one = lambda a, b, t, pad: np.concatenate([U[:, a:b], np.full((len(U), 4 - (b - a)), pad, np.int16)], 1).astype(t)
    return {'s': s, 'n': len(U), 'p': b64(one(0, 4, np.int16, 0)), 'm': b64(one(4, 7, np.int8, 0)), 'c': b64(one(7, 10, np.uint8, 255)), 'k': b64(one(10, 14, np.uint8, 0)), 'u': '', 'i': b64(idx.astype(np.uint16))}


# ---- [second pass, 19 Dec 2026] what grows low: shrubs of real leaves over a dark heart, flowers, reeds, a raked pile. Built here: thousands of small leaves, two levels.
def leafy(seed, lobes, cols, n, size, low=.45, tips=None, tipn=0, tipsize=0, heart=True):
    R = np.random.default_rng(seed); L = np.array(lobes, float); H = (L[:, 1] + L[:, 4]).max(); V, N, C, I = [], [], [], []; rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    def leaf(p, nn, s, c, long=1.5):
        a = np.cross(nn, [0, 1, 0] if abs(nn[1]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(nn, a); t = R.uniform(0, 6.283); u, v = a * np.cos(t) + b * np.sin(t), b * np.cos(t) - a * np.sin(t); k = len(V)
        for x, y in ((-long * .5, 0), (0, -.5), (long * .5, 0), (0, .5)): V.append(p + u * x * s + v * y * s); N.append(nn); C.append(c)
        I.extend((k, k + 1, k + 2, k, k + 2, k + 3)) if np.dot(np.cross(V[k + 1] - V[k], V[k + 2] - V[k]), nn) > 0 else I.extend((k, k + 2, k + 1, k, k + 3, k + 2))
    def shell(count, s, palette, out=1.0):
        w = (L[:, 3] * L[:, 5] + L[:, 3] * L[:, 4] + L[:, 4] * L[:, 5]); w /= w.sum(); made = tries = 0
        while made < count and tries < count * 12:
            tries += 1; q = L[R.choice(len(L), p=w)]; d = R.normal(size=3); d /= np.linalg.norm(d); p = q[:3] + d * q[3:6] * out * R.uniform(.86, 1.06)
            if p[1] < .03 or any((((p - o[:3]) / (o[3:6] * .9)) ** 2).sum() < 1 for o in L): continue
            nn = d / q[3:6]; nn /= np.linalg.norm(nn); nn = nn + R.normal(size=3) * .38 + [0, .25, 0]; nn /= np.linalg.norm(nn); shade = low + (1 - low) * min(1, p[1] / H) ** .8
            leaf(p, nn, s * R.uniform(.75, 1.3), np.clip(rgb(palette[R.integers(len(palette))]) * shade * R.uniform(.86, 1.12), 0, 255)); made += 1
    if heart:
        for q in L:
            k = len(V); m, r = 7, 4; c = rgb(cols[0]) * .3
            for i in range(r + 1):
                for j in range(m): t, a = i / r * 3.1416, j / m * 6.283; d = np.array([np.sin(t) * np.cos(a), np.cos(t), np.sin(t) * np.sin(a)]); V.append(q[:3] + d * q[3:6] * .84); N.append(d); C.append(c)
            for i in range(r):
                for j in range(m): a, b, e, g = k + i * m + j, k + i * m + (j + 1) % m, k + (i + 1) * m + j, k + (i + 1) * m + (j + 1) % m; I.extend((a, b, e, b, g, e))
    shell(n, size, cols)
    if tips: shell(tipn, tipsize, tips, 1.04)
    return V, N, C, I
def blades(seed, n, h, spread, cols, w=.02, plume=None, lean=.35):
    R = np.random.default_rng(seed); V, N, C, I = [], [], [], []; rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
    for _ in range(n):
        a, r = R.uniform(0, 6.283), spread * R.uniform(0, 1) ** .5; b = np.array([np.cos(a) * r, 0, np.sin(a) * r]); o = np.array([np.cos(a), 0, np.sin(a)]) * lean * R.uniform(.3, 1.2) * h; hh = h * R.uniform(.7, 1.1); t = R.uniform(0, 6.283); side = np.array([np.cos(t), 0, np.sin(t)]) * w * R.uniform(.8, 1.4); c = rgb(cols[R.integers(len(cols))]) * R.uniform(.85, 1.12)
        P = [b, b + o * .3 + [0, hh * .6, 0], b + o + [0, hh, 0]]; k = len(V); nn = np.array([np.cos(a) * .4, .85, np.sin(a) * .4])
        for q, ww, sh in ((P[0], 1, .45), (P[1], .8, .85), (P[2], .12, 1.05)):
            for sg in (-1, 1): V.append(q + side * ww * sg); N.append(nn); C.append(np.clip(c * sh, 0, 255))
        for x, y, z in ((0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)): I.extend((k + x, k + y, k + z, k + x, k + z, k + y))
        if plume and R.uniform() < plume[1]:
            k = len(V); pc = rgb(plume[0]) * R.uniform(.85, 1.1); d = (P[2] - P[1]) / np.linalg.norm(P[2] - P[1])
            for q, ww in ((P[2] - d * .02, .3), (P[2] + d * plume[2] * .5, 1), (P[2] + d * plume[2], .2)):
                for sg in (-1, 1): V.append(q + side / w * plume[3] * ww * sg); N.append(nn); C.append(np.clip(pc, 0, 255))
            for x, y, z in ((0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)): I.extend((k + x, k + y, k + z, k + x, k + z, k + y))
    return V, N, C, I
def pack(m):
    V, N, C, I = (np.array(m[0]), np.array(m[1]), np.array(m[2]), np.array(m[3], np.uint16)); s = min(400, int(32000 / np.abs(V).max())); n = len(V); pad = lambda a, v: np.concatenate([a, np.full((n, 1), v)], 1); assert n < 65536
    N = N / np.linalg.norm(N, axis=1, keepdims=True); k = np.zeros((n, 4), np.uint8)
    return {'s': s, 'n': n, 'p': b64(pad(np.round(V * s), 0).astype(np.int16)), 'm': b64(pad(np.round(N * 127), 0).astype(np.int8)), 'c': b64(pad(C, 255).astype(np.uint8)), 'k': b64(k), 'u': '', 'i': b64(I)}
def grown():
    B = lambda r, h, k=5, seed=1: [[0, h * .42, 0, r * .72, h * .5, r * .72]] + [[np.cos(a) * r * .5, h * (.3 + .12 * ((i * 7 + seed) % 3)), np.sin(a) * r * .5, r * .48, h * .4, r * .48] for i, a in enumerate(np.arange(k) / k * 6.283 + seed)]
    S = {  # name: lobes, leaf colours, leaves, leaf size, flowers
        'azalea': (B(.8, .85, 5, 1), ['#8a3a26', '#a14a2a', '#7a4a2c', '#6d5a30'], 620, .085, None), 'hydrangea': (B(.95, 1.25, 5, 2), ['#5d6d38', '#6f7a3e', '#86763a'], 520, .14, (['#d9bda0', '#c99a86', '#e4d3b8', '#b98a78'], 90, .24)),
        'viburnum': (B(1.15, 1.9, 6, 3), ['#7d2f2f', '#93402f', '#a65534', '#6b3a2c'], 760, .12, (['#b5322c'], 60, .07)), 'yew': (B(1.0, 1.15, 6, 4), ['#2f4426', '#38502b', '#435a30'], 760, .08, None),
        'witchhazel': (B(1.3, 2.4, 6, 5), ['#c9a23a', '#d8b548', '#a98c34', '#b87f2c'], 760, .13, None), 'sumac': (B(1.2, 1.7, 6, 6), ['#a5321f', '#bb4524', '#c9622c', '#8c2a20'], 700, .15, None),
        'asters': (B(.6, .55, 5, 7), ['#56683a', '#647542'], 300, .07, (['#8a74b8', '#9d88c8', '#7a64a8', '#b9a6d8'], 260, .07)), 'mums': (B(.55, .5, 5, 8), ['#50632f', '#5d7038'], 240, .07, (['#e0a62c', '#d98a2a', '#c9552a', '#efe3c2'], 300, .075)),
        'barberry': (B(.9, 1.1, 5, 9), ['#5f6a34', '#8a6a30', '#a3552c', '#74702f'], 620, .09, None)}
    out = {}
    for i, (n, (L, cols, k, sz, fl)) in enumerate(S.items()):
        f = dict(tips=fl[0], tipn=fl[1], tipsize=fl[2]) if fl else {}; g = dict(tips=fl[0], tipn=fl[1] // 4, tipsize=fl[2] * 1.9) if fl else {}
        out[n] = [pack(leafy(900 + i, L, cols, k, sz, **f)), pack(leafy(900 + i, L, cols, k // 5, sz * 2.1, **g))]
    out['fernclump'] = [pack(blades(950, 90, .62, .22, ['#8a7a34', '#a3832f', '#6f7636'], .035, lean=.85)), pack(blades(950, 26, .62, .22, ['#8a7a34', '#a3832f'], .07, lean=.85))]
    out['reeds'] = [pack(blades(951, 110, 1.9, .9, ['#b59a52', '#a58a48', '#8c8a4a', '#c4aa62'], .02, ('#8a6a48', .4, .32, .045), .16)), pack(blades(951, 34, 1.9, .9, ['#b59a52', '#a58a48', '#8c8a4a'], .045, ('#8a6a48', .5, .36, .08), .16))]
    out['fountaingrass'] = [pack(blades(952, 120, .95, .2, ['#b8a45c', '#c9b46c', '#9c9450'], .014, ('#d9c69a', .5, .2, .03), .6)), pack(blades(952, 34, .95, .2, ['#b8a45c', '#c9b46c'], .032, ('#d9c69a', .6, .22, .05), .6))]
    pile = [[0, -.04, 0, 1.15, .27, .95], [.45, -.02, .25, .75, .2, .65], [-.5, -.03, -.2, .7, .18, .6]]; P = ['#a8682c', '#8f4f26', '#b58436', '#7a4428', '#6f4c2c']; out['leafpile'] = [pack(leafy(960, pile, P, 900, .105, low=.7)), pack(leafy(960, pile, P, 260, .17, low=.7))]
    out['canopy'] = [canopy(9), canopy(4)]
    return out
def canopy(seg):      # an apartment house's awning over the pavement: a barrel of canvas (its colour by house) on brass posts; from the door (z 0) to the kerb (z -4.4)
    V, N, C, K, I = [], [], [], [], []
    def quad(a, b, c, d, n, col, paint=0):
        k = len(V); V.extend([a, b, c, d]); N.extend([n] * 4); C.extend([col] * 4); K.extend([paint] * 4); I.extend((k, k + 1, k + 2, k, k + 2, k + 3, k, k + 2, k + 1, k, k + 3, k + 2))
    w, D = 1.15, 4.4; A = [(-w * np.cos(i / seg * np.pi), 2.75 + .62 * np.sin(i / seg * np.pi)) for i in range(seg + 1)]
    for (x0, y0), (x1, y1) in zip(A, A[1:]): m = np.array([(x0 + x1) / 2, ((y0 + y1) / 2 - 2.75) * 1.8, 0]); quad((x0, y0, 0), (x0, y0, -D), (x1, y1, -D), (x1, y1, 0), m / np.linalg.norm(m), (235, 235, 235), 255); quad((x0, 2.75, -D), (x0, y0, -D), (x1, y1, -D), (x1, 2.75, -D), (0, 0, -1), (220, 220, 220), 255)
    for x in (-w, w): quad((x, 2.4, 0), (x, 2.4, -D), (x, 2.76, -D), (x, 2.76, 0), (np.sign(x), 0, 0), (215, 215, 215), 255)
    quad((-w, 2.4, -D), (w, 2.4, -D), (w, 2.76, -D), (-w, 2.76, -D), (0, 0, -1), (236, 228, 205))
    for x in (-w, w):
        for z in (-D + .05, -D * .5): [quad((x + a * .04, 0, z + b * .04), (x + a * .04, 2.5, z + b * .04), (x + c * .04, 2.5, z + d * .04), (x + c * .04, 0, z + d * .04), ((a + c) / 2, 0, (b + d) / 2), (176, 142, 70)) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    quad((-1.1, 0, .12), (-1.1, 2.6, .12), (1.1, 2.6, .12), (1.1, 0, .12), (0, 0, -1), (52, 40, 30)); quad((-.8, .25, .08), (-.8, 2.4, .08), (.8, 2.4, .08), (.8, .25, .08), (0, 0, -1), (150, 128, 84))
    o = pack((V, N, C, I)); k = np.zeros((len(V), 4), np.uint8); k[:, 1] = K; o['k'] = b64(k); return o


def main():
    out = {}
    for f, names in PARK.items():
        d = json.load(open(P('models/nyc', f + '.json'))); S = d['positionScale']
        for name, (asset, what) in names.items():
            near, far = d['assets'][asset], d['assets'].get(asset + '-lod1') or d['assets'][asset]; out[name] = [lod(near, S, what), lod(far, S, what)]
    T = json.load(open(P('models/nippon/tokyo-street.json')))
    for n in CITY: out[n] = T['assets'][n]
    out.update(grown())
    json.dump({'format': T['format'], 'note': 'Central Park’s drive: tools/centralpark_kit.py', 'sheet': T['sheet'], 'assets': out}, open(P('models/nyc/park-street.json'), 'w'))
    print(len(out), 'things,', os.path.getsize(P('models/nyc/park-street.json')) // 1024, 'KB')


if __name__ == '__main__': main()
