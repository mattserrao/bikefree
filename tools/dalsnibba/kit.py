#!/usr/bin/env python3
"""[dalsnibba treatment, 26 Dec 2026] What only this ride has: a white ship, the ledge over the fjord at Flydalsjuvet, the ice breaking up on Djupvatnet, the steel deck on the summit's edge, a touring car of the 1920s, a summer farm with goats on its turf roof.
  python3 tools/dalsnibba/kit.py [name …]      after ground.py      → models/dalsnibba/dalsnibba.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, SCALE, pack, hue, person, rgb, window
from kotor.kit import beast
OUT = os.path.join(ROOT, 'models/dalsnibba/dalsnibba.json')
WHITE, CREAM, NAVY, RED, GLASS, DECK, BUFF, STEEL, STEELD, RUST = '#f4f4f0', '#e4e2d8', '#1d3250', '#b03a2e', '#33485a', '#b08a5c', '#d8a441', '#aab0b2', '#6d7578', '#8a4f34'
LOG, LOGD, TURF, TURFL, STONE, STONED = '#7a5a3c', '#523a26', '#5d7a34', '#83983f', '#8d8f8c', '#686b6a'


def ship(far):
    """a classic white liner, 200 m, bow at −z: a sheer hull with a blue band, five decks of windows set back at both ends, lifeboats, one raked buff funnel, two masts"""
    m = M(3); L, B = 100., 12.6; ts = np.linspace(-1, 1, (30, 20, 12)[far])
    half = lambda t: B * (1 - max(0, (-t - .42) / .58) ** 2.1) ** .9 * (1 - .42 * max(0, (t - .72) / .28) ** 2) if t > -1 else .02
    sheer = lambda t: 11.5 + 5.5 * max(0, -t - .25) ** 1.7 + 1.6 * max(0, t - .5) ** 1.5; rake = lambda t, y: t * L - (5.5 * max(0, -t - .55) / .45 * (y / 14)) + (3.0 * max(0, t - .8) / .2 * (y / 14))
    lines = [(-3, .80, RED), (.6, .94, RED), (.7, .945, WHITE), (8.6, 1.0, WHITE), (8.7, 1.0, NAVY), (10.0, 1.0, NAVY), (10.1, 1.0, WHITE), (None, 1.0, WHITE)]
    for t0, t1 in zip(ts, ts[1:]):
        for (y0, k0, _), (y1, k1, c) in zip(lines, lines[1:]):
            P = [((half(t) * k), (sheer(t) if y is None else y), rake(t, sheer(t) if y is None else y)) for t, y, k in ((t0, y0, k0), (t1, y0, k0), (t1, y1, k1), (t0, y1, k1))]
            m.quad(*P, c); m.quad(*[(-x, y, z) for x, y, z in P[::-1]], c)
        a, b = (half(t0), sheer(t0), rake(t0, sheer(t0))), (half(t1), sheer(t1), rake(t1, sheer(t1))); m.quad((-a[0], a[1] - .1, a[2]), (-b[0], b[1] - .1, b[2]), (b[0], b[1] - .1, b[2]), (a[0], a[1] - .1, a[2]), DECK)
    e = half(1); m.quad((e, -3, rake(1, 0)), (-e, -3, rake(1, 0)), (-e, sheer(1), rake(1, 14)), (e, sheer(1), rake(1, 14)), WHITE)
    def deck(y, h, z0, z1, w, col=WHITE):      # one deck: walls, a band of windows, a rounded front, its floor standing out over it
        n = (7, 5, 3)[far]; F = [(w * math.sin(a), z0 - (w * .75) * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, n)]; O = F + [(w, z1), (-w, z1)]
        for (x0, a0), (x1, a1) in zip(O, O[1:] + O[:1]):
            for lo, hi, c, out in ((0, h * .30, col, 0), (h * .30, h * .74, GLASS, .03), (h * .74, h, col, 0)): m.quad((x0, y + lo, a0), (x0, y + hi, a0), (x1, y + hi, a1), (x1, y + lo, a1), c, gloss=.5 if c == GLASS else 0)
        cz = (z0 + z1) / 2; q = [(x * 1.05, z) for x, z in O]
        for (x0, a0), (x1, a1) in zip(q, q[1:] + q[:1]): m.add([(0, y + h + .3, cz), (x0, y + h + .3, a0), (x1, y + h + .3, a1)], [(0, 1, 0)] * 3, np.array([176, 138, 92.]) if col == WHITE else np.array([228, 226, 216.]), [0, 2, 1]); m.quad((x0, y + h, a0), (x0, y + h + .3, a0), (x1, y + h + .3, a1), (x1, y + h, a1), CREAM)
        if far < 2:      # posts between the windows
            for z in np.arange(z0, z1, 3.2 if far == 0 else 6.4): [m.box(s * w, y + h * .25, z, .12, h * .55, .5, col) for s in (-1, 1)]
    for k, (z0, z1, w) in enumerate(((-52, 72, 11.6), (-47, 62, 11.2), (-42, 56, 10.4), (-37, 44, 9.4), (-33, 6, 7.8))): deck(12.2 + 3.1 * k, 2.8, z0, z1, w)
    m.box(0, 27.9, -33, 26, .35, 4.2, WHITE); m.box(0, 28.2, -34.6, 24, 1.1, .2, WHITE)      # the bridge's wings
    for s in (-1, 1):
        for i in range(7 if far < 2 else 4): z = -22 + (9 if far < 2 else 16) * i; m.lathe(s * 11.4, 19.4, z - 3.2, [(.05, 0), (1.15, 1.2), (1.35, 3.2), (1.15, 5.2), (.05, 6.4)], (8, 6, 4)[far], RUST if False else '#d9692c', axis=(0, 0, 1))
    n = (18, 12, 7)[far]; V = []
    for y, r, c in ((27.4, 1.0, BUFF), (36.2, .96, BUFF), (36.3, .97, NAVY), (39.6, .95, NAVY), (39.7, .90, '#22262a')): V.append(([(3.0 * r * math.cos(a), y, 14 + (y - 27) * .22 + 5.4 * r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)], c))
    for (P, _), (Q, c) in zip(V, V[1:]):
        for i in range(n): m.quad(P[i + 1], P[i], Q[i], Q[i + 1], c)
    T = V[-1][0]; [m.add([(0, 39.4, 16.8), T[i], T[i + 1]], [(0, 1, 0)] * 3, np.array([34, 38, 42.]), [0, 2, 1]) for i in range(n)]
    for z, h in ((-62, 30), (46, 24)): y = 14 if z < 0 else 24; m.rod((0, y, z), (0, y + h, z + 3), .42, .16, 6, CREAM)
    m.rod((0, 41, -60.5), (0, 28.2, -34), .07, .07, 3, STEELD); m.box(0, 13.4, -76, 5, 1.6, 6, CREAM)
    return m


def juvet(far):
    """the ledge at Flydalsjuvet: a tongue of layered gneiss that runs out over the drop toward −z, its top level at y 0; people stand on it, nothing under them"""
    m = M(9); R = np.random.default_rng(12); n = (16, 11, 8)[far]
    def slab(z0, z1, w0, w1, top, thick, k, skew=0.):      # one bed: a rounded tongue, its top worn uneven, its face broken into blocks and leaning in
        P = []
        for i in range(n):
            a = 2 * math.pi * i / n; u, v = math.cos(a), math.sin(a); sq = 1 / max(abs(u), abs(v)) ** .72; t = (v * sq + 1) / 2; P.append(((w0 + (w1 - w0) * (1 - t)) * u * sq + skew * (1 - t) + .22 * R.uniform(-1, 1), z0 + (z1 - z0) * (1 - t) + .3 * R.uniform(-1, 1)))
        cx, cz = np.mean(P, 0); rings = (1, .78, .5, .22) if far == 0 else (1, .5); G = [[(cx + (p[0] - cx) * r, top + (.07 * R.uniform(-1, 1) if r < 1 else -.06 - .05 * R.random()), cz + (p[1] - cz) * r) for p in P] for r in rings]; tone = lambda: np.array([134, 135, 130.]) * R.uniform(.86, 1.10)
        for A_, B_ in zip(G, G[1:]):
            for i in range(n): j = (i + 1) % n; m.quad(A_[j], A_[i], B_[i], B_[j], tone())
        [m.add([(cx, top, cz), G[-1][i], G[-1][(i + 1) % n]], [(0, 1, 0)] * 3, tone(), [0, 2, 1]) for i in range(n)]
        lean = [R.uniform(.80, .97) for _ in range(n)]; at = lambda i, l, y: (cx + (P[i][0] - cx) * l, y, cz + (P[i][1] - cz) * l)
        for i in range(n):
            j = (i + 1) % n; c = R.uniform(.55, .95); y1 = top - thick * R.uniform(.35, .6); l0, l1 = lean[i], lean[j]; m.quad(G[0][j], G[0][i], at(i, (1 + l0) / 2, y1), at(j, (1 + l1) / 2, y1), np.array([124, 125, 122.]) * c); m.quad(at(j, (1 + l1) / 2, y1), at(i, (1 + l0) / 2, y1), at(i, l0, top - thick), at(j, l1, top - thick), np.array([108, 110, 109.]) * c * R.uniform(.8, 1.05))
            m.add([(cx, top - thick, cz), at(i, l0, top - thick), at(j, l1, top - thick)], [(0, -1, 0)] * 3, np.array([70, 72, 72.]), [0, 1, 2])
    slab(6, -13.5, 4.6, 2.0, 0, 1.15, 0, .8); slab(6.2, -9.0, 5.2, 2.6, -1.1, 1.5, 1, .3); slab(6.4, -4.6, 5.6, 3.6, -2.5, 2.1, 2); slab(6.5, -1.2, 6.4, 4.4, -4.5, 3.4, 3, -.4); slab(6.6, -2.5, 7.2, 5.2, -7.8, 5.6, 4); slab(6.7, -3.0, 8.0, 6.0, -13.2, 8.0, 5)
    return m


def folk(far):
    """who stands on the ledge: one at the very tip with both arms up, a couple behind, one with a camera, a dog"""
    m = M(6); H = lambda x, z, yaw, c, l, h, up: person(m, x, z, yaw, far, c, l, h, y=.05, arms=((-.62, 1.85, -.1), (.62, 1.85, -.1)) if up else ((-.18, 1.45, -.36), (.18, 1.45, -.36)))
    H(.9, -11.9, .2, '#d8382c', '#2c3a4c', '#f3efe4', 1); H(-1.0, -4.6, -.3, '#f0b429', '#4a4f55', '#2f6f86', 0); H(-.2, -4.2, .15, '#2f78b8', '#3a3230', '#f3efe4', 1); H(1.9, -1.2, .4, '#eef0ee', '#2c3a4c', '#c8322a', 0)
    m.rod((2.6, .42, -2.6), (2.6, .46, -1.9), .15, .13, 7, '#c9a878'); m.ball(2.6, .66, -2.78, .13, '#c9a878', 7); m.rod((2.6, .60, -2.86), (2.6, .57, -3.02), .06, .04, 5, '#8a6a48'); [m.rod((2.6 + a, .36, b), (2.6 + a, .04, b), .045, .035, 5, '#c9a878') for a in (-.09, .09) for b in (-2.52, -1.98)]; m.rod((2.6, .52, -1.88), (2.6, .78, -1.72), .035, .02, 5, '#f0e8d8')
    return m


def deck(far):
    """the steel deck on the edge of the summit: 11 m wide where it leaves the rock (z +6), a rounded nose at −z 15, a grating floor at y 0, a glass rail, struts back to the rock; people at the rail"""
    m = M(4); n = (15, 9, 6)[far]; O = [(5.5, 7), (5.5, -7)] + [(5.5 * math.cos(a), -7 - 8 * math.sin(a)) for a in np.linspace(0, math.pi, n)][1:-1] + [(-5.5, -7), (-5.5, 7)]
    for (x0, z0), (x1, z1) in zip(O, O[1:]):
        m.quad((x0, 0, z0), (x1, 0, z1), (x1, -.55, z1), (x0, -.55, z0), RUST); m.quad((x1, 0, z1), (x0, 0, z0), (x0, -.55, z0), (x1, -.55, z1), RUST)
        k = max(1, round(math.hypot(x1 - x0, z1 - z0) / 1.8)) if far < 2 else 1
        for i in range(k + 1): x, z = x0 + (x1 - x0) * i / k, z0 + (z1 - z0) * i / k; m.box(x, 0, z, .07, 1.2, .07, STEELD)
        m.rod((x0, 1.2, z0), (x1, 1.2, z1), .045, .045, 5, STEEL); a, b = (x0 * .985, z0), (x1 * .985, z1); m.quad((a[0], .12, a[1]), (b[0], .12, b[1]), (b[0], 1.08, b[1]), (a[0], 1.08, a[1]), '#a9c4cc', gloss=.8, both=True)
    P = O + O[:1]; [m.add([(0, 0, 0), (P[i][0], 0, P[i][1]), (P[i + 1][0], 0, P[i + 1][1])], [(0, 1, 0)] * 3, np.array([128, 132, 132.]), [0, 1, 2]) for i in range(len(P) - 1)]; [m.add([(0, -.5, 0), (P[i][0], -.5, P[i][1]), (P[i + 1][0], -.5, P[i + 1][1])], [(0, -1, 0)] * 3, np.array([70, 72, 72.]), [0, 2, 1]) for i in range(len(P) - 1)]
    if far < 2: [m.box(0, .005, z, 10.8, .02, .05, STEELD) for z in np.arange(-7, 7, .7 if far == 0 else 1.4)]
    for x in (-4, 0, 4): m.rod((x, -.5, -9 if x == 0 else -6.5), (x * .8, -9.5, 6.5), .24, .28, 8, RUST); m.rod((x, -.5, 1), (x * .8, -9.5, 6.5), .18, .20, 7, RUST)
    m.box(0, -.75, -6.6, 10.4, .3, .3, RUST); m.box(0, -.75, 1, 10.6, .3, .3, RUST); H = lambda x, z, yaw, c, h, up: person(m, x, z, yaw, far, c, '#33414f', h, arms=((-.55, 1.75, -.25), (.55, 1.75, -.25)) if up else ((-.25, 1.15, -.35), (.25, 1.15, -.35)))
    for x, z, y, c, h, up in ((-4.6, -4.5, 1.2, '#b8322a', '#f0ede4', 0), (-4.7, -1.5, 1.4, '#d9a63c', '#2f3b52', 1), (-2.6, -13.2, .35, '#2f6f86', '#c94a3a', 1), (0, -14.2, 0, '#f0ede4', '#b8322a', 0), (.9, -14.0, -.1, '#3f6a4a', '#e8dfc8', 0), (3.4, -12.0, -.6, '#c9603a', '#2f3b52', 1), (4.6, -5.4, -1.4, '#32508a', '#e8dfc8', 1), (4.6, -2.0, -1.5, '#b04a76', '#f0ede4', 0)): H(x, z, y, c, h, up)
    return m


def bil(far):
    """an open touring car of the 1920s, front −z: dark red, black wings, brass lamps, a folded hood, a driver and two guests in white dust coats"""
    m = M(8); s = (16, 10, 7)[far]; BR, BLK, LEA = '#c9a24a', '#22262a', '#7a4a2c'
    for x in (-1, 1):
        for z in (-1.45, 1.45): m.ring(x * .78, .43, z, .36, .075, s, '#2a2a2c', (1, 0, 0), 5); [m.rod((x * .78, .43, z), (x * .78, .43 + .33 * math.sin(a), z + .33 * math.cos(a)), .016, .016, 3, '#d8cba8') for a in np.linspace(0, 5.5, 10 if far == 0 else 6)]; m.ball(x * .82, .43, z, .08, BR, 6)
        W = [(-2.02, .52), (-1.75, .84), (-1.40, .90), (-1.05, .78), (-.72, .40), (.72, .40), (1.05, .74), (1.42, .88), (1.80, .82), (2.02, .50)]
        for (z0, y0), (z1, y1) in zip(W, W[1:]): m.quad((x * .62, y0, z0), (x * .62, y1, z1), (x * .98, y1 - .02, z1), (x * .98, y0 - .02, z0), BLK, gloss=.5, both=True)
        m.lathe(x * .46, .93, -2.0, [(.02, 0), (.14, .05), (.16, .18), (.05, .28)], s, BR, axis=(0, 0, 1)); m.ball(x * .46, .93, -2.02, .125, '#fff3cf', 7, sy=1)
    c = '#8a1f22'; m.box(0, .45, .1, 1.05, .16, 3.7, BLK); m.box(0, .60, -1.25, .78, .56, 1.15, c, gloss=.6); m.box(0, 1.14, -1.25, .60, .10, 1.12, c, gloss=.6); m.box(0, .58, -1.88, .72, .62, .10, BR, gloss=.8); m.box(0, .62, -1.95, .58, .50, .04, '#3a3d40')
    m.box(0, .60, .55, 1.24, .30, 2.45, c, gloss=.6); [m.box(x * .60, .88, .55, .07, .34, 2.4, c, gloss=.6) for x in (-1, 1)]; m.box(0, .88, 1.76, 1.24, .42, .08, c, gloss=.6); m.box(0, .88, -.62, 1.2, .30, .08, c, gloss=.6)
    for z in (.10, 1.15): m.box(0, .86, z, 1.10, .18, .52, LEA); m.box(0, 1.0, z + .28, 1.12, .42, .14, LEA)
    m.quad((-.55, 1.18, -.62), (.55, 1.18, -.62), (.55, 1.66, -.50), (-.55, 1.66, -.50), '#bcd0d6', gloss=.9, both=True); m.rod((-.56, 1.16, -.62), (-.56, 1.68, -.50), .02, .02, 4, BR); m.rod((.56, 1.16, -.62), (.56, 1.68, -.50), .02, .02, 4, BR); m.rod((-.56, 1.68, -.5), (.56, 1.68, -.5), .02, .02, 4, BR)
    m.lathe(0, 1.10, 1.95, [(.05, -.6), (.22, -.55), (.24, .0), (.22, .55), (.05, .6)], 8, '#cbbf9f', axis=(1, 0, 0)); m.ring(.0, .82, 2.12, .32, .07, s, '#2a2a2c', (0, .2, 1), 5); m.ring(-.28, 1.18, -.22, .17, .02, 12, BLK, (0, .8, .6), 4)
    for x, z, coat, hat in ((-.28, .18, '#efe9dc', '#cdbb90'), (.30, .18, '#8fa4b4', '#f4f1e8'), (-.05, 1.22, '#efe9dc', '#b8433a')): person(m, x, z, 0, far, coat, '#4a4238', hat, sit=1, y=.52, arms=((-.05, .72, -.42), (.12, .72, -.42)) if z < 1 and x < 0 else ((-.3, 1.55, -.2), (.2, .70, -.3)))
    return m


def seter(far):
    """a summer farm's log house under deep turf, 9 by 5.6 m, front −z; three goats have climbed onto the roof, one looks down over the eaves"""
    m = M(12); W, D, H = 4.5, 2.8, 2.5
    m.box(0, -2.4, 0, 9.3, 2.75, 5.9, STONED)
    for k in range(9 if far < 2 else 4):
        h = H / (9 if far < 2 else 4); y = .35 + h * k; c = hue(LOG, LOGD, .15 + .5 * (k % 3) / 2)
        for z in (-D, D): m.box(0, y, z, 2 * W + .5, h * .94, .24, c)
        for x in (-W, W): m.box(x, y + h * .12, 0, .24, h * .94, 2 * D + .5, c)
    m.box(0, .35, 0, 2 * W - .1, H, 2 * D - .1, LOGD); ridge = H + .35 + 1.75
    for x in (-W, W): m.add([(x, H + .35, -D - .1), (x, H + .35, D + .1), (x, ridge, 0)], [(np.sign(x), 0, 0)] * 3, np.array([112, 82, 56.]), [0, 1, 2] if x > 0 else [0, 2, 1])
    for s in (-1, 1):
        n = 12 if far == 0 else 6; e = [(-W - .55 + (2 * W + 1.1) * i / n) for i in range(n + 1)]; j = lambda i, r: .10 * math.sin(i * 2.3 + r * 1.7) ; roof = lambda i, r: (e[i], ridge + .32 - (1.95 + .10) * r + j(i, r) * (.6 if 0 < r < 1 else .3), s * (D + .62) * r)
        for i in range(n):
            for r0, r1 in ((0, .5), (.5, 1)):
                q = [roof(i, r0), roof(i + 1, r0), roof(i + 1, r1), roof(i, r1)]; m.quad(*(q if s < 0 else q[::-1]), hue(TURF, TURFL, abs(math.sin(i * 1.7 + r0 * 5 + s))))
            a, b = roof(i, 1), roof(i + 1, 1); q = [a, b, (b[0], b[1] - .42, b[2] - s * .05), (a[0], a[1] - .42, a[2] - s * .05)]; m.quad(*(q if s < 0 else q[::-1]), '#4f5f2c')
        m.box(0, ridge + .32 - 2.05 - .40, s * (D + .60), 2 * W + 1.1, .16, .14, LOGD)
        for x in (-W - .55, W + .55): q = [(x, ridge + .34, 0), (x, ridge + .32 - 2.05, s * (D + .62)), (x, ridge - 2.15, s * (D + .62)), (x, ridge - .10, 0)]; m.quad(*(q if (x > 0) == (s > 0) else q[::-1]), '#5b4a2e', both=True)
    m.box(-1.4, .35, -D - .16, 1.05, 1.95, .10, '#7a2f24'); m.box(-1.4, .1, -D - .55, 1.4, .25, .7, STONE); [window(m, x, 1.25, -D - .13, .9, .85, far, frame=WHITE) for x in (.8, 2.8)]; m.box(2.6, ridge - .5, .3, .75, 1.5, .75, STONE); m.box(2.6, ridge + 1.0, .3, .9, .14, .9, STONED)
    def goat(x, z, y, yaw, col, belly):
        q = M(5 + int(10 * abs(x))); hy, hz = beast(q, 1.05, .95, .50, col, belly, '#4a3a2e', far, .42)
        for sx in (-1, 1): P = [(sx * (.05 + .10 * t), hy + .08 + .34 * math.sin(t * 2.0), hz + .02 + .36 * t ** 1.3) for t in np.linspace(0, 1, 5)]; [q.rod(a, b, .04 * (1 - .15 * i), .03 * (1 - .15 * i), 5, '#5d4e3a') for i, (a, b) in enumerate(zip(P, P[1:]))]; q.ball(sx * .09, hy + .03, hz - .10, .025, '#1c1814', 4)
        c, s = math.cos(yaw), math.sin(yaw); V, N = np.array(q.V), np.array(q.N); r = lambda a: np.c_[a[:, 0] * c - a[:, 2] * s, a[:, 1], a[:, 0] * s + a[:, 2] * c]; m.add(r(V) + [x, y, z], r(N), np.array(q.C), q.I)
    slope = lambda z: ridge + .34 - 2.05 * abs(z) / (D + .62)
    goat(-2.6, -.2, slope(.2) - .02, 1.5, '#efe9dc', '#cfc4b0'); goat(.6, .1, slope(.1), 1.9, '#8a6a4a', '#e6dfd0'); goat(1.5, -2.5, slope(2.5) + .10, .15, '#d9cdb6', '#5a4636')
    return m


