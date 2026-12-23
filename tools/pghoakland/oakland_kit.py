#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] Oakland's own things, as a second street kit beside Pittsburgh's (tools/pittsburgh_kit.py: the same format, two levels each).
A great building is many small pieces, each modelled once and set many times (tools/pghoakland/oakland.py puts them together: "parts"): a bay of the Cathedral of Learning's tower is 12 m of piers and windows,
and the whole tower is six hundred of them. So the file stays small, the near ones are fine and the far ones light.
  cl_*  the Cathedral of Learning · hc_*  Heinz Chapel · cv_*  the limestone fronts (museum, Mellon Institute, Soldiers and Sailors) · cm_*  Carnegie Mellon's cream brick · ok_*  what stands on lawns and plazas
Every piece looks out along −z, its wall at z = 0, its foot at y = 0; its pier is at its left edge and half of the next at its right, so a row of them closes.
  python3 tools/pghoakland/oakland_kit.py      → models/pittsburgh/oakland.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb, SNOW, IRON, GREEN, RED, GOLD
STONE, STONE2, CREAM, TERRA, SLATE = '#c3b69c', '#9c9079', '#c8b793', '#c98f5a', '#59616b'
WARM, AMBER, DIM, NIGHT = '#ffd596', '#ffb45c', '#8f6f4c', '#26304a'
STRINGS, GLOW, REACH, FOOT, ASSETS = {}, {}, {}, {}, {}


def R(m, x0, x1, y0, y1, z, col, glow=0, gloss=0, col1=None):      # a flat piece looking out along −z; col1: its colour at the top
    a = rgb(col) if isinstance(col, str) else col; b = a if col1 is None else rgb(col1); m.add([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], [(0, 0, -1)] * 4, np.array([a, a, b, b]), [0, 1, 2, 0, 2, 3], glow, gloss)
def bx(m, x0, x1, y0, y1, z0, z1, col, glow=0, top=True, under=False, snow=0, sides=True, gloss=0):      # a box on a wall: front at z0, back at z1
    R(m, x0, x1, y0, y1, z0, col, glow, gloss)
    if sides: m.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), col, glow, gloss); m.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), col, glow, gloss)
    if snow: bx(m, x0 - .03, x1 + .03, y1, y1 + snow, z0 - .03, z1, SNOW)
    elif top: m.quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), col)
    if under: m.quad((x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), col, glow)
def slope(m, x0, x1, y0, y1, z0, z1, col): m.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z1), (x1, y1, z1), col)      # rises as it goes back: a buttress's set-off, a roof
def head(w, pointed, n): t = np.linspace(0, np.pi, n + 1); x = -np.cos(t) * w / 2; return x, (np.sqrt(np.maximum(0, w * w - (w / 2 + np.abs(x)) ** 2)) if pointed else np.sqrt(np.maximum(0, w * w / 4 - x * x)))
def opening(m, x, w, y0, ys, top, zo, zi, col, pointed=True, n=8, glass=(WARM, AMBER), glow=.9, wall=None, hood=0):
    """An arched window or door cut in a wall: w wide round x, sill y0, its arch springing at ys, the wall made good up to top (over `wall` m of width); glass at zi, from its first colour at the sill to its second."""
    X, Y = head(w, pointed, n); W = (wall or w) / 2; g0, g1 = rgb(glass[0]), rgb(glass[1]); H = ys + Y.max() - y0; c = rgb(col)
    if W > w / 2: R(m, x - W, x - w / 2, y0, top, zo, col); R(m, x + w / 2, x + W, y0, top, zo, col)
    for i in range(n):
        a, b, p, q = x + X[i], x + X[i + 1], ys + Y[i], ys + Y[i + 1]; f = lambda y: g0 + (g1 - g0) * min(1, max(0, (y - y0) / H))
        m.add([(b, y0, zi), (a, y0, zi), (a, p, zi), (b, q, zi)], [(0, 0, -1)] * 4, np.array([g0, g0, f(p), f(q)]), [0, 1, 2, 0, 2, 3], glow, .2 if glow < .2 else 0)
        m.add([(b, q, zo), (a, p, zo), (a, top, zo), (b, top, zo)], [(0, 0, -1)] * 4, c, [0, 1, 2, 0, 2, 3])
        if n > 5: m.quad((a, p, zo), (b, q, zo), (b, q, zi), (a, p, zi), c * .8, .18)
        if hood and n > 5: m.add([(b, q, zo - .1), (a, p, zo - .1), (a * 1.0, p + hood, zo - .1), (b, q + hood, zo - .1)], [(0, .2, -1)] * 4, np.clip(c * 1.1, 0, 255), [0, 1, 2, 0, 2, 3])
    for s in (-1, 1): e = x + s * w / 2; z = (zi, zo) if s < 0 else (zo, zi); m.quad((e, y0, z[0]), (e, y0, z[1]), (e, ys, z[1]), (e, ys, z[0]), c * .82, .18)
    m.quad((x - w / 2, y0, zo), (x - w / 2, y0, zi), (x + w / 2, y0, zi), (x + w / 2, y0, zo), SNOW)
def pane(m, x0, x1, y0, y1, z, k, bars=True, wood='#4b4a48'):      # a lit, dim or dark window with its bars
    a, b, g = {2: (WARM, '#ffe0ac', .95), 1: (AMBER, WARM, .62), 3: ('#ffc06c', AMBER, .8), 0: (NIGHT, '#54688f', .12)}[k]; R(m, x0, x1, y0, y1, z, a, g, .5 if not k else 0, b)
    if bars: xm = (x0 + x1) / 2; R(m, xm - .035, xm + .035, y0, y1, z - .04, wood); R(m, x0, x1, y0 + (y1 - y0) * .58, y0 + (y1 - y0) * .58 + .07, z - .04, wood)
def oct_(m, x, z, r, y0, y1, col, n=8, r1=None, glow=0, cap=False):      # a flat-sided shaft, or a spire where r1 is small
    A = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n; r1 = r if r1 is None else r1
    for a, b in zip(A, A[1:]): m.quad((x + np.cos(b) * r, y0, z + np.sin(b) * r), (x + np.cos(a) * r, y0, z + np.sin(a) * r), (x + np.cos(a) * r1, y1, z + np.sin(a) * r1), (x + np.cos(b) * r1, y1, z + np.sin(b) * r1), col, glow)
    if cap: m.lathe(x, y1, z, [(r1, 0), (.01, .02)], n, SNOW)
def pinnacle(m, x, z, y, h, r=.42, far=0, glow=0):      # a square shaft, a little gable each side, a crocketed spire
    oct_(m, x, z, r, y, y + h * .4, STONE, 4, glow=glow); oct_(m, x, z, r * 1.25, y + h * .4, y + h * .46, SNOW, 4); oct_(m, x, z, r * 1.0, y + h * .46, y + h, STONE, 4, .03, glow)
    if not far:
        for k in range(3): oct_(m, x, z, r * (1.12 - k * .3), y + h * (.55 + k * .14), y + h * (.58 + k * .14), STONE2, 4, glow=glow)
def flood(m, f, warm='#ffcf94', k=.28):      # light thrown up a wall: what is not a window or snow glows by its height, and takes the lamps' colour
    w = rgb(warm)
    for i, v in enumerate(m.V):
        g = f(v[1]) if m.K[i][0] < 60 else 0
        if g > 0: up = .5 if m.N[i][1] > .5 else 1; m.K[i] = (max(m.K[i][0], round(255 * min(1, g * up))), 0, m.K[i][2], 0); m.C[i] = np.clip(m.C[i] * (1 - k * min(1, g * 2)) + w * (m.C[i].mean() / 215) * k * min(1, g * 2), 0, 255)
    return m
def keep(name, f, reach=400, foot=0, glow=None, strings=None):
    ASSETS[name] = [f(0).pack(), f(1).pack()]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow
    if strings: STRINGS[name] = strings


# ---------------------------------------------------------------------------------------------------------------- the Cathedral of Learning
B, SEG = 4.6, 11.7      # a bay, three storeys
def piers(m, y0, y1, d=.95, far=0):      # the great pier at the joint (half in each of two bays), a slim one up the middle
    for s in (-1, 1):
        a, b = sorted((s * B / 2, s * (B / 2 - .55))); R(m, a, b, y0, y1, -d, STONE); e = s * (B / 2 - .55); z = (0.4, -d) if s < 0 else (-d, .4); m.quad((e, y0, z[0]), (e, y0, z[1]), (e, y1, z[1]), (e, y1, z[0]), STONE)
        if not far: bx(m, *sorted((s * (B / 2 - .55), s * (B / 2 - .8))), y0, y1, -d * .5, .4, STONE2, top=False)
    bx(m, -.2, .2, y0, y1, -.35, .4, STONE, top=False)
