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
    # a covered bench each side, a stand of planks behind the wire
    for g in (-1, 1):
        x = g * 14; m.box(x, -.3, -2.5, 3.2, .34, 8.4, '#a49c90'); m.box(x + g * 1.45, .04, -2.5, .12, .95, 8.2, '#35594a'); m.box(x + g * .75, .46, -2.5, .5, .08, 7.4, '#9a7a55'); [m.rod((x - g * 1.4, 0, -2.5 + t), (x - g * 1.4, 2.5, -2.5 + t), .06, .06, 6, GREEN) for t in (-4, 0, 4)]
        a, b = sorted((x - g * 1.8, x + g * 1.7)); hi, lo = 2.72, 2.42; ya, yb = (hi, lo) if g > 0 else (lo, hi); m.quad((b, yb, -6.9), (a, ya, -6.9), (a, ya, 1.9), (b, yb, 1.9), '#2f5a48', both=True)
    for i in range(4): m.box(0, .35 + i * .42, 8.2 + i * .8, 11, .09, .42, '#a88a62'); m.box(0, .0, 8.4 + i * .8, 10.6, .36 + i * .42, .10, '#7f8b86')
    return m


def skin(m, V, cols, C):
    """A closed net of points, rows × columns, as one smooth skin: every corner takes the mean of its faces."""
    V = np.asarray(V, float); R, K = V.shape[:2]; P = V.reshape(-1, 3); I = [];
    for r in range(R - 1):
        for k in range(K if cols else K - 1): a, b, c, d = r * K + k, r * K + (k + 1) % K, (r + 1) * K + k, (r + 1) * K + (k + 1) % K; I += [a, b, c, b, d, c]
    F = np.array(I).reshape(-1, 3); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, q], n) for q in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; m.add(P, N, np.asarray(C, float).reshape(-1, 3), I)


