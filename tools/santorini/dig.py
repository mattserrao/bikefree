"""The buried city (km 5.44-6.04, the owner's choice): a Bronze Age town dug out of pale ash. Ruined houses of rubble and timber, a paved lane, clay jars, a long painted gallery, one palace front set up again, light canopies. Every picture on its walls is our own design. The same rules as houses.py; y 0 is the road, the pit's floor lies PIT below it."""
from .forms import *
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
PIT = 2.3
ASH = ['#e6dccb', '#cfc0a8', '#ddd1bc', '#b8a48a', '#d8cbb5', '#a08b74', '#e0d5c2', '#c4b398']
STONES, PLASTER, TIMBER, SAND, OX, BLU, OCR, INK = ['#b09b80', '#9f8a70', '#bdaa90', '#917d66', '#b4a48c'], '#eadfc8', '#5c4332', '#d6c4a4', '#a8402c', '#3a6fa0', '#d99a3c', '#3a3230'
def thing(name, W=0, D=0, reach=420, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f


def rubble(m, x0, z0, x1, z1, H, far, t=.5, y0=None, cap=None, plaster=0):
    """a wall of fieldstones along a line, as high as H says at each part of it (list of heights over the pit's floor)"""
    y0 = -PIT - 1.2 if y0 is None else y0; L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(-(z1 - z0), x1 - x0); at = lambda u: (x0 + (x1 - x0) * u, z0 + (z1 - z0) * u); n = 1 if far else max(1, round(L / .85))
    for i in range(n):
        u = (i + .5) / n; h = float(np.interp(u, np.linspace(0, 1, len(H)), H)); x, z = at(u); w = L / n + .015
        if h < .1: continue
        if far: m.box(x, y0, z, w, h - PIT - y0, t, tint(STONES[0], .98), a); continue
        h = round(h * (1 + m.R.uniform(-.05, .05)), 2); y = y0; k = 0
        while y < h - PIT - .02:
            top = min(h - PIT, (-PIT + .02 if k == 0 else y + m.R.uniform(.38, .62))); top = h - PIT if h - PIT - top < .2 else top; c = tint(STONES[int(m.R.integers(5))], m.R.uniform(.93, 1.08)); m.box(x, y, z, w, top - y, t * m.R.uniform(.92, 1.06), c, a); y = top; k += 1
        if cap: m.box(x, h - PIT, z, w, .12, t + .10, cap, a)
def beam(m, x, z, y0, y1, w=.18): m.box(x, y0, z, w, y1 - y0, w, TIMBER)
def jar(m, x, z, k, far, y=-PIT, band=OX, tilt=0):
    """a storage jar as high as a child, painted bands and a wave round its belly"""
    n = 6 if far else 12; P = [(.17, 0), (.24, .10), (.40, .45), (.47, .82), (.44, 1.12), (.32, 1.34), (.26, 1.42), (.34, 1.52), (.34, 1.58), (.24, 1.58), (.20, 1.35)]; C = ['#b98a5c'] * 3 + [band, '#c79a68', '#d3a878', '#c79a68', '#b98a5c', '#c79a68', '#8a6444', '#4a382c']
    m.lathe(x, y, z, [(r * k, h * k, c) for (r, h), c in zip(P, C)], n, '#b98a5c', axis=(math.sin(tilt), math.cos(tilt), 0) if tilt else None)
    if not far and not tilt:
        for h, r, c in ((.62, .445, '#f0e2c6'), (.98, .468, '#f0e2c6'), (1.24, .385, band)): m.lathe(x, y + h * k, z, [(r * k, 0), (r * k + .012, .02 * k), (r * k, .05 * k)], n, c, axis=None)
        for s in (-1, 1): m.ring(x + s * .43 * k, y + 1.16 * k, z, .12 * k, .03 * k, 8, '#a87a50', axis=(0, 0, 1), sides=4)


# ---------------------------------------------------------------------------------------------------------------- the pit
def strata(m, zs, ys, seed, far, W=5.06):
    """beds of ash one over the other, each a little farther back, their lips catching the light"""
    x = W / 2
    for i in range(len(ys) - 1):
        c = ASH[(i + seed) % 8]; a, b = zs[i], zs[i + 1]; k = len(m.C); m.quad((x, ys[i], a), (-x, ys[i], a), (-x, ys[i + 1] - .02, a + (b - a) * .45), (x, ys[i + 1] - .02, a + (b - a) * .45), c); m.C[k] = m.C[k + 1] = rgb(tint(c, .84)); up(m, [(-x, ys[i + 1] - .02, a + (b - a) * .45), (x, ys[i + 1] - .02, a + (b - a) * .45), (x, ys[i + 1] - .02, b), (-x, ys[i + 1] - .02, b)], tint(c, 1.05))
@thing('ashr', 5, 2, 700)
def ashr(far):      # the bank under the road, seen from the pit's side: it looks away from the road
    m = V(302); strata(m, [0, .2, .4, .62, .84, 1.5], [-3.2, -1.85, -1.4, -.9, -.45, -.04], 2, far); return m
@thing('ashw', 5, 4, 1600)
def ashw(far):      # the pit's far side: seven metres of ash
    m = V(303); strata(m, [0, .35, .62, 1.0, 1.25, 1.75, 2.1, 2.6, 3.0, 3.5, 7.5], [-4, -1.7, -.9, .3, .9, 2.1, 2.7, 3.8, 4.4, 5.3, 6.0], 1, far); return m
@thing('dedge', 5, 2.4, 700)
def dedge(far): m = V(306); up(m, [(-2.53, -.03, 0), (2.53, -.03, 0), (2.53, .03, 3.62), (-2.53, .03, 3.62)], '#cdbfa6'); m.quad((-2.53, -.5, 3.62), (2.53, -.5, 3.62), (2.53, .03, 3.62), (-2.53, .03, 3.62), '#c4b398'); m.F(-2.53, 2.53, -.5, -.03, 0, '#b8a48a'); return m
@thing('dfl', 5, 28, 900)
def dfl(far):      # its floor of trodden ash, 5 m of it, a laid path down its middle lane
    m = V(304); y = -PIT; up(m, [(-2.53, y, 0), (2.53, y, 0), (2.53, y, 29), (-2.53, y, 29)], SAND); z = 9.6
    if far: up(m, [(-2.53, y + .03, 9.4), (2.53, y + .03, 9.4), (2.53, y + .03, 12), (-2.53, y + .03, 12)], '#b3a288'); return m
    up(m, [(-2.53, y + .02, 9.4), (2.53, y + .02, 9.4), (2.53, y + .02, 12), (-2.53, y + .02, 12)], '#a08e74')
    for r in range(3):
        x = -2.5
        while x < 2.45: l = min(2.5 - x, m.R.uniform(.7, 1.3)); l = 2.5 - x if 2.5 - x - l < .4 else l; up(m, [(x + .04, y + .05, 9.45 + r * .85), (x + l - .04, y + .05, 9.45 + r * .85), (x + l - .04, y + .05, 10.24 + r * .85), (x + .04, y + .05, 10.24 + r * .85)], tint(['#c0ae92', '#b3a187', '#cab99d'][int(m.R.integers(3))], m.R.uniform(.95, 1.06))); x += l
    return m
@thing('drail', 5, .2, 260)
def drail(far):      # posts of pale wood, two ropes that hang a little
    m = V(305)
    for x in ((-2.5, 0) if not far else (-2.5,)): m.lathe(x, -.6, 0, [(.05, 0), (.045, 1.56), (.015, 1.62)], 5 if far else 7, '#a59377')
    if not far:
        for y in (.52, .92):
            for a in (-2.5, 0): P = [(a + 2.5 * t, y - .16 * 4 * t * (1 - t) * .8, 0) for t in np.linspace(0, 1, 6)]; [m.rod(p, q, .014, .014, 4, '#c9b996') for p, q in zip(P, P[1:])]
    return m


# ---------------------------------------------------------------------------------------------------------------- the houses
def ruin(seed, kind):
    def f(far):
        m = V(seed); W, D = 8.4, 8.4; a, b = -W / 2 + .3, W / 2 - .3; R = np.random.default_rng(seed); r = lambda lo, hi, n: [round(float(q), 2) for q in R.uniform(lo, hi, n)]
        hi = {0: (2.0, 3.3), 1: (1.2, 2.4), 2: (2.6, 3.9), 3: (.7, 1.7)}[kind]
        d = (-1.3, 1.6, -.2, .9)[kind]      # the door
        rubble(m, a, .25, d - .6, .25, r(*hi, 4), far); rubble(m, d + .6, .25, b, .25, r(*hi, 4), far)
        rubble(m, a, D, b, D, r(hi[0] * .8, hi[1], 5), far); rubble(m, a, .5, a, D - .25, r(*hi, 5), far); rubble(m, b, .5, b, D - .25, r(hi[0] * .7, hi[1], 5), far); z = (4.6, 3.8, 5.0, 4.4)[kind]; rubble(m, a, z, (.6, -.8, 1.2, 0)[kind], z, r(hi[0] * .6, hi[1] * .8, 4), far, .42); x = (1.4, .5, -.6, 1.0)[kind]; rubble(m, x, z + (.0 if kind % 2 else .9), x, D - .3, r(hi[0] * .5, hi[1] * .8, 3), far, .42)
        if kind != 3:
            [beam(m, d + s * .55, .2, -PIT, -PIT + 2.05) for s in (-1, 1)]; m.box(d, -PIT + 2.05, .2, 1.6, .2, .5, TIMBER); far or m.box(d, -PIT + 2.25, .25, 1.7, min(.5, hi[0] - 1.9) if hi[0] > 2.2 else .25, .48, STONES[2])
        if far: return m
        # plaster left on a wall inside, with a painted band; a stair that ends in the air; jars in the store
        m.F(a + .3, -.2 if kind != 1 else -1, -PIT, -PIT + min(1.5, hi[0]), D - .28, PLASTER); m.F(a + .3, -.2 if kind != 1 else -1, -PIT + .9, -PIT + 1.12, D - .30, (OX, BLU, OCR, OX)[kind])
        if kind in (0, 2): [m.box(b - .75, -PIT, 1.2 + i * .34, 1.0, .24 * (i + 1), .34, tint(STONES[i % 5], 1.08)) for i in range(7)]
        for i in range((3, 4, 2, 5)[kind]): jar(m, x + .7 + (i % 3) * .95, D - 1.0 - (i // 3) * 1.05, .62 + .18 * R.random(), far, band=(OX, BLU, INK)[i % 3], tilt=(.25 if i == 3 else 0))
        if kind == 1: [m.box(-2.6 + i * 1.1, -PIT + 1.9, 2.2, .16, .16, 3.6, TIMBER) for i in range(3)]
        return m
    return f
for i, k in enumerate((0, 1, 2, 3, 1, 0)): thing(f'dw{i + 1}', 8.4, 8.7, 620)(ruin(310 + i * 7, k))


# ---------------------------------------------------------------------------------------------------------------- the painted gallery: our own pictures
def arcband(m, cx, cy, r0, r1, t0, t1, z, col, n=10): T = np.linspace(t0, t1, n + 1); P = [(cx + r0 * math.cos(t), cy + r0 * math.sin(t)) for t in T]; Q = [(cx + r1 * math.cos(t), cy + r1 * math.sin(t)) for t in T]; k = len(m.V); (m.band(P, Q, z, col) if t1 < t0 else m.band(Q, P, z, col))
def swell(m, x0, x1, f, y0, z, col, n=16):      # what lies under a line
    X = np.linspace(x0, x1, n + 1)
    for p, q in zip(X, X[1:]): m.quad((q, y0, z), (p, y0, z), (p, f(p), z), (q, f(q), z), col)
def dolphin(m, x, y, k, z, s=1):
    T = np.linspace(0, 1, 9); mid = [(x + s * (t - .5) * 1.5 * k, y + math.sin(t * math.pi) * .34 * k) for t in T]; w = [.02, .10, .15, .17, .16, .12, .08, .045, .03]
    for i in range(8): (a, b), (c, d) = mid[i], mid[i + 1]; P = [(a, b - w[i] * k), (c, d - w[i + 1] * k), (c, d + w[i + 1] * k), (a, b + w[i] * k)]; m.poly(P, z, BLU); m.poly([(a, b - w[i] * k), (c, d - w[i + 1] * k), (c, d - w[i + 1] * .2 * k), (a, b - w[i] * .2 * k)], z - .006, '#f1e6cf')
    e = mid[-1]; m.poly([e, (e[0] + s * .22 * k, e[1] + .10 * k), (e[0] + s * .10 * k, e[1] - .02 * k), (e[0] + s * .14 * k, e[1] - .22 * k)], z, BLU); m.poly([(mid[4][0] - s * .12 * k, mid[4][1] + .12 * k), (mid[4][0] + s * .14 * k, mid[4][1] + .12 * k), (mid[4][0] + s * .12 * k, mid[4][1] + .36 * k)], z, BLU)
def mural(m, far, fn, W=8.4, H=3.6):
    """a plastered wall W wide in a frame of stone and beams, its picture fn(z) between painted borders"""
    y = -PIT; m.box(0, y - 1, .35, W, H + 1, .7, STONES[2]); m.box(0, y + H, .35, W + .02, .22, .9, TIMBER); m.F(-W / 2 + .1, W / 2 - .1, y + .1, y + H - .06, -.012, PLASTER)
    for y0, y1, c in ((.1, .42, OX), (.46, .52, INK), (H - .18, H - .08, OX), (H - .34, H - .22, OCR), (H - .44, H - .38, BLU)): m.F(-W / 2 + .1, W / 2 - .1, y + y0, y + y1, -.02, c)
    far or [beam(m, s * (W / 2 - .02), -.02, y - .2, y + H, .16) for s in (-1, 1)]; fn(-.026, y)
@thing('fr1', 8.4, .8, 620)
def fr1(far):      # three long boats under sail, dolphins beside them
    m = V(361)
    def pic(z, y):
        swell(m, -4.05, 4.05, lambda x: y + 1.05 + .09 * math.sin(x * 3.1), y + .55, z, '#7fb0c8', 8 if far else 26); swell(m, -4.05, 4.05, lambda x: y + .78 + .07 * math.sin(x * 3.1 + 2), y + .55, z - .004, '#4f88ad', 8 if far else 26)
        for x, c in ((-2.75, OX), (0, OCR), (2.75, OX)):
            T = np.linspace(-1, 1, 5 if far else 13); lo = [(x + t * 1.12, y + 1.06 + .52 * abs(t) ** 2.6) for t in T]; hi = [(x + t * 1.18, y + 1.34 + .42 * abs(t) ** 3.2) for t in T]; m.band(lo, hi, z - .010, INK if c == OX else OX)
            m.F(x - .03, x + .03, y + 1.3, y + 2.95, z - .008, TIMBER); m.poly([(x - .72, y + 1.62), (x + .72, y + 1.62), (x + .60, y + 2.72), (x - .60, y + 2.72)], z - .012, c)
            if not far: [m.F(x - .66, x + .66, y + q, y + q + .10, z - .018, PLASTER) for q in (1.85, 2.15, 2.45)]; [m.poly([(x - .85 + i * .28, y + 1.12), (x - .80 + i * .28, y + 1.12), (x - .92 + i * .28, y + .70), (x - .96 + i * .28, y + .70)], z - .014, TIMBER) for i in range(7)]
        if not far: [dolphin(m, x, y + .82 + q, .62, z - .02, s) for x, q, s in ((-1.4, .05, 1), (1.4, .0, 1), (3.75, .1, 1))]; [m.poly([(x, yy), (x + .16, yy + .09), (x + .05, yy + .02), (x, yy + .03), (x - .05, yy + .02), (x - .16, yy + .09)], z, INK) for x, yy in ((-1.35, y + 2.7), (1.3, y + 2.85), (1.65, y + 2.6))]
    mural(m, far, pic); return m
@thing('fr2', 8.4, .8, 620)
def fr2(far):      # hills in red, blue and ochre, lilies on their tops
    m = V(362)
    def pic(z, y):
        n = 9 if far else 30; swell(m, -4.05, 4.05, lambda x: y + 1.75 + .42 * math.sin(x * 1.5) + .1 * math.sin(x * 4), y + .55, z, OCR, n); swell(m, -4.05, 4.05, lambda x: y + 1.35 + .40 * math.sin(x * 1.5 + 1.8) + .1 * math.sin(x * 3.7), y + .55, z - .004, BLU, n); swell(m, -4.05, 4.05, lambda x: y + .98 + .30 * math.sin(x * 1.7 + 3.9), y + .55, z - .008, OX, n)
        for i, x in enumerate(np.linspace(-3.6, 3.6, 7)):
            b = y + 1.7 + .42 * math.sin(x * 1.5); h = .85 + .2 * (i % 2); m.F(x - .025, x + .025, b, b + h, z - .012, '#5f7a4a')
            for s, dx in ((-1, .26), (1, .26), (-1, 0)): m.poly([(x + s * dx - .05, b + h + .02), (x + s * dx + .13 * (s if dx else 1), b + h + .34), (x, b + h + .08), (x, b + h - .08)] if dx else [(x - .07, b + h), (x, b + h + .42), (x + .07, b + h)], z - .016, '#c9452e')
            if not far: [m.poly([(x, b + q), (x + s * .24, b + q + .22), (x + s * .05, b + q + .02)], z - .013, '#5f7a4a') for q in (.15, .38) for s in (-1, 1)]
    mural(m, far, pic); return m
@thing('fr3', 8.4, .8, 620)
def fr3(far):      # running spirals in blue with red eyes, a row of rosettes over them
    m = V(363)
    def pic(z, y):
        for i, x in enumerate(np.linspace(-3.2, 3.2, 5)):
            for q in range(1 if far else 3): arcband(m, x, y + 1.45, .66 - q * .20, .78 - q * .20, .4 + q, .4 + q + (6.28 if q < 1 else 5.4), z, (BLU, INK, BLU)[q], 9 if far else 22)
            m.poly([(x + .15 * math.cos(t), y + 1.45 + .15 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], z - .006, OX)
        far or [m.poly([(x + .95, y + 2.05), (x + .65, y + 2.17), (x - .2 + .85, y + 2.2)], z, BLU) for x in np.linspace(-3.2, 1.6, 4)]
        for i in range(10):
            x = -3.8 + i * .845; k = 5 if far else 8
            if far: m.poly([(x + .24 * math.cos(t), y + 2.72 + .24 * math.sin(t)) for t in np.linspace(0, 6.283, 7)[:-1]], z, (OCR, OX)[i % 2]); continue
            for j in range(k): t = j / k * 6.283; m.poly([(x + .26 * math.cos(t + u) * v, y + 2.72 + .26 * math.sin(t + u) * v) for u, v in ((-.3, .35), (-.26, .9), (0, 1.05), (.26, .9), (.3, .35))], z, (OCR, OX)[i % 2])
            m.poly([(x + .09 * math.cos(t), y + 2.72 + .09 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], z - .006, PLASTER)
    mural(m, far, pic); return m


# ---------------------------------------------------------------------------------------------------------------- the palace front, the canopies, what lies about
@thing('dpal', 17, 10, 1800)
def dpal(far):      # cut stone, two floors, red columns that widen upward, painted cornices
    m = V(370); y = -PIT; CUT, CUT2 = '#ecdfc6', '#dccbab'; m.box(0, y - 1.5, 6, 17, 1.95, 9, CUT2)
    for s in (-1, 1): cube(m, s * 5.7, 2.2, 5.2, 7, y + .4, y + 8.4, CUT, .06)
    cube(m, 0, 4.6, 6.4, 4.6, y + .4, y + 8.4, tint(CUT, .97), .05); m.box(0, y + 4.0, 3.5, 6.6, .55, 2.6, CUT2); m.box(0, y + 4.55, 3.5, 6.8, .16, 2.8, OX); m.box(0, y + 8.4, 5.6, 17.0, .5, 7.4, OX); m.box(0, y + 8.9, 5.6, 17.3, .26, 7.7, CUT)
    n = 9 if far else 22
    for lv, h in ((.45, 3.55), (4.71, 3.69)):
        for x in (-1.9, 1.9): m.lathe(x, y + lv, 2.7, [(.46, 0), (.46, .14), (.29, .16), (.40, h - .62)], n, OX); m.lathe(x, y + lv + h - .62, 2.7, [(.42, 0), (.62, .16), (.64, .34), (.46, .42)], n, INK); m.box(x, y + lv + h - .20, 2.7, 1.3, .20, 1.3, OCR)
    m.F(-1.0, 1.0, y + .45, y + 3.1, 4.58, '#2b2320'); [m.box(s * 1.12, y + .45, 4.5, .26, 2.8, .24, TIMBER) for s in (-1, 1)]; m.box(0, y + 3.2, 4.5, 2.7, .28, .26, TIMBER); m.F(-1.6, 1.6, y + 4.8, y + 7.4, 4.58, '#2b2320')
    for s in (-1, 1):
        for h in (1.5, 5.6): m.F(s * 5.7 - 1.0, s * 5.7 + 1.0, y + h, y + h + 1.6, 2.17, '#2b2320'); [m.box(s * 5.7 + q, y + h - .14, 2.14, .2, 1.9, .16, TIMBER) for q in (-1.08, 0, 1.08)]; m.box(s * 5.7, y + h + 1.6, 2.14, 2.4, .2, .18, TIMBER); m.box(s * 5.7, y + h - .2, 2.14, 2.4, .2, .18, TIMBER)
        if not far: [m.F(s * 5.7 - 2.5, s * 5.7 + 2.5, y + .4 + h - .02, y + .4 + h + .025, 2.185, tint(CUT, .80)) for h in np.arange(.75, 8, .75)]
        m.F(s * 5.7 - 2.6, s * 5.7 + 2.6, y + 4.1, y + 4.6, 2.18, BLU)
    if not far:
        for i in range(21): x = -8 + i * .8; m.poly([(x + .15 * math.cos(t), y + 8.65 + .15 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], 1.88, PLASTER)
        for s in (-1, 1): [m.poly([(s * 5.7 - 2.1 + i * .7 + .16 * math.cos(t), y + 4.35 + .16 * math.sin(t)) for t in np.linspace(0, 6.283, 9)[:-1]], 2.165, OCR) for i in range(7)]
    [m.box(0, y - .02 + i * .0, 1.3 - i * .32, 6.4 + i * .5, .42 - i * .14, .4, CUT) for i in range(3)]; return m
@thing('dcan', 9, 11, 900)
def dcan(far):      # a sail of white cloth on slim posts, higher in its middle
    m = V(371); n = 3 if far else 9; X = np.linspace(-4.5, 4.5, n + 1); f = lambda x, z: 2.7 + 1.0 * (1 - (x / 4.5) ** 2) ** 1 * .8 + .35 * math.cos((z - 5) / 5 * 1.4); Z = np.linspace(0, 10.5, n + 1)
    for a, b in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]): m.quad((a, f(a, c), c), (a, f(a, d), d), (b, f(b, d), d), (b, f(b, c), c), '#fbf7ee', .10, both=True)
    [m.rod((x, -PIT - .3, z), (x, f(x, z) + .02, z), .075, .06, 6, '#d8c8a8') for x in (-4.4, 4.4) for z in (.15, 10.3)]; return m
@thing('djar', 5, 3, 300)
def djar(far): m = V(372); [jar(m, x, z, k, far, band=c, tilt=t) for x, z, k, c, t in ((-1.9, 1, 1, OX, 0), (-.8, .7, 1.12, BLU, 0), (.4, 1.1, .95, INK, 0), (1.5, .8, 1.05, OX, 0), (-.2, 2.1, .9, OX, 0), (2.4, 1.9, .8, BLU, 1.35))]; return m
@thing('dtool', 4, 3, 220)
def dtool(far):      # a barrow, buckets, trays of sherds, a square of string round a find
    m = V(373); y = -PIT
    for i, (x, z) in enumerate(((-1.6, .6), (-1.6, 1.7), (-.9, 1.1))): m.lathe(x, y, z, [(.14, 0), (.19, .32), (.17, .32), (.13, .05)], 6 if far else 12, ['#c9452e', '#3a6fa0', '#c9452e'][i])
    m.box(.9, y + .34, 1.2, .75, .32, 1.05, '#7a8f7a'); m.box(.9, y + .60, 1.2, .62, .08, .9, '#e3d8c5'); m.lathe(.86, y + .24, .62, [(.02, 0), (.2, .02), (.2, .10), (.02, .12)], 12, INK, axis=(1, 0, 0)); [m.rod((.9 + s * .28, y + .42, 1.5), (.9 + s * .30, y + .62, 2.5), .025, .025, 5, TIMBER) for s in (-1, 1)]; [m.rod((.9 + s * .28, y + .40, 1.6), (.9 + s * .28, y, 1.75), .022, .022, 4, INK) for s in (-1, 1)]; return m


