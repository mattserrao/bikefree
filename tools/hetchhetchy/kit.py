#!/usr/bin/env python3
"""The wild shore's own models, three levels each; front −z.
  granite (the engine's own stone lies on them: "_wornrock" in the name): hh_a_wornrock–e (boulders the ice left, 2–4 m), hh_rockhouse a–c (fallen blocks as big as houses, 9–13 m), hh_rockslab a b (low shells of it, one lying on the next)
  wood: hh_silverlog a b (trunks bleached by the lake), hh_charred a b (burned stubs), hh_fallen (a burned trunk across its own roots)
  python3 tools/hetchhetchy/kit.py      → models/hetchhetchy/shore.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pittsburgh_kit import M, rgb
SCALE = 100; SILVER, SILVERD, CHAR, CHARL = '#a8a196', '#7d766b', '#2a2725', '#6a625a'


def stone(m, at, size, seed, far, cuts=20, soft=0, col='#6f6c65', dark='#514f4a', foot=.35):
    """One block of granite: a ball cut flat on several sides, its edges rounded by ice, streaked darker down its sides."""
    from scipy.spatial import HalfspaceIntersection, ConvexHull
    R = np.random.default_rng(seed); D = [(v / np.linalg.norm(v), R.uniform(.62, .84)) for v in R.normal(size=(cuts, 3)) * (1, .8, 1)]
    # its corners worn off by the ice: a second, looser set of cuts takes only the points
    ball = [(math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)) for i in range(60) for t, a in ((math.acos(1 - 2 * (i + .5) / 60), i * 2.39996 + seed),)]; D += [(np.array(v), .90 + .05 * R.random()) for v in ball[::(1, 2, 3)[far]]]
    P = ConvexHull(HalfspaceIntersection(np.array([[*c, -d] for c, d in D]), np.zeros(3)).intersections); P, I = P.points * np.array(size), [tuple(q) for q in P.simplices]
    turn = R.uniform(0, 6.28); c, s = math.cos(turn), math.sin(turn); P = np.stack([P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c], 1)
    for _ in range(60):      # (long sides halved, so that the colours have somewhere to change)
        E = {}; new = []; lim = (.42, .8, 9)[far] * max(size)
        def half(a, b):
            nonlocal P
            if (a, b) not in E: E[a, b] = E[b, a] = len(P); P = np.vstack([P, (P[a] + P[b]) / 2])
            return E[a, b]
        done = True
        cut = {tuple(sorted((a, b))) for t in I for a, b in zip(t, t[1:] + t[:1]) if np.linalg.norm(P[a] - P[b]) > lim}
        for t in I:
            L = [(np.linalg.norm(P[t[k]] - P[t[(k + 1) % 3]]), k) for k in range(3)]; on = [k for _, k in sorted(L, reverse=True) if tuple(sorted((t[k], t[(k + 1) % 3]))) in cut]
            if not on: new.append(t); continue
            done = False; k = on[0]; a, b, c2 = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; h = half(a, b); new += [(a, h, c2), (h, b, c2)]
        I = new
        if done: break
    # broken faces, each its own light; a slow mottling and runs of water, lichen on the backs, damp at the foot
    from kit_noise import mottle
    q1, q2 = mottle(P / 1.3 + seed, seed), mottle(P / .42 + seed, seed + 1); ang = np.arctan2(P[:, 2], P[:, 0]); up = np.clip((P[:, 1] / size[1] + 1) / 1.1, 0, 1); run = np.clip(np.sin(ang * 5 + seed + q1) * .6 + np.sin(ang * 13 + seed * 2) * .4 - .2, 0, 1) * np.clip(1.15 - up, 0, 1)
    K = rgb(col)[None] * (1 + .10 * q1 + .07 * q2)[:, None]; K = K + (rgb(dark)[None] - K) * (run * .8)[:, None]; K = K * (foot + (1 - foot) * np.clip(up * 1.5, 0, 1))[:, None]; V, N, C = [], [], []; mid = P.mean(0)
    for a, b, c in I:
        n = np.cross(P[b] - P[a], P[c] - P[a]); L = np.linalg.norm(n)
        if L < 1e-7: continue
        n = n / L
        if n @ (P[a] + P[b] + P[c] - 3 * mid) < 0: n, b, c = -n, c, b
        w = np.clip((n[1] - .55) * 1.6, 0, .55); t = (rgb('#7b7a5e') if (seed + a) % 5 else rgb('#8d8a78')); V += [P[a], P[b], P[c]]; N += [n] * 3; C += [K[v] * (1 - w * .55) + t * w * .55 for v in (a, b, c)]
    m.add(np.array(V) + np.array(at, float), N, np.array(C), range(len(V)))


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
        for k in range(4 if far < 2 else 2): stone(m, (R.uniform(-.5, .5), .1 + k * .52, D * .13 * k), (L * (.66 - .10 * k), 1.0, D * (.66 - .10 * k)), seed * 5 + k, far, 8, .07, foot=.6)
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


def mat(seed):
    """a patch of one flower: lupine (blue spikes over fingered leaves)"""
    def f(far):
        m = M(seed); R = np.random.default_rng(seed); n = (58, 26, 11)[far]; big = (1, 1.5, 2.3)[far]
        for _ in range(n):
            a, d = R.uniform(0, 6.28), 1.35 * math.sqrt(R.uniform(0, 1)); x, z = math.cos(a) * d * 1.15, math.sin(a) * d; h = R.uniform(.34, .62) * (1.15 -   .3 * d / 1.35); q = R.uniform(0, 3.14); c, s_ = math.cos(q) * big, math.sin(q) * big
            leaf = ('#4f6b3a', '#5d7a42', '#46603a')[R.integers(3)]; up = lambda A, B, C, D, col: m.add([A, B, C, D], [(0, 1, 0)] * 4, rgb(col), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
            for e in (0, 1.57): cc, ss = math.cos(q + e) * big, math.sin(q + e) * big; up((x - cc * .15, .02, z - ss * .15), (x + cc * .15, .02, z + ss * .15), (x + cc * .11, h * .5, z + ss * .11), (x - cc * .11, h * .5, z - ss * .11), leaf)
            col = ('#5a4bb0', '#6d5ac4', '#4a4a9e', '#8a6cc8')[R.integers(4)]
            for e in (0, 1.57): cc, ss = math.cos(q + e) * big, math.sin(q + e) * big; up((x - cc * .034, h * .42, z - ss * .034), (x + cc * .034, h * .42, z + ss * .034), (x + cc * .010, h * 1.12, z + ss * .010), (x - cc * .010, h * 1.12, z - ss * .010), col)
        return m
    return f


def hide(m, n, P, r, c, belly=None):
    """one skin over a line of rings (half width, half height, colour); belly: the colour underneath"""
    P = np.array(P, float); V, N, C, I = [], [], [], []; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i, (p, t, (a, b)) in enumerate(zip(P, T, r)):
        s = np.cross(t, (0, 1, 0)); L = np.linalg.norm(s); s = s / L if L > .05 else np.array((0, 0, 1.)); u = np.cross(s, t)
        for j in range(n):
            q = 2 * math.pi * j / n; V.append(p + s * math.cos(q) * a + u * math.sin(q) * b); d = s * math.cos(q) / a + u * math.sin(q) / b; d /= np.linalg.norm(d); N.append(d)
            k = np.array(rgb(c[i])); w = min(1, max(0, (-d[1] - .35) * 2)) if belly else 0; C.append((k * (1 - w) + np.array(rgb(belly or c[i])) * w) * (.74 + .28 * (d[1] * .5 + .5)))
    for i in range(len(P) - 1):
        for j in range(n): A, B, D, E = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; g = np.cross(V[B] - V[A], V[D] - V[A]); I += [A, B, D, B, E, D] if g @ N[A] > 0 else [A, D, B, B, D, E]
    m.add(V, N, np.array(C), I)


def deer(k, seed, eat, col='#735843', velvet=0):
    """a mule deer, a metre at the shoulder: deep chest, thin legs with their joints, big ears, a small pale rump; eat: its nose in the grass; velvet: a buck's young antlers"""
    def f(far):
        m = M(seed); n = (14, 9, 5)[far]; K = lambda P: [(x * k, y * k, z * k) for x, y, z in P]; Q = lambda r: [(a * k, b * k) for a, b in r]; pale, dark, leg = '#c9b494', '#3b2c22', '#76563c'
        hide(m, n, K([(-.60, .86, 0), (-.57, .88, 0), (-.46, .90, 0), (-.25, .87, 0), (.02, .84, 0), (.26, .85, 0), (.42, .90, 0), (.50, .93, 0)]), Q([(.02, .02), (.09, .12), (.150, .175), (.165, .185), (.170, .195), (.150, .205), (.105, .165), (.05, .09)]), [pale, pale, col, col, col, col, col, col], pale)
        neck = [(.36, .95, 0), (.50, .90, 0), (.64, .66, 0), (.75, .42, 0), (.80, .32, 0)] if eat else [(.36, .92, 0), (.46, 1.04, 0), (.54, 1.20, 0), (.58, 1.34, 0), (.60, 1.40, 0)]
        hide(m, n, K(neck), Q([(.10, .15), (.085, .125), (.060, .085), (.052, .068), (.045, .05)]), [col] * 5, pale)
        hx, hy, dx, dy = (.78, .36, .17, -.23) if eat else (.56, 1.40, .28, -.10); at = lambda t, up=0, z=0: (hx + dx * t - dy * up, hy + dy * t + dx * up, z)
        hide(m, n, K([at(-.18), at(-.05), at(.22), at(.55), at(.88), at(1.0)]), Q([(.02, .02), (.055, .060), (.062, .070), (.040, .044), (.030, .030), (.010, .010)]), [col, col, col, pale, '#4a382c', dark], pale)
        for z in (-1, 1):
            hide(m, max(4, n // 2), K([at(-.02, .16, z * .045), at(-.12, .30, z * .10), at(-.24, .50, z * .165), at(-.32, .68, z * .20)]), Q([(.018, .012), (.042, .016), (.040, .014), (.006, .005)]), [col, '#7a5a40', '#7a5a40', dark])
            m.ball(*[q * k for q in at(.20, .10, z * .058)], .013 * k, dark, 5)
            if velvet: hide(m, 5, K([at(.0, .2, z * .03), at(-.1, .6, z * .09), at(-.05, 1.0, z * .15), at(.12, 1.25, z * .16)]), Q([(.015, .015), (.013, .013), (.011, .011), (.004, .004)]), ['#8d7252'] * 4); hide(m, 4, K([at(-.09, .75, z * .11), at(-.32, 1.05, z * .16), at(-.40, 1.2, z * .17)]), Q([(.011, .011), (.009, .009), (.003, .003)]), ['#8d7252'] * 3)
        for x, z, hind, a in ((-.42, .095, 1, -.04), (-.36, -.095, 1, .10), (.30, .085, 0, .05), (.36, -.085, 0, -.05)):
            pts = [(x, .84, z), (x + .05 + a * .3, .62, z), (x - .07 + a * .7, .42, z), (x - .03 + a, .12, z), (x + a, .02, z)] if hind else [(x, .80, z), (x + a * .3, .58, z), (x + a * .7 + .015, .38, z), (x + a, .12, z), (x + a + .015, .02, z)]
            hide(m, max(4, n * 2 // 3), K(pts), Q([(.075, .13), (.050, .085), (.027, .036), (.017, .021), (.026, .032)] if hind else [(.055, .080), (.040, .050), (.026, .031), (.017, .020), (.025, .030)]), [col, col, leg, leg, dark])
        hide(m, 5, K([(-.58, .92, 0), (-.64, .84, 0), (-.65, .74, 0)]), Q([(.022, .02), (.024, .02), (.012, .012)]), [pale, pale, dark])
        return m
    return f


def bear(k, col, seed, eat):
    """a black bear in its cinnamon coat, side on: one skin over back, neck and head, four thick legs; eat: its nose in the grass"""
    def f(far):
        m = M(seed); n = (16, 10, 6)[far]; dark, pale = '#2a1c14', '#94704e'
        def skin(P, r, c):
            P = np.array(P, float); V, N, C, I = [], [], [], []; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
            for i, (p, t, (a, b)) in enumerate(zip(P, T, r)):
                s = np.cross(t, (0, 1, 0)); s /= np.linalg.norm(s) + 1e-9; u = np.cross(s, t)
                for j in range(n): q = 2 * math.pi * j / n; V.append(p + s * math.cos(q) * a + u * math.sin(q) * b); d = s * math.cos(q) / a + u * math.sin(q) / b; N.append(d / np.linalg.norm(d)); C.append(rgb(c[i]) * (.72 + .30 * (N[-1][1] * .5 + .5) + .05 * math.sin(q * 5 + i * 2.1)))
            for i in range(len(P) - 1):
                for j in range(n): A, B, D, E = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; g = np.cross(V[B] - V[A], V[D] - V[A]); I += [A, B, D, B, E, D] if g @ N[A] > 0 else [A, D, B, B, D, E]
            m.add(V, N, np.array(C), I)
        h = (.50, .32) if eat else (1.06, 1.02); X = [(-.80, .62, 0), (-.76, .70, 0), (-.60, .80, 0), (-.36, .87, 0), (-.08, .85, 0), (.20, .90, 0), (.42, .93, 0), (.60, .5 * (.93 + h[0]) + .10, 0), (.76, h[0] + .10, 0), (.88, h[0] + .02, 0), (.98, h[0] - .07, 0), (1.10, h[1] - .02, 0), (1.21, h[1] - .07, 0), (1.24, h[1] - .08, 0)]
        skin([(x * k, y * k, z * k) for x, y, z in X], [(a * k, b * k) for a, b in ((.05, .05), (.22, .24), (.35, .37), (.40, .41), (.40, .42), (.38, .41), (.31, .36), (.24, .27), (.205, .215), (.20, .20), (.165, .165), (.095, .095), (.07, .065), (.02, .02))], [col] * 11 + [pale, pale, dark])
        for x, z, a in ((-.56, .21, -.06), (-.48, -.21, .12), (.34, .20, .13), (.42, -.20, -.07)): skin([(x * k, .72 * k, z * k), ((x + a * .3) * k, .42 * k, z * 1.05 * k), ((x + a) * k, .12 * k, z * 1.05 * k), ((x + a + .06) * k, .02 * k, z * 1.05 * k)], [(.19 * k, .19 * k), (.13 * k, .13 * k), (.10 * k, .10 * k), (.12 * k, .13 * k)], [col, col, dark, dark])
        for z in (-1, 1): m.ball(.83 * k, (h[0] + .24) * k, z * .155 * k, .078 * k, dark, max(5, n // 2))
        return m
    return f


def bark(m, a, b, r0, r1, far, col, dark, seed, bend=0.):
    """a great trunk with its furrowed bark; its far end torn"""
    n, k = ((30, 16), (14, 8), (7, 4))[far]; a, b = np.array(a, float), np.array(b, float); T = (b - a) / np.linalg.norm(b - a); s = np.cross(T, (0, 1, 0)); s /= np.linalg.norm(s); u = np.cross(s, T); V, N, C, I = [], [], [], []
    for j in range(k + 1):
        t = j / k; p = a + (b - a) * t + u * bend * math.sin(t * math.pi); r = r0 + (r1 - r0) * t ** .8
        for i in range(n): q = 2 * math.pi * i / n; d = s * math.cos(q) + u * math.sin(q); f = .5 + .5 * math.sin(q * 11 + seed + 1.6 * math.sin(t * 9 + q * 2)); V.append(p + d * r * (.93 + .09 * f + .05 * math.sin(q * 3 + t * 5)) + T * (.9 * math.sin(q * 5 + seed) if j == k else 0)); N.append(d); w = max(0, d[1] - .55) * 1.6; c = rgb(dark) * (1 - f) + rgb(col) * f; C.append((c * (1 - w) + rgb('#5c6a34') * w) * (.55 + .45 * (d[1] + 1) / 2))
    for j in range(k):
        for i in range(n): A, B, E, F = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n; g = np.cross(V[B] - V[A], V[E] - V[A]); I += [A, B, E, B, F, E] if g @ N[A] > 0 else [A, E, B, B, E, F]
    m.add(V, N, np.array(C), I); m.ball(*(b - T * r1 * 1.25), r1 * .93, '#6b4e36', max(6, n // 2), sy=.9); m.ball(*a, r0 * .97, dark, max(6, n // 2), sy=.9)


def roots(m, at, R0, far, seed):
    r = np.random.default_rng(seed); x, y, z = at; m.ball(x, y, z, R0 * .62, '#5a4632', (14, 9, 6)[far], sy=1)
    for i in range((22, 14, 7)[far]):
        q = i * 2.399 + r.uniform(-.2, .2); L = R0 * r.uniform(.75, 1.15); e = (x - r.uniform(.3, 1.3), y + math.sin(q) * L, z + math.cos(q) * L); m.rod((x, y + math.sin(q) * R0 * .3, z + math.cos(q) * R0 * .3), e, .24, .05, (7, 5, 4)[far], ('#6b533b', '#54402d')[i % 2])


def spanlog(far):
    """a fallen cedar, 46 m long, lying over the road from bank to bank, 6 m over it; its foot along +x"""
    m = M(71); bark(m, (-22, 8.2, 0), (24, 6.9, .8), 1.45, .72, far, '#8a5a3a', '#4a3022', 5, .5); roots(m, (-22.6, 8.0, 0), 3.4, far, 9)
    for x, z in ((14, 1), (17, -1), (19.5, 1), (21.5, -1)): m.rod((x, 7.4, 0), (x + 1.2, 8.6, z * 2.0), .16, .05, 5, '#6b4a34')
    return m


def rootlog(far):
    m = M(72); bark(m, (-11, 1.5, 0), (15, .85, .8), 1.5, .8, far, '#8a5a3a', '#4a3022', 8); roots(m, (-11.6, 1.7, 0), 3.0, far, 12)
    for x, z in ((6, 1), (9, -1), (12, 1)): m.rod((x, 1.4, 0), (x + 1, 2.8, z * 1.6), .15, .04, 5, '#6b4a34')
    return m


KIT = {'hh_spanlog': spanlog, 'hh_rootlog': rootlog, 'hh_deera': deer(1.0, 61, True), 'hh_deerb': deer(1.0, 62, False, '#7a5e48'), 'hh_deerc': deer(1.12, 63, False, '#6a503c', 1), 'hh_bear': bear(1.15, '#4e3426', 51, True), 'hh_bearcub': bear(.55, '#452d20', 52, False), 'hh_bearcubb': bear(.5, '#3a271c', 53, True), 'hh_lupine': mat(41), 'hh_lupineb': mat(42),
       'hh_a_wornrock': heap(1, [(0, 0, 1.9, 2.6), (2.3, .7, 1.1, 1.3), (-1.9, .9, .8, .9)]), 'hh_b_wornrock': heap(2, [(0, 0, 2.6, 2.2), (-2.7, -.6, 1.2, 1.5), (1.6, 2.0, .7, .7)]), 'hh_c_wornrock': heap(3, [(0, 0, 3.4, 4.3), (3.3, 1.1, 1.6, 2.0), (-3.0, 1.4, 1.2, 1.3), (1.2, -3.0, .8, .8)]), 'hh_d_wornrock': heap(4, [(0, 0, 1.3, 1.5), (1.6, .3, .7, .8)]), 'hh_e_wornrock': heap(5, [(-1.2, 0, 1.6, 3.2), (1.5, .4, 1.8, 2.3), (.2, 1.9, .9, 1.0)]),
       'hh_housea_wornrock': heap(6, [(0, 0, 6.2, 8.6), (6.4, 1.6, 3.0, 4.2), (-6.2, 1.0, 2.4, 2.8), (3.2, -5.4, 1.5, 1.6), (-3.4, -5.6, 1.1, 1.2)]), 'hh_houseb_wornrock': heap(7, [(0, 0, 5.2, 11.0), (-5.2, 1.4, 3.4, 5.4), (5.0, -.8, 2.2, 2.6), (.8, -4.8, 1.3, 1.4)]), 'hh_housec_wornrock': heap(8, [(0, 0, 7.4, 6.4), (7.6, .8, 2.6, 3.4), (-6.9, 2.0, 3.2, 4.4), (-4.6, -4.4, 1.4, 1.5)]),
       'hh_slaba_wornrock': slab(9, 17, 10), 'hh_slabb_wornrock': slab(10, 12, 8), 'hh_silverloga': silverlog(11, 8.5), 'hh_silverlogb': silverlog(12, 6), 'hh_charreda': charred(13, 5.2), 'hh_charredb': charred(14, 3.1), 'hh_fallen': fallen}


def pack(m):
    V, N, C, I = np.array(m.V), np.array(m.N, float), np.array(m.C), np.array(m.I); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; b = lambda a, t: base64.b64encode(np.ascontiguousarray(a.astype(t)).tobytes()).decode(); return {'position': b(np.round(V[I] * SCALE), '<i2'), 'normal': b(np.round(N[I] * 127), 'i1'), 'color': b(np.round(np.clip(C[I], 0, 255)), 'u1'), 'triangles': len(I) // 3}


if __name__ == '__main__':
    A = {k + tail: pack(f(l)) for k, f in KIT.items() for l, tail in enumerate(('', '-lod1', '-lod2'))}; p = os.path.join(ROOT, 'models/hetchhetchy/shore.json')
    json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Hetch Hetchy: granite and dead wood of the shore: tools/hetchhetchy/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) // 1024, 'KB', {k: v['triangles'] for k, v in A.items() if 'lod' not in k})
