#!/usr/bin/env python3
"""[silverton treatment, 23 Dec 2026] Silverton's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z), three levels each:
the sandstone figures on their hill (our own shapes), the smelter's stack and roofless engine house, a woolshed, the veranda shops, the tramway's engine, tender, wagons and halt, a painted old car, a milk-can letter box.
  python3 tools/silverton/kit.py      → models/silverton/outback.json"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M as Base, rgb as _rgb
rgb = lambda c: _rgb(c) if isinstance(c, str) else np.asarray(c, float)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SCALE = 50
IRON, RUST, STONE, SAND, TIN, WOOD, DARK, CREAM, GLASS = '#26282a', '#7c4630', '#b58a62', '#c98b58', '#a9aeab', '#7d6650', '#2b2320', '#e6d8ba', '#33404a'


class M(Base):
    def wall(s, a, b, y0, y1, col, t=.4, holes=(), joint=None, seed=0):
        """A wall from a to b (x, z), its openings [(from, to, foot, head, arch 0/1)] along it, both faces and the reveals; laid in courses of stone where joint is a colour's spread."""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; n = np.array([u[1], -u[0]]); P = lambda q, y, k: (a[0] + u[0] * q + n[0] * k, y, a[1] + u[1] * q + n[1] * k); R = np.random.default_rng(seed + 5)
        tone = lambda: rgb(col) * (1 + (joint or 0) * R.uniform(-1, 1)); xs = sorted({0, L, *[h[0] for h in holes], *[h[1] for h in holes]}); step = 1.0 if joint and s.l == 0 else 2.2 if joint and s.l == 1 else 99; xs = sorted({*xs, *[x for x in np.arange(step, L - .3, step) if all(abs(x - q) > .3 for q in xs)]}); ys = sorted({y0, y1, *[h[2] for h in holes], *[h[3] for h in holes]}); st2 = .62 if joint and s.l == 0 else 1.3 if joint and s.l == 1 else 99; ys = sorted({*ys, *[y for y in np.arange(y0 + st2, y1 - .2, st2) if all(abs(y - q) > .2 for q in ys)]})
        for x0, x1 in zip(xs, xs[1:]):
            for q0, q1 in zip(ys, ys[1:]):
                if any(h[0] - .01 <= x0 and x1 <= h[1] + .01 and h[2] - .01 <= q0 and q1 <= h[3] + .01 for h in holes): continue
                c = tone(); s.quad(P(x0, q0, t / 2), P(x0, q1, t / 2), P(x1, q1, t / 2), P(x1, q0, t / 2), c); s.quad(P(x1, q0, -t / 2), P(x1, q1, -t / 2), P(x0, q1, -t / 2), P(x0, q0, -t / 2), c * .92)
        dark = rgb(col) * .72
        for h in holes: s.quad(P(h[0], h[2], t / 2), P(h[0], h[3], t / 2), P(h[0], h[3], -t / 2), P(h[0], h[2], -t / 2), dark, both=True); s.quad(P(h[1], h[2], -t / 2), P(h[1], h[3], -t / 2), P(h[1], h[3], t / 2), P(h[1], h[2], t / 2), dark, both=True); s.quad(P(h[0], h[3], t / 2), P(h[1], h[3], t / 2), P(h[1], h[3], -t / 2), P(h[0], h[3], -t / 2), dark, both=True)
        s.quad(P(0, y1, t / 2), P(0, y1, -t / 2), P(L, y1, -t / 2), P(L, y1, t / 2), rgb(col) * 1.06, both=True)
        for q in (0, L): s.quad(P(q, y0, -t / 2), P(q, y1, -t / 2), P(q, y1, t / 2), P(q, y0, t / 2), rgb(col) * .95, both=True)
    def roof(s, x0, x1, z0, z1, y0, y1, col, ribs=.76):
        """One sloping sheet of corrugated iron from z0 at y0 to z1 at y1: bands of two tones."""
        n = max(1, int((x1 - x0) / ribs)) if s.l == 0 else max(1, int((x1 - x0) / 3)) if s.l == 1 else 1
        for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; s.quad((a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1), rgb(col) * (.92 + .12 * (i % 2) + .03 * math.sin(i * 7)), both=True)
    def solid(s, f, nu, nv, col, var=.06, seed=0, band=0):
        """A closed smooth body: f(u 0–1 round, v 0–1 foot to top) → (x, y, z); strata in its colour by height."""
        nu, nv = (nu, nv) if s.l == 0 else (max(6, nu // 2), max(4, nv // 2)) if s.l == 1 else (max(5, nu // 4), max(3, nv // 4)); g = np.array([[f(i / nu, j / nv) for i in range(nu)] for j in range(nv + 1)], float)
        du = np.roll(g, -1, 1) - np.roll(g, 1, 1); dv = np.gradient(g, axis=0); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; mid = g.mean((0, 1)); n *= np.sign(((g - g.mean(1, keepdims=True)) * n).sum()) or 1
        c = rgb(col)[None, None] * (1 + var * (np.sin(g[..., 1:2] * 3.1 + np.sin(g[..., 0:1] * .8 + seed) * .9) * .6 + .4 * np.sin(g[..., 1:2] * 9.7 + seed))) * (.80 + .24 * np.clip((g[..., 1:2] - g[..., 1].min()) / 1.4, 0, 1)); k = []
        for j in range(nv):
            for i in range(nu): a, b, d, e = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu; k += [a, d, b, b, d, e]
        # (the winding follows the normals)
        V, N = g.reshape(-1, 3), n.reshape(-1, 3); A = np.array(k).reshape(-1, 3); w = (np.cross(V[A[:, 1]] - V[A[:, 0]], V[A[:, 2]] - V[A[:, 0]]) * N[A].mean(1)).sum(1) < 0; A[w] = A[w][:, ::-1]; s.add(V, N, c.reshape(-1, 3), list(A.reshape(-1)))
        for v, y in ((0, -1), (nv, 1)):      # (its ends closed)
            p = g[v].mean(0); q = len(g[v]); vs = np.concatenate([[p], g[v]]); s.add(vs, [(0, y, 0)] * (q + 1), rgb(col) * (.8 if y < 0 else 1.04), [t for i in range(q) for t in ((0, (i + 1) % q + 1, i + 1) if y > 0 else (0, i + 1, (i + 1) % q + 1))])
    def out(s):
        V, N, C, I = np.array(s.V)[s.I], np.array(s.N, float)[s.I], np.array(s.C)[s.I], s.I; A = np.cross(V[1::3] - V[::3], V[2::3] - V[::3]); ok = np.repeat(np.linalg.norm(A, axis=1) > 1e-7, 3); V, N, C = V[ok], N[ok], C[ok]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode()
        return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(C), np.uint8), 'triangles': len(V) // 3}


circ = lambda u, a, b, p=2.0: (np.sign(math.cos(u * 6.28318)) * a * abs(math.cos(u * 6.28318)) ** (2 / p), np.sign(math.sin(u * 6.28318)) * b * abs(math.sin(u * 6.28318)) ** (2 / p))
def plinth(m, r=1.5): m.solid(lambda u, v: (lambda c: (c[0] * (1 - .12 * v), -1.2 + 1.7 * v, c[1] * (1 - .12 * v)))(circ(u, r, r * .8, 3)), 20, 4, '#a5714a', seed=3)
# ------------------------------------------------------------------------------------------------ the sculptures' hill (our own figures; nobody's work copied)
def fig_ring(m):      # a standing disc with the sun's own hole through it
    plinth(m, 1.7); m.solid(lambda u, v: (lambda a, c: ((3.1 + c[0]) * math.cos(a), 5.0 + (3.1 + c[0]) * math.sin(a) + .45 * math.cos(a) ** 2, c[1] * (1.15 - .25 * math.sin(a))))(v * 6.28318 - 1.5708, circ(u, 1.75 + .35 * math.sin(v * 6.28318 - 2.2), .5, 3.2)), 20, 44, SAND, seed=1)
def fig_sail(m):      # two leaning blades, one behind the other
    plinth(m, 2.1)
    for q, H, x in ((1, 8.2, -.7), (-1, 6.2, .9)): m.solid(lambda u, v, q=q, H=H, x=x: (lambda c: (x + c[0] * (1 - v ** 1.7 * .93) + q * 1.5 * v * v, .2 + H * v, c[1] * (1 - .55 * v) + q * .35))(circ(u, 1.25, .42, 2.6)), 22, 18, '#c07f50', seed=2)
def fig_stack(m):      # rounded stones, one on another, each turned a little
    plinth(m, 1.6); y = .3
    for i, (r, h) in enumerate(((1.55, 1.7), (1.25, 1.5), (1.4, 1.2), (.95, 1.5), (.62, 1.1))): m.solid(lambda u, v, y=y, r=r, h=h, i=i: (lambda k, c: (c[0] * k + .16 * math.sin(i * 2.1), y + h * v, c[1] * k + .14 * math.cos(i * 1.7)))(math.sin(math.pi * (.10 + .80 * v)) ** .55, circ(u + i * .07, r, r * .86, 2.5)), 22, 9, ('#c98b58', '#b5764a', '#d39a66')[i % 3], seed=i); y += h * .93
def fig_twist(m):      # a square pillar that turns as it climbs, a hollow in its head
    plinth(m, 1.4); m.solid(lambda u, v: (lambda c, a, k: ((c[0] * math.cos(a) - c[1] * math.sin(a)) * k, .3 + 8.6 * v, (c[0] * math.sin(a) + c[1] * math.cos(a)) * k))(circ(u, 1.0, 1.0, 5), v * 1.9, 1 - .34 * math.sin(v * 3.1416) + .16 * v), 28, 26, '#bd7c4d', seed=5)
def fig_wave(m):      # a long low wave about to break
    m.solid(lambda u, v: (lambda c: (-5.2 + 10.4 * v, .1 + max(-.9, c[1] * (1.1 + 1.9 * v ** 1.5) + 1.2 + 1.5 * v), c[0] * (1 - .25 * v) - 1.3 * v * v * max(0, c[1])))(circ(u, 1.1, .95, 2.4)), 20, 26, '#c4814f', seed=6)
def fig_wing(m):      # two upright wings about a gap that holds the sky
    plinth(m, 2.3)
    for q in (-1, 1): m.solid(lambda u, v, q=q: (lambda c: (q * (1.05 + 1.15 * math.sin(v * 2.5)) + c[0] * (1 - .6 * v), .2 + 7.4 * v, c[1] * (1 - .35 * v)))(circ(u, .62, .55, 2.8)), 18, 18, '#cd9060', seed=7 + q)
# ------------------------------------------------------------------------------------------------ the old mine
def stack(m):      # the smelter's chimney: a stone foot, a tall brick shaft, an iron band, a corbelled head
    m.wall((-2.3, -2.3), (2.3, -2.3), -2, 4.6, STONE, .5, [(1.6, 3.0, -.2, 2.4)], .09, 1); m.wall((2.3, -2.3), (2.3, 2.3), -2, 4.6, STONE, .5, (), .09, 2); m.wall((2.3, 2.3), (-2.3, 2.3), -2, 4.6, STONE, .5, (), .09, 3); m.wall((-2.3, 2.3), (-2.3, -2.3), -2, 4.6, STONE, .5, (), .09, 4); m.box(0, 4.6, 0, 5.2, .35, 5.2, '#a57c56')
    seg = (20, 12, 7)[m.l]; prof = [(1.95, 0, '#9c5a40')]; n = (26, 9, 3)[m.l]
    for i in range(1, n + 1): v = i / n; prof.append((1.95 - .85 * v, 21 * v, ('#9c5a40', '#8d4e37', '#a8664a')[i % 3]))
    prof += [(1.45, 21.3, '#8d4e37'), (1.5, 22.3, '#a8664a'), (1.2, 22.4, '#6d3a2a'), (.8, 22.4, '#1d1614'), (.75, 21.2, '#1d1614')]; m.lathe(0, 4.9, 0, prof, seg, '#9c5a40')
    if m.l < 2:
        for y in (9, 14, 19): m.lathe(0, 4.9 + y, 0, [(2.0 - .85 * y / 21, 0), (2.02 - .85 * y / 21, .16)], seg, IRON)
def engine_house(m):      # its roof long gone: gables, arched windows open to the sky, a fallen corner
    W, D, H = 13, 8.5, 5.2; h = lambda *q: [(x, x + 1.5, 1.3, 3.9) for x in q]
    m.wall((-W / 2, -D / 2), (W / 2, -D / 2), -1.5, H, STONE, .6, [*h(1.5, 9.8), (5.6, 7.5, -.2, 3.4)], .11, 11); m.wall((W / 2, -D / 2), (W / 2, D / 2), -1.5, H, STONE, .6, h(3.4), .11, 12); m.wall((W / 2, D / 2), (-W / 2 + 3, D / 2), -1.5, H * .86, STONE, .6, h(1.6, 5.2), .11, 13); m.wall((-W / 2, D / 2), (-W / 2, -D / 2), -1.5, H, STONE, .6, h(3.4), .11, 14)
    for x in (-W / 2, W / 2):      # the gables, in steps
        for i in range((6, 3, 2)[m.l]): n = (6, 3, 2)[m.l]; k = 1 - (i + .5) / n; m.box(x, H + i * 3.0 / n, 0, .6, 3.0 / n, D * k, rgb(STONE) * (.93 + .12 * ((i * 7) % 3) / 2))
    if m.l < 2:
        for x, z, r in ((-4.6, 4.6, .55), (-5.6, 5.4, .4), (-3.6, 5.5, .35), (-5.2, 3.6, .45), (3.2, -6, .4), (4.1, -5.6, .3)): m.box(x, -.3, z, r * 2, r * 1.5, r * 1.6, rgb(STONE) * .9, yaw=x * 1.3)
        m.lathe(2.2, .2, 0, [(1.5, -.2), (1.75, -.2), (1.75, .2), (1.5, .2), (1.5, -.2)], 18 if m.l == 0 else 10, RUST, axis=(0, 0, 1)); m.box(2.2, -.4, 0, 1.6, .9, 1.2, '#8d7156')
def headgear(m):      # a timber headframe over its shaft, a wheel in its head, an ore bin beside
    T = '#6e5644'; H = 13.5
    for x in (-1, 1):
        for z in (-1, 1): m.rod((x * 2.6, -1.2, z * 2.2), (x * .9, H, z * .8), .2, .16, 6 if m.l == 0 else 4, T)
        m.rod((x * 1.0, H, .6), (x * 1.9, -1.2, 8.6), .2, .2, 6 if m.l == 0 else 4, T)
    for y, k in ((3.2, .79), (6.6, .56), (10, .35)):
        a, b = 2.6 * k + .9 * (1 - k), 2.2 * k + .8 * (1 - k)
        for z in (-1, 1): m.box(0, y, z * b, a * 2 + .3, .22, .2, T); m.box(a * z, y, 0, .2, .22, b * 2 + .3, T)
        if m.l < 2: m.rod((-a, y, -b), (a * .8, y + 3.2, -b * .8), .08, .08, 4, T); m.rod((a, y, b), (-a * .8, y + 3.2, b * .8), .08, .08, 4, T)
    m.box(0, H, 0, 3.2, .25, 2.8, T)
    for x in (-.5, .5): m.lathe(x, H + 1.35, 0, [(1.0, -.08), (1.2, -.08), (1.2, .08), (1.0, .08), (1.0, -.08)], (20, 12, 7)[m.l], IRON, axis=(1, 0, 0))
    if m.l < 2:
        for a in range(4): m.rod((-.5, H + 1.35 - math.cos(a * .785) * 1.1, -math.sin(a * .785) * 1.1), (-.5, H + 1.35 + math.cos(a * .785) * 1.1, math.sin(a * .785) * 1.1), .04, .04, 4, IRON)
    m.box(4.6, 2.4, 0, 3.0, 2.6, 3.0, '#7d6650')
    for x in (3.3, 5.9):
        for z in (-1.3, 1.3): m.box(x, -1.2, z, .25, 3.7, .25, T)
def orecart(m):
    for z in (-.7, .7): m.box(0, 0, z, 2.6, .08, .08, IRON); m.lathe(-.5, .3, z * .8, [(.01, -.05), (.26, -.05), (.26, .05), (.01, .05)], 8, IRON, axis=(0, 0, 1)); m.lathe(.5, .3, z * .8, [(.01, -.05), (.26, -.05), (.26, .05), (.01, .05)], 8, IRON, axis=(0, 0, 1))
    m.box(0, .4, 0, 1.7, .9, 1.1, RUST); m.box(0, 1.3, 0, 1.5, .18, .9, '#5a5552')
# ------------------------------------------------------------------------------------------------ the sheep station
def woolshed(m):      # long and low on stumps, iron all over, the ramp the sheep go up, a clerestory for light
    W, D = 26, 13; c = '#a5a49b'
    m.wall((-W / 2, -D / 2), (W / 2, -D / 2), .9, 4.4, c, .2, [(2.2, 5.0, 1.0, 3.7), (12, 14.4, 1.0, 3.6), (17, 18.4, 2.2, 3.4), (21, 22.4, 2.2, 3.4)]); m.wall((W / 2, -D / 2), (W / 2, D / 2), .9, 4.4, c, .2, [(5, 8, 1, 3.6)]); m.wall((W / 2, D / 2), (-W / 2, D / 2), .9, 4.4, c, .2); m.wall((-W / 2, D / 2), (-W / 2, -D / 2), .9, 4.4, c, .2)
    m.quad((-W / 2, 1, -D / 2 + .3), (-W / 2, 1, D / 2), (W / 2, 1, D / 2), (W / 2, 1, -D / 2 + .3), '#4a3a2e', both=True); m.quad((-W / 2 + .2, 1, .3), (W / 2 - .2, 1, .3), (W / 2 - .2, 4.4, .3), (-W / 2 + .2, 4.4, .3), '#2b2320', both=True)
    for sx in (-1, 1): m.quad((sx * W / 2, 4.4, -D / 2), (sx * W / 2, 4.4, D / 2), (sx * W / 2, 6.6, 1.4), (sx * W / 2, 6.6, -1.4), c, both=True); m.quad((sx * W / 2, 7.2, -1.4), (sx * W / 2, 6.6, -1.4), (sx * W / 2, 6.6, 1.4), (sx * W / 2, 7.2, 1.4), c, both=True)
    m.roof(-W / 2 - .5, W / 2 + .5, -D / 2 - .7, -1.4, 4.2, 6.6, '#9a6a50'); m.roof(-W / 2 - .5, W / 2 + .5, D / 2 + .7, 1.4, 4.2, 6.6, '#a08a78'); m.quad((-W / 2, 6.6, -1.4), (W / 2, 6.6, -1.4), (W / 2, 7.3, -1.4), (-W / 2, 7.3, -1.4), '#e9c98a', .3, both=True); m.roof(-W / 2 - .3, W / 2 + .3, -1.8, 0, 7.2, 8.0, '#a9a39a'); m.roof(-W / 2 - .3, W / 2 + .3, 1.8, 0, 7.2, 8.0, '#8d6650')
    for x in np.arange(-W / 2 + .3, W / 2, 2.8 if m.l == 0 else 6.4):
        for z in (-D / 2 + .3, 0, D / 2 - .3) if m.l < 2 else (): m.box(x, -1.2, z, .35, 2.1, .35, WOOD)
    m.quad((-10.8, 1, -D / 2), (-8, 1, -D / 2), (-8, -.2, -D / 2 - 5), (-10.8, -.2, -D / 2 - 5), '#8a7258', both=True)
    if m.l < 2:
        for x in (-10.8, -8):
            for k in range(4): z = -D / 2 - 1.5 * k; m.box(x, -.3, z - .1, .1, 2.2 - .36 * k + .1, .1, WOOD)
            m.rod((x, 1.9, -D / 2), (x, .7, -D / 2 - 5), .05, .05, 4, WOOD)
        for y in (0, 1.7): m.lathe(W / 2 + 2.6, y, -3, [(1.35, -.6 if y == 0 else 0), (1.35, 1.7)], 16 if m.l == 0 else 8, '#b0b3ae')
        m.lathe(W / 2 + 2.6, 3.4, -3, [(1.4, 0), (.05, .5)], 16 if m.l == 0 else 8, '#9a6a50')
def yards(m):      # split-rail pens, 24 × 12 m, a race and a gate
    T = '#8c7760'
    def rail(a, b):
        n = max(1, round(math.dist(a, b) / 3)); 
        for i in range(n + 1): x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; m.box(x, -.5, z, .16, 1.9, .16, T, yaw=i)
        for y in (.35, .75, 1.15) if m.l < 2 else (.75, 1.15): m.rod((a[0], y, a[1]), (b[0], y, b[1]), .05, .05, 4, '#9a8670')
    for a, b in (((-12, -6), (12, -6)), ((12, -6), (12, 6)), ((12, 6), (-12, 6)), ((-12, 6), (-12, -6)), ((-3, -6), (-3, 6)), ((4, -6), (4, 2)), ((4, 2), (12, 2))): rail(a, b)
# ------------------------------------------------------------------------------------------------ the towns
def shop(k):      # a main-street shop: a stone front under a stepped parapet, a deep iron veranda on turned posts over the footpath
    def f(m):
        W, D, H = (13, 11, 10.5)[k], 11, (5.4, 6.0, 5.2)[k]; col, tr, rf, bl = (('#b98a66', '#f2e8d0', '#8f4434', '#2f5a52'), ('#d8c7a0', '#6a3328', '#9aa09c', '#7a3428'), ('#9c6650', '#efe4cc', '#5f7a72', '#2c4660'))[k]
        o = [(W * .08, W * .38, .5, 2.7), (W * .44, W * .56, -.1, 2.6), (W * .62, W * .92, .5, 2.7)]; m.wall((-W / 2, -D / 2), (W / 2, -D / 2), -1, H, col, .35, o, .07, k)
        for a, b, y0, y1 in o: m.quad((-W / 2 + a, y0, -D / 2 + .2), (-W / 2 + b, y0, -D / 2 + .2), (-W / 2 + b, y1, -D / 2 + .2), (-W / 2 + a, y1, -D / 2 + .2), '#f0c27a' if a != W * .44 else bl, .5 if a != W * .44 else 0, both=True)
        for q in ((W / 2, -D / 2, W / 2, D / 2), (W / 2, D / 2, -W / 2, D / 2), (-W / 2, D / 2, -W / 2, -D / 2)): m.wall(q[:2], q[2:], -1, H - 1.4, rgb(col) * .9, .3, (), .07, k + 3)
        m.roof(-W / 2 + .1, W / 2 - .1, -D / 2 + .2, D / 2, H - .9, H - 1.7, rf)
        for y, d in ((H, .5), (H - .55, .42)): m.box(0, y, -D / 2, W + .2, .16, d, tr)
        p = W * (.42, .3, .5)[k]; m.box(0, H + .1, -D / 2, p, .9, .34, col); m.box(0, H + 1.0, -D / 2, p + .2, .14, .46, tr); m.box(0, H - .42, -D / 2 - .22, W * .5, .36, .06, tr)
        if k == 1: m.box(0, H + 1.1, -D / 2, p * .5, .6, .34, col); m.box(0, H + 1.7, -D / 2, p * .5 + .2, .12, .46, tr)
        z0, z1 = -D / 2 - 3.3, -D / 2 - .15; m.roof(-W / 2, W / 2, z0, z1, 2.95, 3.65, rf); m.box(0, 2.72, z0, W, .28, .08, tr)
        if m.l < 2:
            for i in range(5): x = -W / 2 + .2 + (W - .4) * i / 4; m.box(x, -.4, z0 + .05, .13, 3.2, .13, tr); m.quad((x - .55, 2.72, z0 + .05), (x + .55, 2.72, z0 + .05), (x + .1, 2.25, z0 + .05), (x - .1, 2.25, z0 + .05), tr, both=True)
            m.box(-W * .27, 0, -D / 2 - .5, 1.7, .45, .4, WOOD)
        for x in (-W / 2 + .8, W / 2 - .8): m.box(x, H - 1.6, D / 2 - 1.2, .7, 2.0, .7, '#8d4e37')
        m.quad((-W / 2, .02, z0 - .2), (-W / 2, .02, z1 + .2), (W / 2, .02, z1 + .2), (W / 2, .02, z0 - .2), '#a89a88', both=True); m.box(0, -.7, z0 - .1, W, .74, .25, '#9a8c7a')
    return f
def artcar(m):      # a round old car long past driving, painted with a sunset by whoever drinks here
    P = [(-2.0, .55, .50), (-1.95, .85, .62), (-1.2, 1.02, .74), (-.75, 1.5, .70), (.35, 1.58, .70), (1.1, 1.12, .78), (1.9, .92, .66), (2.05, .55, .5)]; bands = ['#4a2f6a', '#8a3a72', '#d2553c', '#f0913a', '#f6c552', '#f0913a', '#d2553c']
    for i, ((z0, y0, w0), (z1, y1, w1)) in enumerate(zip(P, P[1:])):
        c = bands[i]; m.quad((-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1), c if i not in (2, 4) else GLASS, both=True)
        for q in (-1, 1): m.quad((q * w0, .38, z0), (q * w0 * 1.06, y0 * .72, z0), (q * w1 * 1.06, y1 * .72, z1), (q * w1, .38, z1), c, both=True); m.quad((q * w0 * 1.06, y0 * .72, z0), (q * w0, y0, z0), (q * w1, y1, z1), (q * w1 * 1.06, y1 * .72, z1), GLASS if i == 3 else c, both=True)
    for q in (-1, 1):
        for z in (-1.25, 1.25): m.lathe(q * .74, .34, z, [(.01, -.1), (.34, -.1), (.34, .1), (.01, .1)], (12, 8, 5)[m.l], '#1d1d1f', axis=(1, 0, 0)); m.solid(lambda u, v, q=q, z=z: (q * .74 + (v - .5) * .34, .42 + .42 * max(0, math.sin(u * 6.283)) - .05, z + .52 * math.cos(u * 6.283)), 12, 2, '#f6c552')
        m.ball(q * .5, .78, -1.98, .13, '#fff2cc', 8, .5)
    if m.l == 0:
        for x, z in ((-.25, -1.5), (.2, -1.35), (.05, -1.7)): m.ball(x, .97, z, .07, '#fff2cc', 6)
def letterbox(m):      # a milk can on a post at the end of a track, thirty kilometres from the post office
    m.box(0, -.5, 0, .16, 1.5, .16, WOOD); m.box(0, .96, 0, .5, .06, .3, WOOD); m.lathe(0, 1.24, -.42, [(.01, 0), (.24, 0), (.24, .62), (.14, .74), (.14, .84), (.19, .86), (.19, .92), (.01, .92)], (14, 9, 6)[m.l], '#b7bab5', axis=(0, 0, 1)); m.box(.27, 1.2, .1, .03, .3, .03, '#b3202a'); m.box(.27, 1.42, .02, .03, .12, .2, '#b3202a')
def wallstone(m):      # 6 m of the look-out's low wall, dry-laid
    m.wall((-3, 0), (3, 0), -.8, .85, '#a5683f', .55, (), .16, 31)
    if m.l < 2:
        for i in range(7): m.box(-2.55 + i * .85, .85, 0, .8, .16, .62, rgb('#b87a4c') * (.9 + .15 * ((i * 5) % 4) / 3))
def lookout(m):      # the look-out's name in stone and rusted iron, waist-high: it hides nothing
    m.box(0, -.6, 0, 7.4, 1.2, 1.0, '#a5683f'); m.box(0, .6, 0, 7.6, .14, 1.16, '#c08a5c'); m.box(0, .74, .12, 6.6, .95, .1, '#7a3f28')
    G = {'M': '10001 11011 10101 10001 10001', 'U': '10001 10001 10001 10001 01110', 'N': '10001 11001 10101 10011 10001', 'D': '11110 10001 10001 10001 11110', 'I': '111 010 010 010 111'}; x = -3.05
    for ch in 'MUNDI MUNDI':
        if ch == ' ': x += .34; continue
        R = G[ch].split()
        for j, row in enumerate(R):
            for i, b in enumerate(row):
                if b == '1' and m.l < 2: m.box(-(x + i * .105 + .05), .86 + (4 - j) * .135, .03, .105, .135, .1, '#f6d9a0', glow=.3)
        x += len(R[0]) * .105 + .1
# ------------------------------------------------------------------------------------------------ the tramway (narrow gauge; no company's colours or letters)
def wheelset(m, z, r=.42, g=.62, spokes=False):
    for x in (-g, g): m.lathe(x, r + .12, z, [(.01, -.06), (r, -.06), (r, .06), (.01, .06)], (16, 9, 6)[m.l], '#3a2622' if spokes else IRON, axis=(1, 0, 0))
    m.rod((-g, r + .12, z), (g, r + .12, z), .06, .06, 5, IRON)
def loco(m):      # a small ten-wheeled steam engine: black, a brass dome, a red beam, its lamp lit; the nose −z
    s = (22, 12, 7)[m.l]; B, BR = '#1f2324', '#c9983e'
    m.box(0, 1.02, .4, 1.5, .22, 8.6, '#7a2620'); m.lathe(0, 2.12, -4.35, [(.01, 0, '#2f3436'), (.70, 0, '#2f3436'), (.74, .1), (.74, 1.5), (.78, 1.5), (.78, 1.62), (.76, 1.62), (.76, 3.1), (.80, 3.1), (.80, 3.2), (.78, 3.2), (.78, 5.3)], s, B, axis=(0, 0, 1))
    m.lathe(0, 2.12, -4.4, [(.01, 0), (.2, 0), (.2, .08)], 10, BR, axis=(0, 0, 1))
    m.lathe(0, 2.7, -3.55, [(.24, 0), (.20, .2), (.19, .9), (.28, 1.25), (.36, 1.3), (.34, 1.42), (.2, 1.42)], (14, 9, 6)[m.l], '#17191a'); m.lathe(0, 2.75, -1.55, [(.36, 0), (.34, .35), (.24, .58), (.01, .66)], (14, 9, 6)[m.l], BR); m.lathe(0, 2.75, -2.55, [(.28, 0), (.27, .3), (.01, .46)], 10, B)
    m.box(0, 1.24, 1.9, 2.3, 1.5, 2.2, B); m.box(0, 3.56, 1.95, 2.6, .1, 2.8, '#2b3032')      # (the cab, its roof)
    for x in (-1.12, 1.12):
        for z in (.86, 2.94): m.box(x, 2.7, z, .1, .9, .16, B)
        m.box(x, 2.7, 1.9, .06, .1, 2.1, BR)
    m.quad((-.8, 2.74, 2.98), (.8, 2.74, 2.98), (.8, 3.5, 2.98), (-.8, 3.5, 2.98), '#ff9a3c', .9, both=True); m.box(0, 2.72, .84, 2.2, .86, .08, B)
    for x in (-1.0, 1.0): m.box(x, 1.55, -1.7, .5, .06, 5.0, '#7a2620'); m.box(x, .62, -3.55, .5, .62, 1.0, B); m.box(x * .98, 1.3, -.4, .5, .7, 2.2, B)
    for z in (-3.9, -3.0): wheelset(m, z, .30)
    for z in (-1.75, -.55, .65): wheelset(m, z, .54, spokes=True)
    for x in (-.72, .72): m.rod((x, .72, -3.2), (x, .70, -1.75), .05, .05, 5, '#a9b0b8')
    m.box(0, .72, -4.9, 2.1, .42, .2, '#9c2a22'); m.lathe(0, 3.0, -4.62, [(.01, 0), (.2, 0), (.17, .34)], 10, BR, axis=(0, 0, 1)); m.ball(0, 3.0, -4.66, .16, '#fff0c0', 8, 1)
    for i in range(5 if m.l < 2 else 0): x = -.8 + .4 * i; m.rod((x, .72, -5.0), (x * .5, .14, -5.75), .05, .05, 4, '#9c2a22')
def rods(m):      # the coupling rods, which go round with the wheels (lineside-train.js "rods")
    for x in (-.74, .74): m.box(x, .60, -.55, .06, .12, 2.7, '#b4bac0')
def tender(m):
    m.box(0, .95, 0, 2.0, .2, 4.4, '#7a2620'); m.box(0, 1.15, .1, 2.1, 1.35, 4.2, '#1f2324'); m.box(0, 2.5, -.4, 1.8, .3, 2.8, '#141516'); m.box(0, 1.9, .1, 2.14, .08, 4.24, '#c9983e')
    for z in (-1.5, 0, 1.5): wheelset(m, z, .38)
def orewagon(m):
    m.box(0, .95, 0, 1.9, .2, 5.0, IRON); m.box(0, 1.15, 0, 2.1, 1.15, 4.8, '#6e4632'); m.box(0, 2.3, 0, 1.8, .22, 4.4, '#5d5a58')
    for i in range(6 if m.l < 2 else 0):
        for x in (-1.08, 1.08): m.box(x, 1.15, -2.2 + i * .88, .06, 1.15, .12, '#4a2e22')
    for z in (-1.6, 1.6): wheelset(m, z, .36)
def coach(m):      # a wooden carriage, its windows lit, a clerestory roof, a platform at each end
    W, L = 2.2, 9.6; m.box(0, .95, 0, 1.9, .22, L + 1.4, IRON); m.box(0, 1.17, 0, W, 1.0, L, '#7c3a2a'); m.box(0, 2.95, 0, W, .3, L, '#7c3a2a'); m.box(0, 3.25, 0, W + .3, .12, L + 1.3, '#b9b2a0'); m.box(0, 3.37, 0, 1.2, .3, L - .6, '#e8c884', glow=.3); m.box(0, 3.67, 0, 1.45, .1, L - .3, '#b9b2a0'); m.box(0, 2.1, 0, W + .04, .07, L + .04, '#d9b45c')
    n = (8, 8, 3)[m.l]
    for x in (-W / 2, W / 2):
        m.quad((x * .97, 2.15, -L / 2), (x * .97, 2.15, L / 2), (x * .97, 2.95, L / 2), (x * .97, 2.95, -L / 2), '#ffcf7e', .75, both=True)
        for i in range(n + 1): m.box(x, 2.15, -L / 2 + L * i / n, .08, .82, .2, '#7c3a2a')
    for z in (-L / 2, L / 2): m.box(0, 2.1, z, W, .9, .08, '#7c3a2a')
    for z in (-3.6, -2.4, 2.4, 3.6): wheelset(m, z, .34)
def halt(m):      # an iron shelter on a plank platform, a lamp, a bench
    m.box(0, -.8, 0, 14, 1.5, 3.4, '#8a7258'); m.wall((-3, 1.2), (3, 1.2), .7, 3.3, '#a0a49e', .12); m.wall((-3, 1.2), (-3, -.6), .7, 3.1, '#a0a49e', .12); m.wall((3, -.6), (3, 1.2), .7, 3.1, '#a0a49e', .12); m.roof(-3.5, 3.5, -1.2, 1.6, 2.95, 3.5, '#8f4434'); m.box(0, .7, .7, 4.4, .45, .5, WOOD)
    for x in (-5.6, 5.6): m.box(x, .7, .9, .12, 2.9, .12, '#e6d8ba'); m.box(x, 3.5, .9, .34, .42, .34, '#ffd68a', glow=1)
    m.box(4.4, 2.2, 1.2, 2.2, .6, .08, '#f0e6d0')
def watertank(m):      # the tramway's square tank on its timber stage, a spout toward the rails (−z)
    for x in (-1.8, 0, 1.8):
        for z in (-1.8, 1.8): m.box(x, -1, z, .28, 5.4, .28, WOOD)
    for z in (-1.8, 1.8): m.rod((-1.8, .3, z), (1.8, 4.0, z), .08, .08, 4, WOOD); m.rod((1.8, .3, z), (-1.8, 4.0, z), .08, .08, 4, WOOD)
    m.box(0, 4.4, 0, 4.6, .25, 4.6, WOOD); m.box(0, 4.65, 0, 4.2, 2.6, 4.2, RUST)
    for i in range(4 if m.l < 2 else 0):
        for q in (-2.12, 2.12): m.box(-1.6 + i * 1.07, 4.65, q, .08, 2.6, .06, '#5e3424'); m.box(q, 4.65, -1.6 + i * 1.07, .06, 2.6, .08, '#5e3424')
    m.rod((0, 5.0, -2.1), (0, 3.9, -4.3), .16, .14, 8, IRON)
def treeline(m):      # a creek's trees on the plain, seen from four hundred metres and more: crowns in a winding row, 260 m long
    R = np.random.default_rng(9)
    for i in range((46, 30, 18)[m.l]):
        x = -130 + 260 * R.random(); z = 14 * math.sin(x / 31) + R.normal(0, 5); r = R.uniform(2.2, 4.6); m.solid(lambda u, v, x=x, z=z, r=r: (x + r * math.sin(max(.02, v * 3.1)) * math.cos(u * 6.283), 1.2 + r * .95 * (1 - math.cos(v * 3.1)), z + r * math.sin(max(.02, v * 3.1)) * math.sin(u * 6.283)), 12, 6, ('#5b5a34', '#6c673c', '#4c4e30')[i % 3], .1, i); m.box(x, -.6, z, .5, 2.6, .5, '#8c7a66')
# the desert plain's own scale: a station's roofs and tank from far above
def outstation(m):
    for x, z, w, d, h, c in ((0, 0, 14, 9, 3.4, '#c9ccc6'), (22, 6, 20, 11, 4.4, '#a8664a'), (-20, 10, 8, 7, 3, '#d8dad4')): m.box(x, -1, z, w, h + .6, d, '#cdbfa2'); m.roof(x - w / 2 - .5, x + w / 2 + .5, z - d / 2 - .6, z, h - .5, h + 1.4, c); m.roof(x - w / 2 - .5, x + w / 2 + .5, z + d / 2 + .6, z, h - .5, h + 1.4, c)
    m.lathe(10, -1, -8, [(3, 0), (3, 3.6), (.1, 4.2)], 10, '#c9ccc6')
KIT = {'sv_ring': fig_ring, 'sv_sail': fig_sail, 'sv_stones': fig_stack, 'sv_twist': fig_twist, 'sv_wave': fig_wave, 'sv_wing': fig_wing, 'sv_smelter': stack, 'sv_enginehouse': engine_house, 'sv_headgear': headgear, 'sv_orecart': orecart, 'sv_woolshed': woolshed, 'sv_yards': yards,
       'sv_shop0': shop(0), 'sv_shop1': shop(1), 'sv_shop2': shop(2), 'sv_artcar': artcar, 'sv_letterbox': letterbox, 'sv_wallstone': wallstone, 'sv_lookout': lookout, 'sv_loco': loco, 'sv_rods': rods, 'sv_tender': tender, 'sv_orewagon': orewagon, 'sv_coach': coach, 'sv_halt': halt, 'sv_watertank': watertank, 'sv_treeline': treeline, 'sv_outstation': outstation}


def main():
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3):
            m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
            if l == 0:      # what gives light of its own, drawn apart (kit-place.js "<asset>-glow")
                I = np.array(m.I).reshape(-1, 3); g = np.array([m.K[t[0]][0] for t in I]) > 100
                if g.any(): m2 = M(7); m2.V = [np.array(v) + np.array(n_) * .012 for v, n_ in zip(m.V, m.N)]; m2.N, m2.C, m2.K, m2.I = m.N, m.C, m.K, list(I[g].reshape(-1)); A[n + '-glow'] = m2.out()
        print(f'{n:16}', *T)
    out = os.path.join(ROOT, 'models/silverton/outback.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Silverton (silverton treatment, 23 Dec 2026) — tools/silverton/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
