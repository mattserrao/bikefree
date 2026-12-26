"""What stands along the way: the canal's bridge, quays and barges, the old rail bridge at the wood, a windmill, pylons, the crossroads' stands and its brass band, puddles, small finds. [roubaix treatment, 25 Dec 2026]"""
import math
import numpy as np
from .forms import *
NAVY, BRASS, SKIN, SKIN2 = '#26324f', '#d9a93c', '#d49a78', '#8a5a3c'


def person(m, x=0, z=0, turn=0, y=0, k=1.0, shirt='#c8283a', legs='#26324a', hair='#3a2a20', skin=SKIN, arms=((-.25, -.2, .05), (.25, -.2, .05)), hat=None, far=False, sit=False):
    """a standing person who looks along −z; arms: where each hand is, from its shoulder (m: out, up, forward)"""
    def g():
        n = 5 if far else 9; q = 5 if far else 7
        for s in (-1, 1):
            if sit: m.rod((s * .10, .92, 0), (s * .11, .90, -.42), .085, .07, q, legs); m.rod((s * .11, .90, -.42), (s * .11, .46, -.44), .068, .05, q, legs); m.box(s * .11, .40, -.50, .10, .08, .24, '#2a2422')
            else: m.rod((s * .10, .04, 0), (s * .095, .92, 0), .058, .088, q, legs); m.box(s * .10, 0, -.05, .10, .08, .26, '#2a2422')
        m.lathe(0, .86, 0, [(.165, 0), (.155, .16), (.185, .42), (.175, .54), (.07, .62)], n, shirt); m.rod((0, 1.44, 0), (0, 1.56, -.01), .055, .055, 5, skin); m.ball(0, 1.66, -.01, .112, skin, n, sy=1.18); m.lathe(0, 1.665, .012, [(.120, 0), (.117, .07), (.07, .125), (.01, .142)], n, hat or hair)
        if hat: m.lathe(0, 1.70, -.05, [(.135, 0), (.135, .02)], n, tint(hat, .7))
        for s, h in zip((-1, 1), arms):
            S = np.array((s * .20, 1.38, 0)); E = S + np.array((h[0], h[1], -h[2])); L = np.linalg.norm(E - S); mid = (S + E) / 2 + np.array((s * .10, -.06 if h[1] < .2 else .04, .06)) * max(0, 1 - (L / .56) ** 2) ** .5 * 2.0; m.rod(S, mid, .058, .047, q, shirt); m.rod(mid, E, .046, .036, q, shirt if hat == 'x' else skin); m.ball(*E, .046, skin, 5)
    m.turned(g, x, z, turn, y, k)


# ---------------------------------------------------------------------------------------------------------------- the canal
@thing('cn_bridge', reach=3000)
def canalbridge(far):
    """a riveted bowstring bridge, its road 44 m long; y 0: the asphalt at its middle"""
    from . import plan; m = K(1100); L2, W = 21.0, 5.6; g = '#4f6a66'; n = 8 if far else 14; X = np.linspace(-L2, L2, n + 1); Y = lambda z: 5.2 * (1 - (z / L2) ** 2)
    H0 = plan.rode(plan.CANAL_M); drop = lambda z: plan.rode(plan.CANAL_M + z) - H0 + (.02 if abs(z) < 14.6 else -.09)
    E = np.linspace(-27, 27, 19); [m.face((-W, .03 + drop(a), a), (W, .03 + drop(a), a), (W, .03 + drop(b), b), (-W, .03 + drop(b), b), '#3c3936', (0, 1, 0)) for a, b in zip(E, E[1:]) if abs(a + b) / 2 > L2 - 1.6]
    for a, b in zip(X, X[1:]): m.box(0, -.95 + drop((a + b) / 2), (a + b) / 2, 2 * W + .4, .78, b - a + .02, '#565c5a'); m.face((-W, .03 + drop(a), a), (W, .03 + drop(a), a), (W, .03 + drop(b), b), (-W, .03 + drop(b), b), '#3c3936', (0, 1, 0)); m.face((-W, -.6, a), (W, -.6, a), (W, .03 + drop(a), a), (-W, .03 + drop(a), a), '#3c3936', (0, 0, -1)) if a == X[0] else None; m.face((-W, -.6, b), (W, -.6, b), (W, .03 + drop(b), b), (-W, .03 + drop(b), b), '#3c3936', (0, 0, 1)) if b == X[-1] else None; [m.face((e - .05, .045 + drop(a), a), (e + .05, .045 + drop(a), a), (e + .05, .045 + drop(b), b), (e - .05, .045 + drop(b), b), '#c9c4b8', (0, 1, 0)) for e in (0,) if int(round(a / 2.7)) % 2 == 0]
    for s in (-1, 1):
        for a, b in zip(X, X[1:]):
            m.rod((s * W, Y(a) + .15, a), (s * W, Y(b) + .15, b), .26, .26, 4, g); m.box(s * W, -.55 + drop(a), (a + b) / 2, .34, .75, b - a + .04, g)
            if abs(a) < L2 - .1: m.rod((s * W, -.2, a), (s * W, Y(a), a), .08, .08, 4, g); not far and m.rod((s * W, 0, a), (s * W, Y(b), b), .045, .045, 3, g)
        for z in np.arange(-L2 + .5, L2, 2.2 if not far else 6): m.box(s * (W - .28), -.1 + drop(z), z, .06, 1.2, .06, '#39464a')
        for y in (.45, 1.05): m.box(s * (W - .28), y, 0, .06, .06, 2 * L2, '#39464a')
        for z in (-1, 1): m.box(s * (W + .1), -4.6, z * (L2 + 1.0), 1.7, 5.7, 2.6, BRICK2); m.box(s * (W + .1), 1.1, z * (L2 + 1.0), 2.0, .3, 2.9, STONE); m.lathe(s * (W + .1), 1.4, z * (L2 + 1.0), [(.14, 0), (.09, .5), (.07, 2.2), (.02, 2.3)], 6, '#2c3436'); m.ball(s * (W + .1), 3.95, z * (L2 + 1.0), .3, '#ffe6b8', 8, .8)
    for z in (-1, 1): m.box(0, -7.4, z * (L2 + .6), 2 * W + 1.6, 6.45, 3.2, BRICK); m.box(0, -1.4, z * (L2 + .6), 2 * W + 1.8, .22, 3.4, STONE)
    for z in (-6.3, 0, 6.3): m.rod((-W, Y(z) + .1, z), (W, Y(z) + .1, z), .12, .12, 4, g) if Y(z) > 4.4 else None
    return m
@thing('cn_quay', reach=900)
def quay(far):      # 8 m of a canal's edge: old brick under a stone coping; y 0 the water, its top 1 m over it
    m = K(1101); m.wall(-4.05, 4.05, -1.0, .75, 0, BRICK2, lo=.55, n=1 if far else 2); m.box(0, .75, .35, 8.1, .3, .95, STONE); m.F(-4.05, 4.05, -.1, .35, -.02, '#3c4234')
    if not far: m.lathe(0, 1.05, .45, [(.17, 0), (.13, .32), (.22, .40), (.20, .5), (.02, .54)], 8, '#2c3032'); [m.box(-2.6, .1 + .3 * i, -.05, .5, .05, .08, '#3a3432') for i in range(3)]
    return m
