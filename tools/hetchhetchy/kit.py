#!/usr/bin/env python3
"""The wild shore's own models, three levels each; front −z.
  granite (the engine's own stone lies on them: "_wornrock" in the name): hh_a_wornrock–e (boulders the ice left, 2–4 m), hh_rockhouse a–c (fallen blocks as big as houses, 9–13 m), hh_rockslab a b (low shells of it, one lying on the next)
  wood: hh_silverlog a b (trunks bleached by the lake), hh_charred a b (burned stubs), hh_fallen (a burned trunk across its own roots)
  python3 tools/hetchhetchy/kit.py      → models/hetchhetchy/shore.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
SCALE = 100; SILVER, SILVERD, CHAR, CHARL = '#a8a196', '#7d766b', '#2a2725', '#6a625a'


def stone(m, at, size, seed, far, cuts=13, soft=.045, col='#6f6c65', dark='#514f4a', foot=.35):
    """One block of granite: a ball cut flat on several sides, its edges rounded by ice, streaked darker down its sides."""
    n, k = ((30, 18), (16, 10), (9, 6))[far]; R = np.random.default_rng(seed); D = []
    for _ in range(cuts): v = R.normal(size=3); v[1] *= .75; v /= np.linalg.norm(v); D.append((v, R.uniform(.46, .78)))
    t = np.pi * np.arange(k + 1) / k; a = 2 * np.pi * np.arange(n) / n; V = np.stack([np.outer(np.sin(t), np.cos(a)), np.outer(np.cos(t), np.ones(n)), np.outer(np.sin(t), np.sin(a))], -1).reshape(-1, 3); q = np.ones(len(V))
    for c, d in D: e = V @ c; r = np.where(e > .05, d / np.maximum(e, .05), 9.); q = -soft * np.log(np.exp(-q / soft) + np.exp(-r / soft))
    P = V * q[:, None] * np.array(size); turn = R.uniform(0, 6.28); c, s = math.cos(turn), math.sin(turn); P = np.stack([P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c], 1); I = []
    for j in range(k):
        for i in range(n): A, B, C, E = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n; I += [(A, B, C), (B, E, C)]
    N = np.zeros_like(P)
    for x, y, z in I: f = np.cross(P[y] - P[x], P[z] - P[x]); N[[x, y, z]] += f
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; N = np.where((N * P).sum(1, keepdims=True) < 0, -N, N); run = np.clip(np.sin(np.arctan2(P[:, 2], P[:, 0]) * 7 + seed) * .5 + np.sin(np.arctan2(P[:, 2], P[:, 0]) * 17 + seed * 2) * .4, 0, 1) * np.clip(1 - np.abs(N[:, 1]) * 1.4, 0, 1)
    up = np.clip((P[:, 1] / size[1] + 1) / 1.1, 0, 1); K = (rgb(col)[None] * (1 - run[:, None] * .7) + rgb(dark)[None] * run[:, None] * .7) * (foot + (1 - foot) * up)[:, None]; I = [v for f in I for v in (f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ N[f[0]] > 0 else (f[0], f[2], f[1]))]; m.add(P + np.array(at, float), N, K, I)


def heap(seed, parts):
    def f(far):
        m = M(seed)
        for i, (x, z, r, h) in enumerate(parts):
            if far == 2 and i > 2: break
            stone(m, (x, h * .30, z), (r, h * .72, r * (.75 + .3 * ((seed * 7 + i * 3) % 10) / 10)), seed * 13 + i, min(2, far + (r < .9)))
        return m
    return f


def slab(seed, L, D):
    """shells of granite: broad thin plates, each set back on the one below, broken at the front"""
    def f(far):
        m = M(seed); R = np.random.default_rng(seed)
        for k in range(4 if far < 2 else 2): stone(m, (R.uniform(-.6, .6), .25 + k * .85, D * .10 * k), (L * (.62 - .09 * k), .62, D * (.62 - .09 * k)), seed * 5 + k, far, 8, .07, foot=.6)
        return m
    return f


def trunk(m, a, b, r0, r1, far, col, dark, seed=1, bend=.0):
    n, k = ((12, 10), (8, 6), (5, 3))[far]; a, b = np.array(a, float), np.array(b, float); T = (b - a) / np.linalg.norm(b - a); s = np.cross(T, (0, 1, 0)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > .05 else np.array((1., 0, 0)); u = np.cross(s, T); V, N, C, I = [], [], [], []
    for j in range(k + 1):
        t = j / k; p = a + (b - a) * t + u * bend * math.sin(t * math.pi); r = r0 + (r1 - r0) * t
        for i in range(n): q = 2 * math.pi * i / n; d = s * math.cos(q) + u * math.sin(q); V.append(p + d * r * (1 + .09 * math.sin(q * 4 + seed + t * 2))); N.append(d); w = .5 + .5 * math.sin(q * 5 + seed + t * 1.3); C.append((rgb(col) * w + rgb(dark) * (1 - w)) * (.62 + .38 * (d[1] + 1) / 2))
    for j in range(k):
        for i in range(n): A, B, E, F = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n; g = np.cross(V[B] - V[A], V[E] - V[A]); I += [A, B, E, B, F, E] if g @ N[A] > 0 else [A, E, B, B, E, F]
    m.add(V, N, np.array(C), I); m.ball(*b, r1, col, n, sy=.4); m.ball(*a, r0, dark, n, sy=.5)


def silverlog(seed, L):
    def f(far):
        m = M(seed); trunk(m, (-L / 2, .38, 0), (L / 2, .55, .5), .42, .20, far, SILVER, SILVERD, seed, .25)
        if far < 2:
            for k in range(5): a = k * 1.256; m.rod((-L / 2, .40, 0), (-L / 2 - .5, .40 + math.sin(a) * .95, math.cos(a) * 1.05), .13, .03, 5, SILVERD)
            for k, x in enumerate((-.1, .16, .3)): m.rod((x * L, .55, .1), (x * L + .5, 1.1 + .3 * k, (-1) ** k * .9), .07, .02, 5, SILVER)
        return m
    return f


def charred(seed, H):
    def f(far):
        m = M(seed); trunk(m, (0, -.3, 0), (.25, H, .15), .46, .20, far, CHARL, CHAR, seed, .1)
        if far < 2:
            for k in range(4): a, y = k * 2.4 + seed, H * (.45 + .13 * k); m.rod((.1, y, .05), (math.cos(a) * 1.1, y + .15, math.sin(a) * 1.1), .07, .02, 5, CHAR)
            for k in range(3): a = k * 2.1 + seed; m.quad((math.cos(a) * .1 - .1, H - .1, math.sin(a) * .1), (math.cos(a) * .1 + .12, H - .1, math.sin(a) * .1), (math.cos(a) * .14 + .03, H + .5 + .2 * k, math.sin(a) * .1), (math.cos(a) * .14, H + .5 + .2 * k, math.sin(a) * .1), CHARL, both=True)
        return m
    return f


def fallen(far):
    m = M(8); trunk(m, (-7, .55, 0), (7.5, .75, 1.6), .50, .16, far, SILVER, CHARL, 3, .3)
    if far < 2:
        for k in range(8): a = k * .785; m.rod((-7, .7, 0), (-7.4, .7 + math.sin(a) * 1.4, math.cos(a) * 1.5), .15, .03, 5, CHAR)
        for k in range(6): x = -2 + k * 1.6; m.rod((x, .7, .5), (x + .5, 1.5 + .4 * (k % 3), .5 + (-1) ** k * 1.0), .08, .02, 5, SILVER)
    return m


def mat(seed, kind):
    """a patch of one flower: lupine (blue spikes over fingered leaves), poppies, or bracken"""
    def f(far):
        m = M(seed); R = np.random.default_rng(seed); n = (30, 17, 9)[far]; big = (1, 1.35, 1.9)[far]
        for _ in range(n):
            a, d = R.uniform(0, 6.28), 1.35 * math.sqrt(R.uniform(0, 1)); x, z = math.cos(a) * d * 1.15, math.sin(a) * d; h = R.uniform(.55, .95) * (1.15 -   .3 * d / 1.35); q = R.uniform(0, 3.14); c, s_ = math.cos(q) * big, math.sin(q) * big
            leaf = ('#4f6b3a', '#5d7a42', '#46603a')[R.integers(3)]; up = lambda A, B, C, D, col: m.add([A, B, C, D], [(0, 1, 0)] * 4, rgb(col), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
            if kind == 'lupine':
                for e in (0, 1.57): cc, ss = math.cos(q + e) * big, math.sin(q + e) * big; up((x - cc * .22, .02, z - ss * .22), (x + cc * .22, .02, z + ss * .22), (x + cc * .16, h * .5, z + ss * .16), (x - cc * .16, h * .5, z - ss * .16), leaf)
                col = ('#5a4bb0', '#6d5ac4', '#4a4a9e', '#8a6cc8')[R.integers(4)]
                for e in (0, 1.57): cc, ss = math.cos(q + e) * big, math.sin(q + e) * big; up((x - cc * .062, h * .42, z - ss * .062), (x + cc * .062, h * .42, z + ss * .062), (x + cc * .022, h * 1.12, z + ss * .022), (x - cc * .022, h * 1.12, z - ss * .022), col)
            else:
                for k in range(3): b = q + k * 2.1; ex, ez = math.cos(b) * .62 * big, math.sin(b) * .62 * big; wx, wz = -math.sin(b) * .20 * big, math.cos(b) * .20 * big; up((x, .05, z), (x + ex * .5 + wx, h * .85, z + ez * .5 + wz), (x + ex, h * .7, z + ez), (x + ex * .5 - wx, h * .85, z + ez * .5 - wz), leaf if k else '#6f8a48')
        return m
    return f


KIT = {'hh_lupine': mat(41, 'lupine'), 'hh_lupineb': mat(42, 'lupine'), 'hh_bracken': mat(43, 'bracken'),
       'hh_a_wornrock': heap(1, [(0, 0, 1.9, 2.6), (2.3, .7, 1.1, 1.3), (-1.9, .9, .8, .9)]), 'hh_b_wornrock': heap(2, [(0, 0, 2.6, 2.2), (-2.7, -.6, 1.2, 1.5), (1.6, 2.0, .7, .7)]), 'hh_c_wornrock': heap(3, [(0, 0, 3.4, 4.3), (3.3, 1.1, 1.6, 2.0), (-3.0, 1.4, 1.2, 1.3), (1.2, -3.0, .8, .8)]), 'hh_d_wornrock': heap(4, [(0, 0, 1.3, 1.5), (1.6, .3, .7, .8)]), 'hh_e_wornrock': heap(5, [(-1.2, 0, 1.6, 3.2), (1.5, .4, 1.8, 2.3), (.2, 1.9, .9, 1.0)]),
       'hh_housea_wornrock': heap(6, [(0, 0, 6.2, 8.6), (6.4, 1.6, 3.0, 4.2), (-6.2, 1.0, 2.4, 2.8), (3.2, -5.4, 1.5, 1.6), (-3.4, -5.6, 1.1, 1.2)]), 'hh_houseb_wornrock': heap(7, [(0, 0, 5.2, 11.0), (-5.2, 1.4, 3.4, 5.4), (5.0, -.8, 2.2, 2.6), (.8, -4.8, 1.3, 1.4)]), 'hh_housec_wornrock': heap(8, [(0, 0, 7.4, 6.4), (7.6, .8, 2.6, 3.4), (-6.9, 2.0, 3.2, 4.4), (-4.6, -4.4, 1.4, 1.5)]),
       'hh_slaba_wornrock': slab(9, 17, 10), 'hh_slabb_wornrock': slab(10, 12, 8), 'hh_silverloga': silverlog(11, 8.5), 'hh_silverlogb': silverlog(12, 6), 'hh_charreda': charred(13, 5.2), 'hh_charredb': charred(14, 3.1), 'hh_fallen': fallen}


def pack(m):
    V, N, C, I = np.array(m.V), np.array(m.N, float), np.array(m.C), np.array(m.I); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; b = lambda a, t: base64.b64encode(np.ascontiguousarray(a.astype(t)).tobytes()).decode(); return {'position': b(np.round(V[I] * SCALE), '<i2'), 'normal': b(np.round(N[I] * 127), 'i1'), 'color': b(np.round(np.clip(C[I], 0, 255)), 'u1'), 'triangles': len(I) // 3}


if __name__ == '__main__':
    A = {k + tail: pack(f(l)) for k, f in KIT.items() for l, tail in enumerate(('', '-lod1', '-lod2'))}; p = os.path.join(ROOT, 'models/hetchhetchy/shore.json')
    json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Hetch Hetchy: granite and dead wood of the shore: tools/hetchhetchy/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) // 1024, 'KB', {k: v['triangles'] for k, v in A.items() if 'lod' not in k})
