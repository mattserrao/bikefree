#!/usr/bin/env python3
"""Central Park's own models, in numpy: Bethesda Terrace with its arcade, stairs and angel; Bow Bridge; the rock Belvedere stands on; a ball field; the bronze cat of Cat Hill; model sailboats; the little fall at the Pool;
and, for the street kit, park rocks and the arches' parapet stones. Placed models have three levels, front −z.
  python3 tools/centralpark/kit.py      → models/centralpark/sights.json, models/centralpark/street.json"""
import base64, gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
b64 = lambda a: base64.b64encode(a.tobytes()).decode(); SCALE = 50
mix = lambda a, b, k: rgb(a) * (1 - k) + rgb(b) * k
hexed = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
SAND, SANDL, SANDD, SHADE = '#c9ad82', '#dcc6a0', '#a88c64', '#5c4a36'
BRONZE, BRONZEL, WATER, FOAM = '#4f7f6c', '#7fae98', '#3f6f82', '#e6eff2'
CREAM, CREAMD, DECK = '#efe8d6', '#cfc5ae', '#8a6f52'
SCHIST, SCHISTL, SCHISTD, MOSS, TURF = '#7f7b74', '#9c978d', '#5f5b56', '#7d8450', '#7d8f45'


def ellipsoid(m, c, r, col, seg=10, yaw=0, pitch=0, top=None):
    """An egg: radii r along its own x, y, z, then pitched (nose up) and turned."""
    n = max(4, seg // 2); V, N, C, I = [], [], [], []; cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    def T(x, y, z): x, y = x * cp - y * sp, x * sp + y * cp; return (x * cy + z * sy, y, -x * sy + z * cy)
    for j in range(n + 1):
        t = math.pi * j / n
        for i in range(seg): a = 2 * math.pi * i / seg; d = (math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)); p = T(d[0] * r[0], d[1] * r[1], d[2] * r[2]); q = T(d[0] / r[0], d[1] / r[1], d[2] / r[2]); l = math.hypot(*q); V.append([c[k] + p[k] for k in range(3)]); N.append([v / l for v in q]); C.append(rgb(top) if top and d[1] > .3 else rgb(col))
    for j in range(n):
        for i in range(seg): a, b, e, f = j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg; I += [a, b, e, b, f, e]
    m.add(V, N, np.array(C), I)


def arches(m, x0, x1, z, depth, y0, spring, top, n, pier, col, far, back=SHADE):
    """A wall of round arches seen from −z: piers, arch rings, spandrels, and the shade behind."""
    w = (x1 - x0) / n; r = (w - pier) / 2; k = (10, 6, 4)[far]
    for i in range(n + 1): m.box(x0 + i * w, y0, z + depth / 2, pier if 0 < i < n else pier * 1.5, spring - y0, depth, col); m.box(x0 + i * w, spring - .28, z + depth / 2, pier + .22, .28, depth + .22, SANDL)
    for i in range(n):
        c = x0 + (i + .5) * w; P = [(c - math.cos(math.pi * j / k) * r, spring + math.sin(math.pi * j / k) * r) for j in range(k + 1)]
        for (a, b), (d, e) in zip(P, P[1:]):
            m.quad((d, e, z), (a, b, z), (a, top, z), (d, top, z), col); m.quad((a, b, z), (d, e, z), (d, e, z + depth), (a, b, z + depth), SANDD)
            if far == 0: q = 1.10; f = lambda x, y: (c + (x - c) * q, spring + (y - spring) * q); g, h = f(a, b), f(d, e); m.quad((*h, z - .08), (*g, z - .08), (a, b, z - .08), (d, e, z - .08), SANDL)
        for s in (-1, 1): m.quad((c + s * r + (pier / 2 if s > 0 else 0), spring, z), (c + s * r - (0 if s > 0 else pier / 2), spring, z), (c + s * r - (0 if s > 0 else pier / 2), top, z), (c + s * r + (pier / 2 if s > 0 else 0), top, z), col)
    if back: m.quad((x1, y0, z + depth + 3.4), (x0, y0, z + depth + 3.4), (x0, top, z + depth + 3.4), (x1, top, z + depth + 3.4), back); m.quad((x0, top - .3, z + depth), (x1, top - .3, z + depth), (x1, top - .3, z + depth + 3.4), (x0, top - .3, z + depth + 3.4), '#b5813f', both=True)


