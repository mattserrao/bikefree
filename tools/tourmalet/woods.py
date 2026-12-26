"""Trees only where they belong: ash, walnut and maple in the gorge, beech above it, mountain pine in the last woods under the avalanche walls; past Super-Barèges grass and stone alone."""
from . import plan, way
from .village import adder, people

GLADES = [(4170, 4290, 60), (1120, 1420, 60), (1900, 2320, 60), (2640, 2800, 70), (3500, 3720, 60), (4340, 4600, 60), (5120, 5440, 60), (5760, 6100, 60), (7600, 8400, 80), (8560, 8980, 120), (9900, 10120, 80), (10380, 11060, 90)]


def apply(S, api):
    it = adder(S); V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 1000, 'mix': {'ash': .4, 'walnut': .15, 'fieldmaple': .25, 'oak': .2}}, {'maxM': 1260, 'mix': {'hetre': .85, 'sapin': .15}}, {'maxM': 1520, 'mix': {'pincrochet': .75, 'hetre': .25}}, {'mix': {'pincrochet': 1.}}]; Z['broadleaf'] = {'hetre': .5, 'ash': .3, 'fieldmaple': .2}; Z['conifer'] = {'pincrochet': .8, 'sapin': .2}; Z['alpine'] = {'pincrochet': 1.}
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 170, 'share': .95, 'mix': m} for a, b, m in ((900, 3000, {'ash': .5, 'fieldmaple': .3, 'walnut': .2}), (3000, 4900, {'oak': .4, 'fieldmaple': .35, 'ash': .25}), (4900, 6900, {'hetre': 1.}), (7500, 9100, {'hetre': .6, 'pinsylv': .4}), (9100, 11060, {'pincrochet': 1.}))]
    V['windows'] = {**V.get('windows', {}), 'at': [1260, 2100, 2720, 3600, 4470, 5280, 5900, 7900, 8760, 10010, 10700]}; S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in GLADES] + [{'fromM': 11060, 'toM': round(way.END), 'widthM': 420}]
    row = lambda a, b, lat, sp, e=10, sd='both', to=None, k=1.: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': sd, 'species': sp, 'scale': k, 'gap': .2, **({'latToM': to} if to else {})}
    S['treeRows'] += [row(1440, 1700, 9.5, ['ash0', 'fieldmaple0'], 13, 'right', 22), row(2830, 3440, 9.5, ['walnut0', 'ash1'], 15, 'both', 24), row(3900, 4170, 9.5, ['oak0', 'fieldmaple0'], 13, 'both', 22), row(4620, 5100, 9.5, ['hetre0', 'hetre1'], 10, 'both', 24), row(5470, 5740, 9.5, ['hetre0', 'hetre1'], 10, 'both', 24), row(6120, 6640, 9.5, ['hetre0', 'hetre1'], 11, 'both', 24), row(8420, 8540, 9.5, ['hetre0', 'pinsylv0'], 11, 'both', 24), row(9000, 9880, 9.5, ['pincrochet0', 'pincrochet1'], 9, 'both', 26), row(10140, 10360, 9.5, ['pincrochet0', 'pincrochet1'], 9, 'both', 26), row(10660, 10850, 10, ['pincrochet0'], 14, 'both', 30, .8)]
    # the avalanche walls: tiers of pale stone and steel racks on the open slope over the road
    for m, sd, r0, n, tiers in ((8760, 'right', 62, 5, 5), (10010, 'right', 66, 4, 5), (9320, 'right', 78, 4, 4)):
        for t in range(tiers):
            for i in range(n):
                a = m - n * 15 + i * 30 + 15 * (t % 2); it('tm_ratelier' if (t + (m > 9500)) % 3 == 2 else 'tm_paravalanche', a, sd, r0 + 27 * t, foot=False)
    S['viewLanes'] += [{'lat': way.at(m, r)[0], 'lon': way.at(m, r)[1], 'widthM': w} for m, r, w in ((8760, 80, 170), (8760, 150, 190), (9320, 110, 170), (10010, 90, 170), (10010, 160, 180))]
    [it('tf_busteni', m, sd, 10.5) for m, sd in ((6560, 'right'), (9560, 'right'), (10230, 'right'))]; it('tm_cabane', 8800, 'right', 13); people(S, (8790, 'right', [6, 9], 12, 5, 'cheer', 'road'))