def loft(m, S, seg, col, top=None):
    """A body drawn over ribs along a line: S = [(x, y, z, half width, half height), …] from one end to the other, rounded off at both."""
    S = np.array(S, float); n = len(S); T = np.gradient(S[:, :3], axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; V, C = [], []; A, B = rgb(col), rgb(top or col)
    for (x, y, z, a, b), t in zip(S, T):
        s = np.cross(t, (0, 1, 0)); s /= np.linalg.norm(s) + 1e-9; u = np.cross(s, t); V.append([np.array((x, y, z)) + s * math.cos(k / seg * 2 * math.pi) * a + u * math.sin(k / seg * 2 * math.pi) * b for k in range(seg)]); C.append([A * (1 - q) + B * q for k in range(seg) for q in (max(0, .5 + .5 * math.sin(k / seg * 2 * math.pi)) ** 1.6,)])
    V = np.array(V); d = np.cross(V[1, 1] - V[0, 0], V[1, 0] - V[0, 1]) @ (V[0, 0] - S[0, :3]); V = V if d > 0 else V[:, ::-1]; C = np.array(C); C = C if d > 0 else C[:, ::-1]; skin(m, V, True, C)


def curve(P, n):
    """Points through P, evenly spaced and smooth (Catmull–Rom), each with all its numbers."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for t in np.linspace(0, len(P) - 1 - 1e-6, n): i = int(t); f = t - i; a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)


def stillhunt(far):
    """The bronze cat that gave Cat Hill its name: a panther crouched on the edge of its rock, shoulders up, head low, looking down at who comes by; its tail hangs behind. Nose −z, belly at y 0."""
    m = M(7); C, D = '#4a3a28', '#a8814a'; s = (20, 12, 8)[far]; n = (30, 16, 9)[far]
    loft(m, [(q[0], q[1], q[2], max(.01, q[3]), max(.01, q[4])) for q in curve([(0, .62, 2.55, .05, .05), (0, .70, 2.36, .44, .44), (0, .78, 1.85, .60, .60), (0, .76, 1.25, .55, .52), (0, .66, .55, .45, .40), (0, .70, -.15, .47, .44), (0, .86, -.75, .54, .54), (0, .98, -1.18, .44, .46), (0, 1.02, -1.60, .31, .33), (0, 1.02, -1.88, .28, .28)], n)], s, C, D)      # trunk and neck
    loft(m, [(q[0], q[1], q[2], max(.01, q[3]), max(.01, q[4])) for q in curve([(0, 1.06, -1.70, .22, .22), (0, 1.10, -1.96, .345, .315), (0, 1.08, -2.24, .33, .30), (0, 1.00, -2.46, .215, .20), (0, .96, -2.66, .175, .150), (0, .95, -2.76, .03, .03)], max(7, n // 2))], s, C, D)      # head and muzzle
    for g in (-1, 1):
        k = max(5, n // 3); L = lambda P, a=s * 2 // 3: loft(m, [(q[0], q[1], q[2], max(.01, q[3]), max(.01, q[4])) for q in curve(P, k * 2)], max(6, a), C, D)
        L([(g * .30, 1.10, -.72, .10, .10), (g * .44, .92, -.70, .24, .34), (g * .46, .50, -.62, .19, .24), (g * .42, .20, -.86, .15, .16), (g * .40, .12, -1.45, .14, .12), (g * .40, .10, -1.95, .17, .11), (g * .40, .09, -2.18, .06, .05)])      # the forelegs, laid out along the rock
        L([(g * .34, 1.02, 1.95, .10, .10), (g * .54, .80, 1.80, .28, .46), (g * .62, .46, 1.35, .24, .30), (g * .60, .20, 1.02, .16, .17), (g * .58, .12, 1.45, .13, .12), (g * .58, .10, .82, .15, .10), (g * .58, .09, .60, .05, .05)])      # the haunches, folded
        loft(m, [(g * .20, 1.30, -1.98, .10, .05), (g * .235, 1.42, -1.99, .085, .045), (g * .25, 1.51, -2.0, .02, .015)], max(6, s // 2), C, D)      # ears
        ellipsoid(m, (g * .155, 1.10, -2.44), (.045, .035, .03), '#e8c45a', 6)
    ellipsoid(m, (0, 1.02, -2.74), (.06, .04, .04), '#1c1712', 6)
    loft(m, [(q[0], q[1], q[2], max(.01, q[3]), max(.01, q[4])) for q in curve([(0, .72, 2.40, .15, .15), (.05, .50, 2.90, .12, .12), (.16, .12, 3.22, .10, .10), (.26, -.45, 3.30, .09, .09), (.28, -1.02, 3.22, .09, .09), (.14, -1.40, 3.00, .10, .10), (-.02, -1.42, 2.78, .05, .05)], n)], max(6, s // 2), C, D); return m


def outcrop(seed, rx, rz, H, lean=.35, ledge=.55, shelf=False):
    """Manhattan schist as the ice left it: a long whale's back along x, smooth on one end and broken off on the other, its beds showing as steps along the sides, moss and fallen leaves where they can lie, a skirt of leaves where it meets the grass. shelf: level on top."""
    def f(far):
        m = M(seed); r = np.random.default_rng(seed); n, k = ((22, 56), (12, 30), (7, 16))[far]; ph = r.uniform(0, 6.28, 8); V = np.zeros((n + 1, k, 3)); w = lambda a, b, s: math.sin(a * 1.9 + ph[0]) * math.sin(b * 2.3 + ph[1]) * .5 + math.sin(a * 4.7 + ph[2] + b) * .28 + math.sin(b * 6.1 + ph[3] - a * 1.3) * .22; S = H / max(2, round(H / 1.15))
        for i in range(n + 1):
            u = i / n
            for j in range(k):
                a = j / k * 2 * math.pi; out = 1 + .13 * math.sin(2 * a + ph[4]) + .09 * math.sin(3 * a + ph[5]) + .05 * math.sin(7 * a + ph[6]); x, z = math.cos(a) * u * out, math.sin(a) * u * out; e = 2.0 + 2.6 * max(0, math.cos(a)) ** .7
                h = 1 - u ** e; h = h * (1 - lean * (.5 - .5 * math.cos(a)) * u) + .10 * w(x * 2.4, z * 5.2, 0) * (1 - u ** 3) * (0 if shelf and u < .55 else 1); y = H * (min(h, .86) / .86 if shelf else h); b = math.floor(y / S + .12 * w(x * 2, z * 2, 0)) * S; q = (y - b) / S; q = q * q * q * (q * (q * 6 - 15) + 10); y = y * (1 - ledge) + (b + q * S) * ledge if y > .15 * H and u > .12 else y
                V[i, j] = (x * rx, y if i < n else -1.6, z * rz)
        V[n, :, 0] *= 1.02; V[n, :, 2] *= 1.02; dx = np.gradient(V, axis=0); N = np.cross(np.roll(V, -1, 1) - np.roll(V, 1, 1), dx); up = np.abs(N[..., 1]) / (np.linalg.norm(N, axis=2) + 1e-9); C = np.zeros_like(V)
        G = [rgb(c) for c in ('#7d766b', '#938b7d', '#5f5a53', '#85786a')]; MO, LE, SO = rgb('#6f7a3c'), rgb('#9a6530'), rgb('#5c4a2a')
        for i in range(n + 1):
            for j in range(k):
                x, y, z = V[i, j]; b = int(y / S * 1.0 + 7 + .5 * w(x * .5, z * .9, 0)); c = G[b % 4] * (.92 + .10 * w(x * 1.3, z * 3.1, 0)); c = c * (1 - .28 * max(0, 1 - abs((y / S) % 1 - .06) / .10)) if y > .3 else c; g = w(x * .7 + 3, z * .8, 0) + w(x * 2.1, z * 2.4 + 1, 0) * .6
                if up[i, j] > .80 and g > .16 and i > 0: c = c * .15 + (MO if g < .46 else LE) * .85
                s = max(0, 1 - y / (.16 * H + .25)); c = c * (1 - .75 * s) + (LE if w(x * 1.6, z * 1.6, 0) > .22 else SO) * .75 * s; C[i, j] = c
        skin(m, V, True, C); return m
    return f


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
    """Schist breaking out of a lawn, for the street kit: split beds stepping back over one another along the grain (x), each its own grey, a dark seam under every bed, moss and fallen leaves on their backs."""
    def f(far):
        m = M(seed); r = np.random.default_rng(seed); T = (4 if h > 1.4 else 3 if h > 1 else 2) if not far else 2; COL = ('#8f887c', '#7c766d', '#a29a8c', '#6e6962', '#968c79')
        for t in range(T):
            k = 1 - .62 * t / T; y = h / T; base = y * t; n = max(1, round(rz * k / (.85 if not far else 1.6)))
            for i in range(n):
                z = (-1 + 2 * (i + .5) / n) * rz * k * .80 + r.uniform(-.06, .06) * rz; L = rx * 2 * k * math.sqrt(max(.25, 1 - (z / rz) ** 2)); parts = max(1, round(L / (1.7 if not far else 3.4))); x0 = -L / 2 + r.uniform(-.12, .12) * rx + .10 * rx * t; u = 0
                cut = np.sort(r.uniform(.12, .88, parts - 1)) if parts > 1 else []; e = [0, *cut, 1]
                for a, b in zip(e, e[1:]):
                    w = max(.35, (b - a) * L); low = .8 if t == 0 else .12; H = y * r.uniform(.78, 1.22) + low; d = 2 * rz * k * .80 / n * r.uniform(1.05, 1.45); X = x0 + (a + b) / 2 * L; yaw = r.uniform(-.13, .13); slab(m, r, X, base - low, z, w * 1.03, H, d, yaw, COL[int(r.integers(5))], .05)
                    if not far and r.random() < .42: m.quad((X - w * .36, base - low + H * 1.035, z + d * .28), (X + w * .34, base - low + H * 1.035 + .04 * w, z + d * .30), (X + w * .30, base - low + H * 1.035 + .04 * w, z - d * .22), (X - w * .30, base - low + H * 1.035, z - d * .26), ('#7d8450', '#9a6a34', '#74793f')[int(r.integers(3))])
        return m
    return f


def parapet(far):
    """A length of an arch's parapet, 2.5 m along x: a plinth, two courses of dressed ashlar, their joints broken, a rounded coping that runs on into its neighbours."""
    m = M(11); r = np.random.default_rng(12); L = 2.52; m.box(0, -.5, 0, L, 1.32, .40, '#8d826c'); m.box(0, -.45, 0, L, .60, .60, '#a59b84')
    if not far:
        for j in range(2):
            y = .16 + j * .345; e = [-L / 2, -L / 2 + .84, -L / 2 + 1.68, L / 2] if j else [-L / 2, -.42, .42, L / 2] ; e = e if j else [-L / 2, -L / 2 + .42, -L / 2 + 1.26, -L / 2 + 2.10, L / 2]
            for a, b in zip(e, e[1:]): m.box((a + b) / 2, y, 0, b - a - .022, .325, .49 + r.uniform(0, .02), hexed(mix('#bdb298', '#a3987f', r.uniform(0, 1))))
    else: m.box(0, .16, 0, L, .68, .49, '#b1a68d')
    m.box(0, .10, 0, 3.1, .76, .47, '#a89d85'); m.box(0, -.45, 0, 3.1, .585, .585, '#a59b84'); m.box(0, .84, 0, 3.1, .13, .68, '#c6bba1')      # (a little within: it fills what a bend opens between two lengths)
    n = 5 if not far else 2; P = [(-.35, .84), (-.35, .93)] + [(-.35 * math.cos(math.pi * k / n), .93 + .11 * math.sin(math.pi * k / n)) for k in range(1, n)] + [(.35, .93), (.35, .84)]
    for (a, b), (c, d) in zip(P, P[1:]): m.quad((-L / 2, b, a), (-L / 2, d, c), (L / 2, d, c), (L / 2, b, a), '#cdc2a8')
    m.quad((-L / 2, .84, .35), (-L / 2, .84, -.35), (L / 2, .84, -.35), (L / 2, .84, .35), '#8d826c'); return m


def archpier(far):
    """What a parapet ends in: a square pier, a panel sunk in each face, a low pyramid on its cap."""
    m = M(12); m.box(0, -.6, 0, 1.06, .96, 1.06, '#a59b84'); m.box(0, .30, 0, .86, .98, .86, '#b9ae95')
    if not far:
        for g in (-1, 1): m.box(0, .46, g * .425, .56, .66, .03, '#a3987f'); m.box(g * .425, .46, 0, .03, .66, .56, '#a3987f')
    m.box(0, 1.28, 0, 1.08, .15, 1.08, '#d3c8ae'); q = [(-.50, 1.43, -.50), (.50, 1.43, -.50), (.50, 1.43, .50), (-.50, 1.43, .50)]
    for a, b in zip(q, q[1:] + q[:1]): m.quad(b, a, (0, 1.72, 0), (0, 1.72, 0), '#cdc2a8')
    return m


def windowrow(m, x0, x1, n, y, h, w, z, far, sill='#e4dcc8', lit='#f0c070', arch=False):
    """A row of windows in a wall that faces −z."""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n; m.quad((x + w / 2, y, z - .05), (x - w / 2, y, z - .05), (x - w / 2, y + h, z - .05), (x + w / 2, y + h, z - .05), lit, glow=.34); m.box(x, y - .16, z - .05, w + .36, .16, .28, sill)
        if arch: k = (8, 5, 3)[far]; [m.quad((x, y + h, z - .05), (x + math.cos(math.pi * j / k) * w / 2, y + h + math.sin(math.pi * j / k) * w / 2, z - .05), (x + math.cos(math.pi * (j + 1) / k) * w / 2, y + h + math.sin(math.pi * (j + 1) / k) * w / 2, z - .05), (x, y + h, z - .05), lit, glow=.34, both=True) for j in range(k)]
        if far < 2: m.box(x, y, z - .08, .07, h + (w / 2 if arch else 0), .06, '#3d4a42'); m.box(x, y + h * .5, z - .08, w, .07, .06, '#3d4a42'); [m.box(x + g * (w / 2 + .09), y, z - .04, .18, h, .16, sill) for g in (-1, 1)]


def hip(m, x, y, z, w, d, h, col, over=.6, flat=.0):
    """A hipped roof over a block w × d."""
    a, b = w / 2 + over, d / 2 + over; r = max(0, a - b) + flat; s = flat * .5; P = [(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b)]; T = [(x - r, y + h, z - s), (x + r, y + h, z - s), (x + r, y + h, z + s), (x - r, y + h, z + s)]
    for i in range(4): j = (i + 1) % 4; m.quad(P[j], P[i], T[i], T[j], col)
    m.quad(T[1], T[0], T[3], T[2], col); m.quad(P[0], P[1], P[2], P[3], '#6b5f4c')


def gatehouse(far):
    """The Reservoir's gate house: a square block of grey granite over the water, tall round-headed windows, a cornice, a low copper roof with its lantern. Front −z."""
    m = M(21); G, GL, GD = '#a8a39a', '#d5cebf', '#7f7b73'; m.box(0, -5, 0, 17.4, 5.6, 12.4, GD); m.box(0, .5, 0, 16, 7.6, 11, G); m.box(0, .5, 0, 16.3, .9, 11.3, GL)
    if not far:
        r = np.random.default_rng(3)
        for g in (-1, 1):
            for j in range(9): m.box(g * 7.75, 1.4 + j * .74, -5.42, .95 if j % 2 else .62, .70, .32, GL)
        for j in range(8):
            for i in range(9): x = -7.0 + i * 1.72 + (.8 if j % 2 else 0); (abs(x) < 7.1) and r.uniform() < .5 and m.box(x, 1.5 + j * .80, -5.50, 1.5, .70, .06, hexed(mix(G, GD, r.uniform(0, .45))))
    windowrow(m, -7.2, 7.2, 5, 2.1, 3.4, 1.35, -5.55, far, GL, arch=True); m.box(0, .5, -5.62, 1.9, 3.5, .1, '#3f5a4c'); m.box(0, 7.7, 0, 17, .55, 12, GL); m.box(0, 8.25, 0, 16.4, .35, 11.4, G)
    hip(m, 0, 8.5, 0, 16, 11, 2.7, '#6f9a86', .5, 1.4); m.box(0, 10.9, 0, 2.4, 1.5, 2.4, GL); windowrow(m, -1, 1, 1, 11.2, .9, 1.3, -1.2, far, GL); hip(m, 0, 12.4, 0, 2.4, 2.4, 1.1, '#6f9a86', .25); m.rod((0, 13.4, 0), (0, 15.6, 0), .05, .03, 5, '#d8b050'); return m


def tennis(far):
    """Three clay courts end on to the drive, their screens and nets, and the tennis house behind: brick and cream, a long porch, a clock in its lantern. Front −z; 60 m wide."""
    m = M(22); C, L, S = '#4e7a5c', '#f4f1e6', '#2c4c3c'; m.box(0, -1.2, -3, 62, 1.25, 41, '#8a9a5c')
    for k in (-1, 0, 1):
        x = k * 19.6; m.quad((x + 8.8, .08, -22), (x - 8.8, .08, -22), (x - 8.8, .08, 14), (x + 8.8, .08, 14), '#b5714c'); m.quad((x + 5.49, .10, -15.9), (x - 5.49, .10, -15.9), (x - 5.49, .10, 7.9), (x + 5.49, .10, 7.9), C)
        for a, b, c, d in ((-5.49, -15.9, 5.49, -15.75), (-5.49, 7.75, 5.49, 7.9), (-5.49, -15.9, -5.33, 7.9), (5.33, -15.9, 5.49, 7.9), (-4.19, -15.9, -4.05, 7.9), (4.05, -15.9, 4.19, 7.9), (-4.1, -10.45, 4.1, -10.31), (-4.1, 2.31, 4.1, 2.45), (-.07, -10.4, .07, 2.4)): m.quad((x + c, .125, b), (x + a, .125, b), (x + a, .125, d), (x + c, .125, d), L)
        for g in (-1, 1): m.rod((x + g * 6.2, 0, -4), (x + g * 6.2, 1.12, -4), .06, .06, 6, S)
        m.quad((x + 6.2, .95, -4), (x - 6.2, .95, -4), (x - 6.2, 1.09, -4), (x + 6.2, 1.09, -4), L, both=True)
        if far < 2: [m.rod((x - 6.2, .2 + i * .19, -4), (x + 6.2, .2 + i * .19, -4), .014, .014, 3, '#3b4640') for i in range(4)]; [m.rod((x - 6.2 + i * .62, .1, -4), (x - 6.2 + i * .62, .95, -4), .012, .012, 3, '#3b4640') for i in range(21)] if not far else None
        m.box(x + 8.2, .1, -4, 1.0, 2.1, .9, '#8a6f52'); m.box(x + 8.2, .1, 3, .5, .48, 2.4, '#8a6f52')
    n = (20, 10, 5)[far]
    for (a, b), (c, d), h in (((-29.6, -22.5), (-29.6, 14.6), 3.0), ((29.6, 14.6), (29.6, -22.5), 3.0), ((-29.6, 14.6), (29.6, 14.6), 3.0), ((29.6, -22.5), (-29.6, -22.5), 1.1)):
        for i in range(n + 1): u = i / n; m.rod((a + (c - a) * u, 0, b + (d - b) * u), (a + (c - a) * u, h, b + (d - b) * u), .05, .05, 5, S)
        m.rod((a, h, b), (c, h, d), .04, .04, 4, S)
        if h > 2: m.quad((a, .15, b), (c, .15, d), (c, 2.2, d), (a, 2.2, b), '#33594a', both=True)
        elif far < 2: m.rod((a, .55, b), (c, .55, d), .03, .03, 4, S)
    B, K, z = '#a85b42', '#efe6d2', 23.0; m.box(0, -1.2, z + 4, 34, 1.7, 12, '#9c948a'); m.box(0, .5, z + 5, 30, 4.0, 8, B); m.box(0, 4.3, z + 5, 30.6, .4, 8.6, K); windowrow(m, -14.4, 14.4, 9, 1.5, 1.9, 1.5, z + 1.0, far, K)
    for i in range(9): m.lathe(-14 + i * 3.5, .5, z - 1.6, [(.24, 0), (.19, .2), (.16, 3.1), (.25, 3.3)], (10, 6, 4)[far], K)
    m.box(0, 3.75, z - 1.5, 30.4, .35, .5, K); m.quad((15.6, 3.95, z - 2.1), (-15.6, 3.95, z - 2.1), (-15.6, 5.0, z + 1.2), (15.6, 5.0, z + 1.2), '#5f6f68'); hip(m, 0, 4.7, z + 5, 30, 8, 3.4, '#5f6f68', .8); m.box(0, 7.2, z + 5, 2.8, 2.1, 2.8, K); hip(m, 0, 9.3, z + 5, 2.8, 2.8, 1.7, '#6f9a86', .35)
    if far < 2: m.lathe(0, 8.25, z + 3.55, [(.92, 0), (.92, .08), (.01, .09)], 16, '#fbf8ee', axis=(0, 0, -1)); m.box(0, 8.25, z + 3.42, .08, .62, .04, '#2a2a2a'); m.box(.2, 8.22, z + 3.42, .5, .08, .04, '#2a2a2a')
    return m


def cart(c1, c2, word):
    """A snack cart under a striped umbrella: a steel counter on two wheels, its board, a cool box and a crate beside. Front −z; y 0 the ground."""
    def f(far):
        m = M(41); n = (16, 10, 8)[far]; S, D = '#c9ccca', '#8b9090'; m.box(0, .42, 0, 2.1, .72, 1.05, S); m.box(0, 1.14, 0, 2.3, .07, 1.22, D); m.box(0, .52, -.54, 1.9, .50, .03, c1); m.box(-.55, 1.21, .10, .8, .34, .6, S); m.box(.50, 1.21, .15, .7, .20, .5, D)
        for x in (-.75, .75): m.ring(x, .33, -.60, .29, .045, n, '#2a2a2c'); m.box(x, .30, -.60, .5, .05, .03, D); m.box(x, .05, -.60, .05, .55, .03, D)
        for x, z in ((-.9, .45), (.9, .45)): m.rod((x, 0, z), (x, .45, z), .03, .03, 4, D)
        m.rod((.2, 1.1, 0), (.2, 2.95, 0), .035, .03, 5, D)
        for i in range(n): a, b = i / n * math.tau, (i + 1) / n * math.tau; r = 1.65; p, q = (.2 + math.cos(a) * r, 2.38, math.sin(a) * r), (.2 + math.cos(b) * r, 2.38, math.sin(b) * r); k = c1 if i % 2 else c2; m.quad(q, p, (.2, 3.0, 0), (.2, 3.0, 0), k, both=True); m.quad((q[0], 2.20, q[2]), (p[0], 2.20, p[2]), p, q, k, both=True)
        m.box(1.75, 0, .2, .7, .45, .45, '#b93a30'); m.box(1.75, .45, .2, .74, .06, .48, '#f1ece0'); m.box(-1.6, 0, .3, .6, .32, .45, '#9a7450')
        for i in range((6, 3, 0)[far]): ellipsoid(m, (-.85 + i * .11, 1.27, -.42), (.05, .05, .05), ('#d98a2b', '#b93a30', '#7f9a3a')[i % 3], 5)
        for g in (-1, 1): m.quad((-1.15 - .42, 0, -1.25 + g * .24), (-1.15 + .42, 0, -1.25 + g * .24), (-1.15 + .42, 1.05, -1.25 + g * .03), (-1.15 - .42, 1.05, -1.25 + g * .03), '#26332c', both=True)
        if far < 2: [m.box(-1.15, .38 + j * .16, -1.395 + (.38 + j * .16) * .2 - .012, (.5, .62, .4, .56)[j], .05, .02, '#f1ece0') for j in range(4)]
        return m
    return f


def band(far):
    """A small jazz band's things on a rug under the trees: a drum set, a double bass on its stand, a stool and an open case. Front −z."""
    m = M(42); n = (18, 12, 7)[far]; WD, BR, CH = '#8a4b22', '#d0a53c', '#c9ccca'
    m.quad((2.9, .03, -1.6), (-2.9, .03, -1.6), (-2.9, .03, 1.7), (2.9, .03, 1.7), '#7a2f2b'); m.quad((2.6, .07, -1.35), (-2.6, .07, -1.35), (-2.6, .07, 1.45), (2.6, .07, 1.45), '#b08a4a')
    def drum(x, y, z, r, h, c): m.lathe(x, y, z, [(r, 0), (r, h), (.01, h + .005)], n, c); m.lathe(x, y + h - .03, z, [(r + .015, 0), (r + .015, .035), (r - .01, .04)], n, CH)
    for i in range(n): a, b = i / n * math.tau, (i + 1) / n * math.tau; R = .34; P = lambda u, z: (1.35 + math.cos(u) * R, .36 + math.sin(u) * R, z); m.quad(P(a, .1), P(b, .1), P(b, .55), P(a, .55), '#a8322b', both=True); m.quad(P(b, .1), P(a, .1), (1.35, .36, .1), (1.35, .36, .1), '#f1ece0', both=True)
    drum(.78, .55, .55, .20, .16, CH); drum(1.95, .30, .65, .24, .36, '#a8322b'); drum(1.15, .82, .42, .16, .18, '#a8322b'); drum(1.55, .82, .42, .16, .18, '#a8322b')
    for x, y, z, r in ((.55, 1.15, .25, .24), (2.15, 1.35, .2, .27), (.55, 1.19, .25, .24)): m.lathe(x, y, z, [(r, 0), (r * .3, .03), (.01, .06)], n, BR); m.rod((x, 0, z), (x, y, z), .016, .016, 4, CH)
    for x, z in ((.78, .55),): m.rod((x, 0, z), (x, .55, z), .02, .02, 4, CH)
    # the bass: an hourglass body, neck, scroll, leaning a little
    O = [(0, .20), (.30, .26), (.36, .48), (.27, .72), (.21, .86), (.27, 1.02), (.25, 1.18), (.10, 1.30)]; P = O + [(-x, y) for x, y in O[::-1]][:-1]; f = lambda x, y, z: (-1.35 + x, y, .25 + z + y * .14)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): m.quad(f(c, d, -.11), f(a, b, -.11), f(0, .75, -.15), f(0, .75, -.15), WD, both=True); m.quad(f(a, b, -.11), f(c, d, -.11), f(c, d, .11), f(a, b, .11), '#6a3517', both=True); m.quad(f(a, b, .11), f(c, d, .11), f(0, .75, .14), f(0, .75, .14), WD, both=True)
    m.rod(f(0, .1, 0), f(0, .3, 0), .015, .015, 4, CH); m.rod(f(0, 1.0, -.16), f(0, 1.95, -.05), .035, .025, 5, '#241712'); m.box(*f(0, 1.93, -.05), .07, .12, .08, WD)
    m.box(-.2, .04, -1.15, 1.0, .10, .36, '#241712'); m.box(-.2, .13, -1.15, .9, .03, .28, '#7a3f6a'); m.lathe(.62, .04, 1.15, [(.03, 0), (.03, .5), (.19, .52), (.01, .56)], 8, '#241712'); return m


