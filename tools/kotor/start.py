"""Inside the walls (km 0–0.45) and the gardens above the town (to km 3.2)."""
import math
from . import way as W
GATE = 424


def wall(sd, legs, off=10.4):
    """The town wall from the gate's tower outwards: 12 m lengths, towers where it turns, over the lie of the land; legs: [(metres, turn in degrees after it), …]"""
    out = []; x, y = W.xy(GATE, sd * off); a = math.radians(W.head(GATE) + sd * 90); out_deg = W.head(GATE)
    for L, turn in legs:
        n = round(L / 12)
        for i in range(n): px, py = x + math.sin(a) * (12 * i + 6), y + math.cos(a) * (12 * i + 6); face = math.degrees(a) - sd * 90; la, lo = W.ll(px, py); out.append({'asset': 'ko_zid', 'lat': la, 'lon': lo, 'rot': round(-(face + 180) + 180, 1), 'pinned': True, 'overRoad': True, 'clearM': 7, 'keep': True})
        x, y = x + math.sin(a) * 12 * n, y + math.cos(a) * 12 * n; la, lo = W.ll(x, y); out.append({'asset': 'ko_kula_tower', 'lat': la, 'lon': lo, 'rot': round(-math.degrees(a), 1), 'pinned': True, 'overRoad': True, 'clearM': 8, 'keep': True}); a += math.radians(turn * sd)
    return out


def apply(S, api):
    put = api['put']; P = S['place']; T = S['oldTown']
    S['weather']['labels'].update(clear='A June morning')
    S['description'] = 'Out of a walled town by its gate at first light, while the last lanterns of Boat Night burn on the water. The old carriage road folds itself twenty-five times into a bare limestone mountainside, and the bay below opens four times, larger each time, until a white ship is a speck between the mountains. Over the rim to the stone fields of the plateau and down to Njeguši, where hams hang in the smoke of beechwood under Lovćen.'
    # the lane: people in it stand where tables stood, so tables only where nobody cheers; lamps on; its last houses run up to the gate
    T['stretches'][0].update(fromM=2, toM=414, walkM=2.7); T['stretches'][0].pop('slabs', None); T['busy'] = [[0, 232]]; T['lit'] = .42; T['dressed'] = True; T['without'] = ['vespa']; T['strings'] = [[40, 400, 19]]; T['thinShadow'] = True
    for q in S['paving']:
        if q['toM'] == 430: q.update(toM=430, reachM=5)
    S['raceDay']['crowd'][0].update(fromM=0, toM=222); S['raceDay']['barriers'][0] = {'fromM': 0, 'toM': 226}
    cut = []      # (stone from wall to wall inside the walls, asphalt from the gate on)
    for z in S['road']['zones']:
        if z['toM'] <= 430: continue
        cut.append({**z, 'fromM': max(430, z['fromM'])})
    S['road']['zones'] = [{'fromM': 0, 'toM': 430, 'surface': 'cobble', 'tone': 1.0, 'warm': .1, 'centre': 0}] + cut
    P[:] = [q for q in P if not (300 < q.get('atM', -1) < 470)]
    P += [put('ko_vrata', GATE, 'right', 0, overRoad=True, keep=True, clearM=16, facing='along', rot=180)] + wall(1, [(48, -55), (48, 0)]) + wall(-1, [(48, -50), (60, 0)])
    P += [put('ko_macke', 446, 'left', 6.6, keep=True, overRoad=True, clearM=5, rot=-14)]
    S['streetPeople'] = {'oldTown': True, 'seed': 4, 'look': {'shorts': .2, 'jackets': .4}, 'zones': [{'fromM': 236, 'toM': 398, 'per100': 9}]}
    # the gardens: walls with flowers over them, olive terraces, a vine arbour, cypresses by the bends
    P += [put('ko_ograda', m, sd, 7.4, keep=True, clearM=3) for m, sd in ((1010, 'right'), (1016, 'right'), (1690, 'left'), (1696, 'left'), (1702, 'left'), (2705, 'right'), (2711, 'right'))]
    P += [put('ko_masline', m, sd, 9, keep=True, clearM=8) for m, sd in ((940, 'left'), (1225, 'right'), (1980, 'right'), (1993, 'right'))] + [put('ko_pergola', m, sd, 10, keep=True, clearM=5) for m, sd in ((1840, 'left'), (1846, 'left'), (2440, 'right'), (2446, 'right'))]
    P += [put('ko_izvor', 1562, 'right', 7.6, keep=True, clearM=5)]
    C = ('cipresso0', 'cipresso1'); O = ('olivo0', 'olivo1'); row = lambda a, b, lat, sd, sp, e, k=1.05, g=.12: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': [sd], 'species': list(sp), 'scale': k, 'gap': g}
    S['homes']['lit'] = .4; S['homes']['yardWalls'] = 0
    P += [put('ko_kosnice', 3640, 'right', 9, keep=True, clearM=5)]
    S['treeRows'] = (S.get('treeRows') or []) + [row(560, 760, 12, 'right', O, 13), row(880, 930, 9.5, 'right', C, 9, 1.15), row(1560, 1900, 11, 'right', O, 14), row(1740, 1830, 9.5, 'left', C, 11, 1.2), row(2720, 2920, 12, 'right', O, 13), row(3110, 3240, 9.5, 'left', C, 12, 1.2)]
