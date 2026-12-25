#!/usr/bin/env python3
"""[hardknott treatment, 25 Dec 2026] The rock of the fells as placed models, so that they wear the engine's own stone skin: ribs that break out of a slope in ledges with turf on them (br_craga–d), boulders (br_rocka–c). One skin each, its back and
both ends run into the ground: they sit on a level as well as on a steep bank. Front −z.      python3 tools/britain/rocks.py      → models/britain/rocks.json"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, rgb, write
GREY, DARK, PALE, TURF, STRAW = '#6d7372', '#4a5051', '#858a86', '#52632a', '#7c7a49'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def waves(u, v, seed, k0=1.):
    r = np.random.default_rng(seed); o = 0
    for k in range(9): a = r.uniform(0, 6.283); f = k0 * 1.45 ** k; o = o + np.sin((u * math.cos(a) + v * math.sin(a)) * f + r.uniform(0, 6.283)) / (1 + k * .62)
    return o / 2.7


def skin(m, X, Y, Z, C):
    n, k = X.shape; V = np.stack([X, Y, Z], 2).reshape(-1, 3); I = [];
    for j in range(n - 1):
        for i in range(k - 1): a = j * k + i; q = ((a, a + k, a + 1), (a + 1, a + k, a + k + 1)) if (i + j) % 2 else ((a, a + k, a + k + 1), (a, a + k + 1, a + 1)); I += q
    I = np.array(I); fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where((fn[:, 1] < 0)[:, None], I[:, ::-1], I); fn = np.where((fn[:, 1] < 0)[:, None], -fn, fn); N = np.zeros_like(V); [np.add.at(N, I[:, i], fn) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    f = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-9); C = C.reshape(-1, 3)      # (half the face's own direction: edges stay, the whole stays round)
    for q, d in zip(I, f): m.add(V[q], N[q] * .55 + d * .45, C[q], [0, 1, 2])


def crag(seed, L, H, D, beds):
    def f(far):
        m = M(seed); nx, nz = ((34, 22), (18, 12), (9, 6))[far]; u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz)); v = v ** .85; x, z = u * L / 2, (v - .34) * D; w = waves(x, z, seed, 2.6 / L); e = np.clip(1 - np.abs(u) ** 2.3, 0, 1) ** .62 * (1 + .30 * waves(x, z * 0, seed + 3, 5. / L))
        rise = S(0, .30, v + .09 * w) * (1 - .30 * S(.52, 1, v)); h = H * np.clip(e, 0, 1.2) * rise * (1 + .22 * w); b = H / beds; q = h / b + .35 * waves(x, z, seed + 5, 6. / L); st = np.floor(q) + S(.12, .62, q % 1); h = b * np.clip(st - .35 * waves(x, z, seed + 5, 6. / L), 0, None) * .8 + h * .2
        z = z - .50 * D / beds * (S(.12, .62, q % 1) - .5) * (rise > .04) * e; x = x + .22 * waves(x, z, seed + 9, 3.); y = h - 1.1 - 1.4 * (1 - S(0, .22, e)) - 1.2 * S(.80, 1, v) - 1.3 * S(.07, 0, v)
        gy, gx = np.gradient(y); dz, dx = np.gradient(z)[0], np.gradient(x)[1]; sl = np.hypot(gy / np.maximum(np.abs(dz), .08), gx / np.maximum(np.abs(dx), .08)); green = S(.85, .45, sl + .25 * waves(x, z, seed + 7, 1.6)) * S(-.6, .4, y); g = .5 + .5 * waves(x, y * 2.2, seed + 11, 1.1); c = lambda a: rgb(a)[None, None]
        C = c(DARK) + (c(GREY) - c(DARK)) * np.clip(g, 0, 1)[..., None]; C = C + (c(PALE) - C) * (S(.62, .95, g) * .7)[..., None]; T = c(TURF) + (c(STRAW) - c(TURF)) * np.clip(.5 + .5 * waves(x, z, seed + 13, 1.2), 0, 1)[..., None]; C = C + (T - C) * (green * .92)[..., None]; C = C * (.70 + .30 * S(-.8, .9 * H, y))[..., None]; skin(m, x, y, z, C); return m
    return f


def boulder(seed, a, b, c):
    def f(far):
        m = M(seed); n, k = ((13, 20), (8, 12), (5, 7))[far]; t, p = np.meshgrid(np.linspace(.02, math.pi * .62, n), np.linspace(0, math.tau, k), indexing='ij'); d = np.stack([np.sin(t) * np.cos(p), np.cos(t), np.sin(t) * np.sin(p)], 2); R = np.random.default_rng(seed); r = np.full(t.shape, 1.15)
        for _ in range(13): q = R.normal(size=3); q[1] = abs(q[1]) * .8; q /= np.linalg.norm(q); w = d @ q; r = np.where(w > .12, np.minimum(r, R.uniform(.80, 1.02) / np.maximum(w, .12)), r)      # (cut by planes: flat faces, worn edges)
        P = d * r[..., None] * [a, b, c]; y = P[..., 1] + b * .22; g = .5 + .5 * waves(P[..., 0], y + P[..., 2], seed + 2, 1.6); C = rgb(DARK) + (rgb(PALE) - rgb(DARK)) * (.25 + .6 * np.clip(g, 0, 1))[..., None]; moss = S(.62, .9, d[..., 1]) * S(.35, .7, g); C = C + (rgb(TURF) - C) * (moss * .8)[..., None]; skin(m, P[..., 0], y, P[..., 2], C * (.72 + .28 * S(0, b, y))[..., None]); return m
    return f


KIT = {'br_craga': crag(31, 11., 3.4, 7., 3), 'br_cragb': crag(32, 16., 5.0, 9.5, 4), 'br_cragc': crag(33, 7.5, 2.3, 5.5, 2), 'br_cragd': crag(34, 22., 7.2, 13., 5), 'br_rocka': boulder(41, 1.5, 1.25, 1.2), 'br_rockb': boulder(42, 1.0, .75, 1.2), 'br_rockc': boulder(43, 2.2, 1.7, 1.8)}
if __name__ == '__main__': write('britain/rocks.json', KIT, 'The fells’ own rock: ribs and boulders — tools/britain/rocks.py')
