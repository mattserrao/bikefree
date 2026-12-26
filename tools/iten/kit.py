#!/usr/bin/env python3
"""[iten treatment, 26 Dec 2026] What stands beside the road out of the Kerio Valley, as one street kit (js/world/toolbox/city/tokyo-street.js, scene "roadKit"; helpers: tools/pittsburgh_kit.py): painted shops with a deep veranda and a tin roof, Iten's
two- and three-floor houses, Tambach's stone houses and church, a school, farms of round huts within their hedges, maize, terrace walls, log hives in a thorn tree, the market, a running track, the look-out's terrace.
Names on the boards are invented; no real firm's, no patterns of any people.      python3 tools/iten/kit.py [-v]      → models/iten/street.json          A model's front is −z; y up; metres."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import hellsgate.kit as H
from hellsgate.kit import hull, thatch
import kigali.kit as K
from kigali.kit import moto, person, stall
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
WOOD, WOOD2, TIN, TIN2, RUST, EARTH, STONE, STONE2, CREAM, DARK, WHITE = '#8a6242', '#5c4029', '#a9aeb0', '#8f969a', '#9a5a40', '#a8623f', '#a89478', '#8a7660', '#f0e6cc', '#241c17', '#f1ece0'
N = lambda far, a, b: b if far else a


def thing(name, reach=300, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def sheet(m, a, b, c, d, col, far, n=10):
    """a roof of corrugated iron: a, b along the eaves, c, d along the ridge; its ribs are bands a little lighter and darker"""
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); k = N(far, n, 1)
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k; m.quad(a + (b - a) * t0, a + (b - a) * t1, d + (c - d) * t1, d + (c - d) * t0, tint(col, (1.04, .93)[i % 2] if k > 1 else 1), both=True)


def gable(m, x, y, z, w, d, rise, col, wall, far, over=.45):
    """a saddle roof, its ridge along x"""
    W, D = w / 2 + over, d / 2 + over; low = -over * rise / (d / 2)
    sheet(m, (x + W, y + low, z - D), (x - W, y + low, z - D), (x - W, y + rise, z), (x + W, y + rise, z), col, far, 14); sheet(m, (x - W, y + low, z + D), (x + W, y + low, z + D), (x + W, y + rise, z), (x - W, y + rise, z), col, far, 14)
    for q in (-1, 1): a, b, c = np.array([x + q * w / 2, y, z - d / 2]), np.array([x + q * w / 2, y, z + d / 2]), np.array([x + q * w / 2, y + rise, z]); m.add([a, b, c] if q > 0 else [b, a, c], [(q, 0, 0)] * 3, rgb(wall) * .96, [0, 1, 2]) if False else m.add([a, b, c, b, a, c], [(q, 0, 0)] * 6, rgb(wall) * .96, [0, 1, 2, 3, 4, 5])
    far or m.box(x, y + rise - .04, z, w + 2 * over, .09, .26, tint(col, .9))


def hipped(m, x, y, z, w, d, rise, col, far, over=.55):
    W, D = w / 2 + over, d / 2 + over; r = max(.2, W - D); a, b, c, e = (x + W, y - .1, z - D), (x - W, y - .1, z - D), (x - W, y - .1, z + D), (x + W, y - .1, z + D); p, q = (x - r, y + rise, z), (x + r, y + rise, z)
    sheet(m, a, b, p, q, col, far, 12); sheet(m, c, e, q, p, col, far, 12); sheet(m, b, c, p, p, col, far, 1); sheet(m, e, a, q, q, col, far, 1)


def window(m, x, y, z, w, h, far, frame=CREAM, shut=None, bars=True):
    m.box(x, y - .07, z - .03, w + .16, h + .14, .07, frame); m.box(x, y, z - .05, w, h, .06, '#2a3238', gloss=.6)
    if far: return
    if bars: [m.box(x - w / 2 + w * (i + .5) / 4, y, z - .075, .025, h, .02, frame) for i in range(4)]
    m.box(x, y + h / 2, z - .075, w, .03, .02, frame)
    if shut: [m.box(x + q * (w * .5 + w * .24), y - .02, z - .05, w * .44, h + .04, .05, shut) for q in (-1, 1)]


def door(m, x, z, w, h, col, far, open_=True):
    m.box(x, 0, z - .03, w + .18, h + .1, .06, CREAM); m.box(x, 0, z - .05, w, h, .06, '#1a1512' if open_ else col)
    if open_ and not far: m.quad((x + w / 2, .02, z - .06), (x + w / 2 + w * .75, .02, z - .5), (x + w / 2 + w * .75, h, z - .5), (x + w / 2, h, z - .06), col, both=True)


def sacks(m, x, z, n, far, y=0.):
    for i in range(n if not far else 1): m.lathe(x + .42 * (i % 3), y + .5 * (i // 3), z + .08 * (i % 2), [(.18, 0), (.23, .16), (.21, .40), (.09, .5)], N(far, 8, 5), ('#d9cfb4', '#c9b78e', '#e8e2d0')[i % 3])


def crates(m, x, z, far, cols=('#2f7ab0', '#c8322c', '#e8b83a')):
    for i in range(3): m.box(x + (i % 2) * .1, .3 * i, z, .46, .28, .34, cols[i])


# ---------------------------------------------------------------------------------------------------------------- shops
def shop(k, w, col, low, sign, board, shut, front='flat', roof=TIN, h=3.1, d=7.2, stuff=0):
    @thing(f'duka{k}', 900, .8)
    def f(far):
        m = M(30 + k); m.box(0, -1.4, d / 2, w, h + 1.4, d, col); m.box(0, -1.4, d / 2, w + .04, 2.35, d + .04, low); ex = w / 2 - .02
        # floor of the veranda, its roof on posts
        m.box(0, -1.4, -1.15, w, 1.52, 2.3, '#b0a490'); vy = 2.62; sheet(m, (w / 2 + .15, vy, -2.55), (-w / 2 - .15, vy, -2.55), (-w / 2 - .15, vy + .42, 0), (w / 2 + .15, vy + .42, 0), roof, far, 12); m.box(0, vy - .10, -2.4, w, .12, .10, WOOD2)
        for i in range(N(far, 4, 2)): x = -ex + .1 + (w - .24) * i / (N(far, 4, 2) - 1); m.box(x, .1, -2.35, .12, vy - .1, .12, shut)
        n = 2 if w > 7 else 1; door(m, -w * .16 if n == 1 else 0, 0, 1.15, 2.15, shut, far)
        for x in ((w * .22,) if n == 1 else (-w * .31, w * .31)): window(m, x, 1.05, 0, 1.25, 1.05, far, CREAM, shut)
        if front == 'flat':      # a false front with its name
            m.box(0, h - .15, .02, w, 1.25, .16, col); m.box(0, h + 1.06, .02, w + .2, .12, .28, low); m.box(0, h + .08, -.09, w * .86, .72, .05, board); sheet(m, (w / 2 + .1, h + .55, .1), (-w / 2 - .1, h + .55, .1), (-w / 2 - .1, h - .05, d + .3), (w / 2 + .1, h - .05, d + .3), roof, far, 12); write(m, sign, 0, h + .24, -.125, .42, WHITE, most=w * .8) if not far else m.box(0, h + .32, -.12, w * .55, .24, .03, WHITE)
        else: gable(m, 0, h, d / 2, w, d, 1.55, roof, col, far); m.box(0, 3.02, -2.62, w * .8, .5, .06, board); write(m, sign, 0, 3.12, -2.66, .34, WHITE, most=w * .74) if not far else m.box(0, 3.15, -2.66, w * .5, .2, .03, WHITE)
        if not far:
            if stuff == 0: sacks(m, -w * .42, -.7, 5, far, .12); crates(m, w * .40, -.6, far)
            elif stuff == 1: m.box(w * .30, .45, -1.7, 1.7, .07, .34, WOOD); [m.box(w * .30 + q * .7, .1, -1.7, .08, .36, .3, WOOD2) for q in (-1, 1)]; person(m, w * .30 - .4, -1.62, 0, '#e8702a', '#3a3a5a', far, sit=1, skin=1, y=.12); person(m, w * .30 + .45, -1.62, 12, '#f2c230', '#2a3040', far, sit=1, skin=2, y=.12)
            elif stuff == 2: [m.lathe(-w * .36 + .5 * i, .12, -1.9, [(.26, 0), (.30, .02), (.30, .52), (.06, .60)], 9, c) for i, c in enumerate(('#2f6fd0', '#e8c040', '#2f8a5a'))]; person(m, w * .36, -1.2, 20, '#d8427a', '#2458a6', far, skirt=1, skin=0, y=.12)
            else: moto(m, w * .30, -3.3, 68, '#c8322c', far, 0, .1); person(m, w * .05, -1.3, -15, '#f3f0e8', '#33373f', far, skin=1, y=.12)
        return m


SHOPS = [(6.4, '#2f9ea0', '#1f6f74', 'TUMAINI STORE', '#1f6f74', '#1c5a60'), (7.4, '#e8b83a', '#a8402c', 'KILIMA CAFE', '#a8402c', '#7a2c20'), (5.8, '#d8604a', '#7a2f28', 'UPENDO SALON', '#7a2f28', '#5a221e'), (8.2, '#5f9a5a', '#2f5a3a', 'JIRANI HARDWARE', '#2f5a3a', '#274a32'), (6.2, '#e6dcc4', '#3f6a9a', 'NYOTA HOTEL', '#3f6a9a', '#2f527a'),
         (7.0, '#4a86b8', '#27517a', 'MWANGAZA SHOP', '#e8b83a', '#27517a'), (6.0, '#d88a5a', '#6a3a2a', 'ASUBUHI BAKERY', '#6a3a2a', '#5a3022'), (7.8, '#e8e0cc', '#2f7a5a', 'MBIO SHOES', '#2f7a5a', '#23604a'), (6.6, '#c8a8c0', '#6a4a7a', 'FURAHA FASHION', '#6a4a7a', '#523a60'), (7.2, '#f0d890', '#8a5a2a', 'CHAI NA MKATE', '#8a5a2a', '#6a4420')]
for k_, (w_, c_, l_, s_, b_, t_) in enumerate(SHOPS): shop(k_, w_, c_, l_, s_, b_, t_, 'flat' if k_ % 3 != 2 else 'gable', (TIN, RUST, TIN2)[k_ % 3], stuff=k_ % 4)


def tall(k, w, floors, col, low, sign, board, shut):
    """Iten's high street: a shop below, one or two floors with a long balcony above, a flat roof with its tank"""
    @thing(f'ghorofa{k}', 1500, .8)
    def f(far):
        d, fh = 10., 3.1; H_ = .3 + floors * fh + .5; m = M(50 + k); m.box(0, -1.4, d / 2, w, H_ + 1.4, d, col); m.box(0, -1.4, d / 2, w + .05, 2.3, d + .05, low); m.box(0, -1.4, -1.3, w, 1.5, 2.6, '#b0a490'); m.box(0, H_, d / 2, w + .3, .16, d + .3, low); m.box(0, H_ + .16, .02, w, .8, .16, col)
        n = max(2, int(w / 3.2))
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n; m.box(x, .12, -.03, w / n * .78, 2.45, .07, shut); m.box(x, .12, -.06, w / n * .62, 2.3, .06, '#1a1512' if i != 1 else tint(shut, 1.25))
            for fl in range(1, floors): y = .3 + fl * fh; (m.box(x - .55, y + .02, -.03, .92, 2.1, .07, CREAM), m.box(x - .55, y + .02, -.06, .78, 2.0, .06, shut)); window(m, x + .75, y + .85, 0, 1.15, 1.15, far)
        for fl in range(1, floors):
            y = .3 + fl * fh; m.box(0, y - .16, -.72, w, .16, 1.44, tint(low, 1.1)); m.box(0, y + .92, -1.38, w, .07, .07, shut)
            if far: m.box(0, y + .02, -1.38, w, .5, .04, shut)
            else: [m.box(-w / 2 + .1 + (w - .2) * i / 22, y, -1.38, .035, .95, .035, shut) for i in range(23)]
        for i in range(n + 1): m.box(-w / 2 + .14 + (w - .28) * i / n, .1, -1.32, .24, fh * (floors - 1) + .2, .24, col)
        m.box(0, 2.72, -1.46, w * .8, .62, .08, board); write(m, sign, 0, 2.86, -1.52, .38, WHITE, most=w * .72) if not far else m.box(0, 2.92, -1.52, w * .5, .2, .03, WHITE)
        m.lathe(w * .27, H_ + .16, d * .62, [(.95, 0), (1.0, .1), (1.0, 1.5), (.5, 1.85), (.3, 1.95)], N(far, 14, 7), '#2a2d30'); far or [m.rod((w * -.3 + i * .5, H_ + .1, d * .4), (w * -.3 + i * .5, H_ + 1.1, d * .4), .02, .02, 3, RUST) for i in range(4)]
        if not far: sacks(m, -w * .43, -1.9, 4, far, .12); person(m, w * .2, -2.2, 10, '#2f6fd0', '#33373f', far, skin=k, y=.12); person(m, w * .2 + .8, -2.35, 200, '#e8506a', '#5a3a6a', far, skirt=1, skin=k + 1, y=.12)
        return m


