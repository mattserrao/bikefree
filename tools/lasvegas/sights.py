"""The great lantern, the sign at the brightest corner, what stands behind the resorts, on Backstage, Sands Avenue and Harmon, and at the start. [lasvegas, 28 Dec 2026]"""
import math
import numpy as np
from circuit import parts
from .forms import *
from .resorts import slab, doors, _bar
from .resorts2 import prism, PI


@thing('gl_lantern', 100, 100, 3200, glow=[70, '#ffb060', 1.0, 40])
def lantern(far):
    """the great lantern: an open cage of ribs one can see through, drawn in at the top and the foot like a paper lamp, a heart of light on a chain inside it, a cap and a foot of bronze, a tassel. Lap by lap: the heart alone; the ribs; rings that turn"""
    m = M(61); BR = '#8a5a3c'; N = 12 if far else 24; Y0, HH = 17, 84; pr = lambda t: 10 + 31 * math.sin(PI * (.06 + .88 * t)) ** .72; K = 9 if far else 18
    m.lathe(0, 0, 0, [(26, 0), (26, 1.2), (20, 2.4), (15, 3.2), (12, 9), (15, 14), (17, 16.6), (17, 17.6)], 14 if far else 28, BR, .16); m.lathe(0, 3.3, 0, [(20.4, -1.2), (19, .1)], 14 if far else 28, '#ffc070', .75)
    m.lathe(0, Y0 + HH, 0, [(17, -1), (17.6, .6), (13, 3.4), (6, 5.4), (4.4, 8.6), (1.4, 10), (.3, 19)], 14 if far else 28, BR, .18)
    for i in range(N):
        a = 2 * PI * i / N; c, s = math.cos(a), math.sin(a); Q = [(pr(k / K) * c, Y0 + HH * k / K, pr(k / K) * s) for k in range(K + 1)]
        for p, q in zip(Q, Q[1:]): _bar(m, p, q, .62 if i % 2 == 0 else .4, '#b07848', .12)
        O = [(x * 1.012, y, z * 1.012) for x, y, z in Q[::2 if far else 1]]
        if i % 6 == 0: m.stage = 0; m.tube(O, AMBER, .26, STILL)
        elif i % 2 == 0: m.stage = 1; m.tube(O, ('#ff7a3c', '#ffb050', '#ff5a6a')[i // 2 % 3], .26, RUN, i / N * 2, .006)
        else: m.stage = 1; m.bulbs(O, '#ffe2a8', 4.2, .34, RUN, i / N * 3, .012)
    for j, t in enumerate((.12, .3, .5, .7, .88)): r, y = pr(t), Y0 + HH * t; P = [(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, 2 * PI, (N if far else N * 2) + 1)]; [_bar(m, p, q, .5, '#b07848', .12) for p, q in zip(P, P[1:])]
    R = lambda r, y, tilt, n=40: [(r * math.cos(a), y + r * math.sin(a) * math.sin(tilt), r * math.sin(a) * math.cos(tilt)) for a in np.linspace(0, 2 * PI, n + 1)]
    _bar(m, (0, 74, 0), (0, Y0 + HH, 0), .5, BR, .3); m.lathe(0, 59, 0, [(.2, -17), (5.5, -12), (9.6, -3), (10.4, 3), (7.6, 10), (2.6, 14.4), (.3, 15.4)], 10 if far else 20, '#ffa648', 1); m.lathe(0, 59, 0, [(12.2, -7), (12.8, -6.4), (12.2, -5.8)], 10 if far else 20, BR, .5); m.tube([(0, 42, 0), (0, 27, 0)], '#ffd08a', .3, WAVE)
    m.stage = 0; [m.tube(R(13.6, 59, q), '#ffcf8a', .22, RUN, q, .012) for q in (.35, -.35)]
    m.stage = 1; [m.tube(R(19, 59, q), c, .26, RUN, .3 * q, 1 / (2 * PI * 19) * 3) for q, c in ((.75, HOT), (-.75, AQUA))]
    m.stage = 2; [m.tube(R(r, 59, q), c, .30, RUN, .3 * q, 1 / (2 * PI * r) * 4) for r, q, c in ((26, 1.15, GOLD), (26, -1.15, PINK), (30, .5, VIOLET), (30, -.5, AQUA), (24, 1.57, LIME))]
    for j in range(40): a = 2.4 * j; r = 8 + 20 * ((j * .618) % 1); m.bulbs([(r * math.cos(a), 26 + 66 * ((j * .37) % 1), r * math.sin(a)), (r * math.cos(a + .1), 27 + 66 * ((j * .37) % 1), r * math.sin(a + .1))], '#fff0c0', 1.4, .42, GLIMMER, j * .13, .3)
    return m


@thing('gl_corner', 9, 9, 2000)
def corner(far):
    """the sign over the brightest crossing: a mast of three stacked rings, a compass of light at its head"""
    m = M(62); m.box(0, 0, 0, 8, 1.4, 8, '#c8a488'); [_bar(m, (x, 1.4, z), (x * .5, 34, z * .5), .6, '#5a4058', .1) for x in (-2.4, 2.4) for z in (-2.4, 2.4)]
    for i, (y, r, c, st) in enumerate(((9, 5.6, AQUA, 0), (16.5, 6.6, HOT, 0), (24.5, 7.6, GOLD, 1))):
        m.stage = st; m.lathe(0, y, 0, [(r, 0), (r + .3, .5), (r + .3, 3.0), (r, 3.5), (r - .5, 1.7), (r, 0)], 10 if far else 22, '#4a2848', .2); [m.tube([(q * math.cos(a), y + h, q * math.sin(a)) for a in np.linspace(0, 2 * PI, 31)], c, .16, STILL) for h, q in ((.4, r + .36), (3.1, r + .36))]; m.bulbs([((r + .4) * math.cos(a), y + 1.75, (r + .4) * math.sin(a)) for a in np.linspace(0, 2 * PI, 31)], '#ffe8b8', 1.1, .26, RUN, i * .3, .06)
    m.stage = 0; [m.tube([(0, 40, 0), (8.5 * q * math.sin(a), 40 + 8.5 * q * math.cos(a), 0)], c, .2, RUN, i / 8, 0) for i, (a, q, c) in enumerate((k * PI / 4, 1 if k % 2 == 0 else .55, GOLD if k % 2 == 0 else HOT) for k in range(8))]; m.stage = 2; m.tube(ring(0, 40, 9.4, 32, 0), AQUA, .18, RUN, 0, .02, close=True); m.bulbs(ring(0, 40, 10.6, 36, 0), '#fff0c0', 1.5, .26, RUN, 0, .05, close=True); return m


# ---- the city behind: plain lit towers, for depth
def _tower(name, W, D, H, col, crown, k):
    @thing(name, W, D, 3000)
    def f(far):
        m = M(70 + k); slab(m, -W / 2, W / 2, 0, D, H, col, True, 3.4, 3.2, .46, 4); m.box(0, H, D / 2, W * .5, 4, D * .5, tint(col, .9)); y = H + .8
        if crown: m.tube([(-W / 2, y, -.1), (W / 2, y, -.1), (W / 2, y, D + .1), (-W / 2, y, D + .1)], crown, .22, STILL, close=True); m.stage = 1; [m.tube([(x, 6, -.2), (x, H, -.2)], crown, .16, WAVE, 0, .02) for x in (-W / 2 + .2, W / 2 - .2)]
        return m
for _n, *_a in (('bg_1', 30, 18, 62, '#8a5a78', PINK, 1), ('bg_2', 44, 16, 44, '#c09078', AMBER, 2), ('bg_3', 24, 24, 78, '#5a6a98', BLUE, 3), ('bg_4', 56, 18, 34, '#a87c6c', None, 4), ('bg_5', 34, 20, 54, '#4a8088', AQUA, 5)): _tower(_n, *_a)


# ---- Backstage: the backs of the show
@thing('bk_dock', 30, 14, 700)
def dock(far):
    """a loading dock: roller doors, one of them open on a lit scene store, a ramp, bins, a lamp over each"""
    m = M(80); m.box(0, 0, 7, 30, 8.5, 14, '#a8897c'); m.box(0, 8.5, 7, 30.6, .8, 14.6, '#c8a898'); m.box(0, 0, -1.2, 30, 1.0, 2.4, '#8c8480')
    for i, x in enumerate((-11, -3.7, 3.7, 11)):
        o = i == 1; m.F(x - 2.6, x + 2.6, 1, 5.8, -.06, '#ffd8a0' if o else ['#5c7c8c', '', '#a85c48', '#5c7c8c'][i], .75 if o else .08); m.box(x, 5.8, -.8, 6, .25, 1.7, '#5a4c54'); m.box(x, 6.6, -.5, .5, .3, .7, '#fff0d0', .95)
        if not o and not far: [m.box(x, 1.2 + .5 * j, -.1, 5.2, .06, .06, '#46525c') for j in range(9)]
        if o: m.tris([[(x + a, 1.2 + b, -.12) for a, b in t] for t in (((-2, 0), (-.6, 0), (-1.3, 3.4)), ((.2, 0), (2.2, 0), (1.2, 2.2)))], '#c86478', STILL, 0, .4)
    for x, c in ((-13.4, '#3c7a5c'), (7.4, '#3c7a5c')): m.box(x, 0, -3.8, 2.4, 1.5, 1.4, c); m.box(x, 1.5, -3.8, 2.5, .12, 1.5, tint(c, .7))
    m.word('STAGE DOOR', -11, 7.0, -.1, .8, '#ffe0a8', 'round', None, pw=.8); return m
@thing('bk_motel', 34, 12, 800)
def motel(far):
    """an old two-storey motel: a gallery, coloured doors, a kidney of blue light in the yard"""
    m = M(81); c = '#e8b898'; m.box(0, 0, 8, 34, 6.6, 8, c, .05); m.box(0, 6.6, 7.2, 35, .4, 10.4, '#c86450'); m.box(0, 3.1, 3.2, 34, .25, 1.8, '#f0e0c8')
    for y in (0, 3.3):
        for i in range(8): x = -14.9 + 4.25 * i; m.F(x - .5, x + .5, y, y + 2.2, 3.92, ['#3fa8a0', '#d85c48', '#e8b040'][i % 3], .12); m.F(x + .9, x + 2.6, y + .8, y + 2.2, 3.92, '#ffd89c' if (i * 7 + int(y)) % 3 else '#38424c', .7 if (i * 7 + int(y)) % 3 else 0, .3)
    if not far: [m.box(x, 0, 2.5, .14, 6.6, .14, '#f0e0c8') for x in np.arange(-16.5, 17, 4.12)]; m.box(0, 4.2, 2.45, 34, .08, .08, '#f0e0c8')
    m.quad((5, .14, -3.6), (-7, .14, -3.6), (-7, .14, .6), (5, .14, .6), '#48c8e0', .7, .8); m.tube([(-17.4, 7.1, 2.0), (17.4, 7.1, 2.0)], HOT, .09); return m
def _sign(name, H, body, draw):
    @thing(name, 6, 2, 1000)
    def f(far): m = M(len(name) + 90); [m.box(x, 0, 0, .3, H, .3, '#6a5a60') for x in (-1.2, 1.2)]; draw(m, H, body); return m
def _m1(m, H, b): m.box(0, H, 0, 7.4, 3.2, .7, b, .1); m.word('STARLINE', 0, H + 1.2, -.42, 1.35, '#ffe8c8', 'swing', HOT, wide=6.6); m.tube([(-3.6, H + .15, -.42), (3.6, H + .15, -.42), (3.6, H + 3.05, -.42), (-3.6, H + 3.05, -.42)], AQUA, .07, close=True); m.box(0, H - 1.5, 0, 4.6, 1.2, .5, '#f0e4d0', .3); m.word('MOTEL', 0, H - 1.25, -.3, .75, '#ff5a48', 'black'); [m.tube([(4.4, H + 3.6, 0), (4.4 + 1.9 * math.cos(a), H + 3.6 + 1.9 * math.sin(a), 0)], GOLD, .08, RUN, i / 8, 0) for i, a in enumerate(np.linspace(0, 2 * PI, 9)[:-1])]
def _m2(m, H, b): m.tube([(-2.4, H, -.3), (-2.4, H + 4.5, -.3), (-2.0, H + 5.6, -.3), (-1.4, H + 4.5, -.3), (-1.4, H + 3, -.3), (0, H + 3, -.3)], LIME, .12); m.tube([(-3.4, H + 2, -.3), (-3.4, H + 3.6, -.3)], LIME, .12); m.tube([(-3.4, H + 2, -.3), (-2.4, H + 1.6, -.3)], LIME, .12); m.box(1.6, H - .4, 0, 6, 2.2, .6, b, .1); m.word('SAGUARO', 1.6, H + .15, -.36, 1.15, '#f0ffe0', 'poster', AMBER, wide=5.4)
def _m3(m, H, b): m.box(0, H, 0, 6.8, 2.4, .6, b, .1); m.word('BLUE MESA', 0, H + .7, -.36, 1.05, '#e0f0ff', 'round', BLUE, wide=6.2); m.tube([(-3.4, H + 3, -.2), (-2, H + 3, -.2), (-1.4, H + 5, -.2), (1.4, H + 5, -.2), (2, H + 3, -.2), (3.4, H + 3, -.2)], RED, .12); m.tube(arc(2.7, H + 5.6, .9, 0, 2 * PI, 14, -.2), GOLD, .1)
_sign('sg_motel1', 7, '#2c6a78', _m1); _sign('sg_motel2', 6, '#7a3c28', _m2); _sign('sg_motel3', 7.5, '#28407c', _m3)
@thing('bk_chapel', 12, 17, 900)
def chapel(far):
    """a small white wedding chapel, a heart of light over the door, an arch of roses"""
    m = M(83); C = '#e8d4d0'; m.box(0, 0, 9, 9, 5, 14, C, .05); [m.quad((s * 5.2, 4.6, 1.6), (s * 5.2, 4.6, 16.4), (0, 9.2, 16.4), (0, 9.2, 1.6), '#b8788c', both=True) for s in (-1, 1)]; m.poly([(-4.5, 5), (4.5, 5), (0, 9)], 1.98, C); m.box(0, 0, 2.6, 3.2, 10.4, 3.2, C, .14); m.lathe(0, 10.4, 2.6, [(2.5, 0), (1.5, 1.6), (.1, 6.4)], 4, '#b8788c')
    m.poly([(x, y) for x, y, _ in arc(0, 2.4, 1.1, PI, 0, 8, 0)] + [(1.1, 0), (-1.1, 0)], .95, '#ffd8a0', .8); [m.poly([(x, y) for x, y, _ in arc(s * 3.1, 2.6, .6, PI, 0, 6, 0)] + [(s * 3.1 + .6, 1.2), (s * 3.1 - .6, 1.2)], 1.95, '#ff9ac8', .6) for s in (-1, 1)]
    P = [(2.0 * .062 * 16 * math.sin(t) ** 3, 8.0 + .11 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)), .9) for t in np.linspace(0, 2 * PI, 25)]; m.tube(P, HOT, .13, BREATHE); m.tube([(x * .66, 8.0 + (y - 8.0) * .66, z) for x, y, z in P], PINK, .08, BREATHE, .3)
    [m.ball(x, y, -1.6, .36, ['#f0608c', '#fbd8e4', '#5c9a58'][i % 3], 5) for i, (x, y, _) in enumerate(arc(0, 2.2, 1.9, PI, 0, 14, 0) + [(s * 1.9, h, 0) for s in (-1, 1) for h in (.4, 1.0, 1.6)])]; m.quad((1.2, .13, -4), (-1.2, .13, -4), (-1.2, .13, 1), (1.2, .13, 1), '#d84868', .16); [m.box(s * 6.4, 0, .5, .12, 1, 6, C) for s in (-1, 1)]; return m
