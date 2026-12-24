#!/usr/bin/env python3
"""The Grossglockner road's own models, in numpy: Ferleiten's toll hall and what stands round it, the number stones of the 14 bends and one thing for each, the snow blower, a snowman, forgotten skis.
Three levels each, in the placed models' format; fronts face −z.
  python3 tools/glockner/kit.py      → models/glockner/road.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
for p in ('tools', 'tools/falls'): sys.path.insert(0, os.path.join(ROOT, p))
from pittsburgh_kit import M, rgb
from kit import lump, pack, noise, hexed, mix, SCALE      # Falls Creek's helpers (tools/falls/kit.py)
STONE, STONED, STONEL, SLATE, WOOD, WOODD, WOODL, SHING, WHITE, RED, GLASS, STEEL, SNOWC, GRASS, PINK = '#8e9089', '#74766f', '#a9aaa3', '#2b3136', '#7a5232', '#543620', '#a67a4c', '#5e4a3b', '#f1efe8', '#b3202a', '#33454f', '#8f989d', '#dfe7f0', '#4d6a2c', '#d2477c'


# ------------------------------------------------------------------------------------------------ letters, from a font's outlines
def glyphs(text, high, face='DejaVu Sans'):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    import shapely
    from shapely.geometry import Polygon
    k = 100; T = TextPath((0, 0), text, size=k, prop=FontProperties(family=face, weight='bold')); rings = [Polygon(q) for q in T.to_polygons(closed_only=True) if len(q) > 3]; rings = [q.buffer(0) for q in rings]; shape = None
    for q in sorted(rings, key=lambda q: -q.area): shape = q if shape is None else shape.symmetric_difference(q)
    shape = shape.simplify(.5); capH = 72.9; out = []
    for t in shapely.constrained_delaunay_triangles(shape).geoms: c = np.array(t.exterior.coords)[:3]; a = np.cross(np.r_[c[1] - c[0], 0], np.r_[c[2] - c[0], 0])[2]; out.append((c if a > 0 else c[::-1]) * high / capH)
    P = np.array(out); x0, x1 = P[..., 0].min(), P[..., 0].max(); P[..., 0] -= (x0 + x1) / 2; return P


def write(m, text, at, high, col, front=-1, wide=None, gloss=0):      # flat letters on a face that looks −z (front −1) or +z; at: the middle of the line's foot
    P = glyphs(text, high); w = P[..., 0].max() - P[..., 0].min(); k = min(1, wide / w) if wide else 1; V = []
    for t in P * k:
        q = [(at[0] + front * c[0], at[1] + c[1], at[2]) for c in t]; V += q
    m.add(V, [(0, 0, front)] * len(V), rgb(col), list(range(len(V))), 0, gloss)


def slab(m, x, y, z, w, h, d, col, seed, rough=.035, taper=.0):      # a hewn block: its corners a little out of true
    r = np.random.default_rng(seed); W, D = w / 2, d / 2; p = [np.array((sx * W * (1 - taper * j), h * j, sz * D * (1 - taper * j * .5))) + r.uniform(-rough, rough, 3) for j in (0, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; p = [q + (x, y, z) for q in p]; c = rgb(col) * r.uniform(.92, 1.08)
    for q in ((1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)): m.quad(*[p[i] for i in q], c)
    m.quad(p[4], p[7], p[6], p[5], c * 1.08)


def masonry(m, x, y, z, w, h, d, seed, fine=True, col=STONE):      # coursed rubble: a core, and on its faces blocks that stand out by a finger
    m.box(x, y, z, w - .06, h, d - .06, STONED)
    if not fine: m.box(x, y, z, w, h, d, col); return
    r = np.random.default_rng(seed); yy = y
    while yy < y + h - .05:
        ch = min(r.uniform(.26, .42), y + h - yy); 
        for face, L in (('f', w), ('b', w), ('l', d), ('r', d)):
            u = -L / 2
            while u < L / 2 - .04:
                bw = min(r.uniform(.35, .8), L / 2 - u); c = hexed(mix(col, STONEL if r.random() < .5 else STONED, r.uniform(0, .55))); o = r.uniform(.0, .035); a, b = u + .012, u + bw - .012; y0, y1 = yy + .012, yy + ch - .012
                if face in 'fb': sg = -1 if face == 'f' else 1; zz = z + sg * (d / 2 + o); q = [(x + a, y0, zz), (x + b, y0, zz), (x + b, y1, zz), (x + a, y1, zz)]; m.quad(*(q[::-1] if sg < 0 else q), c)
                else: sg = -1 if face == 'l' else 1; xx = x + sg * (w / 2 + o); q = [(xx, y0, z + a), (xx, y0, z + b), (xx, y1, z + b), (xx, y1, z + a)]; m.quad(*(q if sg < 0 else q[::-1]), c)
                u += bw
        yy += ch


def beam(m, a, b, w, h, col): a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.cross(d, (0, 1, 0)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > .01 else np.array((1., 0, 0)); u = np.cross(s, d); _prism(m, a, b, s * w / 2, u * h / 2, col)
def _prism(m, a, b, s, u, col):
    p = [q + i * s + j * u for q in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; c = (p[0] + p[6]) / 2
    for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        v = [p[i] for i in q]; n = np.cross(v[1] - v[0], v[3] - v[0]); m.quad(*(v if n @ (sum(v) / 4 - c) > 0 else v[::-1]), col)


# ------------------------------------------------------------------------------------------------ the number stones
def kehre(n, high):
    def f(far):
        m = M(100 + n); r = np.random.default_rng(100 + n)
        slab(m, 0, -.5, 0, 1.9, .82, .95, STONED, n, .05); slab(m, 0, .30, 0, 1.42, 2.15, .42, STONEL, 40 + n, .03, .10)
        if far < 2: slab(m, -.98, -.45, -.18, .55, .72, .5, STONE, 60 + n, .06, .25); slab(m, .92, -.45, .2, .6, .62, .55, STONE, 80 + n, .06, .25)
        for sg in (-1, 1):
            z = sg * .295; m.box(0, .62, sg * .235, 1.10, 1.58, .06, SLATE)
            if far < 2: write(m, 'KEHRE', (0, 1.94, z - sg * -.012), .15, WHITE, sg); write(m, str(n), (0, 1.02, z - sg * -.012), .78, WHITE, sg, .96); write(m, f'{high} m', (0, .74, z - sg * -.012), .155, '#e8c34a', sg)
            else: write(m, str(n), (0, 1.02, z - sg * -.012), .78, WHITE, sg, .96)
        return m
    return f


# ------------------------------------------------------------------------------------------------ Ferleiten
HALLW, HALLD, EAVE, RIDGE = 25.0, 12.5, 5.0, 9.3      # the roof: across the road, along it, its eaves, its ridge


def hall(far):      # a broad gable of larch over five lanes: stone piers, two islands with booths, barriers up; the road runs through under it along z
    m = M(7); fine = far == 0; W, D = HALLW / 2, HALLD / 2; r = np.random.default_rng(7)
    for sx in (-1, 1):
        for z in (-4.3, 4.3): masonry(m, sx * 10.9, -1.2, z, 1.25, 4.6, 1.25, 11 + int(z) + sx, fine); m.box(sx * 10.9, 3.4, z, 1.45, .16, 1.45, STONEL); m.box(sx * 10.9, 3.56, z, .46, 1.4, .46, WOODD)
        # the islands: low, their noses rounded, a kerb round them
        X = sx * 5.15; m.box(X, -1.0, 0, 1.7, 1.17, 10.4, STONEL); 
        for sz in (-1, 1): m.lathe(X, -1.0, sz * 5.2, [(.85, 0), (.85, 1.17), (.01, 1.17)], 14 if fine else 8, STONEL); m.lathe(X, .17, sz * 5.35, [(.17, 0), (.17, .8), (.14, .86), (.01, .88)], 10 if fine else 6, RED); m.lathe(X, .42, sz * 5.35, [(.178, 0), (.178, .16)], 10 if fine else 6, WHITE); m.lathe(X, .72, sz * 5.35, [(.178, 0), (.178, .12)], 10 if fine else 6, WHITE)
        for z in (-4.3, 4.3): m.box(X, .1, z, .42, 4.9, .42, WOODD); m.box(X, .1, z, .56, .7, .56, STONE)
        # the booth
        m.box(X, .17, 0, 1.44, .98, 3.5, WOOD); m.box(X, 2.42, 0, 1.6, .26, 3.7, WOODD); m.box(X, 2.68, 0, 1.9, .10, 4.0, SHING); m.box(X, 1.15, 0, 1.30, 1.27, 3.36, GLASS, gloss=.7)
        for z in (-1.7, -.6, .6, 1.7): m.box(X, 1.12, z, 1.42, 1.32, .09, WOODL)
        if fine:
            for z in np.arange(-1.6, 1.7, .4): m.box(X, .22, z, 1.48, .86, .035, WOODD)
            for z in (-1.15, 1.15): m.box(X + sx * -.76, 1.05, z, .22, .06, .9, STEEL); m.box(X, .17, z * 3.05, .5, .42, .5, STONEL); lump(m, (X, .75, z * 3.05), (.42, .34, .42), 3, 9, GRASS, RED, .2, topfrom=.1)
        # the barriers, raised: red and white
        for lane in (-1, 1):
            bx, bz = X + lane * .62, -2.45; m.box(bx, .17, bz, .3, .95, .3, RED)
            for i in range(8 if fine else 4):
                k = 8 if fine else 4; L0, L1 = i / k * 3.0, (i + 1) / k * 3.0; m.rod((bx + lane * .10 * L0 / 3, 1.0 + L0 * .985, bz - L0 * .16), (bx + lane * .10 * L1 / 3, 1.0 + L1 * .985, bz - L1 * .16), .055, .055, 6 if fine else 4, RED if i % 2 else WHITE)
        # a green lamp over each lane
        for lx in (sx * 1.75, sx * 8.0): m.box(lx, EAVE - .72, -D + .55, .62, .62, .16, SLATE); m.lathe(lx, EAVE - .41, -D + .46, [(.20, 0), (.19, .03), (.01, .04)], 12, '#49d06a', .8, axis=(0, 0, -1))
    for z in (-4.3, 0, 4.3):      # tie beams, king posts, braces
        beam(m, (-W + .5, EAVE - .1, z), (W - .5, EAVE - .1, z), .36, .42, WOODD); m.box(0, EAVE, z, .32, RIDGE - EAVE - .3, .32, WOODD)
        for sx in (-1, 1):
            if far < 2: beam(m, (sx * .1, EAVE + .5, z), (sx * 5.2, EAVE + 2.3, z), .2, .24, WOOD); beam(m, (sx * 5.15, EAVE + .1, z), (sx * 7.9, EAVE + 1.4, z), .2, .24, WOOD)
            if abs(z) > 1: beam(m, (sx * 5.15, 3.6, z), (sx * 6.7, EAVE - .15, z), .2, .22, WOOD); beam(m, (sx * 10.9, 3.9, z), (sx * 9.5, EAVE - .15, z), .2, .22, WOOD)
    slope = math.hypot(W + .6, RIDGE - EAVE + .1)
    for sx in (-1, 1):      # the roof: boards below, courses of larch shingles above
        lo, hi = np.array((sx * (W + .6), EAVE - .28, 0)), np.array((0, RIDGE, 0)); n = np.cross(hi - lo, (0, 0, 1)); n = n / np.linalg.norm(n); n = n if n[1] > 0 else -n; T = n * .26; a, b = lo + (0, 0, -D - .7), lo + (0, 0, D + .7); c, d = hi + (0, 0, D + .7), hi + (0, 0, -D - .7)
        under = [a, b, c, d]; q = np.cross(under[1] - under[0], under[3] - under[0]); m.quad(*(under if q[1] < 0 else under[::-1]), WOODL)
        for v in ((a, d), (b, c)): beam(m, v[0] + T * .5, v[1] + T * .5, .10, .44, WOODD)
        beam(m, a + T * .5, b + T * .5, .10, .34, WOODD); rows = (17, 8, 1)[far]
        for i in range(rows):
            u0, u1 = i / rows, (i + 1) / rows + (.02 if rows > 1 else 0); p0, p1 = lo + (hi - lo) * u0 + T * 1.25, lo + (hi - lo) * min(1, u1) + T * .98; col = hexed(mix(SHING, ['#6f5c4c', '#4c3c31', '#7d6b5a'][i % 3], .45)); v = [p0 + (0, 0, -D - .7), p0 + (0, 0, D + .7), p1 + (0, 0, D + .7), p1 + (0, 0, -D - .7)]; q = np.cross(v[1] - v[0], v[3] - v[0]); m.quad(*(v if q[1] > 0 else v[::-1]), col)
            if fine:
                for z in np.arange(-D - .6, D + .6, .52): zz = z + r.uniform(-.1, .1); g = hexed(mix(SHING, '#8b7a69' if r.random() < .5 else '#40322a', r.uniform(.2, .6))); e0, e1 = p0 + n * .012, p1 + n * .012; v = [e0 + (0, 0, zz), e0 + (0, 0, zz + .30), e1 + (0, 0, zz + .30), e1 + (0, 0, zz)]; q = np.cross(v[1] - v[0], v[3] - v[0]); m.quad(*(v if q[1] > 0 else v[::-1]), g)
    beam(m, (0, RIDGE + .30, -D - .75), (0, RIDGE + .30, D + .75), .5, .14, WOODD)
    for sz in (-1, 1):      # the gables: upright boards, the name on a beam, a clock
        z = sz * (D - .25); n = (46, 23, 1)[far]; top = lambda x: EAVE + .05 + (RIDGE - EAVE - .3) * (1 - abs(x) / W)
        for i in range(n):
            x0, x1 = -W + 1 + (2 * W - 2) * i / n, -W + 1 + (2 * W - 2) * (i + 1) / n - (.03 if n > 1 else 0); col = hexed(mix(WOOD, WOODL if i % 3 else WOODD, r.uniform(0, .35)))
            if n > 1: v = [(x0, EAVE + .1, z), (x1, EAVE + .1, z), (x1, top(x1), z), (x0, top(x0), z)]
            else: v = [(-W + 1, EAVE + .1, z), (W - 1, EAVE + .1, z), (0, RIDGE - .3, z), (0, RIDGE - .3, z)]
            for w in (v, v[::-1]): m.quad(*[np.array(q) for q in w], col) if n > 1 else m.add(w[:3] if w is v else w[1:], [(0, 0, -1 if w is v else 1)] * 3, rgb(col), [0, 2, 1] if w is v else [0, 1, 2])
        zz = z + sz * .25; m.box(0, EAVE + .02, z + sz * .12, 15.6, 1.02, .14, WOODD); write(m, 'MAUTSTELLE FERLEITEN', (0, EAVE + .28, zz), .52, '#f4ecd8', sz, 14.4); m.box(0, EAVE + 1.12, z + sz * .08, 3.4, .5, .08, WOODD); write(m, '1151 m', (0, EAVE + 1.21, zz - sz * .07), .32, '#e8c34a', sz)
        m.lathe(0, EAVE + 2.55, z + sz * .04, [(.72, 0), (.72, .10), (.66, .13), (.01, .13)], (24, 14, 8)[far], WOODD, axis=(0, 0, sz)); m.lathe(0, EAVE + 2.55, z + sz * .17, [(.62, 0), (.01, .012)], (24, 14, 8)[far], WHITE, axis=(0, 0, sz))
        if far < 2: beam(m, (0, EAVE + 2.55, zz + sz * .01), (-sz * .28, EAVE + 2.82, zz + sz * .01), .06, .03, SLATE); beam(m, (0, EAVE + 2.55, zz + sz * .012), (sz * .10, EAVE + 3.06, zz + sz * .012), .045, .03, SLATE)
    return m


def garden(far):      # three tables of the inn, two parasols, benches of planks
    m = M(21); fine = far == 0
    for i, (x, z, c) in enumerate(((-3.6, .4, RED), (0, -.5, None), (3.6, .5, '#e9dfc6'))):
        m.box(x, .72, z, 2.0, .07, .82, WOODL)
        for e in (-.75, .75): m.box(x + e, 0, z, .10, .74, .62, WOODD)
        for q in (-.78, .78): m.box(x, .42, z + q, 2.0, .06, .30, WOODL); m.box(x - .8, 0, z + q, .08, .43, .24, WOODD); m.box(x + .8, 0, z + q, .08, .43, .24, WOODD)
        if c: m.rod((x, 0, z), (x, 2.75, z), .035, .03, 6, WOODL); s = 8; m.lathe(x, 2.18, z, [(1.62, 0, c), (1.60, .06, c), (.82, .38, WHITE if c == RED else c), (.03, .62, c)], s if far < 2 else 6, c); m.lathe(x, 2.18, z, [(.03, .60, c), (1.60, .0, c)], s if far < 2 else 6, hexed(rgb(c) * .6))
        if fine:
            for q in (-.5, .1, .6): m.lathe(x + q, .79, z + .15 * (-1) ** i, [(.045, 0), (.05, .16), (.01, .17)], 7, '#e4b04a', gloss=.6)
    return m


def tub(far):      # a trough of flowers
    m = M(23); m.box(0, 0, 0, 1.9, .48, .62, WOODD); m.box(0, .06, 0, 1.96, .10, .68, STEEL); r = np.random.default_rng(3)
    for i in range((9, 6, 3)[far]): x = -.8 + 1.6 * i / ((9, 6, 3)[far] - 1); lump(m, (x, .58, r.uniform(-.08, .08)), (.24, .22, .27), 30 + i, (8, 6, 5)[far], GRASS, (RED, '#e8e4dc', '#d2477c')[i % 3], .22, topfrom=-.05)
    return m


# ------------------------------------------------------------------------------------------------ one thing for each bend
def tube(m, pts, rad, cols, seg, squash=1.0):
    from lofoten_tube import tube as t; t(m, pts, rad, cols, seg, squash)


def stack(far):      # 1: larch trunks stacked between posts, their pale ends to the road
    m = M(41); r = np.random.default_rng(41); L = 5.2; row = [8, 7, 6, 5] if far < 2 else [4, 3]; k = 1 if far < 2 else 1.75; y = .30 * k
    for j, n in enumerate(row):
        for i in range(n):
            q = r.uniform(.25, .33) * k; x = (i - (n - 1) / 2) * .64 * k; z = r.uniform(-.25, .25); s = (12, 8, 6)[far]; m.rod((x, y, -L / 2 + z), (x, y, L / 2 + z), q, q * .94, s, hexed(mix('#6b5648', '#8d6f58', r.uniform(0, .7))))
            for e in (-1, 1): m.lathe(x, y, e * L / 2 + z, [(q, 0), (q * .99, .012), (.005, .014)], s, hexed(mix('#c79a63', '#a87c4c', r.uniform(0, .7))), axis=(0, 0, e))
        y += .55 * k
    for e in (-1, 1):
        for z in (-1.4, 1.4): m.rod((e * 2.9, -.4, z), (e * 3.05, 2.2, z), .08, .07, 6, WOODD)
    return m


def trough(far):      # 2: a spring in a hollowed larch trunk
    m = M(31); s = (14, 9, 6)[far]; V, N, I = [], [], []
    for j, x in enumerate((-1.9, 1.9)):
        for i in range(s + 1): a = math.pi * (1 + i / s); V.append((x, .74 + math.sin(a) * .42, math.cos(a) * .42)); N.append((0, math.sin(a), math.cos(a)))
    for i in range(s): a, b, c, d = i, i + 1, s + 1 + i, s + 2 + i; I += [a, b, c, b, d, c]
    f = np.cross(np.subtract(V[I[1]], V[I[0]]), np.subtract(V[I[2]], V[I[0]])); I = I if f @ N[0] > 0 else [k for q in range(0, len(I), 3) for k in (I[q], I[q + 2], I[q + 1])]; m.add(V, N, rgb(WOOD), I)
    for x in (-1.9, 1.9): m.lathe(x, .74, 0, [(.42, 0), (.01, .01)], s * 2, WOODL, axis=(1 if x > 0 else -1, 0, 0)); 
    m.box(0, .70, -.36, 3.8, .10, .12, WOODL); m.box(0, .70, .36, 3.8, .10, .12, WOODL); m.quad((-1.7, .77, .31), (1.7, .77, .31), (1.7, .77, -.31), (-1.7, .77, -.31), '#6f9298', gloss=.9)
    for x in (-1.2, 1.2): m.box(x, -.35, 0, .34, .70, .9, STONE)
    m.rod((0, -.4, .75), (0, 2.0, .75), .13, .11, 9 if far < 2 else 5, WOODD); m.rod((0, 1.42, .72), (0, 1.32, .02), .06, .05, 7 if far < 2 else 4, WOODL)
    if far < 2: m.rod((0, 1.30, .04), (0, .77, -.03), .022, .035, 5, '#dcecef')
    return m


def hay(far):      # the valley's hay, hung to dry on stakes: five shaggy men in a row
    m = M(43); r = np.random.default_rng(43); n = (12, 8, 6)[far]
    for i in range(5):
        x, z, h = -4.4 + i * 2.2 + r.uniform(-.2, .2), r.uniform(-.5, .5), r.uniform(1.9, 2.35); m.rod((x, -.3, z), (x + r.uniform(-.06, .06), h + .35, z), .045, .035, 5, WOODD)
        pr = [(.50, .10), (.72, .45), (.70, .95), (.56, 1.45), (.34, h - .15), (.03, h + .05)]; k = len(m.V); m.lathe(x, 0, z, pr, n, '#a89a55')
        for q in range(k, len(m.V)): m.V[q] = m.V[q] + (m.V[q] - np.array((x, m.V[q][1], z))) * .18 * math.sin(q * 7.3 + i); m.C[q] = rgb('#b3a45c') * r.uniform(.80, 1.08) * (.72 + .28 * m.V[q][1] / h)
    return m


def alm(far):      # a summer hut: a stone foot, dark logs, stones on its shingles, smoke-black under the eaves
    m = M(45); W, D = 7.2, 5.6; fine = far == 0; masonry(m, 0, -1.4, 0, W, 2.6, D, 45, fine); n = (7, 4, 1)[far]; y0, h = 1.2, 1.9
    for i in range(n): c = hexed(mix(WOODD, WOOD, .15 + .35 * (i % 2))); m.box(0, y0 + h * i / n, 0, W - .1 - .06 * (i % 2), h / n - (.02 if n > 1 else 0), D - .1 - .06 * (i % 2), c)
    R = 1.55; e = y0 + h
    for sg in (-1, 1): m.add([(-W / 2, e, sg * D / 2)] * 0 or [(sg * W / 2, e, -D / 2), (sg * W / 2, e, D / 2), (sg * W / 2, e + R, 0)], [(sg, 0, 0)] * 3, rgb(WOOD), [0, 2, 1] if sg > 0 else [0, 1, 2])
    for sg in (-1, 1):
        a, b, c, d = (np.array(q, float) for q in ((-W / 2 - .7, e - .32, sg * (D / 2 + .8)), (W / 2 + .7, e - .32, sg * (D / 2 + .8)), (W / 2 + .7, e + R + .10, 0), (-W / 2 - .7, e + R + .10, 0))); up = np.array((0, .16, 0)); v = [a, b, c, d]; q = np.cross(b - a, d - a); m.quad(*(v if q[1] < 0 else v[::-1]), WOODL); w = [p + up for p in v]; m.quad(*(w if q[1] > 0 else w[::-1]), SHING); beam(m, a + up / 2, b + up / 2, .08, .2, WOODD)
        rows = (6, 3, 0)[far]
        for i in range(rows): u0, u1 = i / rows, (i + 1) / rows; col = hexed(mix(SHING, ['#7d6b5a', '#4c3c31', '#8b7a69'][i % 3], .5)); w = [a + (d - a) * u0 + up * 1.35, b + (c - b) * u0 + up * 1.35, b + (c - b) * u1 + up * 1.08, a + (d - a) * u1 + up * 1.08]; m.quad(*(w if q[1] > 0 else w[::-1]), col)
        if far < 2:
            for i in range(6): lump(m, a + (b - a) * (.08 + .17 * i) + (d - a) * (.25 + .4 * (i % 2)) + up * 1.8, (.24, .13, .2), 70 + i, 6, STONEL, None, .1)
    m.box(-1.2, 0, -D / 2 - .03, 1.05, 2.05, .10, WOODD); m.box(1.5, 1.55, -D / 2 + .02, .9, .75, .08, WHITE); m.box(1.5, 1.62, -D / 2 - .01, .74, .60, .08, GLASS, gloss=.7); m.box(1.5, 1.34, -D / 2 - .10, 1.1, .2, .24, WOOD)
    if fine:
        for i in range(5): lump(m, (1.1 + i * .2, 1.62, -D / 2 - .14), (.12, .11, .12), 90 + i, 6, GRASS, RED, .2, topfrom=-.1)
        m.box(-3.1, .0, -D / 2 - .55, 1.5, .08, .4, WOODL); m.box(-3.1, .42, -D / 2 - .55, 1.7, .07, .38, WOODL)
    masonry(m, 2.3, e + .3, .6, .7, 1.7, .7, 5, fine); m.box(2.3, e + 2.05, .6, .95, .12, .95, STONEL); return m


def saw(far):      # a sawmill: an open shed on posts, a trunk on the carriage, boards stacked to dry
    m = M(47); fine = far == 0; r = np.random.default_rng(47)
    for x in (-7, -2.4, 2.4, 7):
        for z in (-3.2, 3.2): m.box(x, -.8, z, .34, 4.7, .34, WOODD); beam(m, (x, 2.7, z), (x + (.9 if x < 0 else -.9), 3.8, z), .16, .2, WOOD)
    for i in range((24, 12, 4)[far]): n = (24, 12, 4)[far]; w = 14.4 / n; m.box(-7.2 + w * (i + .5), 0, 3.35, w - (.04 if n > 4 else 0), 3.6, .08, hexed(mix(WOOD, WOODL if i % 3 else WOODD, r.uniform(0, .4))))
    for sg in (-1, 1):
        a, b, c, d = (np.array(q, float) for q in ((-8.4, 3.55, sg * 4.6), (8.4, 3.55, sg * 4.6), (8.4, 6.2, 0), (-8.4, 6.2, 0))); q = np.cross(b - a, d - a); v = [a, b, c, d]; m.quad(*(v if q[1] < 0 else v[::-1]), WOODL); up = np.array((0, .16, 0)); beam(m, a + up / 2, b + up / 2, .08, .24, WOODD)
        rows = (8, 4, 1)[far]
        for i in range(rows): u0, u1 = i / rows, (i + 1) / rows; w = [a + (d - a) * u0 + up * 1.3, b + (c - b) * u0 + up * 1.3, b + (c - b) * u1 + up, a + (d - a) * u1 + up]; q = np.cross(w[1] - w[0], w[3] - w[0]); m.quad(*(w if q[1] > 0 else w[::-1]), hexed(mix('#8a4632', '#6d3527', r.uniform(0, 1))))
        for w in ([(sg * 7.2, 3.6, -3.4), (sg * 7.2, 3.6, 3.4), (sg * 7.2, 5.9, 0)],): m.add(w, [(sg, 0, 0)] * 3, rgb(WOOD), [0, 1, 2]); m.add(w, [(-sg, 0, 0)] * 3, rgb(WOODD), [0, 2, 1])
    m.box(-1, .1, -.4, 9.5, .55, .9, STEEL); m.rod((-5, 1.05, -.4), (2.4, 1.05, -.4), .42, .36, (12, 8, 6)[far], '#8d6f58'); m.lathe(-5, 1.05, -.4, [(.42, 0), (.01, .02)], (12, 8, 6)[far], WOODL, axis=(-1, 0, 0)); m.lathe(2.9, .9, -.55, [(.78, 0), (.78, .03), (.01, .03)], (20, 12, 8)[far], '#c3c9cc', axis=(0, 0, -1), gloss=.8)
    for x, z, n in ((9.6, -1.8, 9), (9.6, 1.6, 7), (-9.8, 0, 8)):
        for j in range(n if far < 2 else 2): k = 1 if far < 2 else n / 2; m.box(x + r.uniform(-.05, .05), -.1 + j * .20 * k, z, 1.5, .15 * k, 3.0, hexed(mix(WOODL, '#d8b07a', r.uniform(0, 1))))
    for i in range((9, 6, 3)[far]): q = .3; m.rod((-6 + i * 1.0 % 8, .0 + (i % 3) * .5, -6.2 - (i % 2) * .5), (-1.4 + i * 1.0 % 8, .0 + (i % 3) * .5, -6.2 - (i % 2) * .5), q, q * .9, (9, 7, 5)[far], '#7a6050')
    return m


def cans(far):      # 3: milk cans on a bench
    m = M(33); m.box(0, .52, 0, 2.3, .08, .55, WOODL)
    for x in (-.95, .95): m.box(x, -.2, 0, .1, .74, .45, WOODD)
    for x, y, z in ((-.7, .6, 0), (-.15, .6, .05), (.42, .6, -.02), (1.55, 0, -.1), (2.0, 0, .2)): m.lathe(x, y, z, [(.20, 0), (.21, .04), (.21, .46), (.12, .58), (.12, .66), (.155, .68), (.15, .74), (.01, .76)], (14, 9, 6)[far], STEEL, gloss=.6)
    return m


def terrace(far):      # 5: a stone platform over the edge, a telescope, a bench, a board
    m = M(35); R, s = 4.6, (18, 11, 7)[far]; r = np.random.default_rng(35)
    m.lathe(0, -3.4, 0, [(R + .5, 0), (R + .1, 3.32), (R, 3.42), (.01, 3.42)], s * 2, STONEL)
    for i in range(s + 1):
        a = math.pi * i / s; x, z = math.cos(a) * (R - .22), math.sin(a) * (R - .22); slab(m, 0, 0, 0, 0, 0, 0, STONE, 1) if False else None
        c, q = math.cos(a), math.sin(a); L = math.pi * R / s * .5; u = np.array((-q, 0, c)); 
        if i < s: am = a + math.pi / s / 2; mid = np.array((math.cos(am) * (R - .22), .42, math.sin(am) * (R - .22))); t = np.array((-math.sin(am), 0, math.cos(am))); beam(m, mid - t * L * 1.04, mid + t * L * 1.04, .42, .82, hexed(mix(STONE, STONEL if i % 2 else STONED, .18))); beam(m, mid + (0, .47, 0) - t * L * 1.06, mid + (0, .47, 0) + t * L * 1.06, .56, .13, STONEL)
    m.lathe(1.2, 0, 2.9, [(.20, 0), (.07, .08), (.06, 1.20)], (10, 7, 5)[far], '#3a4a54'); m.rod((1.2, 1.42, 2.45), (1.2, 1.52, 3.35), .12, .17, (12, 8, 5)[far], '#3f7f8f'); m.ball(1.2, 1.3, 2.9, .14, '#3a4a54', 8)
    m.box(-1.9, 0, 2.6, .12, .46, .46, STONE); m.box(-.4, 0, 2.6, .12, .46, .46, STONE); m.box(-1.15, .44, 2.6, 2.0, .08, .46, WOODL)
    for x in (-3.0, -3.0): pass
    m.quad((-3.7, .95, 1.6), (-2.6, .95, 1.1), (-2.45, 1.3, 1.55), (-3.55, 1.3, 2.05), '#2f5b4a', both=True); m.rod((-3.1, 0, 1.6), (-3.1, 1.1, 1.6), .05, .05, 5, WOODD)
    return m


def roses(far, seed=37):      # 6: alpine roses, a cushion of them
    m = M(seed); r = np.random.default_rng(seed); n = (13, 10, 7)[far]
    for i in range(n): a = r.uniform(0, 6.28); d = math.sqrt(i / n) * 2.3; w = r.uniform(.42, .8); lump(m, (math.cos(a + i) * d, w * .25, math.sin(a + i) * d * .8), (w, w * .62, w), seed + i * 3, (8, 6, 5)[far], '#2f4a22', '#3d5a28', .24, topfrom=.2)
    if far < 2:      # the flowers: little bright balls on what faces up
        for i in range((70, 34)[far]):
            a = r.uniform(0, 6.28); d = math.sqrt(r.random()) * 2.5; h = .52 - d * .10 + r.uniform(-.10, .14); m.ball(math.cos(a) * d, h, math.sin(a) * d * .8, r.uniform(.055, .095) * (1 + far * .5), (PINK, '#c23a6c', '#e26f98')[i % 3], 5)
    else:
        for i in range(7): a = i * 2.4; d = math.sqrt(i / 7) * 2; m.ball(math.cos(a) * d, .5, math.sin(a) * d, .26, PINK, 4)
    return m


def rosesb(far): return roses(far, 61)


def pine(far):      # 7: the last tree: a stone pine the wind has bent all its life
    from lofoten_tube import tube as t
    m = M(39); s = (12, 8, 5)[far]; r = np.random.default_rng(39); P = [(0, -.8, 0), (0, .05, 0), (.10, 1.2, 0), (.42, 2.7, .1), (1.05, 4.3, .1), (1.9, 5.8, 0), (2.7, 7.3, -.1), (3.2, 8.7, -.1)]; t(m, P, [.78, .62, .44, .38, .33, .27, .18, .06], ['#6b5648', '#6b5648', '#745e4e', '#745e4e', '#7a6352', '#7a6352', '#6b5648', '#6b5648'], s)
    if far < 2:
        for a in range(5): q = a * 1.257 + .3; t(m, [(math.cos(q) * .25, .55, math.sin(q) * .25), (math.cos(q) * .85, .10, math.sin(q) * .85), (math.cos(q) * 1.6, -.35, math.sin(q) * 1.6)], [.26, .20, .08], ['#6b5648'] * 3, max(5, s - 4))
    B = [((.55, 3.0, .1), (2.6, 3.7, 1.5)), ((.7, 3.4, 0), (2.9, 4.0, -1.6)), ((1.1, 4.4, .1), (4.2, 5.4, .8)), ((1.0, 4.2, 0), (-.7, 5.2, -.7)), ((1.9, 5.8, 0), (4.9, 6.9, -.9)), ((1.9, 5.7, 0), (.5, 6.9, .9)), ((2.6, 7.1, 0), (5.0, 8.3, .7)), ((2.7, 7.3, 0), (1.9, 8.7, -.6)), ((3.2, 8.7, 0), (4.0, 9.6, 0))]
    for i, (a, b) in enumerate(B):
        mid = (np.array(a) + b) / 2 + (0, -.15, 0); t(m, [a, mid, b], [.15, .10, .05], ['#6b5648'] * 3, max(4, s // 2))
        for k in range((7, 5, 2)[far]):
            u = .45 + .6 * k / (7, 5, 2)[far]; c = np.array(a) + (np.array(b) - a) * min(1.05, u) + r.normal(size=3) * (.42, .18, .42); w = r.uniform(.62, .98) * (1 if far < 2 else 1.5); lump(m, c, (w * 1.15, w * .58, w), 200 + i * 9 + k, (9, 7, 5)[far], '#24401f', '#4a6b34', .30, topfrom=.1)
    return m


def hewn(m, at, size, seed, n, col, top=None):      # an angular boulder: the hull of a few points, every face its own shade; what faces up in turf
    from scipy.spatial import ConvexHull
    r = np.random.default_rng(seed); V = r.normal(size=(n, 3)); V /= np.linalg.norm(V, axis=1)[:, None]; V *= r.uniform(.86, 1.06, (n, 1)); V = np.sign(V) * np.abs(V) ** .80 * size + np.array(at); H = ConvexHull(V)
    for t, e in zip(H.simplices, H.equations):
        a, b, c = V[t]; q = np.cross(b - a, c - a)
        if q @ e[:3] < 0: b, c = c, b
        k = rgb(col) * r.uniform(.84, 1.10) * (.72 + .28 * np.clip((e[1] + 1) / 1.4, 0, 1))
        if top and e[1] > .80: k = rgb(top) * r.uniform(.9, 1.08)
        m.add([a, b, c], [e[:3]] * 3, k, [0, 1, 2])


def fels(far, seed=51):      # 10: rock beside the road, angular, a little turf on its back; where it matters the ibex stand on it (its top 2.35 m up)
    m = M(seed); n = (34, 20, 12)[far]; hewn(m, (0, .55, 0), (3.5, 1.95, 2.3), seed, n, '#777870', '#6f7552'); hewn(m, (2.9, .1, .7), (1.9, 1.25, 1.5), seed + 3, max(9, n - 12), '#6b6c66', '#6f7552'); hewn(m, (-3.0, -.1, -.4), (1.6, 1.0, 1.3), seed + 7, max(9, n - 14), '#80817a'); 
    if far < 2: hewn(m, (1.4, -.1, -2.1), (.8, .55, .7), seed + 9, 11, '#777870'); hewn(m, (-1.7, -.15, -2.3), (.55, .42, .5), seed + 11, 10, '#6b6c66')
    return m


def ibex(far, down=False):      # front −z: a ram, his horns two long bows with knots
    from lofoten_tube import tube as t
    m = M(53); s = (14, 9, 6)[far]; C, D, L = '#a5866a', '#6f5744', '#cbb498'; dy = -.10 if down else 0
    t(m, [(0, .98, .72), (0, 1.0, .62), (0, 1.02, .35), (0, .98, 0), (0, 1.03, -.35), (0, 1.10, -.55), (0, 1.32, -.75), (.03, 1.52 + dy, -.92), (.05, 1.56 + dy, -1.02), (.07, 1.46 + dy, -1.20), (.08, 1.40 + dy, -1.30)], [.03, .20, .27, .27, .29, .25, .17, .13, .12, .08, .035], [L, C, C, C, C, C, C, C, C, L, D], s, .86)
    for x in (-.15, .15):
        for z, k in ((-.40, -1), (.50, 1)): t(m, [(x, .95, z), (x, .62, z + .05 * k), (x, .34, z - .02 * k), (x, .06, z), (x, 0, z - .06)], [.14, .085, .05, .045, .055], [C, D, D, D, D], max(5, s // 2))
        q = 1 if x > 0 else -1; H = [(.05 + q * (.05 + .10 * u), 1.64 + dy + .62 * math.sin(u * 2.5), -.98 + .80 * (1 - math.cos(u * 1.9)) * .8) for u in np.linspace(0, 1, (9, 6, 4)[far])]; t(m, H, [.062 - .045 * i / len(H) + (.010 if i % 2 and far == 0 else 0) for i in range(len(H))], ['#7d6b58'] * len(H), max(5, s // 2)); t(m, [(.05 + q * .09, 1.58 + dy, -.94), (.05 + q * .24, 1.60 + dy, -.90)], [.045, .008], [C, L], 5)
    t(m, [(.06, 1.42 + dy, -1.16), (.06, 1.24 + dy, -1.14)], [.045, .008], [D, D], 5); return m


def cauldron(far):      # 11: the Witches' Kitchen: a pot of black rock, a green brew in it; a broom and a hat by the side
    m = M(55); s = (18, 12, 7)[far]
    for i in range((11, 9, 6)[far]):
        n = (11, 9, 6)[far]; a = i / n * 6.283; r = np.random.default_rng(i + 5); h = .62 + .22 * r.random() + .75 * max(0, math.sin(a)) ** 1.5; lump(m, (math.cos(a) * 1.75, .30, math.sin(a) * 1.75), (.80, h + .25, .70), 300 + i, max(6, s - 6), '#66686b', '#8b8e8e', .26, topfrom=.45)
    m.lathe(0, .98, 0, [(1.62, 0), (1.2, .22), (.6, .38), (.01, .42)], s, '#66c552', .6, .8)
    if far < 2:
        for x, z, q in ((.5, .3, .16), (-.4, -.3, .22), (.1, -.7, .12), (-.7, .4, .13)): m.ball(x, 1.36, z, q, '#8fd070', 7, .35, .8)
        m.rod((-2.0, -.1, -1.9), (-2.75, 2.35, -1.3), .045, .04, 6, WOODL); m.lathe(-2.0, -.1, -1.9, [(.05, -.05), (.30, -.62), (.26, -.75), (.02, -.7)], 8, '#a8854a', axis=(-.75, 2.45, .6)); m.lathe(-2.75, 2.35, -1.3, [(.42, 0), (.40, .03), (.19, .05), (.13, .30), (.02, .62)], 9, '#1d1b22')
    return m


def blower(far):      # 13: the road's own snow blower: a square orange body on four wheels, a mouth with two drums, a chute turned to the side; front −z
    m = M(57); O, OD, K = '#d96a16', '#a34c0e', '#20262a'; f = far == 0; s = (16, 10, 6)[far]
    for x in (-1.12, 1.12):
        for z in (-1.0, 1.75): m.lathe(x - .22 if x > 0 else x - .22, .62, z, [(.40, 0), (.62, .03), (.62, .41), (.40, .44), (.01, .44)], s, K, axis=(1, 0, 0)); m.lathe(x + (.23 if x > 0 else -.23), .62, z, [(.34, 0), (.01, .02)], s, '#e6e2d6', axis=(1 if x > 0 else -1, 0, 0))
    m.box(0, .55, .55, 2.1, .55, 4.6, K); m.box(0, 1.10, 1.55, 2.3, 1.45, 2.7, O); m.box(0, 2.55, 1.55, 2.1, .12, 2.5, OD); m.box(0, 1.10, -.55, 2.2, .75, 1.5, O); m.box(0, 1.85, -.5, 2.05, 1.10, 1.35, GLASS, gloss=.8); m.box(0, 2.95, -.5, 2.2, .14, 1.6, WHITE)
    for x in (-1.0, 1.0):
        for z in (-1.16, .16): m.box(x, 1.85, z, .10, 1.10, .10, O)
    for x in (-.8, .8): m.lathe(x, 3.09, -.3, [(.11, 0), (.11, .16), (.01, .22)], 8, '#ffb52e', .9)
    m.box(0, 1.55, 2.92, 1.7, .55, .04, WHITE); 
    for i in range(5): m.quad((-.85 + i * .34, 1.55, 2.95), (-.68 + i * .34, 1.55, 2.95), (-.51 + i * .34, 2.10, 2.95), (-.68 + i * .34, 2.10, 2.95), RED)
    m.box(0, .12, -1.75, 3.0, .16, .9, K); m.box(0, 1.72, -1.85, 3.0, .12, 1.1, OD); m.box(0, .12, -1.38, 3.0, 1.62, .10, OD)
    for x in (-1.5, 1.5): m.box(x, .10, -1.95, .10, 1.74, 1.2, O)
    for y in (.52, 1.22):      # the drums, their ribbons
        m.rod((-1.45, y, -2.02), (1.45, y, -2.02), .15, .15, 8, STEEL)
        if far < 2:
            for i in range(26 if f else 13):
                n = 26 if f else 13; u = i / n * 2 - 1; a = u * 9.4 * (1 if u > 0 else -1); x = u * 1.4; m.box(x, y + math.sin(a) * .28 - .06, -2.02 + math.cos(a) * .28, .12 if f else .22, .12, .12, RED)
    m.lathe(.55, 1.80, -1.65, [(.34, 0), (.30, .5), (.27, 1.05)], s, O); m.rod((.55, 2.85, -1.65), (1.35, 3.55, -1.65), .29, .22, s, O)
    return m


def snowman(far):
    m = M(59); s = (18, 12, 8)[far]; lump(m, (0, .55, 0), (.86, .78, .84), 61, s, SNOWC, None, .05); lump(m, (0, 1.62, 0), (.60, .56, .58), 63, s, SNOWC, None, .05); lump(m, (0, 2.42, 0), (.41, .40, .41), 65, s, SNOWC, None, .04)
    m.lathe(0, 2.42, -.36, [(.075, 0), (.01, .42)], 7, '#e07a22', axis=(0, 0, -1)); m.lathe(0, 2.70, 0, [(.40, 0), (.40, .05), (.25, .06), (.23, .40), (.01, .41)], s, '#23262b'); m.lathe(0, 2.74, 0, [(.262, 0), (.258, .09)], s, RED)
    for x in (-.14, .14): m.ball(x, 2.52, -.37, .045, '#16181b', 6)
    if far < 2:
        for y in (1.42, 1.64, 1.86): m.ball(0, y, -.60 + abs(y - 1.62) * .25, .05, '#16181b', 6)
        for sg in (-1, 1): m.rod((sg * .5, 1.75, 0), (sg * 1.25, 2.15, -.1), .035, .02, 5, WOODD); m.rod((sg * 1.0, 2.02, -.07), (sg * 1.12, 2.32, -.02), .02, .01, 4, WOODD)
    m.ring(0, 2.06, 0, .36, .10, s, RED, (0, 1, 0), 6); m.box(.18, 1.50, -.52, .20, .55, .07, RED, .1); return m


def skis(far):      # three pairs left standing in the snow
    m = M(63); r = np.random.default_rng(63)
    for i, (x, c) in enumerate(((-.9, '#2f7fb0'), (0, RED), (.85, '#e8b52e'))):
        for q in (-.09, .09): t = r.uniform(-.06, .06); a = np.array((x + q, -.3, 0)); b = np.array((x + q + t, 1.72, .12)); beam(m, a, b, .09, .025, c); beam(m, b, b + (t * .1, .16, -.10), .085, .022, c)
        if far < 2: m.box(x, .55, -.07, .26, .09, .10, '#23262b'); m.rod((x + .30, -.2, 0), (x + .34, 1.22, .05), .014, .012, 4, STEEL); m.box(x + .34, 1.18, .05, .035, .14, .035, '#23262b')
    return m


def stake(far):      # the road's snow stakes: black and orange
    m = M(66); s = (8, 6, 4)[far]
    for i in range(6): m.rod((0, -1.8 + i * .75, 0), (0, -1.05 + i * .75, 0), .06, .06, s, '#e8641c' if i % 2 else '#23262b')
    return m


def hole(far):      # a marmot's door in the old snow: a collar, the dark behind it
    m = M(65); s = (16, 11, 7)[far]; m.lathe(0, 0, .06, [(.34, 0), (.01, .02)], s, '#1c2530', axis=(0, 0, -1)); m.ring(0, 0, 0, .40, .10, s, '#b9c6d6', (0, 0, 1), 6); return m


KIT = {**{f'gk_kehre{n:02d}': kehre(n, q) for n, q in enumerate((1392, 1434, 1468, 1523, 1762, 1782, 1915, 1927, 2075, 2117, 2155, 2326, 2337, 2370), 1)},
       'gk_maut': hall, 'gk_garten': garden, 'gk_trog': tub, 'gk_stoss': stack, 'gk_brunntrog': trough, 'gk_kannen': cans, 'gk_heu': hay, 'gk_alm': alm, 'gk_saege': saw, 'gk_terrasse': terrace, 'gk_almrausch': roses, 'gk_almrauschb': rosesb, 'gk_zirbe': pine, 'gk_crag': fels, 'gk_cragb': lambda far: fels(far, 83), 'gk_steinbock': ibex, 'gk_steinbockb': lambda far: ibex(far, True), 'gk_kessel': cauldron, 'gk_fraese': blower, 'gk_schneemann': snowman, 'gk_ski': skis, 'gk_loch': hole, 'gk_stange': stake}

if __name__ == '__main__':
    import types
    src = open(os.path.join(ROOT, 'tools/lofoten/kit.py')).read(); mod = types.ModuleType('lofoten_tube'); mod.__dict__.update(np=np, math=math); a = src.index('def tube('); exec(src[a:src.index('\ndef fox(')], mod.__dict__); sys.modules['lofoten_tube'] = mod      # (Lofoten's skin along a line)
    from way import at      # noqa: the plaza lies on the road's own line
    import flat
    A = {}
    for k, f in {**KIT, **flat.KIT}.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'glockner', 'road.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Grossglockner: the toll gate, the bends, the snow — tools/glockner/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); import gzip; print(os.path.getsize(p) // 1024, 'kB', len(gzip.compress(open(p, 'rb').read(), 9, mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items() if '-lod' not in k}, 'hall', [A['gk_maut' + t]['triangles'] for t in ('', '-lod1', '-lod2')])
