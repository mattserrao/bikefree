"""The land's side, chapter by chapter from km 8.8: tea-tree and the gorge, the river, the climb through the scrub, dairy farms behind cypress windbreaks, the open headland, the town."""
import re
CYP, TEA, GUM, PINE = ('mulga0', 'mulga1'), ('snowgum0', 'snowgum1'), ('redgum0', 'redgum1'), ('norfolk0', 'norfolk1')

TRACKS = [(3640, 26), (5670, 30), (9420, 30), (10250, 42), (12000, 24), (13920, 36), (14590, 36), (15200, 30), (16350, 28)]


def apply(S, api):
    W, put, row = api['way'], api['put'], api['row']; END, FIN = api['END'], api['FIN']; P = S['place']
    # a white fence for 9 km was most of what there was: only the farms keep it
    farm = [(1900, 3800), (13560, 15080)]; S['place'] = P = [p for p in P if not (p['asset'] == 'au_fence' and not any(a <= p['atM'] <= b for a, b in farm)) and p['asset'] not in ('au_hay',)]
    S['place'] = P = [p for p in P if not (p['asset'] == 'au_cows' and p['atM'] > 9000)]
    V = S['vegetation']; V['forestDensity'] = .26; V['zones']['town'] = {'norfolk': .5, 'redgum': .5}; V['zones']['bands'] = [{'maxM': 30, 'mix': {'redgum': .55, 'mulga': .1, 'snowgum': .35}}, {'maxM': 9999, 'mix': {'redgum': .4, 'mulga': .3, 'snowgum': .3}}]
    S['treeTileM'] = 640      # (planted rows drawn in larger pieces: a third of the draws)
    # nothing tall between the road and the sea, km 4.4 to 17.3
    S['viewLanes'] = [dict(lat=W.at(m, -r)[0], lon=W.at(m, -r)[1], widthM=w) for m in range(4500, 17300, 150) for r, w in ((95, 88), (245, 105), (420, 115), (620, 120))] + [dict(lat=W.at(m, -r)[0], lon=W.at(m, -r)[1], widthM=125) for m in (12300, 12450, 12600, 12750, 12900, 13050, 13200, 13350) for r in (800, 980)] + [{'fromM': 4500, 'toM': 17250, 'widthM': 20}]
    ring = lambda a, b, l0, l1, sp, gap, s=1.0, side=1: {'ring': [list(W.at(m, side * l)) for m, l in ((a, l0), (b, l0), (b, l1), (a, l1))], 'species': list(sp), 'spacingM': gap, 'edgeM': .5, 'scale': s}
    bank = lambda a, b, l, sp, gap, s=1.0, side=1, deep=3: along(a, b, l, 'right' if side > 0 else 'left', sp, gap, s, rows=deep, rowM=gap * .9, gap=.18)
    along = lambda a, b, l, sd, sp, e, s=1.0, **o: {**row(a, b, l, sd, sp, e, scale=s), **o}
    S['treeRows'] = [r for r in S['treeRows']] + [
        # the river flats: paperbark and tea-tree along the marsh, gums where the hill begins; the scrub on the dunes' foot
        *[bank(a, b, 12, TEA, 4.4, .8, deep=2) for a, b in ((1760, 1930), (2140, 2260), (2560, 2760), (3180, 3330), (3860, 4010))], *[bank(a, b, 15, GUM, 14, .9, deep=2) for a, b in ((2330, 2450), (2900, 3080), (4120, 4330))], *[bank(a, b, 11, TEA, 4, .7, -1, 2) for a, b in ((1980, 2090), (2460, 2540), (3400, 3560), (4060, 4180))],
        *[bank(a, b, 12, TEA, 4.4, .6, deep=2) for a, b in ((4700, 4800), (5020, 5100), (5480, 5570), (7060, 7140), (7900, 7980))],
        # Loch Ard: banks of tea-tree with openings, two gums at the turning
        *[bank(a, b, 12, TEA, 4.2, .85) for a, b in ((8860, 9060), (9180, 9330), (9470, 9520), (9930, 10130), (10330, 10520))], *[bank(a, b, 10.5, TEA, 4, .5, -1, 1) for a, b in ((9000, 9040), (9420, 9450), (9900, 9925))], ring(10180, 10290, 40, 62, GUM, 13, .9),
        # the river: gums over the water, tea-tree on both banks
        *[bank(a, b, 15, GUM, 11, .95, deep=2) for a, b in ((10620, 10820), (11080, 11300))], *[bank(a, b, 11, TEA, 4.2, .8, deep=2) for a, b in ((10640, 10840), (11010, 11180), (11420, 11640))], *[bank(a, b, 10.5, TEA, 4, .45, -1, 1) for a, b in ((10700, 10740), (11240, 11290), (11560, 11590))],
        # Rutledge Hill: the scrub close on the land's side all the way up, low and broken on the sea's
        *[bank(a, b, 10, TEA, 3.9, 1.0) for a, b in ((12080, 12330), (12380, 12640), (12700, 12960), (13010, 13260), (13310, 13470))], *[bank(a, b, 10, TEA, 3.8, .5, -1, 1) for a, b in ((12160, 12185), (12420, 12450), (12610, 12640), (12890, 12915), (13120, 13150))],
        # the dairy farms: cypress windbreaks, along the road and away from it
        along(13580, 13760, 15, 'right', CYP, 7, 1.15), ring(13772, 13782, 15, 150, CYP, 7, 1.15), ring(14010, 14020, 24, 170, CYP, 7, 1.1), along(14230, 14420, 14, 'right', CYP, 7, 1.15), ring(14425, 14435, 14, 150, CYP, 7, 1.1), ring(14700, 14710, 18, 190, CYP, 7, 1.15), along(14905, 15060, 15, 'right', CYP, 7, 1.1),
        # the headland: single cypresses bent over, low scrub
        *[ring(a, a + 9, l, l + 9, CYP, 8, .8) for a, l in ((15330, 14), (15710, 18), (16300, 24), (16420, 16), (16700, 13))], *[bank(a, b, 12, TEA, 4.4, .55, deep=2) for a, b in ((15220, 15290), (15480, 15590), (16130, 16290), (16540, 16620), (16830, 16940))],
        along(17020, 17400, 11, 'right', PINE, 27, .8)]
    H = lambda asset, m, sd, off, turn=0, **o: dict(asset=asset, atM=m, side=sd, offM=off, turn=turn, **o)
    S['homes'] = {'set': 'victoria', 'map': True, 'seed': 875,
                  'place': [H('vi_weatherboard', 9400, 'right', 24, 8), H('vi_federation', 13880, 'right', 26), H('vi_dairy', 13935, 'right', 34, 90), H('fm_silo', 13915, 'right', 40), H('fm_mulino', 13960, 'right', 24), H('vi_brickveneer', 14560, 'right', 24, -6), H('vi_dairy', 14605, 'right', 32, 90), H('fm_silo', 14630, 'right', 34), H('fm_trattore', 14585, 'right', 17, 40),
                            H('vi_dairy', 3620, 'right', 22, 90), H('fm_mulino', 3660, 'right', 20), H('vi_weatherboard', 4560, 'right', 22, 4), H('vi_aframe', 12000, 'right', 20), H('vi_weatherboard', 16330, 'right', 22, 5), H('fm_mulino', 16370, 'right', 26)],
                  'fields': [{'fromM': 14040, 'toM': 14220, 'side': 'right', 'offM': [16, 70], 'asset': ['fm_rotoballe']}, {'fromM': 14740, 'toM': 14890, 'side': 'right', 'offM': [16, 70], 'asset': ['fm_rotoballe']}, {'fromM': 13600, 'toM': 13900, 'side': 'left', 'offM': [22, 80], 'asset': ['fm_rotoballe']}]}
    P += [put('au_cows', m, sd, l, clearM=6) for m, sd, l in ((13830, 'left', 24), (14300, 'left', 34), (14480, 'right', 26), (14800, 'left', 26), (15010, 'left', 40), (9560, 'right', 30))]
    P += [put('au_roo', 16240, 'left', 26, clearM=5), put('au_roo', 9130, 'left', 24, clearM=5), put('au_kar', 9385, 'right', 19, rot=20, clearM=2), put('au_ute', 13905, 'right', 20, rot=60, clearM=2), put('au_ute', 14620, 'right', 19, rot=-40, clearM=2)]
    S['place'] = [p for p in P if not (p['asset'] in ('au_kar', 'au_karb', 'au_van', 'au_ute') and p['side'] == 'left' and 6300 < p.get('atM', 0) < 9000)]      # (no parked cars before the stacks)
    S['raceDay']['tentSide'] = 'right'      # (the climb's tents stood before the stacks)
    S['place'] = [p for p in S['place'] if not (p['asset'] == 'au_fence' and any(abs(p['atM'] - m) < 6 for m, _ in TRACKS))]      # (open where a track goes through)
    # gravel tracks across the road: to the look-outs' car parks, the farms, the gorge
    S['paving'] = S['paving'] + [{'fromM': m - 2.4, 'toM': m + 2.4, 'reachM': r, 'color': '#b39a74', 'pattern': 'plain', 'cellM': 1.2} for m, r in TRACKS]
    # barriers only where the road stands over a drop
    S['mountainRoad']['guardwalls'] = [{'fromM': 5700, 'toM': 9000, 'style': 'wbeam', 'dropM': 7, 'openAtBuildingsM': 12}, {'fromM': 10880, 'toM': 11060, 'style': 'wbeam', 'dropM': 2.6, 'openAtBuildingsM': 12}]