def _truck(m, col): m.box(0, .8, 0, 13, .5, 2.6, '#5a5058'); m.box(-7.8, .7, 0, 2.6, 2.7, 2.5, col); m.F(-9.0, -6.6, 2.0, 3.0, -1.27, '#2c3a44', 0, .6); [m.lathe(x, .5, z, [(.01, -.16), (.5, -.16), (.5, .16), (.01, .16)], 9, '#1f2124', axis='z') if False else m.box(x, 0, z, 1.0, 1.0, .3, '#1f2124') for x in (-7.6, -3.6, 3.4, 5.0) for z in (-1.2, 1.2)]
@thing('bk_moon', 18, 4, 700)
def moon(far): m = M(84); _truck(m, '#c86450'); P = [(x, y) for x, y, _ in arc(0, 5.2, 3.6, 1.2, 2 * PI - 1.2, 16, 0)]; Q = [(1.0 + 2.7 * math.cos(a), 5.2 + 2.9 * math.sin(a)) for a in np.linspace(1.35, 2 * PI - 1.35, 17)]; m.band(P, Q, -.3, '#ffe6b0', glow=.6); m.band(Q, P, .3, '#d8c090', glow=.2); m.tube([(x, y, -.4) for x, y in P], GOLD, .09); [m.box(x, 1.3, 0, .2, 2.4, .2, '#8a6a50') for x in (-1.6, .6)]; m.box(4, 1.3, 0, 2.2, 2.0, 1.8, '#3c5c8c'); m.box(4, 3.3, 0, 1.4, 1.2, 1.4, '#c89040'); return m
@thing('bk_palace', 18, 4, 700)
def flats(far): m = M(85); _truck(m, '#3c7c8c'); [m.box(x, 1.3, 0, w, h, .25, c, .12) or m.poly([(x - w / 2 - .3, 1.3 + h), (x + w / 2 + .3, 1.3 + h), (x, 1.3 + h + 2)], -.14, '#c84c6c', .12) or m.F(x - .4, x + .4, 1.3 + h * .5, 1.3 + h * .5 + 1.1, -.15, '#ffd890', .7) for x, w, h, c in ((-3.4, 2.2, 5, '#f0c8a0'), (0, 3, 3.6, '#f0b8b0'), (3.6, 2.2, 5.6, '#e8c8c0'))]; [m.box(x, 1.3, .8, .14, 3.4, 1.4, '#8a6a50') for x in (-3, 0, 3)]; return m
@thing('bk_beam', 24, 1.4, 1400)
def beam(far): m = M(86); m.box(0, 9.2, 0, 24.1, 1.5, 1.0, '#c8bcb0', .05); m.lathe(0, 0, 0, [(.9, 0), (.75, 8.2), (1.2, 9.2)], 6 if far else 10, '#b8aca0'); m.tube([(-12, 9.3, -.56), (12, 9.3, -.56)], '#ffb870', .06); return m
@thing('bk_span', 24, 1.4, 1400)
def span(far): m = M(108); m.box(0, 9.2, 0, 24.1, 1.5, 1.0, '#c8bcb0', .05); m.tube([(-12, 9.3, -.56), (12, 9.3, -.56)], '#ffb870', .06); m.word('SANDS AVENUE', 0, 9.55, -.56, .8, '#ffe8c0', 'round', None, pw=.9); return m
@thing('bk_train', 14, 2.6, 1400)
def train(far):
    """one car of the monorail"""
    m = M(87); m.box(0, .2, 0, 13.6, 2.9, 2.7, '#f0e8dc', .10); m.box(0, .2, 0, 13.7, .6, 2.8, '#e8683c', .15); [m.F(x - 1.35, x + 1.35, 1.2, 2.6, z, '#ffe2b0', .85) if z < 0 else m.quad((x - 1.35, 1.2, z), (x + 1.35, 1.2, z), (x + 1.35, 2.6, z), (x - 1.35, 2.6, z), '#ffe2b0', .85) for x in (-5, -1.7, 1.7, 5) for z in (-1.38, 1.38)]; m.box(0, 3.1, 0, 12.6, .3, 2.1, '#c8c0b8'); return m


