#!/usr/bin/env python3
"""Big Sur's own models, in numpy, in the placed models' format, three levels each; front −z.
  rock: bs_rock_wornrock a-e (heaps of dark broken granite), bs_crag_wornrock a-c (a ledge of it standing out of a slope), bs_skerry_wornrock a b (rocks in the surf), bs_sealions_wornrock
  green: bs_iceplant (a mat of it in flower), bs_poppies, bs_calla
  built: bs_highlands (the inn over the start), bs_wall and bs_lantern, bs_barn, bs_ranch, bs_school, bs_mailrow, bs_windmill, bs_corral, bs_fence, bs_viewwall, bs_light (Point Sur's lighthouse and its houses)
  valley: bs_riverinn, bs_store, bs_cabin, bs_chairs, bs_gate (the arch at the turn), bs_giant (an old redwood's foot), bs_log
  small: bs_piano, bs_otters, bs_boat, bs_cabrio
  python3 tools/bigsur/kit.py      → models/bigsur/coast.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M, rgb
from bigsur.kitlib import pack, bed, SCALE, ROOT, mix, arr, hexed
TAU = 2 * math.pi
STONE, STONED, STONEL, SHAKE, SHAKED, CEDAR, CEDARD, REDW, TRIM, GLASS, LIT, IRON, WHITE = '#8c8172', '#6f6557', '#a69a86', '#6b5644', '#54422f', '#8f5a3a', '#6e432b', '#9a5b3c', '#e9dfca', '#2f3a42', '#ffd08a', '#33373a', '#f2ece0'
DARK, DARKB, DARKC, LICHEN = '#5d564f', '#6d6459', '#4c4742', '#9a8f6d'
LEAF, LEAFD, LEAFL = '#5f7a3c', '#435a2c', '#7f9a4c'
seg = lambda far, a, b, c: (a, b, c)[far]


# ------------------------------------------------------------------------------------------------------------ rock
def rock(m, x, y, z, rx, ry, rz, seed, col, far, cuts=9):
    """one block of broken granite: a rough ball cut flat on many sides, angular, dark at its foot"""
    n, k = seg(far, (14, 9), (9, 6), (6, 4)); q = np.random.default_rng(seed); D = []
    for _ in range(cuts): v = q.normal(size=3); v[1] *= .7; v /= np.linalg.norm(v); D.append((v, q.uniform(.52, .86)))
    turn = q.uniform(0, TAU); P = []; C = []
    for j in range(k + 1):
        t = math.pi * j / k
        for i in range(n):
            a = TAU * (i + .5 * (j % 2)) / n; v = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
            for c, d in D: e = v @ c - d; v = v - c * max(0, e)
            X, Y, Z = v * (rx, ry, rz); P.append((x + X * math.cos(turn) + Z * math.sin(turn), y + Y, z - X * math.sin(turn) + Z * math.cos(turn))); up = v[1]; C.append(np.clip(arr(mix(col, LICHEN, .30 * max(0, up) * q.uniform(.3, 1.3))) * (.70 + .34 * (up * .5 + .5)) * q.uniform(.93, 1.07), 0, 255))
    P = np.array(P); mid = np.array((x, y, z))
    for j in range(k):      # (each face its own light: broken, not worn)
        for i in range(n):
            a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i
            for T in ((a, b, c), (a, c, d)):
                g = np.cross(P[T[1]] - P[T[0]], P[T[2]] - P[T[0]]); L = np.linalg.norm(g)
                if L < 1e-6: continue
                if g @ (P[T[0]] + P[T[1]] + P[T[2]] - 3 * mid) < 0: T = T[::-1]; g = -g
                m.add([P[v] for v in T], [g / L] * 3, np.array([C[v] for v in T]), [0, 1, 2])


def tube(m, pts, radii, n, col, belly=None):
    """one closed skin through a row of points: a beast's body, a log"""
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; V, N, C, I = [], [], [], []
    for i, (p, t, r) in enumerate(zip(P, T, radii)):
        s_ = np.cross(t, (0, 1, 0)); s_ = s_ / (np.linalg.norm(s_) + 1e-9) if np.linalg.norm(s_) > .05 else np.array((1., 0, 0)); u = np.cross(s_, t)
        for k in range(n): a = TAU * k / n; d = s_ * math.cos(a) + u * math.sin(a); V.append(p + d * r); N.append(d); C.append(rgb(belly if belly and math.sin(a) < -.4 else col))
    for i in range(len(P) - 1):
        for k in range(n):
            a, b, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k; g = np.cross(V[b] - V[a], V[d] - V[a]); I += [a, b, c, a, c, d] if g @ (N[a] + N[b]) > 0 else [a, c, b, a, d, c]
    for e, i0 in ((-1, 0), (1, (len(P) - 1) * n)):      # its two ends closed
        k0 = len(V); V.append(P[0 if e < 0 else -1]); N.append(T[0 if e < 0 else -1] * e); C.append(rgb(col))
        for k in range(n): a, b = i0 + k, i0 + (k + 1) % n; g = np.cross(V[a] - V[k0], V[b] - V[k0]); I += [k0, a, b] if g @ N[k0] > 0 else [k0, b, a]
    m.add(V, N, np.array(C), I)


