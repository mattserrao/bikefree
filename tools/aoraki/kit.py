#!/usr/bin/env python3
"""The things of this road as one street kit (scene "roadKit"): low dark lodges with iron roofs, an alpine hut, a café, the airfield's ski planes, hangar and wind sock, a sheep station's yards, wind pump, water tank and wool bales, a stone chapel by the lake, a jetty, climbers' tents,
a painter at his easel, kea on a car. Two levels each. No real brands, no Māori patterns.      python3 tools/aoraki/kit.py [-v]      → models/aoraki/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from britain import kit as B
from linncove.kit import lump, person, hue
from pittsburgh_kit import M, two, rgb
from kit import cards
EXTRA, REACH, FOOT = {}, {}, {}
BOARD, BOARDL, IRON, IRONR, IRONG, STONE, STONEL, GLASS, WARM, WOOD, WOODD, WHITE, STEEL, BLACK = '#4b3f35', '#6d5a48', '#5a6468', '#7c3a30', '#46584c', '#77756e', '#94918a', '#33495a', '#f2c987', '#9a8468', '#6a5846', '#f0eee6', '#a5abad', '#24272a'


def thing(name, reach=160, foot=.5):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def roof(m, x, z0, z1, w, eave, ridge, col, far, over=.7, ribs=.62):      # a gabled iron roof whose ridge runs along z, from z0 to z1, w wide; ribbed
    for sd in (-1, 1):
        a, b = (x, ridge), (x + sd * (w / 2 + over), eave - over * (ridge - eave) / (w / 2)); q = [(b[0], b[1], z0 - over), (b[0], b[1], z1 + over), (a[0], a[1], z1 + over), (a[0], a[1], z0 - over)]; m.quad(*(q if sd < 0 else q[::-1]), col, gloss=.25, both=True)
        if not far:
            for k in range(int((z1 - z0 + 2 * over) / ribs) + 1): z = z0 - over + k * ribs; m.rod((b[0], b[1] + .03, z), (a[0], a[1] + .03, z), .035, .035, 3, hue(col, '#1f2426', .22))
        m.box((x + b[0]) / 2, 0, 0, .001, .001, .001, col)
    m.box(x, ridge - .02, (z0 + z1) / 2, .34, .12, z1 - z0 + 2 * over, hue(col, '#1f2426', .25))


def gable(m, x, z, w, foot, eave, ridge, col, face=-1):      # its end wall, looking along −z (face −1) or +z
    v = [(x - w / 2, foot, z), (x + w / 2, foot, z), (x + w / 2, eave, z), (x, ridge, z), (x - w / 2, eave, z)]; I = [0, 2, 1, 0, 3, 2, 0, 4, 3] if face < 0 else [0, 1, 2, 0, 2, 3, 0, 3, 4]; m.add(v, [(0, 0, face)] * 5, rgb(col), I)


def pane(m, x, y, z, w, h, far, face=-1, lit=0, bars=2, frame=WOODD):      # a window on a wall along x, looking along −z or +z
    s = face; m.box(x, y, z + s * .03, w + .18, h + .18, .06, frame); m.box(x, y + .09, z + s * .07, w, h, .05, hue(GLASS, WARM, .75 if lit else 0), glow=.35 if lit else 0, gloss=.9)
    if not far: m.box(x, y + .09 + h * .46, z + s * .098, w, h * .54, .012, hue('#9db6c4', '#e2c892', .75 if lit else 0), gloss=.9); m.quad((x - w * .42, y + .1, z + s * .108), (x - w * .16, y + .1, z + s * .108), (x + w * .34, y + h * .98, z + s * .108), (x + w * .12, y + h * .98, z + s * .108), hue('#8aa4b2', '#d8bd86', .75 if lit else 0), both=True)
    if not far: [m.box(x - w / 2 + w * k / bars, y + .09, z + s * .10, .07, h, .04, frame) for k in range(1, bars)]


def side(m, x, y, z, w, h, far, face=1, lit=0):      # a window on a wall along z, looking along x
    m.box(x + face * .03, y, z, .06, h + .18, w + .18, WOODD); m.box(x + face * .07, y + .09, z, .05, h, w, hue(GLASS, WARM, .75 if lit else 0), glow=.35 if lit else 0, gloss=.9)


def boards(m, x0, x1, y0, y1, z, col, far, face=-1, step=.42):      # upright boarding on a wall along x
    if far: return
    n = int((x1 - x0) / step); [m.box(x0 + (k + .5) * (x1 - x0) / n, y0, z + face * .015, .05, y1 - y0, .03, hue(col, '#1d1a17', .30)) for k in range(n)]


def chimney(m, x, z, y0, y1, far, w=1.0): m.box(x, y0, z, w, y1 - y0, w * .8, STONE); m.box(x, y1, z, w * 1.15, .16, w * .95, STONEL)


def wing(m, x, w, z0, z1, eave, ridge, wall, iron, far, big=True, seed=0):      # one gabled wing: a stone foot, dark boards, a glazed gable to the road (−z)
    d = z1 - z0; zc = (z0 + z1) / 2; m.box(x, -1.4, zc, w, 2.3, d, STONE); m.box(x, .9, zc, w - .06, eave - .9, d - .06, wall); [gable(m, x, z, w, eave - .1, eave, ridge, wall, f) for z, f in ((z0, -1), (z1, 1))]; boards(m, x - w / 2, x + w / 2, .9, eave, z0, wall, far); roof(m, x, z0, z1, w, eave, ridge, iron, far)
    if big:
        k = 3 if w > 7 else 2; g = (w - 1.6) / k
        for i in range(k):
            xx = x - (w - 1.6) / 2 + (i + .5) * g; pane(m, xx, .55, z0, g - .35, 2.3, far, lit=(i + seed) % 3 == 0); h = max(.9, (ridge - 3.4) * (1 - abs(xx - x) / (w / 2)) * .9 - .3); pane(m, xx, 3.35, z0, g - .35, h, far, lit=(i + seed) % 4 == 1)
        m.box(x, 3.02, z0 - .55, w - .6, .14, 1.2, WOODD); [m.box(x + q * (w / 2 - .5), 0, z0 - 1.0, .16, 3.0, .16, WOODD) for q in (-1, 1)]
    for sd in (-1, 1):
        for i in range(max(1, int(d / 3.4))): side(m, x + sd * w / 2, 1.35, z0 + (i + .5) * d / max(1, int(d / 3.4)), 1.5, 1.35, far, sd, (i + seed) % 3 == 0)


def lodge(n, w, gap, iron, wall, seed=1, link=4.4):      # n gabled wings joined by a long low part
    def f(far):
        m = M(seed); L = n * w + (n - 1) * gap; x0 = -L / 2 + w / 2; d = 10.5
        m.box(0, -1.4, 1.5, L - 1, 2.2, d - 3, STONE); m.box(0, .8, 1.5, L - 1, link - .8, d - 3, hue(wall, BOARDL, .4)); m.box(0, link, 1.5, L - .4, .22, d - 2, iron)
        for k in range(n - 1): x = x0 + w / 2 + gap / 2 + k * (w + gap); boards(m, x - gap / 2, x + gap / 2, .9, link, 1.5 - (d - 3) / 2, BOARDL, far); pane(m, x, 1.0, 1.5 - (d - 3) / 2, gap - 1.2, 1.9, far, lit=k % 2 == 0, bars=3); pane(m, x, 1.1, 1.5 + (d - 3) / 2, gap - 1.4, 1.5, far, face=1)
        for k in range(n): wing(m, x0 + k * (w + gap), w, -d / 2, d / 2, 4.6 + .3 * (k % 2), 8.0 + .7 * ((k + seed) % 2), wall, iron, far, seed=k + seed)
        chimney(m, x0 + w * .32, 1.0, 5, 9.2, far); return m
    return f


thing('ak_lodge', 700, .3)(lodge(3, 9.4, 6.0, IRONG, BOARD, 1)); thing('ak_lodgeb', 700, .3)(lodge(2, 8.6, 7.6, IRONR, BOARDL, 2)); thing('ak_lodgec', 700, .3)(lodge(4, 7.4, 4.2, IRON, BOARD, 3))


@thing('ak_chalet', 480, .3)
def chalet(far): m = M(11); wing(m, 0, 7.4, -4.6, 4.6, 3.1, 7.3, BOARDL, IRONR, far, seed=1); chimney(m, 2.2, 1.6, 3.4, 8.1, far, .8); m.box(0, -.4, -6.0, 7.0, .55, 2.8, WOOD); return m
@thing('ak_chaletb', 480, .3)
def chaletb(far): m = M(12); wing(m, 0, 7.0, -4.4, 4.4, 2.7, 6.9, '#5c5148', IRON, far, seed=2); m.box(0, -.4, -5.8, 6.6, .55, 2.8, WOOD); return m
@thing('ak_motel', 480, .3)
def motel(far):      # single-storey rooms in a row under one long roof, a veranda along the front
    m = M(13); L, d = 27., 7.; m.box(0, -1.2, 0, L, 1.5, d, STONE); m.box(0, .3, 0, L, 2.5, d, BOARD); boards(m, -L / 2, L / 2, .3, 2.8, -d / 2, BOARD, far)
    for sd in (-1, 1): z = sd * (d / 2 + (1.9 if sd < 0 else .6)); y = 2.55 if sd < 0 else 2.75; q = [(-L / 2 - .6, y, z), (L / 2 + .6, y, z), (L / 2 + .6, 5.0, 0), (-L / 2 - .6, 5.0, 0)]; m.quad(*(q if sd > 0 else q[::-1]), IRON, gloss=.25, both=True); not far and [m.rod((x, y + .03, z), (x, 5.03, 0), .035, .035, 3, '#414a4d') for x in np.arange(-L / 2, L / 2 + .1, .75)]
    for sx in (-1, 1): m.add([(sx * L / 2, 2.8, -d / 2), (sx * L / 2, 2.8, d / 2), (sx * L / 2, 5.0, 0)], [(sx, 0, 0)] * 3, rgb(BOARDL), [0, 1, 2, 0, 2, 1])
    for k in range(6): x = -L / 2 + (k + .5) * L / 6; pane(m, x + .7, .75, -d / 2, 2.0, 1.55, far, lit=k in (1, 4)); m.box(x - 1.35, .3, -d / 2 - .04, .95, 2.05, .08, ('#a5482e', '#2f5d6a')[k % 2]); m.box(x - L / 12, .3, -d / 2 - 1.5, .13, 2.3, .13, WOODD); pane(m, x, 1.1, d / 2, 1.3, 1.0, far, face=1)
    m.box(0, .05, -d / 2 - 1.0, L, .28, 2.0, WOOD); return m
@thing('ak_cafe', 420, .3)
def cafe(far):      # glass and timber, a deck with tables under red umbrellas
    m = M(14); wing(m, -4.2, 8.4, -4.5, 4.5, 3.2, 6.9, BOARDL, IRONG, far, seed=0); m.box(5.2, -1.2, 0, 10.6, 4.4, 7.6, BOARD); m.box(5.2, 3.2, 0, 11.4, .22, 8.6, IRONG); [pane(m, 1.9 + k * 2.55, .55, -3.8, 2.2, 2.1, far, lit=k % 2, bars=2) for k in range(4)]; m.box(3.0, -.5, -7.4, 15., .6, 6.0, WOOD); m.box(5.2, 3.45, -3.9, 5.2, .95, .12, '#f0e6cc'); not far and B.face(m, 'CAFE', 5.2, 3.6, -3.98, .62, BOARD)
    for k, (x, z) in enumerate(((-1.5, -7.6), (2.4, -8.0), (6.2, -7.4), (9.2, -8.2))): s = 8 if not far else 5; m.rod((x, .1, z), (x, 2.6, z), .035, .035, 4, WHITE); m.lathe(x, 2.05, z, [(1.5, 0), (.02, .62)], s, ('#c23a2c', '#e8dcc0')[k % 2]); m.lathe(x, .8, z, [(.55, 0), (.55, .05), (.01, .06)], s, WOODD); not far and [m.box(x + math.cos(a) * .95, .1, z + math.sin(a) * .95, .42, .45, .42, WOODD) for a in (.4, 2.5, 4.6)]
    return m
@thing('ak_hut', 460, .3)
def hut(far):      # the alpine club's: rough stone, a red roof, snow poles against its wall
    m = M(15); w, d = 12., 7.; m.box(0, -1.4, 0, w, 4.3, d, STONE)
    if not far:
        for k in range(120): x, y = m.R.uniform(-w / 2 + .4, w / 2 - .4), m.R.uniform(.0, 2.6); m.box(x, y, -d / 2 - .02, m.R.uniform(.35, .8), m.R.uniform(.18, .34), .06, hue(STONE, STONEL if k % 2 else '#5a5954', m.R.random()))
    for sd in (-1, 1): z = sd * (d / 2 + .7); q = [(-w / 2 - .6, 2.55, z), (w / 2 + .6, 2.55, z), (w / 2 + .6, 6.0, 0), (-w / 2 - .6, 6.0, 0)]; m.quad(*(q if sd > 0 else q[::-1]), '#a5372a', gloss=.3, both=True)
    for sx in (-1, 1): m.add([(sx * w / 2, 2.9, -d / 2), (sx * w / 2, 2.9, d / 2), (sx * w / 2, 6.0, 0)], [(sx, 0, 0)] * 3, rgb(BOARDL), [0, 1, 2, 0, 2, 1])
    [pane(m, x, 1.0, -d / 2 - .04, 1.5, 1.2, far, lit=x < 0) for x in (-3.8, 3.8)]; m.box(0, -.1, -d / 2 - .1, 1.2, 2.3, .14, '#2f5d4a'); chimney(m, 4.0, 1.2, 3.0, 7.0, far); m.box(-2.2, -.1, -d / 2 - .8, 1.9, .5, .5, WOOD); [m.rod((1.3 + .22 * k, 0, -d / 2 - .5), (1.2 + .22 * k, 2.4, -d / 2 - .1), .03, .03, 4, ('#c23a2c', '#e0b32e', WHITE)[k % 3]) for k in range(5)]; return m
@thing('ak_shed', 380, .3)
def shed(far): m = M(16); w, d = 9., 7.; m.box(0, -1, 0, w, 4.1, d, IRONG); [m.box(-w / 2 + (k + .5) * .45, -.2, -d / 2 - .02, .06, 3.2, .05, '#3a4a40') for k in range(20 if not far else 0)]; roof(m, 0, -d / 2, d / 2, w, 3.1, 5.0, IRON, far, .4); [gable(m, 0, z, w, 3.0, 3.1, 5.0, IRONG, f) for z, f in ((-d / 2, -1), (d / 2, 1))]; m.box(-1.6, -.1, -d / 2 - .06, 3.6, 2.8, .10, '#6d7a72'); m.box(2.9, -.1, -d / 2 - .06, 1.0, 2.1, .10, WHITE); return m


# ------------------------------------------------------------------------------------------------ the airfield
def plane(col, col2):
    def f(far):      # a high-winged ski plane, 11 m long, nose to −z, 13 m of wing
        m = M(21); s = 12 if not far else 7; y = 1.75; m.lathe(0, y, -4.6, [(.12, 0), (.52, .25), (.66, .9), (.80, 2.2), (.82, 4.2), (.55, 6.6), (.22, 9.4), (.05, 9.9)], s, col, gloss=.5, axis=(0, .012, 1)); m.box(0, y + .28, -1.6, 1.38, .62, 2.9, GLASS, gloss=.9); m.box(0, y + .88, -1.4, 1.40, .10, 3.1, col)
        m.box(0, y + .98, -1.5, 13.4, .17, 1.75, col); [m.box(q * 6.2, y + .985, -1.5, 1.1, .175, 1.76, col2) for q in (-1, 1)]; [m.rod((q * .62, y - .45, -1.3), (q * 3.2, y + .98, -1.4), .06, .05, 5, col2) for q in (-1, 1)]
        m.box(0, y + .05, 4.9, 4.6, .10, 1.05, col); m.add([(-.05, y + .1, 4.1), (-.05, y + .1, 5.5), (-.05, y + 1.9, 5.7), (-.05, y + 1.9, 5.0)], [(-1, 0, 0)] * 4, rgb(col2), [0, 1, 2, 0, 2, 3]); m.add([(.05, y + .1, 4.1), (.05, y + .1, 5.5), (.05, y + 1.9, 5.7), (.05, y + 1.9, 5.0)], [(1, 0, 0)] * 4, rgb(col2), [0, 2, 1, 0, 3, 2])
        m.lathe(0, y - .06, -1.9, [(.835, 0), (.835, .28)], s, col2, axis=(0, 0, 1)) if not far else None
        for q in (-1, 1): m.rod((q * .5, y - .5, -1.2), (q * 1.25, .34, -1.3), .06, .05, 5, STEEL); m.box(q * 1.25, .10, -1.5, .42, .08, 2.7, WHITE); m.rod((q * 1.25, .14, -2.8), (q * 1.25, .42, -3.2), .05, .05, 4, WHITE); m.lathe(q * 1.25 - .12, .34, -1.3, [(.10, 0), (.34, .02), (.34, .22), (.10, .24)], s, BLACK, axis=(1, 0, 0))
        m.rod((0, y - .5, -3.6), (0, .30, -3.9), .05, .05, 5, STEEL); m.box(0, .08, -4.0, .32, .07, 1.5, WHITE); m.box(0, y - 1.2, -4.76, .16, 2.4, .05, BLACK); m.lathe(0, y, -4.9, [(.03, 0), (.20, .16), (.24, .34)], s, col2, axis=(0, 0, 1)); return m
    return f
thing('ak_plane', 700, .6)(plane('#c8322a', '#f2efe6')); thing('ak_planeb', 700, .6)(plane('#f2efe6', '#2f6aa0'))
@thing('ak_heli', 520, .6)
def heli(far):
    m = M(22); s = 12 if not far else 7; Y = '#e0a92a'; m.lathe(0, 1.55, -2.1, [(.10, 0), (.62, .35), (.86, 1.2), (.82, 2.4), (.35, 3.6), (.16, 4.4), (.12, 7.6)], s, Y, gloss=.5, axis=(0, .02, 1)); m.lathe(0, 1.62, -2.0, [(.30, .05), (.70, .5), (.88, 1.25)], s, GLASS, gloss=.9, axis=(0, .06, 1)); m.box(0, 2.35, .2, .5, .5, 1.3, BLACK); m.rod((0, 2.8, .2), (0, 3.15, .2), .06, .06, 5, STEEL); m.box(0, 3.12, .2, 10.4, .04, .28, BLACK, yaw=.5); m.box(0, 1.9, 5.3, .06, 1.2, .5, BLACK); m.box(.12, 1.95, 5.5, .05, 1.5, .12, STEEL, yaw=0)
    for q in (-1, 1): m.rod((q * 1.0, .12, -1.9), (q * 1.0, .12, 1.9), .06, .06, 5, BLACK); [m.rod((q * .5, 1.0, z), (q * 1.0, .12, z), .05, .05, 4, BLACK) for z in (-1.0, 1.0)]
    return m
@thing('ak_hangar', 700, .3)
def hangar(far):      # an arched hangar of ribbed iron, open to −z
    m = M(23); W, D, H = 19., 16., 7.2; n = 18 if not far else 9; A = [(math.cos(math.pi * (1 - k / n)) * W / 2, max(0, math.sin(math.pi * k / n)) ** .72 * H) for k in range(n + 1)]
    for (a, b), (c, d) in zip(A, A[1:]): q = [(a, b, -D / 2), (c, d, -D / 2), (c, d, D / 2), (a, b, D / 2)]; m.quad(*q[::-1], hue(STEEL, '#7d8a8c', .4), gloss=.3, both=True)
    if not far: [m.rod((a, b, z), (c, d, z), .06, .06, 3, '#7f898b') for z in np.arange(-D / 2, D / 2 + .1, 1.6) for (a, b), (c, d) in zip(A, A[1:])]
    m.add([(0, 0, D / 2)] + [(a, b, D / 2) for a, b in A], [(0, 0, 1)] * (n + 2), rgb('#8d9698'), [j for k in range(1, n + 1) for j in (0, k + 1, k)]); m.add([(0, 0, D / 2 - .1)] + [(a, b, D / 2 - .1) for a, b in A], [(0, 0, -1)] * (n + 2), rgb('#4a5254'), [j for k in range(1, n + 1) for j in (0, k, k + 1)]); m.box(0, -.5, 0, W - .5, .55, D, '#8f8d86'); m.box(0, 5.6, -D / 2 - .06, 9.0, 1.0, .12, '#c8322a'); not far and B.face(m, 'SKI PLANES', 0, 5.8, -D / 2 - .14, .62, WHITE); return m
@thing('ak_office', 420, .3)
def office(far): m = M(24); m.box(0, -1, 0, 11, 3.9, 6, WHITE); m.box(0, 2.9, 0, 12.2, .22, 7.4, '#c8322a'); [pane(m, -3.9 + 2.6 * k, .7, -3, 2.1, 1.5, far, frame='#b9b6ae') for k in range(4)]; m.box(3.2, 3.1, 0, 3.4, 2.4, 3.4, WHITE); [pane(m, 3.2, 3.7, -1.7, 2.9, 1.4, far, bars=3, frame='#b9b6ae')]; [side(m, 3.2 + q * 1.7, 3.7, 0, 2.9, 1.4, far, q) for q in (-1, 1)]; m.box(3.2, 5.5, 0, 4.0, .18, 4.0, '#c8322a'); return m
@thing('ak_sock', 420, .2)
def sock(far): m = M(25); m.rod((0, 0, 0), (0, 6.6, 0), .07, .05, 6, WHITE); [m.lathe(.1 + .62 * k, 6.45 - .05 * k * k, 0, [(.36 - .05 * k, 0), (.31 - .05 * k, .64)], 9 if not far else 6, ('#e2622a', WHITE)[k % 2], axis=(1, -.10 * k, 0)) for k in range(5)]; return m


# ------------------------------------------------------------------------------------------------ the sheep station
def rails(m, a, b, far, h=1.15, n=4):      # a stretch of timber railing
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); k = max(1, round(L / 2.4)); [m.box(*(lambda p: (p[0], -.4, p[1]))(a + (b - a) * i / k), .16, h + .5, .16, WOODD) for i in range(k + 1)]; ys = [h * (j + .8) / n for j in range(n)] if not far else [h * .5, h * .95]; c = (a + b) / 2; [m.box(c[0], y, c[1], L, .13, .05, WOOD, yaw=-math.atan2(b[1] - a[1], b[0] - a[0])) for y in ys]
def ewe(m, x, z, yaw, far, k=1.):
    n = 8 if not far else 5; c, s = math.cos(yaw), math.sin(yaw); T = lambda a, b, d: (x + (a * c + d * s) * k, b * k, z + (-a * s + d * c) * k); m.rod(T(0, .62, -.42), T(0, .62, .42), .27 * k, .27 * k, n, '#ded6c2'); m.ball(*T(0, .62, -.42), .27 * k, '#ded6c2', n); m.ball(*T(0, .62, .42), .27 * k, '#d6cdb8', n); m.rod(T(0, .78, -.55), T(0, .80, -.84), .12 * k, .08 * k, 6, '#ece4d4'); [m.rod(T(q * .14, .45, v), T(q * .14, 0, v), .045 * k, .035 * k, 4, '#b9ab94') for q in (-1, 1) for v in (-.3, .3)]
@thing('ak_yards', 420, .2)
def yards(far):      # the yards: pens of timber rails, a race, thirty sheep in them, a farmer on the rail
    m = M(31); [rails(m, a, b, far) for a, b in (((-11, -6), (11, -6)), ((-11, 6), (11, 6)), ((-11, -6), (-11, 6)), ((11, -6), (11, 6)), ((-3, -6), (-3, 6)), ((4, -6), (4, 6)), ((4, 0), (11, 0)), ((-3, 1.2), (4, 1.2)), ((-3, 2.4), (4, 2.4)))]; R = np.random.default_rng(5)
    for x0, x1, z0, z1, n in ((-10, -4, -5, 5, 15), (5, 10, -5, -1, 8), (5, 10, 1, 5, 7)):
        P = []
        for _ in range(400):
            p = (R.uniform(x0, x1), R.uniform(z0, z1))
            if len(P) < n and all(math.hypot(p[0] - q[0], p[1] - q[1]) > 1.25 for q in P): P.append(p); ewe(m, *p, R.uniform(0, 6.28), far, R.uniform(.95, 1.1))
    person(m, .6, -3.2, .3, far, '#3f5a70', '#4a4238', '#8d7a58', arms=((-.5, 1.3, -.3), (.4, 1.0, -.2))); person(m, -2.2, -7.2, 3.0, far, '#a5482e', '#3b4250', '#c9b48a', arms=((-.35, 1.2, -.3), (.35, 1.2, -.3))); return m
@thing('ak_pump', 480, .3)
def pump(far):      # the wind pump's tower; its wheel turns by itself (ak_wheel)
    m = M(32); H = 9.; [m.rod((sx * 1.25, -.3, sz * 1.25), (sx * .16, H, sz * .16), .06, .045, 4, STEEL) for sx in (-1, 1) for sz in (-1, 1)]
    for k in range(5): q, w = 1.25 - 1.09 * k * 1.8 / H, 1.25 - 1.09 * (k + 1) * 1.8 / H; y, v = k * 1.8, (k + 1) * 1.8; [(m.rod((-q, y, s * q), (q, y, s * q), .03, .03, 3, STEEL), m.rod((s * q, y, -q), (s * q, y, q), .03, .03, 3, STEEL), not far and m.rod((-q, y, s * q), (w, v, s * w), .02, .02, 3, STEEL)) for s in (-1, 1)]
    m.rod((0, H, -.4), (0, H, 2.6), .06, .05, 5, STEEL); m.quad((0, H - .55, 1.9), (0, H - .75, 3.3), (0, H + .75, 3.3), (0, H + .55, 1.9), '#c23a2c', both=True); return m
@thing('ak_wheel', 480, 0)
def wheel(far): m = M(33); n = 18 if not far else 12; m.ring(0, 0, 0, 1.75, .03, 20 if not far else 12, STEEL); [(lambda a: m.quad((math.cos(a) * .5, math.sin(a) * .5, -.05), (math.cos(a) * 1.8, math.sin(a) * 1.8, -.12), (math.cos(a + .24) * 1.8, math.sin(a + .24) * 1.8, .10), (math.cos(a + .2) * .5, math.sin(a + .2) * .5, .05), '#c9cdcc', both=True))(k * math.tau / n) for k in range(n)]; m.ball(0, 0, -.1, .16, BLACK, 7); return m
@thing('ak_tank', 420, .4)
def tank(far): m = M(34); s = 18 if not far else 9; m.lathe(0, -.3, 0, [(1.75, 0), (1.75, 2.9), (1.62, 3.0), (.01, 3.35)], s, '#8d9a94'); not far and [m.ring(0, .3 + .55 * k, 0, 1.76, .035, s, '#74807a', axis=(0, 1, 0)) for k in range(5)]; m.box(3.1, -.2, 0, 2.6, .75, 1.1, '#7f7d75'); m.box(3.1, .5, 0, 2.3, .03, .85, '#4a7f88', gloss=.9); return m
@thing('ak_bales', 320, .5)
def bales(far):      # wool bales on a flat trailer
    m = M(35); m.box(0, .75, 0, 2.3, .14, 5.6, WOOD); [m.lathe(q * 1.05 - .12, .42, z, [(.1, 0), (.42, .02), (.42, .22), (.1, .24)], 10 if not far else 6, BLACK, axis=(1, 0, 0)) for q in (-1, 1) for z in (.6, 1.6)]; m.rod((0, .7, -2.8), (0, .45, -4.2), .06, .06, 4, STEEL)
    for k in range(8): x, z, y = (-.58, .58)[k % 2], -1.9 + 1.25 * (k // 2), .89; m.box(x, y, z, 1.05, 1.0, 1.15, hue('#e6dcc4', '#cbbf9f', (k * 7 % 5) / 5)); not far and m.box(x, y + .3, z - .59, .5, .34, .02, '#3f5a70')
    m.box(0, 1.89, -.6, 1.05, .95, 1.15, '#e2d8bf'); return m
@thing('ak_fence', 170, 0)
def fence(far): m = M(36); [m.rod((x, -.35, 0), (x, 1.12, 0), .055, .05, 5 if not far else 4, WOOD) for x in (-2.5, 0)]; [m.box(0, y, 0, 5.05, .022, .022, '#8c9294') for y in ((.18, .36, .54, .72, .90, 1.06) if not far else (.4, 1.0))]; return m      # 5 m of post and wire along x
@thing('ak_post', 260, .3)
def post(far):      # a milk can for a letter box, the station's name on a board
    m = M(37); m.box(0, -.3, 0, .16, 1.5, .16, WOODD); m.lathe(0, 1.2, -.35, [(.01, 0), (.24, .02), (.24, .62), (.14, .74), (.16, .82), (.01, .83)], 12 if not far else 7, '#b9beb8', gloss=.3, axis=(0, 0, 1)); [m.box(q * 1.6 + 2.4, -.3, 0, .18, 2.9, .18, WOODD) for q in (-1, 1)]; m.box(2.4, 1.65, -.02, 3.7, .85, .10, WOOD); not far and B.face(m, 'MERINO', 2.4, 1.86, -.09, .42, '#2a2521'); return m
@thing('ak_hayb', 260, .5)
def hayb(far): m = M(38); s = 16 if not far else 9; [m.lathe(x - .62, y, z, [(.01, 0), (.72, .02), (.75, .1), (.75, 1.15), (.72, 1.23), (.01, 1.25)], s, c, axis=(1, 0, 0)) for x, y, z, c in ((-1.5, .72, 0, '#d3b765'), (0, .72, .1, '#c9ab58'), (1.5, .72, -.05, '#d8be70'), (-.72, 2.0, 0, '#cfb260'), (.76, 2.0, .06, '#d3b765'))]; return m


# ------------------------------------------------------------------------------------------------ the lake and the wayside
@thing('ak_chapel', 900, .3)
def chapel(far):      # a small chapel of field stones on the shore, a window behind its altar full of mountain
    m = M(41); w, d = 6.4, 11.; m.box(0, -1.6, 0, w, 4.6, d, STONE)
    if not far:
        for k in range(230): f = k % 4; u, y = m.R.uniform(-.46, .46), m.R.uniform(-.2, 2.7); c = hue('#8d877b', ('#6a6760', '#a59d8c', '#7c7468')[k % 3], m.R.random()); s, h = m.R.uniform(.4, .95), m.R.uniform(.24, .46); m.box(*((u * w, y, (-1, 1)[f] * (d / 2 + .02), s, h, .08) if f < 2 else ((-1, 1)[f - 2] * (w / 2 + .02), y, u * d, .08, h, s)), c)
    roof(m, 0, -d / 2, d / 2, w, 3.0, 6.9, '#545b5e', far, .45, .5); [gable(m, 0, z, w, 2.9, 3.0, 6.7, STONE, f) for z, f in ((-d / 2, -1), (d / 2, 1))]; m.box(0, 6.2, -d / 2 + .2, .95, 1.5, .8, STONE); m.box(0, 6.6, -d / 2 - .21, .5, .7, .05, BLACK); m.ball(0, 6.9, -d / 2 - .1, .2, '#c9a24a', 7); m.box(0, 7.7, -d / 2 + .2, 1.2, .14, 1.0, '#545b5e'); m.box(0, 7.8, -d / 2 + .2, .12, 1.0, .12, WHITE); m.box(0, 8.3, -d / 2 + .2, .6, .12, .12, WHITE)
    m.box(0, -.1, -d / 2 - .08, 1.5, 2.4, .12, '#6a3a26'); m.box(0, 2.3, -d / 2 - .08, 1.9, .24, .16, STONEL); [side(m, q * (w / 2 + .03), 1.0, z, .7, 1.6, far, q, lit=1) for q in (-1, 1) for z in (-3, 0, 3)]; pane(m, 0, 1.0, d / 2, 2.4, 2.4, far, face=1, bars=3, lit=1); m.box(0, -.35, -d / 2 - 1.2, 2.6, .4, 2.2, STONEL); return m
@thing('ak_wall', 260, 0)
def wall(far):      # 4 m of a low field-stone wall
    m = M(42); m.box(0, -.4, 0, 4.05, 1.1, .5, '#6a6760')
    if not far: [m.box(-2 + (k % 9 + .5) * .45, -.05 + .25 * (k // 9), sd * .24, m.R.uniform(.34, .44), .22, .10, hue('#8d877b', ('#6a6760', '#a59d8c')[k % 2], m.R.random())) for k in range(27) for sd in (-1, 1)]
    m.box(0, .7, 0, 4.05, .12, .62, STONEL); return m
@thing('ak_rail', 220, 0)
def lookrail(far): m = M(50); [m.box(x, -.5, 0, .17, 1.5, .17, WOODD) for x in (-2, 0)]; [m.box(0, y, 0, 4.05, .14, .07, WOOD) for y in (.38, .84)]; return m      # 4 m of a lay-by's timber rail
@thing('ak_marker', 700, .3)
def marker(far): m = M(61); m.lathe(0, -.1, 0, [(.42, 0), (.40, .12), (.10, .62), (.01, .64)], 10 if not far else 6, WHITE); return m
@thing('ak_table', 200, .4)
def table(far): m = M(51); m.box(0, .72, 0, 1.9, .07, .8, WOOD); [m.box(0, .42, q * .72, 1.9, .06, .28, WOOD) for q in (-1, 1)]; [m.box(q * .7, 0, 0, .10, .72, 1.5, WOODD) for q in (-1, 1)]; return m
@thing('ak_jetty', 420, .2)
def jetty(far):      # into the lake along −z, y 0 the water; two dinghies tied to it
    m = M(43); L = 16.; n = 26 if not far else 8; [m.box(0, .75, -L * (k + .5) / n + 2, 1.9, .08, L / n * .86, hue(WOOD, WOODD, (k * 37 % 10) / 14)) for k in range(n)]; [m.box(q * .9, -3, z, .2, 4.7, .2, WOODD) for q in (-1, 1) for z in (1.5, -3, -7.5, -12, -13.8)]
    for x, z, c, a in ((2.1, -9, '#c8322a', .08), (-2.2, -5.5, '#f0eee6', -.06)):
        for q in (-1, 1): [m.quad(*(lambda A, B_: (A, B_, (B_[0], .55, B_[2]), (A[0], .55, A[2])))(*[(x + q * w, -.05, z + v) for w, v in e]), c, both=True) for e in (((.30, 1.5), (.62, .6)), ((.62, .6), (.62, -.8)), ((.62, -.8), (.02, -2.0)))]
        m.box(x, -.02, z - .1, 1.0, .06, 2.6, WOOD); [m.box(x, .3, z + v, 1.15, .05, .26, WOODD) for v in (.7, -.5)]; m.box(x, -.05, z + 1.5, .6, .6, .06, c)
    return m
@thing('ak_painter', 300, .4)
def painter(far):      # at his easel, the white mountain on his canvas
    m = M(44); person(m, .55, .5, .25, far, '#4a6a8a', '#5a5048', '#e0cc9a', arms=((-.55, 1.35, -.55), (.35, 1.05, -.30))); [m.rod((x, 0, z), (0, 2.1, -.45), .025, .025, 4, WOOD) for x, z in ((-.65, -.75), (.6, -.75), (0, .15))]; z = -.48; m.box(-.1, .95, z, 1.5, 1.05, .05, '#e9e4d6'); f = z + .035
    q = lambda *P, c: m.quad(*[(x - .1, y + .95, f + .002 * i) for x, y in P for i in (0,)], c, both=True); q((-.7, .05), (.7, .05), (.7, 1.0), (-.7, 1.0), c='#7fb0d8'); f += .008; q((-.6, .32), (.6, .32), (.10, .92), (-.02, .92), c='#f6f8fb'); f += .008; q((-.7, .05), (.7, .05), (.7, .34), (-.7, .34), c='#5fb6bc'); f += .008; q((-.7, .05), (.7, .05), (.7, .15), (-.7, .15), c='#7a5aa8'); m.box(1.25, 0, .1, .5, .45, .4, '#7a4a2c'); return m
@thing('ak_tripod', 260, .4)
def tripod(far): m = M(45); person(m, 0, .45, 0, far, '#a5482e', '#3b4250', '#4a5a48', arms=((-.12, 1.35, -.42), (.12, 1.35, -.42))); [m.rod((x, 0, z), (0, 1.35, -.2), .02, .02, 4, BLACK) for x, z in ((-.4, -.5), (.4, -.5), (0, .15))]; m.box(0, 1.36, -.2, .22, .18, .14, BLACK); m.lathe(0, 1.45, -.28, [(.08, 0), (.10, .28)], 8, BLACK, axis=(0, 0, -1)); person(m, 1.3, .7, -.3, far, '#3f7a5a', '#5a5048', '#c9b48a', sit=0, arms=((-.35, 1.0, -.2), (.35, .95, -.15))); return m
@thing('ak_tents', 380, .4)
def tents(far):      # climbers' domes, ropes hung to dry, a stove
    m = M(46); s = 14 if not far else 8
    for x, z, r, c in ((-3.6, .4, 1.5, '#e2622a'), (0, 1.4, 1.65, '#e0b32e'), (3.8, .1, 1.45, '#2f8aa0')): m.lathe(x, 0, z, [(r, 0), (r * .97, r * .28), (r * .78, r * .58), (r * .42, r * .80), (.01, r * .88)], s, c); m.box(x, .05, z - r * .93, .85, .95, .10, hue(c, '#1d1a17', .45)); not far and [m.rod((x + math.cos(a) * r, .03, z + math.sin(a) * r), (x, r * .90, z), .025, .025, 3, WHITE) for a in (.8, 2.3, 3.9, 5.5)]
    person(m, -1.6, -1.9, .4, far, '#c8322a', '#3b4250', '#3a3f45', sit=1, arms=((-.3, .8, -.45), (.3, .8, -.45))); person(m, 1.7, -1.6, -.5, far, '#3f7a5a', '#4a4238', '#e0b32e', arms=((-.35, 1.0, -.2), (.4, 1.5, -.3))); m.box(-.3, 0, -2.3, .4, .3, .4, STEEL); [m.rod((x, 0, -.9), (x, 1.9, -.9), .03, .03, 4, STEEL) for x in (4.9, 7.3)]; m.rod((4.9, 1.85, -.9), (7.3, 1.85, -.9), .015, .015, 3, WHITE); [m.ring(5.3 + .6 * k, 1.45, -.9, .28, .05, 10 if not far else 6, ('#c8322a', '#2f8aa0', '#e0b32e')[k]) for k in range(3)]; return m
@thing('ak_climbers', 260, .4)
def climbers(far):      # two back from the ice: helmets, coiled ropes, axes on their packs
    m = M(47)
    for x, z, y, c, h in ((-.55, 0, .1, '#c8322a', '#f0eee6'), (.6, .2, -.2, '#2f6a80', '#e2622a')): T = person(m, x, z, y, far, c, '#33383e', h, arms=((-.34, .95, -.15), (.36, 1.05, -.25))); m.box(*T((0, .95, .28)), .38, .62, .26, '#3f4a3a'); m.ring(*T((0, 1.42, .42)), .2, .04, 9 if not far else 6, '#e0b32e'); m.rod(T((.12, .9, .42)), T((.2, 1.75, .46)), .02, .02, 4, STEEL); m.rod(T((.06, 1.74, .46)), T((.36, 1.72, .46)), .02, .015, 4, STEEL)
    return m


def kea(m, x, y, z, yaw, far, k=1.4, wing=0):      # the mountain parrot, a third over life size: olive, a hooked grey bill, orange under the wing
    n = 9 if not far else 6; c, s = math.cos(yaw), math.sin(yaw); T = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); G, D = '#56602c', '#45462a'
    m.rod(T(0, .17, .10), T(0, .33, -.05), .10 * k, .085 * k, n, G); m.ball(*T(0, .17, .10), .10 * k, G, n); m.ball(*T(0, .33, -.05), .085 * k, '#667034', n); m.ball(*T(0, .45, -.10), .066 * k, '#606a30', n); m.rod(T(0, .45, -.15), T(0, .44, -.21), .026 * k, .018 * k, 5, '#4a4c4c'); m.rod(T(0, .44, -.21), T(0, .38, -.225), .018 * k, .004, 4, '#33363a'); m.rod(T(0, .14, .16), T(0, .06, .38), .06 * k, .03 * k, 5, D)
    for q in (-1, 1):
        if wing: P = [T(q * .08, .36, .0), T(q * .34, .52, .02), T(q * .62, .50, .10), T(q * .30, .34, .20)]; m.quad(*P, '#d2622a', both=True); m.quad(*[(a, b + .012, d) for a, b, d in P], G, both=True)
        else: m.rod(T(q * .085, .33, -.02), T(q * .06, .13, .24), .045 * k, .02 * k, 5, D)
        m.rod(T(q * .045, .12, .03), T(q * .05, .0, .0), .016 * k, .012 * k, 4, '#4a4338')
@thing('ak_kea', 260, .3)
def keas(far): m = M(48); lump(m, (0, .25, .1), (.9, .42, .7), 5, 12 if not far else 7, '#6f726c', '#777b68', .2, topfrom=.6); kea(m, -.15, .60, .05, .4, far); lump(m, (1.35, .12, -.5), (.62, .36, .5), 6, 10 if not far else 6, '#77756d', '#7f8268', .2, topfrom=.6); kea(m, 1.35, .44, -.5, -.9, far, 1.4, 1); return m
@thing('ak_keacar', 420, .5)
def keacar(far):      # a small car whose owner is away: three kea are taking it apart
    m = M(49); c = '#3f86a8'; s = 12 if not far else 7; m.box(0, .38, 0, 1.72, .62, 4.0, c, gloss=.6); m.box(0, 1.0, .25, 1.52, .55, 2.2, GLASS, gloss=.9); m.box(0, 1.5, .25, 1.46, .07, 2.0, c, gloss=.6); [m.box(q * .76, .98, z, .06, .56, .10, c) for q in (-1, 1) for z in (-.85, .3, 1.35)]; [m.lathe(q * .88 - .12, .33, z, [(.1, 0), (.33, .02), (.33, .22), (.1, .24)], s, BLACK, axis=(1, 0, 0)) for q in (-1, 1) for z in (-1.25, 1.25)]; m.box(0, .45, -2.02, 1.6, .16, .06, '#d8d8d2'); [m.box(q * .62, .68, -2.02, .32, .16, .05, WHITE, glow=.1) for q in (-1, 1)]
    kea(m, -.3, 1.57, -.2, .3, far, 1.5); kea(m, .35, 1.57, .7, -1.2, far, 1.5, 1); kea(m, .2, 1.0, -1.5, 2.6, far, 1.45); m.rod((.2, 1.05, -1.3), (.55, 1.25, -1.05), .02, .015, 4, BLACK); m.box(-1.5, .02, -.9, .5, .03, .06, BLACK, yaw=.5); return m
@thing('ak_dogwall', 260, .2)
def dogwall(far): m = wall(far); n = len(m.V); B.dogat(m, .4, 0, far, True, 1.25); m.V = m.V[:n] + [np.asarray(v) + np.array([0, .82, 0]) for v in m.V[n:]]; return m
for n_ in ('br_gate', 'br_hurdle', 'br_collie', 'br_shepherd', 'br_quad', 'br_walkers'): EXTRA['ak' + n_[2:]] = B.EXTRA[n_] if n_ in B.EXTRA else getattr(B, n_[3:]); REACH['ak' + n_[2:]] = 230; FOOT['ak' + n_[2:]] = .4


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/aoraki/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Aoraki: tools/aoraki/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
