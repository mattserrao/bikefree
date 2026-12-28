#!/usr/bin/env python3
"""Mont Ventoux's own models, in numpy: the summit's white tower (a quarter larger than life), pale limestone ledges, a shepherd's stone hut with its fold, a spring in a trough, stacked timber, snow fences, cairns, a walkers' signpost,
the truffle hunter's oak. Three levels each, in the placed models' format; front −z.
  python3 tools/ventoux/kit.py      → models/ventoux/mountain.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
b64 = lambda a: base64.b64encode(a.tobytes()).decode(); SCALE = 50
mix = lambda a, b, k: rgb(a) * (1 - k) + rgb(b) * k
hexed = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
WHITE, SHADE, GREY, RED, GLASS, STEEL = '#f0efe9', '#dcdad1', '#b9b6ac', '#c4342a', '#2a3a48', '#7d858b'
LIME, LIMED, LIMES, OCHRE = '#cfc8b8', '#a9a291', '#847d6d', '#b89f78'
WOOD, WOODD, WOODL, BARK = '#8a745a', '#5f4e3c', '#c9a878', '#6b5a49'


def noise(p, seed):
    r = np.random.default_rng(seed); o = 0
    for k in range(7): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin(p @ d * (1.1 + k * .75) + r.uniform(0, 6)) / (1 + k * .55)
    return o / 2.6


def block(m, at, size, seed, col, dark=None, n=1, yaw=0, rough=.10):
    """A block split off along its beds: a box whose corners have moved, each face its own light."""
    r = np.random.default_rng(seed); w, h, d = size; P = []
    for y in (0, 1):
        for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): j = r.uniform(-rough, rough, 3); P.append((x * w / 2 * (1 - .10 * y) + j[0] * w, y * h + j[1] * h * (1.4 if y else 0), z * d / 2 * (1 - .10 * y) + j[2] * d))
    c, s = math.cos(yaw), math.sin(yaw); P = [(x * c + z * s + at[0], y + at[1], -x * s + z * c + at[2]) for x, y, z in P]
    for q, k in (((1, 0, 4, 5), .92), ((2, 1, 5, 6), .84), ((3, 2, 6, 7), .78), ((0, 3, 7, 4), .88), ((4, 7, 6, 5), 1.06)): m.quad(*[P[i] for i in q], rgb(col) * (k + r.uniform(-.06, .06)) if dark is None or k > 1 else mix(col, dark, r.uniform(.05, .45)) * k)


def tower(far):
    m = M(5); s = (28, 16, 9)[far]
    def slab(x, y, z, w, h, d, c): m.box(x, y, z, w, h, d, c)
    # the terrace it stands on: rough white stone, deep enough for a sloping summit
    slab(5.5, -13, 0, 69, 13.6, 28, LIME); slab(5.5, .6, 0, 69.8, .5, 28.8, SHADE)
    if far < 2:
        for k in range(30 if not far else 15): q = -28.4 + 67.8 * k / (29 if not far else 14); m.rod((q, 1.1, -14.1), (q, 2.15, -14.1), .05, .05, 4, STEEL)
        for y in (1.65, 2.15): m.rod((-28.4, y, -14.1), (39.4, y, -14.1), .04, .04, 4, STEEL)
    # the main house: three floors of windows set back in their wall
    X0, X1, F, B, T = -25, 25, -9.6, 9.6, 13.2
    slab(0, 1.1, 0, X1 - X0, T - 1.1, B - F, WHITE); slab(0, T, 0, X1 - X0 + 1.1, .8, B - F + 1.1, SHADE); slab(0, T + .8, 0, X1 - X0 + .5, .5, B - F + .5, WHITE); slab(0, 1.1, 0, X1 - X0 + .5, 1.0, B - F + .5, GREY)
    if far < 2:
        for f, y in enumerate((2.9, 6.4, 9.8)):
            for k in range(13):
                x = -22.2 + k * 3.7
                if f == 0 and k == 6: continue
                for sg in (-1, 1):
                    z = F - .02 if sg < 0 else B + .02
                    m.box(x, y - .18, z - .0 * sg, 2.1, .18, .42, SHADE); m.box(x, y, z, 1.8, 2.0, .10, GLASS); m.box(x, y + 2.0, z, 2.1, .16, .34, SHADE)
                    for q in (-.98, .98): m.box(x + q, y, z, .16, 2.0, .34, WHITE)
                    if not far: m.box(x, y, z + .06 * sg, .07, 2.0, .06, WHITE); m.box(x, y + 1.2, z + .06 * sg, 1.8, .07, .06, WHITE)
        m.box(-0.0, 1.1, F - .3, 4.4, 4.2, .9, SHADE); m.box(0, 1.1, F - .78, 2.6, 3.3, .1, '#53402f'); m.box(0, 5.2, F - .9, 5.4, .3, 2.2, WHITE)
        for k in range(4): m.box(0, 1.1 - .0 * k, F - 1.6 - k * .42, 5.6, .72 - k * .18, .44, LIME)
        for sg in (-1, 1):
            for z in (-6, -2, 2, 6): m.box(sg * (X1 + .03), 6.4, z, .10, 2.0, 1.7, GLASS); m.box(sg * (X1 + .03), 9.8, z, .10, 2.0, 1.7, GLASS)
    # the storey the tower grows out of
    slab(3, T + 1.3, 0, 32, 5.0, 14.5, WHITE); slab(3, T + 6.3, 0, 33, .6, 15.5, SHADE)
    if far < 2:
        for k in range(8): x = -10.6 + k * 3.9; [m.box(x, T + 2.9, sg * 7.28, 2.3, 1.5, .10, GLASS) for sg in (-1, 1)]
    slab(32, 1.1, 1, 14, 6.2, 15, SHADE); slab(32, 7.3, 1, 14.8, .5, 15.8, WHITE)
    if far < 2: [m.box(27.6 + k * 2.9, 3.4, -6.55, 1.5, 1.7, .10, GLASS) for k in range(4)]
    # the shaft: a tall white cone with shallow ribs, two galleries, a lantern
    cx, y0, y1 = 4.0, T + 6.9, 45.0; R = lambda y: 5.9 - 1.5 * ((y - y0) / (y1 - y0)) ** .8
    prof = [(R(y), y, hexed(mix(WHITE, SHADE, .10 + .32 * (j % 3 == 1)))) for j, y in enumerate(np.linspace(y0, y1, 13 if not far else 7))]; m.lathe(cx, 0, 0, prof, s, WHITE)
    if not far:
        for k in range(14): a = k / 14 * 6.283; m.rod((cx + math.cos(a) * (R(y0) + .02), y0, math.sin(a) * (R(y0) + .02)), (cx + math.cos(a) * (R(y1) + .02), y1, math.sin(a) * (R(y1) + .02)), .22, .17, 5, WHITE)
    def gallery(y, r, h=1.2):
        m.lathe(cx, y, 0, [(r - 1.5, -.9), (r, 0), (r, .45), (r - 1.4, .45)], s, SHADE)
        if far < 2:
            n = 22 if not far else 12
            for k in range(n): a = k / n * 6.283; m.rod((cx + math.cos(a) * (r - .15), y + .4, math.sin(a) * (r - .15)), (cx + math.cos(a) * (r - .15), y + .45 + h, math.sin(a) * (r - .15)), .05, .05, 4, STEEL)
            m.ring(cx, y + .45 + h, 0, r - .15, .055, 24 if not far else 12, STEEL, axis=(0, 1, 0), sides=4)
    gallery(31.0, 7.1); gallery(38.4, 6.7); gallery(y1, 7.0)
    m.lathe(cx, y1 + .4, 0, [(4.6, 0), (4.6, 3.6), (4.95, 3.7), (4.95, 4.2), (2.3, 4.9), (2.2, 6.6)], s, WHITE)
    if far < 2:
        for k in range(10): a = k / 10 * 6.283; m.lathe(cx + math.cos(a) * 4.05, y1 + 1.3, math.sin(a) * 4.05, [(.62, 0), (.62, 1.7)], 6, GLASS)
        # the dishes: each a shallow drum on two arms from a gallery
        for a, y, r in ((-1.9, 32.6, 1.55), (-1.15, 33.1, 1.2), (-.35, 32.4, 1.35), (.6, 33.0, 1.5), (2.3, 32.6, 1.3), (-1.6, 40.0, 1.3), (-.7, 40.2, 1.1), (.2, 39.9, 1.25), (3.0, 40.1, 1.1)):
            u = np.array([math.cos(a), 0, math.sin(a)]); q = np.array([cx, y, 0]) + u * 7.35; m.lathe(*q, [(.05, .55), (r * .7, .42), (r, .12), (r, 0), (r * .82, -.45), (.2, -.75)], 14 if not far else 8, WHITE, axis=u)
            for e in (-.5, .5): m.rod(q - u * .5 + [0, e, 0], np.array([cx, y + e * 1.6, 0]) + u * 5.0, .09, .09, 4, STEEL)
    # the mast: red and white, a thin steel top, steps up its side
    z0, z1 = y1 + 7.0, 74.0; n = 9
    for k in range(n): a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n; f = lambda y: 1.75 - 1.05 * (y - z0) / (z1 - z0); m.lathe(cx, 0, 0, [(f(a), a), (f(b), b)], max(6, s // 2), RED if k % 2 == 0 else WHITE)
    m.lathe(cx, 0, 0, [(1.0, z1), (1.0, z1 + .25), (.35, z1 + .3), (.22, 79), (.05, 81.5)], 6, STEEL); m.ball(cx, 81.6, 0, .22, RED, 6)
    if far < 2:
        for y in (56, 63, 70): m.ring(cx, y, 0, 2.0, .06, 14, STEEL, axis=(0, 1, 0), sides=4)
        for sg in (-1, 1): m.rod((cx + sg * 1.2, 66, 0), (cx + sg * 12.5, T + 6.8, 0), .045, .045, 3, STEEL)
    # the radome and the masts on the roof
    m.lathe(-17.5, T + 1.3, -1, [(3.0, 0), (3.0, 2.2), (3.3, 2.3)], s, SHADE); m.ball(-17.5, T + 5.4, -1, 3.35, WHITE, s)
    if far < 2: [m.rod((x, T + 1.3, z), (x, T + 1.3 + h, z), .10, .05, 5, c) for x, z, h, c in ((-23, 5, 9, STEEL), (-21, -7, 6, STEEL), (22, 6, 11, RED), (23.5, -7.5, 7, STEEL))]
    return m.shade(16, .90)


def bed(m, x0, x1, y0, y1, zf, zb, r, col, top, fine):
    """One worn block of a bed: corners rubbed off, its upper edge rounded, its top a shade lighter; each side its own light."""
    w, d = x1 - x0, zb - zf; c = min(.34, w * .2) * r.uniform(.7, 1.3); j = lambda s=.05: r.uniform(-s, s); tilt = r.uniform(-.05, .05)
    F = [(x0, zf + c + j()), (x0 + c + j(), zf + j(.07)), ((x0 + x1) / 2 + j(.2), zf - .05 + j(.09)), (x1 - c + j(), zf + j(.07)), (x1, zf + c + j()), (x1, zb), (x0, zb)] if fine else [(x0, zf + c), (x0 + c, zf), (x1 - c, zf), (x1, zf + c), (x1, zb), (x0, zb)]
    n = len(F); mx, mz = (x0 + x1) / 2, (zf + zb) / 2; q = min(.13, (y1 - y0) * .22); lean = r.uniform(.0, .10)
    def ring(y, k, up=0): return [np.array((x + (mx - x) / max(w, .1) * 2 * k * (.6 if z > mz else 1), y + up * (tilt * (x - mx) + .03 * math.sin(x * 3.1 + zf)), z + (k + lean * (y - y0) / max(y1 - y0, .1)) * (1 if z < mz else 0))) for x, z in F]
    R = [ring(y0, -.03), ring(y1 - q, .0, 1), ring(y1 - q * .25, q * .42, 1), ring(y1, q * 1.25, 1)] if fine else [ring(y0, 0), ring(y1 - q, 0, 1), ring(y1, q, 1)]
    base = rgb(col) * r.uniform(.95, 1.04)
    for l in range(len(R) - 1):
        for i in range(n):
            k = (i + 1) % n
            if F[i][1] >= zb and F[k][1] >= zb: continue      # (the back is in the bank)
            A, B, C, D = R[l][i], R[l][k], R[l + 1][k], R[l + 1][i]; nn = np.cross(C - A, B - A); L = np.linalg.norm(nn)
            if L < 1e-6: continue
            nn = nn / L
            if nn @ np.array(((A[0] + B[0]) / 2 - mx, 0, (A[2] + B[2]) / 2 - mz)) < 0: nn = -nn
            idx = [0, 1, 2, 0, 2, 3] if np.cross(B - A, C - A) @ nn > 0 else [0, 2, 1, 0, 3, 2]; g = base * r.uniform(.97, 1.03) if not l else base * (1.02 + .02 * l)
            m.add([A, B, C, D], [nn] * 4, [g * .80, g * .80, g, g] if not l else [g] * 4, idx)
    T = R[-1]; cen = sum(T) / n; m.add([cen] + T, [(0, 1, 0)] * (n + 1), [rgb(top)] * (n + 1), [v for i in range(n) for v in (0, (i + 1) % n + 1, i + 1)])


def ledge(far, seed=3, L=15, top=3.6, green=.8, pale=LIME):
    """Limestone cropping out of a bank: level beds of worn blocks one over another, each standing back from the one below and shorter than it, open joints between, fallen blocks at the foot. (Clean from the side too: no lid, it goes down in steps.)"""
    pale = '#a89f8c' if green else pale      # (in the woods: weathered, not white)
    m = M(seed); r = np.random.default_rng(seed); y, k, z = -1.4, 0, -1.7; ph = r.uniform(0, 6, 4); side = r.choice((-1, 1)); fine = far == 0
    wave = lambda x: .34 * math.sin(x * .42 + ph[0]) + .22 * math.sin(x * .95 + ph[1]); n = max(3, round(top / .78)); heights = r.uniform(.5, 1.6, n); heights *= top / heights.sum(); heights[0] += 1.4
    for k, h in enumerate(heights):
        f = max(0, (y + h * .5) / top); half = L / 2 * (1 - .55 * f ** 1.3); mid = L * (.05 * math.sin(ph[2] + k * .9) + side * .17 * f); xa, xb = mid - half * r.uniform(.93, 1.03), mid + half * r.uniform(.93, 1.03); x = xa; warm = mix(pale, OCHRE, r.uniform(.02, .20) + (.10 if green else 0)); topc = mix(hexed(warm), '#7c7a4c', green * .75) if green else mix(hexed(warm), '#efece4', .45)
        while x < xb - .2:
            w = min(r.uniform(1.0, 4.2) * (1, 1.35, 2.6)[far], xb - x); w = xb - x if xb - x - w < .7 else w; e = abs((x + w / 2 - mid) / half); zf = z + wave(x + w / 2) + .9 * e ** 3 + r.uniform(-.22, .34) * (1 if k else .6)
            if k and e < .8 and r.random() < .13: zf += r.uniform(.7, 1.1)      # (a block that has gone)
            bed(m, x + .025, x + w - .025, y, y + h * (1 if far else r.uniform(.88, 1.12)), zf, zf + 3.4 + .4 * k, r, hexed(warm), hexed(topc), fine); x += w
        y += h * .98; z += r.choice((.12, .3, .55, 1.15)) * r.uniform(.8, 1.2)
    if far < 2:
        for k in range(6 if fine else 3): w = r.uniform(.45, 1.15); x = r.uniform(-L / 2, L / 2) * .9; zz = -2.6 - r.uniform(0, .8); bed(m, x, x + w, -.4, r.uniform(.12, .5), zz, zz + w * r.uniform(.6, .9), r, hexed(mix(pale, OCHRE, r.uniform(0, .2))), hexed(mix(pale, '#efece4', .3)), fine)
    return m


def hull(m, at, size, seed, n, col):
    """A stone: the skin round a cloud of points, flatter than wide."""
    from scipy.spatial import ConvexHull
    r = np.random.default_rng(seed); P = r.normal(size=(n, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True); P = np.sign(P) * np.abs(P) ** .72 * r.uniform(.86, 1.05, (n, 1)) * np.array(size) / 2; c = P.mean(0)
    for s in ConvexHull(P).simplices:
        a, b, d = P[s]; q = np.cross(b - a, d - a); q /= np.linalg.norm(q) + 1e-9
        if q @ (a - c) < 0: q = -q; b, d = d, b
        m.add([p + at for p in (a, b, d)], [q] * 3, rgb(col) * (.80 + .16 * max(0, q[1]) + r.uniform(-.05, .05)), [0, 2, 1])


def boulder(far, seed=11):
    m = M(seed); n = (34, 20, 12)[far]; hull(m, (0, .55, 0), (2.9, 2.0, 2.2), seed, n, '#c9c2b2')
    if far < 2: hull(m, (1.9, .15, -.6), (1.2, .9, 1.1), seed + 1, n // 2 + 4, '#c0b8a7'); hull(m, (-1.8, .1, -.7), (.9, .7, .8), seed + 2, n // 2 + 2, '#cfc8b8')
    return m


def fold(far):
    """A shepherd's long low hut under a stone roof, a walled fold beside it, a gate standing open."""
    m = M(21); r = np.random.default_rng(21); W, D, H, RISE = 8.6, 4.6, 2.0, 1.35
    def wall(a, b, y0, h, t, n, seed0):      # courses of stones from a to b
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); yaw = -math.atan2(b[1] - a[1], b[0] - a[0]); rows = max(1, round(h / (.34 if not far else .7))) if far < 2 else 1
        for j in range(rows):
            x = -(j % 2) * .3
            while x < L - .05:
                w = min(r.uniform(.45, .95) * (1 if not far else 2.2 if far == 1 else 99), L - max(x, 0)); q = a + (b - a) * (max(x, 0) + w / 2) / L; block(m, (q[0], y0 + h * j / rows, q[1]), (w, h / rows * 1.04, t * r.uniform(.9, 1.1)), int(r.integers(1e6)), hexed(mix(LIME, OCHRE, r.uniform(0, .35))), LIMES, yaw=yaw, rough=.05); x += w
    Z = D / 2; wall((-W / 2, -Z), (-.65, -Z), -.6, H + .6, .5, 1, 0); wall((.65, -Z), (W / 2, -Z), -.6, H + .6, .5, 1, 0); wall((-.65, -Z), (.65, -Z), 1.72, H - 1.72, .5, 1, 0); wall((-W / 2, Z), (W / 2, Z), -.6, H + .6, .5, 1, 0)
    for sg in (-1, 1): wall((sg * W / 2, -Z), (sg * W / 2, Z), -.6, H + .6, .5, 1, 0); k = len(m.V); m.add([(sg * W / 2, H - .05, -Z), (sg * W / 2, H - .05, Z), (sg * W / 2, H + RISE, 0)], [(sg, 0, 0)] * 3, rgb(LIMED), [0, 1, 2] if sg > 0 else [0, 2, 1])
    m.box(0, -.3, -Z + .16, 1.25, 2.05, .08, WOODD); m.box(2.6, .95, -Z - .27, .62, .6, .08, '#26221d')
    # the roof: thick slabs of stone, each row over the one below
    rows = (9, 5, 2)[far]; n = Z + .45
    for sg in (-1, 1):
        for j in range(rows):
            t0, t1 = j / rows, (j + 1.25) / rows; z0, z1 = sg * n * (1 - t0), sg * n * max(0, 1 - t1); ya, yb = H - .12 + (RISE + .16) * t0, H - .12 + (RISE + .16) * min(1, t1); x = -W / 2 - .35
            while x < W / 2 + .3:
                w = min(r.uniform(.6, 1.2) * (1 if not far else 2.4 if far == 1 else 99), W / 2 + .35 - x); c = mix(LIMED, LIME, r.uniform(0, .8)) * r.uniform(.9, 1.05); u = .10 + r.uniform(0, .05); P = [(x + .02, ya + u, z0), (x + w - .02, ya + u, z0), (x + w - .02, yb + u, z1), (x + .02, yb + u, z1)]
                m.quad(*(P[::-1] if sg < 0 else P)[::-1] if sg < 0 else P, c, both=True); m.quad((x + .02, ya, z0), (x + w - .02, ya, z0), (x + w - .02, ya + u, z0), (x + .02, ya + u, z0), c * .72, both=True); x += w
    m.box(0, H + RISE + .06, 0, W + .7, .2, .5, LIMED)
    # the fold
    a, b = W / 2 + .3, W / 2 + 12.5; wall((a, -3.0), (a + 3.2, -3.6), -.5, 1.55, .55, 1, 0); wall((a + 5.0, -3.7), (b, -2.6), -.5, 1.5, .55, 1, 0); wall((b, -2.6), (b + .6, 5.6), -.5, 1.5, .55, 1, 0); wall((b + .6, 5.6), (a, 6.0), -.5, 1.55, .55, 1, 0); wall((a, 6.0), (a - .1, 2.3), -.5, 1.55, .55, 1, 0)
    if far < 2:
        for y in (.25, .6, .95): m.rod((a + 3.3, y, -3.6), (a + 2.9, y, -5.3), .045, .045, 5, WOOD)
        for q in ((a + 3.3, -3.6), (a + 2.9, -5.3), (a + 5.0, -3.7)): m.rod((q[0], -.3, q[1]), (q[0], 1.25, q[1]), .07, .06, 6, WOODD)
    return m


