"""The one great fall (owner, 25 Dec 2026): it comes down across the hairpins and is met again and again, five times as a high white leap beside the road. An invention; the real mountain has only trickles.
LINE is the one shape that the drawing (js/world/toolbox/landscape/step-falls.js), the ground under it (ground.py) and the cleared wood (forest.py) share."""
import math
import numpy as np
from . import land, way
BEARING, HEAD = 25., (670., -100.)      # the way the water runs; a place on it, metres east and north of the citadel's middle
_a = math.radians(BEARING); FE, FN = math.sin(_a), math.cos(_a)
E, N = way.X - land.CX, land.CZ - way.Z


def along(x, z): e, n = land.en(x, z); a, b = e - HEAD[0], n - HEAD[1]; return a * FE + b * FN, a * FN - b * FE      # (metres down the water, to its right)


def crossings():
    s, u = along(way.X, way.Z); return sorted((round(float(s[i]), 1), float(way.Y[i]), int(way.M[i])) for i in range(1900, 8420) if u[i - 1] * u[i] <= 0)      # from the top down


CROSS = crossings(); BIG = []      # BIG: the metres of the road where a high leap comes down beside it


def line():
    L = [(CROSS[0][0] - 34, CROSS[0][1] + 17, 1.6, 9, 9, 0), (CROSS[0][0] - 24, CROSS[0][1] + 12, 2.2, 11, 11, 2), (CROSS[0][0] - 21, CROSS[0][1] + 5, 2.6, 12, 12, 2)]
    for k, (s, y, m) in enumerate(CROSS):
        L += [(s - 12, y + .35, 3.4, 13, 13, 1), (s - 7.6, y + .15, 3.2, 10, 10, 0), (s - 6.4, y - 1.4, 2.4, 5, 5, 0), (s - 4, y - 2.6, 2.4, 4, 4, 0), (s + 5.2, y - 2.8, 2.4, 4, 4, 0), (s + 7.2, y - 3, 2.8, 10, 10, 0)]
        if k + 1 == len(CROSS): break
        s2, y2, m2 = CROSS[k + 1]; D, G = y - y2, s2 - s
        if D > 38:
            BIG.append(m2); a, h = .20 * D, .56 * D; L += [(s + 9, y - 3 - a, 3.6, 15, 15, 2), (s + 17, y - 4 - a, 3.4, 16, 16, 3), (s2 - 19.5, y2 + .4 + h, 4.2, 18, 18, 5), (s2 - 15.5, y2 + .5, 6.0, 19, 19, 6)]
        else:      # between two legs close together the game lays an even bank: the water runs down on it in steps, a little over the ground
            g = lambda t: y - .65 + (y2 - y) * (t - s - 7) / (G - 14); a, b = s + 9, s2 - 9.5; n = max(1, round((g(a) - g(b)) / 4.6))
            for i in range(n): t0, t1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; top = g(t0) + .55; L += [(t0 + (t1 - t0) * .58, min(top, y - 3), 3.2, 9, 9, 1), (t0 + (t1 - t0) * .80, g(t1) + .75, 3.8, 10, 10, 1.5)]
    s, y, m = CROSS[-1]; L += [(s + 10, y - 9, 2.8, 12, 12, 1), (s + 26, 1992, 3.4, 10, 10, 0), (s + 40, 1988.6, 4, 8, 8, 0)]
    out = [L[0]]
    for q in L[1:]:      # always on and always down
        if q[0] > out[-1][0] + .5: out.append((q[0], min(q[1], out[-1][1] - .05), *q[2:]))
    return out


LINE = line()


def bed(x, z, h, r):
    """the ground some metres under the rock drawn over it, back to the hillside at the rock's rim        pure"""
    s, u = along(x, z); L = np.array(LINE, float); on = (s > L[0, 0] - 4) & (s < L[-1, 0]); low = np.min([np.interp(s + d, L[:, 0], L[:, 1]) for d in (-8, -4, 0, 4, 8)], 0); reach = np.interp(s, L[:, 0], L[:, 3]); e = np.abs(u) / np.maximum(reach + 4, 16); S = land.S
    want = low - 4.5 + .10 * np.maximum(0, np.abs(u) - 6); k = S(1.0, .62, e) * S(6.5, 11, r); return np.where(on, h + (np.minimum(h, want) - h) * k, h)