STRIPS = ((-1.5, -.2), (.2, 1.5))
def cl_seg(kind, pat):
    f = {'f': lambda y: .05 + .42 * max(0, 1 - max(0, y) / SEG) ** 1.6, 'm': lambda y: .05, 'x': lambda y: .8 - .02 * y}[kind]
    def g(far):
        m = M(1); piers(m, -2.7 if kind != 'm' else 0, SEG, far=far)
        if kind != 'm': R(m, -B / 2, B / 2, -2.7, 0, .2, STONE)
        for j, (x0, x1) in enumerate(STRIPS):
            if far: R(m, x0, x1, 0, SEG, .4, STONE2)
            for i in range(3):
                y = i * 3.9; k = pat[(i * 2 + j) % len(pat)]; pane(m, x0 + .12, x1 - .12, y + 1.15, y + 3.75, .36 if far else .4, k, not far, '#6d675c')
                if far: continue
                R(m, x0, x1, y, y + 1.15, .22, STONE2); R(m, x0, x1, y + 3.75, y + 3.9, .22, STONE2); m.quad((x0, y + 1.15, .22), (x0, y + 1.15, .4), (x1, y + 1.15, .4), (x1, y + 1.15, .22), '#e6e3dc'); R(m, x0, x0 + .12, y + 1.15, y + 3.75, .3, STONE); R(m, x1 - .12, x1, y + 1.15, y + 3.75, .3, STONE)
                xm = (x0 + x1) / 2      # (each spandrel a little blind arcade)
                for a, b in ((x0 + .1, xm - .05), (xm + .05, x1 - .1)): m.add([(b, y + .16, .14), (a, y + .16, .14), (a, y + .62, .14), ((a + b) / 2, y + .98, .14), (b, y + .62, .14)], [(0, 0, -1)] * 5, rgb(STONE), [0, 1, 2, 0, 2, 3, 0, 3, 4])
        return flood(m, f, '#ffd08a' if kind != 'x' else '#ffbe5a', .35 if kind != 'x' else .75)
    return g
def cl_foot(far): m = M(1); piers(m, -2.8, 0, far=far); R(m, -B / 2, B / 2, -2.8, 0, .1, STONE); return flood(m, lambda y: .44)      # under a stage that starts on a roof
def cl_top(kind):
    def g(far):
        m = M(2); piers(m, 0, 10.4, far=far)
        for x0, x1 in STRIPS:
            xm = (x0 + x1) / 2
            opening(m, xm, x1 - x0 - .16, .6, 6.2, 8.2, .1, .42, STONE2, True, 4 if far else 8, (WARM, '#ffe2ae'), .92, x1 - x0); R(m, x0, x1, 0, .6, .1, STONE2)
            if not far: R(m, xm - .05, xm + .05, .6, 6.9, .34, STONE); [R(m, x0 + .1, x1 - .1, y, y + .22, .32, STONE) for y in (2.3, 4.3)]; m.ring(xm, 6.55, .32, .26, .05, 8, STONE, sides=3)
        bx(m, -B / 2, B / 2, 8.2, 8.7, -.55, .4, STONE, under=True); R(m, -B / 2, B / 2, 8.7, 9.9, -.35, STONE); m.quad((-B / 2, 9.9, -.35), (-B / 2, 9.9, .3), (B / 2, 9.9, .3), (B / 2, 9.9, -.35), SNOW); m.quad((-B / 2, 8.7, .3), (B / 2, 8.7, .3), (B / 2, 9.9, .3), (-B / 2, 9.9, .3), STONE2)
        for x in (-1.05, 0, 1.05) if not far else (0,): bx(m, x - .32, x + .32, 9.9, 10.75, -.36, .25, STONE, snow=.1)
        pinnacle(m, -B / 2, -.55, 10.4, 4.6, .58, far); slope(m, -B / 2, -B / 2 + .55, 10.4, 10.9, -.95, .2, SNOW); slope(m, B / 2 - .55, B / 2, 10.4, 10.9, -.95, .2, SNOW); return flood(m, (lambda y: .05 + .32 * min(1, max(0, y / 10)) ** 2) if kind == 'n' else (lambda y: .8), '#ffd08a' if kind == 'n' else '#ffbe5a', .35 if kind == 'n' else .75)
    return g
def cl_base(door):
    def g(far):
        m = M(3); H = 16
        for s in (-1, 1):      # the buttress in three steps, snow on each
            for y0, y1, d in ((-6, 5.6, 1.7), (5.6, 11.4, 1.3), (11.4, H, .95)):
                a, b = sorted((s * B / 2, s * (B / 2 - .62))); e = s * (B / 2 - .62); z = (.4, -d) if s < 0 else (-d, .4); R(m, a, b, y0, y1, -d, STONE); m.quad((e, y0, z[0]), (e, y0, z[1]), (e, y1, z[1]), (e, y1, z[0]), STONE)
                if y1 < H: slope(m, a, b, y1, y1 + .75, -d, -d + .5, SNOW)
        bx(m, -B / 2, B / 2, -6, 1.3, -.5, .3, STONE2, snow=.05); w = 3.1; n = 6 if far else 12
        opening(m, 0, w, 0 if door else 1.9, 8.6, 13.2, -.1, .75, STONE, True, n, ('#ffdfa6', '#ff9c3e'), .98, B - 1.24, .22); R(m, -B / 2, B / 2, 1.3, 1.9, -.1, STONE)
        if not far:      # its tracery: three lights, two transoms, a wheel in the head
            for x in (-w / 6, w / 6): bx(m, x - .07, x + .07, 1.9 if not door else 4.4, 9.6, .5, .75, STONE, top=False)
            for y in (4.4, 6.9): bx(m, -w / 2, w / 2, y, y + .2, .55, .75, STONE, sides=False)
            m.ring(0, 9.75, .6, .62, .09, 14, STONE, sides=4); [m.ring(x, 8.75, .62, .42, .07, 10, STONE, sides=3) for x in (-w / 3, w / 3)]; [R(m, -w / 2, w / 2, y, y + .05, .7, '#8d8069') for y in (2.8, 3.6, 5.6, 6.2, 7.8)]
            for i in range(4): x = -1.38 + i * .92; m.add([(x + .34, 13.7, -.2), (x - .34, 13.7, -.2), (x - .34, 14.8, -.2), (x, 15.4, -.2), (x + .34, 14.8, -.2)], [(0, 0, -1)] * 5, rgb(STONE), [0, 1, 2, 0, 2, 3, 0, 3, 4])
        if door:
            for s in (-1, 1): bx(m, *sorted((s * .06, s * 1.35)), 0, 3.6, .45, .75, '#6b3f22'); [R(m, *sorted((s * .25, s * 1.15)), y, y + .75, .42, WARM, .8) for y in (1.1, 2.3)]
            for i in range(3): bx(m, -2.6 - i * .3, 2.6 + i * .3, -6 if i == 2 else -.2 * (i + 1), -.2 * i, -1.9 - i * .5, 0, '#b8b1a2')
        R(m, -B / 2, B / 2, 13.2, H, -.1, STONE2); bx(m, -B / 2, B / 2, 15.6, H, -.4, 0, STONE, snow=.08); return flood(m, lambda y: .06 + .44 * max(0, 1 - max(0, y) / 16) ** 1.3)
    return g
def cl_corner(kind):      # the corner turrets: eight sides, slits of light, and at the top a stage of arches and a spire
    def g(far):
        m = M(4); n = 8 if not far else 6; r = 1.75; H = SEG
        if kind == 'base': oct_(m, 0, 0, 2.3, -6, 5.6, STONE, n); oct_(m, 0, 0, 2.3, 5.6, 6.3, SNOW, n, 1.95); oct_(m, 0, 0, 1.95, 5.6, 16, STONE, n); H = 16; f = lambda y: .06 + .44 * max(0, 1 - max(0, y) / 16) ** 1.3
        else: oct_(m, 0, 0, r, -2.8 if kind != 'm' else 0, H, STONE, n); f = {'f': lambda y: .05 + .42 * max(0, 1 - max(0, y) / SEG) ** 1.6, 'm': lambda y: .05, 'x': lambda y: .8, 't': lambda y: .05 + .32 * min(1, max(0, y / 14)) ** 2, 'xt': lambda y: .85}[kind]
        if not far:
            A = np.linspace(0, 2 * np.pi, 9)[:8] + np.pi / 8; q = 1.95 if kind == 'base' else r
            for a in A: oct_(m, np.cos(a) * q, np.sin(a) * q, .2, 0, H, STONE, 4)
            for a in np.arange(8) * np.pi / 4:
                c, s = np.cos(a), np.sin(a); d = q * np.cos(np.pi / 8) + .03
                for y in np.arange(2, H - 2, 3.9): p = lambda u, v: (c * d - s * u, v, s * d + c * u); m.quad(p(.14, y), p(-.14, y), p(-.14, y + 1.7), p(.14, y + 1.7), WARM, .85)
        if kind in ('t', 'xt'):
            oct_(m, 0, 0, r + .35, H, H + .5, STONE, n); oct_(m, 0, 0, r + .35, H + .5, H + .65, SNOW, n, r); oct_(m, 0, 0, r * .8, H + .6, H + 3.6, STONE2, n); oct_(m, 0, 0, r * .95, H + 3.6, H + 4, STONE, n); oct_(m, 0, 0, r * .8, H + 4, H + 11.5, STONE, n, .06)
            for a in np.arange(8 if not far else 0) * np.pi / 4:
                c, s = np.cos(a), np.sin(a); pinnacle(m, np.cos(a + .39) * r, np.sin(a + .39) * r, H + .5, 3.6, .22, 1); d = r * .8 * np.cos(np.pi / 8) + .04; p = lambda u, v: (c * d - s * u, v, s * d + c * u); m.quad(p(.3, H + 1), p(-.3, H + 1), p(-.3, H + 3), p(.3, H + 3), '#ffd27c', .95)
                for k in range(5): t = k / 5; e = r * .8 * (1 - t) * .94 + .05; m.box(np.cos(a + .39) * e, H + 4.4 + t * 7, np.sin(a + .39) * e, .2, .22, .2, STONE)
        return flood(m, f, '#ffd08a' if kind[0] != 'x' else '#ffbe5a', .35 if kind[0] != 'x' else .75)
    return g