def borie(far):
    """A field hut of dry stone, no mortar and no wood: rings of flat stones, each a little further in, a low doorway."""
    m = M(35); r = np.random.default_rng(35); rows, y = (17, 9, 5)[far], -.5
    for j in range(rows):
        t = j / rows; h = 3.7 / rows; R = 2.15 * (1 - max(0, t - .16) ** 1.7 * 1.05); n = max(5, round((26, 13, 8)[far] * (R / 2.15 + .1))); a0 = r.uniform(0, 6)
        for i in range(n):
            a = a0 + i / n * 6.283; z = -math.cos(a) * R
            if y < 1.25 and z < -R * .86 and abs(math.sin(a) * R) < .62: continue
            block(m, (math.sin(a) * R, y, z), (6.283 * R / n * 1.12, h * r.uniform(.95, 1.12), .62), int(r.integers(1e6)), hexed(mix(LIME, OCHRE, r.uniform(0, .45))), LIMES, yaw=-a if False else a * -1, rough=.05)
        y += h
    m.box(0, 1.2, -1.95, 1.7, .22, .7, LIMED); m.box(0, -.4, -1.62, 1.3, 1.7, .1, '#1f1b17'); block(m, (0, y - .12, 0), (.95, .22, .95), 77, LIMED, rough=.06); return m