def apply(S, api):
    puff = lambda along, y, n, wide, size, rise, thick=.16, drift=(7, 0), rate=.09: dict(along=along, y=y, n=n, wide=wide, size=size, rise=rise, thick=thick, drift=list(drift), rate=rate, across=0); at = {m: (s, y) for s, y, m in CROSS}
    S['stepFalls'] = [{'name': 'Agua de los Catorce', 'at': list(land.latlon(*HEAD)), 'bearing': BEARING, 'line': [[round(float(v), 2) for v in q] for q in LINE], 'bedM': 2.4, 'jointM': 5, 'deepM': 1.3, 'color': '#3a3d36', 'color2': '#6d6b60', 'pool': '#2c4038', 'foam': .8, 'foamM': 26, 'flood': .5, 'seed': 5, 'rock': False,
                       'spray': [puff(at[m][0] - 13, at[m][1] + .5, 26, 12, 5, 9) for m in BIG]}]
    S['road'].setdefault('soaked', []); S['road']['soaked'] += [[m - 9, m + 9, 1, 10] for m in BIG]
    S['mountainRoad']['waterfalls'] = []; S['mountainRoad'].pop('culverts', None)
    S['placeReachM'] = {**S.get('placeReachM', {}), **{f'mp_salto{k}_wornrock': 1500 for k in range(len(PIECES))}, **{f'mp_verde{k}': 420 for k in range(len(PIECES))}}; S['kits'] = S['kits'] + ['models/machupicchu/fall.json']
    for k, (a, b) in enumerate(PIECES): e, n, y = origin(k); la, lo = land.latlon(e, n); S['place'] += [{'asset': a, 'lat': la, 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'keep': True, 'yAbs': y, 'clearM': 0} for a in (f'mp_salto{k}_wornrock', f'mp_verde{k}')]


# ------------------------------------------------------------------------------------------------ its rock: one closed skin of beds and blocks under the water, its edges bent away into the hill
def _pieces():
    c = [CROSS[0][0] - 36]; ss = {m: s for s, y, m in CROSS}
    for m in reversed(sorted(BIG)): c.append(ss[m] + 16)
    c[-1] = LINE[-1][0]; return list(zip(c, c[1:]))


PIECES = _pieces()


def origin(k): a, b = PIECES[k]; s = b - 18 if k < len(PIECES) - 1 else dict((m, s) for s, y, m in CROSS)[min(BIG)]; y = float(np.interp(s, [q[0] for q in LINE], [q[1] for q in LINE])); return HEAD[0] + FE * s, HEAD[1] + FN * s, round(y, 2)