def balustrade(m, a, b, far, h=1.05, every=.62, col=SAND, rail=SANDL):
    """A stone balustrade from a to b (it may slope)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); yaw = -math.atan2(b[2] - a[2], b[0] - a[0]); n = max(1, round(L / 2.4))
    def bar(y0, y1, t, c):
        d = np.array([-(b - a)[2], 0, (b - a)[0]]); d = d / (np.linalg.norm(d) + 1e-9) * t / 2; lo, hi = np.array([0, y0, 0]), np.array([0, y1, 0])
        for s in (-1, 1): p = [a + d * s + lo, b + d * s + lo, b + d * s + hi, a + d * s + hi]; m.quad(*(p if s > 0 else p[::-1]), c)
        m.quad(a - d + hi, b - d + hi, b + d + hi, a + d + hi, c); m.quad(a + d + hi, b + d + hi, b - d + hi, a - d + hi, c)
    bar(0, .22, .42, col); bar(h - .2, h, .5, rail)
    if far == 2: bar(.22, h - .2, .16, SANDD); return
    k = int(L / (every if not far else every * 2))
    for i in range(k): p = a + (b - a) * (i + .5) / k; m.box(p[0], p[1] + .2, p[2], .2 if not far else .34, h - .38, .2, col, yaw=yaw)


def stairs(m, x0, x1, za, ya, zb, yb, far):
    """A flight from (za, ya) down to (zb, yb), za > zb: treads light, risers in shade."""
    n = (18, 12, 7)[far]
    for i in range(n):
        z0, z1 = zb + (za - zb) * i / n, zb + (za - zb) * (i + 1) / n; y0, y1 = yb + (ya - yb) * i / n, yb + (ya - yb) * (i + 1) / n
        m.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), SANDD); m.quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), SANDL)


def urn(m, x, y, z, k=1., col=SANDL, green=True, seg=8):
    m.lathe(x, y, z, [(.30 * k, 0), (.30 * k, .12 * k), (.12 * k, .2 * k), (.14 * k, .34 * k), (.46 * k, .7 * k), (.52 * k, .78 * k), (.40 * k, .78 * k), (.01, .72 * k)], seg, col)
    if green: ellipsoid(m, (x, y + .92 * k, z), (.46 * k, .30 * k, .46 * k), '#b8542f', seg, top='#d98a2b')


def angel(m, x, y, z, k, far):
    """The Angel of the Waters: a striding figure in a long robe, one hand held out over the water, her wings open behind her."""
    s = (12, 8, 6)[far]; o = lambda a, b, c: (x + a * k, y + b * k, z + c * k)
    m.lathe(x, y, z, [(.52 * k, 0), (.46 * k, .3 * k), (.33 * k, .85 * k), (.25 * k, 1.2 * k), (.29 * k, 1.5 * k), (.22 * k, 1.68 * k), (.08 * k, 1.74 * k)], s, BRONZE)
    ellipsoid(m, o(0, 1.92, -.03), (.13 * k, .16 * k, .14 * k), BRONZE, s, top=BRONZEL); m.rod(o(.20, 1.56, 0), o(.62, 1.40, -.36), .075 * k, .05 * k, 6, BRONZE); m.rod(o(-.20, 1.56, 0), o(-.40, 1.12, -.18), .075 * k, .05 * k, 6, BRONZE); m.rod(o(-.40, 1.12, -.18), o(-.30, 1.0, -.42), .055 * k, .04 * k, 6, BRONZE)
    F = [(.10, 1.62), (.34, 2.18), (.62, 2.62), (.90, 2.86), (1.00, 2.52), (1.02, 2.10), (.94, 1.70), (.76, 1.30), (.50, .96), (.14, .98)]; F = F if far == 0 else F[::2] + [F[-1]]
    for g in (-1, 1):      # a wing: swept up from the shoulder, its long feathers hanging from the edge
        for i, (q, w) in enumerate(zip(F[1:], F[2:])): f = lambda v: o(g * v[0], v[1], .16 + .30 * v[0]); m.quad(o(g * .10, 1.45, .14), f(q), f(w), f(w), BRONZEL if i % 2 else BRONZE, both=True)

def bethesda(far):
    """Origin: the fountain's middle, on the lower terrace. The arcade and its two stairs stand behind it (+z)."""
    m = M(1); H = 7.2; F = 17.5; W = 14.5; S = 24.; s = (40, 24, 14)[far]; r = np.random.default_rng(5)
    # the lower terrace: red brick laid in fields between bands of pale stone
    X, Z0, Z1 = 27., -22., F
    m.box(0, -3, (Z0 + Z1) / 2, 2 * X + 1.2, 3.12, Z1 - Z0 + 1.2, SANDL); nx, nz = ((12, 9), (6, 5), (4, 3))[far]
    for i in range(nx):
        for j in range(nz):
            a, b = -X + 2 * X * i / nx, -X + 2 * X * (i + 1) / nx; c, d = Z0 + (Z1 - Z0) * j / nz, Z0 + (Z1 - Z0) * (j + 1) / nz; e = .32
            q = mix('#b4674a', '#93503c', r.uniform(0, 1)) if (i + j) % 2 else mix('#c07a58', '#a55f45', r.uniform(0, 1)); m.quad((a + e, .15, c + e), (a + e, .15, d - e), (b - e, .15, d - e), (b - e, .15, c + e), q)
    # the great basin
    m.lathe(0, 0, 0, [(12.4, .12), (12.4, .32), (11.9, .34), (11.9, .95), (12.1, 1.02), (12.1, 1.16), (11.3, 1.16), (11.3, .75), (.01, .75)], s, SANDL)
    m.lathe(0, 0, 0, [(11.32, .80), (6, .82), (.01, .83)], s, WATER, gloss=.8)
    m.lathe(0, .6, 0, [(3.0, 0), (3.0, .5), (2.3, .7), (2.0, 1.7), (2.5, 1.95), (2.5, 2.1), (1.25, 2.3), (1.05, 3.1)], (20, 12, 8)[far], SANDD); m.lathe(0, 3.6, 0, [(.9, 0), (1.5, .25), (3.7, .75), (3.9, .92), (3.55, .94), (.01, .80)], (28, 16, 10)[far], BRONZE)
    for i in range((4, 4, 0)[far]): a = i * math.pi / 2 + .78; ellipsoid(m, (math.cos(a) * .72, 5.05, math.sin(a) * .72), (.26, .62, .26), BRONZE, 7)
    m.lathe(0, 4.4, 0, [(.42, 0), (.36, 1.3), (.8, 1.5), (1.65, 1.78), (1.72, 1.9), (.9, 2.0), (.55, 2.35)], (18, 12, 8)[far], BRONZE); angel(m, 0, 6.6, 0, 1.75, far)
    if far < 2:      # its water falls in two thin veils
        for R, y0, y1, n in ((3.95, 4.5, .85, (30, 14)[far]), (1.74, 6.25, 4.5, (14, 8)[far])):
            for i in range(n): a, b = i / n * 6.283, (i + .42) / n * 6.283; p = lambda t, y, k: (math.cos(t) * R * k, y, math.sin(t) * R * k); m.quad(p(a, y0, 1), p(b, y0, 1), p(b, y1, 1.10), p(a, y1, 1.10), '#cfe0e6', both=True, glow=.05)
    else: m.lathe(0, .85, 0, [(4.3, 0), (3.95, 3.6)], 10, '#b9ccd2')
    # the arcade under the upper terrace
    arches(m, -W, W, F, 1.1, .12, 3.5, 6.1, 7, 1.1, SAND, far); m.box(0, 6.1, F + .55, 2 * W + 1.6, .45, 1.5, SANDL); m.box(0, 6.55, F + .5, 2 * W + 1.6, H - 6.55, 1.2, SAND)
    if not far:
        for i in range(8): x = -W + i * 2 * W / 7; m.lathe(x, 4.55, F - .10, [(.36, 0), (.36, .10), (.01, .14)], 10, SANDL, axis=(0, 0, -1))
    # the two flights, each with a landing, between cheek walls that end in carved piers
    for g in (-1, 1):
        a, b = sorted((g * (W + .9), g * S)); stairs(m, a, b, F + 9, H, F + 1.5, 3.9, far); m.quad((a, 3.9, F - 1.5), (a, 3.9, F + 1.5), (b, 3.9, F + 1.5), (b, 3.9, F - 1.5), SANDL); stairs(m, a, b, F - 1.5, 3.9, F - 9, .12, far)
        for x in (a, b):
            for z0, y0, z1, y1 in ((F + 9, H, F + 1.5, 3.9), (F + 1.5, 3.9, F - 1.5, 3.9), (F - 1.5, 3.9, F - 9, .12)):
                for t in (-.42, .42): p = [(x + t, -2.5, z0), (x + t, -2.5, z1), (x + t, y1 + .1, z1), (x + t, y0 + .1, z0)]; m.quad(*(p if t < 0 else p[::-1]), SAND)
                balustrade(m, (x, y0, z0), (x, y1, z1), far)
            for z, y in ((F - 9.5, .12), (F - 1.5, 3.9), (F + 1.5, 3.9)): m.box(x, y - 3, z, 1.35, 4.7, 1.35, SAND); m.box(x, y + 1.7, z, 1.65, .28, 1.65, SANDL)
            urn(m, x, 2.1, F - 9.5, 1.25, seg=(10, 7, 5)[far])
    # the upper terrace: its front rail, its walls down to the ground, a lawn behind
    D = F + 24; m.box(0, -2.5, (F + 9 + D) / 2, 2 * S + 6, H + 2.5, D - F - 9, SAND); m.quad((-W, H, F + .3), (-W, H, F + 9.2), (W, H, F + 9.2), (W, H, F + .3), SANDL)
    m.quad((-S - 3, H + .03, F + 13), (-S - 3, H + .03, D), (S + 3, H + .03, D), (S + 3, H + .03, F + 13), TURF); balustrade(m, (-W, H, F + .5), (W, H, F + .5), far)
    for g in (-1, 1): m.box(g * (S + 2.2), -2.5, F + 2, 3.4, 5.2, 14, SAND); m.quad((g * (S + 2.2) - 1.7, 2.72, F - 5), (g * (S + 2.2) - 1.7, 2.72, F + 9), (g * (S + 2.2) + 1.7, 2.72, F + 9), (g * (S + 2.2) + 1.7, 2.72, F - 5), TURF); balustrade(m, (g * (S + .5), H, F + 9.3), (g * (S + 3), H, F + 9.3), far)
    # the two tall masts with their long pennants
    for g, c, d in ((-1, '#b7352c', '#e0b04a'), (1, '#2f5f96', '#e9e2d0')):
        x, z = g * 19, -16; m.lathe(x, .1, z, [(1.0, 0), (.8, .7), (.42, 1.1), (.24, 1.5), (.16, 7), (.09, 15.5)], (10, 7, 5)[far], BRONZE); ellipsoid(m, (x, 15.8, z), (.28, .34, .28), '#d8b050', 7); n = (9, 5, 3)[far]
        for i in range(n):
            f = lambda t: (x + .15 + 5.4 * t, 14.9 - .9 * t + .22 * math.sin(6 * t), z + .55 * math.sin(4.6 * t)); u, v = f(i / n), f((i + 1) / n); h = lambda t: 2.0 * (1 - .72 * t); a, b = h(i / n), h((i + 1) / n)
            for y0, y1, k in ((1, .64, d), (.64, .36, c), (.36, 0, d)): m.quad((u[0], u[1] - a * y0, u[2]), (v[0], v[1] - b * y0, v[2]), (v[0], v[1] - b * y1, v[2]), (u[0], u[1] - a * y1, u[2]), k, both=True)
    return m


