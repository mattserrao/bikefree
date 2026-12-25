"""Km 7.8-12.6: gold oak wood with falling leaves, a fold and its goats, a chapel in a glade, a threshing floor, red vines, then the plain: cypresses, cotton being picked, mist lying in the rows, the whole wall of rock to the right."""
import random
from meteora import houses, kit, people


def apply(S, api):
    I = kit(S); R = random.Random(5); S['leafGust'] = {'zones': [[7960, 8330], [8700, 9080], [9950, 10200]], 'colors': ['#c8872f', '#b8662a', '#d9a53a', '#96682e'], 'windDeg': 60, 'mps': 3.4, 'count': 260}
    I += [{'asset': 'mantri', 'atM': 9660, 'side': 'right', 'lat': 17, 'rot': 0, 'foot': False}, {'asset': 'aloni', 'atM': 9560, 'side': 'left', 'lat': 17, 'foot': False}, {'asset': 'vrysi', 'atM': 8960, 'side': 'left', 'lat': 8.6}, {'asset': 'aloni', 'atM': 12120, 'side': 'right', 'lat': 16, 'foot': False}, {'asset': 'vrysi', 'atM': 10560, 'side': 'left', 'lat': 8.6}, {'asset': 'karotsa', 'atM': 12210, 'side': 'left', 'lat': 13, 'rot': 80}, {'asset': 'karotsa', 'atM': 11560, 'side': 'right', 'lat': 15, 'rot': 70}, {'asset': 'simantro', 'atM': 9890, 'side': 'left', 'lat': 9.5}]
    S['herdSpots'] += [{'atM': 9630, 'side': 'right', 'lat': 13, 'kind': ['goatBrown', 'goatWhite', 'goatBrown'], 'count': 12, 'spreadM': 11, 'walk': .15}, {'atM': 9300, 'side': 'left', 'lat': 15, 'kind': 'sheep', 'count': 14, 'spreadM': 12, 'walk': .1}, {'atM': 12040, 'side': 'left', 'lat': 24, 'kind': 'sheep', 'count': 20, 'spreadM': 16, 'walk': .1}]
    # a hamlet in the orchards: four houses, a threshing floor, people at the spring; lower down a chapel under its cypresses
    houses(S, api['W'], 10400, 10470, 'left', lat=9.5, seed=41, gap=(3, 9)); houses(S, api['W'], 10490, 10540, 'right', lat=10, seed=43, gap=(3, 9)); people(S, (10556, 'left', [6.6, 8], 6, 4, 'talk', 'around'))
    S['treeRows'] += [{'fromM': 10870, 'toM': 10960, 'lateralM': 9.5, 'everyM': 12, 'side': 'left', 'species': ['cipresso0', 'cipresso1'], 'gap': 0, 'scale': .8}]; I += [{'asset': 'xyla', 'atM': 10850, 'side': 'left', 'lat': 9}]; I += [{'asset': 'aloni', 'atM': 9150, 'side': 'right', 'lat': 15, 'foot': False}, {'asset': 'vrysi', 'atM': 4196, 'side': 'left', 'lat': 8.4}, {'asset': 'fanari', 'atM': 10480, 'side': 'left', 'lat': 6.6}]; people(S, (9150, 'right', [8, 10], 6, 3, 'talk', 'around'), (4196, 'left', [6, 7.4], 6, 4, 'cheer', 'road'), (10800, 'left', [6.6, 8], 6, 3, 'talk', 'around'))
    I += [{'asset': 'melissia', 'atM': 8152, 'side': 'left', 'lat': 9.5}, {'asset': 'xyla', 'atM': 8562, 'side': 'left', 'lat': 8.4}, {'asset': 'melissia', 'atM': 9400, 'side': 'right', 'lat': 12}, {'asset': 'xyla', 'atM': 11640, 'side': 'left', 'lat': 24}]
    # one wood after another: gold oak, then dark holm oak and cypress, then red maple
    S['treeRows'] = [t for t in S['treeRows'] if not (7800 <= t['fromM'] <= 9400)]
    row = lambda a, b, sd, sp, sc=.85, e=12: S['treeRows'].append({'fromM': a, 'toM': b, 'lateralM': 9.5, 'latToM': 26, 'everyM': e, 'side': sd, 'species': list(sp), 'gap': .06, 'scale': sc})
    for sd in ('left', 'right'): row(7900, 8340, sd, ('roverella1',)); row(8380, 8720, sd, ('leccio0', 'cipresso0', 'leccio0'), .8, 13); row(8980, 9410, sd, ('fieldmaple0', 'fieldmaple0', 'roverella1'), .85, 11)
    row(8730, 8970, 'left', ('roverella1', 'fieldmaple0'))
    def rows(asset, a, b, side, lat0, n, step, kinds=1):
        for r in range(n): I.extend({'asset': f'{asset}{(r + i) % kinds}' if kinds > 1 else asset, 'atM': round(m, 1), 'side': side, 'lat': round(lat0 + r * step, 1), 'foot': False} for i, m in enumerate(range(a, b, 8)))
    rows('ampeli', 10180, 10330, 'left', 9, 4, 2.6, 2); rows('ampeli', 10660, 10790, 'left', 9, 4, 2.6, 2); rows('ampeli', 11100, 11230, 'right', 9.5, 7, 2.6, 2)
    rows('ampeli', 9720, 9840, 'right', 9.5, 6, 2.6, 2); rows('vamvaki', 11720, 11960, 'left', 8.5, 6, 1.35); rows('vamvaki', 11710, 11990, 'right', 8.5, 10, 1.35); rows('ampeli', 12250, 12395, 'left', 9, 5, 2.6, 2); rows('ampeli', 12262, 12440, 'right', 9, 5, 2.6, 2); rows('vamvaki', 12060, 12200, 'left', 8.5, 8, 1.35); rows('vamvaki', 11440, 11690, 'left', 8.5, 9, 1.35); rows('vamvaki', 11480, 11545, 'right', 8.5, 7, 1.35); rows('vamvaki', 11580, 11690, 'right', 8.5, 7, 1.35)
    people(S, (11500, 'left', [10, 18], 22, 8, 'mixed', 'around'), (11566, 'right', [11, 13], 5, 3, 'talk', 'around'), (9640, 'right', [7, 8.4], 4, 2, 'talk', 'around'), (9900, 'left', [7, 9], 6, 4, 'talk', 'around'), (10255, 'left', [6.6, 8], 8, 4, 'mixed', 'around'))
    S['suite']['trees'].update(platane0='castagnoF', ash1='frassinoF', ash0='castagnoF', castagno0='castagnoF', fieldmaple1='frassinoF')      # (October: hardly a green crown left but the holm oaks)
    S['treeRows'] = [t for t in S['treeRows'] if not (9440 <= t['fromM'] <= 9960 or 10320 <= t['fromM'] <= 10340)]
    S['place'].append(api['put']('gr_xoklisi', 12030, 'right', 17, clearM=8)); I += [{'asset': 'karotsa', 'atM': 11975, 'side': 'left', 'lat': 12, 'rot': 80}, {'asset': 'vrysi', 'atM': 11330, 'side': 'right', 'lat': 9}]; people(S, (11850, 'left', [9, 16], 20, 6, 'mixed', 'around'), (12030, 'right', [7, 9], 6, 4, 'talk', 'around'))
    S['treeRows'] += [{'fromM': 12100, 'toM': 12240, 'lateralM': 8.8, 'everyM': 11, 'side': 'right', 'species': ['cipresso0', 'cipresso1'], 'gap': .05, 'scale': .9}]
    cut = []      # (the wood stands back on the right where the mist and Saint Stephen show)
    for t in S['treeRows']:
        if t['fromM'] < 8740 and t['toM'] > 8960 and t.get('side', 'both') != 'left': cut += [{**t, 'toM': 8740}, {**t, 'fromM': 8960}, {**t, 'fromM': 8740, 'toM': 8960, 'side': 'left'}]
        else: cut.append(t)
    S['treeRows'] = cut
    for a, b, sd in ((9180, 9290, 'right'), (9500, 9640, 'left'), (10100, 10180, 'left'), (10560, 10640, 'right'), (11300, 11420, 'left'), (12080, 12092, 'right')): I += [{'asset': f'xerolithia{i % 2}', 'atM': m, 'side': sd, 'lat': 7.6, 'foot': False} for i, m in enumerate(range(a, b, 4))]