def barge(k):
    def f(far):      # a freight barge of the north, 38 m: black hull, painted rail, hatches, the wheelhouse aft; y 0 the water
        m = K(1102 + k); c, d = [('#22408c', '#e8dcc0'), ('#7a2a2a', '#d8b878'), ('#2f5a4a', '#e8dcc0')][k]; Z = [-19, -18.4, -17, -14, 13, 16.5, 18.6, 19.0]; B = [.2, 1.1, 1.9, 2.5, 2.5, 2.3, 1.5, .9]
        for y0, y1, col, o in ((-.6, 1.05, '#22262a', 0), (1.05, 1.45, c, .06), (1.45, 1.56, d, .10)):
            for (a, p), (b, q) in zip(zip(Z, B), list(zip(Z, B))[1:]):
                for s in (-1, 1): m.face((s * (p + o), y0, a), (s * (q + o), y0, b), (s * (q + o), y1, b), (s * (p + o), y1, a), col, (s, 0, 0))
        for (a, p), (b, q) in zip(zip(Z, B), list(zip(Z, B))[1:]): m.face((-p, 1.3, a), (p, 1.3, a), (q, 1.3, b), (-q, 1.3, b), '#6a5a4a', (0, 1, 0))
        m.face((-1, -.6, 19), (1, -.6, 19), (1, 1.5, 19), (-1, 1.5, 19), c, (0, 0, 1)); m.box(0, 1.3, -2.0, 3.9, .75, 21.0, '#3c4448'); [m.box(0, 2.05, -11.4 + i * 2.7, 4.1, .16, 2.45, tint('#6d7a7c', .92 + .05 * (i % 3))) for i in range(8)]
        m.box(0, 1.3, 12.2, 3.9, 1.7, 5.2, d); m.box(0, 3.0, 12.2, 4.3, .14, 5.6, c); [m.box(s * 1.97, 1.95, 10.8 + 1.4 * i, .05, .65, .8, GLASS) for s in (-1, 1) for i in range(3)]; m.box(0, 1.3, 16.2, 3.0, 2.9, 2.3, c); m.box(0, 4.2, 16.2, 3.5, .14, 2.9, WHITE); m.F(-1.2, 1.2, 2.9, 3.95, 15.03, GLASS, 0, .5); [m.box(s * 1.52, 2.9, 16.2, .04, 1.0, 1.7, GLASS) for s in (-1, 1)]
        m.rod((0, 1.3, -16.4), (0, 4.6, -16.4), .06, .05, 5, d); m.box(-1.2, 3.14, 11.0, .5, .32, 1.1, '#5a7a3a'); m.box(1.2, 3.14, 13.4, .5, .32, 1.1, '#c8505a')
        for z in (-15, 14.8): [m.lathe(s * 1.7, 1.45, z, [(.12, 0), (.12, .4), (.18, .42)], 6, '#2c3032') for s in (-1, 1)]
        if k == 0:      # its crew up on the roof, cheering the race
            person(m, -1.0, 11.0, 90, 3.14, 1.05, '#f2cf1c', '#26324a', arms=((-.22, .52, .1), (.22, .50, .1)), far=far); person(m, .1, 12.4, 90, 3.14, 1.0, '#c8283a', '#3a3f45', '#8a5a34', arms=((-.30, .48, .0), (.2, -.3, .3)), far=far); person(m, .9, 13.6, 90, 3.14, .66, '#5ab4e8', '#26324a', arms=((-.22, .52, .1), (.22, .50, .1)), far=far); person(m, -.2, 9.9, 90, 3.0, 1.0, '#f4f2ea', '#5b4636', arms=((-.2, -.3, .3), (.2, -.3, .3)), far=far, sit=True)
        return m
    return f
for _k in range(3): thing(f'cn_barge{_k}', reach=1600)(barge(_k))


# ---------------------------------------------------------------------------------------------------------------- pit and plain
@thing('hp_bridge', reach=2600)
def railbridge(far):
    """the pit's old railway bridge across the road before the wood: rust and rivets on brick piers; y 0 the road"""
    m = K(1110); W, y0, h = 15.0, 6.3, 3.4; c = '#6a4634'; c2 = '#573a2e'
    for z in (-2.3, 2.3):
        m.box(0, y0, z, 2 * W + 4, .55, .5, c); m.box(0, y0 + h, z, 2 * W + 4, .45, .5, c); X = np.linspace(-W - 2, W + 2, 8 if far else 12)
        for i, (a, b) in enumerate(zip(X, X[1:])): m.rod((a, y0 + .3, z), (b, y0 + h + .2, z) if i % 2 else (b, y0 + .3, z), .15 if i % 2 else .01, .15 if i % 2 else .01, 4, c2); (i % 2 == 0) and m.rod((a, y0 + h + .2, z), (b, y0 + .3, z), .15, .15, 4, c2); m.box(a, y0, z, .28, h + .3, .42, c)
    for x in np.linspace(-W - 1, W + 1, 6 if far else 14): m.box(x, y0 - .15, 0, .34, .32, 5.0, c2)
    m.box(0, y0 + .5, 0, 2 * W + 4, .12, 4.2, '#4a3c30'); [m.box(0, y0 + .62, z, 2 * W + 4, .14, .10, '#8a8078') for z in (-.72, .72)]
    for s in (-1, 1): m.box(s * (W - 5.8), -1, 0, 2.2, y0 + .86, 6.4, BRICK2); m.box(s * (W - 5.8), y0 - .3, 0, 2.7, .35, 6.9, STONE); m.box(s * (W + 4.5), -2, 0, 8.0, y0 + 2.6, 7.4, BRICK); m.box(s * (W + 4.5), y0 + .6, 0, 8.3, .4, 7.8, STONE); m.box(s * (W + 4.5), .55, 0, 8.16, .3, 7.56, STONE); [m.box(s * (W + 4.5) + e * 3.85, y, z * 3.5, .7, .42, .5, STONE) for e in (-1, 1) for z in (-1, 1) for y in np.arange(1.2, y0 + .4, .95)]; m.box(s * (W + 4.5), 2.3, -3.74, 6.0, 1.9, .08, '#e6dfd0'); m.word('MINES' if s > 0 else 'DU NORD', s * (W + 4.5), 2.75, -3.82, 1.05 if s > 0 else .85, '#2d4a7a', bold=.18)
    for z, t in ((-2.6, -1), (2.6, 1)): m.box(0, y0 + 1.1, z, 9.0, 1.5, .10, '#e6dfd0'); m.word('ARENBERG', 0, y0 + 1.42, z + t * .08, .86, '#3a2a26', back=t > 0, bold=.17)
    return m
