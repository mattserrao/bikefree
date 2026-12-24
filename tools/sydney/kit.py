#!/usr/bin/env python3
"""[sydney treatment, 23 Dec 2026] Sydney's landmarks, a street kit (helpers: tools/pittsburgh_kit.py, tools/london/kit.py; placed by tools/sydney/sights.py). All look out along −z.
  sy_cathedral the twin-spired cathedral, its front at z 0, the nave behind · sy_steps its forecourt's stairs · sy_fountain the park's bronze fountain · sy_townhall with its clock tower · sy_dome, sy_cupola the market building's domes (its walls: town_rocks.py "market")
  sy_tower the city's tower with the gold turret · sy_pier a finger wharf's long timber shed on its piles · sy_wharf a ferry wharf's roof
Everything carries its own evening light ("glow"), which the sun drowns by day.
  python3 tools/sydney/kit.py      → models/sydney/sights.json"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import london.kit as L
from london.kit import IRON, LITW, M, P, face, fig, flood, keep, lit, lx, pane, pinnacle, pyramid, rgb, turn
SAND, PALE, DEEP, SLATE, COPPER, GILT, WHITE = '#c3a067', '#d8bd8c', '#a5834d', '#5a6068', '#6f9c86', '#d9a83e', '#eceae2'
for d in (L.ASSETS, L.REACH, L.FOOT, L.GLOW): d.clear()


def gable(m, x0, x1, y, h, z0, z1, col, roof=SLATE, over=.4, coping=PALE):
    """a pitched roof along z between two gables"""
    c = (x0 + x1) / 2
    for z, s in ((z0, 1), (z1, -1)): m.add([(x0, y, z), (x1, y, z), (c, y + h, z)], [(0, 0, -s)] * 3, rgb(col), [0, 2, 1] if s > 0 else [0, 1, 2])
    m.quad((x0 - over, y - over * h / (c - x0), z0), (x0 - over, y - over * h / (c - x0), z1), (c, y + h, z1), (c, y + h, z0), roof, both=True); m.quad((c, y + h, z0), (c, y + h, z1), (x1 + over, y - over * h / (c - x0), z1), (x1 + over, y - over * h / (c - x0), z0), roof, both=True)
    for z in (z0 - .25, z1 + .25):
        for s in (-1, 1): e = (c + s * (c - x0 + .3), y - .2); m.quad((e[0], e[1], z - .3), (e[0], e[1], z + .5), (c, y + h + .9, z + .5), (c, y + h + .9, z - .3), coping, both=True); m.quad((e[0], e[1] - .9, z - .3), (c, y + h, z - .3), (c, y + h + .9, z - .3), (e[0], e[1], z - .3), coping, both=True)


def lancet(m, x, y, w, h, z, k=.6, far=0, col=LITW):
    """a pointed window: its glass, a moulded frame, a mullion"""
    pane(m, x, y, w, h, z - .03, col if k > .1 else '#4a4a48', k, arch=2)
    if far: return
    s = h - w * .8; t = w * .13 + .05
    for q in (-1, 1): lx(m, x + q * (w / 2 + t / 2) - t / 2, x + q * (w / 2 + t / 2) + t / 2, y, y + s, z - .22, z, PALE)
    P_ = [(-w / 2 - t / 2, s), (-w * .34, s + (h - s) * .6), (0, h + t * .8), (w * .34, s + (h - s) * .6), (w / 2 + t / 2, s)]; [m.rod((x + a, y + b, z - .12), (x + c, y + d, z - .12), t * .62, t * .62, 4, PALE) for (a, b), (c, d) in zip(P_, P_[1:])]
    lx(m, x - w / 2 - t, x + w / 2 + t, y - .25, y, z - .3, z, PALE)
    if w > 1.4: lx(m, x - .07, x + .07, y, y + s + (h - s) * .7, z - .1, z, PALE)


def rose(m, x, y, r, z, far, k=.8):
    n = 24 if not far else 12; m.lathe(x, y, z - .02, [(r, 0), (.02, .02)], n, '#e8a85c', k, axis=(0, 0, -1)); m.ring(x, y, z - .16, r + .3, .36, n, PALE, axis=(0, 0, 1))
    if far: return
    m.ring(x, y, z - .12, r * .56, .13, 20, PALE, axis=(0, 0, 1), sides=4); m.ring(x, y, z - .12, r * .22, .13, 12, PALE, axis=(0, 0, 1), sides=4)
    for i in range(12): a = i / 12 * 6.28318; m.rod((x + math.cos(a) * r * .22, y + math.sin(a) * r * .22, z - .12), (x + math.cos(a) * r, y + math.sin(a) * r, z - .12), .1, .1, 4, PALE); b = a + .2618; m.ring(x + math.cos(b) * r * .78, y + math.sin(b) * r * .78, z - .1, r * .15, .07, 8, PALE, axis=(0, 0, 1), sides=3)
    for i, c in zip(range(12), ('#d05a3a', '#4a78c0', '#e0b04a', '#4f9a6a') * 3): a = (i + .5) / 12 * 6.28318; m.lathe(x + math.cos(a) * r * .4, y + math.sin(a) * r * .4, z - .06, [(r * .11, 0), (.01, .01)], 7, c, k * .9, axis=(0, 0, -1))


def portal(m, x, w, h, z, far):
    """a deep pointed doorway under its own gable"""
    n = 4 if not far else 2
    for i in range(n):      # (orders stepping in)
        k = 1 - i * .13; d = z - 1.9 + i * .5; s = h * k - w * k * .8
        for q in (-1, 1): lx(m, x + q * w * k / 2 - .22, x + q * w * k / 2 + .22, 0, s, d, d + .55, PALE if i % 2 else SAND)
        P_ = [(-w * k / 2, s), (-w * k * .34, s + w * k * .5), (0, h * k), (w * k * .34, s + w * k * .5), (w * k / 2, s)]; [m.rod((x + a, b, d + .25), (x + c, e, d + .25), .28, .28, 5, PALE if i % 2 else SAND) for (a, b), (c, e) in zip(P_, P_[1:])]
    pane(m, x, 0, w * .62, h * .62, z - .05, '#5a3420', .06, arch=2); pane(m, x, h * .44, w * .4, h * .2, z - .1, '#ffcf86', .8, arch=2); lx(m, x - .05, x + .05, 0, h * .44, z - .12, z, '#2a1a12')
    H = h * 1.16; m.add([(x - w * .72, h * .60, z - 1.95), (x + w * .72, h * .60, z - 1.95), (x, H * 1.12, z - 1.95), (x - w * .5, h * .60, z - 1.95), (x + w * .5, h * .60, z - 1.95), (x, h * .99, z - 1.95)], [(0, 0, -1)] * 6, rgb(SAND), [0, 3, 5, 0, 5, 2, 1, 2, 5, 1, 5, 4])
    for q in (-1, 1): m.quad((x + q * w * .76, h * .58, z - 2.15), (x + q * w * .76, h * .58, z), (x, H * 1.15, z), (x, H * 1.15, z - 2.15), PALE, both=True); lx(m, x + q * w * .62 - .5, x + q * w * .62 + .5, 0, h * .62, z - 2.0, z, SAND)
    pinnacle(m, x, H * 1.12, z - 1.6, .6, 2.6, PALE)


def cathedral(far):
    m = M(1); X, TW, TH = 13.4, 10.0, 36.0
    lx(m, -20.5, 20.5, -4, .0, -4.2, 108, DEEP); lx(m, -19.8, 19.8, 0, .55, -3.4, 107, PALE)
    # nave, aisles, transept, chancel
    lx(m, -8.6, 8.6, 0, 23.5, 3, 104, SAND); gable(m, -8.6, 8.6, 23.5, 9.5, 1.2, 104, SAND); 
    for a, b in ((8, 62), (79, 100)):
        for s in (-1, 1): lx(m, *sorted((s * 8, s * 15.8)), 0, 11.6, a, b, SAND); e = [(s * 16.3, 11.3, a), (s * 16.3, 11.3, b), (s * 8.4, 15.2, b), (s * 8.4, 15.2, a)]; m.quad(*e, SLATE, both=True)
    lx(m, -22.5, 22.5, 0, 23.5, 62, 79, SAND); n = len(m.V); gable(m, -8.5, 8.5, 0, 9.5, -22.5, 22.5, SAND); turn(m, n, 90, 0, 23.5, 70.5)
    def flank(s):      # one side of nave and choir: buttresses, windows below and above, a parapet
        yaw = 90 if s < 0 else -90      # (−z turned to look out along s)
        def low():
            for z in np.arange(11.5, 60, 7.2): lancet(m, z * s, 3.2, 2.1, 6.6, 0, lit(z + s), far)
            for z in np.arange(83, 99, 7.2): lancet(m, z * s, 3.2, 2.1, 6.6, 0, lit(z + s), far)
            for z in [8.2 + 7.2 * i for i in range(8)] + [79.6, 86.8, 94, 99.6]: lx(m, z * s - .65, z * s + .65, 0, 9.6, -2.2, 0, SAND); lx(m, z * s - .65, z * s + .65, 9.6, 11.2, -1.2, 0, PALE); far or pinnacle(m, z * s, 11.2, -.7, .9, 4.2, PALE)
            lx(m, *sorted((8 * s, 62 * s)), 11.2, 12.2, -.35, .1, PALE); lx(m, *sorted((79 * s, 100 * s)), 11.2, 12.2, -.35, .1, PALE)
        def high():
            for z in np.arange(11.5, 60, 7.2): [lancet(m, z * s + q, 16.6, 1.3, 5.0, 0, lit(z * 1.7 + q), far) for q in (-1.05, 1.05)]
            for z in np.arange(83, 99, 7.2): [lancet(m, z * s + q, 16.6, 1.3, 5.0, 0, lit(z * 1.7 + q), far) for q in (-1.05, 1.05)]
            for z in [8.2 + 7.2 * i for i in range(8)] + [79.6, 86.8, 94]: lx(m, z * s - .4, z * s + .4, 15, 23.2, -.7, 0, PALE)
            lx(m, *sorted((4 * s, 104 * s)), 23.1, 24.3, -.5, .3, PALE)
        def wing():
            rose(m, 70.5 * s, 18.2, 3.5, 0, far); [lancet(m, 70.5 * s + q, 5.4, 1.9, 7.6, 0, .6, far) for q in (-3.6, 0, 3.6)]; [(lx(m, 70.5 * s + q - .8, 70.5 * s + q + .8, 0, 23.5, -1.4, 0, SAND), pinnacle(m, 70.5 * s + q, 23.5, -.5, 1.4, 6, PALE)) for q in (-8, 8)]
        face(m, 0, yaw, s * 15.8, 0, low); face(m, 0, yaw, s * 8.6, 0, high); face(m, 0, yaw, s * 22.5, 0, wing)
    flank(-1); flank(1)
    # the crossing's tower
    lx(m, -7.6, 7.6, 23, 46, 63, 78.2, SAND); [m.lathe(i * 7.5, 22, 70.6 + k * 7.5, [(1.35, 0), (1.35, 25), (1.7, 25.6), (1.1, 26), (.05, 34)], 8 if not far else 5, PALE) for i in (-1, 1) for k in (-1, 1)]
    for q in range(4): r = q * math.pi / 2; face(m, 0, 90 * q, -math.sin(r) * 7.6, 70.6 - math.cos(r) * 7.6, lambda: ([lancet(m, x, 35, 2.0, 8.6, 0, .7, far) for x in (-3.4, 0, 3.4)], lx(m, -7.6, 7.6, 44.6, 45.4, -.5, 0, PALE), lx(m, -7.6, 7.6, 33, 33.7, -.4, 0, PALE), [lx(m, x - .45, x + .45, 46, 47.6, -.2, .3, PALE) for x in np.arange(-6.6, 7, 1.65)] if not far else None))
    # the west front: two towers under stone spires, the great gable between them
    lx(m, -8.6, 8.6, 0, 24, 0, 4, SAND); rose(m, 0, 20.4, 4.6, 0, far, .85); portal(m, 0, 7.2, 12.4, 0, far)
    for i in range(7 if not far else 0): x = -6.9 + 2.3 * i; lancet(m, x, 26.2, 1.1, 2.9 + 3.4 * (1 - abs(x) / 8), 1.1, .5, 0)
    lx(m, -8.6, 8.6, 13.7, 14.4, -.5, 0, PALE); lx(m, -8.6, 8.6, 25.2, 26.0, -.6, .2, PALE); 
    for x in range(-6, 7, 2): far or (lx(m, x - .5, x + .5, 14.5, 15.7, -.35, 0, PALE))
    for s in (-1, 1):
        x0 = s * X; lx(m, x0 - TW / 2, x0 + TW / 2, 0, TH, 0, TW, SAND)
        for i in (-1, 1):
            for k in (0, 1):      # stepped corner buttresses that end in pinnacles
                cx, cz = x0 + i * TW / 2, k * TW; [lx(m, cx - w, cx + w, a, b, cz - w, cz + w, PALE if j % 2 else SAND) for j, (a, b, w) in enumerate(((0, 13.6, 1.45), (13.6, 14.4, 1.55), (14.4, 25.4, 1.2), (25.4, 26.2, 1.3), (26.2, TH + 1, .95)))]; m.lathe(cx, TH + 1, cz, [(1.15, 0), (1.15, 2.4), (1.4, 2.7), (.85, 3.0), (.05, 9.4)], 8 if not far else 4, PALE)
        for q in range(4):
            r = q * math.pi / 2
            def side(q=q):
                lancet(m, -1.75, 15.6, 1.9, 8.2, 0, .55, far); lancet(m, 1.75, 15.6, 1.9, 8.2, 0, .1, far); [lancet(m, e, 27.4, 1.7, 7.4, 0, .75, far, '#ffe0a8') for e in (-2.2, 0, 2.2)]
                for y in (13.7, 25.4, TH - .8): lx(m, -TW / 2, TW / 2, y, y + .7, -.45, 0, PALE)
                [lx(m, e - .42, e + .42, TH, TH + 1.5, -.3, .3, PALE) for e in np.arange(-3.4, 3.5, 1.7)] if not far else None
                if q == 0: portal(m, 0, 4.0, 8.0, 0, far); 
                elif not far: lancet(m, 0, 4, 2.4, 7.4, 0, .5)
            face(m, 0, 90 * q, x0 - math.sin(r) * TW / 2, TW / 2 - math.cos(r) * TW / 2, side)
        # the spire: eight sides, ribs, two tiers of little gabled lights, a finial
        S0, SH, c = TH + .4, 37.0, TW / 2; m.lathe(x0, S0, c, [(4.6, 0), (4.6, 2.2), (.12, SH)], 8, SAND); far or [m.rod((x0 + math.cos(a) * 4.7, S0 + 2.2, c + math.sin(a) * 4.7), (x0, S0 + SH, c), .24, .08, 4, PALE) for a in np.arange(8) / 8 * 6.28318]
        for t, w, h in ((.13, 1.7, 4.4), (.45, 1.1, 3.0)):
            for q in range(4):
                r = q * math.pi / 2; rr = 4.6 * (1 - t) * .95; face(m, 0, 90 * q, x0 - math.sin(r) * rr, c - math.cos(r) * rr, lambda: (lx(m, -w * .62, w * .62, S0 + t * SH, S0 + t * SH + h * .7, -.35, 1.2, PALE), pane(m, 0, S0 + t * SH + .3, w * .6, h * .62, -.38, '#ffe0a8', .7, arch=2), pyramid(m, 0, S0 + t * SH + h * .7, .3, w * 1.3, 1.5, h * .6, .05, .05, SLATE)))
        m.lathe(x0, S0 + SH - .6, c, [(.35, 0), (.7, .5), (.2, 1.1), (.08, 1.4), (.07, 3.6)], 6, PALE); lx(m, x0 - .8, x0 + .8, S0 + SH + 1.9, S0 + SH + 2.15, c - .1, c + .1, PALE)
    flood(m, .05, .30, high=80); return m


def steps(far):      # a broad flight of stone up to a door, a low wall and a lamp at each end; its foot at −z
    m = M(2); n = 9
    for i in range(n): lx(m, -21, 21, -1.5, .17 * (i + 1), -.42 * (n - i) - 3, 1, PALE if i % 2 else '#cdb486')
    for s in (-1, 1): lx(m, *sorted((s * 21, s * 22.4)), -1.5, 2.3, -7.6, 1, SAND); lx(m, *sorted((s * 20.8, s * 22.6)), 2.3, 2.6, -7.8, 1, PALE); m.lathe(s * 21.7, 2.6, -6.9, [(.3, 0), (.12, .5), (.09, 3.2)], 6, IRON); m.ball(s * 21.7, 6.1, -6.9, .4, '#fff0cf', 9, 1)
    return m


def fountain(far):      # the park's great fountain: a wide round basin, bronze figures, the water in a fan like a rising sun
    m = M(3); s = 28 if not far else 14; m.lathe(0, 0, 0, [(12.6, 0), (12.6, .55), (12.2, .7), (11.7, .7), (11.6, .25)], s, '#b7aa94'); m.lathe(0, .42, 0, [(11.7, 0), (.02, .02)], s, '#7fb6c4', .22, .8); m.lathe(0, 0, 0, [(5.4, 0), (5.4, 1.1), (4.9, 1.3), (4.4, .9)], s, '#b7aa94'); m.lathe(0, 1.05, 0, [(4.6, 0), (.02, .02)], s, '#9accd6', .3, .8)
    m.lathe(0, 0, 0, [(1.9, 0), (1.7, 2.4), (2.1, 2.7), (1.1, 3.0)], 8, '#9c9078'); fig(m, 0, 3.0, 0, 4.6, '#6a7a5c', arms=((-.9, .75, -.1), (.35, .4, -.3)))
    for i in range(3): a = i / 3 * 6.28 + .5; fig(m, math.cos(a) * 3.3, 1.2, math.sin(a) * 3.3, 2.5, '#6a7a5c', arms=((-.5, .5, -.1), (.5, .6, -.2)))
    for i in range(17 if not far else 9):      # the fan of water, and low jets round it
        a = math.pi * (.06 + .88 * i / (16 if not far else 8)); p = [(math.cos(a) * r * 1.0, 3.6 + math.sin(a) * r - .02 * r * r * 1.6, .3) for r in np.linspace(.8, 6.4, 6)]; [m.rod(u, v, .07 + .02 * j, .09 + .03 * j, 4, '#e4f2f6') for j, (u, v) in enumerate(zip(p, p[1:]))]
    for i in range(20 if not far else 8): a = i / (20 if not far else 8) * 6.28318; p = [(math.cos(a) * r, .5 + h, math.sin(a) * r) for r, h in ((10.6, 0), (9.0, 2.1), (7.2, 2.3), (5.6, .8))]; [m.rod(u, v, .06, .07, 4, '#e4f2f6') for u, v in zip(p, p[1:])]
    k = len(m.K); m.K = [(max(q[0], 90), *q[1:]) if m.C[i][2] > 225 and m.C[i][0] < 240 and m.C[i][0] > 210 else q for i, q in enumerate(m.K)]; return m


def townhall(far):      # sandstone, two orders of columns, small domed corners, a clock tower over the door
    m = M(4); W, D, H = 40, 58, 17.5; lx(m, -W / 2, W / 2, 0, H, 0, D, SAND); lx(m, -W / 2 - .7, W / 2 + .7, -2, 1.4, -.7, D + .7, DEEP)
    def side(w):
        n = round(w / 4.4)
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n; pane(m, x, 2.4, 1.9, 4.4, -.05, LITW, lit(i + w), arch=1); pane(m, x, 9.4, 1.8, 5.0, -.05, LITW, lit(i * 1.7 + w), arch=1); lx(m, x - 1.2, x + 1.2, 9.0, 9.35, -.45, 0, PALE)
            if not far: [lx(m, x + q * 1.15 - .14, x + q * 1.15 + .14, y, y + h, -.25, 0, PALE) for q in (-1, 1) for y, h in ((2.4, 3.5), (9.4, 4.1))]
        for i in range(n + 1): x = -w / 2 + w * i / n; [m.lathe(x, a, -.55, [(.46, 0), (.4, .3), (.33, .5), (.29, h - .5), (.42, h - .2), (.46, h)], 7 if not far else 4, PALE) for a, h in ((1.4, 6.2), (8.6, 6.8))]; far or pinnacle(m, x, H + 1.6, -.4, .6, 1.7, PALE)
        for y, o in ((7.6, 1.0), (15.4, 1.1)): lx(m, -w / 2 - .6, w / 2 + .6, y, y + 1.0, -o, 0, PALE)
        lx(m, -w / 2 - .4, w / 2 + .4, H, H + 1.6, -.6, -.2, PALE)
    face(m, 0, 0, 0, 0, lambda: side(W)); face(m, 0, 180, 0, D, lambda: side(W)); face(m, 0, 90, -W / 2, D / 2, lambda: side(D)); face(m, 0, -90, W / 2, D / 2, lambda: side(D))
    pyramid(m, 0, H, D / 2, W - 3, D - 3, 7, W - 14, D - 14, SLATE)
    for x in (-W / 2 + 4, W / 2 - 4): pyramid(m, x, H, 4, 8.6, 8.6, 6.4, 4.4, 4.4, SLATE); m.lathe(x, H + 6.4, 4, [(2.5, 0), (2.7, .5), (2.1, 2), (.8, 3.4), (.2, 4.2), (.06, 6.6)], 8, COPPER)
    # the tower
    lx(m, -5.4, 5.4, 0, 31, -4.6, 6.2, SAND)
    for q in range(4):
        r = q * math.pi / 2
        def f(q=q):
            [lx(m, x - .6, x + .6, 1.4, 31, -.5, 0, PALE) for x in (-4.8, 4.8)]; [lx(m, -5.6, 5.6, y, y + .9, -.9, 0, PALE) for y in (8.2, 16.4, 23.6, 30.4)]
            if q == 0: pane(m, 0, 1.4, 3.6, 6.2, -.06, '#ffcf86', .7, arch=1)
            pane(m, 0, 10, 2.8, 5.4, -.06, LITW, .6, arch=1); pane(m, 0, 17.8, 2.6, 5.0, -.06, LITW, .5, arch=1); m.lathe(0, 27.1, -.25, [(2.2, 0), (2.2, .3)], 20 if not far else 10, PALE, axis=(0, 0, -1)); m.lathe(0, 27.1, -.6, [(1.9, 0), (.02, .02)], 20 if not far else 10, '#fff3d2', 1, axis=(0, 0, -1))
            [m.rod((0, 27.1, -.68), (math.sin(a) * l, 27.1 + math.cos(a) * l, -.68), .1, .06, 3, '#1d2430') for a, l in ((5.2, 1.1), (1.1, 1.6))]
        face(m, 0, 90 * q, -math.sin(r) * 5.4, .8 - math.cos(r) * 5.4, f)
    for i in (-1, 1):
        for k in (-1, 1): m.lathe(i * 4.7, 31.3, .8 + k * 4.7, [(.9, 0), (.9, 2.6), (1.1, 2.8), (.5, 3.8), (.05, 5.6)], 7 if not far else 4, PALE)
    m.lathe(0, 31.3, .8, [(4.0, 0, PALE), (4.0, .8, PALE), (3.2, .9, SAND), (3.2, 8.2, SAND), (3.8, 8.6, PALE), (3.9, 9.2, PALE), (3.4, 9.4, COPPER), (3.1, 11.4, COPPER), (2.1, 13.6, COPPER), (1.0, 14.8, COPPER), (.9, 15.2, PALE), (.8, 18.0, PALE), (1.1, 18.2, COPPER), (.3, 20.0, COPPER), (.07, 21), (.05, 25)], 12 if not far else 8, SAND)
    for i in range(8): a = i / 8 * 360; n = len(m.V); pane(m, 0, 33.0, 1.3, 5.4, -3.26, '#ffdca0', .85, arch=1); turn(m, n, a, 0, 0, .8)
    flood(m, .05, .26, high=52); return m


def dome(far):      # the market building's great dome, its foot on the roof (y 0)
    m = M(5); s = 20 if not far else 12; m.lathe(0, -2, 0, [(9.6, 0, SAND), (9.6, 3, SAND), (10.2, 3.2, PALE), (10.2, 4, PALE), (9.0, 4.1, SAND), (9.0, 10.4, SAND), (9.9, 10.8, PALE), (9.9, 11.6, PALE), (9.4, 11.8, COPPER), (9.1, 14.6, COPPER), (8.0, 18.2, COPPER), (6.0, 21.4, COPPER), (3.4, 23.6, COPPER), (2.2, 24.2, PALE), (2.1, 27.4, PALE), (2.6, 27.7, COPPER), (1.5, 29.4, COPPER), (.4, 30.6, COPPER), (.1, 31.2, GILT), (.06, 35, GILT)], s, SAND)
    n = 16 if not far else 8
    for i in range(n): k = len(m.V); pane(m, 0, 2.7, 1.9, 5.2, -9.06, '#ffd694', .85, arch=1); far or lx(m, 1.5, 2.05, 2.1, 8.6, -9.5, -8.9, PALE); turn(m, k, i / n * 360, 0, 0, 0)
    for i in range(16 if not far else 0): a = i / 16 * 6.28318; R = [(9.45, 9.8), (9.15, 12.6), (8.05, 16.2), (6.05, 19.4), (3.4, 21.7)]; [m.rod((math.cos(a) * r, y, math.sin(a) * r), (math.cos(a) * u, v, math.sin(a) * u), .16, .13, 4, '#86b09a') for (r, y), (u, v) in zip(R, R[1:])]
    for i in range(6): k = len(m.V); pane(m, 0, 22.6, .7, 2.2, -2.16, '#ffe6b8', 1, arch=1); turn(m, k, i * 60, 0, 0, 0)
    flood(m, .1, .34, high=34); return m
def cupola(far): m = M(6); m.lathe(0, -.5, 0, [(1.7, 0, SAND), (1.7, 3.2, SAND), (2.0, 3.4, PALE), (2.0, 3.9, PALE), (1.8, 4.0, COPPER), (1.7, 5.0, COPPER), (1.2, 6.3, COPPER), (.5, 7.1, COPPER), (.12, 7.5, GILT), (.05, 9.4, GILT)], 10 if not far else 6, SAND); [(lambda k: (pane(m, 0, .6, .8, 2.0, -1.74, '#ffd694', .8, arch=1), turn(m, k, a, 0, 0, 0)))(len(m.V)) for a in range(0, 360, 60)]; return m


def tower(far):      # a slender shaft in its cables, the gold turret, the mast
    m = M(7); s = 24 if not far else 12; m.lathe(0, 0, 0, [(4.4, 0), (4.4, 218)], 12 if not far else 8, '#b9b4a6'); H = 218
    for i in range(28 if not far else 12): a = i / (28 if not far else 12) * 6.28318; b = a + 2.4; m.rod((math.cos(a) * 11, 0, math.sin(a) * 11), (math.cos(b) * 5.2, H * .62, math.sin(b) * 5.2), .16, .16, 3, '#d3cfc4'); m.rod((math.cos(b) * 5.2, H * .62, math.sin(b) * 5.2), (math.cos(b + 1.5) * 10.4, H + 2, math.sin(b + 1.5) * 10.4), .16, .16, 3, '#d3cfc4')
    m.lathe(0, H, 0, [(5, -4, '#c99a3a'), (10.5, 1, '#d9a83e'), (12.6, 4, '#e0b04a'), (13.2, 5, '#d9a83e'), (13.2, 9, '#5a4a2a'), (13.6, 9.2, '#e0b04a'), (13.6, 13.6, '#e0b04a'), (13.2, 13.8, '#5a4a2a'), (13.2, 17.4, '#5a4a2a'), (13.8, 17.6, '#e0b04a'), (13.8, 22, '#e0b04a'), (11.4, 24, '#d9a83e'), (7.4, 26, '#c99a3a'), (6.8, 33, '#c9c4b6'), (3.0, 35, '#c9c4b6')], s, GILT, .16, .5)
    for y in (H + 5.2, H + 13.9): m.lathe(0, y, 0, [(13.3, 0), (13.3, 3.4)], s, '#ffd98a', .75)
    m.lathe(0, H + 35, 0, [(1.6, 0), (1.2, 20), (.5, 21), (.35, 48)], 6, '#d8d4c8'); m.ball(0, H + 84, 0, 1.2, '#ff3a2a', 6, 1); m.ball(0, H + 56.5, 0, 1.0, '#ff3a2a', 6, 1); return m


def pier(far):      # a finger wharf: 128 m of two-storey timber shed on piles, a gabled front at the land's end (z 0) and at the water's
    m = M(8); W, Z, H = 25, 128, 11.2; CR, GR_ = '#e6dcc4', '#4c6a5a'; lx(m, -W / 2 - 3, W / 2 + 3, 1.6, 2.2, -2, Z + 5, '#8a7a62')
    for z in np.arange(4, Z + 4, 8 if not far else 32): [m.lathe(x, -4, z, [(.34, 0), (.34, 5.7)], 5, '#5a4c3c') for x in (-W / 2 - 2.4, W / 2 + 2.4, *((-6, 6) if not far else ()))]
    lx(m, -W / 2, W / 2, 2.2, H, 0, Z, CR)
    def side(w, sh=0):
        n = round(w / 4)
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n; pane(m, x, 2.3, 2.7, 3.1, -.05, '#ffcf86' if i % 4 else '#4a3a2c', lit(i * 1.3 + sh, .6, .75)); pane(m, x, 7.2, 2.4, 2.2, -.05, LITW, lit(i * 2.1 + sh, .5, .7))
            if not far: lx(m, x - .05, x + .05, 7.2, 9.4, -.09, 0, CR); lx(m, x - .05, x + .05, 2.3, 5.4, -.09, 0, GR_); lx(m, x + 1.75, x + 2.15, 2.2, H, -.18, 0, GR_)
        lx(m, -w / 2, w / 2, 5.7, 6.4, -.3, 0, GR_); lx(m, -w / 2, w / 2, H - .4, H, -.35, 0, CR)
    face(m, 0, 90, -W / 2, Z / 2, lambda: side(Z, 1)); face(m, 0, -90, W / 2, Z / 2, lambda: side(Z, 2)); face(m, 0, 0, 0, 0, lambda: side(W, 3)); face(m, 0, 180, 0, Z, lambda: side(W, 4))
    for x0, x1 in ((-W / 2, 0), (0, W / 2)): gable(m, x0, x1, H, 4.6, -.3, Z + .3, CR, '#8b9793', .5, GR_)
    for z in (-.35, Z + .35):
        for x in (-W / 4, W / 4): m.lathe(x, H + 1.7, z, [(1.15, 0), (.02, .02)], 14 if not far else 8, '#ffd694', .7, axis=(0, 0, -1 if z < 0 else 1)); m.ring(x, H + 1.7, z, 1.2, .14, 14 if not far else 8, GR_, axis=(0, 0, 1), sides=4)
    return m


def wharf(far):      # a ferry wharf: a pontoon, a long curved roof on slim white posts, lights under it, a name board at the land's end (z 0)
    m = M(9); W, Z = 13, 58; lx(m, -W / 2 - 1.6, W / 2 + 1.6, .5, 1.5, 6, Z + 4, '#7c8082'); lx(m, -2.6, 2.6, 1.2, 1.6, -7, 7, '#8a8d8c'); n = 10 if not far else 5; A = [(-W / 2 - 1.2 + (W + 2.4) * i / n, 6.0 + 2.3 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, b), (c, d) in zip(A, A[1:]): m.quad((a, b, 0), (a, b, Z), (c, d, Z), (c, d, 0), WHITE, both=True); m.quad((a, b - .32, 0), (c, d - .32, 0), (c, d - .02, 0), (a, b - .02, 0), '#3f7a5a', both=True); m.quad((a, b - .32, Z), (c, d - .32, Z), (c, d - .02, Z), (a, b - .02, Z), '#3f7a5a', both=True)
    for z in np.arange(3, Z, 9): [(m.rod((s * 5.6, 1.5, z), (s * 5.6, 6.2, z), .13, .13, 5, WHITE), far or m.rod((s * 5.6, 5.0, z), (s * 3.2, 7.4, z), .08, .08, 4, WHITE)) for s in (-1, 1)]
    for z in np.arange(4, Z, 6): m.box(0, 7.9, z, 1.4, .1, .5, '#fff2d2', glow=1)
    for s in (-1, 1): m.quad((s * 5.4, 1.5, 12), (s * 5.4, 1.5, Z - 4), (s * 5.4, 3.6, Z - 4), (s * 5.4, 3.6, 12), '#a9c4c8', .16, .7, both=True); lx(m, s * 4.4 - .3, s * 4.4 + .3, 1.5, 2.0, 14, Z - 8, '#8a6a48')
    lx(m, -3.6, 3.6, 6.3, 7.5, -.5, -.25, '#2f6a4e'); [m.box(x, 6.62, -.55, .42, .55, .06, '#fff2d2', glow=.9) for x in np.arange(-2.6, 2.7, .74)]; return m


def gallery(far):      # the art gallery in the Domain: long blind sandstone walls with bronze panels, a temple front of six columns up a broad flight of steps
    m = M(8); lx(m, -34, 34, -5, 1.6, -.8, 30, DEEP); lx(m, -33, 33, 1.6, 13.2, 0, 30, SAND); lx(m, -33.6, 33.6, 11.4, 12.4, -.7, 30.6, PALE); lx(m, -33.2, 33.2, 13.2, 14.4, -.2, 30.2, PALE)
    for s in (-1, 1):
        for i in range(5): x = s * (12.4 + i * 4.6); lx(m, x - 1.9, x + 1.9, 4.6, 9.4, -.12, 0, PALE); lx(m, x - 1.5, x + 1.5, 5.0, 9.0, -.2, -.1, '#5c5a44'); lx(m, x - 2.3 - .22, x - 2.3 + .22, 1.6, 11.4, -.35, 0, PALE)
        face(m, 0, 90 * -s, s * 33, 15, lambda: [lx(m, x - 1.6, x + 1.6, 4.6, 9.4, -.14, 0, PALE) for x in (-10, -5, 0, 5, 10)])
    lx(m, -9.6, 9.6, -5, 1.6, -6.4, 0, DEEP)
    for i in range(9): lx(m, -9.0, 9.0, -5, .17 * (i + 1), -6.4 - .4 * (9 - i), -6.3, PALE if i % 2 else '#cdb486')
    for i in range(6): x = -8 + 3.2 * i; m.lathe(x, 1.6, -5.4, [(.95, 0), (.95, .3), (.78, .45), (.76, 3), (.64, 8.3), (.92, 8.6), (1.0, 9.0)], 14 if not far else 7, PALE)
    lx(m, -9.6, 9.6, 10.6, 12.4, -6.3, 0, PALE); gable(m, -9.4, 9.4, 12.4, 3.6, -6.0, 6, SAND, SLATE, .5); lx(m, -10, 10, 12.3, 12.8, -6.7, -6.0, PALE)
    pane(m, 0, 1.6, 3.2, 6.6, -.06, '#ffd694', .7); [pane(m, x, 1.6, 2.2, 5.2, -.06, '#ffd694', .6) for x in (-5.2, 5.2)]
    flood(m, .05, .26, high=16); return m


def observatory(far):      # the old observatory on its hill: two storeys of honey stone, a square tower with the time ball on its mast, two green domes
    m = M(9); lx(m, -13, 13, -7, .5, -.4, 12.4, DEEP); lx(m, -12.6, 12.6, 0, 8.4, 0, 12, SAND); lx(m, -13, 13, 8.2, 8.9, -.4, 12.4, PALE); lx(m, -12.8, 12.8, 3.9, 4.3, -.2, 12.2, PALE); pyramid(m, 0, 8.9, 6, 25.6, 12.4, 2.6, 16, 3, SLATE)
    def side(w, n):
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n
            for y, h in ((1.0, 2.6), (5.0, 2.5)): pane(m, x, y, 1.15, h, -.05, LITW, lit(i * 1.3 + y + w), arch=1); far or [lx(m, x + q * .75 - .12, x + q * .75 + .12, y, y + h * .8, -.16, 0, PALE) for q in (-1, 1)]; lx(m, x - .9, x + .9, y - .25, y, -.2, 0, PALE)
    face(m, 0, 0, 0, 0, lambda: side(25, 7)); face(m, 0, 180, 0, 12, lambda: side(25, 7)); face(m, 0, 90, -12.6, 6, lambda: side(12, 3)); face(m, 0, -90, 12.6, 6, lambda: side(12, 3))
    lx(m, -2.9, 2.9, 0, 17.6, -2.4, 3.4, SAND); [lx(m, -3.3, 3.3, y, y + .6, -2.8, 3.8, PALE) for y in (8.4, 12.6, 17.2)]
    for q in range(4): face(m, 0, 90 * q, -math.sin(q * math.pi / 2) * 2.9, .5 - math.cos(q * math.pi / 2) * 2.9, lambda: [pane(m, 0, y, 1.3, 2.6, -.06, LITW, .7, arch=1) for y in (9.4, 13.6)])
    pyramid(m, 0, 17.8, .5, 6.4, 6.4, 1.2, 1.4, 1.4, COPPER); m.lathe(0, 19, .5, [(.16, 0), (.09, 6.4)], 6, WHITE); m.ball(0, 22.4, .5, .85, '#e8b83a', 10, .5); m.rod((-1, 24, .5), (1, 24, .5), .06, .06, 4, WHITE)
    for s, r in ((-1, 4.6), (1, 3.7)):
        x = s * 16.2; m.lathe(x, -7, 6, [(r + .3, 0, DEEP), (r + .3, 7.4, DEEP), (r, 7.5, SAND), (r, 15.4, SAND), (r + .4, 15.7, PALE), (r + .4, 16.3, PALE), *((r * 1.02 * math.cos(a), 16.3 + r * math.sin(a), COPPER) for a in np.linspace(0, 1.52, 7))], 18 if not far else 9, SAND)
        for i in range(6): k = len(m.V); pane(m, 0, 2.6, 1.1, 3.0, -r - .05, LITW, .75, arch=1); turn(m, k, i * 60 + 30, x, 0, 6)
        n = len(m.V); lx(m, -.45, .45, 9.2, 9.2 + r * .9, -r * .86, -r * .2, '#ffe2a8'); turn(m, n, 35 * s, x, 0, 6)
    flood(m, .1, .34, high=20); return m


def rotunda(far):      # a park bandstand: eight slim posts, iron lace, an ogee roof, its lamps lit
    m = M(10); m.lathe(0, -.6, 0, [(5.2, 0), (5.2, 1.5), (5.0, 1.6), (.02, 1.6)], 8, '#d8ccb0'); green = '#2f5a48'
    for i in range(8):
        a, b = i / 8 * 6.28318, (i + 1) / 8 * 6.28318; p, q = (math.cos(a) * 4.6, math.sin(a) * 4.6), (math.cos(b) * 4.6, math.sin(b) * 4.6); m.lathe(p[0], 1, p[1], [(.16, 0), (.09, .5), (.08, 3.4), (.17, 3.6)], 6, green)
        if i != 6: [m.rod((p[0], y, p[1]), (q[0], y, q[1]), .04, .04, 4, green) for y in (1.25, 1.9)]; far or [m.rod((p[0] + (q[0] - p[0]) * t, 1.2, p[1] + (q[1] - p[1]) * t), (p[0] + (q[0] - p[0]) * t, 1.9, p[1] + (q[1] - p[1]) * t), .02, .02, 3, green) for t in np.arange(1, 9) / 9]
        m.quad((p[0], 4.1, p[1]), (q[0], 4.1, q[1]), (q[0], 4.6, q[1]), (p[0], 4.6, p[1]), WHITE, both=True); m.ball((p[0] + q[0]) / 2, 4.0, (p[1] + q[1]) / 2, .14, '#fff0cf', 6, 1)
    m.lathe(0, 4.55, 0, [(5.5, 0, '#8c3b32'), (5.5, .1, '#8c3b32'), (3.6, .9, '#8c3b32'), (2.0, 1.9, '#8c3b32'), (1.5, 2.8, '#8c3b32'), (1.4, 3.6, WHITE), (1.8, 3.7, '#8c3b32'), (.3, 4.8, '#8c3b32'), (.05, 6.2, GILT)], 16 if not far else 8, '#8c3b32'); m.lathe(0, 4.5, 0, [(5.4, 0), (.02, .3)], 8, '#f3e6c8', .5); return m


def marquee(far):      # two white peaked tents with bunting between them, warm inside
    m = M(11); W_ = '#f4f1e8'; cols = ('#c8402e', '#e8b83a', '#2f6fb0', '#3f8a5a')
    for x in (-5.4, 5.4):
        [m.rod((x + i * 3.6, 0, k * 2.8), (x + i * 3.6, 2.7, k * 2.8), .07, .07, 5, '#d8d4c8') for i in (-1, 1) for k in (-1, 1)]; R = [(3.7, 2.7), (2.0, 3.5), (.9, 4.6), (.1, 6.0)]
        for (a, y), (b, z) in zip(R, R[1:]):
            for i, k, j, l in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): e = .78; m.quad((x + i * a, y, k * a * e), (x + j * a, y, l * a * e), (x + j * b, z, l * b * e), (x + i * b, z, k * b * e), W_, both=True)
        for i, k, j, l in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): m.quad((x + i * 3.7, 2.25, k * 2.9), (x + j * 3.7, 2.25, l * 2.9), (x + j * 3.7, 2.7, l * 2.9), (x + i * 3.7, 2.7, k * 2.9), W_, both=True)
        m.quad((x - 3.6, 0, 2.8), (x + 3.6, 0, 2.8), (x + 3.6, 2.4, 2.8), (x - 3.6, 2.4, 2.8), '#fff0d0', both=True); lx(m, x - 2.8, x + 2.8, 0, .95, -1.2, -.5, '#8a5a3a'); lx(m, x - 2.9, x + 2.9, .95, 1.02, -1.35, -.4, '#e8dcc0'); m.ball(x, 2.5, 0, .22, '#ffe6b0', 7, 1); m.rod((x, 5.9, 0), (x, 7.0, 0), .03, .03, 4, '#d8d4c8'); m.quad((x, 6.5, 0), (x, 7.0, 0), (x + .9, 6.75, .1), (x + .9, 6.75, .1), cols[1 if x < 0 else 0], both=True)
    n = 24 if not far else 12
    for i in range(n): t = i / n; x = -9 + 18 * t; y = 3.4 - .7 * math.sin((t * 3 % 1) * math.pi); w = 18 / n * .8; m.quad((x, y, -3.1), (x + w, y, -3.1), (x + w / 2, y - .5, -3.1), (x + w / 2, y - .5, -3.1), cols[i % 4], both=True)
    return m


def quayw(far): return quay(far, 34)      # the same with a deep floor behind it, over a ragged shore
def quay(far, D=11):      # 12 m of quay: the stone face in the water (z 0), its coping and rail, ten metres of flags behind
    m = M(12); lx(m, -6, 6, -12, -.3, 0, 1.2, '#a89878'); lx(m, -6.02, 6.02, -.3, .12, -.25, .9, PALE); m.quad((-6.02, .1, .8), (6.02, .1, .8), (6.02, .06, D), (-6.02, .06, D), '#cdbf9f', both=True); lx(m, -6, 6, -4, .02, D - 1, D, '#b3a588')
    if not far:
        for y in (-1.4, -2.6, -3.8, -5.0): lx(m, -6, 6, y, y + .06, -.03, 0, '#8a7a5c')
        for i, z in enumerate(np.arange(1.9, D - .1, 1.5)): lx(m, -6, 6, .085, .108 - .001 * i, z, z + .05, '#b0a282')
    for x in (-5.9, -3.9, -1.9, .1, 2.1, 4.1): m.lathe(x, .1, .2, [(.1, 0), (.06, .15), (.05, 1.0), (.09, 1.05), (.02, 1.15)], 6 if not far else 4, IRON)
    for y in (1.12, .8, .48): m.rod((-6, y, .2), (6, y, .2), .035, .035, 4, IRON)
    return m


def ledge(far, seat=False):      # a sandstone outcrop: beds of honey stone, each worn back from the one below; or with a broad seat cut into it and steps beside
    m = M(13 + seat); R = np.random.default_rng(3 + seat); n = 15 if not far else 8; y = -1.6; cols = ('#8f7d62', '#a8926e', '#94815f', '#b09a76', '#857357'); H = (1.75, .34, .62, .22, .5); K_ = (1, .97, .74, .8, .5)
    for i, h in enumerate(H):
        k = K_[i]; a0 = R.uniform(-1.1, 1.1) * (1.1 - k) * 2.2; r = [(k * 5.2 * (1 + R.uniform(-.2, .1)), k * 2.0 * (1 + R.uniform(-.28, .12))) for _ in range(n)]; P_ = [(math.cos(a) * u + a0, math.sin(a) * v + .12 * i) for a, (u, v) in zip(np.arange(n) / n * 6.28318, r)]; T_ = [(x * .95, z * .92) for x, z in P_]; c = cols[i % 5]
        for (a, b), (e, f), (g, h_), (o, q) in zip(P_, P_[1:] + P_[:1], T_, T_[1:] + T_[:1]): m.quad((a, y, b), (e, y, f), (o, y + h, q), (g, y + h, h_), c, both=True); m.quad((g, y + h, h_), (o, y + h, q), (a0, y + h + .02, .12 * i), (a0, y + h + .02, .12 * i), '#9c9a78' if i == len(H) - 1 else '#a39474', both=True)
        y += h
    if seat: lx(m, -1.9, 1.9, -.5, .55, -2.6, -.6, '#b8a27c'); lx(m, -1.9, 1.9, .55, 1.5, -1.3, -.6, '#a8926e'); [lx(m, *sorted((s * 1.9, s * 2.5)), -.5, 1.05, -2.6, -.6, '#a38e6b') for s in (-1, 1)]; [lx(m, 2.9, 4.4, -.5, .2 * (i + 1), -2.7 + .38 * i, 0, PALE) for i in range(7)]
    return m


def glasshouse(far):      # the gardens' palm house: a white iron frame, a vaulted hall and a glass dome, green within and lit at evening
    m = M(15); F, G_ = '#f2efe4', '#a9cfc0'; lx(m, -17.4, 17.4, -6, .9, -.3, 11.3, '#d8c39a'); n = 8 if not far else 4; A = np.linspace(0, math.pi / 2, n // 2 + 1)
    prof = [(0, .9), (0, 3.6)] + [(5.5 - 5.5 * math.cos(a), 3.6 + 3.6 * math.sin(a)) for a in A[1:]]; prof += [(11 - z, y) for z, y in prof[-2::-1]]
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
        for s in (-1, 1): m.quad((s * 5, y0, z0), (s * 17, y0, z0), (s * 17, y1, z1), (s * 5, y1, z1), G_, .34, .6, both=True)
    for x in [s * (5 + 2 * i) for s in (-1, 1) for i in range(7)][::1 if not far else 2]: [m.rod((x, y0, z0), (x, y1, z1), .085, .085, 4, F) for (z0, y0), (z1, y1) in zip(prof, prof[1:])]
    for s in (-1, 1):
        for z, y in prof[1:-1]: m.rod((s * 5, y, z), (s * 17, y, z), .06, .06, 4, F)
        for (z0, y0), (z1, y1) in zip(prof, prof[1:]): m.quad((s * 17, y0, z0), (s * 17, y1, z1), (s * 17, .9, z1), (s * 17, .9, z0), G_, .34, .5, both=True)
        far or [m.rod((s * 17.02, .9, z), (s * 17.02, 6.6, z), .06, .06, 4, F) for z in (2.8, 5.5, 8.2)]
    q = 16 if not far else 8; D = [(6.0, .9), (6.0, 6.4), (6.3, 6.6), (5.6, 8.8), (4.0, 10.8), (1.7, 12.0)]; m.lathe(0, 0, 5.5, [(r, y) for r, y in D], q, G_, .42, .6); m.lathe(0, 12, 5.5, [(1.8, 0), (1.7, 1.3), (1.9, 1.4), (.9, 2.3), (.1, 2.8), (.05, 4.4)], 10, F)
    for i in range(q): a = i / q * 6.28318; [m.rod((math.cos(a) * (u + .03), v, 5.5 + math.sin(a) * (u + .03)), (math.cos(a) * (e + .03), f, 5.5 + math.sin(a) * (e + .03)), .08, .08, 4, F) for (u, v), (e, f) in zip(D, D[1:])]
    for y, r in ((3.6, 6.04), (6.5, 6.3), (8.8, 5.65)): m.ring(0, y, 5.5, r, .1, q, F, axis=(0, 1, 0))
    lx(m, -1.5, 1.5, -.5, 3.9, -1.5, .3, F); pane(m, 0, .3, 2.2, 3.2, -1.53, '#ffe6b0', .7, arch=1); [lx(m, -2.2, 2.2, -.8, .1 + .1 * i, -2.6 + .3 * i, -1.4, PALE) for i in range(3)]
    return m


def petals(far):      # fallen jacaranda flowers on a pavement
    m = M(16); R = np.random.default_rng(8)
    for i in range(130 if not far else 36): r, a = 3.4 * math.sqrt(R.random()), R.random() * 6.28; x, z, s, t = math.cos(a) * r * 1.5, math.sin(a) * r * .42, R.uniform(.05, .11) * (1.8 if far else 1), R.random() * 3; c, d = math.cos(t) * s, math.sin(t) * s; m.quad((x - c, .012, z - d), (x + d, .012, z - c), (x + c, .012, z + d), (x - d, .012, z + c), ('#9a74d6', '#8460c4', '#b494e6')[i % 3], both=True)
    return m


def main():
    keep('sy_cathedral', cathedral, 2600, [60, '#ffd59a', 1.0]); keep('sy_steps', steps, 700, [20, '#ffdcae', .9]); keep('sy_fountain', fountain, 700, [18, '#cfeef0', .9]); keep('sy_townhall', townhall, 2200, [46, '#ffd59a', 1.0]); keep('sy_dome', dome, 2600, [30, '#ffd59a', .8]); keep('sy_cupola', cupola, 900)
    keep('sy_tower', tower, 7000); keep('sy_pier', pier, 1800, [40, '#ffcf8a', .7]); keep('sy_wharf', wharf, 1500, [26, '#fff0d0', .9])
    keep('sy_gallery', gallery, 1300, [40, '#ffd59a', .7]); keep('sy_observatory', observatory, 2400, [30, '#ffd59a', .9]); keep('sy_rotunda', rotunda, 700, [14, '#ffdca8', .9]); keep('sy_marquee', marquee, 600, [12, '#ffe0b0', .7]); keep('sy_quay', quay, 1100); keep('sy_ledge', ledge, 420); keep('sy_chair', lambda far: ledge(far, True), 420); keep('sy_glasshouse', glasshouse, 1200, [22, '#fff0c8', .8]); keep('sy_petals', petals, 130); keep('sy_quayw', quayw, 1100)
    os.makedirs(P('models/sydney'), exist_ok=True); out = P('models/sydney/sights.json'); json.dump({'format': 'street-kit-2', 'note': 'Sydney, the landmarks: tools/sydney/kit.py', 'assets': L.ASSETS, 'glow': L.GLOW, 'reach': L.REACH, 'foot': L.FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in L.ASSETS.items(): print(f'{n:15}', *[len(base64.b64decode(w['i'])) // 6 for w in q], 'triangles', len(gzip.compress(json.dumps(q).encode(), mtime=0)) // 1024, 'KB')
    from pack_kit import pack; pack(out)


if __name__ == '__main__': main()
