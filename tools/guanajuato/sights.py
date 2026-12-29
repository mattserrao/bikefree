"""Guanajuato's sights, larger than life: the yellow basilica over its square, the theatre with its columns and muses, the iron market hall, a pink church for the slopes, the bandstand. Fronts look along -z, the foot at y 0. [guanajuato, 28 Dec 2026]"""
from .forms import *
YEL, YEL2, REDD, STO, STO2 = '#a8702a', '#985f22', '#a8452e', '#d9c2a0', '#b89a78'


def tower(m, x, z, w, h0, tiers, far, wall=YEL, seed=0):
    """a bell tower: a plain shaft, tiers of open arches with bells, a small dome and a cross"""
    m.box(x, 0, z, w, h0, w, wall); [m.box(x + a * (w / 2 - .3), 0, z - w / 2 - .06, .6, h0, .3, STO) for a in (-1, 1)]; m.box(x, h0 - .5, z, w + .9, .6, w + .9, STO); y = h0 + .1; k = w * .86
    pane(m, x, h0 * .52, 1.3, 2.8, far, .8) if False else m.turned(lambda: (pane(m, 0, h0 * .30, 1.2, 2.6, far, .8), pane(m, 0, h0 * .64, 1.2, 2.6, far, .8)), x, z - w / 2)
    for i, th in enumerate(tiers):
        m.box(x, y, z, k * .72, th, k * .72, tint('#4a3628', 1), glow=.42)
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): m.box(x + a * k * .40, y, z + b * k * .40, k * .24, th, k * .24, wall); far or [m.lathe(x + a * k * .40 + e * k * .16, y, z + b * k * .40 - b * -1 * 0 + (-k * .15 if b < 0 else k * .15), [(.20, 0), (.17, .2), (.15, th - .3), (.22, th)], 7, STO) for e in (-1, 1)]
        for t in range(4): m.turned(lambda: arch(m, k * .54, th, k * .52, wall, far), x, z, 90 * t, y)
        if not far: m.lathe(x, y + th * .34, z, [(.62, 0), (.52, .25), (.36, .8), (.12, 1.0)], 10, '#8a6a3a', .1, .5)
        y += th; m.box(x, y, z, k + .7, .45, k + .7, STO); y += .45; [m.lathe(x + a * k * .46, y, z + b * k * .46, [(.22, 0), (.12, .2), (.26, .5), (0, 1.1)], 5 if far else 8, STO) for a in (-1, 1) for b in (-1, 1)]; k *= .78
    m.lathe(x, y, z, [(k * .56, 0), (k * .56, .5), (k * .50, 1.1), (k * .34, 1.9), (k * .13, 2.4), (.12, 3.0)], 7 if far else 14, REDD, 0, .2); m.box(x, y + 2.9, z, .14, 1.9, .14, GOLD, glow=.25); m.box(x, y + 4.0, z, .95, .14, .14, GOLD, glow=.25); return y
def arch(m, w, h, d, col, far):
    """the head of an open arch, w wide, over the middle of a side whose face is d from the middle"""
    P = [(-w / 2, h), (-w / 2, h * .62)] + [(-w / 2 * math.cos(t), h * .62 + w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, 5 if far else 9)[1:-1]] + [(w / 2, h * .62), (w / 2, h)]
    for a, b in zip(P[1:], P[2:]): m.quad((b[0], b[1], -d), (a[0], a[1], -d), (a[0], h, -d), (b[0], h, -d), col); m.quad((a[0], a[1], -d), (b[0], b[1], -d), (b[0], b[1], -d + .8), (a[0], a[1], -d + .8), tint(col, .72), .2, both=True)
