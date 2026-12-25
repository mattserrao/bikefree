#!/usr/bin/env python3
"""[mapileng treatment, 25 Dec 2026] What stands beside the road over Mã Pí Lèng, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): the old street of Đồng Văn (two floors of
ochre earth under grey yin-yang tiles, wooden galleries, stone feet), the stone market hall, low earth houses of the hamlets with maize under the eaves, narrow painted town houses, stalls, dry-stone walls, white kerb blocks for the edge of
the drop, water wheels, buffaloes, goats, black pigs, people in plain bright colours, lanterns. Lettering is a plain word; no real firm's.      python3 tools/mapileng/street_kit.py [-v]      → models/mapileng/street.json
A model's front is −z; y up; metres; a house's front wall stands on its own origin and runs back from there, its foot 3 m into the ground so that it can stand on a slope."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, face, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
EARTH = ('#c08a50', '#b57d46', '#cb9a62', '#ad7440', '#c49260', '#b98652'); LIMEW = ('#e6d9b8', '#dccba0', '#d9b978'); STONE, STONE2, STONE3 = '#8c8b85', '#77766f', '#9d9c95'; WOOD, WOOD2, WOOD3 = '#5a3d27', '#6e4c31', '#432d1e'; TILE, TILE2 = '#6a635b', '#544e48'; DARK = '#2b221c'
RED, LAMP = '#c8281e', '#f0b43c'; TIN = '#8e9496'
N = lambda far, a, b: b if far else a


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def slab(m, p, th, col, edge=None):      # a roof's plane: four corners on top (counter-clockwise from above), th thick
    p = [np.array(q, float) for q in p]; n = np.cross(p[1] - p[0], p[3] - p[0]); n /= np.linalg.norm(n); n = n if n[1] > 0 else -n; q = [a - n * th for a in p]; e = edge or tint(col, .7); up = np.cross(p[1] - p[0], p[3] - p[0])[1] > 0
    m.quad(*(p if up else p[::-1]), col); m.quad(*((q if up else q[::-1])[::-1]), tint(col, .45))
    for i in range(4): j = (i + 1) % 4; a = (p[i], q[i], q[j], p[j]); m.quad(*(a if up else a[::-1]), e)


def roof(m, x0, x1, z0, z1, y, rise, far, over=.7, side=.45, col=TILE, seed=0, ribs=True):
    """a saddle roof of grey yin-yang tiles, its ridge along x: rows of round tiles down both slopes, a ridge of upright tiles with a small lift at each end"""
    a, b = x0 - side, x1 + side; zm = (z0 + z1) / 2; k = rise / (zm - z0); e0, e1 = z0 - over, z1 + over; ye = y - over * k; top = y + rise; R = np.random.default_rng(seed + 9)
    slab(m, [(a, ye, e0), (b, ye, e0), (b, top, zm), (a, top, zm)], .12, col); slab(m, [(a, top, zm), (b, top, zm), (b, ye, e1), (a, ye, e1)], .12, col)
    if ribs:
        step = .62 if not far else 1.9; w = .15 if not far else .5
        for x in np.arange(a + step / 2, b, step):
            c = tint(col, R.uniform(.74, 1.22)); h = .075
            for (y0, q0), (y1, q1) in (((ye, e0), (top, zm)),) if far else (((ye, e0), (top, zm)), ((ye, e1), (top, zm))):
                m.quad((x - w, y0 + .01, q0), (x - w, y1 + .01, q1), (x, y1 + h, q1), (x, y0 + h, q0), tint(c, .82), both=q0 > zm); m.quad((x, y0 + h, q0), (x, y1 + h, q1), (x + w, y1 + .01, q1), (x + w, y0 + .01, q0), c, both=q0 > zm)
    m.box((a + b) / 2, top - .04, zm, b - a, .26, .22, tint(col, .8))
    if not far: [m.box(q, top + .16, zm, .5, .16, .2, tint(col, .74)) for q in (a + .25, b - .25)]


def gable(m, x, z0, z1, y, rise, col, out):      # the triangle of a side wall under a saddle roof
    zm = (z0 + z1) / 2; p = [(x, y, z0), (x, y, z1), (x, y + rise, zm)]; n = (out, 0, 0); m.add(p, [n] * 3, rgb(col), [0, 1, 2] if out < 0 else [0, 2, 1])


def walls(m, x0, x1, z0, z1, y, h, col, far, seed, foot=.9, deep=3.):
    """earth walls, each lift of the rammer its own tone, on a stone foot that goes into the ground"""
    R = np.random.default_rng(seed + 3); x, z, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; n = 1 if far else max(2, round((h - foot) / .62)); t = (h - foot) / n
    m.box(x, y - deep, z, w + .16, deep + foot * .5, d + .16, STONE2); m.box(x, y + foot * .5, z, w + .10, foot * .5, d + .10, STONE)
    for i in range(n): m.box(x, y + foot + i * t, z, w, t, d, rgb(col) * (R.uniform(.92, 1.06) if not far else 1))


def shutter(m, x, y, z, w, h, far, open_=True, col=WOOD, s=-1, lit=None):      # a window with wooden leaves; s −1 front, +1 back
    face_ = lambda a, b, c, d, q, k, g=0: m.box((a + b) / 2, c, z + s * q, b - a, d - c, .05, k, glow=g)
    face_(x - w / 2 - .09, x + w / 2 + .09, y - .09, y + h + .09, .02, tint(col, .8)); face_(x - w / 2, x + w / 2, y, y + h, .05, lit or DARK, .55 if lit else 0)
    if far: return
    if open_: [m.box(x + q * (w * .75 + .05), y, z + s * .08, w / 2, h, .05, tint(col, 1.15)) for q in (-1, 1)]
    m.box(x, y, z + s * .08, .05, h, .04, col); m.box(x, y + h * .5, z + s * .08, w, .05, .04, col)


def side_window(m, x, y, z, w, h, col=WOOD): m.box(x, y - .08, z, .08, h + .16, w + .16, tint(col, .8)); m.box(x, y, z, .14, h, w, DARK)


def ball_lamp(m, x, y, z, r, far, col=RED, glow=.32):      # a round lantern of oiled paper with a dark cap and a short tassel
    n = N(far, 9, 5); m.lathe(x, y, z, [(.30 * r, -.86 * r), (.82 * r, -.55 * r), (r, 0), (.82 * r, .55 * r), (.30 * r, .86 * r)], n, col, glow); m.lathe(x, y + .84 * r, z, [(.34 * r, 0), (.34 * r, .16 * r), (.001, .2 * r)], n, '#3a2a18')
    if not far: m.lathe(x, y - 1.0 * r, z, [(.34 * r, 0), (.34 * r, .15 * r)], n, '#3a2a18'); m.rod((x, y - 1.75 * r, z), (x, y - 1.0 * r, z), .10 * r, .04 * r, 4, '#e2a02c')


def board(m, t, x, y, z, w, h, col, ink, far): m.box(x, y, z + .04, w, h, .09, col); (not far) and write(m, t, x, y + h * .22, z - .02, h * .56, ink, most=w * .86)


GOODS = ('#d8a03a', '#c8503a', '#7a9a3c', '#e2c23c', '#b8742c', '#e07a2c', '#6a8a34', '#c0392b')


def crates(m, x0, x1, z, far, seed, y=0.):      # a low trestle with baskets of fruit, maize, greens
    R = np.random.default_rng(seed); m.box((x0 + x1) / 2, y + .55, z, x1 - x0, .06, .9, WOOD2)
    [m.box(q, y, z, .07, .55, .8, WOOD) for q in (x0 + .1, x1 - .1)]
    for x in np.arange(x0 + .35, x1 - .2, N(far, .62, 1.24)): r = N(far, .27, .5); m.lathe(x, y + .6, z + R.uniform(-.1, .1), [(r * .75, 0), (r, .2)], N(far, 8, 5), '#a9824e'); m.lathe(x, y + .78, z, [(r * .96, 0), (r * .7, .16), (.001, .24)], N(far, 8, 5), GOODS[R.integers(8)])


def maize(m, x0, x1, y, z, far, seed=0, k=1.):      # cobs hung in bundles under the eaves
    R = np.random.default_rng(seed + 70)
    for x in np.arange(x0, x1, N(far, .34, .9)): h = R.uniform(.45, .8) * k; m.lathe(x, y - h, z, [(.05, 0), (.15, .1), (N(far, .16, .4), h * .7), (.04, h)], N(far, 6, 4), tint(('#e0a42c', '#eab93c', '#d8922a')[R.integers(3)], R.uniform(.92, 1.08)))


# ---------------------------------------------------------------------------------------------------------------- the old street of Đồng Văn
SHOP = ('PHỞ', 'CÀ PHÊ', 'CHÈ SHAN', 'MẬT ONG', 'NHÀ NGHỈ', 'BÁNH CUỐN')


def pho(k):
    """a town house of the old street: 8 m wide; stone and earth below with wooden shop doors, a gallery with a railing above, tiles, lanterns"""
    W = (7.8, 8.6, 7.2, 9.2, 8.0, 8.6)[k]; col = EARTH[k] if k % 3 else LIMEW[k // 3 % 3]; D = 9.
    def f(far):
        m = M(300 + k); R = np.random.default_rng(k + 1); x0, x1 = -W / 2, W / 2; h1, h2 = 3.3, 6.1 + .25 * (k % 3); walls(m, x0, x1, 0, D, 0, h2, col, far, k)
        rise = 2.3; [gable(m, x, 0, D, h2, rise, tint(col, .97), s) for x, s in ((x0, -1), (x1, 1))]; roof(m, x0, x1, -1.5, D, h2 + .0, rise + .35, far, seed=k, over=.5)
        # below: three bays between posts, shop doors of planks, some open
        n = 3; bay = (W - .6) / n
        for i in range(n):
            c = x0 + .3 + bay * (i + .5); op = (i + k) % 3 != 0; m.box(c, .12, -.03, bay - .35, 2.55, .12, DARK if op else WOOD2)
            if op: [m.box(c + q * (bay / 2 - .38), .12, -.14, .42, 2.5, .06, tint(WOOD2, 1.1)) for q in (-1, 1)]; (not far) and crates(m, c - bay * .32, c + bay * .32, -.75, far, k * 7 + i)
            elif not far: [m.box(c + q * .42, .12, -.10, .04, 2.5, .03, WOOD3) for q in (-1.5, -.5, .5, 1.5)]
            m.box(c, 2.67, -.05, bay - .3, .14, .16, WOOD3)
        # the gallery: posts from the ground, a floor, rails, windows behind
        [m.box(x, -.6, -1.45, .20, h2 + .5, .20, WOOD3) for x in np.linspace(x0 + .15, x1 - .15, 4)]; [m.box(x, -.6, -1.45, .44, .75, .44, STONE) for x in np.linspace(x0 + .15, x1 - .15, 4)]
        m.box(0, h1 - .1, -.75, W, .16, 1.6, WOOD2); m.box(0, h1 + .98, -1.47, W, .10, .10, WOOD); m.box(0, h1 + .18, -1.47, W, .08, .08, WOOD)
        for x in np.arange(x0 + .2, x1, N(far, .26, 1.1)): m.box(x, h1 + .2, -1.47, .06, .8, .05, WOOD)
        for i in range(n): c = x0 + .3 + bay * (i + .5); (shutter(m, c, h1 + .75, 0, 1.0, 1.3, far) if i != 1 else (m.box(c, h1 + .08, -.03, 1.15, 2.1, .1, DARK), m.box(c - .75, h1 + .08, -.08, .5, 2.05, .06, WOOD2), m.box(c + .75, h1 + .08, -.08, .5, 2.05, .06, WOOD2)))
        for x in np.linspace(x0 + .15 + W / 6, x1 - .15 - W / 6, 3)[:: 1 if k % 2 else 2]: m.box(x, h1 - .5, -1.45, .02, .35, .02, DARK); ball_lamp(m, x, h1 - .78, -1.45, .27, far)
        if k % 2 == 0: maize(m, x0 + .5, x1 - .5, h2 - .1, -1.2, far, k)
        board(m, SHOP[k], 0, h1 - .02 - .55, -1.62, 2.5, .52, ('#7a1f1a', '#2f4a3a', '#6a4a24', '#8a5a1c', '#2f4a5a', '#7a1f1a')[k], '#f2e2b4', far)
        for q in (x0, x1): [side_window(m, q, y, z, .8, 1.0) for y, z in ((1.4, 4.6), (4.1, 3.0), (4.1, 6.4))]
        for c in (-W / 4, W / 4): shutter(m, c, 4.0, D, .9, 1.1, far, True, WOOD, 1)
        return m
    return f
for k in range(6): thing(f'pho{k}', 400, .2)(pho(k))


@thing('cho', 900, .2)
def cho(far):      # the old market hall: 26 m of stone pillars under a long tiled roof, open on all sides, a wing of stone at each end
    m = M(320); L, D = 26., 10.; m.box(0, -2.4, D / 2, L + 1, 2.55, D + 1, STONE2); m.box(0, .15, D / 2, L + .6, .12, D + .6, STONE3)
    for z in (.3, D / 2, D - .3):
        for x in np.linspace(-L / 2 + .5, L / 2 - .5, 8): m.box(x, .27, z, .72, .5, .72, STONE); m.lathe(x, .7, z, [(.30, 0), (.27, 2.9), (.36, 3.05)], N(far, 9, 5), STONE3)
    for z in (.3, D / 2, D - .3): m.box(0, 3.75, z, L, .3, .3, WOOD3)
    roof(m, -L / 2, L / 2, 0, D, 4.05, 3.0, far, over=1.2, side=.8, seed=3)
    for s in (-1, 1):
        x = s * (L / 2 + 3.2); walls(m, x - 3.1, x + 3.1, .4, D - .4, 0, 4.4, '#a3a29a', far, 5 + s, 1.4); gable(m, x + s * 3.1, .4, D - .4, 4.4, 2.2, '#9d9c95', s); roof(m, x - 3.1, x + 3.1, .4, D - .4, 4.4, 2.2, far, over=.8, seed=4 + s); m.lathe(x, .1, .36, [(1.0, 0), (1.0, .02)], 12, DARK, axis=(0, 0, -1)) if False else m.box(x, .1, .33, 1.8, 2.7, .1, DARK); [m.box(x + q * 2.1, 1.7, .33, .8, 1.1, .1, DARK) for q in (-1, 1)]; side_window(m, x + s * 3.1, 1.6, 3.4, .9, 1.2); side_window(m, x + s * 3.1, 1.6, 6.6, .9, 1.2)
    R = np.random.default_rng(8)
    for x in np.linspace(-L / 2 + 2.4, L / 2 - 2.4, 7): crates(m, x - 1.2, x + 1.2, 2.2 + R.uniform(-.2, .2), far, int(x * 9) + 99, .27); (not far) and crates(m, x - 1.2, x + 1.2, 6.6, far, int(x * 7) + 99, .27)
    for x in np.linspace(-L / 2 + 2.3, L / 2 - 2.3, 7): ball_lamp(m, x, 3.2, -.35, .34, far, RED if round(x) % 2 else LAMP)
    board(m, 'CHỢ ĐỒNG VĂN', 0, 4.05, -1.35, 7.4, .85, '#7a1f1a', '#f2d68a', far); return m


# ---------------------------------------------------------------------------------------------------------------- the hamlets
def nha(k):
    """a low earth house of the plateau: one floor and a loft, few openings, a deep roof of tiles or grass, maize under the eaves"""
    W = (10.5, 9., 11.5, 8.4, 10., 9.6, 8.8)[k]; col = '#8f8b7f' if k == 5 else EARTH[(k * 2 + 1) % 6]; thatch = k in (1, 4); D = 6.8
    def f(far):
        m = M(330 + k); x0, x1 = -W / 2, W / 2; h = 5.5 if k == 6 else 3.3 + .2 * (k % 3); walls(m, x0, x1, 0, D, 0, h, col, far, 20 + k, .7); rise = 2.5 if thatch else 1.9; [gable(m, x, 0, D, h, rise, tint(col, .96), s) for x, s in ((x0, -1), (x1, 1))]
        if thatch:
            c = '#8f7a4e'; a, b = x0 - .7, x1 + .7; zm = D / 2; e = 1.0; y0 = h - e * rise / zm; slab(m, [(a, y0, -e), (b, y0, -e), (b, h + rise + .1, zm), (a, h + rise + .1, zm)], .34, c, tint(c, .8)); slab(m, [(a, h + rise + .1, zm), (b, h + rise + .1, zm), (b, y0, D + e), (a, y0, D + e)], .34, c, tint(c, .8)); m.box(0, h + rise, zm, W + 1.5, .3, .7, tint(c, .85))
            if not far:
                R = np.random.default_rng(k)
                for i in range(46): x, t = R.uniform(a + .3, b - .3), R.uniform(0, .92); z = -e + (zm + e) * t; y = y0 + (h + rise + .1 - y0) * t; m.quad((x - .28, y + .02, z), (x - .22, y + .10, z + .55), (x + .22, y + .10, z + .55), (x + .28, y + .02, z), tint(c, R.uniform(.8, 1.2)), both=True)
        else: roof(m, x0, x1, 0, D, h, rise, far, over=1.0, side=.6, seed=30 + k, col=TILE if k != 3 else '#7a6a58')
        m.box(0, .1, -.03, 1.35, 2.15, .12, DARK); [m.box(q * .95, .1, -.12, .55, 2.1, .06, WOOD2) for q in (-1, 1)]; m.box(0, 2.25, -.06, 1.7, .16, .18, WOOD3); m.box(0, -.4, -.8, 2.2, .5, 1.2, STONE)
        for q in (-1, 1): shutter(m, q * W * .31, 1.15, 0, .75, .85, far)
        if k == 6:      # an upper floor with a gallery along the front
            m.box(0, 2.75, -.62, W, .14, 1.25, WOOD2); [m.box(x, -.6, -1.15, .16, 6.0, .16, WOOD) for x in np.linspace(x0 + .15, x1 - .15, 4)]; [m.box(0, y, -1.15, W - .2, .08, .08, WOOD) for y in (3.25, 3.75)]; [shutter(m, q * W * .29, 3.55, 0, .8, 1.0, far) for q in (-1, 1)]; m.box(0, 2.9, -.03, 1.0, 1.95, .1, DARK)
            if not far: [m.box(x, 2.9, -1.15, .05, .85, .05, WOOD) for x in np.arange(x0 + .5, x1 - .3, .42)]
        maize(m, x0 + .5, -1.1, h - .15, -.55, far, k); maize(m, 1.1, x1 - .5, h - .15, -.55, far, k + 9)
        for q in (x0, x1): side_window(m, q, 1.3, D * .5, .7, .8); m.box(q, h + .3, D / 2, .12, .7, .7, DARK)
        shutter(m, W * .2, 1.3, D, .7, .8, far, True, WOOD, 1); shutter(m, -W * .25, 1.3, D, .7, .8, far, True, WOOD, 1)
        if k in (0, 2): m.box(x1 + 1.6, -1.4, D * .45, 2.6, 1.45, 3.6, STONE); slab(m, [(x1 + .1, 2.2, D * .45 - 2.2), (x1 + 3.2, 1.7, D * .45 - 2.2), (x1 + 3.2, 1.7, D * .45 + 2.2), (x1 + .1, 2.2, D * .45 + 2.2)], .1, '#7d6a4a'); [m.box(x1 + 2.9, 0, D * .45 + q * 1.9, .14, 1.7, .14, WOOD) for q in (-1, 1)]
        return m
    return f
for k in range(7): thing(f'nha{k}', 560, .2)(nha(k))


PAINT = ('#8fb5a6', '#e0b866', '#d98f6a', '#a9c4c9', '#e6d9bd', '#c9d2b0')


def ong(k):
    """a narrow painted house of the new town: 5.5 m, three floors, a roll-up shop below, a balcony on each floor, a tin roof"""
    W = (5.4, 6.2, 5.0, 5.8, 6.4, 5.2)[k]; F = (3, 2, 4, 3, 3, 2)[k]; col = PAINT[k]
    def f(far):
        m = M(340 + k); D = 11.; h = 3.5 + 3.1 * (F - 1); w2 = W / 2; m.box(0, -3, D / 2, W, 3.3, D, '#9a968c'); m.box(0, .3, D / 2, W, h - .3, D, col); trim = '#f2eee2'
        m.box(0, .12, -.03, W - .9, 2.75, .1, DARK); (k % 3 == 1) and m.box(0, .12, -.08, W - .9, 2.75, .06, '#7f99a0'); m.box(0, 3.02, -.6, W + .1, .14, 1.4, ('#c8452e', '#2f6a92', '#3c7a58')[k % 3]); board(m, ('TẠP HOÁ', 'SỬA XE', 'NHÀ NGHỈ', 'CƠM PHỞ', 'HOA QUẢ', 'CÀ PHÊ')[k], 0, 3.2, -.55, W * .72, .62, '#f2ead6', '#a3271c', far)
        for i in range(1, F):
            y = 3.5 + 3.1 * (i - 1); m.box(0, y - .06, -.55, W, .16, 1.2, trim); m.box(0, y + .95, -1.08, W, .08, .08, trim); [m.box(x, y + .1, -1.08, .06, .9, .06, trim) for x in np.arange(-w2 + .1, w2, N(far, .32, 1.2))]
            m.box(-W * .2, y + .1, -.03, 1.0, 2.2, .08, WOOD2); m.box(W * .2, y + .8, -.03, 1.2, 1.4, .08, trim); m.box(W * .2, y + .86, -.05, 1.06, 1.26, .08, '#55707a')
            if not far: m.box(W * .2, y + .86, -.08, .06, 1.26, .05, trim); [m.lathe(x, y + .10, -.9, [(.13, 0), (.17, .24)], 6, '#a8573c') for x in (-w2 + .5, w2 - .5)]; [m.ball(x, y + .5, -.9, .24, '#4d7a34', 6) for x in (-w2 + .5, w2 - .5)]
            for q in (-1, 1): [side_window(m, q * w2, y + .9, z, 1.0, 1.2, '#e8e2d2') for z in (2.6, 7.4)]
            [m.box(x, y + .8, D + .02, 1.0, 1.3, .1, '#55707a') for x in (-W * .22, W * .22)]
        for q in (-1, 1): side_window(m, q * w2, 1.2, 5, 1.0, 1.2, '#e8e2d2')
        slab(m, [(-w2 - .3, h + .5, -1.2), (w2 + .3, h + .5, -1.2), (w2 + .3, h + 1.5, D + .4), (-w2 - .3, h + 1.5, D + .4)], .07, ('#9a4a34', '#7d8a90', '#9a4a34', '#4f6f86', '#a35a3a', '#7d8a90')[k]); [m.box(x, h, z, .1, .6 + z * .08, .1, '#8a8a86') for x in (-w2 + .1, w2 - .1) for z in (-.9, D - .2)]
        m.box(0, h, D / 2, W, .35, D, tint(col, .9)); m.lathe(w2 - 1.2, h + .3, D - 2, [(.55, 0), (.55, 1.3), (.2, 1.6)], N(far, 10, 6), '#c9d2d6', gloss=.4); return m
    return f
for k in range(6): thing(f'ong{k}', 460, .2)(ong(k))


# ---------------------------------------------------------------------------------------------------------------- stalls, food, fields
CLOTH = ('#d8452e', '#2f7fa8', '#e2b23c', '#3c8a5a', '#c0508a', '#e07a2c', '#f0e8d6', '#6a5aa8')


def sap(k):
    """a market stall, 3.4 m: a cloth on four poles, a trestle of fruit and greens, or bolts of plain coloured cloth, hats, pots"""
    def f(far):
        m = M(360 + k); c = CLOTH[k]; R = np.random.default_rng(k); [m.rod((x, 0, z), (x, 2.5 + .2 * (z > 1), z), .035, .035, 4, '#8a7a5a') for x in (-1.65, 1.65) for z in (0, 2.2)]
        n = N(far, 6, 2); X = np.linspace(-1.95, 1.95, n + 1); y = lambda x, z: 2.52 + .12 * z - .10 * math.sin((x + 1.95) / 3.9 * math.pi)
        for a, b in zip(X, X[1:]): j = int(np.where(X == a)[0][0]); q = c if j % 2 == 0 or k % 2 else tint('#f4eee0', 1); m.quad((a, y(a, 0) - .12, -.45), (a, y(a, 2.5), 2.5), (b, y(b, 2.5), 2.5), (b, y(b, 0) - .12, -.45), q, both=True); m.quad((a, y(a, 0) - .42, -.47), (a, y(a, 0) - .12, -.45), (b, y(b, 0) - .12, -.45), (b, y(b, 0) - .42, -.47), tint(q, .92), both=True)
        if k % 3 == 0: crates(m, -1.6, 1.6, .35, far, k + 40); crates(m, -1.6, 1.6, 1.3, far, k + 41, .3)
        elif k % 3 == 1:
            m.box(0, 0, .5, 3.2, .75, 1.0, '#7a5a3a'); [m.lathe(x, .85 + .22 * j, .15 + .3 * i, [(.11, 0), (.11, .85)], N(far, 7, 4), CLOTH[(i * 3 + j + int(x * 2)) % 8], axis=(1, 0, 0)) for x in np.arange(-1.55, 1.2, .95) for i in range(N(far, 3, 1)) for j in range(2)]
            [m.quad((x, 1.1, 2.1), (x + .62, 1.1, 2.1), (x + .62, 2.35, 2.1), (x, 2.35, 2.1), CLOTH[int(i + k) % 8], both=True) for i, x in enumerate(np.arange(-1.6, 1.4, .68))]
        else:
            m.box(0, 0, .5, 3.2, .6, .9, '#6a5a44')
            for i, x in enumerate(np.arange(-1.4, 1.5, N(far, .5, 1.0))): (m.lathe(x, .6, .5, [(.13, 0), (.22, .16), (.20, .34), (.11, .42), (.14, .46)], N(far, 9, 5), ('#7a4a34', '#4a6a5a', '#8a5a3a')[i % 3]) if k == 2 else [m.lathe(x, .62 + .1 * j, .5, [(.30, 0), (.001, .22)], N(far, 9, 5), '#e2cfa0') for j in range(3)])
        return m
    return f
for k in range(8): thing(f'sap{k}', 220, .5)(sap(k))


@thing('gian', 420, .5)
def gian(far):      # maize drying on a rack of poles, 5 m
    m = M(380); [m.rod((x, -.4, z), (x * .98, 3.1, 0), .05, .04, 5, WOOD2) for x in (-2.4, 0, 2.4) for z in (-.7, .7)]; [m.rod((-2.6, y, 0), (2.6, y, 0), .045, .045, 5, WOOD2) for y in (1.5, 2.3, 3.05)]
    [maize(m, -2.4, 2.4, y - .02, 0, far, int(y * 10), .95) for y in (1.55, 2.35, 3.1)]; return m


@thing('rom', 420, .7)
def rom(far):      # a stack of maize straw round a pole
    m = M(381); m.lathe(0, -.2, 0, [(1.25, 0), (1.5, .7), (1.3, 1.9), (.7, 2.9), (.12, 3.5)], N(far, 13, 7), '#b09a5e'); m.rod((0, 3, 0), (0, 4.1, 0), .05, .04, 4, WOOD); R = np.random.default_rng(4)
    if not far:
        for i in range(70): a, t = R.uniform(0, 6.283), R.uniform(.1, .95); r = np.interp(t, [0, .2, .55, .85, 1], [1.3, 1.52, 1.32, .72, .12]); y = 3.5 * t; x, z = math.cos(a) * r, math.sin(a) * r; s = np.array((-math.sin(a), 0, math.cos(a))) * .10; p = np.array((x, y, z)); m.quad(p - s, p + s, p + s * .6 + (math.cos(a) * .12, -.6, math.sin(a) * .12), p - s * .6 + (math.cos(a) * .12, -.6, math.sin(a) * .12), tint('#b8a268', R.uniform(.8, 1.2)), both=True)
    return m


def wall(L, h, thick, seed, top=0):
    """a dry-stone wall of broken grey limestone: every stone its own size and tone, no two rows level"""
    def f(far):
        m = M(390 + seed); R = np.random.default_rng(seed); m.box(0, -.8, 0, L, .8 + h * .8, thick * .8, '#55544e'); rows = N(far, 5, 3); y = -.1
        for j in range(rows):
            t = h / rows * R.uniform(.9, 1.15); x = -L / 2
            while x < L / 2 - .05: w = min(L / 2 - x, R.uniform(.24, .56) * (1 if not far else 2.1)); m.box(x + w / 2, y, R.uniform(-.04, .04), w * .97, t * R.uniform(.9, 1.12), thick * R.uniform(.92, 1.1), rgb(('#75746c', '#64635c', '#817f75', '#6c6a5e')[R.integers(4)]) * R.uniform(.84, 1.12), yaw=R.uniform(-.09, .09)); x += w
            y += t * .96
        return m
    return f
thing('tuong', 300, 0)(wall(4., .85, .55, 1)); thing('tuong2', 300, 0)(wall(4., 1.15, .6, 2)); thing('ke', 420, 0)(wall(4., 2.4, .9, 3))


@thing('cong', 520, .3)
def cong(far):      # a homestead's gate: two stone piers, a wooden door, a little roof of its own
    m = M(395); [m.box(q * 1.15, -1, 0, .8, 3.5, .8, STONE) for q in (-1, 1)]; [m.box(q * .4, 0, .1, .72, 2.1, .08, WOOD2) for q in (-1, 1)]; m.box(0, 2.35, 0, 2.6, .2, .3, WOOD3); roof(m, -1.7, 1.7, -.8, .8, 2.6, .75, far, over=.3, side=.25, seed=9); return m


def flags(k):
    """4 m of a town's footway: worn flagstones from the asphalt's edge to the houses, a low kerb"""
    def f(far):
        m = M(398 + k); R = np.random.default_rng(50 + k); D = 3.5; m.box(0, -.5, 0, 4.06, .56, D, '#6f6c64'); m.box(0, -.4, -D / 2 - .06, 4.06, .52, .16, '#a5a299')
        if far: m.quad((-2.03, .075, -D / 2), (-2.03, .075, D / 2), (2.03, .075, D / 2), (2.03, .075, -D / 2), '#8f8c83'); return m
        z = -D / 2
        while z < D / 2 - .1:
            w = min(D / 2 - z, R.uniform(.45, .75)); x = -2.03
            while x < 2.0: L = min(2.03 - x, R.uniform(.6, 1.3)); y = .075 + R.uniform(0, .012); m.quad((x + .015, y, z + .015), (x + .015, y, z + w - .015), (x + L - .015, y, z + w - .015), (x + L - .015, y, z + .015), rgb('#8f8c83') * R.uniform(.82, 1.14)); x += L
            z += w
        return m
    return f
for k in range(3): thing(f'le{k}', 300, 0)(flags(k))


def footing(k):
    """4 m of the cliff's foot: a gutter of stone along the road and a low wall of laid blocks behind it, .95, .65 or .40 m high"""
    H = (.95, .65, .40)[k]
    def f(far):
        m = M(420 + k); R = np.random.default_rng(70 + k); m.box(0, -.5, .08, 4.12, .60, .17, '#a09c90'); m.box(0, -.6, .36, 4.12, .53, .42, '#4a4a42'); m.box(0, -.5, 1.15, 4.12, .5 + H, 1.2, '#6b685e')
        if far: m.quad((-2.06, H + .01, .56), (-2.06, H + .01, 1.75), (2.06, H + .01, 1.75), (2.06, H + .01, .56), '#7b8052'); return m
        n = (3, 2, 1)[k]; h = H / n
        for j in range(n):
            x = -2.06
            while x < 2.0: L = min(2.06 - x, R.uniform(.38, .85)); m.box(x + L / 2, j * h + .01, .53, L - .035, h - .035, R.uniform(.10, .18), rgb('#8b877b') * R.uniform(.80, 1.16)); x += L
        x = -2.06
        while x < 2.0: L = min(2.06 - x, R.uniform(.5, .9)); m.box(x + L / 2, H - .01, .70, L - .03, .09, .46, rgb('#9a968a') * R.uniform(.86, 1.12)); x += L
        for _ in range(9): x, z = R.uniform(-1.9, 1.9), R.uniform(.98, 1.6); s = R.uniform(.10, .24); m.lathe(x, H - .02, z, [(s, 0), (s * .8, s * .7), (.001, s)], 6, tint('#5d7334', R.uniform(.75, 1.2)))
        return m
    return f