for k_, q_ in enumerate(((11.5, 3, '#e8d8b0', '#a8543a', 'KERIO VIEW HOTEL', '#a8543a', '#6a3a2a'), (9.5, 2, '#7fb0a8', '#2f6a66', 'BONDE BOOKSHOP', '#2f6a66', '#24504e'), (12.5, 2, '#e0a05a', '#7a4326', 'TWENDE CYCLES', '#7a4326', '#5a3220'), (10.5, 3, '#a8c0cc', '#3f5f7a', 'JUA HOUSE', '#e8a83a', '#33506a'), (10., 2, '#d87a66', '#6a2f2a', 'CHAKULA BORA', '#6a2f2a', '#54241f'))): tall(k_, *q_)


# ---------------------------------------------------------------------------------------------------------------- Tambach
def stonewall(m, x, y, z, w, h, d, far, seed=1, col=STONE):
    """walls of squared stone: courses of blocks, each its own tone (front and both ends)"""
    m.box(x, y, z, w, h, d, tint(col, .82)); R = np.random.default_rng(seed)
    if far: return
    ch = .42; 
    for j in range(int(h / ch)):
        for ax in (0, 1, 2):
            L = w if ax == 0 else d; n = max(2, round(L / .85)); o = .5 * (j % 2)
            for i in range(-1, n + 1):
                a, b = max(0, (i + o) / n), min(1, (i + 1 + o) / n)
                if b - a < .02: continue
                g = .018; u0, u1 = -L / 2 + a * L + g, -L / 2 + b * L - g; y0, y1 = y + j * ch + g, y + (j + 1) * ch - g; c = rgb(col) * R.uniform(.90, 1.12)
                if ax == 0: q = z - d / 2 - .03; m.quad((x + u1, y0, q), (x + u0, y0, q), (x + u0, y1, q), (x + u1, y1, q), c)
                elif ax == 1: q = x + w / 2 + .03; m.quad((q, y0, z + u1), (q, y0, z + u0), (q, y1, z + u0), (q, y1, z + u1), c)
                else: q = x - w / 2 - .03; m.quad((q, y0, z + u0), (q, y0, z + u1), (q, y1, z + u1), (q, y1, z + u0), c)


