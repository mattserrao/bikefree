#!/usr/bin/env python3
"""Siena's own models, in numpy (24 Dec 2026): the town hall with its tower, the shell of the square and the palaces that close it, the fountain, the outer gate of the avenue, the city's brick wall and its spring, the city as it stands on its ridge seen
from the fields, a hare, washing on a line. Three levels each, in the placed models' format; y up, the front −z.   python3 tools/siena/kit.py      → models/siena/siena.json
The square's plan (hall(), shell(), RING) is shared with campo.py and terrain.py: u metres to the north-east along the town hall's front, f metres out from it."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M as Base, rgb
from ghisallo.kit import pack as plain, tiles as tiled, SCALE, IRON, b64
from siena import way
from siena.square import plan
BRICK = ['#a0694f', '#966049', '#a97158', '#8f5b45', '#a46c52', '#ad785e']; TRAV = ['#d9ccb1', '#cfc1a4', '#e0d5bd', '#c8ba9d']; TILE = ['#a8603f', '#9a5236', '#b56d48', '#8f4c34']; DARK = '#26282c'
OCHRE = ['#d2a469', '#c98f63', '#d8b98a', '#b9694a', '#caa07c', '#a0694f', '#d6ad78']
R0 = lambda s: np.random.default_rng(s)


class M(Base):
    """A model whose faces also say what they are laid with (tag: 1 brick, 2 cut stone, 3 plaster, 5 tiles: trim-sheet.js TRIM_CELL; 0 plain)."""
    def __init__(s, seed=1): super().__init__(seed); s.T = []; s.tag = 0
    def add(s, v, *a, **k): super().add(v, *a, **k); s.T += [s.tag] * len(v)


def pack(m): out = plain(m); t = np.array(m.T, 'u1')[np.array(m.I)]; out['osTrim'] = b64((t | np.where(t > 0, 2 << 4, 0)).astype('u1')); return out


def tiles(m, *a): m.tag = 5; tiled(m, *a); m.tag = 0


def wall(m, a, b, y0, y1, seed, tone=BRICK, st=(2.2, .9), lo=.9, hi=1.08):
    """An upright wall from a to b (x, z; its face to the left of the way a → b seen from above, so that a front along −z runs from +x to −x), its bricks in patches of slightly different burning."""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); R = R0(seed); nx = max(1, round(L / st[0])); ny = max(1, round((y1 - y0) / st[1])); P = lambda i, j: (a[0] + (b[0] - a[0]) * i / nx, y0 + (y1 - y0) * j / ny, a[1] + (b[1] - a[1]) * i / nx)
    base = rgb(tone[0]); m.tag = 1 if tone is BRICK or tone[0] == '#94604a' else 3 if tone[0] in OCHRE else 2
    for i in range(nx):
        for j in range(ny): c = (base * .75 + rgb(tone[R.integers(len(tone))]) * .25) * R.uniform((lo + 1) / 2, (hi + 1) / 2); m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), c)
    m.tag = 0


def frame(a, b):      # a wall's own axes: along, outward
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); return a, d, np.array([-d[1], d[0]])


def on(m, a, b, x, y, w, h, col, out=.04, glow=0, gloss=0):      # a flat panel on a wall, x metres along it from a (its middle)
    o, d, n = frame(a, b); q = lambda s, t: (*(o + d * (x + s * w / 2) + n * out)[[0]], y + t * h, (o + d * (x + s * w / 2) + n * out)[1]); m.quad(q(-1, 0), q(1, 0), q(1, 1), q(-1, 1), col, glow, gloss)


def bar(m, a, b, x, y, w, h, d_, col):      # a box standing out of a wall
    o, d, n = frame(a, b); c = o + d * x + n * (d_ / 2 - .05); m.box(c[0], y, c[1], w, h, d_ + .1, col, -math.atan2(d[1], d[0]))


def ogive(m, a, b, x, y, w, h, col, seg, out=.05, glow=0):      # a pointed arch's opening filled with one colour
    o, d, n = frame(a, b); r = w; pts = [(-w / 2, 0), (w / 2, 0)]; sp = h - w * .82
    for i in range(seg + 1): t = math.acos(.5) * i / seg; pts.append((-w / 2 + r * math.cos(t), sp + r * math.sin(t)))
    for i in range(seg - 1, -1, -1): t = math.acos(.5) * i / seg; pts.append((w / 2 - r * math.cos(t), sp + r * math.sin(t)))
    V = [(*(o + d * (x + u) + n * out)[[0]], y + v, (o + d * (x + u) + n * out)[1]) for u, v in pts]; c = np.mean(V, 0); m.add([c, *V], [(n[0], 0, n[1])] * (len(V) + 1), rgb(col) if isinstance(col, str) else col, [k for i in range(1, len(V) + 1) for k in (0, i, i % len(V) + 1)], glow)


def trifora(m, a, b, x, y, w, h, far):      # the city's window: a pointed brick arch, three narrow lights between white columns
    if far == 2: ogive(m, a, b, x, y, w * .86, h * .92, '#3a2f2c', 1); return
    seg = 5 if far == 0 else 2; ogive(m, a, b, x, y - .15, w * 1.18, h * 1.10, '#c27b5c', seg, .04); ogive(m, a, b, x, y, w, h, '#8f4d38', seg, .07); lw = w / 3.5
    for k in (-1, 0, 1): ogive(m, a, b, x + k * w / 3.1, y, lw, h * .68, '#1f2328', 2 if far == 0 else 1, .10, .03)
    if far == 0:
        for k in (-.5, .5): bar(m, a, b, x + k * w / 1.55, y, .13, h * .68 - lw * .82 + .06, .16, '#e2d8c4'); bar(m, a, b, x + k * w / 1.55, y + h * .68 - lw * .82 - .04, .26, .16, .2, '#e9e1d0')
        bar(m, a, b, x, y - .18, w * 1.25, .18, .22, '#d9ccb1')


def merlons(m, a, b, y, n, h=1.5, d=.7, col='#a0694f', cap='#d2c4a8'):
    o, dd, nn = frame(a, b); L = float(np.hypot(*(np.array(b, float) - np.array(a, float)))); w = L / (n * 1.7)
    for i in range(n):
        c = o + dd * L * (i + .5) / n - nn * d / 2; yaw = -math.atan2(dd[1], dd[0]); m.box(c[0], y, c[1], w, h, d, col, yaw); m.box(c[0], y + h, c[1], w + .08, .12, d + .08, cap, yaw)


def loop(x0, x1, z0, z1): return [((x1, z0), (x0, z0)), ((x0, z0), (x0, z1)), ((x0, z1), (x1, z1)), ((x1, z1), (x1, z0))]      # front (−z), west, back, east: each as a wall wants it


# ------------------------------------------------------------------------------------------------------------------ the town hall
def palazzo(far):
    """The town hall: a stone ground floor of pointed arches, brick above with three-light windows, the middle a storey higher; the tower at its left hand as the square sees it (+x), pale stone at the top; the open marble chapel at the tower's foot."""
    m = M(3); st = ((2.0, .8), (4.5, 1.8), (30, 9))[far]; Z0, Z1 = -8., 10.; G = 7.6
    parts = [(-29., -11.5, 19.), (-11.5, 11.5, 25.), (11.5, 29., 19.)]      # (x from, to, its height)
    for i, (x0, x1, H) in enumerate(parts):
        for k, (a, b) in enumerate(loop(x0, x1, Z0, Z1)):
            wall(m, a, b, -6, G, 10 + i * 4 + k, TRAV, st); wall(m, a, b, G, H, 40 + i * 4 + k, BRICK, st); L = abs(a[0] - b[0]) + abs(a[1] - b[1])
            if far < 2 or k == 0: bar(m, a, b, L / 2, G - .1, L, .35, .28, '#d9ccb1'); bar(m, a, b, L / 2, H - .1, L + .5, .45, .45, '#cbb999')
            merlons(m, a, b, H + .35, max(3, round(L / (2.5 if far == 0 else 4))) if far < 2 else 3, 1.7)
            if far == 0:      # the corbel table under the battlements
                for q in range(round(L / 1.3)): bar(m, a, b, (q + .5) * L / round(L / 1.3), H - .85, .34, .8, .36, '#b98668')
            n = round(L / 5.6) if k == 0 else round(L / 6.2)
            if k in (0, 1, 3):
                for q in range(n):
                    x = (q + .5) * L / n
                    for y in ([9.2, 14.0] if H < 20 else [9.2, 14.0, 19.2]): trifora(m, a, b, x, y, 3.1, 3.7, far)
                    if k == 0: ogive(m, a, b, x, 0, 3.5, 5.6, '#efe6d2', 5 - 2 * far if far < 2 else 1, .05); ogive(m, a, b, x, 0, 2.7, 4.9, '#5a4030' if q % 2 else '#2b2a2c', 5 - 2 * far if far < 2 else 1, .09)
        m.quad((x1, H + .2, Z0), (x0, H + .2, Z0), (x0, H + .2, Z1), (x1, H + .2, Z1), '#8a6a52')
    if far < 2: m.lathe(0, 21.2, Z0 - .15, [(.84, 0), (.84, .12), (.66, .16), (.01, .2)], 14, '#b98a45', axis=(0, 0, -1), gloss=.5); [m.box(math.cos(t) * .9, 21.2 + math.sin(t) * .9 - .06, Z0 - .2, .12, .12, .1, '#d6a85a') for t in np.linspace(0, 6.283, 12, endpoint=False)]
    # the tower
    TX, TZ, W = 25.2, Z0 + 3.4, 6.9; T = 70.; t = W / 2
    for k, (a, b) in enumerate(loop(TX - t, TX + t, TZ - t, TZ + t)):
        wall(m, a, b, -6, G, 70 + k, TRAV, st); wall(m, a, b, G, T, 74 + k, BRICK, (st[0], st[1] * 1.6))
        if far < 2: [on(m, a, b, W / 2, y, .5, 1.3, DARK) for y in (24, 33, 42, 51, 60)]
        # the white stone head: corbelled out, battlements, a smaller bell stage on it
        q = 1.15; A, B = [((p[0] - TX) * (t + q) / t + TX, (p[1] - TZ) * (t + q) / t + TZ) for p in (a, b)]
        m.quad((a[0], T, a[1]), (b[0], T, b[1]), (B[0], T + 3.4, B[1]), (A[0], T + 3.4, A[1]), '#d2c6ae')
        if far == 0: [bar(m, a, b, (j + .5) * W / 5, T - .4, .5, 2.6, .55, '#e6dcc6') for j in range(5)]
        wall(m, A, B, T + 3.4, T + 9., 80 + k, ['#ddd2bb', '#d3c7ae', '#e6dcc8'], st); merlons(m, A, B, T + 9., 5, 1.6, .7, '#ddd2bb', '#e8dfcc')
        if far < 2: [ogive(m, A, B, W / 2 + q + o, T + 4.6, 1.5, 3.2, DARK, 3) for o in (-2, 2)]
        s = 2.5 / t; C, D = [((p[0] - TX) * s + TX, (p[1] - TZ) * s + TZ) for p in (a, b)]; wall(m, C, D, T + 9., T + 15.5, 90 + k, ['#ddd2bb', '#d3c7ae'], st); ogive(m, C, D, 2.5, T + 9.8, 2.2, 4.4, DARK, 3 if far < 2 else 1); merlons(m, C, D, T + 15.5, 3, 1.2, .5, '#ddd2bb', '#e8dfcc')
    e = t + 1.15; m.quad((TX + e, T + 9, TZ - e), (TX - e, T + 9, TZ - e), (TX - e, T + 9, TZ + e), (TX + e, T + 9, TZ + e), '#bfb39a')
    for x in (-1.1, 1.1): m.rod((TX + x, T + 15.5, TZ), (TX, T + 20.5, TZ), .10, .08, 4, IRON)
    m.lathe(TX, T + 16.8, TZ, [(1.15, 0), (.95, .3), (.62, 1.3), (.05, 1.9)], 10 if far < 2 else 5, '#6f6a4a', gloss=.4); m.rod((TX, T + 20.5, TZ), (TX, T + 25., TZ), .06, .03, 4, IRON)
    # the marble loggia
    CX, CZ = TX - .2, TZ - t - 2.4
    for x in (-3.3, 3.3): m.box(CX + x, -6, CZ - 1.7, 1.1, 12.8, 1.1, '#e6dcc8'); m.box(CX + x, 6.2, CZ - 1.7, 1.4, .5, 1.4, '#efe7d6')
    m.box(CX, 6.7, CZ, 8.6, 1.5, 5., '#e0d5bf'); m.box(CX, 8.2, CZ, 9.2, .35, 5.6, '#efe7d6'); m.box(CX, -6, CZ, 9.4, 6.5, 6., '#cfc3ab')
    m.box(CX, .4, CZ + .3, 7.2, 6.4, 4., '#d5c9b1'); fa, fb = (CX + 3.6, CZ - 1.7), (CX - 3.6, CZ - 1.7); [ogive(m, fa, fb, x, .6, 2.9, 5.4, '#efe7d6', 4 if far < 2 else 1, .04) for x in (1.8, 5.4)]; [ogive(m, fa, fb, x, .6, 2.3, 4.9, '#2b2624', 4 if far < 2 else 1, .08) for x in (1.8, 5.4)]
    for sx, (sa, sb) in ((1, ((CX + 3.6, CZ + 2.3), (CX + 3.6, CZ - 1.7))), (-1, ((CX - 3.6, CZ - 1.7), (CX - 3.6, CZ + 2.3)))): sa, sb = (sb, sa); ogive(m, sa, sb, 2., .6, 2.6, 5.1, '#2b2624', 4 if far < 2 else 1, .06)
    a, b = (CX + 2.75, CZ - 2.25), (CX - 2.75, CZ - 2.25); [m.box(CX + x, .5, CZ - 2., 1.2, 1.1, .3, '#e6dcc8') for x in (-2.1, 2.1)]; return m


