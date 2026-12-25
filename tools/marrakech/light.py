"""The evening, last (the owner, 25 Dec 2026: gold to night on the first lap, the second all by lamplight). The sky is js/engine/ride-light.js (js/engine/routes.js "marrakech"); here is what the city does with it: floodlights on the walls, smoke, swifts, fireworks over the tower, and the older look that phones draw."""
import math
import numpy as np
from . import AGN, AYL, DEB, DOU, HMA, KHE, NKO, ROY


def apply(S, api):
    CB, M, END = S['cityBlocks'], api['M'], api['END']
    CB.update(streetLight=.72, nightGlow=.4, treeLight=.9, litK=1.35, lightCellM=5, lightHighM=[440, 64], roadFill={'min': .20, 'r': 13, 'color': '#ffd6a4'})
    spot = lambda m, sd, l, r, p, c='#ffbf86': CB['lightSpots'].append({'atM': round(float(m), 1), 'side': 'right' if sd > 0 else 'left', 'lat': l, 'r': r, 'p': p, 'color': c})
    for a, b, sd, l in ((914, 1530, 1, 15.6), (3042, 3290, 1, 15.6), (4172, 4960, 1, 13.6), (5070, 5690, 1, 15.6), (5794, 6400, 1, 15.6), (7768, 8450, 1, 13.6), (7768, 8450, -1, 13.6), (4182, 4950, -1, 11.6)):
        for m in np.arange(a, b, 11): spot(m, sd, l, 11, .62)
    for m in np.arange(1712, 2284, 9): [spot(m, sd, 10.4, 9, .5, '#ffc98a') for sd in (-1, 1)]
    for m in np.arange(8888, 9306, 8): [spot(m, sd, 5, 9, .42, '#ffbe78') for sd in (-1, 1)]
    for m in np.arange(2452, 2722, 14): [spot(m, sd, 9.4, 10, .45, '#cfe0ff') for sd in (-1, 1)]
    for m in (2580, 2600, 2620): spot(m, -1, 30, 17, .8, '#fff0d0'); spot(m, -1, 18, 14, .5, '#cfe0ff')
    for a, b, sd in ((8478, 8518, 0), (8622, 8870, 0), (9320, 9438, 0), (9548, 9688, 0), (9692, 9912, 1), (9916, 10064, 0)):
        for m in np.arange(a, b, 13): [spot(m, s_, 5.2, 9.5, .5, '#ffc48a') for s_ in ((-1, 1) if not sd else (1,))]
    for m in np.arange(4, 250, 14): spot(m, 1, 31, 15, .6, '#ffcb92')
    for m in np.arange(10094, 10340, 14): spot(m, 1, 31, 15, .6, '#ffcb92')
    for m in np.arange(350, 760, 12): spot(m, 1, 13, 9, .45, '#ffc98a')
    for m in np.arange(3600, 4150, 16): spot(m, 1, 30, 13, .4)
    for m in np.arange(4972, 5126, 15): spot(m, -1, 15, 12, .5, '#ffc98a'); spot(m, -1, 25, 12, .4, '#ffc98a')
    for m in np.arange(8530, 8614, 14): [spot(m, s_, 12, 10, .45, '#ffc48a') for s_ in (-1, 1)]
    for m in np.arange(5192, 5342, 18): spot(m, -1, 14, 11, .4, '#ffcf98')
    for m in np.arange(5394, 5490, 18): spot(m, -1, 24, 16, .35, '#ffe0b0')
    for m in np.arange(9452, 9536, 15): spot(m, -1, 14, 13, .5, '#ffc48a'); spot(m, -1, 30, 14, .35, '#ffc48a')
    for m in np.arange(9696, 9910, 14): spot(m, -1, 6.6, 9, .55, '#ffc48a')
    for m, l in ((1206, 13), (1216, 14), (1226, 14), (1216, 26), (1216, 38)): spot(m, -1, l, 15, .8, '#ffc98a')
    for g in (NKO, DOU, KHE, DEB, AYL, HMA, *ROY, AGN): [spot(g + d, sd, 6.4, 13, .8, '#ffb878') for sd in (-1, 1) for d in (-6, 6)]
    # smoke over the kitchens and the kilns
    S['fanSmoke'] = [{'atM': round(float(f[0]) % END, 1), 'right': round(float(f[1]), 1), 'color': '#5f574f', 'highM': 12, 'wideM': 4.6, 'puffs': 32} for p, f in api['smoke'][:16]] + [{'atM': m, 'right': l, 'color': '#6a6058', 'highM': 12, 'wideM': 4.4, 'puffs': 32} for m, l in ((3716, 19.5), (3930, 19.5), (4128, 19.5))]
    # swifts out of the walls into the last light
    e = lambda m, l, h: [*M.spot(m, l), round(float(M.y(m)) + h, 1)]
    S['eveningFlight'] = {'fromM': 7560, 'toM': 8500, 'path': [e(7700, -60, 14), e(7900, 30, 26), e(8150, -20, 34), e(8380, 24, 26), e(8480, 90, 40), e(8480, 300, 80)], 'count': 230, 'wingM': .55, 'mps': 11, 'spreadM': [26, 11], 'beat': 6, 'color': '#1a1416'}
    T = api['T']; ax, sx = api['ax'], api['sx']; f = [T + ax * 60 + sx * d for d in (-90, -45, 0, 45, 90)]
    S['fireworks'] = {'atM': 60, 'side': 'left', 'lat': 90, 'reachM': 60, 'seconds': 30, 'from': [[*M.ll(*p)[:2], round(float(M.y(0)) + 6, 1)] for p in f], 'high': [80, 150], 'sizeK': 2.6, 'salvo': 2}
    S['noHerds'] = True      # (its own camels only)
    S['stillLake'] = (lambda c: {'lat': c[0], 'lon': c[1], 'fromM': 6660, 'toM': 6900, 'easeM': 50, 'strong': .9, 'ripple': .7})(M.ll(*__import__('marrakech.ground', fromlist=['pool']).pool()[0])[:2])
    # the older look, which phones draw: the same evening, held where the lamps are on
    S['timeOfDay'] = 'golden'
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold, then the lamps', 'clouds': 'Red dust in the air', 'rain': 'Rain on the lanterns'}}
    S['viewLanes'] = [{'fromM': 7640, 'toM': 8480, 'widthM': 9}]
    S['description'] = 'The last stage, one evening long. Out of the gardens under the Koutoubia and along the red walls in the last sun, through the arcades, a palm grove and a blue garden to the flea market at Bab el Khemis, the potters and the tanners. Under the eastern ramparts the snow of the Atlas stands straight ahead; past the pool in the olive groves the road turns into the sunset, through one royal gate after another. Then the lamps: the covered market, the storks on Bab Agnaou, and the great square with its smoke and a hundred lights coming on. Two laps, the second by night.'