def easel(far):
    """A painter's easel with a landscape on it, a stool, a box of paints. Front −z (the picture faces +z, to the painter)."""
    m = M(43); T = '#a97c4a'; [m.rod((x, 0, z), (0, 1.75, 0), .022, .018, 4, T) for x, z in ((-.45, .25), (.45, .25), (0, -.65))]; m.box(0, .82, .16, .95, .05, .10, T)
    m.box(0, .87, .15, .92, .66, .03, '#efe8d8'); m.quad((.42, .90, .200), (-.42, .90, .200), (-.42, 1.16, .200), (.42, 1.16, .200), '#4d7078', both=True); m.quad((.42, 1.16, .200), (-.42, 1.16, .200), (-.42, 1.28, .200), (.42, 1.28, .200), '#c4562a', both=True); m.quad((.42, 1.28, .200), (-.42, 1.28, .200), (-.42, 1.49, .200), (.42, 1.49, .200), '#e9c98a', both=True)
    m.box(.75, 0, .5, .42, .40, .32, '#8a5a34'); m.box(.75, .42, .5, .36, .04, .24, '#d98a2b'); m.lathe(-.7, 0, .75, [(.16, 0), (.16, .42), (.01, .44)], 8, '#3f6f4c'); return m


def blockhouse(far):
    """The old fort over the North Woods: walls of rough schist five feet thick, gun slits, a sunken door up its steps, the flag that still flies from the middle. Front −z; 10.6 m square."""
    m = M(28); r = np.random.default_rng(8); D, H = 5.3, 6.2; m.box(0, -4, 0, 2 * D, 4 + H, 2 * D, '#8d877c'); m.box(0, -4, 0, 2 * D + .5, 4.7, 2 * D + .5, '#77726a')
    if far < 2:
        n, k = ((8, 6), (5, 4))[far]
        for s in range(4):
            c, q = ((0, -1), (1, 0), (0, 1), (-1, 0))[s]
            for j in range(n if s != 2 or not far else 0):
                for i in range(k):
                    w = 2 * D / k; u = -D + (i + .5) * w + (w * .5 if j % 2 else 0); (abs(u) + w * .45 > D) and (u := math.copysign(D - w * .45, u)); y = .75 + j * (H - .9) / n; h = (H - .9) / n; col = hexed(mix(*(('#aba08c', '#7f786b'), ('#8f887b', '#645e55'), ('#94806a', '#73614f'))[int(r.choice(3, p=[.5, .35, .15]))], r.uniform(0, 1))); o = D + r.uniform(.04, .26)
                    m.box(c * o + (0 if c else u), y + .02, q * o + (0 if q else u), .5 if c else w * r.uniform(.84, .97), h * r.uniform(.86, .97), .5 if q else w * r.uniform(.84, .97), col)
    for s in range(4):
        c, q = ((0, -1), (1, 0), (0, 1), (-1, 0))[s]
        for u in (-3.1, 0, 3.1):
            if s == 0 and u == 0: continue
            m.box(c * (D + .16) + (0 if c else u), 3.2, q * (D + .16) + (0 if q else u), .10 if c else .42, 1.5, .10 if q else .42, '#1f1d1b'); m.box(c * (D + .16) + (0 if c else u), 4.7, q * (D + .16) + (0 if q else u), .22 if c else 1.0, .26, .22 if q else 1.0, '#c0b8a8')
    m.box(0, .7, -D - .14, 1.5, 2.7, .12, '#1f1d1b'); m.box(0, 3.4, -D - .16, 2.3, .4, .3, '#c0b8a8'); [m.box(g * .95, .7, -D - .16, .4, 2.7, .3, '#b0a898') for g in (-1, 1)]; [m.box(0, -.6 + j * .22, -D - 2.6 + j * .42, 2.4, .8, .46, '#a8a194') for j in range(6)]
    for g, a in ((0, 1), (1, 0)):
        for z in (-1, 1):      # (the top as the years left it: loose blocks, some gone)
            for i in range((9, 5, 2)[far]):
                q = (9, 5, 2)[far]; w = 2 * (D + .15) / q; u = -D - .15 + (i + .5) * w; hh = 0 if r.random() < .16 and far < 2 else r.uniform(.28, 1.05); cc = hexed(mix('#b8ad98', '#6a645a', r.uniform(0, 1)))
                if hh: m.box(u if a else z * (D - .35), H - .1, z * (D - .35) if a else u, w * .96 if a else .95, hh, .95 if a else w * .96, cc)
    m.lathe(0, H - 3, 0, [(.13, 0), (.07, 14.5)], 8, '#e9e4d6'); m.ball(0, H + 11.6, 0, .2, '#d8b050', 8); n = (12, 6, 3)[far]; f = lambda t: (.1 + 5.2 * t, .0, .34 * math.sin(5 * t) * (.3 + t))
    for i in range(n):
        u, v = f(i / n), f((i + 1) / n)
        for j in range(13 if far < 2 else 3): y1 = H + 11.2 - j * 2.86 / (13 if far < 2 else 3); y0 = y1 - 2.86 / (13 if far < 2 else 3); blue = (i + .5) / n < .42 and (j < 7 if far < 2 else j < 2); m.quad((u[0], y1, u[2]), (v[0], y1, v[2]), (v[0], y0, v[2]), (u[0], y0, u[2]), '#2b3a6e' if blue else '#b7302f' if j % 2 == 0 else '#f3efe6', both=True)
    return m


