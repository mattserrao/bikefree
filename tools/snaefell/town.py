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
    # field walls that run back from the lanes, so that the land is parted into fields
    for m, l1, lean in ((17480, 190, 30), (17980, 210, -20), (18480, 180, 25), (18700, -200, 20), (18885, 190, -15), (19070, -180, -25), (19250, 200, 20), (19440, -190, 25), (19620, 180, -20), (19760, -200, 15), (19950, 170, 20)):
        s = 1 if l1 > 0 else -1; walls.over(T, way, [way.plan(m, s * 7), way.plan(m + lean * .5, l1 / 2), way.plan(m + lean, l1)], walls.MOSSY, seed=m, clear=5.5)
    for a, b, l in ((18480, 18870, 95), (18900, 19240, 105), (19260, 19610, 90), (18700, 19060, -100), (19080, 19430, -95), (19450, 19750, -110)): walls.over(T, way, [way.plan(q, l) for q in range(a, b, 30)], walls.MOSSY, seed=a, clear=5.5)
    # the edge of Douglas: short rows and villas behind garden walls, lamps on both sides; the bay itself is kept for the finish
    H = [(21190, 'right', 'sn_farmb'), (21240, 'left', 'sn_row1'), (21262, 'right', 'sn_row2'), (21318, 'right', 'sn_farmc'), (21330, 'left', 'sn_row2'), (21400, 'right', 'sn_row1'), (21420, 'left', 'sn_farma'), (21466, 'left', 'sn_farmc'), (21470, 'right', 'sn_farma'), (21530, 'right', 'sn_row2'), (21530, 'left', 'sn_row1'), (21596, 'left', 'sn_farmb'), (21640, 'left', 'sn_row2'), (21702, 'left', 'sn_farmc'), (21752, 'left', 'sn_row1'), (21600, 'right', 'sn_farmb'), (21660, 'right', 'sn_row1'), (21735, 'right', 'sn_farmc'), (21795, 'right', 'sn_row2'), (21850, 'left', 'sn_row1'), (21870, 'right', 'sn_farma'), (21930, 'left', 'sn_farmb')]
    H += [(m, 'right', f'sn_row{1 + k % 2}') for k, m in enumerate(range(22000, 22470, 50))] + [(m, 'left', f'sn_row{1 + k % 2}') for k, m in enumerate(range(22000, 22420, 50))]
    for m, sd, a in H: it(a, m, sd, 18.5 if m >= 22000 else 21 if 'row' in a else 19)
    for a, b, sd in ((21140, 21790, 'left'), (21140, 21970, 'right'), (21820, 21970, 'left')): walls.beside(T, way, a, b, sd, 6.0, walls.GRIT, ruin=False, gates=[q for q in range(a + 40, b - 20, 90)])
    L = [(m, ('left', 'right')[k % 2]) for k, m in enumerate(range(21130, 22400, 34))]; [it('sn_lamp', m, sd, 5.1 if m < 21990 else 8.6) for m, sd in L]; S['lampPools'] = {'points': [[*way.at(m, -4.4 if sd == 'left' else 4.4), 6.5, .42] for m, sd in L], 'fromM': 20700, 'color': '#ffcf88', 'k': 1}
    for i, d in enumerate(range(-84, 58, 4)):
        x, z, y = shoreline(d, 46); T.append({'asset': f'sn_front{1 + (i * 2) % 3}', 'll': ll(x, z), 'yaw': round(y, 1), 'scale': 1.25, 'foot': False})
    # the road runs on between its terraces to a street across, a last row looking down it
    E = way.END; (x0, z0), (x1, z1) = way.plan(E - 14, 0), way.plan(E - .5, 0); n = math.hypot(x1 - x0, z1 - z0); ux, uz = (x1 - x0) / n, (z1 - z0) / n; on = lambda d, l: (x1 + ux * d - uz * l, z1 + uz * d + ux * l)
    def front(a, d, l, fx, fz, **o): T.append({'asset': a, 'll': ll(*on(d, l)), 'yaw': round(math.degrees(math.atan2(-fx, -fz)), 1), 'foot': False, **o})
    for k, d in enumerate(range(26, 290, 50)): front(f'sn_row{1 + k % 2}', d, 18.5, uz, -ux); d > 60 and front(f'sn_row{2 - k % 2}', d, -18.5, -uz, ux)
    for l in (-100, -50, 0, 50, 100): front(f'sn_row{1 + (l // 50) % 2}', 324, l, -ux, -uz)
    for l in range(-108, 109, 24): front('sn_street', 306, l, ux, uz)
    for d in range(12, 290, 34): front('sn_lamp', d, 5.4 if d // 34 % 2 else -5.4, ux, uz)
    # the streets between it and the road: garden to garden, lamps along them, lanes straight down to the water
    def clear(x, z, r0): r, m, sd, _ = way.near(x, z); return r > r0 and not (-30 < (x - x1) * ux + (z - z1) * uz < 360 and abs((x - x1) * -uz + (z - z1) * ux) < r0)
    down = (-62, -40, -18, 4, 26, 48); glow = []
    for k, out in enumerate((106, 168, 202, 275, 309, 391, 425, 500)):
        st = math.degrees(57 / (BAY['r'] + out)); d = -76.; i = 0
        while d < 60:
            x, z, y = shoreline(d, out); i += 1
            if clear(x, z, 60) and min(abs(d - q) for q in down) * math.radians(BAY['r'] + out) > 34: T.append({'asset': f'sn_row{1 + (i + k) % 2}', 'll': ll(x, z), 'yaw': round(y + 180 * (k % 2), 1), 'scale': 1.15, 'foot': False})
            d += st
    for out in (88, 185, 292, 408):
        st = math.degrees(24 / (BAY['r'] + out)); d = -78.
        while d < 62:
            x, z, y = shoreline(d, out)
            if clear(x, z, 26): T.append({'asset': 'sn_street', 'll': ll(x, z), 'yaw': round(y, 1), 'foot': False}); glow.append(ll(x, z))
            d += st
    for d in down:
        for out in range(62, 520, 24):
            x, z, y = shoreline(d, out)
            if clear(x, z, 26) and min(abs(out - q) for q in (88, 185, 292, 408)) > 14: T.append({'asset': 'sn_street', 'll': ll(x, z), 'yaw': round(y + 90, 1), 'foot': False}); glow.append(ll(x, z))
    S['roadKit']['lie']['sn_street'] = 24
    lamps = [ll(*shoreline(d / 2, 14)[:2]) for d in range(-180, 130, 3)]
    S['coastLights'] = {'fromM': 20300, 'fullM': 21900, 'points': [[*p, 6] for p in lamps] + [[*p, 5] for p in glow[::2]], 'colors': ['#ffd98a', '#fff0c8', '#ffc46a', '#ffe6b0'], 'sizeM': 7, 'k': 1.15}
    x, z, y = shoreline(98, 40); T.append({'asset': 'sn_lighthouse', 'll': ll(x, z), 'yaw': round(y, 1), 'scale': 1.7, 'foot': False})
    cx, cz = way.plan(BAY['m'], -BAY['left']); a = shoreline(70, -300); b = shoreline(20, -520)
    S['rideBoats'] = {'list': [{'asset': 'sn_ferry', 'path': [[20000, *ll(cx + 1500, cz + 1900)], [22000, *ll(cx + 260, cz + 420)], [22600, *ll(cx + 60, cz + 120)]], 'scale': 1.25, 'wakeM': 260, 'wakeWideM': 26}], 'y': 0, 'foam': '#ffffff'}