def bowbridge(far):
    """A low bow of cast iron, painted cream, 48 m along x between stone abutments; y 0 is the water."""
    m = M(2); L, w = 24., 2.9; n = (48, 24, 12)[far]; Y = lambda x: 2.1 + 3.3 * (1 - (x / L) ** 2); B = lambda x: .55 + 4.05 * (1 - (abs(x) / 20.2) ** 2.2) if abs(x) < 20.2 else -.5; X = [-L + 2 * L * i / n for i in range(n + 1)]
    for a, b in zip(X, X[1:]):
        m.quad((a, Y(a), -w), (a, Y(a), w), (b, Y(b), w), (b, Y(b), -w), DECK); m.quad((a, max(-.6, B(a)), w), (a, max(-.6, B(a)), -w), (b, max(-.6, B(b)), -w), (b, max(-.6, B(b)), w), CREAMD)
        for z in (-w, w):
            for y0, y1, c, t in ((None, -.30, CREAM, 0), (-.30, .02, CREAMD, .14)):
                lo = lambda x: B(x) if y0 is None else Y(x) + y0; p = [(b, max(-.6, lo(b)), z), (a, max(-.6, lo(a)), z), (a, Y(a) + y1, z), (b, Y(b) + y1, z)]; o = math.copysign(t, z); p = [(q[0], min(q[1], Y(q[0]) + y1), q[2] + o) for q in p]; m.quad(*(p if z < 0 else p[::-1]), c)
            q = z * 1.0
            for y, h in ((.12, .10), (1.18, .15)): p = [(b, Y(b) + y, q), (a, Y(a) + y, q), (a, Y(a) + y + h, q), (b, Y(b) + y + h, q)]; m.quad(*p, CREAM, both=True); m.quad((a, Y(a) + y + h, q - .09), (a, Y(a) + y + h, q + .09), (b, Y(b) + y + h, q + .09), (b, Y(b) + y + h, q - .09), CREAM)
    k = (38, 24, 12)[far]; step = 2 * L / k
    for z in (-w, w):
        for i in range(k):      # the rail's interlaced rings
            x = -L + (i + .5) * step; c = Y(x) + .70; R = min(step * .62, .50 if far < 2 else 1.4); s = (12, 8, 0)[far]
            for j in range(s): a, b = j / s * 6.283, (j + 1) / s * 6.283; f = lambda t, q: (x + math.cos(t) * q * (step * .60 / R if far < 2 else 1), c + math.sin(t) * min(q, .5), z); m.quad(f(a, R), f(b, R), f(b, R * .78), f(a, R * .78), CREAM, both=True)
            if i % 4 == 0 or far == 2: m.box(x - step / 2, Y(x - step / 2), z, .20 if far < 2 else .3, 1.36, .20, CREAM)
        for i in range((14, 8, 0)[far]):      # panels along the arch's face
            x = -17.5 + 35 * i / ((14, 8, 1)[far] - 1); h = Y(x) - .42 - B(x)
            if h > .5: ellipsoid(m, (x, B(x) + h * .5, z), (min(.8, h * .42), min(.8, h * .42), .07), CREAMD, 10)
        for x in (-L, -L * .52, L * .52, L): urn(m, x, Y(x) + 1.36 if abs(x) < L else 3.7, z, 1.35, CREAM, seg=(10, 7, 5)[far])
    for g in (-1, 1):      # the abutments: dressed stone, wing walls into the bank
        for j in range(5): m.box(g * (L - .6 + j * .35), -3 + j * .95, 0, 6.2 - j * .7, .97, 2 * w + 2.4 - j * .12, hexed(mix(SCHIST, SAND, .35 + .1 * (j % 2))))
        for z in (-w, w): m.box(g * L, -1, z, 1.5, 4.5, 1.2, CREAMD); m.box(g * L, 3.5, z, 1.75, .22, 1.45, CREAM)
        for z in (-1, 1): m.box(g * (L + 4.4), -3, z * (w + .8), 8, 5.6, .7, hexed(mix(SCHIST, SAND, .4)), yaw=-g * z * .22); m.box(g * (L + 4.4), 2.6, z * (w + .8), 8.2, .22, .95, CREAMD, yaw=-g * z * .22)
        m.quad((g * L, 2.12, -w * g), (g * L, 2.12, w * g), (g * (L + 9), 1.2, (w + .5) * g), (g * (L + 9), 1.2, -(w + .5) * g), '#8f8b83')
    return m


