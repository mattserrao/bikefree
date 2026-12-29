"""What closes the Strip into a canyon: podiums shoulder to shoulder behind the crowd, hotel giants behind them, footbridges over the road, cars at the doors, the standing rocket. All invented. [lasvegas second round, 28 Dec 2026]"""
import math
import numpy as np
from .forms import *
from .resorts import doors, _bar
SCREENS = {}      # a model's picture walls: (x of the middle, foot, z, w, h, show, colour, colour 2, the lap from which it shows the rider or None)
PI = math.pi
SCREENS['cn_screen'] = [(0, 6.6, -.75, 22.6, 12.8, 'road', HOT, BLUE, None)]
PEARL, SAND, ROSE, TEAL, NIGHT, PLUM, COPPER = '#e6dccd', '#d9b48c', '#c98a86', '#4f8f92', '#2f3a62', '#5a3560', '#a8603c'


def soffit(m, x0, x1, z0, z1, y, col, far, rows=3, face=AMBER, thick=1.3, gap=1.2):
    """a deep canopy: a bright underside with rows of running bulbs, a lit edge"""
    m.box((x0 + x1) / 2, y, (z0 + z1) / 2, x1 - x0, thick, z1 - z0, col); m.quad((x0 + .2, y - .02, z0 + .2), (x1 - .2, y - .02, z0 + .2), (x1 - .2, y - .02, z1), (x0 + .2, y - .02, z1), '#ffd796', .92)
    for i in range(rows): z = z0 + .7 + (z1 - z0 - 1.2) * i / max(1, rows); m.bulbs([(x0 + .5, y - .10, z), (x1 - .5, y - .10, z)], '#fff0c0', gap, .15, RUN, i * .25, .10)
    for h in (.22, thick - .2): m.tube([(x0, y + h, z1), (x0, y + h, z0 - .06), (x1, y + h, z0 - .06), (x1, y + h, z1)], face, .10, STILL)
    m.bulbs([(x0, y + thick / 2, z0 - .08), (x1, y + thick / 2, z0 - .08)], '#fff0c8', .75, .16, RUN, 0, .12)


def shops(m, x0, x1, y, h, z, far, cols):
    """shop windows with lit goods behind them"""
    n = max(2, round((x1 - x0) / 4.6)); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + w * i; c = cols[i % len(cols)]; m.F(a + .3, a + w - .3, y + .5, y + h - .5, z - .04, tint(c, .8), .70); m.F(a + .3, a + w - .3, y + h * .62, y + h - .5, z - .06, tint(c, 1.15), .82); m.box(a, y, z - .1, .5, h, .5, '#e8d8c0')
        if not far:
            for k in range(3): q = a + w * (.25 + .25 * k); hh = .8 + 1.1 * m.R.random(); b = ('#e8506c', '#3f9aa8', '#f0b84a', '#8c5cc0')[int(m.R.integers(4))]; m.box(q, y + .5, z - .10, w * .20, hh * .62, .12, b); m.box(q, y + .5, z - .14, w * .035, hh * .62, .12, '#fff4e0', .3); m.box(q, y + .5 + hh * .30, z - .14, w * .20, .09, .12, '#fff4e0', .3)      # (parcels with ribbons)
    m.box((x0 + x1) / 2, y, z - .1, x1 - x0, .5, .4, '#8a7460')


def body(m, W, H, D, col, far, up=1.0):
    m.grad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), tint(col, 1.12), col, 0, up)
    for s in (-1, 1): x = s * W / 2; q = ((x, 0, D), (x, 0, 0), (x, H, 0), (x, H, D)); m.grad(*(q if s > 0 else (q[1], q[0], q[3], q[2])), tint(col, 1.0), tint(col, .8), 0, .6 * up)
    for s in (-1, 1):      # (the end walls are seen wherever a neighbour is lower: rooms, a hoop of light)
        x = s * (W / 2 + .06); m.windows(1.6, D - 1.6, 6.2, H - 1.4, x, 3.6 * (2 if far else 1), 3.5, .55, side=s); m.tube([(x + s * .1, 5.4, .3), (x + s * .1, H - .4, .3), (x + s * .1, H - .4, D - .4)], (AMBER, HOT, AQUA, GOLD)[int(W * 7 + H) % 4], .12, WAVE, 0, .03)
    m.quad((W / 2, H, 0), (-W / 2, H, 0), (-W / 2, H, D), (W / 2, H, D), '#4c444c'); m.quad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), tint(col, .6))


def pod(name, W, H, D=20, reach=1500):
    def f(fn):
        @thing(name, W, D, reach)
        def g(far): m = M(sum(map(ord, name))); fn(m, far, W, H, D); return m
        return fn
    return f


