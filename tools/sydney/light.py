"""The evening, last. The sky is js/engine/ride-light.js (js/engine/routes.js "sydney"): late gold through the Domain, the sun gone behind the hills at the turn north of the bridge, the harbour's lights on the way home. Here is what the city does with it."""
import math
from . import C, END, M
from .sights import CATH, TOWNHALL


def apply(S, api):
    CB = S['cityBlocks']; box = lambda x, z, w, d, H, c, k=.8: {'pts': [M.ll(x + i * w / 2, z + j * d / 2)[:2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'H': H, 'color': c, 'k': k}
    CB.update(streetLight=1.0, nightGlow=.42, lightHighM=[2, 80], treeLight=.65, litK=1.6, roadFill={'min': .3, 'r': 13, 'color': '#ffe2c4'})
    CB['lightSpots'] = [{'lat': la, 'lon': lo, 'r': r, 'p': p} for la, lo, r, p in ((*M.ll(*M.off(CATH['s'], CATH['lat'] + 10))[:2], 50, .4), (*M.ll(288, -274)[:2], 120, .5), (*M.ll(-104, 200)[:2], 90, .45), (*M.ll(104, 306)[:2], 60, .8), (*M.ll(80, 40)[:2], 70, .5))]
    import numpy as np; o = M.at(END) + M.dir(END - 4) * 12; top = np.array([236, -168])      # (the walk to the great stairs, between its lamps)
    CB['lightSpots'] += [{'lat': la, 'lon': lo, 'r': 40, 'p': .62} for la, lo in (M.ll(*(o + (top - o) * k))[:2] for k in (.05, .25, .45, .65, .85, 1))]
    N, W = M.ll(-1000, -1150)[:2]; Z, E = M.ll(1000, 230)[:2]
    CB['riverLights'] = {'box': [N, W, Z, E], 'cellM': 6, 'level': 0, 'sky': ['#16295a', '#5d5b80'], 'day': ['#3f78a8', '#e6c9a0'], 'k': 1, 'soft': True, 'banks': [box(288, -274, 110, 170, 62, [1, .93, .8], .9), box(-320, 420, 260, 40, 120, [1, .86, .6], .7), box(-60, 420, 200, 40, 150, [1, .88, .66], .75), box(-104, 190, 240, 20, 12, [1, .92, .76], .8), box(-138, -20, 26, 170, 34, [1, .9, .7], .8), box(-160, -640, 20, 500, 60, [1, .82, .52], .3), box(-60, -1190, 260, 60, 40, [1, .84, .58], .6)]}
    la0, lo0 = M.ll(288, -274)[:2]
    S['farCity'] = {'box': [151.18, -33.895, 151.24, -33.826], 'cellM': 92, 'clearM': 440, 'file': 'routes/scenes/sydney-farcity.json', 'storeys': [3, 9], 'mansard': False, 'floorM': 3.2, 'maxBlocks': 4200, 'tiers': ['balanced', 'high'], 'lowBlocks': 1200, 'walls': ['#b9b09e', '#c9b795', '#a8a49a', '#b59a7c', '#d2c6ae'], 'keepOut': [[la0, lo0, 260], [*M.ll(180, 1420)[:2], 170], [-33.8640, 151.2165, 420], [-33.8700, 151.2175, 200]]}
    CB['far'] = {'file': 'routes/scenes/sydney-farcity.json', 'kind': 'au-flats', 'storeys': [3, 9], 'floorM': 3.2, 'maxBlocks': 1900, 'tallM': 16}
    S['description'] = 'The last stage of the year, ridden into the evening. Out in gold from the foot of Macquarie Street, under the Domain’s great figs to Mrs Macquarie’s Point and back, past the cathedral’s spires and up York Street, then over the Harbour Bridge as the sun goes. Turn, and come home by the harbour’s lights: the bridge again, the terraces of Millers Point, the wharves of Walsh Bay, the lanes of The Rocks, and a sprint for the sails with fireworks off the arch.'
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold, then harbour lights', 'clouds': 'Cloud, city glow', 'rain': 'A southerly buster'}}
    S['sky'] = {'shafts': 1, 'flare': 2}; S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': .98, 'highlights': [.53, .51, .48]}; S['vista']['haze'].update(strength=.16, rangeM=12000)
    S['oldTown']['strings'] = [[12870, 13370, 19], [5070, 5890, 40]]; S['oldTown']['things'] = False; S['cables'] = {'lifts': False, 'power': False}
    # ---- the set piece: off the arch and from boats in the cove, while the sprint is on and again at the line
    S['fireworks'] = {'atM': END - 40, 'side': 'right', 'lat': 60, 'reachM': 60, 'seconds': 34, 'from': [[*M.ll(x, z)[:2], y] for x, z, y in ((-222, -600, 100), (-190, -665, 122), (-160, -722, 134), (-128, -780, 122), (-96, -842, 100), (40, -470, 2), (110, -560, 2), (-30, -380, 2), (330, -440, 2), (420, -330, 2), (-10, -150, 2), (430, 60, 2))], 'high': [80, 200], 'sizeK': 4.4, 'during': [13400, END]}
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 8, 'riseM': 42, 'span': 1.0, 'body': '#f4f2ea', 'back': '#f4f2ea', 'wing': '#f1ead2'} for m, sd, l, n in ((1650, 'right', 17, 30), (3560, 'right', 16, 26), (12560, 'right', 15, 18))]      # (white cockatoos on the grass, that go up as you come: js/world/toolbox/life/ground-flock.js)
    fly = [(2560, -40, 26), (2680, -14, 18), (2800, 2, 12), (2950, -7, 11), (3100, 1, 12), (3250, -8, 11), (3400, 0, 11), (3550, -7, 12), (3700, 0, 15), (3850, 30, 30), (3880, 150, 60)]      # (along the road and over it, as fast as a rider)
    S['eveningFlight'] = {'fromM': 2600, 'toM': 3860, 'path': [[*M.ll(*M.off(s, l))[:2], round(float(M.y(s)) + h, 1)] for s, l, h in fly], 'count': 460, 'wingM': 2.9, 'mps': 9, 'spreadM': [10, 3], 'beat': 2.6, 'color': '#1d1a22'}
    S['finishView'].update(coastM=24, brakeMps2=3.2, bearingDeg=9, side='left', swingS=5, holdS=4, pushM=4, liftM=6, pitchDeg=7, arcM=5, arcUpM=2)
    S['noGantryM'] = [2500, 4200, 12420]; R = S['raceDay']; R['paint'] = [q for q in R.get('paint', []) if q['fromM'] < 4600 or q['fromM'] > 13000]