def cupola(m, x, y, z, r, drum, far, col=YEL2, rib=REDD):
    n = 12 if far else 32; m.lathe(x, y, z, [(r * 1.06, 0), (r * 1.06, .5), (r, .55), (r, drum), (r * 1.1, drum + .1), (r * 1.1, drum + .6)], n, YEL); g = 8
    for i in range(g): a = i / g * 6.283 + .39; m.turned(lambda: pane(m, 0, .9, 1.5, drum - 1.9, far, .85), x + math.sin(a) * -r * 1.0, z + math.cos(a) * -r * 1.0, math.degrees(a), y)
    t = y + drum + .6; P = [(r * 1.02 * math.cos(k), r * 1.12 * math.sin(k)) for k in np.linspace(0, 1.42, 5 if far else 11)]; m.lathe(x, t, z, P, n, col, 0, .18)
    if not far:
        for i in range(16):
            a = i / 16 * 6.283; c, s = math.cos(a), math.sin(a)
            for (r0, y0), (r1, y1) in zip(P, P[1:]): w = .22; o = 1.02; m.quad((x + c * r0 * o - s * w, t + y0, z + s * r0 * o + c * w), (x + c * r0 * o + s * w, t + y0, z + s * r0 * o - c * w), (x + c * r1 * o + s * w, t + y1 + .05, z + s * r1 * o - c * w), (x + c * r1 * o - s * w, t + y1 + .05, z + s * r1 * o + c * w), rib, 0, .18, both=True)
    q = t + P[-1][1]; m.lathe(x, q - .2, z, [(r * .24, 0), (r * .24, .4), (r * .17, .5), (r * .17, 2.6), (r * .25, 2.7), (r * .2, 3.3), (.1, 4.4)], 6 if far else 12, STO, .1); m.box(x, q + 4.0, z, .16, 2.4, .16, GOLD, glow=.3); m.box(x, q + 5.4, z, 1.2, .16, .16, GOLD, glow=.3)