def _porte(m, far, W, H, D, L1, L2, L3, col, gold, c1):
    """a hotel's grand door: a canopy one drives under, gold columns, a marquee in three storeys above it"""
    body(m, W, H, D, col, far); doors(m, 0, 21, far, 0, 5.4); soffit(m, -11.8, 11.8, -7.4, 0, 6.0, gold, far, 4, GOLD)
    for x in (-10.4, -3.6, 3.6, 10.4): m.lathe(x, 0, -6.4, [(.75, 0), (.75, .5), (.46, .8), (.46, 5.2), (.8, 6.0)], 6 if far else 12, '#e0b060', .10, .7)
    for j, (t, y, h, w, c) in enumerate(((L1, 13.6, 1.9, 21, c1), (L2, 11.2, 1.25, 20, AMBER), (L3, 9.0, 1.15, 19, AQUA))): m.box(0, y - .45, -.5 - .35 * (2 - j), w + 1.6, h + .9, .7 + .7 * (2 - j), '#2a1230'); m.F(-w / 2 - .6, w / 2 + .6, y - .3, y + h + .3, -.9 - .7 * (2 - j), '#fff0d4' if j else '#4a1848', .75 if j else .3); m.word(t, 0, y, -.96 - .7 * (2 - j), h, '#7a1f4c' if j else '#ffe0ec', 'black', None if j else HOT, STILL, pw=.5 if j else .85, wide=w - 1); z = -.98 - .7 * (2 - j); m.bulbs([(-w / 2 - .7, y - .35, z), (w / 2 + .7, y - .35, z), (w / 2 + .7, y + h + .35, z), (-w / 2 - .7, y + h + .35, z)], '#ffe6b4', .62, .13, RUN, j * .3, .13, close=True)
    m.box(0, H, .3, W + .4, .8, .8, '#e0b060', .1)
for _k, _a in enumerate((('THE MOON SHOW', 'TONIGHT AT EIGHT', 'MUSIC AND MAGIC', PLUM, '#c89a54', HOT), ('GRAND CASINO', 'OPEN ALL NIGHT', 'SEVEN KITCHENS', '#1f4a44', '#c89a54', GOLD), ('LUCKY STAR', 'CASINO AND DANCING', 'ROOF GARDEN OPEN', '#263a70', '#c0a878', AQUA), ('THE HIGH WIRE', 'TWICE NIGHTLY', 'CASINO UPSTAIRS', '#6c2c24', '#d0a868', AMBER), ('SILK AND STARS', 'A SHOW ON WATER', 'POOL OPEN LATE', '#1c5058', '#c8b080', PINK))): pod(f'cn_porte{_k}', 25, 17)(lambda m, far, W, H, D, a=_a: _porte(m, far, W, H, D, *a))


@pod('cn_arcade', 24, 14)
def _arcade(m, far, W, H, D):
    """three tall arches of shops under a garden terrace strung with lights"""
    body(m, W, H - 3.4, D, SAND, far); shops(m, -11.2, 11.2, 0, 5.6, .0, far, ['#ffb06a', '#ff9ab4', '#9fe6dc'])
    for i, x in enumerate((-7.6, 0, 7.6)):
        P = [(x - 3.2, 5.9)] + [(a, b) for a, b, _ in arc(x, 7.0, 3.2, PI, 0, 6 if far else 14, 0)] + [(x + 3.2, 5.9)]; m.poly(P, -.05, ('#ffd08c', '#ffb8c4', '#b8f0e4')[i], .55); m.tube([(a, b, -.14) for a, b in P[1:-1]], (AMBER, HOT, AQUA)[i], .13, WAVE, i * .3, .03); m.bulbs([(x + (a - x) * 1.09, 7 + (b - 7) * 1.09, -.16) for a, b in P[1:-1]], '#fff0c8', .7, .12, RUN, i * .2)
    y = H - 3.4; m.box(0, y, -.5, W, .5, 1.4, PEARL); [m.box(x, y + .5, -1.0, .1, 1.0, .1, PEARL) for x in np.linspace(-W / 2 + .3, W / 2 - .3, 6 if far else 17)]; m.box(0, y + 1.5, -1.0, W, .12, .14, PEARL)
    for x in np.linspace(-10, 10, 5): m.lathe(x, y + .4, 1.4, [(.9, 0), (1.3, .7), (1.0, 1.5), (.2, 2.3)], 5 if far else 8, '#4f8a48', .16)
    for i, x in enumerate((-6, 1, 7)): m.lathe(x, y + .4, 4.2, [(.06, 0), (.06, 2.6)], 4, '#d8c8b0'); m.lathe(x, y + 2.5, 4.2, [(1.9, 0), (.06, 1.0)], 6 if far else 10, ('#ff8a5c', '#ffd070', '#ff8ab0')[i], .5)
    for z in (-.6, 3): m.bulbs([(-W / 2, y + 4.4, z)] + [(x, y + 3.4 + .9 * abs(math.sin(x * .39)), z) for x in np.linspace(-11, 11, 13)] + [(W / 2, y + 4.4, z)], '#ffe0a0', .8, .13, GLIMMER)
    [m.lathe(s * (W / 2 - .1), y, -.6, [(.08, 0), (.06, 4.6)], 4, '#d8c8b0') for s in (-1, 1)]


@pod('cn_screen', 25, 21)
def _screen(m, far, W, H, D):
    """a picture wall over a row of shops"""
    body(m, W, H, D, NIGHT, far, .7); shops(m, -11.8, 11.8, 0, 4.4, 0, far, ['#a8d8ff', '#ffc890', '#ffa8c8']); soffit(m, -12.2, 12.2, -2.6, 0, 4.7, '#4a5684', far, 2, AQUA, .9)
    m.box(0, 6.2, -.3, 23.6, 13.7, .7, '#14141c'); m.tube([(-11.9, 6.1, -.8), (11.9, 6.1, -.8), (11.9, 20.0, -.8), (-11.9, 20.0, -.8)], AQUA, .16, STILL, close=True)