# (the tower's masses, in bays: the middle, how many across and deep, from which stage to which. Its foot is a stage of 16 m, the rest of 11.7)
MASS = [(0, 0, 16, 16, 0, 1), (0, 0, 12, 12, 2, 2), (0, 0, 14, 6, 2, 2), (0, 0, 6, 14, 2, 2), (0, 0, 10, 10, 3, 4), (0, 0, 8, 8, 5, 10), (0, 0, 10, 4, 5, 7), (0, 0, 4, 10, 5, 7), (0, 0, 6, 6, 11, 11), (0, 0, 4, 4, 12, 12)]
stage = lambda j: 0 if j == 0 else 16 + (j - 1) * SEG      # (the foot of stage j)
def cl_core(far):      # what is inside the parapets: the roofs under snow, and the lantern on top
    m = M(5)
    for cx, cz, nx, nz, a, b in MASS: w, d, y = nx * B, nz * B, stage(b) + 8.9; m.quad((cx - w / 2, y, cz - d / 2), (cx - w / 2, y, cz + d / 2), (cx + w / 2, y, cz + d / 2), (cx + w / 2, y, cz - d / 2), SNOW)
    y = stage(12) + 8.9; oct_(m, 0, 0, 5.4, y, y + 5.5, STONE, 8, glow=.7); oct_(m, 0, 0, 5.9, y + 5.5, y + 6.2, SNOW, 8, 5.2); oct_(m, 0, 0, 4.4, y + 6, y + 8.4, '#ffcf7e', 8, glow=.95); oct_(m, 0, 0, 4.8, y + 8.4, y + 11.4, SLATE, 8, .3); m.rod((0, y + 11, 0), (0, y + 17, 0), .12, .05, 5, IRON); m.ball(0, y + 17.2, 0, .4, '#ff4a30', 6, 1); return m


# ---------------------------------------------------------------------------------------------------------------- Heinz Chapel
GLASSES = ['#2348c4', '#1c3aa6', '#2a55d2', '#a81c30', '#1f3f9c', '#2f66d6', '#2348c4', '#8e1a3a', '#1a3490', '#3a72d8']      # (calm: blue, and ruby in it)
def stained(m, T, x, w, y0, ys, z, n, seed, far, hue=None):      # a tall lancet of coloured lights: T puts a point of the wall where the wall is; small panes, a pale border, gold in the middle of each light
    rr = np.random.default_rng(seed); X, Y = head(w, True, n); H = ys + Y.max() - y0; dy = .62 if not far else 2.6; C = hue or GLASSES
    for i in range(n):
        a, b = x + X[i], x + X[i + 1]; y = y0
        while y < ys + max(Y[i], Y[i + 1]) - .02:
            p, q = min(y + dy, ys + Y[i]), min(y + dy, ys + Y[i + 1]); c = rgb(C[rr.integers(len(C))]) * rr.uniform(.85, 1.2) + 14; row = int((y - y0) / dy + .01); e = abs((a + b) / 2 - x) / w; t = row % 8; c = rgb('#e8b054') if e < .12 and t in (3, 4) else rgb('#c22a38') if e < .22 and t in (2, 5) else rgb('#5f8fe0') if e > .42 and row % 2 else c
            m.add([T(b, min(y, q), z), T(a, min(y, p), z), T(a, p, z), T(b, q, z)], [T.n] * 4, np.clip(c, 0, 255), [0, 1, 2, 0, 2, 3], 1); y += dy
class Turn:      # a wall's own frame: x along it, y up, z in; its place and the way it looks (degrees, 0: −z)
    def __init__(s, x, z, deg): a = np.radians(deg); s.c, s.s, s.x, s.z = np.cos(a), np.sin(a), x, z; s.n = (-s.s, 0, -s.c)
    def __call__(s, x, y, z): return (s.x + x * s.c + z * s.s, y, s.z + z * s.c - x * s.s)
def set_in(m, T, sub):      # a piece modelled looking along −z, put into another
    k = len(m.V); n0 = np.array(sub.N); m.V += [np.array(T(*v)) for v in sub.V]; m.N += [np.array((n[0] * T.c + n[2] * T.s, n[1], n[2] * T.c - n[0] * T.s)) for n in n0]; m.C += sub.C; m.K += sub.K; m.I += [k + i for i in sub.I]
def courses(m, x0, x1, y0, y1, z, far, seed):      # ashlar: courses of uneven height, every one a shade of its own, the joints between them
    if far or x1 - x0 < .2: R(m, x0, x1, y0, y1, z, STONE); return
    r = np.random.default_rng(seed); y = y0
    while y < y1 - .01: e = min(y1, y + [.62, .48, .78][r.integers(3)]); R(m, x0, x1, y, e, z, np.clip(rgb(STONE) * r.uniform(.88, 1.06), 0, 255)); R(m, x0, x1, y, y + .05, z - .012, '#8d8068'); y = e
def lancet_wall(L, H, win, y0, ys, seed, far, butt=True, hue=None):      # one bay of the chapel: a wall L long and H high, one great window, a buttress at its left
    m = M(seed); X, Y = head(win, True, 10 if not far else 6); T0 = Turn(0, 0, 0); courses(m, -L / 2, -win / 2, y0, H, 0, far, seed); courses(m, win / 2, L / 2, y0, H, 0, far, seed + 1); R(m, -L / 2, L / 2, -5, y0, 0, STONE)
    for i in range(len(X) - 1): m.add([(X[i + 1], ys + Y[i + 1], 0), (X[i], ys + Y[i], 0), (X[i], H, 0), (X[i + 1], H, 0)], [(0, 0, -1)] * 4, rgb(STONE), [0, 1, 2, 0, 2, 3]); m.quad((X[i], ys + Y[i], 0), (X[i + 1], ys + Y[i + 1], 0), (X[i + 1], ys + Y[i + 1], .5), (X[i], ys + Y[i], .5), STONE2, .3)
    for s in (-1, 1): e = s * win / 2; z = (.5, 0) if s < 0 else (0, .5); m.quad((e, y0, z[0]), (e, y0, z[1]), (e, ys, z[1]), (e, ys, z[0]), STONE2, .3)
    m.quad((-win / 2, y0, 0), (-win / 2, y0, .5), (win / 2, y0, .5), (win / 2, y0, 0), SNOW); stained(m, T0, 0, win, y0, ys, .5, 10 if not far else 3, seed * 7 + 3, far, hue)
    if not far:
        for x in (-win / 6, win / 6) if win > 2.4 else (0,): bx(m, x - .06, x + .06, y0, ys + win * .5, .3, .5, STONE, top=False)
        m.ring(0, ys + win * .32, .38, win * .2, .07, 12, STONE, sides=3); [R(m, -win / 2, win / 2, y, y + .13, .4, STONE) for y in np.arange(y0 + 3, ys, 3)]; [R(m, -win / 2, win / 2, y, y + .05, .47, '#15161c') for y in np.arange(y0 + 1.24, ys, 1.24)]; [R(m, x, x + .045, y0, ys, .46, '#15161c') for x in np.linspace(-win / 2, win / 2, 7)[1:-1]]
    bx(m, -L / 2, L / 2, -5, .8, -.35, 0, STONE2, snow=.05); bx(m, -L / 2, L / 2, H - .5, H, -.35, 0, STONE, snow=.08)
    if butt:
        for a, b, d in ((-5, H * .42, 2.7), (H * .42, H * .76, 2.0), (H * .76, H + .6, 1.25)):      # (deep, in three steps, a gablet of snow on each)
            bx(m, -L / 2 - .55, -L / 2 + .55, a, b, -d, 0, STONE, top=False); far or courses(m, -L / 2 - .55, -L / 2 + .55, max(0, a), b, -d - .015, far, seed + 5); slope(m, -L / 2 - .6, -L / 2 + .6, b - .05, b + 1.0, -d - .08, -d + .9, SNOW)
            if not far: bx(m, -L / 2 - .62, -L / 2 + .62, b - .3, b - .08, -d - .1, 0, STONE2, top=False)
        if not far: bx(m, -L / 2 + .55, L / 2 - .55, H - 1.5, H - 1.3, -.16, 0, STONE2, snow=.04); [R(m, x - .1, x + .1, H - 1.3, H - .5, -.1, STONE2) for x in np.linspace(-L / 2 + .8, L / 2 - .8, max(2, round(L / .62)))]
        pinnacle(m, -L / 2, -.5, H + .5, 5.6, .5, far)
    return m
