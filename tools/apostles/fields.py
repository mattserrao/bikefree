"""The land's side, chapter by chapter from km 8.8: tea-tree and the gorge, the river, the climb through the scrub, dairy farms behind cypress windbreaks, the open headland, the town."""
import re
CYP, TEA, GUM, PINE = ('mulga0', 'mulga1'), ('snowgum0', 'snowgum1'), ('redgum0', 'redgum1'), ('norfolk0', 'norfolk1')

TRACKS = [(3640, 20), (9400, 24), (13920, 30), (14590, 30), (16350, 24)]

def apply(S, api):
    W, put, row = api['way'], api['put'], api['row']; END, FIN = api['END'], api['FIN']; P = S['place']
    # a white fence for 9 km was most of what there was: only the farms keep it
    farm = [(3560, 3760), (13560, 15080)]; S['place'] = P = [p for p in P if not (p['asset'] == 'au_fence' and not any(a <= p['atM'] <= b for a, b in farm)) and p['asset'] not in ('au_hay',)]
    S['place'] = P = [p for p in P if not (p['asset'] == 'au_cows' and p['atM'] > 9000)]
    V = S['vegetation']; V['forestDensity'] = .26; V['zones']['town'] = {'norfolk': .5, 'redgum': .5}; V['zones']['bands'] = [{'maxM': 30, 'mix': {'redgum': .55, 'mulga': .1, 'snowgum': .35}}, {'maxM': 9999, 'mix': {'redgum': .4, 'mulga': .3, 'snowgum': .3}}]
    S['treeTileM'] = 640      # (planted rows drawn in larger pieces: a third of the draws)
    # nothing tall between the road and the sea, km 4.4 to 17.3
    S['viewLanes'] = [dict(lat=W.at(m, -r)[0], lon=W.at(m, -r)[1], widthM=w) for m in range(1000, 17300, 100) for r, w in ((60, 104), (150, 110), (260, 125))] + [dict(lat=W.at(m, r)[0], lon=W.at(m, r)[1], widthM=120) for m in range(200, 4200, 110) for r in (70, 180)] + [{'fromM': 1000, 'toM': 17250, 'widthM': 20}]
    ring = lambda a, b, l0, l1, sp, gap, s=1.0, side=1: {'ring': [list(W.at(m, side * l)) for m, l in ((a, l0), (b, l0), (b, l1), (a, l1))], 'species': list(sp), 'spacingM': gap, 'edgeM': .5, 'scale': s}
    bank = lambda a, b, l, sp, gap, s=1.0, side=1, deep=3: along(a, b, l, 'right' if side > 0 else 'left', sp, gap, s, rows=deep, rowM=gap * .9, gap=.18)
    along = lambda a, b, l, sd, sp, e, s=1.0, **o: {**row(a, b, l, sd, sp, e, scale=s), **o}
    S['treeRows'] = [r for r in S['treeRows']] + [
        # the dunes: low tea-tree bent by the wind, one tunnel of it over the road before the climb
        *[bank(a, b, 13, TEA, 4.4, .55, -1, 1) for a, b in ((1240, 1330), (1720, 1790), (2130, 2200), (2520, 2580), (2880, 2950), (3230, 3290), (3540, 3600))], *[bank(a, b, 8.2, TEA, 3.6, 1.25, sd, 2) for a, b in ((3830, 3960),) for sd in (-1, 1)],
        *[bank(a, b, 14, GUM, 14, .9, deep=2) for a, b in ((2560, 2700), (4120, 4330))],
        *[bank(a, b, 12, TEA, 4.4, .6, deep=2) for a, b in ((4700, 4800), (5020, 5100), (5480, 5570), (7060, 7140), (7900, 7980))],
        # Loch Ard: banks of tea-tree with openings, two gums at the turning
        *[bank(a, b, 13, TEA, 4.8, .55, deep=2) for a, b in ((8860, 9060), (9180, 9330), (9470, 9520), (9930, 10130), (10330, 10520))], ring(10180, 10290, 40, 62, GUM, 13, .9),
        # the river: gums over the water, tea-tree on both banks
        *[bank(a, b, 17, GUM, 13, .95, deep=2) for a, b in ((10620, 10820), (11080, 11300))], *[bank(a, b, 13, TEA, 4.8, .55, deep=2) for a, b in ((10640, 10840), (11010, 11180), (11420, 11640))],
        # Rutledge Hill: the scrub close on the land's side all the way up, low and broken on the sea's
        *[bank(a, b, 11, TEA, 3.9, .62, deep=2) for a, b in ((12080, 12200), (12330, 12470), (12600, 12720), (12900, 12980), (13160, 13260), (13400, 13470))], *[bank(a, b, 15, GUM, 13, .9, deep=1) for a, b in ((12210, 12320), (12740, 12880))],
        # the dairy farms: cypress windbreaks, along the road and away from it
        along(13580, 13760, 15, 'right', CYP, 7, 1.15), ring(13772, 13782, 15, 150, CYP, 7, 1.15), ring(14010, 14020, 24, 170, CYP, 7, 1.1), along(14230, 14420, 14, 'right', CYP, 7, 1.15), ring(14425, 14435, 14, 150, CYP, 7, 1.1), ring(14700, 14710, 18, 190, CYP, 7, 1.15), along(14905, 15060, 15, 'right', CYP, 7, 1.1),
        # the headland: single cypresses bent over, low scrub
        *[ring(a, a + 9, l, l + 9, CYP, 8, .8) for a, l in ((15330, 14), (15710, 18), (16300, 24), (16420, 16), (16700, 13))], *[bank(a, b, 12, TEA, 4.4, .55, deep=2) for a, b in ((15220, 15290), (15480, 15590), (16130, 16290), (16540, 16620), (16830, 16940))],
        along(17020, 17260, 11, 'right', PINE, 34, .62)]
    H = lambda asset, m, sd, off, turn=0, **o: dict(asset=asset, atM=m, side=sd, offM=off, turn=turn, **o)
    S['homes'] = {'set': 'victoria', 'map': True, 'seed': 875,
                  'place': [H('vi_weatherboard', 9400, 'right', 24, 8), H('vi_federation', 13880, 'right', 26), H('vi_weatherboard', 13935, 'right', 32, 6), H('fm_mulino', 13960, 'right', 24), H('vi_federation', 14560, 'right', 24, -6), H('vi_dairy', 14605, 'right', 32, 90), H('fm_silo', 14630, 'right', 34), H('fm_trattore', 14585, 'right', 17, 40),
                            H('vi_dairy', 3620, 'right', 22, 90), H('fm_mulino', 3660, 'right', 20), H('vi_weatherboard', 4560, 'right', 22, 4), H('vi_aframe', 12000, 'right', 20), H('vi_weatherboard', 16330, 'right', 22, 5), H('fm_mulino', 16370, 'right', 26)],
                  'fields': [{'fromM': 14040, 'toM': 14220, 'side': 'right', 'offM': [16, 70], 'asset': ['fm_rotoballe']}, {'fromM': 14740, 'toM': 14890, 'side': 'right', 'offM': [16, 70], 'asset': ['fm_rotoballe']}, {'fromM': 13720, 'toM': 13960, 'side': 'left', 'offM': [40, 190], 'asset': ['fm_rotoballe']}, {'fromM': 14660, 'toM': 14880, 'side': 'left', 'offM': [50, 150], 'asset': ['fm_rotoballe']}]}
    P = S['place'] = [p for p in P if p['asset'] not in ('au_cows', 'au_roo')]
    P += [put('au_kar', 9385, 'right', 19, rot=20, clearM=2), put('au_ute', 13905, 'right', 20, rot=60, clearM=2), put('au_ute', 14620, 'right', 19, rot=-40, clearM=2)]
    k = lambda m, sd, lat, kind, n, spread, **o: dict(atM=m, side=sd, lat=lat, kind=kind, count=n, spreadM=spread, walk=.12, **o)
    S['herdSpots'] = [k(6110, 'right', 28, 'sheep', 18, 22), k(9800, 'right', 26, ['angus', 'holstein'], 12, 18), k(1420, 'left', 14, 'kangaroo', 6, 8, scale=1.45), k(4420, 'right', 12, 'kangaroo', 7, 9, scale=1.45), k(9060, 'right', 12, 'kangaroo', 8, 9, scale=1.45), k(12200, 'left', 14, 'kangaroo', 8, 12, scale=1.45), k(16370, 'left', 14, 'kangaroo', 9, 14, scale=1.45), k(5250, 'left', 14, 'kangaroo', 8, 12, scale=1.45), k(6960, 'left', 14, 'kangaroo', 9, 13, scale=1.45), k(7760, 'left', 40, 'sheep', 16, 20), k(15560, 'left', 14, 'kangaroo', 9, 13, scale=1.45), k(16240, 'right', 12, 'kangaroo', 6, 8, scale=1.45),
                      k(13290, 'left', 34, ['holstein', 'angus'], 14, 20), k(13800, 'left', 40, 'holstein', 16, 26), k(14480, 'right', 24, 'holstein', 10, 14), k(14760, 'left', 34, ['holstein', 'charolais'], 16, 26), k(11300, 'right', 26, 'angus', 9, 13), k(10180, 'left', 60, 'sheep', 18, 22), k(9560, 'left', 50, 'sheep', 22, 26)]
    S['place'] = [p for p in P if not (p['asset'] in ('au_kar', 'au_karb', 'au_van', 'au_ute') and p['side'] == 'left' and 6300 < p.get('atM', 0) < 9000)]      # (no parked cars before the stacks)
    S['raceDay']['tentSide'] = 'right'      # (the climb's tents stood before the stacks)
    S['place'] = [p for p in S['place'] if not (p['asset'] == 'au_fence' and any(abs(p['atM'] - m) < 6 for m, _ in TRACKS))]      # (open where a track goes through)
    # no torn edges: the ground behind the crowds stays grass (their paving ended in steps)
    S['paving'] = [{**q, 'mesh': False, 'town': False} if q['fromM'] < 9000 else q for q in S['paving']]; S['place'] = [{**p, 'asset': 'ap_pub'} if p['asset'] == 'au_pub' else p for p in S['place'] if not (p['asset'] == 'au_heli' and 'atM' in p)]
    # barriers only where the road stands over a drop
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 6, 'openAtBuildingsM': 12} for a, b in ((5540, 5760), (7300, 7420), (8060, 8180), (9900, 9960), (12930, 13030), (15200, 15310), (17060, 17100))]
    # the crowd on the land's side only, where the sea is the thing to see
    D = S['raceDay']; D['crowd'] = [{**q, 'sides': 'right'} if 6000 < q['fromM'] < 17300 else q for q in D['crowd']]; D['barriers'] = [{**q, 'sides': 'right'} if 6000 < q['fromM'] < 17300 else q for q in D.get('barriers', [])]
    S['scrub'] = {**(S.get('scrub') or {}), 'perHa': 70}
    D['paint'] = [{**q, 'perKm': 11} if q['fromM'] == 6190 else q for q in D['paint']]
