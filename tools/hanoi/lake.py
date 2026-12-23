"""[hanoi treatment, 23 Dec 2026] Hanoi: the shores and the sights, larger and closer than they are (owner, 23 Dec): Turtle Tower and the red bridge from the start, Trấn Quốc on its island by km 3 and lit across the water for the whole
shore, the flag tower brought to Phan Đình Phùng's side by the north gate. Hundreds of paper lanterns afloat along the shore (effects/water-lanterns.js)."""
from hanoi import GUOM, TRUC, TAY


def apply(S, api):
    from lap_streets import Lap
    M = Lap('hanoi'); T = S['street']; items, fences, every = T['items'], T['fences'], T['every']; END = api['END']; name = {1: 'right', -1: 'left'}
    def stand(asset, s, right, y=None, turn=0, **o):      # by metre and metres right, its front to the road (turn: degrees more)
        import math; x, z = M.at(s); u = M.dir(s); sd = 1 if right > 0 else -1; items.append({'asset': asset, 'atM': s, 'side': name[sd], 'lat': abs(right), 'r': .5, 'rot': turn, 'foot': False, **({'y': y} if y is not None else {}), **o})
    # ---- the old things of the place list go; their better selves stand here
    S['place'][:] = []; S['kits'] = []
    stand('thaprua', 145, -118, GUOM, scale=1.9); stand('thehuc', 96, -46, GUOM - .6, turn=90, face='along'); stand('ngocson', 96, -78, GUOM); stand('rua', 150, -44, GUOM, turn=40, scale=1.3)
    stand('tranquoc', 3070, -92, TAY, scale=1.25); stand('bacmon', 17120, 22, turn=32); stand('cotco', 17197, 32, turn=22); stand('dongxuan', 983, 12.2)
    S['viewLanes'] = [{'fromM': 17085, 'toM': 17236, 'widthM': 58}, {'fromM': 960, 'toM': 1006, 'widthM': 60}, {'fromM': 6, 'toM': 246, 'widthM': 34}, {'fromM': 2640, 'toM': 3320, 'widthM': 30}, {'fromM': 12090, 'toM': 15770, 'widthM': 12}]      # (no wild tree before a sight)
    # ---- railings where the water is, trees' room left between them
    rail = lambda a, b, sd: fences.append({'fromM': a, 'toM': b, 'side': name[sd], 'asset': 'lancan', 'back': .15})
    for a, b, sd in ((6, 246, -1), (2100, 2556, 1), (2570, 3436, 1), (2640, 3300, -1), (12090, 15772, -1)): rail(a, b, sd)
    # ---- boats, and cafés that look at the water
    for i, (s, l) in enumerate(((2700, -44), (2724, -52), (2752, -47), (2790, -60), (2840, -50), (2900, -70), (2460, 40), (2700, 44), (2760, 52), (2830, 46), (3300, -58), (13050, -36), (13075, -44), (13110, -39), (14620, -40), (14650, -52), (15420, -38), (15450, -47))): stand('thiennga', s, l, (TAY if l < 0 else TRUC) - .1, turn=i * 47, scale=1.25)
    for i, (s, l) in enumerate(((60, -58), (232, -60), (12420, -30), (12470, -46), (12900, -34), (13500, -40), (13900, -30), (13960, -52), (14300, -38), (15000, -34), (15060, -55), (15600, -36))): stand('thuyen', s, l, (GUOM if s < 300 else TAY) - .1, turn=i * 61 + 20, scale=1.3)
    for a, b, sd, l, e in ((12120, 15820, 1, 5.5, 46), (2600, 3000, 1, 7.4, 30), (2660, 3290, -1, 13.5, 32)): every.append({'fromM': a, 'toM': b, 'asset': 'caphe', 'side': name[sd], 'lat': l, 'everyM': e, 'r': 1.6})
    # ---- between the finish and the lake: lamps, flower stalls and tables, all turned to whoever stops there
    import math; import numpy as np
    F, V = M.at(19204), math.radians(258)
    for a, r, asset in ((-24, 30, 'denpho'), (-7, 57, 'denpho'), (24, 34, 'denpho'), (1.5, 57, 'denpho'), (-11, 57, 'hoa0'), (-3, 58, 'hoa1'), (6, 57, 'hoa2'), (-17, 44, 'caphe'), (16, 46, 'caphe'), (-15, 27, 'trada'), (18, 26, 'xehoa'), (-20, 36, 'cayhoa'), (21, 40, 'cayquat'), (-15, 56, 'cayhoa'), (11, 56, 'cayhoa')):
        p = F + np.array([math.sin(V + math.radians(a)), -math.cos(V + math.radians(a))]) * r; m, l = M.find(*p); items.append({'asset': asset, 'atM': 19204, 'side': 'right', 'lat': 9, 'r': .5, 'xz': [round(float(p[0]), 2), round(float(p[1]), 2)], 'yaw': round(-math.degrees(V + math.radians(a)) + 180, 1)})
    # ---- the set piece
    S['waterLanterns'] = {'size': .95, 'seed': 7, 'zones': [{'fromM': 40, 'toM': 240, 'side': 'left', 'lat': [30, 62], 'per100': 22, 'y': GUOM}, {'fromM': 2650, 'toM': 3300, 'side': 'left', 'lat': [30, 90], 'per100': 16, 'y': TAY}, {'fromM': 12150, 'toM': 15800, 'side': 'left', 'lat': [13, 120], 'per100': 26, 'y': TAY}, {'fromM': 13400, 'toM': 14900, 'side': 'left', 'lat': [12, 170], 'per100': 40, 'y': TAY}]}
    # ---- what the ride is said to pass
    for q in S['sights']:
        if q['name'].startswith('Trấn'): q.update(lat=M.spot(3070, -92)[0], lon=M.spot(3070, -92)[1], heightM=38, wideM=14)
        else: q.update(lat=M.spot(13800, -500)[0], lon=M.spot(13800, -500)[1], heightM=6, wideM=900)
    S['sights'] += [{'name': 'Turtle Tower', 'lat': M.spot(145, -118)[0], 'lon': M.spot(145, -118)[1], 'heightM': 14, 'wideM': 12}, {'name': 'Flag tower', 'lat': M.spot(17197, 30)[0], 'lon': M.spot(17197, 30)[1], 'heightM': 41, 'wideM': 30}]
