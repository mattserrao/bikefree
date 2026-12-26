#!/usr/bin/env python3
"""The Parkway's own models, in numpy: the red-roofed lodge on Bow Lake, the station and cabins of Lake Louise, a timber bridge, a fire lookout in the old burn, a boathouse and a jetty, a viewing deck over Peyto Lake, charred logs, a beavers' lodge, boulders.
Three levels each, in the placed models' format, front −z (toward the road).      python3 tools/icefields/kit.py      → models/icefields/park.json"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools')]
from goingtothesun import kit as G
from goingtothesun.kit import M, LC, logs, field, rail, gable, window, slope, hue, R01, LOG, LOGD, TRIM, STONE, STONED, PLANK, PLANKD, DOOR
RED, REDD, CREAM = '#b02a20', '#86201a', '#e6dcc4'


def hip(m, x0, x1, z0, z1, y, rise, far, inset, over=1.1, rows=13):
    """a hipped roof over a box, red shingles"""
    zc = (z0 + z1) / 2; a, b, c, d = x0 - over, x1 + over, z0 - over, z1 + over; e = y - .55
    slope(m, (b, e, c), (a, e, c), (x0 + inset, y + rise, zc), (x1 - inset, y + rise, zc), RED, REDD, far, rows); slope(m, (a, e, d), (b, e, d), (x1 - inset, y + rise, zc), (x0 + inset, y + rise, zc), RED, REDD, far, rows)
    for s, x, u in ((-1, a, x0 + inset), (1, b, x1 - inset)): slope(m, (x, e, c), (x, e, d), (u, y + rise, zc + .02), (u, y + rise, zc - .02), RED, REDD, far, rows)
    for z in (c, d): m.box((a + b) / 2, e - .16, z, b - a, .2, .12, CREAM)
    for x in (a, b): m.box(x, e - .16, zc, .12, .2, d - c, CREAM)


def lodge(far):      # two long wings of dark logs either side of a tall hall, all under steep red roofs, stone chimneys, a verandah toward the road and the lake
    m = M(41); D = 13.; z0, z1 = -D / 2, D / 2
    for s in (-1, 1):
        a, b = (6.5, 27.) if s > 0 else (-27., -6.5); field(m, a, b, z0, z1, -2.2, 1.0, far, 3 + s); logs(m, a, b, z0, z1, 1.0, 6.9, far); hip(m, a, b, z0, z1, 6.9, 6.2, far, 5.2)
        for x in np.linspace(a + 2.2, b - 2.2, 6):
            for y in (1.9, 4.6): window(m, x, y, z0 - .09, 1.15, 1.5, far, -1, 0, CREAM); window(m, x, y, z1 + .09, 1.15, 1.5, far, 1, 0, CREAM)
        e = b if s > 0 else a
        for z in (-3.9, 0, 3.9):
            for y in (1.9, 4.6): window(m, e + s * .09, y, z, 1.15, 1.5, far, s, 1, CREAM)
        # dormers in the red slope
        for x in np.linspace(a + 5.2, b - 5.2, 2 if far else 3):
            w, z, y = 2.5, z0 + 1.5, 7.6; m.box(x, y - .4, z + 1.4, w, 2.3, 2.8, LOG); window(m, x, y + .1, z - .03, 1.2, 1.2, far, -1, 0, CREAM)
            for q in (-1, 1): slope(m, (x + q * (w / 2 + .35), y + 1.6, z - .5), (x + q * (w / 2 + .35), y + 1.6, z + 4.2), (x, y + 3.1, z + 4.2), (x, y + 3.1, z - .5), RED, REDD, far, 4)
            m.add([(x - w / 2, y + 1.9, z), (x + w / 2, y + 1.9, z), (x, y + 2.95, z)], [(0, 0, -1)] * 3, LC.rgb(LOG), [0, 1, 2, 0, 2, 1])
        # the verandah
        m.box((a + b) / 2, .82, z0 - 1.5, b - a, .18, 3.0, PLANKD); m.box((a + b) / 2, 3.75, z0 - 1.6, b - a + .6, .16, 3.4, REDD); rail(m, a, b, .95, z0 - 2.9, far)
        for x in np.linspace(a + .2, b - .2, 7): m.rod((x, -1.8, z0 - 2.85), (x, 3.75, z0 - 2.85), .15, .13, (8, 6, 4)[far], LOG)
        cx = s * 21.5; field(m, cx - 1., cx + 1., .6, 2.2, 8, 15.6, far, 9); m.box(cx, 15.6, 1.4, 2.3, .25, 1.9, STONE)
    W = 13.; zf = z0 - 3.2; field(m, -W / 2, W / 2, zf, z1 + 1.5, -2.2, 2.2, far, 5); logs(m, -W / 2, W / 2, zf, z1 + 1.5, 2.2, 8.6, far)
    for s in (-1, 1): slope(m, (s * (W / 2 + 1.1), 7.7, z1 + 2.6), (s * (W / 2 + 1.1), 7.7, zf - 1.3), (0, 17.2, zf - 1.3), (0, 17.2, z1 + 2.6), RED, REDD, far, 18); [m.rod((s * (W / 2 + 1.1), 7.65, z), (0, 17.2, z), .17, .17, 5, CREAM) for z in (zf - 1.3, z1 + 2.6)]
    for z, f in ((zf, -1), (z1 + 1.5, 1)): m.quad((-W / 2, 8.6, z), (W / 2, 8.6, z), (.02, 16.6, z), (-.02, 16.6, z), LOG, both=True)
    if far < 2:
        for t in (-.36, -.18, 0, .18, .36): m.box(t * W, 8.6, zf - .07, .18, 8.0 * (1 - 2 * abs(t)) - .3, .1, CREAM)
    for x in (-3.9, 0, 3.9): window(m, x, 5.6, zf - .1, 2.1, 2.5, far, -1, 0, CREAM)
    for x in (-1.6, 1.6): window(m, x, 9.6, zf - .1, 1.7, 2.6, far, -1, 0, CREAM)
    m.box(0, .3, zf - .1, 3.0, 2.9, .16, DOOR); [window(m, x, .9, zf - .1, 1.8, 1.7, far, -1, 0, CREAM) for x in (-4.3, 4.3)]
    m.box(0, -.2, zf - 2.2, 7.6, .4, 4.2, STONE); slope(m, (4.2, 3.6, zf - 4.6), (-4.2, 3.6, zf - 4.6), (-3.6, 4.9, zf), (3.6, 4.9, zf), RED, REDD, far, 5); [m.rod((x, 0, zf - 4.1), (x, 3.75, zf - 4.1), .22, .19, (9, 7, 5)[far], LOG) for x in (-3.5, -1.3, 1.3, 3.5)]
    return m


def station(far):      # the log station of Lake Louise: long and low, eaves out over the platform, a red-brown roof with a cross gable
    m = M(7); W, D = 30., 8.5; z0, z1 = -D / 2, D / 2; field(m, -W / 2, W / 2, z0, z1, -.8, .9, far); logs(m, -W / 2, W / 2, z0, z1, .9, 3.9, far); hip(m, -W / 2, W / 2, z0, z1, 3.9, 4.2, far, 3.6, over=2.2, rows=10)
    gable(m, 0, z0 - 1.2, 7.5, 5.5, 3.9, 4.3, far, RED, REDD); logs(m, -3.75, 3.75, z0 - 1.2, z0 + .3, .9, 3.9, far); field(m, -3.75, 3.75, z0 - 1.2, z0 + .3, -.8, .9, far, 8)
    for x in (-12.6, -9.6, -6.6, 6.6, 9.6, 12.6): window(m, x, 1.4, z0 - .09, 1.5, 1.6, far, -1, 0, CREAM); window(m, x, 1.4, z1 + .09, 1.5, 1.6, far, 1, 0, CREAM)
    window(m, 0, 1.4, z0 - 1.3, 3.4, 1.7, far, -1, 0, CREAM); [m.box(x, .1, z0 - .1, 1.2, 2.4, .12, DOOR) for x in (-4.9, 4.9)]
    m.box(0, -.6, z0 - 3.2, W + 6, .72, 4.4, '#a49d90')
    for x in (-14.5, -10, 10, 14.5): m.rod((x, .1, z0 - 2.1), (x, 3.5, z0 - 2.1), .15, .13, (8, 6, 4)[far], LOG)
    return m


def bridge(far, L=8.0):      # 8 m of a timber bridge, along x: heavy beams beside and under the road, posts and three rails of whole logs; the ridden road itself is the game's
    m = M(5)
    for s in (-1, 1):
        m.box(0, -.95, s * 4.35, L, .85, .5, hue(LOG, LOGD, .5)); m.box(0, -.10, s * 4.25, L, .22, .62, PLANKD)
        for y, r in ((.42, .11), (.78, .12), (1.14, .14)): m.rod((-L / 2, y, s * 4.42), (L / 2, y, s * 4.42), r, r, (9, 6, 4)[far], hue(LOG, PLANK, .35))
        for x in (-L / 4, L / 4): m.box(x, -.2, s * 4.56, .28, 1.55, .26, LOGD)
    for z in (-2.4, 0, 2.4): m.box(0, -1.15, z, L, .6, .42, LOGD)
    m.quad((-L / 2, -.56, -4.2), (L / 2, -.56, -4.2), (L / 2, -.56, 4.2), (-L / 2, -.56, 4.2), PLANKD, both=True)
    return m


def crib(far):      # its foot: a crib of logs filled with stones, across the stream's bank
    m = M(9); field(m, -1.1, 1.1, -4.3, 4.3, -6.5, -1.15, far, 4)
    for k in range((9, 5, 0)[far]): y = -6 + k * (4.8 / max(1, (9, 5, 1)[far])); [m.rod((s * 1.2, y, -4.6), (s * 1.2, y, 4.6), .16, .16, 6, LOGD) for s in (-1, 1)]; [m.rod((-1.5, y + .27, z), (1.5, y + .27, z), .16, .16, 6, LOG) for z in (-4.3, 4.3)]
    return m


def lookout(far):      # a fire lookout on four braced legs, a glazed cabin with a walk round it, a flagstaff
    m = M(11); H, n = 19., (8, 6, 4)[far]; b, t = 3.3, 1.75
    P = lambda sx, sz, y: (sx * (b + (t - b) * y / H), y, sz * (b + (t - b) * y / H))
    for sx in (-1, 1):
        for sz in (-1, 1): m.rod(P(sx, sz, -1.5), P(sx, sz, H), .26, .2, n, LOG)
    lv = [0, 4.8, 9.6, 14.4, H]
    for y0, y1 in zip(lv, lv[1:]):
        for (a, c) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.rod(P(*a, y1), P(*c, y1), .13, .13, 5, LOGD); m.rod(P(*a, y0), P(*c, y1), .10, .10, 5, LOG); m.rod(P(*c, y0), P(*a, y1), .10, .10, 5, LOG)
    for k in range((40, 14, 0)[far]): u = k / (40, 14, 1)[far]; m.box(0, u * H, 2.9 - 1.2 * u, 1.0, .08, .3, PLANK)
    m.box(0, H, 0, 6.2, .22, 6.2, PLANKD); [rail(m, -3.05, 3.05, H + .2, z, far) for z in (-3.05, 3.05)]
    for x in (-3.05, 3.05): [m.box(x, H + .2 + q, 0, .1, .1, 6.1, LOGD) for q in (.12, .9)]
    m.box(0, H + .2, 0, 4.2, 1.0, 4.2, '#8a3a2a'); m.box(0, H + 1.2, 0, 4.0, 1.35, 4.0, '#2c3a40', gloss=.8)
    for s in (-1, 1): [m.box(x, H + 1.2, s * 2.03, .1, 1.35, .08, CREAM) for x in np.linspace(-2, 2, 6)]; [m.box(s * 2.03, H + 1.2, z, .08, 1.35, .1, CREAM) for z in np.linspace(-2, 2, 6)]
    y = H + 2.5; q = [(-2.9, y, -2.9), (2.9, y, -2.9), (2.9, y, 2.9), (-2.9, y, 2.9)]
    for i in range(4): slope(m, q[i], q[(i + 1) % 4], (.01, y + 1.7, 0), (-.01, y + 1.7, 0), RED, REDD, far, 5)
    m.quad(*q, PLANKD, both=True); m.rod((0, y + 1.6, 0), (0, y + 5.4, 0), .05, .03, 5, CREAM); return m


def deck(far):      # a timber platform over the drop, its front rail toward +z (the lake), benches; along x
    m = M(13); W, D = 16., 6.; n = (40, 10, 1)[far]
    for k in range(n): m.box(-W / 2 + (k + .5) * W / n, 0, 0, W / n * (.93 if far == 0 else 1), .1, D, hue(PLANK, PLANKD, R01(k) * .7))
    m.box(0, -.4, D / 2, W, .4, .2, LOGD); rail(m, -W / 2, W / 2, .1, D / 2 - .1, far, 1.05); m.box(0, 1.12, D / 2 - .1, W, .1, .24, LOG)
    for s in (-1, 1): [m.box(s * (W / 2 - .1), .1 + q, .6, .1, .1, D - 1.2, LOGD) for q in (.2, .6, 1.0)]
    for x in np.linspace(-W / 2 + .3, W / 2 - .3, 6): [m.rod((x, -5, z), (x, 0, z), .16, .15, 6, LOGD) for z in (-D / 2 + .6, D / 2 - .4)]
    for x in (-4.6, 4.6): m.box(x, .1, -.4, 2.6, .42, .14, LOGD); m.box(x, .5, -.4, 2.8, .1, .55, LOG)
    return m


def charred(seed):      # trunks the fire felled, lying across one another, black, grey where the bark has gone
    def f(far):
        m = M(seed); r = np.random.default_rng(seed); n = (9, 6, 4)[far]
        for k in range(5):
            L, a, x, z, d = r.uniform(5, 10), r.uniform(-.7, .7) + (k % 2) * .5, r.uniform(-1.5, 1.5), r.uniform(-1.6, 1.6), r.uniform(.15, .25); c, s = math.cos(a) * L / 2, math.sin(a) * L / 2; y = .16 + .22 * (k % 3); col = ('#1d1a19', '#2a2523', '#5e5852')[k % 3]; m.rod((x - c, y, z - s), (x + c, y + r.uniform(0, .5), z + s), d, d * .6, n, col); m.ball(x - c, y, z - s, d, '#3a332f', n, sy=1)
            for j in range(0 if far == 2 else 4): t = r.uniform(-.3, .8); px, pz = x + c * t, z + s * t; m.rod((px, y + .1, pz), (px + r.uniform(-.3, .3), y + r.uniform(.4, .8), pz + r.uniform(-.4, .4)), .035, .012, 4, col)
        return m
    return f


def beaver(far):      # a beavers' lodge: a dome of peeled sticks in the water
    m = M(17); r = np.random.default_rng(17); m.ball(0, -.6, 0, 2.7, '#5b4a3a', (14, 9, 6)[far], sy=.72)
    for k in range((150, 50, 0)[far]):
        a, u = r.uniform(0, 6.283), r.uniform(.1, 1.0); R = 2.75 * u; y = -.6 + 2.0 * math.sqrt(max(0, 1 - u * u * .96)); t = a + r.uniform(-1.3, 1.3); l = r.uniform(.6, 1.3); p = np.array((R * math.cos(a), y, R * math.sin(a))); d = np.array((math.cos(t) * l, -.25 * l * u, math.sin(t) * l)); m.rod(p - d * .5, p + d * .5, .05, .035, 4, ('#b39a78', '#8a745a', '#6a5644')[k % 3])
    return m


def erratic(big):      # what the ice carried here: a long angular block bedded deep in the turf, split along its layers, with its splinters
    def f(far):
        m = M(23 + big)
        if big: G.broken(m, (0, .75, 0), (2.9, 1.75, 1.9), 51, far, '#8f8c85'); G.broken(m, (1.5, 1.35, .2), (1.7, 1.15, 1.5), 57, far, '#9a978f'); G.broken(m, (-3.3, .1, .7), (.95, .55, .7), 53, far, '#86837c'); G.broken(m, (3.6, .05, -.6), (.7, .5, .6), 54, far, '#8c8982')
        else: G.broken(m, (0, .35, 0), (1.35, .85, 1.0), 61, far, '#918e86'); G.broken(m, (1.5, .1, .4), (.55, .4, .45), 63, far, '#87847d')
        return m.shade(1.0, .74)
    return f


KIT = {'ic_lodge': lodge, 'ic_station': station, 'ic_cabin': G.cottage(RED, REDD, CREAM), 'ic_boathouse': G.boathouse, 'ic_jetty': G.jetty, 'ic_canoe': LC.canoe(True), 'ic_picnic': G.picnic, 'ic_camp': G.camp, 'ic_panel': G.panel, 'ic_jackleg': G.jackleg, 'ic_bridge': bridge, 'ic_crib': crib, 'ic_lookout': lookout, 'ic_deck': deck,
       'ic_charred': charred(5), 'ic_charredb': charred(8), 'ic_beaver': beaver, 'ic_wornrocka': erratic(0), 'ic_wornrockb': erratic(1)}
def train():      # the old steam train, from Silverton's kit, in a small file of its own
    import json
    p = os.path.join(ROOT, 'models/silverton/outback.json'); d = json.load(open(p)); d['assets'] = {k.replace('sv_', 'ic_'): v for k, v in d['assets'].items() if k.split('-')[0] in ('sv_loco', 'sv_rods', 'sv_tender', 'sv_coach')}; d['note'] = 'The steam train of Lake Louise: engine, tender, carriage (tools/icefields/kit.py, after tools/silverton/kit.py)'
    q = os.path.join(ROOT, 'models/icefields/train.json'); json.dump(d, open(q, 'w'), ensure_ascii=False, separators=(',', ':')); print('train.json', os.path.getsize(q) // 1024, 'kB')


if __name__ == '__main__': train(); LC.write('icefields/park.json', KIT, 'Icefields Parkway: the lodge on Bow Lake, station, bridge, fire lookout, viewing deck — tools/icefields/kit.py')
