#!/usr/bin/env python3
"""Chapman's Peak's own models, in numpy, in the placed models' format, three levels each; front −z.
  cp_kranscut_wornrock a-d: 10.9 m of the cutting: grey granite below, then level beds of maroon and ochre sandstone, the same beds in every piece, so that they run on from one to the next · cp_kransroof_wornrock a b, cp_kranshang_wornrock: the half-tunnel, the road at z 0, the wall at +z
  cp_kranstier_wornrock a b: the same rock further up · cp_kransround_wornrock a-d: round granite · cp_whale · cp_kransseal_wornrock · cp_sailwing: a paraglider · cp_kranspool_wornrock: a tidal pool
  python3 tools/chapmans/kit.py      → models/chapmans/coast.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ventoux'))
from pittsburgh_kit import M, rgb
import importlib.util
_s = importlib.util.spec_from_file_location('vxkit', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ventoux', 'kit.py')); V = importlib.util.module_from_spec(_s); _s.loader.exec_module(V)
bed, pack, SCALE = V.bed, V.pack, V.SCALE
arr = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)
hexed = lambda c: c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
mix = lambda a, b, k: hexed(arr(a) * (1 - k) + arr(b) * k)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GRANITE, GRANITED, MAROON, RUST, OCHRE, BUFF, CREAM, GREY, BUSH, BUSHD = '#918c85', '#6f6a65', '#743a2c', '#a24c2b', '#c27d40', '#d9a963', '#ead3a4', '#a99c8a', '#66753f', '#4b5a30'

# the beds, bottom to top: height, how far back their face stands from the road's edge line, colour, longest block
_r = np.random.default_rng(1922)
BEDS = [(1.35, .0, GRANITE, 5.6), (.95, .5, GRANITED, 4.2)]
_z = .75
for _k, (_h, _c) in enumerate(((.5, MAROON), (.85, RUST), (.38, MAROON), (1.25, OCHRE), (.55, RUST), (.42, MAROON), (1.5, BUFF), (.7, OCHRE), (.45, RUST), (1.35, CREAM), (.6, OCHRE), (1.6, BUFF), (.5, RUST), (1.2, CREAM), (.9, OCHRE), (1.3, BUFF))):
    _z += (.10, .5, -.35, .05, .55, .25, -.45, .3, 1.0, -.2, .45, .15, 1.2, -.3, .6, .5)[_k]; BEDS.append((_h, max(.1, _z), _c, (7.5, 11, 5.2, 9.5)[_k % 4]))


def under(m, x0, x1, y, zf, zb, col):      # the shaded underside of a bed that stands out over the one below
    m.quad((x0, y, zf), (x1, y, zf), (x1, y, zb), (x0, y, zb), mix(col, '#3a2f28', .45), both=True)


def tuft(m, x, y, z, k, far, col=BUSH):
    if far == 2: return
    r = m.R
    for _ in range(7 if not far else 4):
        a, h, s = r.uniform(0, 6.283), r.uniform(.35, .8) * k, r.uniform(.12, .24) * k; dx, dz = math.cos(a) * k * .55, math.sin(a) * k * .55
        m.quad((x - s, y - .05, z), (x + s, y - .05, z), (x + dx + s * .5, y + h, z + dz), (x + dx - s * .5, y + h, z + dz), mix(col, '#a9a060', r.uniform(0, .5)), both=True)


def courses(m, r, far, x0, x1, beds, y0=0., z0=0., k=1., ragged=0, wave=.16, green=.5):
    y = y0; prev = None; step = 1 if far < 2 else 2; i = 0
    while i < len(beds):
        g = beds[i:i + step]; h = sum(q[0] for q in g) * k; z = min(q[1] for q in g) * k + z0; c = g[0][2]; W = g[0][3] * k * (1, 1.6, 3.2)[far]; i += step
        wv = wave * (2.2 if c in (GRANITE, GRANITED) else 1); f = (y - y0) / max(1e-6, sum(q[0] for q in beds) * k); a, b = x0, x1
        if ragged: e = ragged * f ** 1.2 * (x1 - x0) * .5; a, b = x0 + e * r.uniform(.6, 1.2), x1 - e * r.uniform(.6, 1.2)
        x = a
        while x < b - .05:
            w = min(r.uniform(.3, 1) * W, b - x); w = b - x if b - x - w < W * .28 else w
            zf = z + r.uniform(-wv, wv) * k + .34 * k * math.sin(6.2832 * (x + w / 2) / 10.9 + y * .23) * (1 if x1 - x0 > 8.5 else .4) + (.0 if far == 2 else (r.random() < .10) * .55 * k); col = hexed(mix(mix(c, GREY, r.uniform(0, .14)), '#4d3a30', max(0, r.uniform(-.25, .22)))); back = zf + (3.2 if prev is None else 4.0) * k
            bed(m, x + .01 * k, x + w - .01 * k, y, y + h * (1.0 if far else r.uniform(.94, 1.0) - (.22 * r.random() if c in (GRANITE, GRANITED) else 0)), zf, back, r, col, hexed(mix(c, '#8d8a58' if r.random() < green else CREAM, .45)), far == 0)
            if prev is not None and zf < prev - .06 and far < 2: under(m, x, x + w, y + .01, zf, prev + .5 * k, c)
            if prev is not None and zf > prev + .42 * k and r.random() < .5 * green + .1 and far < 2: tuft(m, x + w * .5, y, prev + .3 * k, r.uniform(.7, 1.3) * min(1.6, k), far, BUSH if r.random() < .6 else BUSHD)
            x += w
        prev = z; y += h
    return y


def cut(seed):
    def f(far):
        m = M(seed); r = m.R; courses(m, r, far, -5.45, 5.45, BEDS)
        if far < 2:      # split stone along the foot, where the scraper leaves it
            for _ in range(9 if not far else 4): w = r.uniform(.2, .62); x = r.uniform(-5, 5); z = -.35 - r.uniform(0, .75); bed(m, x, x + w, -.35 + 0, r.uniform(.05, .32) + .5 * 0, z, z + w * r.uniform(.6, .9), r, hexed(mix(GRANITE, OCHRE, r.uniform(0, .5))), CREAM, False)
        return m.shade(5, .84)
    return f


def slab(m, x0, x1, y0, y1, z0, z1, col, r, j=.06):
    q = lambda x, y, z: (x + r.uniform(-j, j), y + r.uniform(-j, j), z + r.uniform(-j, j)); A = [q(x0, y0, z0), q(x1, y0, z0), q(x1, y0, z1), q(x0, y0, z1)]; B = [q(x0, y1, z0), q(x1, y1, z0), q(x1, y1, z1), q(x0, y1, z1)]
    m.quad(A[0], A[1], A[2], A[3], mix(col, '#4a3d33', .22), both=True); m.quad(B[0], B[1], B[2], B[3], col, both=True)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): m.quad(A[a], A[b], B[b], B[a], mix(col, '#4a3d33', .08), both=True)


def gallery(seed, lip=-4.9):
    """the road blasted into the cliff: its wall, a ceiling of level beds broken off in steps, the cliff going on above; open to the sea"""
    def f(far):
        m = M(seed); r = m.R; X = 4.2; y = 0.; low = [q for q in BEDS]; hh = 0; wall = []
        for q in low:
            if hh > 5.4: break
            wall.append(q); hh += q[0]
        courses(m, r, far, -X, X, wall, z0=4.75, green=0)
        zs = np.linspace(lip, 6.4, {0: 6, 1: 4, 2: 2}[far] + 1)
        for a, b in zip(zs[:-1], zs[1:]):      # the ceiling, a little higher towards the sea
            x = -X; t = (b - lip) / (6.4 - lip); base = 5.95 - .75 * t ** 1.5
            while x < X - .05: w = min(r.uniform(1.8, 4.2) * (1, 1.5, 3)[far], X - x); w = X - x if X - x - w < 1 else w; slab(m, x + .02, x + w - .02, base + r.choice((0, .1, .24, .4)) * (far < 2), 7.4, a + .02, b - .02 + .1, hexed(mix(mix(BUFF, RUST, r.uniform(0, .55)), GREY, r.uniform(0, .35))), r, .05); x += w
        top = [(q[0], q[1] * .85, q[2], q[3]) for q in BEDS[6:]]; base = top[0][1]; courses(m, r, far, -X, X, [(h, z - base, c, w) for h, z, c, w in top], y0=5.95, z0=lip, green=.5)
        # what lies between the lip's back and the hill: stepped ground
        for i, (z0, z1, yy) in enumerate(((lip + 3, lip + 7.5, 12.2), (lip + 6.5, 11.5, 15.4))): m.box(0, 7.0, (z0 + z1) / 2, 2 * X, yy - 7.0, z1 - z0, mix(OCHRE, BUSH, .45))
        if far < 2:
            for x in (-2.4, 1.7): m.box(x, 5.02, 4.4, .5, .16, .5, '#8c8c88')      # rock bolts' plates
        return m.shade(4, .8)
    return f


def crag(seed, L=34, k=2.1, n=13):
    def f(far): m = M(seed); r = m.R; b = [(h, z * .8, c, w) for h, z, c, w in BEDS[3:3 + n]]; courses(m, r, far, -L / 2, L / 2, b, y0=-6, k=k, ragged=.42, wave=.4, green=.75); courses(m, r, far, -L * .16, L * .3, b[:7], y0=-6 + 15.5, z0=7.5, k=k * .9, ragged=.5, wave=.4, green=.75); return m.shade(8, .86)
    return f


def ball(m, x, y, z, rx, ry, rz, seed, col, far, streak=.5):
    """a boulder of weathered granite: a blunt block worn round, flat on some sides, tilted, water marks down it, lichen on its top"""
    n, k = ((16, 10), (10, 7), (7, 4))[far]; q = np.random.default_rng(seed); ph = q.uniform(0, 6.283, 6); P = []; C = []; pw = q.uniform(.58, .8); tilt, turn = q.uniform(-.24, .24), q.uniform(0, 3.14)
    cuts = [(lambda v: v / np.linalg.norm(v))(np.array([math.cos(a), q.uniform(-.1, .75), math.sin(a)])) for a in q.uniform(0, 6.283, 4)]; deep = q.uniform(.70, .92, 4); sq = lambda v: math.copysign(abs(v) ** pw, v)
    for j in range(k + 1):
        t = math.pi * j / k
        for i in range(n):
            a = 6.2832 * i / n; v = np.array([sq(math.sin(t) * math.cos(a)), sq(math.cos(t)), sq(math.sin(t) * math.sin(a))]) * (1 + .07 * math.sin(2 * a + ph[0]) * math.sin(t) + .05 * math.sin(3 * a + ph[1] + 2 * t) * math.sin(t))
            for c, d in zip(cuts, deep): e = v @ c - d; v = v - c * max(0, e) * .82
            X, Y, Z = v * (rx, ry, rz); X, Y = X * math.cos(tilt) - Y * math.sin(tilt), X * math.sin(tilt) + Y * math.cos(tilt); P.append((x + X * math.cos(turn) + Z * math.sin(turn), y + Y, z - X * math.sin(turn) + Z * math.cos(turn)))
            up = math.cos(t); st = max(0, math.sin(a * 5 + ph[4]) * math.sin(a * 2 + ph[5])) * max(0, math.sin(t)); C.append(np.clip(arr(mix(mix(col, '#4f4b46', streak * st), '#b9b1a0' if q.random() < .75 else '#a8854c', .26 * max(0, up))) * (.74 + .28 * (up * .5 + .5)), 0, 255))
    P = np.array(P); N = np.zeros_like(P); I = []; mid = np.array((x, y, z))
    for j in range(k):
        for i in range(n):
            a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i
            for T in ((a, b, c), (a, c, d)):
                g = np.cross(P[T[1]] - P[T[0]], P[T[2]] - P[T[0]])
                if g @ g < 1e-12: continue
                if g @ (P[T[0]] + P[T[1]] + P[T[2]] - 3 * mid) < 0: T = T[::-1]; g = -g
                I += T
                for v in T: N[v] += g
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; m.add(list(P), list(N), C, I)


def boulder(seed, rx, ry, rz, up=.42):
    """one boulder, its foot well in the ground (a heap is several of them, each on its own ground)"""
    def f(far):
        m = M(seed); ball(m, 0, ry * up, 0, rx, ry, rz, seed, hexed(mix('#8f8c87', '#75716c', m.R.random())), far)
        if far < 2: [tuft(m, rx * math.cos(a) * .95, -.1, rz * math.sin(a) * .95, min(1.3, .5 * rx), far, BUSHD) for a in (2.2, 4.9)]
        return m
    return f


def whale(far):      # a humpback, made lying along -z, 15 m: its back arched as in a leap, a long jaw with pleats, long white-edged flippers, a small fin, broad flukes
    m = M(7); n = (24, 14, 8)[far]; D, B = '#1c252c', '#e9e6dc'; up = lambda z: -.040 * z * z
    L = [(-7.9, .12, -.5), (-7.5, .62, -.35), (-6.7, 1.02, -.15), (-5.4, 1.42, 0), (-3.8, 1.74, 0), (-1.8, 1.86, 0), (.4, 1.66, .02), (2.6, 1.20, .08), (4.6, .70, .12), (6.2, .36, .12), (7.2, .20, .1)]; V0 = []; C = []; I = []; N = []
    for z, r, lift in L:
        for i in range(n):
            a = 6.2832 * i / n; ca, sa = math.cos(a), math.sin(a); k = 1 + (.10 if sa < 0 and z < -1 else 0); V0.append((ca * r * .94, sa * r * k + lift + up(z), z)); N.append((ca, sa, -.5 if z < -7 else -.15 if z < -4 else .22 if z > 1 else 0))
            pale = sa < -.30 and z < 1.5; C.append(rgb(B if pale and i % 2 == 0 else '#aeb0ac' if pale else D))
    for j in range(len(L) - 1):
        for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; I += [a, b, c, a, c, d]
    m.add([np.array(p) for p in V0], [np.array(p) / np.linalg.norm(p) for p in N], C, I + I[::-1])
    Y = up(-3.2)
    for s in (-1, 1):
        F = [((s * 1.45, Y - .75, -3.9), (s * 1.5, Y - .85, -2.6)), ((s * 2.9, Y - 1.5, -3.2), (s * 2.8, Y - 1.6, -1.9)), ((s * 4.2, Y - 2.4, -1.9), (s * 3.9, Y - 2.45, -.9)), ((s * 4.9, Y - 3.1, -.5), (s * 4.7, Y - 3.05, -.1))]
        for (a, b), (c, d) in zip(F, F[1:]): m.quad(a, b, d, c, D, both=True); m.quad(*[(x, y - .06, z) for x, y, z in (a, b, d, c)], B, both=True)
        T = [((0, up(6.6) + .1, 6.5), (0, up(7.4) + .1, 7.6)), ((s * 1.5, up(7) + .25, 6.9), (s * 1.3, up(7.6) + .2, 7.9)), ((s * 3.1, up(7.6) + .35, 8.2), (s * 2.7, up(7.8) + .3, 8.6))]
        for (a, b), (c, d) in zip(T, T[1:]): m.quad(a, b, d, c, D, both=True)
    m.quad((0, up(1.6) + 1.42, 1.5), (0, up(2.2) + 2.0, 2.5), (0, up(2.9) + 1.72, 2.9), (0, up(3) + 1.05, 3.0), D, both=True)
    if far < 2:
        for x, y, z in ((0, .72, -6.9), (.5, .75, -6.4), (-.5, .75, -6.4), (.25, 1.05, -5.9), (-.25, 1.05, -5.9)): m.ball(x, y + up(z), z, .13, '#8d8f8b', 5)
    return m


def seal(m, x, y, z, yaw, col, far, up=.6):
    c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v, w: (x + u * c + w * s, y + v, z - u * s + w * c); n = 7 if not far else 5
    pts = [(0, .22, 1.1, .06), (0, .25, .7, .24), (0, .33, .1, .36), (0, .38 + up * .3, -.45, .30), (0, .5 + up * .9, -.7, .18), (0, .6 + up, -.95, .13), (0, .56 + up, -1.18, .04)]
    for a, b in zip(pts[:-1], pts[1:]): m.rod(at(*a[:3]), at(*b[:3]), a[3], b[3], n, col)
    for q in (-1, 1): m.quad(at(q * .2, .3, -.3), at(q * .2, .3, 0), at(q * .75, .0, .15), at(q * .7, .0, -.2), col, both=True)


def seals(far):
    m = M(12); ball(m, 0, -.6, 0, 5.2, 1.5, 3.2, 5, '#8e8579', far); ball(m, 3.6, -.7, 1.2, 2.6, 1.3, 2.0, 6, '#7d766b', far)
    for i, (x, z, a) in enumerate(((-2.6, -.6, .4), (-1.0, .7, 2.2), (.6, -1.1, -.5), (1.9, .3, 1.0), (3.7, .8, 3.0), (-3.4, .9, 1.7))): seal(m, x, .72 - .035 * x * x - .03 * z * z, z, a, ('#4a3b30', '#5e4a3a', '#3c322b')[i % 3], far, (.7, .1, .6, .05, .75, .1)[i])
    return m


def wing(far, col='#e2433a', col2='#f7f3e8'):      # a paraglider: eleven cells of cloth in an arch, lines, its pilot
    m = M(14); n = (11, 9, 5)[far]; X = [-1 + 2 * i / n for i in range(n + 1)]; p = lambda u, z, h=0: (4.9 * math.sin(u * 1.15) / math.sin(1.15), 6.6 + 1.9 * math.cos(u * 1.15) - .6 + h, z * (1 - .35 * u * u))
    for i in range(n): a, b = X[i], X[i + 1]; c = col if i % 4 < 2 else col2; m.quad(p(a, -1.4), p(b, -1.4), p(b, -.7, .3), p(a, -.7, .3), c, .05, both=True); m.quad(p(a, -.7, .3), p(b, -.7, .3), p(b, 1.3), p(a, 1.3), c, .05, both=True)
    if far < 2: [m.rod(p(u, z), (s * .25, 1.35, 0), .012, .012, 3, '#54585c') for u in (-.9, -.45, 0, .45, .9) for z in (-1.0,) for s in ((-1,) if u < 0 else (1,))]
    m.rod((0, .55, .15), (0, 1.35, 0), .22, .17, 6, '#2f6f9a'); m.ball(0, 1.55, 0, .15, '#f2b92e', 6); [m.rod((s * .12, .55, .1), (s * .13, .35, -.55), .08, .06, 5, '#2c3036') for s in (-1, 1)]
    return m


def pool(far):      # a tidal pool: a low sea wall round still water, steps at the land's end
    m = M(15); n = (22, 14, 8)[far]; rx, rz = 17, 10; W = '#b9b1a1'
    for i in range(n): a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; x, z = (math.cos(a) + math.cos(b)) / 2 * rx, (math.sin(a) + math.sin(b)) / 2 * rz; L = math.hypot((math.cos(b) - math.cos(a)) * rx, (math.sin(b) - math.sin(a)) * rz); m.box(x, -1.6, z, L * 1.06, 2.5, 1.1, W, yaw=-math.atan2((math.sin(b) - math.sin(a)) * rz, (math.cos(b) - math.cos(a)) * rx))
    P = [(math.cos(6.2832 * i / n) * rx, .52, math.sin(6.2832 * i / n) * rz) for i in range(n)]; m.add([(0, .52, 0)] + P, [(0, 1, 0)] * (n + 1), [rgb('#3f9fa4')] + [rgb('#5fb3b0')] * n, [v for i in range(n) for v in (0, (i + 1) % n + 1, i + 1)], 0, .8)
    for k in range(3): m.box(-3, .55 + k * .28, rz + .9 + k * .5, 6, .28, .6, '#c9c1b1')
    return m


def battery(far):      # an old gun battery: a half-round breastwork of rough stone, three iron guns on stone beds; front (the sea) -z
    m = M(16); S1, S2, CAPS, IRON = '#a39a8b', '#8e8577', '#c3baa8', '#33373a'; r = m.R; n = (18, 12, 7)[far]
    for i in range(n):
        a, b = math.pi * (1.06 + .88 * i / n), math.pi * (1.06 + .88 * (i + 1) / n); am = (a + b) / 2; gun = any(abs(am - math.pi * g) < .10 for g in (1.25, 1.5, 1.75)); L = 9 * (b - a) * 1.05
        m.box(math.cos(am) * 9, -1.6, math.sin(am) * 9, L, 2.1 if gun else 3.0, 1.5, (S1, S2)[i % 2], yaw=math.pi / 2 - am)
        if not gun: m.box(math.cos(am) * 9, 1.4, math.sin(am) * 9, L * 1.02, .22, 1.7, CAPS, yaw=math.pi / 2 - am)
    m.box(0, -2.4, -3.2, 17, 2.75, 10.5, '#8a8d62'); m.box(0, -2.4, 2.6, 5, 2.1, 1.4, CAPS); m.box(0, -2.4, 3.8, 5, 1.5, 1.4, CAPS)      # its terrace, two steps up
    for g in (1.25, 1.5, 1.75):
        a = math.pi * g; dx, dz = math.cos(a), math.sin(a); k = (8, 5, 3)[far]
        m.box(dx * 6.2, -1.2, dz * 6.2, 2.2, 2.3, 4.2, CAPS, yaw=math.pi / 2 - a)
    return m


def guns(far):      # the battery's three iron guns on their wooden carriages (a model of their own: iron and wood don't take the stone's skin)
    m = M(16); IRON = '#3a4146'
    for g in (1.25, 1.5, 1.75):
        a = math.pi * g; dx, dz = math.cos(a), math.sin(a); k = (8, 5, 3)[far]
        for w in (-1, 1): m.box(dx * 6.1 - dz * .6 * w, 1.1, dz * 6.1 + dx * .6 * w, .26, 1.1, 2.6, '#5b3d2a', yaw=math.pi / 2 - a)
        for t in range(k): m.box(dx * (4.3 + (t + .5) * 6.2 / k), 1.95 + .55 * (t + .5) / k, dz * (4.3 + (t + .5) * 6.2 / k), .95 - .32 * t / k, .95 - .32 * t / k, 6.2 / k * 1.02, IRON, yaw=math.pi / 2 - a)
    return m


def ruin(far):      # a blockhouse without its roof: four walls of rough stone, broken along the top, door and gun slits
    m = M(17); r = m.R; W, D, T = 9.5, 7.0, .75; C = ('#a59c8c', '#948a7a', '#b3aa98'); q = (1, 1, 2)[far]
    def wall(x0, z0, x1, z1, holes, tall):
        L = math.hypot(x1 - x0, z1 - z0); yaw = -math.atan2(z1 - z0, x1 - x0); n = max(4, int(L / 1.15) // q)
        for i in range(n):
            t = (i + .5) / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; top = tall(t) + r.uniform(-.22, .22); h = next(((a, b) for c, a, b in holes if abs(t - c) < .5 / n + .01), None); col = C[r.integers(3)] if hasattr(r, 'integers') else C[i % 3]
            if h: m.box(x, -1.8, z, L / n * 1.03, 1.8 + h[0], T, col, yaw=yaw); top > h[1] + .3 and m.box(x, h[1], z, L / n * 1.03, top - h[1], T, col, yaw=yaw)
            else: m.box(x, -1.8, z, L / n * 1.03, 1.8 + top, T, col, yaw=yaw)
    wall(-W / 2, -D / 2, W / 2, -D / 2, ((.2, 1.3, 2.4), (.5, 0, 2.3), (.8, 1.3, 2.4)), lambda t: 4.3 - 1.2 * t); wall(W / 2, -D / 2, W / 2, D / 2, ((.5, 1.3, 2.4),), lambda t: 3.0 - 1.4 * math.sin(t * 3)); wall(W / 2, D / 2, -W / 2, D / 2, (), lambda t: 2.4 + 1.9 * t); wall(-W / 2, D / 2, -W / 2, -D / 2, ((.5, 1.4, 2.5),), lambda t: 4.4)
    if far < 2: [tuft(m, x, .0, z, k, far, BUSHD) for x, z, k in ((3.4, -4.3, 1.1), (-5.4, 2.0, 1.3), (1.0, .5, 1.2))]
    return m


def manor(far):      # a Cape Dutch farmhouse: long and white, a dark thatched roof between two straight ends, a curved gable over the door, green shutters; front -z
    m = M(18); W, D, H, T = 21., 7.6, 3.5, 3.9; WHITE, SHADE, THATCH, RIDGE, GREEN, GLASS, STEP = '#f4efe2', '#e2dac8', '#6e5a41', '#8a745a', '#2f5a41', '#2c3438', '#a89c86'
    m.box(0, -1.6, 0, W, 1.6 + H, D, WHITE); m.box(0, -1.6, -D / 2 - 1.5, W * .72, 1.85, 3.0, STEP)
    for z in (-1, 1): e = z * (D / 2 + .55); a, b, c, d = (-W / 2 + .3, H - .25, e), (W / 2 - .3, H - .25, e), (W / 2 - .3, H + T, 0), (-W / 2 + .3, H + T, 0); m.quad(*((b, a, d, c) if z < 0 else (a, b, c, d)), THATCH); m.box(0, H - .45, e - z * .14, W - .6, .3, .3, RIDGE)
    m.box(0, H + T - .16, 0, W - .4, .34, .7, WHITE)

    def gable(z, w, h, t, face):      # its outline in curves: shoulders, a waist, a round head
        P = [(0, 1), (.12, .99), (.24, .94), (.33, .85), (.36, .76), (.35, .68), (.42, .60), (.55, .54), (.62, .46), (.62, .36), (.70, .30), (.86, .26), (1, .20), (1, 0)][::(1, 1, 2)[far]]; Q = [(x * w / 2, y * h) for x, y in P] + ([] if far < 2 else [(w / 2, 0)])
        for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
            for sx in (-1, 1):
                a, b, c, d = (0, H + y0, z), (sx * x0, H + y0, z), (sx * x1, H + y1, z), (0, H + y1, z); m.quad(*((a, b, c, d) if (sx > 0) == (face > 0) else (b, a, d, c)), WHITE, both=True)
                m.box(sx * (x0 + x1) / 2, H + min(y0, y1) - .06, z + t / 2 * -face, abs(x1 - x0) + .16, abs(y1 - y0) + .14, t, SHADE)
    gable(-D / 2 - .62, 6.4, 4.5, .5, -1)
    for sx in (-1, 1):      # the straight ends stand a little over the thatch
        for k in range((8, 6, 4)[far]): n = (8, 6, 4)[far]; u = (k + .5) / n; m.box(sx * (W / 2 - .12), H, (u - .5) * (D + 1.0), .5, (T + .45) * (1 - abs(u - .5) * 2) + .35, (D + 1.0) / n * 1.02, WHITE)
        m.box(sx * (W / 2 - .15), H + T - .2, 0, .9, 1.7, 1.3, WHITE); m.box(sx * (W / 2 - .15), H + T + 1.45, 0, 1.1, .2, 1.5, SHADE)
    f = -D / 2 - .06; m.box(0, .25, f, 1.5, 2.5, .16, GREEN); m.box(0, 2.8, f, 1.5, .55, .14, GLASS); m.box(0, H + 1.5, -D / 2 - .66, 1.0, 1.3, .14, GLASS)
    for x in (-8.4, -5.6, -3.0, 3.0, 5.6, 8.4):
        m.box(x, 1.0, f, 1.15, 1.75, .14, GLASS, glow=.28); m.box(x, 1.8, f - .05, 1.2, .08, .1, WHITE); m.box(x, 1.0, f - .05, .08, 1.75, .1, WHITE)
        for q in (-.9, .9): m.box(x + q, 1.0, f - .03, .6, 1.75, .1, GREEN)
    return m


def werf(far):      # 10 m of a wine farm's low white wall, its rounded piers
    m = M(19); m.box(0, -1.4, 0, 10.1, 2.25, .42, '#f1ecdf'); m.box(0, .82, 0, 10.1, .16, .56, '#e4dccb')
    m.box(-5, -1.4, 0, .85, 2.85, .85, '#f6f1e5'); m.lathe(-5, 1.42, 0, [(.52, 0), (.50, .1), (.30, .32), (.02, .5)], (10, 6, 4)[far], '#e9e2d2'); return m


def gate(far):      # the way in: two tall white pillars with curved shoulders, an iron gate standing open, the farm's year on a board
    m = M(20); n = (12, 8, 5)[far]
    for sx in (-1, 1):
        m.box(sx * 3.1, -1.4, 0, 1.15, 4.6, 1.15, '#f6f1e5'); m.box(sx * 3.1, 3.2, 0, 1.45, .2, 1.45, '#e4dccb'); m.ball(sx * 3.1, 3.85, 0, .46, '#f1ecdf', n)
        for k in range(5): m.box(sx * (3.95 + k * .5), -1.4, 0, .52, 1.4 + 2.5 - 1.55 * math.sin(math.pi / 2 * (k + .5) / 5), .45, '#f1ecdf')
        for k in range((7, 5, 3)[far]): m.box(sx * 2.45, .12, .3 + k * 2.0 / (7, 5, 3)[far], .05, 1.9, .06, '#23302a')
        for y in (.2, 1.85): m.box(sx * 2.45, y, 1.2, .07, .08, 2.1, '#23302a')
    m.box(-3.1, 1.5, -.62, .85, .6, .08, '#2f5a41'); return m


KIT = {'cp_manor': manor, 'cp_werf': werf, 'cp_farmgate': gate, 'cp_kransbattery_wornrock': battery, 'cp_kransruin_wornrock': ruin, 'cp_guns': guns, **{f'cp_kranscut_wornrock{c}': cut(40 + i) for i, c in enumerate('abcd')}, 'cp_kransroof_wornrocka': gallery(51), 'cp_kransroof_wornrockb': gallery(52), 'cp_kranshang_wornrock': gallery(53, .6), 'cp_kranstier_wornrocka': crag(61), 'cp_kranstier_wornrockb': crag(62, 24, 1.8, 12), **{f'cp_kransround_wornrock{c}': boulder(70 + i, *q) for i, (c, q) in enumerate(dict(a=(3.6, 2.7, 3.1), b=(2.6, 2.7, 2.4), c=(1.7, 1.1, 1.4), d=(5.0, 3.1, 3.7), e=(.95, .65, .8), f=(3.0, 3.1, 3.4), g=(3.1, 2.2, 2.5), h=(1.5, 1.35, 1.7), i=(4.2, 3.6, 4.1), j=(.8, .8, .95), k=(2.0, 1.0, 1.2)).items())}, 'cp_whale': whale, 'cp_kransseal_wornrock': seals, 'cp_sailwing': wing, 'cp_sailwingb': lambda f: wing(f, '#2f9fb4', '#f2b92e'), 'cp_kranspool_wornrock': pool}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models/chapmans/coast.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': "Chapman's Peak: tools/chapmans/kit.py", 'assets': A}, open(p, 'w'), separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'kB,', len(gzip.compress(open(p, 'rb').read(), 6, mtime=0)) // 1024, 'zipped', {k: [A[k + t]['triangles'] for t in ('', '-lod1', '-lod2')] for k in KIT})