def rowboat(hull, shirt, shirt2):
    """A park rowboat, its bow −z: two on board, the oars out. Its own water line y 0."""
    def f(far):
        m = M(23); n = (12, 8, 5)[far]; w = lambda t: .72 * math.sin(math.pi * min(1, .12 + t * 1.0) ** .8) ** .6 if t < .98 else .42; Z = lambda t: -2.5 + 5.0 * t; W = [.02 if i == 0 else w(i / n) for i in range(n + 1)]; H = [.62 - .30 * math.sin(math.pi * i / n) for i in range(n + 1)]
        for i in range(n):
            for g in (-1, 1): a, b = (g * W[i], H[i], Z(i / n)), (g * W[i + 1], H[i + 1], Z((i + 1) / n)); c, d = (g * W[i] * .62, -.22, a[2] * .94), (g * W[i + 1] * .62, -.22, b[2] * .94); m.quad(a, b, d, c, hull, both=True); m.rod(a, b, .035, .035, 4, '#f3ecd8')
            m.quad((W[i] * .7, .05, Z(i / n)), (-W[i] * .7, .05, Z(i / n)), (-W[i + 1] * .7, .05, Z((i + 1) / n)), (W[i + 1] * .7, .05, Z((i + 1) / n)), '#a9835a')
        m.quad((-.42, .62, 2.5), (.42, .62, 2.5), (.3, -.2, 2.4), (-.3, -.2, 2.4), hull, both=True)
        for z in (-.5, 1.3): m.box(0, .26, z, 1.3, .06, .32, '#c49a6a')
        for z, c, g in ((-.4, shirt, 1), (1.3, shirt2, -1)):
            ellipsoid(m, (0, .78, z), (.24, .36, .17), c, 9); ellipsoid(m, (0, 1.27, z), (.125, .155, .135), '#dba67e', 9); ellipsoid(m, (0, 1.33, z + .02 * g), (.137, .125, .145), '#3a2a20' if g > 0 else '#c9a24a', 8)
            for s in (-1, 1): m.rod((s * .10, .42, z), (s * .14, .40, z + g * .46), .09, .075, 6, '#34455f'); m.rod((s * .14, .40, z + g * .46), (s * .14, .10, z + g * .52), .07, .06, 6, '#34455f'); m.rod((s * .24, .98, z), (s * .34, .72, z + g * .38), .06, .045, 6, c)
        for s in (-1, 1): m.rod((s * .30, .72, .02), (s * 1.95, .10, -.55), .028, .028, 5, '#e2c79a'); m.quad((s * 1.95, .20, -.60), (s * 2.45, .0, -.74), (s * 2.45, -.10, -.72), (s * 1.95, .04, -.54), '#e2c79a', both=True)
        return m
    return f


