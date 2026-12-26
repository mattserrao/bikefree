"""[cairo, 25 Dec 2026] The Nile and the green land: feluccas, the long bridge's pylons, the river wall's lamps, water wheels, mud-brick houses, pigeon towers, carts, sheaves, sugar cane, egrets."""
from .models import *
from .town_kit import CLOTH, lattice
from . import statues
K = 'river'


def hull(m, L, W, far, col='#e9e2d2', band='#2f6f8a', y=0, inner='#8a6238'):
    """a broad sailing boat along z, its bow at −z"""
    n = 7 if far else 16; T = np.linspace(0, 1, n + 1); S = []
    for t in T: b = min(1, 1.12 * math.sin(math.pi * min(1, .16 + t * .84)) ** .62) if t < 1 else .02; e = abs(t - .42) / .58; S.append((L / 2 - t * L, b, .82 + .85 * max(0, t - .4) ** 1.7 * 1.6 + .15 * (t < .12), -.45 + .75 * max(0, t - .7) * 2))
    P = lambda s, q, f: (q * W / 2 * s[1] * (.42 + .58 * f ** .55), y + s[3] + (s[2] - s[3]) * f, s[0])
    for a, b in zip(S, S[1:]):
        for q in (-1, 1):
            for f0, f1, c in ((0, .62, col), (.62, .84, band), (.84, 1, col)): A, B, C_, D_ = P(a, q, f0), P(b, q, f0), P(b, q, f1), P(a, q, f1); m.quad(*((A, B, C_, D_) if q > 0 else (B, A, D_, C_)), c, 0, .2, both=True)
        m.quad((-W / 2 * a[1] * .92, y + .42, a[0]), (W / 2 * a[1] * .92, y + .42, a[0]), (W / 2 * b[1] * .92, y + .42, b[0]), (-W / 2 * b[1] * .92, y + .42, b[0]), inner, both=True)