@thing('gs_basilica', 30, 52, 6000, glow=[34, '#ffce8a', 1.0, 6])
def basilica(far):
    m = V(701); H = 19.5; m.box(0, -8, 26, 31.5, 8.05, 53, ROUGH, 0, 0, RUB); m.box(0, 0, 28, 21, H - 1.5, 46, YEL); [m.box(s * 12.6, 0, 32, 5.4, 11.5, 36, YEL2) for s in (-1, 1)]; m.box(0, H - 1.6, 28, 22, .7, 47, STO)
    [m.quad((s * 10.6, H - .9, 5), (s * 10.6, H - .9, 51), (0, H + 1.6, 51), (0, H + 1.6, 5), '#b4583c', both=True) for s in (-1, 1)]
    for s in (-1, 1): m.box(s * 12.6, 11.5, 32, 6, .5, 36.6, STO); [m.box(s * 15.5, 0, z, 1.0, 9.5, 1.5, STO2, 0, 0, CUT) for z in (18, 26, 34, 42)]; [m.turned(lambda: pane(m, 0, 4.2, 1.5, 4, far, .85), s * 15.35, z, -90 * s) for z in (22, 30, 38, 46)]; [m.turned(lambda: pane(m, 0, 13, 1.6, 3, far, .85), s * 10.55, z, -90 * s) for z in (16, 24, 42)]
    # the front between the towers: three storeys of stone columns round a great door, a round window, a curved gable
    m.box(0, 0, 4.6, 16, H + 1, 2, YEL); m.box(0, 0, 3.4, 9.6, H - 3, .8, STO, 0, 0, CUT); P = [(8 * math.cos(t), H + 1 + 3.8 * math.sin(t) ** .8) for t in np.linspace(0, math.pi, 7 if far else 15)]; m.poly([(-8, H + 1)] + P[::-1] + [(8, H + 1)], 3.6, YEL); far or m.band(P, [(a * 1.06, b + .4) for a, b in P], 3.45, STO)
    m.box(0, 0, 3.0, 5.0, 8.4, .2, STO2, 0, 0, CUT); door(m, 0, 3.6, 7.0, far, 0, 'r', '#4a2a1a', PALE) if False else m.turned(lambda: door(m, 0, 3.6, 7.0, far, kind='r', col='#5a2f1c', frame=PALE), 0, 2.88); m.F(-1.35, 1.35, .1, 5.2, 2.80, '#ffb84a', .55)
    for y0, h, xs in ((0, 7.6, (-4.2, -3.1, 3.1, 4.2)), (8.6, 5.6, (-3.7, -2.7, 2.7, 3.7))): [m.lathe(x, y0, 2.7, [(.46, 0), (.46, .5), (.32, .6), (.30, h - .6), (.46, h - .3), (.46, h)], 6 if far else 11, PALE) for x in xs]; m.box(0, y0 + h, 3.0, 10.2 - y0 * .08, .8, 1.4, STO)
    for x in (-7.35, -5.45, 5.45, 7.35): m.box(x, .9, 3.45, .62, H - 1.6, .34, STO2 if abs(x) > 6 else STO); far or (m.box(x, H - 1.2, 3.38, .86, .5, .5, PALE), m.box(x, .2, 3.38, .86, .9, .5, STO2, 0, 0, CUT))      # [second round] relief: pilasters, cornices that throw a shadow, niches with a saint, panels of darker plaster
    for y, d, w in ((7.95, .62, 16.6), (14.55, .55, 16.4), (H + .55, .7, 16.8)): m.box(0, y, 3.55, w, .34, d + .3, PALE); far or m.box(0, y - .26, 3.6, w - .3, .24, d, STO2)
    for s in (-1, 1):
        m.F(s * 6.4 - .62, s * 6.4 + .62, 2.0, 7.0, 3.57, tint(YEL, .72)); m.F(s * 6.4 - .62, s * 6.4 + .62, 9.2, 13.6, 3.57, tint(YEL, .72))
        if not far: [(m.lathe(s * 6.4, y, 3.30, [(.40, 0), (.42, .18), (.2, .22), (.26, .6), (.22, 1.5), (.09, 1.75), (.14, 1.95), (.11, 2.2), (0, 2.28)], 9, PALE), m.lathe(s * 6.4, y + 2.75, 3.35, [(.62, 0), (.5, .22), (.0, .42)], 9, STO)) for y in (3.0, 9.9)]
    m.turned(lambda: pane(m, 0, 9.4, 2.4, 3.6, far, .9), 0, 2.95); m.lathe(0, 16.8, 3.3, [(1.35, 0), (1.35, .25), (1.0, .3), (0, .31)], 8 if far else 20, PALE, axis=(0, 0, -1)); m.lathe(0, 16.8, 3.0, [(.95, 0), (0, .02)], 8 if far else 18, '#ffc060', .85, axis=(0, 0, -1))
    if not far: [m.lathe(x, y, 2.6, [(.26, 0), (.34, .5), (.30, 1.2), (.12, 1.5), (.17, 1.7), (0, 1.95)], 8, PALE) for x, y in ((-3.65, 2.6), (3.65, 2.6), (-3.2, 10.6), (3.2, 10.6), (0, 14.4))]
    tower(m, -11.4, 5.2, 7.2, 20.0, (6.4, 5.0, 3.8), far); tower(m, 11.4, 5.2, 7.2, 20.0, (5.8, 4.4), far); cupola(m, 0, H - .4, 36, 7.4, 5.4, far)
    for i in range(7): m.box(0, -.0 + 0, -.4 - .42 * i + 2.6, 15 + .8 * i, 1.05 - .15 * i, .44, '#c9b394', 0, 0, CUT)
    m.flood(.30, 40); return m


