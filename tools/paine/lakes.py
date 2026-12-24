"""The lakes: rushes and flamingos at the Laguna de los Cisnes, the gust that tears the water off Lake Nordenskjöld as the cloud lifts from the Horns (km 19–22), the inn on its islet seen ahead as the road comes down to Lake Pehoé, the finish."""

# rows of places on Lake Nordenskjöld in full view: (the metre they are looked at from, how far off, [[metre, right of the road], …] down the wind)
GUSTS = [(19500, 2700, [[20860, 2374], [20770, 2288], [20770, 2203], [20770, 2119], [20870, 2038], [20870, 1955], [20870, 1872], [20880, 1789]]), (19500, 3000, [[20260, 2901], [20250, 2816], [20250, 2731], [21190, 2558], [21150, 2481], [21130, 2404], [21100, 2326], [20220, 2309]]), (19500, 2700, [[19910, 2701], [21220, 2716], [20480, 2607], [21230, 2580], [21240, 2514], [20080, 2271], [20490, 2294]]), (19500, 3100, [[18600, 3877], [18620, 3792], [18650, 3707], [20520, 3078], [18610, 3538], [18610, 3453], [21270, 3036], [20640, 2788]]), (19500, 3500, [[20800, 3197], [20800, 3112], [20800, 3028], [20780, 2943], [20810, 2859], [20780, 2774], [20850, 2690], [20850, 2606]]), (19500, 3700, [[20660, 3590], [21800, 3121], [20480, 3471], [19960, 3299], [19960, 3217], [19930, 3133]]), (21500, 1500, [[21140, 1956], [20290, 1981], [20290, 1896], [20290, 1811], [20900, 1683], [20290, 1642], [20290, 1557], [20290, 1472]]), (21500, 1900, [[20910, 2287], [21230, 2228], [21240, 2162], [20920, 1927], [20940, 1859], [21280, 1859]]), (21500, 1300, [[20670, 1574], [21020, 1538], [20920, 1412]]), (21500, 2400, [[20740, 2963], [20740, 2880], [20740, 2796], [20460, 2806], [20890, 2647], [21810, 2024], [20460, 2554], [21190, 2351]])]

KOM = 21260