def _theatre(m, far, W, H, D, name, act, col, fins):
    """a picture palace: a rounded marquee over the pavement, a fan of coloured fins rising behind it"""
    body(m, W, 14, D, col, far); doors(m, 0, 15, far, 0, 4.6); [shops(m, s * 9.9 - 2.4, s * 9.9 + 2.4, 0, 4.6, 0, far, ['#ffd49a']) for s in (-1, 1)]
    n = 5 if far else 12; P = [(6.2 * 1.6 * math.cos(t), 6.4 * math.sin(t)) for t in np.linspace(PI, 0, n + 1)]
    for (a, b), (c, d) in zip(P, P[1:]): m.quad((c, 5.2, -d), (a, 5.2, -b), (a, 8.4, -b), (c, 8.4, -d), '#fff2dc', .72, both=True); m.add([(0, 5.18, 0), (a, 5.18, -b), (c, 5.18, -d)], [(0, -1, 0)] * 3, rgb('#ffd796'), [0, 1, 2, 0, 2, 1], .92); m.add([(0, 8.42, 0), (a, 8.42, -b), (c, 8.42, -d)], [(0, 1, 0)] * 3, rgb('#a8603c'), [0, 1, 2, 0, 2, 1])
    for y, c in ((5.1, RED), (8.5, GOLD)): m.tube([(a * 1.01, y, -b - .08) for a, b in P], c, .13, STILL); m.bulbs([(a * 1.015, y + (.4 if y < 6 else -.4), -b - .12) for a, b in P], '#ffe6b4', .6, .14, RUN, y * .1, .13)
    m.word(act, 0, 6.7, -6.5, 1.15, '#8a1f30', 'black', None, pw=.5, wide=9.5); m.word('LIVE ON STAGE', 0, 5.6, -6.5, .75, '#40304c', 'round', None, pw=.5, wide=8.5)
    for i, t in enumerate(np.linspace(-.62, .62, 9)): x, h = 11.4 * math.sin(t), 22.5 - 9 * abs(t) ** 1.5; _bar(m, (x * .55, 8.4, -.3), (x, h, -.3), .9, fins[i % 3], .30); m.tube([(x * .55, 8.6, -.9), (x, h, -.9)], (RED, AMBER, GOLD)[i % 3], .15, FILL, abs(i - 4) / 5, .01)
    m.word(name, 0, 11.6, -1.3, 3.0, '#fff0d8', 'black', RED, STILL, pw=.9, wide=15)
for _k, _a in enumerate((('ORPHEA', 'SILVER SPUR', COPPER, ('#d8483c', '#f0a040', '#f0d060')), ('PALOMA', 'SEVEN SISTERS', '#3c5a86', ('#48b8c8', '#f0e0b0', '#e8609c')), ('GRANADA', 'THE BIG PARADE', '#7a3458', ('#f0a040', '#e85a7c', '#8c5cc0')), ('CORONET', 'MIDNIGHT CIRCUS', '#2c5a54', ('#58c8a0', '#f0e0a0', '#e8885c')), ('RIALTO', 'TWO PIANOS', '#8c2c3c', ('#f0d8a0', '#e8a040', '#d84858')), ('AVALON', 'THE BIRD MEN', '#34407c', ('#7a9cf0', '#e8e8ff', '#b070e0')), ('TIVOLI', 'A HUNDRED HORNS', '#1f5a6c', ('#40c0d0', '#f0c860', '#f07850')), ('ELDORA', 'TAP TAP TAP', '#7c4a20', ('#f0b840', '#f8e0a0', '#d86030')), ('MIRAGO', 'THE GLASS LADY', '#5c2458', ('#e070c0', '#f0d0e8', '#7050d0')))): pod(f'cn_theatre{_k}', 25, 23)(lambda m, far, W, H, D, a=_a: _theatre(m, far, W, H, D, *a))


@pod('cn_garden', 26, 18)
def _garden(m, far, W, H, D):
    """terraces with palms and a fall of water, lit from under it"""
    for k, (y0, y1, z) in enumerate(((0, 6.5, 0), (6.5, 12, 4.5), (12, 17, 9))):
        m.grad((W / 2, y0, z), (-W / 2, y0, z), (-W / 2, y1, z), (W / 2, y1, z), tint(PEARL, 1.1), PEARL, 0, 1.0); m.quad((W / 2, y1, z), (-W / 2, y1, z), (-W / 2, y1, z + 5), (W / 2, y1, z + 5), '#6a8a54'); m.box(0, y1, z, W, .5, .5, '#fff4e0', .1); m.tube([(-W / 2, y1 - .25, z - .1), (W / 2, y1 - .25, z - .1)], (AMBER, HOT, GOLD)[k], .12, WAVE, k * .3)
        for s in (-1, 1): x = s * W / 2; q = ((x, y0, D), (x, y0, z), (x, y1, z), (x, y1, D)); m.quad(*(q if s > 0 else (q[1], q[0], q[3], q[2])), tint(PEARL, .8))
        for x in np.linspace(-11, 11, 7): m.lathe(x, y1 + .3, z + 1.6, [(1.0, 0), (1.5, .8), (1.0, 1.7), (.2, 2.2)], 5 if far else 8, ('#4a8a4c', '#5a9450')[int(x) % 2], .22)
        if k < 2: m.F(-3.4, 3.4, y0 + .2, y1 + .4, z - .12, '#bff0ff', .55); [m.tube([(x, y1 + .4, z - .2), (x, y0 + .3, z - .25)], '#d8f6ff', .10, RUN, x * .13, -.12, .8) for x in np.linspace(-3, 3, 7)]
    shops(m, -12.4, -4.6, 0, 4.6, 0, far, ['#ffd49a', '#ffb8a0']); shops(m, 4.6, 12.4, 0, 4.6, 0, far, ['#ffb8a0', '#ffd49a']); m.lathe(0, 0, -2.0, [(5.2, 0), (5.2, .8), (4.7, .8)], 8 if far else 20, PEARL); m.quad((4, .7, -5), (-4, .7, -5), (-4, .7, 0), (4, .7, 0), '#58d8e8', .5, .9)
    for x in (-9, 9): m.lathe(x, 6.5, 2.2, [(.34, 0), (.24, 1), (.2, 7)], 6, '#8a7258'); [m.quad((x, 13.5, 2.2), (x + 1.4 * math.cos(a) - .5 * math.sin(a), 14.2, 2.2 + 1.4 * math.sin(a) + .5 * math.cos(a)), (x + 3.6 * math.cos(a), 12.3, 2.2 + 3.6 * math.sin(a)), (x + 1.4 * math.cos(a) + .5 * math.sin(a), 14.0, 2.2 + 1.4 * math.sin(a) - .5 * math.cos(a)), '#5f8a44', .2, both=True) for a in np.linspace(0, 6.28, 8 if far else 12)[:-1]]