@thing('mn_wagon', reach=800, foot=.6)
def wagon(far):      # two coal wagons on a piece of track, left where the pit stopped
    m = K(1111)
    for z in (-.72, .72): m.box(0, .22, z, 15, .13, .09, '#7a6a5e')
    [m.box(x, .08, 0, .26, .16, 2.4, '#4a3c30') for x in np.arange(-7.2, 7.4, 1.0 if not far else 3)]
    for x in (-3.4, 3.4):
        m.box(x, .95, 0, 5.6, .3, 2.3, '#3a3634'); m.box(x, 1.25, 0, 5.4, 1.35, 2.4, '#5f3f34'); [m.box(x + e, 1.2, s * 1.22, .14, 1.45, .08, '#3a3634') for e in (-2.5, -.9, .9, 2.5) for s in (-1, 1)]; m.lathe(x, 2.5, 0, [(2.4, 0), (1.5, .45), (.2, .7)], 7, COAL); [m.lathe(x + e, .62, z, [(.02, 0), (.40, 0), (.40, .10)], 10, '#2f2b2a', axis=(0, 0, np.sign(z))) for e in (-1.7, 1.7) for z in (-.78, .78)]
    return m
@thing('fd_mill', reach=4000, foot=.5)
def windmill(far):      # a brick tower mill; its sails (fd_sails) turn before the cap
    m = K(1112); n = 10 if far else 18; m.lathe(0, -.3, 0, [(4.6, 0), (4.4, 1.2), (3.3, 13.5), (3.5, 13.8), (3.5, 14.1)], n, BRICK); m.lathe(0, 14.1, 0, [(3.6, 0), (3.4, 1.4), (1.9, 3.0), (.2, 3.6)], n, SLATE); m.F(-.7, .7, 0, 2.3, -4.52, '#e8dcc0'); [m.box(0, y, -r - .02, 1.0, 1.3, .3, WHITE) for y, r in ((4.4, 4.1), (8.4, 3.75))]; m.rod((0, 15.3, -2.4), (0, 15.3, -4.6), .22, .22, 6, WOOD); m.lathe(0, 3.4, 0, [(4.3, 0), (6.0, .02), (6.0, .16)], n, WOOD); [m.rod((5.9 * math.cos(t), 3.5, 5.9 * math.sin(t)), (5.9 * math.cos(t), 4.5, 5.9 * math.sin(t)), .05, .05, 4, WOOD) for t in np.linspace(0, 6.283, 13)]; return m
@thing('fd_sails', reach=4000)
def sails(far):
    m = K(1113)
    for i in range(4):
        t = i * math.pi / 2 + .3; u = np.array((math.cos(t), math.sin(t), 0)); v = np.array((-u[1], u[0], 0)); m.rod((0, 0, 0), u * 10.6, .17, .08, 4, WOOD); a = u * 2.2; m.quad(a + v * .1, u * 10.4 + v * .1, u * 10.4 + v * 1.75, a + v * 1.75, '#e9e2d0', both=True); [m.rod(u * r, u * r + v * 1.8, .035, .035, 3, WOOD) for r in np.arange(2.2, 10.5, 1.2 if not far else 3)]
    return m
@thing('fd_pylon', reach=4000)
def pylon(far):      # a power line's mast with its wires to the next one, 240 m on along x
    m = K(1114); c = '#6f787a'; m.lattice((0, -.5, 0), (0, 26, 0), (6.4, 1.9), 5 if far else 8, c, .13); m.lattice((0, 26, 0), (0, 41, 0), (1.9, .9), 4 if far else 6, c, .10)
    for y, w in ((28, 7.4), (33, 9.0), (38, 6.4)):
        for s in (-1, 1): m.rod((0, y, 0), (0, y + .3, s * w), .10, .06, 4, c); m.rod((0, y + 1.8, 0), (0, y + .3, s * w), .08, .05, 4, c); m.rod((0, y + .2, s * w), (0, y - 1.7, s * w), .09, .09, 4, '#a8b4b0')
        for s in (-1, 1):
            X = np.linspace(0, 240, 9 if far else 17); q = lambda x: y - 1.7 - 7.5 * (1 - (2 * x / 240 - 1) ** 2)
            for a, b in zip(X, X[1:]): m.quad((a, q(a) - .045, s * w), (b, q(b) - .045, s * w), (b, q(b) + .045, s * w), (a, q(a) + .045, s * w), '#4a5254', both=True)
    return m
@thing('fd_beets', reach=500, foot=.6)
def beets(far):
    m = K(1115); R = m.R
    for i in range(14 if far else 60): t = R.uniform(-1, 1); a = R.uniform(0, 3.14); r = 2.3 * (1 - abs(t) ** 3); h = 1.5 * (1 - abs(t) ** 3); m.ball(t * 7.5, h * math.sin(a) * .9 + .1, r * math.cos(a), R.uniform(.45, .7) * (1.8 if far else 1), tint('#8f7a60', R.uniform(.75, 1.15)), 5)
    return m
@thing('fd_tractor', reach=700, foot=.6)
def tractor(far):
    m = K(1116); c = '#2f6a9a'; n = 10 if far else 18
    for s in (-1, 1): m.lathe(s * .72, .85, 1.0, [(.05, 0), (.45, .0), (.85, .02), (.85, .40), (.45, .42), (.05, .42)], n, '#26241f', axis=(s, 0, 0)); m.lathe(s * 1.12, .85, 1.0, [(.02, .03), (.42, .03)], n, '#e0c04a', axis=(s, 0, 0)); m.lathe(s * .62, .5, -1.6, [(.05, 0), (.5, .0), (.5, .28), (.05, .28)], n, '#26241f', axis=(s, 0, 0))
    m.box(0, .8, -1.1, .9, .85, 2.4, c); m.box(0, .55, .3, .8, .5, 3.4, '#3a3f42'); m.box(0, 1.2, 1.0, 1.5, .3, 1.2, c); [m.rod((sx * .68, 1.4, z), (sx * .62, 2.75, z), .05, .05, 4, c) for sx in (-1, 1) for z in (.35, 1.55)]; m.box(0, 2.75, .95, 1.6, .12, 1.7, c); m.F(-.6, .6, 1.6, 2.7, .34, GLASS, 0, .5); m.rod((.3, 1.6, -1.2), (.3, 2.6, -1.2), .05, .05, 6, '#2c3032'); return m
@thing('fd_trailer', reach=700, foot=.7)
def trailer(far):      # a hay wagon full of people come to see the race
    m = K(1117); m.box(0, .9, 0, 2.5, .16, 6.4, WOOD); [m.lathe(s * 1.0, .5, z, [(.05, 0), (.5, 0), (.5, .24), (.05, .24)], 10, '#26241f', axis=(s, 0, 0)) for s in (-1, 1) for z in (-1.8, 1.8)]; [m.box(s * 1.2, 1.0, 0, .06, .5, 6.4, '#7a5a3a') for s in (1,)]
    for i in range(5): m.box(.45, 1.06, -2.5 + i * 1.25, 1.15, .62, 1.15, tint('#cdaa5e', .9 + .08 * (i % 3)))
    C = ['#c8283a', '#f2cf1c', '#2f6fc0', '#f4f2ea', '#2f8a5a', '#e07a2a', '#7a4a8a']
    for i in range(9): up = i % 3 != 1; person(m, -.75 + .7 * (i % 2) * (i != 4), -2.7 + i * .66, 90, 1.06 if i % 2 == 0 else 1.62, .98 if i % 4 else .72, C[i % 7], ['#26324a', '#3a3f45', '#5b4636'][i % 3], ['#3a2a20', '#7a5a34', '#1c1816'][i % 3], arms=((-.22, .52, .1), (.22, .50, .1)) if up else ((-.2, -.3, .3), (.24, .46, .1)), far=far)
    return m