@thing('gs_theatre', 34, 40, 4000, glow=[30, '#ffcf8e', 1.0, 5])
def theatre(far):
    m = V(702); T, T2 = '#b9b48e', '#a39c78'; m.box(0, -6, 20, 35, 6.05, 41, ROUGH, 0, 0, RUB); m.box(0, 0, 23, 33, 15.5, 34, T, 0, 0, CUT); m.box(0, 15.5, 23, 34.4, .9, 35.4, STO); m.box(0, 16.4, 26, 26, 4.5, 24, T2); m.quad((13.4, 20.9, 14), (-13.4, 20.9, 14), (-13.4, 23.4, 26), (13.4, 23.4, 26), '#8a8468'); m.quad((-13.4, 20.9, 38), (13.4, 20.9, 38), (13.4, 23.4, 26), (-13.4, 23.4, 26), '#7c765c')
    for i in range(9): m.box(0, 0, 1.6 + .5 * i - 1.6, 27, .19 * (i + 1), .52, '#cbb999', 0, 0, CUT)
    m.box(0, 0, 6.4, 29, 1.75, 4.6, '#cbb999', 0, 0, CUT); m.F(-13, 13, 1.75, 11, 5.95 + 0, '#6a2f24', .22) if False else m.box(0, 1.75, 7.6, 26, 9.6, .4, '#8a3a2c', glow=.30)
    for x in np.linspace(-13, 13, 8): m.lathe(x, 1.75, 4.9, [(.80, 0), (.80, .5), (.60, .65), (.56, 5), (.50, 8.6), (.78, 9.1), (.86, 9.6)], 8 if far else 18, STO); far or [m.lathe(x + math.cos(a) * .54, 2.5, 4.9 + math.sin(a) * .54, [(.05, 0), (.045, 7.8)], 3, tint(STO, .82)) for a in np.linspace(0, 6.283, 13)[:-1]]; m.lathe(x, 10.75, 4.9, [(.62, 0), (.74, .25)], 6 if far else 14, GOLD, .12, .5)
    for x in np.linspace(-11.1, 11.1, 7): m.turned(lambda: (pane(m, 0, 2.3, 1.7, 4.6, far, .95, frame=GOLD), pane(m, 0, 8.0, 1.5, 2.0, far, .9)), x, 7.4)
    m.box(0, 11.35, 5.4, 29, 1.0, 3.2, STO); m.box(0, 12.35, 5.6, 28.6, 1.6, 2.8, T); m.box(0, 13.95, 5.4, 29.6, .6, 3.4, STO); far or [m.box(x, 13.6, 3.9, .3, .35, .3, STO) for x in np.linspace(-14, 14, 36)]
    for x in np.linspace(-13, 13, 8):      # the muses on the cornice
        m.box(x, 14.55, 5.0, 1.0, .7, 1.0, STO); m.lathe(x, 15.25, 5.0, [(.50, 0), (.42, .5), (.30, 1.5), (.36, 2.1), (.12, 2.45), (.19, 2.6), (.19, 2.85), (0, 3.0)], 6 if far else 11, '#5a6a58', 0, .2); far or m.rod((x + .3, 17.2, 5.0), (x + (.75 if int(x) % 2 else .55), 18.1, 4.8), .09, .07, 5, '#5a6a58')
    for s in (-1, 1): m.box(s * 13.9, 0, 1.6, 1.6, 2.2, 4.4, '#cbb999', 0, 0, CUT); m.lathe(s * 13.9, 2.2, .7, [(.4, 0), (.16, .4), (.10, 3.0), (.22, 3.1)], 8, '#3a4a40'); [m.ball(s * 13.9 + e, 5.5 + (0 if e else .45), .7, .30, '#ffe6b0', 8, 1.0) for e in (-.6, 0, .6)]; [m.turned(lambda: (pane(m, 0, 3, 1.5, 3.6, far, .8), pane(m, 0, 9, 1.4, 2.6, far, .8)), s * 16.55, z, -90 * s) for z in (12, 18, 24, 30, 36)]
    m.flood(.19, 16); return m


