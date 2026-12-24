"""[shimanami treatment, 24 Dec 2026] The white castle (owner, 24 Dec: "About 1.5 times life size"): the keep, four turrets, the gate house and a rampart of fitted stone round an island that comes up to the road, the moat between; seen down the last three kilometres of street, then across the water at the finish."""
import math
import numpy as np
from shimanami import CASTLE, QUAY, frame, lap, yaw

KEEP, YARD = (28290, 166), 7.0      # (the keep stands on a second terrace of stone, so many metres over the island)


def apply(S, api):
    M = lap(); P, d, r = frame(); C = CASTLE; items = S['street']['items']
    def put(asset, a, v, look, y=0, k=1): x, z = P(a, v); items.append({'asset': asset, 'atM': 28240, 'side': 'right', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': yaw(look), 'y': y, 'scale': k, 'foot': False})
    A, B, F, K = C['a'], C['b'], C['front'], C['back']; gate = 28190
    # the rampart: front, both ends, the back (what looks out: away from the island)
    n = 0
    for v, look, u0, u1 in ((F, -r, A, B), (K, r, A, B)):
        for u in np.arange(u0 + 5, u1, 10):
            if v == F and abs(u - gate) < 6: continue
            put('jokaku' if n % 2 else 'jokaku1', u, v, look); n += 1
    for u, look in ((A, -d), (B, d)):
        for v in np.arange(F + 5, K, 10): put('jokaku' if n % 2 else 'jokaku1', u, v, look); n += 1
    # corners: the model's faces look −z and +x
    for u, v, look in ((A, F, -d), (B, F, -r), (B, K, d), (A, K, r)): put('sumi', u, v, look)
    for u, v, look in ((A + 8.5, F + 8, -r), (B - 8.5, F + 8, -r), (B - 8.5, K - 8, r), (A + 8.5, K - 8, r)): put('yagura', u, v, look, 7.7)
    put('tenshu', *KEEP, -r * .94 - d * .34, 7.2 + YARD); put('honmaru', *KEEP, -r, 7.2); put('yaguramon', gate, F + 4.4, -r, 4.9)
    x0 = F - C['moat'] - 1.4
    # the bridge starts on the promenade and climbs to the gate: its own +z points at the castle
    put('hashi', gate, x0, -r)
    # the moat's outer bank, along the promenade and round both ends as far as one sees
    lo, hi = A - C['moat'], B + C['moat']; e = F - C['moat']
    for u in np.arange(lo + 4, hi + 30, 8):
        if abs(u - gate) < 5: continue
        put('ishigaki', u, e, r, .24)
    for v in np.arange(e + 4, 150, 8): put('ishigaki', lo, v, d, .24)
    # the harbour basin's quay
    for s in np.arange(QUAY[0] + 4, QUAY[1], 8): x, z = M.off(s, -16.8); items.append({'asset': 'ishigaki', 'atM': float(s), 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': yaw(-M.right(s)), 'y': round(float(M.y(s)) - 1.66, 2), 'foot': False})
    S['place'] = [q for q in S['place'] if q['asset'] not in ('jp_shiro', 'jp_yagura', 'jp_shiromon')]
    la, lo_ = M.ll(*P(*KEEP)); S['sights'] = [{'name': 'Kurushima-Kaikyō Bridge', 'lat': 34.12, 'lon': 132.99, 'heightM': 180, 'wideM': 4000, 'minDeg': 4}, {'name': 'Imabari Castle', 'lat': la, 'lon': lo_, 'heightM': 48, 'wideM': 30, 'minDeg': 1.5}]
    # still water: the moat, the basin, the town's rivers
    S['stillWater'] = [{'lat': q[0], 'lon': q[1], 'r': R_} for q, R_ in ((M.ll(*P(28285, 170)), 420), (M.spot(26095, -150), 260), (M.spot(27300, -420), 420), (M.spot(25600, -420), 420))]
    # cherries: both sides at the gate of the town, along the quay, the last straight's left; inside the rampart, over its wall; none where the castle is seen
    row = lambda a, b, l, sd, e=9, sp=('sakura0', 'sakura1'), **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, 'sides': sd, **o}; PINE = ('kuromatsu0', 'kuromatsu1')
    S['treeRows'] = [q for q in S['treeRows'] if q['toM'] < 24000] + [row(24950, 25136, 8, 'left', 10.5), row(24950, 25136, 8, 'right', 10.5), row(24470, 24600, 9, 'left', 3, ('madake0', 'madake1')), row(24470, 24600, 12.5, 'left', 3.4, ('madake1', 'madake0')), row(12380, 12810, 8.6, 'right', 15, PINE), row(13180, 13268, 9, 'right', 13, PINE), row(23900, 24200, 6.9, 'left', 2.8, ('madake0', 'madake1')), row(23900, 24200, 6.9, 'right', 2.8, ('madake1', 'madake0')), row(23905, 24195, 9.8, 'left', 3.2, ('madake1', 'madake0')), row(23905, 24195, 9.8, 'right', 3.2, ('madake0', 'madake1')), row(27700, 27880, 56, 'right', 12), row(27704, 27960, 92, 'right', 13, PINE), row(27710, 27960, 128, 'right', 14), row(27992, 28062, 44, 'left', 11, PINE), row(27996, 28060, 58, 'left', 12), row(25166, 25230, 27, 'left', 10), row(25166, 25230, 27, 'right', 10), row(23900, 24200, 8.2, 'left', 2.6, ('madake1', 'madake0')), row(23900, 24200, 8.2, 'right', 2.6, ('madake0', 'madake1')), row(26925, 27130, 34, 'left', 15), row(26925, 27130, 33, 'right', 16), row(27066, 27130, 24, 'left', 14), row(23640, 23860, 12.5, 'right', 13, ('konara0', 'yamazakura0')), row(23650, 23860, 12.5, 'left', 14, ('yamazakura0', 'konara0')), row(5890, 6060, 8, 'left', 11), row(QUAY[0] + 6, QUAY[1] - 4, 10.2, 'left', 10), row(27712, 28026, 8.4, 'left', 10.5), row(28066, 28388, 8.4, 'left', 10.5),
                                                                               row(28132, 28386, 98, 'right', 11), row(28150, 28380, 112, 'right', 13, PINE + ('sakura0',)), row(28140, 28386, 236, 'right', 12), row(26968, 27036, 11.5, 'left', 17), row(27108, 27130, 12, 'left', 12), row(26922, 26966, 11.5, 'right', 18), row(27074, 27128, 12, 'right', 17)]
    S['terrainBuild'].pop('moats', None); S['places']['none'] = [[*M.ll(*P(28285, 170)), 215]]
    fv = S['finishView']; k = P(*KEEP); f = M.at(28388); b = k - f; S['finishView'] = {**fv, 'bearingDeg': round(math.degrees(math.atan2(b[0], -b[1])) % 360), 'liftM': 7, 'pitchDeg': 5, 'pushM': 4, 'wideDeg': -13}
    S['raceDay']['flammeRouge'] = False      # (its red arch stood across the old street)
    S['pavedTown'] = [{'lat': q[0], 'lon': q[1], 'r': R_} for q, R_ in ((M.spot(25800), 640), (M.spot(26800), 640), (M.spot(27440), 250), (M.spot(27700, -330), 332))]
    for b in S['boards']: b['front'] = True      # (they showed the coming rider their plain backs)
    S['noGantryM'] = [26780, {'start': 26130}]      # (their arches stood before the castle at the street's end)
