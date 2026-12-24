#!/usr/bin/env python3
"""[hunza treatment, 24 Dec 2026] Hunza's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z): the Passu Cones as one closed rock (cones.py), and the things of the road: small.py.
  python3 tools/hunza/kit.py      → models/hunza/hunza.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from hunza import Road, cones
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 20      # (the mountains are kept at a twentieth of their size: a kit holds 655 m)


def packed(V, N, C): e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode(); return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


def land_of():
    from citylib.grid_edit import Grid
    from scipy import ndimage
    G = Grid(os.path.join(ROOT, 'routes/scenes/hunza-terrain.grid.bin.gz')); H = G.H; assert 'tools/hunza/ground.py' in H['provenance'].get('edits', []), 'shape the ground first: tools/hunza/ground.py'; c = G.coarse
    def land(x, y): la, lo = cones.latlon(x, y); return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1, mode='nearest')
    return land


def rocks(cell=8, k=3):
    """The range as one skin: its shape worked out every 8 m, its corners every 24 m (halfway more often where it is steep), its light and folds from the fine shape."""
    from scipy import ndimage
    land = land_of(); R = np.random.default_rng(3); x0, y0 = -6500., -1500.; gx, gy = np.mgrid[0:1560, 0:400] * float(cell); gx, gy = gx + x0, gy + y0; H, deep = cones.heights(gx, gy, cell); low = land(gx, gy); z = np.maximum(H, low - 60)
    nx, ny = np.gradient(ndimage.gaussian_filter(z, .7), cell); wide, close = ndimage.gaussian_filter(z, 210 / cell), ndimage.gaussian_filter(z, 48 / cell); at = lambda f, x, y: ndimage.map_coordinates(f, [(x - x0) / cell, (y - y0) / cell], order=1, mode='nearest')
    X, Y = (v[::k, ::k].copy() for v in (gx, gy)); j = .28 * k * cell; X[1:-1, 1:-1] += R.uniform(-j, j, X[1:-1, 1:-1].shape); Y[1:-1, 1:-1] += R.uniform(-j, j, X[1:-1, 1:-1].shape); P = np.dstack([X, Y, at(z, X, Y)]); keep = at(H, X, Y) > at(low, X, Y) - 14; I, J = np.nonzero(keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:])
    a, b, c, d = P[I, J], P[I + 1, J], P[I + 1, J + 1], P[I, J + 1]; q = (np.abs(a[:, 2] - c[:, 2]) > np.abs(b[:, 2] - d[:, 2]))[:, None, None]; T = np.concatenate([np.where(q, np.stack([a, b, d], 1), np.stack([a, b, c], 1)), np.where(q, np.stack([b, c, d], 1), np.stack([a, c, d], 1))])
    W = Road(); eyes = np.array([(*(float(v) for v in cones.xy(*W.at(m))), W.ele(m) + 30) for m in range(0, 29480, 400)])
    def seen(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = T.mean(1); return (((eyes[:, None] - m[None]) * n[None]).sum(2) > 0).any(0)
    T = T[seen(T)]      # (what looks north is never seen from the road)
    for _ in range(3):      # long triangles on the steep are halved, the new corner laid on the true shape
        L = np.stack([np.abs(T[:, i, 2] - T[:, (i + 1) % 3, 2]) for i in range(3)], 1); e = L.argmax(1); cut = L.max(1) > 74; B = T[cut]; e = e[cut]; r = np.arange(len(B)); p, u, v = B[r, e], B[r, (e + 1) % 3], B[r, (e + 2) % 3]; m = (p + u) / 2; m[:, 2] = m[:, 2] * .35 + at(z, m[:, 0], m[:, 1]) * .65; T = np.concatenate([T[~cut], np.stack([p, m, v], 1), np.stack([m, u, v], 1)])
    T = T[seen(T)]; X, Y, Z = T[..., 0], T[..., 1], T[..., 2]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; v = np.stack([-at(nx, X, Y), -at(ny, X, Y), np.ones(X.shape)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); N = v * .72 + n[:, None] * .28; N /= np.linalg.norm(N, axis=2, keepdims=True)
    hollow = np.clip((at(wide, X, Y) - Z) / 300, -.6, 1) * .55 + np.clip((at(close, X, Y) - Z) / 46, -.7, 1) * .45; f = at(deep, X, Y); steep = np.hypot(N[..., 0], N[..., 1]) / N[..., 2]
    bed = (np.sin(Z / 38 + X / 800 + np.sin(Y / 300)) * .5 + .5)[..., None]; C = rgb('#7d6f5e') * (1 - bed) + rgb('#94846d') * bed; warm = np.clip(np.sin(Z / 103 + X / 1500) * 1.7 - .8, 0, 1)[..., None] * .55; C = C * (1 - warm) + rgb('#a58f72') * warm
    scree = (np.clip((1.15 - steep) / .3, 0, 1) * np.clip((3080 - Z) / 160, 0, 1))[..., None] * .8; C = C * (1 - scree) + rgb('#a09281') * scree; C = C * np.clip(1.0 - .50 * hollow - .34 * f, .36, 1.3)[..., None] * R.uniform(.97, 1.03, (len(T), 1, 1))
    snow = (np.clip((Z - 3330 - 120 * np.sin(X / 260)) / 80, 0, 1) * np.clip((f - .16) / .2, 0, 1) * np.clip((2.6 - steep) / .5, 0, 1))[..., None]; C = C * .86; C = C * (1 - snow) + rgb('#d8dfe6') * snow
    V = np.stack([X, Z, -Y], 2).reshape(-1, 3) / S; N = np.stack([N[..., 0], N[..., 2], -N[..., 1]], 2).reshape(-1, 3); assert np.abs(V).max() * SCALE < 32767, np.abs(V).max(); return packed(V, N, C.reshape(-1, 3))


def main():
    from hunza import small
    out = os.path.join(ROOT, 'models/hunza/hunza.json'); A = {}; only = sys.argv[1:]
    if only and os.path.exists(out): A = {k: v for k, v in json.load(open(out))['assets'].items()}
    if not only or 'hz_cones' in only: A['hz_cones'] = rocks(); print('hz_cones', A['hz_cones']['triangles'])
    for n, f in small.KIT.items():
        if only and n not in only: continue
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:16}', *T)
    os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Hunza (hunza treatment, 24 Dec 2026) — tools/hunza/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
