"""The great sights, each made for this ride: the vermilion gates, the long hall, the pagoda, the great torii and its shrine, the palace gate, the golden pavilion, the temple gate."""
from .forms import *
import tokyo.oldtown_kit as ot


def post(m, x, z, r0, r1, h, col, foot=None, n=12, glow=.10, fh=.6, y=0):
    m.lathe(x, y - 1, z, [(r0, 0), (r0, 1.0), (r1, h + 1)], n, col, glow)
    if foot: m.lathe(x, y - 1, z, [(r0 * 1.22, 0), (r0 * 1.2, 1 + fh), (r0 * 1.02, 1.06 + fh)], n, foot, .03)
def inari(k):      # one gate of the thousand
    def f(far):
        m = V(300 + k); c = tint(VERM, (1.0, .92, 1.06, .97)[k]); H = (5.0, 5.25, 4.85, 5.1)[k]; X = 4.52; n = 10 if not far else 5; lit = .13
        for s in (-1, 1):
            m.lathe(s * X, -1, 0, [(.27, 0), (.27, 1.5)], n, '#1f1b19', .03); m.lathe(s * X, .5, 0, [(.225, 0), (.215, H - .5)], n, c, lit)
        m.box(0, H - .72, 0, 2 * X + 1.1, .34, .2, c, glow=lit); m.box(0, H, 0, 2 * X + 1.7, .30, .34, c, glow=lit)
        for s in (-1, 1): m.quad(*((((s * (X + .85), H + .3, -.2), (0, H + .3, -.2), (0, H + .42, -.2), (s * (X + .95), H + .46, -.2))) if s < 0 else ((0, H + .3, -.2), (s * (X + .85), H + .3, -.2), (s * (X + .95), H + .46, -.2), (0, H + .42, -.2)))[::-1], '#1f1b19', .03, both=True)
        m.box(0, H + .3, 0, 2 * X + 1.9, .14, .5, '#25201d', glow=.03)
        if not far: m.box(0, H - .4, 0, .42, .42, .16, c, glow=lit); [m.box(s * X, H - .62, 0, .62, .14, .1, '#25201d') for s in (-1, 1)]
        return m
    return f
for k in range(4): thing(f'in_torii{k}', 0, 0, 520)(inari(k))
@thing('in_great', 0, 0, 900, glow=[14, '#ffb878', .6, 3])
def ingreat(far):      # the first gate, broad over the road
    m = V(310); n = 14 if not far else 7; [post(m, s * 6.6, 0, .62, .5, 9.4, VERM, '#23201e', n, .12, 1.0) for s in (-1, 1)]
    m.box(0, 7.1, 0, 15.6, .75, .5, VERM, glow=.13); m.box(0, 9.3, 0, 18.4, .6, .75, VERM, glow=.13); m.box(0, 9.9, 0, 19.6, .32, 1.2, '#2a2624', glow=.03); m.box(0, 7.85, 0, 1.3, 1.5, .4, '#2a2624', glow=.04); m.box(0, 7.98, -.24, 1.0, 1.24, .06, '#d8a84a', glow=.35)
    if not far:      # the straw rope and its tassels
        P = [(x, 6.7 - .75 * (1 - (x / 6) ** 2)) for x in np.linspace(-6, 6, 13)]; [m.rod((*a, -.1), (*b, -.1), .17 + .1 * (1 - abs(a[0]) / 6), .17 + .1 * (1 - abs(b[0]) / 6), 6, '#d8c084') for a, b in zip(P, P[1:])]; [m.lathe(x, y - 1.35, -.1, [(.24, 0), (.10, .9), (.13, 1.3)], 6, '#e0ca92', .08) for x, y in (P[3], P[6], P[9])]
    return m