def tuft(m, x, y, z, k, far, col=LEAF, n=8):
    if far == 2: return
    for _ in range(n if not far else n // 2):
        a, h, s = m.R.uniform(0, TAU), m.R.uniform(.4, .9) * k, m.R.uniform(.10, .2) * k; dx, dz = math.cos(a) * k * .6, math.sin(a) * k * .6
        m.quad((x - s, y - .05, z), (x + s, y - .05, z), (x + dx + s * .5, y + h, z + dz), (x + dx - s * .5, y + h, z + dz), mix(col, '#a9a060', m.R.uniform(0, .5)), both=True)


def heap(seed, parts, green=2):
    def f(far):
        m = M(seed)
        for i, (x, z, r, h) in enumerate(parts): rock(m, x, h * .30, z, r, h * .62, r * m.R.uniform(.75, 1.1), seed * 7 + i, (DARK, DARKB, DARKC)[(i + seed) % 3], min(2, far + (r < 1)))
        for _ in range(green): a = m.R.uniform(0, TAU); x, z, r, h = parts[m.R.integers(len(parts))]; tuft(m, x + math.cos(a) * r, 0, z + math.sin(a) * r, .8, far, LEAFD)
        return m
    return f


def crag(seed, L, H, D):
    """a ledge of rock standing out of a bank: beds of it, broken, stepping back, the slope's own earth lying on its shoulders; its foot well in the ground; the bank behind (+z)"""
    def f(far):
        m = M(seed); r = m.R; n = seg(far, 6, 5, 4)
        for i in range(n):      # (great broken blocks, wider than tall, leaning on each other)
            u = (i + .5) / n * 2 - 1 + r.uniform(-.06, .06); h = H * (1 - .75 * abs(u) ** 1.8) * r.uniform(.70, 1.0) + .5; w = L / n * r.uniform(.95, 1.35)
            rock(m, u * L / 2, h * .10, D * .12 * abs(u) + r.uniform(-.7, .7), w, h * .80, D * .60, seed * 13 + i, (DARKB, DARK, DARKC)[i % 3], far, 12)
            if far < 2: rock(m, u * L / 2 + r.uniform(-1.5, 1.5), h * .42, D * .55, w * .95, h * .62, D * .55, seed * 17 + i, (DARK, DARKB)[i % 2], far + 1, 9); rock(m, u * L / 2 + r.uniform(-1.8, 1.8), .1, -D * .62 + r.uniform(-.4, .4), w * .42, h * .24, w * .4, seed * 19 + i, (DARKB, DARKC)[i % 2], far + 1, 9)
        for _ in range(seg(far, 6, 3, 0)): u = r.uniform(-.9, .9); tuft(m, u * L / 2, H * (1 - u * u) * .72, D * .2, 1.1, far, LEAFD if r.random() < .6 else LEAF)
        return m
    return f


def sealion(m, x, y, z, yaw, col, up, far, k=1.):
    c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v, w: (x + (u * c + w * s) * k, y + v * k, z + (-u * s + w * c) * k); n = seg(far, 8, 5, 4)
    pts = [(0, .16, 1.25, .05), (0, .26, .8, .26), (0, .38, .15, .42), (0, .48 + up * .35, -.45, .36), (0, .55 + up * .95, -.72, .22), (0, .62 + up * 1.15, -.95, .17), (0, .60 + up * 1.18, -1.25, .05)]
    tube(m, [at(*a[:3]) for a in pts], [a[3] * k for a in pts], n, col)
    for q in (-1, 1): m.quad(at(q * .3, .4, -.4), at(q * .3, .35, -.05), at(q * .85, .0, .1), at(q * .8, .0, -.35), col, both=True); m.quad(at(q * .05, .15, 1.1), at(q * .05, .12, 1.3), at(q * .4, .02, 1.6), at(q * .3, .02, 1.35), col, both=True)


def sealions(far):
    m = M(31); parts = [(0, 0, 5.4, 3.2), (4.8, 1.6, 3.6, 2.2), (-4.6, -1.2, 3.4, 2.4), (1.5, -3.4, 3.0, 1.6)]
    for i, (x, z, r, h) in enumerate(parts): rock(m, x, 0, z, r, h * .55, r * .8, 300 + i, (DARK, DARKC, DARKB, DARK)[i], far, 5)
    for i, (x, y, z, a, u) in enumerate(((-1.8, 1.55, -.6, .4, .8), (.3, 1.6, .8, 2.3, .25), (1.6, 1.6, -.9, -.6, .9), (4.4, 1.1, 1.4, 1.2, .5), (5.9, 1.0, .9, 3.0, .85), (-4.4, 1.15, -1.0, 1.9, .15), (-5.6, 1.1, -.4, .2, .8), (1.6, .75, -3.2, .3, .6), (-.4, 1.62, 2.0, 1.1, .1))): sealion(m, x, y, z, a, ('#6b4a33', '#4a3428', '#8a6242')[i % 3], u, far, 1.35)
    return m


# ------------------------------------------------------------------------------------------------------------ flowers
def iceplant(seed, pink):
    """five metres of ice plant: a low swelling mat of fat leaves, starred with flowers"""
    def f(far):
        m = M(seed); r = m.R; n = seg(far, 11, 7, 4); W, D = 5.4, 2.9; hh = lambda u, v: .30 * max(0, 1 - u * u) ** .5 * max(0, 1 - v * v) ** .5 * (1 + .35 * math.sin(u * 7 + seed) * math.cos(v * 6)) - .05
        G = [[np.array((u * W / 2 * (1 + .10 * math.sin(v * 5 + seed)), hh(u, v), v * D / 2 * (1 + .14 * math.sin(u * 4 + seed)))) for u in np.linspace(-1, 1, n + 1)] for v in np.linspace(-1, 1, n // 2 + 2)]
        for a, b in zip(G[:-1], G[1:]):
            for i in range(n): m.quad(a[i], b[i], b[i + 1], a[i + 1], mix(('#6b7f3e', '#8a6a3a', '#58702f')[r.integers(3)], pink, r.uniform(.05, .35) if far < 2 else .45), both=False)
        for _ in range(seg(far, 150, 44, 0)):
            u, v = r.uniform(-.92, .92), r.uniform(-.9, .9)
            if u * u + v * v > .95: continue
            y = hh(u, v) + .05; x, z = u * W / 2, v * D / 2; s = r.uniform(.055, .10) * (1.7 if far else 1); a = r.uniform(0, 1.5); ca, sa = math.cos(a) * s, math.sin(a) * s; c = mix(pink, '#ffffff', r.uniform(0, .25)); m.quad((x - ca, y, z - sa), (x + sa, y + .02, z - ca), (x + ca, y, z + sa), (x - sa, y + .02, z + ca), c, both=True)
        return m
    return f


def bloom(seed, cols, n0, tall, W=4.6, D=2.4):
    """a patch of wildflowers, each a little cup on its stalk"""
    def f(far):
        m = M(seed); r = m.R
        for _ in range(seg(far, n0, n0 // 3, n0 // 9)):
            a, q = r.uniform(0, TAU), r.random() ** .6; x, z = math.cos(a) * q * W / 2, math.sin(a) * q * D / 2; h = tall * r.uniform(.6, 1.1); s = (.075, .13, .26)[far] * r.uniform(.8, 1.25); c = mix(cols[r.integers(len(cols))], '#ffffff', r.uniform(0, .12))
            if not far: m.quad((x - .012, -.05, z), (x + .012, -.05, z), (x + .01, h, z), (x - .01, h, z), LEAF, both=True)
            t = r.uniform(0, 1.5); ca, sa = math.cos(t) * s, math.sin(t) * s; m.quad((x - ca, h + s * .5, z - sa), (x + sa, h, z - ca), (x + ca, h + s * .5, z + sa), (x - sa, h, z + ca), c, both=True)
        for _ in range(seg(far, 26, 9, 0)): a, q = r.uniform(0, TAU), r.random() ** .5; tuft(m, math.cos(a) * q * W / 2, 0, math.sin(a) * q * D / 2, .30, far, LEAFL, 3)
        return m
    return f


def calla(far):
    """wild calla lilies: a clump of great leaves and white trumpets"""
    m = M(41); r = m.R
    for _ in range(seg(far, 30, 14, 7)):
        a, q = r.uniform(0, TAU), r.uniform(.1, 1.0); x, z = math.cos(a) * q, math.sin(a) * q * .8; h = r.uniform(.5, .85); w = r.uniform(.14, .22); dx, dz = math.cos(a) * .3, math.sin(a) * .3; px, pz = -math.sin(a) * w, math.cos(a) * w; c = mix(LEAFD, '#3f7a35', r.uniform(.2, .9))
        m.quad((x, 0, z), (x + dx * .6 + px, h * .75, z + dz * .6 + pz), (x + dx * 1.5, h, z + dz * 1.5), (x + dx * .6 - px, h * .75, z + dz * .6 - pz), c, both=True)
    for _ in range(seg(far, 12, 8, 5)):
        a, q = r.uniform(0, TAU), r.uniform(0, .95); x, z = math.cos(a) * q, math.sin(a) * q * .8; h = r.uniform(.8, 1.12); m.rod((x, .2, z), (x, h - .1, z), .014, .014, 3, '#7fa04c'); s = 1.25
        m.lathe(x, h - .1, z, [(.02 * s, 0), (.05 * s, .08 * s), (.10 * s, .17 * s), (.17 * s, .22 * s)], seg(far, 9, 6, 4), '#fbf8ee'); m.quad((x - .1, h + .1, z), (x + .1, h + .1, z), (x + .03, h + .32, z + .05), (x - .03, h + .32, z + .05), '#fbf8ee', both=True); far < 2 and m.rod((x, h - .02, z), (x, h + .14, z), .02, .015, 4, '#f0c02c')
    return m


# ------------------------------------------------------------------------------------------------------------ buildings
def roof(m, x, z, w, d, y, h, col, over=.6, edge=None, ridge='x', gable=None, thick=.18):
    """a pitched roof over w (x) by d (z), its underside and its edge boards; gable: the colour of its two ends"""
    W, D = w / 2 + over, d / 2 + over; e = edge or mix(col, '#2c241c', .35)
    if ridge == 'x':
        k = h * over / (d / 2); a = [(x - W, y - k, z - D), (x + W, y - k, z - D), (x + W, y + h, z), (x - W, y + h, z)]; b = [(x + W, y - k, z + D), (x - W, y - k, z + D), (x - W, y + h, z), (x + W, y + h, z)]
        if gable: [m.quad((x + sx * w / 2, y - .02, z - d / 2), (x + sx * w / 2, y - .02, z + d / 2), (x + sx * w / 2, y + h - .02, z), (x + sx * w / 2, y + h - .02, z), gable, both=True) for sx in (-1, 1)]
    else:
        k = h * over / (w / 2); a = [(x - W, y - k, z + D), (x - W, y - k, z - D), (x, y + h, z - D), (x, y + h, z + D)]; b = [(x + W, y - k, z - D), (x + W, y - k, z + D), (x, y + h, z + D), (x, y + h, z - D)]
        if gable: [m.quad((x - w / 2, y - .02, z + sz * d / 2), (x + w / 2, y - .02, z + sz * d / 2), (x, y + h - .02, z + sz * d / 2), (x, y + h - .02, z + sz * d / 2), gable, both=True) for sz in (-1, 1)]
    for q in (a, b):
        q = [np.array(v, float) for v in q]; up = np.array((0, thick, 0)); T = [v + up for v in q]; nn = np.cross(T[1] - T[0], T[3] - T[0]); T2, q2 = (T, q) if nn[1] > 0 else (T[::-1], q[::-1]); m.quad(*T2, col); m.quad(*q2[::-1], e)
        for i in range(4): j = (i + 1) % 4; m.quad(q[i], q[j], T[j], T[i], e, both=True)


def window(m, x, y, z, w, h, face=-1, lit=0, bars=1, frame=TRIM, axis='z'):
    """a window in a wall that faces −z (or +z, or along x)"""
    B = (lambda dx, yy, dz, ww, hh, dd, c, **o: m.box(x + dx, yy, z + face * dz, ww, hh, dd, c, **o)) if axis == 'z' else (lambda dx, yy, dz, ww, hh, dd, c, **o: m.box(x + face * dz, yy, z + dx, dd, hh, ww, c, **o))
    B(0, y - .08, .02, w + .2, h + .16, .10, frame); B(0, y, .08, w, h, .06, mix(GLASS, LIT, .55 * lit), glow=.55 * lit, gloss=.5)
    for i in range(1, bars + 1): B(-w / 2 + w * i / (bars + 1), y, .12, .05, h, .05, frame)


def boards(m, x, y, z, w, h, d, col, far, step=.42):
    """a wall of upright boards: the box, and battens over its joints"""
    m.box(x, y, z, w, h, d, col)
    if far: return
    c = mix(col, '#2c1c12', .22)
    for i in range(int(w / step) + 1): u = x - w / 2 + (w - .06) * i / max(1, int(w / step)) + .03; [m.box(u, y, z + s * (d / 2 + .02), .06, h, .05, c) for s in (-1, 1)]
    for i in range(int(d / step) + 1): u = z - d / 2 + (d - .06) * i / max(1, int(d / step)) + .03; [m.box(x + s * (w / 2 + .02), y, u, .05, h, .06, c) for s in (-1, 1)]


def rubble(m, x, y, z, w, h, d, far, cols=(STONE, STONED, STONEL), k=.62):
    """a wall of rough stones: a core, and stones standing out of its faces"""
    m.box(x, y, z, w, h, d, STONED)
    if far > 1: return
    r = m.R; st = k * (1 if not far else 1.7); ny = max(1, int(h / (st * .62)))
    for s, (L, along) in ((-1, (w, 0)), (1, (w, 0)), (-1, (d, 1)), (1, (d, 1))):
        if far and along: continue
        for j in range(ny):
            u = -L / 2; hh = h / ny
            while u < L / 2 - .12:
                q = min(r.uniform(.6, 1.6) * st, L / 2 - u); c = mix(cols[r.integers(len(cols))], '#4b4238', r.uniform(0, .25)); o = r.uniform(.03, .10)
                if along: m.box(x + s * (w / 2 + o / 2), y + j * hh + .03, z + u + q / 2, o, hh - .05, q - .05, c)
                else: m.box(x + u + q / 2, y + j * hh + .03, z + s * (d / 2 + o / 2), q - .05, hh - .05, o, c)
                u += q


def highlands(far, lit=0):
    """the inn on the slope over the start: a long stone lodge of 1917 with a great chimney and a glass gallery to the sea, cedar wings stepping back"""
    m = M(50); rubble(m, 0, -3, 0, 26, 6.4, 10, far, k=1.15); m.box(0, 3.3, -.2, 27, .35, 11, SHAKED); roof(m, 0, 0, 26, 10, 3.6, 4.0, SHAKE, 1.1, gable=STONE)
    for i in range(7): x = -10.8 + 3.6 * i; window(m, x, .9, -5.02, 2.7, 2.1, -1, lit, 2, CEDARD)
    rubble(m, 9.6, -3, 5.2, 3.2, 13.2, 2.2, far, k=.9); m.box(9.6, 10.2, 5.2, 3.6, .35, 2.6, STONED); rubble(m, -13.4, -3, -1.5, 2.6, 11.4, 2.6, far, k=.9)
    # the glass gallery in front, on its stone foot
    m.box(0, -3, -7.6, 15, 3.1, 5.0, STONED); far < 2 and rubble(m, 0, -3, -10.1, 15, 3.0, .3, far, k=.95); m.box(0, .1, -7.6, 15.4, .25, 5.4, CEDARD); roof(m, 0, -7.4, 15, 5.2, 3.0, 1.3, SHAKE, .5)
    for i in range(6): m.box(-6.25 + 2.5 * i, .35, -10.0, 2.25, 2.5, .08, mix(GLASS, LIT, .5 * lit), glow=.5 * lit, gloss=.6)
    for i in range(7): m.box(-7.5 + 2.5 * i, .3, -10.02, .22, 2.7, .22, CEDARD)
    # two cedar wings, each a step up the hill
    for sx, y, z, w in ((-1, 1.4, 5, 17), (1, 2.6, 7.5, 19)):
        X = sx * (13 + w / 2 + .8); m.box(X, -4, z, w, 4 + y, 8.4, STONED); boards(m, X, y, z, w, 5.6, 8, CEDAR, far); m.box(X, y + 2.65, z - 4.3, w, .2, 1.8, CEDARD); roof(m, X, z, w, 8, y + 5.6, 2.3, SHAKE, .9, gable=CEDAR)
        for i in range(int(w / 3.6)):
            x = X - w / 2 + 2.2 + 3.6 * i
            for fl in (0, 2.8): window(m, x, y + fl + .45, z - 4.02, 2.2, 1.9, -1, lit * ((i + (fl > 0)) % 3 > 0), 1, TRIM)
        if far < 2:
            for i in range(int(w / 1.2) + 1): m.box(X - w / 2 + 1.2 * i, y + 2.85, z - 5.15, .06, .95, .06, TRIM)
            m.box(X, y + 3.75, z - 5.15, w, .08, .1, TRIM)
    return m


def wall(far):      # 4 m of rough stone wall with a sawn cap
    m = M(51); rubble(m, 0, -1.6, 0, 4.04, 2.35, .52, far, k=.5); m.box(0, .75, 0, 4.06, .14, .68, STONEL); return m


def lantern(far):      # a stone pillar with an iron lantern
    m = M(52); rubble(m, 0, -1.6, 0, .8, 3.1, .8, far, k=.42); m.box(0, 1.5, 0, 1.0, .14, 1.0, STONEL); m.box(0, 1.64, 0, .30, .06, .30, IRON); m.box(0, 1.70, 0, .26, .42, .26, '#ffe2ae', glow=.35)
    for x in (-.15, .15): [m.box(x, 1.68, z, .035, .46, .035, IRON) for z in (-.15, .15)]
    m.lathe(0, 2.13, 0, [(.26, 0), (.14, .14), (.02, .22)], seg(far, 8, 6, 4), IRON); return m


def barn(far, col='#8d8276', roofc='#7a4a36', name=53):
    """an old ranch barn: a tall middle and two lean-tos, boards gone grey, a rusted roof, the great door open a hand's breadth"""
    m = M(name); W, D = 11, 18; boards(m, 0, -1.2, 0, W * .52, 7.4, D, col, far, .55); roof(m, 0, 0, W * .52, D, 6.2, 2.8, roofc, .6, ridge='z', gable=col)
    for s in (-1, 1): x = s * (W * .26 + 2.4); boards(m, x, -1.2, .4, 4.8, 4.6, D - .8, mix(col, '#6e6256', .3), far, .6); a, b = s * (W * .26 - .1), s * (W * .26 + 5.4); T = [(a, 5.3, -D / 2 - .1), (a, 5.3, D / 2 + .1), (b, 3.05, D / 2 + .1), (b, 3.05, -D / 2 - .1)]; m.quad(*(T if s > 0 else T[::-1]), roofc, both=True); m.quad(*[(p[0], p[1] - .12, p[2]) for p in T], mix(roofc, '#2c1c12', .5), both=True)
    m.box(0, -.3, -D / 2 - .06, 3.0, 4.0, .12, '#2b241e'); m.box(-1.9, -.3, -D / 2 - .16, 2.6, 4.1, .12, mix(col, '#5b4a3a', .4)); m.box(0, 3.95, -D / 2 - .14, 7, .16, .16, '#4a4038'); m.box(0, 6.6, -D / 2 - .05, 1.3, 1.5, .12, '#2b241e')
    if far < 2:
        for s in (-1, 1): m.rod((-1.9 - 1.2 * s, 0, -D / 2 - .24), (-1.9 + 1.2 * s, 3.6, -D / 2 - .24), .06, .06, 4, '#5b4a3a')
        for x in (-6.4, 6.4): m.box(x, .9, -D / 2 + .34, .9, .8, .1, '#2b241e')
    return m


def ranch(far, lit=0):
    """a white board farmhouse with a deep porch and a stone chimney"""
    m = M(54); W, D = 13, 9; m.box(0, -1.6, 0, W + .4, 2.0, D + .4, STONED); boards(m, 0, .3, 0, W, 3.2, D, WHITE, far, .5); roof(m, 0, 0, W, D, 3.5, 3.1, '#6a5a4c', .5, gable=WHITE); m.box(0, .1, -D / 2 - 1.5, W, .22, 3.0, '#9a8a74'); T = [(-W / 2 - .3, 3.5, -D / 2 + .1), (W / 2 + .3, 3.5, -D / 2 + .1), (W / 2 + .3, 2.75, -D / 2 - 3.2), (-W / 2 - .3, 2.75, -D / 2 - 3.2)]; m.quad(*T, '#6a5a4c', both=True)
    for i in range(6): m.box(-W / 2 + .15 + (W - .3) * i / 5, .3, -D / 2 - 2.9, .16, 2.5, .16, WHITE)
    for x in (-4.6, -2.2, 2.4, 4.8): window(m, x, 1.0, -D / 2 - .02, 1.2, 1.6, -1, lit, 1, '#46606a')
    m.box(.1, .32, -D / 2 - .06, 1.1, 2.2, .12, '#46606a'); rubble(m, W / 2 + .5, -1.6, .6, 1.2, 9.6, 1.9, far); window(m, 0, 4.4, -D / 2 - .0 + 2.0, 1.4, 1.0, -1, lit, 1, '#46606a')
    m.box(0, 3.9, -D / 2 + 3.2, 2.0, 1.9, 2.4, WHITE); roof(m, 0, -D / 2 + 3.4, 2.0, 3.0, 5.7, .9, '#6a5a4c', .3, ridge='z', gable=WHITE); return m


def school(far):
    """a one-room schoolhouse with its bell"""
    m = M(55); W, D = 7, 11; m.box(0, -1.4, 0, W + .2, 1.8, D + .2, STONED); boards(m, 0, .3, 0, W, 3.7, D, '#efe6d2', far, .45); roof(m, 0, 0, W, D, 4.0, 2.9, '#8a4534', .45, ridge='z', gable='#efe6d2')
    m.box(0, 6.0, -D / 2 + 1.5, 1.7, 1.5, 1.7, '#efe6d2'); [m.box(x, 7.5, -D / 2 + 1.5 + z, .16, 1.3, .16, '#efe6d2') for x in (-.7, .7) for z in (-.7, .7)]; m.lathe(0, 8.75, -D / 2 + 1.5, [(1.35, 0), (.7, .7), (.05, 1.7)], 4, '#8a4534'); m.lathe(0, 7.75, -D / 2 + 1.5, [(.42, 0), (.30, .2), (.22, .55), (.05, .66)], seg(far, 9, 6, 4), '#a0803c')
    m.box(0, .3, -D / 2 - .06, 1.5, 2.5, .12, '#8a4534'); [m.box(0, -.0 + .1 * 0 - k * .2, -D / 2 - .5 - k * .35, 2.4, .3, .5, '#b3a892') for k in range(3)]
    for z in (-3.2, 0, 3.2): [window(m, s * (W / 2 + .0), 1.2, z, 1.1, 1.9, s, 0, 1, '#8a4534', axis='x') for s in (-1, 1)]
    return m


def mailrow(far):
    """two long shelves of country mailboxes at a canyon's mouth, no two alike"""
    m = M(56); r = m.R; C = ['#b8bcbd', '#3f6a8a', '#c0503a', '#e2c24a', '#557a45', '#f0ece0', '#7a4a6a', '#2f3a42', '#d98a3a', '#8fb0b8']
    for x in (-4.6, -1.6, 1.6, 4.6): [m.box(x, -1, z, .16, 1.95 + (z > 0) * .6, .16, SHAKED) for z in (-.1, .55)]
    for y, z in ((.92, -.1), (1.52, .55)): m.box(0, y, z, 10.4, .08, .55, '#8a7258')
    for k, (y, z) in enumerate(((1.0, -.1), (1.6, .55))):
        for i in range(seg(far, 20, 20, 10)):
            x = -4.95 + 9.9 * i / seg(far, 19, 19, 9); c = C[r.integers(len(C))]; w = .30 if far < 2 else .7; m.box(x, y, z, w, .22, .5, c)
            if far < 2: m.lathe(x, y + .22, z - .25, [(w / 2, 0), (w / 2, .5)], seg(far, 10, 6, 4), c, axis=(0, 0, 1)); m.box(x, y + .02, z - .262, w * .84, .28, .03, mix(c, '#ffffff', .3)); (i * 7 + k) % 4 == 0 and m.box(x + w / 2 + .03, y + .2, z - .1, .03, .26, .16, '#d23a2a')
    m.box(0, 2.2, .85, 10.6, .1, 1.4, SHAKE); [m.box(x, 1.5, .55, .14, .8, .14, SHAKED) for x in (-4.6, 4.6)]; return m


def windmill(far):
    """a ranch windpump on its steel tower, a round tank beside it"""
    m = M(57); H = 11.; P = lambda q, t: (math.cos(q) * (1.9 - 1.55 * t), H * t, math.sin(q) * (1.9 - 1.55 * t)); A = [TAU * (i + .5) / 4 for i in range(4)]; c = '#a5a8a6'
    for q in A: m.rod((P(q, 0)[0], -1.2, P(q, 0)[2]), P(q, 1), .08, .05, 4, c)
    if far < 2:
        for t0, t1 in ((0, .28), (.28, .54), (.54, .78), (.78, .97)):
            for i in range(4): a, b = A[i], A[(i + 1) % 4]; m.rod(P(a, t1), P(b, t1), .03, .03, 3, c); m.rod(P(a, t0), P(b, t1), .02, .02, 3, c)
    n = seg(far, 18, 12, 8); y = H + .4
    for i in range(n): a = TAU * i / n; ca, sa = math.cos(a), math.sin(a); w = TAU * 1.5 / n * .42; m.quad((ca * .5 - sa * w * .4, y + sa * .5 + ca * w * .4, -.6), (ca * .5 + sa * w * .4, y + sa * .5 - ca * w * .4, -.52), (ca * 1.75 + sa * w, y + sa * 1.75 - ca * w, -.48), (ca * 1.75 - sa * w, y + sa * 1.75 + ca * w, -.66), '#d6d8d4', both=True)
    m.rod((0, y, -.6), (0, y, 1.0), .07, .05, 5, IRON); m.quad((0, y + .5, 1.0), (0, y - .5, 1.0), (0, y - .7, 2.3), (0, y + .7, 2.3), '#b5432f', both=True); m.lathe(4.2, -.8, .6, [(1.9, 0), (1.9, 2.9), (1.75, 2.95), (1.75, 2.6), (.01, 2.6)], seg(far, 18, 12, 8), '#8f8578'); [m.lathe(4.2, yy, .6, [(1.93, 0), (1.93, .09)], seg(far, 18, 12, 8), IRON) for yy in (.1, 1.0, 1.8)]; return m


def fence(far):      # 6 m of split-post fence with three wires… boards on a ranch: white once
    m = M(58); [m.box(x, -.9, 0, .16, 2.15 + .05 * (x > 0), .16, '#8d8272') for x in (-3, 0)]
    for y in (.35, .72, 1.08): m.box(0, y, -.09, 6.05, .15, .05, '#b3a894' if y > 1 else '#a0957f')
    return m


def viewwall(far):      # 4 m of the old Highway One parapet: a low wall of rubble with raised merlons
    m = M(59); rubble(m, 0, -1.8, 0, 4.04, 2.35, .56, far, k=.48); [rubble(m, x, .55, 0, 1.25 + d, .20, .56, far, k=.42) for x, d in ((-1.35, .1), (.7, -.15))]; return m


def light(far, lit=0):
    """Point Sur's light station: a low stone lighthouse, a big stone house of three storeys, a barn and a water tower, on level ground"""
    m = M(60); GR = '#b3a68e'
    m.box(0, -4, 0, 12, 8.2, 9, GR); roof(m, 0, 0, 12, 9, 4.2, 2.4, '#8a4534', .4, gable=GR); m.box(-7.2, -4, 0, 5.4, 15.5, 5.4, GR); m.box(-7.2, 11.5, 0, 6.4, .4, 6.4, '#d8d0be'); m.lathe(-7.2, 11.9, 0, [(1.9, 0), (1.9, .8), (1.75, .9)], 10, WHITE); m.lathe(-7.2, 12.8, 0, [(1.7, 0), (1.7, 2.1)], 10, '#dfe8e6', glow=.35 + .6 * lit, gloss=.6); m.lathe(-7.2, 14.9, 0, [(2.0, 0), (1.3, .9), (.25, 1.5), (.2, 2.0), (.02, 2.2)], 10, '#7a2f26')
    for i in range(seg(far, 12, 8, 0)): a = TAU * i / 12; m.rod((-7.2 + 3 * math.cos(a), 11.9, 3 * math.sin(a)), (-7.2 + 3 * math.cos(a), 12.9, 3 * math.sin(a)), .04, .04, 3, WHITE)
    X, Z = 34, 9; m.box(X, -4, Z, 16, 12, 11, GR); roof(m, X, Z, 16, 11, 8, 4.2, '#8a4534', .5, gable=GR); [window(m, X - 5.4 + 3.6 * i, y, Z - 5.52, 1.2, 1.8, -1, lit, 1, WHITE) for i in range(4) for y in (1.0, 4.6)]
    m.box(58, -4, 4, 9, 8, 13, '#e6dfce'); roof(m, 58, 4, 9, 13, 4, 3.4, '#8a4534', .4, ridge='z', gable='#e6dfce'); m.lathe(47, -3, 14, [(1.9, 0), (1.9, 0.1)], 6, GR); [m.box(47 + x, -3, 14 + z, .3, 8, .3, '#7a6a58') for x in (-1.4, 1.4) for z in (-1.4, 1.4)]; m.lathe(47, 5, 14, [(2.4, 0), (2.4, 3.6), (.05, 5.2)], 12, '#8a6a4c')
    for x in (-3, 0, 3): window(m, x, .6, -4.52, 1.1, 1.7, -1, lit, 1, WHITE)
    return m


def riverinn(far, lit=0):
    """the inn at the turn: a long low redwood lodge, deep porch on peeled posts, a stone chimney, its name-less board, benches"""
    m = M(61); W, D = 30, 12; m.box(0, -2, 0, W + .6, 2.35, D + .6, STONED); boards(m, 0, .35, 0, W, 3.5, D, REDW, far, .5); roof(m, 0, 0, W, D, 3.85, 3.6, SHAKE, .9, gable=REDW); m.box(0, .1, -D / 2 - 2.1, W, .25, 4.2, '#9a7452'); m.box(0, -1.6, -D / 2 - 2.0, W - .3, 1.72, 3.9, STONED)
    T = [(-W / 2 - .4, 3.95, -D / 2 + .4), (W / 2 + .4, 3.95, -D / 2 + .4), (W / 2 + .4, 2.95, -D / 2 - 4.5), (-W / 2 - .4, 2.95, -D / 2 - 4.5)]; m.quad(*T, SHAKE, both=True); m.quad(*[(x, y - .16, z) for x, y, z in T], SHAKED, both=True)
    for i in range(9): x = -W / 2 + .3 + (W - .6) * i / 8; m.rod((x, .3, -D / 2 - 4.0), (x, 3.0, -D / 2 - 4.0), .16, .13, seg(far, 7, 5, 4), '#b98a5e'); far < 2 and i not in (3, 4) and i < 8 and [m.rod((x, y, -D / 2 - 4.0), (x + (W - .6) / 8, y, -D / 2 - 4.0), .06, .06, 4, '#b98a5e') for y in (.75, 1.2)]
    for i in range(8): x = -W / 2 + 2.2 + (W - 4.4) * i / 7; window(m, x, 1.0, -D / 2 - .02, 2.0, 1.8, -1, lit, 2, TRIM) if i != 3 else m.box(x, .4, -D / 2 - .06, 1.9, 2.5, .12, '#3f5a48')
    rubble(m, 8, -2, .8, 2.8, 12.2, 2.0, far, k=.9); m.box(8, 10.2, .8, 3.2, .3, 2.4, STONED); X = -W / 2 + 5; roof(m, X, -D / 2 + 1.5, 7, D * .8, 3.9, 3.2, SHAKE, .7, ridge='z', gable=REDW); window(m, X, 4.4, -D / 2 - .02 - D * .4 + 1.5 + 4.8 - 4.75, 2.6, 1.5, -1, lit, 2, TRIM)
    m.box(X, 3.15, -D / 2 - 4.55, 6.4, .75, .12, '#3f5a48'); m.box(X, 3.27, -D / 2 - 4.63, 5.9, .5, .05, '#e9dfca'); far < 2 and letters(m, 'RIVER INN', X, 3.34, -D / 2 - 4.68, .38, '#3f5a48', -1)
    for i in range(seg(far, 5, 3, 0)): x = -9 + 5.2 * i; m.box(x, .35, -D / 2 - 1.3, 1.8, .45, .5, CEDARD); m.box(x, .8, -D / 2 - 1.08, 1.8, .5, .08, CEDARD)
    if far < 2: [m.box(x, 2.45, -D / 2 - 3.9, .18, .3, .18, '#ffe2ae', glow=.3 + .5 * lit) for x in (-11, -4, 3, 10)]
    return m


def store(far, lit=0):
    """a general store with a false front and a pump from long ago"""
    m = M(62); W, D = 13, 10; m.box(0, -1.6, 0, W + .3, 1.95, D + .3, STONED); boards(m, 0, .35, 0, W, 3.6, D, '#8f4636', far, .5); roof(m, 0, .6, W - .4, D - 1.4, 3.9, 2.2, SHAKE, .3, gable='#8f4636'); m.box(0, .35, -D / 2 - .15, W + .5, 6.0, .3, '#a0523f'); m.box(0, 6.3, -D / 2 - .2, W + 1, .3, .6, TRIM); m.box(0, 4.7, -D / 2 - .36, 8.6, 1.1, .1, '#2f4a40'); m.box(0, 4.85, -D / 2 - .43, 8.1, .8, .04, '#e9dfca'); m.box(0, .1, -D / 2 - 1.6, W, .25, 3, '#9a7452')
    T = [(-W / 2 - .3, 3.8, -D / 2 - .2), (W / 2 + .3, 3.8, -D / 2 - .2), (W / 2 + .3, 3.1, -D / 2 - 3.1), (-W / 2 - .3, 3.1, -D / 2 - 3.1)]; m.quad(*T, '#6f7a78', both=True); [m.box(x, .3, -D / 2 - 2.95, .16, 2.85, .16, TRIM) for x in (-6.3, -2.1, 2.1, 6.3)]
    for x in (-4.1, 4.1): window(m, x, .95, -D / 2 - .3, 3.0, 1.9, -1, lit, 2, TRIM)
    m.box(0, -1.6, -D / 2 - 1.6, W + .4, 1.9, 3.1, STONED); m.box(0, .22, -D / 2 - 1.6, W + .6, .1, 3.3, '#9a7452'); m.box(0, .35, -D / 2 - .34, 1.6, 2.4, .1, '#2f4a40'); m.box(8.6, -.4, -D / 2 - 5, .7, 1.7, .55, '#c0503a'); m.box(8.6, 1.3, -D / 2 - 5, .5, .8, .4, WHITE); m.lathe(8.6, 2.1, -D / 2 - 5, [(.10, 0), (.32, .2), (.32, .5), (.02, .65)], 8, WHITE, glow=.25); far < 2 and letters(m, 'GENERAL STORE', 0, 4.99, -D / 2 - .48, .54, '#2f4a40', -1); return m


def cabin(col, name, lit=0):
    def f(far):
        m = M(name); W, D = 7.2, 6.2; m.box(0, -1.5, 0, W + .3, 1.85, D + .3, STONED); boards(m, 0, .35, 0, W, 2.7, D, col, far, .45); roof(m, 0, 0, W, D, 3.0, 2.7, SHAKE, .7, ridge='z', gable=col); m.box(0, .1, -D / 2 - 1.1, W, .22, 2.2, '#9a7452'); T = [(-W / 2 - .3, 2.95, -D / 2 - .1), (W / 2 + .3, 2.95, -D / 2 - .1), (W / 2 + .3, 2.4, -D / 2 - 2.4), (-W / 2 - .3, 2.4, -D / 2 - 2.4)]; m.quad(*T, SHAKE, both=True)
        for x in (-3.3, 3.3): m.rod((x, .3, -D / 2 - 2.1), (x, 2.45, -D / 2 - 2.1), .12, .10, 5, '#b98a5e')
        window(m, -2.0, 1.1, -D / 2 - .02, 1.3, 1.2, -1, lit, 1, '#3f5a48'); m.box(.6, .35, -D / 2 - .06, 1.0, 2.0, .1, '#3f5a48'); window(m, 2.4, 1.1, -D / 2 - .02, 1.0, 1.2, -1, lit, 1, '#3f5a48'); window(m, 0, 3.7, -D / 2 - .02, 1.1, .9, -1, lit, 1, '#3f5a48'); rubble(m, W / 2 + .35, -1.5, .8, .8, 7.6, 1.3, far, k=.5); return m
    return f


def chair(m, x, y, z, yaw, col):      # a broad slatted garden chair
    c, s = math.cos(yaw), math.sin(yaw); B = lambda u, v, w, a, b, d, cc=col: m.box(x + u * c + w * s, y + v, z - u * s + w * c, a, b, d, cc, yaw=yaw)
    B(0, .36, 0, .62, .05, .62); B(0, .40, .30, .62, .72, .06); [B(q * .36, .56, -.02, .14, .05, .80) for q in (-1, 1)]; [B(q * .33, 0, d, .07, .56, .07) for q in (-1, 1) for d in (-.36, .30)]


def sitter(m, x, y, z, yaw, shirt, skin, hair, far, hat=False, reach=.0):
    """somebody sitting at ease, y the seat's height, facing −z before the turn"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, w: (x + u * c + w * s, y + v, z - u * s + w * c); n = seg(far, 8, 6, 4)
    tube(m, [P(0, .05, .14), P(0, .28, .17), P(0, .50, .20), P(0, .60, .19)], [.17, .165, .19, .09], n, shirt); m.ball(*P(0, .80, .15), .125, skin, n + 1); m.ball(*P(0, .84, .18), .128, hair, n)
    for q in (-1, 1):
        tube(m, [P(q * .10, .07, .12), P(q * .13, .10, -.32), P(q * .14, -.32, -.40)], [.085, .07, .05], n, skin if far else '#3c4a5a'); m.rod(P(q * .14, -.10, -.36), P(q * .14, -.40, -.42), .045, .04, n, skin)
        tube(m, [P(q * .19, .50, .18), P(q * .27, .27, .08), P(q * (.24 - .14 * reach), .24 + .14 * reach, -.20 - .22 * reach)], [.055, .045, .035], n, skin)
    if hat: m.lathe(*P(0, .87, .16), [(.24, 0), (.13, .02), (.11, .12), (.02, .14)], n + 2, '#d9c08c')


def chairs(far):      # five of them standing in the shallows, a table between
    m = M(65)
    for x, z, a, c in ((-3.0, .2, 2.9, '#c0503a'), (-1.5, -.7, 3.3, '#e2c24a'), (.2, .3, 3.1, '#3f7a8a'), (1.8, -.5, 2.8, '#f0ece0'), (3.2, .4, 3.5, '#5f8a4c')): chair(m, x, 0, z, a, c)
    for i, (x, z, a, sh) in enumerate(((-3.0, .2, 2.9, '#e8e2d2'), (-1.5, -.7, 3.3, '#2f6a8a'), (1.8, -.5, 2.8, '#c0503a'), (3.2, .4, 3.5, '#e2b23a'))): sitter(m, x, .42, z, a, sh, ('#d9a27c', '#8a5a3c', '#e2b592', '#b97f58')[i], ('#4a3323', '#1f1a18', '#c9a45c', '#2c2320')[i], far, hat=i in (0, 3))
    return m


def gate(far):
    """the arch at the turn: two redwood trunks, a carved beam, a burl at each foot"""
    m = M(66); n = seg(far, 12, 8, 6)
    for s in (-1, 1): m.lathe(s * 6.6, -1.5, 0, [(1.05, 0), (.85, 1.4), (.62, 2.2), (.55, 4.5), (.50, 8.0)], n, CEDAR); m.lathe(s * 6.6, -1.5, 0, [(1.3, 0), (1.1, 1.2), (.7, 1.9)], n, CEDARD); rubble(m, s * 6.6, -1.4, 0, 2.3, 1.75, 2.3, far, k=.5)
    m.rod((-8.4, 6.35, 0), (8.4, 6.35, 0), .42, .42, n, CEDAR); m.box(0, 4.75, 0, 10.4, 1.5, .28, CEDARD); m.box(0, 4.88, -.16, 10.0, 1.24, .05, '#e9dfca'); m.box(0, 4.88, .16, 10.0, 1.24, .05, '#e9dfca')
    for s in (-1, 1): m.rod((s * 6.4, 4.3, 0), (s * 4.6, 6.1, 0), .16, .16, 6, CEDAR); m.box(s * 5.0, 4.4, -.25, .24, .4, .24, '#ffe2ae', glow=.4)
    letters(m, 'BIG SUR', 0, 5.04, -.20, .74, '#3f5a48', -1); letters(m, 'BIG SUR', 0, 5.04, .20, .74, '#3f5a48', 1); return m


FONT = {'B': [(0, 0, 0, 1), (0, 0, .5, 0), (0, .5, .5, .5), (0, 1, .5, 1), (.5, 0, .55, .5), (.55, .5, .5, 1)], 'I': [(.3, 0, .3, 1)], 'G': [(0, 0, 0, 1), (0, 1, .6, 1), (0, 0, .6, 0), (.6, 0, .6, .45), (.3, .45, .6, .45)], 'S': [(0, 0, .6, 0), (.6, 0, .6, .5), (0, .5, .6, .5), (0, .5, 0, 1), (0, 1, .6, 1)], 'U': [(0, 0, 0, 1), (0, 0, .6, 0), (.6, 0, .6, 1)], 'R': [(0, 0, 0, 1), (0, 1, .55, 1), (.55, 1, .55, .5), (0, .5, .55, .5), (.2, .5, .6, 0)], 'E': [(0, 0, 0, 1), (0, 1, .55, 1), (0, .5, .45, .5), (0, 0, .55, 0)], 'N': [(0, 0, 0, 1), (0, 1, .6, 0), (.6, 0, .6, 1)], 'A': [(0, 0, .3, 1), (.3, 1, .6, 0), (.13, .38, .47, .38)], 'L': [(0, 0, 0, 1), (0, 0, .55, 0)], 'T': [(.3, 0, .3, 1), (0, 1, .6, 1)], 'O': [(0, 0, 0, 1), (0, 1, .6, 1), (.6, 1, .6, 0), (.6, 0, 0, 0)], 'V': [(0, 1, .3, 0), (.3, 0, .6, 1)], ' ': []}


def letters(m, text, x, y, z, h, col, face):
    """painted capitals, .05 proud of the board, read from −z (face −1) or +z"""
    w = h * .92; x0 = -w * len(text) / 2 + w * .18
    for i, ch in enumerate(text):
        for a, b, c, d in FONT[ch]: p, q = np.array((x0 + i * w + a * h * .9, b * h)), np.array((x0 + i * w + c * h * .9, d * h)); t = q - p; L = np.linalg.norm(t); o = np.array((-t[1], t[0])) / L * h * .075; e = t / L * h * .06; K = [p - e - o, q + e - o, q + e + o, p - e + o]; P = [(x + v[0] * face, y + v[1], z) for v in K]; m.quad(*P, col, both=True)


def giant(seed, R0=2.3, H=17):
    """the foot of a great old redwood, a hollow burnt in it: furrowed bark up to where the crown's shade takes over"""
    def f(far):
        m = M(seed); r = m.R; n = seg(far, 40, 22, 12); k = seg(far, 9, 6, 3); ph = r.uniform(0, TAU, 4); P = []; C = []
        for j in range(k + 1):
            t = (j / k) ** 1.5; y = -1.2 + (H + 1.2) * t; rad = R0 * (.62 + .60 * math.exp(-max(y, 0) / 1.6) + .02) * (1 - .22 * t)
            for i in range(n):
                a = TAU * i / n; fur = .5 + .5 * math.sin(i * TAU / 2.0 + ph[0]) * (.6 if far else 1); w = 1 + .10 * math.sin(a * 5 + ph[1]) * math.exp(-max(y, 0) / 2.2) + .045 * fur; hol = math.exp(-((math.remainder(a + math.pi / 2, TAU)) / .30) ** 2) * max(0, 1 - (max(y, 0) / 3.4) ** 2)
                q = rad * w * (1 - .42 * hol); P.append(np.array((math.cos(a) * q, y, math.sin(a) * q))); C.append(np.clip(arr(mix('#8a5f48', '#5b4034', .75 * (1 - fur))) * (.72 + .28 * min(1, max(y, 0) / 3)) * (1 - .82 * hol), 0, 255))
        for j in range(k):
            for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; nn = np.cross(P[d] - P[a], P[b] - P[a]); nn /= np.linalg.norm(nn) + 1e-9; m.add([P[a], P[b], P[c], P[d]], [nn] * 4, np.array([C[a], C[b], C[c], C[d]]), [0, 2, 1, 0, 3, 2])
        for _ in range(seg(far, 9, 4, 0)): a = r.uniform(0, TAU); tuft(m, math.cos(a) * R0 * 1.5, 0, math.sin(a) * R0 * 1.5, 1.0, far, '#3f6a30', 9)
        return m
    return f


def log(far):      # a fallen redwood, sawn through beside the road, ferns along it
    m = M(68); n = seg(far, 14, 9, 6); tube(m, [(-7, .75, 0), (-3, .8, .1), (2, .88, .2), (7, .95, .3)], [1.05, 1.12, 1.18, 1.25], n, '#7a5340'); [tube(m, [(x - .03, y, z), (x + .03, y, z)], [q, q], n, '#b9835c') for x, y, z, q in ((-7, .75, 0, 1.0), (7, .95, .3, 1.2))]; [tuft(m, m.R.uniform(-6.5, 6.5), 0, m.R.choice((-1.3, 1.6)), .9, far, '#3f6a30', 9) for _ in range(9)]; return m


# ------------------------------------------------------------------------------------------------------------ small things
def piano(far):
    """a concert grand on the bridge's end, lid up, its stool, a run of flowers at its foot; the player sits at −x"""
    m = M(70); BL, BR = '#17181b', '#c9a24a'; O = [(-.75, 0), (-.75, 1.5), (.35, 1.5), (.95, 1.35), (1.25, .95), (1.55, .62), (1.95, .40), (2.05, .15), (2.0, 0)]; y0, y1 = .70, 1.02; k = 1.0
    pts = [(x * k, z * k - .75) for x, z in O]; c = (.4, 0)
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]): m.quad((ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az), BL, gloss=.7, both=True); m.quad((c[0], y1 - .06, c[1]), (ax, y1 - .06, az), (bx, y1 - .06, bz), (c[0], y1 - .06, c[1]), BR, gloss=.5, both=True); m.quad((c[0], y0, c[1]), (ax, y0, az), (bx, y0, bz), (c[0], y0, c[1]), BL, both=True)
    ca, sa = math.cos(.72), math.sin(.72); L = [(x, y1 + .02 + (z + .75) * sa, -.75 + (z + .75) * ca) for x, z in pts]; mid = (c[0], y1 + .02 + .75 * sa, -.75 + .75 * ca)
    for a, b in zip(L, L[1:] + L[:1]): m.quad(mid, a, b, mid, BL, gloss=.8, both=True); m.quad(a, b, (b[0], b[1] + .04, b[2]), (a[0], a[1] + .04, a[2]), BL, both=True)
    m.rod((1.0, y1, .35), (1.0, y1 + .72, .10), .02, .02, 4, BL); m.box(-.93, .74, 0, .36, .10, 1.42, BL, gloss=.6); m.box(-.95, .84, 0, .24, .03, 1.28, '#f6f2e6'); far < 2 and [m.box(-.90, .87, -.6 + .085 * i, .14, .025, .035, BL) for i in range(15) if i % 7 not in (2, 6)]; m.box(-.62, 1.02, 0, .05, .34, .8, BL); m.box(-.655, 1.06, 0, .02, .26, .5, '#f6f2e6')
    for x, z in ((-.55, -.6), (-.55, .6), (1.6, -.45)): m.lathe(x, 0, z, [(.05, 0), (.045, .1), (.07, .35), (.09, .70)], seg(far, 8, 6, 4), BL)
    m.box(-1.55, .42, 0, .42, .10, .85, '#3a2320'); [m.box(-1.55 + a, 0, b, .05, .42, .05, BL) for a in (-.16, .16) for b in (-.36, .36)]; m.box(.3, -.06, 0, 5.2, .10, 3.0, '#8c3a34'); sitter(m, -1.52, .52, 0, -math.pi / 2, '#23252b', '#d9a27c', '#6b6158', far, reach=1.); return m


def otters(far):
    """three sea otters asleep on their backs in the kelp"""
    m = M(71); r = m.R; n = seg(far, 9, 6, 4)
    for x, z, a in ((-1.2, 0, .3), (.4, .7, .9), (.6, -1.0, -.4)):
        c, s = math.cos(a), math.sin(a); at = lambda u, y, w: (x + u * c + w * s, y, z - u * s + w * c); B, F = '#5b4030', '#c9b08c'
        pts = [(.95, .10, .06), (.6, .10, .17), (.15, .12, .23), (-.3, .14, .21), (-.52, .17, .15)]
        tube(m, [at(p[0], p[1], 0) for p in pts], [p[2] for p in pts], n, B)
        hx, hy, hz = at(-.66, .22, 0); m.ball(hx, hy, hz, .16, F, n + 1); nx, ny, nz = at(-.72, .36, 0); m.ball(nx, ny, nz, .045, '#2c2420', 5); [m.ball(*at(-.60, .36, q * .07), .022, '#17120f', 4) for q in (-1, 1)]
        for q in (-1, 1): m.rod(at(-.35, .28, q * .12), at(-.42, .40, q * .03), .05, .04, 4, B); m.rod(at(.85, .16, q * .08), at(1.05, .34, q * .16), .05, .06, 4, '#3f2c22')
    for _ in range(seg(far, 46, 20, 8)): a, q = r.uniform(0, TAU), r.uniform(.2, 3.4); x, z = math.cos(a) * q * 1.4, math.sin(a) * q; L = r.uniform(.4, 1.1); t = r.uniform(-.5, .5); m.quad((x, .05, z), (x + L * math.cos(t), .07, z + L * math.sin(t)), (x + L * math.cos(t) - .1, .06, z + L * math.sin(t) + .16), (x, .05, z + .16), ('#7a6a28', '#8f7a2e', '#5f5522')[r.integers(3)], both=True); r.random() < .3 and m.ball(x, .07, z, .07, '#a08a3a', 5)
    return m


def boat(far):      # a small salmon troller, her poles down
    m = M(72); H = [(-4.6, 0), (-3.6, 1.05), (-1, 1.5), (2.6, 1.45), (4.2, 1.1)]; W, K = '#f2ece0', '#2f6a8a'
    for (z0, w0), (z1, w1) in zip(H, H[1:]):
        for s in (-1, 1): a, b, c, d = (s * w0, 1.25 + .06 * z0 * z0 * (z0 < 0) * .7, z0), (s * w1, 1.25 + .06 * z1 * z1 * (z1 < 0) * .7, z1), (s * w1 * .62, -.5, z1 * .94), (s * w0 * .62, -.5, z0 * .9); m.quad(a, b, c, d, W, both=True); m.quad(a, b, (b[0] * 1.03, b[1] - .28, b[2]), (a[0] * 1.03, a[1] - .28, a[2]), K, both=True)
        m.quad((-w0, 1.05, z0), (w0, 1.05, z0), (w1, 1.05, z1), (-w1, 1.05, z1), '#b9a888', both=True)
    m.quad((-1.1, 1.25, 4.2), (1.1, 1.25, 4.2), (.7, -.5, 3.95), (-.7, -.5, 3.95), W, both=True); m.box(0, 1.05, -.6, 1.9, 1.75, 2.2, W); m.box(0, 2.8, -.6, 2.2, .12, 2.6, K); [m.box(x, 1.9, -1.72, .75, .6, .04, GLASS) for x in (-.45, .45)]; m.rod((0, 2.8, .6), (0, 7.2, .6), .07, .04, 5, '#c9a878'); [m.rod((s * .3, 2.0, .6), (s * 5.4, 5.6, 1.0), .05, .025, 4, '#c9a878') for s in (-1, 1)]; return m


def cabrio(far):
    """an open two-seater of the fifties, cream and red, no badge on it"""
    m = M(73); n = seg(far, 14, 10, 7); B, R_, CH = '#efe4c8', '#a8322a', '#cfd3d4'; P = [(-2.15, .42, .55), (-2.0, .62, .72), (-1.2, .80, .80), (-.55, .86, .82), (.1, .80, .82), (1.1, .82, .80), (1.75, .74, .72), (2.1, .50, .55)]
    for (z0, y0, w0), (z1, y1, w1) in zip(P, P[1:]):
        if not (-.55 <= z0 < 1.0): m.quad((-w0, y0, z0), (-w1, y1, z1), (w1, y1, z1), (w0, y0, z0), B, gloss=.6, both=True)
        for s in (-1, 1): m.quad((s * w0, y0, z0), (s * w1, y1, z1), (s * w1 * 1.03, .28, z1), (s * w0 * 1.03, .28, z0), B, gloss=.6, both=True)
    for z, s in ((-2.15, -1), (2.1, 1)): m.quad((-.55, .46, z), (.55, .46, z), (.57, .28, z), (-.57, .28, z), B, both=True); m.box(0, .30, z + s * .06, 1.35, .10, .10, CH, gloss=.8)
    m.box(0, .30, .25, 1.35, .12, 1.5, R_); m.box(0, .42, .72, 1.3, .52, .16, R_); [m.box(x, .42, .42, .58, .16, .5, R_) for x in (-.33, .33)]; m.quad((-.68, .84, -.52), (.68, .84, -.52), (.60, 1.18, -.30), (-.60, 1.18, -.30), '#bcd0d6', gloss=.8, both=True); m.ring(-.33, .86, -.18, .17, .015, 10, IRON, axis=(0, .5, 1))
    for z in (-1.32, 1.30):
        for s in (-1, 1): m.lathe(s * .82 - (.0 if s < 0 else .16), .32, z, [(.02, 0), (.32, 0), (.32, .16), (.02, .16)], n, '#1d1e20', axis=(1, 0, 0)); m.lathe(s * .84 + (0 if s > 0 else -.02), .32, z, [(.02, 0), (.17, .01)], n, CH, axis=(s, 0, 0))
    [m.ball(s * .55, .60, -2.05, .10, '#f4f1e2', 6) for s in (-1, 1)]; [m.ball(s * .55, .56, 2.05, .06, '#c0302a', 5) for s in (-1, 1)]; return m


def glass(far, lit=0):
    """a low house of the fifties on the cliff: a flat roof far over glass walls, a stone core with its chimney, a redwood deck to the sea; both long sides are glass"""
    m = M(90); W, D = 17, 8; m.box(0, -3, 0, W + 1, 3.3, D + .6, STONED); m.box(0, .22, -D / 2 - 1.6, W + 1, .16, 3.2, '#9a7452'); m.box(0, -2.4, -D / 2 - 1.5, W, 2.6, 2.7, STONED)
    rubble(m, -4.2, -.2, .3, 2.6, 5.4, 4.2, far, k=.8); rubble(m, W / 2 - .3, -.2, 1.6, .7, 3.4, 5.0, far, k=.8); m.box(-4.2, 5.2, .3, 3.0, .25, 4.6, STONED)
    for z, f in ((-D / 2, -1), (D / 2, 1)):
        for i in range(8): x = -W / 2 + 1.06 + 2.125 * i; m.box(x, .35, z, 2.0, 2.75, .08, mix(GLASS, LIT, .55 * lit), glow=.55 * lit, gloss=.6); m.box(x - 1.06, .3, z, .18, 2.85, .36, CEDARD); m.box(x, 1.05, z, 2.0, .09, .30, CEDARD)
    for x in (-W / 2, ): m.box(x, .35, 0, .08, 2.75, D - .4, mix(GLASS, LIT, .55 * lit), glow=.55 * lit, gloss=.6)
    m.box(0, 3.15, -.4, W + 3.4, .34, D + 3.6, CEDARD); m.box(0, 3.49, -.4, W + 3.6, .10, D + 3.8, '#a89f8c'); m.box(0, .3, 0, W - .3, .06, D - .3, '#a3825c')
    for i in range(seg(far, 13, 7, 3)): m.box(-W / 2 + W * i / (seg(far, 13, 7, 3) - 1), .38, -D / 2 - 3.1, .07, .95, .07, CEDARD)
    m.box(0, 1.28, -D / 2 - 3.1, W + .6, .07, .12, CEDARD); return m


def fire(far, lit=0):
    """a ring of stones with a fire in it, three logs round it to sit on, four people"""
    m = M(92); n = seg(far, 10, 7, 5)
    for i in range(n): a = TAU * i / n; m.ball(.75 * math.cos(a), .08, .75 * math.sin(a), .19, STONED, 6)
    for i in range(5): a = TAU * i / 5; m.rod((.5 * math.cos(a), .06, .5 * math.sin(a)), (0, .55, 0), .07, .05, 5, '#3a2a20')
    for i in range(6 if lit else 0): a = TAU * i / 6 + .3; r = .34 - .05 * (i % 2); h = (1.25, .85)[i % 2]; b = (r * math.cos(a), .1, r * math.sin(a)); m.quad((b[0] - .2 * math.sin(a), .1, b[2] + .2 * math.cos(a)), (b[0] + .2 * math.sin(a), .1, b[2] - .2 * math.cos(a)), (.05, h, .02), (-.05, h, -.02), '#ff9a3a', glow=1, both=True)
    for i, a in enumerate((.4, 2.4, 4.4)):
        x, z = 2.5 * math.cos(a), 2.5 * math.sin(a); u, w = -math.sin(a), math.cos(a); m.rod((x - u, .28, z - w), (x + u, .28, z + w), .24, .22, n, '#6e5a48')
        for q in ((-.45, .5) if i < 2 else (0,)): sitter(m, x + u * q, .50, z + w * q, math.atan2(x, z), ('#c0503a', '#e8e2d2', '#3f7a8a', '#e2b23a', '#7a5a8a')[(2 * i + (q > 0)) % 5], ('#d9a27c', '#8a5a3c', '#e2b592')[(i + (q > 0)) % 3], ('#2c2320', '#c9a45c', '#5a4030')[(i * 2 + (q > 0)) % 3], far)
    return m


def track(far):      # 5 m of two-rutted drive, a crown of grass between
    m = M(93); n = 3; Z = np.linspace(-2.6, 2.6, n + 1)
    for x0, x1, y, c in ((-1.75, -1.35, .02, '#8a7a55'), (-1.35, -.45, .05, '#a3906c'), (-.45, .45, .07, '#8b8450'), (.45, 1.35, .05, '#a3906c'), (1.35, 1.75, .02, '#8a7a55')): [m.quad((x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b), c, both=True) for a, b in zip(Z, Z[1:])]
    return m


G = np.random.default_rng(9)
PARTS = {'a': [(0, 0, 2.0, 2.4), (2.4, .5, 1.3, 1.5), (-2.0, -.6, 1.2, 1.1), (1.0, -1.7, .7, .7)], 'b': [(0, 0, 1.5, 1.6), (1.9, -.4, .9, 1.0), (-1.4, .7, .7, .6), (.5, -1.4, .5, .45)], 'c': [(0, 0, 2.9, 3.6), (-3.1, .6, 1.8, 2.0), (3.0, -.4, 1.6, 1.4), (1.2, -2.3, 1.0, .9), (-1.6, -2.0, .8, .7)], 'd': [(0, 0, .9, .8), (1.2, .3, .6, .5), (-.9, -.4, .5, .4)], 'e': [(0, 0, 2.4, 1.6), (2.6, .2, 1.7, 1.1), (-2.5, .1, 1.5, .9)]}
KIT = {**{f'bs_rock_wornrock{k}': heap(80 + i, p) for i, (k, p) in enumerate(PARTS.items())}, 'bs_crag_wornrocka': crag(90, 17, 6.5, 6), 'bs_crag_wornrockb': crag(91, 12, 4.4, 5), 'bs_crag_wornrockc': crag(92, 24, 9.5, 8),
       'bs_skerry_wornrocka': heap(95, [(0, 0, 6.5, 9), (6.0, 1.0, 4.0, 5), (-5.2, -1.6, 3.6, 4.2), (2.0, -5.0, 2.6, 2.2)], 0), 'bs_skerry_wornrockb': heap(96, [(0, 0, 4.6, 14), (3.4, .8, 3.4, 8), (-3.4, -.5, 3.0, 6)], 0), 'bs_sealions_wornrock': sealions,
       'bs_iceplant': iceplant(100, '#d6418f'), 'bs_iceplantb': iceplant(103, '#e0a53a'), 'bs_poppies': bloom(101, ['#f08a1a', '#f7a024', '#e8761a'], 230, .30), 'bs_lupine': bloom(102, ['#5f55b8', '#7a6ad0', '#4a4a9a'], 210, .55), 'bs_calla': calla,
       'bs_highlands': highlands, 'bs_wall': wall, 'bs_lantern': lantern, 'bs_barn': barn, 'bs_barnred': lambda f: barn(f, '#8a4a38', '#77716a', 74), 'bs_ranch': ranch, 'bs_school': school, 'bs_mailrow': mailrow, 'bs_windmill': windmill, 'bs_fence': fence, 'bs_viewwall': viewwall, 'bs_light': light,
       'bs_riverinn': riverinn, 'bs_store': store, 'bs_cabin': cabin(REDW, 63), 'bs_cabinb': cabin('#6f6a4c', 64), 'bs_chairs': chairs, 'bs_gate': gate, 'bs_giant': giant(67), 'bs_giantb': giant(69, 1.7, 14), 'bs_log': log, 'bs_piano': piano, 'bs_otters': otters, 'bs_boat': boat, 'bs_cabrio': cabrio, 'bs_glass': glass, 'bs_glass_lit': lambda f: glass(f, 1), 'bs_fire': fire, 'bs_fire_lit': lambda f: fire(f, 1), 'bs_track': track, 'bs_highlands_lit': lambda f: highlands(f, 1), 'bs_cabin_lit': cabin(REDW, 63, 1)}


def shine(m):
    """a lit model's panes alone, a hand's breadth out: drawn as their own light (kit-place.js, <asset>-glow)"""
    V, N, C, I = (np.array(q, float).reshape(-1, 3) for q in (m.V, m.N, m.C, m.I)); K = np.array(m.K)[:, 0]; T = I.astype(int); T = T[(K[T] > 40).all(1)]; o = M(1); n = T.reshape(-1); o.V = list(V[n] + N[n] * .05); o.N = list(N[n]); q = V[T].mean(1); h = np.abs(np.sin(np.round(q[:, 0] / .9) * 12.9 + np.round(q[:, 1] / 1.5) * 7.7 + np.round(q[:, 2]) * 3.1) * 43.7) % 1; lo = V[n][:, 1] < np.repeat(q[:, 1], 3); o.C = list(np.array([255., 188., 108.]) * (.62 + .38 * np.repeat(h, 3))[:, None] * np.where(lo, .74, 1.)[:, None]); o.K = [(0, 0, 0, 0)] * len(n); o.I = list(range(len(n))); return o


if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
        if k.endswith('_lit'): A[k + '-glow'] = pack(shine(f(2)))
    p = os.path.join(ROOT, 'models/bigsur/coast.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': "Big Sur: tools/bigsur/kit.py", 'assets': A}, open(p, 'w'), separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'kB,', len(gzip.compress(open(p, 'rb').read(), 6, mtime=0)) // 1024, 'zipped', {k: [A[k + t]['triangles'] for t in ('', '-lod1', '-lod2')] for k in KIT})