# ---- Sands Avenue and Harmon
@thing('sn_wall', 12, .5, 500)
def wall(far): m = M(88); m.box(0, 0, .25, 12, 4.6, .5, '#d8a888', .05); m.box(0, 4.6, .25, 12.1, .3, .8, '#e8c4a4', .05); [m.box(x, 0, .1, .5, 4.7, .6, '#c89878') for x in (-5.7, 0)]; [m.lathe(x, 3.0, -.1, [(.02, 0), (.2, .1), (.2, .34), (.02, .4)], 6, '#ffd09a', .9) for x in (-5.7, 0)]; [m.F(a, a + 1.1, .7 + .5 * j, 1.15 + .5 * j, -.02, '#b87458') for a, j in ((-4.6, 0), (-3.4, 1), (-2.2, 2), (1.2, 2), (2.4, 1), (3.6, 0))]; return m
@thing('hm_house', 22, 12, 700)
def adobe(far):
    """a low house of the desert: earth walls, a flat roof with beam ends, a lit porch"""
    m = M(89); c = '#d89a74'; m.box(-3, 0, 7, 14, 4.4, 9, c, .06); m.box(7, 0, 6, 7, 5.4, 7, tint(c, 1.05), .06); m.box(-3, 3.2, 1.2, 12, .3, 2.8, '#7a5038'); [m.box(x, 0, 0, .3, 3.2, .3, '#7a5038') for x in (-8.6, -4.8, -1, 2.6)]
    m.F(-5.6, -4.4, 0, 2.3, 2.44, '#3c8c8c', .1); [m.F(x - .9, x + .9, 1, 2.4, z, '#ffd090', .8) for x, z in ((-7.4, 2.44), (-1.6, 2.44), (1, 2.44), (7, 2.44))]; None if far else [m.box(x, 3.7, 2.2, .24, .24, .7, '#7a5038') for x in np.arange(-9, 3.8, 1.6)]; m.lathe(-3, 2.6, .8, [(.02, 0), (.16, .1), (.02, .4)], 6, '#ffd8a0', .95); return m
