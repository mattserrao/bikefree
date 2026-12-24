"""The road after the plough: a running snowbank on both sides (js/world/toolbox/roadside/snow-banks.js) where single heaps lay sunk in the ground, open at the villages' crowds."""


def apply(S, api):
    S['place'][:] = [p for p in S['place'] if p['asset'] not in ('no_broyte', 'no_broyteb')]
    crowd = [[c['fromM'] - 8, c['toM'] + 8] for c in S['raceDay']['crowd']]
    S['mountainRoad']['ploughed'] = {'fromM': 0, 'toM': api['END'] - 2, 'highM': .8, 'skip': crowd}
    S['mountainRoad']['guardwalls'] = [{**g, 'tidy': True, 'joined': True, 'minRunM': 30} for g in S['mountainRoad']['guardwalls']]
