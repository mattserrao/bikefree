#!/usr/bin/env python3
"""[uyuni treatment, 24 Dec 2026] The Salar's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z… +z faces the road), three levels each: raked salt cones, cut salt blocks with their
brown year-lines, the quarry, the word on the shore (it reads from both sides: the ride comes home past it), springs with rusty rims, a stairway of salt that leads to the sky, marks of salt along the track.
  python3 tools/uyuni/kit.py      → models/uyuni/flat.json"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SALT, SALT2, DUST, CLAY, TEAL, DEEP, RUST = '#f6f5f0', '#e4e2da', '#cbbfa8', '#b59d80', '#5fb5ad', '#1d5c63', '#b06a3a'


def sheet(m, P, C, up=True):
    """A smooth surface from a grid of points [rows][round] closed round; colours alike."""
    P, C = np.array(P, float), np.array(C, float); R, N = P.shape[:2]; du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    if (n[..., 1].mean() < 0) == up: n = -n
    V, Q = P.reshape(-1, 3), n.reshape(-1, 3); I = [k for j in range(R - 1) for i in range(N) for k in (j * N + i, (j + 1) * N + i, j * N + (i + 1) % N, j * N + (i + 1) % N, (j + 1) * N + i, (j + 1) * N + (i + 1) % N)]
    A = np.array(I).reshape(-1, 3); w = (np.cross(V[A[:, 1]] - V[A[:, 0]], V[A[:, 2]] - V[A[:, 0]]) * Q[A].mean(1)).sum(1) < 0; A[w] = A[w][:, ::-1]; m.add(V, Q, C.reshape(-1, 3), list(A.reshape(-1)))


def cone(m, x, z, r, h, seed):      # a heap as the shovels leave it: a blunt top, a slope a little hollow, lumps at its foot, the raked ring round it
    R = np.random.default_rng(seed); n = (22, 12, 7)[m.l]; prof = ((0, 1), (.10, .965), (.26, .80), (.48, .53), (.70, .27), (.87, .09), (1.0, .0)) if m.l < 2 else ((0, 1), (.3, .74), (.7, .27), (1.0, 0)); a = R.random(5) * 6.283; P, C = [], []
    for q, y in prof:
        row, col = [], []
        for i in range(n):
            t = i / n * 6.28318; k = 1 + q * (.055 * math.sin(3 * t + a[0]) + .04 * math.sin(5 * t + a[1]) + .03 * math.sin(9 * t + a[2])) + (.05 * R.uniform(-1, 1) if .4 < q < 1 and m.l == 0 else 0); hh = h * y * (1 + .05 * math.sin(2 * t + a[3]) * q); row.append((x + math.cos(t) * r * q * k + .06 * r * (1 - q) * math.cos(a[4]), hh - (.10 if q == 1 else 0), z + math.sin(t) * r * q * k)); g = .90 + .10 * y + .03 * math.sin(7 * t + a[1] + y * 9); col.append(rgb(SALT) * g)
        P.append(row); C.append(col)
    sheet(m, P, C)
    if m.l < 2:      # where it was scraped from: the flat's damp grey-tan skin, a hand's breadth lower at the edge
        P = [[(x + math.cos(i / n * 6.28318) * r * k * (1 + .06 * math.sin(4 * i / n * 6.283 + a[2])), y, z + math.sin(i / n * 6.28318) * r * k * (1 + .06 * math.sin(4 * i / n * 6.283 + a[2]))) for i in range(n)] for k, y in ((.93, .05), (1.28, .05), (1.40, .09), (1.52, -.03))]; sheet(m, P, [[rgb(c)] * n for c in ('#e6e1d6', '#e9e5da', SALT, SALT)])


def cones(seed, spots):
    def f(m):
        R = np.random.default_rng(seed)
        for i, (x, z) in enumerate(spots): r = R.uniform(1.25, 1.75); cone(m, x + R.uniform(-.35, .35), z + R.uniform(-.35, .35), r, r * R.uniform(.70, .82), seed * 31 + i)
    return f


def block(m, x, y, z, w, h, d, yaw=0, seed=0, dirt=1.0):      # one cut block: white salt with the thin brown line each wet season left in it
    R = np.random.default_rng(seed); ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a, b, c: (x + a * ca + c * sa, y + b, z - a * sa + c * ca); W, D = w / 2, d / 2; n = (2, 2, 1)[m.l]; cut = sorted(R.uniform(.12, .9, n - 1)) if n > 1 else []; ys = [0, *[v * h for v in cut], h]; bands = []
    for a, b in zip(ys, ys[1:]):
        if n > 1 and b < h: bands += [(a, max(a, b - .024), 0), (max(a, b - .024), b, 1)]
        else: bands.append((a, b, 0))
    for a, b, k in bands:
        if b - a < .004: continue
        c = rgb(CLAY) * R.uniform(.9, 1.1) if k else rgb(SALT if R.random() > .35 else SALT2) * R.uniform(.92, 1.0); c = c * (1 - .10 * dirt * (a < .05))
        for (p, q) in (((-W, -D), (W, -D)), ((W, -D), (W, D)), ((W, D), (-W, D)), ((-W, D), (-W, -D))): m.quad(T(q[0], a, q[1]), T(p[0], a, p[1]), T(p[0], b, p[1]), T(q[0], b, q[1]), c)
    m.quad(T(-W, h, -D), T(-W, h, D), T(W, h, D), T(W, h, -D), rgb(SALT) * R.uniform(.96, 1.0))


def stack(m, x, z, nx, ny, nz, yaw=0, seed=0, gone=.0, s=(.86, .42, .56)):      # courses of them, the joints broken, some taken from the top
    R = np.random.default_rng(seed); ca, sa = math.cos(yaw), math.sin(yaw)
    for j in range(ny):
        for i in range(nx):
            for k in range(nz):
                if j >= ny - 2 and R.random() < gone: continue
                if m.l and 0 < i < nx - 1 and 0 < k < nz - 1 and j < ny - 1: continue
                a = (i - (nx - 1) / 2 + (.22 if j % 2 else -.0)) * (s[0] + .015); c = (k - (nz - 1) / 2) * (s[2] + .015); block(m, x + a * ca + c * sa, j * s[1] - (.03 if j == 0 else 0), z - a * sa + c * ca, s[0] * R.uniform(.95, 1), s[1] * (.985 if j else 1.09), s[2] * R.uniform(.95, 1), yaw + R.uniform(-.03, .03), seed * 97 + i * 13 + j * 7 + k)


def bloques(m): stack(m, -1.7, 0, 3, 3, 2, .05, 3, .35); stack(m, 2.1, .3, 3, 2, 2, -.12, 4, .25); block(m, .2, -.02, 1.5, .62, .3, .42, .5, 9); block(m, 3.6, -.02, 1.3, .62, .3, .42, -.7, 10)
def cantera(m):      # the quarry: the skin lifted off in a long bed, blocks sawn and stood on edge to dry, stacks ready for the lorry
    m.quad((-9, .10, -1.6), (-9, .10, 4.6), (7.5, .10, 4.6), (7.5, .10, -1.6), rgb('#e2d9c8')); R = np.random.default_rng(5)
    for a, b in (((-9, -1.6), (7.5, -1.6)), ((7.5, -1.6), (7.5, 4.6)), ((7.5, 4.6), (-9, 4.6)), ((-9, 4.6), (-9, -1.6))):      # a raised lip of broken crust round it
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(int(L / (.7, 1.4, 3)[m.l])): t = (i + .5) * (.7, 1.4, 3)[m.l] / L; block(m, a[0] + (b[0] - a[0]) * t + R.uniform(-.1, .1), -.03, a[1] + (b[1] - a[1]) * t + R.uniform(-.1, .1), R.uniform(.35, .7) * (1, 1.8, 4)[m.l], R.uniform(.17, .28), R.uniform(.3, .5), math.atan2(-(b[1] - a[1]), b[0] - a[0]) + R.uniform(-.3, .3), 200 + i)
    for i in range((9, 9, 5)[m.l]):
        for k in range(3): block(m, -7.8 + i * .95 * (1, 1, 1.8)[m.l], 0, .1 + k * 1.15, .30, .44, .62, .08 * R.uniform(-1, 1), 300 + i * 3 + k)
    stack(m, 3.2, .6, 3, 4, 2, .04, 21, .3); stack(m, 4.6, 3.1, 3, 3, 1, .1, 22, .4); stack(m, -4.5, 3.9, 4, 1, 1, 0, 23, .2)


GLYPH = {'S': ('111', '100', '111', '001', '111'), 'A': ('111', '101', '111', '101', '101'), 'L': ('100', '100', '100', '100', '111'), 'R': ('110', '101', '110', '101', '101')}
def letras(m):      # SALAR in salt blocks on a plinth; the same word again on the back
    c = .62; W = 5 * 3 * c + 4 * c * .95; R = np.random.default_rng(8)
    for i in range(int((W + 2.4) / 1.24)): block(m, -(W + 1.2) / 2 + i * 1.24 + .1, -.04, 0, 1.22, .55, 2.0, 0, 400 + i)
    m.box(0, .5, 0, W + .9, 5 * c + .5, .34, SALT2)
    for side in (1, -1):
        for n, g in enumerate('SALAR'):
            for r, row in enumerate(GLYPH[g]):
                for q, b in enumerate(row):
                    if b == '1': x = -W / 2 + n * (3 * c + c * .95) + (q + .5) * c; m.box(side * x, .75 + (4 - r) * c, side * .30, c * 1.0, c * 1.0, .30, rgb(('#2f6f9a', '#c8482f', '#e0a22c', '#2f8f6a', '#8a3f7a')[n]) * R.uniform(.93, 1.05))


def ojo(m):      # springs where the water under the crust breaks through: a rim of cauliflower salt, iron-red stains, clear water going down into the dark
    n = (34, 20, 12)[m.l]
    for x, z, r, s in ((0, 0, 2.7, 1), (5.2, 1.6, 1.25, 2), (-4.6, 2.3, .85, 3), (2.6, 4.3, .6, 4)):
        a = np.random.default_rng(s).random(4) * 6.283; k = lambda t: 1 + .13 * math.sin(2 * t + a[0]) + .08 * math.sin(3 * t + a[1]) + .05 * math.sin(7 * t + a[2]); b = lambda t: .6 + .4 * math.sin(11 * t + a[3]) * math.sin(4 * t + a[1])
        rows = ((.02, .10, DEEP), (.42, .10, DEEP), (.70, .102, TEAL), (.86, .104, '#a9d8cc'), (.93, .11, '#d9a35c'), (1.0, .16, RUST), (1.08, .22, '#ecd9c0'), (1.22, .18, SALT), (1.5, .09, '#efe3d2'), (1.95, -.03, SALT)); P = [[(x + math.cos(t) * r * q * k(t), y * (b(t) if .97 < q < 1.4 else 1), z + math.sin(t) * r * q * k(t)) for t in (i / n * 6.28318 for i in range(n))] for q, y, _ in rows]; sheet(m, P, [[rgb(c)] * n for _, _, c in rows])


def escalera(m):      # a stairway of salt blocks into the air, eleven steps, wide enough for two; it leads along +x so that the ride sees its side
    st, ri, wd = .46, .30, 1.9; N = 13
    for i in range(N):
        for j in range(i + 1) if m.l == 0 else (range(max(0, i - 1), i + 1) if m.l == 1 else (i,)):
            if j < i - 5 and i > 6: continue      # (hollow under its upper half: an arch through it)
            for k in range(3 if m.l < 2 else 1): block(m, -N * st / 2 + (i + .5) * st, j * ri - (.03 if j == 0 else 0), ((k - 1) * wd / 3) if m.l < 2 else 0, st * .99, ri * (1.0 if j else 1.1), wd / (3 if m.l < 2 else 1) * .985, 0, 500 + i * 17 + j * 5 + k)
    x = N * st / 2
    for i in range(-1, 2): block(m, -x - .9 + i * .1, -.03, i * .75, .8, .14, .7, .1 * i, 710 + i)


def hito(m):      # a mark beside the track: five blocks, one on another, a strip of cloth on a stick
    for j, (w, h) in enumerate(((.62, .30), (.54, .28), (.44, .26), (.34, .24))[: (4, 4, 2)[m.l]]): block(m, .02 * math.sin(j * 2.1), sum((.30, .28, .26, .24)[:j]) - (.03 if j == 0 else 0), .02 * math.cos(j), w, h, w * .82, j * .5, 800 + j)
    if m.l < 2:
        m.rod((0, .9, 0), (.05, 2.0, .02), .018, .014, 5, '#7a6248')
        for i in range(4): a, b = i * .13, (i + 1) * .13; m.quad((.05 + a, 1.94 + .03 * math.sin(i * 1.4), .02 + .05 * math.sin(i * 1.7)), (.05 + b, 1.93 + .03 * math.sin(i * 1.4 + 1.4), .02 + .05 * math.sin(i * 1.7 + 1.7)), (.05 + b, 1.70 + .03 * math.sin(i * 1.4 + 1.4), .02 + .05 * math.sin(i * 1.7 + 1.7)), (.05 + a, 1.70 + .03 * math.sin(i * 1.4), .02 + .05 * math.sin(i * 1.7)), '#d0452f', both=True)


def escombro(m):      # crust pushed up and broken where two sheets met: slabs leaning on each other, in a line
    R = np.random.default_rng(12)
    for i in range((26, 14, 7)[m.l]): x = -7 + 14 * (i + .5) / (26, 14, 7)[m.l]; h = (.18 + .42 * math.exp(-(x / 3.6) ** 2)) * R.uniform(.6, 1.1); w = R.uniform(.4, .95); t = R.uniform(.5, 1.1); q = R.choice((-1, 1)); y = R.uniform(-.5, .5); z = .35 * math.sin(x * .8); c, s = math.cos(y), math.sin(y); T = lambda a, b, d: (x + a * c + d * s, b, z - a * s + d * c); d = h / math.tan(t) * q; col = rgb(SALT) * R.uniform(.92, 1); m.quad(T(-w / 2, -.04, 0), T(w / 2, -.04, 0), T(w / 2 * .8, h, d), T(-w / 2 * .85, h, d), col, both=True); m.quad(T(-w / 2, -.04, .1 * q), T(w / 2, -.04, .1 * q), T(w / 2 * .8, h - .03, d + .1 * q), T(-w / 2 * .85, h - .03, d + .1 * q), col * .95, both=True); m.quad(T(-w / 2 * .85, h, d), T(w / 2 * .8, h, d), T(w / 2 * .8, h - .03, d + .1 * q), T(-w / 2 * .85, h - .03, d + .1 * q), rgb(SALT), both=True)


def quinua(m):      # a strip of royal quinoa, ripe: stalks with ragged plumes from straw to dark red, in drilled rows with gaps. 22 by 9 m
    R = np.random.default_rng(31); rows, step = ((13, .40), (8, .8), (4, 2.2))[m.l]; cols = ('#9c4a34', '#b8763c', '#7f3340', '#bfa05c', '#a65a38', '#c48a52')
    for r in range(rows):
        z = -4.3 + 8.6 * r / (rows - 1); x = -11.0
        while x < 11:
            h = R.uniform(.7, 1.3); k0 = (1, 1.8, 3.8)[m.l]; c = rgb(cols[int(np.clip(R.normal(2.5 + 1.6 * math.sin(x * .5 + r * .3), 1.1), 0, 5))]) * R.uniform(.75, 1.1); px, pz = x + R.uniform(-.14, .14), z + R.uniform(-.2, .2); lx, lz = R.uniform(-.16, .16), R.uniform(-.12, .12)
            for k in range((3, 2, 1)[m.l]):
                t = R.uniform(0, 3.14); w = R.uniform(.07, .13) * k0; u = (math.cos(t) * w, math.sin(t) * w); y0, y1 = h * R.uniform(.34, .5), h * R.uniform(.85, 1.15); ox, oz = lx * k + R.uniform(-.09, .09), lz * k + R.uniform(-.09, .09)
                m.quad((px - u[0] * .3, 0, pz - u[1] * .3), (px + u[0] * .3, 0, pz + u[1] * .3), (px + ox + u[0] * .6, y0 + .1, pz + oz + u[1] * .6), (px + ox - u[0] * .6, y0 + .1, pz + oz - u[1] * .6), rgb('#8c8250') * R.uniform(.75, 1.05), both=True)
                m.quad((px + ox - u[0], y0, pz + oz - u[1]), (px + ox + u[0] * .8, y0 + .05, pz + oz + u[1] * .8), (px + ox + lx + u[0] * .45, y1, pz + oz + lz + u[1] * .45), (px + ox + lx - u[0] * .3, y1 - .06, pz + oz + lz - u[1] * .3), c * R.uniform(.85, 1.12), both=True)
            x += step * R.uniform(.7, 1.3) + (R.random() < .03) * .8


def charco(m):      # a salt pond on the plain: a white crust round a skin of brine, pink where the algae live
    n = (40, 24, 14)[m.l]; a = np.random.default_rng(17).random(4) * 6.283; k = lambda t: 1 + .20 * math.sin(2 * t + a[0]) + .10 * math.sin(3 * t + a[1]) + .05 * math.sin(7 * t + a[2])
    rows = ((.02, .16, '#8fb0b6'), (.35, .16, '#9ab7ba'), (.62, .162, '#c4bcb8'), (.76, .164, '#d6b9ae'), (.82, .19, '#ece2d8'), (.90, .24, SALT), (1.02, .20, SALT), (1.18, .10, '#e6dac6'), (1.36, -.12, '#cdb898'))
    sheet(m, [[(math.cos(t) * 15 * q * k(t), y, math.sin(t) * 6.6 * q * k(t)) for t in (i / n * 6.28318 for i in range(n))] for q, y, _ in rows], [[rgb(c)] * n for _, _, c in rows])


def ruina(m):      # a herder's house given up: thick adobe walls, no roof, a gable with its window full of sky, a low wall round the yard
    A, B = '#9c8068', '#8e735c'; m.wall((-4, -2.6), (4, -2.6), -.6, 2.5, A, .5, [(1.1, 2.0, 0, 1.9, 0)], .035, 1); m.wall((-4, 2.6), (4, 2.6), -.6, 2.1, B, .5, [(5.2, 6.1, .9, 1.7, 0)], .035, 2)
    for x in (-4, 4): m.wall((x, -2.6), (x, 2.6), -.6, 2.6, A, .5, [(2.1, 2.9, 1.0, 1.8, 0)], .035, 3)
    for i, (w, y) in enumerate(((4.4, 2.6), (3.1, 3.0), (1.8, 3.4), (.8, 3.75))): m.box(4, y - .02, 0, .5, .42, w, rgb(A) * (1 - .03 * i))
    R = np.random.default_rng(4)
    for i in range((46, 26, 10)[m.l]): t = i / (46, 26, 10)[m.l]; x, z = (-10 + 20 * t, 7.5 + .5 * math.sin(t * 9)) if t < .62 else (-10 + 20 * .62 + (t - .62) * 16, 7.4 - (t - .62) * 20); m.box(x, -.3, z, R.uniform(.45, .8) * (1, 1.6, 3)[m.l], R.uniform(.75, 1.15), R.uniform(.4, .6), rgb('#8f7a64') * R.uniform(.8, 1.12), R.uniform(-.4, .4))
    for x, z in ((-1.5, 4.4), (2.8, 5.0), (-6, .4)): m.box(x, -.2, z, .7, .45, .5, B, x)


def molino(m):      # a wind pump by its trough
    H = 9.0
    for a in range(4): x, z = ((-1, -1), (1, -1), (1, 1), (-1, 1))[a]; x2, z2 = ((-1, -1), (1, -1), (1, 1), (-1, 1))[(a + 1) % 4]; m.rod((x * 1.25, -.3, z * 1.25), (x * .16, H, z * .16), .055, .04, 5, '#8d9294'); [m.rod((x * (1.25 - 1.09 * q), H * q, z * (1.25 - 1.09 * q)), (x2 * (1.25 - 1.09 * (q + .22)), H * (q + .22), z2 * (1.25 - 1.09 * (q + .22))), .028, .028, 4, '#8d9294') for q in (.04, .30, .56) if m.l < 2]
    N = (18, 12, 8)[m.l]
    for i in range(N): a = i / N * 6.28318; c, s = math.cos(a), math.sin(a); c2, s2 = math.cos(a + 4.6 / N), math.sin(a + 4.6 / N); m.quad((.45 * c, H + .45 * s, .42), (1.75 * c, H + 1.75 * s, .36), (1.75 * c2, H + 1.75 * s2, .50), (.45 * c2, H + .45 * s2, .50), rgb('#c9cdca') * (.85 + .15 * (i % 2)), both=True)
    m.quad((0, H - .55, -.6), (0, H - .3, -2.6), (0, H + .75, -2.6), (0, H + .35, -.6), '#b5472f', both=True); m.rod((0, H, .4), (0, H, -.8), .07, .07, 6, '#6d7274'); m.box(2.8, -.2, .6, 3.0, .75, 1.1, '#b9b2a4'); m.box(2.8, .5, .6, 2.7, .06, .85, '#6fa0ad'); m.lathe(-2.8, -.3, 0, [(1.35, 0), (1.35, 1.9), (1.28, 1.95), (.1, 2.05)], (18, 12, 8)[m.l], '#a8aeb0')


KIT = {'uy_quinua': quinua, 'uy_charco': charco, 'uy_ruina': ruina, 'uy_molino': molino, 'uy_conosa': cones(3, [(x, z) for x in (-9, -3, 3, 9) for z in (0, 5.6, 11.2)]), 'uy_conosb': cones(7, [(x + (1.5 if z > 3 else 0), z) for x in (-8, -2.4, 3.2, 8.8) for z in (0, 6.2)]), 'uy_bloques': bloques, 'uy_corte': cantera, 'uy_letras': letras, 'uy_ojo': ojo, 'uy_escalera': escalera, 'uy_hito': hito, 'uy_escombro': escombro}


def split_hut():
    """The keeper's hut stood in the island's own model and wore its rock like a skin: it becomes a model of its own, an_cabana, set at the same place (once; run again after tools/blender/andes/salar.py)."""
    import base64
    f = os.path.join(ROOT, 'models/andes/salar.json'); D = json.load(open(f)); A = D['assets']
    if 'an_cabana' in A: return
    for l in ('', '-lod1', '-lod2'):
        a = A['an_isla' + l]; n = a['triangles']; P = np.frombuffer(base64.b64decode(a['position']), np.int16).reshape(n, 3, 3) / D['positionScale']; lo, hi = P.min(1), P.max(1); q = (lo[:, 0] > 5.2) & (hi[:, 0] < 12.8) & (lo[:, 2] > -36.2) & (hi[:, 2] < -30.4); hut, isle = {}, {}
        for k, v in a.items():
            if isinstance(v, str): b = np.frombuffer(base64.b64decode(v), np.uint8).reshape(n, -1); hut[k] = base64.b64encode(b[q].tobytes()).decode(); isle[k] = base64.b64encode(b[~q].tobytes()).decode()
            else: hut[k], isle[k] = int(q.sum()), int((~q).sum())
        A['an_isla' + l], A['an_cabana' + l] = isle, hut
    json.dump(D, open(f, 'w'), separators=(',', ':')); print('an_cabana', A['an_cabana']['triangles'])


def main():
    split_hut()
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:14}', *T)
    out = os.path.join(ROOT, 'models/uyuni/flat.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Salar de Uyuni (uyuni treatment, 24 Dec 2026) — tools/uyuni/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