@thing('hm_saguaro', 3, 1.2, 700)
def saguaro(far):
    m = M(90); L = lambda x, y, h, r: m.lathe(x, y, 0, [(r * .8, 0), (r, .4), (r, h - .5), (r * .6, h - .1), (.01, h)], 6 if far else 9, '#5a7e54'); L(0, 0, 6.4, .42); L(-1.2, 2.6, 2.6, .28); L(1.15, 2.0, 3.0, .28); [m.box(s * .6, h, 0, 1.2, .5, .5, '#527650') for s, h in ((-1, 2.6), (1, 2.0))]; return m
@thing('hm_agave', 1.8, 1.8, 260)
def agave(far): m = M(91); n = 8 if far else 16; [m.quad((-.10 * v, .05, .10 * u), (.10 * v, .05, -.10 * u), (u * .8 * q, .75 + .3 * (1 - q), v * .8 * q), (u * .82 * q, .76 + .3 * (1 - q), v * .82 * q), ['#7c9c84', '#8fae94'][i % 2], both=True) for i, (u, v, q) in enumerate((math.cos(a), math.sin(a), 1 if i % 2 else .6) for i, a in enumerate(np.linspace(0, 2 * PI, n + 1)[:-1]))]; prism(m, .9, .5, .4, 0, .3, 5, '#b8785c', top=.2); return m
@thing('hm_rock', 4, 3, 420)
def rock(far): m = M(92); [prism(m, x, z, r, -.3, h, 7, '#b4704c', (.1, .1), t, turn=q) for x, z, r, h, t, q in ((0, 0, 1.7, .9, .5, .2), (1.6, .7, 1.0, .5, .4, .8), (-1.5, .6, .9, .4, .3, .1))]; return m


