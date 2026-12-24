#!/usr/bin/env python3
"""[castillo treatment, 24 Dec 2026] Cerro Castillo's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z): the crown of black turrets as one closed rock (massif.py),
and the small things of the road: small.py.
  python3 tools/castillo/kit.py      → models/castillo/castillo.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from castillo import massif
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 20      # (the mountain is kept at a twentieth of its size: a kit holds 655 m)


def packed(V, N, C): e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode(); return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


def land_of():
    from citylib.grid_edit import Grid
    from scipy import ndimage
    G = Grid(os.path.join(ROOT, 'routes/scenes/castillo-terrain.grid.bin.gz')); H = G.H; assert 'tools/castillo/ground.py' in H['provenance'].get('edits', []), 'shape the ground first: tools/castillo/ground.py'; c = G.coarse
    def land(x, y): la, lo = massif.latlon(x, y); return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1, mode='nearest')
    return land


def crown(cell=30, tall=120):
    land = land_of(); R = np.random.default_rng(9); g = np.arange(-2520, 2521, cell, float); gx, gy = np.meshgrid(g, g, indexing='ij'); gx = gx + R.uniform(-.3, .3, gx.shape) * cell; gy = gy + R.uniform(-.3, .3, gx.shape) * cell
    h = massif.crown(gx, gy)[0]; low = land(gx, gy); z = np.maximum(h, low - 120); P = np.dstack([gx, gy, z]); T = []
    for i in range(len(g) - 1):
        for j in range(len(g) - 1):
            I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if all(h[q] < low[q] - 20 for q in I): continue
            a, b, d, e = (P[q] for q in I); T += [(a, b, e), (b, d, e)] if abs(a[2] - d[2]) > abs(b[2] - e[2]) else [(a, b, d), (a, d, e)]
    out = []
    while T:
        t = T.pop(); L = [abs(t[k][2] - t[(k + 1) % 3][2]) for k in range(3)]; k = int(np.argmax(L))
        if L[k] < tall: out.append(t); continue
        a, b, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; m = (a + b) / 2; T += [(a, m, d), (m, b, d)]
    A = np.array(out); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; x, y, zz = A.mean(1).T; _, up, cl, r = massif.crown(x, y); steep = np.hypot(n[:, 0], n[:, 1]) / (np.abs(n[:, 2]) + 1e-6)
    PAL = np.array([rgb(q) for q in ('#37353a', '#424046', '#2e2c31', '#4d484b', '#5b5150')]); bed = np.sin(zz / 31 + x / 260 + np.sin(y / 170)) + R.uniform(-.7, .7, len(x)); w = np.clip(((bed + 1.6) * 1.35).astype(int), 0, 4)      # (beds of lava, one on another, a rusty one here and there)
    C = PAL[w] * R.uniform(.93, 1.07, (len(x), 1)) * (.92 + .22 * up[:, None]); line = 1545 + 90 * np.sin(x / 210) * np.sin(y / 170); snow = (zz > line) & ((steep < 1.0) | (cl > .62) & (steep < 2.0) & (zz < 1900)); C[snow] = rgb('#e9eff5'); C[snow & (cl > .5)] = rgb('#dbe6ef')
    V = np.dstack([A[..., 0], A[..., 2], -A[..., 1]]).reshape(-1, 3) / S; N = np.repeat(np.c_[n[:, 0], n[:, 2], -n[:, 1]], 3, 0); assert np.abs(V).max() * SCALE < 32767; return packed(V, N, np.repeat(C, 3, 0))


def main():
    from castillo import small
    A = {'cs_corona': crown()}; print('cs_corona', A['cs_corona']['triangles'])
    for n, f in small.KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:16}', *T)
    out = os.path.join(ROOT, 'models/castillo/castillo.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Cerro Castillo (castillo treatment, 24 Dec 2026) — tools/castillo/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