def gable(m, T, w, y0, h, col=STONE): m.add([T(w / 2, y0, 0), T(-w / 2, y0, 0), T(0, y0 + h, 0)], [T.n] * 3, rgb(col), [0, 1, 2])
def hc_chapel(far):      # nave along x: its door to −x, its round end to +x
    m = M(6); W, H, L = 13.0, 18, 5.0; n = 5; x0 = -20; RH = 11
    for i in range(n):
        x = x0 + L * (i + .5); [set_in(m, Turn(x, s * W / 2, 0 if s < 0 else 180), lancet_wall(L, H, 2.7, 2.6, 12.6, 11 + i + (s > 0) * 9, far)) for s in (-1, 1)]
    xt = x0 + n * L + 4.6      # the crossing: a transept each side, a window 22 m tall in each
    for s in (-1, 1):
        T = Turn(xt, s * (W / 2 + 4.2), 0 if s < 0 else 180); q = lancet_wall(9.2, H + 1, 5.0, 2.4, 14.2, 31 + s, far, False); set_in(m, T, q); gable(m, T, 9.6, H + 1, 9.5)
        m.ring(*T(0, H + 4, -.05), 1.2, .14, 14 if not far else 8, STONE, sides=3); stained(m, T, 0, 1.5, H + 3.1, H + 3.7, -.04, 4, 55 + s, far)
        for e in (-1, 1): pp = T(e * 4.7, 0, 0); oct_(m, pp[0], pp[2], .95, -5, H + 3, STONE, 8); pinnacle(m, pp[0], pp[2], H + 3, 7.5, .85, far)
        for e in (-1, 1): z0, z1 = sorted((s * W / 2, s * (W / 2 + 4.2))); xx = xt + e * 4.6; q = M(40); courses(q, -2.1, 2.1, -5, H + 1, 0, far, 90 + s + e); set_in(m, Turn(xx, (z0 + z1) / 2, -90 * e), q); a, b, c, d = (xx, H + 1, 0), (xx, H + 1, s * (W / 2 + 4.6)), (xt, H + 10.5, s * (W / 2 + 4.6)), (xt, H + 10.5, 0); m.quad(a, b, c, d, '#dfe6f0', both=True)
    # the round end: five lancets
    xa = xt + 4.6; m.quad((xa, -5, W / 2), (xa, -5, -W / 2), (xa, H, -W / 2), (xa, H, W / 2), STONE); A = np.radians(np.linspace(-90, 90, 6)); r = W / 2; pts = [(xa + np.cos(a) * r, np.sin(a) * r) for a in A]
    for i, (p, q) in enumerate(zip(pts, pts[1:])): c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); set_in(m, Turn(c[0], c[1], -90 - np.degrees((A[i] + A[i + 1]) / 2)), lancet_wall(np.hypot(p[0] - q[0], p[1] - q[1]), H, 2.4, 2.6, 13, 71 + i, far)); m.add([(p[0], H, p[1]), (q[0], H, q[1]), (xa, H + RH, 0)], [(np.cos((A[i] + A[i + 1]) / 2) * .8, .6, np.sin((A[i] + A[i + 1]) / 2) * .8)] * 3, rgb('#e4eaf3'), [0, 2, 1])
    for s in (-1, 1):      # the steep roof, snow on it, slate showing under the ridge
        a, b, c, d = (x0, H - .1, s * (W / 2 + .5)), (xa, H - .1, s * (W / 2 + .5)), (xa, H + RH * .82, s * W * .09), (x0, H + RH * .82, s * W * .09); m.quad(*((b, a, d, c) if s < 0 else (a, b, c, d)), '#e4eaf3'); e, f = (xa, H + RH, 0), (x0, H + RH, 0); m.quad(*((c, d, f, e) if s < 0 else (d, c, e, f)), SLATE)
    # the west front: a deep door, a tall window over it, a turret each side
    T = Turn(x0, 0, 90); q = M(8); opening(q, 0, 3.6, 0, 3.2, 7.4, -.9, .2, STONE, True, 12 if not far else 6, ('#ffd79a', '#ffb050'), .95, 6.4, .3); bx(q, -1.5, -.06, 0, 3.3, -.1, .2, '#7a2320'); bx(q, .06, 1.5, 0, 3.3, -.1, .2, '#7a2320'); bx(q, -3.2, 3.2, 7.4, 7.7, -1, 0, STONE, snow=.1); [bx(q, -3.6 - i * .4, 3.6 + i * .4, -5 if i == 3 else -.17 * (i + 1), -.17 * i, -2 - i * .45, 0, '#b8b1a2') for i in range(4)]; set_in(m, T, q); q = lancet_wall(W, H, 4.6, 8.4, 14, 91, far, False); set_in(m, T, q); gable(m, T, W, H, RH + .8)
    m.ring(*T(0, H + 4, -.06), 1.5, .16, 16 if not far else 8, STONE, sides=3, axis=(1, 0, 0)); stained(m, T, 0, 2.0, H + 2.8, H + 3.6, -.05, 4, 57, far)
    for s in (-1, 1): oct_(m, x0, s * W / 2, 1.25, -5, H + 5, STONE, 8); oct_(m, x0, s * W / 2, 1.45, H + 5, H + 5.5, SNOW, 8, 1.25); oct_(m, x0, s * W / 2, 1.15, H + 5.4, H + 13, STONE, 8, .06)
    # the flèche over the crossing, thin as a needle
    y = H + RH - 1.5; oct_(m, xt, 0, 1.7, y, y + 5, '#6f8a86', 8); oct_(m, xt, 0, 2.0, y + 5, y + 5.5, SNOW, 8, 1.6); oct_(m, xt, 0, 1.2, y + 5.4, y + 10, '#ffcf86', 8, glow=.8); [oct_(m, xt + np.cos(a) * 1.35, np.sin(a) * 1.35, .16, y + 5, y + 11.5, '#6f8a86', 4) for a in np.arange(8) * np.pi / 4]; oct_(m, xt, 0, 1.5, y + 10, y + 10.6, '#7d9893', 8); oct_(m, xt, 0, 1.35, y + 10.6, y + 36, '#7d9893', 8, .05, .22); m.ball(xt, y + 36.3, 0, .3, '#ffe0a0', 6, 1)
    return flood(m, lambda y: .07 + .50 * max(0, 1 - max(0, y) / 27) ** 1.25)


# ---------------------------------------------------------------------------------------------------------------- the limestone fronts
V, VH = 5.0, 17      # a bay, its height to the cornice
def order(m, far, attic=False):      # the ground storey's rustication, the entablature, the snow on the cornice
    bx(m, -V / 2, V / 2, -9, .9, -.5, .3, STONE2); bx(m, -V / 2, V / 2, 2.9, 3.2, -.55, 0, STONE, snow=.05)
    bx(m, -V / 2, V / 2, 13.7, 14.5, -.35, .3, STONE, under=True); R(m, -V / 2, V / 2, 14.5, 15.7, -.25, STONE2); bx(m, -V / 2, V / 2, 15.7, 16.3, -.75, .3, STONE, under=True); bx(m, -V / 2, V / 2, 16.3, 16.75, -1.15, .3, STONE, under=True, snow=.16)
    if not far: [bx(m, x - .16, x + .16, 15.35, 15.7, -.6, -.2, STONE, top=False) for x in np.arange(-V / 2 + .25, V / 2, .5)]; [R(m, -V / 2, V / 2, y, y + .05, -.05, '#8f846e') for y in (1.55, 2.2)]; [R(m, -V / 2, V / 2, y, y + .06, -.52, '#6f6654') for y in (.1, -.7, -1.5, -2.3, -3.1)]