# ---------------------------------------------------------------------------------------------------------------- the crossroads
def stand(k):
    def f(far):      # a frites stand: a painted cabin with a striped awning, the hatch open and lit, cones and bottles on its counter
        m = K(1120 + k); c, d, nm = [('#c8283a', '#f4f1ea', 'FRITES'), ('#f2cf1c', '#2d4a9a', 'FRITERIE'), ('#2f8a5a', '#f4f1ea', 'BUVETTE')][k]; W, D, H = 6.4, 2.5, 2.75
        m.box(0, .35, D / 2, W, .9, D, c); m.box(0, .35, D - .06, W, H - .35, .12, c); [m.box(s * (W / 2 - .06), .35, D / 2, .12, H - .35, D, c) for s in (-1, 1)]; m.box(0, H, D / 2, W + .3, .16, D + .3, d); m.F(-W / 2 + .15, W / 2 - .15, 1.25, H, D - .14, '#ffdca0', .55); m.box(0, 1.25, -.18, W + .1, .08, .6, d)
        n = 12; X = np.linspace(-W / 2 - .1, W / 2 + .1, n + 1); [m.quad((a, H, -.05), (b, H, -.05), (b, H - .55, -1.45), (a, H - .55, -1.45), c if i % 2 else d, both=True) for i, (a, b) in enumerate(zip(X, X[1:]))]; [m.quad((a, H - .55, -1.45), (b, H - .55, -1.45), (b, H - .80, -1.47), (a, H - .80, -1.47), c if i % 2 else d, both=True) for i, (a, b) in enumerate(zip(X, X[1:]))]
        m.box(0, H + .16, .1, W * .84, 1.0, .12, d); m.word(nm, 0, H + .36, .02, .62, c if k != 1 else '#f2cf1c', glow=.3, bold=.2); m.F(-W / 2 + .2, W / 2 - .2, .55, 1.1, -.02, d); [m.lathe(s * 2.2, .02, D / 2, [(.05, 0), (.34, .0), (.34, .18)], 10, '#26241f', axis=(0, 0, -1)) for s in (-1, 1)] if False else None
        [m.box(s * (W / 2 - .7), 0, D / 2, .5, .36, D - .3, '#3a3634') for s in (-1, 1)]
        if k < 2: m.lathe(W / 2 - .9, H + 1.1, .9, [(.10, 0), (.42, .95)], 8, '#e8dcc0'); [m.rod((W / 2 - .9 + .30 * math.cos(t), H + 1.75, .9 + .30 * math.sin(t)), (W / 2 - .9 + .42 * math.cos(t), H + 2.75 + .2 * math.sin(3 * t), .9 + .42 * math.sin(t)), .075, .075, 4, '#f0c040') for t in np.linspace(0, 6, 7 if far else 11)]
        if not far:
            for i in range(9): x = -2.6 + i * .64; m.lathe(x, 1.33, -.25, [(.045, 0), (.08, .16)], 6, '#f4f1ea') if i % 3 else m.lathe(x, 1.33, -.1, [(.05, 0), (.05, .2), (.02, .3)], 6, '#b8322a'); i % 3 and [m.box(x + e, 1.45, -.25, .018, .12, .018, '#f0c040') for e in (-.03, 0, .03)]
            person(m, -1.2, 1.1, 0, .35, 1.0, '#f4f1ea', '#2a2c30', arms=((-.1, -.15, .45), (.1, -.15, .45)), hat='#f4f1ea'); person(m, 1.3, 1.2, 15, .35, .97, '#f4f1ea', '#2a2c30', '#7a5a34', arms=((-.1, -.2, .4), (.25, -.3, .1)))
        return m
    return f
for _k in range(3): thing(f'rc_stand{_k}', reach=1100, foot=.7)(stand(_k))
@thing('rc_queue', reach=300, foot=.7)
def queue(far):      # people waiting, eating, talking
    m = K(1124); C = ['#2f6fc0', '#c8283a', '#f4f2ea', '#3f6a4a', '#d8a83a', '#4a5a6a', '#8a3a34']
    for i, (x, z, t) in enumerate(((0, 0, 0), (.6, .75, 10), (-.2, 1.5, -8), (.4, 2.3, 4), (-1.9, .6, 60), (-2.6, 1.0, -70), (2.4, .8, -40), (3.1, 1.3, 110))): person(m, x, z, t, 0, .95 + .07 * math.sin(i * 3), C[i % 7], ['#26324a', '#3a3f45', '#5b4636', '#2a2c30'][i % 4], ['#3a2a20', '#7a5a34', '#1c1816', '#8f8a82'][i % 4], [SKIN, SKIN2, SKIN][i % 3], arms=((-.05, -.2, .3), (.05, -.12, .32)) if i > 3 else ((-.22, -.52, .02), (.22, -.52, .02)), far=far)
    return m
@thing('rc_table', reach=260, foot=.7)
def table(far):
    m = K(1125); m.box(0, .72, 0, 2.2, .05, .7, '#b98a52'); [m.box(0, .42, z, 2.2, .05, .28, '#b98a52') for z in (-.72, .72)]; [m.box(x, 0, z, .06, .72 if z == 0 else .42, .4 if z == 0 else .22, '#4a5254') for x in (-.9, .9) for z in (-.72, 0, .72)]
    if not far: [m.lathe(x, .77, z, [(.04, 0), (.045, .15)], 6, '#e0a83a') for x, z in ((-.7, .1), (-.2, -.15), (.35, .12), (.8, -.1))]; m.lathe(.1, .77, .1, [(.09, 0), (.13, .05)], 7, '#f4f1ea')
    for i, (x, z, t) in enumerate(((-.6, .74, 0), (.3, .74, 0), (-.2, -.74, 180), (.7, -.74, 180))): person(m, x, z, t, -.46, 1.0, ['#c8283a', '#f4f2ea', '#2f6fc0', '#d8a83a'][i], '#2a3448', ['#3a2a20', '#8f8a82', '#1c1816', '#7a5a34'][i], arms=((-.1, -.25, .35), (.1, -.1, .35)), far=far, sit=True)
    return m