@pod('cn_diner', 24, 13)
def _diner(m, far, W, H, D):
    """a chrome diner with a clock of light on its roof"""
    m.box(0, 0, 9, W, 7.4, 17, '#c8d4d8', 0, .7); m.F(-11.4, 11.4, 1.2, 4.6, .42, '#ffe0a8', .85); [m.box(x, 1.2, .4, .22, 3.4, .2, '#e8eef0') for x in np.linspace(-11.4, 11.4, 6 if far else 13)]
    for y, c in ((.9, HOT), (4.9, AQUA), (5.6, HOT), (6.3, AQUA)): m.tube([(-W / 2, y, .3), (W / 2, y, .3)], c, .13, WAVE, y * .2, .02)
    m.box(0, 7.4, 9, W + 1.2, .6, 18.6, '#e8485c', .1); m.word('DINER', -4.5, 8.6, .2, 3.1, '#ffe8f0', 'swing', HOT, STILL, pw=.9); x, y = 7.6, 10.4; m.poly([(a, b) for a, b, _ in ring(x, y, 2.7, 18, 0)], .5, '#fff4e0', .7); m.tube(ring(x, y, 3.0, 24, .4), AQUA, .16, close=True); m.tube([(x, y, .3), (x, y + 1.9, .3)], '#40202c', .12, STILL, 0, 0, .1); m.tube([(x, y, .3), (x - 1.2, y + .5, .3)], '#40202c', .14, STILL, 0, 0, .1); [m.lathe(q, 0, -1.6, [(.4, 0), (.08, .1), (.08, .8), (.42, .85), (.42, 1.0)], 6 if far else 10, '#e8485c') for q in np.linspace(-9, 9, 7)]


# ---- the giants behind them
def wall(m, P0, P1, h, col, glass, far, y0=0, floor=3.4, lit=.34, band=1):
    """one straight face of a hotel tower from P0 to P1 (x, z; the outside on the right hand going along): bands of dark glass between pale floors, some rooms lit, flooded with light from its foot"""
    a, b = np.array(P0, float), np.array(P1, float); L = float(np.hypot(*(b - a))); u = (b - a) / L; n = np.array((u[1], -u[0])); pt = lambda s, y, o=0: (a[0] + u[0] * s + n[0] * o, y, a[1] + u[1] * s + n[1] * o)
    def q(s0, s1, ya, yb, o, c, g=0, gl=0): m.quad(pt(s1, ya, o), pt(s0, ya, o), pt(s0, yb, o), pt(s1, yb, o), c, g, gl) if np.dot(n, (0, -1)) >= -2 else None
    m.grad(pt(L, y0), pt(0, y0), pt(0, h), pt(L, h), tint(col, 1.15), col, 0, .95); step = floor * (2 if far else 1); N = int((h - y0 - 7) / step)
    for j in range(N):
        y = y0 + 6 + step * j; q(.7, L - .7, y, y + step * .56, .10, glass, 0, .8); s = .7 + 5 * m.R.random()
        while s < L - 3:
            w = float(m.R.choice([2.2, 2.2, 4.4, 6.6]))
            if m.R.random() < lit: q(s, min(L - .8, s + w - .3), y + .1, y + step * .50, .16, WARM[int(m.R.integers(4))], .34 + .5 * m.R.random())
            s += w + (0 if m.R.random() < .3 else 2.2 * (2 if far else 1))
    return pt


def crown(m, text, x, y, z, high, col, edge, wide, font='black'): m.word(text, x, y, z, high, col, font, edge, STILL, pw=.95, wide=wide)


