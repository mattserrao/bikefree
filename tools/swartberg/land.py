"""The open land: the mountains without drawn ribs, dry scrub and stones, the stream of the pocket."""
from . import plan as P, way as W


def apply(S, api):
    S['relief'] = {'amount': 0, 'drama': .3, 'sharpen': .8, 'gullyM': 400, 'depth': .2, 'clearM': [45, 260]}      # (the survey's own ridges: the ribs drawn on them were the upright flutes on every far cliff)
    S['place'][:] = [api['put']('za_windpomp', m, sd, l, clearM=8, unlessBuilt=6) for m, sd, l in ((2330, 'left', 26), (4760, 'left', 34), (5300, 'right', 28), (6330, 'left', 24))] + [api['pinned']('za_kerk', -33.227293, 22.030189, 250, clearM=13)]; S['kits'] = ['models/kaap/swartberg.json']; S['places']['lanes'] = False; S['keepClear'] = True
    S['mountainRoad'].pop('culverts', None); S['mountainRoad']['guardwalls'] = []; S['verge']['debris'] = [{'fromM': 7800, 'toM': 10560, 'density': .3}]
    S['places']['none'] = [[-33.227293, 22.030189, 18], *[[*W.ll7(*W.pos(m)), 72] for m in range(860, 7300, 90)], [-33.300682, 22.055283, 30], [-33.345211, 22.035908, 30], [-33.3459, 22.0389, 60]]      # (the map's few plain boxes by the road: the village's cottages and the farms stand there now; python3 tools/drop_houses.py swartberg)
    V = S['vegetation']; V['zones'].update(bands=[{'mix': {'soetdoring': 1}}], broadleaf={'soetdoring': 1}); V.update(forestDensity=.05, vergeDensity=.55, treeScale=[.8, 1.1]); S['treeTileM'] = 640; S['treeRows'] = []
    from .paint import BOX; S['landPaint'] = {'file': 'textures/land/swartberg.webp', 'box': BOX, 'dry': True}
    r = P.stream(); S['streams'] = [{'name': 'Eerstewater', 'path': [W.ll7(q[0], q[1]) for q in r[::-1][::2]], 'widthM': 6, 'minRoadM': 0, 'roadKeepM': 9, 'belowRoadM': 1, 'bedM': .5, 'color': '#54705f', 'bank': '#a98a6a', 'beck': .5}]
