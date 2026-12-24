#!/usr/bin/env python3
"""[sydney treatment, 23 Dec 2026] What stands in Sydney's streets and sails on its harbour, a street kit (helpers: tools/pittsburgh_kit.py, tools/london/kit.py; placed by tools/sydney/life.py). All look out along −z, boats sail along −z.
  sy_lamp a street's twin lamp, sy_lantern the old quarter's · sy_wall 12 m of the gardens' sandstone wall and railing, sy_gatepost its end · sy_rail 6 m of harbour rail, sy_bollard · sy_para 8 m of the bridge approach's parapet, sy_parab 4 m · sy_table tables under a parasol · sy_tub a palm in a tub, sy_bed blue flowers behind a hedge
  sy_tram, sy_bus · sy_flag · sy_ibis, sy_cockatoo · sy_cannon · sy_ferry, sy_yacht, sy_liner      python3 tools/sydney/street_kit.py      → models/sydney/street.json"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import london.kit as L
from london.kit import LITW, M, P, keep, lx, pane, rgb, turn
SAND, PALE, DEEP, DARK, GREEN, CREAM, WHITE, TEAK = '#c3a067', '#d8bd8c', '#a5834d', '#1f2a28', '#23493a', '#efe6cc', '#f2f3f1', '#8a5f38'
for d in (L.ASSETS, L.REACH, L.FOOT, L.GLOW): d.clear()


def lamp(far):
    m = M(1); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.36, 0), (.36, .35), (.24, .5), (.2, 1.1), (.13, 1.3), (.1, 5.2), (.15, 5.3), (.09, 5.5), (.05, 6.0)], s, DARK)
    for q in (-1, 1): p = [(0, 5.0, 0), (q * .4, 5.45, 0), (q * .8, 5.5, 0), (q * .95, 5.3, 0)]; [m.rod(a, b, .045, .04, 4, DARK) for a, b in zip(p, p[1:])]; m.lathe(q * .95, 5.18, 0, [(.06, .14), (.22, .08), (.24, 0)], s, DARK); m.ball(q * .95, 4.94, 0, .27, '#fff0cf', 9 if not far else 6, 1)
    return m
def lantern(far):
    m = M(2); m.lathe(0, 0, 0, [(.26, 0), (.26, .3), (.14, .5), (.09, .8), (.07, 3.5), (.12, 3.6)], 7 if not far else 5, DARK); m.lathe(0, 3.62, 0, [(.13, 0), (.25, .6)], 6, '#ffe2a4', 1); m.lathe(0, 4.22, 0, [(.31, 0), (.2, .2), (.06, .34), (.03, .52)], 6, DARK); [m.rod((math.cos(a) * .13, 3.62, math.sin(a) * .13), (math.cos(a) * .26, 4.24, math.sin(a) * .26), .015, .015, 3, DARK) for a in np.arange(6) * 1.0472]; lx(m, -.45, .45, 3.3, 3.34, -.02, .02, DARK); return m
def wall(far):      # a sandstone foot with a coping, iron spears between two piers
    m = M(3); lx(m, -6, 6, -.8, .95, -.24, .24, SAND); lx(m, -6, 6, .95, 1.12, -.32, .32, PALE); lx(m, -6.02, -5.3, -.8, 2.55, -.42, .42, SAND); lx(m, -6.1, -5.22, 2.55, 2.78, -.5, .5, PALE); m.lathe(-5.66, 2.78, 0, [(.42, 0), (.16, .32), (.24, .5), (.02, .82)], 6, PALE)
    if not far:
        for i, x in enumerate(np.arange(-5.2, 5.9, .92)): lx(m, x, x + .02, .0, .92, -.255, -.23, DEEP)
        lx(m, -6, 6, .45, .475, -.255, -.23, DEEP)
    n = 38 if not far else 10
    for i in range(n): x = -5.1 + 11.0 * i / (n - 1); lx(m, x - .018 * (1 if not far else 2.4), x + .018 * (1 if not far else 2.4), 1.12, 2.28, -.018, .018, DARK); far or m.lathe(x, 2.28, 0, [(.045, 0), (.004, .2)], 4, DARK)
    lx(m, -5.3, 6, 2.05, 2.1, -.03, .03, DARK); lx(m, -5.3, 6, 1.28, 1.33, -.03, .03, DARK); return m
def gatepost(far): m = M(4); lx(m, -.55, .55, -.8, 3.1, -.55, .55, SAND); lx(m, -.7, .7, 3.1, 3.4, -.7, .7, PALE); lx(m, -.62, .62, -.8, .7, -.62, .62, DEEP); m.lathe(0, 3.4, 0, [(.5, 0), (.2, .3), (.42, .7), (.36, 1.0), (.04, 1.3)], 9 if not far else 6, PALE); return m
def rail(far):
    m = M(5); lx(m, -3, 3, -.5, .12, -.2, .2, PALE); [(m.lathe(x, .1, 0, [(.13, 0), (.13, .1), (.065, .2), (.055, .95), (.1, 1.02), (.02, 1.16)], 7 if not far else 4, GREEN)) for x in (-2.95, -.95, 1.05)]
    for y, r in ((1.0, .035), (.7, .02), (.42, .02)): m.rod((-3, y, 0), (3, y, 0), r, r, 4, GREEN)
    return m
def bollard(far): m = M(6); m.lathe(0, 0, 0, [(.2, 0), (.2, .12), (.13, .2), (.11, .75), (.16, .8), (.16, .9), (.02, 1.02)], 8 if not far else 5, DARK); return m
def para(far):      # the approach's concrete parapet: a rail on squat posts over a solid foot
    m = M(7); lx(m, -4, 4, -1.2, .46, -.2, .24, '#cfc6b4'); lx(m, -4, 4, .98, 1.2, -.27, .3, '#ddd5c4'); [lx(m, x - .13, x + .13, .46, .98, -.13, .13, '#c4bba8') for x in np.arange(-3.6, 3.7, .8 if not far else 2.4)]; lx(m, -4, -3.4, -1.2, 1.32, -.34, .37, '#ddd5c4'); return m
def parab(far):      # the same on a bend, 4 m of it
    m = M(20); lx(m, -2.1, 2.1, -1.2, .46, -.2, .24, '#cfc6b4'); lx(m, -2.1, 2.1, .98, 1.2, -.27, .3, '#ddd5c4'); [lx(m, x - .13, x + .13, .46, .98, -.13, .13, '#c4bba8') for x in np.arange(-1.6, 1.7, .8 if not far else 1.6)]; return m
def table(far):
    m = M(8); R = np.random.default_rng(3)
    for x in (-1.25, 1.25):
        m.lathe(x, 0, 0, [(.25, 0), (.05, .06), (.04, .7), (.42, .72), (.42, .76)], 9 if not far else 6, '#5a4632'); m.ball(x, .84, 0, .07, '#ffd08a', 5, 1)
        for a in (0, 2.1, 4.2): cx, cz = x + math.cos(a) * .72, math.sin(a) * .72; lx(m, cx - .2, cx + .2, .42, .47, cz - .2, cz + .2, '#3f6a55'); [m.rod((cx + i * .16, 0, cz + k * .16), (cx + i * .16, .44, cz + k * .16), .018, .018, 3, DARK) for i in (-1, 1) for k in (-1, 1)] if not far else None; b = np.array([math.cos(a), math.sin(a)]) * .2; m.box(cx + b[0], .47, cz + b[1], .38, .42, .04, '#3f6a55', yaw=math.pi / 2 - a)
        m.rod((x, .7, 0), (x, 2.45, 0), .03, .03, 4, '#d8d0c0'); m.lathe(x, 2.0, 0, [(1.2, 0), (.62, .3), (.03, .5)], 8, CREAM); m.lathe(x, 1.86, 0, [(1.2, 0), (1.2, .14)], 8, CREAM); m.lathe(x, 1.99, 0, [(1.18, 0), (.03, .46)], 8, '#cbbf9f', .12)
    return m
def tub(far):
    m = M(9); m.lathe(0, 0, 0, [(.36, 0), (.5, .62), (.55, .66), (.5, .7), (.02, .64)], 9 if not far else 6, '#8a6d48'); R = np.random.default_rng(5); m.lathe(0, .6, 0, [(.1, 0), (.07, .9)], 5, '#6b5a40')
    for i in range(15 if not far else 7):
        a = i * 2.4 + R.random(); e = R.uniform(.25, 1.0); p0 = np.array([0, 1.45, 0]); d = np.array([math.cos(a), 0, math.sin(a)]); q = [p0 + d * t * 1.15 * (.6 + e * .5) + [0, (1.2 * (1.25 - e) * t - 1.0 * e * t * t) * 1.1, 0] for t in np.linspace(0, 1, 4)]; w = np.array([-d[2], 0, d[0]])
        for j in range(3): b, c = (.05, .13, .09, .01)[j:j + 2]; m.quad(q[j] - w * b, q[j] + w * b, q[j + 1] + w * c, q[j + 1] - w * c, ('#4f7a3a', '#5d8a44', '#436b34')[i % 3], both=True)
    return m

def bed(far):      # a clipped hedge round blue agapanthus, 5 m of it
    m = M(19); lx(m, -2.5, 2.5, 0, .22, -.62, .62, '#b5ac9a'); R = np.random.default_rng(9)
    for z in (-.5, .5): lx(m, -2.42, 2.42, .2, .56, z - .1, z + .1, '#3f6a34')
    for i in range(70 if not far else 26): x, z, h = R.uniform(-2.3, 2.3), R.uniform(-.34, .34), R.uniform(.35, .6); d = np.array([R.normal() * .22, 0, R.normal() * .22]); w = np.array([.04, 0, .03]); m.quad((x - w[0], .2, z - w[2]), (x + w[0], .2, z + w[2]), (x + d[0] + .01, h, z + d[2]), (x + d[0] - .01, h, z + d[2]), ('#5b8a3c', '#4a7834', '#6f9a48')[i % 3], both=True)
    for i in range(22 if not far else 11): x, z, h = R.uniform(-2.2, 2.2), R.uniform(-.32, .32), R.uniform(.72, .98); far or m.rod((x, .3, z), (x, h, z), .012, .01, 3, '#6f9a48'); m.ball(x, h, z, R.uniform(.10, .14) * (1.3 if far else 1), ('#5a63c8', '#6f78d8', '#4a52b4', '#eceafa')[min(3, R.integers(7) % 4)], 6 if not far else 4)
    return m


def wheels(m, xs, zs, r=.46): [m.lathe(x - .12 * (1 if x > 0 else -1), r, z, [(.02, -.12), (r, -.12), (r, .12), (.02, .13)], 10, '#17181a', axis=(1, 0, 0)) for x in xs for z in zs]
def tram(far):      # a low red and white tram of three cars, its lights on
    m = M(10); W = 2.65
    for i, (z0, z1) in enumerate(((-16, -5.7), (-5.2, 5.2), (5.7, 16))):
        lx(m, -W / 2, W / 2, .22, 1.05, z0, z1, '#b3202a'); lx(m, -W / 2, W / 2, 1.05, 3.3, z0, z1, '#efeeea'); lx(m, -W / 2 + .2, W / 2 - .2, 3.3, 3.62, z0 + .4, z1 - .4, '#b9bcbd'); lx(m, -W / 2 - .015, W / 2 + .015, 1.25, 2.75, z0 + .3, z1 - .3, '#26343c', .05)
        for s in (-1, 1):
            n = len(m.V); w = z1 - z0; [pane(m, x, 1.4, 1.35, 1.2, -.03, '#ffe6b8', .7) for x in np.arange(-w / 2 + 1.2, w / 2 - .6, 1.75)]; lx(m, -w / 2, w / 2, 2.95, 3.1, -.03, 0, '#b3202a'); turn(m, n, 90 * s, -s * W / 2, 0, (z0 + z1) / 2)
    for z in (-5.45, 5.45): lx(m, -W / 2 + .12, W / 2 - .12, .4, 3.2, z - .27, z + .27, '#2a2c2e')
    for s in (-1, 1):
        n = len(m.V); m.quad((W / 2, 1.05, -16), (-W / 2, 1.05, -16), (-W / 2 + .15, .4, -17.2), (W / 2 - .15, .4, -17.2), '#b3202a', both=True); m.quad((W / 2 - .15, 1.05, -17.0), (-W / 2 + .15, 1.05, -17.0), (-W / 2 + .1, 3.2, -16.1), (W / 2 - .1, 3.2, -16.1), '#22303a', .06, .95, both=True); lx(m, -W / 2 + .1, W / 2 - .1, .3, 1.05, -17.0, -16, '#b3202a'); [m.quad((q * W / 2, 1.05, -16), (q * (W / 2 - .15), 1.05, -17), (q * (W / 2 - .1), 3.2, -16.1), (q * W / 2, 3.2, -16), '#efeeea', both=True) for q in (-1, 1)]; [m.box(x, .72, -17.02, .34, .16, .06, '#fff4d8' if s > 0 else '#ff3a2a', glow=1) for x in (-.9, .9)]; pane(m, 0, 2.8, 1.5, .3, -16.35, '#ffb53a', .9); turn(m, n, 0 if s > 0 else 180, 0, 0, 0)
    m.rod((0, 3.6, 1), (0, 4.5, 0), .04, .04, 4, DARK); m.rod((0, 4.5, 0), (0, 5.2, .9), .04, .04, 4, DARK); lx(m, -.8, .8, 5.2, 5.26, .85, .95, DARK); return m
def bus(far):      # a city bus, blue and white
    m = M(11); W, D, B = 2.5, 12, '#2f6fa8'; lx(m, -W / 2, W / 2, .34, 3.1, -D / 2, D / 2, WHITE); lx(m, -W / 2 - .01, W / 2 + .01, .34, 1.15, -D / 2 - .01, D / 2 + .01, B); lx(m, -W / 2 + .2, W / 2 - .2, 3.1, 3.35, -D / 2 + 1, D / 2 - 1, '#d3d5d4'); wheels(m, (-1.12, 1.12), (-3.9, 3.0))
    for s in (-1, 1): n = len(m.V); lx(m, -D / 2 + .3, D / 2 - .3, 1.45, 2.65, -.015, 0, '#26343c', .05); [pane(m, x, 1.55, 1.4, 1.0, -.03, '#ffe6b8', .6) for x in np.arange(-D / 2 + 1.3, D / 2 - .6, 1.72)]; turn(m, n, 90 * s, -s * W / 2, 0, 0)
    pane(m, 0, 1.2, 2.2, 1.5, -D / 2 - .03, '#22303a', .08); pane(m, 0, 2.72, 1.7, .3, -D / 2 - .04, '#ffb53a', .9); [m.box(x, .72, -D / 2 - .03, .3, .2, .05, '#fff4d8', glow=1) for x in (-.9, .9)]; n = len(m.V); pane(m, 0, 1.6, 2.0, 1.0, 0, '#26343c', .08); [m.box(x, .9, -.03, .2, .34, .05, '#ff3a2a', glow=.9) for x in (-1, 1)]; turn(m, n, 180, 0, 0, D / 2 + .02); return m


def flag(far):      # a plain house flag of the race: harbour blue, a gold sun, white sails
    m = M(12); m.lathe(0, 0, 0, [(.2, 0), (.2, .5), (.09, .7), (.06, 9.4)], 7 if not far else 4, WHITE); m.ball(0, 9.5, 0, .14, '#d9a83e', 7, .3); nx, ny = (18, 10) if not far else (7, 4); z = lambda u: math.sin(u * 6.5) * .2; w, h, x0, y0 = 3.6, 2.1, .08, 7.1
    def col(u, v):
        if (u - .72) ** 2 * 3 + (v - .66) ** 2 < .03: return '#f2b92e'
        for c, k in ((.22, .5), (.38, .62), (.54, .42)):
            if 0 < u - c + .14 < .2 and .2 < v < .2 + k * (1 - ((u - c + .14) / .2)) ** .6: return WHITE
        return '#f2f3f1' if v < .16 else '#1f5f92'
    for i in range(nx):
        for j in range(ny): a, b, c, d = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny; q = lambda u, v: (x0 + u * w, y0 + v * h - .12 * u * w, z(u)); m.quad(q(b, c), q(a, c), q(a, d), q(b, d), col((a + b) / 2, (c + d) / 2), .12, both=True)
    return m
def ibis(far):
    m = M(13); W, K = '#e9e4d6', '#1d1d20'; [m.rod((x, 0, 0), (x * .7, .36, .03), .014, .018, 4, K) for x in (-.06, .06)]; m.lathe(0, .42, .22, [(.02, 0), (.11, .12), (.15, .26), (.1, .42), (.03, .5)], 8 if not far else 5, W, axis=(0, .12, -1)); p = [(0, .5, -.2), (0, .66, -.27), (0, .78, -.24), (0, .84, -.27)]; [m.rod(a, b, .045, .038, 6, W if i == 0 else K) for i, (a, b) in enumerate(zip(p, p[1:]))]; m.ball(0, .85, -.28, .055, K, 6); q = [(0, .85, -.31), (0, .80, -.42), (0, .70, -.5), (0, .60, -.53)]; [m.rod(a, b, .02 - .004 * i, .016 - .004 * i, 4, K) for i, (a, b) in enumerate(zip(q, q[1:]))]; m.quad((-.07, .42, .2), (.07, .42, .2), (.05, .34, .36), (-.05, .34, .36), K, both=True); return m
def cockatoo(far):
    m = M(14); W = '#f4f2ea'; m.lathe(0, .02, .05, [(.03, 0), (.08, .08), (.1, .2), (.075, .32), (.03, .38)], 8 if not far else 5, W, axis=(0, 1, -.22)); m.ball(0, .42, -.05, .07, W, 7); m.lathe(0, .42, -.11, [(.03, 0), (.004, .06)], 5, '#2a2a2c', axis=(0, -.4, -1)); [m.rod((0, .47, -.05 + .02 * i), (0, .6 + .02 * i, .0 + .05 * i), .018, .006, 4, '#f2c32e') for i in range(4)]; m.quad((-.05, .12, .1), (.05, .12, .1), (.035, -.1, .2), (-.035, -.1, .2), W, both=True); return m
def cannon(far): m = M(15); m.lathe(0, 1.0, .9, [(.02, -.1), (.22, 0), (.24, .3), (.2, 1.0), (.14, 2.2), (.17, 2.35), (.17, 2.45), (.08, 2.46)], 10 if not far else 6, DARK, axis=(0, .06, -1)); lx(m, -.42, -.24, .3, .95, -.5, 1.0, '#5a4632'); lx(m, .24, .42, .3, .95, -.5, 1.0, '#5a4632'); [m.lathe(x, .3, z, [(.02, -.07), (.3, -.07), (.3, .07), (.02, .08)], 10, '#3a332a', axis=(1, 0, 0)) for x in (-.5, .5) for z in (-.3, .8)]; lx(m, -1.1, 1.1, -.5, .06, -1.4, 1.6, SAND); return m


def hull(m, L_, W, H, col, deck, both_ends=False, y0=-.8, n=12, sheer=.5):
    zs = np.linspace(-L_ / 2, L_ / 2, n + 1); f = lambda t: min(1, max(0, t) / .3) ** .6; half = lambda z: W / 2 * max(.04, f((z + L_ / 2) / L_)) * (max(.04, f((L_ / 2 - z) / L_)) if both_ends else 1 - .2 * max(0, z / L_)); top = lambda z: H + sheer * (2 * z / L_) ** 2
    for a, b in zip(zs, zs[1:]):
        for q in (-1, 1): p = [(q * half(a) * .74, y0, a), (q * half(b) * .74, y0, b), (q * half(b), top(b), b), (q * half(a), top(a), a)]; m.quad(*(p if q > 0 else p[::-1]), col, both=True); w = [(q * half(a) * 1.01, top(a) - .5, a), (q * half(b) * 1.01, top(b) - .5, b), (q * half(b) * 1.02, top(b) - .28, b), (q * half(a) * 1.02, top(a) - .28, a)]; m.quad(*(w if q > 0 else w[::-1]), CREAM, both=True)
        m.quad((-half(a), top(a) - .2, a), (half(a), top(a) - .2, a), (half(b), top(b) - .2, b), (-half(b), top(b) - .2, b), deck, both=True)
    if not both_ends: b = zs[-1]; m.quad((-half(b) * .74, y0, b), (half(b) * .74, y0, b), (half(b), top(b), b), (-half(b), top(b), b), col, both=True)
    return half, top
def ferry(far):      # the harbour's green and cream double-ender, every window lit
    m = M(16); half, top = hull(m, 38, 10, 2.1, '#1f5a3e', '#a08a68', True); D = 4.0
    for lv, (y, z, w) in enumerate(((1.9, 14.2, D), (4.6, 12.4, D - .3))):
        lx(m, -w, w, y, y + 2.6, -z, z, CREAM); lx(m, -w - .5, w + .5, y + 2.55, y + 2.72, -z - 1.6, z + 1.6, '#e6dcc0'); lx(m, -w - .52, w + .52, y + 2.62, y + 2.76, -z - 1.62, z + 1.62, '#1f5a3e')
        for s in (-1, 1): n = len(m.V); [pane(m, x, y + .85, 1.5, 1.2, -.03, '#ffdc9c', .8) for x in np.arange(-z + 1.3, z - .6, 2.05)]; turn(m, n, 90 * s, -s * w, 0, 0); n = len(m.V); [pane(m, x, y + .7, 1.2, 1.4, -.03, '#ffdc9c', .75) for x in (-2.2, 0, 2.2)]; turn(m, n, 0 if s > 0 else 180, 0, 0, -s * z)
        if not far: [m.rod((q * (w + .4), y, zz), (q * (w + .4), y + 2.6, zz), .06, .06, 4, CREAM) for q in (-1, 1) for zz in np.arange(-z - 1, z + 1.5, 2.6)]
    for s in (-1, 1): n = len(m.V); lx(m, -1.8, 1.8, 7.3, 9.6, -10.6, -7.6, CREAM); lx(m, -2.0, 2.0, 9.6, 9.8, -11, -7.3, '#1f5a3e'); pane(m, 0, 8.2, 3.2, 1.1, -10.64, '#2a3a40', .1); turn(m, n, 0 if s > 0 else 180, 0, 0, 0)
    m.lathe(0, 7.3, 0, [(1.15, 0, '#d9a83e'), (1.05, 3.6, '#d9a83e'), (1.1, 3.7, '#1d1f22'), (1.0, 4.6, '#1d1f22')], 10 if not far else 6, '#d9a83e'); m.rod((0, 7.3, -5), (0, 13, -5.4), .08, .05, 4, WHITE); m.ball(0, 13.1, -5.4, .22, '#fff2d2', 6, 1); m.ball(-4.4, 7.6, -11, .2, '#ff3a2a', 6, 1); m.ball(4.4, 7.6, -11, .2, '#3fd46a', 6, 1); return m
def yacht(far):
    m = M(17); hull(m, 11.5, 3.3, 1.0, WHITE, '#c9a878', n=8, sheer=.25); lx(m, -.95, .95, .9, 1.6, -2.4, 2.2, WHITE); lx(m, -.98, .98, 1.12, 1.42, -2.0, 1.8, '#ffd694', .5); m.lathe(0, .9, -1.0, [(.1, 0), (.06, 14.5)], 5, '#d8dadb'); m.rod((0, 2.1, -1), (0.6, 2.1, 4.4), .06, .05, 4, '#d8dadb'); n = 6 if not far else 3
    for i in range(n):      # the mainsail and the jib, filled
        a, b = i / n, (i + 1) / n; X = lambda t, u: (.6 * u + .9 * math.sin(math.pi * u) * (1 - t) * .9, 2.2 + 12.4 * t, -1 + 5.3 * u * (1 - t)); [m.quad(X(a, u), X(a, u + .25), X(b, u + .25), X(b, u), '#fbf7ea', .10, both=True) for u in (0, .25, .5, .75)]; Y = lambda t, u: (.5 * math.sin(math.pi * u) * (1 - t) + .5 * u, 1.3 + 10.6 * t, -5.7 + 4.7 * t + 4.5 * u * (1 - t)); [m.quad(Y(a, u), Y(a, u + .5), Y(b, u + .5), Y(b, u), '#fbf7ea', .10, both=True) for u in (0, .5)]
    return m
def liner(far):      # a white ship at the overseas quay
    m = M(18); hull(m, 178, 26, 13, WHITE, '#b9a888', y0=-2, n=14, sheer=1.2)
    for y, z0, z1, w in ((12.5, -62, 74, 12.4), (15.6, -58, 72, 12.4), (18.7, -54, 70, 12.4), (21.8, -50, 66, 12), (24.9, -46, 60, 11.6), (28, -40, 40, 10.5)):
        lx(m, -w, w, y, y + 3.1, z0, z1, WHITE); k = 3.4 if not far else 9
        for s in (-1, 1): n = len(m.V); lx(m, *sorted((-s * z0, -s * z1)), y + .2, y + .5, -.9, 0, '#d9dcdb'); [pane(m, x * -s, y + .9, 2.3 if not far else 6.4, 1.6, -.05, '#ffdca0' if (x * 7.7) % 3 > 1 else '#3d4c55', .75 if (x * 7.7) % 3 > 1 else .08) for x in np.arange(z0 + 3, z1 - 2, k)]; turn(m, n, 90 * s, -s * w, 0, 0)
    [pane(m, x, 25.6, 3.4, 1.8, -46.1, '#2b3a44', .1) for x in (-8, -4, 0, 4, 8)]; m.lathe(0, 31, 22, [(5, 0, '#1f5f92'), (4, 9, '#1f5f92'), (4.1, 9.3, WHITE), (3.8, 11.5, WHITE)], 12 if not far else 7, '#1f5f92'); m.rod((0, 31, -30), (0, 46, -28), .5, .2, 5, WHITE); return m


def main():
    G = lambda r, k=1.05, c='#ffdca8': {'glow': [r, c, k]}
    for n, f, r, o in (('lamp', lamp, 420, G(17)), ('lantern', lantern, 320, G(13, 1.1, '#ffd08c')), ('wall', wall, 420, {}), ('gatepost', gatepost, 420, {}), ('rail', rail, 340, {}), ('bollard', bollard, 170, {'foot': 1}), ('para', para, 560, {}), ('parab', parab, 560, {}), ('table', table, 230, {'foot': 1, **G(6, .6, '#ffd08c')}), ('tub', tub, 190, {'foot': 1}),
                       ('bed', bed, 260, {}), ('tram', tram, 620, {'foot': 1, **G(9, .5)}), ('bus', bus, 460, {'foot': 1}), ('flag', flag, 620, {}), ('ibis', ibis, 120, {'foot': .7}), ('cockatoo', cockatoo, 120, {}), ('cannon', cannon, 260, {'foot': 1}), ('ferry', ferry, 2400, G(16, .6)), ('yacht', yacht, 2000, {}), ('liner', liner, 5000, {})): keep(f'sy_{n}', f, r, **o)
    was = json.load(open(P('models/paris/street.json')))      # (plain things any city has, as Paris drew them: tools/paris/street_kit.py)
    for n in ('hatch', 'sedan', 'suv', 'bikes', 'bench', 'borne'): L.ASSETS[n], L.REACH[n], L.FOOT[n] = was['assets'][n], was['reach'].get(n, 220), was.get('foot', {}).get(n, 1); L.GLOW.update({n: was['glow'][n]} if n in was.get('glow', {}) else {})
    os.makedirs(P('models/sydney'), exist_ok=True); out = P('models/sydney/street.json'); json.dump({'format': 'street-kit-2', 'note': "Sydney's streets and harbour: tools/sydney/street_kit.py", 'assets': L.ASSETS, 'glow': L.GLOW, 'reach': L.REACH, 'foot': L.FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in L.ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(w.get('i') or w['j'])) // 6 for w in q], end='  |  ')
    from pack_kit import pack; print(); pack(out)


if __name__ == '__main__': main()