def stonehouse(k, w, d, roof, sign=None):
    @thing(f'mawe{k}', 1200, .8)
    def f(far):
        m = M(70 + k); h = 3.3; stonewall(m, 0, -.02, d / 2, w, h, d, far, 5 + k); m.box(0, -1.5, d / 2, w + .1, 1.6, d + .1, STONE2); m.box(0, -1.5, -1.2, w, 1.62, 2.4, '#a89c88'); hipped(m, 0, h, d / 2, w, d, 2.3, roof, far)
        sheet(m, (w / 2 + .3, 2.55, -2.7), (-w / 2 - .3, 2.55, -2.7), (-w / 2 - .3, 3.2, -.1), (w / 2 + .3, 3.2, -.1), roof, far, 14)
        for i in range(N(far, 5, 3)): x = -w / 2 + .2 + (w - .4) * i / (N(far, 5, 3) - 1); m.box(x, .1, -2.45, .16, 2.5, .16, WHITE)
        door(m, 0, -.05, 1.2, 2.2, '#3f5a3a', far, False); [window(m, q * w * .31, .95, -.05, 1.2, 1.3, far, WHITE, '#3f5a3a') for q in (-1, 1)]; m.box(w * .33, h + .8, d * .62, .7, 2.0, .7, STONE2)
        if sign: m.box(0, 2.62, -2.75, w * .5, .46, .06, '#3f5a3a'); far or write(m, sign, 0, 2.72, -2.79, .3, CREAM, most=w * .46)
        if not far: [m.lathe(q * w * .44, .1, -2.0, [(.2, 0), (.26, .35)], 8, EARTH) for q in (-1, 1)]; [m.ball(q * w * .44, .62, -2.0, .3, '#4f7a34', 7) for q in (-1, 1)]
        return m


stonehouse(0, 11, 7, RUST, 'POST OFFICE'); stonehouse(1, 9, 6.5, '#a84a34'); stonehouse(2, 13, 7.5, TIN2, 'TAMBACH REST HOUSE')


