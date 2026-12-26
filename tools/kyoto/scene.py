"""Kyoto's scene, part by part (each has apply(S, api)). All metres in here are plan.py's; api['m'] makes the ride's of them."""
import importlib
from italy_scenes import FINISH_VIEW
from . import land, plan, way
from .plan import BR, off


def dress(S, H):
    END = round(way.END, 1); FIN = round(END - 74, 1); m = way.m; ll = lambda p: [round(float(v), 6) for v in plan.ll(*p)]
    for k in ('osm', 'cables', 'buildings', 'mountainRoad', 'scrub', 'farCity', 'buildingKit', 'andenes', 'oldTown'): S.pop(k, None)
    S['biome'] = 'forest'; S['terrainBuild'] = {}; S['kits'] = []; S['places'] = {'buildingsM': 400, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'streets': True, 'trimM': 5}
    S['shoreCellM'] = 5; S['switchbacks'] = True; S['shoreRocks'] = {'share': 0}; S['lipSlope'] = 0; S['lipReachM'] = 6; S['water'] = {'lakeReachM': 3000, 'lakeBlock': 6}; S['groundMesh'] = {'fineCells': 32, 'easeM': [3.0, 4.6]}; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 3, 'marginM': 25}}; S['noHerds'] = True; S['reflectorPosts'] = False
    S['verge'] = {'markers': {'units': 'km', 'climbs': []}, 'poles': [], 'posts': [], 'debris': [], 'reachM': 1300, 'rails': False}
    S['bridges'] = [{'fromM': m(b['m'] - b['half']), 'toM': m(b['m'] + b['half']), 'name': b['name'], 'style': 'placed', 'halfM': 5} for b in BR]
    S['farLand'] = {'file': 'routes/scenes/kyoto-far.json', 'nearM': 5200, 'holeM': 3600, 'visibilityM': 60000}
    S['sound'] = {'note': 'temple bells, crows; bamboo creaking; the river at Arashiyama', 'base': {'woods': .25, 'open': .15}}
    TOP, HOR = '#233a72', '#a9809a'; S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 9, 'az': 285}, 'windowM': 5000, 'tune': {'elev': 40, 'az': 262, 'top': TOP, 'horizon': HOR, 'sun': '#ffd2a8', 'hemiSky': '#d8d0cc', 'hemiGround': '#b09c86', 'hemiI': 1.22, 'sunI': .7, 'exposure': 1.08}}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .35, 'lift': .01, 'sun': 1.0, 'sky': 1.0}}
    S['palette'] = {**S['palette'], 'grass': '#6f8446', 'meadow': '#7f8f4c', 'rock': '#8f8a80', 'cliff': '#8f877a', 'water': '#26425a', 'shallowWater': '#4a6470', 'forest': '#4a6a38', 'canopy': '#3f5f32', 'farTint': '#8f93b4', 'farTintAmount': .3, 'village': '#8d8a86', 'villageAmount': .9, 'farmland': '#8a8a4c', 'hay': '#8f8a50', 'turfNeutral': .3}
    S['vista'] = {'rock': {'ribs': 0, 'ledges': .1, 'scree': 0, 'cuts': .1}, 'meadow': {'mottle': .6}, 'forest': {'crowns': 1.0, 'boost': 1.5}, 'haze': {'strength': .3, 'rangeM': 7000, 'falloffM': 700, 'blue': .4}, 'ridgeInk': {'strength': .2, 'thresh': .22, 'startM': 500}, 'clouds': {'count': 14, 'minM': 5000, 'maxM': 15000, 'spanM': 900}}
    S['atmosphere'] = {'fogNearM': 2200, 'fogFarM': 24000, 'airDensity': .0002, 'airFalloff': .0014}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold, then lanterns', 'clouds': 'Blossom cloud', 'rain': 'Spring rain by lamplight'}}
    S['title'], S['region'] = 'Kyoto', 'Kyoto, Japan'
    S['description'] = 'One evening in cherry week, from the vermilion gates of Fushimi Inari in the last gold to the pagoda lane and Gion as the lanterns come on; past the great torii, along the cherry canal and through the lantern market, up to the golden pavilion glowing in its pond, then bamboo, moonlight and the timber bridge at Arashiyama.'
    S['keepClear'] = True; S['streetFurniture'] = False; S['placeLodM'] = [110, 4000]; S['placeGlow'] = .95; S['place'] = []; S['signs'] = []; S['boards'] = []; S['company'] = 5
    api = dict(END=END, FIN=FIN, m=m, ll=ll, H=H, z=lambda a, b, **o: {'fromM': m(a) if a > 0 else 0, 'toM': min(END, m(b)), **o})
    for part in ('road', 'light', 'city', 'green', 'life', 'finish', 'after'):
        try: q = importlib.import_module(f'kyoto.{part}')
        except ModuleNotFoundError as e:
            if part in str(e): continue
            raise
        q.apply(S, api)
    return S
