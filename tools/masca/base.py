"""What goes and what is set for the whole ride: the map's blank blocks (none.json), the older scene's loose things, the light for phones and the weather's names (the engine's light is in js/engine/routes.js "masca"), the road's surface, green in place of town grey."""
import json, os
from . import way as W
TIGHT = (1662, 1838, 2148, 2998, 3112, 3258, 3412, 3772, 3902, 4378, 4522, 6648)      # the innermost point of each hairpin: a wall laid round it folds into itself
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    END = api['END']; S['places'].update(none=json.load(open(os.path.join(HERE, 'none.json'))), lanes=False); S['homes'].update(villages=[], place=[], fields=[]); S['place'] = []; S['kits'] = ['models/nextregions/canarias.json', 'models/italia/kit.json', 'models/masca/rock.json']; S['placeReachM'] = {f'mc_{n}_aguja': r for n, r in (('catana', 9000), ('grande', 5000), ('mediana', 3500), ('menuda', 2000), ('ancha', 2500))}; S['keepClear'] = True; S['roadStub'] = {'lengthM': 4}; S.pop('qcAccept', None)
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Late sun on the cliffs', 'clouds': 'Trade-wind cloud', 'rain': 'A shower off the Atlantic'}}
    S['weather']['mist'] = {'fromM': 9980, 'rampM': 480, 'toM': 12060, 'fadeM': 420, 'amount': .5, 'closeM': 190, 'grey': .12}
    S['lighting'].update(sun={'elev': 23, 'az': 286}); S['lighting']['tune'].update(sun='#ffdca4', horizon='#ecdcc2', sunI=1.42)
    S['paving'] = []; S['frontRow'] = {'sets': []}; S.pop('poles', None); S['cables'] = {'lifts': False, 'power': False}
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.14, 'warm': .04, 'pavedM': 5.6, 'centre': 0, 'patches': .2, 'edges': False, **o}
    S['road']['zones'] = [z(0, 340, pavedM=7, surface='fresh', patches=0), z(340, 10400), z(10400, 12380, surface='patched', tone=1.0, patches=.35), z(12380, 12680, pavedM=7, patches=0), z(12680, 12900, centre=1), z(12900, 13340, pavedM=7, patches=0), z(13340, 15860, centre=1), z(15860, 16350, pavedM=7, patches=0), z(16350, 20840, centre=1, surface='fresh', patches=0), z(20840, 22100, pavedM=7, surface='fresh', patches=0), z(22100, END, centre=1, surface='fresh', patches=0)]
    G = S['mountainRoad']['guardwalls'][0]; ST = ['#a08a70', '#8d775f', '#7c6753']; L = lambda a, b, **o: {**G, 'fromM': a, 'toM': b, 'stones': ST, **o}
    S['mountainRoad']['guardwalls'] = [L(900, 4900), L(5210, 5840), L(6010, 7170), L(7320, 12380), L(13360, 15840, dropM=3.5), L(16380, 20820, dropM=3), L(22130, 23180, dropM=2.2)]; S['hairpinWalls'].update(color='#8d775f', skip=[[m - 17, m + 17] for m in TIGHT])
    for w in S['mountainRoad']['guardwalls']: w.update(hairpins=False, minRunM=40)
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((1370, 5460, 80), (5820, 6020, 30), (6380, 6700, 70), (7100, 8250, 60), (9780, 10060, 60), (12380, 13360, 34), (13360, 15400, 70), (15840, 16360, 36), (16700, 18100, 40), (20820, 22120, 30), (22120, END, 120))]
    Z = S['vegetation']['zones']; Z['broadleaf'] = {'palmizio': .7, 'cardonero': .3}; Z['conifer'] = {'palmizio': .6, 'drago': .4}
    S['vegetation'].update(forestDensity=.26, coverBoost=1.7)