@thing('kanisa', 2600, .6)
def church(far):      # a small stone church with a square tower
    m = M(80); stonewall(m, 0, -.02, 9, 8, 4.4, 16, far, 21); m.box(0, -1.6, 9, 8.2, 1.7, 16.2, STONE2)
    W, y, r = 4.5, 4.35, 3.3
    for q in (-1, 1): sheet(m, (q * W, y - .35, .8 if q > 0 else 17.4), (q * W, y - .35, 17.4 if q > 0 else .8), (0, y + r, 17.4 if q > 0 else .8), (0, y + r, .8 if q > 0 else 17.4), '#a84a34', far, 16)
    for z, s in ((1.0, -1), (17.0, 1)): a, b, c = (-4, 4.35, z), (4, 4.35, z), (0, y + r - .1, z); m.add([a, b, c, b, a, c], [(0, 0, s)] * 6, rgb(STONE), [0, 1, 2, 3, 4, 5])
    stonewall(m, 0, -.02, 0, 3.6, 9.4, 3.6, far, 22, '#b09c80'); m.box(0, -1.6, 0, 3.8, 1.7, 3.8, STONE2); m.lathe(0, 9.38, 0, [(2.75, 0), (.05, 3.4)], 4, '#a84a34'); m.rod((0, 12.6, 0), (0, 14.0, 0), .06, .05, 5, WHITE); m.box(0, 13.35, 0, .66, .09, .09, WHITE)
    door(m, 0, -1.85, 1.3, 2.5, '#5a3a24', far, False); m.box(0, 6.6, -1.86, .9, 1.7, .08, '#2a2622'); [m.box(q * 1.86, 6.6, 0, .08, 1.7, .9, '#2a2622') for q in (-1, 1)]; [m.box(q * 4.06, 1.5, z, .08, 1.9, .8, '#33424a', gloss=.6) for q in (-1, 1) for z in (4.5, 8, 11.5, 15)]
    return m


@thing('shule', 1600, .7)
def school(far):      # a long classroom block, cream over blue, its veranda, a bell on its tree
    m = M(81); w, d, h = 27, 7.2, 3.0; m.box(0, -1.4, d / 2, w, h + 1.4, d, '#f0e2b8'); m.box(0, -1.4, d / 2, w + .05, 2.4, d + .05, '#3f74a8'); m.box(0, -1.4, -1.1, w, 1.52, 2.2, '#b0a490'); gable(m, 0, h, d / 2 - 1.0, w, d + 2.0, 2.1, TIN, '#f0e2b8', far)
    for i in range(N(far, 8, 4)): m.box(-w / 2 + .2 + (w - .4) * i / (N(far, 8, 4) - 1), .1, -2.0, .13, 2.75, .13, '#3f74a8')
    for i in range(4): x = -w / 2 + w * (i + .5) / 4; door(m, x - 2.1, 0, 1.0, 2.1, '#3f74a8', far, i % 2 == 0); [window(m, x + q, 1.15, 0, 1.5, 1.05, far, WHITE) for q in (-.2, 1.9)]
    m.box(0, 3.35, -2.35, 9, .8, .07, '#27517a'); far or write(m, 'SHULE YA TAMBACH', 0, 3.55, -2.4, .46, WHITE, most=8.4); m.rod((w / 2 + 3, -.5, -5), (w / 2 + 3, 7.5, -5), .06, .04, 5, WHITE); return m


@thing('lango_goli', 420, .4)
def goal(far): m = M(82); [m.rod((q * 2.4, -.4, 0), (q * 2.4, 2.1, 0), .06, .055, 5, WOOD) for q in (-1, 1)]; m.rod((-2.45, 2.1, 0), (2.45, 2.1, 0), .055, .055, 5, WOOD); return m


# ---------------------------------------------------------------------------------------------------------------- farms
def hut(m, x, z, r, far, seed, wall='#b07a50'):
    m.lathe(x, -.8, z, [(r + .04, 0), (r + .04, .95), (r, 1.0), (r, 2.7)], N(far, 18, 9), wall); m.lathe(x, -.75, z, [(r + .08, 0), (r + .08, 1.1), (r, 1.12)], N(far, 18, 9), tint(wall, .72)); thatch(m, x, 2.15, z, r + .85, 2.2, far, seed); m.box(x, -.05, z - r - .02, .85, 1.85, .10, '#2a1e16'); far or m.box(x + .62, .0, z - r - .16, .1, 1.8, .7, '#7a4a30')
def granary(m, x, z, far, seed):
    [m.rod((x + a, -.4, z + b), (x + a * .9, .7, z + b * .9), .06, .06, 4, WOOD2) for a in (-.6, .6) for b in (-.6, .6)]; m.lathe(x, .65, z, [(.75, 0), (1.0, .35), (1.02, 1.3), (.9, 1.5)], N(far, 14, 7), '#a88a5a'); thatch(m, x, 1.95, z, 1.45, 1.15, far, seed)
def tinhouse(m, x, z, w, d, col, low, far, roof=TIN):
    m.box(x, -1.0, z, w, 3.7, d, col); m.box(x, -1.0, z, w + .04, 1.75, d + .04, low); gable(m, x, 2.7, z, w, d, 1.25, roof, col, far, .5); F = z - d / 2; door(m, x, F, .95, 2.0, low, far, False); [window(m, x + q * w * .31, 1.0, F, .95, .95, far, CREAM, low) for q in (-1, 1)]
def hedge(m, pts, far, seed, h=1.5):
    """a live hedge of finger euphorbia, or poles where it has thinned"""
    R = np.random.default_rng(seed)
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(L / N(far, .8, 2.4)))
        for i in range(n): t = (i + .5) / n; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k = R.uniform(.75, 1.25); m.lathe(x + R.uniform(-.1, .1), -.5, z + R.uniform(-.1, .1), [(.16, 0), (.42 * k * N(far, 1, 2.4), .8), (.50 * k * N(far, 1, 2.4), 1.1 + .4 * k), (.10, .5 + h * k)], N(far, 7, 4), tint('#5f7a3a', R.uniform(.82, 1.14)))