def column(m, x, z, y0, y1, r, far):
    n = 16 if not far else 8; h = y1 - y0; m.box(x, y0, z, r * 2.5, .35, r * 2.5, STONE); m.lathe(x, y0 + .35, z, [(r, 0), (r * .86, h - 1.3), (r * 1.3, h - .62)] if far else [(r * 1.22, 0), (r * 1.25, .12), (r * 1.03, .3), (r, .4), (r * .97, h * .4), (r * .84, h - 1.5), (r * .92, h - 1.42), (r * .86, h - 1.35), (r * .98, h - .95), (r * 1.3, h - .62)], n, STONE); m.box(x, y1 - .3, z, r * 2.7, .3, r * 2.7, STONE)
    if not far:
        for i in range(8): a = i * np.pi / 4; [m.quad(*[(x + np.cos(a + u) * q, y, z + np.sin(a + u) * q) for u, q, y in ((.28, r * .95, y1 - k), (-.28, r * .95, y1 - k), (-.2, r * 1.32, y1 - k + .5), (.2, r * 1.32, y1 - k + .5))], '#e6dcc4', both=True) for k in (1.3, .95)]
        for i in range(n): a = (i + .5) / n * 6.2832; rr = r * .955; m.quad(*[(x + np.cos(a + u) * q, y, z + np.sin(a + u) * q) for u, q, y in ((.05, r * 1.0, y0 + .8), (-.05, r * 1.0, y0 + .8), (-.05, r * .87, y1 - 1.6), (.05, r * .87, y1 - 1.6))], '#a89c84')
lift = lambda y: (.05 + .36 * max(0, 1 - max(0, y - 3) / 12) ** 1.2) * (1 if y > 3 else .5) + (.08 if y > 15 else 0)
def cv_col(pat, door=False):
    def g(far):
        m = M(20); order(m, far); R(m, -V / 2, V / 2, .9 if not door else 3.2, 2.9 if not door else 3.2, 0, STONE); w = 2.7; column(m, -V / 2, -.75, 3.2, 13.7, .72, far); R(m, -V / 2, -w / 2, 3.2, 13.7, .35, STONE2); R(m, w / 2, V / 2, 3.2, 13.7, .35, STONE2); R(m, -w / 2, w / 2, 12.9, 13.7, .35, STONE2)
        for s in (-1, 1): e = s * w / 2; z = (.7, .35) if s < 0 else (.35, .7); m.quad((e, 3.2, z[0]), (e, 3.2, z[1]), (e, 12.9, z[1]), (e, 12.9, z[0]), STONE2, .2)
        pane(m, -w / 2, w / 2, 4, 7.6, .7, pat[0], False); pane(m, -w / 2, w / 2, 8.9, 12.9, .7, pat[1], False); bx(m, -w / 2, w / 2, 7.6, 8.9, .5, .7, '#5d6f60'); R(m, -w / 2, w / 2, 3.2, 4, .5, STONE)
        if not far:
            for x in (-w / 6, w / 6): R(m, x - .06, x + .06, 4, 12.9, .6, '#4a5a4e')
            for y in (5.2, 6.4, 10.2, 11.5): R(m, -w / 2, w / 2, y, y + .07, .62, '#4a5a4e')
            [m.ring(x, 8.25, .47, .32, .05, 8, GOLD, sides=3) for x in (-.9, 0, .9)]
        if not door: R(m, -.8, .8, 1.3, 2.5, -.03, AMBER, .75); [R(m, x - .04, x + .04, 1.3, 2.5, -.06, IRON) for x in (-.4, 0, .4)] if not far else 0
        else:
            bx(m, -V / 2, -1.3, .9, 2.9, 0, .4, STONE); bx(m, 1.3, V / 2, .9, 2.9, 0, .4, STONE); R(m, -1.3, 1.3, -.2, 2.9, .3, WARM, .95); [bx(m, x - .06, x + .06, -.2, 2.9, .1, .3, '#5a3a22') for x in (-1.2, -.6, 0, .6, 1.2)]
            for i in range(5): bx(m, -V / 2, V / 2, -6 if i == 4 else .75 - .2 * i, .9 - .18 * i, -1.2 - i * .45, 0, '#c2baa8')
        return flood(m, lift)
    return g
def cv_win(pat):
    def g(far):
        m = M(21); order(m, far); R(m, -V / 2, V / 2, .9, 3.2, 0, STONE); bx(m, -V / 2 - .5, -V / 2 + .5, 3.2, 13.7, -.35, 0, STONE, top=False); bx(m, -V / 2 - .62, -V / 2 + .62, 12.8, 13.7, -.5, 0, STONE, under=True); w = 2.9
        opening(m, 0, w, 4.2, 9.2, 13.7, 0, .55, STONE, False, 12 if not far else 5, (WARM, '#ffc070') if pat else (DIM, NIGHT), .92 if pat else .3, V, .3); R(m, -V / 2, V / 2, 3.2, 4.2, 0, STONE); bx(m, -.3, .3, 10.5, 11.5, -.28, 0, STONE); bx(m, -1.9, 1.9, 3.9, 4.2, -.3, 0, STONE, snow=.06)
        if not far:
            for x in (-w / 6, w / 6): R(m, x - .06, x + .06, 4.2, 10.4, .45, '#4a5a4e')
            for y in (5.8, 7.4, 9.2): R(m, -w / 2, w / 2, y, y + .1, .44, '#4a5a4e')
            for s in (-1, 1): R(m, *sorted((s * 1.62, s * 1.92)), 4.6, 12.2, -.06, STONE2)
        R(m, -.8, .8, 1.3, 2.4, -.03, AMBER, .7); return flood(m, lift)
    return g
def low(w, z, col):      # a foot's own windows, where the ground falls away
    def g(far):
        m = M(26); opening(m, 0, 1.9, -3.8, -2.0, -.3, z - .12, z - .01, col, False, 8 if not far else 4, (WARM, AMBER), .85, 2.6); R(m, -w / 2, w / 2, -.3, -.1, z - .1, col)
        if not far: R(m, -.04, .04, -3.8, -1.1, z - .05, '#4b4a48'); R(m, -.95, .95, -2.1, -2.02, z - .05, '#4b4a48')
        return flood(m, lambda y: .16)
    return g
def cv_corner(far):
    m = M(22); a = 1.1; m.box(0, -6, 0, a * 2 + .5, 6.9, a * 2 + .5, STONE2); m.box(0, .9, 0, a * 2, 12.8, a * 2, STONE); m.box(0, 2.9, 0, a * 2 + .3, .3, a * 2 + .3, STONE, snow=.05); m.box(0, 12.8, 0, a * 2 + .3, .9, a * 2 + .3, STONE); m.box(0, 13.7, 0, a * 2 + .1, 2.0, a * 2 + .1, STONE2); m.box(0, 15.7, 0, a * 2 + .7, .6, a * 2 + .7, STONE); m.box(0, 16.3, 0, a * 2 + 1.5, .45, a * 2 + 1.5, STONE, snow=.16)
    if not far: [m.box(x, y, z, .04 + (1.3 if x == 0 else 0), 2.6, .04 + (1.3 if z == 0 else 0), STONE2) for y in (4.2, 8.2) for x, z in ((0, -a - .0), (0, a), (-a, 0), (a, 0))]
    return flood(m, lift)
def cv_attic(far):      # over the cornice: a low storey, a balustrade under snow
    m = M(23); R(m, -V / 2, V / 2, -.4, 2.2, .3, STONE); bx(m, -V / 2, V / 2, 2.2, 2.6, 0, .6, STONE, under=True); bx(m, -V / 2, V / 2, 3.7, 3.95, .05, .55, STONE, under=True, snow=.12); bx(m, -V / 2 - .4, -V / 2 + .4, -.4, 3.9, 0, .6, STONE, snow=.14)
    if not far: [m.lathe(x, 2.6, .3, [(.13, 0), (.08, .15), (.15, .45), (.08, .9), (.13, 1.1)], 6, STONE) for x in np.arange(-V / 2 + .75, V / 2 - .5, .46)]; [R(m, x - .95, x + .95, .5, 1.7, .24, STONE2) for x in (-1.0, 1.15)]
    else: R(m, -V / 2, V / 2, 2.6, 3.7, .35, STONE2)
    return flood(m, lambda y: .3 - .04 * y)
def flats(masses, unit=V, y=17.3):      # the flat roofs of a limestone block
    def g(far):
        m = M(25)
        for x, z, n, d in masses: w, e = n * unit / 2, d * unit / 2; m.quad((x - w, y, z - e), (x - w, y, z + e), (x + w, y, z + e), (x + w, y, z - e), SNOW)
        return m
    return g