def hips(m, W, D, y, out, rise, far, col, lift=.7, ridge_w=None, glow=.04, gable=False):
    """a great curved roof on a hall W wide and D deep: four slopes that rise at the corners to a ridge along x; its edge and underside warm from the lamps"""
    A, B = W / 2 + out, D / 2 + out; r = ridge_w / 2 if ridge_w is not None else max(0, W / 2 - D / 2); k_ = 4 if not far else 2; n = max(10, round(W / .62)) if not far and col not in ('#5a4a3e', '#6a5644', '#5f4a3a') else 10 if not far else 4
    f = lambda t: t ** 1.5      # hollow
    def P(side, u, t):      # u −1..1 along the eaves, t 0..1 up to the ridge
        a, b = A + (r - A) * t, B * (1 - t); up = y + rise * f(t) + lift * abs(u) ** 6 * (1 - t) ** 2; return ((a * u, up, -b) if side == 0 else (-a * u, up, b) if side == 1 else (a, up, b * u) if side == 2 else (-a, up, -b * u))
    for side in range(4):
        N = n if side < 2 else max(4, n // 2)
        for j in range(k_):
            for i in range(N): u0, u1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N; t0, t1 = j / k_, (j + 1) / k_; m.quad(P(side, u1, t0), P(side, u0, t0), P(side, u0, t1), P(side, u1, t1), tint(col, (.90 if i % 2 else 1.12) if n > 10 else 1.0 + .03 * (i % 2)), glow, .2) if not (t1 == 1 and side > 1) else m.quad(P(side, u1, t0), P(side, u0, t0), P(side, u0, t1), P(side, u0, t1 - 1e-4), tint(col, 1), glow, .2)
        for i in range(N):
            u0, u1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N; a, b = P(side, u0, 0), P(side, u1, 0); q = lambda p, d: (p[0], p[1] - d, p[2]); m.quad(q(b, .32), q(a, .32), a, b, tint(col, 1.3), glow * 2)
            g = lambda p: (max(-W / 2, min(W / 2, p[0])), y + .05, max(-D / 2, min(D / 2, p[2]))); m.quad(q(a, .32), q(b, .32), g(b), g(a), '#a8643a', .30, both=True)
    m.box(0, y + rise - .15, 0, 2 * r + .8, .55, .6, tint(col, .95), glow=glow); m.box(0, y + rise + .4, 0, 2 * r + .6, .14, .75, tint(col, 1.2), glow=glow)
    if not far: [(m.box(s * (r + .35), y + rise - .1, 0, .3, 1.15, .7, tint(col, 1.15), glow=glow), m.box(s * (r + .5), y + rise + .95, 0, .3, .5, .3, tint(col, 1.25), glow=glow)) for s in (-1, 1)]
def bay(m, x0, x1, y0, y1, z, far, col, paper='#ffd089', glow=.8, rails=3, back_=False):      # paper doors between two columns
    a, b = (x1, x0) if not back_ else (x0, x1); m.quad((a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z), paper, glow); s = -1 if not back_ else 1
    if far: return
    for i in range(5): x = x0 + (x1 - x0) * i / 4; m.box(x, y0, z + s * .05, .07, y1 - y0, .05, col, glow=.1)
    for i in range(rails + 1): m.box((x0 + x1) / 2, y0 + (y1 - y0) * i / rails - .03, z + s * .05, x1 - x0, .06, .05, col, glow=.1)
@thing('in_romon', 0, 0, 900, glow=[18, '#ffb070', .9, 4])
def romon(far):      # the shrine's tower gate, the road through its middle
    m = V(311); X = (5.0, 8.4); Z = 2.6; n = 10 if not far else 6
    for x in (-X[1], -X[0], X[0], X[1]): [post(m, x, z, .34, .32, 6.2, VERM, STONE, n, .16, .25) for z in ((-Z, Z) if far else (-Z, 0, Z))]
    for s in (-1, 1):
        x0, x1 = sorted((s * X[0], s * X[1])); m.box(s * 6.7, -1, 0, 3.9, 1.35, 6.2, STONE); [m.quad(*((x1, .4, z), (x0, .4, z), (x0, 4.6, z), (x1, 4.6, z)), '#efe6d2', .24, both=True) for z in (-Z + .4, Z - .4)]; [m.box(s * 6.7, y, z, 3.4, .2, .2, VERM, glow=.16) for y in (.5, 2.5, 4.5) for z in (-Z, Z)]
        if not far: [m.box(x, .5, z, .08, 4.0, .08, '#3f7a52', glow=.12) for x in np.linspace(x0 + .5, x1 - .5, 9) for z in (-Z + .1, Z - .1)]
        lantern(m, s * 4.0, 4.5, -Z - .3, .42, '#ffdca0', far, 1.4)
    for z in (-Z, Z): m.box(0, 5.5, z, 17.6, .6, .42, VERM, glow=.18); m.box(0, 6.2, z, 18, .3, .6, '#efe6d2', glow=.25)
    m.box(0, 6.4, 0, 18.6, .3, 7.0, VERM, glow=.2); m.quad((-8.6, 5.9, -Z), (8.6, 5.9, -Z), (8.6, 5.9, Z), (-8.6, 5.9, Z), '#c8683a', .4, both=True)
    for s in (-1, 1): m.box(0, 7.2, s * 3.5, 18.6, .14, .12, VERM, glow=.2); [m.box(x, 6.7, s * 3.5, .12, .6, .12, VERM, glow=.2) for x in np.linspace(-9.2, 9.2, 15 if not far else 5)]
    for s in (-1, 1):
        m.quad(*(((8, 6.7, -2.3), (-8, 6.7, -2.3), (-8, 9.6, -2.3), (8, 9.6, -2.3)) if s < 0 else ((-8, 6.7, 2.3), (8, 6.7, 2.3), (8, 9.6, 2.3), (-8, 9.6, 2.3))), '#efe6d2', .26); [m.box(x, 6.7, s * 2.35, .3, 3.0, .3, VERM, glow=.18) for x in (-8, -4.8, -1.6, 1.6, 4.8, 8)]; [bay(m, x - 1.1, x + 1.1, 6.9, 9.0, s * 2.36, far, VERM, back_=s > 0) for x in (-3.2, 0, 3.2)]
        m.quad((s * 8, 6.7, 2.3 * s), (s * 8, 6.7, -2.3 * s), (s * 8, 9.6, -2.3 * s), (s * 8, 9.6, 2.3 * s), '#e8dcc4', .22, both=True)
    hips(m, 16, 4.6, 9.8, 2.2, 3.4, far, '#5a4a3e', .8, 11.5); return m
@thing('in_fox', 0, 0, 160, .5)
def fox(far):      # a stone fox on its plinth, a red bib, a key in its mouth
    m = V(312); S_ = '#b4ada0'; m.box(0, -1, 0, 1.0, 1.9, 1.3, '#8e887c'); m.box(0, .9, 0, .86, .14, 1.16, S_); m.lathe(0, 1.04, .12, [(.34, 0), (.36, .3), (.22, .8), (.18, 1.0)], 9, S_, .05); m.ball(0, 2.16, -.1, .24, S_, 9, .05); m.rod((0, 2.12, -.2), (0, 2.02, -.56), .12, .04, 7, S_)
    for s in (-1, 1): m.rod((s * .12, 2.28, -.05), (s * .17, 2.62, 0), .08, .01, 5, S_); m.rod((s * .15, 1.0, -.28), (s * .13, 1.75, -.16), .07, .08, 6, S_)
    m.rod((0, 1.15, .42), (0, 2.1, .72), .16, .2, 7, S_); m.ball(0, 2.3, .74, .2, S_, 7, .05, sy=1.4); m.quad((.24, 1.5, -.36), (-.24, 1.5, -.36), (-.2, 1.95, -.2), (.2, 1.95, -.2), '#c8281e', .12, both=True); m.box(0, 1.98, -.5, .3, .05, .05, '#d8a84a', glow=.2); return m


# ---- the hall of thirty-three bays: long, low, lit from within
@thing('ha_hall', 0, 0, 1100, glow=[30, '#ffbe78', .75, 3.4])
def hall(far):
    m = V(320); N = 21; bw = 4.6; W = N * bw; D = 15.0; m.box(0, -1.2, 0, W + 7, 2.0, D + 7, '#a8a192', glow=.05); m.box(0, .8, 0, W + 5, .16, D + 5, '#8a6848', glow=.10)
    for s in (-1, 1): m.quad((s * W / 2, .9, s * D / 2), (s * W / 2, .9, -s * D / 2), (s * W / 2, 5.6, -s * D / 2), (s * W / 2, 5.6, s * D / 2), '#e4d8be', .18, both=True)
    for sd in (-1, 1):
        for i in range(N + 1): x = -W / 2 + i * bw; m.box(x, .9, sd * D / 2, .42, 4.8, .42, '#5a3a26', glow=.10); (not far) and m.box(x, .9, sd * (D / 2 + 2.1), .3, 4.4, .3, '#5a3a26', glow=.10)
        for i in range(N): x = -W / 2 + i * bw; bay(m, x + .3, x + bw - .3, 1.0, 4.4, sd * (D / 2 - .05), far, '#4a2e1e', glow=.86 if (i * 7) % 5 else .5, back_=sd > 0); m.box(x + bw / 2, 4.5, sd * D / 2, bw, 1.0, .2, '#e4d8be', glow=.22)
        m.box(0, 5.4, sd * D / 2, W + .6, .4, .5, '#5a3a26', glow=.12); m.box(0, 5.2, sd * (D / 2 + 2.1), W + 4.6, .3, .3, '#5a3a26', glow=.14)
        if not far: [lantern(m, -W / 2 + (i + .5) * bw, 4.3, sd * (D / 2 + 2.1), .24, LAMP, far, 1.4) for i in range(0, N, 2)]
    hips(m, W, D, 5.8, 3.4, 6.6, far, '#454d56', 1.0, W * .86); m.box(0, .3, -D / 2 - 4.2, 16, .5, 2.6, '#b0a898', glow=.06); m.box(0, -.2, -D / 2 - 5.4, 18, .55, 2.4, '#b0a898', glow=.06); return m


# ---- the pagoda at the end of the lane: dark timber and white plaster, gold light under five roofs
def recolour(fn, **k):
    def f(far):
        old = {n: getattr(ot, n) for n in k}; [setattr(ot, n, v) for n, v in k.items()]
        try: return fn(far)
        finally: [setattr(ot, n, v) for n, v in old.items()]
    return f
def yasaka(far):
    m = ot.pagoda.__wrapped__(far) if hasattr(ot.pagoda, '__wrapped__') else ot.EXTRA['ot_pagoda'](far); dark = rgb('#5f3b26')
    for i, c in enumerate(m.C):      # its reds become timber
        c = np.asarray(c, float); (c[0] > 105 and c[1] < c[0] * .48 and c[2] < c[0] * .42) and m.C.__setitem__(i, np.clip(dark * (.75 + .5 * (c[0] - 105) / 110), 0, 255))
    return m
thing('ya_pagoda', 0, 0, 3600, glow=[46, '#ffb878', 1.1])(recolour(yasaka, GOLD='#ffcb78'))


# ---- the great torii over the avenue, and the shrine that closes it
@thing('he_torii', 0, 0, 3000, glow=[30, '#ffae78', .8, 4])
def hetorii(far):
    m = V(330); n = 20 if not far else 9; X = 10.8
    for s in (-1, 1): m.lathe(s * X, -1.5, 0, [(2.5, 0), (2.5, 2.4), (2.1, 2.7)], n, '#2a2725', .03); m.lathe(s * X, 1.1, 0, [(1.72, 0), (1.62, 9), (1.5, 20.4)], n, VERM, .22); m.lathe(s * X, 17.0, 0, [(1.72, 0), (1.74, .5), (1.6, .7)], n, '#2a2725', .04)
    m.box(0, 15.4, 0, 31, 2.0, 1.5, VERM, glow=.24); m.box(0, 17.4, 0, 2.4, 3.2, 1.2, VERM, glow=.24); m.box(0, 17.6, -.7, 1.9, 2.8, .3, '#2a2725', glow=.05); m.box(0, 17.9, -.9, 1.4, 2.2, .1, '#e0b050', glow=.55)
    for a, b, h, w, c, g in ((20.6, 36, 1.4, 2.3, VERM, .24), (22.0, 38, .9, 2.7, VERM, .22), (22.9, 40, .7, 3.4, '#2f3338', .04)):      # the top beams, their ends turned up
        for s in (-1, 1):
            q = [(0, 0), (b * .32, .15), (b * .5, 1.1)]
            for (x0, u0), (x1, u1) in zip(q, q[1:]):
                P = lambda x, u, y, z: (s * x, a + u + y, z); F = [(P(x0, u0, 0, -w / 2), P(x1, u1, 0, -w / 2), P(x1, u1, h, -w / 2), P(x0, u0, h, -w / 2)), (P(x0, u0, 0, w / 2), P(x1, u1, 0, w / 2), P(x1, u1, h, w / 2), P(x0, u0, h, w / 2)), (P(x0, u0, h, -w / 2), P(x1, u1, h, -w / 2), P(x1, u1, h, w / 2), P(x0, u0, h, w / 2)), (P(x0, u0, 0, -w / 2), P(x1, u1, 0, -w / 2), P(x1, u1, 0, w / 2), P(x0, u0, 0, w / 2))]
                for k, f in enumerate(F): c_ = np.mean(f, 0); nn = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); want = np.array([(0, 0, -1), (0, 0, 1), (0, 1, 0), (0, -1, 0)][k]); f = f if nn @ want > 0 else f[::-1]; m.quad(*f, c, g * (1.5 if k == 3 else 1))
            x, u = q[-1]; m.quad((s * x, a + u, -w / 2), (s * x, a + u, w / 2), (s * x, a + u + h, w / 2), (s * x, a + u + h, -w / 2), c, g, both=True)
    return m
