"""The fans where the road has room for them, a bear with her cubs at the wall, and what the route's text says."""
from . import plan, way
from .village import adder, people


def apply(S, api):
    R = S['raceDay']; base = R['crowd'][0]; END = way.END; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}; up = way.uphill
    R['crowd'] = [mk(4, 190, .7, 2, .85, 'Cârțișoara'), mk(plan.TERRACE[0], plan.TERRACE[1], .8, 2, .9, 'Bâlea Cascadă', sides='left'), mk(plan.CHALET[0], plan.CHALET[1], .5, 1, .88, 'Cabana', sides='right'), mk(29240, 29420, .8, 2, .94, 'Serpentinele', sides=up(29330)), mk(30450, END, 1.1, 2, .96, 'Bâlea Lac', sides='left')]
    R['barriers'] = [{'fromM': 0, 'toM': 192}, {'fromM': 30450, 'toM': END, 'sides': 'left'}]; S['noGantryM'] = [END - 40, END - 60]
    m = 18650; sd = up(m); S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': 8.5, 'kind': ['grizzly'], 'count': 1, 'spreadM': 1, 'walk': 0, 'scale': 1.25}, {'atM': m + 4, 'side': sd, 'lat': 8.2, 'kind': ['grizzlyCub'], 'count': 2, 'spreadM': 2, 'walk': .1, 'scale': 1.4}, {'atM': 29500, 'side': up(29500), 'lat': 15, 'kind': ['chamois'], 'count': 5, 'spreadM': 8, 'walk': .1, 'scale': 1.4}]
    S['life'].update(cows=[], moments=[], marmots=[]); S['noHerds'] = True
    S['boards'] = [b for b in S['boards'] if b['title'] not in ('Bâlea Cascadă',)]; S['verge']['rails'] = False; S['verge']['markers']['climbs'] = S['verge']['markers'].get('climbs', [])
    S['cables'] = {**S.get('cables', {}), 'lifts': True, 'power': False, 'move': True, 'cabinK': 1.7, 'cabinEveryM': 340, 'reachM': 5000}
    S['sights'] = [{'name': 'The ladder of bends', 'lat': way.at(27400)[0], 'lon': way.at(27400)[1], 'topM': 2010, 'wideM': 900}, {'name': 'Bâlea fall', 'lat': plan.ll(*plan.LIP)[0], 'lon': plan.ll(*plan.LIP)[1], 'topM': plan.TOP, 'wideM': 60}]
    S['description'] = 'The road over the Făgăraș mountains from the north, on a clear day in early autumn. Out of the Saxon street of Cârțișoara while mist still lies on the hay meadows, up beside the river, through golden beech and black spruce. Then a tunnel, and the Bâlea fall under its chalet; one more corner, and the cloud lifts off the whole ladder of hairpins at once. You ride every one of them, to the lake under the peaks at 2,034 m.'