def apply(S, api):
    put, FIN, END = api['put'], api['FIN'], api['END']; P = S['place']
    P[:] = [p for p in P if p['asset'] not in ('pt_hosteria', 'pt_catamaran', 'pt_mirador') and not (p['asset'] == 'pt_refugio' and (p.get('atM') or 0) > 27000)]
    S['lookouts'] = []      # (the slab at the Nordenskjöld look-out showed the rider its bare end wall)
    for m, sd, l in ((16440, 'right', 52), (16452, 'right', 47), (16385, 'right', 60), (16350, 'right', 72), (16520, 'right', 44), (16320, 'right', 84)): P.append(put('pn_juncos', m, sd, l, yAbs=203.18, clearM=0, scale=1.2, rot=(m * 7) % 90))
    for p in P:      # (the flamingos stand in the shallows, not on the lake's bed)
        if p['asset'] == 'pt_flamencos' and 16000 < p['atM'] < 17000: p['yAbs'], p['lateralM'] = 203.18 - .25, 58 + (p['lateralM'] - 60) * .4
    # the gust: rows of torn water running over the lake to the south-east, one after another; the near lagoon answers
    B = []
    def squall(m, right, y, n, step, every, start, high, wide, size, puffs, dx, dy):
        for i in range(n): B.append({'atM': m, 'right': right + step * i, 'y': y, 'highM': round(high * (.8 + .35 * ((i * 5) % 3) / 2), 1), 'wideM': wide, 'everyS': every, 'phase': round((start - i * .055) % 1, 3), 'puffs': puffs, 'sizeM': size, 'gust': [dx, dy]})
    for k, (s, d, spots) in enumerate(GUSTS):
        z = d / 2600; [B.append({'atM': m, 'right': r, 'y': 65, 'highM': round(z * (26, 58, 38, 84, 30, 66, 44, 22)[(i * 3 + k) % 8], 1), 'wideM': round(z * (150, 90, 120, 70)[(i + k) % 4]), 'everyS': 12 + k % 3, 'phase': round((.13 + .23 * k - i * .075) % 1, 3), 'puffs': 20, 'sizeM': round(z * (52, 34, 44, 28)[(i * 3 + k) % 4]), 'gust': [30, 27]}) for i, (m, r) in enumerate(spots)]
    # ... and where the road comes near, the torn water blows right over it: from the small lake below the look-out, and along the verge
    for k, m in enumerate(range(19560, 20340, 60)): B.append({'atM': m, 'right': 24 + (k * 7) % 17, 'highM': 5 + (k * 3) % 4, 'wideM': 16, 'everyS': 7 + k % 3, 'phase': round((k * .29) % 1, 2), 'puffs': 16, 'sizeM': 5.5, 'gust': [11, 10]})
    for k, m in enumerate(range(21020, 21700, 62)): B.append({'atM': m, 'right': 22 + (k * 5) % 14, 'highM': 5 + (k * 3) % 4, 'wideM': 15, 'everyS': 8 + k % 3, 'phase': round((k * .37) % 1, 2), 'puffs': 16, 'sizeM': 5, 'gust': [11, 10]})
    squall(21090, -150, None, 5, 16, 11, .2, 4.5, 11, 4.5, 14, 9, 7)
    for q in B:
        if q.get('y', 0) is None: del q['y']
    S['swellBursts'] = B
    # morning cloud lies on the road along the hill (km 17–19) and lifts as it turns towards the Horns
    S['weather']['mist'] = {'fromM': 16850, 'rampM': 900, 'toM': 18420, 'fadeM': 420, 'amount': .75, 'closeM': 260, 'grey': .25}
    # (no houses on the shore side at Pudeto: they stood before the inn; taken out of the baked paine-places file by hand as well)
    S['places']['none'] = [[-51.061462, -72.989497, 14], [-51.061415, -72.989796, 14]]
    S['homes'] = {'set': 'patagonia', 'map': True, 'seed': 525, 'yards': False}      # (a garden fence and a hen-house stood askew at the road's edge, km 27.2)
    # Lake Pehoé: the islet stands where the road, coming down, looks at it
    P += [put('pn_hosteria', 27430, 'left', 138, yAbs=34.1, clearM=0, scale=1.3), put('pt_catamaran', 27372, 'left', 92, yAbs=34, facing='along', scale=1.1), put('pt_catamaran', 27290, 'left', 330, yAbs=34, facing='along', scale=1.3)]
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 200 or q['pattern'] == 'plain']      # (no slabs at the gate, at Pudeto and at the finish: grass and gravel, no torn edge)
    for q in S['raceDay']['crowd']:      # (the last 260 m held 2.9 M triangles)
        if q['toM'] > 27700: q['perM'] = round(q['perM'] * .52, 2)
    P[:] = [p for p in P if not (p['asset'].startswith(('pt_camioneta', 'pt_auto', 'pt_mesa')) and 27150 < (p.get('atM') or 0) < 27420 and p['side'] == 'left')]      # (nothing parked before the inn)
    S['mountainRoad']['guardwalls'] = [{**S['mountainRoad']['guardwalls'][0], 'fromM': a, 'toM': b, 'joined': True} for a, b in ((24380, 25060), (27200, 27420))]      # (rails only where the water lies below: elsewhere they came out as single lengths)
    S['noGantryM'] = [{'start': KOM}]      # (no arch where the climb begins, before the best view of the Horns: read once the Atlantic Road's part is in main)
    S['raceDay']['barriers'] = [{**q, 'fromM': max(q['fromM'], 27740)} if q['fromM'] > 1000 else q for q in S['raceDay']['barriers']]      # (from the lake they drew a white line over the hill behind the inn)
    # the field the last look back goes over: bent lenga and ñirre, rock, a herd
    S['treeRows'] += [api['row'](27770, 27920, 34, 'right', ('nire0', 'nire1'), 11, latToM=230, gap=.1), api['row'](27780, 27920, 60, 'right', ('bandera0', 'bandera1'), 22, latToM=260, gap=.1, scale=1.1)]
    P += [put('pn_rock', 27905, 'right', 52, clearM=0, scale=1.5, rot=20), put('pn_rockb', 27872, 'right', 78, clearM=0, scale=1.9, rot=-30), put('pn_rock', 27840, 'right', 128, clearM=0, scale=2.0, rot=50), put('pt_guanacos', 27892, 'right', 44, clearM=0), put('pt_guanacos', 27874, 'right', 56, clearM=0), put('pt_guanacos', 27858, 'right', 88, clearM=0)]
    S['finishView'].update(bearingDeg=356, side='left', liftM=16, pitchDeg=4)