@thing('he_gate', 0, 0, 1600, glow=[34, '#ffb878', .9, 4])
def hegate(far):      # green tiles, white walls, red columns: a gate of two storeys, galleries, a tower at each end
    m = V(331); GRN = '#3f7a66'; m.box(0, -1.4, 0, 66, 2.6, 15, '#b8b09e', glow=.06); n = 8 if not far else 5; [m.box(0, -1.4 + .3 * (3 - i), -8.4 - .45 * i, 20 + .6 * i, .6, 1.0, '#c4bcaa', glow=.06) for i in range(4)]
    for x in np.linspace(-11, 11, 6): [post(m, x, z, .42, .4, 6.4, VERM, None, n, .2, y=1.2) for z in (-3.4, 3.4)]
    for i in range(5):
        x0 = -11 + 4.4 * i
        if i in (1, 2, 3): bay(m, x0 + .5, x0 + 3.9, 1.3, 6.4, -.6, far, VERM, '#ffcf86', .8)
        else: m.quad((x0 + 4.0, 1.2, -3.2), (x0 + .4, 1.2, -3.2), (x0 + .4, 7, -3.2), (x0 + 4.0, 7, -3.2), '#f2ead8', .3); m.box(x0 + 2.2, 2.6, -3.3, 2.2, 2.6, .1, '#3f7a52', glow=.25)
    for y in (6.7, 7.4): m.box(0, y, -3.4, 23.4, .5, .5, VERM if y < 7 else '#f2ead8', glow=.26)
    hips(m, 22.4, 7, 7.9, 2.3, 1.7, far, GRN, .6, 18, .07); m.box(0, 9.2, 0, 21, .3, 7.4, VERM, glow=.22); [m.box(0, 9.5 + .75, s * 3.7, 21, .14, .14, VERM, glow=.24) for s in (-1, 1)]
    m.quad((9.4, 9.5, -2.6), (-9.4, 9.5, -2.6), (-9.4, 13.0, -2.6), (9.4, 13.0, -2.6), '#f2ead8', .3); m.quad((-9.4, 9.5, 2.6), (9.4, 9.5, 2.6), (9.4, 13.0, 2.6), (-9.4, 13.0, 2.6), '#f2ead8', .2); [m.box(x, 9.5, -2.7, .36, 3.5, .36, VERM, glow=.24) for x in np.linspace(-9.4, 9.4, 6)]; [bay(m, x - 1.2, x + 1.2, 9.8, 12.2, -2.7, far, VERM, back_=False) for x in (-3.76, 0, 3.76)]
    hips(m, 19, 5.6, 13.2, 2.5, 4.4, far, GRN, 1.0, 13.5, .07)
    for s in (-1, 1):      # the galleries and their towers
        for i in range(5): x = s * (14.5 + 3.4 * i); [post(m, x, z, .2, .2, 3.6, VERM, None, 6, .2, y=1.2) for z in (-2, 2)]
        m.quad(*(((s * 30, 1.2, .3), (s * 12, 1.2, .3), (s * 12, 4.7, .3), (s * 30, 4.7, .3)) if s > 0 else ((s * 12, 1.2, .3), (s * 30, 1.2, .3), (s * 30, 4.7, .3), (s * 12, 4.7, .3))), '#f2ead8', .3)
        if not far: [m.box(s * (14.5 + 1.7 + 3.4 * i), 2.2, .2, 1.8, 1.6, .1, '#3f7a52', glow=.25) for i in range(5)]; [lantern(m, s * (16.2 + 3.4 * i), 3.9, -2, .2, LAMP, far) for i in range(4)]
        i0 = len(m.V); hips(m, 17, 4.4, 4.9, 1.1, 1.7, far, GRN, .2, 16, .07)
        for j in range(i0, len(m.V)): m.V[j] = np.array(m.V[j]) + (s * 21, 0, 0)
        for y, w, h in ((1.2, 6.4, 5.0), (7.6, 4.4, 2.8)):
            for z in (-w / 2, w / 2): m.quad(*(((s * 31 + w / 2, y, z), (s * 31 - w / 2, y, z), (s * 31 - w / 2, y + h, z), (s * 31 + w / 2, y + h, z)) if z < 0 else ((s * 31 - w / 2, y, z), (s * 31 + w / 2, y, z), (s * 31 + w / 2, y + h, z), (s * 31 - w / 2, y + h, z))), '#f2ead8', .28)
            for q in (-1, 1): m.quad((s * 31 + q * w / 2, y, q * -w / 2), (s * 31 + q * w / 2, y, q * w / 2), (s * 31 + q * w / 2, y + h, q * w / 2), (s * 31 + q * w / 2, y + h, q * -w / 2), '#e8dcc4', .24, both=True)
            [m.box(s * 31 + a * w / 2, y, b * w / 2, .34, h, .34, VERM, glow=.24) for a in (-1, 0, 1) for b in (-1, 1)]; bay(m, s * 31 - 1.0, s * 31 + 1.0, y + .5, y + h - .6, -w / 2 - .05, far, VERM)
            i0 = len(m.V); hips(m, w, w, y + h, 1.7, 1.5 if y < 2 else 3.0, far, GRN, .6, .4 if y > 2 else w - 1.6, .07)
            for j in range(i0, len(m.V)): m.V[j] = np.array(m.V[j]) + (s * 31, 0, 0)
    return m


