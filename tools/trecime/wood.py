"""Km 2.7–5.4: the hay meadows with their huts and brown cows, the old toll house, then the steep wood: a waterfall, walls at the bends, the last trees."""
from trecime.lake import hay, people


def apply(S, api):
    put, along, R = api['put'], api['along'], api['R']; P = S['place']
    P += [put(a, m, sd, l, clearM=c, rot=r) for a, m, sd, l, c, r in (('tc_fienile', 2706, 'left', 19, 8, 15), ('tc_fienileb', 2842, 'right', 21, 7, -20), ('tc_casello', 3066, 'left', 10, 5, 0), ('tc_segnavia', 3036, 'right', 5.6, 1, 0),
        ('tc_fienile', 3182, 'right', 23, 8, 10), ('tc_fienileb', 3330, 'left', 18, 7, 25), ('it_malga', 3420, 'right', 36, 9, 0), ('tc_fienile', 3560, 'left', 20, 8, -10), ('tc_fienileb', 3730, 'right', 19, 7, 0), ('it_malga', 4150, 'left', 70, 9, 0))]
    P += [q for m, sd, l in ((2742, 'left', 15), (2790, 'right', 17), (2868, 'right', 15), (3214, 'right', 14), (3262, 'left', 16), (3470, 'right', 17), (3640, 'right', 15)) for q in hay(put, m, sd, l)]
    P += along('it_staccionata', 2690, 2990, 'right', 6.2, 6.0, R, .05, .15) + along('it_staccionata', 3110, 3440, 'left', 6.2, 6.0, R, .05, .15) + along('it_staccionata', 3500, 3860, 'right', 6.2, 6.0, R, .05, .15)
    S['life']['cows'] = []; S['life']['moments'] = [q for q in S['life']['moments'] if q['kind'] != 'cow']
    S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': w, 'walk': .1} for m, sd, l, k, n, w in ((2760, 'left', 30, 'brownSwiss', 5, 13), (2915, 'right', 22, 'brownSwiss', 7, 14), (3300, 'right', 30, 'brownSwiss', 8, 18), (3400, 'left', 26, 'horseChestnut', 3, 8), (3610, 'left', 32, 'brownSwiss', 6, 15), (3790, 'left', 17, 'goatBrown', 6, 7))]
    people(S, (3066, 'left', [5.6, 7.6], 6, 4, 'cheer', 'road', .2), (3215, 'right', [11, 13], 4, 3, 'talk', 'around', .1))
    # the steep wood
    G = S['mountainRoad']['guardwalls']; w = G[-1]; G[-1:] = [{**w, 'toM': 6335}, {**w, 'fromM': 6445}]      # (none inside the hairpin of km 6.4, where two runs of it met)
    P += [put(a, m, sd, l, clearM=c, rot=r, scale=s) for a, m, sd, l, c, r, s in (('tc_segheria', 4352, 'left', 17, 11, 0, 1.), ('tc_legna', 4322, 'left', 8.5, 4, 90, 1.), ('it_edicola', 4560, 'right', 7, 3, 0, 1.), ('tc_segnavia', 4780, 'left', 5.8, 1, 0, 1.), ('it_croce', 5064, 'right', 6.8, 2, 0, 1.2), ('it_edicola', 5330, 'left', 7.5, 3, 0, 1.1), ('tc_legna', 5085, 'left', 9, 4, 90, 1.), )]
    people(S, (4350, 'left', [8, 11], 9, 5, 'talk', 'around', .1), (4800, 'right', [5.4, 7], 6, 4, 'cheer', 'road', .1))
    S['herdSpots'].append({'atM': 4640, 'side': 'left', 'lat': 20, 'kind': 'muleDeer', 'count': 3, 'spreadM': 6, 'walk': .05})