for k in range(3): thing(f'ran{k}', 300, 0)(footing(k))


@thing('loi', 280, 0)
def lane(far):      # 4 m of a village lane: worn concrete with joints, 2.6 m wide
    m = M(424); m.box(0, -.7, 0, 4.25, .72, 2.6, '#8d887c')
    if not far: R = np.random.default_rng(9); [m.quad((x + .02, .035, z), (x + .02, .035, z + 1.28), (x + 2.09, .035, z + 1.28), (x + 2.09, .035, z), rgb('#99948a') * R.uniform(.88, 1.08)) for x in (-2.12, 0) for z in (-1.29, .01)]
    return m


@thing('co', 420, .2)
def flagpole(far):      # a plain pennant on a pole of bamboo
    m = M(425); m.rod((0, -.6, 0), (0, 4.6, 0), .045, .03, N(far, 6, 4), '#c9b070'); n = N(far, 5, 2)
    for i in range(n):
        a, b = i / n, (i + 1) / n; z = lambda u: .16 * math.sin(u * 5.2); m.quad((.03 + 1.5 * a, 4.5 - .30 * a, z(a)), (.03 + 1.5 * a, 3.55 + .30 * a, z(a)), (.03 + 1.5 * b, 3.55 + .30 * b, z(b)), (.03 + 1.5 * b, 4.5 - .30 * b, z(b)), '#cf3b28' if a < .7 else '#e8b53a', both=True)
    return m