# ---- the circuit's own things (tools/circuit/parts.py), in this city's colours
RACE, CREAM = '#e8743c', '#f6ecdc'
@thing('ct_stand', 12, 9, 1500)
def _st(far): m = M(93); parts.stand(m, far, ('#e8743c', '#46b8b0'), roof=CREAM, back='#5c1f48'); m.tube([(-6, 9.0, 1.05), (6, 9.0, 1.05)], AMBER, .10, WAVE); return m
for _k in range(4):
    @thing(f'ct_pit{_k}', 9, 8, 1200, glow=[11, '#ffd8b0', .45, 0])
    def _pt(far, k=_k): m = M(94 + k); parts.pit(m, far, k, '#c8a890', '#5c1f48'); m.tube([(-4.5, 4.35, -.65), (4.5, 4.35, -.65)], AMBER, .08); return m
@thing('ct_gantry', 14, 1, 1500)
def _ga(far): m = M(98); parts.gantry(m, far, 14.4, 6.8); m.word('DESERT LIGHTS CRITERIUM', 0, 7.35, -.5, .95, '#fff0dc', 'black', None, pw=.9, wide=13); m.bulbs([(-7.4, 6.72, -.56), (7.4, 6.72, -.56)], '#ffe0a0', .8, .12); m.bulbs([(-7.4, 8.86, -.56), (7.4, 8.86, -.56)], '#ffe0a0', .8, .12); return m
@thing('ct_post', 2, 1.5, 420)
def _po(far): m = M(99); parts.post(m, far); return m
@thing('ct_tyres', 3, 1, 320)
def _ty(far): m = M(100); parts.tyres(m, far, ('#5c1f48', '#ffb050')); return m
@thing('ct_mast', 3, .5, 1100, glow=[24, '#fff0dc', .9, 13])
def _ma(far): m = M(101); parts.mast(m, far); return m


