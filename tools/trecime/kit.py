#!/usr/bin/env python3
"""[trecime treatment, 24 Dec 2026] The Tre Cime's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z): the three towers (massif.py) and the small things of the road (small.py).
  python3 tools/trecime/kit.py [--look out.jpg]      → models/trecime/trecime.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from trecime import massif
from trecime.massif import noise
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 20      # (the towers are kept at a twentieth of their size: a kit holds 655 m)
PALE, GREY, OCHRE, STREAK, LEDGE, SNOW = (rgb(q) for q in ('#cdbfa8', '#a9a196', '#d8b384', '#716a64', '#d9d0bf', '#f1f3f5'))


def packed(V, N, C): e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode(); return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


def tower(q):
    """One tower as a closed skin: rings of rock, one above the other. Chimneys and pillars run its whole height, level ledges cross them, the head is cut to the outline. → triangles (n, 3, [u, v, z]), colours"""
    R = np.random.default_rng(q['seed']); a, b = q['a'], q['b']; U, Z = np.array(q['sky'], float).T; low = massif.BASE - 90; big = a > 100
    # the way round: close steps on the front, wide ones behind (no rider sees it)
    A = [];  t = math.pi * 1.0; step = (13 if big else 15) / (a + b) * 2
    while t < math.tau: A.append(t); t += step * R.uniform(.72, 1.28) * (1 if abs(math.sin(t)) > .1 else .8)
    back = list(np.linspace(0, math.pi, 13)[:-1] + .02); A = np.array(back + A); n = len(A); p = 4.2 if big else 3.; ca, sa = np.cos(A), np.sin(A); r0 = (np.abs(ca / a) ** p + np.abs(sa / b) ** p) ** (-1 / p); ex, ey = r0 * ca, r0 * sa; run = np.r_[0, np.cumsum(np.hypot(np.diff(ex), np.diff(ey)))]
    # pillars: stretches of wall that stand out or back as one; chimneys: deep narrow clefts between some of them
    out = np.zeros(n); i = 0
    while i < n: w = int(R.integers(2, 7 if big else 4)); out[i:i + w] = R.uniform(-1, 1); i += w
    out = out * (13 if big else 6); deep = np.zeros(n); k = 12
    while k < n - 2: deep[k] = R.uniform(.35, 1) ** 1.6 * (30 if big else 13); deep[k + 1 if k + 1 < n else k] = deep[k] * R.uniform(.15, .6); k += int(R.integers(6, 15) if big else R.integers(4, 8))
    # the levels: ledges at uneven heights, the wall between two of them cut once or twice more
    top = Z.max(); L = [(low, 0.)]; z = massif.BASE - 20; inset = 0.; ends = np.where(deep > 0, R.uniform(.35, 1.3, n), 9)
    while z < top - 12:
        L.append((z, inset)); g = R.uniform(34, 104) if big else R.uniform(30, 70); m = max(1, round(g / 34)); [L.append((z + g * (j + 1) / m, inset)) for j in range(m)]; z += g; inset += R.uniform(1.5, 6) * (1 if big else .6)
        if R.uniform() < .22: inset += 9 if big else 4
    L.append((top + 1, inset)); rows = []; wob = R.uniform(0, 99)
    for z, ins in L:
        h = (z - low) / (top - low); spread = 1 + (q['foot'] - 1) * max(0, 1 - h * 2.4) ** 1.6; e = out * (.55 + .45 * noise(run, run * 0 + z, 70, q['seed'])) - deep * (.7 + .5 * noise(run, run * 0 + z, 90, q['seed'] + 1)) * np.clip((ends - h) * 6, .12, 1) - ins + 4 * noise(run, run * 0 + z, 60, q['seed'] + 2); r = np.maximum(r0 * spread + e, r0 * .30)
        x, y = r * ca, r * sa; s = np.interp(x, U, Z) + (24 if big else 12) * noise(np.floor((x + wob) / 21) * 37, y * 0 + q['seed'], 11, 4) - np.maximum(0, y) * .1; rows.append(np.c_[x, y, np.minimum(z + 7 * noise(run, run * 0 + z, 80, q['seed'] + 7) * (h > .1), s)])
    T, C = [], []
    def add(p0, p1, p2, c): T.append((p0, p1, p2)); C.append(c)
    # colour: yellow where the wall overhangs and stays dry, grey where water runs, dark streaks under the ledges
    cu = lambda P: q['u'] + P[0]
    for k in range(len(rows) - 1):
        lo_, hi = rows[k], rows[k + 1]; ledge = L[k + 1][0] - L[k][0] < .5
        for i in range(n):
            j = (i + 1) % n; P = (lo_[i], lo_[j], hi[j], hi[i])
            if max(np.abs(P[0] - P[3]).max(), np.abs(P[1] - P[2]).max()) < .05: continue
            if ledge: c = LEDGE * R.uniform(.92, 1.05); c = SNOW if R.uniform() < .10 and P[0][2] > 2700 else c
            else:
                x, z = cu(P[0]) + P[0][1] * .6, P[0][2]; w = np.clip(.5 + 1.1 * noise(x, z * .6, 120, 41) + .5 * noise(x, z, 45, 42), 0, 1); c = GREY * (1 - w) + (OCHRE * .62 + PALE * .38) * w; st = np.clip(noise(x, z * .10, 17, 43) * 1.8 - .55, 0, 1) * np.clip(.6 + noise(x, z, 110, 44), 0, 1); c = c * (1 - .62 * st) + STREAK * .62 * st
                c = c * (1 + .05 * noise(0 * x, z, 9, 45)) * (1 + .10 * noise(i * 1., k * .22, 1.3, q['seed'] + 9)) * (.74 if deep[i] > 9 or deep[j] > 9 else 1)
            if i % 2: add(P[0], P[1], P[2], c); add(P[0], P[2], P[3], c)
            else: add(P[0], P[1], P[3], c); add(P[1], P[2], P[3], c)
    # the head
    last = rows[-1]
    for f in (.66, .3, 0):
        x, y = rows[-1][:, 0] * f, rows[-1][:, 1] * f; new = np.c_[x, y, np.interp(x, U, Z) + 9 * noise(x, y, 22, q['seed'] + 5) * (f > 0) - np.abs(y) * .05]
        for i in range(n): j = (i + 1) % n; c = LEDGE * R.uniform(.88, 1.02); add(last[i], last[j], new[j], c); f and add(last[i], new[j], new[i], c)
        last = new
    T = np.array(T, float); T[..., 0] += q['u']; T[..., 1] += q['v']; return T, np.array(C, float)


def crag():
    A = [tower(q) for q in massif.TOWERS.values()]; T = np.concatenate([a for a, _ in A]); col = np.concatenate([c for _, c in A]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > .5; T, col, n = T[ok], col[ok], (n / np.maximum(L, 1e-9)[:, None])[ok]
    e, m = massif.en(T[..., 0], T[..., 1]); z = T[..., 2] - 2000; ne, nn = massif.en(n[:, 0], n[:, 1]); V = np.dstack([e, z, -m]).reshape(-1, 3) / S; N = np.repeat(np.c_[ne, n[:, 2], -nn], 3, 0); assert np.abs(V).max() * SCALE < 32767, np.abs(V).max(); return packed(V, N, np.repeat(col, 3, 0)), (T, n, col)


def look(TT, path, dist=1250, eye=(0, 2310), W=1600, H=900, fov=64, up=14):
    """A quick drawing of the towers and their scree from the road, without the game: for shaping them."""
    import cv2
    T, n, col = TT; u, v = np.arange(-1300, 1500, 26.), np.arange(-1100, 60, 26.); g, w = np.meshgrid(u, v, indexing='ij'); P = np.dstack([g, w, massif.scree(g, w)]); a, b, c, d = (P[i:i - 1 or None, j:j - 1 or None].reshape(-1, 3) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))); G = np.r_[np.stack([a, b, c], 1), np.stack([a, c, d], 1)]; m = np.cross(G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]); m /= np.linalg.norm(m, axis=1)[:, None]; T, n, col = np.r_[T, G], np.r_[n, m], np.r_[col, np.tile(rgb('#c9bda8'), (len(G), 1))]
    sun = np.array([-.62, -.68, .40]); sun /= np.linalg.norm(sun); f = W / 2 / math.tan(math.radians(fov / 2)); P = T.copy(); P[..., 0] -= eye[0]; P[..., 1] += dist; P[..., 2] -= eye[1]; face = (n * P[:, 0]).sum(1) < 0; t = math.radians(up); y, z = P[..., 1].copy(), P[..., 2].copy(); P[..., 1] = y * math.cos(t) + z * math.sin(t); P[..., 2] = z * math.cos(t) - y * math.sin(t); im = np.full((H, W, 3), (205, 160, 110), np.uint8); o = np.argsort(-P[:, :, 1].mean(1)); X = W / 2 + f * P[..., 0] / P[..., 1]; Y = H / 2 - f * P[..., 2] / P[..., 1]
    for i in o:
        if not face[i] or P[i, :, 1].min() < 5: continue
        s = .42 + .72 * max(0, float(n[i] @ sun)); cv2.fillConvexPoly(im, np.round(np.c_[X[i], Y[i]] * 16).astype(np.int32), tuple(float(v) for v in np.clip(col[i] * s, 0, 255)[::-1]), cv2.LINE_AA, 4)
    cv2.imwrite(path, im)


def main():
    a, TT = crag(); A = {'tc_cime': a}; print('tc_cime', a['triangles'])
    if '--look' in sys.argv: p = sys.argv[sys.argv.index('--look') + 1]; look(TT, p); look(TT, p.replace('.jpg', '-far.jpg'), dist=5800, eye=(0, 1756), fov=24, up=9, H=600); return
    from trecime.small import KIT
    # needles of the same rock beside the last bends: small towers a rider can touch
    for n, ks in {'tc_guglia': ('frida', 'gialla'), 'tc_gugliab': ('pilastro',), 'tc_gugliac': ('spigolo', 'piccolissima')}.items():
        Q = [tower({**massif.TOWERS[k], 'u': 38. * i, 'v': 16. * i, 'foot': 1.9}) for i, k in enumerate(ks)]; T = np.concatenate([a for a, _ in Q]); c = np.concatenate([b for _, b in Q]); T[..., 2] -= massif.BASE + 10; q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(q, axis=1); ok = L > .5; T, c, q = T[ok] / S, c[ok], q[ok] / L[ok][:, None]
        A[n] = packed(np.dstack([-T[..., 0], T[..., 2], T[..., 1]]).reshape(-1, 3), np.repeat(np.c_[-q[:, 0], q[:, 2], q[:, 1]], 3, 0), np.repeat(c, 3, 0)); print(f'{n:16}', len(T))
    for n, f in KIT.items():
        T = []
        for l in range(3):
            m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
            if l == 0:      # (what gives light of its own, drawn apart: kit-place.js "<asset>-glow")
                I = np.array(m.I).reshape(-1, 3); g = np.array([m.K[t[0]][0] for t in I]) > 100
                if g.any(): m2 = M(7); m2.V = [np.array(v) + np.array(n_) * .012 for v, n_ in zip(m.V, m.N)]; m2.N, m2.C, m2.K, m2.I = m.N, m.C, m.K, list(I[g].reshape(-1)); A[n + '-glow'] = m2.out()
        print(f'{n:16}', *T)
    out = os.path.join(ROOT, 'models/trecime/trecime.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Tre Cime (trecime treatment, 24 Dec 2026) — tools/trecime/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
