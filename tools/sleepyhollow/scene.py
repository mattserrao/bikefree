"""Sleepy Hollow's scene, part by part (each has apply(S)). First stage: a rough moonlit lane to prove the chase on. [sleepy hollow, 28 Dec 2026]"""
import numpy as np
from . import chase, dress as props, land, plan, way, woods
from italy_scenes import FINISH_VIEW


HUE = lambda: [(0, 0, 1.12), (plan.SHORE - 60, .82, 1.0), (plan.LEAVE - 40, .82, 1.0), (plan.LEAVE + 120, 0, 1.12), (plan.VILLAGE - 160, .1, 1.12), (plan.VILLAGE, .35, 1.08), (plan.SCHOOL, .3, 1.05), (plan.SCHOOL + 220, -.55, 1.0), (plan.CHASE, -.55, 1.0), (plan.BRIDGE - 60, -.35, 1.05), (plan.BRIDGE + 160, .05, 1.12), (plan.GATE - 190, .1, 1.12), (plan.GATE - 100, .9, .92), (plan.DOWN + 40, .9, .92), (plan.DOWN + 130, .2, 1.1), (plan.END, .2, 1.1)]      # what the road is made of: earth; crushed stone along the bluff; damp dark earth in the hollow; fine gravel in the cemetery
def hues(end):
    """the dirt road's zones, their hue going over by small steps"""
    H = HUE(); X = [h[0] for h in H]; out = []; f = lambda x, k: round(float(np.interp(x, X, [h[k] for h in H])), 2); a = 0.0
    while a < end:
        b = a
        while b < end and (f(b, 1), f(b, 2)) == (f(a, 1), f(a, 2)): b += 6
        b = min(b, end); out.append({'fromM': round(a, 1), 'toM': round(b, 1), 'surface': 'tierra', 'wear': .04, 'tone': f(a, 2), 'warm': f(a, 1), 'pavedM': 5.2, 'patches': 0, 'edges': False, 'centre': 0}); a = b
    return out