# ------------------------------------------------------------------------------------------------------------------ the square
HUB = (-6., 20.); LOW, HIGH = 338.8, 341.1      # the drain's place (u, f), the ground there and at the shell's edge
def rim(t):      # the shell's radius in the direction t (degrees; 0 north-east along the front, 90 straight out from it)        pure
    k = np.clip((np.asarray(t, float) - 30) / 24, 0, 1); k = k * k * (3 - 2 * k); return 94 - 14 * k
RING = lambda t: 103 - 11 * np.clip((np.asarray(t, float) - 34) / 18, 0, 1) - 7 * np.clip((np.asarray(t, float) - 120) / 60, 0, 1)      # the palaces' fronts, from 16° round to 180°
def near_edge(u):      # the shell's lower side: along the town hall's foot, then nine metres clear of the road        pure
    u = np.asarray(u, float); k = np.clip((u - 18) / 14, 0, 1); return 9.2 + 17.3 * k * k * (3 - 2 * k) + .42 * np.maximum(u - 74, 0)
def level(r, t):      # the shell's own height at r from the drain        pure
    k = np.clip(np.asarray(r, float) / rim(t), 0, 1); return LOW + (HIGH - LOW) * (.62 * k + .38 * k * k)


def conca(far):
    """The shell: nine wedges of brick laid herringbone between eight lines of travertine that run together at the drain, a pale band round its edge, stone posts along it. Its own zero is the drain's level; x = u, z = −f."""
    m = M(5); R = R0(8); T0, T1 = -7., 187.; na, nr = ((264, 58), (66, 14), (18, 4))[far]; X = lambda r, t: (HUB[0] + r * math.cos(math.radians(t)), HUB[1] + r * math.sin(math.radians(t)))
    
    def at(u, f):      # a place on it, brought in from the road's side
        f = max(f, float(near_edge(u))); du, df = u - HUB[0], f - HUB[1]; return u, float(level(math.hypot(du, df), max(-7, min(187, math.degrees(math.atan2(df, du)) % 360 if df < -20 or du < 0 else math.degrees(math.atan2(df, du)))))) - LOW, -f
    P = lambda r, t: at(*X(r, t)); BR = ['#a26a54', '#99644f', '#ab755d', '#935f4b', '#a56f58', '#b28069', '#a06c58']
    m.tag = 1
    for i in range(na):
        t0, t1 = T0 + (T1 - T0) * i / na, T0 + (T1 - T0) * (i + 1) / na; mid = (t0 + t1) / 2; w = int((mid - T0) / (T1 - T0) * 9); tone = .95 + .10 * ((w * 5) % 3) / 2
        for j in range(nr):
            r0, r1 = [1.5 + (float(rim(mid)) - 1.5) * (q / nr) for q in (j, j + 1)]; c = rgb(BR[R.integers(7)]) * (tone * R.uniform(.90, 1.08)); m.quad(P(r0, t1), P(r0, t0), P(r1, t0), P(r1, t1), c)
    ns = (40, 10, 3)[far]; m.tag = 0
    for k in range(10):      # the lines
        t = T0 + (T1 - T0) * k / 9
        for j in range(ns): r0, r1 = [2 + (float(rim(t)) - 2) * q / ns for q in (j, j + 1)]; d0, d1 = [math.degrees(.38 / max(3, r)) for r in (r0, r1)]; up = lambda q: (q[0], q[1] + .025, q[2]); m.quad(up(P(r0, t + d0)), up(P(r0, t - d0)), up(P(r1, t - d1)), up(P(r1, t + d1)), rgb('#ddd1b8') * R.uniform(.92, 1.04))
    n2 = (180, 45, 12)[far]
    for i in range(n2):      # the band round it, and what runs on under the ring's paving
        t0, t1 = [T0 + (T1 - T0) * q / n2 for q in (i, i + 1)]; q = [(float(rim(t)) + d, t) for t in (t0, t1) for d in (-.55, .55)]; y = HIGH - LOW + .03; E = lambda r, t, y_=y: (lambda s: (s[0], y_, -max(s[1], float(near_edge(s[0])))))(X(r, t)); m.quad(E(*q[2]), E(*q[0]), E(*q[1]), E(*q[3]), rgb('#d9ccb1') * R.uniform(.93, 1.05)); m.quad(E(*q[3]), E(*q[1]), E(q[1][0] + .1, t0, -.9), E(q[3][0] + .1, t1, -.9), '#8f8069')
    us = np.linspace(20, 97, (27, 14, 5)[far])      # a low wall with a seat's height where the road runs past above it
    for u0, u1 in zip(us, us[1:]):
        f0, f1 = float(near_edge(u0)), float(near_edge(u1)); m.box((u0 + u1) / 2, -2.2, -(f0 + f1) / 2 + .3, math.hypot(u1 - u0, f1 - f0) + .06, 3.95, .5, '#c4b89f', math.atan2(f1 - f0, u1 - u0)); m.box((u0 + u1) / 2, 1.75, -(f0 + f1) / 2 + .3, math.hypot(u1 - u0, f1 - f0) + .08, .16, .64, '#ddd1b8', math.atan2(f1 - f0, u1 - u0))
    if far < 2:      # stone posts
        k = 0; t = 9.
        while t < 178:
            x, y, z = E(float(rim(t)) + .9, t); m.lathe(x, y - .3, z, [(.19, 0), (.17, .95), (.20, 1.0), (.17, 1.15), (.02, 1.28)], (8, 5)[far], '#cfc3ab'); t += math.degrees(3.4 / float(rim(t)))
    m.lathe(HUB[0], .02, -HUB[1], [(1.7, 0), (1.6, .05), (.6, .06), (.01, .02)], 12 if far < 2 else 6, '#cfc3ab'); return m


