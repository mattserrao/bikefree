"""The steppe, km 0–19: trees the wind has bent and all leaning one way, sheep wire in place of white ranch rails, rock the ice wore smooth, tracks that lead off to a ranch, geese that go up from the grass."""


def apply(S, api):
    put, row, R = api['put'], api['row'], api['R']; P = S['place']
    for p in P:
        if p['asset'] == 'pt_alambrado': p['asset'] = 'pn_alambrado'
    # beasts, riders and woodpiles stand behind the wire, not in it
    wire = {(round(p['atM'] / 12), p['side']) for p in P if p['asset'] == 'pn_alambrado'}
    for p in P:
        if p['asset'] in ('pt_guanacos', 'pt_gaucho', 'pt_lenas', 'pt_ovejas') and (round(p['atM'] / 12), p['side']) in wire and p['lateralM'] < 17: p['lateralM'] = 17.5
    # flags on the skyline and by the road, thickets of ñirre in the hollows; silver dead lenga where the old fires ran (lengaoro: vientoseco in js/engine/routes.js)
    flag, scrub, dead = ('bandera0', 'bandera1'), ('nire0', 'nire1'), ('lengaoro0',); wind = lambda a, b, l, to, every, sp, sd='both', **o: row(a, b, l, sd, sp, every, latToM=to, **{'gap': .12, **o})
    S['treeRows'] = [q for q in S['treeRows'] if q['species'][0].startswith('alamo')] + [
        wind(900, 4000, 16, 90, 150, flag), wind(1500, 3900, 14, 60, 70, scrub, 'right'), wind(4000, 9000, 13, 70, 105, flag), wind(4100, 8950, 12, 46, 34, scrub), wind(9250, 14300, 14, 80, 125, flag), wind(9300, 14200, 12, 44, 38, scrub),
        wind(5050, 5230, 13, 48, 11, flag, 'left', scale=1.1), wind(7620, 7800, 13, 50, 11, flag, 'right', scale=1.1), wind(10050, 10260, 14, 56, 11, flag, 'left', scale=1.15), wind(12980, 13160, 13, 46, 11, flag, 'left', scale=1.1),      # (small woods, each a surprise)
        wind(14400, 16200, 13, 60, 60, flag, scale=.9), wind(15500, 16350, 12, 40, 14, scrub, 'right'), wind(16700, 18900, 13, 60, 48, scrub), wind(17000, 18900, 14, 70, 140, flag),
        wind(20100, 24250, 12, 95, 26, dead), wind(20100, 24200, 13, 70, 60, scrub), wind(24400, 26900, 13, 70, 60, scrub), wind(24500, 26900, 14, 80, 120, flag), wind(22350, 23250, 13, 90, 15, dead, gap=.05)]
    S['treeTileM'] = 640
    # nothing planted before a ranch's doors
    yards = ((420, 900, 'both'), (6980, 7270, 'right'), (14240, 14380, 'right'), (9040, 9190, 'both'), (12520, 12640, 'right')); rows = []
    for q in S['treeRows']:
        if q['species'][0].startswith('alamo') or not q.get('latToM'): rows.append(q); continue
        for sd in (q['sides'],) if 'sides' in q else ('left', 'right'):
            a = q['fromM']
            for y0, y1, ys in sorted(yards):
                if ys not in ('both', sd) or y1 <= a or y0 >= q['toM']: continue
                if y0 - a > q['everyM']: rows.append({**q, 'fromM': a, 'toM': y0, 'sides': sd})
                a = y1
            if q['toM'] > a: rows.append({**q, 'fromM': a, 'sides': sd})
    S['treeRows'] = rows; inyard = lambda m, sd: any(a - 14 < m < b + 14 and ys in ('both', sd) for a, b, ys in yards)
    # whalebacks of ice-worn granite
    for k, m in enumerate((1220, 2620, 4480, 5480, 6120, 6620, 8060, 9420, 9880, 10640, 11260, 12420, 13480, 14980, 15560, 16820, 17380, 18240, 18760, 20240, 20860, 22080, 22620, 23420, 23860, 24720, 25480, 26120, 26640)):
        a = ('pn_rock', 'pn_rockb')[k % 2]; P.append(put(a, m, ('left', 'right')[(k * 5 // 3) % 2], 15 + (k * 7) % 12 + (3 if a == 'pn_rock' else 0), clearM=9, unlessBuilt=6, rot=(k * 47) % 60 - 30, scale=round(.8 + .22 * ((k * 3) % 4), 2)))
    # the same rock farther up the slopes, larger: outcrops that break the long smooth hills
    for k, m in enumerate(range(1500, 26900, 230)):
        if 9000 < m < 9250 or 19100 < m < 19800 or 21100 < m < 21800: continue
        P.append(put(('pn_rock', 'pn_rockb')[(k // 2) % 2], m + (k * 37) % 90, ('left', 'right')[(k * 3 + k // 4) % 2], 38 + (k * 29) % 78, clearM=0, unlessBuilt=8, rot=(k * 41) % 80 - 40, scale=round(1.1 + .28 * ((k * 5) % 5), 2)))
    # one hut is a find, six of the same are not; shrines few and off the road's edge; boards turned to the rider
    P[:] = [p for p in P if not (p['asset'] == 'pt_refugio' and p['atM'] != 12600) and not (p['asset'] == 'pt_animita' and p['atM'] not in (2050, 10800, 20700))]
    for p in P:
        if p['asset'] == 'pt_animita': p['lateralM'] = 12
    for b in S['boards']: b['front'] = True
    P[:] = [p for p in P if not (p['asset'].startswith(('pn_rock', 'pt_piedras')) and inyard(p['atM'], p['side']))]
    # upland geese (caiquenes) feeding by the road
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 10, 'riseM': 60, 'span': 1.35, 'body': '#d9d2c4', 'back': '#8c7c6a', 'wing': '#3c3630'} for m, sd, l, n in ((2320, 'left', 24, 16), (6420, 'left', 22, 18), (12080, 'left', 24, 16), (16280, 'right', 34, 22), (24860, 'right', 30, 18))]
    # a puma on its boulder: two models on one spot (the rock wears the engine's stone); with a height of their own settle.py leaves them together
    for m, sd, l in ((8240, 'right', 12.5), (22470, 'left', 12.5)): P.extend(put(a, m, sd, l, y=.02, scale=1.3, clearM=6, rot=180) for a in ('pn_rockc', 'pn_puma'))
    for m, sd in ((3060, 'right'), (7120, 'left'), (8420, 'left'), (8420, 'right')): P.append(put('pn_portal', m, sd, 9.2, y=.0, clearM=2))
    for p in P:
        if p['asset'] == 'pt_tranquera': p.update(asset='pn_portal', lateralM=9.2, rot=0, y=.0)
    P[:] = [p for p in P if not (p['asset'] == 'pn_alambrado' and any(abs(p['atM'] + 3 - m) < 6.5 and p['side'] == sd for m, sd in ((640, 'right'), (3060, 'left'), (7120, 'right'), (8420, 'left'), (8420, 'right'), (14280, 'right'), (3060, 'right'), (7120, 'left'))))]      # (the wire stops at a gate)
    # km 1–4, each kilometre its own: a wood of bent lenga, riders bringing the flock along the wire, whalebacks on the shore
    S['treeRows'] += [row(1660, 1840, 14, 'right', flag, 10, latToM=52, scale=1.15, gap=.1), row(3420, 3560, 14, 'right', flag, 11, latToM=44, gap=.1), row(14860, 15080, 13, 'left', flag, 10, latToM=58, scale=1.1, gap=.1)]
    P += [put('pt_ovejas', m, 'left', l, clearM=4) for m, l in ((2560, 19), (2584, 23), (2608, 18), (2636, 22))] + [put('pt_gaucho', 2536, 'left', 18.5, clearM=4)]
    BAD = ((6120, 'left'), (13320, 'any'), (13490, 'any'), (18110, 'any'), (22730, 'any'), (22910, 'any')); P[:] = [p for p in P if not (p['asset'] in ('pn_rock', 'pn_rockb') and any(abs(p['atM'] - m) < 45 for m, _ in BAD))]      # (on slopes too steep for a flat-footed rock)
    P[:] = [p for p in P if not (p['asset'] == 'pt_galpon' and p['atM'] > 14000) and not (p['asset'] == 'pt_ovejas' and p['atM'] > 14300)]; P.append(put('pt_casa', 14318, 'right', 25, clearM=8))      # (two barns are enough: here a herder's cottage)
    # the first metres of each track, trodden bare: through the gate and on
    S['paving'] += [{'fromM': m - 1.9, 'toM': m + 1.9, 'reachM': r, 'color': '#8f7f66', 'pattern': 'plain', 'cellM': .9, 'town': False} for m, r in ((640, 34), (3060, 30), (7120, 24), (8420, 30), (11380, 34), (14280, 24), (17900, 30))]
    for q in S['paving']: q['town'] = False      # (a country road: no kerbs, no edge lines)
    P[:] = [p for p in P if not (p['asset'] == 'pt_piedras' and 14200 < p['atM'] < 14420)]
    # km 15.0–15.6: a watering place, the only one between the pass and the lake: windmill, trough-side flock, riders, the pole pile
    P += [put('pt_molino', 15240, 'right', 20, clearM=5), put('pt_gaucho', 15175, 'right', 18, clearM=4), put('pt_gaucho', 15420, 'left', 14, clearM=4), put('pt_lenas', 15285, 'right', 18, clearM=4), put('pt_mesa', 15330, 'left', 12, clearM=3)] + [put('pt_ovejas', m, sd, l, clearM=4) for m, sd, l in ((15205, 'right', 20), (15262, 'right', 25), (15310, 'right', 19), (15362, 'right', 22))]
