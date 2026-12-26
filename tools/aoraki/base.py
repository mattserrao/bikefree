"""What every part stands on: files, colours, the road, the morning, the mountain, the words. (The engine's own light, ground and undergrowth: js/engine/routes.js "aoraki".)"""
import json, os
from aoraki import plan, way as W
from aoraki.plan import ll

TEXT = ('First light on the highest mountain in the country, and a road that runs straight at it. Along the milky turquoise of Lake Pukaki between lupins, past the sheep station at Glentanner, over an old moraine and beside the hundred arms of the Tasman. '
        'A small tarn holds the whole mountain upside down, ski planes stand on the airfield, and past the last lodge of the village the road turns to face it: Aoraki, white from foot to summit, over the finish line.')


def braids():
    from aoraki import land
    P = land.river(land.road_line()); return [{'name': 'Tasman River', 'path': [[round(float(ll(x, y)[0]), 6), round(float(ll(x, y)[1]), 6), round(float(h) * .97, 1), round(float(h) * .97, 1)] for x, y, h, _ in P[::4]], 'channels': 9, 'seed': 11, 'flow': 1.25, 'colors': {'gravel': '#a8a69e', 'silt': '#8f8d85', 'water': '#6fb9bd', 'deep': '#3f9aa6', 'bank': '#7d7748'}}]


def apply(S, api):
    END, FIN, info, town = (api[k] for k in ('END', 'FIN', 'info', 'town'))
    S['description'] = TEXT; S['place'] = [api['put']('nz_centre', 5814, 'right', 46, clearM=34, unlessBuilt=0)]; S['treeRows'] = []; S['paving'] = []; S['streams'] = [q for q in S['streams'] if 'Tasman' not in q['name']]; S['life'].pop('movers', None); S.pop('visitors', None); S['switchbacks'] = False; S['placeTrim'] = True; S['placeReachM'] = {'ak_lupins': 330}
    for k in ('osm', 'relief', 'frontRow', 'buildings', 'roadStub'): S.pop(k, None)
    S['terrainBuild'] = {'note': 'built by tools/aoraki/land.py'}; S['places'] = {'buildingsM': 0, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.4}; S['homes'] = {'set': 'southisland', 'map': False, 'seed': 631, 'yards': False, 'place': []}
    S['snowLineM'], S['treelineM'] = 2050, 1250; S['coastRocks'] = False; S['rocks'] = {**S.get('rocks', {}), 'kind': 'schist', 'amount': .5, 'crags': .2}
    S['palette'].update(grass='#8f8a4a', meadow='#a89a56', water='#3fb0b8', shallowWater='#8fd8d2', snow='#f4f8fb')
    S['timeOfDay'] = 'morning'; S['lighting'] = {'windowM': 6000, 'baked': 'morning', 'sun': {'elev': 26, 'az': 114}, 'shade': [1, .62], 'tune': {'elev': 26, 'az': 114, 'top': '#3577c6', 'horizon': '#dbe5ea', 'sun': '#ffeccb', 'hemiSky': '#e9eef2', 'hemiGround': '#9a9468', 'hemiI': 1.55, 'sunI': 2.9, 'exposure': 1.07}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'First light to a clear morning', 'clouds': 'Cloud on the Divide', 'rain': 'A nor’wester'}}
    S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': 1.0, 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1, 'flare': 2}; S['atmosphere'] = {'fogNearM': 16000, 'fogFarM': 190000, 'airDensity': 1.0e-5, 'airFalloff': .0018, 'haze': .06, 'air': .3}
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': .95, 'contrast': .07, 'warm': .14, 'lift': .02, 'sun': 1.12, 'sky': .97}, 'sky': {'clouds': .16, 'glow': .42, 'burst': 1}}
    S['suite']['clouds'] = .12
    for b in S['bridges']:
        if b['name'].startswith('Bush'): b['toM'] = 12333      # (its far bank lies a little skew)
    # the mountain, and the river it feeds
    S['sculptedRock'] = {'file': 'models/aoraki/rock.bin.gz', 'nearM': 9500, 'farM': 17500, 'reachM': 60000, 'overLand': True, 'phone': {'_crag': .32}}; S['braids'] = braids(); S['keepClear'] = True
    la, lo = ll(*plan.PEAK[:2]); S['sights'] = [{'name': 'Aoraki / Mount Cook', 'lat': round(float(la), 5), 'lon': round(float(lo), 5), 'topM': 3724, 'wideM': 5200}]
    S['summitLight'] = {'azDeg': 112, 'upDeg': 7, 'color': '#ff6f48', 'softM': 260, 'assets': 'none', 'rock': 'aoraki_peak', 'keys': [[0, 2500, 2.6], [1500, 2050, 2.7], [3200, 1450, 2.2], [5200, 900, .9], [6800, 700, 0]]}
    S['landPaint'] = {'file': 'textures/land/aoraki.webp', 'box': json.load(open(os.path.join(plan.ROOT, 'tools/aoraki/box.json'))), 'nearM': 5.2}; q = plan.TARN[9]; la, lo = W.at(q[0], q[1] * .8); S['stillLake'] = {'lat': la, 'lon': lo, 'fromM': 19980, 'toM': 20800, 'easeM': 60, 'ripple': .7, 'strong': .92}
    # the road: a chip-sealed country road, worn pale, a middle line and nothing else
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.16, 'warm': .03, 'pavedM': 6.8, 'centre': .95, 'edges': False, 'patches': .12}]}
    S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'guardwalls': [], 'culverts': {'fromM': 400, 'toM': 9600, 'minDepthM': 2.5, 'maxCount': 6}}; S['boards'] = [b for b in S['boards'] if b['atM'] < 25500]
    S['finishView'] = {'coastM': 22, 'brakeMps2': 2.8, 'side': 'right', 'bearingDeg': 354, 'pushM': 10, 'liftM': 7, 'pitchDeg': 9, 'arcM': 6, 'arcUpM': 3, 'clearM': 260}
    S['preview'] = {'positionM': 25200, 'camera': 'chase'}
