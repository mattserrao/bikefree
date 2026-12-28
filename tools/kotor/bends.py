"""The mountain wall (km 3.2–15.2): limestone where the road is cut in, laid stone between the legs, and something to ride to at every other bend."""
import json, os
from . import way as W
ST = ['#c3bfb2', '#b1ad9f', '#cfcbbf', '#a39f92']


def apply(S, api):
    put = api['put']; P = S['place']; L = json.load(open(os.path.join(W.HERE, 'land.json')))
    S['rockCuts'] = [dict(fromM=a, toM=b, side=s, color='#a8a496', color2='#cac6b9', deepM=.7, bedM=1.35, jointM=4.6, backM=8, maxM=(6, 8, 7)[i % 3] if a < 5000 else (8, 11, 6.5, 10)[i % 4], footM=7.4, wet=.12, seed=i) for i, (a, b, s) in enumerate([[a, min(b, 14900) if s == 'right' and a < 14900 else b, s] for a, b, s in L['cuts']]) if not (s == 'right' and 14900 <= a < 15180)]
    S['groundMesh']['easeM'] = [7, 15]
    S['mountainRoad']['guardwalls'] = [{**g, 'stones': ST, 'minRunM': 18, 'segmentM': 2.6, 'openingM': .015, 'hairpins': False, 'footRock': True, 'footM': 4, 'gaps': [{'fromM': 4060, 'toM': 4112}], 'fromM': max(g['fromM'], 470)} for g in S['mountainRoad']['guardwalls']]
    S['hairpinWalls'] = {'minDropM': 1, 'parapetM': .42, 'color': '#cdc7b7', 'courses': True, 'skip': [[0, 700], [4060, 4118], [15300, W.END]]}
    old = ('kt_telescope', 'kt_austro', 'it_muretto'); P[:] = [q for q in P if not (q['asset'] in old or 3300 < q.get('atM', 0) < 15300 and q['asset'] in ('kt_car', 'it_utilitaria', 'it_vespa', 'kt_stall', 'kt_table', 'kt_stog', 'kt_well', 'kt_oleander'))]
    at = lambda a, m, sd, lat, **o: put(a, m, sd, lat, **{'keep': True, 'clearM': 7, **o})
    P += [at('ko_drva', 4256, 'right', 9), at('ko_masline', 4433, 'right', 7.4), at('ko_maslineb', 4447, 'right', 7.4), at('ko_cestar', 4792, 'right', 13.5), at('ko_kocija', 4776, 'right', 9.5, facing='along', rot=12), at('ko_tvrdjava_gate', 5232, 'right', 11), at('ko_izvor', 5905, 'right', 7.6),
          at('ko_koliba', 6405, 'left', 12.5), at('ko_kosnice', 6940, 'left', 8.2), at('ko_masline', 7173, 'left', 7.4), at('ko_maslineb', 7187, 'left', 7.4), at('ko_drva', 7905, 'right', 8.6), at('ko_dizalica', 8520, 'left', 9), at('ko_krecana', 8780, 'left', 8.5), at('ko_cilimi', 9250, 'right', 8.4),
          at('ko_slikar', 10064, 'left', 6.8, overRoad=True, roadYM=.42), at('ko_kocija', 11492, 'left', 9.5, facing='along', rot=8), at('ko_cestar', 11476, 'left', 13), at('ko_drva', 11900, 'right', 8.6), at('ko_autobus', 12330, 'left', 9, facing='along'), at('ko_sirana', 13050, 'right', 8.6),
          at('ko_koliba', 13465, 'left', 12.5), at('kt_stall', 14436, 'right', 8.4), at('kt_table', 14444, 'right', 9.4), at('ko_pergola', 14797, 'right', 10), at('kt_table', 14797, 'right', 10), at('ko_pergola', 14803, 'right', 10), at('kt_table', 14803, 'right', 10), at('ko_kafe', 15206, 'left', 7.2, clearM=16)]
    P += [at('ko_jarac', 8096, 'left', 4.55, overRoad=True, roadYM=.98, facing='along', clearM=1)]
    S['herdSpots'] = (S.get('herdSpots') or []) + [{'atM': m, 'side': sd, 'lat': l, 'kind': ['goatWhite', 'goatBrown'], 'count': n, 'spreadM': r, 'scale': 1.25} for m, sd, l, n, r in ((6388, 'left', 11, 7, 8), (13450, 'left', 11, 8, 9), (16950, 'left', 14, 9, 9))] + [{'atM': m, 'side': sd, 'lat': l, 'kind': ['sheep'], 'count': n, 'spreadM': r, 'scale': 1.25} for m, sd, l, n, r in ((19300, 'right', 17, 16, 13), (18330, 'left', 16, 12, 11), (17900, 'left', 17, 8, 9))]
    S['roadsidePeople'] = (S.get('roadsidePeople') or []) + [{'atM': m, 'side': sd, 'lat': l, 'alongM': al, 'count': n, 'pose': p, 'face': f} for m, sd, l, al, n, p, f in ((4800, 'right', 8.6, 6, 4, 'cheer', 'road'), (5914, 'right', 7.4, 3, 2, 'talk', 'around'), (7912, 'right', 7.2, 4, 2, 'mixed', 'road'), (11476, 'left', 8.2, 6, 4, 'cheer', 'road'), (14440, 'right', 7.4, 7, 6, 'mixed', 'road'), (8526, 'left', 7.2, 7, 3, 'mixed', 'road'), (9250, 'right', 7, 6, 2, 'talk', 'around'), (12334, 'left', 6.6, 6, 6, 'mixed', 'road'), (13050, 'right', 6.9, 5, 3, 'talk', 'around'), (14800, 'right', 8, 6, 5, 'sit', 'around'))]
    A = ('pinocarrasco0', 'pinocarrasco1'); C = ('cipresso0', 'cipresso1'); row = lambda a, b, lat, sd, sp, e, k=1., g=.1: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': [sd], 'species': list(sp), 'scale': k, 'gap': g}
    S['treeRows'] += [row(4804, 4830, 11, 'right', C, 8, 1.2), row(6424, 6470, 11, 'left', A, 14, 1.1), row(11500, 11520, 12, 'left', C, 8, 1.1), row(12346, 12390, 11, 'left', A, 13, 1.), row(10380, 10420, 9, 'left', A, 13, 1.), row(14480, 14620, 10, 'right', A, 15, 1.)]
    S['viewLanes'] = [q for q in S['viewLanes']] + [{'fromM': a - 20, 'toM': b + 30, 'widthM': 70} for a, b in ((1270, 1410), (5350, 5470), (9930, 10090), (14950, 15150), (15960, 16080))]
    S['raceDay']['crowd'] = [q for q in S['raceDay']['crowd'] if q['name'] not in ('The look-out', 'Trojica')] + [{'fromM': 15226, 'toM': 15258, 'perM': .7, 'rows': 1, 'flags': .1, 'orange': .1, 'cheer': .9, 'name': 'The look-out', 'sides': 'right'}]
    S['raceDay']['bankM'] = 1.2
    S['boards'] = [q for q in S['boards'] if not (q.get('atM') in range(5080, 5480) or q.get('atM') in range(9920, 10100) or q.get('atM') in range(14940, 15160))]
    for z in S['road']['zones']:
        if z.get('toM', 0) > 450: z['tone'] = round(z.get('tone', 1.2) * 1.18, 2); z['warm'] = .05
