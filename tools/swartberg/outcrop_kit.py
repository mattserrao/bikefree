#!/usr/bin/env python3
"""[swartberg treatment, 26 Dec 2026] Red rock that breaks out of the slopes over the bends and in the high valley, as placed models in the gorge's own folded skin ("…_vrachosfold", js/engine/weathered-rock.js): five outcrops for the roadside, four towers 15–30 m high (larger than life, the owner's choice); with them what is kept of the old kit (wind pump, church, donkey cart, stall, flag).
   python3 tools/swartberg/outcrop_kit.py      → models/swartberg/place.json"""
import base64, gzip, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import noise
from swartberg.rock_kit import RED, RUST, OCHRE, CREAM, DEEP, rgb
from swartberg.way import S, ROOT
SCALE = 50
#        half its length, height, half its depth, clefts across it (where, how wide), seed, how much it leans, how pointed
SHAPES = {'klipa': (8.5, 5.4, 3.8, ((-2.6, .9), (3.8, .7)), 3, .10, .2), 'klipb': (12., 7.6, 4.8, ((-5.5, .9), (.8, 1.2), (6.6, .8)), 14, .14, .2), 'klipc': (5.2, 9.0, 3.8, ((.6, .8),), 25, .18, .3), 'klipd': (14., 4.8, 4.4, ((-7.5, .8), (-1.4, .7), (5, 1.1)), 36, .08, .1), 'klipe': (4.4, 5.8, 3.4, (), 47, .2, .3), 'klipl': (3.1, 2.3, 2.0, (), 47, .02, -.12),
          'toringa': (7.0, 23., 6.0, ((-1.6, 1.0), (3.2, .8)), 58, .10, .34), 'toringb': (11., 16., 6.5, ((-4.6, 1.1), (2.2, 1.4)), 69, .16, .4), 'toringc': (6.0, 27., 5.4, ((.8, .8),), 80, .06, .30), 'toringd': (15., 19., 7.0, ((-7., 1.2), (-.4, 1.0), (6.8, 1.6)), 91, .12, .36)}


def field(X, Y, Z, q):
    """under 0: rock; −z is its face to the road"""
    a, h, b, cuts, sd, lean, point = q; g = h / 6.; u = X - lean * Y + .8 * noise(Y * 1.2, Z, 5 + g, sd + 1); w = Z + .5 * noise(Y * 1.2 + 40, X, 6 + g, sd + 7); top = h * (.72 + .28 * np.cos(np.clip(u / a, -1, 1) * 2.1 + .5 * math.sin(sd))) * (1 + .24 * noise(u, 0 * u, 4.2 + g, sd + 2)); t = np.clip((Y + 2.5) / (h + 2.5), 0, 1.2); r = np.maximum(.16, 1.14 - (.30 + point) * t ** 1.5)
    D = ((np.abs(u) / (a * r)) ** 3.4 + (np.abs(w) / (b * r)) ** 3.4) ** (1 / 3.4) - 1; D = D * b * .9; roof = Y - top; k = .9; m = np.clip(.5 + .5 * (D - roof) / k, 0, 1); D = roof * (1 - m) + D * m + k * m * (1 - m)
    # beds stood on end: slabs side by side, each to a height of its own
    s = (u + .22 * Y + .7 * noise(Y, Z, 9, sd + 3)) / 1.7; j = np.floor(s); f = s - j; D += .55 * noise(j * 13., 0 * j, 3, sd + 4) * S(0, h * .5, Y) + .42 * S(.16, 0, np.minimum(f, 1 - f)) - .10; D += .36 * noise(X, Y + Z, 2.6, sd + 5) + .15 * noise(X + Z, Y, 1.1, sd + 6)
    for c, wd in cuts: D = np.maximum(D, (1 - np.abs(u - c - .06 * Y) / wd) * 1.9 * S(-1.5, 2.5, Y) - .2)
    return D


def paint(u, h, v, up, sd):
    s = (u + .22 * h) / 1.7; j = np.floor(s); R = np.random.default_rng(sd).random(512); b = R[(j.astype(int) * 7) % 512]; n = noise(u, v + h, 9, 41); C = RED + (RUST - RED) * np.clip(.3 + .6 * b + .4 * n, 0, 1)[:, None]; C = C + (OCHRE - C) * (S(.6, .85, b) * .55)[:, None]; C = C + (CREAM - C) * (S(.9, .97, b) * .5)[:, None]; C = C + (DEEP - C) * (S(.28, .05, b) * .55)[:, None]; C = C + (rgb('#a5785c') - C) * .38; return C * (1 + .07 * noise(u * 2, h * 2, 3, 42))[:, None]      # (paler than the gorge: they stand on tan slopes)


def mesh(q, c):
    """corners, triangles, normals, colours of a shape, cut from cubes c metres wide"""
    from skimage.measure import marching_cubes
    a, h, b, _, sd, lean, _p = q; g = [np.arange(lo, hi + c, c) for lo, hi in ((-a * 1.4 - 1, a * 1.4 + 1 + lean * h), (-6.4, h * 1.35 + 1), (-b * 1.5 - 1, b * 1.5 + 1))]; X, Y, Z = np.meshgrid(*g, indexing='ij'); D = field(X, Y, Z, q); raw = D.copy()
    for k in (0, -1): D[k] = np.maximum(D[k], .3); D[:, k] = np.maximum(D[:, k], .3); D[:, :, k] = np.maximum(D[:, :, k], .3)
    V, I, _, _ = marching_cubes(D, 0., spacing=(c, c, c)); V += [x[0] for x in g]; I = I[V[:, 1][I].max(1) > -5.9]; f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); n = np.zeros_like(V); [np.add.at(n, I[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    probe = lambda d: ndimage.map_coordinates(raw, [(V[:, k] + n[:, k] * d - g[k][0]) / c for k in range(3)], order=1, mode='nearest')
    if probe(1.).mean() < 0: n, I = -n, I[:, [0, 2, 1]]
    u, y, z = V.T; C = paint(u, y, z, n[:, 1], sd) * (.48 + .52 * np.clip(probe(1.1) / 1.0, 0, 1))[:, None] * (.82 + .18 * S(-.5, 1.6, y))[:, None]; return V, I, n, C


def cut(q, c):
    V, I, n, C = mesh(q, c); I = I.ravel(); e = lambda v, t: base64.b64encode(v.astype(t).tobytes()).decode(); return {'position': e(np.round(V[I] * SCALE / 2) * 2, '<i2'), 'normal': e(np.round(n[I] * 24) * 5, 'i1'), 'color': e(np.clip(np.round(C[I] * .94 / 6) * 6, 0, 252), 'u1'), 'triangles': len(I) // 3, 'osTrim': base64.b64encode(bytes(len(I))).decode()}


def main():
    A = {}
    for k, q in SHAPES.items():
        for l, c in enumerate((.70, 1.3, 2.5) if q[1] < 12 else (.95, 1.9, 3.8)): A[f'sb_{k}_vrachosfold' + ('' if not l else f'-lod{l}')] = cut(q, c)
        print(k, [A[f'sb_{k}_vrachosfold' + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    old = json.load(open(os.path.join(ROOT, 'models/kaap/swartberg.json')))['assets']; A.update({k: v for k, v in old.items() if k.split('-')[0] in ('za_windpomp', 'za_kerk', 'za_donkiekar', 'za_kraam', 'za_vlag')}); f = os.path.join(ROOT, 'models/swartberg/place.json')
    json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Swartberg Pass: tools/swartberg/outcrop_kit.py', 'assets': A}, open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')


if __name__ == '__main__': main()
