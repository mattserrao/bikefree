"""Something beside the road where nothing was: farms and lit shelters by the fjord, boats laid up for the winter, steel fences that hold the snow under the black walls, snow lanterns at the gates; and what stood in the air or in a bank goes."""

GONE = {'no_snowbergb': (1070, 1810, 3130, 4450, 4460, 4630, 4810, 5000, 5160, 5830, 6150, 6510), 'no_snowis': (5070, 5480, 6140, 6680, 7830, 14400, 15160, 15420, 15640), 'no_snowberg': (15010,)}
HOUSES = ((545, 'left', 'lf_hus'), (2625, 'right', 'lf_hus'), (2835, 'left', 'lf_hus'), (3455, 'right', 'lf_naust'), (4765, 'left', 'lf_rorbu'), (8655, 'left', 'lf_hus'), (8745, 'left', 'lf_naust'), (10035, 'right', 'lf_hus'), (11005, 'right', 'lf_rorbu'), (11310, 'right', 'lf_hus'), (11352, 'right', 'lf_naust'), (13552, 'left', 'lf_rorbu'), (14652, 'right', 'lf_hus'), (14702, 'left', 'lf_naust'), (17802, 'left', 'lf_hus'), (17855, 'right', 'lf_naust'), (19448, 'right', 'lf_hus'), (24552, 'left', 'lf_hus'))
FENCES = ((4470, 'left', 15), (4560, 'left', 15), (4960, 'left', 15), (5870, 'left', 16), (6030, 'left', 15), (7560, 'left', 15), (8900, 'left', 15), (9030, 'left', 15), (10820, 'right', 15), (10935, 'right', 15), (11120, 'right', 15), (13430, 'right', 16), (14790, 'right', 15), (14945, 'right', 15), (15225, 'right', 14.5), (15320, 'right', 14.5), (15470, 'right', 14.5), (15590, 'right', 15), (15765, 'right', 14.5), (15860, 'right', 14.5), (15935, 'right', 15), (17672, 'right', 15), (18730, 'right', 15), (19030, 'right', 14.5), (19125, 'right', 14.5), (19270, 'right', 14.5), (24260, 'right', 15), (24440, 'right', 15))
SHELTERS = ((2955, 'right'), (4615, 'right'), (7470, 'right'), (9870, 'right'), (13320, 'left'), (15040, 'right'), (18905, 'right'), (22730, 'right'))
BOATS = ((720, 'left'), (3340, 'left'), (4880, 'left'), (8690, 'right'), (10600, 'right'), (13470, 'left'), (18840, 'right'), (19610, 'right'), (21700, 'right'))


def apply(S, api):
    P, put = S['place'], api['put']
    P[:] = [p for p in P if not any(abs((p.get('atM') or -99) - m) < 16 for m in GONE.get(p['asset'], ()))]
    for p in P:
        if p['asset'] in ('no_snowberg', 'no_snowbergb'): p['asset'] = 'lo_berg' if p['asset'] == 'no_snowberg' else 'lo_bergb'      # (their black facets read as wedges by moonlight)
    S['homes']['place'] = [{'asset': a, 'atM': m, 'side': sd, 'offM': 14 if a == 'lf_hus' else 12} for m, sd, a in HOUSES]
    P += [put('lo_fence', m, sd, q, clearM=8, keep=True) for m, sd, q in FENCES]
    P += [put('lo_skur', m, sd, 7.9, clearM=3, keep=True, roadYM=-.12) for m, sd in SHELTERS]
    P += [put('lo_baat', m, sd, 12.5, rot=r, clearM=3) for (m, sd), r in zip(BOATS, (8, -14, 10, -6, 12, -10, 6, 14, -8))]
    # the plain stretches: racks for the cod, birches in the lee, a fence or two more
    P += [put('no_snowhjell', m, sd, q, clearM=12, rot=r, keep=True) for m, sd, q, r in ((1900, 'left', 25, 0), (6790, 'right', 24, 0), (8160, 'left', 26, 6))]
    P += [put('no_snowbjork', m, sd, q, rot=r, unlessBuilt=6) for m, sd, q, r in ((3300, 'left', 14, 0), (4320, 'left', 15, 40), (4385, 'left', 17, 200), (6330, 'left', 14, 0), (12330, 'right', 15, 20), (12480, 'right', 17, 190), (13060, 'right', 15, 60), (13215, 'right', 17, 0), (23800, 'right', 15, 30))]
    P += [put('lo_fence', m, sd, 15, clearM=8, keep=True) for m, sd in ((12660, 'right'), (12790, 'right'), (6440, 'left'), (23905, 'right'))]
    P += [put('lo_varsel', m, sd, 5.6, keep=True, roadYM=-.1) for m, sd in ((15705, 'right'), (15705, 'left'))]
    # snow lanterns: at the shelters, by the start, over the bridge head at Hamnøy, along the way into Reine
    LAMPS = [(m + d, sd, 6.9) for m, sd in SHELTERS for d in (-3.4, 3.4)] + [(m + d, sd, 7.6) for m, sd, a in HOUSES if a == 'lf_hus' for d in (-1.6, 1.6)] + [(12991, 'left', 6.8)] + [(m, sd, 6.3) for m in range(19960, 20062, 14) for sd in ('left', 'right')] + [(m, sd, 6.3) for m in range(24150, 24500, 25) for sd in ('left', 'right')]
    P += [put('lo_lykt', m, sd, q, keep=True, roadYM=-.12, scale=1.05) for m, sd, q in LAMPS]
    S['mountainRoad']['ploughed']['skip'] += [[m - 5, m + 5, sd] for m, sd in SHELTERS] + [[m - 5, m + 5, sd] for m, sd, _ in HOUSES] + [[19952, 20062], [24140, 24500]]
