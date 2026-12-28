"""Sleepy Hollow's scene, part by part (each has apply(S)). First stage: a rough moonlit lane to prove the chase on. [sleepy hollow, 28 Dec 2026]"""
from . import chase, land, plan, way
from italy_scenes import FINISH_VIEW


def dress(S):
    END, m = round(way.END, 1), way.m
    for k in ('osm', 'farLand', 'cables', 'buildings', 'verge', 'mountainRoad', 'scrub', 'roadAlign', 'hairpinWalls', 'buildingKit'): S.pop(k, None)
    S['terrain'] = 'real-mountain'; S['sea'] = True; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': 5}
    S['biome'] = 'forest'; S['noHerds'] = True; S['reflectorPosts'] = False; S['switchbacks'] = False; S['groundMesh'] = {'fineCells': 32, 'easeM': [5.0, 12.0]}
    S['vegetation'].update(forestDensity=0, vergeDensity=0, coverBoost=0); S['vegetation'].get('zones', {}).update(bands=[], town={}); S.pop('suite', None)
    S['timeOfDay'] = 'night'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 40, 'az': plan.MOON[0]}, 'windowM': 5000, 'night': {'elev': 14, 'az': plan.MOON[0], 'sun': '#c8d8f6', 'sunI': 1.75, 'hemiI': .9, 'hemiSky': '#86a8e4', 'hemiGround': '#44526e', 'top': '#0d2148', 'horizon': '#2f5274', 'exposure': 1.45}}
    S['road'] = {'markings': 'none', 'surface': 'tierra', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'tierra', 'wear': .04, 'tone': 1.15, 'warm': .1, 'pavedM': 5.2, 'patches': 0, 'edges': False, 'centre': 0}], 'earth': '#a8977c', 'soil': '#8d7a5e', 'tint': [1.25, 1.1, .9]}
    S['farLand'] = {'file': 'routes/scenes/sleepyhollow-far.json', 'nearM': 2400, 'holeM': 2300, 'visibilityM': 60000}
    B = m(plan.BRIDGE); S['bridges'] = [{'fromM': round(B - 11, 1), 'toM': round(B + 11, 1), 'name': 'The church bridge', 'style': 'placed', 'halfM': 3.6}]
    W = lambda a, b, l, sides, every=9, to=None: {'fromM': round(a, 1), 'toM': round(b, 1), 'everyM': every, 'lateralM': l, 'sides': sides, 'species': ['aoak0', 'aoak1', 'amaple0', 'amaple1'], 'gap': .15, **({'latToM': to} if to else {})}
    C = chase.C; S['packs'] = ['appalachia', 'lowland', 'alps', 'france']; S['vegetation']['cover'] = ['lawnA', 'oldfield', 'oldfield', 'goldenrodA', 'lawnA']; S['suite'] = {'kit': 'common', 'note': 'late October at night', 'trees': {'aoak0': 'pelm', 'aoak1': 'pelm', 'amaple0': 'psugar', 'amaple1': 'predoak'}}; S['treeRows'] = [W(m(plan.SCHOOL), m(plan.KNOLL) - 260, 10, 'both', 13, 60), W(m(plan.KNOLL) - 60, C, 9, 'right', 10, 60), W(m(plan.KNOLL) + 100, C + 40, 9, 'left', 14), W(m(plan.KNOLL) + 100, C + 40, 30, 'left', 10, 80), W(C, B - 60, 11.5, 'left', 11, 60), W(C, C + 700, 9, 'right', 11, 60), W(C + 700, C + 1240, 17, 'right', 10, 60), W(C + 1240, B - 60, 9, 'right', 11, 60)]
    S['weather'] = {'presets': ['clear'], 'labels': {'clear': 'Moonlight'}, 'mist': {'fromM': m(plan.TREE), 'toM': B + 150, 'amount': .8, 'rampM': 500, 'fadeM': 250}}
    S['cityBlocks'] = {'dusk': 1, 'streetLight': 0, 'live': True, 'zones': [], 'areas': []}; S['streetFurniture'] = False
    S['description'] = 'One late-October night in the 1790s: a harvest party at dusk, the Hudson under the moon, a quiet hollow, and the Headless Horseman on your heels as far as the wooden bridge.'
    S['sights'] = []; S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'bearingDeg': 80, 'side': 'right', 'pushM': -14, 'liftM': 1.5, 'pitchDeg': 5, 'arcM': 4, 'arcUpM': 2, 'clearM': 60}; S['preview'] = {'positionM': round(C + 300), 'camera': 'chase'}
    S['kits'] = ['models/sleepyhollow/hollow.json']; S['place'] = [{'asset': 'sh_church', **dict(zip(('lat', 'lon'), way.ll(0, 0))), 'pinned': True, 'rot': 80, 'clearM': 16}, {'asset': 'sh_bridge', 'atM': B, 'lateralM': 0, 'facing': 'along', 'roadYM': 0, 'overRoad': True}]
    S['road']['floorM'] = [round(B - 11.8, 1), round(B + 11.8, 1)]
    S['nameless'] = True; chase.apply(S)
    return S
