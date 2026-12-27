#!/usr/bin/env python3
"""[crownrange treatment, 26 Dec 2026] What only this ride has, as one street kit (scene "roadKit".kits): clipped macrocarpa shelter hedges, the high-country woolshed with its yards, schist walls, post-and-batten fences, a gold miner's hut of schist, a panner in the river with his sluice,
fallen slabs, lookout walls, a musterer afoot. No real brands.      python3 tools/crownrange/kit.py [-v]      → models/crownrange/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump, person, hue
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
from britain import kit as B
from britain import rocks as BR
from bealach.blocks import skin
EXTRA, REACH, FOOT = {}, {}, {}
SCHIST = ('#8f8b84', '#66625e', '#b0a99a'); IRON, IROND, BOARD, BOARDD, POST, WIRE, RED = '#8f4a38', '#6f3829', '#b7ab96', '#8d8270', '#63594b', '#6a6d6e', '#8a3428'


def thing(name, reach=140, foot=.5):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


# ---------------------------------------------------------------------------------------------------------------- the shelter hedges
def hedge(seed, L=9.0, H=5.6, W=2.5):
    """a macrocarpa windbreak clipped flat by a tractor's saw, along x: dense needles in small sprays all over, bare trunks at its foot, its top a little uneven; both ends closed, so that lengths join and any end looks right"""
    def f(far):
        m = M(seed); R = np.random.default_rng(seed); DK, MD, LT = '#2b381d', '#4a5a2c', '#7b8444'; low = .30; lum = lambda x, y: .5 + .5 * math.sin(x * 1.7 + seed) * math.sin(y * 1.9 + seed * 2)
        for i in range(5 if not far else 3): n = 5 if not far else 3; x = -L / 2 + L * (i + .5) / n; m.rod((x, -.6, R.uniform(-.2, .2)), (x + R.uniform(-.2, .2), 1.5, R.uniform(-.15, .15)), .21, .16, 6 if not far else 4, '#2e281f')
        top = lambda x: H + .16 * math.sin(x * 1.3 + seed) + .10 * math.sin(x * 3.7 + 2 * seed); half = lambda y: W / 2 * (1 - .10 * (y - low) / (H - low)); nx = 12 if not far else 3
        for i in range(nx):      # the dark inside, a closed box
            x0, x1 = -L / 2 + L * i / nx, -L / 2 + L * (i + 1) / nx; y0, y1 = top(x0) - .14, top(x1) - .14; c = tint(DK, .85 if not far else 1.35)
            for s in (-1, 1): p = [(x0, low + .1, s * (half(low) - .16)), (x1, low + .1, s * (half(low) - .16)), (x1, y1, s * (half(H) - .16)), (x0, y0, s * (half(H) - .16))]; m.quad(*(p if s > 0 else p[::-1]), c)
            m.quad((x0, y0, half(H) - .16), (x1, y1, half(H) - .16), (x1, y1, -half(H) + .16), (x0, y0, -half(H) + .16), tint(MD, .9 if not far else 1.1)); m.quad((x0, low + .1, -half(low)), (x1, low + .1, -half(low)), (x1, low + .1, half(low)), (x0, low + .1, half(low)), tint(DK, .6))
        for s in (-1, 1): x = s * (L / 2 - .10); p = [(x, low + .1, -half(low) + .16), (x, low + .1, half(low) - .16), (x, H - .1, half(H) - .16), (x, H - .1, -half(H) + .16)]; m.quad(*(p[::-1] if s > 0 else p), tint(DK, .85), both=True)
        def spray(p, n, k, up):      # three narrow leaves that lie close to the cut face and point up and outward
            n = np.array(n, float); t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); b = np.cross(t, n); c = hue(hue(DK, MD, .35 + .65 * R.random()), LT, max(0, R.random() - .55) * 1.1 + .22 * up); p = np.array(p, float)
            for q in range(2 if not far else 1): a = R.uniform(0, 6.28); d = t * math.cos(a) + b * math.sin(a) + n * R.uniform(.25, .8); d /= np.linalg.norm(d); w = np.cross(d, n); w /= np.linalg.norm(w) + 1e-6; e = p + d * k; nn = n * .75 + d * .25; nn /= np.linalg.norm(nn); m.add([p - w * k * .30 - n * .05, p + w * k * .30 - n * .05, e + w * k * .16, e - w * k * .16], [nn] * 4, rgb(c) if isinstance(c, str) else c, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
        k = .40 if not far else .85; dens = 7.6 if not far else 1.25
        for s in (-1, 1):
            for _ in range(int(L * (H - low) * dens)): x, y = R.uniform(-L / 2, L / 2), R.uniform(low - .1, H); spray((x, min(y, top(x)), s * (half(y) - .10 + .10 * lum(x, y))), (0, .12, s), k, max(0, (y - low) / H - .4))
            for _ in range(int(W * (H - low) * dens * .9)): y = R.uniform(low, H - .05); spray((s * (L / 2 - .08), y, R.uniform(-half(y), half(y))), (s, .1, 0), k, .2)
        for _ in range(int(L * W * dens * 1.1)): x = R.uniform(-L / 2, L / 2); spray((x, top(x) - .08, R.uniform(-half(H), half(H))), (0, 1, 0), k * .9, .8)
        return m
    return f
for _n, _s in (('cr_hedgea', 3), ('cr_hedgeb', 8)): thing(_n, 900, .5)(hedge(_s))


# ---------------------------------------------------------------------------------------------------------------- walls, fences
for _k, _s in (('a', 1), ('b', 2)): thing('cr_wall' + _k, 380, 0)(lambda far, s=_s: B.drystone(M(s), 4.05, 1.12, far, SCHIST, .10, W=.70, thru=False, seed=s))
LOWS = ('#a29d94', '#88837b', '#b9b3a6'); thing('cr_lowwall', 420, 0)(lambda far: B.drystone(M(5), 4.05, .78, far, LOWS, .05, W=.62, thru=False, seed=5))
@thing('cr_wallpier', 300, .2)
def pier(far): m = M(6); R = m.R; n = 6 if not far else 2; [m.box(R.uniform(-.03, .03), 1.45 * i / n - (.4 if i == 0 else 0), R.uniform(-.03, .03), .92 - .02 * i, 1.45 / n + (.4 if i == 0 else 0), .92 - .02 * i, tint(hue(*SCHIST[:2], R.random()), 1.05), yaw=R.uniform(-.06, .06)) for i in range(n)]; m.box(0, 1.45, 0, 1.08, .14, 1.08, SCHIST[2]); return m
@thing('cr_fence', 200, 0)
def fence(far):      # 5 m of sheep fence along x: a post, four battens, five wires
    m = M(7); m.box(-2.5, -.4, 0, .15, 1.72, .15, POST); [m.box(x, .05, 0, .05, 1.12, .035, tint(POST, 1.1)) for x in ((-1.5, -.5, .5, 1.5) if not far else (0,))]; [m.box(0, y, .03, 5., .022 if not far else .035, .022, WIRE) for y in ((.18, .38, .58, .82, 1.10) if not far else (.4, 1.05))]; return m
@thing('cr_rail', 260, 0)
def rail(far):      # 4 m of the yards: posts and five weathered boards
    m = M(8); R = m.R; [m.box(x, -.3, 0, .17, 1.72, .17, tint(POST, .9)) for x in ((-2, 0) if not far else (-2,))]; n = 5 if not far else 3; [m.box(0, .16 + 1.14 * i / (n - 1) , -.11, 4.02, .15 if not far else .22, .04, tint(BOARDD, .85 + .3 * R.random())) for i in range(n)]; return m
@thing('cr_gate', 240, 0)
def gate(far): m = M(9); [m.box(x, -.3, 0, .20, 1.75, .20, POST) for x in (-1.95, 1.95)]; [m.box(0, y, 0, 3.7, .06, .05, '#a9aeb0') for y in ((.22, .42, .62, .84, 1.12) if not far else (.3, 1.1))]; [m.box(x, .22, 0, .06, .92, .05, '#a9aeb0') for x in (-1.82, 0, 1.82)]; return m


# ---------------------------------------------------------------------------------------------------------------- the farm
@thing('cr_woolshed', 2200, 0)
def woolshed(far):      # front along −z: a long shed of grey boards on piles, a rusty iron roof with a raised lantern for light, sliding doors, a loading stage, a ramp for the sheep
    m = M(20); L, D, H, R_ = 25., 13., 3.9, 3.3; G = .9; bd = lambda i: tint(hue(BOARD, BOARDD, (i * .37) % 1), .92 + .12 * ((i * .61) % 1))
    m.box(0, -1.6, 0, L - .4, 1.6 + G - .1, D - .4, '#4f463c'); n = 46 if not far else 6
    for s in (-1, 1):
        for i in range(n): x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n - (.03 if not far else 0); p = [(x0, G, s * D / 2), (x1, G, s * D / 2), (x1, G + H, s * D / 2), (x0, G + H, s * D / 2)]; m.quad(*(p if s > 0 else p[::-1]), bd(i + 7 * (s > 0)))
        p = [(-L / 2, G, s * (D / 2 - .03)), (L / 2, G, s * (D / 2 - .03)), (L / 2, G + H, s * (D / 2 - .03)), (-L / 2, G + H, s * (D / 2 - .03))]; not far and m.quad(*(p if s > 0 else p[::-1]), tint(BOARDD, .5)); k = 26 if not far else 4; ht = lambda z: G + H + R_ * (1 - abs(z) / (D / 2))
        for i in range(k): z0, z1 = -D / 2 + D * i / k, -D / 2 + D * (i + 1) / k; m.quad((s * L / 2, G, z0), (s * L / 2, G, z1), (s * L / 2, ht(z1), z1), (s * L / 2, ht(z0), z0), bd(i + 3), both=True)
        n2 = 50 if not far else 5; ov = .55
        for i in range(n2):      # the iron: sheets and ribs, rust in some
            x0, x1 = -L / 2 - .4 + (L + .8) * i / n2, -L / 2 - .4 + (L + .8) * (i + 1) / n2; c = tint(hue(IRON, IROND, (i * .53 + .3 * (s > 0)) % 1), (1.06 if i % 2 else .92)); c = hue(c, '#a8623c', .45 * ((i * .71) % 1 > .72)); y = lambda z: G + H + .10 + R_ * (1 - abs(z) / (D / 2)); z0, z1 = s * (D / 2 + ov), s * 1.35; q = [(x0, y(z0), z0), (x1, y(z0), z0), (x1, y(z1), z1), (x0, y(z1), z1)]; m.quad(*q, c, both=True)
        m.box(0, G + H + .10 + R_ * (1 - 1.35 / (D / 2)), s * 1.28, L - 5, .74, .06, '#3b444a', gloss=.4); [m.box(-L / 2 + 2.6 + (L - 5.2) * i / 9, G + H + R_ * (1 - 1.35 / (D / 2)) + .1, s * 1.31, .09, .76, .06, BOARD) for i in range(10) if not far]
        yt = G + H + R_ * (1 - 1.35 / (D / 2)) + .84; m.quad((-L / 2 + 2, yt, s * 1.9), (L / 2 - 2, yt, s * 1.9), (L / 2 - 2, yt + .75, 0), (-L / 2 + 2, yt + .75, 0), IRON, both=True); m.quad((-L / 2 - .4, yt - .82, s * 1.36), (-L / 2 + 2.2, yt - .82, s * 1.36), (-L / 2 + 2.2, yt - .1, 0), (-L / 2 - .4, yt - .1, 0), IROND, both=True); m.quad((L / 2 + .4, yt - .82, s * 1.36), (L / 2 - 2.2, yt - .82, s * 1.36), (L / 2 - 2.2, yt - .1, 0), (L / 2 + .4, yt - .1, 0), IROND, both=True)
    f_ = -D / 2
    for x, w in ((-7.2, 3.2), (4.2, 3.2)): m.box(x, G, f_ - .07, w, 2.9, .08, RED); not far and ([m.box(x + dx, G, f_ - .12, .14, 2.9, .05, '#e6dfcf') for dx in (-w / 2 + .1, w / 2 - .1)], m.box(x, G + 1.35, f_ - .12, w, .14, .05, '#e6dfcf'))
    m.box(4.2, G - .18, f_ - 1.3, 5.4, .18, 2.5, BOARDD); [m.box(4.2 + dx, -1.2, f_ - 2.3, .2, 1.2 + G - .18, .2, POST) for dx in (-2.4, 0, 2.4)]
    for i in range(10 if not far else 1): t = i / (10 if not far else 1); u = 1 / (10 if not far else 1); m.quad((-8.3, G * (1 - t), f_ - .1 - 3.6 * t), (-8.3, G * (1 - t - u), f_ - .1 - 3.6 * (t + u)), (-6.1, G * (1 - t - u), f_ - .1 - 3.6 * (t + u)), (-6.1, G * (1 - t), f_ - .1 - 3.6 * t), tint(BOARDD, .9 + .2 * (i % 2)), both=True)
    for sx in (-8.35, -6.05): m.box(sx, G * .5, f_ - 1.9, .06, 1.0, 3.6, POST)
    for x in (-1.6, 9.2, -11.2): m.box(x, G + 1.5, f_ - .05, 1.3, 1.1, .06, '#dcd6c6'); m.box(x, G + 1.58, f_ - .08, 1.12, .94, .06, '#33424b', gloss=.5); not far and m.box(x, G + 1.58, f_ - .12, .06, .94, .04, '#dcd6c6')
    return m
@thing('cr_implement', 1200, 0)
def implement(far):      # an open shed: iron on poles, a red tractor and bales under it
    m = M(21); L, D, H = 13., 6.4, 3.4
    for i in range(5 if not far else 3): x = -L / 2 + L * i / (4 if not far else 2); m.box(x, -.8, -D / 2, .22, H + .8, .22, POST); m.box(x, -.8, D / 2, .22, H + 1.5, .22, POST)
    n = 26 if not far else 3
    for i in range(n): x0, x1 = -L / 2 - .3 + (L + .6) * i / n, -L / 2 - .3 + (L + .6) * (i + 1) / n; m.quad((x0, H + .05, -D / 2 - .6), (x1, H + .05, -D / 2 - .6), (x1, H + .85, D / 2 + .3), (x0, H + .85, D / 2 + .3), tint('#9aa0a0', .92 + .13 * (i % 2)), both=True); m.quad((x0, 0, D / 2), (x1, 0, D / 2), (x1, H + .8, D / 2), (x0, H + .8, D / 2), tint('#8b9292', .85 + .13 * (i % 2)), both=True)
    for i, (x, y, z) in enumerate(((3.4, 0, .8), (4.9, 0, .8), (3.4, 0, 2.0), (4.9, 0, 2.0), (4.1, 1.2, 1.4))): m.lathe(x, y + .62, z - .6, [(.001, 0), (.6, .02), (.62, .6), (.6, 1.18), (.001, 1.2)], 12 if not far else 7, tint('#c9ad66', .95 + .04 * i), axis=(0, 0, 1))
    for sx in (-.75, .75): m.lathe(-3.2 + sx, .78, 1.2, [(.001, 0), (.78, .0), (.78, .34), (.001, .34)], 14 if not far else 7, '#1f2123', axis=(1, 0, 0)); m.lathe(-3.2 + sx * .8, .42, -1.1, [(.001, 0), (.42, .0), (.42, .22), (.001, .22)], 10 if not far else 6, '#1f2123', axis=(1, 0, 0))
    m.box(-3.05, .75, -.5, .7, .75, 2.0, '#a5342a'); m.box(-3.05, .7, 1.1, 1.05, .6, 1.0, '#a5342a'); m.box(-3.05, 1.3, 1.3, .5, .5, .5, '#26282a'); [m.box(-3.05 + a, 1.2, 1.1 + b, .06, 1.25, .06, '#26282a') for a in (-.5, .5) for b in (-.45, .5)]; m.box(-3.05, 2.42, 1.12, 1.25, .08, 1.2, '#e6dfcf'); return m
@thing('cr_bales', 500, .3)
def bales(far): m = M(22); s = 14 if not far else 7; [m.lathe(x, y + .66, -.62, [(.001, 0), (.62, .02), (.66, .62), (.62, 1.22), (.001, 1.24)], s, tint('#c4a35c', c), axis=(0, 0, 1)) for x, y, c in ((-1.36, 0, 1), (0, 0, .94), (1.36, 0, 1.05), (-.68, 1.12, 1.02), (.68, 1.12, .97))]; return m


# ---------------------------------------------------------------------------------------------------------------- gold
@thing('cr_hut', 1200, 0)
def hut(far):      # a miner's hut: thick walls of flat schist, a rusty iron roof held down with stones, a chimney at one end, a plank door
    m = M(30); R = np.random.default_rng(30); L, D, H, R_ = 6.2, 4.4, 2.0, 1.5
    def course(x0, x1, z, side, top):      # one wall of coursed slabs in the plane z (side: which way it looks), or turned: x fixed
        n = 9 if not far else 2
        for j in range(n):
            y0, y1 = -.9 + (H + .9) * j / n, -.9 + (H + .9) * (j + 1) / n; x = x0
            while x < x1 - .02:
                w = R.uniform(.35, 1.0) if not far else (x1 - x0); a, b = x, min(x1, x + w); x = b; c = tint(hue(SCHIST[0], SCHIST[1], R.random() * .8), .92 + .2 * R.random()); g = .012 if not far else 0; o = R.uniform(0, .05)
                P = (lambda u, y: (u, y, z + side * o)) if top == 0 else (lambda u, y: (z + side * o, y, u)); q = [P(a + g, y0 + g), P(b - g, y0 + g), P(b - g, y1 - g), P(a + g, y1 - g)]; m.quad(*q, c, both=True)
    m.box(0, -.9, 0, L - .08, H + .9, D - .08, '#3f3c39')
    for s in (-1, 1): course(-L / 2, L / 2, s * D / 2, s, 0); course(-D / 2, D / 2, s * L / 2, s, 1)
    for s in (-1, 1):
        n = 7 if not far else 2
        for j in range(n): a, b = j / n, (j + 1) / n; m.quad((s * L / 2, H + R_ * a, -D / 2 * (1 - a)), (s * L / 2, H + R_ * a, D / 2 * (1 - a)), (s * L / 2, H + R_ * b, D / 2 * (1 - b)), (s * L / 2, H + R_ * b, -D / 2 * (1 - b)), tint(SCHIST[0], .85 + .22 * R.random()), both=True)
        k = 14 if not far else 2
        for i in range(k): x0, x1 = -L / 2 - .25 + (L + .5) * i / k, -L / 2 - .25 + (L + .5) * (i + 1) / k; m.quad((x0, H - .10, s * (D / 2 + .32)), (x1, H - .10, s * (D / 2 + .32)), (x1, H + R_ + .08, 0), (x0, H + R_ + .08, 0), hue(IRON, IROND, (i * .57) % 1), both=True)
        not far and [m.box(R.uniform(-L / 2, L / 2), H + R_ * .30, s * D * .36, .34, .16, .26, SCHIST[2], yaw=R.uniform(0, 3)) for _ in range(4)]
    for i in range(8 if not far else 2): n = 8 if not far else 2; h = (H + R_ + 1.9) / n; m.box(L / 2 + .45, -.9 + h * i, 0, 1.0 - .03 * i, h * .97, 1.6 - .07 * i, tint(hue(*SCHIST[:2], R.random()), 1.02))
    m.box(-.9, 0, -D / 2 - .06, .95, 1.75, .08, '#6b5a47'); not far and [m.box(-1.2 + .22 * i, 0, -D / 2 - .11, .02, 1.75, .02, '#4a3e31') for i in range(4)]; m.box(-.9, 1.75, -D / 2 - .08, 1.35, .2, .2, '#7a6a55'); m.box(1.3, .8, -D / 2 - .05, .75, .65, .08, '#2f3a40', gloss=.5); m.box(1.3, 1.45, -D / 2 - .08, 1.05, .14, .16, '#7a6a55'); return m
@thing('cr_panner', 330, 0)
def panner(far):      # an old hand on his haunches at the water's edge, swirling a pan; his sluice, bucket and shovel beside him
    m = M(31); person(m, 0, 0, 0, far, '#a8382c', '#4a5160', '#6b5a3e', sit=1, y=-.16, arms=((-.16, .60, -.62), (.22, .60, -.62))); m.lathe(.03, .40, -.74, [(.20, 0), (.36, .13), (.38, .13), (.21, -.01)], 14 if not far else 8, '#3a3d40', gloss=.5); m.lathe(.03, .42, -.74, [(.001, .045), (.30, .05)], 12 if not far else 7, '#6f8f8c', gloss=.8); lump(m, (0, .02, .12), (.52, .28, .42), 41, 8 if not far else 5, SCHIST[0], None, .2)
    for sx in (-.26, .26): m.box(1.55 + sx, .30, .1, .05, .30, 2.9, '#a08763')
    m.box(1.55, .28, .1, .5, .04, 2.9, '#8a7350'); not far and [m.box(1.55, .32, -1.1 + .4 * i, .48, .05, .05, '#6f5c40') for i in range(7)]; [m.box(1.55, -.2, z, .62, .5, .08, '#7f6b4c') for z in (-1.0, 1.1)]; m.lathe(-.95, 0, .3, [(.15, 0), (.19, .34), (.20, .34), (.16, .02)], 10 if not far else 6, '#8f9698', gloss=.4); m.rod((-.7, .0, .9), (-1.0, 1.35, 1.05), .022, .02, 5, '#a08763'); m.box(-1.03, 1.3, 1.06, .24, .34, .04, '#5b6166'); return m
@thing('cr_tent', 420, 0)
def tent(far):      # a canvas ridge tent on the shingle, a fire ring, a billy
    m = M(32); L, W, H = 2.9, 2.3, 1.75; C_ = '#c9b68c'
    for s in (-1, 1): [m.quad((-L / 2 + L * i / 4, 0, s * W / 2), (-L / 2 + L * (i + 1) / 4, 0, s * W / 2), (-L / 2 + L * (i + 1) / 4, H - .05 * math.sin(math.pi * (i + 1) / 4), 0), (-L / 2 + L * i / 4, H - .05 * math.sin(math.pi * i / 4), 0), tint(C_, .95 + .05 * (i % 2)), both=True) for i in range(4)]; m.quad((s * L / 2, 0, -W / 2), (s * L / 2, 0, W / 2 if s > 0 else -W * .06), (s * L / 2, H, 0), (s * L / 2, H, 0), tint(C_, .82), both=True); m.rod((s * (L / 2 + .05), -.1, 0), (s * (L / 2 + .05), H + .16, 0), .03, .03, 5, '#8a7350')
    [m.ball(-3.0 + .42 * math.cos(a), .06, .42 * math.sin(a), .14, SCHIST[int(a * 2) % 3], 6) for a in np.arange(0, 6.2, .75)]; [m.rod((-3.0 + math.cos(a) * .3, .03, math.sin(a) * .3), (-3.0, .3, 0), .04, .03, 5, '#3a2e26') for a in (0, 2.1, 4.2)]; return m


# ---------------------------------------------------------------------------------------------------------------- people, signs of the hill
@thing('cr_musterer', 260, .4)
def musterer(far): m = M(40); person(m, 0, 0, 0, far, '#4b5038', '#5b4a38', '#4a3d2c', arms=((-.44, 1.32, -.30), (.40, 1.0, -.12))); m.rod((-.44, 0, -.32), (-.44, 1.78, -.30), .022, .018, 5, '#8a6a44'); B.dogat(m, .9, .15, far, True, 1.1); return m
@thing('cr_musterwoman', 260, .4)
def musterwoman(far): m = M(41); person(m, 0, 0, 0, far, '#8f4a2e', '#3f4654', '#cbb78c', arms=((-.70, 1.52, -.10), (.70, 1.46, -.10))); return m      # arms out wide: she turns them
@thing('cr_seat', 170, .4)
def seat(far): m = M(42); m.box(0, .42, 0, 2.2, .14, .56, SCHIST[2]); [m.box(sx * .75, -.2, 0, .4, .62, .46, SCHIST[0]) for sx in (-1, 1)]; return m
@thing('cr_snowpole', 220, .1)
def snowpole(far): m = M(43); m.box(0, -.2, 0, .10, 2.5, .10, '#d8842a'); [m.box(0, y, 0, .115, .22, .115, '#22262a') for y in (1.1, 1.95)]; return m


# ---------------------------------------------------------------------------------------------------------------- broken schist: slabs that lie as they fell
def fallen(seed, a, b, c):
    """a block as it broke off: flat faces, sharp corners, a cleft or two along its leaves, tipped a little"""
    from scipy.spatial import HalfspaceIntersection, ConvexHull
    def f(far):
        m = M(seed); R = np.random.default_rng(seed); tilt = R.choice([-1, 1], 2) * R.uniform(.10, .34, 2); lay = 1 if far else 2; y0 = -.55 * b; top = b
        for q in range(lay):
            h0, h1 = y0 + (top - y0) * (q / lay if q else 0), y0 + (top - y0) * ((q + 1) / lay if q + 1 < lay else 1) - (.03 if q + 1 < lay else 0); w = 1 - .16 * q; H = [[0, 1, 0, -h1], [0, -1, 0, h0], [R.uniform(-.5, .5), 1, R.uniform(-.5, .5), -h1 * .92], [R.uniform(-.9, .9), 1, R.uniform(-.9, .9), -h1 * 1.05]]; n = 6 if not far else 5; q0 = R.uniform(0, 6.28)
            for i in range(n): u = q0 + math.tau * (i + R.uniform(-.42, .42)) / n; e = R.uniform(-.05, .24); r = w * R.uniform(.70, 1.0) / math.hypot(math.cos(u) / a, math.sin(u) / c); H.append([math.cos(u), e, math.sin(u), -r - e * h0 * .3])
            if not far: [H.append([math.cos(u) * .7, .72, math.sin(u) * .7, -(w * .62 / math.hypot(math.cos(u) / a, math.sin(u) / c) + .66 * h1)]) for u in R.uniform(0, 6.28, 4)]      # (its upper corners gone)
            V = HalfspaceIntersection(np.array(H, float), np.array([0, (h0 + h1) / 2, 0])).intersections; K = ConvexHull(V); own = R.uniform(-.10, .10)
            for g in {tuple(np.round(e, 3)) for e in K.equations}:
                nn = np.array(g[:3]); I = np.unique([i for e, s in zip(K.equations, K.simplices) if np.abs(np.round(e, 3) - g).max() < .002 for i in s]); P = V[I]; o = P.mean(0); t = np.cross(nn, [0, 1, 0] if abs(nn[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); s = np.cross(nn, t); P = P[np.argsort(np.arctan2((P - o) @ s, (P - o) @ t))]
                if nn[1] < -.8: continue
                k = float(np.clip(.45 + own + R.uniform(-.22, .22) + .35 * max(0, nn[1]), 0, 1)); C = (rgb(SCHIST[1]) + (rgb(SCHIST[2]) - rgb(SCHIST[1])) * k) * .84; P = P.copy(); P[:, 1] += tilt[0] * P[:, 0] + tilt[1] * P[:, 2]; nn = nn - np.array([tilt[0], 0, tilt[1]]) * nn[1]; nn /= np.linalg.norm(nn); idx = [v for i in range(1, len(P) - 1) for v in (0, i, i + 1)]
                if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), nn) < 0: idx = [v for i in range(1, len(P) - 1) for v in (0, i + 1, i)]
                m.add(P, [nn] * len(P), [C * (.72 + .28 * min(1, max(0, (y + .3) / b))) for y in P[:, 1]], idx)
        return m
    return f
for _n, _q in {'cr_slaba': (51, .85, .42, .62), 'cr_slabb': (52, 1.25, .62, .9), 'cr_slabc': (53, .5, .26, .4), 'cr_slabd': (54, 1.9, 1.0, 1.35)}.items(): thing(_n, 260 if _q[1] < 1.5 else 420, 0)(fallen(*_q))


def main():
    from pack_kit import pack
    P = lambda *a: os.path.join(ROOT, *a); A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/crownrange/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'The Crown Range: tools/crownrange/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
