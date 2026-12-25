"""The scene's groundwork: which files it reads, its ground, its rivers, the way over its bridges, what of the shared Icelandic dressing stays."""
from jokulsarlon import land, plan, way as W
from jokulsarlon.squeeze import ll, ROOT
from jokulsarlon.surface import BOX


def braids():
    R = land.road_line(); out = []; look = {'Stigá': dict(channels=5, seed=5, flow=.7), 'Hrútá': dict(channels=8, seed=12), 'Fjallsá': dict(channels=4, seed=8, flow=1.), 'Svartá': dict(channels=1, seed=4, flow=1.)}
    for n, P in land.rivers(R).items(): out.append({'name': n, 'path': [[round(float(ll(x, y)[0]), 6), round(float(ll(x, y)[1]), 6), round(max(float(h) * .92, 21 if n == 'Svartá' else 0), 1), round(max(float(h) * .92, 21 if n == 'Svartá' else 0), 1)] for x, y, h, _ in P[::3]], **look[n]})
    out[0]['colors'] = {'gravel': '#6f6c69', 'water': '#8f989a'}; return out


def apply(S, api):
    END = api['END']; S['terrainBuild'] = {'note': 'built by tools/jokulsarlon/land.py'}; S['palette'].update(water='#48768a', shallowWater='#86aeb8', grass='#6f743c', meadow='#8a8450')
    S['places'] = {'buildingsM': 60, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.4}; S.pop('osm', None); S.pop('relief', None)
    S['landPaint'] = {'file': 'textures/land/jokulsarlon.webp', 'box': BOX, 'nearM': 3.9}; S['braids'] = braids(); S['vegetation'].update(forestDensity=.6, vergeDensity=.12, coverBoost=.45, cover=['lyng', 'lyng', 'blabar', 'lyng', 'strandrug', 'blabar']); S['suite'] = {**S['suite'], 'vergeCards': {**S['suite']['vergeCards'], 'density': .05, 'flowers': .01}}
    S['place'] = [p for p in S['place'] if p['asset'] == 'il_stika' and all(abs(p['atM'] - m) > 200 for m in (api['CAV'], api['LAG']))]; S['homes'].update(villages=[], place=[])
    S['coastRocks'] = False      # (no sea stacks on a beach of black sand)