# ---- small finds
def _person(m, x, z, y, coat, legs, skin='#c08a68', hat=None, h=1.75, skirt=False):
    k = h / 1.75
    if skirt: m.lathe(x, y, z, [(.62 * k, 0), (.44 * k, .5 * k), (.17 * k, 1.0 * k)], 10, legs)
    else: [m.lathe(x + s * .10 * k, y, z, [(.075 * k, 0), (.085 * k, .5 * k), (.10 * k, .9 * k)], 7, legs) for s in (-1, 1)]
    m.lathe(x, y + .88 * k, z, [(.15 * k, 0), (.14 * k, .15 * k), (.20 * k, .5 * k), (.17 * k, .58 * k), (.06 * k, .64 * k)], 9, coat); m.ball(x, y + 1.63 * k, z, .115 * k, skin, 8); m.lathe(x, y + 1.66 * k, z + .02, [(.122 * k, -.02), (.12 * k, .06 * k), (.03 * k, .12 * k)], 8, '#3a2820')
    if hat: m.lathe(x, y + 1.72 * k, z, [(.24 * k, 0), (.24 * k, .02), (.13 * k, .03), (.13 * k, .26 * k), (.01, .27 * k)], 10, hat)
@thing('fi_wedding', 6, 2.4, 520, 1)
def wedding(far):
    """a couple just married, in a long open car trailing tins"""
    m = M(110); C = '#f0a0b4'; m.box(0, .45, 0, 5.4, .62, 2.0, C, .04, .5); m.box(1.9, 1.05, 0, 1.6, .16, 1.9, C, .04, .5); m.box(-2.0, 1.05, 0, 1.4, .24, 1.9, C, .04, .5); [m.quad((-1.9 - .8, 1.3, s * .95), (-1.5, 1.3, s * .95), (-2.6, 1.3, s * .95), (-2.9, 1.95, s * .95), C, both=True) for s in (-1, 1)]; [m.lathe(x, .36, z, [(.01, -.1), (.36, -.1), (.36, .1), (.01, .1)], 10, '#f4efe4', axis='z') if False else [m.box(x + .24 * math.cos(a), .24 + .24 * math.sin(a), z, .2, .2, .2, '#24262a') for a in np.linspace(0, 5.5, 8)] for x in (-1.75, 1.75) for z in (-.95, .95)]
    m.box(1.0, 1.05, 0, .06, .5, 1.7, '#cfe0e8', 0, .8); m.box(0, .5, -1.02, 5.5, .1, .05, '#f8f4ec', 0, .8); _person(m, -.1, -.42, .55, '#2a2c38', '#2a2c38', hat='#2a2c38', h=1.7); _person(m, -.35, .42, .75, '#fbf6ee', '#fbf6ee', '#d8a080', h=1.68, skirt=True); m.lathe(-.5, 1.55, .42, [(.34, 0), (.16, .8), (.05, .95)], 8, '#ffffff'); m.ball(-.1, 2.0, .15, .15, '#e8506c', 6); m.word('JUST MARRIED', 0, .62, -1.06, .30, '#d84868', 'swing', None, pw=.7)
    [m.lathe(-3.2 - .38 * i, .02, .4 * math.sin(i * 2), [(.09, 0), (.09, .2), (.01, .2)], 6, '#d8d8d4') for i in range(5)]; m.bulbs([(-2.7, 1.36, -.98), (2.7, 1.12, -.98)], '#ffd8e4', .4, .045, GLIMMER, 0, .3); return m