def spring(far):      # a spring by the road: a stone trough, water standing in it, a spout in a low wall
    m = M(31); block(m, (0, -.5, .9), (3.6, 2.2, .7), 5, LIME, LIMED, rough=.03); block(m, (0, 1.68, .9), (3.9, .22, .95), 6, '#ddd6c6', LIMED, rough=.02)
    for x, z, w, d in ((0, -.95, 3.0, .22), (0, .45, 3.0, .22), (-1.4, -.25, .22, 1.2), (1.4, -.25, .22, 1.2)): m.box(x, -.4, z, w, 1.05, d, LIME)
    m.box(0, .02, -.25, 2.6, .46, 1.2, '#4d7077'); m.quad((-1.3, .50, .34), (1.3, .50, .34), (1.3, .50, -.84), (-1.3, .50, -.84), '#7fa7ab', gloss=.9)
    m.rod((0, 1.05, .56), (0, 1.0, .12), .045, .04, 7, STEEL)
    if far < 2: m.rod((0, .98, .12), (0, .5, -.02), .022, .03, 5, '#dfeef0'); m.box(0, 1.25, .53, 1.1, .3, .03, '#e9e2d0')
    return m


def timber(far):      # a stack of trunks by the road, their pale ends towards it
    m = M(41); r = np.random.default_rng(41); L = 5.4; row = [7, 6, 5, 4] if far < 2 else [4, 3]; k = 1 if far < 2 else 1.7; y = .30 * k
    for j, n in enumerate(row):
        for i in range(n):
            q = r.uniform(.25, .33) * k; x = (i - (n - 1) / 2) * .64 * k; z = r.uniform(-.25, .25); s = (12, 8, 6)[far]; m.rod((x, y, -L / 2 + z), (x, y, L / 2 + z), q, q * .94, s, hexed(mix(BARK, '#8d7a64', r.uniform(0, .6))))
            for e in (-1, 1): m.lathe(x, y, e * L / 2 + z, [(q, 0), (q * .99, .012), (.005, .014)], s, hexed(mix(WOODL, '#a9885c', r.uniform(0, .6))), axis=(0, 0, e))
        y += .55 * k
    for e in (-1, 1): m.rod((e * 2.55, -.4, -1.4), (e * 2.7, 2.1, -1.4), .07, .06, 6, WOODD); m.rod((e * 2.55, -.4, 1.4), (e * 2.7, 2.1, 1.4), .07, .06, 6, WOODD)
    return m


