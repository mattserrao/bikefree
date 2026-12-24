#!/usr/bin/env python3
"""[paine treatment, 24 Dec 2026] Torres del Paine's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z): the Towers and the Horns as one closed rock (massif.py).
  python3 tools/paine/kit.py      → models/paine/paine.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from paine import massif
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 20      # (the mountains are kept at a twentieth of their size: a kit holds 655 m)


def packed(V, N, C): e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode(); return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


def crag(cell=46, tall=230):
    """Sheer walls want more than one face from foot to head: long ones are halved until none is more than `tall` metres high."""
    from citylib.grid_edit import Grid
    from scipy import ndimage
    G = Grid(os.path.join(ROOT, 'routes/scenes/paine-terrain.grid.bin.gz')); H = G.H; assert 'tools/paine/ground.py' in H['provenance'].get('edits', []), 'shape the ground first: tools/paine/ground.py'; c = G.coarse
    def land(x, y): la, lo = massif.latlon(x, y); return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1, mode='nearest')
    R = np.random.default_rng(9); gx, gy = np.meshgrid(np.arange(-3400, 5400, cell), np.arange(-3200, 5600, cell), indexing='ij'); gx = gx + R.uniform(-.27, .27, gx.shape) * cell; gy = gy + R.uniform(-.27, .27, gx.shape) * cell
    h, kd, cr, up = massif.rock(gx, gy); g = land(gx, gy); z = np.maximum(h, g - 140); P = np.dstack([gx, gy, z]); T = []
    for i in range(gx.shape[0] - 1):
        for j in range(gx.shape[1] - 1):
            I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if all(h[q] < g[q] - 25 for q in I): continue
            a, b, d, e = (P[q] for q in I); T += [(a, b, e), (b, d, e)] if abs(a[2] - d[2]) > abs(b[2] - e[2]) else [(a, b, d), (a, d, e)]
    out = []
    while T:
        t = T.pop(); L = [abs(t[k][2] - t[(k + 1) % 3][2]) for k in range(3)]; k = int(np.argmax(L))
        if L[k] < tall: out.append(t); continue
        a, b, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; m = (a + b) / 2; T += [(a, m, d), (m, b, d)]
    A = np.array(out); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; mid = A.mean(1); x, y, zz = mid.T; _, kd, cr, up = massif.rock(x, y); steep = np.hypot(n[:, 0], n[:, 1]) / (np.abs(n[:, 2]) + 1e-6)
    PAL = [[rgb(q) for q in s] for s in (('#a3685c', '#b97a6a', '#cb9080', '#ad7062'), ('#b9a58c', '#cbb89c', '#d9c8ac', '#c2ad92'), ('#33343c', '#3d3d45', '#2b2c33', '#45444a'), ('#6b625d', '#776d66', '#5e5753', '#80756c'))]
    stripe = np.sin(x * .021 + np.sin(y * .013) * 2) * np.cos(y * .024 + 1); w = np.clip(((stripe + 1) * 2 + R.uniform(-.5, .5, len(x))).astype(int), 0, 3)      # (long stains down the walls)
    # the Horns' caps: black slate over pale granite, its foot ragged and dipping to the right
    s = x * massif.A[0] + y * massif.A[1]; line = 2790 - .085 * s + 70 * np.sin(s / 170) + 45 * np.sin(s / 61 + y / 90); kd = np.where((kd == 1) & (zz > line - np.where(np.abs(s) > 1150, 330, 0)), 2, kd)
    C = np.array([PAL[k][q] for k, q in zip(kd, w)]) * (1 - .30 * cr[:, None]) * R.uniform(.95, 1.05, (len(x), 1)); snow = (steep < 1.0) & (zz > 1500) | (steep < 1.7) & (cr > .45) & (zz > 2300); C[snow] = rgb('#eef3f8')
    V = np.dstack([A[..., 0], A[..., 2], -A[..., 1]]).reshape(-1, 3) / S; N = np.repeat(np.c_[n[:, 0], n[:, 2], -n[:, 1]], 3, 0); assert np.abs(V).max() * SCALE < 32767; return packed(V, N, np.repeat(C, 3, 0))


KIT = {}


def main():
    A = {'pn_crag': crag()}; print('pn_crag', A['pn_crag']['triangles'])
    for n, f in KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:16}', *T)
    out = os.path.join(ROOT, 'models/paine/paine.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Torres del Paine (paine treatment, 24 Dec 2026) — tools/paine/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
