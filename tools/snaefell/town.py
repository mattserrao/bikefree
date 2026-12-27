"""Farms along the lanes, thatched cottages on the way up, and Douglas: a crescent of tall boarding houses round its bay below the finish, their windows and the promenade's lamps coming on, a lighthouse on the head, the evening boat."""
import math
from britain import walls
from . import way
from .ground import BAY


def shoreline(deg, out=0.):
    """a point on Douglas Bay's edge, seen from its middle: degrees round from the side towards the road; out: metres inland → x, z, the yaw of a front that looks at the water"""
    cx, cz = way.plan(BAY['m'], -BAY['left']); fx, fz = way.plan(BAY['m'], 0); a = math.atan2(fz - cz, fx - cx) + math.radians(deg); r = BAY['r'] + out; ux, uz = math.cos(a), math.sin(a); return cx + ux * r, cz + uz * r, math.degrees(math.atan2(ux, uz))


def apply(S, api):
    T = walls.kit(S); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); ll = lambda x, z: [round(v, 7) for v in way.latlon(x, z)]
    it('sn_thatcha', 4560, 'left', 20, rot=8, scale=1.15); it('sn_thatchb', 13985, 'left', 18, rot=-10, scale=1.15); it('sn_farma', 18330, 'left', 24, rot=6); it('sn_byre', 18358, 'left', 30, rot=60); it('sn_farmb', 18960, 'right', 24, rot=-5); it('sn_byre', 18930, 'right', 31, rot=-70); it('sn_farmc', 19560, 'left', 26, rot=4); it('sn_thatchb', 19586, 'left', 30, rot=-30); it('sn_thatcha', 17700, 'right', 17, rot=-6, scale=1.1); it('sn_byre', 19300, 'right', 34)
    it('br_phone', 18372, 'right', 5.4); it('br_postbox', 19532, 'right', 5.2)
    # the edge of Douglas: short rows and villas behind garden walls, lamps on both sides; the bay itself is kept for the finish
    H = [(21190, 'right', 'sn_farmb'), (21240, 'left', 'sn_row1'), (21262, 'right', 'sn_row2'), (21318, 'right', 'sn_farmc'), (21330, 'left', 'sn_row2'), (21400, 'right', 'sn_row1'), (21420, 'left', 'sn_farma'), (21466, 'left', 'sn_farmc'), (21470, 'right', 'sn_farma'), (21530, 'right', 'sn_row2'), (21530, 'left', 'sn_row1'), (21596, 'left', 'sn_farmb'), (21640, 'left', 'sn_row2'), (21702, 'left', 'sn_farmc'), (21752, 'left', 'sn_row1'), (21600, 'right', 'sn_farmb'), (21660, 'right', 'sn_row1'), (21735, 'right', 'sn_farmc'), (21795, 'right', 'sn_row2'), (21850, 'left', 'sn_row1'), (21870, 'right', 'sn_farma'), (21930, 'left', 'sn_farmb')]
    H += [(m, 'right', f'sn_row{1 + k % 2}') for k, m in enumerate(range(22010, 22450, 58))] + [(m, 'left', f'sn_row{1 + k % 2}') for k, m in enumerate(range(22040, 22420, 116))]
    for m, sd, a in H: it(a, m, sd, 30 if m > 22000 else 21 if 'row' in a else 19)
    for a, b, sd in ((21140, 21790, 'left'), (21140, 21960, 'right'), (21820, 21960, 'left')): walls.beside(T, way, a, b, sd, 6.0, walls.GRIT, ruin=False, gates=[q for q in range(a + 40, b - 20, 90)])
    L = [(m, ('left', 'right')[k % 2]) for k, m in enumerate(range(21130, 22000, 34))]; [it('sn_lamp', m, sd, 5.1) for m, sd in L]; S['lampPools'] = {'points': [[*way.at(m, -4.4 if sd == 'left' else 4.4), 7.5, .8] for m, sd in L], 'fromM': 20700, 'color': '#ffcf88', 'k': 1}
    for i, d in enumerate(range(-84, 58, 4)):
        x, z, y = shoreline(d, 46); T.append({'asset': f'sn_front{1 + (i * 2) % 3}', 'll': ll(x, z), 'yaw': round(y, 1), 'scale': 1.25, 'foot': False})
    # the streets behind it, climbing to the road: rows round the slope, none nearer to the road than its own trees and gardens
    for k, out in enumerate((112, 160, 210, 264, 320, 378, 438, 500)):
        for i, d in enumerate(range(-75, 60, 3)):
            if (i * 7 + k * 3) % 13 == 0: continue
            x, z, y = shoreline(d + (k % 2) * 1.4, out); r, m, sd, _ = way.near(x, z)
            if r > 74: T.append({'asset': f'sn_row{1 + (i + k) % 2}', 'll': ll(x, z), 'yaw': round(y + 180 * (k % 2), 1), 'scale': 1.15, 'foot': False})
    lamps = [ll(*shoreline(d / 2, 14)[:2]) for d in range(-180, 130, 3)]
    S['coastLights'] = {'fromM': 20300, 'fullM': 21900, 'points': [[*p, 6] for p in lamps], 'colors': ['#ffd98a', '#fff0c8', '#ffc46a', '#ffe6b0'], 'sizeM': 9, 'k': 1.15}
    x, z, y = shoreline(98, 40); T.append({'asset': 'sn_lighthouse', 'll': ll(x, z), 'yaw': round(y, 1), 'scale': 1.7, 'foot': False})
    cx, cz = way.plan(BAY['m'], -BAY['left']); a = shoreline(70, -300); b = shoreline(20, -520)
    S['rideBoats'] = {'list': [{'asset': 'sn_ferry', 'path': [[20000, *ll(cx + 1500, cz + 1900)], [22000, *ll(cx + 260, cz + 420)], [22600, *ll(cx + 60, cz + 120)]], 'scale': 1.25, 'wakeM': 260, 'wakeWideM': 26}], 'y': 0, 'foam': '#ffffff'}