def fence(far):      # a snow fence: grey laths on wires between posts, leaning a little from the wind
    m = M(51); r = np.random.default_rng(51); L = 7.2
    for k in range(4): x = -L / 2 + L * k / 3; m.rod((x, -.6, 0), (x, 1.75, .16), .06, .05, 6 if not far else 4, WOODD)
    if far < 2:
        n = 46 if not far else 23
        for k in range(n):
            x = -L / 2 + L * (k + .5) / n; h = 1.55 + r.uniform(-.12, .10); c = hexed(mix('#a79d8d', '#7b7263', r.random())); w = .035 * (1 if not far else 1.8); m.quad((x - w, .08, 0), (x + w, .08, 0), (x + w, h, .14), (x - w, h, .14), c, both=True)
    else: m.quad((-L / 2, .1, 0), (L / 2, .1, 0), (L / 2, 1.5, .14), (-L / 2, 1.5, .14), '#a39a8b', both=True)
    for y in (.45, 1.2): m.rod((-L / 2, y, .03 + y * .09), (L / 2, y, .03 + y * .09), .012, .012, 3, STEEL)
    return m


def cairn(far):
    m = M(61); r = np.random.default_rng(61); y, k = -.2, 0
    while y < 1.75:
        w = 1.25 * (1 - y / 2.3); n = max(1, round(w * 3.2)) if far < 2 else 1; h = r.uniform(.17, .28) * (1 if far < 2 else 2)
        for i in range(n): a = i / n * 6.283 + k; d = w * .36 if n > 1 else 0; block(m, (math.cos(a) * d, y, math.sin(a) * d), (w * (.72 if n > 1 else 1), h * 1.1, w * (.6 if n > 1 else 1)), int(r.integers(1e6)), LIME, LIMED, yaw=-a + r.uniform(-.3, .3), rough=.12)
        y += h; k += 1.1
    return m