# ---- the palace: a long pale wall under tiles with five white lines, a gate of cypress bark
@thing('pa_wall', 6.0, 1.2, 700)
def pawall(far):
    m = V(340); W = 6.02; m.box(0, -1.2, .5, W, 1.75, 1.0, '#a8a294', glow=.05); m.quad((W / 2, .55, .08), (-W / 2, .55, .08), (-W / 2, 3.05, .22), (W / 2, 3.05, .22), '#dcae66', .13); m.quad((-W / 2, .55, .92), (W / 2, .55, .92), (W / 2, 3.05, .78), (-W / 2, 3.05, .78), '#c99c58', .05)
    [m.quad((W / 2, y, .08 + (y - .55) * .056 - .012), (-W / 2, y, .08 + (y - .55) * .056 - .012), (-W / 2, y + .11, .08 + (y - .55) * .056 - .008), (W / 2, y + .11, .08 + (y - .55) * .056 - .008), '#f6f0e0', .22) for y in (.85, 1.3, 1.75, 2.2, 2.65)]; m.box(-W / 2 + .1, .55, .5, .2, 2.5, .86, '#6a4a31', glow=.06)
    tiles(m, W, -.62, 3.0, .5, 3.62, far); tiles(m, W, 1.62, 3.0, .5, 3.62, True); m.box(0, 3.58, .5, W, .2, .34, tint(TILE, 1.1), glow=.04); return m
