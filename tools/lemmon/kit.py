#!/usr/bin/env python3
"""[lemmon treatment, 26 Dec 2026] What stands beside the Catalina Highway, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/skaneateles/kit.py): Tucson's adobe houses, a mission and a motel sign; prickly pears, barrel cactus and cholla; the stone wall and lookout of Windy Point, climbers;
Summerhaven: log cabins, an A-frame, a lodge, shops under one long boardwalk, a giant cookie, a chapel, a fire station, the arch over the street.
  python3 tools/lemmon/kit.py [-v]      → models/lemmon/street.json (one draw)      a model's front is −z; y up; metres"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools')]
from skaneateles import kit as K
from skaneateles.kit import M, window, person, slope, gable, chimney, write, face, tint, leafs, two, R01, rgb
from amalfi.kit import figure
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
LOG, LOGD, TIMBER, TIMBERD, STONE, STONED, BOARD = '#9a6b42', '#6e4a2e', '#7a5234', '#55371f', '#a9977c', '#7f6f5a', '#b08a5c'
GREEN, REDR, BLUER, RUST = '#3f6250', '#8e3b2c', '#48647a', '#8a5a3a'
ADOBE, ADOBE2, ADOBE3, VIGA, TEAL, CLAY = '#c8946a', '#d6aa82', '#b97f5c', '#5e4230', '#3f8f8f', '#b5613f'


def thing(name, reach=160, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


# ---------------------------------------------------------------------------------------------------------------- Summerhaven
def logs(m, x, y, z, w, h, d, far, col=LOG):      # a block of round logs, their ends crossed at the corners, on a foot of stone
    m.box(x, y - 1.8, z, w + .24, 2.15, d + .24, STONED)
    if far: m.box(x, y + .3, z, w, h - .3, d, col); return
    n = max(2, round((h - .3) / .36)); s = (h - .3) / n
    for k in range(n):
        c = tint(col, .90 + .20 * R01(k * 7 + w)); yy = y + .3 + k * s; m.box(x, yy + .05, z, w, s - .05, d, c); m.box(x, yy, z, w - .12, .06, d - .12, LOGD)
        for sx in (-1, 1):
            for sz in (-1, 1): (m.box(x + sx * (w / 2 + .16), yy + .04, z + sz * (d / 2 - .16), .34, s - .06, .27, tint(c, .92)) if k % 2 else m.box(x + sx * (w / 2 - .16), yy + .04, z + sz * (d / 2 + .16), .27, s - .06, .34, tint(c, .92)))
def door(m, x, y, z, col=GREEN): face(m, x - .62, x + .62, y, y + 2.25, z - .03, TIMBERD); face(m, x - .50, x + .50, y + .02, y + 2.13, z - .05, col); face(m, x - .32, x + .32, y + 1.15, y + 1.95, z - .07, '#53626a', gloss=.6)
def porch(m, w, z, depth, y, far, roof, h=2.6, rail=True, gap=1.7):      # a deck along the front, posts, a lean-to roof
    m.box(0, y - 1.6, z - depth / 2, w, 1.72, depth, TIMBERD); m.box(0, y + .10, z - depth / 2, w + .1, .08, depth + .1, BOARD); n = max(2, round(w / 2.7))
    for k in range(n + 1): x = -w / 2 + .14 + (w - .28) * k / n; m.box(x, y + .15, z - depth + .16, .20, h - .1, .20, LOG); far or (m.box(x, y + h - .45, z - depth + .16, .66, .13, .15, LOG))
    slope(m, (w / 2 + .35, y + h, z - depth - .35), (-w / 2 - .35, y + h, z - depth - .35), (-w / 2 - .35, y + h + .85, z + .1), (w / 2 + .35, y + h + .85, z + .1), roof, tint(roof, .78), far, 4); m.box(0, y + h - .14, z - depth + .16, w, .16, .18, TIMBER)
    if rail:
        for sx in (-1, 1): a, b = sx * gap / 2, sx * (w / 2 - .15); m.box((a + b) / 2, y + 1.0, z - depth + .16, abs(b - a), .09, .13, LOG); m.box((a + b) / 2, y + .45, z - depth + .16, abs(b - a), .07, .09, LOG); far or [m.box(a + (b - a) * (j + .5) / 7, y + .5, z - depth + .16, .07, .5, .07, LOG) for j in range(7)]
    m.box(0, y - .25, z - depth - .35, gap, .22, .6, BOARD); m.box(0, y - .55, z - depth - .75, gap, .22, .6, BOARD)
def box_of_flowers(m, x, y, z, w, far): m.box(x, y, z, w, .22, .26, TIMBERD); far or leafs(m, x, y + .30, z, w * .5, .20, .18, 46, far, '#4a6d30', .09, ['#d8344a', '#f0b93a', '#f6f1e6'])
def cabin(w, d, h, roof, col, seed, rise=.62, loft=True, front=True, ch=1):
    def f(far):      # a log cabin with a deep porch, a stone chimney, flower boxes
        m = M(seed); z = -d / 2; logs(m, 0, .5, 0, w, h, d, far, col); y = .5 + h; r = (w if front else d) / 2 * rise * 1.35; gable(m, 0, y, 0, w, d, r, tint(col, .94), roof, far, .75, 8, front)
        door(m, 0, .72, z, ('#3f6250', '#8e3b2c', '#2f5f7a')[seed % 3]); xs = [q * w * .32 for q in (-1, 1)]; [window(m, x, 1.45, z, 1.15, 1.25, far) for x in xs]; [box_of_flowers(m, x, 1.12, z - .18, 1.3, far) for x in xs]
        if loft and front: window(m, 0, y + .5, z, 1.3, 1.25, far); far or m.box(0, y + .22, z - .3, 2.2, .1, .7, BOARD)
        for sx in (-1, 1): [window(m, sx * w / 2, 1.45, q, 1.05, 1.2, far, sx, 1) for q in (-d * .24, d * .24)]
        [window(m, x, 1.45, d / 2, 1.05, 1.2, far, 1) for x in xs]
        porch(m, w + .5, z, 2.5, .62, far, roof, 2.55); sx = 1 if seed % 2 else -1; m.box(sx * (w / 2 + .5), -1.4, d * .12, 1.1, h + r + 3.0, 1.5, STONE); m.box(sx * (w / 2 + .5), h + r + 1.6, d * .12, 1.3, .2, 1.7, STONED)
        if not far: [m.box(sx * (w / 2 + .5) + .575 * q, .2 + .55 * j, d * .12 + (.3 if j % 2 else -.3), .03, .44, .62, tint(STONE, .82 + .3 * R01(j + q))) for j in range(int((h + r + 1) / .55)) for q in (-1, 1)]; person(m, -w * .32, z - 1.4, .3, far, '#c8442f', '#3f5878', '#e8e0cc', sit=1, y=.75)
        return m
    return f
for i, (n, a) in enumerate({'cabina': (7.4, 8.6, 2.9, GREEN, LOG, 3), 'cabinb': (8.6, 8.0, 3.0, REDR, '#a87a50', 4), 'cabinc': (6.6, 7.6, 2.8, BLUER, '#8a5d3a', 5), 'cabind': (9.4, 7.4, 5.0, GREEN, '#94683f', 7, .5, False, False), 'cabine': (8.2, 8.8, 4.7, RUST, '#a5784c', 8, .62)}.items()): thing(n, 420, 0)(cabin(*a))


@thing('aframe', 420, 0)
def aframe(far):      # a steep green roof down to the ground, its gable all glass
    m = M(12); w, d, h = 8.4, 9.0, 8.6; z = -d / 2; m.box(0, -1.5, 0, w - .6, 1.9, d, STONED)
    for sx in (-1, 1): a, b = (z - 1.3, d / 2 + .5) if sx > 0 else (d / 2 + .5, z - 1.3); slope(m, (sx * (w / 2 + .35), .1, a), (sx * (w / 2 + .35), .1, b), (0, h, b), (0, h, a), GREEN, tint(GREEN, .75), far, 11)
    for sd in (-1, 1): m.add([(-w / 2, .3, sd * d / 2), (w / 2, .3, sd * d / 2), (0, h - .2, sd * d / 2)], [(0, 0, sd)] * 3, rgb(LOG), [0, 1, 2, 0, 2, 1])
    m.add([(-w * .30, 2.9, z - .04), (w * .30, 2.9, z - .04), (0, h - 1.4, z - .04)], [(0, 0, -1)] * 3, rgb('#5f7480'), [0, 2, 1, 0, 1, 2], .04, .6); face(m, -w * .36, w * .36, .45, 2.7, z - .04, '#5f7480', .04, .6); far or [m.box(x, .4, z - .08, .13, hh, .1, TIMBER) for x, hh in ((-3, 2.3), (-1.5, 4.7), (0, 7), (1.5, 4.7), (3, 2.3))]; m.box(0, 2.68, z - .1, w * .76, .22, .16, TIMBER); door(m, .75, .42, z - .06, REDR)
    m.box(0, -1.3, z - 1.9, w, 1.65, 3.6, TIMBERD); m.box(0, .36, z - 1.9, w + .1, .08, 3.7, BOARD); [m.box(q * w * .30, 1.25, z - 3.6, w * .4, .1, .12, LOG) for q in (-1, 1)]; [m.box(x, .4, z - 3.6, .13, .95, .13, LOG) for x in (-4.1, -2.4, -.9, .9, 2.4, 4.1)]; m.box(1.9, 5, 1.6, .9, 5.4, .9, STONE)
    far or [person(m, x, z - 2.2, y, far, c, '#5a5a60', '#c9b48a', sit=1, y=.42) for x, y, c in ((-2.4, .2, '#e0a03a'), (-1.2, -.3, '#2f6f9f'))]; return m


@thing('lodge', 900, 0)
def lodge(far):      # the big house of the village: stone below, logs above, three gables, a balcony along the whole front
    m = M(20); w, d = 24., 12.; z = -d / 2; m.box(0, -1.8, 0, w, 5.4, d, STONE); G = ('#8f7f68', '#b8a68a', '#9c8a70')
    if not far: [m.box(-w / 2 + (k + .5) * w / 15 + (.4 if j % 2 else 0) * .8, .1 + j * .58, z - .03, w / 15 - .10, .48, .1, G[int(R01(j * 17 + k) * 3)]) for j in range(6) for k in range(15)]
    logs(m, 0, 5.4 - 1.8, 0, w, 3.4, d, 1 if far else 0); gable(m, 0, 7.0, 0, w, d, 4.6, LOG, GREEN, far, .9, 11, False)
    for x in (-8, 0, 8): b = 6.2 if x else 7.4; r = 3.5 if x else 4.6; gable(m, x, 7.0, z + .9, b, 3.2, r, '#a87a50', GREEN, far, .6, 7, True); window(m, x, 7.5, z - .7, 1.6 if x else 2.4, 1.7, far); far or [m.box(x + q * b * .24, 7.0, z - .72, .16, r * .52, .1, TIMBERD) for q in (-1, 1)]
    for k in range(7): x = -9.6 + 3.2 * k; (window(m, x, 1.0, z, 1.7, 1.75, far) if k != 3 else (face(m, -1.35, 1.35, .15, 2.95, z - .16, TIMBERD), face(m, -1.15, -.05, .2, 2.75, z - .18, REDR), face(m, .05, 1.15, .2, 2.75, z - .18, REDR), [face(m, q - .32, q + .32, 1.3, 2.4, z - .2, '#53626a', gloss=.6) for q in (-.6, .6)])); window(m, x, 4.5, z, 1.4, 1.6, far)
    for sx in (-1, 1): [window(m, sx * w / 2, y, q, 1.3, 1.5, far, sx, 1) for y in (1.0, 4.5) for q in (-3, 0, 3)]
    m.box(0, 3.5, z - 1.25, w, .2, 2.5, BOARD); m.box(0, 3.28, z - 2.4, w, .24, .2, TIMBER); [m.box(-w / 2 + .2 + k * (w - .4) / 8, -.8, z - 2.35, .26, 4.2, .26, LOG) for k in range(9)]; m.box(0, 4.6, z - 2.4, w, .1, .13, LOG); far or [m.box(-w / 2 + .3 + k * .55, 3.7, z - 2.4, .07, .9, .07, LOG) for k in range(43)]
    m.box(0, -.9, z - 1.3, w + .4, 1.05, 2.9, STONED); [box_of_flowers(m, -9.6 + 3.2 * k, 4.62, z - 2.6, 1.7, far) for k in range(7)]; m.box(0, 5.15, z - 2.42, 9.4, .95, .12, TIMBERD); write(m, 'SUMMERHAVEN LODGE', 0, 5.40, z - 2.50, .48, '#f0d9a0', most=8.8)
    m.box(-w / 2 + 3.4, 6.5, 1.5, 1.7, 7.0, 1.7, STONE); m.box(w / 2 - 3.4, 6.5, 1.5, 1.7, 7.0, 1.7, STONE)
    far or [person(m, x, z - 1.4, y, far, c, '#4a5a4a', h, y=.15) for x, y, c, h in ((-5.6, .3, '#c8442f', '#e8e0cc'), (-4.7, -.5, '#2f6f9f', '#8a5a3a'), (4.4, .2, '#e0a03a', '#4a3a2a'))]; return m


def shopfront(w, floors, wall, roof, name, seed, awn=None, cookie=False, d=10.):
    def f(far):      # a shop of boards with a square false front, big panes, a sign
        m = M(seed); h = 3.5 + 2.9 * (floors - 1); z = -d / 2; K.clap(m, 0, -1.5, 0, w, h + 1.5, d, wall, far, .30); gable(m, 0, h, .4, w, d - .8, w * .30, wall, roof, far, .4, 7, True); m.box(0, h - .2, z - .06, w + .3, 2.1, .3, tint(wall, .93)); m.box(0, h + 1.85, z - .1, w + .7, .22, .5, TIMBERD); q = tint(wall, .55)
        for sx in (-1, 1): a, b = sorted((sx * .95, sx * (w / 2 - .4))); face(m, a - .1, b + .1, .55, 2.75, z - .05, q); face(m, a, b, .65, 2.65, z - .08, '#8a6a42', .20, .4); face(m, a, b, 1.9, 2.65, z - .085, '#53626a', .05, .6); far or [m.box(a + (b - a) * (i + .5) / 5, .68, z - .09, (b - a) / 8, .28 + .4 * R01(seed + i), .02, ('#c9a26a', '#e6d8b8', '#a8523e', '#7a8f6a', '#5f7f96')[(seed + i) % 5], glow=.12) for i in range(5)]
        door(m, 0, .12, z - .02, REDR if seed % 2 else GREEN); m.box(0, h + .22, z - .24, w - .9, 1.05, .14, TIMBERD); write(m, name, 0, h + .48, z - .33, .58, '#f4e2b4', most=w - 1.7)
        for fl in range(1, floors): [window(m, x, .9 + 2.9 * fl, z - .02, 1.1, 1.5, far) for x in np.linspace(-w / 2 + 1.3, w / 2 - 1.3, max(2, round(w / 2.7)))]
        for sx in (-1, 1): [window(m, sx * w / 2, 1.0, v, 1.0, 1.4, far, sx, 1) for v in (-1.5, 2.2)]
        if awn: N = 3 if far else 9; [m.quad((b, 2.75, z - 1.7), (a, 2.75, z - 1.7), (a, 3.35, z - .1), (b, 3.35, z - .1), awn if k % 2 else '#f4eedd', both=True) for k in range(N) for a, b in ((-w / 2 + .2 + (w - .4) * k / N, -w / 2 + .2 + (w - .4) * (k + 1) / N),)]
        if cookie:      # a cookie as wide as a cabin's gable, one bite gone, on the roof over the door
            k0 = len(m.V); cy, R = h + 5.0, 2.75; n = (30, 14)[min(1, far)]; ang = [2 * math.pi * k / n for k in range(n)]; rad = lambda a: R * (1 - (.30 if math.cos(a - .9) > .90 else .17 if math.cos(a - .9) > .80 else 0)) * (1 + .018 * math.sin(a * 7))
            for sd in (-1, 1): m.add([(0, cy, z - .2 + sd * .34)] + [(math.cos(a) * rad(a) * .92, cy + math.sin(a) * rad(a) * .92, z - .2 + sd * .30) for a in ang], [(0, 0, sd)] * (n + 1), rgb('#d29a56'), [i for k in range(n) for i in ((0, k + 1, (k + 1) % n + 1) if sd > 0 else (0, (k + 1) % n + 1, k + 1))])
            for k in range(n): a, b = ang[k], ang[(k + 1) % n]; pa, pb = [(math.cos(t) * rad(t), cy + math.sin(t) * rad(t)) for t in (a, b)]; qa, qb = [(math.cos(t) * rad(t) * .92, cy + math.sin(t) * rad(t) * .92) for t in (a, b)]; [m.quad((*qa, z - .2 + s * .30), (*qb, z - .2 + s * .30), (*pb, z - .2 + s * .05), (*pa, z - .2 + s * .05), '#b87c3e', both=True) for s in (-1, 1)]
            for k in range(17): a, r = k * 2.4, R * .84 * math.sqrt((k + .5) / 17); c = math.cos(a - .9) > .75 and r > R * .55; c or [m.ball(math.cos(a) * r, cy + math.sin(a) * r, z - .2 + sd * .32, .26 + .08 * R01(k), '#4a2a18', (8, 5)[min(1, far)], sy=.9) for sd in (-1, 1)]
            for k in range(k0, len(m.V)): v, n = m.V[k], m.N[k]; m.V[k] = np.array([v[2] - (z - .2), v[1], z - 1.5 - v[0]]); m.N[k] = np.array([n[2], n[1], -n[0]])      # (it hangs out over the walk, its faces up and down the street)
            m.box(0, h + 1.9, z - .6, .2, .9, .2, TIMBERD); m.box(0, h + 1.55, z - 1.0, .22, .22, 3.4, TIMBERD)
        return m
    return f
for n, a in {'store': (12.5, 1, '#a5482f', GREEN, 'GENERAL STORE', 31, '#8e3b2c'), 'cookies': (10.5, 1, '#e0c48a', REDR, 'COOKIES', 32, '#8e3b2c', True), 'cafe': (9.0, 2, '#5f7f6a', RUST, 'PINE CAFE', 33, '#3f6250'), 'bikes': (8.4, 1, '#48647a', GREEN, 'BICYCLES', 34), 'fudge': (7.6, 2, '#d9b45a', BLUER, 'FUDGE', 35, '#7a4f9a'), 'books': (7.8, 1, '#8a5d3a', GREEN, 'BOOKS', 36), 'bakery': (9.2, 2, '#e8dcc0', REDR, 'BAKERY', 38, '#3f7a6a'), 'icecream': (8.0, 1, '#e59aa6', BLUER, 'ICE CREAM', 39, '#c8566e'), 'post': (9.6, 1, '#5b7f9a', REDR, 'POST OFFICE', 40), 'camp': (10.0, 2, '#7a8a4a', RUST, 'OUTFITTERS', 41, '#a8602a'), 'maps': (8.0, 2, '#7f98a0', REDR, 'TRAIL MAPS', 37, '#48647a')}.items(): thing(n, 620, 0)(shopfront(*a))


@thing('chapel', 700, 0)
def chapel(far):      # a small log chapel with a shingled steeple
    m = M(41); logs(m, 0, .4, 1, 7, 3.6, 12, far, '#8a5d3a'); gable(m, 0, 4.0, 1, 7, 12, 4.6, '#8a5d3a', GREEN, far, .6, 9, True); z = -5; [window(m, sx * 3.5, 1.4, q, .9, 1.9, far, sx, 1) for sx in (-1, 1) for q in (-2.4, .8, 4)]
    m.box(0, 0, z - 1.0, 3.0, 9.0, 2.6, LOG); m.box(0, 9.0, z - 1.0, 3.4, .25, 3.0, TIMBERD); [m.box(sx * 1.2, 9.2, z - 1.0 + sz * 1.0, .28, 1.9, .28, TIMBER) for sx in (-1, 1) for sz in (-1, 1)]; m.ball(0, 10.3, z - 1.0, .55, '#c9a04a', 9, gloss=.6)
    for a, b in (((-1.9, -1.7), (1.9, -1.7)), ((1.9, -1.7), (1.9, 1.7)), ((1.9, 1.7), (-1.9, 1.7)), ((-1.9, 1.7), (-1.9, -1.7))): v = [(a[0], 11.0, z - 1 + a[1]), (b[0], 11.0, z - 1 + b[1]), (0, 15.6, z - 1)]; q = np.cross(np.subtract(v[2], v[0]), np.subtract(v[1], v[0])); q = q / np.linalg.norm(q); m.add(v, [q] * 3, rgb(GREEN), [0, 1, 2, 0, 2, 1])
    door(m, 0, .3, z - 2.32, REDR); window(m, 0, 5.4, z - 2.3, 1.1, 1.6, far); return m


@thing('firehouse', 620, 0)
def firehouse(far):
    m = M(43); m.box(0, -1.5, 0, 13, 6.0, 11, '#b9a27e'); K.clap(m, 0, 2.6, 0, 13.05, 1.9, 11.05, '#8e3b2c', far); gable(m, 0, 4.5, 0, 13, 11, 3.4, '#8e3b2c', GREEN, far, .7, 8, True); [face(m, x - 1.9, x + 1.9, .05, 3.5, -5.56, '#c8382c') for x in (-3.6, 1.4)]; far or [face(m, x - 1.8, x + 1.8, .35 + .62 * k, .40 + .62 * k, -5.58, '#7d2018') for x in (-3.6, 1.4) for k in range(5)]; [face(m, x - 1.6, x + 1.6, 2.25, 2.75, -5.6, '#53626a', gloss=.6) for x in (-3.6, 1.4)]
    door(m, 5.0, .1, -5.52, '#2f4a3a'); m.box(0, 5.0, -5.62, 6.0, .95, .12, '#f0e6d0'); write(m, 'FIRE STATION', 0, 5.25, -5.70, .5, '#8e2a20', most=5.4); return m


@thing('arch', 620, 0)
def arch(far):      # over the street on two stone feet: whole trunks, the village's name, two pines cut from iron
    m = M(45)
    for sx in (-1, 1): m.box(sx * 7.6, -1, 0, 1.7, 3.0, 1.7, STONE); far or [m.box(sx * 7.6 + q * .86, .05 + .5 * j, -.4 + .8 * (j % 2), .05, .4, .7, tint(STONE, .8 + .3 * R01(j + 9 * q))) for q in (-1, 1) for j in range(4)]; m.rod((sx * 7.6, 2, 0), (sx * 7.4, 7.6, 0), .34, .28, (12, 6)[min(1, far)], LOG); m.rod((sx * 7.45, 5.4, 0), (sx * 5.2, 7.2, 0), .16, .16, 6, LOG)
    m.rod((-9, 7.45, 0), (9, 7.45, 0), .30, .30, (12, 6)[min(1, far)], LOG); m.rod((-8.4, 5.85, 0), (8.4, 5.85, 0), .20, .20, (10, 6)[min(1, far)], LOG); m.box(0, 5.95, 0, 11.4, 1.35, .16, TIMBERD); write(m, 'SUMMERHAVEN', 0, 6.25, -.14, .80, '#f4e2b4', most=10); q = M(1); write(q, 'SUMMERHAVEN', 0, 6.25, 0, .80, '#f4e2b4', most=10); k = len(m.V); m.V += [np.array([-v[0], v[1], .14]) for v in q.V]; m.N += [np.array([0, 0, 1.])] * len(q.V); m.C += q.C; m.K += q.K; m.I += [k + i for i in q.I]
    for sx in (-1, 1):
        for j in range(3): r, y = 1.0 - .26 * j, 7.75 + .75 * j; m.add([(sx * 7.0 - r, y, 0), (sx * 7.0 + r, y, 0), (sx * 7.0, y + 1.2, 0)], [(0, 0, -1)] * 3, rgb('#2f4a38'), [0, 1, 2, 0, 2, 1])
    return m


@thing('boardwalk', 200, 0)
def boardwalk(far): m = M(46); m.box(0, -1.2, 0, 6.06, 1.28, 2.6, TIMBERD); [m.box(-3.03 + (k + .5) * 6.06 / 20, .08, 0, 6.06 / 20 - .025, .07, 2.66, tint(BOARD, .88 + .2 * R01(k * 3))) for k in range(20)] if not far else m.box(0, .08, 0, 6.06, .07, 2.66, BOARD); return m
@thing('lights', 420, 0)
def lights(far):      # a string of bulbs over the street between two posts
    m = M(46); y = lambda x: 5.5 + 1.5 * (x / 8.6) ** 2; X = np.linspace(-8.6, 8.6, 7 if far else 19)
    for s in (-1, 1): m.rod((s * 8.6, -.5, 0), (s * 8.6, 7.2, 0), .13, .10, 6, TIMBER)
    for a, b in zip(X, X[1:]): m.rod((a, y(a), 0), (b, y(b), 0), .025, .025, 3, '#2f3a34')
    for k, a in enumerate(X[1:-1]): m.box(a, y(a) - .34, 0, .24, .30, .24, ('#ffd98a', '#ff9d6a', '#f8f0d0')[k % 3], glow=.6)
    return m
@thing('garden', 420, 0)
def garden(far):      # a white picket fence with a gate, flowers behind it
    m = M(44); [m.box(x, .35 + .4 * k, 0, 3.6, .09, .06, '#f2eee2') for x in (-2.9, 2.9) for k in (0, 1)]
    for x in np.arange(-4.6, 4.7, .62 if far else .31): abs(x) < 1.0 or m.box(x, 0, -.05, .14, 1.05, .05, '#f8f4ea')
    for s in (-1, 1): m.box(s * 1.05, 0, 0, .2, 1.35, .2, '#f2eee2'); far or leafs(m, s * 2.9, .1, .8, 1.7, .55, .45, 70, far, '#4a7a34', .12, ['#d8344a', '#f0b93a', '#8a5ab8', '#f6f1e6'])
    return m
@thing('lamp', 260)
def lamp(far): m = M(47); m.box(0, 0, 0, .5, .5, .5, STONE); m.box(0, .5, 0, .2, 3.3, .2, TIMBER); m.box(0, 3.55, -.35, .14, .14, 1.0, TIMBER); m.box(0, 2.95, -.72, .30, .46, .30, '#f0d080', glow=.35); m.box(0, 3.41, -.72, .42, .09, .42, '#2f3a34'); far or leafs(m, 0, 2.55, .32, .34, .28, .34, 60, far, '#4a6d30', .09, ['#d8344a', '#f0b93a', '#f6f1e6']); return m
@thing('railfence', 200, 0)
def railfence(far): m = M(48); [m.box(x, 0, 0, .18, 1.25, .18, TIMBER) for x in (-2.95, 0)]; [m.rod((-3.05, y, .08), (0.1, y + .05, -.06), .065, .055, 5, LOG) for y in (.45, .95)]; [m.rod((-.1, y + .04, .06), (3.05, y, -.06), .065, .055, 5, LOG) for y in (.45, .95)]; return m
@thing('woodpile', 150)
def woodpile(far): m = M(49); [m.lathe(-1.7 + .34 * i + .17 * (j % 2), .17 + .29 * j, -.45, [(.165, 0), (.165, .9), (.01, .9)], (7, 5)[min(1, far)], tint(LOG, .8 + .4 * R01(i * 5 + j)), axis=(0, 0, 1)) for j in range(4) for i in range(11 - j)]; [m.lathe(-1.7 + .34 * i + .17 * (j % 2), .17 + .29 * j, -.46, [(.01, 0), (.15, 0)], 6, '#d9b684', axis=(0, 0, 1)) for j in range(4) for i in range(11 - j)]; return m
@thing('picnic', 150)
def picnic(far): m = M(50); m.box(0, .72, 0, 2.2, .08, .9, BOARD); [m.box(0, .42, s * .78, 2.2, .07, .3, BOARD) for s in (-1, 1)]; [m.rod((x, 0, s * .8), (x, .74, s * .2), .05, .05, 4, TIMBER) for x in (-.8, .8) for s in (-1, 1)]; [person(m, x, s * .78, 0 if s > 0 else math.pi, far, c, '#5a5a60', '#c9b48a', sit=1, y=-.05) for x, s, c in ((-.55, 1, '#c8442f'), (.5, 1, '#e8e2d2'), (.1, -1, '#3f8a5a'))]; return m
@thing('chairs', 170)
def chairs(far): return K.adirondack(far)


# ---------------------------------------------------------------------------------------------------------------- Windy Point
@thing('guard', 260, 0)
def guard(far):      # 5 m of the road's old wall: rough golden stones under a flat coping
    m = M(60); m.box(0, -1.6, 0, 5.05, 2.2, .52, STONED); m.box(0, .60, 0, 5.08, .13, .68, '#cdb68e')
    if not far: [m.box(-2.52 + (k + .5 + .25 * (j % 2 * 2 - 1)) * 5.04 / 8, .02 + .20 * j, 0, 5.04 / 8 - .05, .165, .60, ('#b3925f', '#c5a878', '#9c7d55', '#ad9068')[int(R01(j * 13 + k * 3) * 4)]) for j in range(3) for k in range(8) if abs(-2.52 + (k + .5 + .25 * (j % 2 * 2 - 1)) * .63) < 2.3]
    return m
@thing('scope', 200)
def scope(far): m = M(61); m.box(0, 0, 0, .5, .16, .5, STONE); m.rod((0, .1, 0), (0, 1.25, 0), .07, .06, 7, '#4a5a64'); m.lathe(0, 1.42, .28, [(.13, 0), (.15, .1), (.17, .55), (.17, .6), (.02, .6)], (10, 6)[min(1, far)], '#48647a', axis=(0, 0, -1)); return m
@thing('climbers', 520, 0)
def climbers(far):      # three on one bright rope against the rock, legs braced; the rock lies toward +z
    m = M(62); n = min(1, far)
    for x, y, c, h in ((0, 0, '#d8342c', '#f0c030'), (.5, 7.0, '#2f7fc4', '#e8652a'), (-.3, 14.6, '#f0b429', '#d8342c')):
        k = 1.5; m.rod((x, y + .95 * k, -.55 * k), (x, y + 1.5 * k, -.34 * k), .19 * k, .21 * k, (9, 5)[n], c); m.ball(x, y + 1.72 * k, -.36 * k, .14 * k, '#c9926c', 8); m.ball(x, y + 1.78 * k, -.38 * k, .165 * k, h, 8, sy=.75)
        for s in (-1, 1): m.rod((x + s * .10 * k, y + .92 * k, -.5 * k), (x + s * .24 * k, y + .55 * k, -.42 * k), .085 * k, .075 * k, 6, '#3f4a58'); m.rod((x + s * .24 * k, y + .55 * k, -.42 * k), (x + s * .22 * k, y + .16 * k, 0), .07 * k, .06 * k, 6, '#3f4a58'); m.rod((x + s * .19 * k, y + 1.42 * k, -.34 * k), (x + s * .30 * k, y + 1.95 * k, -.02), .06 * k, .045 * k, 6, '#c9926c')
    for a, b in (((0, 1.5, -.75), (.5, 8.5, -.75)), ((.5, 8.5, -.75), (-.3, 16.1, -.75)), ((-.3, 16.1, -.75), (-.1, 22.5, .2))): m.rod(a, b, .055, .055, 5, '#e2452f')
    return m
@thing('sign', 200)
def sign(far): m = M(63); [m.box(x, 0, 0, .16, 1.5, .16, TIMBERD) for x in (-.8, .8)]; m.box(0, .85, -.05, 2.0, 1.05, .1, '#7a5234'); m.box(0, .92, -.11, 1.8, .9, .02, '#d9c49a'); m.box(0, 1.2, -.13, 1.5, .4, .02, '#5f7f6a'); return m


@thing('terrace', 420, 0)
def terrace(far):      # the lookout: a broad floor of flagstones on a rough stone foot, a parapet round its outer sides, a bench, two scopes, a flag
    m = M(64); W_, D_ = 30., 9.; m.box(0, -4.2, 0, W_, 4.2, D_, STONED); m.box(0, 0, 0, W_ + .3, .14, D_ + .3, '#c9b28a'); G = ('#c5ad84', '#b89f76', '#d0ba94', '#bfa67c')
    far or [m.quad((x + a, .15, z - b), (x - a, .15, z - b), (x - a, .15, z + b), (x + a, .15, z + b), G[int(R01(i * 11 + j) * 4)]) for i in range(20) for j in range(6) for x, z, a, b in ((-W_ / 2 + (i + .5) * W_ / 20, -D_ / 2 + (j + .5) * D_ / 6, W_ / 40 - .04, D_ / 12 - .04),)]
    for x, z, w, d in ((0, D_ / 2 - .3, W_, .6), (-W_ / 2 + .3, 1.4, .6, D_ - 3), (W_ / 2 - .3, 1.4, .6, D_ - 3)):
        m.box(x, .1, z, w, .85, d, STONE); m.box(x, .95, z, w + .16, .13, d + .16, '#d6c29c'); n = max(1, round(max(w, d) / .85))
        far or [m.box(x + (-w / 2 + (k + .5) * w / n if w > d else 0), .16 + .26 * j, z + (-d / 2 + (k + .5) * d / n if d > w else 0), (w / n - .06) if w > d else w + .05, .22, d + .05 if w > d else d / n - .06, G[int(R01(k * 7 + j * 5 + x) * 4)]) for k in range(n) for j in range(3)]
    for x in (-9, 9): m.box(x, .14, 1.4, 2.6, .42, .55, TIMBER)
    for x in (-4, 5): m.rod((x, .1, 3.3), (x, 1.3, 3.3), .07, .06, 7, '#4a5a64'); m.lathe(x, 1.46, 3.0, [(.13, 0), (.15, .1), (.17, .55), (.02, .6)], (10, 6)[min(1, far)], '#48647a', axis=(0, 0, 1))
    # its side to the road: courses of stone, and five broad steps up between two piers
    far or [m.box(-W_ / 2 + (k + .5) * W_ / 24, -.36 - .34 * j, -D_ / 2 - .03, W_ / 24 - .06, .30, .12, G[int(R01(k * 3 + j * 7) * 4)]) for k in range(24) for j in range(5)]
    for k in range(5): m.box(0, -3.4, -D_ / 2 - .25 - .42 * k, 6.4, 3.4 - .24 * k, .52, G[k % 4])
    for s in (-1, 1): m.box(s * 3.6, -3.4, -D_ / 2 - 1.2, .8, 4.0, 2.7, STONE); m.box(s * 3.6, .6, -D_ / 2 - 1.2, .96, .14, 2.86, '#d6c29c')
    m.rod((13.2, 0, 3.2), (13.2, 9.5, 3.2), .09, .05, 7, '#e8e4da'); K.flag(m, 13.2, 7.9, 3.2, 2.6, min(1, far)); return m


# ---------------------------------------------------------------------------------------------------------------- the ranch, the lake, the high meadow
@thing('barn', 620, 0)
def barn(far):      # a red gambrel barn, white cross-boards on its doors, hay in the loft
    m = M(90); w, d = 11., 15.; z = -d / 2; K.clap(m, 0, -1.4, 0, w, 5.4, d, '#9c3528', far, .42); y = 4.0; P5 = ((-w / 2, y), (-w * .36, y + 3.1), (0, y + 4.9), (w * .36, y + 3.1), (w / 2, y))
    for sd in (-1, 1): m.add([(0, y, sd * d / 2)] + [(a, b, sd * d / 2) for a, b in P5], [(0, 0, sd)] * 6, rgb('#9c3528'), [i for k in range(4) for i in ((0, k + 1, k + 2) if sd < 0 else (0, k + 2, k + 1))])
    for (a, b), (c, e) in zip(P5[:-1], P5[1:]): s = math.copysign(1, a + c); s0, s1 = (z - .6, d / 2 + .6) if s > 0 else (d / 2 + .6, z - .6); lo, hi = ((c, e), (a, b)) if s > 0 else ((a, b), (c, e)); k = .35 if lo[1] < y + .1 else 0; slope(m, (lo[0] + s * k, lo[1] - k * .8, s0), (lo[0] + s * k, lo[1] - k * .8, s1), (hi[0], hi[1], s1), (hi[0], hi[1], s0), '#6f7478', '#565b5f', far, 6)
    for x in (-1.75, 1.75): face(m, x - 1.7, x + 1.7, .05, 3.7, z - .05, '#7d291f'); [m.quad(*[(x + a, b, z - .08) for a, b in q], '#f3eee0', both=True) for q in (((-1.7, .05), (-1.5, .05), (1.7, 3.7), (1.5, 3.7)), ((1.5, .05), (1.7, .05), (-1.5, 3.7), (-1.7, 3.7)), ((-1.7, 3.5), (1.7, 3.5), (1.7, 3.7), (-1.7, 3.7)), ((-1.7, .05), (1.7, .05), (1.7, .25), (-1.7, .25)))]
    face(m, -1.3, 1.3, 5.0, 7.0, z - .04, '#4a2a1c'); m.ball(0, 5.4, z + .2, .9, '#d9b75a', 8, sy=.7); [window(m, sx * w / 2, 1.6, q, 1.0, 1.1, far, sx, 1) for sx in (-1, 1) for q in (-4.5, 0, 4.5)]; return m
@thing('firetower', 1100, 0)
def firetower(far):      # the rangers' lookout: four splayed legs, stairs that turn twice, a glazed cabin with a gallery, the flag of the forest
    m = M(94); H = 17; w = lambda y: 3.3 - 1.4 * y / H; C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); n = (8, 5)[min(1, far)]
    for a, b in C4: m.rod((a * w(-1), -1, b * w(-1)), (a * w(H), H, b * w(H)), .20, .16, n, TIMBER); m.box(a * w(0), -1, b * w(0), .9, 1.4, .9, STONE)
    L = (0, 5.6, 11.2, H)
    for y, z in zip(L, L[1:]):
        for (a, b), (c, d) in zip(C4, C4[1:] + C4[:1]): m.rod((a * w(z), z, b * w(z)), (c * w(z), z, d * w(z)), .13, .13, 5, TIMBER); m.rod((a * w(y), y, b * w(y)), (c * w(z), z, d * w(z)), .08, .08, 4, LOG); m.rod((c * w(y), y, d * w(y)), (a * w(z), z, b * w(z)), .08, .08, 4, LOG)
    for k in range(3):
        y, z, s = L[k], L[k + 1], (1, -1)[k % 2]; N = 4 if far else 14; [m.box(s * (-1.5 + 3 * (i + .5) / N), y + (z - y) * (i + .5) / N, 0, 3 / N + .05, .1, 1.0, BOARD) for i in range(N)]
        for q in (-.55, .55): m.rod((s * -1.5, y, q), (s * 1.5, z, q), .08, .08, 4, TIMBER)
        m.box(s * 1.6, z - .1, 0, 1.2, .14, 2.2, BOARD)
    m.box(0, H, 0, 7.2, .3, 7.2, TIMBERD); m.box(0, H + .3, 0, 4.6, 1.0, 4.6, '#8a4a32'); m.box(0, H + 1.3, 0, 4.4, 1.25, 4.4, '#6f8fa2', glow=.05); m.box(0, H + 2.55, 0, 4.7, .25, 4.7, TIMBER)
    for a, b in C4: m.box(a * 2.2, H + 1.3, b * 2.2, .22, 1.3, .22, '#f2eee2')
    if not far: [m.box(*((x, H + 1.3, s * 2.23, .1, 1.25, .08) if t else (s * 2.23, H + 1.3, x, .08, 1.25, .1)), '#f2eee2') for t in (0, 1) for s in (-1, 1) for x in (-1.1, 0, 1.1)]
    top = (0, H + 4.6, 0); e = 3.1; P = [(a * e, H + 2.75, b * e) for a, b in C4]; [m.quad(q, p, top, top, GREEN, both=True) for p, q in zip(P, P[1:] + P[:1])]
    for y in (.6, 1.1): [m.rod((a * 3.5, H + .3 + y, b * 3.5), (c * 3.5, H + .3 + y, d * 3.5), .05, .05, 4, LOG) for (a, b), (c, d) in zip(C4, C4[1:] + C4[:1])]
    for a, b in C4: m.box(a * 3.5, H + .3, b * 3.5, .14, 1.2, .14, TIMBER)
    m.rod((0, H + 4.4, 0), (0, H + 7.6, 0), .05, .04, 5, '#e8e4da'); m.quad((0, H + 6.3, 0), (1.9, H + 6.2, .15), (1.9, H + 7.3, .15), (0, H + 7.4, 0), '#3f7a4a', both=True); return m
@thing('pumptower', 520)
def pumptower(far):      # the windmill's tower, its wheel is a thing of its own (it turns)
    m = M(91); H = 11.5
    for a in (-1, 1):
        for b in (-1, 1): m.rod((a * 1.35, -.2, b * 1.35), (a * .16, H, b * .16), .075, .05, 5, '#a9aeb0')
    for y in (2.2, 4.6, 7.0, 9.2): r = 1.35 - 1.19 * y / H; [m.rod(p, q, .035, .035, 4, '#a9aeb0') for p, q in (((-r, y, -r), (r, y, -r)), ((r, y, -r), (r, y, r)), ((r, y, r), (-r, y, r)), ((-r, y, r), (-r, y, -r)))]
    m.quad((0, H + .1, .4), (0, H + .1, 2.9), (0, H + 1.5, 2.9), (0, H + .9, .4), '#c8443a', both=True); m.lathe(3.2, -.3, .5, [(1.9, 0), (1.9, 1.1), (1.75, 1.1), (1.75, .9), (.01, .9)], (16, 9)[min(1, far)], '#8f9698'); return m
@thing('pumpwheel', 520)
def pumpwheel(far):      # eighteen blades round a hub at 0, 0
    m = M(92); m.lathe(0, 0, -.1, [(.2, 0), (.2, .25), (.01, .25)], 8, '#8a8f92', axis=(0, 0, 1))
    for k in range(18): a = k * math.pi / 9; u = np.array([math.cos(a), math.sin(a), 0]); v = np.array([-math.sin(a), math.cos(a), .45]); m.quad(u * .55 - v * .10, u * 2.1 - v * .27, u * 2.1 + v * .27, u * .55 + v * .10, '#d8dcdc' if k % 6 else '#c8443a', both=True)
    m.ring(0, 0, 0, 1.45, .035, (24, 12)[min(1, far)], '#9aa0a2'); return m
@thing('hay', 260)
def hay(far): m = M(93); [m.lathe(x, .75, z, [(.01, 0), (.75, 0), (.75, 1.25), (.01, 1.25)], (16, 8)[min(1, far)], c, axis=(0, 0, 1)) for x, z, c in ((0, -.6, '#d3b25e'), (1.7, -.4, '#c9a64f'), (-1.75, -.7, '#dcbd6c'))]; return m
def tent_(col, dk):
    def f(far):      # a round-shouldered tent, its door tied back, a fire ring with a pot beside it
        m = M(94); n = 8 if not far else 5; A = [math.pi * k / n for k in range(n + 1)]; pr = [(math.cos(a) * 1.6, math.sin(a) ** .8 * 1.55) for a in A]
        for a, b in zip(pr[:-1], pr[1:]): m.quad((a[0], a[1], -1.5), (b[0], b[1], -1.5), (b[0], b[1], 1.5), (a[0], a[1], 1.5), col, both=True)
        for sd in (-1, 1): m.add([(0, 0, sd * 1.5)] + [(a, b, sd * 1.5) for a, b in pr], [(0, 0, sd)] * (n + 2), rgb(dk), [i for k in range(n) for i in (0, k + 1, k + 2, 0, k + 2, k + 1)])
        m.add([(-.5, .02, -1.53), (.5, .02, -1.53), (0, 1.2, -1.53)], [(0, 0, -1)] * 3, rgb('#3a3430'), [0, 1, 2, 0, 2, 1]); [m.ball(2.7 + math.cos(a) * .55, .08, -1.2 + math.sin(a) * .55, .17, STONED, 6) for a in np.arange(0, 6.2, .8)]; m.lathe(2.7, .1, -1.2, [(.22, .1), (.24, .4), (.2, .42)], 9, '#4a4f54'); return m
    return f
thing('tenta', 260)(tent_('#d8752a', '#b85e1e')); thing('tentb', 260)(tent_('#2f7f86', '#235f66')); thing('tentc', 260)(tent_('#c8a02c', '#a5821e'))
@thing('dock', 320, 0)
def dock(far):      # 14 m of a small wooden jetty away from the road (+z), water at 0; three people fishing
    m = M(95); [m.box(0, .42, .35 + .5 * k, 2.2, .08, .46, tint(BOARD, .85 + .25 * R01(k))) for k in range(28)]; [m.rod((x, -1.6, z), (x, .95, z), .10, .09, 6, TIMBER) for x in (-1.1, 1.1) for z in (1, 5, 9, 13.6)]
    [(person(m, x, z, y, far, c, '#4a5a4a', h, sit=1, y=.46), m.rod((x + sx * .2, 1.25, z), (x + sx * 3.1, 2.7, z + dz), .02, .012, 4, '#c9a878')) for x, z, y, c, h, sx, dz in ((-.75, 11.6, 1.57, '#c8442f', '#e8e0cc', -1, .8), (.75, 9.8, -1.57, '#2f6f9f', '#c9b48a', 1, .6), (.2, 13.4, math.pi, '#e0a03a', '#5a4632', .1, 3.0))]; return m
@thing('canoe', 320, 0)
def canoe(far): return K.canoedog(far)
@thing('lifttower', 620)
def lifttower(far):      # the old chairlift's post, wheels on both arms
    m = M(96); m.box(0, -1.5, 0, 1.3, 1.9, 1.3, '#a8a59c'); m.rod((0, .3, 0), (0, 9.4, 0), .26, .18, (10, 6)[min(1, far)], '#5f7f6a'); m.box(0, 9.2, 0, 5.2, .28, .3, '#5f7f6a'); [m.box(s * 2.35, 9.5, 0, .22, .24, 2.0, '#3a4248') for s in (-1, 1)]; [m.lathe(s * 2.35 - .06, 9.62, z, [(.17, 0), (.17, .12)], 8, '#c8443a', axis=(1, 0, 0)) for s in (-1, 1) for z in (-.7, 0, .7)]; return m
@thing('liftspan', 620, 0)
def liftspan(far):      # 45 m of its two cables along x, a hanging chair every fifteen metres on each
    m = M(97); sag = lambda x: 9.80 - 1.0 * (1 - (x / 22.5) ** 2); X = np.linspace(-22.5, 22.5, 7 if far else 13)
    for z in (-2.35, 2.35): [m.rod((a, sag(a), z), (b, sag(b), z), .035, .035, 4, '#2f3538') for a, b in zip(X[:-1], X[1:])]
    for z in (-2.35, 2.35):
        for x in (-15, 0, 15): y = sag(x); m.rod((x, y, z), (x, y - 1.9, z), .035, .035, 4, '#4a5256'); m.box(x, y - 2.75, z, .55, .07, 1.35, RED_ if (x + z) % 2 > 1 else '#d9a02c'); m.box(x - .27, y - 2.7, z, .06, .75, 1.35, RED_ if (x + z) % 2 > 1 else '#d9a02c'); [m.rod((x - .2, y - 1.9, z + q * .62), (x - .2, y - 2.7, z + q * .62), .03, .03, 4, '#4a5256') for q in (-1, 1)]; m.box(x - .1, y - 1.95, z, .1, .06, 1.3, '#4a5256')
    return m
RED_ = '#c8443a'
@thing('domes', 1100, 0)
def domes(far):      # the observatory on the summit: a great white dome, open to the sky, and two small ones
    m = M(98); s = (28, 14)[min(1, far)]
    for x, z, r, h in ((0, 0, 5.6, 5.0), (-10.5, 2, 3.0, 3.0), (8.8, 4.5, 2.6, 2.6)):
        m.lathe(x, -2.5, z, [(r * 1.0, 0), (r * 1.0, h + 2.5), (r * 1.07, h + 2.5), (r * 1.07, h + 2.8)], s, '#e9e6de'); m.lathe(x, h + .3, z, [(r * 1.03 * math.cos(t), r * 1.03 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 9)], s, '#f7f6f2', gloss=.3)
        for k in range(6): t0, t1 = .22 + k * .22, .22 + (k + 1) * .22; q = lambda t, a: (x + a * r * .20, h + .3 + r * 1.045 * math.sin(t), z - r * 1.045 * math.cos(t)); m.quad(q(t0, 1), q(t0, -1), q(t1, -1), q(t1, 1), '#39424a', both=True)
    m.box(0, -2.5, -5.6, 2.2, 5.0, 1.2, '#dcd8cc'); face(m, -.55, .55, .1, 2.2, -6.22, '#48647a'); return m


# ---------------------------------------------------------------------------------------------------------------- Tucson and the desert
def adobe(w, d, h, col, seed, ramada=True, wing=True):
    def f(far):      # thick rounded walls, beam ends in a row, blue doors, a porch of poles
        m = M(seed); z = -d / 2; m.box(0, -1.2, 0, w, h + 1.2, d, col); [m.box(0, h - .02, sd * (d / 2 - .2), w + .16, .5, .56, tint(col, 1.04)) for sd in (-1, 1)]; [m.box(sx * (w / 2 - .2), h - .02, 0, .56, .5, d + .16, tint(col, 1.04)) for sx in (-1, 1)]
        if wing: m.box(w * .5 + 1.6, -1.2, 1.2, 5.2, h + .3, d - 2.4, tint(col, .95)); m.box(w * .5 + 1.6, h - .9, 1.2, 5.4, .35, d - 2.2, tint(col, 1.02)); window(m, w * .5 + 2.4, 1.0, 1.2 - (d - 2.4) / 2, 1.1, 1.3, far, frame=TEAL)
        far or [m.rod((x, h - .55, z + .1), (x, h - .55, z - .55), .11, .11, 6, VIGA) for x in np.arange(-w / 2 + .8, w / 2 - .4, 1.15)]; [window(m, x, 1.05, z, 1.25, 1.35, far, frame=TEAL) for x in (-w * .34, w * .34)]; [window(m, sx * w / 2, 1.05, 0, 1.2, 1.3, far, sx, 1, frame=TEAL) for sx in ((-1,) if wing else (-1, 1))]; face(m, -.7, .7, .05, 2.45, z - .03, VIGA); face(m, -.56, .56, .08, 2.32, z - .05, TEAL)
        if ramada: [m.rod((x, 0, z - 2.7), (x, 2.7, z - 2.7), .13, .11, 7, VIGA) for x in np.linspace(-w * .42, w * .42, 4)]; m.box(0, 2.66, z - 2.7, w * .9, .2, .2, VIGA); [m.box(x, 2.86, z - 1.5, .10, .10, 3.1, tint(VIGA, 1.25)) for x in np.linspace(-w * .43, w * .43, 5 if far else 19)]; m.box(0, -.8, z - 1.5, w * .92, .86, 3.0, CLAY)
        for x in (-w * .2, w * .2): m.lathe(x, .06, z - .6, [(.18, 0), (.34, .3), (.30, .55), (.22, .62), (.26, .68)], (10, 6)[min(1, far)], CLAY); far or leafs(m, x, .95, z - .6, .38, .34, .38, 50, far, '#4a6d30', .10, ['#e8327a', '#f05a9a'])
        return m
    return f
for n, a in {'adobea': (11, 9, 3.6, ADOBE, 71), 'adobeb': (9, 8, 3.4, ADOBE2, 72, True, False), 'adobec': (12, 9, 3.9, ADOBE3, 73, False)}.items(): thing(n, 620, 0)(adobe(*a))
@thing('mission', 1100, 0)
def mission(far):      # a white desert church: two bell towers, one never finished, a carved brown front between them
    m = M(75); W_ = '#f1ebdd'; T = '#a87850'; m.box(0, -1.5, 9, 13, 11.5, 22, W_); m.lathe(0, 10, 13, [(4.6, 0), (4.4, 1.4), (3.4, 3.0), (1.7, 4.0), (.01, 4.3)], (18, 9)[min(1, far)], W_)
    for sx in (-1, 1): m.box(sx * 6.6, -1.5, -2.6, 5.0, 14.5, 5.0, W_); m.box(sx * 6.6, 13, -2.6, 5.5, .4, 5.5, W_); m.lathe(sx * 6.6, 13.4, -2.6, [(2.2, 0), (2.2, 3.4), (2.5, 3.5), (2.5, 3.8)], 8, W_); [face(m, sx * 6.6 - .55, sx * 6.6 + .55, 14.0, 16.2, -2.6 - 2.24, '#4a3a30')]; [m.box(sx * 6.6 + a * 2.05, 14.0, -2.6, .1, 2.2, 1.0, '#4a3a30') for a in (-1, 1)]
    m.lathe(-6.6, 17.2, -2.6, [(2.0, 0), (1.9, .9), (1.2, 2.0), (.3, 2.6), (.25, 3.2), (.01, 3.3)], (14, 8)[min(1, far)], W_); m.box(0, 0, -2.35, 7.2, 10.4, .8, T); m.lathe(0, 10.4, -2.35, [(3.4, -.4), (3.4, .4)], 18, T, axis=(0, 0, 1)); [m.lathe(x, y, -2.95, [(.22, 0), (.30, .3), (.2, .5), (.24, 3.2), (.34, 3.6)], 8, tint(T, 1.12)) for x in (-2.9, -1.7, 1.7, 2.9) for y in (.2, 5.0)]; m.box(0, 4.3, -2.9, 7.0, .5, .5, tint(T, 1.1)); m.box(0, 9.1, -2.9, 7.0, .5, .5, tint(T, 1.1)); face(m, -1.1, 1.1, .1, 3.6, -2.80, VIGA); face(m, -.8, .8, 5.4, 8.2, -2.80, '#4a3a30'); face(m, -1.0, 1.0, 5.2, 5.4, -3.0, TEAL); return m
@thing('motel', 620, 0)
def motel(far):      # a tall sign of the fifties: a green cactus in a cowboy hat over the name
    m = M(77); [m.box(x, -.5, 0, .3, 9.4, .3, '#8a9aa0') for x in (-1.6, 1.6)]; m.box(0, 3.7, 0, 6.0, 1.9, .5, '#c8443a'); m.box(0, 3.85, 0, 5.7, 1.6, .54, '#f4e6c4'); write(m, 'DESERT INN', 0, 4.32, -.30, .85, '#b8322c', most=5.2); m.box(0, 2.6, 0, 3.6, .85, .4, TEAL); write(m, 'POOL', 0, 2.78, -.24, .5, '#f4e6c4', most=3); G = '#4f9a5a'
    m.box(0, 5.8, 0, 1.0, 4.2, .4, G); m.lathe(0, 10.0, -.2, [(.5, 0), (.5, .4), (.01, .4)], 14, G, axis=(0, 0, 1)); [(m.box(s * 1.35, y, 0, .6, 1.7, .36, G), m.box(s * .85, y, 0, 1.0, .55, .36, G)) for s, y in ((-1, 7.0), (1, 7.7))]; m.box(0, 10.05, 0, 2.2, .18, .5, '#d9b45a'); m.box(0, 10.2, 0, 1.15, .8, .42, '#d9b45a'); return m


def pads(m, x, z, k, seed, far, fruit=True):      # a clump of prickly pear
    r = np.random.default_rng(seed); g = ('#7a9a58', '#8aa866', '#6d8c52')
    for i in range(16 if not far else 7):
        a, e = r.uniform(0, 6.3), r.uniform(.1, .8); lv = i % 3; R = k * r.uniform(.20, .29); X, Y, Z = x + math.cos(a) * e * k, k * (.18 + .33 * lv + r.uniform(0, .1)), z + math.sin(a) * e * k; t = r.uniform(0, 3.14); u = np.array([math.cos(t), 0, math.sin(t)]); v = np.array([.3 * math.cos(a), .95, .3 * math.sin(a)]); q = np.cross(u, v); n = 8 if not far else 5
        ring_ = [np.array([X, Y, Z]) + (u * math.cos(b) * .82 + v * math.sin(b)) * R for b in (2 * math.pi * j / n for j in range(n))]; c = np.array([X, Y, Z])
        for sd in (-1, 1): m.add([c + q * sd * R * .16] + ring_, [q * sd] * (n + 1), rgb(g[i % 3]) * (.8 + .3 * r.random()), [j for h in range(n) for j in ((0, h + 1, (h + 1) % n + 1) if sd > 0 else (0, (h + 1) % n + 1, h + 1))])
        if fruit and lv == 2 and not far: [m.ball(*(c + (u * math.cos(b) * .82 + v * math.sin(b)) * R * 1.12), R * .20, '#c0305a' if i % 2 else '#f0c030', 5, sy=1.3) for b in (1.0, 1.6, 2.2)]
@thing('pear', 150)
def pear(far): m = M(80); pads(m, 0, 0, 1.25, 4, far); pads(m, .9, .5, .85, 9, far, False); return m
@thing('barrel', 130)
def barrel(far):      # three barrel cacti with a crown of orange flowers
    m = M(81); r = (18, 8)[min(1, far)]
    for x, z, k in ((0, 0, .62), (.95, .3, .42), (-.7, .55, .36)):
        m.lathe(x, -.1, z, [(.62 * k * 1.1, 0), (k * .92, .5 * k), (k * .95, 1.3 * k), (k * .7, 2.0 * k), (k * .3, 2.25 * k)], r, '#6f8f4a'); far or [m.rod((x + math.cos(a) * k * .90, .1 * k, z + math.sin(a) * k * .90), (x + math.cos(a) * k * .74, 1.86 * k, z + math.sin(a) * k * .74), .03, .03, 3, '#d9a878') for a in np.linspace(0, 6.28, 15)[:-1]]; [m.ball(x + math.cos(a) * k * .42, 2.2 * k, z + math.sin(a) * k * .42, .13 * k + .03, '#f08a2a' if j % 2 else '#f0c030', 5) for j, a in enumerate(np.linspace(0, 6.28, 9)[:-1])]
    return m
@thing('cholla', 130)
def cholla(far):      # golden, bristling, branching
    m = M(82); r = np.random.default_rng(5); m.rod((0, -.1, 0), (0, 1.0, 0), .13, .11, 7, '#5a4632')
    for i in range(26 if not far else 9): a, y = r.uniform(0, 6.3), r.uniform(.8, 1.9); p = np.array([math.cos(a) * .16, y, math.sin(a) * .16]); q = p + np.array([math.cos(a) * r.uniform(.3, .62), r.uniform(.05, .5), math.sin(a) * r.uniform(.3, .62)]); m.rod(p, q, .085, .10, 6, tint('#d8cf8a', .8 + .35 * r.random())); m.ball(*q, .11, '#e6dfa2', 6)
    return m


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/lemmon/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Mount Lemmon: tools/lemmon/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out); print(os.path.getsize(out) // 1024, 'KB')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