def slab(m, r, x, y, z, w, h, d, yaw, col, tilt=.05):
    """One bed of schist: a long block split off along its grain, its corners worn, moss on top."""
    P = []; c, s = math.cos(yaw), math.sin(yaw)
    for v in (0, 1):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): j = r.uniform(-.09, .09, 3); k = 1 - .16 * v; P.append((a * w / 2 * k + j[0] * w, v * h * (1 + j[1]) + (a * tilt * w if v else 0), b * d / 2 * k + j[2] * d))
    P = [(x + a * c + b * s, y + q, z - a * s + b * c) for a, q, b in P]; base = mix(col, SCHISTL, r.uniform(0, .5)) if r.random() < .55 else mix(col, SCHISTD, r.uniform(0, .45))
    for q, k in (((1, 0, 4, 5), .98), ((2, 1, 5, 6), .86), ((3, 2, 6, 7), .80), ((0, 3, 7, 4), .92)): m.quad(*[P[i] for i in q], base * k)
    m.quad(P[4], P[7], P[6], P[5], base * 1.10 if r.random() < .6 else mix(MOSS, SCHISTL, r.uniform(.1, .5)))


def crag(m, seed, rx, rz, H, tiers, far, wide=5.5, lid=TURF, steep=.10):
    """An outcrop: tiers of split beds stepping back, a floor on each."""
    r = np.random.default_rng(seed); h = H / tiers
    for t in range(tiers):
        k = 1 - steep * t; y = h * t; n = max(6, round(6.283 * math.sqrt((rx * rx + rz * rz) / 2) * k / (wide * (1, 1.35, 2.1)[far]))); off = r.uniform(0, 6)
        for i in range(n):
            a = off + i / n * 6.283; jut = 1 + r.uniform(-.06, .07); x, z = math.cos(a) * rx * k * jut, math.sin(a) * rz * k * jut; w = 6.283 * math.hypot(math.sin(a) * rx, math.cos(a) * rz) * k / n * 1.22
            yaw = -math.atan2(math.cos(a) * rz, -math.sin(a) * rx); low = 4.5 if t == 0 else .5; slab(m, r, x * .93, y - low, z * .93, w, h * r.uniform(.86, 1.14) + low, wide * r.uniform(.75, 1.1), yaw, SCHIST)
        s = (26, 16, 10)[far]; m.lathe(0, y + h * .90, 0, [(1, 0), (.01, .02)], s, lid); V = m.V[-2 * s:]; m.V[-2 * s:] = [np.array((v[0] * rx * k * .94, v[1], v[2] * rz * k * .94)) for v in V]
    return m