@thing('pa_gate', 0, 0, 1000, glow=[22, '#ffb068', .9, 3.4])
def pagate(far):
    m = V(341); BK = '#6a5644'; m.box(0, -1.2, 0, 17, 1.7, 9, '#b0a898', glow=.06); [m.box(0, -1.2 + .22 * (2 - i), -5.0 - .5 * i, 11 + i, .75, 1.1, '#bcb4a4', glow=.06) for i in range(3)]; n = 10 if not far else 6
    for x in (-7.2, -4.0, 4.0, 7.2): [post(m, x, z, .36, .34, 5.4, '#7a5438', None, n, .16, y=.5) for z in (-2.6, 0, 2.6)]
    m.quad((3.7, .5, .3), (-3.7, .5, .3), (-3.7, 5.2, .3), (3.7, 5.2, .3), '#6a4630', .22, both=True)
    for i in range(8 if not far else 0): [m.ball(-3.3 + i * .94, y, .2, .1, '#e0b050', 6, .45) for y in (1.2, 2.4, 3.6, 4.7)]
    m.box(0, .5, .22, .16, 4.7, .12, '#e0b050', glow=.3)
    for s in (-1, 1): m.quad(*sorted_(s, 3.9, 7.2, .5, 5.2, .3), '#efe6d2', .28, both=True); [m.box(s * 5.6, y, .2, 3.2, .16, .14, '#7a5438', glow=.14) for y in (2.0, 3.6)]
    for z in (-2.6, 2.6): m.box(0, 5.4, z, 16, .55, .5, '#7a5438', glow=.2); m.box(0, 6.0, z, 15.6, .7, .3, '#efe6d2', glow=.3); (not far) and [m.box(x, 6.0, z - .2, .5, .45, .5, '#e0b050' if i % 2 else '#7a5438', glow=.35) for i, x in enumerate(np.linspace(-7.2, 7.2, 13))]
    hips(m, 15.4, 6.4, 6.8, 2.6, 4.2, far, BK, .8, 13.4); return m