def wings(m, far, name, col, glass, end, edge, edge2, ink):
    """a tower with three curving wings that meet in the middle"""
    H = 118
    for k, a0 in enumerate((PI + .52, -.52, PI / 2)):
        n = 3 if far else 5; r0, r1 = 9, 57; bend = (.34, -.34, 0)[k]; C = [(r * math.cos(a0 + bend * ((r - r0) / (r1 - r0)) ** 1.6), 30 + r * math.sin(a0 + bend * ((r - r0) / (r1 - r0)) ** 1.6)) for r in np.linspace(r0, r1, n + 1)]; w = 8.5; T = [np.subtract(C[min(n, i + 1)], C[max(0, i - 1)]) for i in range(n + 1)]; T = [t / np.hypot(*t) for t in T]; R_ = [(c[0] - t[1] * w, c[1] + t[0] * w) for c, t in zip(C, T)]; L_ = [(c[0] + t[1] * w, c[1] - t[0] * w) for c, t in zip(C, T)]
        for i in range(n): wall(m, L_[i], L_[i + 1], H, col, glass, far); wall(m, R_[i + 1], R_[i], H, col, glass, far); m.quad((*R_[i], 0)[:1] + (H,) + (R_[i][1],), (R_[i + 1][0], H, R_[i + 1][1]), (L_[i + 1][0], H, L_[i + 1][1]), (L_[i][0], H, L_[i][1]), '#54505a', both=True)
        wall(m, L_[n], R_[n], H + 3, end, glass, far, lit=.3)
        for Q in (L_, R_): m.tube([(x, H + .6, z) for x, z in Q], edge, .34, STILL)
        for p in (L_[n], R_[n]): m.tube([(p[0], 4, p[1]), (p[0], H + 3, p[1])], edge2, .26, WAVE, k * .3, .008)
    m.lathe(0, 0, 30, [(12, 0), (12, H + 6), (8, H + 13), (.5, H + 16)], 8 if far else 18, tint(end, .9), .16); m.tube([(12.2 * math.cos(a), H + 6, 30 + 12.2 * math.sin(a)) for a in np.linspace(0, 6.283, 25)], HOT, .3, RUN, 0, .013); m.flood(.62, 34); crown(m, name, 0, H - 4, 16.6, 8.0, ink, edge2, 30)


def curve(m, far, name, col, glass, edge, ink, font):
    """a long tower bent like a drawn bow, its hollow side to the road, a bright edge all round it"""
    H, R0, D = 104, 118, 15; n = 5 if far else 9; A = np.linspace(-.52, .52, n + 1); hi = lambda a: H - 16 * (a / .52) ** 2; F = [(R0 * math.sin(a), 26 - R0 * (1 - math.cos(a)) * 1.0) for a in A]; B = [((R0 + D) * math.sin(a) * .99, 26 + D - R0 * (1 - math.cos(a))) for a in A]
    for i in range(n): h = (hi(A[i]) + hi(A[i + 1])) / 2; wall(m, F[i], F[i + 1], h, col, glass, far); wall(m, B[i + 1], B[i], h, tint(col, .8), glass, True, lit=.12); m.quad((F[i][0], h, F[i][1]), (F[i + 1][0], h, F[i + 1][1]), (B[i + 1][0], h, B[i + 1][1]), (B[i][0], h, B[i][1]), '#54464e', both=True)
    for i in (0, n): p, q = (F[i], B[i]); wall(m, *((q, p) if i == 0 else (p, q)), hi(A[i]) + 1, tint(col, 1.1), glass, far, lit=.2); m.tube([(p[0], 3, p[1] - .4), (p[0], hi(A[i]) + 1, p[1] - .4)], edge, .3, WAVE, 0, .01)
    m.tube([(f[0], hi(a) + 1, f[1] - .5) for f, a in zip(F, A)], edge, .4, WAVE, 0, .01); m.bulbs([(f[0], hi(a) + 2.2, f[1] - .5) for f, a in zip(F, A)], '#ffe0c8', 3.2, .5, RUN, 0, .02); m.flood(.55, 30); crown(m, name, 0, H - 13, 24.6, 8.5, ink, edge, 52, font)


def steps_(m, far, name, col, glass, edge, edge2, ink):
    """a stepped tower crowned with a fan of light"""
    for k, (w, h, z, d) in enumerate(((84, 52, 0, 34), (58, 88, 3, 28), (34, 124, 6, 22))):
        y = (0, 46, 82)[k]; wall(m, (-w / 2, z), (w / 2, z), h, col, glass, far, y); [wall(m, *(((-w / 2, z + d), (-w / 2, z)) if s < 0 else ((w / 2, z), (w / 2, z + d))), h, tint(col, .9), glass, far, y, lit=.25) for s in (-1, 1)]; m.quad((w / 2, h, z), (-w / 2, h, z), (-w / 2, h, z + d), (w / 2, h, z + d), '#465058'); m.quad((-w / 2, 0, z + d), (w / 2, 0, z + d), (w / 2, h, z + d), (-w / 2, h, z + d), tint(col, .6))
        m.tube([(-w / 2, h + .4, z + d), (-w / 2, h + .4, z - .3), (w / 2, h + .4, z - .3), (w / 2, h + .4, z + d)], edge, .34, STILL); [m.tube([(s * (w / 2 - .1), y + 4, z - .3), (s * (w / 2 - .1), h, z - .3)], edge, .26, WAVE, k * .2, .01) for s in (-1, 1)]
    for i, a in enumerate(np.linspace(-1.1, 1.1, 11)): m.tube([(5 * math.sin(a), 126 + 5 * math.cos(a), 5.4), ((15 + 9 * math.cos(a)) * math.sin(a), 126 + (15 + 9 * math.cos(a)) * math.cos(a), 5.4)], (edge, edge2)[i % 2], .42, FILL, abs(i - 5) / 6, .006)
    m.flood(.5, 26); crown(m, name, 0, 106, 5.4, 7.6, ink, edge, 29)
def giant(asset, W, D, fn, *a):
    @thing(asset, W, D, 4200 if W > 60 else 1400)
    def f(far): m = M(sum(map(ord, asset))); fn(m, far, *a); return m