def vistarock(far): return crag(M(3), 31, 27, 19, 11.5, 4, far, 6.0)
def woodcrag(seed, rx, rz, H, tiers): return lambda far: crag(M(4), seed, rx, rz, H, tiers, far, 3.4, '#8a6b3a', .17)


def ballfield(far):
    """A diamond: raked clay, chalk lines, bases, a tall wire backstop, a bench each side. Home plate at the origin, the field opens to −z."""
    m = M(6); CLAY, CHALK, GREEN = '#b98b5e', '#f1eee4', '#2f4a38'; s = (22, 14, 8)[far]
    fan = lambda R, y, c, a0=-2.40, a1=-.74: [m.quad((0, y, 1.5), (math.cos(a0 + (a1 - a0) * (i + 1) / s) * R, y, math.sin(a0 + (a1 - a0) * (i + 1) / s) * R), (math.cos(a0 + (a1 - a0) * i / s) * R, y, math.sin(a0 + (a1 - a0) * i / s) * R), (math.cos(a0 + (a1 - a0) * i / s) * R, y, math.sin(a0 + (a1 - a0) * i / s) * R), c) for i in range(s)]
    fan(27, .10, CLAY); d = 18.; k = d / math.sqrt(2); m.quad((0, .14, -5), (-k + 3.4, .14, -k), (0, .14, -2 * k + 5), (k - 3.4, .14, -k), TURF); m.quad((k - 3.4, .14, -k), (0, .14, -2 * k + 5), (-k + 3.4, .14, -k), (0, .14, -5), TURF)
    m.lathe(0, .10, -k - 1, [(2.3, .05), (1.4, .22), (.01, .26)], 14 if far < 2 else 8, CLAY); m.lathe(0, .08, 0, [(3.4, .03), (.01, .06)], 14 if far < 2 else 8, CLAY)
    for x, z in ((k, -k), (0, -2 * k), (-k, -k)): m.box(x, .14, z, .6, .12, .6, CHALK, yaw=.785)
    for g in (-1, 1): m.box(g * 13, .12, -13, 36, .02, .14, CHALK, yaw=g * .785)
    P = [(-9.5, 1.0), (-4.2, 5.2), (4.2, 5.2), (9.5, 1.0)]; T = (4.2, 6.4, 6.4, 4.2)
    for (a, b), (c, d), h, q in zip(P, P[1:], T, T[1:]):
        n = (5, 3, 2)[far]
        for i in range(n + 1): u = i / n; m.rod((a + (c - a) * u, -.5, b + (d - b) * u), (a + (c - a) * u, h + (q - h) * u, b + (d - b) * u), .07, .07, 5, GREEN)
        for j in range((9, 5, 3)[far]): u = (j + 1) / (9, 5, 3)[far]; m.rod((a, h * u, b), (c, q * u, d), .035 if j + 1 < (9, 5, 3)[far] else .07, .035, 4, GREEN)
        if far == 0: [m.rod((a + (c - a) * i / 22, 0, b + (d - b) * i / 22), (a + (c - a) * i / 22, h + (q - h) * i / 22, b + (d - b) * i / 22), .014, .014, 3, '#55675b') for i in range(23)]
    for g in (-1, 1): m.box(g * 13, .45, -2.5, .4, .08, 6, '#9a7a55', yaw=g * -.2); [m.box(g * 13, 0, -2.5 + t, .12, .45, .12, GREEN) for t in (-2.4, 0, 2.4)]
    return m


