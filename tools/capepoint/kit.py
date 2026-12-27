#!/usr/bin/env python3
"""[capepoint treatment, 26 Dec 2026] What stands beside the road to Cape Point. Two kits:
  models/capepoint/place.json   great and far things, placed one by one: the lighthouse, the Dias Cross, the gate of the reserve, the wreck, the ghost ship, the sandstone (rocks.py), and round granite, cut rock and a tidal pool from Chapman's Peak
  models/capepoint/street.json  the road kit, every thing in one draw: cottages, proteas, reeds, boats, bathing boxes, boardwalk, flamingos, a farm
A model's front is −z; y up; metres. No lettering, no brands.      python3 tools/capepoint/kit.py [-v]"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
from capepoint import rocks
P = lambda *a: os.path.join(ROOT, *a); PLACE, EXTRA, REACH, FOOT = {}, {}, {}, {}; N = lambda far, *q: q[min(far, len(q) - 1)]
WHITE, CREAM, STONE, GLASS, RED, GREEN, TIN, TIMBER = '#f4f0e6', '#ece2cc', '#a89c88', '#38444c', '#a8382c', '#2f5a48', '#8f9698', '#8d745a'


def clean(m):
    m.N = [q if np.dot(q, q) > .2 else (0., 1., 0.) for q in m.N]; V, I = np.array(m.V), np.array(m.I).reshape(-1, 3); A = np.linalg.norm(np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), axis=1); m.I = [int(i) for i in I[A > 3e-5].ravel()]; return m
def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = lambda far: clean(fn(far)); REACH[name] = reach; FOOT[name] = foot; return fn
    return f
def place(name):
    def f(fn): PLACE[name] = fn; return fn
    return f


def oval(m, c, r, col, seg=8, rings=5, yaw=0., pitch=0.):
    """a rounded body: middle, three half axes, turned about y and tipped"""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch); B = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); V, F, Nn = [], [], []
    for i in range(rings + 1):
        t = math.pi * i / rings
        for j in range(seg): a = 2 * math.pi * j / seg; p = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)]); V.append(B @ (p * r) + c); n = B @ (p / np.array(r)); Nn.append(n / np.linalg.norm(n))
    for i in range(rings):
        for j in range(seg): a, b, d, e = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg; F += [a, b, d, b, e, d]
    m.add(V, Nn, rgb(col) if isinstance(col, str) else col, F)
def tri(m, a, b, c, col):
    v = [np.array(q, float) for q in (a, b, c)]; n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n) + 1e-9; C = rgb(col) if isinstance(col, str) else col; m.add(v, [n] * 3, C, [0, 1, 2]); m.add(v, [-n] * 3, C, [0, 2, 1])
def leaf(m, a, d, L, w, col, droop=.2):
    a, d = np.array(a, float), np.array(d, float); d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s) + 1e-9; b = a + d * L * .55; e = a + d * L - np.array([0, droop * L, 0]); n = np.cross(s, d); n = n if n[1] > 0 else -n; C = rgb(col)
    m.add([a - s * w * .3, a + s * w * .3, b + s * w * .5, b - s * w * .5, e], [n] * 5, np.array([C * .6, C * .6, C, C, C * 1.15]), [0, 1, 2, 0, 2, 3, 3, 2, 4, 0, 2, 1, 0, 3, 2, 3, 4, 2])


# ---------------------------------------------------------------------------------------------------------------- the lighthouse, the cross, the gate
def gable_house(m, x, z, w, d, h, col, roof, rise, far, over=.3):
    m.box(x, -1.5, z, w, h + 1.5, d, col); W, D = w / 2 + over, d / 2 + over; a, b, c, e = (x - W, h, z - D), (x + W, h, z - D), (x + W, h, z + D), (x - W, h, z + D); r0, r1 = (x - W, h + rise, z), (x + W, h + rise, z); m.quad(b, a, r0, r1, roof, both=True); m.quad(e, c, r1, r0, tint(roof, .84), both=True); tri(m, (x - w / 2, h, z - d / 2), (x - w / 2, h, z + d / 2), (x - w / 2, h + rise * .96, z), col); tri(m, (x + w / 2, h, z - d / 2), (x + w / 2, h, z + d / 2), (x + w / 2, h + rise * .96, z), col)


@place('kp_vuurtoring')
def light(far):      # a white tower on a stone terrace, a red gallery and lantern, the keepers' store at its foot; 31 m
    m = M(2); s = N(far, 28, 16, 9); m.lathe(0, 0, 0, [(8.6, -9, '#8f8472'), (8.2, 0, '#a89c88'), (8.2, 1.5, '#b4a892'), (7.7, 1.5, '#c7bca6'), (.1, 1.5, '#c7bca6')], s, STONE)
    m.lathe(0, 0, 0, [(4.5, 1.4), (4.5, 2.6, '#d8d2c4'), (4.1, 2.7), (3.75, 6), (3.3, 13), (2.95, 21), (3.0, 21.6), (3.7, 22.3), (3.9, 22.5), (3.9, 22.9), (2.2, 22.9)], s, WHITE)
    m.lathe(0, 0, 0, [(3.92, 22.4), (3.98, 22.9), (2.3, 22.95)], s, RED); m.lathe(0, 0, 0, [(2.25, 22.9), (2.25, 24.0)], s, RED); m.lathe(0, 0, 0, [(2.05, 24.0), (2.05, 26.9)], s, '#cfe0e2', gloss=.7); m.lathe(0, 0, 0, [(.7, 24.2), (.95, 25.4), (.7, 26.6)], s, '#fff2c4', .9)
    m.lathe(0, 0, 0, [(2.55, 26.8), (2.5, 27.1), (1.9, 28.3), (.9, 29.1), (.35, 29.4), (.35, 30.0), (.05, 30.4)], s, RED)
    if far < 2:
        k = N(far, 12, 8)
        for i in range(k): a = 2 * math.pi * i / k; c, q = math.cos(a), math.sin(a); m.rod((c * 3.8, 22.9, q * 3.8), (c * 3.8, 24.1, q * 3.8), .05, .05, 4, WHITE); m.rod((c * 2.06, 24.0, q * 2.06), (c * 2.06, 26.9, q * 2.06), .07, .07, 4, RED)
        for h in (23.5, 24.1): m.ring(0, h, 0, 3.8, .05, s, WHITE, axis=(0, 1, 0), sides=4)
        for h, a in ((6, -1.57), (11, -1.2), (16, -1.57), (8.5, 1.4), (14, 1.8)): r = np.interp(h, [2.7, 21], [4.05, 2.95]); m.box(math.cos(a) * r, h, math.sin(a) * r, .75, 1.3, .3, GLASS, yaw=-a - math.pi / 2)
        m.box(0, 1.5, -4.15, 1.3, 2.5, .5, GREEN)
    gable_house(m, 9.8, 1.5, 7.5, 5, 3.4, WHITE, RED, 1.8, far); [m.box(9.8 + q, .9, -1.05, .9, 1.4, .12, GLASS) for q in (-2.2, 0, 2.2)]
    for i in range(N(far, 11, 6)): a = math.pi * (.80 + 1.05 * i / (N(far, 11, 6) - 1)); m.box(math.cos(a) * 8, 1.5, math.sin(a) * 8, 2.7 * N(far, 1, 1.9), .85, .4, WHITE, yaw=-a - math.pi / 2)
    return m


@place('kp_kruis')
def cross(far):      # the great white navigation cross: a square pillar on steps, 15 m
    m = M(3); [m.box(0, -2.5 if i == 0 else .45 * i, 0, 6.2 - 1.3 * i, 2.95 if i == 0 else .45, 6.2 - 1.3 * i, tint(STONE, 1.02 + .05 * i)) for i in range(3)]; m.box(0, 1.35, 0, 2.5, 1.5, 2.5, '#e9e3d6'); q = [(1.0, 2.8), (.72, 10.4)]; c = [[(i * r, h, k * r) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, h in q]; [m.quad(c[0][(i + 1) % 4], c[0][i], c[1][i], c[1][(i + 1) % 4], WHITE) for i in range(4)]
    m.box(0, 10.3, 0, 1.75, .35, 1.75, WHITE); m.box(0, 10.6, 0, .95, 4.9, .95, WHITE); m.box(0, 12.6, 0, 3.5, .98, .96, WHITE); return m


@place('kp_hek')
def gate(far):      # the reserve's gate: two white gatehouses with curved gables and green iron roofs, one each side of the road, and a beam of old timber over it; the road is 6.4 m
    m = M(4)
    for s in (-1, 1):
        x = s * 9.4; gable_house(m, x, 0, 6.6, 8.4, 3.5, WHITE, GREEN, 2.0, far, .4)
        for z in (-4.25, 4.25):      # the gable, a curved outline of its own
            pts = [(-2.0, 3.0), (-2.0, 3.9), (-1.75, 4.5), (-1.25, 4.75), (-1.1, 5.4), (-.65, 5.95), (0, 6.2)]; pts = pts + [(-a, b) for a, b in pts[-2::-1]]; o = -.18 if z < 0 else .18; f = [(x + a, b, z + o) for a, b in pts]
            for i in range(1, len(f) - 1): tri(m, f[0], f[i], f[i + 1], WHITE)
            for a, b in zip(f, f[1:]): m.quad(a, b, (b[0], b[1], z - o), (a[0], a[1], z - o), '#ded8ca', both=True)
            [m.box(x + q, .9, z + o * .4, .95, 1.6, .12, GLASS) for q in (-1.9, 1.9)]; m.box(x, -.1, z + o * .4, 1.2, 2.5, .14, GREEN); (far < 2) and m.box(x, 4.35, z + o * 1.15, .5, .6, .06, GLASS)
        m.box(s * 5.55, -1, 0, .95, 7.6, .95, WHITE); m.box(s * 5.55, 6.5, 0, 1.25, .28, 1.25, '#ded8ca'); [m.box(s * (13.4 + 3.0 * i), -1, 0, 3.0, 2.3 - .25 * i, .5, WHITE) for i in range(3)]
        m.box(s * 6.08, .9, -2.4, .10, 1.1, 1.3, GLASS)
    m.box(0, 5.55, 0, 12.6, .55, .5, TIMBER); m.box(0, 6.25, 0, 11.6, .2, .36, tint(TIMBER, .8)); [m.box(q, 5.0, 0, .24, .6, .3, tint(TIMBER, .85)) for q in (-4.7, 4.7)]
    return m


# ---------------------------------------------------------------------------------------------------------------- ships
def hull(m, L, B, H, x0, x1, n, col, inside, sheer=.12, bluff=.55, side=(1, -1), deck=None, noise=0, stern=.7, seed=1, seg=6):
    """the shell of a ship along x (bow at −x): L long, B wide, H deep, from x0 to x1 (shares of its length)"""
    R = np.random.default_rng(seed); X = np.linspace(x0, x1, n); T = np.linspace(0, 1, seg)
    def pt(u, t, sd):
        w = min(1, (max(0, u) / bluff) ** .6 if u < bluff else 1) * (1 - (1 - stern) * max(0, (u - .75) / .25) ** 2); top = H * (1 + sheer * (2 * u - 1) ** 2 * (1.4 if u < .5 else 1)); y = -H * .35 + (top + H * .35) * t; f = (1 - (1 - t) ** 2.6) ** .55 if u > .12 else t ** .8; return np.array([(u - .5) * L - (1 - t) * 0 + (.10 * L * (1 - t) if u < .1 else 0) * (1 - u / .1 if u < .1 else 0), y, sd * B / 2 * w * f])
    for sd in side:
        for i in range(n - 1):
            for j in range(seg - 1):
                a, b, c, d = pt(X[i], T[j], sd), pt(X[i + 1], T[j], sd), pt(X[i + 1], T[j + 1], sd), pt(X[i], T[j + 1], sd); k = rgb(col(j / (seg - 1), R) if callable(col) else col); q = np.cross(b - a, d - a); (m.quad(a, b, c, d, k) if q[2] * sd > 0 else m.quad(b, a, d, c, k)); (m.quad(b, a, d, c, inside) if q[2] * sd > 0 else m.quad(a, b, c, d, inside)) if inside else None
    if deck is not None:
        for i in range(n - 1): a, b = pt(X[i], deck, 1), pt(X[i + 1], deck, 1); m.quad((a[0], a[1], -a[2]), (a[0], a[1], a[2]), (b[0], b[1], b[2]), (b[0], b[1], -b[2]), TIMBER if not inside else tint('#6e4632', .9), both=True)
    return pt


@place('kp_wrak')
def wreck(far):      # an old steamer broken in two on the sand, 66 m: the bow reared up, ribs bare amidships, the boiler, the stern settled and leaning; everything rust
    m = M(5); R = np.random.default_rng(5); rust = lambda t, r: tint(('#5a3c2c', '#54382a', '#5f4030', '#50362a', '#64442f')[r.integers(5)], r.uniform(.94, 1.05) * (.66 + .38 * t)); n = N(far, 15, 9, 6); g = N(far, 8, 6, 4)
    a = M(6); hull(a, 66, 11.5, 8.6, 0, .40, n, rust, '#4c3026', deck=.80, seed=7, seg=g); a.box(-17, 8.0, 0, 5, 2.4, 6.4, '#5f4030'); a.rod((-21, 7, 0), (-22.5, 19, .8), .32, .16, 6, '#6b3d2a'); a.rod((-21.8, 14, .4), (-14, 9, 2.2), .12, .10, 5, '#6b3d2a'); [a.rod((-30 + 2.6 * i, 9.2, q * (1.6 + .8 * i) * .8), (-30 + 2.6 * i, 10.3, q * (1.6 + .8 * i) * .8), .06, .06, 4, '#7a452e') for i in range(N(far, 6, 0)) for q in (-1, 1)]
    b = M(8); hull(b, 66, 11.5, 8.6, .60, 1.0, n, rust, '#4c3026', deck=.78, seed=9, stern=.45, seg=g); b.box(17, 6.9, 0, 9, 2.7, 7.4, '#67483a'); b.box(15.5, 9.6, 0, 5, 2.3, 5.6, '#745242'); [b.box(15.5 + q, 10.3, s * 2.84, .9, .9, .1, '#2a1f1b') for q in (-1.5, 0, 1.5) for s in (-1, 1)]; b.lathe(20.5, 9.4, 0, [(1.5, 0), (1.45, 5.6), (1.6, 5.6), (1.6, 6.1), (1.2, 6.1)], N(far, 12, 8, 6), '#4f362a', axis=(.22, 1, .16)); b.rod((27, 7, 0), (28.4, 16, -1), .26, .13, 6, '#6b3d2a')
    for q, pitch, roll, dx, dy, dz in ((a, .10, .12, -2, .4, 0), (b, -.03, -.24, 3, -1.4, 2.2)):
        V, Nn = np.array(q.V), np.array(q.N); cp, sp, cr, sr = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll); B = np.array([[cp, sp, 0], [-sp, cp, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]); k = len(m.V); m.V += list(V @ B.T + (dx, dy, dz)); m.N += list(Nn @ B.T); m.C += q.C; m.K += q.K; m.I += [k + i for i in q.I]
    m.lathe(1.2, 1.1, .5, [(.1, -3.4), (2.3, -3.4), (2.3, 3.4), (.1, 3.4)], N(far, 14, 9, 6), '#54392c', axis=(1, .05, .12))
    for i in range(N(far, 9, 6, 3)):      # ribs
        x = -7.4 + 15.5 * i / (N(far, 9, 6, 3) - 1)
        for s in (-1, 1):
            h = R.uniform(2.4, 6.4) * (.7 if s > 0 else 1); p = [(x, -1.2, s * 2.6), (x + .1, .5, s * 4.7), (x + .2, min(h, 3), s * 5.5), (x + .3, h, s * 5.65)]; [m.rod(u, v, .17, .15, 4, ('#4c3327', '#5e4030')[i % 2]) for u, v in zip(p, p[1:])]
    m.box(0, -.7, 0, 17, .8, 1.0, '#46302a')
    for i in range(N(far, 16, 7, 0)): x, z = R.uniform(-16, 18), R.uniform(-14, -6.4) * R.choice((-1, 1)); m.box(x, -.4, z, R.uniform(.8, 3.2), R.uniform(.5, 1.1), R.uniform(.2, 1.4), ('#573c2e', '#6b4a38', '#453028')[i % 3], yaw=R.uniform(0, 3))
    return clean(m)


@place('kp_spook')
def ghost(far):      # a three-master of the seventeenth century, 46 m, bow at −z: a high stern with a lantern, torn pale sails, slack shrouds; drawn by effects/phantom-ship.js, which gives it its own light
    m = M(10); R = np.random.default_rng(10); q = M(11); wood = lambda t, r: tint(('#a3ada6', '#959f99', '#b0b9b0')[r.integers(3)], r.uniform(.85, 1.1)); pt = hull(q, 38, 9.6, 6.2, 0, 1, N(far, 18, 10), wood, None, sheer=.34, bluff=.34, deck=.72, seed=12, stern=.72, seg=N(far, 8, 5))
    q.box(14.6, 5.6, 0, 8.6, 3.4, 6.4, '#a8b1a9'); q.box(16.4, 9.0, 0, 5, 2.5, 5.4, '#98a29b'); q.box(-13.6, 5.9, 0, 6, 1.5, 5.6, '#98a29b'); [q.box(19.0, h, z, .12, 1.1, .9, '#d9efc8', glow=.8) for h in (6.4, 9.6) for z in (-1.9, 0, 1.9)]; q.box(19.6, 11.8, 0, .9, 1.4, .9, '#e6f6c8', glow=1)
    [q.box(-10 + 3.2 * i, 2.7, s * 4.72, 1.0, .85, .5, '#252b29') for i in range(8) for s in (-1, 1)]; q.rod((-18.5, 6.4, 0), (-28, 11.6, 0), .34, .16, 7, '#a0a9a2')
    masts = ((-9.5, 27, 8.4), (1.0, 32, 9.6), (11.5, 24, 6.8)); cloth = '#f2f6ee'
    for i, (x, h, w) in enumerate(masts):
        q.rod((x, 3, 0), (x + .5, h, 0), .42, .14, 7, '#a0a9a2'); q.lathe(x + .3, h * .60, 0, [(.5, 0), (1.05, .15), (1.1, .9)], 8, '#98a29b')
        for lo, hi, k in ((.27, .57, 1.0), (.63, .87, .74)):
            y0, y1, W = h * lo, h * hi, w * k; q.rod((x + .4, y1, -W * .56), (x + .4, y1, W * .56), .15, .15, 5, '#a0a9a2'); n = N(far, 9, 5); v = np.linspace(-1, 1, n); rag = R.uniform(0, .42, n) * (R.random(n) > .25); rows = N(far, 5, 3)
            G = [[(x + .4 - 1.9 * math.sin(math.pi * min(1, t * 1.05)) * (1 - .35 * u * u), y1 - (y1 - y0) * t * (1 - rag[a]), u * W * .5 * (1 + .10 * t)) for a, u in enumerate(v)] for t in np.linspace(0, 1, rows)]
            for r in range(rows - 1):
                for a in range(n - 1):
                    if R.random() < (.05 + .16 * (r / rows)) : continue      # (holes)
                    q.quad(G[r][a], G[r][a + 1], G[r + 1][a + 1], G[r + 1][a], tint(cloth, R.uniform(.82, 1.08)), both=True)
        if far == 0: [q.rod((x + d, 5.5, s * 4.7), (x + .4, h * .60, s * .5), .05, .05, 3, '#b0b8b0') for s in (-1, 1) for d in (-1.4, 0, 1.4)]
    tri(q, (-27, 11, 0), (-12, 7.4, .3), (-9.4, 21, 0), cloth); V, Nn = np.array(q.V), np.array(q.N); T = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]); m.V = list(V @ T.T); m.N = list(Nn @ T.T); m.C, m.K, m.I = q.C, q.K, q.I; return clean(m)      # (its length laid along z)


# ---------------------------------------------------------------------------------------------------------------- Simon's Town and the coves
def sash(m, x, y, z, w, h, far, frame=WHITE): m.box(x, y, z - .03, w + .24, h + .24, .1, frame); m.box(x, y + .12, z - .07, w, h, .08, GLASS); (not far) and (m.box(x, y + .12 + h / 2, z - .12, w, .06, .05, frame), m.box(x, y + .12, z - .12, .05, h, .05, frame))
def cottage(k, w, d, h, wall, roof, trim, floors=1, hip=1.6, bay=False):
    def f(far):      # a naval cottage: plain plaster, sash windows, an iron roof, a porch on slim posts with a frill of iron lace
        m = M(20 + k); H = h * floors; m.box(0, -2.5, d / 2, w, H + 2.5, d, wall); m.box(0, -2.5, d / 2, w + .16, 2.9, d + .16, tint(STONE, 1.05)); W, D, r = w / 2 + .45, d / 2 + .45, 2.3 if floors == 1 else 2.5; a = [(-W, H, d / 2 - D), (W, H, d / 2 - D), (W, H, d / 2 + D), (-W, H, d / 2 + D)]; r0, r1 = (-W + hip * 1.6, H + r, d / 2), (W - hip * 1.6, H + r, d / 2)
        m.quad(a[1], a[0], r0, r1, roof, both=True); m.quad(a[3], a[2], r1, r0, tint(roof, .84), both=True); tri(m, a[0], a[3], r0, tint(roof, .92)); tri(m, a[2], a[1], r1, tint(roof, .92)); m.box(0, H - .22, d / 2, w + .5, .24, d + .5, trim)
        [(m.box(q * w * .27, H + r * .35, d * .55, .8, r * .95, .8, '#b0634a'), m.box(q * w * .27, H + r * 1.28, d * .55, 1.0, .16, 1.0, CREAM)) for q in ((-1, 1) if w > 9 else (1,))]
        n = max(2, round(w / 3.1)); door = n // 2
        for fl in range(floors):
            for i in range(n + (n + 1) % 2 * 0): x = -w / 2 + w * (i + .5) / n; (m.box(x, .4, -.05, 1.25, 2.35, .14, trim), m.box(x, .45, -.1, .95, 2.05, .1, tint(trim, .7))) if fl == 0 and i == door else sash(m, x, fl * h + .95, 0, 1.0, 1.55, far)
        for s in (-1, 1):
            for z in ((d * .3, d * .72) if d > 6 else (d * .5,)):
                for fl in range(floors): m.box(s * (w / 2 + .02), fl * h + .95, z, .1, 1.75, 1.2, WHITE); m.box(s * (w / 2 + .05), fl * h + 1.07, z, .1, 1.5, .95, GLASS)
        for x in (-w * .28, w * .28): m.box(x, .95 + (floors - 1) * h, d + .02, 1.1, 1.6, .1, GLASS)
        p, y = 2.1, .4; m.box(0, -2.5, -p / 2, w * .96, 2.5 + y, p, tint(STONE, .96)); m.box(0, -.4, -p - .3, 1.7, .6, .6, tint(STONE, .9)); m.quad((w * .5, 2.72 + y, -p - .22), (-w * .5, 2.72 + y, -p - .22), (-w * .5, 3.2 + y, 0), (w * .5, 3.2 + y, 0), tint(roof, 1.08), both=True); k_ = max(3, round(w / 2.4))
        for i in range(k_ + 1): x = -w * .48 + w * .96 * i / k_; m.box(x, y, -p + .12, .12, 2.7, .12, trim if trim != wall else WHITE)
        m.box(0, 2.42 + y, -p + .12, w * .96, .30, .05, WHITE if trim != WHITE else CREAM); (not far) and [m.box(-w * .48 + w * .96 * (i + .5) / (k_ * 5), 2.26 + y, -p + .12, .10, .18, .05, WHITE) for i in range(k_ * 5)]; m.box(0, y + .85, -p + .12, w * .30, .07, .07, WHITE); [m.box(s * w * .33, y + .85, -p + .12, w * .3, .07, .07, WHITE) for s in (-1, 1)]; return m
    return f
for _k, q in enumerate(((10.5, 7.5, 3.2, WHITE, '#9c4334', GREEN), (8.4, 7, 3.2, '#e9dcbf', '#8f9698', WHITE), (12.5, 8, 3.1, WHITE, '#54776a', '#2f4f6a'), (9.4, 8, 3.1, '#cfd9d6', '#9c4334', WHITE, 2), (11.4, 8.4, 3.1, '#f0e8d4', '#8f9698', '#7a3a30', 2))): thing(f'huis{_k}', 1100, .3)(cottage(_k, *q))


@thing('muur', 420, 0)
def wall(far): m = M(30); m.box(0, -1.4, 0, 4.04, 2.3, .42, '#b3a68f'); m.box(0, .88, 0, 4.06, .14, .56, WHITE); (not far) and [m.box(-1.7 + .55 * i + .1 * (j % 2), .05 + .27 * j, -.22, .46, .22, .05, tint('#b3a68f', .93 + .035 * ((i * 3 + j * 5) % 5))) for i in range(7) for j in range(3)]; return m      # 4 m of a low stone wall, coped white


def hok(k):
    c = ('#c8402f', '#e2b32c', '#2f6f9f', '#3f8f6a', '#e07a3a')[k]
    def f(far): m = M(40 + k); [m.box(x, -1.2, z, .16, 1.7, .16, TIMBER) for x in (-.85, .85) for z in (.2, 2.0)]; m.box(0, .5, 1.1, 2.05, 2.1, 2.1, c); W, D = 1.25, 1.3; m.quad((W, 2.55, 1.1 - D), (0, 3.35, 1.1 - D), (0, 3.35, 1.1 + D), (W, 2.55, 1.1 + D), WHITE, both=True); m.quad((-W, 2.55, 1.1 - D), (0, 3.35, 1.1 - D), (0, 3.35, 1.1 + D), (-W, 2.55, 1.1 + D), '#e4ded0', both=True); [tri(m, (-1.02, 2.6, z), (1.02, 2.6, z), (0, 3.28, z), c) for z in (.05, 2.15)]; m.box(0, .55, .02, .85, 1.75, .08, WHITE); m.box(0, .5, -.45, 1.9, .12, 1.0, TIMBER); [m.box(0, .12 + .2 * i, -1.1 - .25 * (1 - i), .9, .08, .28, TIMBER) for i in range(2)]; return m
    return f
for _k in range(5): thing(f'hok{_k}', 700, .3)(hok(_k))


def boat(k):
    c, t = (('#d8dfe0', '#2f6f9f'), ('#c8402f', WHITE), ('#3f8f8a', '#e2b32c'))[k]
    def f(far): m = M(50 + k); q = M(51); hull(q, 5.6, 2.0, .95, 0, 1, N(far, 9, 6), c, '#8d745a', sheer=.3, bluff=.5, deck=.45, seed=2, stern=.8, seg=N(far, 5, 4)); [q.box(x, .45, 0, .3, .08, 1.7, TIMBER) for x in (-.6, .8)]; [q.quad((-2.4, .9, s * .55), (2.6, .98, s * .82), (2.6, 1.08, s * .84), (-2.4, 1.0, s * .57), t, both=True) for s in (-1, 1)]; m.V, m.N, m.C, m.K, m.I = [v + np.array((0, .34, 0)) for v in np.array(q.V)], q.N, q.C, q.K, q.I; return m
    return f
for _k in range(3): thing(f'boot{_k}', 420, .6)(boat(_k))


@thing('vlonder', 420, 0)
def deck(far):      # 4 m of boardwalk with a rail on its far side (+z), where people stand and watch the birds
    m = M(60); n = N(far, 13, 1); [m.box(-2 + 4 * (i + .5) / n, .30, 0, 4 / n * .94, .09, 2.3, tint('#9c8a74', .9 + .14 * ((i * 5) % 7) / 7)) for i in range(n)]; [m.box(x, -2.2, z, .15, 2.55 if z < 0 else 3.6, .15, TIMBER) for x in (-1.9, .1) for z in (-1.0, 1.05)]; m.box(0, 1.32, 1.05, 4.04, .10, .16, '#a8967e'); [m.box(0, h, 1.05, 4.04, .06, .06, '#8d7a64') for h in (.65, .98)]; return m


# ---------------------------------------------------------------------------------------------------------------- what grows: proteas larger than life, reeds, arums
def protea(k):
    head, bract, green = (('#f3d9d6', '#d4587c', '#5f7f52'), ('#f0dccb', '#e08a98', '#6f8a58'), ('#fbe9b0', '#e8842c', '#7a8a4e'))[k]
    def f(far):
        m = M(70 + k); R = np.random.default_rng(70 + k); n = N(far, 120, 40); H = 1.35
        for i in range(n): a, t = i * 2.4, (i + .5) / n; r = .95 * math.sqrt(t); y = H * (1 - .55 * t) * R.uniform(.8, 1.05); leaf(m, (math.cos(a) * r * .72, max(.08, y * .70 - .12), math.sin(a) * r * .72), (math.cos(a) * (.35 + t), .9 - .6 * t, math.sin(a) * (.35 + t)), R.uniform(.40, .60) * N(far, 1, 1.5), .20 * N(far, 1, 1.7), tint(green, R.uniform(.72, 1.14)), .10)
        oval(m, (0, .40, 0), (.50, .40, .50), tint(green, .34), N(far, 8, 6), N(far, 4, 3))
        for i in range((7, 8, 11)[k]):
            a, r = i * 2.4 + .6, .80 * math.sqrt((i + .4) / (7, 8, 11)[k]); y = H * (1.03 - .36 * r); p = np.array((math.cos(a) * r, y, math.sin(a) * r)); s = (.20, .15, .12)[k] * R.uniform(.9, 1.15); d = np.array((math.cos(a) * r * .7, 1, math.sin(a) * r * .7)); d /= np.linalg.norm(d); u = np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); oval(m, p + d * s * .55, (s * .62, s * .80, s * .62), head, N(far, 7, 5), N(far, 4, 3))
            for j in range(N(far, 10, 5)): b = 2 * math.pi * j / N(far, 10, 5); o = u * math.cos(b) + v * math.sin(b); leaf(m, p + o * s * .30, d * (.72 if k < 2 else .35) + o * (.62 if k < 2 else 1), s * 1.75, s * .62 * N(far, 1, 1.8), tint(bract, .92 + .12 * (j % 2)), -.12 if k == 2 else 0)
        return m
    return f
for _k in range(3): thing(f'protea{_k}', 260, .9)(protea(_k))


def silver(k):
    def f(far):      # a silver tree, 5 to 7 m: a straight pale stem, a few steep limbs, tufts of long shining leaves
        m = M(75 + k); R = np.random.default_rng(75 + k); H = (6.4, 5.3, 7.0)[k]; m.rod((0, -.4, 0), (.12, H * .55, .05), .17, .11, N(far, 7, 5), '#8f8778'); m.rod((.12, H * .55, .05), (.2, H * .9, .1), .11, .04, N(far, 6, 4), '#8f8778'); C = ('#a9bab0', '#bccac0', '#8fa498', '#d0dad2'); tips = [(.2, H * .93, .1, .9)]
        for i in range(N(far, 16, 11)): a, h = i * 2.4, H * (.28 + .048 * i); L = 1.75 - .085 * i + R.uniform(-.2, .2); e = (math.cos(a) * L, h + L * .75, math.sin(a) * L); m.rod((.08, h, .03), e, .05, .02, 4, '#8f8778'); tips += [(*e, 1.0), (e[0] * .62, h + L * .52, e[2] * .62, .8)]
        for i, (x, y, z, s) in enumerate(tips):
            for j in range(N(far, 32, 11)): u, v = j * 2.4 + i, 1 - 1.7 * (j + .5) / N(far, 32, 11); r = math.sqrt(max(0, 1 - v * v)); leaf(m, (x, y, z), (math.cos(u) * r, v + .35, math.sin(u) * r), s * R.uniform(.50, .74), .15 * N(far, 1, 2.2), tint(C[(i + j) % 4], R.uniform(.70, 1.0)), .16)
        return m
    return f
for _k in range(3): thing(f'silwer{_k}', 620, 1.2)(silver(_k))


def aloe(k):
    def f(far):      # a bitter aloe, 1.9 m: a rosette of thick grey-green leaves, candles of orange-red flowers
        m = M(85 + k); R = np.random.default_rng(85 + k); n = N(far, 26, 13); G = ('#7f9478', '#8a9c84', '#72886f')[k]; m.rod((0, -.4, 0), (0, .5, 0), .13, .12, N(far, 6, 4), '#8c7c62')
        for i in range(n): a = i * 2.39996; t = i / n; leaf(m, (math.cos(a) * .08, .42 + .16 * t, math.sin(a) * .08), (math.cos(a), .25 + 1.3 * t, math.sin(a)), .78 - .2 * t, .16 * N(far, 1, 1.4), tint(G, R.uniform(.82, 1.12)), .10)
        for i in range((4, 3, 5)[k]):
            a = i * 2.4 + .5; x, z = math.cos(a) * .20, math.sin(a) * .20; h = 1.55 + .28 * ((i * 7) % 3) / 2; m.rod((x * .3, .55, z * .3), (x, h - .42, z), .028, .022, 4, '#7c6a4a'); m.lathe(x, h - .46, z, [(.03, 0, '#f0a63c'), (.085, .06, '#ee8a2c'), (.08, .24, '#dd4f24'), (.05, .42, '#b93322'), (.01, .52, '#96281e')], N(far, 8, 5), '#dd4f24')
        return m
    return f
for _k in range(3): thing(f'aalwyn{_k}', 300, .7)(aloe(_k))


@thing('riet', 240, .7)
def reeds(far):      # tall restio reeds at the water, 2.2 m, rust-brown heads
    m = M(80); R = np.random.default_rng(80)
    for i in range(N(far, 64, 20)): a, r = R.uniform(0, 6.28), 1.1 * math.sqrt(R.random()); x, z = r * math.cos(a) * 1.5, r * math.sin(a); h = R.uniform(1.2, 2.2); q = R.uniform(-.28, .28, 2); w = N(far, .03, .08); c = tint(('#6f7c42', '#8a8a4a', '#5f7040')[i % 3], R.uniform(.85, 1.12)); m.quad((x - w, -.3, z), (x + w, -.3, z), (x + q[0] + w * .4, h, z + q[1]), (x + q[0] - w * .4, h, z + q[1]), c, both=True); (i % 2 == 0) and oval(m, (x + q[0], h, z + q[1]), (.05, .17, .05), '#8a5a34', 4, 3)
    return m


@thing('aronskelk', 150, .7)
def arums(far):      # a clump of white arum lilies
    m = M(81); R = np.random.default_rng(81)
    for i in range(N(far, 22, 9)): a = i * 2.4; r = .5 * math.sqrt(i / 22); leaf(m, (math.cos(a) * r, .05, math.sin(a) * r), (math.cos(a) * .6, 1, math.sin(a) * .6), R.uniform(.5, .75), .22, tint('#3f6b3a', R.uniform(.8, 1.15)), .25)
    for i in range(8): a = i * 2.4 + 1; r = .42 * math.sqrt((i + .5) / 8); h = R.uniform(.72, .95); x, z = math.cos(a) * r, math.sin(a) * r; m.rod((x, 0, z), (x, h, z), .018, .015, 3, '#5f8a4a'); m.lathe(x, h - .02, z, [(.012, 0), (.05, .08), (.12, .20), (.15, .24)], N(far, 7, 4), '#fbf8ee', axis=(math.cos(a) * .4, 1, math.sin(a) * .4)); oval(m, (x + .02, h + .11, z), (.015, .07, .015), '#e8b42c', 4, 3)
    return m


# ---------------------------------------------------------------------------------------------------------------- birds in the water, baboons at rest, the farm
def flamingo(k):
    def f(far):      # three greater flamingos on long legs, 1.5 m: pale rose, red shoulders, black-tipped bills
        m = M(90 + k); R = np.random.default_rng(90 + k)
        for i in range(3):
            x, z, yaw = (-1.1, .2, 1.0)[i] + R.uniform(-.2, .2), (.2, -.7, .6)[i], R.uniform(0, 6.28); c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + a * c + d * s, b, z - a * s + d * c); PK, RO = '#f0c3bd', '#e0607a'; n = N(far, 8, 5); low = (i + k) % 3 == 0
            [m.rod(w(q * .06, -.5, .02), w(q * .05, .80, 0), .014, .017, 4, '#e08a90') for q in (-1, 1)]; oval(m, w(0, .98, 0), (.14, .16, .29), PK, n, N(far, 6, 4), yaw, .12); [oval(m, w(q * .115, 1.0, .05), (.045, .12, .25), RO, n, 4, yaw, .16) for q in (-1, 1)]; oval(m, w(0, .98, .30), (.07, .06, .12), PK, 6, 3, yaw, .3)
            K = [(0, 1.05, -.24), (0, 1.22, -.42), (0, 1.12, -.58), (0, .62, -.62), (0, .20, -.56)] if low else [(0, 1.05, -.24), (0, 1.16, -.42), (0, 1.36, -.40), (0, 1.58, -.28), (0, 1.74, -.34)]; [m.rod(w(*a), w(*b), .040 - .003 * j, .037 - .003 * j, N(far, 6, 4), PK) for j, (a, b) in enumerate(zip(K, K[1:]))]; hx, hy, hz = K[-1]; oval(m, w(0, hy, hz), (.045, .05, .065), PK, 6, 4, yaw); m.rod(w(0, hy - .01, hz - .05), w(0, hy - .07, hz - .14), .026, .022, 5, '#efb0a8'); m.rod(w(0, hy - .07, hz - .14), w(0, hy - .14, hz - .15), .022, .008, 5, '#241f20')
        return m
    return f
for _k in range(3): thing(f'flamink{_k}', 420, 0)(flamingo(_k))


def sitter(k):
    def f(far):      # a baboon that sits and looks, 1 m: heavy mane, long dark muzzle, hands on its knees; the third holds a young one
        m = M(100 + k); C, F, D = '#7d6d50', '#5f5340', '#38302a'; n = N(far, 10, 6); r = N(far, 7, 4); o = lambda p, q, col, t=0.: oval(m, p, q, col, n, r, 0, t)
        o((0, .36, .10), (.22, .34, .24), C, -.12); o((0, .66, -.02), (.25, .24, .22), F); o((0, .55, -.14), (.15, .24, .12), '#988765'); o((0, .92, -.12), (.135, .14, .145), F); o((0, .86, -.31), (.062, .056, .16), D, -.22); o((0, .97, -.235), (.10, .028, .05), C); [o((q * .13, .93, -.09), (.022, .042, .03), D) for q in (-1, 1)]
        for q in (-1, 1): o((q * .21, .20, -.12), (.10, .13, .23), C); m.rod((q * .20, .70, -.10), (q * .24, .42, -.27), .062, .05, 6, C); m.rod((q * .24, .42, -.27), (q * .17, .26, -.36), .05, .038, 6, C); o((q * .16, .25, -.37), (.045, .035, .06), D); o((q * .18, .03, -.36), (.055, .035, .11), D)
        m.rod((0, .12, .30), (.10, .22, .52), .03, .026, 5, C); m.rod((.10, .22, .52), (.24, -.05, .72), .026, .02, 5, C)
        if k == 2: o((0, .46, -.31), (.085, .11, .08), '#4a4036'); o((0, .60, -.35), (.062, .065, .062), '#4a4036'); o((0, .585, -.41), (.034, .032, .03), '#a98772')
        if k == 1: o((.20, .62, -.42), (.04, .04, .05), D); o((.21, .66, -.44), (.05, .05, .05), '#d9a03a')
        return m
    return f
for _k in range(3): thing(f'bobbejaan{_k}', 320, .6)(sitter(_k))


@thing('opstal', 1500, .2)
def farmhouse(far):      # Buffelsfontein: a long white farmhouse under thatch, a curved gable over the door, green shutters
    m = M(110); T = '#8c7a5a'; gable_house(m, 0, 4, 19, 7.4, 3.3, WHITE, T, 3.4, far, .5); m.box(0, 6.55, 4, 20.2, .26, .7, '#6f6048'); [m.box(q * 9.2, 5.6, 4, 1.3, 2.2, 1.0, WHITE) for q in (-1, 1)]; pts = [(-2.3, 0), (-2.3, 3.5), (-2.05, 4.3), (-1.4, 4.6), (-1.25, 5.5), (-.75, 6.3), (0, 6.75)]; pts = pts + [(-a, b) for a, b in pts[-2::-1]]; f = [(a, b, -.12) for a, b in pts]
    for i in range(1, len(f) - 1): tri(m, f[0], f[i], f[i + 1], WHITE)
    for a, b in zip(f, f[1:]): m.quad(a, b, (b[0], b[1], 2.4), (a[0], a[1], 2.4), '#e2dccd', both=True)
    m.box(0, 0, -.2, 1.4, 2.5, .12, GREEN); sash(m, 0, 3.4, -.14, .9, 1.2, far)
    for x in (-7.4, -4.6, 4.6, 7.4): sash(m, x, .9, .28, 1.1, 1.6, far); [m.box(x + q * .92, .95, .20, .58, 1.75, .07, GREEN) for q in (-1, 1)]
    m.box(0, -1.2, -1.2, 20, 1.45, 2.6, tint(STONE, 1.05)); return m
@thing('skuur', 1500, .2)
def barn(far): m = M(111); gable_house(m, 0, 3, 11, 6, 3.0, WHITE, '#8c7a5a', 2.7, far, .4); m.box(0, 0, -.03, 2.4, 2.6, .12, GREEN); [m.box(q * 3.7, 1.3, -.02, .7, .7, .1, GLASS) for q in (-1, 1)]; return m
@thing('ruine', 900, .2)
def ruin(far):      # what is left of the old gate's house: rough walls with gaps, one gable
    m = M(112); R = np.random.default_rng(112)
    def row(a, b, H, top, holes=()):
        L = math.dist(a, b); n = max(2, round(L / N(far, .75, 1.0))); yaw = -math.atan2(b[1] - a[1], b[0] - a[0]); k = N(far, .36, .54)
        for i in range(n):
            t = (i + .5) / n; y = -.8; h = H * top(t)
            while y < h:
                if not any(p < t * L < q and u < y < v for p, q, u, v in holes): m.box(a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t, L / n * 1.03, k, .55 + R.uniform(-.05, .05), tint(('#b0a48e', '#aa9d87', '#b6aa95')[R.integers(3)], R.uniform(.96, 1.04)), yaw)
                y += k
    row((-4.6, 0), (4.6, 0), 2.7, lambda t: .95 - .5 * (t > .72) - .12 * abs(math.sin(9 * t)), ((3.9, 5.1, -2, 2.1), (1.4, 2.4, .8, 1.9))); row((-4.6, 5), (4.6, 5), 2.3, lambda t: .5 + .4 * abs(math.sin(4 * t + 1))); row((-4.6, 0), (-4.6, 5), 4.7, lambda t: .55 + .45 * (1 - abs(2 * t - 1))); row((4.6, 0), (4.6, 5), 2.2, lambda t: .9 - .6 * t); m.box(0, -.75, 2.5, 9, .8, 4.8, '#a39a7e'); return m
@thing('windpomp', 900)
def pump(far):      # a farm's wind pump, 9.7 m to its hub, with a round tank of tin beside it; its wheel is a thing of its own that turns
    m = M(121); G = '#8d9396'; w = lambda y: 1.25 - .115 * y
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): m.rod((a * w(0), -.6, b * w(0)), (a * w(9.3), 9.3, b * w(9.3)), .075, .05, N(far, 5, 3), G)
    for k in range(4):
        y, z = .2 + 2.2 * k, 2.4 + 2.2 * k
        for a, b, c, d in ((1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1), (-1, 1, 1, 1)): m.rod((a * w(z), z, b * w(z)), (c * w(z), z, d * w(z)), .04, .04, 3, G); far or m.rod((a * w(y), y, b * w(y)), (c * w(z), z, d * w(z)), .028, .028, 3, G)
    m.box(0, 9.2, 0, .9, .08, .9, '#8d745a'); m.box(0, 9.45, .1, .32, .42, .9, '#6d7478'); m.rod((0, 9.7, .4), (0, 9.7, 2.5), .05, .04, 4, G); m.box(0, 9.15, 2.9, .05, 1.1, 1.5, '#a8382c'); m.rod((0, .3, 0), (0, 9.2, 0), .04, .04, 3, '#5a5148')
    n = N(far, 20, 10); m.lathe(3.9, -.5, .4, [(2.0, 0), (2.0, 1.75), (2.06, 1.8), (1.9, 1.8), (1.9, 1.55)], n, '#9aa19f'); m.lathe(3.9, 1.05, .4, [(1.92, 0), (.02, .01)], n, '#2f4a4c'); [m.lathe(3.9, .02 + .5 * k, .4, [(2.0, 0), (2.06, .06), (2.0, .12)], n, '#858d8c') for k in range(3) if not far]; m.rod((0, 2.0, 0), (2.5, 1.9, .3), .05, .05, 4, G); return m
@thing('windwiel', 900)
def wheel(far):      # eighteen blades of tin round a hub, 2.3 m each, turned a little to the wind
    m = M(122); n = N(far, 18, 12); z = -.75
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); p = lambda r, t, d: np.array((c * r - s * t, s * r + c * t, z + d)); w0, w1 = 1.1 / n, 4.9 / n; A, B, C, D = p(.75, -w0, -.05), p(.75, w0, .07), p(2.3, w1 * .8, .16), p(2.3, -w1 * .8, -.10); col = '#dfe3e2' if k % 6 else '#a8382c'; tri(m, A, B, C, col); tri(m, A, C, D, col)
        if k % 3 == 0: m.rod((0, 0, z + .05), tuple(p(2.2, 0, .1)), .03, .025, 3, '#8d9396')
    m.rod((0, 0, z - .15), (0, 0, .1), .16, .16, 6, '#6d7478'); return m
@thing('tafel', 220, .6)
def table(far): m = M(113); m.box(0, .72, 0, 2.2, .12, .95, '#a08c70'); [m.box(q * .8, -.2, 0, .12, .95, .8, '#8d745a') for q in (-1, 1)]; [m.box(0, .40, s * .92, 2.2, .09, .32, '#a08c70') for s in (-1, 1)]; [m.box(q * .8, -.2, s * .92, .12, .62, .22, '#8d745a') for q in (-1, 1) for s in (-1, 1)]; return m


# ---------------------------------------------------------------------------------------------------------------- the two files
def flat(m):
    V, I, Nn, C = (np.array(q, float) for q in (m.V, m.I, m.N, m.C)); return rocks.packed(V, I.astype(int), Nn, C)


def main():
    from pack_kit import pack
    A = {}
    for n, f in PLACE.items():
        for l in range(3): A[n + ('' if not l else f'-lod{l}')] = flat(clean(f(l)))
        print(n, [A[n + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    A.update(rocks.kit()); old = json.load(open(P('models/chapmans/coast.json')))['assets']; A.update({k: v for k, v in old.items() if any(k.startswith(p) for p in ('cp_kransround_wornrock', 'cp_kranspool_wornrock', 'cp_kransseal_wornrock', 'cp_kransbattery_wornrock', 'cp_kransruin_wornrock', 'cp_guns'))}); za = json.load(open(P('models/kaap/capepoint.json')))['assets']; A.update({k: v for k, v in za.items() if k.split('-')[0] in ('za_vlag', 'za_kraam', 'za_walvis', 'za_skuit', 'za_kar', 'za_karb', 'za_bakkie', 'za_lamp', 'za_benk')})
    f = P('models/capepoint/place.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': 50, 'note': 'Cape Point: tools/capepoint/kit.py', 'lifted': ['za_kraam'], 'assets': A}, open(f, 'w'), separators=(',', ':')); print('place', os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')
    T = json.load(open(P('models/nippon/tokyo-street.json'))); K = {n: two(f) for n, f in EXTRA.items()}; f = P('models/capepoint/street.json'); open(f, 'w').write(json.dumps({'format': T['format'], 'note': 'Cape Point: tools/capepoint/kit.py', 'sheet': T['sheet'], 'assets': K, 'reach': REACH, 'foot': FOOT}, separators=(',', ':'))); pack(f); print(len(K), 'things', os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