def rock(k, far):
    """piece k of the rock as (corners, normals, colours), triangle by triangle; x east, y up, z south, from its own origin"""
    a, b = PIECES[k]; L = np.array(LINE, float); step = (2.6, 4., 7.)[far]; g = np.random.default_rng(70 + k); P = []
    for p, q in zip(L, L[1:]): n = max(1, int(np.hypot(q[0] - p[0], q[1] - p[1]) / step)); P += [p + (q - p) * i / n for i in range(n)]
    P.append(L[-1]); P = np.array(P); P = P[(P[:, 0] >= a - .01) & (P[:, 0] <= b + .01)]; d = np.gradient(P[:, :2], axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9
    for _ in range(2): d = (np.vstack([d[:1], d[:-1]]) + 2 * d + np.vstack([d[1:], d[-1:]])) / 4
    d /= np.hypot(*d.T)[:, None]; out = np.c_[-d[:, 1], d[:, 0]]; steep = -d[:, 1]; K = (16, 11, 8)[far]; T = np.linspace(-1, 1, K + 1); half = np.maximum(P[:, 3] * 1.05, P[:, 2] + 3.5); near = np.min([np.abs(P[:, 0] - s) for s, y, m in CROSS], 0)
    V = np.zeros((len(P), K + 1, 3)); W = np.zeros((len(P), K + 1))
    for j, p in enumerate(P):
        bedn = int(p[1] // 2.7) if steep[j] > .5 else int(p[0] // 4.5) + 1000
        for i, t in enumerate(T):
            u = np.sign(t) * abs(t) ** 1.25 * half[j]; off = max(0, abs(u) - p[2]); r = np.random.default_rng([abs(bedn), int((u + 100 + (bedn % 3) * 1.7) // 5.2), k]).random(2); under = land.S(5.5, 8.5, near[j]); deep = -.75 - .10 * off + 5.5 * float(land.S(.70, 1, abs(t))) * -1 + (1.35 * r[0] + .7 * float(land.S(0, 5, off))) * (off > .2) * under * (abs(t) < .9) + .30 * (r[1] - .5) * under
            s, y = p[0] + out[j, 0] * deep, p[1] + out[j, 1] * deep; V[j, i] = (HEAD[0] + FE * s + FN * u, y, -(HEAD[1] + FN * s - FE * u)); W[j, i] = off
    e, n, y0 = origin(k); V -= (e, y0, -n); O = np.c_[FE * out[:, 0], out[:, 1], -FN * out[:, 0]]; C, N, Q = [], [], []; dark, pale, moss = (np.array([int(h[q:q + 2], 16) for q in (1, 3, 5)], float) for h in ('#1d201d', '#54534a', '#41592a'))
    for j in range(1, len(P)):
        for i in range(1, K + 1):
            for t in ((V[j - 1, i - 1], V[j, i - 1], V[j, i]), (V[j - 1, i - 1], V[j, i], V[j - 1, i])):
                m = np.cross(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(m)
                if l < 1e-6: continue
                m /= l; m = m if m @ O[j] > 0 else -m; w = W[j, i]; r = g.random(); c = dark + (pale - dark) * min(1, w / 11) * (.7 + .5 * r); up = float(land.S(.45, .8, m[1])) * float(land.S(1.5, 5, w)); c = c + (moss - c) * up * .8; tri = np.array(t); fl = np.cross(tri[1] - tri[0], tri[2] - tri[0]) @ m
                Q += list(tri if fl > 0 else tri[::-1]); N += [m] * 3; C += [c * (.9 + .2 * r)] * 3
    return np.array(Q), np.array(N), np.array(C)


def leaves(k, far):
    """what is rooted on the rock: ferns and broad tufts on its ledges, moss hanging in long beards under them"""
    from pittsburgh_kit import M; from kit import cards; V, N, _ = rock(k, 0); g = np.random.default_rng(300 + k); m = M(9); T = V.reshape(-1, 3, 3); F = N[::3]; mid = T.mean(1); G3 = ('#4d7030', '#3c5c26', '#5f8238', '#6d8f3e'); e, n, y0 = origin(k); s, u = along(mid[:, 0] + land.CX + e, mid[:, 2] + land.CZ - n); w = np.interp(s, [q[0] for q in LINE], [q[2] for q in LINE]); half = np.interp(s, [q[0] for q in LINE], [q[3] for q in LINE]); off = np.abs(u) - w; near = np.min([np.abs(s - c[0]) for c in CROSS], 0)
    ok = np.nonzero((off > 1.6) & (np.abs(u) < half * .92) & (near > 8.5))[0]; g.shuffle(ok); ok = ok[:(150, 80, 26)[far] if k < 4 else (190, 100, 32)[far]]
    for i in ok:
        p, f = mid[i], F[i]; c = G3[int(g.integers(4))]; r = (.9 + .9 * g.random()) * (1, 1.15, 1.9)[far]; a0 = g.random() * 6.28
        if f[1] > .35 or g.random() < .45:
            for j in range((6, 4, 3)[far]): a = a0 + j * 6.28 / (6, 4, 3)[far]; dx, dz = math.cos(a), math.sin(a); o = f * .4; q = [p, p + (dx * r * .5 + o[0], r * .62, dz * r * .5 + o[2]), p + (dx * r * 1.05 + o[0] * 1.6, r * .28, dz * r * 1.05 + o[2] * 1.6)]; cards(m, q, [.10 * r, .20 * r, .03], [G3[1], c, c], (0, 1, 0))
        else:
            for j in range((3, 2, 1)[far]): t = np.cross(f, (0, 1, 0)); t /= np.linalg.norm(t) + 1e-9; b = p + t * (j - 1) * .5 + f * .15; l = 1.6 + 2.6 * g.random(); cards(m, [b, b + (0, -l * .5, 0) + f * .18, b + (0, -l, 0) + f * .05], [.20, .30, .04], [G3[2], c, '#7d9a4a'], tuple(f))
    return m


if __name__ == '__main__':
    import base64, gzip, json, os, sys; sys.path[:0] = [os.path.join(way.ROOT, 'tools'), os.path.join(way.ROOT, 'tools/falls')]; from kit import pack
    A = {}; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); fmt = json.load(open(os.path.join(way.ROOT, 'models/southern/falls.json')))['format']
    for k in range(len(PIECES)):
        for l, tail in enumerate(('', '-lod1', '-lod2')): V, N, C = rock(k, l); A[f'mp_salto{k}_wornrock{tail}'] = {'position': b64(np.round(V * 50).astype('<i2')), 'normal': b64(np.round(N * 127).astype('i1')), 'color': b64(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}; A[f'mp_verde{k}{tail}'] = pack(leaves(k, l))
    from inca import slim; p = os.path.join(way.ROOT, 'models/machupicchu/fall.json'); json.dump({'format': fmt, 'positionScale': 50, 'note': 'Machu Picchu: the rock of the great fall — tools/machupicchu/fall.py', 'assets': {k: slim(v) for k, v in A.items()}}, open(p, 'w'), separators=(',', ':')); print(len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'kB zipped', {k: v['triangles'] for k, v in A.items()})