def signpost(far):      # walkers' arrows on a chestnut post; the marks of the long path, white over red
    m = M(71); m.rod((0, -.5, 0), (0, 2.5, 0), .075, .065, 8 if not far else 5, WOOD); m.lathe(0, 2.5, 0, [(.075, 0), (.005, .10)], 8, WOODD)
    for y, sg, w, c in ((2.12, 1, 1.05, '#e9e4d6'), (1.80, -1, .92, '#e9e4d6'), (1.48, 1, .84, '#e9e4d6')):
        x0, x1 = sg * .02, sg * w; P = [(x0, y, -.085), (x1, y, -.085), (x1 + sg * .13, y + .11, -.085), (x1, y + .22, -.085), (x0, y + .22, -.085)]; m.add(P, [(0, 0, -1)] * 5, rgb(c), [0, 1, 2, 0, 2, 3, 0, 3, 4] if sg < 0 else [0, 2, 1, 0, 3, 2, 0, 4, 3]); m.add([(p[0], p[1], -.05) for p in P], [(0, 0, 1)] * 5, rgb(WOOD), [0, 2, 1, 0, 3, 2, 0, 4, 3] if sg < 0 else [0, 1, 2, 0, 2, 3, 0, 3, 4])
        if far < 2: m.box(sg * w * .45, y + .125, -.09, w * .62, .028, .006, '#3c4a40'); m.box(sg * w * .36, y + .06, -.09, w * .42, .022, .006, '#3c4a40')
    m.box(0, 1.16, -.07, .13, .055, .02, '#f2f1ec'); m.box(0, 1.10, -.07, .13, .055, .02, RED); return m


