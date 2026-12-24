"""What is built: the tunnel through its knoll, the platforms over the drop, boards that face the rider, the finish."""
from . import foss, way


def apply(S, api):
    P, put, pinned, FIN, END = S['place'], api['put'], api['pinned'], api['FIN'], api['END']
    S['mountainRoad']['guardwalls'] = [{**g, 'minRunM': 40, 'footRock': True, 'footM': 15} for g in S['mountainRoad']['guardwalls']]; P[:] = [q for q in P if q['asset'] != 'no_mur']
    # room to see the fall and its pool past the crowd on the inside of the bend
    for k, step in (('crowd', 31), ('barriers', 34)):
        L = S['raceDay'][k]; q = next(c for c in L if 16230 < c['fromM'] < 16240); L.insert(L.index(q) + 1, {**q, 'fromM': 16285, 'toM': 16285 + step, 'sides': 'right'}); q['toM'] = 16285
    for c in S['raceDay']['crowd']:
        if c['fromM'] in (9884, 18830): c['toM'] -= 1
    S['raceDay']['crowd'][0]['toM'] = 178      # (a stretch that six metres go into shows nobody)
    S['mountainRoad']['guardwalls'] = [{**g, 'gaps': [{'fromM': 16322, 'toM': 16364, 'side': 1}, {'fromM': 16333, 'toM': 16364, 'side': -1}]} for g in S['mountainRoad']['guardwalls']]
    B = S['vegetation']['zones']['bands']      # (more pine among the birch all the way in, the wood at km 8 still the darkest)
    for b in B:
        if b.get('maxM') == 34: b['mix'] = {'furu': .5, 'bjork': .4, 'rogn': .1}
        if b.get('maxM') == 43: b['mix'] = {'older': .35, 'furu': .4, 'bjork': .25}
        if b.get('maxM') == 125: b['mix'] = {'bjork': .5, 'furu': .4, 'rogn': .1}
        if b.get('maxM') == 200: b['mix'] = {'bjork': .42, 'furu': .43, 'rogn': .15}
    for c in S['raceDay']['crowd']:      # (clear of the red kilometre's arch)
        if c['name'] == 'Bispesvingen': c['toM'] = 18236
    t = S['mountainRoad']['tunnels'][0]; t.update(hewn={'lampM': 18, 'glow': .6, 'frame': '#74776f'}, rock=['#565b5b', '#626766', '#4d5252'])
    for b in S['boards']: b['front'] = True
    P[:] = [q for q in P if not (q['asset'] == 'no_plattform')]
    P += [put('no_plattform', 18640, 'left', 17, rot=180, roadYM=-.5, clearM=6, keep=True, overRoad=True), put('no_plattform', 18935, 'left', 18, rot=170, roadYM=-.6, clearM=6, keep=True, overRoad=True)]
    for q in S['paving']: q['mesh'] = False; q['town'] = False
    S['places']['none'] = S['places']['none'] + [[*way.at(60, 20.2), 6]]      # (a house whose porch stood at the kerb; python3 tools/drop_houses.py trollstigen)
    for q in P:
        if q['asset'] == 'no_stigbru': q['asset'] = 'tr_stigbru'
    for b in S['bridges']:
        if b.get('style') == 'quay': b['sinkM'] = .32
    S['bridgeColors']['structure'] = '#474846'
    S['hairpinWalls'].update(minDropM=2.4, color='#5b605e', courses=True)
    S['andenes'].update(zones=[[0, 122]], frontM=7)      # (pavements in the station street only; past it the forecourts lay as torn slabs in the grass)
    S['places']['lanes'] = False
    S['raceDay']['paint'] = [q for q in S['raceDay']['paint'] if q['fromM'] not in (16375, 18830)] + [{'fromM': 18840, 'toM': 19100, 'perKm': 28, 'words': .85}]
    S['finishView'].update(bearingDeg=20, side='right', liftM=9, pushM=6, pitchDeg=5)
