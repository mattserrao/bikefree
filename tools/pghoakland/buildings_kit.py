#!/usr/bin/env python3
"""[pittsburgh showcase, second polish, 22 Dec 2026] Two landmarks of the Oakland lap as a street kit beside Pittsburgh's (tools/pittsburgh_kit.py: the same format, two levels each).
  bk_station   the great railway station that closes Liberty Avenue: a terracotta block with a clock, before it a domed rotunda, four wide arches full of light
  bk_incline   the Monongahela Incline: a cleared strip of snow, two lit tracks on their trestle, a brick station at the foot, a glazed one on the brow
A thing looks out along −z (the incline climbs along +z). python3 tools/pghoakland/buildings_kit.py      → models/pittsburgh/buildings.json"""
import base64, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb, SNOW, IRON, GREEN, RED, GOLD
from pghoakland.oakland_kit import R, bx, slope, opening, pane, oct_, Turn, set_in, flood
STRINGS, GLOW, REACH, FOOT, ASSETS = {}, {}, {}, {}, {}
TC, TC2, TC3, SLATE, BRICK = '#a9785c', '#83563f', '#d2b293', '#4d5560', '#84402f'
WARM, AMBER, DARK = '#ffd9a0', '#ffae58', '#1b2740'
RUN, RISE = 143.9, 99.9      # the incline's length on the map, its climb
r2 = lambda p: [round(float(q), 2) for q in p]
def keep(name, f, reach, glow=None, strings=None):
    ASSETS[name] = [f(0).pack(), f(1).pack()]; REACH[name] = reach; FOOT[name] = 0
    if glow: GLOW[name] = glow
    if strings: STRINGS[name] = strings


def front(w, bays, far, seed, floors=5, arch=True):      # a face of the block: arches at the pavement, floors of paired windows, an attic, a deep cornice
    m = M(seed); b = w / bays; lit = m.R.random; H0, FH = 9.2, 3.9; top = H0 + floors * FH
    for k in range(bays):
        x = -w / 2 + (k + .5) * b; opening(m, x, b * .62, .7, 4.6, H0 - .9, 0, .7, TC, False, 10 if not far else 5, (WARM, AMBER), .9 if lit() < .8 else .4, b, .3); R(m, x - .05, x + .05, .7, 6.4, .62, '#3a2a22'); R(m, x - b * .31, x + b * .31, 4.5, 4.66, .6, '#3a2a22')
        R(m, x - b / 2, x + b / 2, H0, top + 2.2, 0, TC)
        for f in range(floors):
            y = H0 + .9 + f * FH
            for q in (-1, 1): c = x + q * b * .19; k9 = lit(); R(m, c - .82, c + .82, y - .14, y + 2.5, -.03, TC3); pane(m, c - .66, c + .66, y, y + 2.3, -.06, 2 if k9 < .3 else 1 if k9 < .52 else 0, not far); bx(m, c - .84, c + .84, y - .2, y - .04, -.2, 0, TC3, snow=.08)
        if not far: bx(m, x - b / 2 - .32, x - b / 2 + .32, 0, top + 1, -.28, 0, TC2, top=False)
    bx(m, -w / 2 - .3, w / 2 + .3, -4, .7, -.4, 0, TC2); bx(m, -w / 2 - .3, w / 2 + .3, H0 - .9, H0, -.6, 0, TC3, snow=.16); bx(m, -w / 2 - .2, w / 2 + .2, top - .5, top, -.35, 0, TC3, snow=.1); bx(m, -w / 2 - .9, w / 2 + .9, top + 2.2, top + 3.4, -1.3, 0, TC3, snow=.28, under=True); return m