@thing('leo', 420, 0)
def climber(far):      # a flowering climber over a house's blind end wall, 9 by 7.5 m, thickest at one side
    m = M(426); R = np.random.default_rng(15); n = N(far, 520, 120)
    for i in range(n):
        x = -4.4 + 8.8 * R.random() ** 1.35; top = 7.4 - 3.6 * ((x + 4.4) / 8.8) ** .8 + .7 * math.sin(x * 2.1); y = R.random() ** .8 * top; s = R.uniform(.16, .34) * (1 if not far else 2.0); z = -.10 - R.uniform(0, .30); a = R.uniform(0, 6.28); c, q = math.cos(a) * s, math.sin(a) * s; col = rgb('#c23a7a') * R.uniform(.8, 1.25) if R.random() < .34 else rgb('#46642a') * R.uniform(.65, 1.3)
        m.quad((x - c, y - q, z + .05), (x + q, y - c, z - .05), (x + c, y + q, z - .02), (x - q, y + c, z + .06), col, both=True)
    m.rod((-3.9, -.4, -.1), (-3.6, 3.4, -.12), .09, .05, 5, '#6a5236'); return m


@thing('khoi', 260, 0)
def khoi(far):      # a kerb block on the edge of the drop: whitewashed stone, 1.7 m long, a red band
    m = M(396); m.box(0, -.7, 0, 1.7, 1.28, .42, '#d9d6cc'); m.box(0, .58, 0, 1.6, .06, .36, '#e6e3da'); m.box(0, .22, 0, 1.72, .16, .44, '#b8402e'); return m