def stillhunt(far):
    """The bronze cat that gave Cat Hill its name: long and low, one paw forward, tail trailing. Its nose −z."""
    m = M(7); C, D = '#77866a', '#a9b592'; s = (14, 9, 6)[far]; Q = math.pi / 2; e = lambda c, r, pitch=0., col=C: ellipsoid(m, c, r, col, s, yaw=Q, pitch=pitch, top=D)
    e((0, .98, .55), (1.75, .34, .36)); e((0, 1.10, 1.85), (.72, .48, .46), -.15); e((0, 1.16, -.95), (.66, .46, .42), .1); e((0, 1.22, -1.75), (.62, .25, .24), .12)      # belly, haunches, shoulders, neck
    e((0, 1.40, -2.42), (.36, .28, .29)); e((0, 1.30, -2.74), (.20, .13, .17)); m.box(0, 1.31, -2.93, .12, .07, .05, '#3c463a')
    for g in (-1, 1):
        ellipsoid(m, (g * .19, 1.67, -2.36), (.09, .13, .05), C, 7, top=D); m.box(g * .13, 1.42, -2.68, .07, .05, .04, '#e0b04a')
        f = -.55 if g > 0 else .35      # (one foreleg reaching, one drawn back)
        m.rod((g * .30, 1.05, -1.05), (g * .33, .58, -1.05 + f * .55), .19, .12, 8, C); m.rod((g * .33, .58, -1.05 + f * .55), (g * .33, .10, -1.10 + f * 1.15), .12, .09, 8, C); e((g * .33, .08, -1.24 + f * 1.15), (.25, .09, .13))
        m.rod((g * .30, 1.02, 1.95), (g * .36, .62, 1.45), .24, .15, 8, C); m.rod((g * .36, .62, 1.45), (g * .36, .34, 2.05), .14, .09, 8, C); m.rod((g * .36, .34, 2.05), (g * .36, .08, 1.80), .09, .09, 7, C); e((g * .36, .08, 1.62), (.26, .09, .13))
    P = [(0, 1.18, 2.45), (.06, .88, 3.0), (.14, .52, 3.5), (.24, .34, 4.05), (.34, .42, 4.5), (.38, .66, 4.72)]
    for a, b in zip(P, P[1:]): m.rod(a, b, .10, .09, 8, C)
    ellipsoid(m, P[-1], (.12, .12, .12), C, 8); return m


def sailboat(seed, sail, stripe):
    def f(far):
        m = M(8); n = (8, 5, 3)[far]
        for i in range(n):
            u, v = i / n, (i + 1) / n; w = lambda t: .62 * math.sin(math.pi * min(1, .10 + .90 * t)) ** .7 * (1 if t < .999 else 0); z = lambda t: 1.9 - 4.0 * t
            for g in (-1, 1): p = [(g * w(u), .55, z(u)), (g * w(v), .55, z(v)), (g * w(v) * .4, -.12, z(v)), (g * w(u) * .4, -.12, z(u))]; m.quad(*p, stripe, both=True)
            m.quad((-w(u), .55, z(u)), (w(u), .55, z(u)), (w(v), .55, z(v)), (-w(v), .55, z(v)), '#b98a55', both=True)
        m.rod((0, .5, -.2), (0, 6.2, -.1), .05, .03, 5, '#8a6a48'); k = (6, 4, 2)[far]
        for i in range(k): u, v = i / k, (i + 1) / k; a = lambda t: (.35 * math.sin(3.1 * t) * .8, .95 + 5.0 * t, -.05); b = lambda t: (.55 * (1 - t) * .9, .95 + 5.0 * t * 1.0, 1.95 * (1 - t) - .05); m.quad(a(u), b(u), b(v), a(v), sail if i != k - 2 else stripe, both=True)
        m.quad((0, .8, -.35), (.25, 1.0, -.5), (0, 4.9, -.2), (0, .8, -1.95), '#f6f2e6', both=True); return m
    return f


def fallrock(far):
    """Mossy boulders in four steps, a gap down their middle for the stream."""
    m = M(9); r = np.random.default_rng(9)
    for t in range(4):
        for i in range((9, 7, 5)[far]): x = -8 + 16 * i / ((9, 7, 5)[far] - 1); near = abs(x) < 2.4; slab(m, r, x + r.uniform(-.4, .4), -1.2 + t * 1.15 - (.45 if near else 0), 1.2 + t * 2.1 + abs(x) * .16, r.uniform(2.3, 3.3), 1.9, r.uniform(2.4, 3.2), r.uniform(-.3, .3), SCHIST)
        x0, w = FALL[t]
        for g in (-1, 1): slab(m, r, x0 + g * (w + .45), -.68 + t * 1.15, .35 + t * 2.1, 1.3, 1.65, 1.5, r.uniform(-.4, .4), SCHISTL)
    return m


FALL = ((-.3, 1.9), (.25, 1.35), (-.15, 1.7), (.1, 1.15))


def poolfall(far):
    """The stream comes down to the Pool over the boulders: four white steps. It falls to −z; y 0 is the water."""
    m = M(9); r = np.random.default_rng(19)
    for t, (x0, w) in enumerate(FALL):
        y1, z1 = .62 + t * 1.15, .25 + t * 2.1; n = (6, 4, 2)[far]
        for i in range(n):
            a, b = x0 - w + 2 * w * i / n, x0 - w + 2 * w * (i + 1) / n; q, k = r.uniform(-.14, .14), r.uniform(0, .25); lip, mid, foot = (y1, z1 + .35), (y1 - .35, z1 - .22 + q), (y1 - 1.2 - k, z1 - .62 + q); c = FOAM if i % 2 else '#d3e3e8'
            m.quad((b, *lip), (a, *lip), (a, *mid), (b, *mid), c, both=True, glow=.08); m.quad((b, *mid), (a, *mid), (a + .06, *foot), (b - .06, *foot), c, both=True, glow=.08); m.quad((a, y1, z1 + .35), (b, y1, z1 + .35), (b, y1 - .02, z1 + 1.9), (a, y1 - .02, z1 + 1.9), '#8fb0ba', both=True)
    m.lathe(0, .02, -1.0, [(2.6, 0), (1.5, .06), (.01, .08)], (14, 9, 6)[far], '#c4d9df'); return m