giant('cn_wings1', 118, 62, wings, 'ALTAIR', PEARL, '#2c3448', '#d8b888', GOLD, AMBER, '#fff2d8'); giant('cn_wings2', 118, 62, wings, 'NOVA', '#8c90b8', '#20243c', '#6c70a8', VIOLET, PINK, '#f0e4ff')
giant('cn_curve1', 124, 44, curve, 'SERENATA', ROSE, '#4a2c40', HOT, '#ffe4ec', 'swing'); giant('cn_curve2', 124, 44, curve, 'VALENTE', '#c8a878', '#33281e', GOLD, '#fff0d0', 'black')
giant('cn_steps1', 84, 34, steps_, 'MIRADA', '#6fa8a8', '#1c3c48', AQUA, GOLD, '#e4fffa'); giant('cn_steps2', 84, 34, steps_, 'CORAL', '#d08c78', '#4a2430', RED, GOLD, '#ffeade')


@thing('cn_rocket', 30, 30, 4200)
def rocket_(far):
    """the Comet's rocket, as tall as a hotel, ready beside its tower; on the last lap it lets off steam"""
    m = M(304); s = 8 if far else 22; C, K = '#f4ece0', '#e0503c'; m.lathe(0, 0, 0, [(13, 0), (13, 2.2), (9, 2.6)], s, '#8a8a94')
    m.lathe(0, 12, 0, [(3.0, 0), (5.4, 5), (6.6, 14), (7.0, 28), (6.6, 44), (5.2, 58), (3.0, 70), (1.2, 77), (.05, 81)], s, C, .08, .45); [m.lathe(0, y, 0, [(r, 0), (r2, h)], s, K, .16) for y, r, r2, h in ((28, 6.92, 7.02, 3.0), (58, 6.45, 6.2, 2.4), (76, 4.55, 3.95, 3.0))]; m.lathe(0, 9.4, 0, [(3.6, 0), (2.4, 2.8)], s, '#6a6a74')
    for i in range(3):
        a = 2 * PI * i / 3 + .5; c, n = math.cos(a), math.sin(a); P = [(4.6, 32), (7.0, 28), (13.4, 14), (13.4, 3), (10.6, 9), (5.2, 17)]; t = np.array((-n, c)) * .55
        for k in (-1, 1): m.add([(r * c + k * t[0], y, r * n + k * t[1]) for r, y in P], [(k * -n, 0, k * c)] * 6, rgb(K), [v for q in ((0, 1, 5), (1, 2, 5), (2, 4, 5), (2, 3, 4)) for v in (*q, q[0], q[2], q[1])], .18)
        m.tube([(r * c, y, r * n) for r, y in P[1:4]], AMBER, .26, RUN, i / 3, .03)
    for y, r in ((36, 7.15), (52, 6.9)):
        for i in range(8): a = 2 * PI * i / 8 + .39; m.lathe(r * math.cos(a) * 1.0, y, r * math.sin(a), [(.01, -1.2), (1.2, 0), (.01, 1.2)], 6 if far else 10, '#ffe0a0', .9)
    for y, r, c in ((30, 7.4, AQUA), (59.4, 6.7, HOT), (78, 4.5, GOLD)): m.tube([(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, 6.283, 29)], c, .30, RUN, y * .01, .02)
    m.box(14.5, 0, 3, 5, 72, 5, '#5a5c70') if far else [_bar(m, (12 + 5 * i, 0, .5 + 5 * j), (12 + 5 * i, 72, .5 + 5 * j), .6, '#7c7e94', .05) for i in (0, 1) for j in (0, 1)]
    if not far: [(_bar(m, (12, y, .5), (17, y + 6, .5), .35, '#7c7e94', .05), _bar(m, (17, y, .5), (12, y + 6, .5), .35, '#7c7e94', .05), m.box(14.5, y, 3, 5.4, .3, 5.4, '#7c7e94')) for y in range(0, 72, 6)]
    for y in (34, 60): m.box(9.8, y, 3, 6, 1.0, 2.0, '#e0a040', .1)
    for x in (12, 17): m.bulbs([(x, 4, .1), (x, 72, .1)], '#ffb0a0', 3, .42, RUN, x * .1, .03)
    m.flood(.7, 40); m.tube([(-8.6 + .0 * y, 40, 0) for y in (0, 1)], C, .01); m.stage = 2; [m.tube([(math.cos(a) * 2.2, 9.2 - 1.6 * j, math.sin(a) * 2.2), (math.cos(a) * (3.4 + 1.5 * j), 7.4 - 1.5 * j, math.sin(a) * (3.4 + 1.5 * j))], (GOLD, AMBER)[j % 2], .5, FILL, j / 4, .06) for j in range(4) for a in np.linspace(0, 5.2, 6)]; return m