@thing('fi_stilts', 2, 2, 520, 1)
def stilts(far):
    """a showman four metres tall in striped trousers, throwing up a ring of light"""
    m = M(111)
    for s in (-1, 1): [m.lathe(s * .24, .3 * j, 0, [(.10, 0), (.11, .3)], 7, ['#f6ecdc', '#d83c5c'][j % 2]) for j in range(9)]; _bar(m, (s * .2, 3.5, 0), (s * .95, 4.3, -.1), .13, '#7a3cb0'); m.ball(s * .97, 4.36, -.1, .08, '#c08a68', 5)
    m.lathe(0, 2.6, 0, [(.34, 0), (.20, .5), (.25, .95), (.1, 1.1)], 9, '#7a3cb0', .05); m.ball(0, 3.86, 0, .15, '#c08a68', 8); m.lathe(0, 3.96, 0, [(.36, 0), (.36, .03), (.17, .04), (.2, .62), (.01, .63)], 10, '#7a3cb0', .1); m.tube(ring(0, 5.0, .95, 20, -.1), GOLD, .07, RUN, 0, .3, close=True); m.stage = 1; m.tube(ring(.3, 6.6, .7, 18, -.1), HOT, .07, RUN, .3, .4, close=True); m.stage = 2; m.tube(ring(-.4, 7.9, .5, 16, -.1), AQUA, .07, RUN, .6, .5, close=True); return m