@thing('coc', 170, 0)
def coc(far): m = M(397); m.box(0, -.4, 0, .16, 1.3, .16, '#e2dfd6'); m.box(0, .66, 0, .17, .18, .17, '#b8402e'); return m


# ---------------------------------------------------------------------------------------------------------------- water
@thing('guong', 700, 0)
def wheel(far):      # a bamboo water wheel 7 m across, hub on its origin, facing −z: two rims, spokes that cross, scoops
    m = M(400); n = N(far, 20, 10); R_ = 3.5; B = '#cdb272'
    for z in (-.45, .45):
        for i in range(n): a, b = i / n * 6.28318, (i + 1) / n * 6.28318; [m.rod((math.cos(a) * r, math.sin(a) * r, z), (math.cos(b) * r, math.sin(b) * r, z), .055, .055, N(far, 4, 3), B) for r in (R_, 2.75)]; m.rod((math.cos(a) * .15, math.sin(a) * .15, z * .6), (math.cos(a + .10) * R_, math.sin(a + .10) * R_, z), .035, .03, 3, tint(B, .85))
    for i in range(n): a = i / n * 6.28318; c, s = math.cos(a), math.sin(a); p = lambda r, z, o=0: (c * r - s * o, s * r + c * o, z); m.quad(p(2.95, -.5), p(3.75, -.5), p(3.75, .5), p(2.95, .5), tint(B, 1.12), both=True); m.rod(p(3.5, -.62, .1), p(3.5, .62, .3), .10, .10, N(far, 5, 3), '#7d8a4a')
    m.rod((0, 0, -1), (0, 0, 1), .16, .16, 7, WOOD); return m