def shamba(k):
    @thing(f'shamba{k}', 1100, .5)
    def f(far):
        m = M(90 + k)
        if k == 0: hut(m, -5.2, 6, 2.6, far, 3); hut(m, 1.0, 9.5, 2.2, far, 4, '#a86a44'); granary(m, 5.4, 5.6, far, 5); hedge(m, [(-10, 1.5), (-3.2, 0)], far, 1); hedge(m, [(0, 0), (9.5, 1)], far, 2); hedge(m, [(9.5, 1), (10.5, 12)], far, 3)
        elif k == 1: tinhouse(m, -2.5, 8, 8.5, 5.5, '#c98a5e', '#7a4a34', far); hut(m, 6.4, 7.5, 2.2, far, 6); m.lathe(-8.2, -.4, 6.5, [(1.0, 0), (1.02, 2.3), (.4, 2.6)], N(far, 14, 7), '#2f5a7a'); hedge(m, [(-10, 1.2), (-1.5, .2)], far, 4); hedge(m, [(1.6, .2), (10, 1.4)], far, 5)
        elif k == 2: tinhouse(m, 3.0, 8.5, 9.5, 6, '#7fae9a', '#3f6a5a', far, RUST); granary(m, -4.6, 6.4, far, 8); granary(m, -7.2, 8.2, far, 9); hedge(m, [(-10.5, 1), (0, .3)], far, 6); hedge(m, [(3, .3), (10.5, 1.2)], far, 7)
        else: hut(m, 0, 7.5, 3.0, far, 11, '#c08a5a'); hut(m, -6.8, 9.5, 2.3, far, 12); hut(m, 6.6, 9.0, 2.3, far, 13); hedge(m, [(-10, 2), (-2, .2)], far, 8); hedge(m, [(2, .2), (10, 2)], far, 9)
        if not far: person(m, 1.2, 3.4, 160, ('#e8702a', '#2f6fd0', '#d8427a', '#f2c230')[k], ('#2458a6', '#33373f', '#5a3a6a', '#33373f')[k], far, skirt=k % 2 == 0, skin=k)
        return m
for k_ in range(4): shamba(k_)


@thing('nyumba', 1100, .5)
def house_a(far): m = M(95); tinhouse(m, 0, 3, 8, 6, '#d8a868', '#8a4a34', far); return m
@thing('nyumba1', 1100, .5)
def house_b(far): m = M(96); tinhouse(m, 0, 3, 9, 6, '#86b0b8', '#3f6470', far, RUST); return m
@thing('nyumba2', 1100, .5)
def house_c(far): m = M(97); tinhouse(m, 0, 3, 7.4, 5.6, '#c86a4e', '#6a3228', far, TIN2); return m


@thing('mahindi', 260, 0)
def maize(far):      # a patch of ripe maize, 7 by 4.6 m
    m = M(98); R = m.R
    for j in range(4):
        for i in range(10 if not far else 5):
            x, z = -3.3 + (6.6 / (9 if not far else 4)) * i + R.uniform(-.1, .1), -1.9 + 1.25 * j + R.uniform(-.1, .1); h = R.uniform(2.1, 2.7); g = tint(('#8f9a44', '#7a8a3a', '#a89a4c')[int(R.integers(3))], R.uniform(.92, 1.08)); w = .03 if not far else .10; m.rod((x, -.4, z), (x, h, z), w, w * .6, 3, tint(g, .85))
            for q in range(5 if not far else 3):
                a = q * 2.4 + i; y = .5 + q * (.34 if not far else .55); L = .75; c, s = math.cos(a), math.sin(a); b = .065 if not far else .15; p0, p1, p2 = np.array([x, y, z]), np.array([x + c * L * .55, y + .34, z + s * L * .55]), np.array([x + c * L, y + .02, z + s * L]); n = np.array([-s, 0, c]) * b; m.quad(p0 - n * .6, p0 + n * .6, p1 + n, p1 - n, g, both=True); m.add([p1 - n, p1 + n, p2, p1 + n, p1 - n, p2], [(0, 1, 0)] * 3 + [(0, -1, 0)] * 3, rgb(tint(g, 1.08)), [0, 1, 2, 3, 4, 5])
            m.rod((x, h, z), (x, h + .28, z), .045, .005, 3, '#c8a860'); far or (q == 0 or m.lathe(x + .05, 1.0, z, [(.02, 0), (.05, .08), (.045, .26), (.01, .32)], 5, '#cdbb6a'))
    return m


def twall(name, L, h, seed, reach=420):
    @thing(name, reach, .3)
    def f(far):      # a terrace's dry wall, earth behind its top
        m = M(seed); R = np.random.default_rng(seed); m.box(0, -.9, .45, L, h + .84, .7, '#6a4a34')
        if far: m.box(0, -.9, .12, L, h + .9, .25, '#8c6c54'); return m
        m.box(0, h - .10, .16, L, .12, .52, '#8a6a52'); y = -.5      # (flat stones along its top)
        while y < h - .05:
            c = R.uniform(.22, .34); x = -L / 2 - R.uniform(0, .3)
            while x < L / 2: w = R.uniform(.32, .72); x1 = min(L / 2, x + w); x0 = max(-L / 2, x); (x1 - x0 > .08) and m.box((x0 + x1) / 2, y, .10 + R.uniform(-.05, .05), x1 - x0 - .03, c - .03, .34, tint(('#96745a', '#8c6c54')[int(R.integers(2))], R.uniform(.94, 1.06))); x += w
            y += c
        return m
twall('ukuta', 6, 1.25, 101); twall('ukuta1', 6, .95, 102)


@thing('mizinga', 500, .5)
def hives(far):      # log hives hung in a thorn tree
    m = M(103); B = '#6a5642'; n = N(far, 8, 5); m.rod((0, -.5, 0), (.25, 2.6, 0), .30, .24, n, B); T = [((.25, 2.6, 0), (-2.2, 5.0, .4)), ((.25, 2.6, 0), (2.4, 5.2, -.5)), ((.25, 2.6, 0), (.3, 5.6, 1.4)), ((-2.2, 5.0, .4), (-4.2, 5.9, .2)), ((2.4, 5.2, -.5), (4.4, 6.0, -.9)), ((.3, 5.6, 1.4), (-.5, 6.4, 3.0)), ((.3, 5.6, 1.4), (1.8, 6.3, 2.4))]; [m.rod(a, b, .17, .09, n, B) for a, b in T]
    for i, (x, y, z, s) in enumerate(((0, 6.5, .6, 3.4), (-3.4, 6.2, .3, 2.4), (3.5, 6.3, -.6, 2.6), (.6, 6.9, 2.4, 2.1))): m.lathe(x, y, z, [(s * .72, 0), (s, .22), (s * .8, .62), (.05, .95)], N(far, 12, 7), tint('#6f7a38', .92 + .06 * i)); m.lathe(x, y - .12, z, [(.05, 0), (s * .8, .13)], N(far, 12, 7), '#48522a')
    for x, y, z in ((-1.7, 3.2, .3), (1.7, 3.5, -.4), (3.3, 4.2, -.7), (-3.1, 4.3, .2)): m.lathe(x - .6, y, z, [(.02, 0), (.21, .02), (.23, .6), (.21, 1.2), (.02, 1.22)], N(far, 10, 6), '#a07a4c', axis=(1, 0, 0)); [m.rod((x + q * .35, y + .2, z), (x + q * .3, y + 1.35, z), .015, .015, 3, WOOD2) for q in (-1, 1)]
    return m


