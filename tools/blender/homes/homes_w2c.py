"""The Hajar mountains' houses (Ras Al Khaimah): low farmhouses of wadi stone and of rendered block, a walled court, a sitting room at the gate, garden walls, sheds. [new regions 2, 22 Dec 2026]
    python3 tools/blender/homes/homes_w2c.py      → models/homes/homes-hj.json
From general knowledge of how these places are built, not from a survey. Plain walls: no patterns."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
from homes_new import dark
from homes_new3 import fieldwall
n3 = lambda m, a, b, c: (a, b, c)[m.l]
WADI = ('#9c9284', '#ab9e88', '#8c8274', '#b8ab94', '#a08c74')
region('hj', 'hajar', native=['jebeljais'], walls=['#e8dfcc', '#d9c8a8', '#efe8da', '#cdb898', '#e2d2b8', '#d8d2c4'], trims=[['#6a4a30', '#a89c88'], ['#3f6a68', '#a89c88'], ['#8a5a3a', '#a89c88'], ['#4a5a68', '#a89c88'], ['#e6e0d2', '#a89c88']], farm=['hj_nakhl'], wear=.12, under={'color': '#a89a84', 'surface': 8})
BLK = dict(wall='plaster', roof_='flat', ws='grille', sur='#e4dccb', trim='#e6e0d2', tp=0, door='board', dc=W_, base=.3, bk='#a89c88', par=.7, ww=.95, wh=1.2)
STN = dict(wall='rubble', roof_='flat', ws='deep', sur='#b3a68e', trim='#6a5038', tp=0, door='board', dc=W_, base=0, par=.28, ww=.55, wh=.7, side_win=0, back_win=0)
def nm(f, n): f.__name__ = n; return f
def model(k, n, cls, W, D, H, fl=1, **o): return lambda f: kit(k, W, D, H, fl, cls, **o)(nm(f, f'{k}_{n}'))
def off(m, dx, dy=0): return moved(m, lambda q: (q[0] + dx, q[1] + dy, q[2]), lambda n: n)
def tank_(m, x, y, z, r=.62):
    n = n3(m, 14, 8, 6); m.box(x - .7, x + .7, y - .7, y + .7, z, z + .25, '#b0a694', GR); m.bar((x, y, z + .25), (x, y, z + 1.45), r, '#ece6d8', n, gloss=.2); m.bar((x, y, z + 1.45), (x, y, z + 1.68), r * .95, '#ece6d8', n, r * .35)
def dish(m, x, y, z): m.l < 2 and (m.bar((x, y, z), (x, y, z + .8), .04, '#8a8f90', 5), m.bar((x, y + .05, z + .9), (x, y + .16, z + 1.0), .12, '#e4e4de', n3(m, 12, 7, 5), .45))
def beams(m, W, y, z, n): m.l < 2 and [m.bar((-W / 2 + W * (i + .5) / n, y - .3, z), (-W / 2 + W * (i + .5) / n, y + .28, z), .07, '#7a5c40', n3(m, 7, 5, 4), mat=WD) for i in range(n)]
def porch(m, W, d, z, y=0, posts=3, col='#e4dccb'):
    m.box(-W / 2, W / 2, y, y + d, z, z + .2, '#d8cfbc', GR); [m.box(x - .14, x + .14, y + d - .34, y + d - .06, 0, z, col, PL, paint=1) for x in [-W / 2 + .2 + (W - .4) * i / (posts - 1) for i in range(posts)]]; m.box(-W / 2, W / 2, y, y + d, -.4, .16, '#b8ac98', GR, skip='u')
def court(m, W, d, h, gate=2.6, y=0, kind='plaster'):
    c, mat, paint, _ = KIND[kind]; t = .1
    for s in (-1, 1): m.box(s * W / 2 - t, s * W / 2 + t, y, y + d, -.6, h, c, mat, paint=paint, skip='u'); a, b = sorted((s * gate / 2, s * W / 2)); m.box(a, b, y + d - t, y + d + t, -.6, h, c, mat, paint=paint, skip='u'); m.box(s * gate / 2 - .2, s * gate / 2 + .2, y + d - .22, y + d + .22, -.4, h + .45, c, mat, paint=paint); m.l < 2 and m.box(a, b, y + d - .14, y + d + .14, h, h + .08, '#d8cfbc', GR)
    m.box(-gate / 2 + .2, gate / 2 - .2, y + d - .05, y + d + .05, .08, h + .1, W_, IR, paint=2); m.l < 2 and [m.box(x - .03, x + .03, y + d + .05, y + d + .08, .1, h + .08, dark('#8a8f90', .9), IR) for x in (-gate / 4, 0, gate / 4)]

@model('hj', 'bayt', 'house', 13, 10, 4.6)
def _(m):
    """a rendered block house: one floor, a shaded front, the water tank and dish on its roof"""
    with off(m, 0, -2.4): house(m, 13, 7.6, H=3.5, win_=4, side_win=1, back_win=2, **BLK); porch(m, 8, 2.3, 2.85, 0, 4)
    tank_(m, 4.4, -7, 3.55); dish(m, -4.2, -5, 3.55)
@model('hj', 'block', 'house', 10, 8.5, 4.5)
def _(m):
    house(m, 10, 8.5, H=3.4, win_=[3], side_win=2, back_win=2, dx=-1.6, **BLK); m.box(-2.8, -.4, 0, 1.2, 2.65, 2.8, '#d8cfbc', GR); tank_(m, 3, -6, 3.45); m.l < 2 and m.box(2.9, 3.7, .02, .42, 2.2, 2.75, '#d8d8d2', IR)
@model('hj', 'hosh', 'house', 14, 14, 4.4)
def _(m):
    """rooms along the back of a walled court, its steel gate to the track"""
    with off(m, 0, -7): house(m, 14, 7, H=3.3, win_=4, side_win=1, back_win=2, **BLK); porch(m, 9, 1.8, 2.75, 0, 4)
    court(m, 14, 6.9, 2.0, 2.8, -7); tank_(m, -4.8, -11.6, 3.35)
@model('hj', 'villa', 'house', 12, 11, 8.2, 2, rare=.4)
def _(m):
    """two floors, a deep balcony over the door"""
    with off(m, 0, -1.8): house(m, 12, 9.2, floors=2, fh=3.4, win_=[2, 3], side_win=2, back_win=2, **BLK); porch(m, 6, 1.8, 3.15, 0, 3); m.box(-3, 3, 1.68, 1.8, 3.35, 4.25, W_, PL, paint=1); [m.box(s * 3 - .06, s * 3 + .06, 0, 1.8, 3.35, 4.25, W_, PL, paint=1) for s in (-1, 1)]
    tank_(m, 3.6, -8.5, 6.85); dish(m, -3.5, -7, 6.85)
@model('hj', 'hajar', 'house', 9, 5.6, 3.1)
def _(m):
    """the old way: thick walls of wadi stone, a palm-trunk roof under earth, one low door and slits"""
    house(m, 9, 5.4, y=-.1, H=2.5, win_=2, **STN); beams(m, 8.4, 0, 2.28, 9)
@model('hj', 'ghurfa', 'house', 5.6, 4.8, 3.0)
def _(m): house(m, 5.6, 4.6, y=-.1, H=2.4, win_=1, dx=-1.0, **STN); beams(m, 5, 0, 2.18, 6)
@model('hj', 'terrace', 'house', 12, 7, 5.4)
def _(m):
    """two stone rooms stepped up a slope, the higher one behind"""
    with off(m, -2.6, 0): house(m, 6.6, 4.6, y=-.1, H=2.4, win_=1, **STN); beams(m, 6, 0, 2.18, 7)
    with moved(m, lambda q: (q[0] + 3.0, q[1] - 1.6, q[2] + 1.3), lambda n: n): house(m, 5.6, 4.8, H=2.4, win_=1, **STN); beams(m, 5, .1, 2.18, 6)
    m.box(.3, 5.9, -1.7, .0, -.6, 1.3, '#a89a84', BL, skip='b'); [m.box(.0 - .3 * i, .3 - .3 * i, -1.5, -.5, -.4, 1.2 - .3 * i, '#b3a68e', BL) for i in range(4)]
@model('hj', 'majlis', 'house', 8, 6.5, 4.3)
def _(m):
    """a sitting room by the gate: wide windows, a bench along the front under a light roof"""
    with off(m, 0, -2): house(m, 8, 4.5, H=3.2, win_=2, side_win=1, back_win=0, **{**BLK, 'ww': 1.5, 'wh': 1.35}); porch(m, 8, 2, 2.7, 0, 3); m.box(-3.6, -1.2, .1, .7, .16, .58, '#d8cfbc', GR); m.box(1.2, 3.6, .1, .7, .16, .58, '#d8cfbc', GR)
@model('hj', 'masjid', 'centre', 13, 12, 12.5)
def _(m):
    """the village's prayer house: a plain cream hall with a shaded front, one low dome, one slim square tower"""
    with off(m, 0, -2.2): house(m, 10, 9.4, H=4.0, win_=[2], side_win=3, back_win=0, dw=1.3, **{**BLK, 'wh': 1.6}); porch(m, 9.4, 2.1, 3.3, 0, 5)
    n = n3(m, 20, 12, 8); R_ = [(2.3, 4.6), (2.25, 5.3), (1.9, 6.1), (1.25, 6.8), (.45, 7.15), (.05, 7.25)]; m.bar((0, -7, 4.0), (0, -7, 4.6), 2.45, W_, n, 2.45, PL, paint=1)
    for (r0, z0), (r1, z1) in zip(R_, R_[1:]): m.bar((0, -7, z0), (0, -7, z1), r0, '#efe8d8', n, r1, PL)
    x = 5.6; m.box(x - .95, x + .95, -11.4, -9.5, -.6, 9.4, W_, PL, paint=1); m.box(x - 1.15, x + 1.15, -11.6, -9.3, 9.4, 9.65, '#d8cfbc', GR); m.box(x - .7, x + .7, -11.15, -9.75, 9.65, 11.2, W_, PL, paint=1); m.bar((x, -10.45, 11.2), (x, -10.45, 12.2), .75, '#efe8d8', n3(m, 12, 8, 6), .06, PL)
    m.l < 2 and [m.box(x - .22, x + .22, -9.52, -9.46, z, z + 1.1, '#2a2622', IR) for z in (3.0, 6.0)]; tank_(m, -3.6, -10.6, 4.05)
