"""The scene's groundwork: which files it reads, its ground, its rivers, the light's few settings in the scene, what of the shared Icelandic dressing stays."""
from vik import land, plan
from vik.squeeze import ll, ROOT
from vik.surface import BOX


def braids():
    R = land.road_line(); out = []; look = {'Skógá': dict(channels=1, seed=4, flow=1.), 'Kverná': dict(channels=1, seed=9, flow=1.), 'Jökulsá': dict(channels=7, seed=12)}
    for n, P in land.rivers(R).items(): out.append({'name': n, 'path': [[round(float(ll(x, y)[0]), 6), round(float(ll(x, y)[1]), 6), round(float(h) * .92, 1), round(float(h) * .92, 1)] for x, y, h, _ in P[::3]], **look[n]})
    out[0]['colors'] = {'gravel': '#4a4845', 'silt': '#383634', 'water': '#7f959a', 'bank': '#3f4a22'}; return out


def apply(S, api):
    S['terrainBuild'] = {'note': 'built by tools/vik/land.py'}; S['palette'].update(water='#48768a', shallowWater='#86aeb8', grass='#66763a', meadow='#7d8a46')
    S['places'] = {'buildingsM': 60, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.4}; S.pop('osm', None); S.pop('relief', None)
    S['landPaint'] = {'file': 'textures/land/vik.webp', 'box': BOX, 'nearM': 3.9}; S['braids'] = braids(); S['vegetation'].update(forestDensity=.6, vergeDensity=.14, coverBoost=.45, cover=['lyng', 'blabar', 'lyng', 'strandrug', 'blabar']); S['suite'] = {**S['suite'], 'vergeCards': {**S['suite']['vergeCards'], 'density': .06, 'flowers': .012}}
    S['place'] = [p for p in S['place'] if p['asset'] == 'il_stika' and all(abs(p['atM'] - m) > 160 for m in (0, 550, 2120, 5540)) and p['atM'] < 18800]; S['homes'].update(villages=[], place=[], fields=[])
    S['coastRocks'] = False      # (the stacks and the arch are models of their own)
