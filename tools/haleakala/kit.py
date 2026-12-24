#!/usr/bin/env python3
"""Haleakalā's own small models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z), three levels each: the ranch below the summit (dry lava-stone walls, ʻōhiʻa-post fences, a gate, a tank, a shed, a rider), the young flow
(a lava tube's mouth, a spatter cone), ribs of old lava, bombs of cinder, a silversword in flower, a nēnē pair with their goslings, horses at a rail.
  python3 tools/haleakala/kit.py      → models/haleakala/haleakala.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from castillo.small import blob, limb, tube
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'models/haleakala/haleakala.json')
LAVA = ('#4b4341', '#3d3736', '#5a4c47', '#534a48', '#6a5348'); POST, POST_D, IRON, TIN = '#8d8478', '#6b6258', '#3a3634', '#9a9c98'


def stone(m, x, y, z, a, b, c, col, R, n=6):
    """One fitted stone: a flat-sided lump, its corners knocked off."""
    t0 = R.uniform(0, 6.28); ring = [(math.cos(t0 + q * math.tau / n) * R.uniform(.86, 1.12), math.sin(t0 + q * math.tau / n) * R.uniform(.86, 1.12)) for q in range(n)]; lo = [(x + p * a * .92, y - b, z + r * c * .92) for p, r in ring]; mid = [(x + p * a, y + b * .25, z + r * c) for p, r in ring]; hi = [(x + p * a * .74, y + b, z + r * c * .74) for p, r in ring]; k = rgb(col); top = (x, y + b * 1.12, z)
    for q in range(n):
        w = (q + 1) % n; s = R.uniform(.9, 1.08); m.quad(lo[q], mid[q], mid[w], lo[w], k * s * .86); m.quad(mid[q], hi[q], hi[w], mid[w], k * s * 1.02); m.add([hi[q], top, hi[w]], [(0, 1, 0)] * 3, k * s * 1.12, [0, 1, 2])


def wall(seed):
    """Six metres of dry-stone wall, as the ranch hands laid them: lava lumps of every size fitted together, wide flat ones on top; it goes half a metre into the ground."""
    GREY = ('#7d726b', '#6a605b', '#8a7c72', '#746a68', '#94806f', '#5d5450')
    def f(m):
        R = np.random.default_rng(seed)
        if m.l == 2:
            for i in range(4): x = -2.25 + i * 1.5; m.box(x, -.6, 0, 1.52, 1.66 + .10 * (i % 2), .66, rgb(GREY[i % 6]) * .9)
            return
        m.box(0, -.6, 0, 6.02, 1.50, .52, '#4a423e'); H = (.0, .26, .50, .72, .92) if m.l == 0 else (.05, .48, .86)
        for j, y0 in enumerate(H):
            x = -3.05 + R.uniform(0, .2); hh = (.27 if m.l == 0 else .46)
            while x < 3.0:
                w = R.uniform(.26, .74) * (1 if m.l == 0 else 1.9); w = min(w, 3.05 - x) if 3.05 - x < w + .2 else w; t = R.uniform(.9, 1.35)
                for sd in (-1, 1): stone(m, x + w / 2, y0 + hh * .35 + R.uniform(-.04, .04), sd * (.29 - .03 * j) * R.uniform(.9, 1.1), w * .60, hh * .56 * t, .15, GREY[R.integers(6)], R, 5 if m.l == 0 else 4)
                x += w
        x = -3.0
        while x < 2.95: w = R.uniform(.5, .95); w = min(w, 3.05 - x) if 3.05 - x < w + .3 else w; stone(m, x + w / 2, 1.10 + R.uniform(-.04, .05), R.uniform(-.04, .04), w * .60, .10, .37, GREY[R.integers(6)], R, 5); x += w
    return f


def fence(m):
    """Six metres of cattle fence: crooked ʻōhiʻa posts, four wires."""
    for i, x in enumerate((-3, -1, 1)):
        q = .05 * math.sin(i * 3.1 + 1); (limb(m, [(x, -.6, 0), (x + q, .5, q), (x - q * .6, 1.38, -q)], [.085, .075, .06], POST if i % 2 else POST_D, 7) if m.l == 0 else m.box(x, -.6, 0, .13, 1.98, .13, POST))
    if m.l < 2:
        for y in (.32, .62, .92, 1.22): m.box(0, y, .07, 6.0, .022 if m.l == 0 else .035, .022, '#6f6a64')
def gate(m):
    """The ranch gate: two great posts and a beam with a pair of horns on it, a pole gate standing open."""
    for x in (-3.2, 3.2): limb(m, [(x, -1, 0), (x + .06, 2, .03), (x - .04, 4.9, 0)], [.26, .22, .19], POST_D, 10)
    limb(m, [(-4.2, 4.62, .1), (0, 4.78, .1), (4.2, 4.60, .1)], [.17, .19, .16], POST, 10); m.box(0, 3.35, .06, 3.4, .72, .09, '#7a4b30'); m.box(0, 3.43, .0, 3.16, .56, .06, '#c9a36a')
    for s in (-1, 1): m.rod((s * 1.3, 4.02, .06), (s * 1.3, 4.65, .1), .025, .025, 5, IRON); limb(m, [(0, 5.12, -.02), (s * .55, 5.16, -.02), (s * .95, 5.44, -.02), (s * 1.05, 5.86, -.02)], [.10, .085, .055, .012], '#e6dcc4', 8)
    blob(m, 0, 5.06, -.02, .16, .24, .13, '#d8ccb0', 10, 7)
    for y in (.35, .75, 1.15, 1.5): m.rod((3.1, y, -.1), (4.7, y, -3.1), .045, .045, 6, POST)
    m.rod((4.7, .2, -3.1), (4.7, 1.65, -3.1), .06, .06, 6, POST_D); m.rod((3.2, .3, -.15), (4.7, 1.55, -3.1), .04, .04, 5, POST)
    for s in (-1, 1): stone_heap(m, s * 3.4, .9, 1.1, 40 + s)
def stone_heap(m, x, r, h, seed):
    R = np.random.default_rng(seed)
    for j in range((4, 3, 2)[m.l]):
        n = max(3, int((7, 5, 4)[m.l] * (1 - j * .2))); k = r * (1 - j * .24)
        for i in range(n): a = i / n * 6.283 + j; stone(m, x + math.cos(a) * k * .72, -.1 + h * (j + .5) / 4, math.sin(a) * k * .72, .38, .20, .34, LAVA[R.integers(5)], R, 6)
def tank(m):
    """The water tank the cattle drink from: redwood staves and iron hoops on a stone foot, a pipe, a long trough."""
    n = (22, 14, 9)[m.l]; m.lathe(0, -.8, 0, [(2.75, 0), (2.7, 1.25), (.01, 1.25)], n, '#55494a')
    m.lathe(0, .45, 0, [(2.35, 0, '#7d5a42'), (2.42, 1.5, '#8a6448'), (2.35, 3.0, '#94705a'), (2.2, 3.0, '#5a4030'), (2.2, 2.7, '#26333a'), (.01, 2.7, '#26333a')], n, '#7d5a42')
    for y in (.35, 1.1, 1.9, 2.75): m.lathe(0, .45 + y, 0, [(2.43, 0), (2.47, .04), (2.43, .09)], n, IRON)
    if m.l < 2: m.rod((2.3, .7, -.6), (4.0, .75, -.6), .05, .05, 6, IRON)
    m.box(5.6, -.4, -.6, 3.4, 1.05, 1.0, '#6a6460'); m.box(5.6, .66, -.6, 3.1, .02, .74, '#2c4048', gloss=.8)
def shed(m):
    """A tack shed: grey boards, a rust-red iron roof with a deep porch, a rail before it."""
    m.wall((-3, -1.2), (3, -1.2), -.6, 2.7, '#8a8176', .14, [(.8, 1.9, -.1, 2.1), (3.4, 4.6, .9, 1.9)]); m.wall((3, -1.2), (3, 3), -.6, 2.7, '#7f766c', .14, [(1.6, 2.6, .9, 1.9)]); m.wall((3, 3), (-3, 3), -.6, 2.7, '#7f766c', .14); m.wall((-3, 3), (-3, -1.2), -.6, 2.7, '#7f766c', .14); m.quad((-2.9, 2.1, .4), (2.9, 2.1, .4), (2.9, -.1, .4), (-2.9, -.1, .4), '#221c1a', both=True)
    for sx in (-3, 3): m.quad((sx, 2.7, -1.2), (sx, 2.7, 3), (sx, 4.1, .9), (sx, 4.1, .9), '#7f766c', both=True)
    m.roof(-3.4, 3.4, -3.4, .9, 2.35, 4.2, '#8f4a34'); m.roof(-3.4, 3.4, 3.4, .9, 2.5, 4.2, '#9c5640')
    for x in (-3.1, 0, 3.1): m.box(x, -.6, -3.15, .15, 3.0, .15, POST_D)
    m.box(0, -.5, -2.3, 6.4, .48, 2.3, '#6f6458'); m.rod((-3.1, .95, -3.15), (0, .95, -3.15), .05, .05, 6, POST)
    if m.l == 0: blob(m, -1.6, 1.06, -3.15, .34, .15, .2, '#6b3d24', 10, 6)


def horse(m, x, z, yaw, coat, mane, head=1, saddle=None):
    c, s = math.cos(yaw), math.sin(yaw); w = lambda p: (x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c); D = rgb(coat) * .74; n = (14, 10, 7)[m.l]
    limb(m, [w((-.99, 1.22, 0)), w((-.88, 1.23, 0)), w((-.60, 1.24, 0)), w((-.1, 1.16, 0)), w((.42, 1.20, 0)), w((.66, 1.26, 0)), w((.78, 1.27, 0))], [.03, .25, .37, .36, .37, .26, .03], coat, n)
    for px in (-.60, .50):
        for q in (-1, 1): o = .10 * q * (1 if px > 0 else -1); limb(m, [w((px, 1.10, q * .17)), w((px + o * .4 + (.0 if px > 0 else -.05), .62, q * .16)), w((px + o * .6, .30, q * .16)), w((px + o, .03, q * .16))], [.17, .085, .055, .07], coat if m.l else D, 8)
    nk = [(.48, 1.30, 0), (.84, 1.78, 0), (1.06, 2.06, 0)] if head else [(.60, 1.25, 0), (.98, .98, 0), (1.22, .62, 0)]; limb(m, [w(p) for p in nk], [.25, .17, .13], coat, n); hx, hy, _ = nk[-1]; dx, dy = (.46, -.30) if head else (.20, -.46)
    limb(m, [w((hx - .06, hy + .03, 0)), w((hx + dx * .5, hy + dy * .5 + .03, 0)), w((hx + dx, hy + dy, 0)), w((hx + dx * 1.12, hy + dy * 1.12, 0))], [.15, .125, .09, .02], coat, n)
    limb(m, [w((nk[0][0] - .10, nk[0][1] + .22, 0)), w((nk[1][0] - .15, nk[1][1] + .14, 0)), w((hx - .08, hy + .15, 0)), w((hx + .08, hy + .14, 0))], [.05, .075, .07, .03], mane, 7); limb(m, [w((-.98, 1.36, 0)), w((-1.14, 1.05, 0)), w((-1.12, .50, 0))], [.055, .095, .03], mane, 7)
    if m.l < 2:
        for q in (-1, 1): limb(m, [w((hx - .02, hy + .10, q * .07)), w((hx - .02, hy + .27, q * .09))], [.04, .008], coat, 6)
    if saddle: blob(m, *w((-.06, 1.52, 0)), .34, .12, .30, saddle, 12, 7, yaw); limb(m, [w((.20, 1.56, 0)), w((.26, 1.74, 0))], [.05, .045], '#3f2618', 6); [limb(m, [w((-.02, 1.42, q * .36)), w((-.02, .92, q * .40))], [.05, .035], '#3f2618', 6) for q in (-1, 1)]
def person_up(m, yaw, shirt):
    c, s = math.cos(yaw), math.sin(yaw); w = lambda p: (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c); SK = '#a9714e'; J = '#3a4a66'
    limb(m, [w((-.10, 1.60, 0)), w((-.08, 1.92, 0)), w((-.05, 2.22, 0)), w((-.04, 2.27, 0))], [.19, .20, .16, .06], shirt, 12); limb(m, [w((-.04, 2.18, 0)), w((-.02, 2.42, 0))], [.065, .06], SK, 9); blob(m, *w((-.02, 2.44, 0)), .115, .15, .11, SK, 12, 8)
    for q in (-1, 1): limb(m, [w((-.06, 1.60, q * .13)), w((.22, 1.38, q * .34)), w((.12, .92, q * .42))], [.12, .10, .06], J, 9); blob(m, *w((.20, .90, q * .42)), .15, .06, .06, '#4a2f20', 8, 5, yaw); limb(m, [w((-.05, 2.12, q * .19)), w((.10, 1.86, q * .30)), w((.34, 1.78, q * .10))], [.07, .055, .045], shirt, 8)
    n = (20, 12, 8)[m.l]; o = w((-.02, 0, 0)); m.lathe(o[0], 2.55, o[2], [(.31, .03), (.30, -.01), (.13, .0), (.13, .13), (.10, .17), (.001, .17)], n, '#d9c08a'); m.lathe(o[0], 2.555, o[2], [(.138, .0), (.142, .05), (.13, .052)], n, '#b8343c')      # (a lauhala hat, a red lei round it)
def paniolo(m): horse(m, 0, 0, .15, '#7a4a2c', '#241a16', 1, '#5a3420'); person_up(m, .15, '#e9e2d2')
def rail(m):
    """The hitching rail at the trailhead, two horses saddled for the crater."""
    for x in (-2.2, 2.2): m.box(x, -.5, 0, .16, 1.65, .16, POST_D)
    m.rod((-2.5, 1.05, 0), (2.5, 1.05, 0), .07, .07, 7, POST); horse(m, -1.1, 1.45, 1.65, '#8d5d3a', '#2a1d18', 1, '#6b3d24'); horse(m, 1.2, 1.5, 1.42, '#5f4636', '#1f1814', 1, '#4a2c1c')


def rock(m, f, nu, nv, cols, seed, rough=.10):
    """A body of broken lava: f(u, v) its smooth form; each face its own flat light, coloured by bed."""
    nu, nv = (max(7, int(nu * k)) for k in (nu * 0 + (1, .6, .34)[m.l], 0)) if False else (max(7, int(nu * (1, .6, .36)[m.l])), max(4, int(nv * (1, .6, .4)[m.l]))); R = np.random.default_rng(seed); P = np.array([[f(i / nu, j / nv) for i in range(nu)] for j in range(nv + 1)], float); mid = P.mean((0, 1)); d = P - P.mean(1, keepdims=True); L = np.linalg.norm(d, axis=2, keepdims=True); jag = R.uniform(-1, 1, (nv + 1, nu, 1)); P = P + d / (L + 1e-6) * np.minimum(L, 2.5) * jag * rough * 1.6; P[1:-1, :, 1] += R.uniform(-1, 1, (nv - 1, nu)) * rough * (P[-1, :, 1].max() - P[0, :, 1].min()) / nv * 3
    V, N, C = [], [], []
    for j in range(nv):
        for i in range(nu):
            a, b, c, e = P[j, i], P[j, (i + 1) % nu], P[j + 1, i], P[j + 1, (i + 1) % nu]
            for T in ((a, c, b), (b, c, e)):
                n = np.cross(T[1] - T[0], T[2] - T[0]); l = np.linalg.norm(n)
                if l < 1e-7: continue
                n /= l; o = (T[0] + T[1] + T[2]) / 3
                if np.dot(n, o - P[j:j + 2].mean((0, 1))) < 0: n = -n; T = (T[0], T[2], T[1])
                k = rgb(cols[int(abs(math.sin(o[1] * 1.7 + math.sin(o[0] * .6 + seed)) * 7.9)) % len(cols)]) * R.uniform(.86, 1.12) * (.80 + .30 * max(0, n[1])); V += list(T); N += [n] * 3; C += [k] * 3
    top = P[-1]      # (its back closed from side to side, so that it follows the crest)
    for i in range(nu // 2 + 1):
        a, b, c, e = top[i % nu], top[(i + 1) % nu], top[(nu - i) % nu], top[(nu - i - 1) % nu]
        for T in ((a, b, c), (b, e, c)):
            n = np.cross(T[1] - T[0], T[2] - T[0]); l = np.linalg.norm(n)
            if l < 1e-7: continue
            n = n / l; T = T if n[1] > 0 else (T[0], T[2], T[1]); n = n if n[1] > 0 else -n; V += list(T); N += [n] * 3; C += [rgb(cols[i % len(cols)]) * 1.08] * 3
    V, N = np.array(V), np.array(N); _, at = np.unique(np.round(V, 3), axis=0, return_inverse=True); at = at.ravel(); S = np.zeros((at.max() + 1, 3)); np.add.at(S, at, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; N = N * .30 + S[at] * .70      # (rounded by weather: the breaks come from the stone's own picture)
    m.add(V, N, np.array(C), list(range(len(V))))
BLACK = ('#4a4242', '#3b3534', '#5a4640', '#4f4342'); RIB = ('#7a675c', '#6b5a51', '#836b5e', '#72605a', '#5f524c')
def tube_mouth(m):
    """Where the roof of a lava tube fell in: a low arch of black rock, layered at the lip, dark behind it, blocks before it."""
    n = (34, 20, 9)[m.l]; R = np.random.default_rng(3); A = lambda t, r, h: (math.cos(t) * r, math.sin(t) * h)
    for k, (r0, h0, r1, h1, z0, z1, col) in enumerate(((4.4, 4.3, 5.7, 5.3, -.9, .3, BLACK[2]), (4.9, 4.7, 7.2, 6.0, -.2, 1.3, BLACK[0]), (6.1, 5.2, 9.4, 6.4, .8, 3.4, BLACK[1]))):
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n; j = lambda t: 1 + .06 * math.sin(t * 9 + k * 2) + .04 * math.sin(t * 23 + k); a, b, c, d = A(t0, r0 * j(t0), h0 * j(t0)), A(t1, r0 * j(t1), h0 * j(t1)), A(t1, r1 * j(t1), h1 * j(t1)), A(t0, r1 * j(t0), h1 * j(t0)); q = rgb(col) * R.uniform(.85, 1.15); y = -.7
            m.quad((*a[:1], a[1] + y, z0), (*d[:1], d[1] + y, z0), (*c[:1], c[1] + y, z0), (*b[:1], b[1] + y, z0), q, both=True); m.quad((d[0], d[1] + y, z0), (d[0], d[1] + y, z1 + 5), (c[0], c[1] + y, z1 + 5), (c[0], c[1] + y, z0), q * 1.1, both=True)
            if k == 0: m.quad((a[0], a[1] + y, z0), (b[0], b[1] + y, z0), (b[0] * .7, b[1] * .72 + y, 7), (a[0] * .7, a[1] * .72 + y, 7), rgb('#3a1f18') * R.uniform(.35, .75), both=True)
    m.quad((-4, -.7, 6.9), (4, -.7, 6.9), (4, 4.2, 6.9), (-4, 4.2, 6.9), '#070606', both=True); m.quad((-4.2, -.55, -.6), (4.2, -.55, -.6), (3.4, -.9, 7), (-3.4, -.9, 7), '#1a1413', both=True)
    for i in range((12, 8, 4)[m.l]): a = R.uniform(-5.2, 5.2); s = R.uniform(.35, .95); stone(m, a, s * .2 - .2, -1.0 - R.uniform(0, 2.4), s, s * .6, s * .8, BLACK[i % 4], R, 7)
def hornito(m):
    """A spatter cone: gobs of lava thrown out and stuck one on another, a black throat, rust at its lip."""
    rock(m, lambda u, v: (lambda r, a: (math.cos(a) * r, -.8 + 5.4 * v, math.sin(a) * r))((3.5 * (1 - v) ** 1.25 + .85) * (1 + .10 * math.sin(u * 25)), u * math.tau), 24, 13, (*BLACK, '#5b2d20'), 5, .13); m.lathe(0, 4.45, 0, [(.95, .1), (.7, .22), (.35, -.7), (.01, -.9)], 12, '#120d0c')
def rib(seed, L, H, T):
    """A rib of old lava standing out of the slope: one closed body, its crest rounded by weather, beds stepping out of its flanks; it runs out into the ground at both ends."""
    w = lambda x, y, z: math.sin(x * .9 + z * 1.3 + seed) * .5 + math.sin(x * 2.1 - y * 1.7 + seed * 2.3) * .3 + math.sin(z * 2.9 + y * 2.3 + x * 1.1 + seed * 1.7) * .22
    def at(u, v):
        e = 2 * u - 1; k = max(0, 1 - abs(e) ** 2.3) ** .75; h = H * (.80 + .14 * math.sin(e * 2.6 + seed) + .07 * math.sin(e * 6.1 + seed * 2)) * k - 3.4 * (1 - k); x = e * L / 2; q = math.cos(math.pi * v); up = max(0, 1 - abs(q) ** 2.2) ** .62; y = -4 + (h + 4) * up; z = -(1 if q > 0 else -1) * abs(q) ** .8 * T / 2 * (.12 + .88 * k)
        o = w(x, y, z) * .46 * k + .34 * k * (1 - up) ** .3 * (((y * .85 + .25 * math.sin(x * .7 + seed)) % 1) ** 2 * 2 - .6); r = math.hypot(z, h * .5) + 1e-6
        return np.array([x + .30 * w(z, x, y) * k, y + o * .55 * up, z * (1 + o / max(.9, r)) + .5 * math.sin(x * .4 + seed)])
    def f(m):
        nu, nv = ((44, 26), (26, 14), (12, 7))[m.l]; P = np.array([[at(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
        if N[nv // 2, nu // 2, 1] < 0: N = -N; flip = True
        else: flip = False
        A, B = rgb('#5e4f48'), rgb('#77645a'); C = [[(A + (B - A) * (.5 + .5 * math.sin(p[1] * 1.5 + .5 * math.sin(p[0] * .5 + seed)))) * (.86 + .20 * max(0, n[1])) for p, n in zip(a, b)] for a, b in zip(P, N)]; I = []
        for j in range(nv):
            for i in range(nu): a, b, c, e = j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1; I += [a, c, b, b, c, e] if flip else [a, b, c, b, e, c]
        m.add(P.reshape(-1, 3), N.reshape(-1, 3), np.array(C).reshape(-1, 3), I)
    return f
def bombs(seed, cols, n):
    def f(m):
        R = np.random.default_rng(seed)
        for k in range((n, n, max(2, n // 2))[m.l]): r = R.uniform(.35, .62) * (2.6 if k == 0 else 1); a = k * 2.4 + seed; d = 0 if k == 0 else 1.2 + R.uniform(0, .7); x, z = math.cos(a) * d, math.sin(a) * d; h = R.uniform(.72, 1.0); rock(m, lambda u, v, x=x, z=z, r=r, h=h: (lambda t, q: (x + r * math.sin(t) * math.cos(q), r * h * (.16 - math.cos(t)), z + r * .86 * math.sin(t) * math.sin(q)))(.25 + v * 2.80, u * math.tau), 11, 6, cols, seed + k, .17)
    return f
def silver(m, x, y, z, r, seed, n=None):
    """The ball of silver blades every silversword is until it flowers."""
    R = np.random.default_rng(seed); n = n or (110, 60, 26)[m.l]; S1, S2 = rgb('#d3dcd8'), rgb('#8fa09b')
    for i in range(n):
        yy = 1 - 1.35 * (i + .5) / n; q = math.sqrt(max(0, 1 - yy * yy)); a = i * 2.39996 + R.uniform(-.1, .1); o = np.array([math.cos(a) * q, yy, math.sin(a) * q]); s = np.cross(o, (0, 1, 0)); s /= np.linalg.norm(s) + 1e-9; w = r * (.055, .075, .12)[m.l]; b = np.array([x, y + r * .55, z]) + o * r * .25; t = b + o * r * .85 + [0, r * .10, 0]; mid = (b + t) / 2 + [0, r * .05, 0]; nn = np.cross(s, o) * .35 + o * .5 + [0, .5, 0]; nn /= np.linalg.norm(nn)
        V = [b - s * w * .6, b + s * w * .6, mid + s * w, t, mid - s * w]; C = np.array([S2 * .62, S2 * .62, S1 * .92, S1 * 1.08, S1 * .92]); m.add(V, [nn] * 5, C, [0, 1, 2, 0, 2, 4, 4, 2, 3]); m.add(V, [nn] * 5, C, [0, 2, 1, 0, 4, 2, 4, 3, 2])
def bloom(m):
    """A silversword in flower, once in its life: a tall spike of maroon daisies over the silver ball; two that wait their turn beside it."""
    silver(m, 0, -.05, 0, .62, 1); silver(m, 1.35, -.05, .5, .42, 2, (70, 40, 18)[m.l]); silver(m, -1.05, -.05, -.65, .34, 3, (60, 32, 16)[m.l]); limb(m, [(0, .5, 0), (.02, 1.5, 0), (-.01, 2.65, 0)], [.10, .09, .03], '#7a5a56', 8); R = np.random.default_rng(8); n = (210, 95, 36)[m.l]
    for i in range(n):
        v = (i + .5) / n; y = .75 + 1.9 * v; r = .33 * math.sin(min(1, .30 + v * 1.0) * math.pi) ** .6 * (1.12 - .55 * v) + .05; a = i * 2.39996; o = np.array([math.cos(a), .25, math.sin(a)]); o /= np.linalg.norm(o); c = np.array([math.cos(a) * r, y, math.sin(a) * r]); s = np.cross(o, (0, 1, 0)); s /= np.linalg.norm(s); u = np.cross(s, o); k = (.098, .14, .21)[m.l]; col = rgb(('#7c2f50', '#8a3e5c', '#672b45')[i % 3]) * R.uniform(.9, 1.15); m.add([c + (s * math.cos(q * 1.0472) + u * math.sin(q * 1.0472)) * k - o * .02 for q in range(6)] + [c + o * .03], [o] * 7, np.array([col] * 6 + [rgb('#a2583f')]), [t for q in range(6) for t in (6, (q + 1) % 6, q)])
def goose(m, x, z, yaw, k=1., head=1, chick=0):
    sm = (.62 if not chick else .5) if m.l == 0 else .75
    c, s = math.cos(yaw), math.sin(yaw); w = lambda p: (x + (p[0] * c + p[2] * s) * k, p[1] * k, z + (-p[0] * s + p[2] * c) * k); B, BL, BUFF, PALE = ('#a39372', '#a39372', '#b9a884', '#c7b896') if chick else ('#7d6a55', '#1d1a1a', '#d8bd8c', '#cbb99a'); T = lambda P, r, col, n=9: limb(m, [w(p) for p in P], [q * k for q in r], col, max(4, int(n * sm)))
    T([(-.38, .43, 0), (-.20, .40, 0), (.06, .39, 0), (.22, .44, 0)], [.035, .15, .17, .10], B, 12); T([(-.30, .47, 0), (-.05, .52, 0), (.12, .50, 0)], [.03, .115, .06], rgb(B) * .74, 10); T([(-.50, .45, 0), (-.34, .44, 0)], [.03, .06], BL if not chick else B, 7); T([(-.24, .31, 0), (.12, .29, 0)], [.05, .09], PALE, 8)
    nk = [(.20, .46, 0), (.29, .64, 0), (.31, .82, 0)] if head else [(.20, .44, 0), (.36, .38, 0), (.46, .20, 0)]; T(nk, [.075, .058, .052], BUFF, 9); a, b = nk[-1][0], nk[-1][1]; d = (.10, .0) if head else (.05, -.10)
    if not chick and m.l < 2: [T([(nk[1][0] - .055 + .02 * q, nk[1][1] - .09 + .07 * q, 0), (nk[1][0] + .05, nk[1][1] - .07 + .07 * q, 0)], [.045, .045], '#7a6242', 7) for q in range(3)]
    T([(a - .02, b - .02, 0), (a + d[0] * .5, b + .05 + d[1] * .5, 0), (a + d[0], b + .03 + d[1], 0)], [.055, .068, .038], BL, 9); T([(a + d[0], b + .03 + d[1], 0), (a + d[0] * 1.9, b + .01 + d[1] * 1.8, 0)], [.03, .012], '#17171a', 6)
    for q in (-1, 1): T([(.0, .28, q * .07), (.02, .02, q * .08)], [.022, .018], '#2a2624', 6); T([(-.02, .02, q * .08), (.09, .012, q * .09)], [.03, .03], '#2a2624', 5)
def family(m):
    goose(m, 0, 0, .3, 1.5, 1); goose(m, 1.35, .75, -.5, 1.42, 0)
    for i, (x, z, y) in enumerate(((.62, .95, .2), (.95, 1.45, 1.1), (.28, 1.35, -.6), (1.7, 1.55, .5))): goose(m, x, z, y, .62, 1, 1)
KIT = {'hk_wall': wall(1), 'hk_wallb': wall(7), 'hk_fence': fence, 'hk_gate': gate, 'hk_tank': tank, 'hk_shed': shed, 'hk_paniolo': paniolo, 'hk_rail': rail, 'hk_tube': tube_mouth, 'hk_cono': hornito, 'hk_crag': rib(2, 17, 5.6, 4.4), 'hk_cragb': rib(5, 24, 7.4, 5.4), 'hk_cragc': rib(9, 11, 3.8, 3.4),
       'hk_rock': bombs(3, ('#5c3a30', '#6a4436', '#4c322c', '#74503f'), 4), 'hk_rockb': bombs(8, ('#4e4543', '#5e504b', '#403938', '#6a534a'), 4), 'hk_bloom': bloom, 'hk_nene': family}


def main():
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:12}', *T)
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Haleakalā (haleakala treatment, 24 Dec 2026) — tools/haleakala/kit.py', 'assets': A}, open(OUT, 'w'), separators=(',', ':'))
    print(os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
