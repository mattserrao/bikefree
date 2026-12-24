"""Four pure woods by height: oak, cedar, beech, black pine. The planter's names stay the pack's (roverella, afir, beech, blackpine), which the Classic world draws; the engine grows its own trees for them
(js/engine/routes.js "ventoux", trees; js/engine/provence-woods.js)."""
OAKS, CEDARS, BEECHES, PINES = ('roverella0', 'leccio0', 'roverella1', 'leccio1'), ('afir0', 'afir1', 'afir0'), ('beech0', 'beech1'), ('blackpine0', 'blackpine1')
OAK_TOP, CEDAR_TOP, BEECH_TOP = 800, 1040, 1290      # metres above the sea: km 8.3, 10.8, 13.1 (the slope above the road is higher than it)


def loose(a, b, lo, hi, every, sp, gap=.12, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def apply(S, api):
    END, REYNARD = api['END'], api['REYNARD']; V = S['vegetation']; Z = V['zones']
    valley = Z['bands'][0]
    Z['bands'] = [valley, {'maxM': OAK_TOP, 'mix': {'roverella': .56, 'leccio': .44}}, {'maxM': CEDAR_TOP, 'mix': {'afir': 1}}, {'maxM': BEECH_TOP, 'mix': {'beech': 1}}, {'mix': {'blackpine': .9, 'arolle': .1}}]
    Z['broadleaf'] = {'roverella': .55, 'leccio': .45}; Z.pop('conifer', None); Z['alpine'] = {'arolle': .7, 'blackpine': .3}; Z['broadleafMaxM'] = 0
    Z['crowns'] = {**Z['crowns'], 'roverella': [4.4, 3], 'leccio': [3.9, 1.8], 'afir': [6.4, 5], 'beech': [5.6, 14], 'blackpine': [4.2, 11], 'arolle': [3, 2]}
    # beside the road: trees the rider passes close by, never in a line
    Z['crowns'].update(pinodom=[5.6, 4]); S['treelineM'] = 1500; S['treeTileM'] = 1000      # (umbrella pines a little off the road; the thin alpine mix only at the very edge)
    S['treeRows'] = S['treeRows'] + [
        loose(5980, 8250, 7.6, 17, 13, OAKS, .2), loose(8350, 10750, 11.2, 23, 17, CEDARS, .15), loose(10800, 12950, 7.4, 20, 12, BEECHES, .12),
        loose(13050, REYNARD - 420, 7.8, 21, 17, PINES, .18),
        # cherry orchards in the valley, set out in rows
        *({'fromM': a, 'toM': b, 'lateralM': 10, 'everyM': 6.5, 'rows': n, 'rowM': 6.5, 'sides': sd, 'species': ['cerisier0'], 'gap': .04} for a, b, sd, n in ((2455, 2600, 'left', 5), (2920, 3040, 'right', 4), (3330, 3400, 'right', 4), (4390, 4520, 'right', 5), (4800, 4900, 'left', 3)))]
