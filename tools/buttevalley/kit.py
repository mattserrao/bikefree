#!/usr/bin/env python3
"""[buttevalley treatment, 26 Dec 2026] Butte Valley's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z), three levels each: a freight train without any company's name (engine, box cars, tank, hopper, a flat with containers),
the slab with the old carvings, a film crew's camera on rails, the painted ends of the film street, a trading post, a great arrow, an open-air cinema.      python3 tools/buttevalley/kit.py      → models/buttevalley/things.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, ROOT, rgb
from paris.street_kit import write
IRON, WHEEL = '#2a2724', '#4a3a32'


def bogie(m, z, r=.46):
    for q in (-.9, .9):
        for x in (-.75, .75): m.lathe(x, r + .16, z + q, [(.01, -.07), (r, -.07), (r, .07), (.01, .07)], (14, 8, 5)[m.l], WHEEL, axis=(1, 0, 0))
    for x in (-.98, .98): m.box(x, .42, z, .16, .42, 2.6, IRON)
def under(m, L, col=IRON):
    m.box(0, .98, 0, 2.7, .24, L - .5, col); [bogie(m, z) for z in (-L * .34, L * .34)]
    for z in (-L / 2 + .1, L / 2 - .1): m.box(0, .82, z, .32, .3, .5, IRON)
def loco(m):      # a road engine: a low nose, a wide cab, a long hood with fans and grilles; rust red with a cream band
    A, B, D = '#8e3324', '#ead9b4', '#2b2a2a'; L = 19.6; m.box(0, 1.05, 0, 3.0, .42, L, D); [bogie(m, z, .54) for z in (-6.6, -5.0, 5.0, 6.6)]; m.box(0, .46, 0, 2.5, .62, 5.6, '#3a3734')
    m.box(0, 1.47, -8.4, 2.3, 1.35, 1.9, A); m.box(0, 1.47, -6.1, 3.0, 2.75, 2.7, A); m.box(0, 4.22, -6.1, 3.1, .14, 2.9, D); m.box(0, 1.47, 2.3, 1.95, 2.55, 14.0, A); m.box(0, 4.02, 2.3, 1.7, .22, 13.6, D)
    for x in (-1.51, 1.51):
        m.box(x, 2.05, -6.1, .03, .34, 2.72, B); m.quad((x * 1.012, 2.95, -7.1), (x * 1.012, 2.95, -5.1), (x * 1.012, 3.78, -5.1), (x * 1.012, 3.78, -7.1), '#ffd79a', .55, both=True)
        for z in (-9.4, 9.4): m.box(x * .93, 1.47, z, .05, 1.05, .05, B)
        m.rod((x * .93, 2.45, -9.4), (x * .93, 2.45, 9.4), .025, .025, 4, B) if m.l < 2 else None
    for x in (-.99, .99): m.box(x, 2.25, 2.3, .03, .34, 14.02, B); [m.box(x, 2.8, z, .05, .9, 1.7, '#3b3431') for z in ((-2.6, -.4, 1.8, 4, 6.2, 8.2) if m.l < 2 else (0, 6))]
    m.quad((-1.25, 3.0, -7.47), (1.25, 3.0, -7.47), (1.25, 3.85, -7.47), (-1.25, 3.85, -7.47), '#2c3a44', both=True); m.box(0, 2.0, -9.37, 2.32, .32, .04, B)
    for x in (-.42, .42): m.ball(x, 2.55, -9.38, .17, '#fff3cf', 8, 1)
    m.ball(0, 4.05, -7.5, .2, '#fff3cf', 8, 1)
    for z in ((3.4, 5.4, 7.4) if m.l < 2 else ()): m.lathe(0, 4.24, z, [(.72, 0), (.72, .14), (.01, .14)], 14, '#4a4542')
def boxcar(cols):
    def f(m):
        L = 16.6; c = cols[0]; under(m, L); m.box(0, 1.22, 0, 2.95, 3.05, L - 1.0, c); m.box(0, 4.27, 0, 2.75, .16, L - 1.1, '#8d8578')
        for x in (-1.49, 1.49):
            m.box(x, 1.35, .3, .06, 2.7, 3.0, cols[1]); [m.box(x, 1.24, z, .07, 3.0, .10, cols[1]) for z in (np.arange(-7.4, 7.6, 1.24) if m.l == 0 else (-7.4, 7.4))]
        for z in (-L / 2 + .5, L / 2 - .5): m.box(.95, 1.3, z, .5, 2.9, .06, IRON)
    return f
def tank(m):
    L = 15.4; under(m, L); m.lathe(0, 2.72, -L / 2 + .9, [(.01, 0), (1.0, .10), (1.36, .5), (1.42, .9), (1.42, L - 2.7), (1.36, L - 2.3), (1.0, L - 1.9), (.01, L - 1.8)], (20, 12, 7)[m.l], '#2f2d2c', axis=(0, 0, 1)); m.lathe(0, 4.0, 0, [(.62, 0), (.62, .5), (.01, .52)], (14, 9, 6)[m.l], '#3d3a38')
    for z in (-4.6, 0, 4.6): m.lathe(0, 2.72, z, [(1.45, -.07), (1.45, .07)], (20, 12, 7)[m.l], '#8f8a80', axis=(0, 0, 1))
def hopper(m):
    L = 14.4; under(m, L); c = rgb('#77705f'); W = 1.5; H = L / 2 - .6
    for x in (-1, 1): m.quad((x * W, 1.9, -H), (x * W, 1.9, H), (x * W, 4.1, H), (x * W, 4.1, -H), c, both=True); m.quad((x * W, 1.9, -H + .4), (x * W, 1.9, H - .4), (x * .55, .75, H - 2.4), (x * .55, .75, -H + 2.4), c * .72, both=True); [m.box(x * W, 1.9, z, .09, 2.2, .14, '#5c5648') for z in (np.linspace(-H, H, 10) if m.l == 0 else (-H, H))]
    for z in (-H, H): m.quad((-W, 1.9, z), (W, 1.9, z), (W, 4.1, z), (-W, 4.1, z), c * .85, both=True)
    m.solid(lambda u, v: ((u * 2 - 1) * W * .96, 3.8 + .75 * (1 - abs(u * 2 - 1)) * (.75 + .25 * math.sin(v * 19)), (v * 2 - 1) * (H - .1)), 6, 14, '#5b3d2f', .12, 3) if hasattr(m, 'solid') else m.box(0, 3.8, 0, W * 1.9, .4, H * 1.9, '#5b3d2f')
def flat(m):
    L = 18.6; under(m, L, '#5a4236')
    for z, a, b in ((-4.5, '#3f6b70', '#b9542f'), (4.5, '#c79a3e', '#7d7f78')):
        for k, c in enumerate((a, b)):
            y = 1.24 + k * 2.55; m.box(0, y, z, 2.5, 2.5, 8.6, c)
            for x in (-1.26, 1.26): [m.box(x, y + .1, z + q, .05, 2.3, .16, rgb(c) * .82) for q in (np.arange(-3.9, 4.1, .6) if m.l == 0 else (-3, 0, 3) if m.l == 1 else ())]
# ------------------------------------------------------------------------------------------------ the carved slab: dark varnish on red stone, pale figures pecked through it
def stroke(m, P, w, z, col='#f0cfa4'):
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        d = math.hypot(x1 - x0, y1 - y0) + 1e-6; nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2; ex, ey = (x1 - x0) / d * w * .3, (y1 - y0) / d * w * .3; m.quad((x0 + nx - ex, y0 + ny - ey, z), (x1 + nx + ex, y1 + ny + ey, z), (x1 - nx + ex, y1 - ny + ey, z), (x0 - nx - ex, y0 - ny - ey, z), col, both=True)
def sheep(m, x, y, k, z, f=1):
    q = lambda *P: [(x + a * k * f, y + b * k) for a, b in P]; m.quad(*[(a, b, z) for a, b in q((-.9, .62), (.75, .55), (.95, 1.1), (-.8, 1.25))], '#f0cfa4', both=True); [stroke(m, q((a, .7), (a + .06, 0)), .15 * k, z) for a in (-.75, -.42, .42, .72)]; stroke(m, q((.85, 1.0), (1.12, 1.45), (1.5, 1.38)), .2 * k, z); stroke(m, [(x + (1.02 - .5 * math.sin(t) * 1.0) * k * f, y + (1.62 + .42 * math.cos(t + .6)) * k) for t in np.linspace(-.7, 2.6, 8)], .1 * k, z); stroke(m, q((-.85, 1.15), (-1.08, 1.32)), .1 * k, z)
def man(m, x, y, k, z, up=1):
    q = lambda *P: [(x + a * k, y + b * k) for a, b in P]; m.quad(*[(a, b, z) for a, b in q((-.24, .9), (.24, .9), (.46, 2.0), (-.46, 2.0))], '#f0cfa4', both=True); m.lathe(x, y + 2.32 * k, z, [(.01, 0), (.2 * k, 0)], 10, '#f0cfa4', axis=(0, 0, -1)); [stroke(m, q((s * .16, .95), (s * .3, .45), (s * .26, 0), (s * .42, 0)), .13 * k, z) for s in (-1, 1)]; [stroke(m, q((s * .42, 1.9), (s * .85, 1.75), (s * .9, 2.45 if up else 1.2)), .12 * k, z) for s in (-1, 1)]; [stroke(m, q((s * .1, 2.5), (s * .24, 2.9)), .07 * k, z) for s in (-1, 1)]
def carving(m):
    R = np.random.default_rng(4); W_, H_ = 5.6, 5.4; n = 30; T = np.linspace(0, math.tau, n, endpoint=False); e = [(math.copysign(abs(math.cos(t)) ** .55, math.cos(t)) * W_ * (1 + .07 * R.uniform(-1, 1)), H_ * .52 + math.copysign(abs(math.sin(t)) ** .55, math.sin(t)) * H_ * .5 * (1 + .06 * R.uniform(-1, 1))) for t in T]
    wall, dark = rgb('#a24a34'), rgb('#61322a'); mid = [(x * .80, H_ * .52 + (y - H_ * .52) * .80) for x, y in e]; k = [R.uniform(.55, 1) for _ in e]
    for i in range(n):
        q = (i + 1) % n; a, b = dark * (.94 + .1 * k[i]), dark * (.94 + .1 * k[q]); m.quad((0, H_ * .52, 0), (*mid[i], .02), (*mid[q], .02), (0, H_ * .52, 0), np.array([dark, a, b, dark]), both=True); m.quad((*mid[i], .02), (*e[i], .10), (*e[q], .10), (*mid[q], .02), np.array([a, wall * (.9 + .12 * k[i]), wall * (.9 + .12 * k[q]), b]), both=True); m.quad((*e[i], .10), (*e[q], .10), (e[q][0] * 1.12, H_ * .52 + (e[q][1] - H_ * .52) * 1.12, 2.4), (e[i][0] * 1.12, H_ * .52 + (e[i][1] - H_ * .52) * 1.12, 2.4), wall * .92, both=True)
    z = -.05; sheep(m, -3.1, 1.5, 1.05, z); sheep(m, -.9, .85, .8, z); sheep(m, -3.3, 3.45, .75, z); man(m, 1.5, 1.2, 1.05, z); man(m, 3.0, 1.5, .8, z, 0); stroke(m, [(.1 + .11 * t * math.cos(t), 3.9 + .11 * t * math.sin(t)) for t in np.linspace(.3, 13, 40 if m.l < 2 else 16)][:], .10, z); stroke(m, [(2.2 + .35 * i, 4.35 + .22 * (i % 2)) for i in range(8)], .12, z); [stroke(m, [(-4.5 + i * .35, .75), (-4.35 + i * .35, .75)], .15, z) for i in range(9 if m.l < 2 else 3)]
# ------------------------------------------------------------------------------------------------ the film crew
def figure(m, x, z, yaw, coat, leg='#4a4f5a', hat=None, arm=0, sit=0):
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, y, b: (x + a * c + b * s, y, z - a * s + b * c); d = -.42 * sit; n = (8, 6, 4)[m.l]
    for q in (-.1, .1): m.rod(P(q, .04 if not sit else .05, -.42 * sit), P(q, .84 + d * .9, -.42 * sit), .075, .09, n, leg); (m.rod(P(q, .48, -.42), P(q, .5, .02), .09, .1, n, leg) if sit else None)
    m.rod(P(0, .82 + d, 0), P(0, 1.46 + d, 0), .17, .2, n, coat); m.ball(*P(0, 1.67 + d, 0), .125, '#c8936e', n); m.lathe(*P(0, 1.72 + d, 0), [(.24 if hat else .13, 0), (.13, .03), (.12, .13), (.01, .15)], n, hat or '#3a2a22')
    for q in (-1, 1): m.rod(P(q * .21, 1.4 + d, 0), P(q * .26, 1.1 + d + arm * .28, -.24 - .2 * arm), .055, .045, n, coat)
def crew(m):      # a camera and its seat on a little railway of its own, a lamp on a stand, the director's chair
    for x in (-.45, .45): m.box(x, .10, 0, .06, .07, 11, '#a9b0b4')
    for i in range(9 if m.l < 2 else 4): m.box(0, 0, -5 + i * 1.25 * (1 if m.l < 2 else 2.4), 1.3, .10, .16, '#8a6a4c')
    m.box(0, .3, .6, 1.2, .12, 1.7, '#33363a'); [m.lathe(x, .28, z, [(.14, -.04), (.14, .04)], 8, IRON, axis=(1, 0, 0)) for x in (-.45, .45) for z in (0, 1.2)]
    m.rod((0, .4, .5), (0, 1.5, .5), .07, .06, 8, '#4a4f55'); m.box(0, 1.5, .45, .34, .42, .85, '#1e2022'); m.lathe(0, 1.70, -.02, [(.01, 0), (.10, 0), (.15, -.26), (.13, -.27)], 10, '#0f1011', axis=(0, 0, 1)); [m.lathe(0, y, z, [(.01, -.05), (.2, -.05), (.2, .05), (.01, .05)], 12, '#26282b', axis=(1, 0, 0)) for y, z in ((2.08, .3), (2.08, .72))]
    figure(m, 0, 1.25, 0, '#6b4a3a', hat='#c8b48a', arm=1); figure(m, 1.6, 2.4, .2, '#2f4f6a', hat='#e6ddc8', arm=1, sit=1); figure(m, -1.8, 1.6, -.3, '#a8432a', arm=1)
    for q in (-.3, .3): m.rod((1.6 + q, 0, 2.05), (1.6 - q, .62, 2.05), .03, .03, 4, '#c9a878'); m.rod((1.6 + q, 0, 2.7), (1.6 - q, .62, 2.7), .03, .03, 4, '#c9a878')
    m.box(1.6, .55, 2.4, .62, .05, .6, '#23415e'); m.box(1.6, .95, 2.72, .62, .28, .04, '#23415e')
    m.rod((-3.0, 0, .4), (-3.0, 3.4, .4), .05, .04, 6, '#5a5f64'); [m.rod((-3.0, .7, .4), (-3.0 + .8 * math.cos(a), 0, .4 + .8 * math.sin(a)), .03, .03, 4, '#5a5f64') for a in (0, 2.1, 4.2)]; m.box(-3.0, 3.3, .3, .9, .7, .3, '#2b2e31'); m.quad((-3.4, 3.34, .14), (-2.6, 3.34, .14), (-2.6, 3.96, .14), (-3.4, 3.96, .14), '#fff0c4', 1, both=True)
def endwall(k):      # the end of a row of false fronts: boards, a painted sign as large as the wall, a door or shuttered windows, barrels at its foot
    def f(m):
        W_, H_ = 9.4, 6.6; R = np.random.default_rng(3 + k); n = (26, 13, 6)[m.l]; base = rgb(('#9a7f60', '#8c6f58')[k])
        for i in range(n): a, b = -W_ / 2 + W_ * i / n, -W_ / 2 + W_ * (i + 1) / n; m.quad((a, -.6, 0), (b, -.6, 0), (b, H_, 0), (a, H_, 0), base * (.86 + .22 * R.random()), both=True)
        for y in (0, H_ - .2): m.box(0, y, -.05, W_ + .2, .22, .12, '#5e4836')
        for x in (-W_ / 2, W_ / 2): m.box(x, -.6, -.05, .24, H_ + .75, .14, '#5e4836')
        c = ('#7d2a20', '#24485a')[k]; m.quad((-4.1, 3.2, -.05), (4.1, 3.2, -.05), (4.1, 6.0, -.05), (-4.1, 6.0, -.05), c, both=True); write(m, ('RED ROCK', 'SUNDOWN')[k], 0, 4.75, -.08, .95, '#f2dfb4', most=7.6, px=11 if m.l < 1 else 7); write(m, ('PICTURE RANCH', 'SALOON AND HOTEL')[k], 0, 3.62, -.08, .5, '#f2dfb4', most=7.2, px=9 if m.l < 1 else 6)
        for x in (-2.7, 2.7): m.box(x, .9, -.04, 1.2, 1.6, .06, '#2a211c'); [m.box(x + s * .98, .86, -.08, .62, 1.68, .06, '#4d6b5e') for s in (-1, 1)]; m.box(x, 1.66, -.09, 1.2, .06, .05, '#d8c8a4')
        for x, r in ((-.5, .34), (.35, .38), (-4.1, .36)): m.lathe(x, 0, -.6, [(.01, 0), (r * .85, 0), (r, .45), (r * .85, .9), (.01, .88)], (12, 8, 6)[m.l], '#7a5638')
        m.box(1.4, 0, -.65, .8, .6, .8, '#a98a5c')
    return f
def post(m):      # an old trading post by the highway: adobe, beams through the wall, a porch, a pump in front, its name on the parapet, lamps lit
    A = '#b98562'; m.box(0, -.5, 2.5, 15, 4.6, 8, A); m.box(-3.5, 4.1, 2.4, 8.2, 1.1, 7.6, '#b27d5a'); m.box(0, 4.05, 2.5, 15.3, .22, 8.3, '#94644a')
    for i in range(11 if m.l < 2 else 5): m.rod((-6.8 + i * (1.36 if m.l < 2 else 3.4), 3.55, -1.4), (-6.8 + i * (1.36 if m.l < 2 else 3.4), 3.55, -2.1), .11, .11, 6, '#5a3d2a')
    m.box(0, 2.95, -3.1, 14.4, .14, 3.4, '#6e5038'); m.box(0, .0, -3.1, 14.4, .22, 3.4, '#8a6a4c')
    for x in (-7, -3.5, 0, 3.5, 7): m.box(x, .2, -4.6, .22, 2.8, .22, '#5a3d2a')
    for x in (-5.2, -2.4, 3.0, 5.6): m.box(x, 1.0, -1.52, 1.5, 1.4, .08, '#3f6f6a'); m.quad((x - .6, 1.12, -1.58), (x + .6, 1.12, -1.58), (x + .6, 2.28, -1.58), (x - .6, 2.28, -1.58), '#ffcf84', .75, both=True); m.box(x, 1.0, -1.62, .06, 1.4, .05, '#3f6f6a')
    m.box(.3, .2, -1.55, 1.2, 2.3, .1, '#7a2f22'); write(m, 'TRADING POST', -3.5, 4.35, -1.43, .72, '#f2dfb4', most=7.4, px=11 if m.l < 1 else 7)
    for s in (-1, 1):      # its name on both ends too, for who comes along the road
        q = M(3); q.l = m.l; write(q, 'TRADING POST', 0, 2.35, 0, .85, '#f2dfb4', most=7.2, px=11 if m.l < 1 else 7); m.quad((s * 7.53, 2.05, -1.3), (s * 7.53, 2.05, 6.3), (s * 7.53, 3.55, 6.3), (s * 7.53, 3.55, -1.3), '#7d2a20', both=True); m.add([(s * 7.57, v[1], 2.5 + s * v[0]) for v in q.V], [(s, 0, 0)] * len(q.V), np.array(q.C), [int(i) for i in q.I] + [int(q.I[k + j]) for k in range(0, len(q.I), 3) for j in (0, 2, 1)])
    for x in (-1.2, 1.2): m.box(x, 0, -7.6, .62, 1.75, .5, '#a8322a'); m.box(x, 1.75, -7.6, .5, .3, .4, '#e8e0d0'); m.ball(x, 2.3, -7.6, .27, '#fff0cc', 10, .8)
    for i, c in enumerate(('#a8432a', '#2f5f6a', '#d9a441', '#6b2f3a') if m.l < 2 else ()): m.quad((-6.6 + i * 1.7, .9, -4.75), (-5.3 + i * 1.7, .9, -4.75), (-5.3 + i * 1.7, 2.7, -4.75), (-6.6 + i * 1.7, 2.7, -4.75), c, both=True); [m.quad((-6.6 + i * 1.7, y, -4.77), (-5.3 + i * 1.7, y, -4.77), (-5.3 + i * 1.7, y + .12, -4.77), (-6.6 + i * 1.7, y + .12, -4.77), '#efe2c4', both=True) for y in (1.1, 1.75, 2.4)]
def arrow(m):      # a great arrow stuck in the ground by the road, red shaft, feathers
    m.rod((0, -.5, 0), (2.6, 8.2, 0), .20, .18, 9, '#a8322a')
    for k, c in enumerate(('#f2dfb4', '#2f6f8a', '#f2dfb4')): y = 5.4 + k * .95; [m.quad((y * .2989, y, z * .2), (y * .2989 + .32, y + 1.05, z * .2), (y * .2989 + .32 - z * .5, y + 1.25, z * 1.15), (y * .2989 - z * .5, y + .25, z * 1.15), c, both=True) for z in (-1, 1)]; m.quad((y * .2989 - .2, y + .06, 0), (y * .2989 + .12, y + 1.1, 0), (y * .2989 - .8, y + 1.5, 0), (y * .2989 - 1.1, y + .4, 0), c, both=True)
def screen(m):      # an old open-air cinema with tonight's film on: a rider under a red sun, the white frame, its name along the foot, loudspeaker posts and three cars
    W_, H_ = 19, 9.4; Y = lambda y: 3.2 + y; Z = lambda y: -.075 * y
    P = lambda x0, x1, y0, y1, c0, c1, g, o=0: m.quad((x0, Y(y0), Z(y0) - o), (x1, Y(y0), Z(y0) - o), (x1, Y(y1), Z(y1) - o), (x0, Y(y1), Z(y1) - o), np.array([rgb(c0), rgb(c0), rgb(c1), rgb(c1)]), g, both=True)
    P(-W_ / 2, W_ / 2, 0, 3, '#e8733a', '#f2a050', .55); P(-W_ / 2, W_ / 2, 3, 6.4, '#f2a050', '#c9707a', .55); P(-W_ / 2, W_ / 2, 6.4, H_, '#c9707a', '#5a4a72', .55); D = '#2a1a20'
    for r, c in ((1.9, '#ffe2a0'),):
        T = np.linspace(0, math.tau, 22); [m.quad((3.5, Y(3.6), Z(3.6) - .03), (3.5 + r * math.cos(a), Y(3.6 + r * math.sin(a)), Z(3.6 + r * math.sin(a)) - .03), (3.5 + r * math.cos(b), Y(3.6 + r * math.sin(b)), Z(3.6 + r * math.sin(b)) - .03), (3.5, Y(3.6), Z(3.6) - .03), c, .8, both=True) for a, b in zip(T, T[1:])]
    s = lambda pts: [m.quad((a[0], Y(0), Z(0) - .06), (b[0], Y(0), Z(0) - .06), (b[0], Y(b[1]), Z(b[1]) - .06), (a[0], Y(a[1]), Z(a[1]) - .06), D, 0, both=True) for a, b in zip(pts, pts[1:])]; s([(-9.5, 1.6), (-7.6, 1.8), (-7.2, 4.3), (-4.6, 4.5), (-4.2, 1.9), (-1, 1.2), (3, 1.0), (6.5, 1.5), (6.8, 2.8), (8.6, 2.9), (9.5, 1.4)])
    b = lambda x0, x1, y0, y1: P(x0, x1, y0, y1, D, D, 0, .09)      # (the horse and its rider, against the sun)
    b(2.2, 4.9, 2.7, 3.7); b(4.5, 5.2, 3.3, 4.7); b(4.9, 5.8, 4.4, 4.9); [b(x, x + .2, 1.0, 2.8) for x in (2.3, 2.75, 4.2, 4.6)]; b(1.9, 2.25, 2.0, 3.5); b(3.2, 3.8, 3.6, 5.1); b(3.28, 3.72, 5.1, 5.55); b(2.9, 4.1, 5.5, 5.64); b(3.2, 3.8, 5.6, 5.95)
    for x0, x1, y0, y1 in ((-W_ / 2 - .3, W_ / 2 + .3, -.35, 0), (-W_ / 2 - .3, W_ / 2 + .3, H_, H_ + .35), (-W_ / 2 - .35, -W_ / 2, -.35, H_ + .35), (W_ / 2, W_ / 2 + .35, -.35, H_ + .35)): P(x0, x1, y0, y1, '#e8dcc4', '#e8dcc4', 0, .12)
    for x in (-W_ / 2 + .3, -W_ / 6, W_ / 6, W_ / 2 - .3): m.rod((x, -.6, .7), (x, 3.2 + H_, .0), .16, .13, 6, '#5a4a3e'); m.rod((x, -.6, 5), (x, 9.6, .1), .13, .11, 6, '#5a4a3e')
    for i in range(4 if m.l < 2 else 2): m.rod((-7 + i * 4.6, -.3, -7), (-7 + i * 4.6, 1.25, -7), .06, .05, 6, '#8f8a80'); m.box(-7 + i * 4.6, 1.15, -7, .5, .34, .24, '#4a5a5e')
    m.box(0, .7, -.1, W_ - 1, 1.9, .12, '#7d2a20'); write(m, 'STARLIGHT DRIVE IN', 0, 1.1, -.2, 1.15, '#ffe2a8', most=16, px=9 if m.l < 1 else 6, glow=.7)
    for x, c in ((-5.6, '#7fb0a8'), (-.4, '#b5432f'), (5.0, '#e0d2b0')):      # three old cars, their tails to the road
        m.box(x, .38, -8.6, 1.9, .62, 5.0, c); m.box(x, 1.0, -8.3, 1.6, .58, 2.5, c); m.box(x, 1.06, -8.3, 1.64, .40, 2.2, '#2a3138'); m.box(x, .45, -11.12, 1.9, .14, .1, '#d8d4c8')
        for q in (-.82, .82): m.box(x + q, .7, -11.12, .16, .22, .06, '#ff5a3a', glow=.9); [m.lathe(x + q, .36, z, [(.01, -.1), (.36, -.1), (.36, .1), (.01, .1)], (12, 8, 6)[m.l], '#1e1c1c', axis=(1, 0, 0)) for z in (-10.2, -7.0)]
def motel(m):      # a low motel with lit doors and, by the road, its tall sign with an arrow of bulbs
    A = '#d9b48c'; m.box(1, -.5, 8, 22, 3.8, 6, A); m.box(1, 3.3, 7, 23, .28, 8.6, '#8e3f30')
    for i in range(5): x = -7.6 + i * 4.3; m.box(x, 0, 4.96, 1.0, 2.1, .1, ('#2f6f78', '#b5432f')[i % 2]); m.quad((x + .9, .9, 4.93), (x + 2.5, .9, 4.93), (x + 2.5, 2.1, 4.93), (x + .9, 2.1, 4.93), '#ffcf84', .8, both=True); m.box(x + 1.7, .8, 4.9, 1.8, .08, .08, '#8e3f30'); m.ball(x + .72, 2.35, 4.85, .10, '#fff0cc', 7, 1); m.box(x - .9, 0, 3.0, .14, 3.3, .14, '#8e3f30')
    m.box(1, -.3, 3.9, 22, .36, 2.2, '#b9a48c'); X = -9.0
    for q in (-.8, .8): m.box(X + q, -.5, 0, .24, 9.4, .24, '#3a3f44')
    m.box(X, 5.6, 0, 5.4, 2.5, .42, '#1f5a66'); m.box(X, 8.1, 0, 4.0, 1.0, .42, '#b5432f'); m.box(X, 4.5, 0, 3.2, .8, .34, '#e8dcc4')
    for f in (-1, 1):
        q = M(3); q.l = m.l; write(q, 'RED ROCK', 0, 8.28, 0, .62, '#ffe2a8', most=3.6, px=9 if m.l < 1 else 7, glow=1); write(q, 'MOTEL', 0, 6.15, 0, 1.35, '#ff9a6a', most=4.9, px=11 if m.l < 1 else 8, glow=1); write(q, 'VACANCY', 0, 4.66, 0, .46, '#7d2a20', most=2.9, px=7)
        n = len(q.V); m.add([(X + f * v[0] * 1.0 * (1 if f > 0 else 1), v[1], -.23 * f) for v in q.V], [(0, 0, -f)] * n, np.array(q.C), list(q.I), 0); m.K[-n:] = q.K
    for t in np.linspace(0, 1, 9 if m.l < 2 else 4): m.ball(X + 2.9 + 1.5 * math.sin(t * 2.6), 8.9 - 3.6 * t, 0, .13, '#ffd68a', 6, 1)


def chapel(m):      # the film street's little church: white boards, a shingled roof, tall windows with light behind them, a porch, an open belfry with its bell
    W_, L, H = 6.4, 11.0, 4.2; c = rgb('#e4ddd0'); n = (13, 7, 1)[m.l]
    for i in range(n):
        y0, y1 = -.6 + (H + .6) * i / n, -.6 + (H + .6) * (i + 1) / n; k = c * (.93 + .07 * (i % 2))
        for x in (-W_ / 2, W_ / 2): m.quad((x, y0, 0), (x, y0, L), (x, y1, L), (x, y1, 0), k, both=True)
        for z in (0, L): m.quad((-W_ / 2, y0, z), (W_ / 2, y0, z), (W_ / 2, y1, z), (-W_ / 2, y1, z), k, both=True)
    for z in (0, L): m.quad((-W_ / 2, H, z), (W_ / 2, H, z), (0, H + 3.3, z), (0, H + 3.3, z), c, both=True)
    for s in (-1, 1):
        r = (9, 5, 1)[m.l]
        for i in range(r): a, b = i / r, (i + 1) / r; m.quad((s * (W_ / 2 + .45) * (1 - a), H - .4 + 3.8 * a, -.5), (s * (W_ / 2 + .45) * (1 - a), H - .4 + 3.8 * a, L + .4), (s * (W_ / 2 + .45) * (1 - b), H - .4 + 3.8 * b, L + .4), (s * (W_ / 2 + .45) * (1 - b), H - .4 + 3.8 * b, -.5), rgb('#6b4a3a') * (.86 + .2 * ((i * 7) % 3) / 2), both=True)
        for z in (2.2, 5.5, 8.8): x = s * (W_ / 2 + .03); m.quad((x, 1.3, z - .5), (x, 1.3, z + .5), (x, 3.2, z + .5), (x, 3.2, z - .5), '#ffcf84', .8, both=True); m.quad((x, 3.2, z - .5), (x, 3.2, z + .5), (x, 3.75, z), (x, 3.75, z), '#ffcf84', .8, both=True); [m.box(x, 1.2, z + q, .10, 2.1, .12, '#8a5a40') for q in (-.55, 0, .55)]; m.box(x, 2.2, z, .10, .09, 1.1, '#8a5a40')
    m.box(0, 0, -.06, 1.7, 2.7, .12, '#7d2a20'); m.box(0, 0, -.12, .06, 2.7, .05, '#4a1a14'); m.box(0, 2.72, -.8, 2.8, .16, 1.7, '#6b4a3a'); [m.box(x, 0, -1.5, .16, 2.75, .16, c) for x in (-1.2, 1.2)]; m.box(0, -.4, -.9, 3.2, .55, 1.9, '#8a6a4c')
    m.box(0, H + 1.6, 1.4, 2.1, 2.0, 2.1, c); [m.box(x, H + 3.6, 1.4 + z, .2, 1.7, .2, c) for x in (-.9, .9) for z in (-.9, .9)]; m.lathe(0, H + 4.1, 1.4, [(.45, 0), (.30, .3), (.22, .7), (.01, .8)], 10, '#b8863c')
    for a, b in (((-1.25, .15), (1.25, .15)), ((1.25, .15), (1.25, 2.65)), ((1.25, 2.65), (-1.25, 2.65)), ((-1.25, 2.65), (-1.25, .15))): m.quad((a[0], H + 5.3, a[1]), (b[0], H + 5.3, b[1]), (0, H + 8.0, 1.4), (0, H + 8.0, 1.4), '#6b4a3a', both=True)
    m.box(0, H + 8.0, 1.4, .1, 1.1, .1, '#e8dcc0'); m.box(0, H + 8.6, 1.4, .6, .1, .1, '#e8dcc0')

def wagon(m):      # a covered wagon: a bowed canvas on hoops, a boarded box, four spoked wheels, a barrel on its side, a lantern lit under the hoop
    B, C = '#7a5236', '#e6dac0'; m.box(0, 1.05, 0, 1.6, .75, 4.0, B); [m.box(x, 1.1, z, .06, .8, .12, '#54382a') for x in (-.83, .83) for z in (-1.7, -.6, .6, 1.7)]
    n = (12, 8, 5)[m.l]; r = (7, 4, 2)[m.l]
    for i in range(r):
        z0, z1 = -2.3 + 4.6 * i / r, -2.3 + 4.6 * (i + 1) / r
        for j in range(n): a, b = math.pi * j / n, math.pi * (j + 1) / n; f = lambda t, z: (1.02 * math.cos(t), 1.75 + (1.45 + .10 * (z / 2.3) ** 2 - .06 * math.sin(z * 4)) * math.sin(t), z); m.quad(f(a, z0), f(a, z1), f(b, z1), f(b, z0), rgb(C) * (.90 + .10 * (i % 2)), both=True)
    for x in (-.98, .98):
        for z, q in ((-1.35, .56), (1.35, .70)):
            k = (14, 9, 6)[m.l]; m.lathe(x, q, z, [(q, -.05), (q, .05), (q - .09, .05), (q - .09, -.05), (q, -.05)], k, '#54382a', axis=(1, 0, 0)); [m.rod((x, q, z), (x, q + (q - .05) * math.cos(t), z + (q - .05) * math.sin(t)), .035, .03, 4, '#8a6244') for t in np.linspace(0, math.tau, 10 if m.l < 2 else 4, endpoint=False)]; m.lathe(x, q, z, [(.01, -.1), (.12, -.1), (.12, .1), (.01, .1)], 8, '#54382a', axis=(1, 0, 0))
    m.rod((0, .8, -2.0), (0, .35, -4.6), .06, .05, 6, B); m.lathe(1.12, 1.15, .1, [(.01, 0), (.2, 0), (.25, .3), (.2, .6), (.01, .6)], 10, '#8a6244'); m.ball(0, 2.75, -2.1, .13, '#ffd690', 8, 1)
def camp(m):      # a fire in a ring of stones, a pot on its iron, three who sit round it
    R = np.random.default_rng(6)
    for t in np.linspace(0, math.tau, 9, endpoint=False): m.ball(.62 * math.cos(t), .08, .62 * math.sin(t), .17 * R.uniform(.8, 1.2), '#7a5a4c', 7)
    for t in (0, 1.1, 2.2): m.rod((-.5 * math.cos(t), .10, -.5 * math.sin(t)), (.5 * math.cos(t), .16, .5 * math.sin(t)), .06, .06, 5, '#3a2820')
    for t, h, c in ((0, .95, '#ff9a34'), (2.1, .7, '#ffb84a'), (4.2, .78, '#ff7a24'), (1, .5, '#ffe08a')): x, z = .14 * math.cos(t), .14 * math.sin(t); [m.quad((x - .2 * a, .12, z - .2 * b), (x + .2 * a, .12, z + .2 * b), (x + .02, .12 + h, z), (x - .02, .12 + h, z), c, 1, both=True) for a, b in ((1, 0), (0, 1))]
    for x in (-.8, .8): m.rod((x, 0, 0), (x * .94, 1.25, 0), .03, .03, 5, IRON)
    m.rod((-.8, 1.2, 0), (.8, 1.2, 0), .025, .025, 5, IRON); m.lathe(0, .82, 0, [(.01, 0), (.16, .02), (.19, .14), (.17, .28), (.01, .28)], 10, IRON)
    for t, c, h in ((.6, '#a8432a', '#c8b48a'), (2.5, '#2f4f6a', '#e6ddc8'), (4.3, '#6b5a3a', '#7a5a3c')): x, z = 1.75 * math.cos(t), 1.75 * math.sin(t); figure(m, x, z, math.atan2(x, z), c, hat=h, sit=1, arm=1); m.rod((x * 1.18 - .5 * math.sin(t), .24, z * 1.18 + .5 * math.cos(t)), (x * 1.18 + .5 * math.sin(t), .24, z * 1.18 - .5 * math.cos(t)), .20, .20, 7, '#5a4030')


KIT = {'by_motel': motel, 'by_wagon': wagon, 'by_camp': camp, 'by_chapel': chapel, 'by_post': post, 'by_arrow': arrow, 'by_screen': screen, 'by_loco': loco, 'by_boxcar': boxcar(('#8a4a34', '#74392a')), 'by_boxcarb': boxcar(('#b59a5e', '#97804c')), 'by_tank': tank, 'by_hopper': hopper, 'by_flat': flat, 'by_carving': carving, 'by_crew': crew, 'by_enda': endwall(0), 'by_endb': endwall(1)}


def main():
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3):
            m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
            if l == 0:
                I = np.array(m.I).reshape(-1, 3); g = np.array([m.K[t[0]][0] for t in I]) > 100
                if g.any(): m2 = M(7); m2.V = [np.array(v) + np.array(n_) * .012 for v, n_ in zip(m.V, m.N)]; m2.N, m2.C, m2.K, m2.I = m.N, m.C, m.K, list(I[g].reshape(-1)); A[n + '-glow'] = m2.out()
        print(f'{n:14}', *T)
    out = os.path.join(ROOT, 'models/buttevalley/things.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Butte Valley (buttevalley treatment, 26 Dec 2026) — tools/buttevalley/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