@thing('gia', 700, 0)
def frame(far):      # what carries the wheel (hub 3.6 m up) and the trough that takes its water away
    m = M(401)
    for z in (-1.05, 1.05): [m.rod((q * 1.7, -2, z), (0, 3.7, z), .10, .08, 5, WOOD2) for q in (-1, 1)]; m.rod((-1.0, 1.4, z), (1.0, 1.4, z), .06, .06, 4, WOOD2)
    m.box(6.2, 6.0, 1.15, 12.5, .06, .4, '#a08a5a'); [m.box(6.2, 6.0, 1.15 + q * .2, 12.5, .25, .05, '#8c774a') for q in (-1, 1)]; m.box(6.2, 6.14, 1.15, 12.4, .03, .34, '#8fb8b4', gloss=.8); [m.rod((x, -1.5, 1.15 + q * .5), (x, 6.0, 1.15), .07, .06, 4, WOOD2) for x in (2.6, 7, 12) for q in (-1, 1)]; return m


def thuyen(k):      # a long river boat of painted steel with a flat canopy, 16 m (larger than life: it is seen from half a kilometre above)
    def f(far):
        m = M(405 + k); C = ('#2f7a9a', '#c8452e', '#e8e2d2')[k]; X = np.linspace(-8, 8, 9); w = lambda x: 1.7 * (1 - abs(x / 8.4) ** 3.2); y = lambda x: .55 + .9 * abs(x / 8) ** 3
        for a, b in zip(X, X[1:]):
            for q in (-1, 1): p = [(a, -.5, q * w(a) * .6), (b, -.5, q * w(b) * .6), (b, y(b), q * w(b)), (a, y(a), q * w(a))]; m.quad(*p, C, both=True)
            m.quad((a, .15, -w(a) * .9), (a, .15, w(a) * .9), (b, .15, w(b) * .9), (b, .15, -w(b) * .9), '#8a6a44', both=True)
        [m.rod((x, .3, q * 1.4), (x, 2.5, q * 1.4), .05, .05, 4, '#e8e2d2') for x in (-4.5, 0, 4.5) for q in (-1, 1)]; m.box(0, 2.5, 0, 10.4, .10, 3.3, ('#f2efe6', '#e2b23c', '#c8452e')[k]); [m.box(x, .15, q * .9, .5, .5, .45, ('#d8a03a', '#c8452e', '#f0ece0')[int(x) % 3]) for x in range(-4, 5, 2) for q in (-1, 1)]; [m.ball(x, 1.25, q * .9, .2, '#c89a70', 5) for x in range(-4, 5, 2) for q in (-1, 1)]; [m.lathe(x, .6, q * .9, [(.24, 0), (.20, .5)], 5, CLOTH[(x + q) % 8]) for x in range(-4, 5, 2) for q in (-1, 1)]; return m
    return f
