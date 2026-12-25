"""The ledge: one lane, living rock on one side and nothing on the other."""
from . import way

ON = (2080, 26880)
WALL = (18385, 19030)      # the great wall over San Juan: a hundred metres straight up from the road


def apply(S, api):
    END = api['END']
    P = S['place']; P[:] = [q for q in P if q['asset'] not in ('an_helechos', 'an_bejucos', 'an_apacheta', 'an_piedras')]      # (what hung on the old cut: the rock grows its own plants now)
    S['road']['narrow'] = {'k': .64, 'keep': [[0, 330], [26960, way.END]], 'easeM': 90}
    S['ledge'] = [{'fromM': ON[0], 'toM': ON[1], 'benchM': 6.4, 'outM': 2.0, 'even': True, 'wall': 2.3, 'wallM': 60, 'drop': 2.6, 'dropM': 80, 'backM': [16, 33], 'off': [[22725, 22985]], 'soft': [[4050, 4150], [5380, 5730], [8240, 8470], [11600, 11760], [19930, 20350], [20760, 20870], [22570, 22660]]}]
    S['ledgeRock'] = {'spans': [[ON[0] + 20, ON[1] - 20]], 'footM': 4.25, 'edgeM': 3.75, 'maxM': 13, 'tall': [[*WALL, 40], [6180, 6420, 20], [9860, 10160, 19], [15080, 15420, 20], [24300, 24700, 20]], 'deepM': 34, 'color': '#33372f', 'color2': '#565a4c', 'green': ['#2a4716', '#6c8c32'], 'plants': 1, 'seed': 7,
                      'roofs': [{'fromM': 11352, 'toM': 11408, 'highM': 8.5, 'outM': .6}, {'fromM': 18622, 'toM': 18722, 'highM': 12, 'outM': 1.9}]}
    # the stone changes with the height: dry and ochre over the fruit gardens, thick with fern in the gorge, black and bare at the great wall, soft with moss in the cloud, golden above it
    S['ledgeRock']['chapters'] = [[0, {'tint': '#d8b48a', 'grow': -.16, 'plants': .55, 'vines': .12}], [6150, {'tint': '#d6d4c8', 'grow': -.02, 'plants': .9}], [9450, {'tint': '#b9c4ae', 'grow': .15, 'plants': 1.45, 'vines': .36}], [13900, {'tint': '#a9b2b0', 'grow': .04, 'plants': 1.1, 'vines': .30}],
                                  [17500, {'tint': '#8d9496', 'grow': -.13, 'plants': .6, 'vines': .30}], [19350, {'tint': '#b4bda6', 'grow': .24, 'plants': 1.25, 'vines': .42, 'red': .10}], [23500, {'tint': '#e0c49a', 'grow': -.08, 'plants': .8, 'vines': .10, 'red': .55}]]
    S['ledgeRock']['roofs'] += [{'fromM': 7925, 'toM': 7985, 'highM': 9, 'outM': .3}, {'fromM': 16800, 'toM': 16846, 'highM': 9.5, 'outM': 3.1}, {'fromM': 21848, 'toM': 21900, 'highM': 9, 'outM': .8}]
    S['raceDay'].update(kmToGo=[], flammeRouge=False); S['noGantryM'] = [13860, 14000, 14220]; S['noStartGantryM'] = [13860, 14000]      # (their feet stood in the drop)
    S['qcAccept'].append({'check': 'road-floating', 'fromM': 2000, 'toM': END, 'why': 'one lane: the road that is drawn ends 2.2 m from its middle (scene road.narrow), on the ledge; the check looks for ground under a road of seven metres'})
    S['ledgeRock']['level'] = [[a - 14, b + 14] for a, b in S['ledge'][0]['soft']]
    S['ledgeRock']['lip'] = 1.9
    S['ledgeRock']['gaps'] = [[22778, 22838]]      # (the Río Carmen's own hollow: grass and low walls)
