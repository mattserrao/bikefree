"""What is built: the tunnel through its knoll, the platforms over the drop, boards that face the rider, the finish."""
from . import foss, way


def apply(S, api):
    P, put, pinned, FIN, END = S['place'], api['put'], api['pinned'], api['FIN'], api['END']
    S['mountainRoad']['guardwalls'] = [{**g, 'minRunM': 40, 'footRock': True} for g in S['mountainRoad']['guardwalls']]; P[:] = [q for q in P if q['asset'] != 'no_mur']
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