def bouldermass(seed, rx, rz, h):
    """Schist breaking out of a lawn, for the street kit: low split beds lying one over the other along the grain (x), moss on their backs."""
    def f(far):
        m = M(seed); r = np.random.default_rng(seed); n = max(2, round(rz / .75)) if not far else 2; big = rx > 2.8
        for t in range(3 if h > 1 else 2):
            k = 1 - .26 * t; y = h * (.42, .34, .24)[t]; base = h * (0, .40, .72)[t]
            for i in range(n):
                z = (-1 + 2 * (i + .5) / n) * rz * k * .78; L = rx * 2 * k * math.sqrt(max(.2, 1 - (z / rz) ** 2)); parts = (2 if big and not far and t < 2 else 1); x0 = -L / 2 + r.uniform(-.1, .1) * rx + .12 * rx * t
                for j in range(parts): w = L / parts; slab(m, r, x0 + w * (j + .5), base - (.8 if t == 0 else .15), z, w * 1.06, y * r.uniform(.8, 1.2) + (.8 if t == 0 else .15), 2 * rz * k * .82 / n * 1.25, r.uniform(-.10, .10), '#928e86', .05)
        return m
    return f


def parapet(far):
    """A length of an arch's parapet, 3 m along x: ashlar in two courses under a coping that laps its neighbours."""
    m = M(11); r = np.random.default_rng(12); m.box(0, -.4, 0, 3.24, 1.16, .42, '#a2977f')
    if not far:
        for j in range(2):
            for i in range(4): x = -1.62 + .405 + i * .81 + (.405 if j else 0) - (.81 * 4 if j and i == 3 else 0) * 0; x = min(x, 1.4); m.box(x, .02 + j * .37, 0, .77 if x < 1.3 else .42, .34, .48, hexed(mix('#b3a88f', '#8f8672', r.uniform(0, 1))))
    m.box(0, .74, 0, 3.30, .17, .62, '#cbbfa4'); return m


