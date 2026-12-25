"""The red rock: walls and towers for the scene's "columnRock" (js/world/toolbox/landscape/column-rock.js), from plan.py."""
from . import plan, way


def apply(S, api):
    walls = []
    for i, (name, line) in enumerate(plan.walls()): walls.append({'line': [[*way.latlon(x, z), h] for x, z, h in line], 'seed': 5 + i * 13, 'clefts': (88, 104, 96, 82, 110, 60, 78, 84, 92, 70, 76)[i % 11], 'rough': .9 if name.startswith('gorge') else .6, 'row': 1.5 if name.startswith('gorge') else 1.15})
    F, C = plan.FISCHER, plan.CENTRAL
    S['columnRock'] = {'walls': walls, 'towers': [
        {'at': list(way.at(F['m'], F['right'])), 'highM': F['high'], 'wideM': F['wide'], 'deepM': F['deep'], 'turnDeg': 60, 'tops': [[-.10, 0, 1, .62], [.44, .10, .80, .46], [-.66, -.08, .58, .44]], 'seed': 3},
        {'at': list(way.at(C['m'], C['right'])), 'highM': C['high'], 'wideM': C['wide'], 'deepM': C['deep'], 'turnDeg': 100, 'tops': [[.10, .05, 1, .52], [-.40, .10, .80, .42], [.64, -.12, .55, .40], [-.76, -.2, .36, .36]], 'seed': 11},
        *[{'at': list(way.at(m, r)), 'highM': h, 'wideM': w, 'deepM': d, 'turnDeg': (m * 47) % 180, 'tops': [[[-.25, 0, 1, .42], [.45, .15, .68, .40], [-.75, -.2, .38, .3]], [[.2, .1, 1, .36], [-.5, 0, .55, .42], [.72, -.1, .42, .3]], [[-.55, 0, .82, .34], [.35, 0, 1, .34], [0, .3, .5, .5]]][i % 3], 'seed': 60 + i * 9} for i, (m, r, h, w, d) in enumerate(plan.KOPJES)]],
        'color': '#7c4434', 'color2': '#9d6b50', 'fresh': '#b27a52', 'stain': '#3c2822', 'dust': '#8f6348', 'grass': '#7d6c38', 'reachM': 3600}
    top = lambda q: round(way.ele(q['m']) + q['high'] - 2, 1); W = max(walls[:4], key=lambda w: max(p[2] for p in w['line'])); la, lo, h = max(W['line'], key=lambda p: p[2])
    S['sights'] = [{'name': 'Fischer’s Tower', 'lat': way.at(F['m'], F['right'])[0], 'lon': way.at(F['m'], F['right'])[1], 'wideM': F['wide'], 'topM': top(F)}, {'name': 'The red walls', 'lat': la, 'lon': lo, 'wideM': 400, 'heightM': h}, {'name': 'Central Tower', 'lat': way.at(C['m'], C['right'])[0], 'lon': way.at(C['m'], C['right'])[1], 'wideM': C['wide'], 'topM': top(C)}]