@model('hj', 'makhzan', 'out', 5, 4, 2.9, role='shed')
def _(m):
    vol(m, (-2.5, 2.5, -4, 0), 2.4, 'block', {'f': [O(0, .02, 1.8, 1.95, d=.12, door=1)]}, base=0); m.face([(-.9, -.1, .02), (.9, -.1, .02), (.9, -.1, 1.97), (-.9, -.1, 1.97)], (0, 1, 0), W_, IR, 2); slab(m, [(-2.8, .4, 2.42), (2.8, .4, 2.42), (2.8, -4.3, 2.75), (-2.8, -4.3, 2.75)], .06, '#b4b6b2', ZN, 0)
@model('hj', 'zariba', 'out', 6, 4.5, 2.2, role='woodshed')
def _(m):
    """a goat shed: a stone pen half under a tin roof"""
    [m.box(*q, -.4, 1.2, WADI[1], BL, skip='b') for q in ((-3, 3, -4.5, -4.1), (-3, -2.6, -4.1, 0), (2.6, 3, -4.1, 0), (-2.6, -.6, -.4, 0))]; [m.bar((x, y, 0), (x, y, 2.0), .07, '#7a5c40', n3(m, 7, 5, 4), mat=WD) for x in (-2.4, 0, 2.4) for y in (-3.9, -1.8)]; slab(m, [(-2.9, -1.5, 2.05), (2.9, -1.5, 2.05), (2.9, -4.6, 1.85), (-2.9, -4.6, 1.85)], .06, '#b4aca0', ZN, 0)
