"""The open land: what grows on it (the engine sows the fields itself: js/engine/land-fields.js), trees in rows, hedges, the wood's own edge."""
from . import plan, way
from .plan import C, CH, SECT, off
KNO, POP, ASH, BEU, HAW = ('knotwilg0', 'knotwilg1'), ('peuplier0', 'peuplier1'), ('ash0', 'ash0'), ('beech0', 'beech1'), ('hawthorn0', 'hawthorn1')


def apply(S, api):
    from italy_scenes import ITA_CROWNS
    m = api['m']; S['treeTileM'] = 960
    S['palette'] = {**S['palette'], 'turfNeutral': .5, 'grass': '#75894c', 'meadow': '#8a9656', 'rock': '#8a8378', 'cliff': '#857d70', 'water': '#4f6a66', 'shallowWater': '#6f8a80', 'forest': '#5f7440', 'canopy': '#55683a', 'farTint': '#a9b2b4', 'farTintAmount': .36, 'shrub': '#6a8544', 'hay': '#b3b06c', 'farmland': '#8a8f58', 'village': '#8f8578', 'villageAmount': .7}
    V = S['vegetation']; V.update(loneTrees=0, canopyM=22, edge={'mownM': 4.5, 'shrubM': 6.2}, cover=['shortgrass', 'haygrass', 'shortgrass', 'marguerite', 'pratino', 'tarassaco'], coverBoost=1.8, coverScale=[.4, .8], sliceScatter=True, forestDensity=.85, windows={'everyM': 100000, 'lengthM': 10, 'reachM': 10, 'downhill': False, 'downhillM': 1, 'keep': 1, 'atLengthM': 10})
    Z = V['zones']; Z['dryBelowM'] = 0; Z['bands'] = [{'mix': {'beech': .62, 'ash': .26, 'oak': .12}, 'wet': {'beech': .5, 'ash': .4, 'saule': .1}}]; Z['town'] = {'tilleul': .6, 'fieldmaple': .4}; Z['broadleaf'] = {'beech': .62, 'ash': .28, 'oak': .10}; Z['conifer'] = {'ash': .6, 'beech': .4}
    Z['grasses'] = {k: [['haygrass', .35], ['shortgrass', .8], ['pratino', 1]] for k in ('east', 'alpine', 'subalpine', 'valley')}; Z['crowns'] = {**ITA_CROWNS, 'peuplier': [1.8, 2], 'saule': [1.6, .9], 'ash': [5, 4.6], 'beech': [4.2, 3], 'fieldmaple': [4.5, 4], 'oak': [5, 4.5], 'tilleul': [4.6, 4], 'platane': [6, 5]}
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], 'ash0': 'avril', 'ash1': 'avril', 'beech0': 'avril', 'beech1': 'avril', 'fieldmaple0': 'avril', 'oak0': 'avril', 'peuplier0': 'peuplier', 'peuplier1': 'peuplier', 'saule0': 'saule', 'saule1': 'saule', 'tilleul0': 'avril', 'platane0': 'platane', 'platane1': 'platane'}, 'treesNote': 'April in the north', 'clouds': .4, 'vergeCards': {'density': .3, 'outM': 10, 'tint': ['#86a052', '#95aa5c', '#7a9648', '#a2aa60'], 'flowers': .06}}
    row = lambda a, b, lat, sides, sp, every, **o: {'fromM': m(a), 'toM': m(b), 'everyM': every, 'lateralM': lat, 'sides': sides, 'species': list(sp), 'gap': .05, **o}
    a, b = CH['forest']; T = S['treeRows']
    T += [row(a + 215, b - 195, l, 'both', BEU, e, scale=s) for l, e, s in ((9.8, 12, 1.12), (15.5, 11, 1.1))]      # the walls of the Trouée
    T += [row(C[7] + 120, C[8] - 60, 9.5, 'left', POP, 13), row(C[9] + 120, C[10] - 120, 9.4, 'right', KNO, 10), row(C[11] + 40, C[12] - 40, 9.6, 'both', POP, 14), row(C[18] + 40, SECT['hem'][0] + 120, 9.2, 'both', KNO, 10), row(C[19] + 60, C[19] + 520, 10.5, 'right', POP, 11), row(C[20] + 420, C[21] + 560, 10.2, 'left', POP, 12)]
    T += [row(18940, 19420, 9.4, 'left', KNO, 12), row(15980, 16340, 10.5, 'left', KNO, 13), row(7900, 8330, 10.0, 'left', ASH, 26), *[row(19792, 19813, l, 'both', ('tilleul0', 'tilleul0'), 10, scale=.8) for l in (26, 35, 44, 54)], *[row(11308, 11326, l, 'both', ('tilleul0', 'tilleul0'), 9, scale=.7) for l in (24, 34, 46)]]
    T += [row(C[24] + 40, plan.IN - 90, 8.0, 'both', ('tilleul0', 'tilleul0'), 15, scale=.72)]
    S['homes'] = {'set': 'flanders', 'map': False, 'seed': 762, 'place': []}; S['scrub'] = {'kinds': {}, 'perHa': 0, 'stones': 0, 'tufts': .5, 'tuftTint': [.56, .78, .3]}