def sorted_(s, a, b, y0, y1, z): x0, x1 = sorted((s * a, s * b)); return (x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)
@thing('pa_brazier', 0, 0, 500, .4, [15, '#ff9a48', 1.1, 2.4])
def brazier(far):      # a fire basket on three iron legs
    m = V(342); [m.rod((math.cos(a) * .62, 0, math.sin(a) * .62), (math.cos(a) * -.12, 1.9, math.sin(a) * -.12), .035, .03, 4, '#2a2624') for a in (0, 2.09, 4.19)]; m.lathe(0, 1.6, 0, [(.18, 0), (.42, .45), (.46, .5)], 8, '#2a2220', .25)
    for i in range(9 if not far else 4): a = i * 2.4; r = .3 * (i % 3) / 3; h = .5 + .5 * ((i * 7) % 5) / 5; m.lathe(math.cos(a) * r, 1.95, math.sin(a) * r, [(.13, 0), (.17, h * .3), (.08, h * .7), (.005, h)], 5, ['#ff8a2a', '#ffc04a', '#ffe08a'][i % 3], 1)
    [m.rod((-.35, 1.95 + .06 * i, .1 * i - .1), (.35, 2.05, .12 * i - .15), .05, .05, 4, '#4a2a18') for i in range(3)]; return m