def musician(k):
    def f(far):      # a player of the band, standing easy, the instrument held at rest
        m = K(1130 + k); n = 8 if far else 14; at_ = dict(shirt=NAVY, legs=NAVY, hat=NAVY, far=far)
        if k == 0: person(m, arms=((-.05, -.30, .30), (.18, -.12, .30)), **at_); m.lathe(.10, .92, -.34, [(.10, 0), (.13, .12), (.10, .30), (.07, .55), (.10, .75), (.20, .95), (.34, 1.06)], n, BRASS, 0, .7); m.ring(.10, 1.12, -.36, .19, .035, n, BRASS)      # a tuba
        elif k == 1: person(m, arms=((-.22, -.52, .02), (.10, -.42, .26)), **at_); m.rod((.16, .92, -.30), (.16, .50, -.42), .022, .022, 6, BRASS); m.lathe(.16, .50, -.42, [(.025, 0), (.05, -.10), (.11, -.18)], n, BRASS, 0, .7); m.ring(.16, .78, -.35, .07, .014, 10, BRASS, axis=(1, 0, 0))      # a trumpet
        elif k == 2: person(m, arms=((-.14, -.30, .34), (.14, -.30, .34)), **at_); m.lathe(0, .98, -.24, [(.01, 0), (.44, 0), (.44, .42), (.01, .42)], n + 4, '#f4f1ea', axis=(-1, 0, 0)) if False else m.lathe(-.21, 1.06, -.52, [(.01, -.0), (.46, 0), (.46, .42), (.01, .42)], n + 4, '#c8283a', axis=(1, 0, 0)); [m.lathe(-.21 + e, 1.06, -.52, [(.47, 0), (.47, .05)], n + 4, BRASS, axis=(1, 0, 0)) for e in (0, .37)]      # the big drum
        elif k == 3: person(m, arms=((-.16, -.34, .26), (.16, -.34, .26)), **at_); m.lathe(0, .86, -.34, [(.01, 0), (.19, 0), (.19, .24), (.01, .24)], n, '#e8e2d2'); [m.lathe(0, .86 + e, -.34, [(.198, 0), (.198, .04)], n, BRASS) for e in (0, .20)]; [m.rod((s * .12, 1.06, -.30), (s * .02, 1.14, -.48), .010, .008, 4, WOOD) for s in (-1, 1)]      # a side drum
        elif k == 4: person(m, arms=((-.10, -.36, .24), (.20, -.10, .34)), **at_); m.rod((.10, 1.40, -.30), (.10, .62, -.52), .016, .016, 6, BRASS); m.rod((.19, 1.30, -.33), (.19, .62, -.52), .016, .016, 6, BRASS); m.lathe(.19, 1.30, -.33, [(.02, 0), (.04, .14), (.12, .28)], n, BRASS, 0, .7, axis=(0, 1, .25))      # a trombone
        else: person(m, arms=((-.24, -.50, .02), (.12, -.30, .30)), shirt='#c8283a', legs=NAVY, hat=NAVY, far=far); m.rod((.32, 1.08, -.30), (.34, 1.34, -.46), .010, .006, 4, '#f4f1ea')      # the one who leads them
        if not far: [m.ball(s * .20, 1.43, 0, .055, BRASS, 6) for s in (-1, 1)]; [m.ball(0, 1.02 + i * .1, -.17, .016, BRASS, 4) for i in range(4)]
        return m
    return f
for _k in range(6): thing(f'rc_band{_k}', reach=420, foot=.5)(musician(_k))
@thing('rc_dais', reach=700, foot=.7)
def dais(far): m = K(1137); m.box(0, 0, 1.6, 9.6, .55, 5.0, '#7a5a3a'); m.F(-4.8, 4.8, .02, .5, -.92, '#22408c'); [m.F(-4.6 + i * 1.02, -4.1 + i * 1.02, .1, .42, -.94, '#f4f1ea') for i in range(9)]; [m.rod((s * 4.6, .5, z), (s * 4.6, 4.0, z), .06, .06, 6, '#f4f1ea') for s in (-1, 1) for z in (-.7, 3.9)]; n = 10; X = np.linspace(-5.0, 5.0, n + 1); [m.quad((a, 4.0, -1.1), (b, 4.0, -1.1), (b * .5, 5.9, 1.6), (a * .5, 5.9, 1.6), '#22408c' if i % 2 else '#f4f1ea', both=True) for i, (a, b) in enumerate(zip(X, X[1:]))]; [m.quad((a, 4.0, 4.3), (b, 4.0, 4.3), (b * .5, 5.9, 1.6), (a * .5, 5.9, 1.6), '#22408c' if i % 2 else '#f4f1ea', both=True) for i, (a, b) in enumerate(zip(X, X[1:]))]; [m.quad((s * 5.0, 4.0, -1.1), (s * 5.0, 4.0, 4.3), (s * 2.5, 5.9, 1.6), (s * 2.5, 5.9, 1.6), '#22408c', both=True) for s in (-1, 1)]; m.box(0, 3.55, -1.12, 6.4, .55, .06, '#f4f1ea'); m.word('HARMONIE', 0, 3.64, -1.18, .38, '#c8283a', bold=.2); return m
@thing('rc_tent', reach=900, foot=.6)
def tent(far):      # a big white marquee, its sides open
    m = K(1138); W, D, H, T = 15.0, 9.0, 2.9, 5.4; [m.rod((x, 0, z), (x, H, z), .06, .06, 5, '#c8ccc8') for x in np.linspace(-W / 2, W / 2, 4) for z in (0, D)]; [m.face((-W / 2, H, z), (W / 2, H, z), (W / 2, T, D / 2), (-W / 2, T, D / 2), '#f2efe6', (0, 1, t)) for z, t in ((0, -1), (D, 1))]; [m.face((-W / 2, H - .02, z), (W / 2, H - .02, z), (W / 2, T - .05, D / 2), (-W / 2, T - .05, D / 2), '#d8cfb8', (0, -1, -t)) for z, t in ((0, -1), (D, 1))]; [m.tri((s * W / 2, H, 0), (s * W / 2, H, D), (s * W / 2, T, D / 2), '#e6e0d0', (s, 0, 0)) for s in (-1, 1)]; n = 15; [m.F(-W / 2 + i, -W / 2 + i + 1, H - .45, H + .02, -.02, ['#c8283a', '#f4f1ea'][i % 2]) for i in range(n)]; m.quad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), '#ddd6c4', both=True)
    m.box(0, 0, D - 1.6, 9, 1.05, .6, WOOD); [m.ball(x, 2.55, D / 2, .16, '#ffe6b8', 6, .9) for x in (-5, 0, 5)]
    if not far: [m.lathe(-3.6 + i * .8, 1.05, D - 1.6, [(.05, 0), (.05, .22), (.02, .32)], 5, ['#6a3a20', '#e0a83a', '#3f6a4a'][i % 3]) for i in range(10)]
    return m