def ss_crown(far):      # Soldiers and Sailors: over the colonnades a great square drum, and a stepped pyramid of a roof
    m = M(24); y = 0
    m.box(0, -.4, 0, 34, 5, 34, STONE)
    for s in range(4):
        T = Turn([0, 17.05, 0, -17.05][s], [-17.05, 0, 17.05, 0][s], [0, -90, 180, 90][s]); q = M(1)
        for i in range(6): x = -13.75 + i * 5.5; R(q, x - 1.5, x + 1.5, .5, 3.6, -.02, '#ffc983', .9); [R(q, x + e - .07, x + e + .07, .5, 3.6, -.06, STONE2) for e in (-.75, 0, .75)]; bx(q, x - 2.75 - .4, x - 2.75 + .4, -.3, 4.4, -.4, 0, STONE)
        bx(q, 16.1, 17, -.3, 4.4, -.4, 0, STONE); set_in(m, T, q)
    m.box(0, 4.6, 0, 36, .7, 36, STONE, snow=.15); n = 12 if not far else 6; H, w = 5.3, 33.5
    for i in range(n): h = 13.5 / n; m.box(0, H, 0, w, h, w, '#c4b89e'); a = w; w -= 24.5 / n; H += h; m.box(0, H - .02, 0, a, .12, a, SNOW)
    m.box(0, H, 0, 8, 3, 8, STONE, snow=.2); m.box(0, H + 3, 0, 4, 1.2, 4, STONE, snow=.15); m.ball(0, H + 5.2, 0, .8, '#ffd98c', 10, .9); return flood(m, lambda y: .3 - .012 * y)


# ---------------------------------------------------------------------------------------------------------------- Carnegie Mellon
C, CH = 4.4, 13.2      # a bay of cream brick, its height to the eaves
def cbase(m, far):
    bx(m, -C / 2, C / 2, -18, 1.1, -.18, 0, '#b0a99a', snow=.04, sides=not far); [R(m, -C / 2, C / 2, y, y + .06, -.2, '#7f796c') for y in (.4, -.4, -1.2, -2.0, -2.8) if not far]; bx(m, -C / 2 - .42, -C / 2 + .42, 1.1, 12.2, -.32, 0, CREAM, top=False); bx(m, -C / 2, C / 2, 5.55, 5.9, -.22, 0, '#efe4c8', snow=.05, sides=not far); bx(m, -C / 2, C / 2, 9.6, 9.85, -.12, 0, '#efe4c8', sides=not far)
    bx(m, -C / 2, C / 2, 12.2, 12.55, -.3, 0, TERRA, under=True); R(m, -C / 2, C / 2, 12.55, CH, 0, '#6a7f74')
    bx(m, -C / 2, C / 2, CH - .12, CH + .2, -1.75, 0, '#6b4a34', under=True, snow=.12)      # the deep eaves, lit from under
    R(m, -C / 2 - .5, -C / 2 + .5, 11.7, 12.2, -.4, TERRA)
    if not far: [bx(m, x - .11, x + .11, CH - .55, CH - .12, -1.5, 0, '#8a6040', top=False, under=True, glow=.2) for x in np.arange(-C / 2 + .37, C / 2, .733)]; [R(m, -C / 2 - .42, -C / 2 + .42, y, y + .07, -.33, '#b89f70') for y in np.arange(1.7, 11.5, .9)]
clift = lambda y: .06 + .3 * max(0, 1 - max(0, y) / 11) ** 1.2 + (.24 if y > 12 else 0)
def jambs(m, a, b, y0, y1): m.quad((a, y0, 0), (a, y0, .28), (b, y0, .28), (b, y0, 0), SNOW); m.quad((a, y1, .28), (a, y1, 0), (b, y1, 0), (b, y1, .28), '#8d7f60', .2); m.quad((b, y0, 0), (b, y0, .28), (b, y1, .28), (b, y1, 0), '#a8976f', .15); m.quad((a, y0, .28), (a, y0, 0), (a, y1, 0), (a, y1, .28), '#a8976f', .15)
def cm_bay(pat):
    def g(far):
        m = M(30); cbase(m, far); w = 2.5
        opening(m, 0, w, 1.7, 3.9, 5.55, 0, .4, CREAM, False, 10 if not far else 4, (WARM, '#ffe0ac') if pat[0] else (DIM, NIGHT), .95 if pat[0] else .3, C, .22); R(m, -C / 2, C / 2, 1.1, 1.7, 0, CREAM); R(m, -C / 2, C / 2, 5.9, 6.5, 0, CREAM); R(m, -C / 2, C / 2, 9.2, 10.2, 0, CREAM); R(m, -C / 2, C / 2, 11.6, 12.2, 0, CREAM)
        for (y0, y1), k in zip(((6.5, 9.2), (10.2, 11.6)), pat[1:]):
            for a, b in ((-C / 2, -1.3), (-.16, .16), (1.3, C / 2)): R(m, a, b, y0, y1, 0, CREAM)
            for i, (a, b) in enumerate(((-1.3, -.16), (.16, 1.3))): pane(m, a, b, y0, y1, .28, k if i or k != 3 else 2, not far, '#e9e2d0'); far or jambs(m, a, b, y0, y1)
        if not far: [R(m, x - .04, x + .04, 1.7, 5.0, .34, '#e9e2d0') for x in (-.42, .42)]; [R(m, -w / 2, w / 2, y, y + .08, .33, '#e9e2d0') for y in (2.8, 3.9)]; bx(m, -.2, .2, 5.0, 5.5, -.16, 0, '#efe4c8'); [R(m, s * 1.6 - .22, s * 1.6 + .22, 6.9, 8.8, -.04, TERRA) for s in (-1, 1)]
        return flood(m, clift, '#ffdcae', .22)
    return g
def cm_door(far):      # an arched door two storeys tall, a lantern each side, steps
    m = M(31); cbase(m, far); R(m, -C / 2, C / 2, 10.2, 12.2, 0, CREAM); opening(m, 0, 3.0, .4, 7.4, 10.2, -.05, 1.1, '#efe4c8', False, 14 if not far else 7, ('#ffe2b0', '#ffb45c'), .95, C, .42)
    bx(m, -1.5, 1.5, 3.9, 4.4, .75, 1.1, '#efe4c8'); bx(m, -1.3, -.05, .4, 3.8, .85, 1.1, '#5a3420'); bx(m, .05, 1.3, .4, 3.8, .85, 1.1, '#5a3420')
    for s in (-1, 1): R(m, *sorted((s * .3, s * 1.05)), 1.5, 3.3, .82, WARM, .9); bx(m, s * 1.85 - .13, s * 1.85 + .13, 3.0, 3.7, -.62, -.3, '#ffe4b4', glow=1)
    if not far: [R(m, x - .05, x + .05, 4.4, 8.5, 1.0, '#5a3420') for x in (-.75, 0, .75)]; [R(m, -1.5, 1.5, y, y + .08, .98, '#5a3420') for y in (5.7, 7.0)]
    for i in range(4): bx(m, -2.1 - i * .25, 2.1 + i * .25, -6 if i == 3 else .2 - .18 * i, .4 - .18 * i, -1.1 - i * .42, 0, '#c2baa8')
    return flood(m, clift, '#ffdcae', .22)
def cm_corner(far):
    m = M(32); m.box(0, -18, 0, 1.5, 19.1, 1.5, '#b0a99a', snow=.04); m.box(0, 1.1, 0, 1.2, 12.1, 1.2, CREAM); m.box(0, 11.7, 0, 1.4, .85, 1.4, TERRA); m.box(0, 5.55, 0, 1.4, .35, 1.4, '#efe4c8', snow=.05); m.box(0, CH - .12, 0, 3.5, .32, 3.5, '#6b4a34', snow=.12); return flood(m, clift, '#ffdcae', .22)
