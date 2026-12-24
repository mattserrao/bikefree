#!/usr/bin/env python3
"""[chalten treatment, 24 Dec 2026] Fitz Roy's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z): the granite wall (massif.py) and the small things of the road and the village (small.py, houses.py).
  python3 tools/chalten/kit.py [--look out.jpg]      → models/chalten/chalten.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from chalten import massif
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 20      # (the mountain is kept at a twentieth of its size: a kit holds 655 m)
GRANITE = [rgb(q) for q in ('#a98f7c', '#957f70', '#b89c86', '#826f64', '#a38673')]; SNOW, BLUE, DARK, LOWROCK = rgb('#f1f4f8'), rgb('#d3e0ea'), rgb('#6f6058'), rgb('#7a6a5c')


def packed(V, N, C): e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode(); return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


def wall():
    """→ triangles (n, 3, [u, v, z]) and their colours. Closed columns; the back of each, which no rider sees, left out only where another column stands behind it."""
    R = np.random.default_rng(12); T, C = [], []
    def tri3(a, b, c, col): T.append((a, b, c)); C.append(col)
    for q in massif.columns():
        P = np.array(q['ring']); n = len(P); u0, v0 = q['at']; H = q['top'] - massif.LOW; base = GRANITE[int(R.integers(0, 5))] * .35 + GRANITE[0] * .65; base = (base if q['name'] in ('fitz', 'poincenot', 'torre') else base * .60 + rgb('#7d726b') * .32) * (1 + .06 * q['tint']); shift = q['lean']
        rings = [np.c_[u0 + P[:, 0] * w * j + shift * (z - massif.LOW), v0 + P[:, 1] * w * j, np.full(n, z) + (R.uniform(-.13, .13, n) * H if k == 2 else R.uniform(-.06, .06, n) * H if k == 3 else R.uniform(-90, 0, n) if k == 1 else 0)] for k, (z, w) in enumerate(zip((q['foot'], massif.LOW, massif.LOW + H * .46, massif.LOW + H * .80, q['top']), q['wide'])) for j in [R.uniform(*((.84, 1.12) if k == 2 and q['name'] != 'fitz' and not q['ice'] else (.93, 1.07)), n) if k else np.ones(n)]]
        far = (P[:, 0] * math.cos(q['to']) + P[:, 1] * math.sin(q['to'])); far = (far.max() - far) / (np.ptp(far) + 1e-9); rings[-1][:, 2] -= H * q['cut'] * far
        if q['name'] == 'fitz' and v0 > 0: rings[-1][:, 2] = [float(np.interp(x, massif.U0, massif.Z0)) - massif.DOWN - max(0, (y - v0) * -.35) + R.uniform(-10, 4) for x, y in rings[-1][:, :2]]      # (the great pillars' heads lie on the mountain's outline)
        # (the head: a slanting cut, its high edge on one side)
        for i in range(n):      # one face of the pillar: ribs and cracks that run its whole height, each strip its own shade
            j = (i + 1) % n; L = float(np.linalg.norm(P[j] - P[i])); s = max(1, round(L / 84)); X = np.r_[0, np.sort((np.arange(1, s) + R.uniform(-.44, .44, s - 1)) / s), 1]; out = np.array([P[j][1] - P[i][1], -(P[j][0] - P[i][0]), 0.]); out /= np.linalg.norm(out) + 1e-9; deep = np.r_[0, [(-1) ** k * R.uniform(6, 24) - 6 for k in range(s - 1)], 0]; shade = np.where(deep[:-1] + deep[1:] < -8, .82, 1.) * R.uniform(.92, 1.08, s)
            E = [[r[i] + (r[j] - r[i]) * x + out * d * (np.linalg.norm(r[j] - r[i]) / (L + 1e-9)) for x, d in zip(X, deep)] for r in rings]
            for k in range(4):
                for m in range(s): c = base * shade[m] * (.96 + .03 * k) * R.uniform(.97, 1.03); tri3(E[k][m], E[k][m + 1], E[k + 1][m + 1], c); tri3(E[k][m], E[k + 1][m + 1], E[k + 1][m], c * R.uniform(.96, 1.03))
        mid = rings[-1].mean(0); mid[2] += H * .012; white = q['top'] < 2150 and q['name'] != 'fitz' or q['name'] in ('adela', 'adelas')
        for i in range(n): tri3(rings[-1][i], rings[-1][(i + 1) % n], mid, SNOW if white else base * 1.12)
        if q['ice']:      # (the ice mushroom: rime that hangs over the edges)
            k = 9; r = np.linalg.norm(rings[-1][:, :2] - mid[:2], axis=1).max() * .92; z = q['top']; u1, v1 = mid[:2]; L = [[(u1 + r * f * math.cos(a) * R.uniform(.9, 1.1), v1 + r * f * math.sin(a), z + g + R.uniform(-46, 24)) for a in np.linspace(0, math.tau, k, endpoint=False)] for f, g in ((.98, -330 + 210 * (R.uniform() < .5)), (1.10, -120), (.92, -30), (.36, 66))]
            for p, w in zip(L, L[1:]):
                for i in range(k): j = (i + 1) % k; tri3(p[i], p[j], w[j], SNOW); tri3(p[i], w[j], w[i], SNOW * .98)
            [tri3(L[-1][i], L[-1][(i + 1) % k], (u1 + 14, v1, z + 96), SNOW) for i in range(k)]
    return np.array(T, float), np.array(C, float)


def apron(cell=62):
    """The feet of the wall: one surface, cut finer where it is steep, its rim deep under the land."""
    R = np.random.default_rng(5); U, W = np.arange(-6200, 4001, cell, float), np.arange(-3300, 700, cell, float); gu, gv = np.meshgrid(U, W, indexing='ij'); gu = gu + R.uniform(-.32, .32, gu.shape) * cell; gv = gv + R.uniform(-.32, .32, gu.shape) * cell; h, gully = massif.foot(gu, gv); P = np.dstack([gu, gv, h]); T = []
    land = land_of(); e, n_ = massif.en(gu, gv); low = land(e, n_); P[..., 2] = np.maximum(h, low - 130); bare = h < low - 25
    for i in range(len(U) - 1):
        for j in range(len(W) - 1):
            I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if all(bare[q] for q in I): continue
            a, b, c, d = (P[q] for q in I); T += [(a, b, d), (b, c, d)] if abs(a[2] - c[2]) > abs(b[2] - d[2]) else [(a, b, c), (a, c, d)]
    A = np.array(T); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); c = A.mean(1); _, g = massif.foot(c[:, 0], c[:, 1]); steep = np.hypot(n[:, 0], n[:, 1]) / (np.abs(n[:, 2]) + 1e-6)
    z = c[:, 2]; k = np.clip((z - 600) / 500, 0, 1)[:, None]; C = (LOWROCK * (1 - k) + DARK * k) * R.uniform(.90, 1.10, (len(z), 1)); line = 905 + 150 * massif.noise(c[:, 0], c[:, 1], 420, 9) - 300 * g; w = (z > line) & ((g > .36) | (steep < .5) & (z > 960)) & (steep < 2.4); C[w] = SNOW; C[w & (g > .55)] = BLUE * .5 + SNOW * .5; return A, C


def land_of():
    from citylib.grid_edit import Grid
    from scipy import ndimage
    G = Grid(os.path.join(ROOT, 'routes/scenes/chalten-terrain.grid.bin.gz')); H = G.H; c = G.coarse
    if 'tools/chalten/ground.py' not in H['provenance'].get('edits', []): print('NOTE: the ground is not shaped yet (tools/chalten/ground.py)')
    def land(x, y): la, lo = massif.latlon(x, y); return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1, mode='nearest')
    return land


def crag():
    A, C = wall(); B, D = apron(); T = np.r_[A, B]; col = np.r_[C, D]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1; T, col, n = T[ok], col[ok], (n / np.maximum(L, 1e-9)[:, None])[ok]
    e, m = massif.en(T[..., 0], T[..., 1]); z = T[..., 2]; ne, nn = massif.en(n[:, 0], n[:, 1]); V = np.dstack([e, z, -m]).reshape(-1, 3) / S; N = np.repeat(np.c_[ne, n[:, 2], -nn], 3, 0); assert np.abs(V).max() * SCALE < 32767; return packed(V, N, np.repeat(col, 3, 0)), (T, n, col)


def look(TT, path, dist=13700, eye=(0, 420), W=1500, H=620, fov=34):
    """A quick drawing of the wall from the road, without the game: for shaping it."""
    import cv2
    T, n, col = TT; sun = np.array([.62, -.72, .30]); sun /= np.linalg.norm(sun); f = W / 2 / math.tan(math.radians(fov / 2)); P = T.copy(); P[..., 0] -= eye[0]; P[..., 1] += dist; P[..., 2] -= eye[1]; im = np.full((H, W, 3), (214, 170, 120), np.uint8); face = (n * P[:, 0]).sum(1) < 0; o = np.argsort(-P[:, :, 1].mean(1)); X = W / 2 + f * P[..., 0] / P[..., 1]; Y = H - 40 - f * P[..., 2] / P[..., 1]
    for i in o:
        if not face[i]: continue
        s = .42 + .78 * max(0, float(n[i] @ sun)); cv2.fillConvexPoly(im, np.round(np.c_[X[i], Y[i]] * 16).astype(np.int32), tuple(float(v) for v in np.clip(col[i] * s, 0, 255)[::-1]), cv2.LINE_AA, 4)
    cv2.imwrite(path, im)


def main():
    a, TT = crag(); A = {'ch_muro': a}; print('ch_muro', a['triangles'])
    if '--look' in sys.argv: p = sys.argv[sys.argv.index('--look') + 1]; look(TT, p, eye=(-1300, 420), fov=36); look(TT, p.replace('.jpg', '-near.jpg'), dist=9400, eye=(-300, 420), fov=36); return
    from chalten.small import KIT
    for n, f in KIT.items():
        T = []
        for l in range(3):
            m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
            if l == 0:      # (what gives light of its own, drawn apart: kit-place.js "<asset>-glow")
                I = np.array(m.I).reshape(-1, 3); g = np.array([m.K[t[0]][0] for t in I]) > 100
                if g.any(): m2 = M(7); m2.V = [np.array(v) + np.array(n_) * .012 for v, n_ in zip(m.V, m.N)]; m2.N, m2.C, m2.K, m2.I = m.N, m.C, m.K, list(I[g].reshape(-1)); A[n + '-glow'] = m2.out()
        print(f'{n:16}', *T)
    out = os.path.join(ROOT, 'models/chalten/chalten.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Fitz Roy (chalten treatment, 24 Dec 2026) — tools/chalten/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