def flagpole(k):
    def f(far):      # a tall flag among the crowd, its cloth caught in the wind
        m = K(1141 + k); m.rod((0, 0, 0), (0, 8.6, 0), .05, .035, 5, '#d8d4c8'); B = [('#22408c', '#f4f5f0', '#c8283a'), ('#f2cf1c', '#f2cf1c', '#2d4a9a'), ('#c8283a', '#f4f5f0', '#c8283a'), ('#2f6fc0', '#f4f5f0', '#2f6fc0')][k]; n = 9; z = lambda x: .22 * math.sin(x * 2.6 + k) * x / 3; X = np.linspace(0, 3.2, n + 1)
        [m.quad((a, 6.6 - .06 * a * a, z(a)), (b, 6.6 - .06 * b * b, z(b)), (b, 8.5 - .05 * b * b, z(b)), (a, 8.5 - .05 * a * a, z(a)), B[min(2, i // 3)], both=True) for i, (a, b) in enumerate(zip(X, X[1:]))]; return m
    return f
for _k in range(4): thing(f'rc_flag{_k}', reach=700, foot=.2)(flagpole(_k))
@thing('rc_car', reach=420, foot=.9)
def car(far):      # an old French hatchback, no make's own
    m = K(1146); n = 8 if far else 14
    def body():
        P = [(-.80, .32), (-.84, .62), (-.78, .86), (.78, .86), (.84, .62), (.80, .32)]
        for (a, b), (c, d) in zip(P, P[1:]): m.quad((a, b, -1.85), (a, b, 1.85), (c, d, 1.85), (c, d, -1.85), '#ffffff'); 
        for z, t in ((-1.85, -1), (1.85, 1)): m.face((-.80, .32, z), (.80, .32, z), (.80, .84, z), (-.80, .84, z), '#ffffff', (0, 0, t))
        for s in (-1, 1): m.face((s * .82, .32, -1.85), (s * .82, .32, 1.85), (s * .80, .86, 1.85), (s * .80, .86, -1.85), '#ffffff', (s, 0, 0))
        m.face((-.62, 1.42, -.45), (.62, 1.42, -.45), (.62, 1.42, 1.25), (-.62, 1.42, 1.25), '#ffffff', (0, 1, 0))
    m.paint(body); m.face((-.76, .86, -1.05), (.76, .86, -1.05), (.62, 1.42, -.45), (-.62, 1.42, -.45), '#2c363c', (0, .5, -1), 0, .6); m.face((-.76, .86, 1.8), (.76, .86, 1.8), (.62, 1.42, 1.25), (-.62, 1.42, 1.25), '#2c363c', (0, .5, 1), 0, .6); [m.face((s * .78, .86, -1.05), (s * .78, .86, 1.8), (s * .63, 1.42, 1.25), (s * .63, 1.42, -.45), '#2c363c', (s, .3, 0), 0, .6) for s in (-1, 1)]
    [m.lathe(s * .70, .32, z, [(.02, 0), (.32, 0), (.32, .16), (.02, .16)], n, '#232323', axis=(s, 0, 0)) for s in (-1, 1) for z in (-1.15, 1.15)]; [m.box(s * .58, .60, -1.87, .24, .16, .05, '#f4f1ea', glow=.2) for s in (-1, 1)]; [m.box(s * .62, .60, 1.87, .18, .16, .05, '#b8322a') for s in (-1, 1)]; m.box(0, .36, -1.88, 1.5, .14, .08, '#8a9094'); return m
@thing('rc_screen', reach=900, foot=.6)
def screen(far):      # the big screen: the race as the helicopter sees it, three riders on a ribbon of stones between fields
    m = K(1147); [m.lattice((x, 0, .4), (x, 7.4, .4), (.8, .7), 4, '#5d6a6c', .06) for x in (-4.4, 4.4)]; m.box(0, 2.5, .2, 9.4, 5.3, .5, '#1c2024'); z = -.08; m.F(-4.4, 4.4, 2.8, 7.5, z, '#6f8a3a', .5); m.F(-4.4, 4.4, 6.0, 7.5, z - .005, '#8a9aa8', .5); m.quad((.9, 2.8, z - .01), (-2.6, 2.8, z - .01), (.05, 6.0, z - .01), (.45, 6.0, z - .01), '#a59a86', .55); m.quad((4.4, 2.8, z - .012), (2.0, 2.8, z - .012), (.8, 6.0, z - .012), (4.4, 6.0, z - .012), '#d8c02c', .5)
    for x, y, c, k in ((-.8, 3.3, '#f07a24', 1.0), (.1, 4.0, '#c8283a', .7), (-.2, 4.6, '#2f6fc0', .5)): m.F(x - .16 * k, x + .16 * k, y, y + .75 * k, z - .02, '#26292b', .3); m.F(x - .24 * k, x + .24 * k, y + .55 * k, y + 1.1 * k, z - .025, c, .6); m.F(x - .13 * k, x + .13 * k, y + 1.08 * k, y + 1.32 * k, z - .025, '#f4f1ea', .6)
    m.F(-4.2, -1.2, 6.9, 7.35, z - .02, '#22408c', .5); m.word('8 KM', -2.7, 6.97, z - .03, .3, '#f4f1ea', glow=.7, bold=.2); return m
@thing('rc_bales', reach=320, foot=.8)
def bales(far): m = K(1139); [m.box(x, y, 0, 1.15, .52, .62, tint('#cdaa5e', k)) for x, y, k in ((-1.2, 0, .95), (0, 0, 1.02), (1.2, 0, .9), (-.6, .52, 1.0), (.6, .52, .94))]; return m
@thing('rc_flagpole', reach=700, foot=.4)
def bigflag(far): m = K(1140); m.rod((0, 0, 0), (0, 9.0, 0), .06, .04, 6, '#d8d4c8'); return m


# ---------------------------------------------------------------------------------------------------------------- streets
@thing('tw_lamp', reach=420, foot=.5)
def lamp(far): m = K(1150); n = 6 if far else 10; m.lathe(0, 0, 0, [(.26, 0), (.24, .3), (.12, .55), (.075, 1.0), (.06, 3.9), (.10, 4.0)], n, '#2c3a36', 0, .3); m.lathe(0, 4.0, 0, [(.12, 0), (.24, .55)], 4 if far else 6, '#ffd9a0', .85); m.lathe(0, 4.55, 0, [(.30, 0), (.06, .26), (.02, .4)], 4 if far else 6, '#2c3a36'); return m
def bunting(W):
    def f(far):
        m = K(1151); X = np.linspace(-W / 2, W / 2, 9); y = lambda x: -.9 * (1 - (2 * x / W) ** 2); [m.quad((a, y(a) - .012, 0), (b, y(b) - .012, 0), (b, y(b) + .012, 0), (a, y(a) + .012, 0), '#e8e4da', both=True) for a, b in zip(X, X[1:])]; C = ['#c8283a', '#f4f1ea', '#22408c', '#f2cf1c']; n = int(W / .62)
        for i in range(n): x = -W / 2 + (i + .5) * W / n; m.tri((x - .2, y(x), 0), (x + .2, y(x), 0), (x, y(x) - .5, .05), C[i % 4], (0, 0, -1)); m.tri((x - .2, y(x), 0), (x + .2, y(x), 0), (x, y(x) - .5, .05), C[i % 4], (0, 0, 1))
        return m
    return f
thing('tw_bunting', reach=420)(bunting(14.2)); thing('tw_bunting2', reach=460)(bunting(21.0))
@thing('tw_bench', reach=160, foot=.8)
def bench(far): m = K(1153); [m.box(0, .45, z, 1.7, .05, .11, WOOD) for z in (-.14, 0, .14)]; [m.box(0, y, .22, 1.7, .10, .05, WOOD) for y in (.62, .80)]; [m.box(x, 0, .05, .07, .9 if False else .46, .42, '#2c3436') for x in (-.7, .7)]; return m
@thing('tw_tub', reach=200, foot=.9)
def tub(far):
    m = K(1154); m.lathe(0, 0, 0, [(.36, 0), (.46, .5), (.48, .55), (.40, .55)], 7 if far else 12, '#7a5a44'); R = m.R
    for i in range(6 if far else 18): a, r = R.uniform(0, 6.28), .4 * R.random() ** .5; m.ball(r * math.cos(a), .62 + R.uniform(0, .22), r * math.sin(a), R.uniform(.09, .16), ['#c8283a', '#4a7a3a', '#f2cf1c', '#4a7a3a', '#f4f1ea', '#5a8a44'][i % 6], 5)
    return m
def wallad(k):
    def f(far):      # an old painted wall: a name in faded letters on a coloured field, for blank gables
        m = K(1156 + k); t, c, d = [('CHICOREE DU NORD', '#2d4a7a', '#e8dcc0'), ('BONNE BIERE', '#7a2a24', '#f0dca8'), ('SAVON BLANC', '#e2d6b8', '#2f5a4a'), ('LAINES ET FIL', '#c9a05a', '#5a2a24')][k]; m.box(0, 0, 0, 7.4, 4.4, .06, c); [m.box(0, y, -.04, 7.0, .08, .04, d) for y in (.25, 4.05)]; w = t.split(' '); a, b = (w[0], ' '.join(w[1:])); m.word(a, 0, 2.35, -.06, 1.15 if len(a) < 7 else .82, d, bold=.17); m.word(b, 0, .85, -.06, .95 if len(b) < 7 else .72, d, bold=.17); return m
    return f
for _k in range(4): thing(f'tw_ad{_k}', reach=600)(wallad(_k))
def puddle(k):
    def f(far):      # standing water on the stones, the sky in it
        m = K(1160 + k); R = np.random.default_rng(40 + k); n = 10 if far else 24; r = [.62, .85, .5, 1.05][k]; P = [(r * (1 + .28 * math.sin(2 * t + k) + .16 * math.sin(5 * t + 2 * k)) * math.cos(t) * .5, r * (1 + .24 * math.sin(3 * t + k)) * math.sin(t) * 1.9) for t in np.linspace(0, 6.283, n + 1)[:-1]]; I = [i for j in range(n) for i in (0, (j + 1) % n + 1, j + 1)]; m.add([(0, -.012, 0)] + [(x * 1.16, -.012, z * 1.09) for x, z in P], [(0, 1, 0)] * (n + 1), rgb('#4b4640'), I, 0, .25); m.add([(0, 0, 0)] + [(x, 0, z) for x, z in P], [(0, 1, 0)] * (n + 1), rgb('#33302c'), I, 0, .72); return m
    return f
for _k in range(4): thing(f'pd_{_k}', reach=150)(puddle(_k))


# ---------------------------------------------------------------------------------------------------------------- small finds
@thing('fd_tower', reach=5000, foot=.5)
def watertower(far):      # a water tower of the plain: a concrete stem that opens into a bowl, a door, a ring of windows
    m = K(1170); n = 12 if far else 26; m.lathe(0, 0, 0, [(3.4, -1), (3.0, .5), (2.3, 6), (2.1, 17), (2.6, 21), (5.2, 25.5), (8.2, 28.6), (8.4, 29.4), (8.4, 33.6), (8.7, 33.8), (8.7, 34.4), (5.0, 36.0), (.2, 36.8)], n, '#c4bcab'); m.lathe(0, 30.0, 0, [(8.47, 0), (8.47, 2.6)], n, '#2d4a7a'); m.lathe(0, 24.6, 0, [(4.95, 0), (5.2, .5)], n, '#8f8778'); m.F(-.7, .7, .1, 2.5, -3.35, '#2f4a3a')
    for t in np.linspace(0, 6.283, 13)[:-1]: m.rod((2.9 * math.cos(t), 1, 2.9 * math.sin(t)), (2.12 * math.cos(t), 17, 2.12 * math.sin(t)), .16, .13, 4, '#b3ab9a')
    m.rod((0, 36.6, 0), (0, 42, 0), .09, .04, 4, '#5a6064'); return m
@thing('fd_strawbike', reach=2200, foot=.6)
def strawbike(far):      # a bicycle as high as a house, built of straw by the farmers for the race to see; its front looks along -z
    m = K(1171); c, d = '#d8b24a', '#b98f34'; n = 12 if far else 24
    for x in (-5.2, 5.2):
        P = [(x + 3.9 * math.cos(t), 4.3 + 3.9 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)]
        for k, ((a, b), (e, f)) in enumerate(zip(P, P[1:])): m.rod((a, b, 0), (e, f, 0), .52, .52, 6, c if k % 2 else d)
        for t in np.linspace(0, math.pi, 5)[:-1]: m.rod((x - 3.5 * math.cos(t), 4.3 - 3.5 * math.sin(t), 0), (x + 3.5 * math.cos(t), 4.3 + 3.5 * math.sin(t), 0), .09, .09, 4, '#7a5a34')
    for a, b, r in (((-5.2, 4.3), (-.9, 4.0), .4), ((-.9, 4.0), (-2.6, 10.2), .42), ((-5.2, 4.3), (-2.2, 9.0), .34), ((-2.3, 9.4), (4.0, 10.0), .42), ((-.9, 4.0), (4.2, 9.2), .42), ((5.2, 4.3), (3.7, 11.4), .42), ((3.7, 11.4), (5.4, 11.7), .34), ((5.4, 11.7), (5.7, 10.4), .30), ((-3.7, 10.5), (-1.4, 10.6), .42)): m.rod((*a, 0), (*b, 0), r, r, 6, c)
    m.lathe(-.9, 4.0, -.3, [(1.0, 0), (1.0, .6), (.01, .6)], 14, d, axis=(0, 0, 1)); return m
@thing('fn_pony', reach=600, foot=.6)
def pony(far):      # an old pit pony, grey about the muzzle, looking over its fence
    m = K(1170); c = '#4a372c'; n = 7 if far else 11; m.lathe(0, 1.02, .72, [(.05, 0), (.34, .12), (.40, .5), (.36, 1.0), (.38, 1.35), (.10, 1.55)], n, c, axis=(0, .02, -1)); [m.rod((sx * .20, .05, z), (sx * .22, .95, z), .062, .12, 6, c) for sx in (-1, 1) for z in (-.55, .52)]; [m.lathe(sx * .20, 0, z, [(.085, 0), (.065, .12)], 6, '#2a2220') for sx in (-1, 1) for z in (-.55, .52)]; m.rod((0, 1.18, -.68), (0, 1.72, -1.10), .26, .16, n, c); m.rod((0, 1.76, -1.02), (0, 1.40, -1.58), .16, .09, n, c); m.ball(0, 1.38, -1.60, .095, '#9a8f84', 7); [m.rod((sx * .08, 1.86, -1.02), (sx * .10, 2.02, -1.02), .045, .01, 4, c) for sx in (-1, 1)]
    for i in range(9): t = i / 8; m.ball(0, 1.42 + .46 * t, -.62 - .42 * t, .10, '#2a201b', 5)
    m.ball(.05, 1.80, -1.24, .08, '#2a201b', 5); [m.rod((0, 1.25, .86), (.04 * i, .45, 1.02), .05, .02, 4, '#2a201b') for i in (-1, 0, 1)]; [m.ball(sx * .115, 1.68, -1.26, .022, '#0f0c0a', 5, 0, .8) for sx in (-1, 1)]
    [m.box(x, 0, -2.1, .12, 1.35, .12, '#8a7a66') for x in (-3, -1, 1, 3)]; [m.box(0, y, -2.12, 6.4, .10, .05, '#8a7a66') for y in (.55, 1.1)]; return m
@thing('fn_wheel', reach=500)
def brokenwheel(far):      # a bent wheel hung on a farm's wall, over a jersey put out to dry
    m = K(1171); n = 14 if far else 30
    for i in range(n):
        t0, t1 = i / n * 6.283, (i + 1) / n * 6.283; q = lambda t: (.95 * math.cos(t) * (1 - .14 * (math.sin(t) > .7)), 2.7 + .95 * math.sin(t) * (1 - .10 * (math.cos(t) > .3)), -.14 - .10 * math.sin(2 * t)); m.rod(q(t0), q(t1), .045, .045, 5, '#26292b'); i % 2 and m.rod((0, 2.7, -.14), q(t0), .012, .012, 3, '#c8ccc8')
    m.lathe(0, 2.7, -.26, [(.09, 0), (.09, .24)], 8, '#8a9094', axis=(0, 0, 1)); m.box(0, 3.75, -.1, .08, .08, .3, '#3a3432'); m.quad((1.5, 1.5, -.12), (2.6, 1.5, -.12), (2.7, 2.7, -.10), (1.4, 2.7, -.10), '#e8dcc0', both=True); m.quad((1.5, 1.9, -.13), (2.62, 1.9, -.13), (2.66, 2.25, -.12), (1.46, 2.25, -.12), '#2f6fc0', both=True); [m.quad((2.05 + s * .55, 2.70, -.11), (2.05 + s * .55, 2.35, -.12), (2.05 + s * .95, 2.05, -.12), (2.05 + s * 1.05, 2.30, -.11), '#e8dcc0', both=True) for s in (-1, 1)]; m.rod((1.1, 2.72, -.1), (3.0, 2.72, -.1), .02, .02, 4, '#8a7a66'); return m
@thing('fn_shoulders', reach=500, foot=.6)
def shoulders(far): m = K(1172); person(m, 0, 0, 0, 0, 1.06, '#3f6a8a', '#3a3f45', arms=((-.05, .10, .22), (.05, .10, .22)), far=far); person(m, 0, .06, 0, .74, .74, '#f2cf1c', '#c8283a', '#7a5a34', arms=((-.30, .55, .05), (.30, .55, .05)), far=far, sit=True); m.rod((.44, 2.45, 0), (.62, 3.35, 0), .016, .016, 4, WOOD); m.quad((.62, 3.35, 0), (1.35, 3.25, .06), (1.30, 2.85, .06), (.54, 2.95, 0), '#f4f1ea', both=True); m.quad((.62, 3.35, -.01), (.88, 3.32, .01), (.82, 2.92, .01), (.54, 2.95, -.01), '#22408c', both=True); return m
@thing('fn_fallen', reach=400, foot=.8)
def fallen(far):      # riders lying in the grass where they stopped, bicycles beside them
    m = K(1173)
    def bike(x, z, turn, c):
        def g():
            for q in (-.5, .5): m.ring(q, .06, 0, .33, .022, 10 if far else 18, '#26292b', axis=(0, 1, .05), sides=4)
            P = {'r': (.5, .08, 0), 'b': (.06, .08, .10), 's': (.18, .1, -.42), 'h': (-.34, .1, -.40), 'f': (-.5, .08, 0)}; [m.rod(P[a], P[b], .022, .02, 5, c) for a, b in ('rb', 'rs', 'bs', 'bh', 'sh', 'hf')]; m.box(.2, .08, -.52, .24, .05, .10, '#1c1c1e'); m.rod((-.34, .1, -.40), (-.44, .1, -.60), .015, .015, 4, '#1c1c1e')
        m.turned(g, x, z, turn)
    for x, z, t, c, s in ((0, 0, 10, '#c8283a', '#f2cf1c'), (2.6, .8, 70, '#2f6fc0', '#e8dcc0'), (-2.4, 1.2, -50, '#2f8a5a', '#c8283a')):
        bike(x + .9, z - .7, t + 30, c); i = len(m.V); person(m, 0, 0, 0, 0, 1.0, s, '#26282c', '#f4f1ea', arms=((-.30, -.3, .02), (.32, .2, .05)), far=far); a = math.radians(-90); b = math.radians(t)
        for j in range(i, len(m.V)):
            for A, o in ((m.V, 1), (m.N, 0)): p = np.array(A[j]); p = np.array((p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a))); p = np.array((p[0] * math.cos(b) + p[2] * math.sin(b), p[1], -p[0] * math.sin(b) + p[2] * math.cos(b))); A[j] = p + (np.array((x, .17, z)) if o else 0)
    return m
@thing('vd_podium', reach=500, foot=.7)
def podium(far): m = K(1174); [m.box(x, 0, 0, 2.2, h, 1.8, WHITE) for x, h in ((-2.25, .7), (0, 1.05), (2.25, .45))]; [m.word(t, x, h * .32, -.93, h * .5, '#22408c', bold=.2) for x, h, t in ((-2.25, .7, '2'), (0, 1.05, '1'))]; m.box(0, 0, 2.0, 10.5, 4.6, .3, '#22408c'); m.box(0, 4.6, 2.0, 10.8, .3, .5, WHITE); m.word('ROUBAIX', 0, 2.7, 1.82, 1.05, '#f4f1ea', bold=.17, glow=.15); [m.F(-5 + i * 1.0, -4.5 + i * 1.0, .1, 1.9, 1.83, '#c8283a') for i in range(11)] if False else None; m.lathe(4.2, .0, .3, [(.35, 0), (.42, .5)], 10, '#7a5a44'); [m.ball(4.2 + .3 * math.cos(t), .7, .3 + .3 * math.sin(t), .2, ['#c8283a', '#f2cf1c'][i % 2], 5) for i, t in enumerate(np.linspace(0, 6, 7))]; return m
