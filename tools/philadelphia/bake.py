"""Lamplight and firelight worked out beforehand and kept in a model's own corners: every ray is tested against the model itself, so a crate throws its shadow on the next; what is lit lights its neighbour once more; corners near each other keep the sky off. [philadelphia, 30 Dec 2026]

    bake(m, lights, size=.4)      m: a V (venice/forms.py); lights: [(x, y, z, strength, softness m, colour), …]; size: how long an edge near a light may be before it is cut in two

What falls on a face goes into its "glow" with its colour drawn towards the light's, so it shows only by the kit's own means: for things that are met in the dark alone (the market is behind the rider before the day comes).
Only for making models: needs trimesh and embreex, which the scene scripts never load."""
import numpy as np
LIN = lambda c: (np.clip(c, 0, 255) / 255) ** 2.2
SRGB = lambda l: 255 * np.clip(l, 0, 1) ** (1 / 2.2)
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
_u = np.random.default_rng(5).normal(size=(28, 3)); _u /= np.linalg.norm(_u, axis=1)[:, None]


def cut(V, N, C, K, I, P, size, reach):
    """edges longer than size near a light are cut in two, until none is left"""
    V, N, C, K = (list(map(tuple, a)) for a in (V, N, C, K)); todo = [tuple(t) for t in np.asarray(I).reshape(-1, 3)]; done = []; mid = {}
    while todo:
        t = todo.pop(); p = np.array([V[i] for i in t]); e = [np.linalg.norm(p[(j + 1) % 3] - p[j]) for j in range(3)]; j = int(np.argmax(e)); d = min(np.linalg.norm(P - p.mean(0), axis=1)) if len(P) else 99
        if K[t[0]][0] > 0 or d > reach or e[j] <= size * max(1, d / 1.6) or len(V) > 60000: done.append(t); continue
        a, b, c = t[j], t[(j + 1) % 3], t[(j + 2) % 3]; k = (min(a, b), max(a, b))
        if k not in mid: mid[k] = len(V); V.append(tuple((np.array(V[a]) + V[b]) / 2)); N.append(tuple((np.array(N[a]) + N[b]) / 2)); C.append(tuple((np.array(C[a], float) + C[b]) / 2)); K.append(K[a])
        q = mid[k]; todo += [(a, q, c), (q, b, c)]
    return np.array(V, float), np.array(N, float), np.array(C, float), np.array(K), np.array(done)


COLDSKY = np.array((.034, .066, .125))      # what a night full of snow gives everywhere
def _h(i): v = np.sin(i @ np.array((127.1, 311.7, 74.7))) * 43758.5453; return v - np.floor(v)
def noise(p):
    """soft noise in three dimensions, 0 to 1"""
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _h(i + (a, b, c)) * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return o
def soil(V, N, C, own, g, seed):
    """years of soot, splashes at the foot, rain that has run down: colours go greyer and darker in clouds"""
    p = V + seed * 3.7; a, b, c = noise(p * 1.3), noise(p * (5, 1.1, 5)), noise(p * 7.0); foot = np.exp(-np.maximum(0, V[:, 1]) / .38); d = np.clip(g * (.95 * np.clip(a - .30, 0, 1) + .55 * np.clip(b - .5, 0, 1) + .30 * c + .55 * foot * (.5 + .5 * a)), 0, .82)[:, None]
    grey = (C @ np.array((.30, .55, .15)))[:, None] * np.array((.96, .92, .86)); return np.where(own[:, None], C, (C * (1 - .55 * d) + grey * .55 * d) * (1 - d))
