"""What goes and what is set for the whole ride: the map's blocks in the port (none.json), the older scene's loose things, the light for phones and the weather's names (the engine's light is in js/engine/routes.js "sacalobra"), the road's surface, its parapets on the open stretches."""
import json, os
from . import land, way as W
HERE = os.path.dirname(os.path.abspath(__file__)); STONES = ['#cfc4a8', '#bfb397', '#dbd1b8']


def apply(S, api):
    END, FIN = api['END'], api['FIN']; f = os.path.join(HERE, 'none.json'); S['places'].update(none=json.load(open(f)) if os.path.exists(f) else [], lanes=False); S['place'] = []; S['keepClear'] = True; S['placeReachM'] = {}
    S['paving'] = []; S['verge']['debris'] = []; S['cables'] = {'lifts': False, 'power': False}; S.pop('poles', None)
    S['lighting'].update(sun={'elev': 33, 'az': 113}); S['lighting']['tune'].update(sun='#ffe9c4', horizon='#d6e4ea')
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear May morning', 'clouds': 'Cloud on the Tramuntana', 'rain': 'A shower over the rock'}}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.26, 'warm': .16, 'pavedM': 5.8, 'centre': 0, 'patches': .15, 'edges': False, **o}
    S['road']['zones'] = [z(0, 420, tone=1.2, patches=0), z(420, 5400), z(5400, 9180, surface='fresh', tone=1.16, patches=.05), z(9180, 9720, tone=1.3), z(9720, END, surface='fresh', tone=1.16, patches=0)]
    for b in S['boards']: b['front'] = True
    S['groundMesh'].update(fineCells=48)
    # the parapet on the open side wherever no terrace wall stands (snake.py)
    G = S['mountainRoad']['guardwalls'][0]; L = lambda a, b, **o: {**G, 'fromM': a, 'toM': b, 'stones': STONES, 'hairpins': False, 'minRunM': 30, 'dropM': 2.5, **o}
    S['mountainRoad']['guardwalls'] = [L(1250, 2150), L(2310, 5900)]
    S['palette'].update(grass='#a89a68', meadow='#b3a573', shrub='#74764a', hay='#bcae74')
    Z = S['vegetation']['zones']; Z['broadleaf'] = {'olivo': .6, 'encina': .4}; S['vegetation'].update(forestDensity=.30, coverBoost=1.2)
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 260, 110), (2620, 2760, 70), (5950, 7120, 46), (7150, 9720, 60), (9720, END, 90))]
