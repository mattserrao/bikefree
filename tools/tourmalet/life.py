"""Race day where the road has room for it, vultures over the gorge, marmots by the wall, boards that face the rider, and what the route's text says."""
from . import BENDS, plan, way
from .village import adder, people


def apply(S, api):
    it = adder(S); R = S['raceDay']; base = R['crowd'][0]; END = way.END; up = way.uphill; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    R['crowd'] = [mk(4, 190, .8, 2, .85, 'Luz-Saint-Sauveur'), mk(7112, 7352, .8, 2, .9, 'Barèges'), mk(plan.SKI[0] + 2, plan.SKI[1] - 2, .7, 1, .9, 'Super-Barèges', sides=up(11260))]
    marks = [17290, 17955, 18330, 18560]; R['crowd'] += [mk(a + 18, b - 18, 1.0, 2, .95, 'Derniers lacets', sides=up((a + b) / 2)) for a, b in zip(marks, marks[1:])] + [mk(18566, END, 1.3, 3, .98, 'Col du Tourmalet')]
    R['floors'] = [[a, b, s, .125, True] for a, b in ((4, 470), (6930, 7470)) for s in (-1, 1)]      # (they stand on the pavement)
    R['flags'] = [['v', '#0055a4', '#f4f5f0', '#ef4135'], ['h', '#2f7a4a', '#f2cf1c'], ['v', '#0055a4', '#f4f5f0', '#ef4135'], ['h', '#f2cf1c', '#1f4f9a']]      # (France; two of the fans' own: none of them another country's)
    R['barriers'] = [{'fromM': 0, 'toM': 192}, {'fromM': 7110, 'toM': 7354}, {'fromM': 18560, 'toM': END}]; S['noGantryM'] = [END - 40, END - 60]
    for m, n in ((14630, 6), (15070, 5), (15260, 5), (15440, 5), (16600, 6), (16930, 7), (17275, 7)): people(S, (m + 22, up(m + 22), [6, 8], 10, n, 'cheer', 'road')); it(f'tm_drapeau{m % 3}', m + 26, up(m + 26), 9.5)
    for m in (15090, 16960, 17650, 18060): it('tm_tente', m, up(m), 13)
    for m in (17690, 18200): it('tm_buvette', m, up(m), 9.5)
    for m, sd, l, u, r in ((8690, 'left', 55, 24, 1.4), (8760, 'left', 95, 38, 1.1), (17560, 'right', 80, 4, 1.2), (17500, 'right', 130, 16, 1.0)): S['roadKit']['items'].append({'asset': 'sv_geier', 'atM': m, 'side': sd, 'lat': l, 'y': round(way.h(m) + u, 2), 'foot': False, 'spin': {'rpm': r, 'axis': 'y'}})      # (vultures over the gorge and over the great bowl)
    S['life'].update(cows=[], sheep=[], moments=[], marmots=[]); S['noHerds'] = True; S['people'] = {'tempC': 22}
    S['boards'] = [{**b, 'front': True, **({'atM': 486} if b['atM'] == 60 else {})} for b in S['boards']]
    S['cables'] = {**S.get('cables', {}), 'power': False, 'lifts': True, 'move': True}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Clear July day', 'clouds': 'Clouds on the peaks', 'rain': 'Mountain rain'}, 'bankTop': 45, 'bank': .6}
    S['description'] = 'The giant of the Pyrenees, from the west, on a clear July day. Out of Luz-Saint-Sauveur between its slate roofs, up beside the white water of the Bastan to the spa street of Barèges, through the last pines under the avalanche walls. Then the trees stop: bare pasture, the whole last climb standing ahead of you, a flock crossing the road, and the Pic du Midi with its observatory over the final bends to the pass at 2,115 m.'
