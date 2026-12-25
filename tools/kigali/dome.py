"""The Convention Centre, twice its size on a level terrace of its own (tools/kigali/ground.py), its rings of light (scene "ringLights"), and the start and the finish under it: flags, flower beds, palms, the grandstands."""
import math
from .city import DOME
from .kit import HD, prof
from .road import edge, kerb

Y = 1499.0


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']['items']; name = {1: 'right', -1: 'left'}; x, z = (float(v) for v in M.xy(*DOME))
    T.append({'asset': 'kg_dome', 'atM': 14996, 'side': 'right', 'lat': 167, 'r': .1, 'foot': False, 'keep': True, 'xz': [round(x, 2), round(z, 2)], 'y': Y, 'yaw': 20.0})
    S['ringLights'] = [{'at': list(DOME), 'y': Y + 12.6, 'profile': [[round(prof(j / 20) + .2, 2), round(HD * j / 20, 2)] for j in range(20)], 'rings': 26, 'bandM': 1.0, 'k': .9, 'colors': ['#0a8fe8', '#ffd21a', '#1fae5c', '#0a8fe8', '#7a5cff'], 'show': [[0, 1], [500, 1], [900, 0], [13980, 0], [14350, .55], [14800, 1], [15700, 1]]}]
    # the floor round it: lamps in rings, beds of flowers, palms, the wide stair towards the finish
    def ring(asset, r, n, a0=0., turn=0., **o):
        for i in range(n):
            a = a0 + i / n * 6.2832; px, pz = x + r * math.cos(a), z + r * math.sin(a)
            if abs(M.find(px, pz)[1]) < 15: continue
            T.append({'asset': asset, 'atM': 14996, 'side': 'right', 'lat': 167, 'r': .1, 'foot': False, 'xz': [round(px, 2), round(pz, 2)], 'y': Y, 'yaw': round(90 - math.degrees(a) + turn, 1), 'keep': True, **o})
    ring('kg_lampk', 97, 22, .1, 180); ring('kg_bed', 99.5, 16, .25, 180); ring('kg_cones', 95, 12, .45, 180)
    d = min(((float(math.dist(M.at(s), (x, z))), s) for s in range(15000, int(END), 5))); s0 = d[1]; a = math.atan2(float(M.at(s0)[1]) - z, float(M.at(s0)[0]) - x); r0 = 98.5; px, pz = x + r0 * math.cos(a), z + r0 * math.sin(a); T.append({'asset': 'kg_porte', 'atM': s0, 'side': 'right', 'lat': 60, 'r': .1, 'foot': False, 'keep': True, 'xz': [round(px, 2), round(pz, 2)], 'y': Y - 2.6, 'yaw': round(-90 - math.degrees(a), 1)})
    # the forecourt between the terrace and the last straight: arcs round the dome, hedge, lamps, flower beds, palms, benches; a way left open to the stair
    way_ = a
    def arc(r, step, assets, off=0., tree=None, turn=0.):
        n = int(6.2832 * r / step)
        for i in range(n):
            t = off + i / n * 6.2832; px, pz = x + r * math.cos(t), z + r * math.sin(t); s_, l_ = M.find(px, pz)
            if not (14985 < s_ < 15470 and l_ > 16) or abs((t - way_ + math.pi) % (2 * math.pi) - math.pi) * r < 9: continue
            if tree and i % tree[1] == 0: S['treeRows'].append({'fromM': round(s_, 1), 'toM': round(s_ + .5, 1), 'lateralM': round(l_, 1), 'everyM': 5, 'species': [tree[0]], 'sides': 'right', 'gap': 0, 'scale': round(R.uniform(.62, .74), 2)}); continue
            T.append({'asset': assets[i % len(assets)], 'atM': round(s_, 1), 'side': 'right', 'lat': round(l_, 1), 'r': .1, 'xz': [round(px, 2), round(pz, 2)], 'yaw': round(90 - math.degrees(t) + turn, 1), 'keep': True})
    arc(108, 4.05, ['kg_hedge']); arc(114, 11, ['kg_lampk', 'kg_bed', 'kg_bed']); arc(123, 9, ['kg_bed', 'kg_bench', 'kg_bed'], .02, ('palma0', 4)); arc(133, 12, ['kg_lampk', 'kg_cones', 'kg_table0', 'kg_cones'], .05, turn=180); arc(143, 9.5, ['kg_bed', 'kg_bench', 'kg_table1', 'kg_bed'], .01, ('palma1', 5), 180); arc(154, 13, ['kg_lampk', 'kg_cones', 'kg_bed'], .03, turn=180); arc(165, 10, ['kg_bed', 'kg_bed', 'kg_bench', 'kg_ikawa'], .02, ('palma0', 5), 180); arc(177, 11, ['kg_lampk', 'kg_table0', 'kg_bed', 'kg_table1'], .04, turn=180); arc(189, 10, ['kg_bed', 'kg_cones', 'kg_bed', 'kg_soko2'], .01, ('gualanday0', 5), 180); arc(202, 12, ['kg_lampk', 'kg_bed', 'kg_table0'], .03, turn=180); arc(216, 11, ['kg_bed', 'kg_cones', 'kg_bench'], .02, ('palma1', 4), 180)
    # the start and the last straight
    it = lambda q, s, sd, lat, **o: T.append({'asset': q, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    for s in (15395, 15409, 15423, 15437, 15451): it('kg_stand', s, -1, 13.6, keep=True)
    for i, s in enumerate(range(15150, int(END) - 16, 13)):
        for sd in (1, -1):
            if sd < 0 and 15385 < s < 15462: continue
            it(f'kg_mast{(i + (sd > 0)) % 3}', s, sd, edge(s, sd) - .8)
    for i in range(6): it('kg_flag', 15316 + i * 6, 1, 17.5 + .4 * i, keep=True)
    for i, s in enumerate(range(24, 176, 13)):
        for sd in (1, -1): it(f'kg_mast{(i + (sd > 0)) % 3}', s, sd, edge(s, sd) - .8)
    for s in (40, 78, 116, 154): it('kg_bed', s, 1, 15); it('kg_bed', s + 14, -1, 15)
    for a_, b_, sd in ((8, 178, 1), (8, 178, -1), (15020, 15380, 1), (15150, 15380, -1), (15470, int(END) - 10, -1), (15390, int(END) - 10, 1)): S['treeRows'].append({'fromM': a_, 'toM': b_, 'lateralM': 13.4, 'everyM': 17, 'species': ['palma0', 'palma1'], 'sides': name[sd], 'gap': .04, 'scale': .8})
