"""The fans: at the start, before the hotel in Gletsch, at the Belvédère and on the pass (the bends have a few of their own: belvedere.py). And the finish, which looks at the mountain."""
import math, random
from . import galenstock as G, way
from .things import spot, stand


def apply(S, api):
    R = S['raceDay']; base = R['crowd'][0]; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    R['crowd'] = [mk(0, 170, .7, 2, .8, 'Oberwald'), mk(6354, 6424, .55, 1, .88, 'Gletsch', sides='right'), mk(13790, 13870, .7, 1, .93, 'Belvédère', sides='left'), mk(13904, 13976, .8, 2, .93, 'Belvédère', sides='left'), mk(16290, 16450, .8, 2, .94, 'Furkapass'), mk(16450, 16580, 1.3, 3, .97, 'Ziel')]
    R['kom'] = [{**k, 'arch': False} for k in R['kom']]      # (the lines count; their gates would stand before the glacier, and before the mountain at the finish, which has its own)
    S['noGantryM'] = [6410, {'start': 300}, 16580]      # (no gate in the village street, none before the glacier)
    R['barriers'] = [{'fromM': 0, 'toM': 172}, {'fromM': 16290, 'toM': 16580}]; R['cheers'] = ['HOPP SCHWIIZ', 'HOPP HOPP', 'ALLEZ', 'FURKA', 'BRAVO']; R['paint'] = [q for q in R['paint'] if not 6200 < q['fromM'] < 6500]
    S['finishView'] = {'coastM': 26, 'brakeMps2': 4, 'lane': -.28, 'turnDeg': 70, 'side': 'left', 'swingS': 6, 'holdS': 4, 'arcM': 8, 'arcUpM': 5, 'liftM': 15, 'summaryDelayS': 30, 'pushM': 10, 'pitchDeg': 4, 'bearingDeg': G.BEARING}
    S['summitLight'] = {'azDeg': 257, 'upDeg': 5, 'color': '#ff8a55', 'softM': 260, 'assets': 'fu_galenstock_wornrock', 'keys': [[0, 9000, 0], [15300, 3000, 0], [16000, 2700, .45], [16450, 2750, .85], [16580, 2800, 1.]]}
    # the first of August: fires on the shoulders of the pass, lit one after the other as the line comes near; a hut with its lamps on and the sheep on the grass before the mountain
    ex, ey = way.xy(way.END); out = lambda b, d: (ex + math.sin(math.radians(b)) * d, ey + math.cos(math.radians(b)) * d); H = lambda x, y: way.ground(*way.ll(x, y)); D = random.Random(1291)
    S['shoreFires'] = {'dry': True, 'fromM': 15650, 'fullM': 16420, 'sizeM': 5.5, 'farK': .0085, 'smokeM': 34, 'smoke': .22, 'windDeg': 250, 'points': [[*way.ll(*out(b, d)), round(H(*out(b, d)) + .3, 1)] for b, d in ((58, 175), (45, 330), (36, 420), (51, 480), (41, 640), (48, 860), (31, 700), (62, 330), (22, 520), (75, 240), (54, 1050), (38, 1100))]}
    stand(S, 'al_chaletb', *out(38, 215), 215, H(*out(38, 215)) + .1, clearM=8)
    for k in range(16): x, y = out(D.uniform(40, 57), D.uniform(52, 125)); spot(S, f'fu_schaf{k % 2}', x, y, D.randrange(360), y=round(H(x, y), 2), foot=False, scale=round(D.uniform(1.0, 1.25), 2))
