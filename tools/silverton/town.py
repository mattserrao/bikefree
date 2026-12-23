"""Broken Hill's main street and Silverton: low stone and iron, verandas over the footpath, the hotel and the church at the road. (owner's audit: a terrace of a city stood on both sides, blocks of flats behind it)"""
SIL = 25300


def apply(S, api):
    put, R = api['put'], api['R']; P = S['place']
    S['frontRow'] = {'sets': []}      # (no city terraces: what the outback's own houses do not fit goes to the building kit, one floor high)
    gone = ('au_spoil', 'au_headframe', 'au_pub', 'au_hotel', 'au_church', 'au_ironhouse'); P[:] = [p for p in P if p['asset'] not in gone and not (p['asset'] == 'au_ruin' and p.get('atM') == SIL + 330)]
    # Argent Street: shops wall to wall for four hundred metres, a two-storey pub at each end of them
    for sd in ('left', 'right'):
        m, k = 24, 0 if sd == 'left' else 1
        while m < 560:
            pub = (sd, k) in (('left', 5), ('right', 13), ('right', 28)); w = 21 if pub else (13, 11, 10.5)[k % 3]
            gap = 15 if (k % 9) == 6 else 0      # (a side street, or a yard)
            m += gap
            if m < 180 and m + w > 116: m = 180      # (the corner by the town hall)
            P.append(put('au_pub' if pub else f'sv_shop{k % 3}', round(m + w / 2, 1), sd, 17.4 if pub else 16.6, clearM=15, roadYM=.08)); m += w + (.6 if pub else .06); k += 1
    P += [put('au_headframe', 705, 'right', 44, clearM=24, scale=1.25), put('au_headframe', 1010, 'left', 118, clearM=22, scale=1.1, rot=200), put('au_spoil', 1130, 'left', 190, clearM=70, scale=1.25, rot=8), put('au_spoil', 900, 'left', 236, clearM=60, scale=1.05, rot=-20)]
    for m, sd, l in ((676, 'right', 22), (668, 'right', 23.5), (1000, 'left', 60)): P.append(put('sv_orecart', m, sd, l, clearM=2))
    # Silverton: the hotel, the church on its rise, stone cottages, and the car somebody painted
    P += [put('au_hotel', SIL + 196, 'left', 19.5, clearM=17), put('sv_artcar', SIL + 178, 'left', 10.4, rot=58, clearM=2.5), put('au_church', SIL - 84, 'left', 27, clearM=14), put('au_ruin', SIL + 372, 'left', 24, clearM=9), put('au_ironhouse', SIL + 330, 'right', 24, clearM=9), put('sv_letterbox', SIL + 420, 'right', 6.6, rot=20)]
    for m, sd in ((SIL + 214, 'left'), (SIL + 206, 'left')): P.append(put('au_bench', m, sd, 11.2))
    O = ['ob_stone', 'ob_iron', 'ob_miner']; H = S['homes'] = {'set': 'outback', 'map': True, 'seed': 998}
    H['villages'] = [{'fromM': 575, 'toM': 3120, 'setbackM': 14, 'houses': O, 'centre': ['ob_pub', 'ob_pub'], 'sheds': .7}, {'fromM': SIL - 330, 'toM': SIL + 330, 'setbackM': 13, 'houses': ['ob_stone', 'ob_stone', 'ob_iron'], 'sheds': .5}]
    S['paving'] = [{'fromM': 0, 'toM': 160, 'reachM': 8, 'color': '#b89a80', 'pattern': 'slab'}, {'fromM': SIL + 120, 'toM': SIL + 260, 'reachM': 9, 'color': '#b87448', 'pattern': 'plain'}]
    C = S['raceDay']['crowd']
    for c in C:
        if c.get('name') == 'Silverton': c.update(fromM=SIL + 120, toM=SIL + 250)
    S['treeRows'] = [api['row'](590, 3200, 9.6, 'both', ('redgum1', 'mulga0', 'redgum1'), 34, scale=.75), api['row'](SIL - 320, SIL + 420, 10.5, 'both', ('redgum1', 'mulga0'), 58, scale=.85), *S['treeRows'][1:]]