def bridge(m, far, text, c1, c2):
    """a footbridge over the whole road: a glass-sided deck on two stair towers with their moving stairs, a band of lit words along it"""
    Y, W, D = 7.3, 15.4, 5.2; m.box(0, Y - .9, 0, 2 * W, .9, D, '#d8d0dc'); m.quad((W, Y - .92, -D / 2), (-W, Y - .92, -D / 2), (-W, Y - .92, D / 2), (W, Y - .92, D / 2), '#ffe2b8', .55, both=True)
    for s in (-1, 1):
        z = s * D / 2; m.quad(*((((W, Y - 1.7, z - .06), (-W, Y - 1.7, z - .06), (-W, Y + .45, z - .06), (W, Y + .45, z - .06)) if s < 0 else ((-W, Y - 1.7, z + .06), (W, Y - 1.7, z + .06), (W, Y + .45, z + .06), (-W, Y + .45, z + .06)))), '#1a1430', .05, both=True); m.box(0, Y + 1.62, z, 2 * W, .09, .12, '#e8e4f0'); [m.box(x, Y + .4, z, .08, 1.25, .08, '#c8c0d0') for x in np.linspace(-W, W, 5 if far else 17)]
        for y, c in ((Y - 1.72, c1), (Y + .5, c2)): m.tube([(-W, y, z * 1.03), (W, y, z * 1.03)], c, .09, WAVE, 0, .02)
    m.word(text, 0, Y - 1.25, -D / 2 - .10, 1.25, '#ffe8c8', 'black', None, WAVE, pw=.95, wide=26)
    for s in (-1, 1):
        x = s * (W + 2.3); m.box(x, 0, .6, 4.2, Y + 4.6, 7.0, '#33264a', 0, .4); m.F(x - 1.8, x + 1.8, .3, Y + 4.2, -2.96, '#8ad8f0', .30, .6); m.tube([(x - 2.1, .1, -3.0), (x - 2.1, Y + 4.7, -3.0), (x + 2.1, Y + 4.7, -3.0), (x + 2.1, .1, -3.0)], VIOLET, .12)
        for k in (0, 1): _bar(m, (x - s * 1.4, .5 + k * .0, -3.02 - k * .05), (x + s * 1.4, Y - .2, -3.02 - k * .05), .5 - .3 * k, ('#1c1628', '#ffe2a0')[k], .8 * k)
        m.box(x, Y + 4.6, .6, 5.0, .5, 7.8, '#e8e4f0', .1); m.bulbs([(x - 2.5, Y + 4.85, -3.4), (x + 2.5, Y + 4.85, -3.4)], '#fff0c8', .7, .13, RUN)
    m.box(0, Y + 4.4, 0, 2 * W, .35, D + .8, '#e8e4f0', .1); m.quad((W, Y + 4.38, -D / 2), (-W, Y + 4.38, -D / 2), (-W, Y + 4.38, D / 2), (W, Y + 4.38, D / 2), '#ffd8a8', .7, both=True); m.bulbs([(-W, Y + 4.55, -D / 2 - .45), (W, Y + 4.55, -D / 2 - .45)], '#fff0c8', .9, .14, RUN, 0, .1); [m.box(x, Y, z, .22, 4.4, .22, '#c8c0d0') for x in (-10, -3.4, 3.4, 10) for z in (-D / 2, D / 2)]; return m
for _k, _a in enumerate((('YOU MADE IT TO THE STRIP', HOT, AQUA), ('LOOK UP', GOLD, VIOLET), ('WHAT A NIGHT', AQUA, GOLD), ('KEEP ON SHINING', AMBER, HOT))): giant(f'cn_bridge{_k}', 40, 8, bridge, *_a)


def car(name, L, col, roof, lamp=None, windows=3, high=1.5):
    @thing(name, 2, L, 420, 1)
    def f(far):
        """a car standing with its side to the road"""
        m = M(len(name)); H = .72; m.box(0, .34, 0, L, H, 1.86, col, .03, .6); a, b = -L * .30, L * .26; c = roof or col
        for z in (-.86, .86): m.add([(a - .55, 1.05, z), (b + .5, 1.05, z), (b, high, z * .86), (a, high, z * .86)], [(0, 0, np.sign(z))] * 4, rgb('#26303c'), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .05, .8)
        m.quad((a - .55, 1.05, .86), (a - .55, 1.05, -.86), (a, high, -.74), (a, high, .74), '#26303c', .05, .8, both=True); m.quad((b + .5, 1.05, -.86), (b + .5, 1.05, .86), (b, high, .74), (b, high, -.74), '#26303c', .05, .8, both=True); m.box((a + b) / 2, high - .03, 0, b - a + .1, .09, 1.55, c, .03, .5); [m.box(a + (b - a) * k / windows, 1.04, 0, .08, high - 1.04, 1.70, c) for k in range(windows + 1)]
        for x in (-L * .31, L * .31):
            for z in (-.9, .9): m.lathe(x, .34, z, [(.01, -.09), (.34, -.09), (.34, .09), (.01, .09)], 7 if far else 14, '#18181c', axis=(0, 0, 1)); m.lathe(x, .34, z * 1.03, [(.01, -.08), (.18, -.08), (.18, .08), (.01, .08)], 6 if far else 10, '#c8c8d0', axis=(0, 0, 1))
        for z in (-.62, .62): m.box(L / 2, .62, z, .06, .18, .34, '#fff4d8', .95); m.box(-L / 2, .66, z, .06, .16, .34, '#ff4030', .9)
        if lamp: m.box((a + b) / 2, high + .04, 0, 1.5, .62, .22, '#fff4dc', .85); m.word(lamp, (a + b) / 2, high + .13, -.13, .40, '#c82c50', 'black', None, pw=.7, wide=1.3)
        return m
car('cn_taxi', 4.7, '#f0b428', '#f4ece0', 'TAXI'); car('cn_taxi2', 4.7, '#f4efe6', '#d84880', 'TAXI'); car('cn_limo', 9.2, '#17161c', None, None, 6); car('cn_convert', 5.2, '#d83c50', '#d83c50')


