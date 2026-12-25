"""Km 7.8-12.6: gold oak wood with falling leaves, a fold and its goats, a chapel in a glade, a threshing floor, red vines, then the plain: cypresses, cotton being picked, mist lying in the rows, the whole wall of rock to the right."""
import random
from meteora import kit, people


def apply(S, api):
    I = kit(S); R = random.Random(5); S['leafGust'] = {'zones': [[7960, 8330], [8700, 9080], [9950, 10200]], 'colors': ['#c8872f', '#b8662a', '#d9a53a', '#96682e'], 'windDeg': 60, 'mps': 3.4, 'count': 260}
    I += [{'asset': 'mantri', 'atM': 8420, 'side': 'right', 'lat': 21, 'rot': 0, 'foot': False}, {'asset': 'aloni', 'atM': 9560, 'side': 'left', 'lat': 17, 'foot': False}, {'asset': 'vrysi', 'atM': 8960, 'side': 'left', 'lat': 8.6}, {'asset': 'karotsa', 'atM': 11560, 'side': 'right', 'lat': 15, 'rot': 70}, {'asset': 'simantro', 'atM': 9890, 'side': 'left', 'lat': 9.5}]
    S['herdSpots'] += [{'atM': 8398, 'side': 'right', 'lat': 15, 'kind': 'goat', 'count': 12, 'spreadM': 11, 'walk': .15}, {'atM': 9300, 'side': 'left', 'lat': 15, 'kind': 'sheep', 'count': 14, 'spreadM': 12, 'walk': .1}, {'atM': 12040, 'side': 'left', 'lat': 24, 'kind': 'sheep', 'count': 20, 'spreadM': 16, 'walk': .1}]
    def rows(asset, a, b, side, lat0, n, step, kinds=1):
        for r in range(n): I.extend({'asset': f'{asset}{(r + i) % kinds}' if kinds > 1 else asset, 'atM': round(m, 1), 'side': side, 'lat': round(lat0 + r * step, 1), 'foot': False} for i, m in enumerate(range(a, b, 8)))
    rows('ampeli', 10180, 10330, 'left', 9, 6, 2.6, 2); rows('ampeli', 10660, 10790, 'left', 9, 6, 2.6, 2); rows('ampeli', 11100, 11230, 'right', 9.5, 7, 2.6, 2)
    rows('vamvaki', 11440, 11690, 'left', 8.5, 9, 1.35); rows('vamvaki', 11480, 11545, 'right', 8.5, 7, 1.35); rows('vamvaki', 11580, 11690, 'right', 8.5, 7, 1.35)
    people(S, (11500, 'left', [10, 18], 22, 8, 'mixed', 'around'), (11566, 'right', [11, 13], 5, 3, 'talk', 'around'), (8420, 'right', [9, 11], 4, 2, 'talk', 'around'), (9900, 'left', [7, 9], 6, 4, 'talk', 'around'), (10255, 'left', [6.6, 8], 8, 4, 'mixed', 'around'))
    for a, b, sd in ((8240, 8380, 'right'), (9500, 9640, 'left'), (10100, 10180, 'left'), (11300, 11420, 'left'), (11840, 12000, 'right')): I += [{'asset': f'xerolithia{i % 2}', 'atM': m, 'side': sd, 'lat': 7.6, 'foot': False} for i, m in enumerate(range(a, b, 4))]