def picnic(seed, cloth, cloth2):
    """A table in the grass with a checked cloth and lunch on it, a basket and a red cool box beside. Benches along x; y 0 the ground."""
    def f(far):
        m = M(seed); T = '#9a7450'; m.box(0, .70, 0, 1.9, .06, .82, T); [m.box(0, .42, g * .74, 1.9, .06, .28, T) for g in (-1, 1)]
        for x in (-.7, .7): [m.rod((x, .72, g * .2), (x, -.1, g * .62), .04, .04, 4, '#7c5b3e') for g in (-1, 1)]; m.box(x, .38, 0, .08, .08, 1.7, '#7c5b3e')
        k = (8, 4, 1)[far]
        for i in range(k):
            for j in range(max(1, k // 2)): a, b = -.98 + 1.96 * i / k, -.98 + 1.96 * (i + 1) / k; q = max(1, k // 2); c, d = -.44 + .88 * j / q, -.44 + .88 * (j + 1) / q; m.quad((b, .775, c), (a, .775, c), (a, .775, d), (b, .775, d), cloth if (i + j) % 2 else cloth2)
        for g in (-1, 1): m.quad((.98, .52, g * .445), (-.98, .52, g * .445), (-.98, .775, g * .445), (.98, .775, g * .445), cloth, both=True)
        for x, z, c in ((-.6, .15, '#f6f2e8'), (.5, -.2, '#f6f2e8'), (.1, .22, '#f6f2e8')): m.lathe(x, .78, z, [(.13, 0), (.15, .02), (.01, .025)], 10 if not far else 6, c); ellipsoid(m, (x, .83, z), (.07, .05, .07), '#c8783a', 6)
        m.lathe(-.1, .78, -.12, [(.05, 0), (.05, .2), (.02, .27), (.02, .33)], 8, '#3f6f4c'); m.box(1.6, 0, .3, .55, .40, .36, '#b93a30'); m.box(1.6, .40, .3, .58, .06, .39, '#f1ece0'); m.lathe(-1.55, 0, -.3, [(.20, 0), (.27, .30)], 10, '#b98a4e'); m.ring(-1.55, .34, -.3, .2, .022, 12, '#8f6635'); return m
    return f


def piano(far):
    """The pianist's grand, wheeled out under the trees: lid up on its stick, a stool, a tin for coins. The keys −z."""
    m = M(24); K, KL = '#1d1a1b', '#3a3436'; n = (16, 10, 6)[far]
    out = [(-.76, -.62), (.76, -.62), (.76, .10)] + [(.76 - .62 * (i / n) ** 1.5 - .10 * math.sin(math.pi * i / n), .10 + 1.25 * i / n) for i in range(1, n + 1)] + [(-.30, 1.52), (-.76, 1.40)]
    for (a, b), (c, d) in zip(out, out[1:] + out[:1]): m.quad((c, .66, d), (a, .66, b), (a, 1.0, b), (c, 1.0, d), K, both=True); m.quad((a, .96, b), (c, .96, d), (-.1, .96, .3), (-.1, .96, .3), '#b98a3e', both=True); L = lambda u, v: (u, 1.02 + (u + .76) * .80, v); (min(b, d) > -.35) and (m.quad(L(a, b), L(c, d), L(-.76, .5), L(-.76, .5), K, both=True)); m.quad((a, .66, b), (c, .66, d), (-.1, .66, .3), (-.1, .66, .3), KL, both=True)
    m.rod((.60, 1.0, .2), (.52, 1.98, .3), .02, .02, 4, '#c8a860'); m.box(0, .70, -.72, 1.42, .06, .24, KL); m.box(0, .76, -.74, 1.28, .025, .15, '#f7f3e8')
    if not far: [m.box(-.60 + i * .0905 * (7 / 6), .785, -.70, .05, .02, .08, '#111111') for i in range(12)]
    m.box(0, 1.0, -.46, .8, .32, .03, KL); m.box(0, 1.03, -.49, .44, .28, .01, '#f8f4e6')
    for x, z in ((-.62, -.5), (.62, -.5), (-.25, 1.25)): m.lathe(x, 0, z, [(.05, 0), (.05, .08), (.085, .5), (.10, .68)], 7, K)
    m.box(0, .44, -1.25, .74, .09, .36, '#5a2c26'); [m.rod((x, 0, -1.25 + z), (x, .45, -1.25 + z), .025, .025, 4, K) for x in (-.3, .3) for z in (-.13, .13)]; m.lathe(1.35, 0, -.9, [(.14, 0), (.16, .2), (.13, .2), (.12, .06), (.01, .06)], 10, '#c8a03a'); return m


def pond(far):
    """The model-boat pond: a long round-ended basin with a broad granite rim, still water a hand below it, a low step round it, flower tubs at the ends. 2 × 25 m by 2 × 14.5 m, y 0 the lawn."""
    m = M(31); n = (64, 36, 20)[far]; A, B = 25., 14.5; f = lambda a, d: ((A + d) * math.copysign(abs(math.cos(a)) ** .82, math.cos(a)), (B + d) * math.copysign(abs(math.sin(a)) ** .82, math.sin(a)))
    def band(d0, y0, d1, y1, c, **o):
        for i in range(n): a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi; p, q, u, v = f(a, d0), f(b, d0), f(b, d1), f(a, d1); m.quad((p[0], y0, p[1]), (q[0], y0, q[1]), (u[0], y1, u[1]), (v[0], y1, v[1]), c if isinstance(c, str) else c[i % 2], both=True, **o)
    band(3.4, -1.2, 3.4, .10, '#a59b88'); band(3.4, .10, 1.25, .12, ('#c2b8a3', '#b6ab95')); band(1.25, .12, 1.2, .50, '#b0a692'); band(1.2, .50, 0, .52, ('#ddd4c1', '#d2c8b3')); band(0, .52, -.05, .10, '#8d8574'); band(-.05, .26, -6, .26, '#3c6c86', gloss=.9); band(-6, .26, -14.5, .26, '#2f5d7c', gloss=.9)
    for g in (-1, 1): urn(m, g * (A + 2.2), .12, 0, 1.5, seg=(10, 7, 5)[far])
    return m


def metfront(far):
    """The museum's face to the drive as one comes up to it: a flight of steps, four pairs of columns, three great arches lit from within, a deep cornice with its figures' plinths, banners between. 34 m wide, front −z."""
    m = M(32); ST, LT, DK = '#b8aa8c', '#c9bc9f', '#958566'; W, H = 34., 16.5; k = (12, 8, 5)[far]
    for i in range((9, 6, 3)[far]): q = (9, 6, 3)[far]; d = 6.2 * (1 - i / q); m.box(0, -3, -d / 2 - 1.6, W - 3 + d * .55, 3 + 1.75 * (i + 1) / q, d + 3.2, LT if i % 2 else ST)
    m.box(0, -3, 2.2, W, H + 3, 4.6, ST); m.box(0, 1.75, -.35, W + .4, .7, 1.0, DK); m.box(0, H - 4.1, -.7, W + .8, 1.0, 2.6, LT); m.box(0, H - 3.1, -.4, W, 1.6, 2.0, ST); m.box(0, H - 1.5, -.9, W + 1.8, .7, 3.2, LT); m.box(0, H - .8, .2, W - 1, 1.9, 3.4, ST)
    for x in (-10.6, 0, 10.6):
        r = 2.7; y0, y1 = 1.8, 8.0; P = [(x + r, y0), (x + r, y1)] + [(x + math.cos(math.pi * j / k) * r, y1 + math.sin(math.pi * j / k) * r) for j in range(1, k + 1)] + [(x - r, y0)]; c = (x, 5.4, -.14)
        for (a, b), (d, e) in zip(P, P[1:] + P[:1]): m.quad((d, e, -.14), (a, b, -.14), c, c, '#f3cc80' if e > 4 else '#d9a55a', glow=.45)
        for (a, b), (d, e) in zip(P, P[1:]): z = 1.17; g = lambda u, v: (x + (u - x) * z, v if v <= y0 else y1 + (v - y1) * z if v > y1 else v, -.30); m.quad(g(d, e), g(a, b), (a, b, -.30), (d, e, -.30), LT, both=True); m.quad((a, b, -.30), (d, e, -.30), (d, e, -.10), (a, b, -.10), DK, both=True)
        if far < 2: [m.box(x + u, y0, -.24, .12, 8.4 - abs(u) * .7, .08, '#6b5f4c') for u in (-1.35, 0, 1.35)]; [m.box(x, v, -.24, 2 * r, .12, .08, '#6b5f4c') for v in (4.0, 6.2, 8.0)]
    for x in (-16.2, -5.3, 5.3, 16.2):
        for g in (-.95, .95): m.box(x + g, 1.75, -1.7, 1.35, .5, 1.35, LT); m.lathe(x + g, 2.25, -1.7, [(.60, 0), (.55, .25), (.52, 3.5), (.45, 9.3), (.62, 9.6), (.72, 10.1)], (14, 9, 6)[far], LT); m.box(x + g, 12.2, -1.7, 1.45, .3, 1.45, LT)
        m.box(x, 15.0, -1.5, 3.4, 2.2, 1.8, LT); m.box(x, 17.2, -1.5, 2.6, 1.0, 1.4, ST)
    for x, c in ((-5.3, '#a8322b'), (5.3, '#2f4f7a')):
        if far < 2: m.quad((x + .62, 3.0, -2.5), (x - .62, 3.0, -2.5), (x - .62, 11.6, -2.5), (x + .62, 11.6, -2.5), c, both=True); m.box(x, 11.6, -2.45, 1.6, .1, .1, '#c8a860'); m.ring(x, 9.6, -2.53, .34, .05, 12, '#efe6d2', sides=4)
    return m


def scoreboard(far):
    """A small green board beside a diamond, its numbers in white."""
    m = M(25); G = '#24483a'; [m.rod((x, -.5, 0), (x, 2.0, 0), .09, .09, 6, '#4a4038') for x in (-2, 2)]; m.box(0, 1.6, 0, 5.6, 2.3, .22, G); m.box(0, 3.9, 0, 5.9, .16, .4, '#e8e0cc')
    if far < 2:
        for j, w in ((0, 1.1), (1, .9)):
            m.box(-1.9, 2.1 + j * .72, -.12, w, .22, .03, '#efe9da')
            for i in range(6): m.box(-.75 + i * .52, 2.02 + j * .72, -.12, .36, .46, .02, '#17362b'); m.box(-.75 + i * .52, 2.08 + j * .72, -.135, .06 if (i + j) % 3 else .2, .34, .02, '#f2c94c' if i == 5 else '#efe9da')
    return m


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
        m = M(seed); n = max(3, round(L / 6.8)); w = L / n; ST, LT, DK = '#b3a588', '#c3b698', '#8f8063'; k = (9, 6, 3)[far]; COL = ('#a8322b', '#2f4f7a', '#c08a2e')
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


def metattic(L, seed):
    """An upper storey over the museum's two low wings, from their cornice to the great roof: a band of low arched windows lit from within, flat pilasters, a cornice. Along x, its face −z; y 0 the ground."""
    def f(far):
        m = M(seed); n = max(3, round(L / 6.0)); w = L / n; ST, LT, DK = '#aea083', '#beb193', '#8a7b5e'; k = (8, 5, 3)[far]; y0, y1 = 11.5, 21.0
        m.box(0, y0, .35, L, y1 - y0, .6, ST); m.box(0, y1 - .2, -.10, L + .9, .7, 1.5, LT); m.box(0, y1 - 1.0, .0, L + .4, .35, .6, DK); m.box(0, 15.1, .0, L + .3, .35, .6, LT)
        for i in range(n + 1): m.box(-L / 2 + i * w, 15.4, .02, .9, y1 - 16.4, .4, LT)
        for i in range(n):
            x = -L / 2 + (i + .5) * w; r = 1.35; a0, a1 = 16.2, 17.7; P = [(x + r, a0), (x + r, a1)] + [(x + math.cos(math.pi * j / k) * r, a1 + math.sin(math.pi * j / k) * r) for j in range(1, k + 1)] + [(x - r, a0)]; c = (x, 17.2, -.02)
            for (a, b), (d, e) in zip(P, P[1:] + P[:1]): m.quad((d, e, -.02), (a, b, -.02), c, c, '#e9c078', glow=.3)
            if far < 2: m.box(x, a0, -.05, .09, 2.8, .06, '#5b5346'); m.box(x, a1, -.05, 2 * r, .09, .06, '#5b5346'); m.box(x, a0 - .3, -.06, 2 * r + .7, .3, .4, LT)
        return m
    return f


def chess(far):
    """Three stone tables with chess boards let into them, four stools round each, a game standing on them. Front −z."""
    m = M(44); n = (14, 9, 6)[far]
    for q, (x, z) in enumerate(((-2.5, .3), (0, -.5), (2.5, .4))):
        m.lathe(x, 0, z, [(.26, 0), (.16, .12), (.16, .62), (.58, .68), (.60, .76), (.01, .77)], n, '#b9b2a4')
        for a in range(2 if far else 4): t = a * (math.pi if far else math.pi / 2) + math.pi / 2; m.lathe(x + math.cos(t) * .95, 0, z + math.sin(t) * .95, [(.17, 0), (.14, .1), (.14, .36), (.21, .40), (.21, .45), (.01, .46)], max(6, n - 5), '#a59d8e')
        if far: continue
        for i in range(8):
            for j in range(8): m.box(x + (i - 3.5) * .09, .77, z + (j - 3.5) * .09, .088, .012, .088, '#2c2a28' if (i + j) % 2 else '#efe8d8')
        r = np.random.default_rng(q)
        for c, js in (('#f3ecdb', (0, 1, 3)), ('#3a2418', (7, 6, 4))):
            for _ in range(7): m.lathe(x + (r.integers(8) - 3.5) * .09, .78, z + (js[r.integers(3)] - 3.5) * .09, [(.030, 0), (.014, .03), (.022, .07), (.004, .10 + .05 * r.random())], 5, c)
    return m


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); return {'position': b64(np.round(V[I] * SCALE).astype('<i2')), 'normal': b64(np.round(N[I] * 127).astype('i1')), 'color': b64(np.clip(C[I], 0, 255).astype('u1')), 'triangles': len(I) // 3}


KIT = {'cq_bethesda': bethesda, 'cq_bow': bowbridge, 'cq_wornrockov': outcrop(31, 28, 20, 11.5, lean=.10, ledge=.92, shelf=True), 'cq_wornrockoa': outcrop(41, 11, 6.2, 4.6, ledge=.88), 'cq_wornrockob': outcrop(47, 15, 7, 6.4, lean=.55, ledge=.92), 'cq_wornrockoc': outcrop(53, 8.5, 5.2, 3.0, lean=.2, ledge=.85), 'cq_wornrockod': outcrop(59, 6.5, 5.4, 5.2, lean=.15, ledge=.95), 'cq_wornrockcat': outcrop(67, 7.2, 4.4, 3.1, lean=.12, ledge=.9, shelf=True), 'cq_pondbasin': pond, 'cq_metfront': metfront,  'cq_wornrocks': lambda far: crag(M(7), 77, 5.2, 4.0, 2.4, 2, far, 2.6, SCHISTL, .12), 'cq_wornrockp': fallrock, 'cq_ballfield': ballfield, 'cq_cat_bronze': stillhunt,
       'cq_sail': sailboat(1, '#f6f2e6', '#b7352c'), 'cq_sailb': sailboat(2, '#f3ead0', '#2f5f96'), 'cq_sailc': sailboat(3, '#fbf8ef', '#d98a2b'), 'cq_poolfall': poolfall, 'cq_cannon': cannon, 'cq_goal': goal, 'cq_metwalla': metwall(42, 20.4, 14), 'cq_metwallb': metwall(54, 20.4, 15), 'cq_metwallc': metwall(54, 14.4, 16), 'cq_metwalld': metwall(52, 11.9, 17), 'cq_metwalle': metwall(30, 11.9, 18), 'cq_metwallf': metwall(21, 14.4, 19), 'cq_metwallg': metwall(34, 14.4, 20),
       'cq_blockhouse': blockhouse, 'cq_gatehouse': gatehouse, 'cq_tennis': tennis, 'cq_rowboata': rowboat('#2f6f5e', '#c8402f', '#f0ead8'), 'cq_rowboatb': rowboat('#b8452f', '#2f5f96', '#e0a43a'), 'cq_rowboatc': rowboat('#2f5f96', '#f0ead8', '#7a3f6a'), 'cq_picnica': picnic(26, '#c8402f', '#f6f0e2'), 'cq_picnicb': picnic(27, '#2f6fa8', '#f6f0e2'), 'cq_piano': piano, 'cq_scoreboard': scoreboard, 'cq_carta': cart('#2f5f96', '#f4efe0', 1), 'cq_cartb': cart('#c8402f', '#f6d98a', 2), 'cq_band': band, 'cq_easel': easel, 'cq_chess': chess, 'cq_metattica': metattic(54, 45), 'cq_metatticb': metattic(22, 46), 'cq_metwallh': metwall(54, 20.4, 47)}
SEATS = [[-.5, 0, -.74, 0, 'c'], [.45, 0, -.74, 0, 'c'], [-.35, 0, .74, 180, 'c'], [.55, 0, .74, 180, 'c'], [1.5, 0, -1.1, -30, 's']]
PEOPLE = {'cq_carta': [[.1, 0, 1.0, 0, 's'], [.2, 0, -1.6, 180, 's'], [1.1, 0, -2.0, 160, 's'], [2.5, 0, -1.4, 60, 's']], 'cq_cartb': [[-.1, 0, 1.0, 0, 's'], [.3, 0, -1.7, 175, 's'], [-2.2, 0, -.9, -40, 's']],
          'cq_band': [[1.35, .04, 1.15, 0, 's'], [-1.35, .04, .75, 0, 's'], [-.1, .04, .1, 0, 's'], [-3.4, 0, -2.6, 30, 's'], [-2.4, 0, -3.4, 15, 's'], [2.2, 0, -3.5, -20, 's'], [3.4, 0, -2.7, -40, 's'], [4.0, 0, -1.2, -65, 's'], [-4.2, 0, -1.0, 70, 's']],
          'cq_chess': [[-2.5, 0, 1.25, 0, 'c'], [-2.5, 0, -.65, 180, 'c'], [0, 0, .45, 0, 'c'], [0, 0, -1.45, 180, 'c'], [2.5, 0, 1.35, 0, 'c'], [2.5, 0, -.55, 180, 'c'], [1.25, 0, 1.0, 40, 's'], [-1.2, 0, 1.6, -30, 's']],
          'cq_easel': [[.05, 0, .95, 0, 's'], [-1.5, 0, 1.4, 20, 's']],
          'cq_picnica': SEATS, 'cq_picnicb': SEATS[1:4], 'cq_piano': [[0, 0, -1.22, 0, 'c'], [-2.6, 0, -2.4, 40, 's'], [-3.3, 0, -.8, 75, 's'], [-1.4, 0, -3.3, 20, 's'], [1.9, 0, -3.0, -28, 's'], [3.0, 0, -1.9, -58, 's'], [3.2, 0, .1, -92, 's'], [-3.1, 0, .9, 105, 's']],
          'cq_tennis': [[-19.4, .1, -17.2, 0, 's'], [-20.6, .1, 9.3, 180, 's'], [.8, .1, -16.8, 0, 's'], [-.6, .1, 9.4, 180, 's'], [20.4, .1, -17.0, 0, 's'], [18.6, .1, 9.2, 180, 's'], [-11.4, .1, 3, -90, 'c'], [8.2, .1, 2.6, -90, 'c'], [-9, .5, 21.4, 180, 's'], [-7.9, .5, 21.2, 160, 's'], [6, .5, 21.3, 190, 's']],
          'cq_ballfield': [[11.2, .15, -11.6, 60, 's'], [-11.5, .15, -11.8, -60, 's'], [8.6, .15, -19.5, 20, 's'], [16.5, .1, -24, 30, 's'], [2, .1, -36, 5, 's'], [11.6, .1, -5.6, 330, 's'], [11.9, .1, -7.4, 320, 's'], [0, .15, 1.6, 180, 's'], [.95, .15, .1, 270, 's'], [0, .3, -13.5, 0, 's'], [12.2, .15, -14, 30, 's'], [3.6, .15, -23.5, 10, 's'], [-12.4, .15, -14.6, -30, 's'], [-14.6, .1, -4.6, 90, 'c'], [-14.6, .1, -3.3, 90, 'c'], [-14.6, .1, -.9, 90, 'c'], [14.6, .1, -4.4, 270, 'c'], [14.6, .1, -2.2, 270, 'c'], [-3, .45, 8.1, 180, 'c'], [-1.8, .87, 8.9, 180, 'c'], [1.4, .45, 8.1, 180, 'c'], [2.6, 1.29, 9.7, 180, 'c']],
          'cq_bethesda': [[-20, .15, -8, 200, 's'], [-19, .15, -7.2, 30, 's'], [-13.6, .15, -12, 40, 's'], [10, .15, -14.6, 330, 's'], [19, .15, 1, 260, 's'], [18.2, .15, 2, 80, 's'], [-22, .15, 6, 120, 's'], [22, .15, -14, 300, 's'], [-9.5, .15, -14.5, 20, 's'], [-8.6, .15, -14.9, 150, 's'], [6.5, .15, -16, 175, 's'], [14.5, .15, -6, 90, 's'], [15.3, .15, -5.4, 250, 's'], [-15, .15, 3, 100, 's'], [-3, 7.2, 19.2, 0, 's'], [2, 7.2, 19.2, 0, 's'], [2.9, 7.2, 19.3, 10, 's'], [8, 7.2, 19.2, 0, 's']]}
STREET = {'rock1': bouldermass(61, 3.4, 2.1, 1.7), 'rock2': bouldermass(62, 1.4, 1.1, .85), 'rock3': bouldermass(63, 2.4, 1.6, 1.25), 'rock4': bouldermass(64, 5.4, 3.0, 2.3), 'rock5': bouldermass(65, 3.0, 1.9, 1.0), 'archwall': parapet, 'archpier': archpier}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
        if k in PEOPLE: A[k]['people'] = PEOPLE[k]
    p = os.path.join(ROOT, 'models/centralpark/sights.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Central Park: its sights — tools/centralpark/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'kB,', len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items() if '-lod' not in k or 'beth' in k or 'bow' in k})
    T = json.load(open(os.path.join(ROOT, 'models/nyc/park-street.json'))); q = os.path.join(ROOT, 'models/centralpark/street.json'); json.dump({'format': T['format'], 'note': 'Central Park: rocks and parapets — tools/centralpark/kit.py', 'sheet': T['sheet'], 'assets': {k: [f(0).pack(), f(1).pack()] for k, f in STREET.items()}}, open(q, 'w'), separators=(',', ':'))
    from pack_kit import pack as small; small(q)
