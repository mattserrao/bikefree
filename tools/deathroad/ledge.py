"""The ledge: one lane, living rock on one side and nothing on the other."""
from . import way

ON = (2080, 26880)
WALL = (18385, 19030)      # the great wall over San Juan: a hundred metres straight up from the road


def apply(S, api):
    P = S['place']; P[:] = [q for q in P if q['asset'] not in ('an_helechos', 'an_bejucos', 'an_apacheta', 'an_piedras')]      # (what hung on the old cut: the rock grows its own plants now)
    S['road']['narrow'] = {'k': .64, 'keep': [[0, 330], [26960, way.END]], 'easeM': 90}
    S['ledge'] = [{'fromM': ON[0], 'toM': ON[1], 'benchM': 6.4, 'outM': 3.4, 'even': True, 'wall': 2.3, 'wallM': 60, 'drop': 2.6, 'dropM': 80, 'backM': [16, 33]}]
    S['ledgeRock'] = {'spans': [[ON[0] + 20, ON[1] - 20]], 'footM': 4.25, 'edgeM': 3.75, 'maxM': 13, 'tall': [[*WALL, 40], [6180, 6420, 20], [9860, 10160, 19], [15080, 15420, 20], [24300, 24700, 20]], 'deepM': 34, 'color': '#33372f', 'color2': '#565a4c', 'green': ['#2a4716', '#6c8c32'], 'plants': 1, 'seed': 7,
                      'roofs': [{'fromM': 11352, 'toM': 11408, 'highM': 8.5, 'outM': .6}, {'fromM': 18622, 'toM': 18722, 'highM': 12, 'outM': 1.9}]}
    V = S['vegetation']; V['zones'].update(steep=[1.7, 2.6], maxSlope=2.2); V['windows'] = {'everyM': 300, 'lengthM': 290, 'reachM': 30, 'downhill': True, 'downhillM': 30, 'keep': .04}      # (nothing stands between the saddle and the drop; below that the forest is whole)