for k in range(3): thing(f'thuyen{k}', 5000, 0)(thuyen(k))


# ---------------------------------------------------------------------------------------------------------------- animals and people
def limb(m, a, b, r0, r1, col, far): m.rod(a, b, r0, r1, N(far, 6, 4), col)


def beast(m, x, z, yaw, L, H, col, far, horns=False, head=0., belly=None, lie=False):
    """a four-legged animal: L nose to tail, H to the back"""
    c, s = math.cos(yaw), math.sin(yaw); W = lambda a, b, d: (x + a * c + d * s, b, z - a * s + d * c); r = H * .24; y = H * .74 if not lie else r * .95; n = N(far, 9, 5)
    m.rod(W(-L * .30, y, 0), W(L * .22, y + H * .02, 0), r * .94, r, n, col); m.ball(*W(-L * .30, y, 0), r * .95, col, n); m.ball(*W(L * .22, y + H * .02, 0), r * 1.02, col, n)
    if not lie: [(limb(m, W(a, y, q * r * .55), W(a + .02, H * .34, q * r * .6), r * .42, r * .25, col, far), limb(m, W(a + .02, H * .34, q * r * .6), W(a, 0, q * r * .6), r * .22, r * .20, tint(col, .8), far)) for a in (-L * .30, L * .20) for q in (-1, 1)]
    hx, hy = L * .47, y + H * (.16 - .52 * head) if not lie else y + H * .2; limb(m, W(L * .24, y + r * .3, 0), W(hx - .03 * L, hy + .02, 0), r * .72, r * .46, col, far); limb(m, W(hx - .04 * L, hy + r * .12, 0), W(hx + L * .12, hy - H * .08, 0), r * .50, r * .30, tint(col, .95), far); m.ball(*W(hx + L * .12, hy - H * .08, 0), r * .30, tint(col, .7), n)
    [m.quad(W(hx - .02 * L, hy + r * .4, q * r * .3), W(hx - .05 * L, hy + r * .35, q * r * 1.1), W(hx - .02 * L, hy + r * .1, q * r * 1.1), W(hx, hy + r * .2, q * r * .3), tint(col, .85), both=True) for q in (-1, 1)]; limb(m, W(-L * .36, y + r * .5, 0), W(-L * .42, y - H * .3, 0), .03 * H, .015 * H, tint(col, .7), far)
    if horns: [(limb(m, W(hx - .02 * L, hy + r * .5, q * r * .3), W(hx - .09 * L, hy + r * .75, q * r * 1.35), r * .16, r * .12, '#4a4640', far), limb(m, W(hx - .09 * L, hy + r * .75, q * r * 1.35), W(hx - .17 * L, hy + r * 1.2, q * r * 1.1), r * .12, .01, '#4a4640', far)) for q in (-1, 1)]


def hat(m, x, y, z, far, r=.29): m.lathe(x, y, z, [(r, 0), (r * .5, .10), (.001, .19)], N(far, 12, 6), '#e6d3a2')