# ---- the golden pavilion: three storeys over the water, two of them gold, a phoenix on the shingles
@thing('ki_kinkaku', 0, 0, 3600, glow=[40, '#ffcf6a', 1.15, 5])
def kinkaku(far):
    m = V(350); AU, AU2, BK, WD = '#f2b832', '#d6952a', '#5f4a3a', '#5a3a28'; m.box(0, -3.2, 0, 21, 3.6, 17, '#8d877a', glow=.07); m.box(0, .35, 0, 19.4, .22, 15.4, WD, glow=.16)
    for x in np.linspace(-9.2, 9.2, 8): [m.box(x, -3, z, .3, 3.4, .3, WD, glow=.1) for z in (-7.3,)]
    def storey(W, D, y, h, wall, col, g, nx, nz, paper, verandah, ow):
        for s in (-1, 1):
            m.quad(*(((W / 2, y, -D / 2), (-W / 2, y, -D / 2), (-W / 2, y + h, -D / 2), (W / 2, y + h, -D / 2)) if s < 0 else ((-W / 2, y, D / 2), (W / 2, y, D / 2), (W / 2, y + h, D / 2), (-W / 2, y + h, D / 2))), wall, g); m.quad((s * W / 2, y, s * -D / 2), (s * W / 2, y, s * D / 2), (s * W / 2, y + h, s * D / 2), (s * W / 2, y + h, s * -D / 2), wall, g * .9, both=True)
            for i in range(nx):
                x0, x1 = -W / 2 + W * i / nx + .22, -W / 2 + W * (i + 1) / nx - .22
                if paper(i, nx): bay(m, x0, x1, y + .35, y + h * .72, s * (D / 2 + .04), far, col, '#ffe29a', .95, 3, s > 0)
            for i in range(nx + 1): m.box(-W / 2 + W * i / nx, y, s * D / 2, .3, h, .3, col, glow=g * 1.05)
            for i in range(nz + 1): m.box(s * W / 2, y, -D / 2 + D * i / nz, .3, h, .3, col, glow=g * 1.05)
            for i in range(nz):
                if paper(i, nz): z0, z1 = -D / 2 + D * i / nz + .25, -D / 2 + D * (i + 1) / nz - .25; x = s * (W / 2 + .05); m.quad((x, y + .35, s * -abs(z0) if False else (z1 if s < 0 else z0)), (x, y + .35, z0 if s < 0 else z1), (x, y + h * .72, z0 if s < 0 else z1), (x, y + h * .72, z1 if s < 0 else z0), '#ffe29a', .95, both=True)
            for yy in (y + h * .74, y + h - .35): m.box(0, yy, s * D / 2, W, .26, .34, col, glow=g * 1.05); m.box(s * W / 2, yy, 0, .34, .26, D, col, glow=g * 1.05)
        if verandah:
            o = ow; m.box(0, y - .14, 0, W + 2 * o, .2, D + 2 * o, col, glow=g * 1.1)
            for s in (-1, 1):
                for yy in (y + .42, y + .82): m.box(0, yy, s * (D / 2 + o - .1), W + 2 * o, .1, .1, col, glow=g * 1.1); m.box(s * (W / 2 + o - .1), yy, 0, .1, .1, D + 2 * o, col, glow=g * 1.1)
                k = 12 if not far else 4; [m.box(-W / 2 - o + .1 + (W + 2 * o - .2) * i / k, y, s * (D / 2 + o - .1), .12, .86, .12, col, glow=g * 1.1) for i in range(k + 1)]; [m.box(s * (W / 2 + o - .1), y, -D / 2 - o + .1 + (D + 2 * o - .2) * i / (k - 3 if k > 6 else 3), .12, .86, .12, col, glow=g * 1.1) for i in range(k - 2 if k > 6 else 4)]
    storey(15.6, 11.6, .6, 4.0, '#efe6d0', WD, .30, 5, 4, lambda i, n: i in (1, 2, 3), False, 0); [m.box(x, .5, -7.2, .28, 4.1, .28, WD, glow=.22) for x in np.linspace(-8.6, 8.6, 6)]; m.box(0, 4.4, -7.2, 17.6, .26, .3, WD, glow=.25)
    storey(15.6, 11.6, 5.0, 3.9, AU, AU2, .52, 5, 4, lambda i, n: i in (1, 2), True, 1.5); hips(m, 15.6, 11.6, 8.8, 3.1, 1.9, far, BK, .7, 8.2, .06)
    storey(8.2, 8.2, 11.2, 3.5, AU, AU2, .58, 3, 3, lambda i, n: i == 1, True, 1.1); hips(m, 8.2, 8.2, 14.6, 2.7, 3.3, far, BK, .8, .4, .06)
    B = '#ffc83a'; m.lathe(0, 17.8, 0, [(.9, 0), (.75, .5), (.3, .7), (.22, 1.0)], 8, B, .6); m.ball(0, 19.3, .05, .38, B, 8, .8, sy=1.2); m.rod((0, 19.5, -.1), (0, 20.4, -.42), .12, .07, 5, B); m.ball(0, 20.5, -.5, .17, B, 6, .8); m.K[-20:] = [(210, 0, 40, 0)] * 20
    for s in (-1, 1):
        for i in range(4): a = .5 + i * .33; m.add([(s * .2, 19.3, .1), (s * (1.0 + .1 * i) * math.cos(a) * 1.2, 19.4 + 1.25 * math.sin(a), .2 + .12 * i), (s * .3, 19.0 - .05 * i, .4)], [(0, 0, -1)] * 3, rgb(B), [0, 1, 2, 0, 2, 1], .8)
        m.add([(s * .1, 19.2, .3), (s * .6, 20.6, 1.1), (s * .05, 20.0, .8)], [(0, 0, -1)] * 3, rgb(B), [0, 1, 2, 0, 2, 1], .8)
    # the little fishing deck to the west, its own small roof
    m.box(-11.4, .35, 0, 4.4, .2, 4.0, WD, glow=.15); [m.box(-11.4 + a * 1.9, -3, b * 1.7, .24, 6.2, .24, WD, glow=.16) for a in (-1, 1) for b in (-1, 1)]; i0 = len(m.V); hips(m, 3.9, 3.6, 3.2, .9, 1.5, far, BK, .3, 1.4, .05)
    for j in range(i0, len(m.V)): m.V[j] = np.array(m.V[j]) + (-11.4, 0, 0)
    return m