def sail(m, foot, peak, tack, clew, far, col='#f6efe0', belly=1.0):
    """a lateen sail: the yard from tack up to the peak, the free corner at clew, blown out to one side"""
    a, b, c = np.array(tack, float), np.array(peak, float), np.array(clew, float); n = 4 if far else 9
    at = lambda u, v: a * (1 - u) + (b * (1 - v) + c * v) * u + np.array((belly * 4 * u * (1 - u) * (.35 + v * (1 - v) * 2.2), 0, 0))
    for i in range(n):
        for j in range(n // 2 + 1): k = n // 2 + 1; q = [at(i / n, j / k), at(i / n, (j + 1) / k), at((i + 1) / n, (j + 1) / k), at((i + 1) / n, j / k)]; m.quad(*(q if i else [q[0], q[1] + (0, .001, 0), q[2], q[3]]), tint(col, .94 + .06 * ((j + i) % 2)), .10, both=True)
    m.rod(a - (b - a) * .03, b + (b - a) * .02, .10, .05, 4 if far else 7, WOOD)
def sailor(m, x, y, z, far, col, sit=False, yaw=0):
    def f(): h = .75 if sit else 1.35; m.lathe(0, 0, 0, [(.24, 0), (.20, h * .5), (.23, h * .86), (.10, h)], 5 if far else 8, col); m.ball(0, h + .16, 0, .13, '#9a6844', 5 if far else 8); m.lathe(0, h + .18, 0, [(.16, 0), (.15, .1), (.04, .15)], 5 if far else 8, '#f0eadc'); [m.rod((q * .2, h * .84, 0), (q * .24, h * .5, -.26), .055, .045, 4, col) for q in (-1, 1)]
    m.turned(f, x, z, yaw, y)
for i, (c, b, side) in enumerate((('#f7f1e4', '#2f6f8a', 1), ('#f3e6cc', '#a83a2a', -1), ('#faf6ec', '#3a7a4a', 1))):
    @thing(f'nl_felucca{i}', K, reach=2600)
    def felucca(far, b=b, c=c, side=side, i=i):
        m = V(300 + i); hull(m, 11.5, 3.5, far, band=b); m.rod((0, .4, -1.5), (0, 8.6, -1.2), .13, .09, 5 if far else 8, WOOD); sail(m, 0, (0, 17.4, 2.8), (0, 1.6, -5.0), (side * 1.6, 1.7, 4.6), far, c, side * 1.5); m.box(0, .55, 1.6, 2.5, .3, 3.4, b); [m.box(q * 1.1, .7, 1.6, .5, .35, 3.4, '#e8d4a8') for q in (-1, 1)]
        sailor(m, .3, .5, 4.4, far, '#dfe6ea'); [sailor(m, q, .85, z, far, c_, True, 90 * q) for q, z, c_ in ((-1.0, .6, '#b8482a'), (1.0, 1.9, '#2f5f7a'), (-1.0, 2.6, '#e0b050'))]; m.rod((0, .7, 5.2), (.1, 1.3, 6.2), .05, .04, 4, WOOD); return m
@thing('nl_moored', K, reach=900)
def moored(far): m = V(305); hull(m, 10.5, 3.2, far, band='#c98a2a'); m.rod((0, .4, -1.4), (0, 8.4, -1.2), .13, .09, 5, WOOD); m.rod((-.1, 3.0, -5.2), (.1, 7.2, 4.8), .34, .16, 6, '#efe4cc'); [m.rod((-.1 + .02 * j, 2.95 + .42 * j, -5.2 + j), (-.1 + .02 * j, 3.01 + .42 * j, -5.05 + j), .37, .37, 6, '#b8482a') for j in range(1, 9, 2)]; m.box(0, .55, 1.2, 2.3, .3, 3.0, '#c98a2a'); [m.rod((q * 1.1, .8, z), (q * 1.1, 2.5, z), .04, .04, 4, WOOD) for q in (-1, 1) for z in (-.2, 3.2)]; cloth(m, ((1.3, 2.5, -.4), (-1.3, 2.5, -.4), (-1.3, 2.5, 3.4), (1.3, 2.5, 3.4)), 6, 2, CLOTH[0], .1); return m
@thing('nl_house', K, reach=1300, glow=[16, '#ffc27a', .8, 3])
def houseboat(far):      # a two-decked river house, lamps along its rails
    m = V(306); hull(m, 30, 7.2, far, '#f2ead8', '#7a3a2a')
    for k, (y, L, W) in enumerate(((.8, 21, 6.0), (3.7, 17, 5.4))): m.box(0, y, 1.0, W, 2.7, L, '#efe4cc'); m.box(0, y + 2.7, 1.0, W + 1.2, .16, L + 1.6, '#f7f0e0'); n = int(L / 2.0); [m.quad((q * (W / 2 + .02), y + .8, 1 - L / 2 + (j + .2) * L / n), (q * (W / 2 + .02), y + .8, 1 - L / 2 + (j + .8) * L / n), (q * (W / 2 + .02), y + 2.1, 1 - L / 2 + (j + .8) * L / n), (q * (W / 2 + .02), y + 2.1, 1 - L / 2 + (j + .2) * L / n), LIT, .85, both=True) for q in (-1, 1) for j in range(n)]
    if not far: [m.rod((q * 3.3, 6.5, z), (q * 3.3, 7.5, z), .04, .04, 4, WOOD) for q in (-1, 1) for z in np.linspace(-7, 9, 9)]; [m.ball(q * 3.3, 7.6, z, .12, '#ffd890', 5, 1) for q in (-1, 1) for z in np.linspace(-7, 9, 17)]
    cloth(m, ((2.8, 8.9, -6), (-2.8, 8.9, -6), (-2.8, 8.9, 6), (2.8, 8.9, 6)), 10, 3, CLOTH[1], .3, .05); [m.rod((q * 2.7, 6.5, z), (q * 2.7, 8.9, z), .05, .05, 4, WOOD) for q in (-1, 1) for z in (-6, 0, 6)]; return m
@thing('nl_pylon', K, 4, 4, 2000, glow=[17, '#ffd08a', 1.0, 9])
def pylon(far):      # the bridge's end: a tapering tower of pale stone, a bronze lion on a plinth before it, a lamp on top
    m = V(310); C = '#e3cfa6'; [m.box(0, y0, 0, w, y1 - y0, w, c) for y0, y1, w, c in ((-6, .8, 3.9, tint(C, .9)), (.8, 9.6, 2.7, C), (9.6, 10.4, 3.5, C), (10.4, 10.8, 3.0, '#c8452f'), (10.8, 11.2, 3.2, '#e0a83a'))]; far or [m.box(0, y, 0, 2.78, .10, 2.78, tint(C, .72)) for y in np.arange(1.8, 9.4, 1.1)]
    m.lathe(0, 11.2, 0, [(.7, 0), (.95, .4), (.8, 1.9), (.1, 2.5)], 7 if far else 14, '#ffd48a', .95); m.box(0, -6, -5.2, 3.2, 8.2, 7.2, tint(C, .95)); m.box(0, 2.2, -5.2, 3.5, .3, 7.5, C); q = V(1); statues.lion(q, 420 if far else 1700, .09 if far else .06, 1.15); i = len(m.V); m.V += [v + np.array((0, 2.5, -5.0)) for v in q.V]; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [i + j for j in q.I]; return m


@thing('nl_rail', K, reach=260)
def ironrail(far):      # 4.35 m of the bridge's railing: iron staves and gold rings
    m = V(311); G = '#2f4a44'; [m.box(0, y, 0, 4.35, .1, w * 2, G) for y, w in ((1.0, .07), (.12, .05))]
    if far: [m.box(-2.17 + .725 * (i + .5), .2, 0, .06, .82, .03, G) for i in range(6)]; return m
    [m.box(-2.175 + 4.35 * (i + .5) / 12, .2, 0, .035, .82, .035, G) for i in range(12)]; [m.ring(-2.175 + 4.35 * (i + .5) / 4, .60, 0, .24, .022, 10, '#c9983a', axis=(0, 0, 1), sides=3) for i in range(4)]; return m
@thing('nl_bal', K, reach=170)
def balusters(far): m = V(312); [m.lathe(-2 + 4 * (i + .5) / 7, .18, 0, [(.07, 0), (.12, .2), (.06, .42), (.09, .68)], 4 if far else 7, tint('#e9dab8', .95)) for i in range(7)]; return m


# ---------------------------------------------------------------- the villages
def mud(m, x, z, w, d, h, far, col=MUD, y=0):
    lo, hi = tint(col, .80), tint(col, 1.06); X, Z = w / 2, d / 2; t = .10 * h / 3
    for a, b, c, e in (((X, -Z), (-X, -Z), (-X + t, -Z + t), (X - t, -Z + t)), ((-X, -Z), (-X, Z), (-X + t, Z - t), (-X + t, -Z + t)), ((-X, Z), (X, Z), (X - t, Z - t), (-X + t, Z - t)), ((X, Z), (X, -Z), (X - t, -Z + t), (X - t, Z - t))): m.grad((x + a[0], y - .6, z + a[1]), (x + b[0], y - .6, z + b[1]), (x + c[0], y + h, z + c[1]), (x + e[0], y + h, z + e[1]), lo, hi)
    m.box(x, y + h - .05, z, w - 2 * t, .1, d - 2 * t, '#b89468'); far or [m.box(x - X + (j + .5) * w / 5, y + h - .55, z - Z - .1, .16, .16, .7, WOOD) for j in range(5)]
def mudhouse(k):
    def f(far):
        m = V(320 + k); c = [MUD, MUD2, '#b98f68', '#a5805e'][k]; W = [9, 11, 8, 12][k]; mud(m, 0, 3.6, W, 7, 3.6, far, c)
        if k != 2: mud(m, W * .22, 4.2, W * .5, 5, 2.9, far, tint(c, 1.05), 3.55)
        if k in (1, 2): m.lathe(-W * .2, 3.5, 3.8, [(2.3, 0), (2.2, .8), (1.7, 1.7), (.9, 2.3), (.05, 2.5)], 8 if far else 18, tint(c, 1.08))
        dr = ['#2f7a9a', '#3a7a5a', '#2f6a9a', '#8a5a2a'][k]; P = outline('r', -W * .18, 0, 1.75, 1.25, 3 if far else 7); m.poly(P, .06, dr, .04); m.band(P, outline('r', -W * .18, 0, 1.75, 1.25, 3 if far else 7, .26), -.02, '#efe6d2')
        for x, y, g in ((W * .12, 1.5, .8), (W * .34, 1.5, 0), (W * .22, 4.9, .7) if k != 2 else (W * .02, 1.5, .7)): m.F(x - .42, x + .42, y, y + .95, .10 if y < 3 else 1.72, LIT if g else '#3a2c22', g); far or m.box(x, y - .12, .08 if y < 3 else 1.68, 1.1, .12, .2, '#efe6d2')
        for s in (-1, 1): far or m.quad((s * (W / 2 - .02), 1.5, 3), (s * (W / 2 - .02), 1.5, 4), (s * (W / 2 - .02), 2.4, 4), (s * (W / 2 - .02), 2.4, 3), '#4a3626', both=True)
        if k in (0, 3) and not far: R = m.R; [m.rod((R.uniform(-W * .4, 0), 3.6 + .1 * j % .5, 5.5), (R.uniform(-W * .4, W * .05), 3.75 + .1 * j % .5, 1.6), .05, .03, 3, '#b79a58') for j in range(16)]
        if k == 0: [m.rod((x, 0, -2.6), (x, 2.5, -2.6), .07, .06, 4, WOOD) for x in (.6, 4.0)]; cloth(m, ((4.3, 2.45, -2.9), (.3, 2.45, -2.9), (.3, 2.75, .1), (4.3, 2.75, .1)), 7, 2, ['#b79a58', '#a98c4c'], .1)
        return m
    return f
for k, (W, D) in enumerate(((9, 7), (11, 7), (8, 7), (12, 7))): thing(f'vl_house{k}', K, W, D, 900, glow=[8, '#ffb868', .7, 2])(mudhouse(k))
@thing('vl_wall', K, 6, .6, 420)
def mudwall(far): m = V(328); mud(m, 0, .3, 6.1, .6, 1.7, far, MUD2); return m
def dove(m, x, z, r, H, far, c):
    """a pigeon tower: a whitewashed cone stuck full of perches"""
    s = 10 if far else 20; m.lathe(x, -.6, z, [(r, 0), (r * .92, H * .3), (r * .66, H * .72), (r * .40, H * .92), (r * .12, H + .4)], s, c); m.lathe(x, H - .2, z, [(.18, 0), (.26, .3), (.04, .8)], 6, '#efe6d2')
    if far: [m.lathe(x, H * k, z, [(r * (1 - .42 * k) + .02, 0), (r * (1 - .44 * k) + .02, H * .05)], s, tint(c, .74)) for k in (.35, .5, .65)]; return
    for j, k in enumerate((.30, .42, .54, .66, .78)):
        q = np.interp(k * H, [H * .3 - .6, H * .72 - .6, H * .92 - .6], [r * .92, r * .66, r * .40]); n = 12
        for i in range(n): a = (i + .5 * (j % 2)) * 6.2832 / n; cx, cz = x + q * math.cos(a), z + q * math.sin(a); m.rod((cx - .1 * math.cos(a), k * H, cz - .1 * math.sin(a)), (cx + .48 * math.cos(a), k * H + .05, cz + .48 * math.sin(a)), .035, .03, 3, WOOD); m.ball(x + (q + .01) * math.cos(a + .26), k * H + .35, z + (q + .01) * math.sin(a + .26), .14, '#3a2a20', 4)
for k in range(2):
    @thing(f'vl_dove{k}', K, 10, 8, 1500)
    def doves(far, k=k): m = V(330 + k); c = ['#eadfc8', '#c9a478'][k]; mud(m, 0, 3, 9 if k else 6, 5.5, 2.6, far, c); [dove(m, x, 3, r, H, far, c) for x, r, H in (((-2.4, 2.0, 11.5), (2.3, 1.9, 13.5)) if k else ((0, 2.6, 15),))]; P = outline('r', 0, 0, 1.5, 1.1, 3 if far else 6); m.poly(P, .2, '#2f7a9a' if k else WOOD); return m
@thing('vl_saqiya', K, 7, 7, 900)
def saqiya(far):      # the water wheel: a great toothed wheel of pots over a well, a beam for the ox
    m = V(334); n = 10 if far else 22; r = 3.1; [m.box(q * .9, -1, 0, .5, 4.4, .7, MUD2) for q in (-1, 1)]; m.rod((-1.4, 3.1, 0), (4.6, 3.1, 0), .16, .16, 6, WOOD)
    for q in (-.35, .35):
        for i in range(n): a, b = i * 6.2832 / n, (i + 1) * 6.2832 / n; m.rod((q, 3.1 + r * math.cos(a), r * math.sin(a)), (q, 3.1 + r * math.cos(b), r * math.sin(b)), .09, .09, 4, WOOD)
        [m.rod((q, 3.1, 0), (q, 3.1 + r * math.cos(a), r * math.sin(a)), .06, .05, 4, WOOD) for a in np.linspace(0, 6.283, 9)[:-1]]
    [m.turned(lambda: m.lathe(0, 0, 0, [(.08, 0), (.20, .16), (.13, .42), (.17, .48)], 5 if far else 8, '#b8683e'), 0, r * math.sin(a), 0, 3.0 + r * math.cos(a)) for a in np.linspace(0, 6.283, n)[:-1]]
    m.lathe(4.4, 2.0, 0, [(.2, -2.4), (.16, 1.6)], 6, WOOD); m.lathe(4.4, 1.5, 0, [(1.4, 0), (1.4, .16), (1.1, .16), (1.1, 0)], 10 if far else 20, WOOD2); m.rod((4.4, 1.9, 0), (4.4, 1.3, -4.2), .10, .07, 5, WOOD); m.box(-1.6, -.3, 0, 1.0, .5, 5.4, MUD); m.F(-2.0, -1.2, .05, .21, -2.6, '#5a8a9a', 0, .9); m.quad((-2.0, .21, -2.6), (-1.2, .21, -2.6), (-1.2, .21, 2.6), (-2.0, .21, 2.6), '#5a8a9a', 0, .95, both=True); return m
@thing('vl_shaduf', K, 4, 4, 420)
def shaduf(far): m = V(335); [m.rod((q * .7, -.3, 0), (q * .55, 2.7, 0), .16, .11, 5, MUD2) for q in (-1, 1)]; m.rod((-.8, 2.6, 0), (.8, 2.6, 0), .06, .06, 4, WOOD); m.rod((0, 1.6, 2.2), (0, 4.8, -3.6), .08, .05, 5, WOOD); m.ball(0, 1.45, 2.4, .42, MUD2, 6 if far else 10); m.rod((0, 4.75, -3.55), (0, 1.0, -3.55), .015, .015, 3, DARK); m.lathe(0, .55, -3.55, [(.12, 0), (.24, .3), (.22, .42)], 7, WOOD); return m
@thing('vl_sheaves', K, 4, 3, 300, .9)
def sheaves(far):
    m = V(336); R = m.R      # stooks of cut wheat, tied at the waist: every one a fan of stalks
    for x, z in ((-1.2, 0), (0, .3), (1.1, -.1), (-.5, -.8), (.6, -.9)):
        m.lathe(x, 0, z, [(.36, 0), (.17, .66), (.34, 1.18), (.02, 1.3)], 5 if far else 7, '#b98f42'); far or m.lathe(x, .60, z, [(.21, 0), (.21, .09)], 7, '#8a5f2a')
        for k in range(0 if far else 17): a = k * 2.4; q = R.uniform(.75, 1.1); b = np.array((x + .44 * q * math.cos(a), 0, z + .44 * q * math.sin(a))); w = np.array((x + .18 * math.cos(a + .3), .66, z + .18 * math.sin(a + .3))); t = np.array((x + .46 * q * math.cos(a + .6), 1.25 + .3 * q, z + .46 * q * math.sin(a + .6))); c = tint('#d9b45a', R.uniform(.75, 1.2)); m.rod(b, w, .035, .03, 3, c); m.rod(w, t, .03, .075, 3, c)
    return m
@thing('vl_oven', K, 3, 3, 260, .8, [6, '#ff9a4a', .9, 1])
def oven(far): m = V(337); m.lathe(0, -.1, 0, [(1.1, 0), (1.12, .7), (.85, 1.25), (.35, 1.5), (.3, 1.7)], 8 if far else 16, MUD); m.poly(outline('r', 0, .25, .55, .6, 5), -1.13, '#ff9a3a', .95); m.box(1.7, 0, .2, 1.2, .55, .9, MUD2); [m.lathe(1.4 + .3 * i, .55, .1 + .2 * (i % 2), [(.01, 0), (.17, 0), (.17, .04), (.01, .07)], 6, '#dba65e') for i in range(3)]; return m
@thing('vl_cart', K, 3, 5, 300, .9)
def donkeycart(far):      # a cart of green clover (the donkey is one of the game's animals)
    m = V(338); [m.lathe(q * .85, .55, .3, [(.02, 0), (.55, 0), (.55, .08), (.02, .08)], 9 if far else 18, '#c8452f', axis=(1, 0, 0)) for q in (-1, 1)]; m.box(0, .7, .3, 1.5, .18, 2.8, '#2f7a9a'); [m.rod((q * .5, .8, -1.0), (q * .42, .9, -2.9), .05, .04, 4, WOOD) for q in (-1, 1)]; R = m.R; [m.ball(R.uniform(-.55, .55), 1.1 + R.uniform(0, .5), .3 + R.uniform(-1.1, 1.1), R.uniform(.28, .45), tint('#5f9a34', R.uniform(.8, 1.2)), 5 if far else 7, sy=.8) for _ in range(6 if far else 18)]; return m
for k in range(1):
    @thing(f'gr_cane{k}', K, reach=520)
    def cane(far, k=k):      # a block of sugar cane, five metres of it, three high
        m = V(340 + k); R = m.R; n = 14 if far else 34
        for i in range(n):
            x, z = R.uniform(-2.5, 2.5), R.uniform(-1.1, 1.1); h = R.uniform(2.5, 3.5); m.rod((x, -.2, z), (x + R.uniform(-.2, .2), h, z + R.uniform(-.2, .2)), .035, .025, 3, tint('#8a9a4a', R.uniform(.8, 1.2)))
            for j in range(2 if far else 4): a = R.uniform(0, 6.28); L = R.uniform(.8, 1.3); y = h * R.uniform(.55, 1); d = np.array((math.cos(a), 0, math.sin(a))); p = np.array((x, y, z)); s = np.array((-d[2], 0, d[0])) * .05; m.quad(p - s, p + s, p + d * L * .6 + s + (0, .45, 0), p + d * L * .6 - s + (0, .45, 0), tint('#6f9a3a', R.uniform(.8, 1.25)), both=True); m.quad(p + d * L * .6 - s + (0, .45, 0), p + d * L * .6 + s + (0, .45, 0), p + d * L + (0, .15, 0), p + d * L * .99 + (0, .16, 0), tint('#7fa844', R.uniform(.8, 1.25)), both=True)
        return m
@thing('gr_papyrus', K, reach=420)
def papyrus(far):
    m = V(343); R = m.R
    for i in range(7 if far else 18):
        x, z, h = R.uniform(-1.4, 1.4), R.uniform(-.8, .8), R.uniform(1.8, 3.0); t = np.array((x * 1.12, h, z * 1.1)); m.rod((x, -.4, z), t, .03, .02, 3, '#5f8a3a')
        for a in np.linspace(0, 6.28, 6 if far else 11)[:-1]: d = np.array((math.cos(a), .35, math.sin(a))) * .5; s = np.array((-math.sin(a), 0, math.cos(a))) * .03; m.quad(t - s, t + s, t + d + s, t + d - s, '#86a84a', both=True)
    return m
@thing('gr_egret', K, reach=240)
def egret(far): m = V(344); m.ball(0, .52, .05, .15, WHITE, 5 if far else 8, sy=.8); m.rod((0, .56, -.1), (0, .86, -.16), .045, .03, 4, WHITE); m.ball(0, .90, -.18, .055, WHITE, 5); m.rod((0, .90, -.2), (0, .87, -.36), .02, .005, 3, '#e8b030'); [m.rod((q * .05, .42, .05), (q * .05, 0, .02), .012, .012, 3, '#2a2a2a') for q in (-1, 1)]; m.quad((-.05, .52, .15), (.05, .52, .15), (.03, .42, .36), (-.03, .42, .36), WHITE, both=True); return m
@thing('nl_lotus', K, reach=260)
def lotus(far):
    m = V(345); R = m.R
    for i in range(6 if far else 14): x, z, r = R.uniform(-2.4, 2.4), R.uniform(-1.4, 1.4), R.uniform(.25, .5); m.lathe(x, .04, z, [(.01, .02), (r, 0)], 6 if far else 9, tint('#4a7a3a', R.uniform(.8, 1.2)), 0, .3); i % 3 == 0 and [m.quad((x, .06, z), (x + .12 * math.cos(a + .4), .2, z + .12 * math.sin(a + .4)), (x + .2 * math.cos(a), .36, z + .2 * math.sin(a)), (x + .12 * math.cos(a - .4), .2, z + .12 * math.sin(a - .4)), '#f0a8c0', .05, both=True) for a in np.linspace(0, 6.28, 8)[:-1]]
    return m