def front(m, a, b, H, kind, seed, far, D=11.):
    """One palace of the ring: its front from a to b (as wall() wants them), depth behind it."""
    R = R0(seed); o, d, n = frame(a, b); L = float(np.hypot(*(np.array(b, float) - np.array(a, float)))); st = ((2.4, 1.), (6, 3), (40, 30))[far]; back = lambda p: tuple(np.array(p, float) - n * D); base = [OCHRE, BRICK][kind != 'plaster']; tone = [base[seed % len(base)]] * 2 + [base[seed % len(base)]] if kind == 'plaster' else BRICK
    for i, (p, q) in enumerate(((a, b), (b, back(b)), (back(b), back(a)), (back(a), a))): wall(m, p, q, -5, H, seed * 7 + i, tone, st if i == 0 else (st[0] * 2, st[1] * 2), .95 if kind == 'plaster' else .9, 1.04)
    fl = max(3, round((H - 5.2) / 4.1)); n_ = max(2, round(L / 3.9)); trim = '#d9ccb1'
    wall(m, tuple(np.array(a) + n * .06), tuple(np.array(b) + n * .06), -.6, 4.6, seed, TRAV if seed % 3 else ['#b9a88c', '#ad9c80', '#c4b498'], st)
    for q in range(n_):
        x = (q + .5) * L / n_; door = (q + seed) % 3
        ogive(m, a, b, x, 0, 2.7, 3.9, '#efe6d2', 4 if far == 0 else 1, .10); ogive(m, a, b, x, 0, 2.2, 3.5, ('#4a3226', '#23282c', '#5c4630')[door], 4 if far == 0 else 1, .14, .25 if door == 1 else 0)
        if 0:      # an awning over a café
            o_ = o + d * x; c = ('#8e3a2c', '#c8a35a', '#3f5a44', '#e6dcc4')[(seed + q // 3) % 4]; e = [(o_ + d * s * 1.75 + n * t, y) for s, t, y in ((-1, .1, 3.5), (1, .1, 3.5), (1, 2.6, 2.75), (-1, 2.6, 2.75))]; m.quad(*[(p[0], y, p[1]) for p, y in e][::-1], c, both=True)
        for f in range(fl):
            y = 5.9 + f * (H - 6.6) / fl
            if kind == 'gothic' and f < 2: trifora(m, a, b, x, y - .2, 2.7, 3.1, far)
            else:
                h = 2.2 if f < fl - 1 else 1.5; far < 2 and on(m, a, b, x, y - .14, 1.62, h + .28, trim, .05); on(m, a, b, x, y, 1.2, h, '#2a2f34', .08, .02)
                if far == 0 and kind == 'plaster': sh = ('#4f6250', '#5a4434', '#6b7a78')[seed % 3]; [on(m, a, b, x + s * 1.02, y, .62, h, sh, .11) for s in (-1, 1)]
                if far == 0: bar(m, a, b, x, y - .18, 1.7, .14, .24, trim)
    for y in ([4.7, 9.6] if far < 2 else [4.7]): bar(m, a, b, L / 2, y, L, .22, .2, trim)
    if kind == 'gothic': bar(m, a, b, L / 2, H - .2, L + .3, .4, .4, '#cbb999'); [merlons(m, p, q, H + .2, max(3, round(L / 2.4)) if far < 2 else 3, 1.4) for p, q in ((a, b),)]; m.quad(*[(p[0], H + .1, p[1]) for p in (a, b, back(b), back(a))], '#8a6a52'); return
    # an eave on rafters, a low tiled roof
    e = 1.0; r = H + 1.9; pa, pb = np.array(a) + n * e - d * .2, np.array(b) + n * e + d * .2; qa, qb = np.array(back(a)) - n * .4 - d * .2, np.array(back(b)) - n * .4 + d * .2; ma, mb = (pa + qa) / 2, (pb + qb) / 2; v = lambda p, y: (p[0], y, p[1])
    tiles(m, v(pa, H - .1), v(pb, H - .1), v(mb, r), v(ma, r), *((7, 14), (3, 5), (1, 1))[far]); tiles(m, v(qb, H - .1), v(qa, H - .1), v(ma, r), v(mb, r), *((3, 8), (1, 2), (1, 1))[far])
    for p, q, s in ((a, back(a), ma), (back(b), b, mb)): m.add([v(p, H), v(q, H), v(s, r)], [(-d[0], 0, -d[1]) if s is ma else (d[0], 0, d[1])] * 3, rgb(tone[0]), [0, 1, 2, 0, 2, 1])
    if far < 2 and seed % 2: c = (np.array(a) + np.array(b)) / 2 - n * 4 + d * 2; m.box(c[0], H, c[1], .9, 3.1, .7, '#a9755a'); m.box(c[0], H + 3.1, c[1], 1.1, .2, .9, '#8f5a42')


def anello(half):
    """Half of the ring of palaces round the shell (0: from the way in to the fountain's middle; 1: on round to the town hall). x = u, z = −f; its zero is the ring's paving."""
    def build(far):
        m = M(6); W = [13, 17, 12, 21, 14, 18, 12, 16, 22, 13, 17, 14, 19, 12, 16, 15]; H = [19, 16.5, 21, 18, 15.5, 22, 17, 19.5, 17.5, 20.5, 16, 18.5, 21, 17, 19, 16.5]; K = ['plaster', 'gothic', 'plaster', 'gothic', 'plaster', 'plaster', 'gothic', 'plaster', 'gothic', 'plaster', 'plaster', 'gothic', 'plaster', 'plaster', 'gothic', 'plaster']
        X = lambda t: (lambda r: (HUB[0] + r * math.cos(math.radians(t)), -(HUB[1] + r * math.sin(math.radians(t)))))(float(RING(t))); t = 16.; i = 0
        while t < 176:
            e = t + math.degrees(W[i % 16] / float(RING(t))); gap = i == 6
            if (t + e) / 2 > 100 if half else (t + e) / 2 <= 100: gap or front(m, X(e), X(t), H[i % 16], K[i % 16], i + 3, far)
            if gap and ((t + e) / 2 > 100) == bool(half):      # a covered lane goes out under a palace here
                a, b = X(e), X(t); o, d, n = frame(a, b); L = float(np.hypot(*(np.array(b) - np.array(a)))); wall(m, a, b, 5.2, 18, 99, BRICK, ((2.4, 1.), (6, 3), (40, 30))[far]); [bar(m, a, b, x, -5, 3.6, 10.2, 2., '#b9a88c') for x in (1.8, L - 1.8)]; ogive(m, a, b, L / 2, 0, L - 6.6, 5.4, '#3a3430', 4, -.4); [trifora(m, a, b, L * k, 7.2, 2.8, 3.4, far) for k in (.25, .5, .75)]; bar(m, a, b, L / 2, 17.7, L, .5, .5, '#cbb999'); merlons(m, a, b, 18.1, 5, 1.4); m.quad(*[(p[0], 18., p[1]) for p in (a, b, tuple(np.array(b) - n * 10), tuple(np.array(a) - n * 10))], '#8a6a52')
            t = e + .02; i += 1
        if not half:      # the end of the old street's inner row, where the ride comes out: a palace of its own looks down the ring
            p, q = plan(*way.at(21785.6, 23.5)), plan(*way.at(21785.6, 6.5)); front(m, (p[0], -p[1]), (q[0], -q[1]), 19.5, 'gothic', 9, far, .7)
        if half:      # two palaces in line with the town hall, up to its corner
            a = X(t - .02); p = [a, (a[0] + 16, -13.), (-31.5, -11.)]; front(m, p[1], p[0], 18, 'plaster', 24, far); front(m, p[2], p[1], 20.5, 'gothic', 25, far)
        return m
    return build


def gaia(far):
    """The fountain at the top of the shell: a long white marble basin in a three-sided parapet of niches, the water level with its rim."""
    m = M(7); W, D = 10.2, 5.6; C = '#e9e1d0'; m.box(0, -1.6, 0, W + 1.2, 1.7, D + 1.2, '#cfc3ab')
    for x, z, w, d in ((0, D / 2, W, .5), (-W / 2, .3, .5, D - .6), (W / 2, .3, .5, D - .6)): m.box(x, .1, z, w, 1.65, d, C); m.box(x, 1.75, z, w + .2, .18, d + .2, '#f2ebdd')
    m.box(0, .1, -D / 2, W, .75, .4, C); m.quad((W / 2 - .2, .72, -D / 2 + .1), (-W / 2 + .2, .72, -D / 2 + .1), (-W / 2 + .2, .72, D / 2 - .2), (W / 2 - .2, .72, D / 2 - .2), '#5f979c', gloss=.9)
    if far < 2:
        for k in range(7): x = -4.2 + k * 1.4; ogive(m, (W / 2, D / 2 - .25), (-W / 2, D / 2 - .25), W / 2 - x, .8, .95, 1.2, '#b9ae98', 3, .02); m.box(x + .7, .75, D / 2 - .3, .16, .95, .14, '#f2ebdd')
        for x in (-W / 2, W / 2): m.box(x, 1.93, -D / 2 + .5, .6, .5, .6, '#f2ebdd'); m.ball(x, 2.7, -D / 2 + .5, .32, C, 8)
    for x in np.linspace(-6.4, 6.4, 9 if far < 2 else 0): m.box(x, -.2, -D / 2 - 1.5, .09, 1.0, .09, IRON)
    if far < 2: m.box(0, .72, -D / 2 - 1.5, 12.9, .05, .05, IRON)
    return m


# ------------------------------------------------------------------------------------------------------------------ the way in
def antiporto(far):
    """The outer gate over the avenue: a brick tower with one great round arch, a stone band and battlements, a length of wall at each side with an arch for people."""
    m = M(8); st = ((1.9, .8), (4, 2), (30, 30))[far]; Rr, H, D = 5.6, 17.5, 7.; seg = (14, 8, 5)[far]; X = 9.6; sp = 5.0
    for s in (-1, 1):
        z = s * D / 2; f = lambda x, y: (x, y, z)
        for q in (-1, 1):      # piers
            a, b = (q * X, z), (q * Rr, z); a, b = (a, b) if (a[0] > b[0]) == (s < 0) else (b, a); wall(m, a, b, -3, sp, 20 + s + q, BRICK, st)
        for i in range(seg):
            t0, t1 = [math.pi * k / seg for k in (i, i + 1)]; p0, p1 = (Rr * math.cos(t0), sp + Rr * math.sin(t0)), (Rr * math.cos(t1), sp + Rr * math.sin(t1)); q = [f(*p0), f(*p1), f(p1[0], 12.2), f(p0[0], 12.2)]; m.quad(*(q if s < 0 else q[::-1]), rgb(BRICK[i % 6]))
            r = Rr + .75; o0, o1 = (r * math.cos(t0), sp + r * math.sin(t0)), (r * math.cos(t1), sp + r * math.sin(t1)); q = [(*p, z + s * .12) for p in (p0, p1, o1, o0)]; m.quad(*(q if s < 0 else q[::-1]), rgb('#d9ccb1') * (1 if i % 2 else .9))
        a, b = ((X, z), (Rr, z)); [wall(m, *(((x1, z), (x0, z)) if s < 0 else ((x0, z), (x1, z))), sp, 12.2, 30 + s, BRICK, st) for x0, x1 in ((Rr, X), (-X, -Rr))]; w = ((X, z), (-X, z)) if s < 0 else ((-X, z), (X, z)); wall(m, *w, 12.2, H, 33 + s, BRICK, st)
        bar(m, *w, X, 12.1, 2 * X, .4, .3, '#d9ccb1'); bar(m, *w, X, H - .2, 2 * X + .5, .5, .5, '#cbb999'); merlons(m, *w, H + .3, 7, 1.7); on(m, *w, X, 13.2, 2.1, 2.5, '#d9ccb1', .10); on(m, *w, X, 13.45, 1.6, 2.0, '#e9e2d2', .13); on(m, *w, X, 14.45, 1.6, 1.0, '#26262a', .16)
        for q in (-5.6, 5.6): on(m, *w, X + q, 14, .5, 1.6, DARK)
    for q in (-1, 1): a, b = (q * X, q * D / 2), (q * X, -q * D / 2); wall(m, a, b, -3, H, 50 + q, BRICK, st); a, b = (q * Rr, -q * D / 2), (q * Rr, q * D / 2); wall(m, a, b, -3, sp, 60 + q, ['#94604a', '#8a5642'], st)
    for i in range(seg): t0, t1 = [math.pi * k / seg for k in (i, i + 1)]; m.quad((Rr * math.cos(t0), sp + Rr * math.sin(t0), D / 2), (Rr * math.cos(t1), sp + Rr * math.sin(t1), D / 2), (Rr * math.cos(t1), sp + Rr * math.sin(t1), -D / 2), (Rr * math.cos(t0), sp + Rr * math.sin(t0), -D / 2), rgb('#8a5a46') * (.95 + .1 * (i % 2)), both=True)
    m.quad((X, H + .2, -D / 2), (-X, H + .2, -D / 2), (-X, H + .2, D / 2), (X, H + .2, D / 2), '#8a6a52')
    for q in (-1, 1):      # the walls beside it
        x0, x1 = (X, X + 11) if q > 0 else (-X - 11, -X)
        for s in (-1, 1): z = s * .9; w = ((x1, z), (x0, z)) if s < 0 else ((x0, z), (x1, z)); wall(m, *w, -3, 8.4, 70 + q + s, BRICK, st); ogive(m, *w, 3.4 if (q > 0) == (s > 0) else 7.6, 0, 2.6, 3.9, '#d9ccb1', 4 if far < 2 else 1, .03); ogive(m, *w, 3.4 if (q > 0) == (s > 0) else 7.6, 0, 2.0, 3.4, '#33302e', 4 if far < 2 else 1, .06); merlons(m, *w, 8.4, 5, 1.2, .9)
        a, b = ((x1, .9), (x1, -.9)); wall(m, *((a, b) if q > 0 else ((x0, -.9), (x0, .9))), -3, 8.4, 75 + q, BRICK, st); m.quad((x1, 8.4, -.9), (x0, 8.4, -.9), (x0, 8.4, .9), (x1, 8.4, .9), '#b98668')
    return m


def mura(far):
    """6 m of the city's wall: tall brick on a stone foot, leaning back a little, a band under a worn parapet, putlog holes, capers in the joints."""
    m = M(9); L, H = 3.12, 8.2; R = R0(5); st = ((1.0, .5), (2.1, 1.1), (6.3, 11))[far]; nx, ny = max(1, round(2 * L / st[0])), max(1, round(H / st[1])); Z = lambda y: .62 - .42 * min(1, max(0, y) / 6.4)
    for s in (-1, 1):
        for i in range(nx):
            for j in range(-1, ny):
                y0, y1 = (-4, 0) if j < 0 else (H * j / ny, H * (j + 1) / ny); x0, x1 = -L + 2 * L * i / nx, -L + 2 * L * (i + 1) / nx; tone = TRAV if y1 < 1.3 else BRICK; m.tag = 2 if y1 < 1.3 else 1; c = (rgb(tone[0]) * .75 + rgb(tone[R.integers(4)]) * .25) * R.uniform(.94, 1.05) * (.86 if y1 < 1.3 else 1); q = [(x1, y0, s * Z(y0)), (x0, y0, s * Z(y0)), (x0, y1, s * Z(y1)), (x1, y1, s * Z(y1))]; m.quad(*(q if s < 0 else (q[1], q[0], q[3], q[2])), c)
        m.tag = 0
        if far < 2: m.box(0, 6.5, s * .26, 2 * L, .28, .22, '#cbb999')
        if far == 0:
            for x in (-2.1, 0, 2.1):
                for y in (2.4, 4.6): m.quad((x + .09, y, s * (Z(y) + .02)), (x - .09, y, s * (Z(y) + .02)), (x - .09, y + .18, s * (Z(y) + .02)), (x + .09, y + .18, s * (Z(y) + .02)), DARK, both=True)
            for k in range(5): x, y = R.uniform(-2.8, 2.8), R.uniform(3, 7.6); m.ball(x, y, s * (Z(y) + .06), R.uniform(.12, .26), ('#5f6f3a', '#6f7c44')[k % 2], 5, sy=.8)
    m.box(0, H, 0, 2 * L, .22, .62, '#b98668')
    if far < 2:
        for x in (-2.05, 0, 2.05): m.box(x, H + .2, 0, 1.15, 1.0 + .2 * math.sin(x * 9), .5, rgb('#99634b') * (1 + .05 * x), 0)
    return m


def bastione(far):
    """A low round tower of the wall: where a length of it begins, ends or turns."""
    m = M(10); seg = (20, 12, 7)[far]; R = R0(6); ys = ([-4, 0, 1.3, 3., 4.7, 6.4, 8.2, 9.8] if far < 2 else [-4, 1.3, 9.8]); rad = lambda y: 4.3 - .5 * min(1, max(0, y) / 6.4)
    for i in range(seg):
        a, b = [6.28318 * k / seg for k in (i, i + 1)]
        for y0, y1 in zip(ys, ys[1:]): m.tag = 2 if y1 <= 1.3 else 1; c = rgb((TRAV if y1 <= 1.3 else BRICK)[R.integers(2)]) * R.uniform(.94, 1.04); P = lambda t, y: (math.cos(t) * rad(y), y, math.sin(t) * rad(y)); m.quad(P(a, y0), P(a, y1), P(b, y1), P(b, y0), c)
        m.tag = 0; t = (a + b) / 2; far < 2 and i % 2 == 0 and m.box(math.cos(t) * 3.7, 9.8, math.sin(t) * 3.7, 1.5, 1.4, .6, '#99634b', -t + math.pi / 2); m.add([(0, 9.7, 0), P(a, 9.8), P(b, 9.8)], [(0, 1, 0)] * 3, rgb('#8a6a52'), [0, 2, 1])
    if far < 2: m.lathe(0, 6.5, 0, [(3.95, 0), (4.05, .1), (3.95, .28)], seg, '#cbb999')
    return m


def fonte(far):
    """The old spring below the walls: three deep pointed arches of brick over a long basin of still green water, a parapet with battlements."""
    m = M(11); X, D, H = 9.4, 7., 8.8; st = ((1.7, .8), (4, 2), (30, 30))[far]; seg = 5 if far == 0 else 2; a, b = (X, -D / 2), (-X, -D / 2)
    for k, (p, q) in enumerate(loop(-X, X, -D / 2, D / 2)): wall(m, p, q, -3, H, 80 + k, BRICK, st); bar(m, p, q, (2 * X if k in (0, 2) else D) / 2, H - .2, (2 * X if k in (0, 2) else D) + .3, .4, .35, '#cbb999'); merlons(m, p, q, H + .2, 9 if k in (0, 2) else 3, 1.3)
    for x in (3.4, X, 2 * X - 3.4): ogive(m, a, b, x, 0, 5.4, 6.9, '#d9ccb1', seg, .06); ogive(m, a, b, x, 0, 4.7, 6.4, '#4a3029', seg, .10); ogive(m, a, b, x, 0, 3.7, 5.2, '#241d1c', seg, .13)
    m.box(0, -3, -D / 2 - 2., 2 * X - 1, 3.75, 4., '#b9a88c'); m.quad((X - .9, .78, -D / 2 - 3.6), (-X + .9, .78, -D / 2 - 3.6), (-X + .9, .78, -D / 2 - .1), (X - .9, .78, -D / 2 - .1), '#4d7a68', gloss=.9); m.box(0, .7, -D / 2 - 3.85, 2 * X - 1, .22, .4, '#d9ccb1')
    m.quad((X, H + .1, -D / 2), (-X, H + .1, -D / 2), (-X, H + .1, D / 2), (X, H + .1, D / 2), '#8a6a52'); return m


# ------------------------------------------------------------------------------------------------------------------ the city from the fields, a tenth of its size
def profilo(far):
    """Siena on its ridge as the fields see it, in tenths: the tower, the striped cathedral with its dome and bell tower, the great brick church at the ridge's end, roofs stacked between. x east, z south; the tower stands at its middle."""
    m = M(12); R = R0(21); k = .1
    def block(x, z, y, w, d, h, col, roof='#a8603f', yaw=0.):
        m.box(x * k, (y - 34) * k, z * k, w * k, (h + 34) * k, d * k, col, yaw); c, s = math.cos(yaw), math.sin(yaw); T = lambda a, b, t: ((x + a * c + b * s) * k, (y + t) * k, (z - a * s + b * c) * k); W, D = w / 2 + .7, d / 2 + .7
        for q in (-1, 1): v = [T(W, q * D, h), T(-W, q * D, h), T(-W, 0, h + d * .20), T(W, 0, h + d * .20)]; m.quad(*(v if q < 0 else (v[1], v[0], v[3], v[2])), rgb(roof) * R.uniform(.85, 1.1), both=True)
        for q in (-1, 1): m.add([T(q * w / 2, -D, h), T(q * w / 2, D, h), T(q * w / 2, 0, h + d * .20)], [(q, 0, 0)] * 3, rgb(col) if isinstance(col, str) else col, [0, 1, 2, 0, 2, 1])
        for i in range(max(1, int(w / 6))):      # windows, both long sides
            for j in range(max(1, int(h / 6))):
                for q in (-1, 1): X = -w / 2 + (i + .5) * w / max(1, int(w / 6)); Y = 2.6 + j * 5.6; p = [T(X + .9, q * (d / 2 + .1), Y), T(X - .9, q * (d / 2 + .1), Y), T(X - .9, q * (d / 2 + .1), Y + 2.4), T(X + .9, q * (d / 2 + .1), Y + 2.4)]; m.quad(*(p if q < 0 else p[::-1]), '#4a3a34')
    ground = lambda x, z: 2 + 7 * math.exp(-((x + 270) / 190) ** 2 - (z / 200) ** 2) - 12 * max(0, abs(z - 20) - 120) / 200 - max(0, abs(x + 210) - 330) * .08
    for i in range(150 if far == 0 else 90):
        x, z = R.uniform(-600, 230), R.uniform(-240, 260); e = ((x + 190) / 430) ** 2 + (z / 250) ** 2
        if e > 1 or math.hypot(x, z) < 40 or math.hypot(x + 262, z - 45) < 62: continue
        w = R.uniform(18, 40); block(x, z, ground(x, z), w, R.uniform(12, 17), R.uniform(12, 24) * (1.1 - .35 * e), rgb((BRICK + OCHRE)[R.integers(13)]) * R.uniform(.88, 1.05), TILE[R.integers(4)], R.uniform(-.6, .6))
    def tower(x, z, y, w, h, col, head=None, n=1):
        for j in range(n): m.box(x * k, (y + h * j / n) * k, z * k, w * k, h / n * k, w * k, col[j % len(col)])
        if head: m.box(x * k, (y + h) * k, z * k, (w + 3.4) * k, 7 * k, (w + 3.4) * k, head); m.box(x * k, (y + h + 7) * k, z * k, w * .7 * k, 8 * k, w * .7 * k, head); m.box(x * k, (y + h + 15) * k, z * k, 1.1 * k, 8 * k, 1.1 * k, '#6a5f50')
    block(0, 12, 0, 58, 20, 24, '#a0694f'); m.box(0, 0, 0, 5.8, 2.9, 1.8, '#a0694f'); tower(8, -10, 0, 8.4, 74, ['#a0694f'], '#e4d9c2')
    # the cathedral: white, its bell tower in stripes, the dome
    X, Z, Y = -262, 45, 10; block(X, Z, Y, 88, 26, 27, '#e6dcc8', '#8f8a80'); block(X + 6, Z, Y, 26, 52, 24, '#ded3bd', '#8f8a80'); block(X - 46, Z, Y, 6, 27, 34, '#efe7d6', '#cbbfa8'); tower(X + 14, Z + 26, Y, 9.5, 62, ['#efe7d6', '#3a4240'], None, 18); m.lathe((X + 14) * k, (Y + 62) * k, (Z + 26) * k, [(6.2 * k, 0), (.01, 12 * k)], 4, '#e6dcc8')
    m.lathe((X + 10) * k, (Y + 26) * k, Z * k, [(10.5 * k, 0), (10.5 * k, 9 * k), (10. * k, 11 * k), (8.6 * k, 16 * k), (5.6 * k, 20.5 * k), (2. * k, 23 * k), (1.7 * k, 27 * k), (.01, 31 * k)], 14, '#cfc8ba')
    block(-452, -150, -4, 86, 24, 31, '#966049'); block(-420, -150, -4, 20, 44, 28, '#a0694f'); tower(-405, -166, -4, 9, 44, ['#966049']); tower(-120, -90, 2, 6.5, 42, ['#a9755a']); tower(-60, 90, 0, 7, 38, ['#9b6a50']); tower(-190, 120, 4, 6, 36, ['#a0694f']); tower(120, 60, -4, 7, 36, ['#99634b']); return m


def giardino(far):
    """3 m of a town garden's wall: a brick foot, old warm plaster, a tiled top, the garden looking over it here and there."""
    m = M(20); L, H, W = 1.66, 1.75, .19; R = R0(3)
    for s in (-1, 1): w = ((L, s * W), (-L, s * W)) if s < 0 else ((-L, s * W), (L, s * W)); wall(m, *w, -2.6, .62, 30 + s, BRICK, (1.7, 1.1) if far == 0 else (9, 9)); m.tag = 3; q = [(w[0][0], .62, s * (W - .03)), (w[1][0], .62, s * (W - .03)), (w[1][0], H, s * (W - .03)), (w[0][0], H, s * (W - .03))]; m.quad(*q, '#cda77c'); m.tag = 0
    n = 10 if far == 0 else 3
    for i in range(n):
        a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n
        for s in (-1, 1): q = [(b, H - .05, s * .33), (a, H - .05, s * .33), (a, H + .16, 0), (b, H + .16, 0)]; m.quad(*(q if s < 0 else (q[1], q[0], q[3], q[2])), rgb(TILE[i % 4]) * (1.05 if i % 2 else .92)); m.quad(*[(x, y - .05, z) for x, y, z in (q if s > 0 else (q[1], q[0], q[3], q[2]))], '#5a3426')
    for k in range(5 if far == 0 else 2): x = R.uniform(-L + .4, L - .4); m.ball(x, H + .30, .5, R.uniform(.34, .55), ('#5a6b38', '#6d7a42', '#4d5e31')[k % 3], 6, sy=.75)
    return m


def orto(far):
    """3 m of a low brick wall round a kitchen garden, terracotta pots along it."""
    m = M(21); L, H, W = 1.64, 1.12, .17
    for s in (-1, 1): wall(m, *(((L, s * W), (-L, s * W)) if s < 0 else ((-L, s * W), (L, s * W))), -2.4, H, 40 + s, BRICK, (1.7, 1.2) if far == 0 else (9, 9))
    m.box(0, H, 0, 2 * L, .10, .46, '#b98668')
    if far == 0:
        for x, c in ((-.95, '#c23a2a'), (.75, '#e8dfc8')): m.lathe(x, H + .1, 0, [(.13, 0), (.19, .30), (.21, .30), (.17, .26)], 8, '#b0633f'); m.ball(x, H + .52, 0, .24, '#5f7038', 6); [m.ball(x + .17 * math.cos(t), H + .60 + .05 * math.sin(3 * t), .17 * math.sin(t), .06, c, 4) for t in (0, 1.3, 2.6, 3.9, 5.2)]
    return m


def domenico(far):
    """The great brick church over Fontebranda: a tall plain nave under a tiled roof, a wide transept, tall pointed windows, its square bell tower with battlements. Its nave runs along x."""
    m = M(23); st = ((3., 1.4), (7, 3.5), (60, 40))[far]; seg = 4 if far == 0 else 1
    def hall(x0, x1, z0, z1, H, seed, along):
        for k, (a, b) in enumerate(loop(x0, x1, z0, z1)):
            wall(m, a, b, -14, H, seed + k, BRICK, st); L = abs(a[0] - b[0]) + abs(a[1] - b[1]); far < 2 and bar(m, a, b, L / 2, H - .4, L + .4, .5, .4, '#cbb999')
            for q in range(max(1, round(L / 9))): x = (q + .5) * L / max(1, round(L / 9)); ogive(m, a, b, x, H * .38, 2.6, H * .46, '#c27b5c', seg, .05); ogive(m, a, b, x, H * .38 + .3, 1.7, H * .42, '#25282c', seg, .09)
        e, r = 1.0, H + (z1 - z0 if along else x1 - x0) * .24; n, c = ((7, 16), (3, 6), (1, 1))[far]
        if along:
            zc = (z0 + z1) / 2; tiles(m, (x1 + e, H - .2, z0 - e), (x0 - e, H - .2, z0 - e), (x0 - e, r, zc), (x1 + e, r, zc), n, c); tiles(m, (x0 - e, H - .2, z1 + e), (x1 + e, H - .2, z1 + e), (x1 + e, r, zc), (x0 - e, r, zc), n, c); m.tag = 1
            for x, s in ((x0, -1), (x1, 1)): m.add([(x, H, z0), (x, H, z1), (x, r - .2, zc)], [(s, 0, 0)] * 3, rgb(BRICK[0]), [0, 1, 2, 0, 2, 1])
        else:
            xc = (x0 + x1) / 2; tiles(m, (x0 - e, H - .2, z0 - e), (x0 - e, H - .2, z1 + e), (xc, r, z1 + e), (xc, r, z0 - e), n, c); tiles(m, (x1 + e, H - .2, z1 + e), (x1 + e, H - .2, z0 - e), (xc, r, z0 - e), (xc, r, z1 + e), n, c); m.tag = 1
            for z, s in ((z0, -1), (z1, 1)): m.add([(x0, H, z), (x1, H, z), (xc, r - .2, z)], [(0, 0, s)] * 3, rgb(BRICK[0]), [0, 1, 2, 0, 2, 1])
        m.tag = 0
    hall(-40, 24, -11, 11, 23, 100, True); hall(14, 32, -26, 26, 22, 110, False); X, Z, t = 8., -15.5, 4.2
    for k, (a, b) in enumerate(loop(X - t, X + t, Z - t, Z + t)): wall(m, a, b, -14, 38, 120 + k, BRICK, st); ogive(m, a, b, t, 29, 2.6, 6.4, '#25282c', seg, .07); bar(m, a, b, t, 37.6, 2 * t + .5, .5, .5, '#cbb999'); merlons(m, a, b, 38.1, 4, 1.6)
    m.quad((X + t, 38, Z - t), (X - t, 38, Z - t), (X - t, 38, Z + t), (X + t, 38, Z + t), '#8a6a52'); return m


def ombrellone(far):
    """A café's square parasol, cream, over a round table and four chairs."""
    m = M(22); k = (8, 5, 4)[far]; m.rod((0, 0, 0), (0, 2.9, 0), .035, .03, 5, '#7a5a3c'); C = [(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)]
    for i in range(4): (x0, z0), (x1, z1) = C[i], C[(i + 1) % 4]; c = rgb('#efe4cc') * (1 if i % 2 else .94); m.quad((x0, 2.35, z0), (x1, 2.35, z1), (0, 2.95, 0), (0, 2.95, 0), c, both=True) if 0 else m.add([(x0, 2.35, z0), (0, 2.95, 0), (x1, 2.35, z1)] * 2, [((x0 + x1) / 3, .8, (z0 + z1) / 3)] * 3 + [(0, -1, 0)] * 3, c, [0, 1, 2, 3, 5, 4]); m.quad((x0, 2.12, z0), (x1, 2.12, z1), (x1, 2.35, z1), (x0, 2.35, z0), c * .92, both=True)
    m.lathe(0, .70, 0, [(.001, .04), (.48, .04), (.48, 0), (.001, 0)][::-1], k, '#e9e2d2')
    if far < 2:
        for t in (.8, 2.4, 3.9, 5.5): x, z = math.cos(t) * .85, math.sin(t) * .85; m.box(x, .42, z, .42, .05, .42, '#6b4a30', -t); m.box(math.cos(t) * 1.05, .45, math.sin(t) * 1.05, .05, .46, .40, '#6b4a30', -t); [m.box(x + dx, 0, z + dz, .035, .43, .035, '#4a3424') for dx, dz in ((-.16, -.16), (.16, -.16), (.16, .16), (-.16, .16))] if far == 0 else None
    return m


# ------------------------------------------------------------------------------------------------------------------ small finds
def lepre(far):      # a hare sitting up at the edge of the wheat, a third over life size
    m = M(13); k = (10, 7, 5)[far]; F, B = '#b08c5c', '#e0cda4'
    m.lathe(0, 0, 0, [(.02, -.02), (.17, .06), (.19, .20), (.14, .40), (.09, .52), (.02, .56)], k, F); m.ball(0, .60, -.06, .105, F, k, sy=.95); m.ball(0, .57, -.15, .055, B, 6); m.ball(0, .17, -.13, .11, B, 6); m.ball(0, .08, .2, .055, '#ece4d2', 6)
    for s in (-1, 1): m.lathe(s * .045, .67, -.02, [(.018, 0), (.038, .12), (.03, .24), (.002, .32)], 5, F, axis=(s * .16, 1, .12)); m.ball(s * .11, .06, -.05, .085, F, 6, sy=.7); m.rod((s * .06, .30, -.13), (s * .06, .02, -.19), .025, .02, 5, F); m.ball(s * .075, .625, -.12, .018, '#1b1512', 5)
    return m


def bucato(far):      # washing on a line between two poles
    m = M(14)
    for x in (-3.4, 3.4): m.rod((x, -.5, 0), (x, 2.3, 0), .05, .04, 6, '#7a624a'); m.box(x, 2.1, 0, .08, .08, .9, '#7a624a')
    for z in (-.35, .35):
        P = [(-3.4 + 6.8 * i / 12, 2.13 - .22 * math.sin(math.pi * i / 12), z) for i in range(13)]; [m.rod(P[i], P[i + 1], .008, .008, 3, '#d9d2c4') for i in range(12)] if far < 2 else None
        R = R0(int(z * 10) + 9); x = -3.0
        while x < 2.8:
            w, h = R.uniform(.5, 1.35), R.uniform(.6, 1.5); y = 2.13 - .22 * math.sin(math.pi * (x + w / 2 + 3.4) / 6.8); c = ('#fbf8f0', '#f7f2e6', '#5f8fc0', '#d8503a', '#f0c860', '#fdfaf4')[R.integers(6)]; sway = R.uniform(-.16, .16); m.quad((x + w, y - h, z + sway), (x, y - h, z + sway * .5), (x, y, z), (x + w, y, z), c, both=True); x += w + R.uniform(.12, .3)
    return m


KIT = {'si_palazzo': palazzo, 'si_conca': conca, 'si_anello0': anello(0), 'si_anello1': anello(1), 'si_gaia': gaia, 'si_porta': antiporto, 'si_mura_muretto': mura, 'si_bastione_tower': bastione, 'si_fonte': fonte, 'si_profilo_fah': profilo, 'si_lepre': lepre, 'si_bucato': bucato, 'si_giardino_muretto': giardino, 'si_orto_muretto': orto, 'si_ombrellone': ombrellone, 'si_domenico_tower': domenico}
LEVELS = {'si_profilo_fah': ((0, ''),), 'si_lepre': ((0, ''),), 'si_bucato': ((0, ''),), 'si_mura_muretto': ((0, ''), (1, '-lod1')), 'si_conca': ((0, ''), (1, '-lod1'), (2, '-lod2')), 'si_giardino_muretto': ((0, ''), (1, '-lod1')), 'si_orto_muretto': ((0, ''), (1, '-lod1'))}

if __name__ == '__main__':
    A = {k + tail: pack(f(l)) for k, f in KIT.items() for l, tail in LEVELS.get(k, ((0, ''), (1, '-lod1'), (2, '-lod2')))}
    p = os.path.join(ROOT, 'models', 'siena', 'siena.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': SCALE, 'note': 'Siena: the town hall and its square, the outer gate, the city wall, the spring, the skyline from the fields — tools/siena/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: v['triangles'] for k, v in A.items()})