def nguoi(m, x, z, yaw, far, coat, skirt, y=0., k=1., head='hat', load=None, arm=0., sit=False):
    """someone at market or on the road: a short plain jacket, a wide pleated skirt or dark trousers, a straw hat or a bright scarf, perhaps a basket on the back"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = N(far, 8, 5); L = '#2c2a30'; dy = -.42 if sit else 0
    def cone(a, b, r0, r1, col, g=0): m.rod(w(*a), w(*b), r0 * k, r1 * k, n, col)
    if sit: cone((-.1, .44, 0), (-.12, .42, -.42), .09, .08, skirt or L); cone((.1, .44, 0), (.12, .42, -.42), .09, .08, skirt or L); cone((-.12, .42, -.42), (-.12, 0, -.45), .06, .055, L); cone((.12, .42, -.42), (.12, 0, -.45), .06, .055, L); m.box(*w(0, 0, .02), .32 * k, .38 * k, .32 * k, '#3a7ab0', yaw)
    else:
        for q in (-1, 1): cone((q * .10, 0, .04 * q), (q * .09, .62, 0), .06, .09, L); m.box(*w(q * .10, 0, -.05), .10 * k, .07 * k, .25 * k, '#2f2a26', yaw)
        if skirt: cone((0, .42, 0), (0, .95, 0), .33, .17, skirt); cone((0, .40, 0), (0, .47, 0), .335, .325, tint(skirt, 1.25))
        else: cone((0, .60, 0), (0, .98, 0), .17, .17, L)
    cone((0, .92 + dy, 0), (0, 1.40 + dy, 0), .175, .20, coat); cone((0, 1.40 + dy, 0), (0, 1.49 + dy, 0), .20, .07, coat); cone((0, .92 + dy, 0), (0, .99 + dy, 0), .19, .19, tint(coat, .7))
    for q in (-1, 1): u = arm if q > 0 else arm * .2; cone((q * .22, 1.38 + dy, 0), (q * (.30 + .1 * u), 1.12 + .34 * u + dy, -.06), .062, .055, coat); cone((q * (.30 + .1 * u), 1.12 + .34 * u + dy, -.06), (q * (.26 + .12 * u), .92 + .82 * u + dy, -.16), .05, .04, '#c99a72')
    m.ball(*w(0, 1.61 + dy, 0), .115 * k, '#c99a72', n, sy=1.14); m.lathe(*w(0, 1.63 + dy, .01), [(.124 * k, 0), (.11 * k, .08 * k), (.001, .12 * k)], n, '#1f1a18')
    if head == 'hat': hat(m, *w(0, 1.69 + dy, 0), far, .29 * k)
    elif head: m.lathe(*w(0, 1.63 + dy, .01), [(.135 * k, 0), (.15 * k, .07 * k), (.10 * k, .15 * k), (.001, .17 * k)], n, head)
    if load: m.lathe(*w(0, .98 + dy, .28), [(.13 * k, 0), (.24 * k, .55 * k)], n, '#a9824e'); m.lathe(*w(0, 1.50 + dy, .28), [(.23 * k, 0), (.17 * k, .16 * k), (.001, .24 * k)], n, load)


FOLK = [('#2f6fa8', '#c8508a', 'hat', '#6a8a34'), ('#c8402e', '#2f3a6a', '#e2a02c', None), ('#2f8a6a', '#d8652c', 'hat', None), ('#3a3a48', None, 'hat', '#d8a03a'), ('#c0508a', '#3c8a5a', '#2f7fa8', '#7a9a3c'), ('#e2b23c', '#6a3a8a', 'hat', None), ('#4a5a6a', None, '#3a3a40', None), ('#6a4aa0', '#c8402e', '#e0508a', '#b8742c'), ('#f0ece0', '#2f6fa8', 'hat', '#e07a2c'), ('#7a4a2a', None, 'hat', None)]
for k, (a, b, h, l) in enumerate(FOLK): thing(f'nguoi{k}', 230, .7)(lambda far, a=a, b=b, h=h, l=l, k=k: (lambda m: (nguoi(m, 0, 0, 0, far, a, b, head=h, load=l, arm=.9 if k in (2, 6) else 0), m)[1])(M(420 + k)))


@thing('ngoi', 200, .6)
def sitting(far):      # four at a low table with bowls, on blue stools
    m = M(430); m.box(0, .36, 0, .9, .05, .9, '#c8452e'); [m.box(x, 0, z, .06, .36, .06, '#a33a28') for x in (-.38, .38) for z in (-.38, .38)]; [m.lathe(x, .41, z, [(.06, 0), (.11, .07)], N(far, 8, 5), '#f0ece0') for x, z in ((-.2, -.25), (.25, -.1), (-.1, .25), (.2, .3))]
    for i, (x, z, y) in enumerate(((0, -.95, math.pi), (.95, 0, math.pi / 2), (0, .95, 0), (-.95, 0, -math.pi / 2))): a, b, h, _ = FOLK[(i * 3 + 1) % 10]; nguoi(m, x, z, y, far, a, b, head=h, sit=True)
    return m


@thing('trau', 420, .7)
def sleeper(far):      # a man asleep on the back of a grazing water buffalo, his hat over his face
    m = M(431); beast(m, 0, 0, 0, 2.9, 1.55, '#4c4844', far, True, .7); y = 1.52; [m.rod((-.75, y + .1, q * .13), (-.15, y + .16, q * .10), .07, .09, 6, '#3a4048') for q in (-1, 1)]; [m.rod((-.75, y + .1, q * .14), (-1.05, y - .25, q * .38), .06, .05, 5, '#c99a72') for q in (-1, 1)]; m.rod((-.2, y + .16, 0), (.42, y + .20, 0), .19, .20, N(far, 8, 5), '#2f6fa8'); m.ball(.66, y + .26, 0, .13, '#c99a72', 7); m.lathe(.66, y + .30, 0, [(.30, 0), (.001, .2)], N(far, 12, 6), '#e6d3a2'); [m.rod((.35, y + .2, q * .22), (.1, y - .25, q * .42), .05, .045, 5, '#2f6fa8') for q in (-1, 1)]; return m
thing('trau1', 420, .7)(lambda far: (lambda m: (beast(m, 0, 0, .2, 2.8, 1.5, '#5a544e', far, True, 1.), m)[1])(M(432)))
thing('trau2', 420, .7)(lambda far: (lambda m: (beast(m, 0, 0, -.1, 2.7, 1.45, '#4a4642', far, True, .1), m)[1])(M(433)))
thing('nghe', 300, .7)(lambda far: (lambda m: (beast(m, 0, 0, 0, 1.6, .95, '#8a7462', far, False, .2), m)[1])(M(434)))
for k, (c, h) in enumerate((('#e6e0d2', 0), ('#3a332e', .1), ('#8a6a4a', .9), ('#d8cdb8', .8))): thing(f'de{k}', 330, .6)(lambda far, c=c, h=h, k=k: (lambda m: (beast(m, 0, 0, .3 * k, 1.25, .80, c, far, True, h), m)[1])(M(436 + k)))
thing('lon', 200, .7)(lambda far: (lambda m: ([beast(m, x, z, y, 1.05, .56, c, far, False, .8) for x, z, y, c in ((0, 0, 0, '#2c2826'), (1.0, .7, 2.2, '#332d2a'), (-.8, .9, 4.0, '#2c2826'))], m)[1])(M(441)))


@thing('ga', 130, .6)
def hens(far):
    m = M(442); R = np.random.default_rng(3)
    for i in range(6): x, z = R.uniform(-1.6, 1.6), R.uniform(-1, 1); c = ('#a3522c', '#2f2a26', '#e8e2d2')[i % 3]; m.ball(x, .24, z, .15, c, N(far, 7, 4), sy=.9); m.rod((x + .1, .3, z), (x + .2, .47, z), .06, .04, 5, c); m.ball(x + .21, .48, z, .05, '#c8321e', 5); m.rod((x - .12, .28, z), (x - .28, .46, z), .06, .02, 4, tint(c, .7)); m.rod((x, 0, z), (x, .14, z), .015, .015, 3, '#d8a03a')
    return m


# ---------------------------------------------------------------------------------------------------------------- the edge of the gorge
@thing('dai', 520, 0)
def deck(far):      # a tea house's deck over the drop: 9 m of planks on trunks, a railing of bamboo, parasols, stools
    m = M(450); m.box(0, -.12, -2.6, 9, .12, 5.2, '#8a6a44'); [m.box(x, -.01, -2.6, .03, .02, 5.2, '#5a4028') for x in np.arange(-4.4, 4.5, N(far, .4, 1.6))]; [m.rod((x, -5, z + 1.0), (x, -.1, z), .13, .11, 6, WOOD2) for x in (-4.2, 0, 4.2) for z in (-5, -2.6)]
    for a, b in (((-4.5, -5.2), (4.5, -5.2)), ((-4.5, -5.2), (-4.5, -.4)), ((4.5, -5.2), (4.5, -.4))): [m.rod((a[0], y, a[1]), (b[0], y, b[1]), .035, .035, 4, '#b89a5a') for y in (.45, .95)]; [m.rod((a[0] + (b[0] - a[0]) * t, 0, a[1] + (b[1] - a[1]) * t), (a[0] + (b[0] - a[0]) * t, 1.0, a[1] + (b[1] - a[1]) * t), .04, .04, 4, '#a08a5a') for t in np.linspace(0, 1, 6)]
    for x, c in ((-2.6, '#c8452e'), (2.4, '#e2b23c')): m.rod((x, 0, -2.8), (x, 2.5, -2.8), .035, .035, 5, '#e8e2d2'); m.lathe(x, 2.1, -2.8, [(1.5, 0), (.8, .32), (.001, .5)], N(far, 10, 6), c); m.lathe(x, 2.09, -2.8, [(1.5, 0), (.001, .42)], N(far, 10, 6), tint(c, .6)); m.box(x, .42, -2.8, .8, .05, .8, '#8a5a34'); m.box(x, 0, -2.8, .1, .42, .1, WOOD); [m.lathe(x + p, 0, -2.8 + q, [(.17, 0), (.15, .38), (.001, .39)], 6, '#3a7ab0') for p, q in ((.8, 0), (-.8, 0), (0, .8), (0, -.8))]
    return m


@thing('quan', 700, .2)
def tea_house(far):      # a tea house of bamboo and wood, open to the road and to the gorge, 9 by 5 m
    m = M(451); [m.box(x, -3, z, .2, 6.0, .2, WOOD2) for x in (-4.3, -1.45, 1.45, 4.3) for z in (.2, 4.8)]; m.box(0, -.25, 2.5, 9, .3, 5.2, '#7a5a3a'); m.box(0, 0, 4.9, 9, 1.0, .08, '#b89a5a'); m.box(-4.4, 0, 2.5, .08, 2.6, 4.7, '#a98a50'); m.box(4.4, 0, 2.5, .08, 1.0, 4.7, '#b89a5a'); roof(m, -4.5, 4.5, 0, 5, 2.95, 1.7, far, over=1.0, side=.6, col='#8f7a4e', ribs=True, seed=12); m.box(-2.6, 0, 3.9, 3, 1.05, .6, '#6a4a30'); [m.box(x, 1.05, 3.9, .2, .3, .2, c) for x, c in ((-3.6, '#3c7a58'), (-3.1, '#c8452e'), (-2.5, '#e2b23c'), (-1.8, '#2f6a92'))]; [ball_lamp(m, x, 2.4, -.7, .28, far, c) for x, c in ((-3, RED), (0, LAMP), (3, RED))]; board(m, 'CÀ PHÊ · TRÀ', 0, 3.0, -1.1, 3.6, .6, '#5a3d27', '#f2e2b4', far); return m


@thing('khoan', 1400, .4)
def drill(far):      # the road builders' stone: a hammer and a long drill, twice a man's height, crossed on a rough block of the cliff
    m = M(452); m.box(0, -1.5, 0, 6.4, 2.3, 4.6, STONE2); m.box(0, .8, 0, 5.2, .5, 3.6, STONE); m.box(0, 1.3, .2, 3.8, 2.1, 1.8, STONE3); board(m, '1959 – 1965', 0, 1.75, -.78, 2.9, .75, '#5a5a56', '#f0ece0', far); S_ = '#6e7478'
    m.rod((-2.3, 1.6, -.2), (2.5, 9.6, .25), .19, .19, 8, S_); m.rod((2.5, 9.6, .25), (2.85, 10.2, .28), .19, .05, 8, tint(S_, 1.2)); m.rod((2.2, 1.6, .5), (-2.1, 8.6, .1), .15, .13, 8, WOOD2); u = np.array((-.523, .852, -.05)); c = np.array((-2.1, 8.6, .1)); v = np.array((.852, .523, 0)); w = np.array((0, 0, 1.)); h = [c + v * (a * 1.35) + u * (b * .5) + w * (d * .5) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): m.quad(*[h[i] for i in q], '#565c60', gloss=.25, both=True)
    return m


@thing('day', 420, 0)
def garland(far):      # lanterns on a line over the street, 13 m from wall to wall; the line's ends on its origin's height
    m = M(453); X = np.linspace(-6.5, 6.5, 10); y = lambda x: -.9 * (1 - (x / 6.5) ** 2); [m.rod((a, y(a), 0), (b, y(b), 0), .015, .015, 3, '#2a2420') for a, b in zip(X, X[1:])]; [ball_lamp(m, x, y(x) - .42, 0, .32, far, (RED, LAMP, '#e0662c')[i % 3]) for i, x in enumerate(np.linspace(-5.4, 5.4, 8))]; return m


@thing('congcho', 1200, .2)
def market_gate(far):      # the way into Mèo Vạc's market: four posts, three small roofs of tiles, a board, lanterns
    m = M(454); [m.box(x, -1, 0, .5, 6.2 if abs(x) < 4 else 4.7, .5, '#8a2a20') for x in (-6.4, -3.2, 3.2, 6.4)]; [m.box(x, -.9, 0, .9, 1.3, .9, STONE) for x in (-6.4, -3.2, 3.2, 6.4)]; m.box(0, 5.0, 0, 7.2, .4, .5, '#8a2a20'); [m.box(q * 4.8, 3.5, 0, 3.6, .3, .4, '#8a2a20') for q in (-1, 1)]
    roof(m, -3.9, 3.9, -.9, .9, 5.7, 1.1, far, over=.5, side=.3, seed=5); [roof(m, q * 4.9 - 2.1, q * 4.9 + 2.1, -.8, .8, 4.0, .9, far, over=.4, side=.2, seed=6 + q) for q in (-1, 1)]; [board(m, 'CHỢ MÈO VẠC', 0, 4.95, z, 5.6, .8, '#f0d68a', '#8a2a20', far) for z in (-.35,)]; [ball_lamp(m, x, 4.0, -.1, .42, far, c) for x, c in ((-2.2, RED), (0, LAMP), (2.2, RED))]; [ball_lamp(m, x, 2.9, -.1, .36, far, RED) for x in (-4.8, 4.8)]; return m


@thing('sapden', 420, .5)
def lantern_stall(far):      # a stall hung all over with lanterns of every plain colour
    m = M(455); [m.rod((x, 0, z), (x, 3.0, z), .05, .05, 5, WOOD2) for x in (-2.2, 0, 2.2) for z in (0, 1.6)]; [m.rod((-2.4, y, z), (2.4, y, z), .035, .035, 4, WOOD) for y in (1.8, 3.0) for z in (0, 1.6)]; C = (RED, LAMP, '#3c9a6a', '#e0662c', '#3a86c0', '#d0508a'); R = np.random.default_rng(6)
    [ball_lamp(m, x, y - .4, z, R.uniform(.24, .34), far, C[R.integers(6)], .45) for y in (1.8, 3.0) for z in ((0, 1.6) if not far else (0,)) for x in np.arange(-2.0, 2.1, N(far, .68, 1.1))]; slab(m, [(-2.6, 3.1, -.5), (2.6, 3.1, -.5), (2.6, 3.4, 2.2), (-2.6, 3.4, 2.2)], .05, '#8a2a20'); return m


@thing('nong', 200, .4)
def trays(far):      # buckwheat and chillies drying on round trays
    m = M(456); [(m.lathe(x, .05, z, [(.75, 0), (.8, .1)], N(far, 14, 8), '#b8955a'), m.lathe(x, .10, z, [(.72, 0), (.001, .05)], N(far, 14, 8), c)) for x, z, c in ((-1.7, 0, '#c0321e'), (0, .3, '#e0a83c'), (1.7, -.1, '#7a4a3a'))]; return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Mã Pí Lèng: tools/mapileng/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/mapileng'), exist_ok=True); f = P('models/mapileng/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