def cannon(far):
    """One of Fort Clinton's old guns on its stone bed. Its mouth −z."""
    m = M(12); s = (14, 9, 6)[far]; IRONC = '#39423d'; [m.box(0, -1.4 + k * .0, 0, 3.0 - k * .5, 1.75 + k * .42, 4.4 - k * .7, hexed(mix('#a49a86', SCHIST, .25 * k))) for k in (0, 1)]
    for z in (-.9, 1.0): m.box(0, .76, z, 1.3, .62, .5, '#8f8672')
    m.lathe(0, 1.62, 1.75, [(.10, -.35), (.16, -.22), (.10, -.1), (.36, 0), (.38, .15), (.34, .3), (.31, 1.4), (.33, 1.45), (.28, 1.5), (.23, 3.3), (.29, 3.45), (.29, 3.6), (.13, 3.6), (.12, 3.2)], s, IRONC, axis=(0, .05, -1)); m.rod((-.62, 1.6, .2), (.62, 1.6, .2), .10, .10, s // 2 + 2, IRONC)
    if far < 2: [ellipsoid(m, (1.35 + dx, .36 + dy + .0, -1.1 + dz), (.17, .17, .17), IRONC, 8) for dx, dy, dz in ((0, .1, 0), (.0, .1, .36), (-.3, .1, .18), (-.1, .38, .18))]
    return m


def goal(far):
    """A football goal: white frame, its net a few pale cords. Open to −z."""
    m = M(13); W = '#f3f3ee'; N = '#c9cdc8'; s = 6 if not far else 4
    for g in (-1, 1): m.rod((g * 3.66, -.2, 0), (g * 3.66, 2.44, 0), .07, .07, s, W); m.rod((g * 3.66, 2.44, 0), (g * 3.66, 2.3, .9), .04, .04, 4, W); m.rod((g * 3.66, 2.3, .9), (g * 3.66, 0, 2.1), .04, .04, 4, W); m.rod((g * 3.66, .04, 0), (g * 3.66, .04, 2.1), .04, .04, 4, W)
    m.rod((-3.7, 2.44, 0), (3.7, 2.44, 0), .07, .07, s, W); m.rod((-3.66, .04, 2.1), (3.66, .04, 2.1), .04, .04, 4, W); k = (15, 7, 0)[far]
    for i in range(k): x = -3.66 + 7.32 * (i + .5) / k; m.rod((x, 2.42, 0), (x, 2.3, .9), .012, .012, 3, N); m.rod((x, 2.3, .9), (x, .04, 2.1), .012, .012, 3, N)
    for i in range((6, 3, 0)[far]): t = (i + .5) / (6, 3, 1)[far]; m.rod((-3.66, 2.3 - 2.26 * t, .9 + 1.2 * t), (3.66, 2.3 - 2.26 * t, .9 + 1.2 * t), .012, .012, 3, N)
    return m


def metwall(L, H, seed):
    """The museum's park side dressed: bays between pilasters, tall round-headed windows with the galleries lit behind them, a cornice, long banners. Along x, its face −z."""
    def f(far):
        m = M(seed); n = max(3, round(L / 6.8)); w = L / n; ST, LT, DK = '#d8cbb0', '#e8ddc4', '#b3a383'; k = (9, 6, 3)[far]; COL = ('#a8322b', '#2f4f7a', '#c08a2e')
        m.box(0, -3, .35, L, H + 3, .5, ST); m.box(0, -3, -.05, L + .5, 4.4, .7, DK); m.box(0, 1.4, -.10, L + .6, .3, .85, LT); m.box(0, H - .4, -.15, L + .8, .55, 1.0, LT); m.box(0, H - 1.6, .0, L + .4, .35, .55, LT); m.box(0, H + .15, .1, L + .3, .9, .5, ST)
        for i in range(n + 1): x = -L / 2 + i * w; m.box(x, 1.7, -.02, 1.05, H - 3.3, .55, LT); m.box(x, H - 2.3, -.08, 1.35, .7, .7, LT); m.box(x, 1.4, -.08, 1.35, .7, .7, LT)
        for i in range(n):
            x = -L / 2 + (i + .5) * w; r = min(1.55, w * .24); y0, y1 = 3.0, H - 3.4 - r
            if i % 3 == 1 and far < 2:      # a banner in place of a window
                c = COL[(i // 3) % 3]; m.quad((x + 1.2, 3.2, -.06), (x - 1.2, 3.2, -.06), (x - 1.2, H - 2.7, -.06), (x + 1.2, H - 2.7, -.06), c); m.quad((x + .8, y0 + 3, -.09), (x - .8, y0 + 3, -.09), (x - .8, y0 + 3.5, -.09), (x + .8, y0 + 3.5, -.09), '#efe6d2'); m.ring(x, H - 5.2, -.12, .55, .09, 14, '#efe6d2', sides=4); continue
            P = [(x + r, y0), (x + r, y1)] + [(x + math.cos(math.pi * j / k) * r, y1 + math.sin(math.pi * j / k) * r) for j in range(1, k + 1)] + [(x - r, y0)]; c = (x, (y0 + y1) / 2, .05)
            for (a, b), (d, e) in zip(P, P[1:] + P[:1]): m.quad((d, e, .05), (a, b, .05), c, c, '#f0c878' if e > y0 + 1 else '#d9a55a', glow=.42)
            for (a, b), (d, e) in zip(P, P[1:]): q = 1.16; g = lambda u, v: (x + (u - x) * q, v if v <= y0 else y1 + (v - y1) * q if v > y1 else v, -.10); m.quad(g(d, e), g(a, b), (a, b, -.10), (d, e, -.10), LT, both=True)
            if far < 2: m.box(x, y0, -.02, .10, y1 + r - y0, .08, '#5b5346'); [m.box(x, y0 + (y1 - y0) * v, -.02, 2 * r, .10, .08, '#5b5346') for v in (.33, .66, 1)]; m.box(x, y0 - .35, -.12, 2 * r + .9, .35, .5, LT)
        return m
    return f


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); return {'position': b64(np.round(V[I] * SCALE).astype('<i2')), 'normal': b64(np.round(N[I] * 127).astype('i1')), 'color': b64(np.clip(C[I], 0, 255).astype('u1')), 'triangles': len(I) // 3}


KIT = {'cq_bethesda': bethesda, 'cq_bow': bowbridge, 'cq_wornrockv': vistarock, 'cq_wornrocka': woodcrag(41, 9, 6, 5.4, 3), 'cq_wornrockb': woodcrag(47, 13, 6.5, 7.4, 4), 'cq_wornrockc': woodcrag(53, 6, 5, 3.4, 2), 'cq_wornrocks': lambda far: crag(M(7), 77, 5.2, 4.0, 2.4, 2, far, 2.6, SCHISTL, .12), 'cq_wornrockp': fallrock, 'cq_ballfield': ballfield, 'cq_cat_bronze': stillhunt,
       'cq_sail': sailboat(1, '#f6f2e6', '#b7352c'), 'cq_sailb': sailboat(2, '#f3ead0', '#2f5f96'), 'cq_sailc': sailboat(3, '#fbf8ef', '#d98a2b'), 'cq_poolfall': poolfall, 'cq_cannon': cannon, 'cq_goal': goal, 'cq_metwalla': metwall(42, 20.4, 14), 'cq_metwallb': metwall(54, 20.4, 15), 'cq_metwallc': metwall(54, 14.4, 16), 'cq_metwalld': metwall(52, 11.9, 17), 'cq_metwalle': metwall(30, 11.9, 18), 'cq_metwallf': metwall(21, 14.4, 19)}
PEOPLE = {'cq_bethesda': [[-9.5, .15, -14.5, 20, 's'], [-8.6, .15, -14.9, 150, 's'], [6.5, .15, -16, 175, 's'], [14.5, .15, -6, 90, 's'], [15.3, .15, -5.4, 250, 's'], [-15, .15, 3, 100, 's'], [-3, 7.2, 19.2, 0, 's'], [2, 7.2, 19.2, 0, 's'], [2.9, 7.2, 19.3, 10, 's'], [8, 7.2, 19.2, 0, 's']]}
STREET = {'rock1': bouldermass(61, 3.4, 2.1, 1.7), 'rock2': bouldermass(62, 1.4, 1.1, .85), 'rock3': bouldermass(63, 2.4, 1.6, 1.25), 'rock4': bouldermass(64, 5.4, 3.0, 2.3), 'rock5': bouldermass(65, 3.0, 1.9, 1.0), 'archwall': parapet}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
        if k in PEOPLE: A[k]['people'] = PEOPLE[k]
    p = os.path.join(ROOT, 'models/centralpark/sights.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Central Park: its sights — tools/centralpark/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'kB,', len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items() if '-lod' not in k or 'beth' in k or 'bow' in k})
    T = json.load(open(os.path.join(ROOT, 'models/nyc/park-street.json'))); q = os.path.join(ROOT, 'models/centralpark/street.json'); json.dump({'format': T['format'], 'note': 'Central Park: rocks and parapets — tools/centralpark/kit.py', 'sheet': T['sheet'], 'assets': {k: [f(0).pack(), f(1).pack()] for k, f in STREET.items()}}, open(q, 'w'), separators=(',', ':'))
    from pack_kit import pack as small; small(q)
