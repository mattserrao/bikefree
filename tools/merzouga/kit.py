#!/usr/bin/env python3
"""[merzouga treatment, 26 Dec 2026] What belongs to the road to the dunes, as a street kit: mz_well the great well with its trough, mz_khaima0–1 nomads' black tents, mz_camel0–2 camels lying down, mz_fennec, mz_flam0–3 flamingos wading, mz_slide a boy on a board, mz_porte the one doorway left of a ksar, mz_wall0–2 its stumps,
mz_dates heaps of dates, mz_sacks, mz_reed 8 m of reed roof over a street, mz_melons, mz_lampe a lantern in the sand, mz_white a white camp tent, mz_carpet 6 m of carpets laid out, mz_rocks0–3 black stones, mz_sign, mz_door a tent's carpet wall, mz_trough. Others are copied as they are from Marrakech, Tichka, Cairo and the Dadès.
      python3 tools/merzouga/kit.py      → models/merzouga/street.json, models/merzouga/old.json (what stays in use of models/maghreb/sahara.json)"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import marrakech.kit as MK
from marrakech.kit import M, lantern, robe, tint, two, WHITE, SAF, RED, COB, REED, WOOD, CREAM, TURQ, BRASS
P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT, GLOW = {}, {}, {}, {}
INDIGO, NIGHT, SAND, HAIR, EARTH = '#2a3f8f', '#1c2850', '#d9a06e', '#2a211c', '#b07a52'


def thing(name, reach=120, foot=.6, glow=None):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; glow and GLOW.__setitem__(name, glow); return fn
    return f


# ---------------------------------------------------------------------------------------------------------------- the well
@thing('mz_well', 900, .5)
def well(far):      # a ring of stone, a frame of palm trunks with its wheel, rope and skin; a long trough brim-full
    m = M(1); s = 18 if not far else 9; R = m.R; m.lathe(0, 0, 0, [(3.6, 0), (3.5, .28), (2.3, .34)], s, '#b98f68')
    for j in range(3 if not far else 1):
        n = 15; h = .36 if not far else 1.1
        for i in range(n if not far else 9): a = (i + .5 * (j % 2)) / (n if not far else 9) * 6.2832; m.box(math.sin(a) * 1.95, .3 + j * h, math.cos(a) * 1.95, .84 if not far else 1.4, h - .02, .52, tint('#a98260', R.uniform(.82, 1.18)), yaw=a)
    m.lathe(0, 1.1, 0, [(1.7, 0), (.01, .01)], s, '#1d1713'); [m.rod((q * 2.1, .2, 0), (q * .5, 5.4, 0), .17, .13, 7, '#6e4d33') for q in (-1, 1)]; m.rod((-1.0, 5.0, 0), (1.0, 5.0, 0), .12, .12, 6, '#5a3d28'); m.lathe(-.16, 4.75, 0, [(.02, 0), (.5, 0), (.42, .16), (.5, .32), (.02, .32)], 12 if not far else 7, '#7a5636', axis=(1, 0, 0))
    m.rod((0, 4.3, -.45), (0, 1.9, -.5), .025, .025, 4, '#d8c098'); m.lathe(0, 1.35, -.5, [(.05, 0), (.24, .15), (.27, .5), (.12, .62)], 8, '#3a2820'); m.rod((0, 4.9, .45), (3.6, 1.2, 3.4), .022, .022, 4, '#d8c098')
    m.box(-7.4, 0, -1.0, 9.0, .72, 1.5, '#a07a58'); m.box(-7.4, .64, -1.0, 8.5, .1, 1.08, '#5f9aa6', gloss=1); [robe(m, x, z, y, far, i, arms='fwd', k=1.06, **({'hat': c})) for i, (x, z, y, c) in enumerate(((2.7, -.9, 60, WHITE), (3.8, 3.3, 215, INDIGO), (4.6, 4.1, 215, RED), (-2.6, 1.9, 120, INDIGO)))]
    return m


def khaima(k):
    def f(far):      # low black goat hair on poles, its long side open to the road, stripes of ochre, rugs and cushions within
        m = M(10 + k); W, D = ((13., 7.5), (10., 6.5))[k]; n = 9 if not far else 5; X = np.linspace(-W / 2, W / 2, n); pk = lambda x: 1.75 + 1.35 * max(0, 1 - abs(abs(x) - W * .20) / (W * .26)) ** 1.2 * (1 if k == 0 else .85)
        for a, b in zip(X[:-1], X[1:]):
            lo = lambda x: 1.55 + .22 * math.cos(x * 2.1); c = tint(HAIR, m.R.uniform(.85, 1.25)); m.quad((a, lo(a), -D / 2), (b, lo(b), -D / 2), (b, pk(b), 0), (a, pk(a), 0), c, both=True); m.quad((a, pk(a), 0), (b, pk(b), 0), (b, .25, D / 2), (a, .25, D / 2), c, both=True); m.quad((a, lo(a) - .16, -D / 2 - .02), (b, lo(b) - .16, -D / 2 - .02), (b, lo(b) + .02, -D / 2), (a, lo(a) + .02, -D / 2), ('#c98a3a', '#a8432f')[k], both=True)
            if not far: m.quad((a, (lo(a) + pk(a)) / 2 + .03, -D / 4 - .1), (b, (lo(b) + pk(b)) / 2 + .03, -D / 4 - .1), (b, (lo(b) + pk(b)) / 2 + .13, -D / 4 + .16), (a, (lo(a) + pk(a)) / 2 + .13, -D / 4 + .16), '#8a6a48', both=True)
        for x in (-W * .46, -W * .20, W * .20, W * .46): m.rod((x, 0, -D / 2), (x, 1.75, -D / 2), .05, .045, 5, '#7a5636'); m.rod((x, 1.7, -D / 2), (x * 1.12, 0, -D / 2 - 2.4), .018, .018, 3, '#c9b08a')
        m.box(0, 0, .2, W * .82, .05, D * .7, '#8f2f2a'); m.box(-W * .18, .05, .2, W * .3, .02, D * .6, '#d08a3a'); [m.box(-W * .36 + i * 1.35, .05, D * .26, 1.15, .36, .7, (RED, SAF, INDIGO, '#7a2a4a', TURQ)[i % 5]) for i in range(int(W * .72 / 1.35))]
        m.lathe(-.4, .06, -.7, [(.02, .2), (.55, .2), (.55, .26), (.02, .27)], 12, BRASS, 0, .8); m.lathe(-.4, .33, -.7, [(.13, 0), (.19, .12), (.10, .26), (.02, .34)], 8, '#d8d4c8', 0, 1); [robe(m, x, .9, y, far, i, sit=1, hat=(INDIGO, WHITE, INDIGO)[i]) for i, (x, y) in enumerate(((-2.3, -30), (1.2, 25), (2.6, 10)))]; return m
    return f
for _k in range(2): thing(f'mz_khaima{_k}', 1300, .3)(khaima(_k))


def camel(k):
    def f(far):      # lying down, legs folded under, a saddle of rugs on the hump
        m = M(20 + k); C = ('#a08262', '#8c6d50', '#b39a7c')[k]; s = 10 if not far else 6; B = lambda x, y, z, r, sy=1, sz=1, c=C: (lambda n: [m.V.__setitem__(i, np.array([m.V[i][0], m.V[i][1], (m.V[i][2] - z) * sz + z])) for i in range(n, len(m.V))])((lambda n: (m.ball(x, y, z, r, c, s, sy=sy), n)[1])(len(m.V)))
        B(0, .74, .05, .50, 1.0, 2.05); B(0, 1.24, .1, .34, 1.15, 1.2); B(0, .70, -.86, .38, 1.12, 1.35); [(m.rod((q * .38, .62, z), (q * .60, .20, z + (-.62 if z < 0 else .42)), .17, .10, s - 2, tint(C, .92)), m.rod((q * .60, .17, z + (-.62 if z < 0 else .42)), (q * .46, .10, z + (.10 if z < 0 else -.36)), .095, .07, s - 3, tint(C, .82))) for q in (-1, 1) for z in (-.62, .72)]
        pts = [(0, .85, -1.15), (0, 1.05, -1.62), (0, 1.50, -1.86), (0, 2.02, -1.80)]; [m.rod(a, b, r0, r1, s - 2, C) for a, b, r0, r1 in zip(pts, pts[1:], (.25, .165, .13), (.165, .13, .12))]; B(0, 2.10, -1.97, .165, .92, 1.7); B(0, 2.00, -2.28, .115, .9, 1.4, tint(C, .85)); [m.ball(q * .13, 2.19, -2.03, .035, '#1a1210', 5) for q in (-1, 1)]; [m.lathe(q * .14, 2.26, -1.82, [(.045, 0), (.05, .06), (.005, .15)], 5, C) for q in (-1, 1)]
        m.rod((0, .8, 1.02), (.10, .35, 1.22), .05, .03, 5, tint(C, .8)); K = (RED, INDIGO, SAF)[k]; m.lathe(0, 1.12, .1, [(.66, 0), (.60, .28), (.44, .44), (.30, .47)], s + 2, K); m.lathe(0, 1.10, .1, [(.675, 0), (.67, .09)], s + 2, CREAM); m.lathe(0, 1.55, .1, [(.30, 0), (.34, .10), (.12, .16), (.1, .02)], s, ('#e0c080', RED, INDIGO)[k]); m.rod((0, 1.85, .32), (0, 1.55, .32), .05, .05, 4, WOOD)
        if not far: [m.ball(q * .66, .98 - .02 * j, .1 + (j - 2) * .27, .05, (SAF, RED, WHITE)[j % 3], 4) for q in (-1, 1) for j in range(5)]
        return m
    return f
for _k in range(3): thing(f'mz_camel{_k}', 420, .9)(camel(_k))


@thing('mz_fennec', 260, .5)
def fennec(far):      # a desert fox sitting up, ears first; larger than life
    m = M(24); C = '#a8683a'; s = 9 if not far else 5; m.lathe(0, 0, .12, [(.30, 0), (.34, .18), (.25, .46), (.14, .66)], s, C); m.lathe(0, .06, -.10, [(.16, 0), (.17, .3), (.12, .55)], s, '#e2bd94'); [m.rod((q * .10, .5, -.12), (q * .11, .0, -.22), .055, .045, 5, C) for q in (-1, 1)]; m.ball(0, .82, -.04, .19, C, s, sy=.9); m.lathe(0, .77, -.16, [(.10, 0), (.055, .12), (.02, .2)], 6, '#e2bd94', axis=(0, -.15, -1)); m.ball(0, .745, -.37, .026, '#1a1210', 5); [m.ball(q * .085, .87, -.19, .026, '#1a1210', 5) for q in (-1, 1)]
    for q in (-1, 1): a, b, c, t = (q * .06, .93, -.02), (q * .22, .88, .0), (q * .15, .9, .06), (q * .25, 1.36, .02); m.quad(a, b, t, t, '#f0c9a0', both=True); m.quad(a, c, t, t, C, both=True); m.quad(b, c, t, t, C, both=True); m.quad((q * .09, .95, -.035), (q * .19, .92, -.03), (q * .235, 1.28, -.0), (q * .235, 1.28, 0), '#e08f78', both=True)
    for i in range(6 if not far else 3): t = i / 5; m.ball(.28 + .16 * math.sin(t * 2.6), .10, .28 - .55 * t, .12 - .055 * t, C if t < .8 else '#3a2a20', 6)
    return m


def flamingo(k):
    def f(far):      # a small party, each in its own bend: feeding, preening, looking out
        m = M(30 + k); R = m.R; n = (5, 7, 6, 8)[k]
        for i in range(n):
            x, z, a = R.uniform(-3.4, 3.4), R.uniform(-2.2, 2.2), R.uniform(0, 6.28); c, s = math.cos(a), math.sin(a); T = lambda u, v, w: (x + u * c + w * s, v, z - u * s + w * c); K = tint('#f0a4a0', R.uniform(.92, 1.1)); feed = (i + k) % 3 == 0; g = 7 if not far else 4
            [m.rod(T(q * .07, -.35, .04 * q), T(q * .05, .92, 0), .017, .02, 4, '#d9706e') for q in (-1, 1)]; j = len(m.V); m.ball(0, 0, 0, .2, K, g, sy=.95); 
            for v in range(j, len(m.V)): p = m.V[v]; m.V[v] = np.array(T(p[0], p[1] + 1.08 - .22 * p[2], p[2] * 1.75)); q_ = m.N[v]; m.N[v] = np.array([q_[0] * c + q_[2] * s, q_[1], -q_[0] * s + q_[2] * c])
            m.lathe(*T(0, 1.05, .30), [(.10, 0), (.001, .30)], 5, '#c8504e', axis=(s, -.35, c)); N = [(0, 1.14, -.30), (0, 1.10, -.52), (0, .82, -.62), (0, .42, -.60), (0, .10, -.66)] if feed else [(0, 1.16, -.28), (0, 1.34, -.50), (0, 1.62, -.44), (0, 1.86, -.36), (0, 1.98, -.46)]
            [m.rod(T(*p), T(*q), .038 - .004 * e, .034 - .004 * e, 5 if not far else 3, K) for e, (p, q) in enumerate(zip(N, N[1:]))]; h = N[-1]; m.ball(*T(*h), .062, K, 6); d = (0, h[1] - .11, h[2] - .10); m.rod(T(h[0], h[1], h[2] - .04), T(*d), .035, .016, 4, '#f0d8c8'); m.rod(T(*d), T(0, d[1] - .06, d[2] + .02), .018, .008, 4, '#241c1a')
        return m
    return f
for _k in range(4): thing(f'mz_flam{_k}', 700, 0)(flamingo(_k))


@thing('mz_slide', 500, .3)
def slide(far):      # a boy on a board, arms out, half way down
    m = M(35); m.box(0, .02, 0, .34, .05, 1.5, '#c8322a'); robe(m, 0, 0, 90, far, 5, y=.07, arms='up', k=.86, hat=SAF); m.quad((-.26, .015, .7), (.26, .015, .7), (.16, .015, 5.6), (-.16, .015, 5.6), '#a8643c', both=True); m.quad((.1, 1.12, .05), (.1, 1.28, .05), (.5, 1.42, 1.3), (.45, 1.20, 1.25), RED, both=True); return m


# ---------------------------------------------------------------------------------------------------------------- the ksar that was
def pise(m, x, z, w, d, h, far, c=EARTH, jag=1., n=None):      # rammed earth in courses, its head broken by rain
    k = n or max(1, int(w / .9)); H = 1.0; R = m.R; top = [h * (1 - jag * R.uniform(0, .42) * (.4 + .6 * abs(2 * (i + .5) / k - 1))) for i in range(k)]
    for i in range(k):
        t = top[i]; u = -w / 2 + w * (i + .5) / k
        for j in range(max(1, int(math.ceil(t / H))) if not far else 1): hh = min(H, t - j * H) if not far else t; m.box(x + u, j * H, z, w / k + .004, hh - (.02 if not far else 0), d * (1 - .035 * j), tint(c, R.uniform(.93, 1.07) * (1.0 + .02 * j)))


@thing('mz_porte', 1500, .5)
def porte(far):      # a tower either side of an arch, nothing behind it but the sky; one leaf of its door still hangs
    m = M(40); [pise(m, q * 5.0, 0, 3.6, 3.4, 8.6 if q < 0 else 7.2, far, jag=.5) for q in (-1, 1)]; W, y0, r = 3.2, 3.9, 3.2; n = 12 if not far else 6
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; xa, ya, xb, yb = r * math.cos(a), y0 + r * math.sin(a), r * math.cos(b), y0 + r * math.sin(b); t = 8.3 + .5 * math.sin(i * 1.9)
        for z, o in ((-1.1, 1), (1.1, -1)): q = [(xa, ya, z), (xb, yb, z), (xb, t, z), (xa, t, z)]; m.quad(*(q if o > 0 else q[::-1]), tint(EARTH, 1.02 + .04 * (i % 2)), both=True)
        m.quad((xa, ya, -1.1), (xa, ya, 1.1), (xb, yb, 1.1), (xb, yb, -1.1), tint(EARTH, .72), both=True); m.quad((xa, t, -1.1), (xb, t, -1.1), (xb, t, 1.1), (xa, t, 1.1), tint(EARTH, 1.12), both=True)
    if not far: [m.box(q * 5.0, 5.6, -1.78, .30, .30, .06, '#3a2820') for q in (-1, 1)]; [m.box(q * 5.0 + dx, 4.4 + dy, -1.76, .3, .3, .05, tint(EARTH, .66)) for q in (-1, 1) for dx in (-.9, 0, .9) for dy in (0, .6)]
    m.box(-2.85, 0, -2.3, .16, 3.7, 2.4, '#6a4428', yaw=.25); [m.box(-2.75, .6 + 1.1 * j, -2.3, .22, .16, 2.3, '#4a3020', yaw=.25) for j in range(3)]; [m.box(*p, tint(EARTH, .95), yaw=a) for *p, a in ((3.2, 0, -3.0, 1.2, .6, .9, .4), (8.6, 0, -1.8, 1.5, .8, 1.2, .9), (-8.3, 0, 1.2, 1.3, .7, 1.4, .2))]; return m
def stump(k):
    def f(far): m = M(42 + k); pise(m, 0, 0, (9., 6., 4.5)[k], (.9, 1.1, 3.6)[k], (3.4, 4.6, 6.8)[k], far, jag=(1.2, 1.4, .6)[k]); return m
    return f
for _k in range(3): thing(f'mz_wall{_k}', 900, .4)(stump(_k))


# ---------------------------------------------------------------------------------------------------------------- goods
def heap(m, x, z, r, h, c, far, y=0.): m.lathe(x, y, z, [(r, 0), (r * .72, h * .45), (r * .34, h * .85), (.01, h)], 11 if not far else 6, c); [m.ball(x + r * .86 * math.cos(i * 2.4) * (1 - i / 34), y + h * (i / 30), z + r * .86 * math.sin(i * 2.4) * (1 - i / 34), .055, tint(c, m.R.uniform(.75, 1.35)), 4) for i in range(26 if not far else 0)]
@thing('mz_dates', 260, .6)
def dates(far):      # the date market: a mat, five heaps from honey to black, crates, a scale, two sellers
    m = M(50); m.box(0, 0, 0, 6.4, .05, 3.2, '#c9a46a'); [heap(m, -2.5 + 1.25 * i, -.4 + .25 * (i % 2), .58, .62, c, far, .05) for i, c in enumerate(('#8a4a20', '#c07a2c', '#4a2414', '#a85f28', '#6a3418'))]
    for i in range(6): x = -2.7 + 1.08 * i; m.box(x, .05 + .36 * (i % 2 == 0) * 0, 1.15, .95, .32, .6, tint(WOOD, 1.1)); m.box(x, .33, 1.15, .84, .08, .5, ('#7a3e1c', '#b8742c', '#56291a')[i % 3]); i % 2 and (m.box(x, .37, 1.15, .95, .32, .6, tint(WOOD, .95)), m.box(x, .65, 1.15, .84, .08, .5, '#8a4a20'))
    robe(m, -.8, 1.9, 0, far, 1, arms='fwd', hat=WHITE); robe(m, 2.6, 1.8, 20, far, 3, arms='down', hat=INDIGO); robe(m, .6, -1.7, 180, far, 4, arms='fwd', hat=None); return m
@thing('mz_sacks', 240, .6)
def sacks(far):      # open sacks of spice, henna, salt and grain, a striped awning over them
    m = M(51); C = ('#d9922a', '#a8322a', '#6a8a3a', '#efe6d6', '#8a5a2a', '#e0b83a', '#b85a2a', '#5a3a6a')
    for i in range(8): x, z = -2.1 + 1.4 * (i % 4), -.5 + 1.0 * (i // 4); m.lathe(x, 0, z, [(.42, 0), (.48, .3), (.44, .56), (.48, .62), (.40, .60)], 10 if not far else 6, tint('#cdb489', m.R.uniform(.9, 1.1))); m.lathe(x, .58, z, [(.41, 0), (.2, .20), (.01, .30)], 10 if not far else 6, C[i])
    [m.rod((x, 0, z), (x, h, z), .04, .04, 4, WOOD) for x in (-2.8, 2.8) for z, h in ((-1.3, 2.3), (1.3, 2.8))]; n = 8 if not far else 4; [m.quad((-2.9 + 5.8 * i / n, 2.3, -1.6), (-2.9 + 5.8 * (i + 1) / n, 2.3, -1.6), (-2.9 + 5.8 * (i + 1) / n, 2.8, 1.4), (-2.9 + 5.8 * i / n, 2.8, 1.4), (INDIGO, CREAM)[i % 2], both=True) for i in range(n)]; robe(m, .3, 1.5, 0, far, 6, arms='fwd', hat=RED); return m
@thing('mz_melons', 220, .6)
def melons(far):
    m = M(52); m.box(0, 0, 0, 4.2, .04, 2.4, '#b89a68')
    for j, (n, y) in enumerate(((7, .26), (6, .66), (5, 1.02))): [m.ball((i - (n - 1) / 2) * .54, y, .3 + .24 * j + .02 * (i % 2), .27, ('#5f8a3a', '#d9b43a', '#4a7434')[(i + j) % 3], 7 if not far else 5) for i in range(n)]
    robe(m, 1.9, -.8, 200, far, 2, arms='down', hat=WHITE); return m
@thing('mz_reed', 420, 0)
def reed(far):      # eight metres of reed mats on poles right over the street, with gaps where the sun comes through
    m = M(53); W = 15.6; [m.rod((q * W / 2, -5.6, z), (q * W / 2, .2, z), .10, .08, 6, '#7a5636') for q in (-1, 1) for z in (-3.6, 3.6)]; [m.rod((-W / 2, .1, z), (W / 2, .1, z), .07, .07, 5, '#6e4d33') for z in (-3.6, 0, 3.6)]; k = 26 if not far else 9
    for i in range(k):
        if i % 7 == 4: continue
        x = -W / 2 + W * (i + .5) / k; y = .22 + .05 * math.sin(i * 1.7); dz, w, c = m.R.uniform(-.2, .2), W / k * .42, tint(REED, m.R.uniform(.8, 1.15)); m.quad((x - w, y, dz - 3.85), (x + w, y, dz - 3.85), (x + w, y + .02, dz + 3.85), (x - w, y + .02, dz + 3.85), c, both=True)
    return m


# ---------------------------------------------------------------------------------------------------------------- the camp
@thing('mz_white', 900, .4, [9, '#ffb860', 1.0, 1.4])
def white(far):      # a round white tent, lit from within, a carpet at its door
    m = M(60); s = 14 if not far else 8; m.lathe(0, 0, 0, [(3.0, 0), (3.0, 2.05)], s, '#f6ead2', .30); m.lathe(0, 2.05, 0, [(3.25, 0), (2.2, .7), (.9, 1.75), (.12, 2.6)], s, '#fbf2de', .24); m.lathe(0, 1.88, 0, [(3.27, 0), (3.27, .22)], s, '#c98a3a', .1); m.rod((0, 4.6, 0), (0, 5.3, 0), .03, .02, 4, WOOD); m.quad((0, 5.28, 0), (.7, 5.2, .05), (.7, 4.95, .05), (0, 5.0, 0), RED, both=True)
    m.box(0, 0, -2.98, 1.25, 1.95, .14, '#ffce86', glow=.85); [m.quad((q * .62, 2.0, -3.08), (q * 1.05, 1.9, -3.2), (q * 1.12, 0, -3.25), (q * .74, 0, -3.1), '#f0dfc0', .15, both=True) for q in (-1, 1)]; m.box(0, .02, -4.6, 1.5, .03, 3.0, '#a8322a'); m.box(0, .05, -4.6, .5, .01, 2.8, SAF); [lantern(m, q * 1.5, .02, -3.6, .15, .42, far) for q in (-1, 1)]; return m
@thing('mz_lampe', 260, 0, [5, '#ffb050', .9, .5])
def lampe(far): m = M(61); lantern(m, 0, .0, 0, .19, .62, far); return m
@thing('mz_carpet', 260, 0)
def carpet(far):      # carpets end to end on the sand
    m = M(62); [m.box(0, .02, -2 + 2.02 * i, 2.7, .035, 1.96, c) for i, c in enumerate(('#8f2a28', '#28386f', '#b3702a'))]; [m.box(0, .056, -2 + 2.02 * i, 2.2, .006, 1.5, c) for i, c in enumerate(('#d9a24a', '#b8402e', '#6f1f2c'))]; [m.box(x, .063, -2 + 2.02 * i, .5, .004, .5, c, yaw=.785) for i, c in enumerate(('#28386f', '#ecdcb8', '#e0b04a')) for x in (-.7, 0, .7)]; return m
@thing('mz_drum', 300, .5, [8, '#ffb050', 1.0, .8])
def drum(far):      # five drummers in white with indigo turbans in a bow round a fire of their own
    m = M(63)
    for i, a in enumerate((-62, -31, 0, 31, 62)): x, z = math.sin(math.radians(a)) * 2.6, math.cos(math.radians(a)) * 2.0; robe(m, x, z, -a, far, 0, arms='fwd' if i % 2 else 'up', hat=INDIGO, k=1.06); m.lathe(x * .84, .72, z * .84 - .12, [(.02, 0), (.30, 0), (.34, .22), (.30, .44), (.02, .44)], 11 if not far else 6, ('#a8322a', '#28386f')[i % 2]); m.lathe(x * .84, 1.162, z * .84 - .12, [(.29, 0), (.01, .004)], 11 if not far else 6, '#f0e2c4')
    MK.A.fire(m, 0, .1, -1.0, .42, 1.15, far); [m.rod((math.sin(i) * .5, .06, -1 + math.cos(i) * .5), (0, .3, -1), .06, .04, 4, '#3a2820') for i in range(6)]; return m


def rocks(k):
    def f(far):      # a scatter of black stones, worn round by the wind, flat side down
        m = M(70 + k); R = m.R
        for i in range((9, 12, 7, 14)[k] if not far else 5):
            r = R.uniform(.13, .36) * (1.6 if i == 0 else 1); x, z = R.normal(0, (2.2, 3.2, 1.5, 4.2)[k]), R.normal(0, (1.4, 1.8, 1.1, 2.2)[k]); n = 8 if not far else 5; a0 = R.uniform(0, 6); h = r * R.uniform(.42, .72); lx, lz = R.uniform(-.22, .22) * r, R.uniform(-.22, .22) * r; long, turn = R.uniform(1., 1.6), R.uniform(0, 3.1); c = tint('#4a3a33', R.uniform(.8, 1.2)); W = [R.uniform(.82, 1.14) for _ in range(n)]
            rings = [(1., -.14), (1.03, h * .34), (.80, h * .76), (.42, h * .97)] if not far else [(1., -.14), (.8, h * .7)]
            def at(j, q, y): a = a0 + j / n * 6.2832; u, v = math.cos(a) * r * W[j % n] * q * long, math.sin(a) * r * W[j % n] * q; g = max(0, y) / h; return (x + u * math.cos(turn) - v * math.sin(turn) + lx * g, y * (1 + .10 * math.sin(j * 2.4 + i)), z + u * math.sin(turn) + v * math.cos(turn) + lz * g)
            for (q0, y0), (q1, y1) in zip(rings, rings[1:]):
                for j in range(n): m.quad(at(j + 1, q0, y0), at(j, q0, y0), at(j, q1, y1), at(j + 1, q1, y1), tint(c, .92 + .12 * y1 / h))
            q0, y0 = rings[-1]; top = (x + lx, h, z + lz)
            for j in range(n): b = at(j, q0, y0); m.quad(top, at(j + 1, q0, y0), b, b, tint(c, 1.06))
        return m
    return f
for _k in range(4): thing(f'mz_rocks{_k}', 170, 0)(rocks(_k))

@thing('mz_ammo', 900, .5)
def ammo(far):      # the stone ammonite on its block: a ribbed tube wound flat, each turn lying against the last, polished lighter on its ribs
    m = M(97); m.box(0, 0, 0, 5.6, .9, 2.6, '#6e6058'); m.box(0, .9, 0, 5.0, .22, 2.2, '#837268'); T = 3.55; n, g = (150, 12) if not far else (56, 6); cy = 3.62
    r = lambda t: 2.05 * math.exp(-.195 * (T * 6.2832 - t)) * 1.0; w = lambda t: r(t) * .345
    def ring(i):
        t = T * 6.2832 * i / n; rib = 1 + .055 * math.sin(t * 9 + .4); q = w(t) * rib; c, s = math.cos(-t - .5), math.sin(-t - .5); R_ = r(t)
        return [((R_ + q * math.cos(a)) * c, cy + (R_ + q * math.cos(a)) * s, q * 1.18 * math.sin(a)) for a in (j / g * 6.2832 for j in range(g))], (R_ * c, cy + R_ * s, 0), math.sin(t * 9 + .4)
    A = [ring(i) for i in range(n + 1)]
    for (p, _, u), (q, _, _) in zip(A, A[1:]):
        c = tint('#a98a68', .88 + .16 * u)
        for j in range(g): k = (j + 1) % g; m.quad(p[j], p[k], q[k], q[j], c)
    p, c, _ = A[-1]; [m.quad(c, p[(j + 1) % g], p[j], p[j], '#5a4638', both=True) for j in range(g)]; m.lathe(0, cy, 0, [(.42, -.16), (.42, .16)], g, '#7d6249', axis=(0, 0, 1)); m.box(0, 1.1, 0, 1.7, .75, 1.3, '#6e6058'); return m


def gara(k):
    def f(far):      # a table mountain of the hamada, a quarter of its size: a skirt of scree, two hard beds, a flat top
        m = M(90 + k); R = m.R; n = 36 if not far else 20; w = [1 + .16 * math.sin(2 * 6.2832 * i / n + k * 2.1) + .10 * math.sin(5 * 6.2832 * i / n + k) + R.uniform(-.035, .035) for i in range(n)]; L = (1.7, 1.1, 1.0)[k]; H = (13., 17., 10.)[k]
        P_ = lambda i, q, y, j: (math.cos(i / n * 6.2832) * 40 * L * (1 + (w[i % n] - 1) * j) * q, y, math.sin(i / n * 6.2832) * 40 * (1 + (w[i % n] - 1) * j) * q)
        B = [(1.0, -2.5, 1.0, None), (.80, .30 * H, 1.15, '#a8744f'), (.66, .58 * H, 1.3, '#9c6846'), (.645, .74 * H, 1.3, '#7a4a34'), (.60, .80 * H, 1.35, '#a26c49'), (.585, 1.0 * H, 1.35, '#6e4331')]
        for (q0, y0, j0, _), (q1, y1, j1, c) in zip(B, B[1:]):
            for i in range(n): m.quad(P_(i + 1, q0, y0, j0), P_(i, q0, y0, j0), P_(i, q1, y1, j1), P_(i + 1, q1, y1, j1), tint(c, R.uniform(.90, 1.10)))
        q, y, j, _ = B[-1]
        for i in range(n): b = P_(i, q, y, j); m.quad((0, y + .2, 0), P_(i + 1, q, y, j), b, b, '#b07c56')
        return m
    return f
for _k in range(3): thing(f'mz_gara{_k}', 6000, 0)(gara(_k))

TAKEN = {'models/marrakech/street.json': ['mk_lampsell', 'mk_rugs', 'mk_basketsell', 'mk_pots', 'mk_potstack', 'mk_cart', 'mk_carpetline', 'mk_tent', 'mk_torch', 'mk_tagines', 'mk_string', 'mk_goal'], 'models/tichka/street.json': ['dar0', 'dar3', 'dar4', 'dar7', 'stall1', 'stall3', 'ammonite', 'puits'], 'models/dades/street.json': ['kasc', 'kasruine', 'tour'], 'models/cairo/desert.json': ['ds_fire', 'ds_tuft0', 'ds_tuft1']}


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); K = {n: two(f) for n, f in EXTRA.items()}; d = {'format': T['format'], 'note': 'Merzouga: tools/merzouga/kit.py', 'sheet': T['sheet'], 'assets': K, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}
    f = P('models/merzouga/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); d = json.load(open(f))
    for path, names in TAKEN.items():
        q = json.load(open(P(path)))
        for n in names: d['assets'][n] = q['assets'][n]; [d[k].__setitem__(n, q[k][n]) for k in ('glow', 'reach', 'foot') if n in q.get(k, {})]
    open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); import gzip; print(len(d['assets']), 'things', os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 6)) // 1024, 'zipped')
    q = json.load(open(P('models/maghreb/sahara.json'))); keep = ('ma_souk', 'ma_dar', 'ma_darh', 'ma_mur'); q['assets'] = {n: a for n, a in q['assets'].items() if n.split('-')[0] in keep}; g = P('models/merzouga/old.json'); open(g, 'w').write(json.dumps(q, separators=(',', ':'), ensure_ascii=False)); print('old', os.path.getsize(g) // 1024, 'KB', [k for k in q if k != 'assets'])
    if '-v' in sys.argv: print({n: [len(f_(k).I) // 3 for k in (0, 1)] for n, f_ in EXTRA.items()})


if __name__ == '__main__': main()