@thing('fi_tortoise', 1.6, 1, 420, 1)
def tortoise(far):
    """a desert tortoise on its way across a lit forecourt, a tiny lantern on its back"""
    m = M(112); m.lathe(0, .16, 0, [(.62, 0), (.66, .1), (.52, .34), (.26, .5), (.01, .54)], 12, '#8a6a42'); [m.lathe(.34 * math.cos(a), .42, .34 * math.sin(a), [(.16, 0), (.13, .1), (.01, .12)], 6, '#b08a54') for a in np.linspace(0, 2 * PI, 7)[:-1]]; m.lathe(0, .62, 0, [(.18, 0), (.14, .1), (.01, .12)], 6, '#b08a54'); [m.box(s * .46, 0, z * .38, .2, .24, .2, '#7a6a48') for s in (-1, 1) for z in (-1, 1)]; _bar(m, (.55, .28, 0), (.92, .46, 0), .18, '#8a7a52'); m.ball(.98, .5, 0, .14, '#8a7a52', 7); m.ball(1.06, .55, -.09, .025, '#1a1a1a', 4); m.lathe(0, .78, 0, [(.06, 0), (.13, .1), (.13, .3), (.05, .4)], 7, '#ffd080', .95); return m
@thing('fi_magician', 3, 2, 520, 1)
def magician(far):
    """a magician at his table; each lap his trick is one step further: a dove of light, then a whole flight of them, then a fountain of stars"""
    m = M(113); _person(m, .9, 0, 0, '#2c2c58', '#1f2030', hat='#1f2030', h=2.1); [_bar(m, (.9 + s * .2, 1.65, 0), (.9 + s * .75 - .3, 1.95 + .3 * (s < 0), -.35), .11, '#2c2c58') for s in (-1, 1)]; m.box(-.8, 0, 0, 1.2, 1.0, .8, '#7a2c50', .1); m.lathe(-.8, 1.0, 0, [(.2, 0), (.3, .45), (.42, .46), (.42, .5), (.28, .5)], 10, '#1f2030')
    def dove(x, y, k, c): m.tube([(x - .5 * k, y, -.1), (x - .1 * k, y + .1 * k, -.1), (x + .3 * k, y + .05 * k, -.1), (x + .55 * k, y + .2 * k, -.1)], c, .05, STILL); [m.tube([(x, y + .1 * k, -.1), (x + s * .5 * k, y + .75 * k, -.1), (x + .1 * k, y + .1 * k, -.1)], c, .05, WAVE, .3 * s, 0) for s in (-1, 1)]
    dove(-.8, 2.0, 1, '#fff4e0'); m.stage = 1; [dove(x, y, .9, c) for x, y, c in ((-2.0, 3.0, AQUA), (-.4, 3.7, PINK), (-1.4, 4.7, GOLD), (.7, 4.9, '#fff4e0'))]
    m.stage = 2; [m.tube([(-.8 + 2.4 * math.sin(a) * t, 1.5 + 6.2 * t - 2.6 * t * t * (1 + abs(math.sin(a))), -.15) for t in np.linspace(0, 1, 8)], (GOLD, HOT, AQUA)[i % 3], .06, FILL, i / 9, .06) for i, a in enumerate(np.linspace(-1.4, 1.4, 9))]; return m
