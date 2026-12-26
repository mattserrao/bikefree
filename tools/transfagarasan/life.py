"""The fans where the road has room for them, a bear with her cubs at the wall, and what the route's text says."""
from . import plan, way
from .village import adder, people


BEAR = next((round(q[0]), s) for m in range(18000, 22300, 40) for s in ('left', 'right') for q in [way.level(m, s, 6.8, 2.6, 16, .9, 3)] if q and q[1] < 9.4)      # (level grass right beside the road)
def apply(S, api):
    R = S['raceDay']; R['mild'] = True; base = R['crowd'][0]; END = way.END; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}; up = way.uphill
    R['crowd'] = [mk(4, 190, .7, 2, .85, 'Cârțișoara'), mk(plan.TERRACE[0], plan.TERRACE[1], .8, 2, .9, 'Bâlea Cascadă', sides='left'), mk(plan.CHALET[0], plan.CHALET[1], .5, 1, .88, 'Cabana', sides='right'), mk(29240, 29420, .8, 2, .94, 'Serpentinele', sides=up(29330)), mk(30450, END, 1.1, 2, .96, 'Bâlea Lac', sides='left')]
    R['barriers'] = [{'fromM': 0, 'toM': 192}, {'fromM': 30450, 'toM': END, 'sides': 'left'}]; S['noGantryM'] = [{'start': 22700}, END - 40, END - 60]
    m, sd = BEAR; turn = lambda a: round((way.head(m) + (a if sd == 'right' else -a)) % 360); S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': 6.6, 'kind': ['brownBear'], 'count': 1, 'spreadM': .5, 'walk': 0, 'scale': 1.45, 'faceDeg': turn(-118)}, {'atM': m + 4, 'side': sd, 'lat': 6.8, 'kind': ['brownBearCub'], 'count': 2, 'spreadM': 1.8, 'walk': 0, 'scale': 1.6, 'faceDeg': turn(-100)}, {'atM': 29500, 'side': up(29500), 'lat': 15, 'kind': ['chamois'], 'count': 5, 'spreadM': 8, 'walk': .1, 'scale': 1.4}]
    S['people'] = {'tempC': 9}; S['life'].update(cows=[], moments=[], marmots=[]); S['noHerds'] = True
    S['boards'] = [b for b in S['boards'] if b['title'] not in ('Bâlea Cascadă',)]; S['verge']['rails'] = False; S['verge']['markers']['climbs'] = S['verge']['markers'].get('climbs', [])
    S['cables'] = {**S.get('cables', {}), 'lifts': True, 'power': False, 'move': True, 'cabinK': 1.7, 'cabinEveryM': 340, 'cabinLook': 'glass', 'reachM': 5000}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Autumn mist to a clear afternoon', 'clouds': 'Cloud on the ridge', 'rain': 'Cold rain'}, 'mist': {'fromM': -900, 'rampM': 600, 'toM': 2600, 'fadeM': 3600, 'amount': .5, 'grey': .25}}
    # the phones' older world: the same autumn
    S['palette'].update(grass='#868a48', meadow='#998e4c', forest='#5a5230', canopy='#8a6a30', shrub='#8a5c32', hay='#b59a55', farmland='#a08f52', turfNeutral=.35); S['suite']['trees'].update(fag0='psugar', fag1='predoak', paltin0='pginkgo', paltin1='pelm', ash0='pelm', ash1='pelm', oak0='pginkgo', oak1='pelm'); S['suite']['treesNote'] = 'early October: beech gold and copper, sycamore maple yellow, spruce dark'
    if S['suite'].get('vergeCards'): S['suite']['vergeCards'].update(tint=['#8a9150', '#a39250', '#7a8248', '#a98a3e'])
    S['lighting']['tune'].update(sun='#fff0dc')
    S['sights'] = [{'name': 'The ladder of bends', 'lat': way.at(27400)[0], 'lon': way.at(27400)[1], 'topM': 2010, 'wideM': 900}, {'name': 'Bâlea fall', 'lat': plan.ll(*plan.LIP)[0], 'lon': plan.ll(*plan.LIP)[1], 'topM': plan.TOP, 'wideM': 60}]
    S['description'] = 'The road over the Făgăraș mountains from the north, on a clear day in early autumn. Out of the Saxon street of Cârțișoara while mist still lies on the hay meadows, up beside the river, through golden beech and black spruce. Then a tunnel, and the Bâlea fall under its chalet; one more corner, and the cloud lifts off the whole ladder of hairpins at once. You ride every one of them, to the lake under the peaks at 2,034 m.'