def station(far):
    m = M(300); W, D = 78, 24; z0 = 15; top = 9.2 + 5 * 3.9
    set_in(m, Turn(0, z0, 0), front(W, 13, far, 301))
    for s in (-1, 1): set_in(m, Turn(s * W / 2, z0 + D / 2, -90 * s), front(D, 4, far, 302 + s))
    m.quad((-W / 2, top + 3.4, z0), (-W / 2, top + 3.4, z0 + D), (W / 2, top + 3.4, z0 + D), (W / 2, top + 3.4, z0), SNOW)
    # the clock over the middle, in a gable of its own, a small lantern on top
    bx(m, -7, 7, top + 3.3, top + 8.4, z0 - .7, z0 + 5, TC, snow=.2); bx(m, -7.6, 7.6, top + 8.4, top + 9.2, z0 - 1.2, z0 + 5.4, TC3, snow=.26, under=True); m.lathe(0, top + 5.9, z0 - .75, [(2.3, 0), (2.3, .16), (1.95, .2)], 28 if not far else 12, TC3, axis=(0, 0, -1)); m.lathe(0, top + 5.9, z0 - .94, [(1.95, 0), (.01, .02)], 28 if not far else 12, '#fff0c8', 1, axis=(0, 0, -1))
    for a, l, w in ((.9, 1.2, .16), (-1.05, 1.62, .11)): c, q = np.sin(a), np.cos(a); m.quad((c * l + q * w, top + 5.9 + q * l - c * w, z0 - 1.0), (-c * .3 + q * w, top + 5.9 - q * .3 - c * w, z0 - 1.0), (-c * .3 - q * w, top + 5.9 - q * .3 + c * w, z0 - 1.0), (c * l - q * w, top + 5.9 + q * l + c * w, z0 - 1.0), '#2a201a', both=True)
    for s in (-1, 1): oct_(m, s * 6.6, z0 - .2, .5, top + 9.2, top + 11.4, TC3, 8); m.ball(s * 6.6, top + 11.9, z0 - .2, .55, '#ffe6b4', 8, 1)
    oct_(m, 0, z0 + 2.2, 2.0, top + 9.3, top + 12.4, '#ffcf86', 8, glow=.85); oct_(m, 0, z0 + 2.2, 2.5, top + 12.4, top + 12.9, SNOW, 8); m.lathe(0, top + 12.8, z0 + 2.2, [(2.3, 0), (2.0, .9), (1.2, 1.8), (.1, 2.3), (.06, 4.6)], 12, SLATE)
    # the rotunda: a square of four great arches, a turret at each corner, a low dome of glass and copper lit from within
    A = 12.5; HW = 16.4
    for k in range(4):
        q = M(310 + k); opening(q, 0, 16.4, .25, 5.4, HW, 0, 2.6, TC, False, 22 if not far else 9, ('#ffe2b0', '#ff9f48'), .92, 2 * A, .9)
        X = np.linspace(-1, 1, 9)
        for x in X[1:-1] * 8.2: h = 5.4 + np.sqrt(max(0, 8.2 ** 2 - x * x)); R(q, x - .07, x + .07, .25, h, 2.45, '#4a2c1e')
        for y in (3.4, 5.3, 8.6): e = 8.2 if y < 5.4 else np.sqrt(max(0, 8.2 ** 2 - (y - 5.4) ** 2)); R(q, -e, e, y, y + .16, 2.42, '#4a2c1e')
        bx(q, -A - .5, A + .5, HW, HW + 1.3, -.9, .5, TC3, snow=.24, under=True); bx(q, -A - .2, A + .2, -4, .25, -.5, 0, TC2)
        for s in (-1, 1): [bx(q, s * 10.35 - .16, s * 10.35 + .16, y, y + 2.6, -.12, 0, TC3) for y in (2.2, 6.0, 9.8)]; q.lathe(s * 10.4, 13.6, -.12, [(1.05, 0), (1.05, .14), (.8, .18)], 14 if not far else 8, TC3, axis=(0, 0, -1)); q.lathe(s * 10.4, 13.6, -.3, [(.72, 0), (.01, .02)], 12 if not far else 6, '#ffd898', .8, axis=(0, 0, -1))
        q.ring(0, 14.1 + .8, -.42, 1.15, .24, 18 if not far else 9, GREEN, lump=.3); q.bow(0, 14.0, -.7, 2.6); set_in(m, Turn(0 if k % 2 == 0 else (A if k == 1 else -A), 0 if k % 2 else (-A if k == 0 else A), (0, -90, 180, 90)[k]), q)
    for x in (-A, A):
        for z in (-A, A): oct_(m, x, z, 2.1, -4, HW + 3.6, TC, 8); oct_(m, x, z, 2.5, HW + 3.6, HW + 4.3, TC3, 8); oct_(m, x, z, 1.5, HW + 4.3, HW + 6.3, '#ffcf86', 8, glow=.8); m.lathe(x, HW + 6.3, z, [(2.1, 0), (1.95, .7), (1.2, 1.7), (.12, 2.4), (.05, 4.4)], 10 if not far else 6, SLATE); m.lathe(x, HW + 6.42, z, [(2.05, 0), (1.9, .7), (1.5, 1.2)], 10 if not far else 6, SNOW)
    s = 28 if not far else 12; m.lathe(0, HW + 1.4, 0, [(11.4, 0), (11.4, 1.5), (11.8, 1.6), (11.8, 2.0)], s, TC3); m.lathe(0, HW + 3.4, 0, [(11.2, 0), (10.3, 1.9), (8.6, 3.4), (6.0, 4.6), (3.0, 5.25)], s, '#ffbe6a', .55)
    for i in range(16 if not far else 8):      # its ribs
        a = i / (16 if not far else 8) * 6.2832; c, q = np.cos(a), np.sin(a); pr = [(11.3, 3.4), (10.4, 5.35), (8.7, 6.85), (6.05, 8.05), (3.0, 8.7)]
        for (r, h), (r9, h9) in zip(pr, pr[1:]): m.rod((c * r, HW + h, q * r), (c * r9, HW + h9, q * r9), .17, .17, 4, SLATE)
    m.lathe(0, HW + 8.6, 0, [(3.1, 0), (3.1, .5), (2.2, .6), (2.2, 2.6), (2.7, 2.7), (2.2, 3.5), (.9, 4.3), (.05, 6.6)], 14 if not far else 8, SLATE); m.lathe(0, HW + 9.3, 0, [(2.24, 0), (2.24, 1.7)], 14 if not far else 8, '#ffe2a8', .95); m.ball(0, HW + 15.4, 0, .34, '#fff0c8', 6, 1)
    m.box(0, -4, 0, 2 * A + 5, 4.12, 2 * A + 5, '#8f8a84'); return flood(m, lambda y: .06 + .46 * max(0, 1 - max(0, y) / 25) ** 1.2, '#ffc080', .34)
