#!/usr/bin/env python3
"""[dades treatment, 26 Dec 2026] Red rock that breaks out of the slopes beside the road, as placed models with the fingers' own skin ("…_vrachos", js/engine/weathered-rock.js): long backs of bedded rock worn round, a pair of stumps, a lone knob; with them the old kit's kilometre stone.
   python3 tools/dades/outcrop_kit.py      → models/dades/place.json"""
import base64, gzip, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import noise
from dades.rock_kit import paint
from dades.way import S, ROOT
SCALE = 50
#        half its length, height, half its depth, clefts across it (where, how wide), seed
SHAPES = {'a': (8.5, 5.2, 3.8, ((-2.6, .9), (3.8, .7)), 3), 'b': (12.5, 7.4, 4.8, ((-5.5, .9), (.8, 1.2), (6.6, .8)), 14), 'c': (5.2, 8.6, 3.8, ((.6, .8),), 25), 'd': (14.5, 4.6, 4.4, ((-7.5, .8), (-1.4, .7), (5, 1.1)), 36), 'e': (4.2, 5.4, 3.4, (), 47)}


def field(X, Y, Z, q):
    """under 0: rock; −z is its face to the road"""
    a, h, b, cuts, sd = q; u = X + .8 * noise(Y * 1.4, Z, 5, sd + 1); top = h * (.74 + .26 * np.cos(np.clip(u / a, -1, 1) * 2.0 + .5 * math.sin(sd))) * (1 + .22 * noise(u, 0 * u, 4.6, sd + 2)); t = np.clip((Y + 2.5) / (h + 2.5), 0, 1.2); r = 1.10 - .34 * t ** 1.8
    D = ((np.abs(u) / (a * r)) ** 3 + (np.abs(Z) / (b * r)) ** 3) ** (1 / 3) - 1; D = D * b * .9; roof = Y - top; k = 1.3; m = np.clip(.5 + .5 * (D - roof) / k, 0, 1); D = roof * (1 - m) + D * m + k * m * (1 - m)      # (rounded where face and back meet)
    bed = (Y + .5 * noise(X, Z, 12, sd + 3)) / 1.75; j = np.floor(bed); f = bed - j; D += .30 * noise(X * .5 + j * 13, Z, 6, sd + 4) + .30 * S(.16, 0, np.minimum(f, 1 - f)) - .10; D += .34 * noise(X, Y + Z, 2.6, sd + 5) + .14 * noise(X + Z, Y, 1.1, sd + 6)
    for c, w in cuts: D = np.maximum(D, (1 - np.abs(u - c - .12 * Y) / w) * 1.9 * S(-1.5, 2.5, Y) - .2)
    return D


def cut(q, c):
    from skimage.measure import marching_cubes
    a, h, b, _, sd = q; g = [np.arange(lo, hi + c, c) for lo, hi in ((-a * 1.3 - 1, a * 1.3 + 1), (-5.4, h * 1.3 + 1), (-b * 1.4 - 1, b * 1.4 + 1))]; X, Y, Z = np.meshgrid(*g, indexing='ij'); D = field(X, Y, Z, q); raw = D.copy()
    for k in (0, -1): D[k] = np.maximum(D[k], .3); D[:, k] = np.maximum(D[:, k], .3); D[:, :, k] = np.maximum(D[:, :, k], .3)
    V, I, _, _ = marching_cubes(D, 0., spacing=(c, c, c)); V += [x[0] for x in g]; I = I[V[:, 1][I].max(1) > -4.9]; f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); n = np.zeros_like(V); [np.add.at(n, I[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    probe = lambda d: ndimage.map_coordinates(raw, [(V[:, k] + n[:, k] * d - g[k][0]) / c for k in range(3)], order=1, mode='nearest')
    if probe(1.).mean() < 0: n, I = -n, I[:, [0, 2, 1]]
    u, y, z = V.T; C = paint(u * 5 + sd * 90, y * 4.5, z * 5, n[:, 1], h) * (.5 + .5 * np.clip(probe(1.1) / 1.0, 0, 1))[:, None] * (.82 + .18 * S(-.5, 1.6, y))[:, None]; I = I.ravel(); e = lambda v, t: base64.b64encode(v.astype(t).tobytes()).decode(); return {'position': e(np.round(V[I] * SCALE / 2) * 2, '<i2'), 'normal': e(np.round(n[I] * 24) * 5, 'i1'), 'color': e(np.clip(np.round((C[I] * .86 + 30) / 6) * 6, 0, 252), 'u1'), 'triangles': len(I) // 3, 'osTrim': base64.b64encode(bytes(len(I))).decode()}


def main():
    A = {}
    for k, q in SHAPES.items():
        for l, c in enumerate((.68, 1.25, 2.4)): A[f'dd_banc{k}_vrachosbeds' + ('' if not l else f'-lod{l}')] = cut(q, c)
        print(k, [A[f'dd_banc{k}_vrachosbeds' + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    old = json.load(open(os.path.join(ROOT, 'models/maghreb/dades.json')))['assets']; A.update({k: v for k, v in old.items() if k.startswith('ma_borne')}); f = os.path.join(ROOT, 'models/dades/place.json')
    json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Dadès Gorge: tools/dades/outcrop_kit.py', 'assets': A}, open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')


if __name__ == '__main__': main()