def courses(m, r, far, a, b, y0, h, t=.5, col=LIME):
    """A wall of coursed stone from a to b (x, z)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); yaw = -math.atan2(b[1] - a[1], b[0] - a[0]); rows = max(1, round(h / (.36, .75, 99)[far]))
    for j in range(rows):
        x = -(j % 2) * .3
        while x < L - .05:
            w = min(r.uniform(.5, 1.0) * (1, 2.3, 99)[far], L - max(x, 0)); q = a + (b - a) * (max(x, 0) + w / 2) / L
            block(m, (q[0], y0 + h * j / rows, q[1]), (w * .995, h / rows * 1.03, t), int(r.integers(1e6)), hexed(mix(col, OCHRE, r.uniform(0, .35))), None, yaw=yaw, rough=.02); x = max(x, 0) + w


def gable(m, W, D, H, rise, col, over=.35):
    n = D / 2 + over; w = W / 2 + over
    for s in (-1, 1): m.quad(*[(-w, H - .1, s * n), (w, H - .1, s * n), (w, H + rise, 0), (-w, H + rise, 0)], rgb(col) * (1.0 if s < 0 else .86), both=True); m.box(0, H - .22, s * n, 2 * w, .16, .08, WOODD)
    m.box(0, H + rise - .06, 0, 2 * w, .16, .34, LIMED)
    for s in (-1, 1): m.add([(s * W / 2, H - .1, -D / 2), (s * W / 2, H - .1, D / 2), (s * W / 2, H + rise - .1, 0)], [(s, 0, 0)] * 3, rgb(LIME), [0, 1, 2, 0, 2, 1])


def refuge(far):
    """The old weather post: a stone house with red shutters, a square watch-tower, and a windsock standing straight out in the Mistral."""
    m = M(91); r = np.random.default_rng(91); W, D, H = 8.4, 5.4, 3.3; Z = D / 2
    for a, b in (((-W / 2, -Z), (W / 2, -Z)), ((-W / 2, Z), (W / 2, Z)), ((-W / 2, -Z), (-W / 2, Z)), ((W / 2, -Z), (W / 2, Z))): courses(m, r, far, a, b, -3.2, H + 3.2)
    gable(m, W, D, H, 1.7, '#a8583f')
    f = -Z - .27; m.box(-.2, -.2, f, 1.1, 2.3, .08, '#8f2f28'); m.box(-.2, 2.12, f - .02, 1.5, .22, .12, LIMED); m.box(-.2, -1.0, f - .5, 2.0, .8, 1.1, LIMED)
    for x in (-2.7, 2.2): m.box(x, .95, f, 1.0, 1.25, .06, GLASS); m.box(x, .82, f - .05, 1.3, .14, .16, LIMED); [m.box(x + s * .82, .92, f - .03, .5, 1.32, .06, '#b23a30') for s in (-1, 1)]
    m.box(2.6, H + .9, 1.0, .7, 1.7, .7, LIMED); T, q = 3.1, 7.0; cx, cz = -W / 2 - T / 2 + .2, .5      # the tower
    for a, b in (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))): courses(m, r, far, (cx + a[0] * T / 2, cz + a[1] * T / 2), (cx + b[0] * T / 2, cz + b[1] * T / 2), -3.2, q + 3.2)
    m.box(cx, q, cz, T + .9, .24, T + .9, LIMED)
    for x, z, w, d in ((0, -1, T + .7, .22), (0, 1, T + .7, .22), (-1, 0, .22, T + .7), (1, 0, .22, T + .7)): m.box(cx + x * (T / 2 + .24), q + .24, cz + z * (T / 2 + .24), w, .7, d, LIME)
    for y in (1.2, 4.5): m.box(cx, y, cz - T / 2 - .27, .8, 1.15, .06, GLASS); [m.box(cx + s * .66, y - .03, cz - T / 2 - .3, .4, 1.2, .06, '#b23a30') for s in (-1, 1)]
    m.rod((cx, q, cz), (cx, q + 4.6, cz), .07, .045, 7, WHITE)      # the windsock: five rings, red and white
    for k in range(5): a, b = .55 * k, .55 * (k + 1); m.rod((cx + .1 + a, q + 4.4 - .03 * k * k, cz), (cx + .1 + b, q + 4.4 - .03 * (k + 1) ** 2, cz), .40 - .045 * k, .40 - .045 * (k + 1), 12 if not far else 7, RED if k % 2 == 0 else WHITE)
    m.rod((cx - .7, q + 2.4, cz), (cx + .7, q + 2.4, cz), .025, .025, 5, STEEL); [m.ball(cx + s * .7, q + 2.4, cz, .13, STEEL, 7) for s in (-1, 1)]
    return m


def needles(far, seed=97):
    """Three standing towers of bedded limestone, the weather's own: worn drums one on another, narrow at the neck, a broad cap."""
    m = M(seed); r = np.random.default_rng(seed); n = (8, 7, 6)[far]
    for px, pz, top, R in ((-3.2, .4, 8.4, 1.75), (.9, -.5, 11.6, 2.15), (4.6, .9, 6.0, 1.55)):
        y, k, dx, dz = -2.6, 0, 0, 0; ph = r.uniform(0, 6, 3); worn = r.uniform(.93, 1.09, n)
        while y < top:
            t = max(0, y / top); h = min((.5 if k % 3 == 2 else r.uniform(1.5, 2.6)) * r.uniform(.85, 1.15), top - y + .2); worn = worn * .5 + .5 * r.uniform(.74, 1.2, n); q = R * (1.55 - .95 * t ** .8 + (.10 if t > .86 else 0)) * (.95 if k % 3 == 2 else 1) * r.uniform(.86, 1.10); dx += r.uniform(-.16, .16); dz += r.uniform(-.08, .08); col = hexed(mix('#e0d9c8', OCHRE, r.uniform(.05, .25) if k % 3 != 2 else .7)); c = min(.10, h * .12)
            ring = lambda yy, s: [np.array((px + dx + math.cos(i / n * 6.283 + ph[0]) * q * worn[i] * s, yy, pz + dz + math.sin(i / n * 6.283 + ph[0]) * q * worn[i] * s * .88)) for i in range(n)]
            S = [ring(y, .97), ring(y + c, 1), ring(y + h - c, 1), ring(y + h, .965)]
            for l in range(3):
                for i in range(n):
                    A, B, C, E = S[l][i], S[l][(i + 1) % n], S[l + 1][(i + 1) % n], S[l + 1][i]; nn = np.cross(E - A, B - A); nn /= np.linalg.norm(nn) + 1e-9; o = (A + B) / 2 - np.array((px + dx, A[1], pz + dz)); s = 1 if nn @ o > 0 else -1; m.add([A, B, C, E], [nn * s] * 4, rgb(col) * (.80 if l == 0 else 1.0 if l == 1 else 1.05) * r.uniform(.97, 1.03), [0, 2, 1, 0, 3, 2] if np.cross(B - A, C - A) @ (nn * s) < 0 else [0, 1, 2, 0, 2, 3])
            cen = np.array((px + dx, y + h, pz + dz)); m.add([cen] + S[3], [(0, 1, 0)] * (n + 1), rgb('#cfc6b3'), [v for i in range(n) for v in (0, (i + 1) % n + 1, i + 1)]); y += h * .985; k += 1
    return m


def chapel(far):
    """The chapel on the summit: small, of white stone, a round-headed door, a wheel window, a bell in its open gable and a cross."""
    m = M(95); r = np.random.default_rng(95); W, D, H = 5.6, 8.0, 3.7; w, Z = W / 2, D / 2; PALE = '#e2ddd0'
    for a, b in (((-w, -Z), (w, -Z)), ((-w, Z), (w, Z)), ((-w, -Z), (-w, Z)), ((w, -Z), (w, Z))): courses(m, r, far, a, b, -2.6, H + 2.6, col=PALE)
    for s in (-1, 1): m.quad((s * (w + .35), H - .12, -Z - .3), (s * (w + .35), H - .12, Z + .3), (0, H + 2.5, Z + .3), (0, H + 2.5, -Z - .3), rgb('#8d8a84') * (1 if s > 0 else .9), both=True)
    for s in (-1, 1): m.add([(-w, H - .1, s * (Z + .05)), (w, H - .1, s * (Z + .05)), (0, H + 2.4, s * (Z + .05))], [(0, 0, s)] * 3, rgb(PALE), [0, 1, 2, 0, 2, 1])
    f = -Z - .27; m.box(0, -.3, f, 1.35, 2.2, .08, '#6b4630'); m.rod((0, 1.9, f + .05), (0, 1.9, f - .04), .68, .68, 18 if not far else 9, '#6b4630'); m.rod((0, 3.75, f + .05), (0, 3.75, f - .05), .62, .62, 18 if not far else 9, GLASS); m.ring(0, 3.75, f - .05, .64, .09, 18 if not far else 9, LIME, axis=(0, 0, 1), sides=4)
    # (a walled terrace under it, level with the door: the summit's slope falls four metres across it)
    a, c, d = 4.4, -Z - 2.6, Z + .5; m.box(0, -.32, (c + d) / 2, 2 * a, .30, d - c, LIMED); [courses(m, r, far, p, q, -5.4, 5.1, col=PALE) for p, q in (((-a, c), (a, c)), ((-a, d), (a, d)), ((-a, c), (-a, d)), ((a, c), (a, d)))]
    for x in (-.75, .75): m.box(x, H + 1.5, -Z + .1, .42, 2.5, .6, PALE)      # the open gable
    m.box(0, H + 3.9, -Z + .1, 2.2, .35, .75, PALE); m.lathe(0, H + 2.65, -Z + .1, [(.36, 0), (.30, .16), (.24, .55), (.05, .72)], 12 if not far else 7, '#8c6d34'); m.rod((0, H + 3.3, -Z + .1), (0, H + 3.95, -Z + .1), .04, .04, 5, WOODD)
    m.box(0, H + 4.25, -Z + .1, .16, 1.7, .16, '#4a4d50'); m.box(0, H + 5.2, -Z + .1, 1.0, .16, .16, '#4a4d50')
    return m