@thing('mchungaji', 220, .5)
def herdsman(far): m = M(104); person(m, 0, 0, 0, '#c8702f', '#4a3a2a', far, skin=0, hat='#8a7a54', k=1.05); m.rod((.32, 0, -.2), (.30, 1.7, -.1), .018, .016, 4, WOOD2); return m


# ---------------------------------------------------------------------------------------------------------------- market, stage, signs, look-out
for k_, (a_, b_) in enumerate((('#e8c040', '#f3efe6'), ('#c8322c', '#f3efe6'), ('#2f7ab0', '#f3efe6'), ('#2f8a5a', '#f3efe6'))): thing(f'soko{k_}', 260, .8)(stall(k_, a_, b_))
@thing('matatu', 420, .9)
def matatu_(far): return K.matatu(far)
@thing('boda', 200, .6)
def boda(far): return K.moto1(far)
@thing('bodas', 240, .8)
def bodas(far): return K.motos(far)
for q_ in ('banda', 'mound0', 'mound1', 'mound2', 'deadtree0', 'deadtree2', 'scope'): EXTRA[q_], REACH[q_], FOOT[q_] = H.EXTRA[q_], max(300, H.REACH[q_]), H.FOOT[q_]


def sign(name, big, small, w=3.2, col='#27517a'):
    @thing(name, 320, .4)
    def f(far):
        m = M(110); [m.rod((q * w * .42, -.6, 0), (q * w * .42, 2.2, 0), .07, .06, N(far, 7, 4), WOOD) for q in (-1, 1)]; m.box(0, 1.0, 0, w, 1.15, .08, col); m.box(0, 2.15, 0, w + .2, .08, .18, WOOD2)
        if not far: write(m, big, 0, 1.58, -.07, .36, WHITE, most=w * .9); write(m, small, 0, 1.16, -.07, .23, '#f2d890', most=w * .9)
        return m
sign('bao_run', 'RUNNERS', 'ON THE RED PATH', 3.2, '#2f6a4a'); sign('bao_view', 'KERIO VALLEY', 'THE LOOK-OUT', 3.4, '#6a3a2a'); sign('bao_track', 'TAMBACH TRACK', '400 M', 3.2, '#27517a'); sign('bao_soko', 'KERIO MARKET', '1,218 M', 3.2, '#a8543a'); sign('bao_maji', 'WATERFALL', 'KESSUP', 3.0, '#2f6a4a')


@thing('kiwanja', 1500, 0)
def track(far):      # Tambach's running track: red dirt with eight pale lines, grass within. y = 0 is its own surface; its straights lie along x
    m = M(120); S, R0, W = 78., 26., 8.4; n = N(far, 20, 9); base = rgb('#b4603c')
    def ringpt(r, i, tot):      # evenly by corner: straight ends exact
        P_ = []; P_ += [(-S / 2, -r), (S / 2, -r)]; P_ += [(S / 2 + r * math.sin(t), -r * math.cos(t)) for t in np.linspace(0, math.pi, n + 2)[1:-1]]; P_ += [(S / 2, r), (-S / 2, r)]; P_ += [(-S / 2 - r * math.sin(t), r * math.cos(t)) for t in np.linspace(0, math.pi, n + 2)[1:-1]]; return P_
    b = [(R0, base * .96)]; lanes = 7 if not far else 0      # (broad lines: narrow ones break into dashes at sixty metres)
    for i in range(lanes): r = R0 + .35 + (W - .7) * i / (lanes - 1); b += [(r - .12, base), (r - .11, rgb('#e8d6c0')), (r + .11, rgb('#e8d6c0')), (r + .12, base)]
    b += [(R0 + W, base * .92), (R0 + W + 1.6, rgb('#8a5a3c'))]; rings = [ringpt(r, 0, 0) for r, _ in b]; k = len(rings[0]); V, C, I = [], [], []
    for (r, c), Q in zip(b, rings): V += [(x, 0 if r <= R0 + W else -.9, z) for x, z in Q]; C += [c] * k
    for j in range(len(b) - 1):
        for i in range(k): a, d = j * k + i, j * k + (i + 1) % k; I += [a, a + k, d, d, a + k, d + k]
    A = np.array(V); t = np.cross(A[I[1]] - A[I[0]], A[I[2]] - A[I[0]]); I = I if t[1] > 0 else [q for i in range(0, len(I), 3) for q in (I[i], I[i + 2], I[i + 1])]; m.add(V, [(0, 1, 0)] * len(V), np.array(C), I)
    # the field within, mown in bands
    g = np.linspace(-S / 2 - R0, S / 2 + R0, (27 if not far else 9)); hz = lambda x: math.sqrt(max(0, R0 * R0 - max(0, abs(x) - S / 2) ** 2)) + (.9 if abs(x) > S / 2 else 0)
    for i in range(len(g) - 1): c = '#7f8f46' if i % 2 else '#8c9a4e'; p, q = hz(g[i]), hz(g[i + 1]); m.quad((g[i + 1], -.02, -q), (g[i], -.02, -p), (g[i], -.02, p), (g[i + 1], -.02, q), c)      # (it runs a little under the ring: no gap)
    [m.rod((q * (S / 2 - 6), 0, w), (q * (S / 2 - 6), 2.3, w), .06, .06, 5, WHITE) for q in (-1, 1) for w in (-3, 3)]; [m.rod((q * (S / 2 - 6), 2.3, -3), (q * (S / 2 - 6), 2.3, 3), .06, .06, 5, WHITE) for q in (-1, 1)]; return m