@thing('gs_market', 62, 26, 5000, glow=[30, '#ffd6a0', 1.0, 6])
def market(far):
    m = V(703); W, D, H = 62, 24, 8.5; R_ = '#c98a5a'; m.box(0, -6, 13, W + 1, 6.05, 27, ROUGH, 0, 0, RUB); [m.box(0, 0, z, W, H, .8, R_, 0, 0, CUT) for z in (1.0, D)]; [m.box(s * (W / 2 - .4), 0, 12.5, .8, H, D - 1, R_, 0, 0, CUT) for s in (-1, 1)]
    N = 8 if far else 18; A = np.linspace(0, math.pi, N); q = [(12.5 - 12.4 * math.cos(a), H + 9.0 * math.sin(a)) for a in A]      # the great iron roof
    for (z0, y0), (z1, y1) in zip(q, q[1:]):
        g = .5 if .22 < (y0 - H) / 9 < .8 else 0; m.quad((W / 2, y0, z0), (-W / 2, y0, z0), (-W / 2, y1, z1), (W / 2, y1, z1), '#d9b070' if g else '#7f8f8a', g * 1.0, 0 if g else .2)
        far or [m.quad((x + .12, y0 + .05, z0 - .02), (x - .12, y0 + .05, z0 - .02), (x - .12, y1 + .05, z1 - .02), (x + .12, y1 + .05, z1 - .02), '#4a5a55') for x in np.linspace(-W / 2 + .2, W / 2 - .2, 22)]
    for s in (-1, 1):
        P = [(-(z - 12.5) * s, y) for z, y in q]; P = P if P[0][0] < P[-1][0] else P[::-1]; m.turned(lambda: m.poly(P, 0, '#caa468', .45), s * (W / 2 - .1), 12.5, -90 * s); far or [m.turned(lambda: m.box(e, H, -.1, .16, 9 * math.sqrt(max(0, 1 - (e / 12.4) ** 2)), .16, '#4a5a55'), s * (W / 2 - .1), 12.5, -90 * s) for e in np.linspace(-10, 10, 9)]
    for i, x in enumerate(np.linspace(-26, 26, 9)):      # arched windows along the front, the great door in the middle
        if i == 4: continue
        m.turned(lambda: window(m, 0, 1.2, 4.8, 3.6, far, 'r', .85, frame=PALE, o=.35), x, .58)
    m.box(0, 0, .5, 15, 15.5, 2.4, R_, 0, 0, CUT); m.box(0, 15.5, .5, 16, .7, 3.0, PALE); m.turned(lambda: (window(m, 0, 0, 7.2, 8.6, far, 'r', .95, frame=PALE, o=.6, sill=False),), 0, -.72)
    far or [m.box(x, 0, -.9, .16, 7.2, .1, '#3f4f4a') for x in np.linspace(-3.4, 3.4, 7)]; [m.lathe(s * 6.6, 0, -.9, [(.6, 0), (.6, .8), (.44, 1), (.40, 13), (.62, 13.6), (.62, 14.2)], 7 if far else 14, PALE) for s in (-1, 1)]
    m.box(0, 16.2, 1.4, 5.4, 5.4, 4.4, R_, 0, 0, CUT); m.box(0, 21.6, 1.4, 6.2, .5, 5.2, PALE); m.lathe(0, 19.0, -.86, [(1.75, 0), (1.75, .16), (1.45, .2), (0, .21)], 10 if far else 24, '#ffeec8', .8, axis=(0, 0, -1)); far or (m.box(0, 19.0, -1.12, .14, 1.15, .05, '#2a2018'), m.box(.4, 18.95, -1.12, .8, .14, .05, '#2a2018')); m.lathe(0, 22.1, 1.4, [(2.6, 0), (2.4, 1), (1.7, 2.2), (.7, 3.0), (.5, 3.2), (.5, 4.4), (.7, 4.6), (.05, 6.2)], 8 if far else 16, '#7f8f8a', 0, .25)
    m.flood(.19, 12); return m


@thing('gs_church', 16, 30, 5000, glow=[22, '#ffc890', 1.0, 5])
def church(far):
    """a rose-coloured church of the slopes, its front carved like lace"""
    m = V(704); C, S_ = '#c9705a', '#e2c4a2'; H = 13; m.box(0, -14, 15, 16.4, 14.05, 30.6, ROUGH, 0, 0, RUB); m.box(0, 0, 16, 13, H, 27, C); m.box(0, H, 16, 13.8, .5, 27.8, S_); m.box(0, 0, 1.5, 14, H + 1.5, 3, C); m.box(0, 0, -.1, 7.4, H + 3.4, .7, S_, 0, 0, CUT)
    P = [(-3.7, H + 3.4)] + [(3.7 * math.cos(t) * -1, H + 3.4 + 2.6 * math.sin(t)) for t in np.linspace(0, math.pi, 9)] + [(3.7, H + 3.4)]; m.poly(P, -.45, S_); m.turned(lambda: door(m, 0, 2.4, 4.8, far, kind='r', col='#4a2a1a', frame=PALE), 0, -.5); m.turned(lambda: pane(m, 0, 8, 1.6, 2.4, far, .9), 0, -.5)
    if not far: [m.lathe(x, y, -.7, [(.24, 0), (.34, .4), (.14, .9), (.34, 1.4), (.14, 1.9), (.30, 2.4)], 7, tint(S_, 1.05)) for y in (0, 2.5, 5.0, 7.6, 10.1, 12.6) for x in (-3.1, -2.2, 2.2, 3.1)]
    tower(m, -6.2, 2.4, 4.6, 14.5, (4.4, 3.2), far, C); tower(m, 6.2, 2.4, 4.6, 14.5, (3.6,), far, C); cupola(m, 0, H + .4, 21, 4.6, 3.0, far, '#c9705a', '#e8b84a'); m.flood(.19, 14); return m