# ---- the temple gate of dark cypress, up its steps
@thing('ni_gate', 0, 0, 1200, glow=[30, '#ffb878', .9, 4])
def nigate(far):
    m = V(360); W1 = '#6a4830'; n = 10 if not far else 6; m.box(0, -1.4, 0, 25, 3.0, 12, '#a8a192', glow=.06); [m.box(0, -1.4, -6.4 - .5 * i, 15 + .4 * i, 3.0 - .34 * (i + 1), .55, '#b4ac9c', glow=.06) for i in range(8)]
    for x in np.linspace(-9.6, 9.6, 6): [post(m, x, z, .44, .42, 6.4, W1, None, n, .16, y=1.6) for z in ((-3.4, 0, 3.4) if not far else (-3.4, 3.4))]
    for i in (0, 4): x0 = -9.6 + 3.84 * i; [m.quad((x0 + 3.5, 1.7, z), (x0 + .34, 1.7, z), (x0 + .34, 7.0, z), (x0 + 3.5, 7.0, z), '#e8dcc4', .24, both=True) for z in (-1.2, 3.3)]; (not far) and [m.box(x, 1.7, -3.3, .1, 4.4, .1, W1, glow=.16) for x in np.linspace(x0 + .5, x0 + 3.4, 9)]; statue(m, x0 + 1.92, 1.7, -2.0, far)
    for i in (1, 2, 3): x0 = -9.6 + 3.84 * i; m.quad((x0 + 3.5, 1.7, .2), (x0 + .34, 1.7, .2), (x0 + .34, 6.6, .2), (x0 + 3.5, 6.6, .2), '#ffb868', .5, both=True)
    m.box(0, 7.3, -3.4, 20.8, .5, .6, W1, glow=.2); m.box(0, 7.3, 3.4, 20.8, .5, .6, W1, glow=.14); m.box(0, 7.8, 0, 20.4, .8, 7.6, '#e8dcc4', glow=.26); m.box(0, 8.5, 0, 23.6, .3, 10.6, W1, glow=.2)
    for s in (-1, 1): [m.box(0, y, s * 5.1, 23.4, .14, .14, W1, glow=.2) for y in (9.1, 9.5)]; [m.box(x, 8.8, s * 5.1, .16, .8, .16, W1, glow=.2) for x in np.linspace(-11.6, 11.6, 17 if not far else 6)]
    for s in (-1, 1): m.quad(*(((9.2, 8.8, -3), (-9.2, 8.8, -3), (-9.2, 12.6, -3), (9.2, 12.6, -3)) if s < 0 else ((-9.2, 8.8, 3), (9.2, 8.8, 3), (9.2, 12.6, 3), (-9.2, 12.6, 3))), '#e8dcc4', .26); m.quad((s * 9.2, 8.8, -3 * s), (s * 9.2, 8.8, 3 * s), (s * 9.2, 12.6, 3 * s), (s * 9.2, 12.6, -3 * s), '#dcd0b6', .2, both=True); [m.box(x, 8.8, s * 3.05, .36, 3.8, .36, W1, glow=.18) for x in np.linspace(-9.2, 9.2, 6)]; [bay(m, x - 1.3, x + 1.3, 9.1, 11.6, s * 3.08, far, W1, back_=s > 0) for x in (-3.68, 0, 3.68)]
    hips(m, 18.6, 6.4, 12.9, 3.4, 5.4, far, '#454d56', 1.2, 14.2); [lantern(m, x, 6.0, -3.6, .5, '#ffdca0', far, 1.3) for x in (-3.84, 0, 3.84)]; return m
def statue(m, x, y, z, far):      # a guardian, only a shape in the lamplight
    c = '#a8402a'; m.box(x, y, z, 1.6, .5, 1.2, '#4a3a2e', glow=.1); m.lathe(x, y + .5, z, [(.55, 0), (.5, 1.1), (.72, 1.9), (.6, 2.5), (.25, 2.8)], 8, c, .2); m.ball(x, y + 3.6, z, .36, c, 8, .22); m.rod((x + .5, y + 2.7, z), (x + 1.1, y + 3.9, z - .2), .18, .12, 6, c); m.rod((x - .5, y + 2.7, z), (x - .95, y + 1.7, z - .4), .18, .12, 6, c)