@thing('jukwaa', 700, .6)
def stand(far):      # five steps of concrete to sit on, a tin roof
    m = M(121); [m.box(0, -.6, .5 + .8 * i, 16, .9 + .42 * i, .82, ('#c2b8a4', '#b6ac98')[i % 2]) for i in range(5)]; [m.rod((x, 0, 4.3), (x, 5.4, 4.3), .09, .08, 6, '#2f6a4a') for x in (-7.6, -2.6, 2.6, 7.6)]; [m.rod((x, 0, -.2), (x, 4.6, -.2), .08, .07, 6, '#2f6a4a') for x in (-7.6, 7.6)]; sheet(m, (8.4, 4.5, -.9), (-8.4, 4.5, -.9), (-8.4, 5.6, 4.9), (8.4, 5.6, 4.9), '#2f7a5a', far, 18)
    for i in range(N(far, 13, 0)): j = i % 4; person(m, -7 + 1.08 * i, .38 + .8 * j, 0, ('#e8402c', '#f2c230', '#2f6fd0', '#f4f1ea', '#1f8f5a')[i % 5], '#23262e', far, sit=1, y=.32 + .42 * j - .05, skin=i)
    return m


@thing('kitazamio', 900, .3)
def lookout(far):      # the look-out: a stone terrace over the edge, a low wall round it, two benches
    m = M(122); m.box(0, -6.0, 0, 16, 6.0, 8.2, '#8a7660'); m.box(0, -.02, 0, 16, .10, 8.2, '#96836a')
    for x, z, w, d in ((0, 3.9, 16, .5), (-7.75, .6, .5, 6.6), (7.75, .6, .5, 6.6)): stonewall(m, x, .05, z, w, .84, d, far, int(abs(x) + 3)); m.box(x, .88, z, w + .12, .10, d + .12, '#d0c0a4')
    if not far: [(m.box(x, .08, 2.4, 2.2, .44, .46, '#a8967c')) for x in (-3.5, 3.5)]
    return m


