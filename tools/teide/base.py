"""What goes and what is set for the whole ride: the older scene's loose things, the map's blank blocks (none.json), the sea of cloud, the painted land, which pine stands where, the road's surface and its walls."""
import json, os
from . import way as W
from .land import CLEFT
HERE = os.path.dirname(os.path.abspath(__file__))
BOX = [28.2900, 28.1500, -16.7050, -16.6000]      # (paint.py)


def apply(S, api):
    END = api['END']; S['place'] = []; S['paving'] = []; S.pop('poles', None); S['frontRow'] = {'sets': []}; S['cables'] = {'lifts': True, 'power': False, 'reachM': 9000, 'cabinK': 1.7}; S['kits'] = []; S['keepClear'] = True; S['roadStub'] = {'lengthM': 4}; S['mountainRoad'].update(chevrons={'fromM': 1100, 'chevronDeg': 80})
    if os.path.exists(os.path.join(HERE, 'none.json')): S['places'].update(none=json.load(open(os.path.join(HERE, 'none.json'))))
    S['places']['lanes'] = False; S['homes'].update(villages=[], place=[], fields=[]); S['noHerds'] = True
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Clear morning above the clouds', 'clouds': 'High cloud over the crater', 'rain': 'Cloud over the rim'}}
    S['cloudSea'] = {'topM': 1130, 'reliefM': 170, 'cover': 1, 'power': .74, 'windMps': 5, 'windDeg': 30, 'lit': '#fffaf0', 'shade': '#8fa6cc', 'rim': '#ffe6c0', 'visibilityM': 90000, 'reachM': 100000, 'nearM': 16000, 'nearGround': True, 'riseM': [1530, 2050, 1560]}
    S['lighting'].update(sun={'elev': 34, 'az': 124}); S['atmosphere'].update(haze=.08)
    S['landPaint'] = {'file': 'textures/land/teide.webp', 'box': BOX, 'nearM': 4.4}
    S['palette'].update(grass='#6b5a40', meadow='#7c6648', rock='#5c4a42', cliff='#6a4c3e')
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.08, 'warm': .04, 'pavedM': 6.4, 'centre': 1, 'patches': .15, 'edges': False, **o}
    S['road']['zones'] = [z(0, 560, pavedM=7.2, surface='fresh', patches=0), z(560, 5350), z(5350, 8300, surface='patched', patches=.3, tone=1.0), z(8300, 14340), z(14340, 20400, surface='fresh', patches=0, tone=.98), z(20400, 24820, surface='fresh', patches=0), z(24820, END, pavedM=7.2, surface='fresh', patches=0)]
    # the wall beside the drop, of the mountain's own dark stone; open at every look-out
    G = S['mountainRoad']['guardwalls'][0]; ST = ['#6a5850', '#574740', '#7c6a5e']; L = lambda a, b, **o: {**G, 'fromM': a, 'toM': b, 'stones': ST, 'hairpins': False, 'minRunM': 40, 'dropM': 3, **o}
    S['mountainRoad']['guardwalls'] = [L(980, 4935), L(5045, 8545), L(8675, 10755), L(10845, 14250)]
    # the pines, each age in its own country
    V = S['vegetation']; Z = V['zones']; V.update(forestDensity=.52, bareAboveM=9000, vergeDensity=.05, coverBoost=.22, cover=['aulaga', 'cerrillo', 'aulaga']); V.pop('bareKeep', None); S['treelineM'] = 2400
    Z['crowns'].update(scots=[2.2, 3], arolle=[1.8, .8], alarch=[4.6, 3.4]); st = lambda a, b, reach, **mix: {'fromM': a, 'toM': b, 'reachM': reach, 'share': 1, 'mix': mix}
    Z['stands'] = [st(0, 1100, 420, pinocanario=.7, arolle=.3), st(1100, 5350, 420, pinocanario=1), st(5350, 8300, 420, scots=1), st(8300, 11700, 420, alarch=.7, pinocanario=.3), st(11700, 14400, 420, alarch=1)]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 560, 32), (4900, 5060, 130), (5960, 6060, 60), (7080, 7320, 60), (8500, 8700, 420), (8960, 9080, 60), (10700, 10900, 160), (12300, 14300, 26), (14300, END, 900))]
    # (the version phones use: no broom and no towers of jewels along every verge; ours stand where they were planted)
    [d.update({k: 'malpais0' for k, v in d.items() if v == 'tajinaste'}) for d in (Z['roles'], Z['swap'])]; S['suite'] = {**S['suite'], 'vergeCards': {**S['suite']['vergeCards'], 'density': .03, 'flowers': 0}}