@thing('gs_ermita', 9, 12, 3000, glow=[18, '#ffc890', 1.0, 4])
def ermita(far):
    """a little white chapel on the hill: a porch with a bell over it, a tiled dome, three crosses beside it"""
    m = V(707); C, S_ = '#efe4d0', '#c9705a'; m.box(0, -5, 5, 10, 5.1, 13, ROUGH, 0, 0, RUB); m.box(0, 0, 5, 7, 5.6, 10, C); m.box(0, 5.6, 5, 7.5, .35, 10.5, S_); m.box(0, 0, -.2, 5.6, 7.4, .8, C); m.box(0, 7.4, -.2, 6.0, .3, 1.0, S_)
    [m.box(s * .85, 7.7, -.2, .55, 1.9, .7, C) for s in (-1, 1)]; m.box(0, 9.6, -.2, 2.5, .3, .9, S_); m.lathe(0, 8.1, -.2, [(.42, 0), (.30, .4), (.16, .75), (0, .85)], 6 if far else 10, '#8a6a3a', 0, .4); m.box(0, 9.9, -.2, .12, 1.3, .12, IRON_); m.box(0, 10.6, -.2, .7, .12, .12, IRON_)
    m.turned(lambda: door(m, 0, 1.7, 3.2, far, kind='r', col='#4a2a1a', frame=PALE), 0, -.62); m.turned(lambda: pane(m, 0, 4.6, 1.0, 1.4, far, .95), 0, -.62); cupola(m, 0, 5.8, 7, 2.5, 1.2, far, C, '#3f7f9a')
    for x, h in ((-6.4, 3.6), (-8.0, 4.8), (-9.6, 3.6)): m.box(x, 0, .5, .24, h, .24, '#5a4030'); m.box(x, h * .72, .5, h * .5, .24, .24, '#5a4030')
    m.flood(.17, 7); return m
IRON_ = '#2a2e2c'


@thing('gs_kiosk', 7, 7, 1500, foot=1, glow=[14, '#ffd9a0', 1.0, 3.4])
def kiosk(far):
    """the bandstand in the garden: an iron roof on eight thin columns"""
    m = V(705); n = 8; m.lathe(0, 0, 0, [(3.9, 0), (3.9, .9), (3.6, 1.0), (0, 1.01)], 16, '#b89a78', 0, CUT); m.lathe(0, 4.6, 0, [(4.3, 0), (4.3, .35), (3.4, 1.0), (1.4, 1.7), (.5, 2.0), (.3, 2.9), (0, 3.4)], 16, '#3f5a50', 0, .3); m.lathe(0, 4.58, 0, [(4.2, 0), (0, .01)], 16, '#d8b070', .5, axis=(0, -1, 0))
    for i in range(n): a = i / n * 6.283 + .2; x, z = 3.5 * math.cos(a), 3.5 * math.sin(a); m.lathe(x, 1.0, z, [(.12, 0), (.07, .3), (.06, 3.3), (.16, 3.6)], 6, '#2f4a40'); m.ball(x, 4.3, z, .16, '#ffe0a0', 6, 1.0)
    if not far:
        for i in range(48): a = i / 48 * 6.283; m.box(3.6 * math.cos(a), 1.0, 3.6 * math.sin(a), .04, .85, .04, '#2f4a40') if not 1.2 < a < 1.9 else None
        m.ring(0, 1.88, 0, 3.6, .035, 32, '#2f4a40', axis=(0, 1, 0)); [figure(m, x, 1.0, z, 1.05, '#2a2624', hat='#2a2624', arms='play', hold='guitar', turn=t) for x, z, t in ((-1.3, -.6, 20), (0, -1.1, 0), (1.3, -.5, -25), (.3, .9, 10))]
    return m


