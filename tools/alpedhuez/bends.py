"""The 21 bends: a pale coped wall under every leg, a platform swung out at every bend with its number three metres high, one large thing at each that no other has, and a crowd that comes and goes: a few, many, nobody, a wall of people."""
import math
from . import plan, way
from .base import adder, kit, people, slope
from .plan import AT, OUTER, WIDE
facing = lambda m: -(way.head(m) + 180)      # its front down the road, at whoever comes up


def apply(S, api):
    it = adder(S); T = kit(S); A, B = plan.CLIMB; R = S['raceDay']
    wall = {'color': '#b3ab9b', 'cope': '#dcd5c6', 'offM': 4.9, 'parapetM': .72, 'leanM': .2, 'verge': '#6d6a4c', 'vergeLowM': .12, 'maxM': 11, 'pierM': 15, 'minDropM': 1.0, 'coursesM': .7}; bays = [[m, sd, h, round(o - 4.9 - .3, 1)] for m, sd, h, o in plan.BAYS]
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **wall, 'bays': [b for b in bays if b[1] == sd], 'gaps': plan.hill(sd, A, B) + [[123420, 123462], [117282, 117448], [121972, 122238], [122492, 122608]]} for sd in ('left', 'right')]
    S['mountainRoad']['guardwalls'] = [q for q in S['mountainRoad']['guardwalls'] if q['toM'] < 111300]; S['hairpinWalls'] = {**S['hairpinWalls'], 'skip': [[A, B]]}
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [6.5, 26], 'terraces': [[a, b] for a, b in plan.legs(A, B)]}
    def put(n, a, along, lat, rot=0, **o):
        m = AT[n] + along; lat = min(lat, max(7.2, WIDE[n][0] - 1.6)); la, lo = way.at(m, plan.sign(OUTER[n]) * lat); T.append({'asset': a, 'atM': round(m, 1), 'll': [la, lo], 'yaw': round(facing(AT[n] - 26) + rot, 1), **o})
    def folk(n, along, lat, k, pose='cheer', face='road'): people(S, (AT[n] + along, OUTER[n], [lat, lat + 2.6], 5, k, pose, face))
    for n, (_, al, sd, l, p) in plan.STONES.items(): e = way.at(AT[n] - 34, 1.2); T.append({'asset': f'ah_nr{n:02d}', 'atM': AT[n] + al, 'll': list(p), 'yaw': round(-math.degrees(math.atan2((e[1] - p[1]) * way.KX, (e[0] - p[0]) * way.K)), 1)})      # (each turned to the rider who comes up)
    m = AT[21] - 62; T.append({'asset': 'ah_arche', 'atM': m, 'll': list(way.at(m)), 'yaw': round(facing(m), 1), 'y': round(way.h(m) - .1, 2), 'foot': False})
    # one thing for each
    put(20, 'sv_trog', 9, 9); folk(20, 9, 8.5, 5, 'talk', 'around')
    [put(19, f'rc_band{k}', e, l, r) for k, e, l, r in ((5, 13, 10.4, 0), (0, 5, 10.5, 10), (1, 7, 9.4, -5), (3, 9, 10.6, 5), (4, 11, 9.4, -12))]
    put(18, 'sv_wasserrad', 10, 10.5); put(17, 'ah_ruches', 10, 10); put(16, 'ah_chapelle', 12, 12.5); put(15, 'ah_grimpeurs', 11, 11.5); put(14, 'ah_tour', 11, 11.5); put(13, 'ah_charrette', 9, 10, 25)
    put(12, 'ah_paella', 9, 11); folk(12, 3, 11, 8, 'talk', 'around'); put(11, 'ah_velo', 11, 11.6, 20); put(10, 'ah_drapeau3', 10, 12); put(10, 'ah_drap3', 3, 13); put(9, 'ah_drap0', 9, 11); put(8, 'ah_cloche', 10, 12); folk(8, 0, 12, 7)
    put(6, 'sv_brunnen', 9, 11); put(6, 'sv_kuebel' if False else 'tw_tub', 5, 10); [put(5, 'sv_liege', 5 + 1.9 * i, 11 + (i % 2), 190 + 8 * i) for i in range(5)]; put(5, 'ah_dormeur', 1, 14)
    [put(4, 'rc_table', e, l, r) for e, l, r in ((6, 9.4, 10), (10, 10.6, -8))]; put(4, 'rc_flag2', 13, 11); put(3, 'ah_table', 9, 11); put(3, 'sv_fernrohr', 6, 11.6, 180); put(2, 'hayrack', 9, 10.6); put(1, 'ah_drapeau0', 10, 14)
    for b in S['boards']:      # the small signs stand across the road from the number stones, before the bend
        if b['kind'] == 'bend': b.update(side='left' if (plan.STONES[b['number']][2] == 'right') != (b['number'] == 3) else 'right', postBehind=True, lateralM=5.6)
    # the crowd: how thick at each bend, and how it thins out between them
    MOOD = {21: (1.25, 3), 20: (.45, 2), 19: (.5, 2), 18: (0, 0), 17: (.3, 1), 16: (1.0, 3), 15: (.35, 2), 14: (0, 0), 13: (.4, 2), 12: (1.2, 3), 11: (.6, 2), 10: (1.1, 3), 9: (0, 0), 8: (1.2, 3), 6: (.9, 3), 5: (.4, 2), 4: (1.1, 3), 3: (.5, 2), 2: (0, 0), 1: (1.3, 3)}; R['noCrowd'] = list(R.get('noCrowd', []))
    for n, (per, rows) in MOOD.items():
        m = AT[n]; R['noCrowd'].append({'fromM': m + min(0, plan.STONES[n][1]) - (32 if n in (21, 10, 3) else 15), 'toM': m + 12})
        if per: slope(S, n, m - 52, m + 56, per, rows, barrier=False, cheer=.75 if per > .9 else .5, name=f'Bend {n}'); per > .9 and (slope(S, n, m - 104, m - 54, .5, 2, barrier=False), slope(S, n, m + 58, m + 98, .4, 2, barrier=False))
    for a, b, e in ((114260, 114700, 44), (117900, 120480, 95), (120500, 121200, 24), (122300, 124800, 110)): R['paint'] += [{'fromM': m, 'toM': m + 4, 'perKm': 8} for m in range(a, b, e)]      # (one word at a time, never one over another)
    R['paintWords'] = ['ALLEZ', 'HOP HOP', 'COURAGE', '21', 'VIVE LE VÉLO', 'ALLEZ JULES', 'PLUS HAUT', 'ALLEZ LÉA']; R['paintMany'] = True
    # from the plain, from bend 7 and from the balcony the walls are what one looks at: between those legs no tree stands
    S.setdefault('viewLanes', []).extend([{'fromM': 116050, 'toM': 121000, 'widthM': 60}, {'fromM': 115000, 'toM': 116040, 'widthM': 24}, {'fromM': 112130, 'toM': 112760, 'widthM': 14}])
    # a handful of people on their own between the bends
    for m, k, pose in ((114720, 4, 'talk'), (115560, 3, 'cheer'), (116330, 5, 'cheer'), (117330, 4, 'talk'), (117930, 4, 'cheer'), (118880, 5, 'cheer'), (119450, 3, 'cheer'), (120000, 5, 'cheer'), (122220, 4, 'cheer'), (123050, 5, 'cheer'), (123900, 4, 'cheer'), (124350, 5, 'cheer')): people(S, (m, way.uphill(m), [5.8, 7.6], 7, k, pose, 'road'))
    why = 'a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from the road, from the side and from above: no gap, nothing through the road)'
    S['qcAccept'] = S.get('qcAccept', []) + [{'check': c, 'fromM': A - 60, 'toM': B + 60, 'why': why} for c in ('mesh-coarse', 'verge-step', 'road-floating')]