def hip(nx, nz, unit=C, ov=1.75, k=.42):      # a building's low hipped roof, its eaves where the bays' are
    def g(far):
        m = M(33); w, d = nx * unit / 2 + ov, nz * unit / 2 + ov; h = min(w, d) * k; a = max(0, w - d); b = max(0, d - w); y = CH + .28; t = '#dbe3ee'; m.quad((-w, y, -d), (w, y, -d), (a, y + h, -b), (-a, y + h, -b), t, both=True); m.quad((w, y, d), (-w, y, d), (-a, y + h, b), (a, y + h, b), t, both=True)
        m.quad((w, y, -d), (w, y, d), (a, y + h, b), (a, y + h, -b), t, both=True); m.quad((-w, y, d), (-w, y, -d), (-a, y + h, -b), (-a, y + h, b), t, both=True); m.rod((-a - .1, y + h, -b - .1), (a + .1, y + h, b + .1), .16, .16, 5, '#7f6a5a')
        if not far:
            n = int(max(w, d) // 9)
            for i in range(-n, n + 1):      # vents along the ridge
                if abs(i) % 2: x, z = (i * 4.4, 0) if w > d else (0, i * 4.4); m.box(x, y + h - .3, z, 1.3, 1.5, 1.3, CREAM, snow=.14)
        return m
    return g
def cm_tower(far):      # Hamerschlag Hall: over the great arch a round tower, its ring of windows, its smoking stack's crown
    m = M(34); s = 32 if not far else 16; r = 6.2; m.box(0, CH - .2, 0, 15, 5.2, 15, CREAM); m.box(0, CH + 5, 0, 16, .5, 16, '#efe4c8', snow=.15); y = CH + 5.5
    m.lathe(0, y, 0, [(r + .5, 0, '#efe4c8'), (r + .5, .8, '#efe4c8'), (r, .9), (r, 8.4), (r + .3, 8.5, TERRA), (r + .3, 9.4, TERRA), (r + 1.0, 9.6, '#efe4c8'), (r + 1.0, 10.1, '#efe4c8'), (r + .9, 10.25, SNOW), (r * .8, 10.6, SNOW)], s, CREAM); m.lathe(0, y + 10.4, 0, [(r * .74, 0), (r * .72, 5.4), (r * .8, 5.5, TERRA), (r * .8, 6.3, TERRA), (r * .72, 6.45, SNOW), (r * .55, 6.5, SNOW), (.05, 8.6, SNOW)], s, CREAM)
    for i in range(12):      # arched windows round the drum, small ones above
        a = i * np.pi / 6; T = Turn(np.cos(a) * r, np.sin(a) * r, -90 - np.degrees(a)); q = M(1); X, Y = head(1.7, False, 6)
        for j in range(6): q.add([(X[j + 1], 2, -.12), (X[j], 2, -.12), (X[j], 5.8 + Y[j], -.12), (X[j + 1], 5.8 + Y[j + 1], -.12)], [(0, 0, -1)] * 4, rgb(WARM), [0, 1, 2, 0, 2, 3], .95)
        if not far: R(q, -.05, .05, 2, 6.6, -.18, '#e9e2d0'); R(q, -.85, .85, 4, 4.1, -.18, '#e9e2d0'); R(q, -.85, .85, 5.7, 5.85, -.18, '#e9e2d0')
        bx(q, -1.62 - .3, -1.62 + .3, .9, 8.4, -.34, .3, '#efe4c8'); q.V = [np.array((v[0], v[1] + y, v[2])) for v in q.V]; set_in(m, T, q)
        T = Turn(np.cos(a) * r * .735, np.sin(a) * r * .735, -90 - np.degrees(a)); q = M(1); R(q, -.5, .5, y + 12.0, y + 14.6, -.1, '#ffdc9c', .95); set_in(m, T, q)
    return flood(m, lambda v: .2 + .34 * max(0, 1 - max(0, v - CH) / 26), '#ffdcae', .22)
def cm_portico(far):      # its front on the Mall: one giant arch between piers, a gable over
    m = M(35); W = 13.2; H = 15; opening(m, 0, 7.4, .6, 7.6, H, -1.2, 2.2, CREAM, False, 20 if not far else 10, ('#ffe6b8', '#ffab4c'), .92, W - 1.8, .7)
    for s in (-1, 1): bx(m, *sorted((s * 4.8, s * 6.6)), -6, H, -1.8, 1, '#e8d9b2', top=False); bx(m, *sorted((s * 4.6, s * 6.8)), H - 1.2, H, -2.0, 1, TERRA, under=True); T0, T1 = sorted((s * 3.7, s * 4.8))
    bx(m, -7, 7, H, H + 1.0, -2.1, 1, '#efe4c8', under=True, snow=.12); m.add([(7, H + 1, -1.7), (-7, H + 1, -1.7), (0, H + 5, -1.7)], [(0, 0, -1)] * 3, rgb(CREAM), [0, 1, 2]); [m.quad(*(((-7.3, H + .9, -2.3), (-7.3, H + .9, 4), (0, H + 5.2, 4), (0, H + 5.2, -2.3)) if s < 0 else ((7.3, H + .9, 4), (7.3, H + .9, -2.3), (0, H + 5.2, -2.3), (0, H + 5.2, 4))), SNOW, both=True) for s in (-1, 1)]; m.ring(0, H + 2.4, -1.8, .8, .14, 16, TERRA, sides=4); m.ball(0, H + 2.4, -1.6, .62, '#ffe2a8', 10, .95)
    for x in (-2.2, -.75, .75, 2.2): bx(m, x - .1, x + .1, .6, 10, 1.6, 2.2, '#6b4a34', top=False)
    for y in (4.2, 7.6): bx(m, -3.7, 3.7, y, y + .3, 1.5, 2.2, '#efe4c8')
    for i in range(6): bx(m, -5.2 - i * .3, 5.2 + i * .3, -6 if i == 5 else .4 - .18 * i, .6 - .18 * i, -2.6 - i * .45, 2.2, '#c2baa8')
    return flood(m, lambda y: .2 + .42 * max(0, 1 - max(0, y) / 16), '#ffdcae', .22)


# ---------------------------------------------------------------------------------------------------------------- lawns, paths, plazas
def glyphs(text, size=(64, 11)):      # words as little squares, from the drawing library's own plain letters
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.load_default(11); w = int(f.getlength(text)) + 2; im = Image.new('L', (w, 14), 0); ImageDraw.Draw(im).text((1, 0), text, fill=255, font=f); a = np.array(im) > 110; ys = np.where(a.any(1))[0]; xs = np.where(a.any(0))[0]; return a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
def cm_fence(far):      # the campus fence: repainted every night for sixty years, so its rails are as thick as an arm
    m = M(40); L = 11.0; cols = ['#c8283a', '#f2efe6', '#2b5fae', '#f2efe6', '#2f8a4e']
    for i in range(6): x = -L / 2 + i * L / 5; m.lathe(x, 0, 0, [(.17, 0), (.15, .1), (.15, 1.42), (.1, 1.5), (.01, 1.52)], 8 if not far else 5, cols[i % 5]); m.ball(x, 1.53, 0, .13, SNOW, 6)
    for y, h in ((.42, .2), (1.02, .3)):
        for i in range(5): m.box(-L / 2 + (i + .5) * L / 5, y, 0, L / 5, h, .16, '#a3202c' if i % 2 == 0 else '#b32834', snow=.045)
    m.box(0, .66, -.02, L, .33, .06, '#a3202c'); g = glyphs('WARM  WISHES  &  SNOW  DAYS'); k = L * .94 / g.shape[1]; hh = min(k * 1.1, .66 / g.shape[0])
    if not far:
        for z in (-.085, .085):
            for j, i in zip(*np.where(g)): x = (i - g.shape[1] / 2) * k * (-1 if z < 0 else 1); y = 1.28 - j * hh; q = ((x + k / 2, y - hh, z), (x - k / 2, y - hh, z), (x - k / 2, y, z), (x + k / 2, y, z)); m.quad(*(q if z < 0 else (q[1], q[0], q[3], q[2])), '#fbf6e6', .42)
    return m
def cm_lamp(far):      # a path lamp: a slim post, one round glass
    m = M(41); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.17, 0), (.15, .25), (.07, .4), (.05, 3.3), (.1, 3.36)], s, '#1f2b2a'); m.ball(0, 3.62, 0, .27, '#fff0d0', s + 2, 1); m.lathe(0, 3.82, 0, [(.2, 0), (.15, .08), (.01, .13)], s, SNOW); m.ring(0, 2.5, -.07, .26, .07, 12 if not far else 7, GREEN, lump=.3, sides=4); m.bow(0, 2.3, -.17, .8); return m
def ok_wall(far):      # 4 m of low stone wall, snow on its coping
    m = M(42); m.box(0, -.9, 0, 4.02, 1.5, .42, '#a99f8c'); m.box(0, .6, 0, 4.04, .13, .56, '#c9bfa8', snow=.09)
    if not far: [m.box(x, y, 0, w, .22, .45, c) for x, y, w, c in ((-1.4, .03, .8, '#b8ad97'), (-.3, .3, .9, '#9b917f'), (.9, .05, .7, '#b3a792'), (1.5, .32, .7, '#a0957f'))]
    return m
def ok_hedge(far):      # a clipped yew hedge under snow
    m = M(43); n = 7 if not far else 3
    for i in range(n): x = -1.75 + 3.5 * i / (n - 1); m.lathe(x, -.2, 0, [(.42, 0, '#1b3324'), (.5, .4, '#234430'), (.46, .85, '#2a4f38'), (.3, 1.03, SNOW), (.01, 1.12, SNOW)], 7 if not far else 5, '#234430')
    return m
def ok_bikes(far):      # a rack of bicycles left out in the snow
    m = M(44); n = 5
    for i in range(3 if not far else 2): x = -1.5 + i * 1.5; m.rod((x - .35, 0, 0), (x - .35, .82, 0), .025, .025, 4, '#8b959c'); m.rod((x + .35, 0, 0), (x + .35, .82, 0), .025, .025, 4, '#8b959c'); m.rod((x - .35, .82, 0), (x + .35, .82, 0), .025, .025, 4, '#8b959c')
    for i, c in enumerate(('#c8283a', '#2b5fae', '#e0a52a', '#2f8a4e', '#d9dde0')):
        x = -1.6 + i * .8; w = (x, .34); [m.ring(x, .34, z, .32, .022, 16 if not far else 8, '#1d2024', axis=(1, 0, 0), sides=3) for z in (-.52, .52)]
        for a, b in (((.34, -.52), (.78, -.32)), ((.78, -.32), (.3, .02)), ((.3, .02), (.72, .2)), ((.72, .2), (.34, .52)), ((.3, .02), (.34, .52)), ((.78, -.32), (.72, .2)), ((.78, -.32), (.98, -.38)), ((.72, .2), (.9, .24))): m.rod((x, a[0], a[1]), (x, b[0], b[1]), .022, .022, 4, c)
        m.box(x, .9, .24, .13, .06, .27, '#1d2024', snow=.05); m.rod((x - .22, 1.0, -.38), (x + .22, 1.0, -.38), .018, .018, 4, '#1d2024')
    return m