@thing('cn_end', 20, 1, 1500)
def end_(far):
    """the end wall of a row: a neon palm by a pool, for whoever comes round the corner"""
    m = M(306); W, H = 19.4, 16.4; m.box(0, 0, .3, W, H, .5, '#2c1a48'); m.grad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), '#6a2c68', '#241440', 0, 1.0); m.tube([(-9.3, .5, -.1), (9.3, .5, -.1), (9.3, 16, -.1), (-9.3, 16, -.1)], HOT, .14, STILL, close=True); m.bulbs([(-8.9, .9, -.1), (8.9, .9, -.1), (8.9, 15.6, -.1), (-8.9, 15.6, -.1)], '#ffe6b4', .8, .13, RUN, 0, .1, close=True)
    for x, h, c in ((4.6, 10.6, LIME), (-1.2, 8.2, AQUA)):
        m.tube([(x + .8 * math.sin(k * 1.4), h * k, -.1) for k in np.linspace(.1, 1, 9)], AMBER, .16); top = (x + .8 * math.sin(1.4), h)
        for a in np.linspace(-.5, PI + .5, 8): m.tube([(top[0] + 3.4 * q * math.cos(a), top[1] + 1.9 * q * math.sin(a) + 1.4 * q - 2.2 * q * q, -.1) for q in np.linspace(0, 1, 7)], c, .15, WAVE, a * .1, .02)
    m.poly([(a, b) for a, b, _ in ring(-5.2, 11.6, 2.4, 20, 0)], -.05, '#ff9a50', .75); m.tube(ring(-5.2, 11.6, 2.7, 24, -.1), GOLD, .12, STILL, close=True); [m.tube([(-8 + .5 * k, 2.0 + .7 * k, -.1), (-4 + .5 * k, 2.3 + .7 * k, -.1), (0 + .5 * k, 2.0 + .7 * k, -.1), (3 + .5 * k, 2.3 + .7 * k, -.1)], BLUE, .12, WAVE, k * .3, .03) for k in range(2)]; return m


@thing('cn_welcome', 9, 2, 1300)
def welcome(far):
    """the city's own welcome sign (Betty Willis, 1959; its design was never copyrighted): the stretched diamond on two poles, seven discs, the star"""
    m = M(307); B, RD_, BL = '#f6f2e8', '#d8202c', '#2c58b0'; [m.box(x, 0, .35, .34, 11.4, .34, '#3c78c0') for x in (-2.15, 2.15)]; m.box(0, 9.3, .35, 4.6, .24, .3, '#3c78c0'); m.box(0, 0, .6, 9.4, .7, 2.6, '#c8a888'); [m.lathe(x, .7, -.2, [(.42, 0), (.6, .4), (.35, .9)], 6, '#5a8a4c', .1) for x in np.linspace(-4, 4, 7)]
    y0 = 5.7; D = [(-4.7, y0)] + [(-4.7 + 4.7 * q, y0 + 3.05 * q ** .72) for q in np.linspace(.12, 1, 8)] + [(4.7 - 4.7 * q, y0 + 3.05 * q ** .72) for q in np.linspace(1, .12, 8)][1:] + [(4.7, y0)] + [(4.7 - 4.7 * q, y0 - 3.05 * q ** .72) for q in np.linspace(.12, 1, 8)] + [(-4.7 + 4.7 * q, y0 - 3.05 * q ** .72) for q in np.linspace(1, .12, 8)][1:]
    m.poly(D, 0, B, .72); m.poly([(-x, y) for x, y in D], .5, B, .4) if False else m.poly(D, .02, B, .5); [m.quad((a[0], a[1], 0), (a[0], a[1], .5), (b[0], b[1], .5), (b[0], b[1], 0), '#e8b838', .3, both=True) for a, b in zip(D, D[1:] + D[:1])]; G = [(x * 1.035, y0 + (y - y0) * 1.05) for x, y in D]; m.tube([(x, y, -.06) for x, y in G], GOLD, .07, STILL, close=True); m.bulbs([(x * 1.02, y0 + (y - y0) * 1.03, -.10) for x, y in D], '#ffe070', .34, .10, RUN, 0, .3, close=True)
    for i, ch in enumerate('WELCOME'): x = 2.55 - .85 * i; m.poly([(a, b) for a, b, _ in ring(x, y0 + 1.95 + .0 * i, .40, 14, 0)], -.05, '#ffffff', .85); m.tube(ring(x, y0 + 1.95, .41, 18, -.07), BL, .035, STILL, close=True); m.word(ch, x, y0 + 1.68, -.09, .54, RD_, 'black', None, STILL, pw=.7)
    m.word('TO FABULOUS', 0, y0 + .72, -.08, .62, BL, 'swing', None, STILL, pw=.75, wide=4.4); m.word('LAS VEGAS', 0, y0 - .72, -.08, 1.28, RD_, 'black', RED, STILL, pw=.85, wide=7.6); m.word('NEVADA', 0, y0 - 1.65, -.08, .66, BL, 'black', None, STILL, pw=.75, wide=3.4)
    S = [(r * math.sin(a), 10.6 + r * math.cos(a)) for i in range(16) for a in (PI * i / 8,) for r in ((1.75, .52, 1.25, .52)[i % 4],)]; m.poly(S, .1, RD_, .7); m.tube([(x * 1.08, 10.6 + (y - 10.6) * 1.08, .02) for x, y in S], GOLD, .07, BREATHE, close=True); return m