@thing('pampu', 380, .7)
def pump(far):      # a hand pump on its slab, yellow cans in a row, two who fetch water, a trough
    m = M(130); m.lathe(0, -.4, 0, [(1.9, 0), (1.9, .52)], N(far, 18, 9), '#b4aa98'); m.rod((0, .1, 0), (0, 1.25, 0), .10, .09, N(far, 9, 5), '#2f6fb0'); m.box(0, 1.2, 0, .24, .26, .3, '#2f6fb0'); m.rod((0, 1.36, .1), (.0, 1.72, 1.0), .03, .03, 4, '#8f969a'); m.rod((0, .95, -.05), (0, .82, -.5), .045, .045, 5, '#2f6fb0')
    m.box(3.4, -.3, .3, 2.6, .75, .8, '#a89a84'); m.box(3.4, .40, .3, 2.3, .06, .5, '#5f8a90')
    for i in range(9): x, z = -2.6 + .42 * (i % 5) - (i // 5) * .1, -1.6 - .5 * (i // 5); m.box(x, 0, z, .26, .44, .34, ('#f0c020', '#e8b418', '#f0c020', '#2f6fd0')[i % 4]); m.rod((x, .42, z), (x, .54, z), .05, .04, 5, '#d8a010')
    person(m, .15, 1.15, 180, '#d8427a', '#5a3a6a', far, skirt=1, skin=1); person(m, -1.5, -.6, 40, '#f2c230', '#2458a6', far, skirt=1, skin=2); person(m, 1.7, -1.2, -30, '#1f8f5a', '#33373f', far, skin=0, k=.72); return m


@thing('zizi', 700, .4)
def kraal(far):      # a kraal: a ring of cut thorn and poles, trodden earth within
    m = M(131); R = np.random.default_rng(131); n = N(far, 46, 20)
    for i in range(n):
        t = i / n * 2 * math.pi
        if abs(t - 4.71) < .20: continue
        x, z = 7.4 * math.cos(t), 6.2 * math.sin(t); a = R.uniform(0, 3.1); k = R.uniform(.8, 1.2)
        for q in range(N(far, 5, 2)): b = a + q * 1.25; L = .95 * k; m.rod((x - math.cos(b) * L, -.1 + .1 * q, z - math.sin(b) * L), (x + math.cos(b) * L, .85 + .16 * q * k, z + math.sin(b) * L), .05, .02, 3, tint('#8a7356', R.uniform(.8, 1.15)))
    [m.rod((x, -.4, -6.3), (x, 1.9, -6.2), .09, .08, 5, WOOD2) for x in (-1.5, 1.5)]; return m


@thing('tanuru', 500, .5)
def kiln(far):      # a kiln of bricks as farmers build them, rows of new ones drying under grass
    m = M(132); stack = lambda x, y, z, w, h, d, s: stonewall(m, x, y, z, w, h, d, far, s, '#a8553a'); stack(0, -.3, 2.2, 5.4, 2.5, 3.6, 5); stack(0, 2.2, 2.2, 4.6, .84, 3.0, 6); m.box(0, 3.04, 2.2, 4.8, .14, 3.2, '#7a5a40'); [m.box(x, 0, .34, .62, .8, .12, '#1c1410') for x in (-1.5, 0, 1.5)]
    for j in range(3): m.box(-6.0 + 1.6 * j, -.3, .5, .55, .85, 5.2, tint('#b8694a', .94 + .06 * j)); m.box(-6.0 + 1.6 * j, .52, .5, .95, .10, 5.4, '#b89a5c')
    m.box(4.6, -.2, 0, 1.6, .7, 1.2, '#7a5a40'); person(m, 3.4, -.9, 60, '#e8702a', '#33373f', far, skin=1, hat='#c8b070'); return m


@thing('mahindi_kavu', 260, .5)
def drying(far):      # maize drying on sheets, sacks filled, a woman with a rake
    m = M(133); R = np.random.default_rng(133)
    for i, (x, z, c) in enumerate(((-2.3, .2, '#2f6fb0'), (1.9, .4, '#c89a5a'))):
        m.box(x, -.3, z, 3.8, .34, 2.6, c); m.lathe(x, .02, z, [(1.45, 0), (1.35, .10), (.7, .15), (.02, .17)], N(far, 16, 8), '#e8bc48')
    sacks(m, 4.6, .4, 3, far); person(m, -.2, 1.2, 150, '#c8322c', '#2f5a4a', far, skirt=1, skin=2, hat='#f1ece0'); m.rod((.2, 1.1, 1.0), (1.2, .1, .5), .02, .02, 4, WOOD); return m


@thing('kuni', 260, .6)
def firewood(far):      # firewood and charcoal for sale: split logs between posts, three full sacks
    m = M(134); R = np.random.default_rng(134)
    for j in range(6 if not far else 3):
        for i in range(13 if not far else 6): w = .125 if not far else .25; x = -1.7 + (.27 if not far else .58) * i + (.13 if j % 2 else 0); y = .06 + j * (.22 if not far else .44); m.rod((x, y, -.5), (x, y, .5), w, w, N(far, 7, 4), tint('#8a6242', R.uniform(.8, 1.1))); m.box(x, y - w * .6, -.505, w * 1.2, w * 1.2, .02, tint('#d0a878', R.uniform(.9, 1.06)))
    [m.rod((x, -.4, 0), (x, 1.6, 0), .06, .05, 5, WOOD2) for x in (-2.0, 2.0)]; sacks(m, 3.0, .1, 3, far); return m


@thing('maziwa', 380, .7)
def milk(far):      # where the farms leave their milk: a deck under a roof, churns, a bicycle's load
    m = M(135); m.box(0, -.5, .8, 4.4, 1.15, 2.2, '#a89a84'); [m.rod((q * 2.0, 0, z), (q * 2.0, 3.0, z), .07, .06, 5, WOOD) for q in (-1, 1) for z in (-.2, 1.8)]; sheet(m, (2.5, 2.8, -.8), (-2.5, 2.8, -.8), (-2.5, 3.3, 2.3), (2.5, 3.3, 2.3), TIN, far, 10); m.box(0, 2.35, -.24, 3.0, .5, .06, '#2f6a4a'); far or write(m, 'MAZIWA', 0, 2.5, -.28, .30, WHITE, most=2.4)
    for i in range(7): m.lathe(-1.7 + .5 * i, .65, .4 + .4 * (i % 2), [(.17, 0), (.18, .42), (.11, .54), (.12, .64), (.02, .66)], N(far, 10, 6), ('#c8ccce', '#b4babc')[i % 2])
    person(m, -2.9, -.4, 30, '#2f6fd0', '#33373f', far, skin=0, hat='#33373f'); person(m, 1.0, -.9, 170, '#e8702a', '#5a3a6a', far, skirt=1, skin=2); return m


def yard(name, seed, wall, low, roof, roof2, fence):
    @thing(name, 1100, .5)
    def f(far):      # a home in town: rooms on two sides of a yard, a fence, a tank, a banana or two, washing
        m = M(seed); tinhouse(m, -1.4, 5.2, 9.4, 4.4, wall, low, far, roof); m.box(4.6, -1.0, 1.4, 3.0, 3.3, 4.6, tint(wall, .9)); gable(m, 4.6, 2.3, 1.4, 3.0, 4.6, .8, roof2, tint(wall, .9), far, .3)
        for a, b, c, d in ((-6.4, -3.6, -1.4, -3.6), (1.0, -3.6, 6.2, -3.6), (-6.4, -3.6, -6.4, 3.0)): L = math.hypot(c - a, d - b); w, e = (L, .08) if a != c else (.08, L); m.box((a + c) / 2, -.8, (b + d) / 2, w, 2.4, e, fence)
        m.lathe(-5.2, -.4, 1.2, [(.75, 0), (.77, 1.9), (.3, 2.15)], N(far, 12, 7), '#2a2e34')
        for x, z in ((1.6, -1.6), (-4.6, -2.0)):
            m.rod((x, -.4, z), (x, 2.0, z), .13, .10, 5, '#7a7a44')
            for q in range(N(far, 7, 5)): a = q * .9 + x; c, s = math.cos(a), math.sin(a); p0, p1, p2 = np.array([x, 1.9, z]), np.array([x + c * .9, 2.9, z + s * .9]), np.array([x + c * 1.9, 2.2, z + s * 1.9]); k = np.array([-s, 0, c]) * .26; m.quad(p0 - k * .3, p0 + k * .3, p1 + k, p1 - k, '#6f8f3a', both=True); m.quad(p1 - k, p1 + k, p2 + k * .4, p2 - k * .4, '#7f9f44', both=True)
        if not far: m.rod((-3.4, 1.7, -2.2), (1.2, 1.7, -1.6), .012, .012, 3, DARK); [m.box(-2.8 + .8 * i, .95, -2.1 + .1 * i, .55, .74, .03, ('#e8402c', '#f1ece0', '#2f6fd0', '#f2c230', '#1f8f5a')[i]) for i in range(5)]
        return m
yard('ua0', 140, '#d8b888', '#8a5a40', TIN, RUST, '#8c9296'); yard('ua1', 141, '#8fb0a4', '#4a6a60', RUST, TIN2, '#7a5a44'); yard('ua2', 142, '#c87a58', '#6a3a2a', TIN2, TIN, '#a0805c')


@thing('rundo', 300, .7)
def arrows(far):      # a stand with bananas and a water tap: where the runners stop
    m = M(123); [m.rod((q * 1.5, 0, p * .8), (q * 1.5, 2.3, p * .8), .05, .05, 5, WOOD) for q in (-1, 1) for p in (-1, 1)]; sheet(m, (1.9, 2.25, -1.2), (-1.9, 2.25, -1.2), (-1.9, 2.6, 1.1), (1.9, 2.6, 1.1), TIN, far, 8); m.box(0, .75, -.5, 2.8, .07, .7, WOOD); [m.lathe(-1.1 + .3 * i, .82, -.5, [(.07, 0), (.07, .2), (.03, .28)], 6, ('#2f6fd0', '#f4f1ea')[i % 2]) for i in range(8)]; person(m, .3, .3, 0, '#1f8f5a', '#23262e', far, skin=1); return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Iten: tools/iten/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/iten'), exist_ok=True); f = P('models/iten/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things', os.path.getsize(f) // 1024, 'KB')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