def bake(m, lights, size=.4, reach=6.0, k=1.0, floor=1.0, ao=True, top=1.0, ground=True, extra=(), grit=.62):
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    Q = np.array([l[:3] for l in lights], float).reshape(-1, 3); G = np.array([l[3] for l in lights], float); F = np.array([l[4] for l in lights], float); W = np.array([LIN(hexc(l[5])) for l in lights]).reshape(-1, 3)
    V, N, C, K, T = cut(m.V, m.N, m.C, m.K, m.I, Q, size, reach); N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9); own = K[:, 0] > 0; dull = ~own[T[:, 0]]
    if grit: C = soil(V, N, C, own, grit, m.seed)
    tv, tf = V.copy(), T[dull]; alb = LIN(C)
    if ground: a = 14; tv = np.r_[tv, [(-a, -.01, -a), (a, -.01, -a), (a, -.01, a), (-a, -.01, a)]]; o = len(V); tf = np.r_[tf, [(o, o + 2, o + 1), (o, o + 3, o + 2)]]
    for bx in extra: x0, x1, y0, y1, z0, z1 = bx; o = len(tv); tv = np.r_[tv, [(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]]; tf = np.r_[tf, [(o + a, o + b, o + c) for a, b, c in ((0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2))]]
    S = RayMeshIntersector(trimesh.Trimesh(tv, tf, process=False)); fa = np.r_[alb, np.full((len(tv) - len(V), 3), .10)][tf].mean(1)
    def direct(p, n):
        out = np.zeros((len(p), 3))
        for q, g, f, w in zip(Q, G, F, W):
            v = q - p; r = np.linalg.norm(v, axis=1); c = (v * n).sum(1) / (r + 1e-9); ok = (c > -.12) & (r < reach * 2.2); i = np.flatnonzero(ok)
            if not len(i): continue
            d = v[i] / r[i, None]; hit = S.intersects_location(p[i] + n[i] * .012 + d * .01, d, multiple_hits=False); far = np.full(len(i), 1e9); far[hit[1]] = np.linalg.norm(hit[0] - p[i][hit[1]], axis=1); see = far > r[i] - .09
            out[i] += (np.clip(c[i] * .88 + .12, 0, 1) * g / (r[i] ** 2 + f * f) * see)[:, None] * w
        return out
    E = direct(V, N); A = np.ones(len(V))
    if ao:      # one look all round: how open the place is, and what the lit things there give on
        n = len(_u); p = np.repeat(V + N * .015, n, 0); d = np.tile(_u, (len(V), 1)); s = np.sign((d * np.repeat(N, n, 0)).sum(1)); d = d * np.where(s == 0, 1, s)[:, None]; w = (d * np.repeat(N, n, 0)).sum(1); loc, ray, tri = S.intersects_location(p, d, multiple_hits=False); r = np.linalg.norm(loc - p[ray], axis=1)
        fn = np.cross(tv[tf[tri, 1]] - tv[tf[tri, 0]], tv[tf[tri, 2]] - tv[tf[tri, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; fn *= np.where((fn * d[ray]).sum(1) > 0, -1, 1)[:, None]; near = r < 4
        B = np.zeros((len(ray), 3)); u, inv = np.unique(np.c_[np.round(loc[near] / .22), tri[near]], axis=0, return_inverse=True); inv = inv.ravel(); f = np.zeros(len(u), int); f[inv] = np.flatnonzero(near)
        B[near] = (direct(loc[f] + fn[f] * .01, fn[f]) * fa[tri[f]])[inv]
        sw = np.bincount(np.arange(len(p)) // n, w); oc = np.bincount(ray // n, w[ray] * np.clip(1 - r / 1.1, 0, 1), len(V)) / sw; A = 1 - .72 * oc
        E += np.stack([np.bincount(ray // n, w[ray] * B[:, j], len(V)) / sw for j in range(3)], 1) * 1.15
    E = E * k + floor * COLDSKY * (A * (.62 + .38 * N[:, 1]))[:, None]; hi = E.max(1); t = np.clip(hi / .03, 0, 1)[:, None]; hue = E / (hi[:, None] + 1e-6); g = np.minimum(top, hi) / 1.15
    over = np.maximum(1, hi / top)[:, None]; col = SRGB(alb * (1 - t + t * hue) * np.minimum(1.6, over) * (A[:, None] if ao else 1)); C = np.where(own[:, None], C, col); K = K.copy(); K[~own, 0] = np.round(255 * np.clip(np.maximum(g[~own], .006), 0, .92))
    m.V, m.N, m.C, m.K, m.I = list(V), list(N), list(C), [tuple(int(v) for v in q) for q in K], [int(i) for i in T.ravel()]; return m