@thing('gs_mina', 34, 26, 4000, foot=1)
def mina(far):
    """an old silver mine: thick stone walls with arches, a tall chimney, a wooden headframe over the shaft"""
    m = V(706); S_ = '#b08e6c'; m.box(0, -6, 12, 35, 6.05, 27, ROUGH, 0, 0, RUB)
    for x0, x1, h in ((-17, -6, 6.5), (6, 17, 8.2)):
        w = x1 - x0; n = 3; b = w / n
        for i in range(n): m.turned(lambda: arch(m, b * .62, h * .66, 0, S_, far), x0 + b * (i + .5), .6); m.box(x0 + b * (i + .5), h * .66, 1.0, b, h * .34, 1.2, S_, 0, 0, RUB)
        for i in range(n + 1): m.box(x0 + b * i, 0, 1.0, b * .38, h * .66, 1.2, S_, 0, 0, RUB)
        for i in range(5): m.box(x0 + w * (i + .5) / 5, h, 1.0, w / 5 * .98, [.9, .3, 1.3, .5, 0.1][i], 1.2, S_, 0, 0, RUB)
        m.box((x0 + x1) / 2, 0, 15, w, h * .8, .9, S_, 0, 0, RUB); [m.box(x, 0, 8, .9, h * .72, 13, S_, 0, 0, RUB) for x in (x0, x1)]
    m.box(-2.5, 0, 20, 4.0, 3.5, 4.0, S_, 0, 0, RUB); m.lathe(-2.5, 3.5, 20, [(1.7, 0), (1.15, 14.5), (1.4, 14.8), (1.4, 15.8), (1.0, 15.8)], 9 if far else 18, '#b46a4c', 0, CUT)
    W_ = '#5a4030'; T = (0, 13.5, 8)
    for x, z in ((-3, 5), (3, 5), (-3, 11), (3, 11)): m.rod((x, 0, z), (x * .28, 13.5, 8 + (z - 8) * .28), .26, .20, 5, W_)
    for y in (3.6, 7.2, 10.8): k = 1 - .72 * y / 13.5; [m.rod((-3 * k, y, 8 + e * 3 * k), (3 * k, y, 8 + e * 3 * k), .14, .14, 4, W_) for e in (-1, 1)]; [m.rod((e * 3 * k, y, 8 - 3 * k), (e * 3 * k, y, 8 + 3 * k), .14, .14, 4, W_) for e in (-1, 1)]
    m.ring(0, 14.3, 8, 1.35, .10, 10 if far else 22, '#3a3432', axis=(1, 0, 0)); [m.rod((0, 14.3, 8), (0, 14.3 + 1.3 * math.cos(a), 8 + 1.3 * math.sin(a)), .05, .05, 4, '#3a3432') for a in np.linspace(0, 6.283, 7)[:-1]]; m.rod((0, 13, 8), (0, 0, 8), .04, .04, 4, '#3a3432'); m.rod((.0, 14.6, 9.2), (-1, 1.0, 19), .04, .04, 4, '#3a3432')
    for i, x in enumerate((8.5, 11, 13.5)): m.box(x, 0, -2.2, 1.5, .25, 1.0, '#4a3a30'); m.quad((x + .8, 1.2, -2.8), (x - .8, 1.2, -2.8), (x - .6, .25, -2.7), (x + .6, .25, -2.7), '#6a5444', both=True); m.box(x, .3, -2.2, 1.5, .85, 1.0, '#6a5444'); [m.lathe(x + e, .22, -2.75, [(.22, 0), (.22, .1)], 8, '#2a2624', axis=(0, 0, -1)) for e in (-.5, .5)]
    return m