@model('hj', 'sur', 'yard', 3, .5, 1.2, role='wall')
def _(m): fieldwall(m, WADI, 1.1, .5, False)
@model('hj', 'jidar', 'yard', 3, .25, 1.9, role='fence')
def _(m): m.box(-1.5, 1.5, -.1, .1, -.4, 1.75, W_, PL, paint=1, skip='u'); m.box(-1.5, 1.5, -.14, .14, 1.75, 1.84, '#d8cfbc', GR)
@model('hj', 'bab', 'yard', 3, .5, 2.4, role='gate')
def _(m): [m.box(s * 1.35 - .15, s * 1.35 + .15, -.18, .18, -.4, 2.3, W_, PL, paint=1) for s in (-1, 1)]; m.box(-1.2, 1.2, -.04, .04, .08, 2.0, W_, IR, paint=2); m.l < 2 and [m.box(x - .03, x + .03, .04, .07, .1, 2.0, '#8a8f90', IR) for x in (-.6, 0, .6)]
@model('hj', 'nakhl', 'farm', 9, 9, 1.0, role='crop')
def _(m):
    """a garden plot under the palms: low earth banks, lucerne and vegetables in squares, the water channel"""
    R = m.r; m.box(-4.5, 4.5, -9, 0, -.4, .04, '#8a7256', GR, skip='b')
    for x in (-4.4, -1.5, 1.5, 4.4): m.box(x - .14, x + .14, -9, 0, 0, .2, '#a08a6c', GR)
    for y in (-8.9, -6, -3, -.1): m.box(-4.5, 4.5, y - .12, y + .12, 0, .2, '#a08a6c', GR)
    for i in range(3):
        for j in range(3):
            if (i * 2 + j) % 5 == 4: continue
            x0, y0 = -4.2 + 2.95 * i, -8.7 + 2.95 * j; m.l == 2 and m.box(x0, x0 + 2.5, y0, y0 + 2.5, .05, .3, ('#5f7a34', '#6f8a3c', '#4f6a30')[(i + j) % 3], IR); m.l < 2 and m.leaves(n3(m, 150, 60, 0), lambda R, x0=x0, y0=y0: (x0 + R.uniform(.1, 2.4), y0 + R.uniform(.1, 2.4), R.uniform(.08, .34)), ('#5f7a34', '#7f9a44', '#4f6a30'), .17, (0, .2, 1), .7)

if __name__ == '__main__':
    write('hj', f'{INFO["hj"]["name"]}: tools/blender/homes/homes_w2c.py', sys.argv[1:]); listed()
