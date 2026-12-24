#!/usr/bin/env python3
"""Writes the Blue Ridge Parkway's scene (24 Dec 2026): linncove, Thunder Hill to the Linn Cove Viaduct on an October morning.
Its chapters live in tools/linncove/, one file a part. Far land snow: linncove 9000,9000."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
import linncove as LC

GROUND = {'grass': '#8a9a4c', 'meadow': '#b09a55', 'rock': '#8d8a83', 'cliff': '#85817a', 'cutRock': '#908c84', 'scree': '#a09a90', 'sand': '#b8a88c', 'water': '#33566a', 'shallowWater': '#5f7a6c', 'snow': '#f2f4f5', 'forest': '#a4652c', 'canopy': '#b0692a',
          'shrub': '#5a6a3c', 'hay': '#bfa860', 'farmland': '#96a052', 'village': '#a39c88', 'farTint': '#8fa3c8', 'farTintAmount': .42, 'turfNeutral': .3}
TREES = {'elm0': 'pelm', 'elm1': 'pelm', 'redoak0': 'predoak', 'redoak1': 'predoak', 'sugar0': 'psugar', 'sugar1': 'psugar', 'scarlet0': 'pscarlet', 'scarlet1': 'pscarlet', 'tupelo0': 'ptupelo', 'ginkgo0': 'pginkgo', 'late0': 'plate', 'late1': 'plate',
         'plane0': 'pplane', 'plane1': 'pplane', 'pinoak0': 'ppinoak', 'pinoak1': 'ppinoak', 'ahemlock0': 'hemlock', 'ahemlock1': 'hemlock'}
BR = Region('parkland', board='us', packs=('appalachia',), cars=('it_utilitaria',), trees=TREES,
    words=['GO GO GO!', 'YOU GOT THIS', 'DIG DEEP', 'ALLEZ!', 'LET’S GO', 'GRANDFATHER ♥'], shirts=['#b22234', '#3c3b6e', '#f2efe6', '#e0a03a'], flags=[['us']],
    crowns={'elm': [5.4, 13], 'redoak': [7.2, 6], 'sugar': [6.0, 5], 'scarlet': [4.7, 4], 'tupelo': [3.8, 2], 'ginkgo': [3.6, 5], 'late': [7, 6], 'plane': [6, 9], 'pinoak': [6.4, 6], 'ahemlock': [4, 2]},
    roles={'snag': ['ginkgo0', 'redoak0'], 'regrowth': ['scarlet0', 'sugar0'], 'fireweed': 'goldenrodA', 'log': ['schist0', 'schist0'], 'stump': 'schist0', 'moss': 'parklawn', 'branch': 'leaffall', 'stone': 'cobblestone', 'creekShrub': 'spicebush', 'dryShrub': 'laurel',
           'moistShrub': ['rhodoA', 'laurel'], 'krummholz': ['laurel', 'rhodoA'], 'chute': ['laurel', 'oldfield'], 'talus': ['schist0', 'schist1'], 'openPlant': ['goldenrodA', 'sumacA'], 'dryPlant': 'oldfield', 'giants': 'elm|redoak', 'broadCrowns': 'redoak|late|plane'},
    swap={'alpineflowers': 'goldenrodA', 'sage': 'oldfield', 'shrub0': 'rhodoA', 'shrub1': 'laurel', 'rock0': 'schist0', 'rock1': 'schist1', 'fern': 'fernb', 'grass': 'parklawn', 'beargrass': 'oldfield', 'paintbrush': 'goldenrodA', 'glacierlily': 'queenanne', 'huckleberry': 'laurel', 'lupine': 'chicory'},
    under=['fernb', 'leaffall', 'rhodoA', 'leaffall'], alpine={'redoak': .6, 'ahemlock': .4}, grasses=[['parklawn', .5], ['oldfield', .8], ['leaffall', 1]], cover=('oldfield', 'laurel', 'rhodoA', 'fernb', 'goldenrodA', 'leaffall'), tint=('#93a050', '#b0a058', '#8a8a44', '#b08a3a'))


# ====================================================================================== the Blue Ridge Parkway to the Linn Cove Viaduct
def linncove():
    S, END, FIN, R = BR.scene('linncove', 'Linn Cove Viaduct', 'North Carolina, United States',
        'The Blue Ridge Parkway on the best morning of October. The sun comes up at Thunder Hill with the valleys full of fog and Grandfather Mountain standing out of it. Down through the meadows of an old estate, over the stone dam at Price Lake, up through rhododendron '
        'and split-rail fences until the trees let go of the view; and then, round Rough Ridge, the road you came for: a thin grey ribbon curving round the mountain above the trees.', 40101, [], light='sunrise', air='clear', snow=(9000, 9000), palette=GROUND,
        sights=[sight('Linn Cove Viaduct', 36.0949, -81.8118, topM=1332, wideM=380), sight('Grandfather Mountain', 36.1022, -81.8220, 1795, 2600), sight('Moses Cone Manor', 36.1491, -81.6937, heightM=16, wideM=44), sight('Price Lake', 36.1355, -81.7330, heightM=2, wideM=500)], sun=(12, 112))
    S['biome'] = 'forest'; S['treelineM'] = 9000; S['season'] = 'fall'
    S['sound'] = {'note': 'crows over the fog, leaves underfoot, a creek under the stone bridges, wind round the granite', 'base': {'woods': .4, 'open': .3}}
    S['places'].update(buildingsM=300, trimM=5.4); S['terrainBuild'].update(padM=8000, minLakeHa=.5)
    BR.plant(S, [{'maxM': 1120, 'mix': {'elm': .30, 'sugar': .24, 'redoak': .18, 'late': .10, 'scarlet': .08, 'ahemlock': .10}}, {'maxM': 1240, 'mix': {'sugar': .28, 'pinoak': .20, 'elm': .16, 'scarlet': .12, 'redoak': .12, 'ahemlock': .12}},
                 {'mix': {'redoak': .24, 'pinoak': .16, 'scarlet': .20, 'ginkgo': .18, 'sugar': .10, 'ahemlock': .12}}], {'sugar': .5, 'redoak': .3, 'scarlet': .2}, {'sugar': .3, 'elm': .25, 'redoak': .25, 'scarlet': .2}, {'ahemlock': 1}, forestDensity=.85)
    S['road'] = {'markings': 'us', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.02, 'warm': .02, 'pavedM': 6.4, 'edges': False, 'centre': 1, 'patches': .08}]}
    S['verge']['markers'] = {'units': 'mi', 'climbs': [{'name': 'Grandfather Mountain', 'fromM': 9600, 'toM': 19100}]}
    S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'guardwalls': []}; S['switchbacks'] = False
    S['bridges'] = [{'fromM': a, 'toM': b} for a, b in LC.BRIDGES]; S['bridgeColors'] = {'structure': '#a9a59c', 'rail': '#a39d92'}
    S['buildingKit'] = kit([{'preset': 'northeast'}]); S['homes'] = {'set': 'northeast', 'map': True, 'seed': 41}; S['frontRow'] = {'sets': []}
    S['paving'] = []; S['lookouts'] = []; S['viewLanes'] = []; S['treeRows'] = []; S['boards'] = []
    S['raceDay'] = BR.race(FIN, END, [(0, 122, .5, 2, .88, 'Thunder Hill'), (FIN - 122, END, 1.0, 2, .95, 'Finish')], ['LINN COVE'], 40101)
    S['preview'] = {'positionM': LC.LINN[0] + 40, 'camera': 'chase'}
    return LC.dress(S, dict(put=put, R=R, END=END, FIN=FIN, BR=BR))


SCENES = {'linncove': linncove}
if __name__ == '__main__': BR.main(SCENES)