def tub(far):      # a big clay pot with a clipped ball of box and lavender round it
    m = M(99); r = np.random.default_rng(99); s = (16, 10, 6)[far]; m.lathe(0, -.25, 0, [(.30, 0), (.42, .55), (.47, .80), (.52, .82), (.52, .94), (.45, .95), (.44, .88), (.01, .88)], s, '#b5653f')
    m.ball(0, 1.16, 0, .46, '#4a6433', s); m.ball(.05, 1.30, -.06, .38, '#58753c', s)
    if far < 2:
        for k in range(18): a = k / 18 * 6.283; q = .40; m.rod((math.cos(a) * q, .66, math.sin(a) * q), (math.cos(a) * (q + .15), .66 + r.uniform(.22, .34), math.sin(a) * (q + .15)), .035, .02, 4, hexed(mix('#7a62b0', '#9b86c9', r.random())))
    return m


def bicycle(m, x, y, z, k, yaw, col, far, tyre='#2b2e33', fat=1, lean=0):
    """A racing bicycle of tubes, its wheels of .34 m times k standing on y, along the x axis turned by yaw; lean: metres its saddle leans over (toward +z), at k = 1."""
    ca, sa = math.cos(yaw), math.sin(yaw); P = lambda u, v, w=0: (x + (u * ca + (w + v * lean) * sa) * k, y + v * k, z + (-u * sa + (w + v * lean) * ca) * k); n = (26, 16, 9)[far]; t = .024 * k * fat; ax = (sa, -lean, ca)
    rod = lambda a, b, r=1, c=col: m.rod(P(*a), P(*b), t * r, t * r, (9, 6, 4)[far], c)
    for u in (-.50, .50):
        c = P(u, .34); m.ring(*c, .325 * k, .026 * k * min(fat, 1.5), n, tyre, axis=ax, sides=(7, 5, 3)[far]); m.ring(*c, .292 * k, .014 * k * fat, n, '#e8e6e0', axis=ax, sides=4); q = .012 * k * fat
        for i in range((12, 8, 5)[far]): a = i / (12, 8, 5)[far] * 6.283; m.rod(c, P(u + math.cos(a) * .29, .34 + math.sin(a) * .29), q * .45, q * .45, 4, '#e8e6e0')
        rod((u, .34, -.05), (u, .34, .05), 1.3, '#e8e6e0')
    A, B, S, H, F = (-.50, .34), (-.08, .28), (-.20, .80), (.335, .82), (.50, .34); h2 = (.365, .70)
    for a, b, r in ((A, B, .8), (A, S, .7), (B, S, 1.1), (B, h2, 1.25), (S, H, 1.1), (H, h2, 1.3), (h2, F, .85)): rod(a, b, r)
    rod(S, (-.232, .93), .8, '#e8e6e0'); m.rod(P(-.36, .945), P(-.09, .935), .055 * k, .022 * k, 7, tyre); rod(H, (.325, .89), 1, '#e8e6e0'); rod((.325, .89), (.41, .90), .9, '#e8e6e0'); rod((.41, .90, -.2), (.41, .90, .2), .9, tyre)
    for w in (-.2, .2): rod((.41, .90, w), (.50, .885, w), .9, tyre); rod((.50, .885, w), (.50, .79, w), .9, tyre); rod((.50, .79, w), (.41, .765, w), .9, tyre)
    m.ring(*P(-.08, .28, .03), .085 * k, .012 * k * fat, max(8, n // 2), '#e8e6e0', axis=ax, sides=4); rod((-.08, .28, .05), (.06, .20, .05), .7, '#e8e6e0'); rod((-.08, .28, -.05), (-.22, .36, -.05), .7, '#e8e6e0')


def bigbike(far):
    """The riders' monument on the scree: a red racing bicycle five metres high on a plinth of the mountain's stone."""
    m = M(103); r = np.random.default_rng(103); W, D = 8.6, 2.2
    for a, b in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((-W / 2, D / 2), (W / 2, D / 2)), ((-W / 2, -D / 2), (-W / 2, D / 2)), ((W / 2, -D / 2), (W / 2, D / 2))): courses(m, r, far, a, b, -2.2, 3.1, t=.4)
    m.box(0, .86, 0, W + .7, .2, D + .7, LIMED); m.box(0, .22, -D / 2 - .23, 2.5, .42, .06, '#3a4a52')
    bicycle(m, 0, 1.04, 0, 5.6, 0, '#cf2f27', far, fat=1.5); return m


def belvedere(far):
    """A viewpoint over the plain: a round terrace of stone with a low wall on the valley side, a table that names what one sees, a telescope, a bench, and two bicycles against the wall."""
    m = M(105); r = np.random.default_rng(105); R = 4.9; n = (22, 14, 8)[far]; m.lathe(0, -5, 0, [(R + .1, 0, LIMED), (R + .1, 4.86, LIMED), (R + .1, 4.98, LIME), (R - .3, 5.0, LIME), (.01, 5.0, '#cbc5b6')], (32, 20, 10)[far], LIME)
    for i in range(n):      # the wall: open to the road
        a = math.radians(-22 + 224 * (i + .5) / n); w = 2 * math.pi * R * 224 / 360 / n; c, s = math.cos(a) * (R - .15), math.sin(a) * (R - .15)
        for j in range(2 if far < 2 else 1): block(m, (c, j * .42, s), (w * 1.03, .43 if far < 2 else .85, .42), int(r.integers(1e6)), hexed(mix(LIME, OCHRE, r.uniform(0, .3))), None, yaw=math.pi / 2 - a, rough=.02)
        m.box(c, .84, s, w * 1.06, .13, .56, LIMED, yaw=math.pi / 2 - a)
    m.lathe(0, 0, 1.2, [(.42, 0), (.36, .12), (.30, .75), (.62, .86), (.98, .92), (.98, 1.0), (.94, 1.02)], (20, 12, 8)[far], LIMED); m.lathe(0, 1.0, 1.2, [(.93, .02), (.93, .04), (.62, .045, '#f2ede0'), (.60, .046, '#2f6f9a'), (.01, .05, '#3d86b4')], (20, 12, 8)[far], '#2f6f9a')
    m.rod((2.5, 0, 2.6), (2.5, 1.25, 2.6), .09, .07, 8, '#3f6d5c'); m.rod((2.3, 1.36, 2.2), (2.75, 1.48, 3.1), .17, .13, 10, '#3f6d5c'); m.ball(2.5, 1.32, 2.6, .17, '#3f6d5c', 8)
    m.box(-2.6, .42, 2.2, 1.9, .09, .5, WOOD, yaw=.9); [m.box(-2.6 + s * .7 * math.cos(.9), 0, 2.2 - s * .7 * math.sin(.9), .14, .42, .42, LIMED, yaw=.9) for s in (-1, 1)]
    if far < 2: bicycle(m, 3.55, 0, .55, 1, 1.45, '#cf2f27', far, lean=.2); bicycle(m, -3.75, 0, .2, 1, -1.5, '#2f6f9a', far, lean=-.2)
    return m


def truffle(far):      # under a downy oak: turned earth, a basket with a cloth, a short spade; its hunter stands by (people: life/scene-people.js)
    m = M(81); r = np.random.default_rng(81)
    for k in range(16 if far < 2 else 5): a, d = r.uniform(0, 6.283), r.uniform(0, .62); m.ball(math.cos(a) * d, .02, math.sin(a) * d, r.uniform(.08, .19), hexed(mix('#4b3626', '#6d5139', r.random())), 6, sy=.55)
    m.lathe(1.05, 0, .25, [(.20, .02), (.27, .24), (.29, .26), (.25, .22), (.02, .16)], 12 if not far else 7, '#a9824e'); m.ring(1.05, .30, .25, .25, .018, 14 if not far else 8, '#8d6a3c', axis=(0, 0, 1), sides=4)
    if far < 2: [m.ball(1.05 + dx, .20, .25 + dz, q, '#2b211a', 6, sy=.85) for dx, dz, q in ((-.08, .03, .065), (.06, -.05, .055), (.05, .08, .05), (-.02, -.09, .045))]; m.quad((.86, .27, .08), (1.18, .28, .06), (1.24, .20, .42), (.94, .22, .46), '#e9e2d2', both=True)
    m.rod((-.55, .02, .35), (-.40, 1.02, .18), .018, .018, 6, WOOD); m.quad((-.64, -.05, .36), (-.48, -.05, .36), (-.47, .22, .32), (-.62, .22, .32), STEEL, both=True)
    # his stall: a table with a cloth to the ground, baskets on it, under a striped parasol
    X, Zt = 3.0, .5; m.box(X, -.2, Zt, 2.3, 1.05, .95, '#efe6d2'); m.box(X, .83, Zt, 2.4, .05, 1.05, '#b9512f')
    for k in range(3): m.lathe(X - .72 + k * .72, .88, Zt, [(.20, 0), (.28, .16), (.29, .18), (.02, .15)], 12 if not far else 7, '#a9824e'); [m.ball(X - .72 + k * .72 + dx, 1.05, Zt + dz, .075, '#2b211a', 6, sy=.85) for dx, dz in ((-.1, .04), (.08, -.06), (.02, .1), (-.02, -.1))]
    m.rod((X, -.2, Zt + .75), (X, 2.75, Zt + .75), .035, .03, 6, WOOD); n = 16 if far < 2 else 8; c = (X, 2.95, Zt + .5)
    for k in range(n): p = lambda i: (X + math.cos(i / n * 6.283) * 1.75, 2.3, Zt + .5 + math.sin(i / n * 6.283) * 1.75); a, b = p(k), p(k + 1); m.quad(a, b, c, c, '#f3ecdb' if k % 2 else '#c4622f', both=True); m.quad(a, b, (b[0], 2.1, b[2]), (a[0], 2.1, a[2]), '#e4dcc8' if k % 2 else '#b4552a', both=True)
    return m


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); return {'position': b64(np.round(V[I] * SCALE).astype('<i2')), 'normal': b64(np.round(N[I] * 127).astype('i1')), 'color': b64(np.clip(C[I], 0, 255).astype('u1')), 'triangles': len(I) // 3}


KIT = {'vx_tower': tower, 'vx_ledge': ledge, 'vx_ledgeb': lambda f: ledge(f, 8, 10, 2.5), 'vx_ledgec': lambda f: ledge(f, 13, 21, 5.2), 'vx_crag': lambda f: ledge(f, 17, 14, 3.4, 0, '#d3cfc5'), 'vx_cragc': lambda f: ledge(f, 23, 22, 5.6, 0, '#d3cfc5'), 'vx_boulder': boulder, 'vx_fold': fold, 'vx_borie': borie, 'vx_spring': spring, 'vx_timber': timber, 'vx_fence': fence, 'vx_cairn': cairn, 'vx_sign': signpost, 'vx_truffle': truffle, 'vx_refuge': refuge, 'vx_needles': needles, 'vx_chapel': chapel, 'vx_tub': tub, 'vx_bigbike': bigbike, 'vx_belvedere': belvedere}
PEOPLE = {'vx_cairn': [[-1.7, 0, -.6, 10, 's'], [1.6, 0, -.9, -25, 's']], 'vx_spring': [[2.4, 0, -.9, 40, 's']], 'vx_sign': [[1.5, 0, .4, 200, 's'], [2.3, 0, 0, 160, 's']], 'vx_truffle': [[-.95, 0, .75, 150, 's'], [3.4, 0, 1.75, 0, 's'], [2.3, 0, -1.2, 175, 's']], 'vx_belvedere': [[-.9, 0, .2, 160, 's'], [1.35, 0, .6, 215, 's'], [2.35, 0, 1.75, 180, 's'], [-.3, 0, -1.6, 20, 's']], 'vx_bigbike': [[-1.6, 0, -3.0, 175, 's'], [.6, 0, -3.3, 15, 's']], 'vx_refuge': [[2.6, 0, -5.2, 15, 's'], [3.5, 0, -5.0, -25, 's']], 'vx_fold': [[1.6, 0, -4.4, 20, 's']]}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
        if k in PEOPLE: A[k]['people'] = PEOPLE[k]
    p = os.path.join(ROOT, 'models', 'ventoux', 'mountain.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Mont Ventoux: the tower and what stands on the mountain — tools/ventoux/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print(os.path.getsize(p) // 1024, 'kB,', len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items() if '-lod' not in k})
