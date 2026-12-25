"""The great square, at the foot of the tower (the owner, 25 Dec 2026: "larger and closer"; in life it lies 300 m east): kitchens in rows with their smoke, juice carts, lantern sellers, drummers, storytellers, cafés with terraces on the right hand; and the moment its lamps come on (scene lampRise)."""
import math
import numpy as np
from . import SQ0, SQ1, TOWER

SCALE = 1.4      # the tower, against life
AXIS = 226.      # the way the finish looks: from the end of the lap to the tower, compass degrees


def apply(S, api):
    M, END, put, R = api['M'], api['END'], api['put'], api['R']; T = np.array(M.xy(*TOWER)); y0 = float(M.y(0)) - .2; E = np.array(M.at(0)); ax = (T - E) / np.hypot(*(T - E)); sx = np.array([-ax[1], ax[0]]); half = 6.4 * SCALE
    yaw = -math.degrees(math.atan2(ax[0], -ax[1])) + 180      # (its front, the side without the hall, to the finish)
    c_, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); inmodel = lambda p: ((p - T)[0] * c_ - (p - T)[1] * s_, (p - T)[0] * s_ + (p - T)[1] * c_)
    def clear(p, pad): x, z = (q / SCALE for q in inmodel(p)); return not (abs(x) < 6.4 + pad / SCALE and abs(z) < 6.4 + pad / SCALE or -65 - pad / SCALE < x < -3 + pad / SCALE and 1 - pad / SCALE < z < 51 + pad / SCALE)
    near = lambda p: put.road(np.array(p)); to = lambda p, q: math.degrees(math.atan2(-(q - p)[0], -(q - p)[1]))
    G = [('mk_food0', 4.6), ('mk_food1', 4.6), ('mk_food2', 4.6)]; SMALL = [('mk_juice', 2.2), ('mk_lampsell', 2.8), ('mk_band', 2.9), ('mk_rugs', 3.0), ('mk_olives', 2.2), ('mk_tale', 3.8), ('mk_brass', 2.0), ('mk_water', 1.4), ('mk_tagines', 2.0), ('mk_basketsell', 2.2), ('mk_tumble', 1.4), ('mk_mint', 1.6), ('mk_flowers', 2.8)]
    lamps, smoke, n = [], [], 0
    # rows of kitchens across the way from the finish to the tower, an aisle left open in the middle for the eye
    for j, d in enumerate((26, 37, 48, 59, 70, 81)):
        for i in range(-8, 9):
            l = i * 9.4 + (4.7 if i >= 0 else 4.7); p = E + ax * d + sx * l
            if abs(l) < 6 or near(p) < 17 or not clear(p, 8): continue
            if (i + j) % 3 != 2 and put.at(G[(i * 2 + j) % 3][0], p, to(p, E + ax * (d - 30) + sx * l * .8), 4.6): (i + j) % 2 == 0 and smoke.append(p)
            else: a, r = SMALL[n % len(SMALL)]; put.at(a, p, to(p, E + ax * 10), r) and [n := n + 1]
    # nearer the road, on both hands, the small trades: along the whole square
    for sd, l0, step in ((-1, 14.6, 8.2), (1, 15.0, 8.6), (1, 22.5, 9.4)):
        for m in [*np.arange(SQ0 + 14, END, step), *np.arange(4, SQ1 - 4, step)]:
            p = np.array(M.off(m, sd * l0)); a, r = SMALL[n % len(SMALL)]
            if near(p) < l0 - 1 or not clear(p, 5): continue
            if sd > 0 and l0 > 20 and n % 3 == 0: a, r = 'mk_food1', 4.6
            if put.at(a, p, to(p, np.array(M.at(m))), r): n += 1
    for m in [*np.arange(SQ0 + 10, END, 24), *np.arange(12, SQ1, 24)]: put('mk_lamp', m, 11.6, .4); put('mk_lamp', m + 12, -11.6, .4)
    for m in (10130, 10190, 10250, 10310, 30, 90, 150, 210): put('mk_flag', m, 12.4, .4); put('mk_flag', m + 10, -12.4, .4)
    put('mk_caleche', 196, -13.4, 3, rot=90); put('mk_caleche', 204, -13.4, 3, rot=90); put('mk_caleche', 212, -13.4, 3, rot=90)
    # the tower, and the lamps in the order in which the rider meets them
    S['lampRise'] = {'wakeAt': .55, 'seenToM': 6000, 'flood': [{'kit': 'models/marrakech/street.json', 'asset': 'mk_tower', 'at': list(TOWER), 'y': round(y0 - .1, 2), 'yaw': round(yaw % 360, 1), 'scale': SCALE, 'highM': 80, 'fromM': 9730, 'fullM': 9860, 'k': 2.1, 'rest': .14}]}
    for d in np.arange(20, 96, 7.6):
        for l in np.arange(-76, 77, 7.6):
            p = E + ax * d + sx * (l + 3.8 * (int(d / 7.6) % 2))
            if near(p) > 12.5 and clear(p, 2): m, q = M.find(*p)[:2]; m = float(m); lamps.append(((m if m > 5000 else m + END), p, 4.4 + 1.5 * math.sin(l * .5 + d)))
    for sd in (-1, 1):
        for m in np.arange(SQ0 + 6, END + SQ1 - 20, 6.5): p = np.array(M.off(m % END, sd * 12.2)); near(p) > 11 and lamps.append((m, p, 5.4))
    for m in np.arange(SQ0 + 8, END + SQ1 - 10, 7): p = np.array(M.off(m % END, 27.5)); near(p) > 20 and lamps.append((m, p, 4.6))
    lamps.sort(key=lambda q: q[0] + 14 * math.sin(q[1][0])); S['lampRise']['lamps'] = {'fromM': SQ0 - 4, 'fullM': END - 40, 'sizeM': .42, 'k': 1.1, 'colors': ['#ffc97a', '#ffb658', '#ffdca0', '#ffc97a', '#ff9f5a'], 'points': [[*M.ll(*p)[:2], round(h, 1)] for _, p, h in lamps]}
    mid = E + ax * 45; S['lampRise']['pool'] = {'at': list(M.ll(*mid)[:2]), 'r': 100, 'k': .5}
    S['cityBlocks'].setdefault('lightSpots', []); spots = S['cityBlocks']['lightSpots']
    for d in np.arange(22, 100, 16):
        for l in np.arange(-64, 65, 16): p = E + ax * d + sx * l; near(p) > 12 and clear(p, 0) and spots.append({'lat': M.ll(*p)[0], 'lon': M.ll(*p)[1], 'r': 22, 'p': .28, 'color': '#ffc58a'})
    api['smoke'] = [(p, M.find(*p)[:2]) for p in smoke]; api['E'], api['ax'], api['sx'], api['T'] = E, ax, sx, T
    print('square:', len(lamps), 'lamps,', {k: v for k, v in put.n.items() if k.startswith(('mk_food', 'mk_juice', 'mk_tale'))})
    # people in the aisles
    P = S['roadsidePeople']; look = {'kids': .1}
    for d, c in ((14, 30), (31, 26), (42, 26), (53, 22), (64, 18), (75, 14)): la, lo = M.ll(*(E + ax * d))[:2]; P.append({'at': [la, lo], 'atM': 0, 'yM': round(y0, 2), 'faceDeg': 46, 'lat': [-3, 4], 'alongM': 46, 'count': c, 'pose': 'mixed', 'face': 'around', 'cap': 220, 'note': 'the square'})
    # finish: the lap's end, and the race's last crossing 100 m on, each with the camera back across the road, over the kitchens to the tower
    F = {'coastM': 34, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': 226, 'pushM': -30, 'liftM': 9, 'pitchDeg': 9, 'arcM': 8, 'arcUpM': 4, 'holdS': 5}
    e = np.array(M.at(100)); b = math.degrees(math.atan2((T - e)[0], -(T - e)[1])) % 360; S['finishView'] = {**F, 'lap': {'coastM': 40, 'bearingDeg': round(b, 1), 'pushM': -30, 'liftM': 9, 'pitchDeg': 9}}
