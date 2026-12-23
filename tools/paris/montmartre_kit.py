#!/usr/bin/env python3
"""[paris treatment, 23 Dec 2026] Montmartre's own things and three sights of the boulevards, a street kit (format and helpers: tools/pittsburgh_kit.py, champs_kit.py; placed by tools/paris/montmartre.py).
  cm_basilique the Sacré-Cœur · cm_parvis its terrace, stairs and banks down to the road · cm_place the old square · cm_eglise Saint-Pierre · cm_balus the balustrade along the view
  cm_rouge the red cabaret, cm_ailes its sails · cm_moulin the wooden mill, cm_voiles its sails · cm_rotonde, cm_grille, cm_portail Parc Monceau · cm_halle the covered market · cm_theatre
  cm_pignon0-6 the old street's end walls (ivy, painted advertisements), cm_toit0-3 the roofs of Paris below the balustrade
  cm_parasol, cm_guinguette (strings of bulbs), cm_peintre1-3, cm_etal1-2 (stalls), cm_accordeon, cm_assis1-2 (people on the steps), cm_groupe1-2, cm_chat, cm_vigne, cm_muret, cm_rempart (the vineyard and its wall)
All look out along −z. cm_parvis and cm_place lie as the map does and are cut to the land's own height: rebuild them if the terrain is rebuilt.
  python3 tools/paris/montmartre_kit.py      → models/paris/montmartre.json; then python3 tools/paris/pack.py"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb
from pghoakland.oakland_kit import R, bx, slope
from paris import champs_kit as C
from paris.champs_kit import Land, slim, turn, light, lx, archface, archring, fig, top
from paris.street_kit import write, turned
WHITE, WHIL, WHID, WHIS = '#c9bda6', '#d8ccb5', '#aa9d86', '#817562'      # travertine: face, lit edge, joint, deep shade
NIGHT, AMBER, WARM, IRON, GILT, BRONZE = '#4a4436', '#ffb760', '#ffe0a8', '#23302c', '#d9a83e', '#4c7a68'
OLD, OLDL, OLDD, TILE, SLATE = '#b9a684', '#d3c3a2', '#857457', '#a0634a', '#6f7a84'
PAVE, PAVD, PAVL, KERB, GRASS = '#b3a996', '#a29783', '#c2b8a4', '#cbc1ad', '#6f8a47'
ASSETS, REACH, FOOT, GLOW = {}, {}, {}, {}
tint = lambda c, k: np.clip(rgb(c) * k, 0, 255)
def keep(name, f, reach=300, foot=0, glow=None):
    ASSETS[name] = [slim(f(0)), slim(f(1))]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow


# ---------------------------------------------------------------------------------------------------------------- pieces
def pane(m, x, w, y0, ys, z, col, glow=0, n=6, col1=None):      # a flat window with a round head, looking along −z
    h = w / 2; A = np.linspace(0, np.pi, n + 1); a = rgb(col); b = a if col1 is None else rgb(col1); R(m, x - h, x + h, y0, ys, z, col, glow, 0, col1)
    m.add([(x, ys, z)] + [(x + math.cos(t) * h, ys + math.sin(t) * h, z) for t in A], [(0, 0, -1)] * (n + 2), np.array([b] * (n + 2)), [k for i in range(n) for k in (0, i + 2, i + 1)], glow)
def hood(m, x, w, t, ys, z0, z1, col, n=6, under=True):      # its moulding: a round band t broad from z1 out to z0
    A = np.linspace(0, np.pi, n + 1); h = w / 2; p = lambda a, r, z: (x - math.cos(a) * r, ys + math.sin(a) * r, z)
    for a, b in zip(A, A[1:]):
        m.quad(p(b, h, z0), p(a, h, z0), p(a, h + t, z0), p(b, h + t, z0), col); m.quad(p(b, h + t, z0), p(a, h + t, z0), p(a, h + t, z1), p(b, h + t, z1), col)
        if under: m.quad(p(a, h, z0), p(b, h, z0), p(b, h, z1), p(a, h, z1), WHIS)
def window(m, x, w, y0, ys, z, far, t=.35, deep=.35, glass=NIGHT, glow=.12, col=WHIL, sill=True, warm=AMBER):      # drawn on a wall: the dark glass, its moulding standing out
    pane(m, x, w, y0, ys, z - .03, glass, glow * .42, 6 if not far else 3, '#9c7440' if glow > .3 else None)
    if far: return
    hood(m, x, w, t, ys, z - deep, z, col, 6 if w > 1.8 else 3, w > 1.8); [bx(m, *sorted((x + q * w / 2, x + q * (w / 2 + t))), y0, ys, z - deep, z, col, top=False) for q in (-1, 1)]
    if sill: bx(m, x - w / 2 - t * 1.4, x + w / 2 + t * 1.4, y0 - .3, y0, z - deep * 1.5, z, col, under=True)
def corbels(m, x0, x1, y, z, step, far, col=WHIL, dk=WHIS):      # a cornice on little arches
    bx(m, x0 - .3, x1 + .3, y, y + .55, z - .75, z, col, under=True)
    if far: bx(m, x0, x1, y - .5, y, z - .3, z, dk); return
    n = max(2, round((x1 - x0) / step / 1.25)); s = (x1 - x0) / n
    R(m, x0, x1, y - .75, y, z - .02, dk)
    for i in range(n + 1): x = x0 + i * s; bx(m, x - s * .2, x + s * .2, y - .85, y, z - .5, z, col, under=True, top=False)
def courses(m, x0, x1, y0, y1, step, z, col=WHID, t=.05): [R(m, x0, x1, y, y + t, z - .012, col) for y in np.arange(y0 + step, y1 - .1, step)]
def wall(m, x0, x1, y0, y1, z, col=WHITE, low=.86): R(m, x0, x1, y0, y1, z, tint(col, low) if low != 1 else col); m.C[-2:] = [rgb(col)] * 2
def balusters(m, x0, x1, y, z, far, h=1.0, col=WHIL, d=.34, step=.42):
    bx(m, x0, x1, y, y + .16, z - d / 2, z + d / 2, col); R2 = lambda a, b: (m.quad((x0, a, z + d / 2), (x1, a, z + d / 2), (x1, b, z + d / 2), (x0, b, z + d / 2), col))
    R2(y, y + .16); bx(m, x0, x1, y + h - .18, y + h, z - d / 2 - .03, z + d / 2 + .03, col, under=True); m.quad((x0, y + h - .18, z + d / 2), (x1, y + h - .18, z + d / 2), (x1, y + h, z + d / 2), (x0, y + h, z + d / 2), col); n = max(1, int((x1 - x0) / (step if not far else step * 2.4)))
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; m.lathe(x, y + .16, z, [(.07, 0), (.13, h * .2), (.055, h * .45), (.10, h * .66)] if not far else [(.12, 0), (.10, h * .66)], 5 if not far else 3, col)
def ovoid(m, y, r, h, s, col, dk, rings, ribs, x=0, z=0, r0=1.0):      # the long domes: scale upon scale, ribs up their sides
    T = np.linspace(0, 1, rings + 1); prof = lambda t: r * (1 - t ** 2.35) ** .62 * r0 + .02; pr = []
    for i, t in enumerate(T[:-1]): a, b = prof(t), prof(T[i + 1]); pr += [(a + .10 * r / 6, h * t, col), (max(.05, b + .02), h * T[i + 1] - .02, dk if i % 1 == 0 else col)]
    m.lathe(x, y, z, pr, s, col)
    for i in range(ribs): a = (i + .5) / ribs * 6.28318; P_ = [(x + math.cos(a) * prof(t) * 1.015, y + h * t, z + math.sin(a) * prof(t) * 1.015) for t in np.linspace(0, .97, 6)]; [m.rod(p, q, .028 * r + .04, .022 * r + .03, 3, WHIL) for p, q in zip(P_, P_[1:])]
def ringof(m, n, r, f, x=0, z=0, off=0):      # f draws one bay on the plane z = −r; n of them round a drum
    for i in range(n): k = len(m.V); f(i); turn(m, k, (i + off) * 360 / n, x, 0, z)
def turret(m, y, r, h, dome, s, far, bays, lant=True):      # a round lantern storey with arched lights, its dome and its little lantern
    m.lathe(0, y, 0, [(r * 1.14, 0), (r * 1.14, .5), (r, .6), (r, h - .4)], s, WHITE)
    def bay(i): w = 6.283 * r / bays * .46; window(m, 0, w, y + 1.0, y + h * .62, -r - .02, far, .16, .22, glow=.30, sill=False)
    ringof(m, bays, r, bay); m.lathe(0, y + h - .9, 0, [(r, 0), (r * 1.10, .25), (r * 1.16, .5), (r * 1.18, .95), (r * 1.02, 1.0)], s, WHIL)
    if not far: ringof(m, bays, r, lambda i: m.lathe(0, y + .6, -r - .14, [(.17, 0), (.14, h * .6), (.24, h * .68)], 4, WHIL), off=.5)
    ovoid(m, y + h, r * 1.0, dome, s, WHITE, WHID, 6 if not far else 3, bays if not far else 0)
    if lant: t = y + h + dome - .5; k = r / 5.6; m.lathe(0, t, 0, [(1.5 * k, 0), (1.5 * k, .4 * k), (1.0 * k, .5 * k), (.95 * k, 2.4 * k), (1.35 * k, 2.7 * k), (1.1 * k, 3.4 * k), (.5 * k, 5.0 * k), (.10 * k, 6.6 * k), (.02, 7.8 * k)], 8 if not far else 5, WHIL)


# ---------------------------------------------------------------------------------------------------------------- the basilica: 52 × 104 m, its cross 110 m up; the middle of the great dome is its middle
def flank(m, L0, L1, far):      # a long side: x from L0 to L1 on the plane z=0, thirty metres high
    n = max(1, round((L1 - L0) / 5.6)); w = (L1 - L0) / n; wall(m, L0, L1, 0, 30, 0)
    if not far: courses(m, L0, L1, .9, 12, 1.0, 0); courses(m, L0, L1, 13.6, 28, 1.25, 0)
    for i in range(n):
        x = L0 + w * (i + .5); window(m, x, 2.0, 3.4, 8.3, 0, far, .42, .4, glow=.34, warm=WARM); window(m, x, 2.7, 15.2, 23.2, 0, far, .5, .45, glow=.30, warm=WARM)
        if not far: R(m, x - .06, x + .06, 15.2, 24.4, -.07, WHIL); R(m, x - 1.35, x + 1.35, 19.4, 19.55, -.07, WHIL); hood(m, x, 3.9, .2, 23.2, -.2, 0, WHID, 6, False)
    for i in range(n + 1):      # buttresses, stepping back as they rise
        x = L0 + w * i; b = .62; bx(m, x - b, x + b, -.5, 11.6, -1.5, 0, WHITE, top=False); slope(m, x - b, x + b, 11.6, 12.9, -1.5, -.8, WHIL); bx(m, x - b * .85, x + b * .85, 12.9, 24.6, -.8, 0, WHITE, top=False); slope(m, x - b * .85, x + b * .85, 24.6, 26, -.8, 0, WHIL)
        if not far: [m.quad((x + q * b, 11.6, 0), (x + q * b, 11.6, -1.5), (x + q * b, 12.9, -.8), (x + q * b, 12.9, 0), WHITE, both=True) for q in (-1, 1)]
    bx(m, L0, L1, 12.2, 12.9, -.45, 0, WHIL, under=True); corbels(m, L0, L1, 27.8, 0, 1.25, far); bx(m, L0, L1, 28.35, 30.2, -.15, .5, WHITE)
    bx(m, L0, L1, -.2, 1.5, -.5, 0, WHID); return
def lit(far):
    def f(x, y, z): a = .05 + .13 * max(0, 1 - y / 26); b = .16 * max(0, 1 - abs(y - 45) / 8) + .13 * max(0, 1 - abs(y - 66) / 13); return a + b + (.16 if far else .02)
    return f
def flanc(far): m = M(73); flank(m, -21, 21, far); light(m, lit(far), 0, '#ffd08a', .55 if far else .25); return m      # (one long side, placed twice)
def basilique(far):
    m = M(71); s = 32 if not far else 16
    # -- base and body
    lx(m, -24.6, 24.6, -9, .9, -22.6, 24, WHID); lx(m, -19.6, 19.6, -9, .9, -40.6, -22, WHID)
    for q in (-1, 1): k = len(m.V); flank(m, -9.5, 9.5, far); turn(m, k, q * 90, -q * 19, 0, -30)
    for q in (-1, 1): k = len(m.V); wall(m, q * 19 - (0 if q > 0 else 5), q * 19 + (5 if q > 0 else 0), 0, 30, -20.1); corbels(m, q * 19 - (0 if q > 0 else 5), q * 19 + (5 if q > 0 else 0), 27.8, -20.1, 1.25, far)
    m.quad((-24, 30, 22), (24, 30, 22), (24, 30, -20), (-24, 30, -20), WHID); k = len(m.V); wall(m, -24, 24, 0, 30, 0); turn(m, k, 180, 0, 0, 22)
    # -- the transepts: a tall gable with a great round window, on both long sides
    for q in (-1, 1):
        k = len(m.V); W = 8.6; wall(m, -W, W, 0, 37, 0, WHITE, .9); [m.quad((e * W, 0, 0), (e * W, 0, 6), (e * W, 37, 6), (e * W, 37, 0), WHITE, both=True) for e in (-1, 1)]; m.add([(W, 37, 0), (-W, 37, 0), (0, 44, 0)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2])
        for e in (-1, 1): a, b = (e * (W + .6), 36.7, -.6), (0, 44.8, -.6); m.quad(a, b, (0, 44.8, 24), (e * (W + .6), 36.7, 24), WHID, both=True); m.quad(a, (a[0], a[1] + .8, a[2]), (0, 45.7, -.6), b, WHIL, both=True)
        pane(m, 0, 11.4, 14.4, 24, -.05, WHID, 0, 12); hood(m, 0, 11.4, .8, 24, -.7, 0, WHIL, 14 if not far else 7)
        for x, w, y in ((-3.9, 2.5, 22.5), (0, 3.2, 25.5), (3.9, 2.5, 22.5)): window(m, x, w, 15.2, y, -.08, far, .3, .4, glow=.42, warm=WARM)
        pane(m, 0, 4.2, .9, 6.2, -.06, '#5a4028', .06, 8); hood(m, 0, 4.2, .7, 6.2, -.8, 0, WHIL, 9); [bx(m, *sorted((e * 2.1, e * 2.8)), 0, 6.2, -.8, 0, WHIL) for e in (-1, 1)]
        if not far: courses(m, -W, W, .9, 12, 1.0, 0); window(m, 0, 1.2, 35.5, 38.2, 0, far, .25, .3); [window(m, e * 5.6, 1.7, 3.6, 7.2, 0, far, .35, .35, glow=.34, warm=WARM) for e in (-1, 1)]
        for e in (-1, 1): bx(m, e * W - .8, e * W + .8, -.5, 36.4, -1.1, .4, WHITE); m.lathe(e * W, 36.4, -.35, [(1.0, 0), (1.0, .4), (.75, .6), (.7, 3.0), (.95, 3.2), (.6, 4.6), (.02, 6.4)], 8 if not far else 5, WHIL)
        bx(m, -W, W, 12.2, 12.9, -.45, 0, WHIL, under=True); corbels(m, -W + .8, W - .8, 33.4, 0, 1.25, far); turn(m, k, q * 90, -q * 25.6, 0, 1)
    # -- the great dome: a square base, two ringed storeys, the long dome, its lantern and cross
    lx(m, -14, 14, 30, 43, -14, 14, WHITE); lx(m, -14.6, 14.6, 42.4, 43.4, -14.6, 14.6, WHIL)
    for d in range(4):
        k = len(m.V); [window(m, x, 2.2, 36.2, 39.4, -14, far, .35, .35, glow=.2) for x in (-8.4, -2.8, 2.8, 8.4)]; corbels(m, -14, 14, 42.0, -14, 1.4, far); turn(m, k, d * 90)
    for a in (-1, 1): [m.lathe(a * 12.6, 43.4, b * 12.6, [(1.5, 0), (1.5, .5), (1.15, .8), (1.1, 4.6), (1.5, 5.0), (1.2, 6.4), (.4, 9.0), (.02, 10.4)], 8 if not far else 5, WHIL) for b in (-1, 1)]
    N = 20 if not far else 12; r0, r1 = 13.2, 11.4; m.lathe(0, 43.4, 0, [(r0 + .5, 0), (r0 + .5, 1.0), (r0 - 1.4, 1.1), (r0 - 1.4, 9.6)], s, WHITE)
    def gallery(i):      # an open gallery of arches round its foot
        w = 6.283 * r0 / N; pane(m, 0, w * .62, 44.6, 49.6, -r0 + 1.34, NIGHT, .5, 5, AMBER); hood(m, 0, w * .62, w * .20, 49.6, -r0, -r0 + 1.5, WHIL, 6 if not far else 3)
        k = len(m.V); m.lathe(w / 2, 44.4, -r0 + .1, [(.36, 0), (.28, 4.0), (.46, 4.7), (.46, 5.2)], 5 if not far else 4, WHIL)
    ringof(m, N, r0, gallery); m.lathe(0, 51.4, 0, [(r0 - .2, 0), (r0 + .1, .2), (r0 + .9, 1.0), (r0 + .9, 1.7), (r1 + .2, 1.9), (r1, 2.1), (r1, 12.2)], s, WHIL)
    if not far: ringof(m, N * 2, r0, lambda i: balus1(m, r0 + .5, 53.1), off=.5)
    def light_(i): w = 6.283 * r1 / N; window(m, 0, w * .44, 54.6, 60.6, -r1 - .03, far, .32, .4, glow=.46, sill=not far, warm=WARM); k = len(m.V); m.lathe(w / 2, 53.6, -r1 - .25, [(.30, 0), (.24, 6.6), (.42, 7.3), (.42, 8.2)], 5 if not far else 4, WHIL)
    ringof(m, N, r1, light_); m.lathe(0, 62.6, 0, [(r1, 0), (r1 + .7, .5), (r1 + .75, 1.1), (r1 + 1.4, 1.5), (r1 + 1.4, 2.3), (r1 - .1, 2.6)], s, WHIL)
    if not far: ringof(m, N * 2, r1, lambda i: bx(m, -.24, .24, 63.3, 64.1, -r1 - 1.2, -r1, WHIL, under=True))
    ovoid(m, 65.0, r1 - .1, 29.0, s, WHITE, WHID, 13 if not far else 5, 16 if not far else 8)
    m.lathe(0, 92.6, 0, [(3.6, 0), (3.7, .6), (2.5, .8), (2.3, 6.2)], 12 if not far else 8, WHITE); ringof(m, 8, 2.4, lambda i: (pane(m, 0, 1.05, 94.0, 96.6, -2.42, NIGHT, .8, 4, WARM), m.lathe(.95, 93.4, -2.6, [(.24, 0), (.2, 3.8), (.34, 4.3)], 5 if not far else 3, WHIL)))
    m.lathe(0, 98.4, 0, [(2.5, 0), (3.2, .4), (3.2, .9), (2.6, 1.0), (2.45, 2.6), (1.7, 4.6), (.5, 6.4), (.3, 7.6)], 12 if not far else 8, WHITE); m.box(0, 105.6, 0, .34, 4.6, .34, GILT, glow=.35); m.box(0, 108.1, 0, 2.3, .34, .34, GILT, glow=.35)
    # -- the choir: a ring of chapels, the high apse over it, and the bell tower behind
    A, Rb, Rs = 24, 22.6, 14.0; m.lathe(0, -9, A, [(Rb + .7, 0), (Rb + .7, 10.2), (Rb, 10.5), (Rb, 24.6), (Rb + .7, 25.2), (Rb + .7, 26.4), (Rb - .2, 26.6), (Rs, 32.5)], s, WHITE)
    lx(m, -Rb, Rb, -9, 17, 20, A, WHITE)
    NB = 11 if not far else 9
    for i in range(NB):
        d = 180 + (i - (NB - 1) / 2) * 168 / NB; k = len(m.V)
        if i % 2 == 0:      # a chapel, half round, under its own cone of stone
            m.lathe(0, -9, -Rb + .3, [(4.3, 0), (4.3, 10.2), (4.0, 10.5), (4.0, 20.2), (4.5, 20.7), (4.5, 21.5), (3.9, 21.7), (1.6, 25.0), (.02, 26.0)], 14 if not far else 8, WHITE)
            for e in (-52, 0, 52): j = len(m.V); window(m, 0, 1.45, 3.6, 7.4, -4.02, far, .3, .3, glow=.36, warm=WARM); turn(m, j, e, 0, 0, -Rb + .3)
            if not far: ringof(m, 9, 4, lambda i: bx(m, -.22, .22, 10.8, 11.6, -4.42, -3.9, WHIL, under=True), 0, -Rb + .3)
        else: window(m, 0, 2.2, 3.4, 9.6, -Rb - .02, far, .42, .4, glow=.36, warm=WARM); [bx(m, e * 2.6 - .5, e * 2.6 + .5, -.5, 14.4, -Rb - .9, -Rb + .3, WHITE) for e in (-1, 1)]
        turn(m, k, d, 0, 0, A)
    m.lathe(0, 14, A, [(Rs, 0), (Rs, 20.4), (Rs + .8, 21), (Rs + .8, 22), (Rs - .1, 22.2), (Rs * .82, 27.5), (Rs * .45, 31.2), (.02, 32.6)], s, WHITE); lx(m, -Rs, Rs, 14, 36, 14, A, WHITE); lx(m, -Rs - .5, Rs + .5, 35, 36.2, 14, A, WHIL)
    for i in range(9): k = len(m.V); window(m, 0, 2.3, 22.6, 29.4, -Rs - .02, far, .42, .4, glow=.40, warm=WARM); not far and m.lathe(2.4, 21.6, -Rs - .2, [(.4, 0), (.3, .5), (.27, 9.6), (.5, 10.6), (.5, 12.8)], 6, WHIL); turn(m, k, 180 + (i - 4) * 20, 0, 0, A)
    if not far: ringof(m, 30, Rb, lambda i: bx(m, -.3, .3, 15.0, 16.0, -Rb - .5, -Rb, WHIL, under=True), 0, A); ringof(m, 32, Rs, lambda i: bx(m, -.28, .28, 34.1, 35.0, -Rs - .6, -Rs, WHIL, under=True), 0, A)
    k = len(m.V); T = 5.2; lx(m, -T, T, 8, 78, -T, T, WHITE)      # (the bell tower)
    for d in range(4):
        j = len(m.V); [bx(m, e * T - .8 * (e > 0) - .1 * (e < 0) if 0 else (e * (T - .55) - .55), e * (T - .55) + .55, 10, 77, -T - .45, -T, WHITE, top=False) for e in (-1, 1)]
        for y0, y1 in ((30, 36), (40, 46)): window(m, 0, 1.5, y0, y1, -T, far, .3, .3, glow=.2)
        bx(m, -T - .5, T + .5, 50, 51, -T - .8, -T, WHIL, under=True); [window(m, x, 2.6, 54, 68.5, -T, far, .42, .5, glow=.62, warm=AMBER) for x in (-2.1, 2.1)]; corbels(m, -T - .4, T + .4, 76.4, -T, 1.2, far); bx(m, -T - .5, T + .5, 48.6, 49.0, -T - .5, -T, WHID)
        if not far: [bx(m, x - 1.3, x + 1.3, y, y + .28, -T - .3, -T, WHID, under=True) for x in (-2.1, 2.1) for y in np.arange(56, 67, 1.5)]; courses(m, -T + .6, T - .6, 10, 29, 1.3, -T); [m.lathe(e * (T + .1), 78, -T - .1, [(.8, 0), (.8, .5), (.5, .8), (.45, 3.0), (.02, 5.6)], 6, WHIL) for e in (-1,)]
        turn(m, j, d * 90)
    lx(m, -T - .9, T + .9, 77, 78, -T - .9, T + .9, WHIL); turret(m, 78, 4.1, 8.0, 10.5, 16 if not far else 8, far, 8); turn(m, k, 0, 0, 0, A + 22.4)
    # -- the south front: the gable with its great arch, the porch of three arches, the stairs
    wall(m, -19, 19, 0, 30, -40, WHITE, .92); corbels(m, -19, 19, 27.8, -40, 1.25, far); W = 11.2; bx(m, -W, W, 0, 35, -41.6, -40, WHITE, top=False); m.add([(W, 35, -41.6), (-W, 35, -41.6), (0, 44.5, -41.6)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2])
    for e in (-1, 1): a, b = (e * (W + .9), 34.4, -42.2), (0, 45.2, -42.2); m.quad(a, b, (0, 45.2, -13), (e * (W + .9), 34.4, -13), WHID, both=True); m.quad(a, (a[0], a[1] + .9, a[2]), (0, 46.2, -42.2), b, WHIL, both=True); m.quad((e * W, 28, -41.6), (e * W, 28, -13), (e * W, 35, -13), (e * W, 35, -41.6), WHITE, both=True)
    m.quad((-19, 30, -20), (19, 30, -20), (19, 30, -40), (-19, 30, -40), WHID)
    pane(m, 0, 13.6, 18, 25.4, -41.66, WHID, 0, 14); hood(m, 0, 13.6, 1.0, 25.4, -42.5, -41.6, WHIL, 16 if not far else 8); [bx(m, *sorted((e * 6.8, e * 7.8)), 17, 25.4, -42.5, -41.6, WHIL) for e in (-1, 1)]
    for x, w, y in ((-4.5, 2.4, 23.6), (0, 3.6, 26.4), (4.5, 2.4, 23.6)): window(m, x, w, 18.8, y, -41.7, far, .32, .45, glow=.46, warm=WARM)
    pane(m, 0, 3.0, 35.6, 39.4, -41.68, WHIS, .10, 8); hood(m, 0, 3.0, .4, 39.4, -42.3, -41.6, WHIL, 8); bx(m, -2.2, 2.2, 34.7, 35.6, -42.9, -41.6, WHIL, under=True); fig(m, 0, 35.6, -42.1, 4.6, '#fffaf0', ((-.26, .52, -.18), (.26, .52, -.18)), 0, (0, 1, 0), 8 if not far else 4)
    for e in (-1, 1):
        for x in (13.4, 16.6): window(m, e * x, 1.5, 18.6, 23.6, -40, far, .32, .35, glow=.34, warm=WARM)
        bx(m, e * 19 - 1.1, e * 19 + 1.1, 0, 30, -41.0, -39.5, WHITE); m.lathe(e * 19, 30, -40.2, [(1.3, 0), (1.3, .5), (1.0, .8), (.95, 3.6), (1.3, 3.9), (1.0, 5.2), (.3, 7.4), (.02, 8.6)], 8 if not far else 5, WHIL)
    z0, z1, H = -49.0, -41.6, 16.6; n = 12 if not far else 6      # (the porch)
    for x in (-10.4, 0, 10.4): k = len(m.V); archface(m, 3.7, 7.6, H, z0, WHITE, n); archring(m, 3.7, .95, 7.6, z0 - .35, z0, WHIL, n); C.barrel(m, 3.7, 7.6, z0, z1, n, 3, WHITE, WHID, 1); turn(m, k, 0, x)
    for x in (-15.6, -5.2, 5.2, 15.6):
        w = 1.5; [m.quad((x + e * w, -1, z1), (x + e * w, -1, z0), (x + e * w, 7.6, z0), (x + e * w, 7.6, z1), WHITE, both=True) for e in (-1, 1)]; R(m, x - w, x + w, -1, H, z0, WHITE); bx(m, x - w - .15, x + w + .15, -1, 1.1, z0 - .7, z0, WHID); bx(m, x - w - .15, x + w + .15, 7.0, 7.7, z0 - .45, z0, WHIL, under=True)
        for e in (-.85, .85): m.lathe(x + e, 1.1, z0 - .35, [(.45, 0), (.36, .35), (.33, 4.8), (.5, 5.9)], 8 if not far else 4, WHIL)
    for e in (-1, 1): m.quad((e * 17.1, -4, z1), (e * 17.1, -4, z0), (e * 17.1, H, z0), (e * 17.1, H, z1), WHITE, both=True); k = len(m.V); window(m, 0, 3.4, 1.2, 7.6, 0, far, .5, .4, glow=.3, warm=WARM); turn(m, k, -90 * e, e * 17.12, 0, (z0 + z1) / 2)
    for x in (-10.4, 0, 10.4): pane(m, x, 4.6, 0, 6.0, z1 - .05, '#7a4e2a', .30, 10, AMBER); hood(m, x, 4.6, .6, 6.0, z1 - .5, z1, WHIL, 8); (R(m, x - .06, x + .06, 0, 8.2, z1 - .1, '#3d2a18'), [R(m, x + e * 1.15 - .7, x + e * 1.15 + .7, y, y + 2.1, z1 - .1, '#96703c', .16) for e in (-1, 1) for y in (.7, 3.4)]) if not far else None
    m.quad((-15, 7.2, z1 - .3), (15, 7.2, z1 - .3), (15, 0, z0 + .5), (-15, 0, z0 + .5), WARM, 0) if 0 else None
    corbels(m, -17.1, 17.1, 15.0, z0, 1.25, far); bx(m, -17.5, 17.5, 15.5, 16.4, z0 - .9, z1, WHIL); balusters(m, -16.6, 16.6, 16.4, z0 - .3, far, 1.25, WHIL, step=.85)
    for e in (-1, 1): bx(m, e * 13.4 - 1.5, e * 13.4 + 1.5, 16.4, 18.6, z0 - .2, z0 + 5.4, WHIL); k = len(m.V); horseman(m, far); turn(m, k, 0, e * 13.4, 18.6, z0 + 2.7, (1.5, 1.5, 1.5))
    st = 14 if not far else 5; up = 3.0
    for i in range(st): y = -up + up * (i + 1) / st; bx(m, -17.5, 17.5, y - up / st - (.6 if i == 0 else 0), y, z0 - 1.0 - (st - i) * 5.4 / st, z0 + .1, WHIL if i % 2 else WHITE, sides=i % 2 == 0 or far)
    m.quad((-17, 0, z1), (17, 0, z1), (17, 0, z0 - 1), (-17, 0, z0 - 1), WHID)
    # -- the light on it: the last gold on what looks west, a soft floodlight from below
    light(m, lit(far), 0, '#ffd08a', .55 if far else .25); return m
def coupole(far):      # a small dome on its square tower, one model placed four times (outward sides: −z and −x)
    m = M(72); lx(m, -6.6, 6.6, 29, 34.5, -6.6, 6.6, WHITE); lx(m, -7.0, 7.0, 34.1, 34.9, -7.0, 7.0, WHIL)
    if not far:
        for d in (0, 90): j = len(m.V); corbels(m, -6.2, 6.2, 33.9, -6.6, 1.5, far); [window(m, x, 1.3, 30.6, 32.0, -6.6, far, .2, .2, sill=False, glow=.2) for x in (-3.4, 0, 3.4)]; turn(m, j, d)
    turret(m, 34.9, 5.6, 8.4, 14.2, 20 if not far else 10, far, 10); light(m, lambda x, y, z: .05 + .17 * max(0, 1 - abs(y - 38) / 8) + .16 * far, 0, '#ffd08a', .55 if far else .25); return m
DOMES = [['cm_coupole', a * 17.4, 0, 1.6 + b * 17.0, {(1, -1): 270, (-1, -1): 0, (-1, 1): 90, (1, 1): 180}[a, b]] for a in (-1, 1) for b in (-1, 1)] + [['cm_flanc', -q * 24, 0, 1, q * 90] for q in (-1, 1)]      # (placed with it: montmartre.py)
def balus1(m, r, y): bx(m, -.10, .10, y, y + .8, -r - .1, -r + .1, WHIL, top=False); bx(m, -.4, .4, y + .8, y + 1.0, -r - .18, -r + .12, WHIL)
def horseman(m, far):      # a rider in green bronze, about 3.4 m with his plinth off
    s = 7 if not far else 4; c = BRONZE; m.lathe(0, 1.35, -.95, [(.03, 0), (.40, .25), (.44, 1.0), (.46, 1.7), (.02, 2.0)], s, c, axis=(0, 0, 1)); [m.rod((x, 1.3, z), (x * 1.1, 0, z + d), .14, .08, 4, c) for x, z, d in ((-.25, -.7, -.35), (.25, -.65, .1), (-.25, .75, .1), (.25, .75, -.1))]
    m.rod((0, 1.6, -.85), (0, 2.35, -1.45), .28, .17, 5, c); m.rod((0, 2.35, -1.4), (0, 2.05, -1.95), .17, .10, 5, c); m.rod((0, 1.5, .95), (0, .7, 1.35), .10, .04, 4, c); fig(m, 0, 1.55, 0, 1.75, c, ((-.24, .42, -.12), (.18, .1, -.25)), 0, (0, 1, 0), s); m.rod((-.42, 2.4, -.2), (-.55, 3.9, -.5), .05, .02, 4, c)


# ---------------------------------------------------------------------------------------------------------------- people, small things of the square
SKIN = ('#e2b894', '#c98f66', '#8a5a3c', '#f0cba8')
def person(m, x, y, z, yaw=0, top_='#2f4a6a', leg='#3a3a42', skin=0, hair='#3a2a20', sit=0, hands=((-.22, 1.0, -.30), (.22, 1.0, -.30)), hat=None, far=0, h=1.0, lean=0):
    """somebody, standing 1.72 m or sitting on something .45 high; hands: where they are held; looks along −z"""
    k = len(m.V); s = 6 if not far else 4; sk = SKIN[skin]; b = .45 if sit else .86
    for q in (-1, 1):
        if sit: m.rod((q * .10, b + .06, .05), (q * .13, b + .04, -.42), .085, .07, s - 1, leg); m.rod((q * .13, b + .04, -.42), (q * .13, .06, -.46), .065, .05, s - 1, leg); m.box(q * .13, 0, -.52, .10, .08, .26, '#2b2522')
        else: m.rod((q * .10, b, 0), (q * .12, .06, .01), .085, .055, s - 1, leg); m.box(q * .12, 0, -.05, .10, .08, .26, '#2b2522')
    m.lathe(0, b - .03, 0, [(.15, 0), (.17, .12), (.16, .3), (.20, .48), (.12, .56), (.055, .60)], s + 1, top_, axis=(0, 1, -lean)); t = b + .57; dz = -lean * .57; m.lathe(0, t, dz, [(.05, 0), (.05, .06)], 5, sk); m.ball(0, t + .17, dz, .112, sk, s + 1, sy=1.18); m.lathe(0, t + .19, dz + .035, [(.118, -.05), (.118, .05), (.075, .115), (.01, .135)], s + 1, hair, axis=(0, 1, .42))
    if hat: m.lathe(0, t + .24, dz, [(.17, 0), (.17, .015), (.12, .03), (.10, .09), (.01, .10)], s + 1, hat)
    for q, a in zip((-1, 1), hands): o = np.array([q * .20, b + .46, dz * .8]); e = np.array(a, float) + [0, b - .86, 0]; mid = (o + e) / 2 + [q * .08, -.07, .04]; m.rod(o, mid, .052, .045, 5 if not far else 3, top_); m.rod(mid, e, .043, .033, 5 if not far else 3, top_); m.ball(*e, .042, sk, 4)
    turn(m, k, yaw, x, y, z, (h, h, h))
def peintre(kind):      # a painter at the easel, a canvas half done, a folding stool, sketches leaning by
    def f(far):
        m = M(80 + kind); k = len(m.V)
        for a, b in (((-.38, 0, -.95), (-.05, 1.75, -.72)), ((.38, 0, -.95), (.05, 1.75, -.72)), ((0, 0, -1.45), (0, 1.7, -.78))): m.rod(a, b, .022, .018, 4, '#8a5f38')
        m.box(0, .86, -.72, .62, .04, .10, '#8a5f38'); w, h = ((.62, .5), (.5, .66), (.74, .52))[kind]; m.box(0, .90, -.73, w, h, .035, '#f4efe2')
        j = len(m.V); sky, low, a_ = (('#e9b070', '#8a7a9a', '#f6efe2'), ('#7fa6c8', '#b9694a', '#f4e6c0'), ('#f0c088', '#5a7a8a', '#d8573a'))[kind]; R(m, -w / 2 + .04, w / 2 - .04, .94, .90 + h * .42, 0, low, .06); R(m, -w / 2 + .04, w / 2 - .04, .90 + h * .42, .86 + h, 0, sky, .06)
        [pane(m, x, r, .90 + h * .3, .90 + h * q, -.004, a_, .06, 4) for x, r, q in ((-.08, .16, .55), (.08, .1, .45), (-.2, .09, .42))]; turn(m, j, 180, 0, 0, -.70)
        person(m, 0, 0, 0, 0, ('#e9e2d2', '#2f4a6a', '#7a2f36')[kind], ('#3a4a5a', '#8a7a5a', '#2b2b33')[kind], kind, ('#3a2a20', '#c9c2b4', '#8a4a24')[kind], sit=kind != 1, hands=((.0, 1.24, -.62), (.30, .92, -.32)), hat=('#22242a', '#e6cf9a', '#22242a')[kind], far=far)
        if kind != 1: m.box(0, .40, .06, .42, .05, .36, '#7a4a2c'); [m.rod((q * .18, 0, p), (q * .16, .42, .06 - p * .2), .018, .018, 3, '#5a3a22') for q in (-1, 1) for p in (-.12, .24)]
        m.lathe(.30, .92, -.36, [(.17, 0), (.17, .015), (.01, .02)], 8 if not far else 5, '#a87848')
        if not far:
            for i, c in enumerate(('#d8452e', '#f0c446', '#2f6a9a', '#f4f1ea', '#4a7a4a')): m.ball(.30 + math.cos(i * 1.2) * .11, .945, -.36 + math.sin(i * 1.2) * .11, .024, c, 4)
            for i in range(3): j = len(m.V); R(m, -.24, .24, .02, .62, 0, ('#d9b070', '#8fb0c4', '#c98a6a')[(i + kind) % 3]); bx(m, -.26, .26, .62, .65, -.02, .02, '#8a5f38'); bx(m, -.2, .2, .1, .3, -.01, 0, ('#7a4a3a', '#e8dcc0', '#4a6a5a')[i]); turn(m, j, 172 + i * 12, .75 + i * .55, 0, -.2 + i * .16)
        return m
    return f
def parasol(col, col2):      # a square of white cloth over four chairs and a round table, a lamp under it; the people come from street-people.js ("cafe")
    def f(far):
        m = M(84); n = 8; m.rod((0, 0, 0), (0, 2.75, 0), .03, .025, 5, '#7a5a3a'); m.lathe(0, 0, 0, [(.30, 0), (.30, .08), (.05, .12)], 8, IRON); r, y0, y1 = 1.75, 2.12, 2.85
        for i in range(n):
            a, b = i / n * 6.28318, (i + 1) / n * 6.28318; c = col if i % 2 else col2; p, q = (math.cos(a) * r, y0, math.sin(a) * r), (math.cos(b) * r, y0, math.sin(b) * r); m.quad(p, (0, y1, 0), (0, y1, 0), q, c, .16, both=False); k = len(m.V); m.add([p, q, (0, y1, 0)], [(math.cos((a + b) / 2) * .4, .9, math.sin((a + b) / 2) * .4)] * 3, rgb(c), [0, 2, 1], .10); m.add([p, q, (0, y1, 0)], [(0, -1, 0)] * 3, rgb(c), [0, 1, 2], .34); m.quad((p[0], y0 - .2, p[2]), (q[0], y0 - .2, q[2]), q, p, c, .14, both=True)
        m.ball(0, 2.02, 0, .10, WARM, 6, 1); return m
    return f
def guinguette(far):      # two posts, 13 m apart, two lines of warm bulbs between them, crossing
    m = M(85); W = 6.5
    for q in (-1, 1): m.lathe(q * W, 0, 0, [(.10, 0), (.06, .3), (.045, 4.6), (.08, 4.66), (.001, 4.8)], 6 if not far else 4, IRON)
    for d in (-1, 1):
        y = lambda x: 3.55 + .95 * (x / W) ** 2; zz = lambda x: d * .9 * (1 - (x / W) ** 2); X = np.linspace(-W, W, 15 if not far else 7); [m.rod((a, y(a), zz(a)), (b, y(b), zz(b)), .011, .011, 3, '#2b2b2b') for a, b in zip(X, X[1:])]
        for x in np.linspace(-W + .35, W - .35, 21 if not far else 13): m.lathe(x, y(x) - .16, zz(x), [(.005, 0), (.065, .06), (.05, .12), (.01, .16)] if not far else [(.005, 0), (.09, .08), (.01, .16)], 5 if not far else 3, '#ffe2a0', 1)
    return m
def etal(kind):      # a market stall: a striped roof, crates of what the season has
    def f(far):
        m = M(86 + kind); W, D = 3.0, 1.9; c0, c1 = (('#c8452e', '#f4ecd8'), ('#2f6a4e', '#f4ecd8'))[kind]
        for x in (-1, 1): m.rod((x * W / 2, 0, -D / 2), (x * W / 2, 2.15, -D / 2), .03, .03, 4, '#6b4a30'); m.rod((x * W / 2, 0, D / 2), (x * W / 2, 2.75, D / 2), .03, .03, 4, '#6b4a30')
        n = 8 if not far else 4
        for i in range(n): a, b = -W / 2 - .12 + (W + .24) * i / n, -W / 2 - .12 + (W + .24) * (i + 1) / n; c = (c0, c1)[i % 2]; m.quad((a, 2.12, -D / 2 - .45), (a, 2.78, D / 2 + .1), (b, 2.78, D / 2 + .1), (b, 2.12, -D / 2 - .45), c, .10, both=True); m.quad((a, 1.92, -D / 2 - .45), (a, 2.12, -D / 2 - .45), (b, 2.12, -D / 2 - .45), (b, 1.92, -D / 2 - .45), c, .10, both=True)
        lx(m, -W / 2, W / 2, 0, .72, -D / 2, D / 2 - .5, '#8a6a48'); m.ball(-.8, 2.05, 0, .10, WARM, 6, 1); m.ball(.8, 2.05, 0, .10, WARM, 6, 1); K = (['#d8452e', '#f0a03a', '#7aa04a', '#e8c84a', '#8a3a5a'], ['#e8d8a8', '#f0cf6a', '#c98a42', '#b85a3a', '#e9e2cc'])[kind]
        for r in range(2):
            for j in range(5):
                x = -W / 2 + .32 + j * .59; z, y = -D / 2 + .28 + r * .55, .74 + r * .16; j0 = len(m.V); m.box(x, y, z, .54, .13, .5, '#a88456'); c = K[(j + r * 2) % 5]; turn(m, j0, 0)
                if far: m.box(x, y + .1, z, .48, .1, .44, c, glow=.06)
                else: [m.lathe(x - .16 + .16 * (i % 3), y + .11, z - .14 + .14 * (i // 3), [(.08, 0), (.07, .08), (.01, .12)], 5, c, .05) for i in range(9)]
        person(m, .5, 0, D / 2 - .25, 0, ('#e9e2d2', '#4a6a8a')[kind], '#3a3a42', 1, '#5a4030', far=far, hands=((-.25, 1.05, -.4), (.25, 1.0, -.38))); return m
    return f
def accordeon(far):      # the accordion player on his stool, his cap on the ground
    m = M(90); person(m, 0, 0, 0, 0, '#2b2f3a', '#4a4238', 0, '#8a8478', sit=1, hands=((-.34, 1.08, -.30), (.34, 1.02, -.30)), hat='#5a4a3a', far=far); m.box(0, .38, .06, .40, .06, .36, '#7a4a2c'); [m.rod((q * .16, 0, p), (q * .15, .4, p * .8), .02, .02, 3, '#5a3a22') for q in (-1, 1) for p in (-.1, .22)]
    n = 7 if not far else 3
    for q in (-1, 1): m.box(q * .27, .52, -.32, .09, .40, .22, '#a3202c', q * -.12, gloss=.5); not far and [m.box(q * .325, .56 + i * .05, -.32, .02, .03, .16, '#f4efe2', q * -.12) for i in range(6)]
    for i in range(n): x = -.22 + .44 * (i + .5) / n; m.box(x, .53 + .02 * (i % 2), -.33 - .02 * math.cos(x * 6), .44 / n * .8, .36, .20, '#e9dcc0' if i % 2 else '#7a1a24')
    m.lathe(.55, 0, -.9, [(.16, 0), (.18, .05), (.13, .07), (.12, .03), (.01, .025)], 8, '#5a4a3a'); not far and [m.ball(.55 + math.cos(i * 2) * .06, .05, -.9 + math.sin(i * 2) * .06, .02, GILT, 4, gloss=.7) for i in range(4)]; return m
def assis(kind):      # four or five sitting on the steps, watching the race and the evening
    def f(far):
        m = M(92 + kind); T = ('#c8452e', '#e9e2d2', '#2f5a7a', '#e0b04a', '#5a7a4a', '#7a3a5a', '#d98a6a'); L = ('#3a4a6a', '#b8a888', '#2b2b33', '#5a6a5a')
        for i, (x, z, r) in enumerate((((-1.5, 0, 6), (-.9, .05, -8), (.4, .0, 10), (1.05, .06, -14), (2.2, -.02, 4)), ((-1.2, 0, -10), (-.5, .04, 14), (.75, 0, 0), (1.6, .05, -6)))[kind]): person(m, x, -.42, z, r, T[(i * 3 + kind) % 7], L[(i + kind) % 4], (i + kind) % 4, ('#3a2a20', '#c9a25a', '#1f1a18', '#8a4a24')[(i * 2 + kind) % 4], sit=1, hands=(((-.10, .92, -.34), (.10, .92, -.34)), ((-.16, .95, -.40), (.30, 1.35, -.32)))[(i + kind) % 3 == 0], far=far, hat='#e6cf9a' if (i + kind) % 4 == 3 else None)
        return m
    return f
def rempart(far):      # 4 m of the hill's old retaining wall, 3.4 m, a buttress, ivy hanging over it, flowers along its top
    m = M(94); H = 3.4; wall(m, -2.02, 2.02, -1.2, H, 0, OLD, .74); bx(m, -2.02, 2.02, H, H + .22, -.14, .5, OLDL, under=True); bx(m, 1.55, 2.0, -1.2, H - .7, -.5, 0, OLD, top=False); slope(m, 1.55, 2.0, H - .7, H - .2, -.5, 0, OLDL)
    if not far:
        for y in np.arange(-.2, H - .1, .42): R(m, -2.02, 2.02, y, y + .035, -.012, OLDD); [R(m, x, x + .035, y, y + .42, -.012, OLDD) for x in np.arange(-1.9 + .35 * (int(y * 7) % 2), 1.5, .92)]
    for i in range(9 if not far else 3): x = -1.8 + 3.4 * m.R.random(); m.ball(x, H + .1 - 1.3 * m.R.random() ** 2, -.02, m.R.uniform(.24, .42) * (1.5 if far else 1), tint2('#4f7038', m.R.uniform(.8, 1.15)), 6 if not far else 5, sy=1.1)
    m.box(0, H + .22, .3, 4.02, .42, .5, '#4c6a34'); [m.ball(-1.9 + 3.8 * (i + .5) / (11 if not far else 4), H + .68, .18, .13 if not far else .24, ('#e23d4f', '#f2a2b8', '#f4efe4', '#b65ac0')[i % 4], 4) for i in range(11 if not far else 4)]; return m
def cat(m, x, y, z, yaw=0, k=1.0, c='#1d1b1e'):      # sitting, its tail down over the edge
    j = len(m.V); m.lathe(0, 0, .02, [(.13, 0), (.14, .08), (.10, .24), (.075, .33), (.03, .37)], 7, c, axis=(0, 1, -.16)); m.ball(0, .42, -.07, .082, c, 7); [m.lathe(q * .05, .47, -.06, [(.035, 0), (.002, .075)], 4, c) for q in (-1, 1)]; [m.ball(q * .032, .43, -.145, .013, '#e8d860', 4, 1) for q in (-1, 1)]; [m.rod((q * .05, .2, -.08), (q * .05, 0, -.13), .032, .028, 4, c) for q in (-1, 1)]
    T = [(.05, .04, .12), (.18, .0, .10), (.24, -.12, -.02), (.25, -.30, -.10), (.19, -.42, -.12), (.12, -.44, -.12)]; [m.rod(a, b, .026, .022, 4, c) for a, b in zip(T, T[1:])]; turn(m, j, yaw, x, y, z, (k, k, k))
def groupe(kind):      # a few who stroll and look
    def f(far):
        m = M(96 + kind); T = ('#e9e2d2', '#c8452e', '#2f5a7a', '#e0b04a', '#7a3a5a', '#5a7a4a'); L = ('#3a4a6a', '#b8a888', '#2b2b33')
        for i, (x, z, r) in enumerate((((0, 0, 20), (.75, .15, -25), (.3, .95, 170)), ((0, 0, 0), (.62, .1, 12), (-.9, 1.5, -100), (-1.0, 2.2, -80)))[kind]): person(m, x, 0, z, r, T[(i * 2 + kind) % 6], L[(i + kind) % 3], (i * 2 + kind) % 4, ('#3a2a20', '#c9a25a', '#1f1a18', '#8a4a24')[(i + kind) % 4], hands=(((-.24, .84, -.06), (.24, .84, -.06)), ((-.20, 1.12, -.30), (.24, .84, -.04)))[i % 2], far=far, hat='#e6cf9a' if i == 2 else None, h=1 if i != 3 else .72)
        return m
    return f
def vigne(far):      # four metres of the hill's own vineyard: posts, wires, leaves, a few grapes
    m = M(98); n = 9 if not far else 4
    for x in (-2, 0, 2): m.rod((x, -.5, 0), (x, 1.45, 0), .035, .03, 4, '#7a6248')
    for i in range(n): x = -1.9 + 3.8 * (i + .5) / n; m.rod((x, -.4, 0), (x, .7, 0), .04, .03, 4 if not far else 3, '#5a4632') if not far else None; m.ball(x + m.R.uniform(-.06, .06), .98 + m.R.uniform(-.06, .06), m.R.uniform(-.05, .05), .36 if not far else .62, tint2(('#5f8038', '#6d8c3e', '#54752f')[i % 3], m.R.uniform(.9, 1.1)), 6 if not far else 5, sy=.95)
    not far and [m.ball(m.R.uniform(-1.8, 1.8), m.R.uniform(.62, .85), -.30, .07, '#4a2a52', 4) for _ in range(7)]; return m
def muret(far):      # 4 m of garden wall, old stone, ivy over it
    m = M(99); bx(m, -2, 2, -.8, 1.05, -.2, .2, OLD); m.quad((-2, -.8, .2), (2, -.8, .2), (2, 1.05, .2), (-2, 1.05, .2), OLD); m.box(0, 1.05, 0, 4.0, .12, .54, OLDL); not far and courses(m, -2, 2, -.1, 1.05, .28, -.2, OLDD, .03)
    for i in range(7 if not far else 3): m.ball(-1.7 + 3.4 * m.R.random(), 1.0 - .5 * m.R.random(), -.2, .30, tint2('#4f7038', m.R.uniform(.85, 1.15)), 5, sy=.8)
    return m
def chat(far): m = M(95); cat(m, 0, 0, 0, 0, 1.35); return m


# ---------------------------------------------------------------------------------------------------------------- the ground of the square and of the basilica's terrace, as the map lies (x east, z south, from ORG)
PLACE, PARVIS = (1672.0, -1280.0), (1738.0, -1250.0)
SQ = dict(x0=1640.0, x1=1690.2, z0=-1301.0, z1=-1261.0, y=123.6)      # the square's floor
def floor(m, x0, x1, z0, z1, y, cell, cols, far, rnd=.05):      # large flags in a few near tones
    nx, nz = (max(1, round((x1 - x0) / (cell if not far else cell * 3))), max(1, round((z1 - z0) / (cell if not far else cell * 3)))); dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz): c = tint(cols[m.R.integers(len(cols))], 1 + m.R.uniform(-rnd, rnd)); a, b, u, v = x0 + i * dx, x0 + (i + 1) * dx, z0 + j * dz, z0 + (j + 1) * dz; m.add([(a, y, u), (a, y, v), (b, y, v), (b, y, u)], [(0, 1, 0)] * 4, c, [0, 1, 2, 0, 2, 3])
def place(L):      # x, z on the map less PLACE; y above 120
    def f(far):
        m = M(100); ox, oz = PLACE; X = lambda v: v - ox; Z = lambda v: v - oz; q = SQ; x0, x1, z0, z1, y = X(q['x0']), X(q['x1']), Z(q['z0']), Z(q['z1']), q['y'] - 120
        floor(m, x0, x1, z0, z1, y, 1.9, (PAVE, '#aca28f', '#b9af9c', '#ada28e'), far, .025)
        # its walls: down to the lane on the south and west; steps all along the east, down to the race
        k = len(m.V); wall(m, -(x1 - x0) / 2, (x1 - x0) / 2, -5.5, y, 0, OLD, .72); not far and [R(m, -(x1 - x0) / 2, (x1 - x0) / 2, v, v + .06, -.012, OLDD) for v in np.arange(-3.6, y, .62)]; bx(m, -(x1 - x0) / 2, (x1 - x0) / 2, y - .1, y + .12, -.25, .3, OLDL, under=True); turn(m, k, 180, (x0 + x1) / 2, 0, z1)
        k = len(m.V); wall(m, -(z1 - z0) / 2, (z1 - z0) / 2, -4, y, 0, OLD, .72); turn(m, k, 90, x0, 0, (z0 + z1) / 2)
        for a, b in zip(np.linspace(x0 + .6, x1 - .6, 9), np.linspace(x0 + .6, x1 - .6, 9)[1:]):
            k = len(m.V); g = (b - a) / 2 - .35; balusters(m, -g, g, y + .12, 0, far, 1.0, OLDL, step=.5); bx(m, g, g + .7, y + .12, y + 1.28, -.3, .3, OLDL); m.quad((g, y + .12, .3), (g + .7, y + .12, .3), (g + .7, y + 1.28, .3), (g, y + 1.28, .3), OLDL); turn(m, k, 180, (a + b) / 2, 0, z1 - .35)
        n = 16; run = .36; za, zb = z0 + 4.5, z1 - 5.5      # (the steps, 16 of them)
        for i in range(n): h = y - (i + 1) * .162; a = x1 + i * run; m.quad((a + run, h, za), (a, h, za), (a, h, zb), (a + run, h, zb), PAVL if i % 2 else KERB); m.quad((a, h, zb), (a, h, za), (a, h + .162, za), (a, h + .162, zb), PAVD); m.N[-4:] = [np.array([1., 0, 0])] * 4
        e = n * run; m.quad((x1 + e, y - n * .162 - 2, zb), (x1 + e, y - n * .162 - 2, za), (x1 + e, y - n * .162, za), (x1 + e, y - n * .162, zb), PAVD)
        for z in (za, zb, (za + zb) / 2):      # ramps of stone beside and between, a lamp's foot
            w = .34; m.quad((x1, y + .3, z - w), (x1, y + .3, z + w), (x1 + e, y - n * .162 + .3, z + w), (x1 + e, y - n * .162 + .3, z - w), OLDL)
            for s in (-1, 1): m.quad((x1, y - 3, z + s * w), (x1 + e, y - 4, z + s * w), (x1 + e, y - n * .162 + .3, z + s * w), (x1, y + .3, z + s * w), OLD, both=True)
            m.box(x1 + e, y - n * .162 - 1, z, .74, 1.75, .74, OLDL)
        for a, b in ((z0, za), (zb, z1)):      # beside the steps: a wall, box and flowers on it
            k = len(m.V); g = (b - a) / 2; wall(m, -g, g, -4.5, y, 0, OLD, .72); bx(m, -g, g, y, y + .2, -.2, .5, OLDL); bx(m, -g + .1, g - .1, y + .2, y + .85, -.05, .45, '#4f7038'); [m.ball(x, y + .88, .15, .12, ('#e23d4f', '#f2a2b8', '#f4efe4')[int(abs(x) * 7) % 3], 4) for x in np.arange(-g + .3, g - .2, .45 if not far else 1.4)]; turn(m, k, -90, x1, 0, (a + b) / 2)
        for x, z in ((-20, -9), (-9, -11), (5, -9.5), (-15, 6), (-2, 7), (9.5, 4)): m.lathe(x, y + .005, z, [(1.15, 0, '#8a8272'), (1.0, .01, '#4a3f30'), (.02, .02, '#4a3f30')], 12 if not far else 6, '#4a3f30')      # (the trees' rounds)
        return m
    return f
TREES = [(PLACE[0] + a, PLACE[1] + b) for a, b in ((-20, -9), (-9, -11), (5, -9.5), (-15, 6), (-2, 7), (9.5, 4))]
def parvis(L):      # the terrace before the porch, the great stairs in flights between lawns, down to the road below; y above 110
    def f(far):
        m = M(101); ox, oz = PARVIS; b = 176; g = lambda x, z: L(ox + x, oz + z) - 110; T = 11.35; zt = -21.5      # terrace height, its south edge at 0
        floor(m, -28, 29, zt - 6, 0, T, 2.4, (PAVL, KERB, '#c6bca8'), far, .02); k = len(m.V); wall(m, -28.5, 28.5, T - 8, T, 0, WHID, .75); not far and [R(m, -28.5, 28.5, v, v + .06, -.012, WHIS) for v in np.arange(T - 5, T, .7)]; bx(m, -28.5, 28.5, T - .1, T + .15, -.3, .3, WHIL, under=True); turn(m, k, 180, .5, 0, 0)
        for s in (-1, 1): k = len(m.V); wall(m, -13.75, 13.75, T - 7, T, 0, WHID, .75); turn(m, k, 90 * -s, .5 + s * 28.5, 0, -13.75)
        W = 7.0
        for s in (-1, 1):
            for a, b_ in zip(np.linspace(W + .4, 28, 5), np.linspace(W + .4, 28, 5)[1:]): k = len(m.V); h = (b_ - a) / 2 - .3; balusters(m, -h, h, T + .15, 0, far, 1.0, WHIL, step=.5); bx(m, h, h + .6, T + .15, T + 1.35, -.3, .3, WHIL); m.quad((h, T, .3), (h + .6, T, .3), (h + .6, T + 1.35, .3), (h, T + 1.35, .3), WHIL); turn(m, k, 180, .5 + s * (a + b_) / 2, 0, -.3)
        # three flights of eleven, two landings
        y, z = T, 0.0; H = T - 3.6; fl = 3; st = 14; rise = H / (fl * st); run = .40
        for F in range(fl):
            y0, zz = y, z
            for i in range(st):
                y -= rise; m.quad((.5 - W, y, z + run), (.5 + W, y, z + run), (.5 + W, y, z), (.5 - W, y, z), PAVL if i % 2 else WHIL); m.quad((.5 - W, y, z), (.5 + W, y, z), (.5 + W, y + rise, z), (.5 - W, y + rise, z), WHID); z += run
            for s in (-1, 1):      # the sides: a sloping wall with a rail post at each landing
                x = .5 + s * (W + .35); [m.quad((x + e * .35, y0 - 5, zz), (x + e * .35, y - 5, z), (x + e * .35, y + .75, z), (x + e * .35, y0 + .75, zz), WHITE, both=True) for e in (-1, 1)]; m.quad((x - .42, y0 + .75, zz), (x - .42, y + .75, z), (x + .42, y + .75, z), (x + .42, y0 + .75, zz), WHIL); m.box(x, y - 3, z + 1.1, .95, 4.6, .95, WHIL); m.lathe(x, y + 1.6, z + 1.1, [(.45, 0), (.5, .12), (.2, .3), (.42, .55), (.46, .9), (.38, 1.0), (.02, .95)], 9 if not far else 5, WHIL); m.ball(x, y + 2.6, z + 1.1, .48, '#58793e', 7 if not far else 5, sy=.8)
                not far and [m.ball(x + math.cos(i * 1.3) * .38, y + 2.7 + .1 * (i % 3), z + 1.1 + math.sin(i * 1.3) * .38, .09, ('#e23d4f', '#f2a2b8')[i % 2], 4) for i in range(8)]
            if F < fl - 1: m.quad((.5 - W, y, z + 2.2), (.5 + W, y, z + 2.2), (.5 + W, y, z), (.5 - W, y, z), KERB); z += 2.2
        return m
    return f


# ---------------------------------------------------------------------------------------------------------------- Saint-Pierre
def eglise(far):      # the old parish church, 40 m: its round choir at the front (−z), a low tower, small deep windows with a light behind them
    m = M(103); W, H, L0, L1 = 6.6, 8.6, -14, 26; s = 14 if not far else 7
    def side(x0, x1, y0, y1, n, hh, z):
        wall(m, x0, x1, y0, y1, z, OLD, .78); w = (x1 - x0) / n
        if not far: [R(m, x0 + m.R.uniform(0, x1 - x0 - 1.6), 0, 0, 0, 0, OLD) if 0 else None for _ in range(1)]; courses(m, x0, x1, y0, y1, .85, z, OLDD, .045)
        for i in range(n):
            x = x0 + w * (i + .5); pane(m, x, 1.0, y0 + hh * .36, y0 + hh * .66, z - .04, '#6b4a2a', .62, 6, AMBER)
            if not far: hood(m, x, 1.0, .28, y0 + hh * .66, z - .22, z, OLDL, 6); [bx(m, *sorted((x + e * .5, x + e * .78)), y0 + hh * .36, y0 + hh * .66, z - .22, z, OLDL) for e in (-1, 1)]; R(m, x - .03, x + .03, y0 + hh * .36, y0 + hh * .8, z - .07, OLDD)
        for i in range(n + 1): x = x0 + w * i; bx(m, x - .42, x + .42, y0, y0 + hh * .66, z - .95, z, OLD, top=False); slope(m, x - .42, x + .42, y0 + hh * .66, y0 + hh * .84, z - .95, z, OLDL)
        bx(m, x0, x1, y1 - .35, y1, z - .4, z, OLDL, under=True)
    for q in (-1, 1): u, v = (L0, L1) if q < 0 else (-L1, -L0); k = len(m.V); side(u, v, -2, H - 3.2, 7, H - 1.2, 0); turn(m, k, q * 90, -q * (W + 3.2), 0, 0); k = len(m.V); wall(m, u, v, H - 3, H + 2.6, 0, OLD); [pane(m, x, .8, H - .6, H + .9, -.03, '#6b4a2a', .5, 5, AMBER) for x in np.arange(u + 3, v - 2, 5.6)]; bx(m, u, v, H + 2.2, H + 2.6, -.35, 0, OLDL, under=True); turn(m, k, q * 90, -q * W, 0, 0)
    for q in (-1, 1): m.quad((q * (W + 3.7), H - 3.3, L0 - .3), (q * (W + 3.7), H - 3.3, L1), (q * W, H - .9, L1), (q * W, H - .9, L0 - .3), TILE, both=True); m.quad((q * (W + .5), H + 2.4, L0 - .4), (q * (W + .5), H + 2.4, L1 + .3), (0, H + 7.6, L1 + .3), (0, H + 7.6, L0 - .4), TILE, both=True)
    for z, d in ((L0, 0), (L1, 180)): k = len(m.V); wall(m, -W - 3.2, W + 3.2, -2, H - 3, 0, OLD, .8); wall(m, -W, W, H - 3.2, H + 2.6, 0, OLD, .95); m.add([(W, H + 2.6, 0), (-W, H + 2.6, 0), (0, H + 7.5, 0)], [(0, 0, -1)] * 3, rgb(OLD), [0, 1, 2]); [m.add([(q * W, H - 3, 0), (q * (W + 3.2), H - 3, 0), (q * W, H - 1, 0)], [(0, 0, -1)] * 3, rgb(OLD), [0, 2, 1] if q < 0 else [0, 1, 2]) for q in (-1, 1)]; pane(m, 0, 1.6, H + 2, H + 4, -.04, '#6b4a2a', .6, 6, AMBER); turn(m, k, d, 0, 0, z)
    m.lathe(0, -2, L0, [(5.0, 0), (5.0, .9), (4.7, 1.1), (4.7, H + 1.4), (5.1, H + 1.7), (5.1, H + 2.1)], s, OLD); m.lathe(0, H + .1, L0, [(5.25, 0, TILE), (2.7, 2.6, TILE), (.02, 4.6, tint2(TILE, 1.1))], s, TILE)      # (the choir)
    if not far: [m.lathe(0, y, L0, [(4.725, 0), (4.725, .05)], s, OLDD) for y in np.arange(-.2, H + .8, .85)]; [m.lathe(0, y, L0, [(5.0, 0), (5.0, .28), (4.7, .3)], s, OLDL) for y in (2.0,)]
    for d in (-58, 0, 58): k = len(m.V); pane(m, 0, 1.15, 2.6, 5.9, -4.74, '#6b4a2a', .72, 6, AMBER); not far and (hood(m, 0, 1.15, .3, 5.9, -5.0, -4.7, OLDL, 7), [bx(m, *sorted((e * .575, e * .875)), 2.6, 5.9, -5.0, -4.7, OLDL) for e in (-1, 1)]); turn(m, k, d, 0, 0, L0)
    for d in (-88, -29, 29, 88): k = len(m.V); bx(m, -.4, .4, -2, H - 1, -5.5, -4.6, OLD); turn(m, k, d, 0, 0, L0)
    k = len(m.V); lx(m, -2.6, 2.6, 0, H + 11.5, -2.6, 2.6, OLD)      # (its tower)
    for d in range(4): j = len(m.V); [pane(m, x, .95, H + 7.2, H + 9.6, -2.64, '#3d3024', .5, 5, AMBER) for x in (-1.1, 1.1)]; bx(m, -2.8, 2.8, H + 6.2, H + 6.6, -2.85, -2.6, OLDL, under=True); bx(m, -2.9, 2.9, H + 11, H + 11.5, -3.0, -2.6, OLDL, under=True); not far and courses(m, -2.6, 2.6, H + 3, H + 11, .85, -2.6, OLDD, .045); m.add([(3.1, H + 11.4, -3.1), (-3.1, H + 11.4, -3.1), (0, H + 17, 0)], [(0, .5, -.8)] * 3, rgb(SLATE), [0, 1, 2]); turn(m, j, d * 90)
    m.rod((0, H + 16.8, 0), (0, H + 18.6, 0), .06, .05, 4, IRON); m.box(0, H + 17.8, 0, .7, .08, .08, IRON); turn(m, k, 0, W + .4, 0, -6)
    light(m, lambda x, y, z: .20 * max(0, 1 - y / 9), 0); return m
def tint2(c, k): return '#%02x%02x%02x' % tuple(int(v) for v in tint(c, k))
def balus(far):      # 4 m of stone balustrade with its pier, above the roofs of the city
    m = M(104); a, b, c = '#b5a78c', '#c6b99e', '#d0c4aa'; bx(m, -2.02, 2.02, -1.2, .26, -.22, .22, a); m.quad((-2.02, -1.2, .22), (2.02, -1.2, .22), (2.02, .26, .22), (-2.02, .26, .22), a); balusters(m, -1.74, 1.74, .26, 0, far, .80, b, step=.36)
    m.box(2.0, .2, 0, .52, .92, .52, b); m.box(2.0, 1.12, 0, .64, .10, .64, c); light(m, lambda x, y, z: .05); return m



# ---------------------------------------------------------------------------------------------------------------- the red cabaret, the mills
def sails(R_, arms, blade, cols, far, bulbs, w=1.7):      # four sails about the middle, turning in the plane z = 0
    m = M(110)
    for i in range(4):
        k = len(m.V); m.box(0, 0, 0, .22, R_, .16, arms, glow=.12 if bulbs else 0); n = 7 if not far else 3
        for j in range(n): y = R_ * (.2 + .76 * j / n); h = R_ * .76 / n * .86; m.quad((.12, y, -.04), (w, y, .10), (w, y + h, .10), (.12, y + h, -.04), cols[j % len(cols)], .55 if bulbs else .05, both=True); not far and (m.box(w / 2, y - .05, .03, w, .07, .07, arms))
        m.rod((w, R_ * .18, .1), (w, R_ * .97, .1), .05, .05, 4, arms)
        if bulbs: [bulb(m, x, y, -.16, .15 if not far else .22, far) for y in np.linspace(R_ * .14, R_, 13 if not far else 6) for x in ((0, w) if not far else (0,)) if y > R_ * .19 or x == 0]
        turn3(m, k, i * 90)
    m.lathe(0, 0, -.25, [(.62, 0), (.5, -.25), (.02, -.4)], 10 if not far else 6, GILT if bulbs else '#5a4632', .7 if bulbs else 0, axis=(0, 0, 1)); m.lathe(0, 0, -.2, [(.34, 0), (.34, 1.6)], 8, arms, axis=(0, 0, 1)); return m
def turn3(m, k, deg):      # about z
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    for i in range(k, len(m.V)): x, y, z = m.V[i]; m.V[i] = np.array([x * c - y * s, x * s + y * c, z]); x, y, z = m.N[i]; m.N[i] = np.array([x * c - y * s, x * s + y * c, z])
MILLX = 7.6      # the red mill stands towards that end of its house
TURN = 38      # degrees: how far both mills are turned towards who comes up the road
def about(m, k, zc):
    for i in range(k, len(m.V)): m.V[i] = m.V[i] - [0, 0, zc]
    turn(m, k, -TURN, 0, 0, zc)
RED, REDD, CREAM = '#a82420', '#741617', '#d9c290'
def bulb(m, x, y, z, r, far, col='#fff0c0'): m.lathe(x, y, z, [(.004, -r), (r, 0), (.004, r)], 4 if not far else 3, col, 1)
def bulbs(m, a, b, step, far, r=.10, z=0, col='#fff0c0'):
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a) / (step if not far else step * 2.2)))
    for i in range(n + 1): p = a + (b - a) * i / n; bulb(m, *p, r * 1.15 if not far else r * 1.6, far, col)
def rouge(far):      # the cabaret on the corner: a cream front of arches and bulbs under a red mill, 36 m; no name on it but BAL
    m = M(111); L, H, D = 18, 10.5, 15; lx(m, -L, L, 0, H, 0, D, RED); wall(m, -L, L, 0, H, 0, RED, .9)
    lx(m, -L - .15, L + .15, H - .5, H + .3, -.5, D, CREAM); lx(m, -L - .1, L + .1, 0, .7, -.12, D, REDD)
    n = 9
    for i in range(n):      # nine bays: doors with lit glass, posters between, round windows with cream mouldings above
        x = -L + 2 + i * (2 * L - 4) / (n - 1); door = 3 <= i <= 5; w = 2.5
        pane(m, x, w, .1 if door else .8, 3.0, -.06, '#ffcf86', .85, 8, '#ffe6b4'); hood(m, x, w, .3, 3.0, -.3, 0, CREAM, 8 if not far else 4); [bx(m, *sorted((x + e * w / 2, x + e * (w / 2 + .3))), 0, 3.0, -.3, 0, CREAM) for e in (-1, 1)]
        if not far: R(m, x - .05, x + .05, .1, 4.2, -.1, REDD); R(m, x - w / 2, x + w / 2, 2.95, 3.05, -.1, REDD); door and [m.rod((x + e * .18, 1.0, -.16), (x + e * .18, 1.7, -.16), .025, .025, 4, GILT) for e in (-1, 1)]
        pane(m, x, 1.7, 6.4, 7.9, -.05, '#ffc97a', .7, 7, '#ffe0a8'); hood(m, x, 1.7, .26, 7.9, -.26, 0, CREAM, 7 if not far else 4); [bx(m, *sorted((x + e * .85, x + e * 1.11)), 6.4, 7.9, -.26, 0, CREAM) for e in (-1, 1)]; bx(m, x - 1.3, x + 1.3, 6.15, 6.4, -.4, 0, CREAM, under=True); not far and (R(m, x - .04, x + .04, 6.4, 8.7, -.08, REDD), R(m, x - .85, x + .85, 7.8, 7.88, -.08, REDD))
    for i in range(n + 1): x = -L + 2 + (i - .5) * (2 * L - 4) / (n - 1); x = max(-L + .35, min(L - .35, x)); bx(m, x - .32, x + .32, 0, H - .5, -.22, 0, CREAM); bx(m, x - .45, x + .45, H - 1.3, H - .5, -.4, 0, GILT, .25)
    # the canopy all along, bulbs under and before it, two rows
    bx(m, -L, L, 4.75, 5.35, -2.5, 0, CREAM, .30, under=True); bx(m, -L - .06, L + .06, 5.35, 5.5, -2.62, 0, GILT, .3); m.quad((-L, 4.74, 0), (-L, 4.74, -2.5), (L, 4.74, -2.5), (L, 4.74, 0), '#ffe0a0', .75); bulbs(m, (-L, 5.05, -2.56), (L, 5.05, -2.56), .52, far, .085)
    not far and [bulbs(m, (x, 4.68, -2.2), (x, 4.68, -.5), .55, far, .07) for x in np.linspace(-L + 1, L - 1, 19)]; bulbs(m, (-L, H + .42, -.5), (L, H + .42, -.5), .7, far, .10)
    bx(m, -L + 1, L - .8, H + .3, H + 1.9, -.15, .3, RED); bx(m, -L + .8, L - .6, H + 1.9, H + 2.15, -.25, .4, CREAM); [write(m, t, x, H + .62, -.17, .98, '#ffe9b0', 1, 9, px=9) if not far else R(m, x - 2.6, x + 2.6, H + .8, H + 1.5, -.17, '#ffe9b0', .7) for t, x in (('BAL', 14.9), ('CABARET', -7.4))]
    # posters on the pavement side
    for x, c, c2 in ((-13.9, '#f0c446', '#b3202a'), (-9.9, '#f4ead2', '#1f4e6b'), (10.0, '#f4ead2', '#b3202a'), (13.9, '#8fb6c0', '#2b2f45')): bx(m, x - .62, x + .62, 1.0, 2.9, -.34, 0, GILT, .15); R(m, x - .54, x + .54, 1.08, 2.82, -.36, c, .4); pane(m, x, .5, 1.4, 2.1, -.37, c2, .4, 6)
    # the mill: eight sides, red, a balcony, a cream cap, a door of light; its sails are a piece of their own (hub at 0, 21.6, −4.3)
    k = len(m.V); s = 8; m.lathe(0, H, 0, [(4.6, 0, REDD), (4.5, .4, RED), (3.1, 8.6, RED), (3.1, 8.6), (3.7, 8.8, CREAM), (3.7, 9.4, CREAM), (3.0, 9.4, RED), (2.7, 12.0, RED)], s, RED); m.lathe(0, H + 12.0, 0, [(3.1, 0, CREAM), (3.0, .4, CREAM), (2.5, 1.9, REDD), (1.3, 3.2, REDD), (.02, 3.9, REDD)], s, REDD); turn(m, k, 22.5, 0, 0, 1.5)
    k2 = k
    for i in range(s): a = i / s * 6.28318; [bulbs(m, (math.cos(a + .3927) * 4.62, H + .5, 1.5 + math.sin(a + .3927) * 4.62), (math.cos(a + .3927) * 3.2, H + 8.6, 1.5 + math.sin(a + .3927) * 3.2), .62, far, .09)]
    a = np.linspace(0, 6.283, 25 if not far else 13)[:-1]; [bulb(m, math.cos(t) * 3.8, H + 9.55, 1.5 + math.sin(t) * 3.8, .14 if not far else .2, far) for t in a]
    for y, w in ((H + 2.0, 1.3), (H + 5.4, 1.0)): j = len(m.V); pane(m, 0, w, 0, 1.3, 0, '#ffd890', .95, 6); hood(m, 0, w, .2, 1.3, -.15, .1, CREAM, 6); turn(m, j, 0, 0, y, 1.5 - (4.5 - (y - H) * .165) * .924 - .12)
    m.lathe(0, 21.6, 0, [(.42, -4.0), (.42, 1.5)], 8, REDD, axis=(0, 0, 1)); about(m, k2, 1.5)
    for i in range(k2, len(m.V)): m.V[i] = m.V[i] + [MILLX, 0, 0]
    k = len(m.V); W = D / 2 - .05      # (the flank who comes up the boulevard sees: three great arches with bills in them, pilasters, bulbs)
    for x in (-4.7, 0, 4.7):
        pane(m, x, 3.0, .9, 5.2, -.05, '#ffcf86', .8, 9, '#ffe6b4'); hood(m, x, 3.0, .34, 5.2, -.3, 0, CREAM, 9 if not far else 5); [bx(m, *sorted((x + e * 1.5, x + e * 1.84)), .7, 5.2, -.3, 0, CREAM) for e in (-1, 1)]; not far and ([R(m, x + e - .04, x + e + .04, .9, 6.2, -.09, REDD) for e in (-.5, .5)], [R(m, x - 1.5, x + 1.5, y, y + .08, -.09, REDD) for y in (2.4, 3.8, 5.15)])
        pane(m, x, 1.7, 8.0, 8.9, -.05, '#ffc97a', .7, 7, '#ffe0a8'); hood(m, x, 1.7, .24, 8.9, -.24, 0, CREAM, 7 if not far else 4); bulbs(m, (x - 1.9, 7.3, -.35), (x + 1.9, 7.3, -.35), .5, far, .085)
    for x in (-7.05, -2.35, 2.35, 7.05): bx(m, x - .34, x + .34, 0, H - .5, -.24, 0, CREAM); bx(m, x - .46, x + .46, H - 1.3, H - .5, -.4, 0, GILT, .25)
    bx(m, -W, W, 7.0, 7.25, -.4, 0, CREAM, under=True); bulbs(m, (-W, H + .42, -.35), (W, H + .42, -.35), .7, far, .10); turn(m, k, -90, L, 0, D / 2); light(m, lambda x, y, z: (.30 - .1 * abs(y - 3) / 5) if z < 1 and y < H else .20, 0, AMBER, .1); return m
WOOD, WOODD, WOODL = '#8a7358', '#5f4d3a', '#a88e6c'
def moulin(far):      # the wooden mill on its mound of a house, the garden wall and gate under it, the cat on the eaves; hub at (0, 15.6, −3.7)
    m = M(112); W, D, H = 9.0, 8.5, 5.0; PL = '#cdbb93'
    lx(m, -W, W, -2.5, H, 0, D, PL); wall(m, -W, W, -2.5, H, 0, PL, .85); bx(m, -W, W, -2.5, .7, -.12, 0, '#a89c86')
    for x, w, g in ((-6.6, 1.5, 1), (-3.4, 1.5, 1), (3.4, 1.5, 1), (6.6, 1.5, 1)): R(m, x - w / 2, x + w / 2, 1.3, 3.5, -.04, '#ffcf86', .8, 0, '#ffe2b0'); [bx(m, x + e * (w / 2 + .42) - .38, x + e * (w / 2 + .42) + .38, 1.2, 3.6, -.10, 0, '#3f6a5c') for e in (-1, 1)]; not far and (R(m, x - .04, x + .04, 1.3, 3.5, -.07, '#f4ecd8'), R(m, x - w / 2, x + w / 2, 2.6, 2.68, -.07, '#f4ecd8'), bx(m, x - w / 2, x + w / 2, 1.0, 1.25, -.4, 0, '#7a4a2c'), [m.ball(x - .6 + i * .3, 1.35, -.25, .13, ('#e23d4f', '#f2a2b8', '#d8452e')[i % 3], 4) for i in range(5)])
    pane(m, 0, 1.9, 0, 2.6, -.05, '#6b3a24', .1, 8); hood(m, 0, 1.9, .3, 2.6, -.25, 0, '#cdbfa4', 8); m.ball(0, 3.9, -.35, .16, WARM, 6, 1); bx(m, -W - .3, W + .3, H, H + .25, -.55, 0, WOODD, under=True)
    for q in (0, 1): k = len(m.V); m.quad((W + .4, H + .1, 0 - .5), (-W - .4, H + .1, -.5), (-W * .8, H + 2.6, D / 2), (W * .8, H + 2.6, D / 2), TILE, both=True); q and turn(m, k, 180, 0, 0, D)
    for q in (-1, 1): m.add([(q * (W + .4), H + .1, -.5), (q * (W + .4), H + .1, D + .5), (q * W * .8, H + 2.6, D / 2)], [(q, .5, 0)] * 3, rgb(TILE), [0, 2, 1] if q > 0 else [0, 1, 2])
    zc = D / 2; k = len(m.V); b = 2.45; [m.rod((x * 2.9, H - 1, zc + z * 2.9), (x * 1.9, H + 4.6, zc + z * 1.9), .22, .2, 5, WOODD) for x in (-1, 1) for z in (-1, 1)]      # its legs
    for y in (H + 2.8, H + 4.3): lx(m, -2.6, 2.6, y, y + .22, zc - 2.6, zc + 2.6, WOODD)
    lx(m, -b, b, H + 4.5, H + 12.6, zc - b, zc + b, WOOD)      # the box of boards
    if not far:
        for d in range(4): j = len(m.V); [R(m, x, x + .07, H + 4.5, H + 12.6, -b - .015, WOODD) for x in np.arange(-b + .3, b, .42)]; bx(m, -b - .1, -b + .15, H + 4.5, H + 12.6, -b - .1, -b, WOODL); bx(m, b - .15, b + .1, H + 4.5, H + 12.6, -b - .1, -b, WOODL); turn(m, j, d * 90, 0, 0, zc)
    j = len(m.V); R(m, -.5, .5, H + 6.4, H + 7.8, -b - .03, '#ffc97a', .85); bx(m, -.65, .65, H + 6.2, H + 6.4, -b - .2, -b, WOODL); turn(m, j, 0, 0, 0, zc)
    for q in (-1, 1): m.quad((q * (b + .45), H + 12.3, zc - b - .8), (q * (b + .45), H + 12.3, zc + b + .4), (0, H + 15.2, zc + b + .4), (0, H + 15.2, zc - b - .8), WOODD, both=True)
    for z in (zc - b, zc + b): m.add([(b, H + 12.6, z), (-b, H + 12.6, z), (0, H + 15, z)], [(0, 0, -1 if z < zc else 1)] * 3, rgb(WOOD), [0, 1, 2] if z < zc else [0, 2, 1])
    m.rod((0, H + 10.6, zc - b), (0, H + 10.6, -1.0), .26, .26, 6, WOODD); about(m, k, zc)
    cat(m, 5.4, H + .27, -.38, 14, 1.5); light(m, lambda x, y, z: .22 * max(0, 1 - y / 7) + .10, 0); return m


# ---------------------------------------------------------------------------------------------------------------- the boulevards' three
def rotonde(far):      # the round pavilion at the park's gate: sixteen columns, a low dome
    m = M(120); s = 32 if not far else 16; N = 16; r = 6.4; m.lathe(0, 0, 0, [(r + 1.2, 0), (r + 1.2, .22), (r + .9, .24), (r + .9, .5), (.1, .52)], s, KERB); m.lathe(0, .5, 0, [(r - 1.5, 0, '#cbbb99'), (r - 1.5, 5.6, OLDL), (r - 1.2, 6.0)], s, OLDL)
    for i in range(N): a = (i + .5) / N * 6.28318; m.lathe(math.cos(a) * r, .5, math.sin(a) * r, [(.46, 0), (.46, .25), (.36, .35), (.33, 4.8), (.46, 5.1), (.5, 5.4)], 8 if not far else 5, WHIL)
    m.lathe(0, 5.8, 0, [(r - .6, 0), (r + .5, .01), (r + .55, .9), (r + 1.0, 1.1), (r + 1.0, 1.5), (r + .2, 1.7), (r - 1.2, 1.9), (r - 1.2, 3.9), (r - .8, 4.1), (r - .8, 4.5), (r - 1.3, 4.6)], s, OLDL); T = np.linspace(0, 1.45, 7 if not far else 4); m.lathe(0, 10.35, 0, [((r - 1.3) * math.cos(t), 3.2 * math.sin(t), tint2(SLATE, .92 + .06 * (i % 2) * 2)) for i, t in enumerate(T)] + [(.5, 3.3), (.45, 3.9), (.02, 4.9)], s, SLATE)
    ringof(m, 8, r - 1.5, lambda i: (pane(m, 0, 1.5, .7, 3.2, -(r - 1.5) - .04, '#ffcf86', .85, 7, '#ffe6b4'), hood(m, 0, 1.5, .22, 3.2, -(r - 1.5) - .16, -(r - 1.5) + .1, WHIL, 6))); not far and ringof(m, 24, r - 1.2, lambda i: R(m, -.35, .35, 8.1, 9.2, -(r - 1.2) - .03, WHID), off=.5)
    light(m, lambda x, y, z: .34 - .22 * min(1, y / 10), 0); return m
def grille_or(far):      # 5 m of the park's fence: black bars, gilded points, a stone foot
    m = M(121); m.box(0, 0, 0, 5.0, .62, .5, KERB); I = '#1f2a2a'; n = 22 if not far else 9
    for y in (.8, 2.55): m.box(0, y, 0, 5.0, .07, .07, I)
    for i in range(n): x = -2.5 + 5 * (i + .5) / n; w = .045 if not far else .07; bx(m, x - w / 2, x + w / 2, .62, 2.9, -w / 2, w / 2, I, top=False); m.lathe(x, 2.88, 0, [(.05, 0), (.075, .08), (.002, .34)], 4 if not far else 3, GILT, .32, .5)
    m.box(-2.5, 0, 0, .18, 3.1, .18, I); m.ball(-2.5, 3.25, 0, .16, GILT, 6 if not far else 4, .35, .6)
    if not far: [m.ring(-2.5 + 5 * (i + .5) / 5, 2.18, 0, .27, .03, 10, GILT, sides=3) for i in range(5)]
    return m
def portail(far):      # the great gates, 11 m, open: iron and gold, two lamps on the piers
    m = M(122); I = '#1f2a2a'; s = 8 if not far else 5
    for q in (-1, 1):
        for x in (3.4, 6.0): m.box(q * x, 0, 0, .72, .8, .72, KERB); [m.rod((q * x + a, .8, b), (q * x + a, 5.4, b), .05, .05, 4, I) for a in (-.24, .24) for b in (-.24, .24)]; [m.box(q * x, y, 0, .66, .12, .66, GILT, glow=.3, gloss=.5) for y in (.8, 3.0, 5.35)]; m.lathe(q * x, 5.45, 0, [(.36, 0), (.12, .3), (.30, .6), (.10, .95), (.02, 1.25)], s, GILT, .4, .6)
        m.ball(q * 6.0, 6.95, 0, .3, WARM, 8 if not far else 5, 1)
        j = len(m.V); n = 13 if not far else 5; rise = lambda t: 3.6 + 1.5 * t ** 2      # a leaf, swung back
        for i in range(n + 1): t = i / n; x = 3.1 * (1 - t) ; w = .05 if not far else .1; bx(m, x - w / 2, x + w / 2, .15, rise(1 - t) if 0 else 3.6 + 1.4 * t * t, -.03, .03, I, top=False); m.lathe(x, 3.55 + 1.4 * t * t, 0, [(.05, 0), (.08, .1), (.002, .4)], 4 if not far else 3, GILT, .4, .5)
        for y in (.2, 1.5, 3.3): bx(m, 0, 3.1, y, y + .09, -.05, .05, I)
        for y, r in (((.86, .5), (2.4, .62)) if not far else ()): [m.ring(x, y, 0, r * .8, .04, 12, GILT, sides=3) for x in (.8, 2.25)]; m.ball(1.55, y, 0, .22, GILT, 6, .4, .6)
        turn(m, j, 62 * q if q > 0 else 180 - 62, q * 3.1, 0, 0)
    A = np.linspace(0, np.pi, 13 if not far else 7); p = lambda t, r: (-math.cos(t) * (3.4 + r), 5.6 + math.sin(t) * (1.3 + r), 0); [m.rod(p(a, 0), p(b, 0), .06, .06, 4, I) for a, b in zip(A, A[1:])]; [m.rod(p(a, .45), p(b, .45), .05, .05, 4, GILT) for a, b in zip(A, A[1:])]; [m.ball(*p(a, .22), .13, GILT, 5, .4, .6) for a in A[1:-1]]; m.ball(0, 7.75, 0, .34, WARM, 8, 1); m.lathe(0, 8.05, 0, [(.3, 0), (.1, .3), (.02, .8)], 6, GILT, .4, .6)
    return m
def jardin(L):      # the lawns that climb from the road to the basilica's terrace, east of its stairs: three steps, each a low wall, clipped box and flowers, a cone of yew here and there; y above 110, from JARDIN
    from paris.junctions import Lap
    def f(far):
        m = M(105); Q = Lap(); ox, oz = JARDIN; a, b = 5150.0, 5236.0; n = 14; T = np.linspace(a, b, n + 1); LAT = (10.2, 16.6, 23.0, 30.5); p = lambda t, l: (lambda u, o: (o[0] + u[1] * l - ox, o[1] - u[0] * l - oz))(Q.dir(t), Q.at(t)); G = lambda x, z: L(ox + x, oz + z) - 110
        lv = []
        for k in range(3):      # each lawn in three levels along the road, over all of the ground beneath it
            h = [max(G(*p(t, l)) for t in np.linspace(T[i], T[i + 1], 4) for l in np.linspace(LAT[k], LAT[k + 1], 5)) for i in range(n)]; lv.append([max(h[max(0, 5 * (i // 5) - 0):5 * (i // 5) + 5]) + .12 for i in range(n)])
        for k in range(3):
            for i in range(n):
                y = lv[k][i]; A, B, C_, D = p(T[i], LAT[k]), p(T[i + 1], LAT[k]), p(T[i + 1], LAT[k + 1] + .3), p(T[i], LAT[k + 1] + .3); q = lambda P_, h: (P_[0], h, P_[1]); y0 = (lv[k - 1][i] if k else min(G(*A), G(*B))) - .8
                for u in range(3): v = lambda P_, R_, t: (P_[0] + (R_[0] - P_[0]) * t, y, P_[1] + (R_[1] - P_[1]) * t); top(m, [v(A, D, u / 3), v(B, C_, u / 3), v(B, C_, (u + 1) / 3), v(A, D, (u + 1) / 3)], tint(('#6f8a45', '#7b9650')[(u + i) % 2], 1))
                m.quad(q(A, y0), q(B, y0), q(B, y + .12), q(A, y + .12), tint(OLD, .92), both=True); d = np.array([D[0] - A[0], D[1] - A[1]]); d /= np.linalg.norm(d); o = lambda P_, w, h: (P_[0] + d[0] * w, h, P_[1] + d[1] * w)
                top(m, [o(A, -.08, y + .13), o(B, -.08, y + .13), o(B, .42, y + .13), o(A, .42, y + .13)], OLDL); m.quad(o(A, .5, y), o(B, .5, y), o(B, .5, y + .72), o(A, .5, y + .72), '#466332', both=True); top(m, [o(A, .5, y + .72), o(B, .5, y + .72), o(B, 1.15, y + .72), o(A, 1.15, y + .72)], '#557539'); m.quad(o(A, 1.15, y), o(B, 1.15, y), o(B, 1.15, y + .72), o(A, 1.15, y + .72), '#3f5a2d', both=True)
                for w in range(6 if not far else 2): t = (w + .5) / (6 if not far else 2); x, z = A[0] + (B[0] - A[0]) * t + d[0] * 1.6, A[1] + (B[1] - A[1]) * t + d[1] * 1.6; m.ball(x, y + .16, z, .24 if not far else .5, ('#e23d4f', '#f2a2b8', '#f4efe4', '#f0c446')[(w + i * 2 + k) % 4], 5, sy=.8)
                if i % 5 == 0 and k < 3 or i == n - 1:      # the ends of a level
                    E = (A, D) if i % 5 == 0 else (B, C_); m.quad(q(E[0], y - 4), q(E[1], y - 4), q(E[1], y), q(E[0], y), tint(OLD, .85), both=True)
                if (i + k) % 3 == 1: x, z = [(A[j] + B[j] + C_[j] + D[j]) / 4 for j in (0, 1)]; m.lathe(x, y - .05, z, [(.75, 0), (.8, .3), (.45, 1.6), (.02, 3.0)], 8 if not far else 5, '#3f5f34')
        return m
    return f
JARDIN = (1770.0, -1245.0)
def collines(far):      # what lies round the city: rows of far roofs, then the wooded hills of its rim, all in the evening's haze (y above 30 m; about the middle of the map)
    m = M(106); G = np.random.default_rng(5); n = 96; H = lambda a: 62 + 78 * max(0, math.cos(math.radians(a - 225))) + 46 * max(0, math.cos(math.radians((a - 285) * 2))) + 12 * math.sin(a * .21) + 9 * math.sin(a * .53 + 1); p = lambda a, r, y: (math.sin(math.radians(a)) * r, y, -math.cos(math.radians(a)) * r)
    for i in range(n):
        a, b = i * 360 / n, (i + 1) * 360 / n; k = len(m.V); m.quad(p(a, 7000, -12), p(b, 7000, -12), p(b, 7000, H(b)), p(a, 7000, H(a)), '#8f90a0'); m.C[k:] = [rgb('#a9a3a4')] * 2 + [rgb('#858a9c')] * 2; m.N[k:] = [np.array([0, .8, .2])] * 4
    for r, c, h0, h1 in ((6300, '#a49c9a', 34, 62), (5700, '#aba091', 26, 52), (5150, '#b0a48f', 20, 44)):
        a = G.uniform(0, 2)
        while a < 360: w = G.uniform(1.8, 4.2); h = G.uniform(h0, h1); k = len(m.V); m.quad(p(a, r, -10), p(a + w, r, -10), p(a + w, r, h * .8), p(a, r, h * .8), tint(c, G.uniform(.88, 1.08)), .05); m.quad(p(a + .08, r, h * .8), p(a + w - .08, r, h * .8), p(a + w - .16, r + 30, h), p(a + .16, r + 30, h), tint('#77788a', G.uniform(.9, 1.1))); m.N[k:] = [np.array([0, .7, .3])] * 8; a += w * G.uniform(.85, 1.25)
    return m
def bacs(kind):      # five crates of a stall, heaped up; the market's fourteen stalls take them in turn
    def f(far):
        m = M(121 + kind); K = (('#d8452e', '#f0a03a', '#7aa04a', '#e8c84a', '#8a3a5a'), ('#7aa04a', '#e9e2cc', '#d8452e', '#c98a42', '#e8c84a'))[kind]
        for u, c in enumerate(K):
            x = -1.2 + u * .6; m.box(x, 0, 0, .54, .12, .98, '#a88456')
            if far: m.box(x, .1, 0, .46, .12, .88, c, glow=.10)
            else: [m.lathe(x - .13 + .26 * (t % 2), .10, -.33 + .22 * (t // 2), [(.13, 0), (.11, .10), (.01, .15)], 5, c, .10) for t in range(8)]
        return m
    return f
HALLE = [[f'cm_bacs{1 + (i + (q > 0)) % 2}', -13 + 26 * (i + .5) / 7, .85, q * 1.75, 180 if q > 0 else 0] for q in (-1, 1) for i in range(7)]
def halle(far):      # the little covered market on the promenade: green iron, a glass roof with a raised light, stalls heaped up under the lamps; 26 × 7 m, open on every side
    m = M(123); L, W, H = 13, 3.4, 4.3; G, GD = '#3f7a62', '#2c5a48'; n = 7
    lx(m, -L - .3, L + .3, -.05, .10, -W - .3, W + .3, KERB)
    for i in range(n + 1):
        x = -L + 2 * L * i / n
        for q in (-1, 1): m.lathe(x, .1, q * W, [(.17, 0), (.17, .3), (.09, .45), (.075, 3.6), (.15, 3.8)], 6 if not far else 4, G)
        for q in (-1, 1): m.rod((x, H - .1, q * W), (x, H + 1.9, q * .9), .06, .06, 4, G)
        if not far and i < n:
            for q in (-1, 1): j = len(m.V); w = 2 * L / n; A = np.linspace(0, np.pi, 9); [m.rod((-math.cos(a) * w * .46, 3.1 + math.sin(a) * .85, 0), (-math.cos(b) * w * .46, 3.1 + math.sin(b) * .85, 0), .04, .04, 3, G) for a, b in zip(A, A[1:])]; m.ring(0, 3.5, 0, .22, .03, 8, GILT, sides=3); turn(m, j, 0, x + w / 2, 0, q * W)
    for q in (-1, 1): lx(m, -L - .1, L + .1, 3.95, 4.25, q * W - .08, q * W + .08, G); m.quad((-L - .3, H - .08, q * (W + .55)), (L + .3, H - .08, q * (W + .55)), (L + .3, H + 1.95, q * .9), (-L - .3, H + 1.95, q * .9), '#c8d8c4', .34, .3, both=True); lx(m, -L - .3, L + .3, H - .2, H - .02, q * (W + .55) - .07, q * (W + .55) + .07, GD); m.quad((-L, H + 2.6, q * 1.15), (L, H + 2.6, q * 1.15), (L, H + 3.2, 0), (-L, H + 3.2, 0), GD, both=True); m.quad((-L, H + 1.95, q * .9), (L, H + 1.95, q * .9), (L, H + 2.6, q * .9), (-L, H + 2.6, q * .9), '#ffe0a0', .7, both=True)
    for i in range(n * 2 + 1 if not far else 0): x = -L + L * i / n; [m.rod((x, H, q * (W + .5)), (x, H + 2.0, q * .9), .03, .03, 3, GD) for q in (-1, 1)]
    for e in (-1, 1):      # the ends: a fan of glass over the way in, the word on a board
        j = len(m.V); m.add([(W + .5, H, 0), (-W - .5, H, 0), (-.9, H + 1.95, 0), (.9, H + 1.95, 0)], [(0, 0, -1)] * 4, rgb('#ffe6b0'), [0, 1, 2, 0, 2, 3], .55); [m.rod((0, H + .0, -.05), (math.cos(a) * 3.2 * (1 if 0 else 1), H + math.sin(a) * 1.85, -.05), .035, .035, 3, GD) for a in np.linspace(.35, 2.8, 6)]; bx(m, -2.0, 2.0, H - .62, H - .05, -.14, 0, GD); write(m, 'MARCHÉ', 0, H - .52, -.16, .38, '#ffe9b0', .9, 3.6, px=10) if not far else R(m, -1.2, 1.2, H - .5, H - .2, -.16, '#ffe9b0', .7); turn(m, j, 90 * e, -e * (L + .3), 0, 0)
    K = ['#d8452e', '#f0a03a', '#7aa04a', '#e8c84a', '#8a3a5a', '#e9e2cc', '#c98a42']
    for q in (-1, 1):
        for i in range(n):
            x = -L + 2 * L * (i + .5) / n; lx(m, x - 1.5, x + 1.5, .1, .85, q * 1.75 - .55, q * 1.75 + .55, ('#8a6a48', '#7a5a3a')[i % 2]); m.ball(x, 3.0, q * 1.75, .13, WARM, 6 if not far else 4, 1); m.rod((x, 3.1, q * 1.75), (x, H + .6, q * 1.75), .012, .012, 3, '#22302a')
            if i % 2 == (q > 0): person(m, x, .1, q * .7, 180 if q > 0 else 0, ('#e9e2d2', '#4a6a8a', '#7a3a3a', '#5a7a4a')[(i + (q > 0)) % 4], '#3a3a42', i % 4, far=far)
    return m
def theatre(far):      # a theatre front against the houses, 15 m: a canopy of bulbs, five doors of light, the board, columns and tall windows over it, masks in the gable
    m = M(124); L, H = 7.6, 13.4; ST, SL, SD = '#cdbc98', '#dccdaa', '#a5916c'; k0 = 0; lx(m, -L, L, 0, H, -.7, .4, ST); wall(m, -L, L, 0, H, -.7, ST, .9); bx(m, -L - .25, L + .25, H, H + .7, -1.3, .4, SL, under=True); bx(m, -L - .1, L + .1, 4.9, 5.3, -1.0, -.7, SL, under=True)
    m.add([(L * .72, H + .7, -.9), (-L * .72, H + .7, -.9), (0, H + 3.3, -.9)], [(0, 0, -1)] * 3, rgb(ST), [0, 1, 2]); [m.quad((q * L * .76, H + .65, -1.2), (0, H + 3.5, -1.2), (0, H + 3.5, .4), (q * L * .76, H + .65, .4), SL, both=True) for q in (-1, 1)]
    m.ring(0, H + 1.65, -1.0, .72, .12, 16 if not far else 8, GILT, sides=4); m.K[-1] = m.K[-1]; pane(m, 0, .9, H + 1.2, H + 1.65, -.95, '#ffe0a0', .8, 6); [m.rod((q * .35, H + 1.0, -1.05), (q * 1.6, H + 1.25, -1.0), .10, .03, 4, GILT) for q in (-1, 1)]
    for i in range(5):
        x = -5.6 + i * 2.8; R(m, x - .95, x + .95, .1, 3.4, -.76, '#ffcf86', .95, 0, '#ffe8bc')
        if not far: [R(m, x + e, x + e + .07, .1, 3.4, -.8, '#5a2a22') for e in (-.95, -.04, .88)]; R(m, x - .95, x + .95, 2.5, 2.58, -.8, '#5a2a22'); [m.rod((x + e * .15, 1.0, -.86), (x + e * .15, 1.6, -.86), .025, .025, 4, GILT) for e in (-1, 1)]
        pane(m, x, 1.6, 6.3, 9.6, -.76, '#ffc97a', .75, 7, '#ffe0a8'); hood(m, x, 1.6, .24, 9.6, -.95, -.7, SL, 7 if not far else 4); not far and (R(m, x - .04, x + .04, 6.3, 10.4, -.8, SL), R(m, x - .8, x + .8, 8.2, 8.28, -.8, SL), bx(m, x - 1.1, x + 1.1, 5.9, 6.1, -1.3, -.7, SL, under=True), [m.rod((x - 1.0 + u * .25, 6.1, -1.25), (x - 1.0 + u * .25, 6.85, -1.25), .02, .02, 3, IRON) for u in range(9)], m.box(x, 6.85, -1.25, 2.1, .05, .05, IRON))
    for i in range(6): x = -7.0 + i * 2.8; m.lathe(x, 5.3, -1.0, [(.36, 0), (.36, .2), (.26, .35), (.23, 6.0), (.38, 6.5), (.42, 6.7)], 9 if not far else 5, SL); bx(m, x - .42, x + .42, 12.0, 12.5, -1.4, -.7, SL, under=True); x and bx(m, x - .28, x + .28, 0, 4.6, -.95, -.7, '#7a2320')
    bx(m, -L, L, 12.5, 13.1, -1.25, -.7, SL, under=True)
    z0 = -2.35; bx(m, -6.6, 6.6, 3.75, 4.85, z0, -.7, '#7a2320', .10, under=True); m.quad((-6.6, 3.73, -.7), (-6.6, 3.73, z0), (6.6, 3.73, z0), (6.6, 3.73, -.7), '#ffdf9c', .95); R(m, -6.2, 6.2, 3.95, 4.65, z0 - .02, '#fff1cf', .85); write(m, 'CE SOIR · LA DERNIÈRE VALSE', 0, 4.07, z0 - .04, .46, '#7a1a1e', 0, 11.6, px=11) if not far else R(m, -4.6, 4.6, 4.2, 4.42, z0 - .04, '#a04a40')
    bulbs(m, (-6.6, 4.92, z0 - .05), (6.6, 4.92, z0 - .05), .42, far, .075); bulbs(m, (-6.6, 3.7, z0 - .05), (6.6, 3.7, z0 - .05), .42, far, .075); not far and [bulbs(m, (x, 3.66, z0 + .3), (x, 3.66, -1.0), .5, far, .06) for x in np.linspace(-6, 6, 9)]
    for q in (-1, 1): bulbs(m, (q * 6.6, 4.9, z0), (q * 6.6, 4.9, -.8), .42, far, .075); m.rod((q * 6.2, 4.85, z0 + .2), (q * 6.2, 7.6, -.8), .03, .03, 4, IRON); bx(m, q * 7.05 - .42, q * 7.05 + .42, 1.0, 2.9, -.98, -.7, GILT, .2) if 0 else None
    light(m, lambda x, y, z: (.34 - .20 * min(1, abs(y - 5) / 9)), 0, AMBER, .12); return m


# ---------------------------------------------------------------------------------------------------------------- the old street's bare sides, the roofs of Paris
BRICK, POT, ZINC, ZINL = '#96604a', '#b8683f', '#7f8995', '#98a2ac'
def leaves(m, x0, x1, y1, z, far, n, edge=None):      # ivy over a wall: small flat tufts, thick at the foot and along one side, thin at its rim
    for i in range(n if not far else n // 6):
        x, t = m.R.uniform(x0, x1), m.R.random() ** 1.25; top_ = y1 * (edge((x - x0) / (x1 - x0)) if edge else 1); y = t * top_; r = m.R.uniform(.22, .40) * (2.6 if far else 1) * (1 - .35 * t); c = tint(('#4f6f35', '#5d7f3d', '#44632f', '#6d8a42')[m.R.integers(4)], m.R.uniform(.82, 1.12)); k = len(m.V)
        m.add([(x, y, z - .17)] + [(x + math.cos(a) * r * m.R.uniform(.75, 1.15), y + math.sin(a) * r * m.R.uniform(.75, 1.15) - .05, z - .03) for a in np.arange(6) * 1.0472], [(0, .1, -1)] + [(math.cos(a) * .6, math.sin(a) * .6 + .1, -.7) for a in np.arange(6) * 1.0472], np.array([np.clip(c * 1.15, 0, 255)] + [c * .8] * 6), [q for j in range(6) for q in (0, 1 + (j + 1) % 6, 1 + j)])
def stack(m, x, y, z, w, h, pots, far, along=0):      # a chimney wall with its row of clay pots
    k = len(m.V); m.box(0, 0, 0, w, h, .62, BRICK); m.box(0, h, 0, w + .16, .14, .80, OLDL)
    for i in range(pots if not far else 0): m.lathe(-w / 2 + w * (i + .5) / pots, h + .14, 0, [(.13, 0), (.10, .5), (.13, .56), (.09, .57)], 6, tint2(POT, .9 + .2 * ((i * 7) % 3) / 2))
    if far: m.box(0, h + .14, 0, w * .9, .45, .2, POT)
    turn(m, k, along, x, y, z)
def pignon(H, kind, low=0):      # the bare end wall of a house, 11 m broad: fresh plaster, corner stones, a cornice, chimneys; an old painted advertisement or ivy, two or three lit windows
    def f(far):
        m = M(130 + kind); W = 5.55; c = ('#cdb893', '#c9b795', '#d2bf9c', '#c4ae88')[kind % 4]; wall(m, -W, W, -1.2, H, 0, c, .80); [m.quad((q * W, -1.2, 0), (q * W, -1.2, .5), (q * W, H, .5), (q * W, H, 0), c, both=True) for q in (-1, 1)]; bx(m, -W, W, -1.2, .9, -.07, 0, OLDD)
        for q in (-1, 1):
            for i in range(int(H / .62) if not far else 0): w = .62 if i % 2 else .42; R(m, *sorted((q * W, q * (W - w))), .9 + i * .62, .9 + i * .62 + .56, -.035, OLDL) if .9 + i * .62 + .56 < H - .4 else None
        def light_window(x, y, on=1):
            R(m, x - .5, x + .5, y, y + 1.6, -.03, '#e8b060' if on else '#4f5660', .5 if on else .04, 0, '#ffdf9a' if on else None)
            if not far: R(m, x - .03, x + .03, y, y + 1.6, -.05, '#e9e2d0'); R(m, x - .5, x + .5, y + .95, y + 1.0, -.05, '#e9e2d0'); [bx(m, x + e * .80 - .27, x + e * .80 + .27, y - .04, y + 1.64, -.08, 0, ('#4d6b5c', '#5a7486', '#7a3b34', '#4d6b5c')[kind % 4]) for e in (-1, 1)]; bx(m, x - .62, x + .62, y - .14, y, -.18, 0, OLDL, under=True)
        if not low:
            bx(m, -W - .1, W + .1, H - .35, H, -.28, .3, OLDL, under=True); stack(m, -2.6, H - .2, .7, 3.0, 4.2, 6, far); stack(m, 2.4, H - .2, .8, 2.2, 3.5, 4, far)
        if kind == 1 or kind == 3 or low:
            leaves(m, -W + .1, W - .1, H * (.92 if low else .86), 0, far, 330 if low else 700, (lambda t: .55 + .45 * math.sin(t * 3 + .6)) if low else (lambda t: .30 + .70 * max(0, 1 - 1.55 * t) + .25 * max(0, t - .7)))
            for x, y, on in (((-1.6, 3.4, 1), (2.0, 3.4, 0)) if low else ((-2.6, H * .72, 1), (-2.6, H * .54, 0), (-2.6, H * .36, 1), (1.6, H * .80, 1), (.6, H * .22, 1))): light_window(x, y, on)
        else:
            T, ink, words, art = {0: ('#2f5f7c', '#f2e2ba', ('BAINS', 'DE LA', 'BUTTE'), 'sun'), 2: ('#7c2f26', '#f4dfae', ('CAFÉ', 'DU', 'MOULIN'), 'cup'), 4: ('#5b3a28', '#f3d9a4', ('CHOCOLAT', 'DU', 'SOIR'), 'moon'), 6: ('#2f5a45', '#f2e2ba', ('BAL', 'TOUS LES', 'SOIRS'), 'moon')}[kind]; x0, x1, y0, y1 = -4.5, 4.5, H * .30, H * .90; mix = lambda a, k: rgb(a) * (1 - k) + rgb(c) * k
            R(m, x0, x1, y0, y1, -.02, mix(T, .22)); [R(m, a, b, u, v, -.035, mix(ink, .18), .05) for a, b, u, v in ((x0 + .2, x1 - .2, y0 + .2, y0 + .32), (x0 + .2, x1 - .2, y1 - .32, y1 - .2), (x0 + .2, x0 + .32, y0 + .2, y1 - .2), (x1 - .32, x1 - .2, y0 + .2, y1 - .2))]
            h = y1 - y0; g = lambda t, y, k: write(m, t, 0, y0 + h * y, -.04, h * k, '#%02x%02x%02x' % tuple(int(v) for v in mix(ink, .10)), .10, 7.6, px=11) if not far else R(m, -3.2 * min(1, len(t) / 6), 3.2 * min(1, len(t) / 6), y0 + h * y + .2, y0 + h * (y + k) - .2, -.04, mix(ink, .35), .06)
            g(words[0], .30, .15); g(words[1], .215, .055); g(words[2], .06, .13); cy = y0 + h * .70; r = h * .15; n = 18 if not far else 9; A = np.arange(n) * 2 * np.pi / n; disc_ = lambda x, y, r, col, z, gl=.08: m.add([(x, y, z)] + [(x + math.cos(a) * r, y + math.sin(a) * r, z) for a in A], [(0, 0, -1)] * (n + 1), col, [q for j in range(n) for q in (0, 1 + (j + 1) % n, 1 + j)], gl)
            if art == 'sun': disc_(0, cy, r * .62, mix('#f0b84a', .1), -.05); [m.quad((math.cos(a - .09) * r * .74, cy + math.sin(a - .09) * r * .74, -.05), (math.cos(a) * r * 1.15, cy + math.sin(a) * r * 1.15, -.05), (math.cos(a) * r * 1.15, cy + math.sin(a) * r * 1.15, -.05), (math.cos(a + .09) * r * .74, cy + math.sin(a + .09) * r * .74, -.05), mix('#f0b84a', .1), .08, both=True) if 0 else m.add([(math.cos(a - .1) * r * .74, cy + math.sin(a - .1) * r * .74, -.05), (math.cos(a + .1) * r * .74, cy + math.sin(a + .1) * r * .74, -.05), (math.cos(a) * r * 1.18, cy + math.sin(a) * r * 1.18, -.05)], [(0, 0, -1)] * 3, mix('#f0b84a', .1), [0, 1, 2, 0, 2, 1], .08) for a in np.arange(14) * 2 * np.pi / 14]
            elif art == 'moon': disc_(0, cy, r, mix('#f0c86a', .1), -.05); disc_(-r * .42, cy + r * .16, r * .86, mix(T, .22), -.06, 0); [disc_(x, y, .16, mix('#f4e6c0', .1), -.05) for x, y in ((2.4, cy + 1), (-2.8, cy + .4), (2.9, cy - .9))]
            else: k = len(m.V); R(m, -r * .8, r * .8, cy - r * .7, cy + r * .5, -.05, mix('#f2e2ba', .1), .08); disc_(-r * 1.0, cy, r * .42, mix('#f2e2ba', .1), -.045); disc_(-r * 1.0, cy, r * .24, mix(T, .22), -.055, 0); R(m, -r * 1.3, r * 1.3, cy - r * .95, cy - r * .78, -.05, mix('#f2e2ba', .1), .08); [R(m, x, x + .12, cy + r * .62, cy + r * 1.1, -.05, mix('#f2e2ba', .3), .05) for x in (-r * .4, 0, r * .4)]
            leaves(m, W - 2.6, W - .1, H * .62, 0, far, 170, lambda t: .25 + .75 * t); light_window(-3.6 if kind else 3.4, H * .12)
        return m
    return f
GABLES = ((18.0, 0), (22.3, 1), (8.0, 1, 1), (21.6, 2), (18.2, 4), (22.0, 3), (18.3, 6))      # (height, what is on it: the ends that montmartre.py covers, in its order)
def toit(kind):      # a Paris house seen from above: three rows of windows at most, the slate slope with its lit dormers, the zinc over it in seamed sheets, skylights, chimney walls, a pot plant; its highest point is y = 0
    W, D = ((15, 12), (21, 12.5), (27, 13), (18, 13))[kind]
    def f(far):
        m = M(140 + kind); w, d = W / 2, D / 2; Z, B = -1.7, -5.2; c = ('#d3c5a6', '#cbbb9a', '#dacdb0', '#d0c0a0')[kind]      # the zinc from 0 to Z, the slate from Z to B, the walls below
        for q in (0, 1):      # both long sides
            k = len(m.V); a, b = d - 2.0, d - .5; ins = 1.6
            zc = lambda i, j: tint((ZINC, ZINL)[(i + j) % 2], 1 + .05 * math.sin(i * 2.1)); n = max(3, int(W / 1.15)) if not far else 3
            for i in range(n): x0, x1 = -w + ins * 0 + W * i / n, -w + W * (i + 1) / n; m.quad((x1, Z, -a), (x0, Z, -a), (x0, 0, 0), (x1, 0, 0), zc(i, q)); not far and m.quad((x0 - .025, Z + .05, -a), (x0 + .025, Z + .05, -a), (x0 + .025, .05, 0), (x0 - .025, .05, 0), '#5f6872', both=True)
            m.quad((w, B, -b), (-w, B, -b), (-w, Z, -a), (w, Z, -a), '#56606d'); bx(m, -w, w, Z - .12, Z + .10, -a - .14, -a + .1, '#8b94a0', under=True); bx(m, -w - .15, w + .15, B - .32, B, -b - .42, -b, OLDL, under=True); R(m, -w, w, B - 15, B, -b + .02, c, 0, 0)
            nb = max(2, round(W / 2.9)); lit = m.R.random((4, nb))
            for i in range(nb):
                x = -w + W * (i + .5) / nb; g = lit[0, i] < .62; zz = -b - .02; bx(m, x - .62, x + .62, B + .35, B + 2.35, zz, -a - .2, '#c9bfa8', under=True); R(m, x - .42, x + .42, B + .55, B + 2.1, zz - .03, '#ffc870' if g else '#59636e', .85 if g else .05, 0, '#ffe3a6' if g else None); not far and (R(m, x - .03, x + .03, B + .55, B + 2.1, zz - .05, '#efe8d6'), bx(m, x - .74, x + .74, B + 2.35, B + 2.5, zz - .12, -a - .1, ZINL, under=True))
                for r in range(3 if not far else 2):
                    y = B - 3.0 - r * 3.1; g = lit[1 + r, i] < .42; R(m, x - .5, x + .5, y, y + 2.1, -b - .01, '#f0b45c' if g else '#5a626a', .7 if g else .04, 0, '#ffd890' if g else None)
                    if not far: bx(m, x - .72, x + .72, y + 2.1, y + 2.3, -b - .12, -b, OLDL, under=True); [R(m, x + e * .72 - .20, x + e * .72 + .20, y, y + 2.1, -b - .03, '#b9b3a4') for e in (-1, 1)]
            if not far or 1: bx(m, -w, w, B - 3.2, B - 3.05, -b - .5, -b, OLDL, under=True); m.quad((w, B - 3.05, -b - .48), (-w, B - 3.05, -b - .48), (-w, B - 2.2, -b - .48), (w, B - 2.2, -b - .48), '#3a4044', both=True) if far else [bx(m, -w, w, y, y + .05, -b - .5, -b - .46, IRON) for y in (B - 2.2, B - 2.65)]
            for i in range(2 if not far else 1): x = -w * .5 + i * w * .9 + kind * .4; t = .45; y = Z * t; z = -a * t; m.quad((x + .5, y - .42, z - .48), (x - .5, y - .42, z - .48), (x - .5, y + .16, z + .10), (x + .5, y + .16, z + .10), '#ffd890' if (i + q + kind) % 2 else '#9fb4c4', .8 if (i + q + kind) % 2 else .1, .4)
            q and turn(m, k, 180)
        for q in (-1, 1):      # the ends: party walls that rise into chimney walls
            x = q * w; p = [(B - 15, -d + .5), (B - 15, d - .5), (B, d - .5), (Z, d - 2), (0, 0), (Z, -d + 2), (B, -d + .5)]; m.add([(x, y, z) for y, z in p], [(q, 0, 0)] * 7, tint('#b7a686', .95), [i for j in range(1, 6) for i in ((0, j, j + 1) if q < 0 else (0, j + 1, j))]); stack(m, x - q * .35, -1.6, -2.4, 3.4, 2.7, 6, far, 90); (kind + (q > 0)) % 2 and stack(m, x - q * .35, -1.6, 2.6, 2.6, 2.4, 4, far, 90)
        if kind == 2: stack(m, 2.0, -.8, 1.2, 3.0, 2.0, 5, far)
        if kind == 3:      # a corner turret under a slate bell
            m.lathe(w - 1.2, B - 14, -d + 1.0, [(1.9, 0, c), (1.9, 14, c), (2.2, 14.1, OLDL), (2.2, 14.5, OLDL), (1.85, 14.6, '#56606d'), (1.7, 16.6, '#56606d'), (1.0, 18.4, '#56606d'), (.2, 19.6, '#8b94a0'), (.03, 21.2, '#8b94a0')], 12 if not far else 7, c); [m.box(w - 1.2 + math.cos(a) * 1.72, B - 2.6 + 1.0, -d + 1.0 + math.sin(a) * 1.72, .75, 1.6, .5, '#ffd080', math.pi / 2 - a, .75) for a in (-2.6, -1.57, -.5)]
        if not far and kind in (0, 1): m.lathe(-w * .2, -.55, -1.0, [(.25, 0), (.30, .4)], 7, POT); m.ball(-w * .2, .2, -1.0, .45, '#58793e', 7)
        return m
    return f


def main():
    L = Land(); only = sys.argv[1:]
    J = [('cm_basilique', basilique, 6000), ('cm_coupole', coupole, 6000), ('cm_flanc', flanc, 6000), ('cm_parvis', parvis(L), 900), ('cm_place', place(L), 800), ('cm_eglise', eglise, 900, 0, [14, '#ffc27a', .5]), ('cm_balus', balus, 380),
         ('cm_rouge', rouge, 1100, 0, [26, '#ff9a5c', 1.1]), ('cm_ailes', lambda f: sails(9.4, '#e8d6b0', 'x', ('#d8322c', '#f3e2bd'), f, True), 1100), ('cm_moulin', moulin, 700, 0, [13, '#ffc27a', .7]), ('cm_voiles', lambda f: sails(9.2, WOODD, 'x', ('#efe6d0', '#e2d6bc'), f, False, 1.8), 700),
         ('cm_rotonde', rotonde, 700, .7, [16, '#ffcf90', .8]), ('cm_grille', grille_or, 260), ('cm_portail', portail, 420, 0, [13, '#ffd89a', .9]), ('cm_halle', halle, 520, 0, [19, '#ffcf8a', 1.0]), ('cm_bacs1', bacs(0), 160), ('cm_bacs2', bacs(1), 160), ('cm_theatre', theatre, 640, 0, [20, '#ffc880', 1.1]),
         ('cm_parasol1', parasol('#f6efe0', '#f6efe0'), 260, .5, [6.5, '#ffcc88', .8]), ('cm_parasol2', parasol('#c8382e', '#f6efe0'), 260, .5, [6.5, '#ffcc88', .8]), ('cm_guinguette', guinguette, 420, 0, [11, '#ffc87c', .8]), ('cm_peintre1', peintre(0), 150, .6), ('cm_peintre2', peintre(1), 150, .6), ('cm_peintre3', peintre(2), 150, .6),
         ('cm_etal1', etal(0), 260, .8, [7, '#ffcf8a', .8]), ('cm_etal2', etal(1), 260, .8, [7, '#ffcf8a', .8]), ('cm_accordeon', accordeon, 150, .6), ('cm_assis1', assis(0), 160), ('cm_assis2', assis(1), 160), ('cm_chat', chat, 120), ('cm_groupe1', groupe(0), 160), ('cm_groupe2', groupe(1), 160), ('cm_vigne', vigne, 170), ('cm_muret', muret, 220), ('cm_rempart', rempart, 260), ('cm_jardin', jardin(L), 700), ('cm_collines', collines, 20000)] + [(f'cm_pignon{i}', pignon(*a), 460, 0) for i, a in enumerate(GABLES)] + [(f'cm_toit{i}', toit(i), 900, 0) for i in range(4)]
    out = P('models/paris/montmartre.json')
    if only: O = json.load(open(out)); ASSETS.update(O['assets']); REACH.update(O['reach']); FOOT.update(O['foot']); GLOW.update(O['glow'])
    for q in J:
        if not only or any(q[0].startswith(o) for o in only): keep(*q)
    json.dump({'format': 'street-kit-2', 'note': 'Paris, Montmartre: tools/paris/montmartre_kit.py', 'assets': ASSETS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in ASSETS.items(): print(f'{n:14}', *[len(base64.b64decode(w.get('i') or w['j'])) // 6 for w in q], 'triangles', len(gzip.compress(json.dumps(q).encode(), mtime=0)) // 1024, 'KB')
    print(len(ASSETS), 'things,', os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