def ok_carousel(far):      # the plaza's carousel, turned out for Christmas: a striped cone, mirrors, brass poles, horses
    m = M(45); n = 16; r = 6.4; A = np.linspace(0, 2 * np.pi, n + 1); m.lathe(0, 0, 0, [(r + .3, 0, '#7a1f2b'), (r + .3, .42, '#7a1f2b'), (.01, .43, '#c9a070')], 24, '#7a1f2b'); m.lathe(0, .4, 0, [(1.7, 0, '#f0dca8'), (1.7, 4, '#ffe6b4')], 12, '#f0dca8', .6)
    for i in range(n):
        a, b = A[i], A[i + 1]; c = '#b3202a' if i % 2 else '#f6efdc'; p = lambda t, q, y: (np.cos(t) * q, y, np.sin(t) * q); m.quad(p(b, r + .5, 4.5), p(a, r + .5, 4.5), p(a, .25, 7.9), p(b, .25, 7.9), c, .22, both=True); m.quad(p(b, r + .5, 3.75), p(a, r + .5, 3.75), p(a, r + .5, 4.5), p(b, r + .5, 4.5), '#f0c64a' if i % 2 else '#1f3f86', .4, both=True); m.ball(*p(a, r + .55, 4.5), .13, '#fff0c8', 5, 1)
    m.ball(0, 8.2, 0, .4, GOLD, 8, .6); m.lathe(0, 4.35, 0, [(r + .3, 0), (.2, .05)], 16, '#ffdf9e', .75)
    for i in range(12 if not far else 6):
        a = i * 2 * np.pi / (12 if not far else 6); q = 5.1 if i % 2 else 3.7; x, z = np.cos(a) * q, np.sin(a) * q; y = 1.25 + .3 * np.sin(i * 2.3); T = Turn(x, z, np.degrees(-a)); m.rod((x, .4, z), (x, 4.4, z), .04, .04, 5, GOLD); c = ['#f4f1e8', '#8a5a36', '#e9ebee', '#3a3532'][i % 4]; h = M(1); h.lathe(0, 0, 0, [(.05, -.62), (.24, -.45), (.22, 0), (.26, .4), (.06, .6)], 7, c, axis=(0, 0, 1)); h.rod((0, .1, -.5), (0, .72, -.82), .16, .11, 6, c); h.rod((0, .76, -.78), (0, .52, -1.12), .11, .07, 6, c); [h.rod((e, -.1, zz), (e, -.72, zz + dz), .06, .04, 4, c) for e in (-.13, .13) for zz, dz in ((-.4, -.25), (.42, .2))]; h.box(0, .2, .02, .42, .09, .46, RED); h.rod((0, .1, .58), (0, -.4, .8), .07, .02, 4, '#2b2420'); h.V = [np.array((v[0], v[1] + y, v[2])) for v in h.V]; set_in(m, T, h)
    return m
def ok_tent(far):      # the plaza's pavilion: a white tented roof on masts, warm light under it, tables
    m = M(46); r = 8.5; n = 8; A = np.linspace(0, 2 * np.pi, n + 1); p = lambda t, q, y: (np.cos(t) * q, y, np.sin(t) * q)
    for a, b in zip(A, A[1:]):
        m.quad(p(b, r, 3.5), p(a, r, 3.5), p(a, r * .4, 5.3), p(b, r * .4, 5.3), '#fff1d8', .5, both=True); m.quad(p(b, r * .4, 5.3), p(a, r * .4, 5.3), p(a, .3, 8.6), p(b, .3, 8.6), '#fff1d8', .34, both=True); m.rod(p(a, r - .1, 0), p(a, r - .1, 3.6), .08, .08, 6, '#d8dde2'); m.quad(p(b, r, 3.1), p(a, r, 3.1), p(a, r, 3.5), p(b, r, 3.5), '#f6e2ba', .6, both=True)
    m.lathe(0, 0, 0, [(r, .06), (.01, .08)], 16, '#b7ac98'); m.rod((0, 8.4, 0), (0, 10.4, 0), .05, .03, 4, IRON); m.ball(0, 10.4, 0, .25, '#ffd98c', 6, 1)
    for i in range(6 if not far else 3): a = i * 1.047; x, _, z = p(a, 5, 0); m.lathe(x, 0, z, [(.3, .05), (.05, .1), (.05, .74), (.62, .76), (.62, .8), (.01, .81)], 10 if not far else 6, '#e9e4d8'); [m.box(x + np.cos(b) * 1.0, 0, z + np.sin(b) * 1.0, .44, .46, .44, '#2f6a4a') for b in (0, 2.1, 4.2)]; m.ball(x, 1.0, z, .11, '#ffdca0', 5, 1)
    return m
RIM = lambda r, y, n=40: [[round(float(np.cos(a) * r), 2), y, round(float(np.sin(a) * r), 2)] for a in np.linspace(0, 6.2832, n)]


def main():
    for i, pat in enumerate(((2, 1, 1, 2, 3, 1), (1, 2, 0, 1, 2, 3), (0, 3, 2, 1, 1, 0))):
        for k in 'fm': keep(f'cl_{k}{i}', cl_seg(k, pat), 4200)
    keep('cl_p', cl_foot, 4200); keep('cl_t', cl_top('n'), 4200); keep('cl_xt', cl_top('x'), 4200); keep('cl_b', cl_base(False), 4200, glow=[17, '#ffc684', .5]); keep('cl_d', cl_base(True), 4200, glow=[19, '#ffd294', .8])
    for k in ('base', 'f', 'm', 't', 'xt'): keep(f'cl_c{k}', cl_corner(k), 4200)
    keep('cl_core', cl_core, 4200); keep('hc_chapel', hc_chapel, 1500, glow=[34, '#b9a4e0', .55])
    for i, p in enumerate(((2, 1), (1, 2), (3, 0))): keep(f'cv_c{i}', cv_col(p), 1200, glow=[13, '#ffd09a', .22])
    keep('cv_d', cv_col((2, 2), True), 1200, glow=[16, '#ffdcae', .9]); keep('cv_w1', cv_win(1), 1200, glow=[13, '#ffd09a', .22]); keep('cv_w0', cv_win(0), 1200); keep('cv_k', cv_corner, 1200); keep('cv_a', cv_attic, 1200); keep('ss_crown', ss_crown, 1800)
    for i, p in enumerate(((1, 2, 1), (1, 3, 0), (1, 1, 2), (0, 2, 3))): keep(f'cm_b{i}', cm_bay(p), 1000, glow=[11, '#ffd6a0', .3])
    keep('cm_g', low(C, -.18, '#b0a99a'), 1000); keep('cv_g', low(V, -.5, STONE2), 1200); keep('cm_d', cm_door, 1000, glow=[15, '#ffdfb4', .9]); keep('cm_k', cm_corner, 1000); keep('cm_tower', cm_tower, 1600); keep('cm_portico', cm_portico, 1400, glow=[26, '#ffd9a4', .9])
    from oakland import ROOFS, BUILD
    for n, v in BUILD.items():
        if v[3] == 'cl': keep(f'cl_r_{n}', flats(v[4], B, 24.9), 1600)
        if v[3] == 'cv': keep(f'cv_r_{n}', flats(v[4]), 1600)
    for n, (a, b) in ROOFS.items(): keep(n, hip(a, b), 1000)
    keep('cm_fence', cm_fence, 220, .5); keep('cm_lamp', cm_lamp, 230, .5, [13, '#ffe0b4', .85]); keep('ok_wall', ok_wall, 210, 0); keep('ok_hedge', ok_hedge, 200, 0); keep('ok_bikes', ok_bikes, 130, .8)
    keep('ok_carousel', ok_carousel, 420, 0, [22, '#ffcf8c', 1.1], [{'pts': RIM(6.95, 4.55), 'every': .3, 'size': .1}, {'pts': RIM(6.95, 3.72), 'every': .3, 'size': .08}]); keep('ok_tent', ok_tent, 420, 0, [20, '#ffd9a0', 1], [{'pts': RIM(8.55, 3.5), 'every': .35, 'size': .08}])
    out = P('models/pittsburgh/oakland.json'); json.dump({'format': 'street-kit-2', 'note': 'Oakland: tools/pghoakland/oakland_kit.py', 'assets': ASSETS, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    import base64, gzip
    for n, L in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles')
    print(len(ASSETS), 'things,', os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); main()
