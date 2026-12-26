"""The fans: in the villages, at Weisser Knott, at Franzenshöhe and on the last bends, on the hill's side where there is ground to stand on (the platforms of the bends have people of their own: bends.py)."""
from . import way, BENDS


def runs(a, b):      # stretches between the bends with the hill on one side
    marks = [a, *[m for m in BENDS if a < m < b], b]
    for p, q in zip(marks, marks[1:]):
        p, q = p + (17 if p != a else 0), q - (17 if q != b else 0)
        if q - p > 14: n = round(q - p); yield p, p + n + (2 if n % 6 == 0 else 0), way.uphill((p + q) / 2)


def apply(S, api):
    R = S['raceDay']; C = {c['name']: c for c in R['crowd']}; base = C['Prato allo Stelvio']; END, FIN = way.END, R['finishM']; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': round(a, 1), 'toM': round(b, 1), 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    R['crowd'] = [mk(4, 188, .9, 2, .82, 'Prato allo Stelvio'), mk(6530, 6640, .5, 1, .84, 'Gomagoi'), mk(10370, 10470, .7, 2, .87, 'Trafoi'), mk(14470, 14581, .6, 2, .88, 'Weisser Knott'), mk(17600, 17800, .8, 2, .92, 'Franzenshöhe', sides='left' if way.uphill(17700) == 'left' else 'right')]
    R['crowd'] += [mk(a, b, 1.05, 2, .97, 'Gli ultimi tornanti', sides=sd) for a, b, sd in runs(23470, 24030)] + [mk(24032, END, 1.4, 3, .98, 'Arrivo')]
    R['barriers'] = [{'fromM': 0, 'toM': 190}, {'fromM': 24030, 'toM': END}]; R['paint'] = [{**q} for q in R['paint'] if not 19000 < q['fromM'] < 22700] + [{'fromM': 20330, 'toM': 20560, 'perKm': 28, 'words': .85}, {'fromM': 22420, 'toM': 22690, 'perKm': 28, 'words': .85}]; R['paint'].sort(key=lambda q: q['fromM'])
    R['flags'] = [['v', '#008c45', '#f4f5f0', '#cd212a'], ['h', '#f2efe6', '#c8322a'], ['v', '#008c45', '#f4f5f0', '#cd212a'], ['h', '#f0a0b8', '#f2efe6', '#f0a0b8'], ['h', '#e8437c', '#f7c14a']]      # (Italy; Tyrol's white and red; the race's pink; rose and gold for the bends: none of them another country's)