def station_strings():
    A, H = 12.5, 17.95; out = [{'pts': [r2((-A, H, -13.5)), r2((A, H, -13.5))], 'every': .42, 'size': .12}, {'pts': [r2((-A, H, -13.5)), r2((-A, H, 13.5))], 'every': .5, 'size': .12}, {'pts': [r2((A, H, -13.5)), r2((A, H, 13.5))], 'every': .5, 'size': .12}]
    out.append({'pts': [r2((-np.cos(t) * 9.4, 5.4 + np.sin(t) * 9.4, -12.75)) for t in np.linspace(0, np.pi, 25)], 'every': .36, 'size': .12}); return out + [{'pts': [r2((-39, 32.3, 13.5)), r2((-7.6, 32.3, 13.5))], 'every': .6, 'size': .12}, {'pts': [r2((7.6, 32.3, 13.5)), r2((39, 32.3, 13.5))], 'every': .6, 'size': .12}]


LINE = lambda z, up=0: RISE * z / RUN + up      # (over the lower station's floor)
def incline(far):
    m = M(330); n = 24 if not far else 12; dz = RUN / n
    def strip(x0, x1, up, col, glow=0):
        for i in range(n): z, e = i * dz, (i + 1) * dz; m.quad((x1, LINE(z, up), z), (x0, LINE(z, up), z), (x0, LINE(e, up), e), (x1, LINE(e, up), e), col, glow)
    strip(-4.6, 4.6, 2.55, '#5a4a42'); strip(-1.0, 1.0, 2.72, SNOW); [strip(s * 2.8 - 1.55, s * 2.8 + 1.55, 2.62, '#c9d2e0') for s in (-1, 1)]; [strip(x - .09, x + .09, 2.86, '#aeb4ba') for s in (-1, 1) for x in (s * 2.8 - .8, s * 2.8 + .8)]
    for s in (-1, 1):      # girders down each side, a line of light along the top of each
        for i in range(n):
            z, e = i * dz, (i + 1) * dz; p = [(s * 4.7, LINE(z, 1.1), z), (s * 4.7, LINE(e, 1.1), e), (s * 4.7, LINE(e, 2.95), e), (s * 4.7, LINE(z, 2.95), z)]; m.quad(*(p if s > 0 else p[::-1]), '#7c3a2a', .10); m.quad(*[(x * 1.004, y + dy, w) for (x, y, w), dy in zip(p if s > 0 else p[::-1], (1.6, 1.6, 0, 0) if s > 0 else (0, 0, 1.6, 1.6))], '#ffc67c', .9); m.quad(*[(x - s * .16, y, w) for x, y, w in (p[::-1] if s > 0 else p)], '#4c2a22')
    for i in range(2, n):      # the trestle
        z = i * dz
        for x in (-3.9, 3.9): m.box(x, LINE(z, -13), z, .4, 15.5, .4, '#5b3a30')
        if not far: m.rod((-3.9, LINE(z, -5), z), (3.9, LINE(z, 1.6), z), .13, .13, 4, '#5b3a30'); m.rod((3.9, LINE(z, -5), z), (-3.9, LINE(z, 1.6), z), .13, .13, 4, '#5b3a30')
    for i in range(1, 9): z = i / 9 * RUN; [(m.rod((s * 5.3, LINE(z, 1), z), (s * 5.3, LINE(z, 7.2), z), .11, .08, 5, IRON), m.ball(s * 5.3, LINE(z, 7.5), z, .5, '#fff0cc', 7, 1)) for s in (-1, 1)]
    # the lower station: brick, round-headed windows, a mansard under snow, its name's lights over the door
    q = M(331); w, d = 17, 13
    def face(L, b, door=False):
        f = M(332)
        for k in range(b): x = (k - (b - 1) / 2) * L / b; opening(f, x, L / b * .58, .3 if door and k == b // 2 else 1.1, 3.4, 5.6, 0, .4, BRICK, False, 8 if not far else 4, (WARM, AMBER), .95, L / b, .25); opening(f, x, L / b * .44, 6.6, 8.4, 10.0, 0, .3, BRICK, False, 8 if not far else 4, (WARM, AMBER), .8, L / b, .22)
        bx(f, -L / 2, L / 2, 5.6, 6.6, -.12, 0, TC3, snow=.1); bx(f, -L / 2 - .5, L / 2 + .5, 10.0, 10.9, -.7, 0, TC3, snow=.2, under=True); bx(f, -L / 2, L / 2, -6, .3, -.25, 0, '#8d8378'); return f
    for k, (L, b) in enumerate(((w, 5), (d, 3), (w, 5), (d, 3))): set_in(q, Turn((0, w / 2, 0, -w / 2)[k], (-d / 2, 0, d / 2, 0)[k], (0, -90, 180, 90)[k]), face(L, b, k == 0))
    A = [(-w / 2 - .3, -d / 2 - .3), (w / 2 + .3, -d / 2 - .3), (w / 2 + .3, d / 2 + .3), (-w / 2 - .3, d / 2 + .3)]; B_ = [(x * .78, z * .72) for x, z in A]
    for i in range(4): a, b, c, e = A[i], A[(i + 1) % 4], B_[(i + 1) % 4], B_[i]; q.quad((b[0], 10.9, b[1]), (a[0], 10.9, a[1]), (e[0], 14.2, e[1]), (c[0], 14.2, c[1]), SLATE if i % 2 == 0 else '#dfe6f0')
    q.quad(*[(x, 14.2, z) for x, z in (B_[0], B_[3], B_[2], B_[1])], SNOW); q.box(0, .3, -d / 2 - 2.2, 9, .25, 4, '#8f8a84'); q.box(0, 4.0, -d / 2 - 1.7, 9.6, .3, 3.6, '#7a1c24', snow=.2); [q.box(x, 4.35, -d / 2 - 3.4, .62, .72, .1, '#ffe2a0', glow=1) for x in np.linspace(-3.6, 3.6, 7)]
    flood(q, lambda y: .08 + .4 * max(0, 1 - max(0, y) / 13), '#ffc080', .3); set_in(m, Turn(0, -d / 2 - 1.5, 0), q)
    # the upper one: a glazed hall on a stone foot, looking out over the city
    q = M(334); w, d, y = 19, 12, RISE + .4; bx(q, -w / 2, w / 2, y - 9, y, 0, d, '#8d8378')
    for k in range(6): x = (k - 2.5) * w / 6; opening(q, x, w / 6 * .82, y + .6, y + 4.4, y + 7.6, 0, .5, BRICK, False, 8 if not far else 4, ('#ffe6b8', AMBER), .98, w / 6, .3)
    bx(q, -w / 2 - .7, w / 2 + .7, y + 7.6, y + 8.6, -.9, d + .6, TC3, snow=.24, under=True); [q.quad(*(((s * w / 2, y - 9, d), (s * w / 2, y - 9, 0), (s * w / 2, y + 7.6, 0), (s * w / 2, y + 7.6, d)) if s > 0 else ((s * w / 2, y - 9, 0), (s * w / 2, y - 9, d), (s * w / 2, y + 7.6, d), (s * w / 2, y + 7.6, 0))), BRICK) for s in (-1, 1)]
    a = y + 8.8; q.quad((w / 2 + .8, a, -1), (-w / 2 - .8, a, -1), (-w / 2 + 3, a + 4.4, d / 2), (w / 2 - 3, a + 4.4, d / 2), '#e4eaf3'); [q.add([(s * (w / 2 + .8), a, -1), (s * (w / 2 + .8), a, d + 1), (s * (w / 2 - 3), a + 4.4, d / 2)], [(s * .7, .7, 0)] * 3, rgb('#d5deea'), [0, 1, 2] if s < 0 else [0, 2, 1]) for s in (-1, 1)]; m.ball(0, a + 5.4, d / 2, .5, '#fff0c8', 7, 1); set_in(m, Turn(0, RUN + .5, 0), q); m.rod((0, a + 4.2, RUN + 6.5), (0, a + 7, RUN + 6.5), .1, .05, 5, IRON)
    return m
def incline_strings():
    out = [{'pts': [r2((s * 4.75, LINE(z, 3.05), z)) for z in (0, RUN)], 'every': 1.5, 'size': .3} for s in (-1, 1)]; a = 11.0; out += [{'pts': [r2((-9.2, a, -14.8)), r2((9.2, a, -14.8))], 'every': .5, 'size': .15}]; y = RISE + 9.3; return out + [{'pts': [r2((-10.2, y, RUN - .5)), r2((10.2, y, RUN - .5))], 'every': .7, 'size': .26}]


def main():
    keep('bk_station', station, 900, [34, '#ffcf94', 1.15], station_strings()); keep('bk_incline', incline, 1500, [24, '#ffcf94', 1], incline_strings())
    out = P('models/pittsburgh/buildings.json'); json.dump({'format': 'street-kit-2', 'note': 'The station and the incline: tools/pghoakland/buildings_kit.py', 'assets': ASSETS, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles')
    print(len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