def dress(S):
    END, m = round(way.END, 1), way.m
    for k in ('osm', 'farLand', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'hairpinWalls', 'buildingKit'): S.pop(k, None)
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': 5}
    S['palette'].update(grass='#6a6238', meadow='#83703f', forest='#4a4230', canopy='#3d3628', shrub='#544a30', hay='#8a7440', farmland='#806c42', village='#7a6a50', sand='#6b5a44', water='#1a2c36', shallowWater='#263a3e', farTint='#3c4a5e', farTintAmount=.75); S['atmosphere'].update(fogNearM=90, fogFarM=1500)
    S['biome'] = 'forest'; S['noHerds'] = True; S['reflectorPosts'] = False; S['switchbacks'] = False; S['groundMesh'] = {'fineCells': 32, 'easeM': [5.0, 12.0]}
    S['vegetation'].update(forestDensity=0, vergeDensity=0, coverBoost=0); S['vegetation'].get('zones', {}).update(bands=[], town={}); S.pop('suite', None)
    S['timeOfDay'] = 'night'; S['lighting'] = {'lamp': .14, 'baked': 'midday', 'sun': {'elev': 40, 'az': plan.MOON[0]}, 'windowM': 5000, 'night': {'elev': 14, 'az': plan.MOON[0], 'sun': '#c8d8f6', 'sunI': 1.75, 'hemiI': .9, 'hemiSky': '#86a8e4', 'hemiGround': '#44526e', 'top': '#0d2148', 'horizon': '#2f5274', 'exposure': 1.45}}
    S['road'] = {'narrow': {'k': .84, 'keep': [[round(way.m(plan.BRIDGE) - 40, 1), round(way.m(plan.BRIDGE) + 40, 1)]], 'easeM': 30}, 'markings': 'none', 'surface': 'tierra', 'zones': [*hues(END), {'fromM': m(plan.TOWN + 100), 'toM': m(plan.SHORE - 70), 'surface': 'cobble', 'wear': .2, 'tone': 1.0, 'warm': .5, 'patches': 0, 'edges': False, 'centre': 0}], 'earth': '#8f6440', 'soil': '#7a5a3c', 'tint': [1.6, 1.05, .7]}
    S['farLand'] = {'file': 'routes/scenes/sleepyhollow-far.json', 'nearM': 2400, 'holeM': 2300, 'visibilityM': 60000, 'tone': '#3a3a38'}
    B, C = m(plan.BRIDGE), chase.C; S['bridges'] = [{'fromM': round(B - 11, 1), 'toM': round(B + 14, 1), 'name': 'The church bridge', 'style': 'placed', 'halfM': 3.6}]
    S['vegetation']['cover'] = ['lawnA', 'oldfield', 'oldfield', 'goldenrodA', 'lawnA']
    S['weather'] = {'presets': ['clear'], 'labels': {'clear': 'Moonlight'}, 'mist': {'fromM': m(plan.TREE), 'toM': B + 150, 'amount': .3, 'rampM': 500, 'fadeM': 250}}
    S['cityBlocks'] = {'dusk': 1, 'streetLight': 0, 'live': True, 'treeLight': .55, 'zones': [], 'areas': []}; S['streetFurniture'] = False
    S['description'] = 'Halloween about 1900: a harvest party at dusk, lit shops down Main Street, a road on the edge of the bluff high over the Hudson, the mill pond, and the Headless Horseman on your heels as far as the wooden bridge; then a quiet way home through the old cemetery.'
    X = lambda name, q, high, wide: {'name': name, **dict(zip(('lat', 'lon'), way.ll(*q))), 'heightM': high, 'wideM': wide, 'minDeg': 3}
    S['sights'] = [X('Harvest party', plan.off(196, 26), 10, 14), X('Main Street', plan.off(plan.TOWN + 300, -21), 14, 18), X('The bluff', (-1330, -2330), 12, 74), X('The mill pond', (-316, -372), 11, 14), X('The great tree', plan.off(6318, -15.5), 30, 38), X('The church bridge', plan.at(plan.BRIDGE), 3, 24), X('The cemetery gate', plan.at(plan.GATE - 96), 5, 12), X('The old church', (0, 0), 20, 16)]
    S['noGantryM'] = [m(plan.BRIDGE)]; S['noStartGantryM'] = [m(plan.CHASE + 650)]; S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 92, 'side': 'left', 'turnDeg': 0, 'pushM': 0, 'liftM': .5, 'pitchDeg': 3, 'arcM': 4, 'arcUpM': 2, 'clearM': 60}; S['preview'] = {'positionM': round(C + 300), 'camera': 'chase'}
    S['kits'] = ['models/sleepyhollow/hollow.json', 'models/sleepyhollow/town.json']; S['place'] = [{'asset': 'sh_church', **dict(zip(('lat', 'lon'), way.ll(0, 0))), 'pinned': True, 'rot': 90, 'scale': 1.25, 'clearM': 18}, {'asset': 'sh_bridge', 'atM': B, 'lateralM': 0, 'facing': 'along', 'roadYM': 0, 'overRoad': True}]
    S['road']['floorM'] = [round(B - 15.6, 1), round(B + 15.6, 1)]
    line = lambda P: [way.ll(*p) for p in land.dense(land.smooth(P), 9)[0]]; brook = dict(minRoadM=0, roadKeepM=3, bedM=.35, color='#2a3634', bank=False, beck=.35)
    S['streams'] = [{'name': 'The Pocantico', 'path': line(land.BROOK), 'widthM': 9, 'belowRoadM': 3.4, **brook}, {'name': 'The Pocantico, below the mill', 'path': line(land.OUT), 'widthM': 7, 'belowRoadM': 3, **brook}]
    S['stillLake'] = {**dict(zip(('lat', 'lon'), way.ll(-176, -340))), 'fromM': m(plan.POND) - 40, 'toM': m(plan.POND) + 540, 'easeM': 90, 'ripple': .7, 'strong': .7}
    S['leafStorm'] = {'zones': [{'fromM': m(plan.KNOLL) - 100, 'toM': m(plan.TOP), 'k': .16}, {'fromM': C + 40, 'toM': B - 60, 'k': .62}], 'carpet': [{'fromM': m(plan.TREE) - 250, 'toM': B - 40, 'perM': 1.3}], 'colors': ['#8a5a2c', '#6e4424', '#9a6b30', '#5a3a26'], 'count': 420, 'windDeg': 95, 'windMps': 5}
    # cart tracks to the farms and through the gates: both sides of the road, narrow, of its own earth
    S['paving'] = [{'fromM': round(m(q) - 2.2, 1), 'toM': round(m(q) + 2.4, 1), 'reachM': r, 'color': '#8f6440', 'pattern': 'plain', 'mesh': False, 'town': False} for q, r in ((3512, 14), (4560, 19), (5118, 40), (5420, 34), (7022, 40), (plan.CHASE - 66, 34), (plan.CHASE + 250, 40), (plan.BRIDGE + 270, 36))] + [{'fromM': round(m(plan.TOWN + 104), 1), 'toM': round(m(plan.SHORE - 72), 1), 'reachM': 12.6, 'color': '#a08674', 'pattern': 'sett', 'cellM': 2, 'flush': [round(m(plan.TOWN + 104), 1), round(m(plan.SHORE - 72), 1)]}, {'fromM': round(m(plan.TOWN + 400), 1), 'toM': round(m(plan.TOWN + 409), 1), 'reachM': 60, 'color': '#a08674', 'pattern': 'sett', 'cellM': 2, 'town': False}]
    chase.apply(S); props.apply(S); woods.apply(S)
    return S
