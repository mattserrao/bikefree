"""The scene's groundwork: which files it reads, what of the shared Icelandic dressing stays, the rails."""
from dynjandi.surface import BOX

# where a rail stands, and only there: [from, to, side]: the outer edge of a bend or a drop
RAILS = []


def apply(S, api):
    S['terrainBuild'] = {'note': 'built by tools/dynjandi/land.py'}; S['palette'].update(water='#3d5f72', shallowWater='#7c9aa2', grass='#747a40', meadow='#8a8850')
    S['places'] = {'buildingsM': 60, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 20, 'trimM': 5.4}; S.pop('osm', None); S.pop('relief', None)
    S['landPaint'] = {'file': 'textures/land/dynjandi.webp', 'box': BOX, 'nearM': 3.3}
    Z = S['vegetation']['zones']; Z['bands'] = [{'mix': {'bjork': .9, 'dwarfbirch': .1}}]; Z['broadleaf'] = Z['conifer'] = Z['alpine'] = {'bjork': .8, 'dwarfbirch': .2}; Z['crowns']['bjork'] = [2.2, 2.6]
    S['vegetation'].update(treeScale=[.75, 1.25], forestDensity=.7, vergeDensity=.18, coverBoost=.6); S['suite'] = {**S['suite'], 'vergeCards': {**S['suite']['vergeCards'], 'density': .08, 'flowers': .02}}
    S['rocks'] = {**S['rocks'], 'crags': 0}; S['mountainRoad']['guardwalls'] = []; S['coastRocks'] = False
    S['place'] = [p for p in S['place'] if p['asset'] == 'il_stika']