def hull(m, at, r, seed, n, col, moss=None):
    """an angular block as the ice left it: the convex hull of a few points on an egg, flat faces, a tone each; moss on what looks up"""
    from scipy.spatial import ConvexHull
    R = np.random.default_rng(seed); P = R.standard_normal((n, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; P *= R.uniform(.86, 1.0, (n, 1)); P[:, 1] = np.maximum(P[:, 1], -.72); P = P * np.array(r); H = ConvexHull(P); base = rgb(col); tones = {}
    for s, e in zip(H.simplices, H.equations):
        nn = e[:3]; a, b, c = P[s]; k = tuple(np.round(nn, 1)); f = tones.setdefault(k, R.uniform(.80, 1.10)); v = np.array([a, b, c]) + at; v = v if np.dot(np.cross(b - a, c - a), nn) > 0 else v[[0, 2, 1]]; g = max(0, nn[1] - .72) / .28 if moss else 0; m.add(v, [nn] * 3, (base * (1 - .7 * g) + (rgb(moss) if moss else 0) * .7 * g) * f, [0, 1, 2])


def block(kind):
    def f(far):
        m = M(2); q = (0, 4, 9)[far]
        if kind == 0: hull(m, (0, .85, 0), (2.5, 1.7, 1.9), 3, 26 - q, '#8b8d8a', '#6f7657'); hull(m, (2.5, .3, .8), (.9, .7, .8), 5, 16 - q // 2, '#7c7f7d')
        elif kind == 1: hull(m, (0, 1.1, 0), (1.7, 2.1, 1.5), 8, 24 - q, '#7e8180', '#6f7657'); hull(m, (-1.7, .2, .7), (.8, .6, .7), 9, 14 - q // 2, '#8f918e'); hull(m, (1.4, .1, -1.1), (.6, .45, .5), 12, 12 - q // 2, '#8b8d8a')
        else: [hull(m, (x, y, z), r, s, 15 - q // 2, c) for x, y, z, r, s, c in ((0, .35, 0, (1.1, .75, .9), 15, '#8b8d8a'), (1.6, .2, .5, (.7, .5, .6), 16, '#7c7f7d'), (-1.4, .15, -.4, (.8, .5, .7), 17, '#8f918e'))]
        return m
    return f


def troll(far):
    """a cairn with a face, front −z: a great block for a head on two flat ones, a long nose, eyes of white quartz with dark stones in them, an open mouth, turf for hair, a small stone on top"""
    m = M(2); q = (0, 4, 8)[far]; hull(m, (0, .5, .1), (1.9, .95, 1.5), 31, 24 - q, '#747775', '#6f7657'); hull(m, (.1, 1.55, 0), (1.5, .62, 1.25), 32, 22 - q, '#858784'); hull(m, (0, 3.1, .1), (1.45, 1.35, 1.25), 33, 60 - 3 * q, '#8f918d')
    hull(m, (0, 4.45, .15), (1.30, .42, 1.1), 34, 26 - q, '#5f6f38'); hull(m, (.15, 5.0, .1), (.55, .42, .5), 35, 14 - q // 2, '#7e8180'); hull(m, (0, 3.02, -1.15), (.30, .52, .55), 36, 16 - q // 2, '#9a9b95')
    for s in (-1, 1): m.ball(s * .52, 3.5, -.86, .30, '#eceae2', 10 - 2 * far, sy=.9); m.ball(s * .48, 3.48, -1.11, .13, '#17191a', 8 - 2 * far); hull(m, (s * .55, 3.92, -.84), (.46, .15, .30), 40 + s, 12, '#6d706e'); hull(m, (s * 1.45, 3.1, 0), (.26, .42, .32), 44 + s, 12, '#858784')
    m.box(0, 2.30, -.86, 1.0, .30, .22, '#1c1f20'); [m.box(x, 2.45, -.96, .17, .15, .10, '#e6e3d8') for x in (-.34, .02, .30)]
    return m


def ice():
    """Djupvatnet breaking up: floes with rounded corners, small and far apart by the road, sheets with leads between them further out. Metres / 4, east and north of the lake's middle, y 0 the water."""
    from scipy.ndimage import distance_transform_edt, map_coordinates
    from scipy.spatial import Voronoi
    from dalsnibba import ground, way
    from citylib.grid_edit import Grid
    G = Grid(ground.GRID); H = G.H; L, v, level = ground.lakes(G); lk = next(q for q in L['list'] if q['id'] == 4); dy, dx = (H['north'] - H['south']) / (L['ny'] - 1) * way.K, (H['east'] - H['west']) / (L['nx'] - 1) * way.KX
    D = distance_transform_edt(v == 4) * L['cellM']; ox, oy = (lk['lon'] - H['west']) * way.KX / dx, (H['north'] - lk['lat']) * way.K / dy; shore = lambda x, y: map_coordinates(D, [oy - np.atleast_1d(y) / dy, ox + np.atleast_1d(x) / dx], order=1, cval=0)
    road = np.c_[(way.A[:, 1] - lk['lon']) * way.KX, (way.A[:, 0] - lk['lat']) * way.K][15400 // 5:17500 // 5:4]; from scipy.spatial import cKDTree; T = cKDTree(road); R = np.random.default_rng(31); P = []
    for _ in range(26000):
        x, y = R.uniform(-1500, 1500), R.uniform(-1500, 1500)
        if shore(x, y)[0] < 6: continue
        d = T.query((x, y))[0]; gap = 15 + min(70, max(0, d - 120) * .085)
        if all((x - a) ** 2 + (y - b) ** 2 > max(gap, g) ** 2 * .8 for a, b, g in P): P.append((x, y, gap))
    Q = np.array([(a, b) for a, b, _ in P]); ring = [(3000 * math.cos(a), 3000 * math.sin(a)) for a in np.linspace(0, 6.2, 24)]; V = Voronoi(np.r_[Q, ring]); m = M(1); used = 0
    for i, (x, y, g) in enumerate(P):
        d = T.query((x, y))[0]; w = math.sin(x / 170 + .8) + math.sin(y / 120 - x / 260 + 2) + .5 * math.sin(x / 61 + y / 77); open_ = .62 - .55 * min(1, max(0, d - 90) / 420)
        if w > 2.1 - 2.4 * open_ or R.random() < open_ * .35: continue      # (open water: wide by the road and along a few leads)
        reg = V.regions[V.point_region[i]]
        if -1 in reg or len(reg) < 3: continue
        q = V.vertices[reg]; q = q[np.argsort(np.arctan2(q[:, 1] - y, q[:, 0] - x))]; k = .80 - .10 * R.random() if d < 300 else .955 - .05 * R.random(); q = np.array([x, y]) + (q - [x, y]) * k
        for _ in range(12):
            bad = shore(q[:, 0], q[:, 1]) < 3.5
            if not bad.any(): break
            q[bad] = [x, y] + (q[bad] - [x, y]) * .8
        if bad.any(): continue
        a = np.roll(q, -1, 0); q = np.stack([q * .78 + a * .22, q * .22 + a * .78], 1).reshape(-1, 2) if d < 700 else q; h = .42 if d < 500 else .34; t = R.uniform(0, 1); c = np.array([226, 235, 243.]) * (1 - .10 * t); c = c * [.86, .93, .97] if R.random() < .22 else c; n = len(q); e = [150, 190, 205.]; used += 1
        X = lambda p, z: [(b[0] / 4, z / 4, -b[1] / 4) for b in p]; inner = [x, y] + (q - [x, y]) * (1 - min(.12, 1.4 / g)); top, low = X(inner, h), X(q, h * .72); base = X(q, -.5)
        m.add([(x / 4, h / 4, -y / 4)] + top, [(0, 1, 0)] * (n + 1), c, [j for b in range(n) for j in (0, 1 + b, 1 + (b + 1) % n)])
        for b in range(n): b1 = (b + 1) % n; m.add([top[b], top[b1], low[b1], low[b]], [(0, 1, 0)] * 4, np.array([c, c, c * .93, c * .93]), [0, 2, 1, 0, 3, 2]); m.quad(low[b1], low[b], base[b], base[b1], '#8fb6c4')
    # the winding is the same for all of them: turn any face that looks down
    VV = np.array(m.V); I = np.array(m.I).reshape(-1, 3); n = np.cross(VV[I[:, 1]] - VV[I[:, 0]], VV[I[:, 2]] - VV[I[:, 0]]); N = np.array(m.N)[I[:, 0]]; f = (n * N).sum(1) < 0; I[f] = I[f][:, ::-1]; m.I = list(I.ravel()); print('ice:', used, 'floes of', len(P)); return m


KIT = {'db_blokka_wornrock': block(0), 'db_blokkb_wornrock': block(1), 'db_blokkc_wornrock': block(2), 'db_troll': troll, 'db_cruise': ship, 'db_juvetfolk': folk, 'db_juvet_wornrock': juvet, 'db_dekk': deck, 'db_bil': bil, 'db_seter': seter}
# built for other rides and wanted here too: file → names (copied, so that this ride need not load the whole of them)
FROM = {'models/glockner/road.json': ['gk_fraese', 'gk_stange', 'gk_ski', 'gk_schneemann']}


def main():
    only = sys.argv[1:]; A = json.load(open(OUT))['assets'] if only and os.path.exists(OUT) else {}
    for n, f in KIT.items():
        if only and n not in only: continue
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[n + tail] = pack(f(l))
    if not only or 'db_isflak_snow' in only: A['db_isflak_snow'] = pack(ice())
    for f, names in FROM.items():
        B = json.load(open(os.path.join(ROOT, f)))['assets']; A.update({n + t: B[n + t] for n in names for t in ('', '-lod1', '-lod2', '-glow') if n + t in B})
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Dalsnibba: the ship, the ledge, the lake ice, the summit deck — tools/dalsnibba/kit.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print({k: v['triangles'] for k, v in A.items() if '-lod' not in k}, os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
