"""What was wrong and goes: loose crags, kerb blocks in the lane, buried decks and lodge, map houses that looked like Alpine barns; boards that face the rider, verges without a hard gravel edge."""
WIDE = {(3963, 'right'), (9168, 'right'), (12760, 'right')}      # (paved on to the houses)
APRONS = [(3963, 4101, 'right'), (3962, 4076, 'left'), (3192, 3252, 'left'), (7040, 7076, 'right'), (9132, 9162, 'left'), (9168, 9240, 'right'), (12336, 12360, 'left'), (12760, 12814, 'right'), (12804, 12840, 'left'), (14032, 14166, 'both'), (86, 114, 'left'), (86, 98, 'right'), (146, 170, 'right')]


def apply(S, api):
    P = S['place']; gone = ('wu_block', 'wu_shimen', 'wu_shimenb', 'wu_deck', 'wu_bencht', 'wu_portal', 'wu_shrine', 'wu_memo', 'wu_tea', 'wu_truck', 'wu_scooters', 'wu_coach', 'wu_station', 'wu_lodge', 'wu_cafe', 'wu_mast', 'wu_stone', 'wu_kar', 'wu_karb', 'wu_taxi')
    P[:] = [p for p in P if p['asset'] not in gone]
    for b in S['boards']: b['front'] = True
    S['treelineM'] = 2985; S.pop('hairpinWalls', None); S['braidSheet'] = False; S['braids'] = []      # (an empty list: the wood keeps clear of the placed houses and the views although the map has no house left)
    S['weather'].update(labels={'clear': 'Late sun over a sea of cloud', 'clouds': 'Mist on the ridge', 'rain': 'Afternoon rain'}, mist={'fromM': -1500, 'rampM': 900, 'toM': 5200, 'fadeM': 1900, 'amount': .52, 'closeM': 160, 'grey': .25})
    S['places'].update(none=[[24.1628, 121.3070, 12000]], lanes=False)      # (none of the map's plain blocks: every house here is one of the route's own)
    # old concrete between the road and what stands beside it, slab by slab; nothing grows through it
    put = api['put']; S['paving'] = []
    for a, b, sd in APRONS:
        n = max(1, round((b - a) / 6)); S['paving'].append({'fromM': a, 'toM': b, 'reachM': 14.5 if (a, sd) in WIDE else 9.4, 'color': '#8f8c82', 'pattern': 'gravel', 'mesh': False, 'town': False})
        for s in ('left', 'right') if sd == 'both' else (sd,): P += [put('wl_apron', round(a + (i + .5) * (b - a) / n, 1), s, 6.35, lean=True, roadYM=.0, clearM=0, overRoad=True, unlessBuilt=0, keep=True) for i in range(n)]
        if (a, sd) in WIDE: P += [put('wl_apronw', round(a + (i + .5) * (b - a) / n, 1), sd, 11.0, lean=True, roadYM=-.31, clearM=0, overRoad=True, unlessBuilt=0, keep=True) for i in range(n)]
    S['paving'] += [{'fromM': a, 'toM': b, 'reachM': 21, 'color': '#8f8c82', 'pattern': 'gravel', 'mesh': False, 'town': False} for a, b in ((30, 58), (9191, 9219), (12776, 12804))]
    la, lo = api['W'].at(4031, -11); S['pavedTown'] = [{'lat': la, 'lon': lo, 'r': 4}]      # (and no plots with pale joints in the grass round every stop)
    S['mountainRoad']['culverts'] = None; S['mountainRoad'].pop('culverts'); S['mountainRoad']['waterfalls'] = []      # (their brick heads lay loose in the verge)
    from .land import CUTS
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': 'right' if s > 0 else 'left', 'footM': 7.4, 'maxM': h, 'backM': 8, 'bedM': .62, 'jointM': 4.6, 'deepM': .55, 'color': '#4a4c4e', 'color2': '#6c6d6a', 'wet': .35 if b < 6000 else .1, 'seed': i} for i, (a, b, s, h) in enumerate(CUTS) if h > 4]      # (the lower cuts have a wall of stone: forest.py)
