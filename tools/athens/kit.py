#!/usr/bin/env python3
"""[athens treatment, 24 Dec 2026] What stands beside the road from Marathon to Athens, as a street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/paris/street_kit.py): lamps, a trolleybus, the kiosk hung with papers,
café tables, bus shelters, the planted strip of the avenue, park railings, garden walls, dry-stone walls, glasshouses, market stalls, a chestnut seller, cats, an open-air cinema, a runner in old armour, torches, the stadium's flame, the guards.
Lettering is invented; no real firm's. A model's front is −z; y up; metres.
  python3 tools/athens/kit.py [-v]      → models/athens/street.json"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tbox, face, tint
from paris.montmartre_kit import person
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT, GLOW = {}, {}, {}, {}
IRON, STEEL, WHITE, MARBLE, WOOD, BLUE, SKY, YEL, RED, GREEN, WARM, CLAY = '#2b3032', '#a4aaab', '#f3f0e8', '#e6decb', '#8a6242', '#1f58a8', '#4f8fc0', '#f0b41e', '#b8342a', '#3f6a42', '#ffe2ae', '#b8674a'


def thing(name, reach=120, foot=.6, glow=None):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; glow and GLOW.__setitem__(name, glow); return fn
    return f


def leaves(m, x, y, z, r, col, far, n=9, sy=.8, sx=1.0, dark=.55, thin=.5):      # a bush: a dark heart and leaves turned every way over it
    m.ball(x, y + r * .42 * sy, z, r * .74, tint(col, dark), 7 if not far else 5, sy=sy); k = int(n * 6 * max(1, r / .62)) if not far else n * 2
    for i in range(k):
        a, t = i * 2.39996 + (m.R.uniform(-.8, .8) if thin <= .3 else 0), (i + .5) / k; e = math.acos(1 - 1.25 * t); d = np.array([math.sin(e) * math.cos(a), max(-.1, math.cos(e)), math.sin(e) * math.sin(a)]); q = r * m.R.uniform(.72, 1.04); c = np.array([x + d[0] * q * sx, y + r * .42 * sy + d[1] * q * sy, z + d[2] * q]); w = min(.17 if thin > .3 else .125, r * .26) if not far else r * .5
        u = np.cross(d, [.2, 1, .1]); u /= np.linalg.norm(u) + 1e-9; v = np.cross(u, d)
        if thin <= .3: q = m.R.uniform(-1.1, 1.1); u, v = u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q)
        m.add([c - u * w * thin, c + v * w * .8, c + u * w * thin, c - v * w * .5], [d + [0, .3, 0]] * 4, rgb(tint(col, m.R.uniform(.8, 1.22))), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
def blooms(m, x, y, z, r, cols, n, far):
    for i in range(n if not far else n // 3): a, q = m.R.uniform(0, 6.28), r * math.sqrt(m.R.random()); m.ball(x + q * math.cos(a), y + m.R.uniform(-.06, .14) + (r - q) * .5, z + q * math.sin(a), .05 if not far else .09, cols[i % len(cols)], 5 if not far else 4)
def pot(m, x, z, r, h, far, col=CLAY): m.lathe(x, 0, z, [(r * .7, 0), (r, h * .85), (r * 1.12, h * .87), (r * 1.12, h), (r * .8, h - .03)], 9 if not far else 5, col)
def flag(m, x, y, z, w, col=BLUE):      # the nine stripes and the cross, hanging a little
    u = w / 1.5 / 9; q = lambda a, b, lo, hi, c, dz=0: m.quad((x + a, y - hi - a * .06, z + a * .10 + dz), (x + b, y - hi - b * .06, z + b * .10 + dz), (x + b, y - lo - b * .06, z + b * .10 + dz), (x + a, y - lo - a * .06, z + a * .10 + dz), c, both=True)
    for i in range(9): q(0, w, i * u, (i + 1) * u, col if i % 2 == 0 else WHITE)
    for dz in (-.012, .012): q(0, 5 * u, 0, 5 * u, col, dz); q(2 * u, 3 * u, 0, 5 * u, WHITE, dz * 2); q(0, 5 * u, 2 * u, 3 * u, WHITE, dz * 2)


# ---------------------------------------------------------------------------------------------------------------- light
@thing('lampa', 330, .5, [24, '#ffd8a0', 1, 8.6])
def lampa(far):      # the avenue's lamp: a tall tapered post, an arm to each carriageway
    m = M(1); s = 8 if not far else 4; m.lathe(0, 0, 0, [(.22, 0), (.22, .5), (.12, .62), (.07, 9.0)], s, '#6f7a7c')
    for q in (-1, 1): m.rod((0, 8.6, 0), (q * 1.9, 9.25, 0), .045, .035, 4, '#6f7a7c'); m.box(q * 2.15, 9.18, 0, .9, .10, .30, '#5c6668'); m.box(q * 2.15, 9.12, 0, .8, .06, .24, '#fff0d2', glow=1)
    return m
@thing('fanos', 260, .5, [16, '#ffd498', .95, 4.4])
def fanos(far):      # the old avenues' lamp: fluted iron on a marble foot, three globes
    m = M(2); s = 10 if not far else 5; m.box(0, 0, 0, .62, .42, .62, MARBLE); m.lathe(0, .42, 0, [(.20, 0), (.13, .12), (.16, .4), (.075, .55), (.06, 3.2), (.11, 3.3), (.05, 3.4)], s, '#26352e'); m.ball(0, 4.28, 0, .25, '#fff0cc', s, 1)
    m.rod((0, 3.6, 0), (0, 4.05, 0), .04, .06, 4, '#26352e')
    for q in (-1, 1): m.rod((0, 3.45, 0), (q * .5, 3.62, 0), .035, .03, 4, '#26352e'); m.rod((q * .5, 3.62, 0), (q * .5, 3.8, 0), .05, .06, 4, '#26352e'); m.ball(q * .5, 3.98, 0, .20, '#fff0cc', s, 1)
    return m
@thing('dada', 300, .4, [13, '#ff9a4a', .95, 2.1])
def dada(far):      # a torch: a bronze bowl on three legs, its fire
    m = M(3); s = 10 if not far else 5; [m.rod((math.cos(a) * .42, 0, math.sin(a) * .42), (math.cos(a) * .16, 1.45, math.sin(a) * .16), .035, .03, 4, '#7a5a34') for a in (0, 2.094, 4.189)]; m.ring(0, .8, 0, .29, .022, 10 if not far else 6, '#7a5a34', axis=(0, 1, 0), sides=3); m.lathe(0, 1.42, 0, [(.08, 0), (.30, .12), (.42, .34), (.45, .36), (.40, .30)], s, '#8a6a3c'); fire(m, 0, 1.68, 0, .34, 1.05, far); return m
def fire(m, x, y, z, r, h, far):
    for i in range(7 if not far else 4):
        a = i * 2.4; q = r * (.0 if i == 0 else .55); k = 1 - .42 * (i > 0) - .05 * i; cx, cz = x + math.cos(a) * q, z + math.sin(a) * q; m.lathe(cx, y, cz, [(r * .30 * k, 0), (r * .52 * k, h * .22 * k), (r * .34 * k, h * .55 * k), (.01, h * k)], 6 if not far else 4, ('#fff0a8', '#ffc24a', '#ff8a2a', '#ffa83a')[i % 4], 1)
@thing('floga', 700, 0, [34, '#ffa04a', 1, 6])
def floga(far):      # the stadium's flame: a wide bowl on a marble column, burning
    m = M(4); s = 16 if not far else 8; m.lathe(0, 0, 0, [(2.2, 0), (2.2, .3), (1.8, .32), (1.8, .6), (.72, .62), (.60, 4.6), (.85, 4.8), (.85, 5.05), (.3, 5.1)], s, MARBLE, .12); m.lathe(0, 5.05, 0, [(.3, 0), (1.1, .35), (1.7, .95), (1.78, 1.0), (1.6, .9)], s, '#9a7642', .1); fire(m, 0, 5.9, 0, 1.45, 3.6, far); fire(m, .4, 5.9, .3, .9, 2.6, far); return m


# ---------------------------------------------------------------------------------------------------------------- traffic that stands
def wheel(m, x, y, z, r, far): m.lathe(x, y, z, [(.01, 0), (r * .55, .0), (r * .6, .03), (r, .02), (r, .24)], 12 if not far else 7, '#1c1e20', axis=(np.sign(x), 0, 0))
def bus(name, body, band, poles, L=11.8):
    @thing(name, 330, .9)
    def f(far):
        m = M(5); W, H = 2.5, 2.95; m.box(0, .38, 0, W, .92, L, body, gloss=.35); m.box(0, 1.30, 0, W - .04, 1.15, L - .06, '#26323a', gloss=.75); m.box(0, 2.45, 0, W, .62, L, body, gloss=.3); m.box(0, 3.07, -L * .12, 1.7, .26, 3.2, '#d8dad6'); m.box(0, 1.06, 0, W + .02, .22, L + .02, band)
        for z in (-L * .33, L * .27): [wheel(m, x, .48, z, .48, far) for x in (-W / 2 + .12, W / 2 - .12)]
        face(m, -1.12, 1.12, 1.18, 2.42, -L / 2 - .02, '#2b3a44', 0, .8); face(m, -.8, .8, 2.52, 2.90, -L / 2 - .03, '#14181a'); write(m, 'ΣΤΑΔΙΟ', 0, 2.60, -L / 2 - .05, .22, '#ffc24a', .9, 1.4); [m.ball(x, .82, -L / 2 - .02, .12, '#fff6dc', 6, .8) for x in (-.95, .95)]; [m.box(x, .8, L / 2 + .02, .22, .2, .04, '#ff4a3a', glow=.7) for x in (-1, 1)]
        if not far:
            for sx in (-1, 1): [m.box(sx * (W / 2 + .005), 1.3, z, .02, 1.15, .09, body) for z in np.linspace(-L / 2 + 1.4, L / 2 - 1.0, 7)]
            for z in (-L * .42, -L * .02, L * .20): m.box(W / 2 + .012, .42, z, .02, 1.98, 1.1, '#31424c', gloss=.7); m.box(W / 2 + .02, .42, z, .02, 1.98, .05, band)
        if poles: [m.rod((q * .25, 3.1, .4), (q * .45, 5.5, L * .52), .03, .025, 4, '#3a3f42') for q in (-1, 1)]; m.box(0, 3.07, .5, .9, .32, 1.2, '#b9bdba')
        return m
bus('leoforeio', '#e9ebe8', '#2f7ab8', False); bus('trolei', '#eee4c8', '#d8a020', True)


# ---------------------------------------------------------------------------------------------------------------- the pavement
@thing('periptero', 210, .8, [10, '#ffe0ae', .9, 2.4])
def periptero(far):      # the kiosk: a yellow box you can hardly see for papers, sweets, cold drinks
    m = M(6); m.box(0, 0, 0, 1.7, 2.5, 1.7, '#e6b93a'); m.box(0, 2.5, 0, 2.0, .28, 2.0, '#d9a62a'); face(m, -.55, .55, 1.15, 2.0, -.87, '#fff0cc', .85); m.box(0, 1.02, -1.02, 1.9, .07, .55, WOOD)
    for a, c in (((0, -1), '#f3efe2'), ((1, 0), '#f3efe2'), ((-1, 0), '#f3efe2')):      # canvas on three sides
        n = 8 if not far else 3
        for i in range(n):
            t0, t1 = -1.7 + 3.4 * i / n, -1.7 + 3.4 * (i + 1) / n; q = lambda t, o, y: (a[0] * o + (t if a[1] else 0), y, a[1] * o + (t if a[0] else 0)); m.quad(q(t0, 1.0, 2.62), q(t1, 1.0, 2.62), q(t1, 2.15, 2.12), q(t0, 2.15, 2.12), c if i % 2 else '#d9b03a', both=True)
    cols = [RED, SKY, YEL, WHITE, GREEN, '#d8752f', '#7a4a7a']
    for sx in (-1, 1):
        m.box(sx * 1.35, 0, .15, .75, 1.95, 1.3, '#e8ebea'); m.quad((sx * 1.735, .3, -.42), (sx * 1.735, .3, .72), (sx * 1.735, 1.8, .72), (sx * 1.735, 1.8, -.42), '#dff0f4', .6, both=True)
        if not far: [m.box(sx * 1.70, .42 + j * .36, -.32 + i * .15, .08, .24, .09, cols[(i * 3 + j) % 7]) for j in range(4) for i in range(7)]
    for j in range(2 if not far else 1):
        for i in range(9 if not far else 4): m.box(-.86 + i * (.215 if not far else .5), .22 + j * .40, -1.0, .19 if not far else .44, .36, .02, (WHITE, '#e6e2d2', '#f1d9c2', '#cfe0ea')[(i + j) % 4]); m.box(-.86 + i * (.215 if not far else .5), .44 + j * .40, -1.015, .15 if not far else .36, .10, .01, cols[(i * 2 + j) % 7])
    if not far: [m.box(-.85 + i * .19, 1.09, -1.05 + .1 * (i % 2), .15, .14, .18, cols[(i * 4) % 7]) for i in range(10)]
    m.box(0, 2.62, -1.02, 1.7, .34, .05, BLUE, glow=.25); write(m, 'ΠΕΡΙΠΤΕΡΟ', 0, 2.68, -1.06, .2, WHITE, .7, 1.5); return m
@thing('stasi', 190, .5, [8, '#eaf2ff', .8, 2.3])
def stasi(far):      # a bus shelter
    m = M(7); [m.box(x, 0, z, .08, 2.45, .08, IRON) for x in (-2, 2) for z in (-.1, .75)]; m.box(0, 2.45, .3, 4.4, .12, 1.6, '#3f6f96'); m.box(0, 2.42, .3, 3.6, .03, .5, '#f4f6ff', glow=.9); m.quad((2, .3, .78), (-2, .3, .78), (-2, 2.3, .78), (2, 2.3, .78), '#9fb8c0', .05, .7, both=True); m.box(0, .45, .5, 2.8, .06, .42, WOOD); [m.box(q * 1.1, 0, .5, .06, .45, .36, IRON) for q in (-1, 1)]
    m.box(-2.05, .25, .32, .12, 1.9, 1.05, IRON); m.quad((-2.12, .35, -.15), (-2.12, .35, .8), (-2.12, 2.05, .8), (-2.12, 2.05, -.15), '#f0d9a0', .75, both=True); m.box(-2.0, .9, .32, .13, .5, .7, '#d8752f', glow=.6); m.rod((2.6, 0, 0), (2.6, 2.9, 0), .035, .035, 5, STEEL); m.box(2.6, 2.45, 0, .55, .5, .05, BLUE); write(m, 'ΣΤΑΣΗ', 2.6, 2.62, -.04, .13, WHITE, .2, .5); return m
@thing('metro', 240, 0, [12, '#e9f2ff', .85, 3])
def metro(far):      # the way down to the underground: a stair between glass rails, a blue sign
    m = M(8); m.quad((-1.6, .03, -2.8), (-1.6, .03, 2.6), (1.6, .03, 2.6), (1.6, .03, -2.8), '#15181a'); [m.box(0, -.1 - 0 * i, -2.6 + i * .42, 3.0, .16 - i * .012, .40, tint('#8f8a80', 1 - i * .075)) for i in range(11 if not far else 4)]
    for x in (-1.75, 1.75): m.box(x, 0, 0, .16, .35, 5.6, MARBLE); m.quad((x, .35, -2.8), (x, .35, 2.8), (x, 1.15, 2.8), (x, 1.15, -2.8), '#b9ccd2', .05, .8, both=True); m.box(x, 1.12, 0, .07, .06, 5.6, STEEL)
    m.box(0, 0, 2.8, 3.6, .35, .16, MARBLE); m.quad((1.75, .35, 2.8), (-1.75, .35, 2.8), (-1.75, 1.15, 2.8), (1.75, 1.15, 2.8), '#b9ccd2', .05, .8, both=True); m.rod((-2.1, 0, -2.7), (-2.1, 3.0, -2.7), .06, .05, 6, STEEL); m.box(-2.1, 2.7, -2.7, 1.7, .56, .16, '#1d5f9e', glow=.75); write(m, 'ΜΕΤΡΟ', -2.1, 2.84, -2.80, .28, WHITE, 1, 1.4); return m
def table(m, x, z, far, col, n=4):
    s = 10 if not far else 5; m.lathe(x, .71, z, [(.02, 0), (.40, 0), (.40, .035), (.01, .036)], s, '#efece2'); m.rod((x, 0, z), (x, .71, z), .035, .035, 4, IRON); m.lathe(x, 0, z, [(.24, 0), (.2, .03), (.03, .05)], s, IRON)
    for i in range(n if not far else 2): a = i / n * 6.2832 + .6; cx, cz = x + math.cos(a) * .76, z + math.sin(a) * .76; m.box(cx, .43, cz, .40, .04, .40, col, yaw=-a); m.box(cx + math.cos(a) * .19, .46, cz + math.sin(a) * .19, .04, .42, .40, col, yaw=-a); [m.box(cx + p * .16, 0, cz + q * .16, .035, .43, .035, tint(col, .7)) for p in (-1, 1) for q in (-1, 1)] if not far else None
    if not far: m.lathe(x + .12, .745, z - .08, [(.03, 0), (.042, .11)], 6, '#7a4a2a'); m.lathe(x - .14, .745, z + .1, [(.035, 0), (.045, .13)], 6, '#dfe9ea'); m.box(x, .745, z + .02, .16, .03, .1, '#c98a5a')
def parasol(m, x, z, col, col2, far, r=1.35, h=2.35):
    s = 12 if not far else 6; m.rod((x, 0, z), (x, h + .4, z), .03, .022, 4, STEEL)
    for i in range(s): a, b = i / s * 6.2832, (i + 1) / s * 6.2832; p = lambda t, q, y: (x + math.cos(t) * q, y, z + math.sin(t) * q); c = col if i % 2 else col2; m.add([(x, h + .45, z), p(a, r, h), p(b, r, h)], [(math.cos((a + b) / 2) * .4, 1, math.sin((a + b) / 2) * .4)] * 3, rgb(c), [0, 2, 1]); m.add([(x, h + .45, z), p(a, r, h), p(b, r, h)], [(0, -1, 0)] * 3, rgb(tint(c, .55)), [0, 1, 2])
for k, (a, b, c) in enumerate((('#efe9da', '#efe9da', '#2f6a9e'), ('#3f6a4e', '#f1ecdf', '#c99a5a'), ('#c8702f', '#f3e6cc', '#5a3a26'))):
    def kafe(far, a=a, b=b, c=c, k=k): m = M(20 + k); table(m, -1.2, 0, far, c); parasol(m, -1.2, 0, a, b, far); table(m, 1.2, .2, far, c, 3); return m
    thing(f'kafe{k}', 140, .7)(kafe)
@thing('glastra', 120, .7)
def glastra(far):      # a planter with an oleander in flower
    m = M(9); m.box(0, 0, 0, 1.9, .58, .72, '#d8d0bf'); m.box(0, .52, 0, 1.8, .07, .62, '#4a3a2a'); [leaves(m, x, .5, 0, .52, '#5a7044', far, 7) for x in (-.55, .1, .6)]; blooms(m, 0, 1.0, 0, .8, ['#e88aa8', '#f3e6ea', '#d8547a'], 26, far); return m
@thing('glastres', 90, .7)
def glastres(far):      # three pots by a door
    m = M(10); pot(m, -.6, 0, .30, .42, far); leaves(m, -.6, .38, 0, .36, '#5f7a3a', far, 6); blooms(m, -.6, .72, 0, .3, [RED, '#d8542f'], 14, far); pot(m, .05, .1, .22, .34, far, '#e9e4d6'); leaves(m, .05, .3, .1, .26, '#7a8f5a', far, 5); pot(m, .6, -.05, .34, .5, far, '#3f78a8'); leaves(m, .6, .45, -.05, .42, '#4c6a34', far, 6, 1.2); return m
@thing('nisida', 150, 0)
def nisida(far):      # six metres of the planted strip: lavender and myrtle, tufts of grass, a stone or two
    m = M(11); [leaves(m, x, 0, z, r, c, far, n, .75) for x, z, r, c, n in ((-2.5, .2, .62, '#4f6a3a', 8), (-1.3, -.3, .46, '#7d7f9a', 6), (-.3, .3, .58, '#5f7440', 8), (.8, -.2, .44, '#80809c', 6), (1.8, .2, .66, '#53693a', 8), (2.7, -.3, .42, '#8a8f5a', 6))]; blooms(m, -1.3, .5, -.3, .4, ['#8a78c0', '#a08ad0'], 16, far); blooms(m, .8, .48, -.2, .4, ['#8a78c0', '#a08ad0'], 16, far); m.ball(-2.0, .1, -.7, .26, '#b9ad96', 6, sy=.7); return m
@thing('nisida1', 150, 0)
def nisida1(far):      # the strip where it is oleander: tall and pink and white
    m = M(51); [leaves(m, x, .1, z, r, c, far, n, 1.25, dark=.8, thin=.3) for x, z, r, c, n in ((-2.3, .1, .74, '#5d7a42', 30), (-.4, -.1, .62, '#66824a', 28), (1.5, .1, .78, '#587640', 30))]; blooms(m, -2.3, 1.15, .1, .62, ['#e887a8', '#d85a84'], 20, far); blooms(m, 1.5, 1.2, .1, .66, ['#f6eef0', '#f0d5dc'], 20, far); blooms(m, -.4, .95, -.1, .5, ['#e887a8', '#f0a8c0'], 14, far); [leaves(m, x, 0, -.35, .26, '#9a9f62', far, 5, .7) for x in (-3.4, .6, 2.9)]; return m
for k, sz in enumerate((.62, .86, 1.05)):
    def pikrodafni(far, k=k, sz=sz):      # one oleander by itself, tall, a little to one side: the country road's
        m = M(60 + k); R = m.R; c = ('#5d7a42', '#66824a', '#587640')[k]
        for i in range((2, 3, 4)[k]): a = i * 2.3 + k; leaves(m, math.cos(a) * sz * .48, .25 + sz * .35 * (i % 2), math.sin(a) * sz * .42, sz * R.uniform(.52, .72), tint(c, R.uniform(.9, 1.1)), far, 36, R.uniform(1.15, 1.6), dark=.8, thin=.3)
        for i in range((2, 3, 4)[k]): a = i * 2.3 + k; blooms(m, math.cos(a) * sz * .5, .95 * sz + .4 + sz * .3 * (i % 2), math.sin(a) * sz * .45, sz * .5, (['#e887a8', '#d85a84'], ['#f6eef0', '#f0d5dc'], ['#e887a8', '#f0a8c0'])[k], 13, far)
        return m
    thing(f'pikrodafni{k}', 170, 0)(pikrodafni)
@thing('anagyri', 200, 0)
def anagyri(far):      # the dig at Pikermi: a cut in the red earth under strings and pegs, and in it the bones of a beast with tusks, as were found here
    m = M(64); E, BONE = '#a2603c', '#efe4cc'; m.box(0, -.5, 0, 9.4, .62, 5.4, E); m.box(0, .12, 0, 8.6, .02, 4.6, '#b8744a'); [m.box(x, .1, z, w, .26, d, tint(E, .9)) for x, z, w, d in ((0, -2.6, 9.4, .3), (0, 2.6, 9.4, .3), (-4.6, 0, .3, 5.2), (4.6, 0, .3, 5.2))]
    for x in np.arange(-4, 4.1, 2): [m.rod((x, .1, z), (x, .75, z), .02, .02, 3, '#e8dcc0') for z in (-2.4, 2.4)]; m.rod((x, .7, -2.4), (x, .7, 2.4), .008, .008, 3, '#f4f0e4')
    [m.rod((-4, .7, z), (4, .7, z), .008, .008, 3, '#f4f0e4') for z in (-2.4, 0, 2.4)]
    P = [(-1.6 + i * .42, .62 + .28 * math.sin(i * .32), -.05) for i in range(11)]; [m.ball(*p, .15, BONE, 6, sy=.9) for p in P]
    for i, p in enumerate(P[1:9]):
        r = .95 - abs(i - 3) * .07
        for q in (-1, 1): T = np.linspace(0, 2.2, 5 if not far else 3); pts = [(p[0] + .05 * t, .16 + (p[1] - .16) * (1 - t / 2.2) ** .7 + .16 * math.sin(t * 1.4), p[2] + q * r * math.sin(min(t, 1.7)) * .95) for t in T]; [m.rod(a, b, .055, .045, 5 if not far else 3, BONE) for a, b in zip(pts, pts[1:])]
    m.ball(-2.35, .72, 0, .52, BONE, 9 if not far else 6, sy=.92); m.ball(-2.85, .52, 0, .34, BONE, 8, sy=.9); [m.ball(-2.62, .80, q * .42, .12, '#5a3a28', 6) for q in (-1, 1)]
    for q in (-1, 1): T = np.linspace(0, 1, 7 if not far else 4); pts = [(-2.95 - 1.5 * t, .42 + 1.0 * t * t, q * (.24 + .55 * t - .3 * t * t)) for t in T]; [m.rod(a, b, .11 - .085 * t, .11 - .085 * min(1, t + .17), 6 if not far else 4, '#fbf5e4') for a, b, t in zip(pts, pts[1:], T)]
    for x, z in ((-.9, -.75), (-.9, .75), (2.3, -.7), (2.3, .7)): m.rod((x, .55, z), (x + .25, .2, z * 1.5), .10, .085, 6, BONE); m.rod((x + .25, .2, z * 1.5), (x - .35, .18, z * 1.8), .085, .07, 6, BONE)
    person(m, 1.1, .14, -1.7, 200, '#f1e9d6', '#8a7a5a', 0, '#3a2a20', 1, hands=((-.1, .75, -.5), (.2, .8, -.45)), hat='#e6cf9a', far=far); person(m, -3.4, .14, 1.6, 40, '#4f7f6b', '#5a5040', 1, '#3a2a20', 0, hat='#efe3c2', far=far); m.box(3.2, .14, -1.9, .8, .3, .5, '#c9a06a'); m.lathe(2.3, .14, 1.9, [(.13, 0), (.17, .3)], 8, '#4a5a62')
    [m.rod((-5.6, 0, z), (-5.6, 2.3, z), .04, .04, 5, WOOD) for z in (-.9, .9)]; m.box(-5.6, 1.35, 0, .08, .85, 1.9, '#f3ecdc'); return m
@thing('pinakida_oston', 160, .3)
def pinakida_oston(far):      # its board by the road
    m = M(65); [m.box(q * .95, 0, 0, .09, 2.0, .09, WOOD) for q in (-1, 1)]; m.box(0, 1.0, 0, 2.2, .95, .07, '#7a3f26'); write(m, 'ΑΝΑΣΚΑΦΗ', 0, 1.52, -.06, .26, '#f6ecd4', .1, 1.9); write(m, 'ΠΙΚΕΡΜΙ', 0, 1.16, -.06, .18, '#f0c878', .1, 1.4); return m
@thing('varelia', 200, .8)
def varelia(far):      # the wine-grower's gate: barrels, one on its stand with its tap, a table, a vine over a frame, a bulb or two
    m = M(66); s = 12 if not far else 7
    for x, z in ((-2.6, .6), (-1.75, .9), (-2.2, -.2)): m.lathe(x, 0, z, [(.30, 0), (.385, .3), (.40, .48), (.385, .66), (.30, .96), (.001, .965)], s, '#8a5a34'); [m.lathe(x, y, z, [(r + .008, 0), (r + .008, .05)], s, '#4a4642') for y, r in ((.14, .345), (.42, .398), (.76, .36))]
    for x in (1.0, 2.0): m.lathe(x, .85, .95, [(.30, 0), (.385, .3), (.40, .48), (.385, .66), (.30, .96), (.001, .965)], s, '#96643a', axis=(0, 0, -1)); m.box(x, 0, .5, .9, .48, .9, '#6a4a30')
    m.box(-.2, .74, -.3, 1.5, .06, .75, '#a87f52'); [m.box(-.2 + q * .62, 0, -.3 + r * .28, .06, .74, .06, WOOD) for q in (-1, 1) for r in (-1, 1)]; [m.lathe(-.7 + i * .2, .80, -.3 + .08 * (i % 2), [(.04, 0), (.04, .17), (.014, .23), (.014, .29)], 6, ('#4a1f2a', '#c9a84a', '#31452a')[i % 3]) for i in range(6)]
    [m.box(x, 0, z, .12, 2.6, .12, WOOD) for x in (-3.1, 2.7) for z in (-.9, 1.5)]; [m.box(-.2, 2.6, z, 6.4, .12, .12, WOOD) for z in (-.9, 1.5)]; [m.box(x, 2.72, .3, .08, .08, 2.8, WOOD) for x in np.arange(-3, 3, .75)]; [leaves(m, x, 2.62, .3 + .7 * math.sin(x * 2), .62, ('#b0552a', '#c8812f', '#8f8a3c')[i % 3], far, 9, .5) for i, x in enumerate(np.arange(-2.9, 2.7, .7))]; [m.ball(-2.6 + i * 1.0, 2.42, -.95, .07, '#ffe0a0', 5, 1) for i in range(6)]
    person(m, -.3, 0, .55, 0, '#f1ece0', '#3a3a42', 0, '#c9c2b4', 0, hands=((-.3, 1.0, -.45), (.3, 1.05, -.45)), far=far); m.box(-3.1, 1.5, -1.0, .05, .7, 1.1, '#5a2030'); return m
@thing('anarrichitiko', 260, 0)
def anarrichitiko(far):      # bougainvillea grown up a gable end, 7 m wide and as high
    m = M(67); R = m.R
    for i in range(1500 if not far else 260):      # leaves and flowers flat to the wall, thick below, in arms above
        t = R.random() ** 1.25; h = t * 6.8; w = 3.5 * (1 - .35 * t) * (.72 + .28 * math.sin(h * 2.1 + 1)); x = R.uniform(-w, w); f = math.sin(x * 2.3 + h * 1.4) + math.sin(x * 1.1 - h * 2.2) + R.uniform(-.9, .9) + t * .9
        c = tint(('#d02f84', '#e0559c', '#b8246c')[i % 3], R.uniform(.9, 1.1)) if f > .35 else tint(('#4f6e36', '#5f8240')[i % 2], R.uniform(.8, 1.2)); e = (.17 if not far else .42) * R.uniform(.8, 1.3); a = R.uniform(0, 3.14); z = -R.uniform(.05, .42) * (1.1 - t * .5); u = np.array([math.cos(a), math.sin(a), R.uniform(-.5, .5)]) * e; v = np.array([-math.sin(a), math.cos(a), R.uniform(-.5, .5)]) * e * .7; p = np.array([x, h + .15, z]); m.quad(p - u, p - v, p + u, p + v, c, both=True)
    [m.rod((x, 0, .1), (x * .4, 3.2, .1), .07, .04, 5, '#6a5138') for x in (-1.2, .3, 1.5)]; return m
CLOTH = ['#c8382c', '#2f66b0', '#f0ead8', '#e2a032', '#3f8a4a', '#7fb0de', '#d8467e', '#f6f6f2', '#2b3a4c']
for k in range(3):
    def kerkida(far, k=k):      # eight on a tier of marble, 6.6 m
        m = M(70 + k); R = m.R
        for i in range(8):
            if R.random() < .1: continue
            up = R.random() < .35; person(m, -2.9 + i * .83 + R.uniform(-.1, .1), 0, 0, R.uniform(-12, 12), CLOTH[R.integers(9)], ('#3a3a42', '#4a5a72', '#8a7a5a', '#2b2b33')[R.integers(4)], int(R.integers(3)), ('#3a2a20', '#2a201a', '#8a6a44', '#b8b2a6')[R.integers(4)], 1, hands=((-.34, 2.05, -.12), (.34, 2.0, -.12)) if up else ((-.16, .98, -.34), (.16, .98, -.34)), hat='#f0ead8' if R.random() < .16 else None, far=far)
        return m
    thing(f'kerkida{k}', 260, 0)(kerkida)
@thing('termatismos', 200, 0, [8, '#ffd9a0', .7, 2.4])
def termatismos(far):      # beyond the line: a table of medals and laurel, two who hand them out, three runners in their silver sheets
    m = M(74); m.box(0, 0, 0, 3.2, .78, .8, '#f4f1ea'); m.box(0, .5, -.41, 3.2, .28, .02, BLUE); [m.lathe(-1.3 + i * .33, .79, -.12, [(.075, 0), (.075, .02), (.001, .021)], 10 if not far else 6, '#e8b83c', .25) for i in range(9)]; [m.ring(-1.0 + i * 1.0, .84, .2, .17, .035, 10 if not far else 6, '#5f7a3a', axis=(0, 1, 0)) for i in range(3)]
    [m.box(q * 1.75, 0, .2, .06, 2.5, .06, '#8f9698') for q in (-1, 1)]; m.box(0, 2.35, .2, 3.6, .5, .05, BLUE); write(m, 'ΝΕΝΙΚΗΚΑΜΕΝ', 0, 2.45, .15, .28, '#ffffff', .5, 3.2)
    for q, c in ((-.8, '#2f66b0'), (.7, '#f0ead8')): person(m, q, 0, .75, 0, c, '#3a3a42', 0, '#3a2a20', 0, hands=((-.2, 1.1, -.5), (.2, 1.1, -.5)), far=far)
    for x, z, y, c in ((-2.6, -1.9, 150, 0), (-1.2, -2.3, 185, 1), (1.6, -2.0, 205, 2)):
        person(m, x, 0, z, y, ('#e2a032', '#c8382c', '#3f8a4a')[c], '#2b2b33', c, '#3a2a20', 0, hands=((-.3, 2.05, -.1), (.3, 2.0, -.1)) if c == 1 else ((-.12, 1.15, -.2), (.12, 1.15, -.2)), far=far)
        if c != 1: m.lathe(x, .62, z, [(.36, 0), (.33, .35), (.24, .82), (.12, .92)], 9 if not far else 6, '#d9dee2', 0, .8)
    return m
@thing('nisida2', 150, 0)
def nisida2(far):      # the strip as a dry garden: agaves, rosemary, pale stones
    m = M(52); R = m.R
    for x, z, r in ((-2.4, 0, .74), (1.3, .1, .84)):
        for i in range(14 if not far else 7):
            a, e = i * 2.4, .45 + .75 * (i % 5) / 5; d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); u = np.array([-math.sin(a), 0, math.cos(a)]) * .10; b = np.array([x, .02, z]); q = b + d * r * .45; t = b + d * r * 1.25; c = rgb(tint('#7f9a86', R.uniform(.85, 1.15))); m.add([b - u * .7, q - u, t, q + u, b + u * .7], [d * .3 + np.array([0, 1, 0])] * 5, c, [0, 1, 3, 0, 3, 4, 1, 2, 3, 0, 3, 1, 0, 4, 3, 1, 3, 2])
    [leaves(m, x, 0, z, r, c, far, 6, .7) for x, z, r, c in ((-.6, .2, .46, '#6f7f76'), (2.9, -.2, .44, '#75857a'), (-3.5, -.2, .36, '#8f9458'))]; blooms(m, -.6, .42, .2, .36, ['#8f9fd8', '#a9b4e2'], 16, far); [m.ball(x, .1, z, r, '#c4b9a2', 6 if not far else 4, sy=.65) for x, z, r in ((.2, -.35, .24), (-1.4, -.4, .3), (2.2, .4, .22))]; return m
@thing('proskynitari', 160, .5)
def proskynitari(far):      # a wayside shrine: a chapel no bigger than a letter box on its pillar, a small lamp in it
    m = M(53); m.box(0, -.3, 0, .62, .42, .62, '#cfc6b4'); m.box(0, .12, 0, .36, 1.0, .36, '#f3efe6'); m.box(0, 1.12, 0, .74, .07, .64, '#dcd5c6'); m.box(0, 1.19, 0, .62, .52, .52, '#f7f4ec'); m.box(0, 1.24, -.262, .36, .38, .02, '#3b2a1c'); m.box(0, 1.26, -.28, .07, .14, .03, '#ffc860', glow=1); [m.box(q * .2, 1.24, -.28, .03, .40, .03, '#2f6a9e') for q in (-1, 1)]
    m.lathe(0, 1.71, 0, [(.30, 0), (.30, .08), (.27, .2), (.17, .32), (.001, .37)], 10 if not far else 6, '#2f6a9e'); m.box(0, 2.06, 0, .035, .26, .035, '#f7f4ec'); m.box(0, 2.18, 0, .16, .035, .035, '#f7f4ec'); pot(m, .42, -.3, .12, .2, far); blooms(m, .42, .3, -.3, .12, [RED], 7, far); return m
@thing('pagkos', 190, .8)
def pagkos(far):      # a farmer's stall by the road: oranges, honey, a striped cloth
    m = M(54); m.box(0, 0, 0, 2.6, .78, 1.0, '#a87f52'); [m.box(q * 1.25, 0, r * .45, .07, 2.3 + (r > 0) * .3, .07, WOOD) for q in (-1, 1) for r in (-1, 1)]
    for i in range(8): x = -1.5 + i * .375; c = '#f3ecdc' if i % 2 else '#d9822b'; m.quad((x, 2.62, .62), (x + .375, 2.62, .62), (x + .375, 2.24, -.72), (x, 2.24, -.72), c, both=True); m.quad((x, 2.24, -.72), (x + .375, 2.24, -.72), (x + .375, 2.02, -.74), (x, 2.02, -.74), tint(c, .92), both=True)
    for i in range(4):
        x = -.95 + i * .63; m.box(x, .78, -.1, .56, .14, .72, '#c9a06a')
        if i == 3: [m.lathe(x - .16 + .16 * (j % 3), .92, -.3 + .2 * (j // 3), [(.06, 0), (.06, .15), (.05, .19), (.001, .19)], 6 if not far else 4, '#d99a2a') for j in range(6)]
        else: [m.ball(x - .18 + .12 * (j % 4) + .03 * (j // 4 % 2), .96 + .07 * (j // 12), -.36 + .16 * (j // 4 % 3 if j > 11 else j // 4), .075, ('#ee8a1f', '#f2b32c', '#c8d04a')[i], 6 if not far else 4) for j in range(18 if not far else 8)]
    return m
@thing('pagkaki', 110, .7)
def pagkaki(far):      # a bench of marble
    m = M(12); [m.box(q * .72, 0, 0, .24, .42, .48, MARBLE) for q in (-1, 1)]; m.box(0, .42, 0, 2.0, .11, .56, '#f1ebdc'); return m
@thing('sig', 220, .4, [4, '#ff5a4a', .4, 2.8])
def sig(far):      # traffic lights, at red: the road is the race's
    m = M(13); s = 7 if not far else 4; m.lathe(0, 0, 0, [(.12, 0), (.12, .3), (.06, .35), (.055, 3.3)], s, '#4c5557'); m.box(0, 2.5, -.1, .32, .92, .22, '#17191b')
    for i, c in enumerate(('#123a22', '#4a3510', '#ff4636')): m.lathe(0, 2.65 + i * .28, -.22, [(.10, 0), (.001, .004)], 9 if not far else 5, c, 1 if i == 2 else 0, axis=(0, 0, -1))
    return m
@thing('kados', 100, .7)
def kados(far):      # a bin on wheels, its round lid
    m = M(14); m.box(0, .12, 0, 1.15, .82, .78, '#4a6a52'); n = 6 if not far else 3; T = np.linspace(0, math.pi, n + 1)
    for a, b in zip(T, T[1:]): m.quad((-.6, .94 + math.sin(a) * .26, -math.cos(a) * .42), (.6, .94 + math.sin(a) * .26, -math.cos(a) * .42), (.6, .94 + math.sin(b) * .26, -math.cos(b) * .42), (-.6, .94 + math.sin(b) * .26, -math.cos(b) * .42), '#3a5642', both=True)
    [m.lathe(x, .1, z, [(.01, 0), (.1, 0), (.1, .07)], 7 if not far else 4, '#1c1e20', axis=(1, 0, 0)) for x in (-.5, .45) for z in (-.3, .3)]; m.box(0, .92, -.42, 1.2, .06, .06, '#2f4636'); return m
@thing('gates', 90, .5)
def gates(far):      # the cats of the corner, round their bowls
    m = M(15); C = ['#c98a4a', '#3a3632', '#e6dfd2', '#8f8a80', '#b9773a']
    for i, (x, z, a, sit) in enumerate(((-.7, .1, .6, 1), (-.2, -.45, 2.4, 0), (.45, -.2, -1.1, 0), (.9, .35, -2.2, 1), (.1, .65, 3.0, 1))):
        c = C[i]; ca, sa = math.cos(a), math.sin(a); q = lambda u, y, v=0: (x + u * ca - v * sa, y, z + u * sa + v * ca)
        if sit: m.rod(q(-.08, .02), q(.03, .27), .10, .07, 6 if not far else 4, c); hx, hy = .06, .34
        else: m.rod(q(-.20, .17), q(.12, .18), .075, .07, 6 if not far else 4, c); [m.rod(q(u, .16, v), q(u, 0, v), .02, .018, 3, c) for u in (-.16, .10) for v in (-.04, .04)]; hx, hy = .20, .24
        h = q(hx, hy); m.ball(*h, .068, c, 7 if not far else 4); m.rod(q(-.16, .08 if sit else .2), q(-.36, .05 if sit else .38), .022, .014, 4, c)
        for v in (-.035, .035): e = q(hx, hy + .05, v); m.lathe(*e, [(.025, 0), (.001, .05)], 4, c)
    [m.lathe(x, 0, z, [(.09, 0), (.12, .05), (.10, .04), (.01, .03)], 8 if not far else 5, col) for x, z, col in ((.12, -.05, SKY), (-.22, .1, RED))]; return m
@thing('kastana', 200, .6, [9, '#ffa858', .8, 1.6])
def kastana(far):      # chestnuts and corn over the coals, their smoke hood, a stool
    m = M(16); m.box(0, .32, 0, 1.5, .55, .75, '#8f3a30'); m.box(0, .87, 0, 1.6, .06, .85, '#4a4a48'); face(m, -.6, .6, .92, .97, -.44, '#ff7a2a', 1); [wheel(m, q * .72, .30, .1, .30, far) for q in (-1, 1)]; m.box(-.32, .93, 0, .72, .05, .6, '#ff8a3a', glow=.8)
    if not far: [m.ball(-.6 + .12 * (i % 6), .99, -.2 + .13 * (i // 6), .045, '#5a3420', 5) for i in range(24)]; [m.rod((.2 + .16 * i, 1.0, -.22), (.2 + .16 * i, 1.0, .1), .035, .02, 5, '#e6b23a') for i in range(4)]
    parasol(m, .1, .35, '#8f3a30', '#efe6d2', far, 1.3, 2.25); m.ball(.62, 1.85, -.1, .09, '#fff0c8', 6, 1); m.box(0, .42, -.39, 1.2, .3, .03, '#5f2420'); write(m, 'ΚΑΣΤΑΝΑ', 0, .49, -.41, .16, YEL, .4, 1.1); return m
@thing('koulouria', 170, .6)
def koulouria(far):      # bread rings on a glass cart
    m = M(17); m.box(0, .4, 0, 1.3, .5, .65, '#e8c33a'); m.box(0, .9, 0, 1.3, .62, .65, '#cfe0e2', gloss=.7); m.box(0, 1.52, 0, 1.4, .06, .75, WHITE); [wheel(m, q * .62, .32, 0, .32, far) for q in (-1, 1)]; [m.ring(-.45 + .3 * (i % 4), 1.05 + .2 * (i // 4), -.34, .09, .025, 9 if not far else 5, '#c98a3a', sides=4 if not far else 3) for i in range(12 if not far else 6)]; m.box(0, .5, -.34, 1.1, .28, .03, '#c8702f'); write(m, 'ΚΟΥΛΟΥΡΙΑ', 0, .57, -.36, .14, WHITE, .2, 1.0); return m
@thing('louloudia', 200, .8, [9, '#ffe6b8', .8, 2.3])
def louloudia(far):      # a flower stall: buckets on steps, a lit hut behind
    m = M(18); m.box(0, 0, .9, 3.4, 2.5, 1.2, '#3f6a4e'); face(m, -1.5, 1.5, .8, 2.2, .28, '#fff0c8', .7); m.quad((1.9, 2.15, -1.0), (-1.9, 2.15, -1.0), (-1.9, 2.65, .3), (1.9, 2.65, .3), '#efe9da', both=True); m.box(0, 2.5, .27, 2.2, .36, .05, WHITE); write(m, 'ΑΝΘΗ', 0, 2.57, .23, .24, GREEN, .3, 1.6)
    F = [['#e8405a', '#f3a0b0'], ['#f4c430', '#ffe07a'], ['#f3efe6', '#e6dce6'], ['#8a5ac0', '#c0a0e0'], ['#f07a2a', '#ffb05a']]
    for j in range(3):
        m.box(0, 0, -.05 - j * .42, 3.3, .62 - j * .24, .42, WOOD)
        for i in range(8 if not far else 4): x = -1.45 + i * (.415 if not far else .95); y = .62 - j * .24; m.lathe(x, y, -.05 - j * .42, [(.10, 0), (.14, .28)], 7 if not far else 4, '#6f7a7c'); leaves(m, x, y + .2, -.05 - j * .42, .19, '#4f7a3a', far, 2); blooms(m, x, y + .44, -.05 - j * .42, .17, F[(i + j * 2) % 5], 9 if not far else 4, far=0)
    return m
@thing('laiki0', 220, .8)
def laiki0(far): return stall(19, '#e8f0ea', '#4f8a5a', ['#e8871e', '#f2c230', '#d8e06a'], far)
@thing('laiki1', 220, .8)
def laiki1(far): return stall(20, '#f3e9d2', '#c8702f', ['#c8322c', '#6f9a3a', '#7a3a5a', '#e6dcc0'], far)
def stall(seed, a, b, cols, far):      # the street market: crates under a striped sheet
    m = M(seed); m.box(0, 0, 0, 3.4, .72, 1.3, '#7f8f86')
    for i in range(5):
        for j in range(2):
            x, z = -1.35 + i * .675, -.32 + j * .62; m.box(x, .72 + j * .16, z, .60, .20, .56, WOOD); c = cols[(i + j * 2) % len(cols)]
            if far: m.box(x, .92 + j * .16, z, .5, .08, .48, c); continue
            [m.ball(x - .2 + .135 * (k % 4), .95 + j * .16 + .03 * (k % 3), z - .18 + .13 * (k // 4), .075, tint(c, .88 + .06 * (k % 4)), 5) for k in range(16)]
    [m.box(x, 0, z, .05, 2.45, .05, STEEL) for x in (-1.7, 1.7) for z in (-.9, .75)]; n = 8 if not far else 4; [m.quad((1.9 - (i + 1) * 3.8 / n, 2.3, -1.25), (1.9 - i * 3.8 / n, 2.3, -1.25), (1.9 - i * 3.8 / n, 2.65, .95), (1.9 - (i + 1) * 3.8 / n, 2.65, .95), a if i % 2 else b, both=True) for i in range(n)]
    if not far: [m.box(-1.1 + i * 1.1, 1.0, -.66, .22, .16, .02, WHITE) for i in range(3)]
    return m
@thing('stoiva', 130, .7)
def stoiva(far):      # crates of oranges left by the road
    m = M(21)
    for x, y, z in ((-.35, 0, 0), (.35, 0, .05), (0, .32, 0)): m.box(x, y, z, .64, .30, .44, WOOD); [m.ball(x - .22 + .15 * (k % 4), y + .33, z - .13 + .13 * (k // 4), .075, '#e8871e', 5) for k in range(12 if not far else 4)]
    return m


# ---------------------------------------------------------------------------------------------------------------- walls, railings, fields
@thing('kagkela', 210, 0)
def kagkela(far):      # 4 m of park railing on a low wall
    m = M(22); m.box(0, -.4, 0, 4.03, .95, .36, '#d6cbb4'); m.box(0, .55, 0, 4.03, .08, .44, '#e6dcc6'); m.box(-2, .5, 0, .34, 1.75, .40, '#dcd1ba'); m.box(-2, 2.25, 0, .46, .12, .52, '#ece3cf')
    for y in (.80, 1.85): m.box(0, y, 0, 3.9, .05, .05, IRON)
    for i in range(18 if not far else 7): x = -1.8 + i * (3.72 / (17 if not far else 6)); m.box(x, .63, 0, .028 if not far else .05, 1.42, .028, IRON)
    return m
def wall(seed, kind):
    def f(far):
        m = M(seed)
        if kind == 0: m.box(0, -.5, 0, 3.03, 1.35, .24, '#f1ece0'); m.box(0, .85, 0, 3.03, .08, .32, '#d9cfba'); [leaves(m, x, .75, .55, .58, '#4f6a34', far, 8, .9) for x in (-1.1, -.1, .95)]
        elif kind == 1:      # wire on a kerb, bougainvillea over it
            m.box(0, -.5, 0, 3.03, .85, .22, '#cfc6b4'); [m.rod((q * 1.5, .3, 0), (q * 1.5, 1.6, 0), .025, .025, 4, '#5f7a68') for q in (-1, 1)]; [m.box(0, y, 0, 3.0, .02, .02, '#5f7a68') for y in (.7, 1.1, 1.55)]; leaves(m, -.5, .5, .25, .85, '#5a7440', far, 9); leaves(m, .6, .75, .2, .75, '#5a7440', far, 8); blooms(m, 0, 1.35, .12, 1.15, ['#c8307a', '#d8508a', '#b02468'], 60, far)
        elif kind == 2: m.box(0, -.5, 0, 3.03, .95, .30, '#c9b48e'); m.box(0, .45, 0, 3.03, .07, .38, '#dccba8'); [m.box(x, .52, 0, .045, .75, .045, WHITE) for x in np.linspace(-1.4, 1.4, 11 if not far else 5)]; m.box(0, 1.25, 0, 3.0, .05, .06, WHITE); leaves(m, .4, .2, .6, .7, '#6f7f44', far, 8)
        else: m.box(0, -.5, 0, 3.03, .75, .22, '#d8d0c0'); m.box(0, .25, .08, 3.03, 1.2, .55, '#46602f'); [leaves(m, x, y, z, .46, '#55753e', far, 13, .95, dark=.86) for x in (-1.25, -.62, 0, .62, 1.25) for y, z in ((.35, -.22), (.95, -.12), (1.2, .12))]
        return m
    return f
for k in range(4): thing(f'mantra{k}', 170, 0)(wall(30 + k, k))
@thing('pezouli', 170, 0)
def pezouli(far):      # 4 m of a low wall to sit on, white with a stone top
    m = M(34); m.box(0, -.6, 0, 4.02, 1.08, .40, '#f1ece0'); m.box(0, .48, 0, 4.02, .10, .56, '#d9cfba'); return m
@thing('porta', 170, 0)
def porta(far):      # a garden gate between two posts, a lamp on one
    m = M(35); [m.box(q * 1.35, -.4, 0, .42, 2.3, .42, '#efe9db') or m.box(q * 1.35, 1.9, 0, .54, .1, .54, '#d9cfba') for q in (-1, 1)]; [m.box(-1.0 + i * .2, .1, 0, .035, 1.45, .035, '#2f5a7a') for i in range(11 if not far else 5)]; [m.box(0, y, 0, 2.2, .05, .05, '#2f5a7a') for y in (.2, 1.45)]; m.ball(1.35, 2.14, 0, .14, '#fff0cc', 6, .9); return m
@thing('xerolithia', 210, 0)
def xerolithia(far):      # 4 m of dry-stone wall
    m = M(36); R = m.R
    if far: m.box(0, -.4, 0, 4.1, 1.22, .55, '#b3a486'); [m.box(-1.8 + i * .6, .78, 0, .52, .16, .5, tint('#bfb093', R.uniform(.85, 1.1))) for i in range(7)]; return m
    m.box(0, -.4, 0, 4.0, 1.1, .36, '#6f634e')
    for j in range(4):
        x = -2.02
        while x < 1.98: w = min(R.uniform(.28, .62), 2.04 - x); h = R.uniform(.19, .25); [m.box(x + w / 2, -.12 + j * .225 + R.uniform(-.02, .02), q * .17, w - .02, h, .24, tint(('#b9aa8c', '#a89a80', '#c4b698', '#9c907a')[R.integers(4)], R.uniform(.86, 1.12)), yaw=R.uniform(-.06, .06)) for q in (-1, 1)]; x += w
    return m
@thing('thermokipio', 520, 0)
def thermokipio(far):      # a tunnel of milky sheeting, 24 m long: tomatoes on the plain
    m = M(37); n = 9 if not far else 5; T = np.linspace(0, math.pi, n + 1); L = 24
    for a, b in zip(T, T[1:]): p = lambda t, z: (math.cos(t) * 3.9, math.sin(t) * 2.9, z); m.quad(p(a, -L / 2), p(a, L / 2), p(b, L / 2), p(b, -L / 2), '#e4ebe6' if int(a * 10) % 2 else '#d8e2dc', .04, .45, both=True)
    for z, q in ((-L / 2, -1), (L / 2, 1)): m.add([(0, 0, z)] + [(math.cos(t) * 3.9, math.sin(t) * 2.9, z) for t in T], [(0, 0, q)] * (n + 2), rgb('#cfdad4'), [v for i in range(n) for v in (0, i + 1, i + 2, 0, i + 2, i + 1)]); m.box(0, 0, z + q * .02, 1.6, 2.1, .06, '#7f9a8c')
    if not far: [m.ring(0, 0, z, 3.4, .04, 20, '#9fb0a8', sides=3) for z in ()]
    return m
def field(seed, cols, soil, sy=.8, size=.24):
    def f(far):      # a bed 9.4 by 12.2 m: rows along the road's other way
        m = M(seed); m.box(0, -.6, 0, 9.42, .63, 12.2, soil)
        for i in range(8):
            c = cols[i % len(cols)]; x = -4.1 + i * 1.17; m.box(x, .0, 0, .62, .14, 12.1, tint(soil, .86))
            if c: [m.lathe(x, .12, -5.7 + k * (.76 if not far else 2.4), [(size * .5, 0), (size, size * .5 * sy), (size * .7, size * 1.1 * sy), (.01, size * 1.35 * sy)], 6 if not far else 4, tint(c, m.R.uniform(.85, 1.15))) for k in range(16 if not far else 5)]
        return m
    return f
for n, a in (('lachanika', (38, ('#7fa24a', '#7fa24a', '#8fb055', '#7fa24a'), '#7a5c40')), ('lachanika1', (48, ('#5f8a5a', '#6a4a72', '#5f8a5a', '#4f7a4a'), '#735538', .9, .30)), ('orgomeno', (49, (None,), '#8a6444'))): thing(n, 330, 0)(field(*a))
@thing('kypseles', 200, .6)
def kypseles(far):      # beehives painted blue and white under the pines
    m = M(39); [m.box(x, .12, z, .52, .55, .46, c) or m.box(x, .67, z, .6, .08, .54, '#c9c9c4') or m.box(x, 0, z, .44, .12, .4, '#8f887a') for x, z, c in ((-1.8, 0, SKY), (-.9, .2, WHITE), (0, -.05, '#e6c86a'), (.9, .15, SKY), (1.8, 0, WHITE), (-1.3, 1.3, WHITE), (.4, 1.4, '#e6c86a'), (1.4, 1.25, SKY))]; return m
@thing('ampeli', 210, 0)
def ampeli(far):      # 8 m of a row of vines, red with autumn, on wires
    m = M(40); [m.rod((x, 0, 0), (x, 1.65, 0), .035, .03, 4, '#8a7a62') for x in (-4, 0, 4)]; [m.box(0, y, 0, 8, .015, .015, '#8f9290') for y in (.9, 1.45)]; [m.rod((x, 0, 0), (x + .1, .85, .03), .045, .03, 4, '#5a4636') for x in np.arange(-3.4, 4, 1.35)]
    for x in np.arange(-3.7, 4, .72 if not far else 1.5): leaves(m, x, .72, 0, .50 if not far else .8, ('#a8602c', '#b07a34', '#9a5430', '#94803a')[int(x * 7) % 4], far, 11, .95)
    return m
@thing('varka', 420, 0)
def varka(far):      # a fishing boat, white and blue, a lamp on its stern
    m = M(41); n = 9 if not far else 5; X = np.linspace(-3.4, 3.6, n); w = lambda x: 1.15 * (1 - abs(x / 3.75) ** 2.6); h = lambda x: .75 + .055 * x * x * (1 if x > 0 else .5)
    for a, b in zip(X, X[1:]):
        for q in (-1, 1): m.quad((a, -.35, q * w(a) * .5), (b, -.35, q * w(b) * .5), (b, h(b), q * w(b)), (a, h(a), q * w(a)), WHITE, both=True); m.quad((a, h(a) - .16, q * w(a) * 1.02), (b, h(b) - .16, q * w(b) * 1.02), (b, h(b) + .04, q * w(b) * 1.04), (a, h(a) + .04, q * w(a) * 1.04), BLUE, both=True)
        m.quad((a, .42, -w(a) * .8), (a, .42, w(a) * .8), (b, .42, w(b) * .8), (b, .42, -w(b) * .8), '#b08a5a')
    m.box(-1.0, .42, 0, 1.5, 1.5, 1.25, WHITE); m.box(-1.0, 1.92, 0, 1.8, .1, 1.5, SKY); m.box(-1.0, 1.25, 0, 1.52, .45, 1.27, '#2f4654', gloss=.6); m.rod((1.6, .4, 0), (1.6, 3.4, 0), .045, .03, 4, WOOD); m.ball(-3.0, 1.75, 0, .13, '#fff0c0', 6, 1); return m


# ---------------------------------------------------------------------------------------------------------------- finds, and the last streets
def man(m, x, z, yaw, far, skin='#c99a74', pose='run'):
    """a figure for the few who stand in armour or at guard: returns the joint function"""
    ca, sa = math.cos(yaw), math.sin(yaw); return lambda a, y, b: (x + a * ca + b * sa, y, z - a * sa + b * ca)
@thing('oplitis', 170, .5)
def oplitis(far):      # the messenger: bronze helmet with its crest, cuirass, round shield, running beside you in earnest
    m = M(42); s = 8 if not far else 5; J = man(m, 0, 0, 0, far); L = lambda a, b, r0, r1, c: m.rod(J(*a), J(*b), r0, r1, s, c); SK, BR, RD = '#c08c66', '#c9a04a', '#a8302a'      # (he runs towards −z)
    L((-.10, .92, .02), (-.11, .62, -.34), .085, .065, SK); L((-.11, .62, -.34), (-.11, .22, -.20), .062, .045, BR); L((-.11, .20, -.2), (-.11, .16, -.42), .045, .035, '#7a5434'); L((.10, .92, .04), (.11, .50, .22), .085, .065, SK); L((.11, .50, .22), (.11, .42, .66), .06, .045, BR); L((.11, .42, .66), (.11, .24, .74), .045, .035, '#7a5434')
    m.lathe(0, .82, .02, [(.25, 0), (.19, .24)], s, RD); m.lathe(0, 1.02, 0, [(.165, 0), (.20, .22), (.21, .40), (.09, .50)], s, BR, 0, .6); L((0, 1.5, -.02), (0, 1.60, -.04), .06, .055, SK); m.ball(0, 1.72, -.06, .115, BR, s, 0, .6, sy=1.2); face(m, -.05, .05, 1.64, 1.72, -.185, SK); m.box(0, 1.86, .02, .035, .15, .40, RD); m.box(0, 1.70, .20, .035, .20, .08, RD)
    L((.20, 1.44, 0), (.34, 1.18, .16), .055, .045, SK); L((.34, 1.18, .16), (.30, 1.28, -.10), .042, .035, SK); L((-.20, 1.44, 0), (-.36, 1.20, -.12), .055, .045, SK); m.lathe(-.46, 1.18, -.12, [(.42, 0), (.40, .03), (.22, .09), (.01, .11)], 16 if not far else 9, BR, 0, .55, axis=(-1, 0, -.15)); m.ring(-.47, 1.18, -.12, .38, .025, 16 if not far else 9, RD, axis=(-1, 0, -.15), sides=3); return m
@thing('tsolias', 170, .5)
def tsolias(far):      # a palace guard at his box: white kilt, red cap with its tassel, tufted shoes
    m = M(43); s = 9 if not far else 5; m.box(.95, 0, .35, 1.15, 2.4, 1.1, '#f1efe8'); [m.box(.95, y, -.21, 1.15, .22, .02, BLUE) for y in (.1, .6, 1.1, 1.6)]; m.box(.95, 2.4, .35, 1.35, .12, 1.3, BLUE); m.add([(.25, 2.52, -.32), (1.65, 2.52, -.32), (.95, 3.05, -.32)], [(0, 0, -1)] * 3, rgb('#f1efe8'), [0, 2, 1, 0, 1, 2]); face(m, .55, 1.35, .05, 2.1, -.22, '#3a4654')
    for q in (-1, 1): m.rod((q * .09, .06, 0), (q * .10, .86, 0), .058, .08, s, '#f3f1ea'); m.box(q * .09, 0, -.05, .10, .09, .28, '#a8302a'); m.ball(q * .09, .10, -.20, .055, '#1c1c1e', 6)
    m.lathe(0, .78, 0, [(.34, 0), (.30, .06), (.17, .32)], 16 if not far else 8, '#f6f4ee'); m.lathe(0, 1.08, 0, [(.165, 0), (.20, .24), (.20, .36), (.08, .46)], s, '#2a3a5c'); m.box(0, 1.10, -.17, .16, .32, .04, '#d8b04a'); m.rod((0, 1.52, 0), (0, 1.62, 0), .055, .055, s, '#d0a07a'); m.ball(0, 1.72, 0, .105, '#d0a07a', s, sy=1.15); m.lathe(0, 1.78, 0, [(.115, 0), (.105, .13), (.01, .14)], s, '#b02a2a'); m.rod((.08, 1.88, .02), (.16, 1.30, .06), .012, .03, 4, '#17181c')
    for q in (-1, 1): m.rod((q * .20, 1.46, 0), (q * .27, 1.18, -.02), .058, .05, s, '#f3f1ea'); m.rod((q * .27, 1.18, -.02), (q * .24, .94, -.06), .05, .04, s, '#f3f1ea')
    m.rod((-.26, .02, -.12), (-.24, 1.62, -.06), .022, .012, 4, '#5a4030'); return m
@thing('sinema', 420, 0, [26, '#dfe9ff', .7, 6])
def sinema(far):      # the open-air cinema on its last warm night: a white wall alight with a film, rows of canvas chairs, bulbs over the door
    m = M(44); W = 15; m.box(0, 0, 13, W + 1.4, 8.6, .5, '#e6e1d4'); face(m, -W / 2, W / 2, 1.4, 7.9, 12.72, '#7fa0c8', .8); face(m, -W / 2, W / 2, 1.4, 3.4, 12.70, '#3a4a5c', .7); m.lathe(3.2, 5.9, 12.66, [(.95, 0), (.001, .004)], 18 if not far else 9, '#fff3d0', 1, axis=(0, 0, -1))
    for x, h in ((-5.4, 2.4), (-3.9, 3.2), (-2.6, 1.8)): face(m, x - .7, x + .7, 1.4, 1.4 + h, 12.67, '#1d2430', .3)
    face(m, .3, 1.3, 2.5, 5.0, 12.65, '#d8a07a', .75); m.lathe(.8, 5.3, 12.64, [(.52, 0), (.001, .004)], 12, '#e0b08a', .8, axis=(0, 0, -1)); face(m, .2, 1.4, 1.4, 2.6, 12.64, '#a8302a', .7)
    for x in (-W / 2 - .7, W / 2 + .7): m.box(x, 0, 6.3, .3, 2.5, 13.4, '#f1ece0'); [leaves(m, x, 2.2, z, .8, '#5a7440', far, 5) for z in np.arange(1.5, 12, 2.1 if not far else 4)]; 
    for j in range(6 if not far else 3):
        for i in range(12 if not far else 4): x, z = -W / 2 + 1.6 + i * (W - 3.2) / (11 if not far else 3), 2.6 + j * (1.35 if not far else 2.7); m.box(x, .4, z, .52, .05, .5, ('#2f6a9e', '#c8702f')[j % 2]); m.box(x, .45, z - .24, .52, .5, .05, ('#2f6a9e', '#c8702f')[j % 2]); [m.box(x + q * .24, 0, z, .04, .42, .44, WOOD) for q in (-1, 1)] if not far else None
    for q in (-1, 1): m.box(q * 5.0, 0, 0, 6.4, 3.0, .3, '#efe8d8'); face(m, q * 5.0 - 2.4, q * 5.0 + 2.4, .7, 2.5, -.17, '#efe8d8'); [face(m, q * 5.0 - 2.1 + i * 1.5, q * 5.0 - .9 + i * 1.5, .8, 2.4, -.18, c, .45) for i, c in enumerate(('#c8702f', '#2f6a9e', '#a8302a'))]; [(m.lathe(q * 5.0 - 1.5 + i * 1.5, 1.85, -.19, [(.30, 0), (.001, .004)], 12 if not far else 6, c, .6, axis=(0, 0, -1)), face(m, q * 5.0 - 2.0 + i * 1.5, q * 5.0 - 1.0 + i * 1.5, .9, 1.22, -.195, d, .5)) for i, (c, d) in enumerate((('#f6d48a', '#5a2a1c'), ('#f3ead0', '#16324a'), ('#f0b060', '#3a1210')))]
    m.box(0, 3.0, 0, 9.0, 1.15, .4, '#1f2a3a'); write(m, 'ΘΕΡΙΝΟ ΣΙΝΕΜΑ', 0, 3.28, -.23, .56, '#ffe2a0', 1, 7.6); [m.ball(-4.4 + i * 8.8 / 21, y, -.24, .07, '#fff0c0', 4, 1) for i in range(22 if not far else 0) for y in (3.08, 4.07)]; return m
@thing('lychnos', 900, 0, [7, '#ffb65a', .6, .6])
def lychnos(far):      # an oil lamp on a tier of the stadium
    m = M(47); m.lathe(0, 0, 0, [(.20, 0), (.26, .12), (.22, .22)], 7 if not far else 4, '#b98a4a'); m.lathe(0, .2, 0, [(.11, 0), (.17, .16), (.09, .42), (.01, .66)], 5 if not far else 4, '#ffc66a', 1); return m
@thing('provoleas', 1600, 0, [46, '#fff0d4', .9, 22])
def provoleas(far):      # a floodlight mast behind the last tier
    m = M(48); m.lathe(0, -8, 0, [(.45, 0), (.22, 30)], 8 if not far else 5, '#8f9698'); m.box(0, 21.4, 0, 5.2, 2.6, .5, '#4a5052'); [m.box(-2.0 + i * 1.0, 21.6 + j * 1.15, -.30, .78, .9, .1, '#fff6e2', glow=1) for i in range(5) for j in range(2)]; return m
@thing('simaiostolismos', 230, .3)
def simaiostolismos(far):      # a flagpole
    m = M(45); m.lathe(0, 0, 0, [(.16, 0), (.12, .2), (.05, .25), (.04, 6.4)], 7 if not far else 4, WHITE); m.ball(0, 6.48, 0, .09, '#d8b04a', 6); flag(m, .05, 6.3, 0, 2.1); return m
@thing('toxo', 420, 0, [14, '#ffd89a', .8, 5])
def toxo(far):      # a gate of laurel and light over the last street: two marble pylons, the garland between
    m = M(46); [m.box(q * 5.9, 0, 0, 1.1, 6.6, 1.1, MARBLE, glow=.14) or m.box(q * 5.9, 6.6, 0, 1.5, .35, 1.5, '#f1ebdc', glow=.2) or m.box(q * 5.9, 0, 0, 1.4, .5, 1.4, '#d6cbb4') for q in (-1, 1)]; n = 26 if not far else 9
    for i in range(n): t = (i + .5) / n; x = -5.5 + 11 * t; y = 6.1 + 1.5 * math.sin(t * math.pi); leaves(m, x, y - .3, 0, .42, '#5f7a3a', far, 4) if not far else m.ball(x, y, 0, .6, '#5f7a3a', 5); m.ball(x, y - .42, -.3, .10, '#ffe6a8', 5, 1)
    return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('sedan', 'hatch', 'suv', 'taxi', 'truck', 'scooter', 'bikes', 'sedan')}
    for n, f in EXTRA.items(): A[n] = two(f)
    d = {'format': T['format'], 'note': 'Athens: tools/athens/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/athens/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f)
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
