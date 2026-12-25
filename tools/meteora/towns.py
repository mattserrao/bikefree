"""Kalambaka before sunrise and Kastraki under its towers: the old street with its lamps on (scene "oldTown"), lanes left open towards each tower, closed edges of town, no blank blocks (houses.py), clothes for October."""
import json, os, sys
from meteora import houses, kit, people, MONTH
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    from old_town import old_town
    W, END, KAS = api['W'], api['END'], api['KAS']; S['places']['none'] = S['places'].get('none', []) + json.load(open(os.path.join(HERE, 'none.json')))
    out = ('gr_xenodochio', 'gr_spititown', 'gr_magazia', 'gr_taverna', 'gr_simaia', 'gr_pithoi', 'gr_poulman', 'gr_plateia', 'gr_proskynitari', 'gr_amaxi', 'gr_agrotiko', 'gr_pagkoi'); S['place'] = [p for p in S['place'] if not p['asset'].startswith(out)]
    # (a lane left open in the row, so that the tower behind it stands there from its foot)
    old_town(S, [(40, 950), (1500, 1716), (12850, 13506)], region='horio', seed=70, sun=(0, 0), baked='', colours={}, light=False, lit=.46, litBy='lamps', dressed=True, thinShadow=True, without=['vespa'])
    for z, g in zip(S['oldTown']['stretches'], ([[40, 112, 'right'], [40, 104, 'left'], [438, 452, 'right'], [700, 714, 'left']], [[1600, 1640, 'right']], [[13092, 13106, 'right'], [13300, 13314, 'left']])): z['gaps'] = g
    S['homes'] = {**S.get('homes', {}), 'set': 'greekvillage', 'seed': 749, 'map': [[160, 940], [2740, 12230], [12870, 13480]]}; S['andenes']['zones'] = []
    S['paving'] = [q for q in S['paving'] if 40 <= q['fromM'] and not (950 <= q['fromM'] < 1500 or 1700 < q['fromM'] < 2460 or 12700 < q['fromM'] < 12850 or q['fromM'] >= 13500)]
    for a, b, sd, k in ((956, 1180, 'left', 1), (1010, 1130, 'right', 2), (1240, 1494, 'left', 3), (1330, 1494, 'right', 4), (1724, 1990, 'right', 11), (1730, 1960, 'left', 12), (2016, 2200, 'right', 13), (2010, 2170, 'left', 14), (2230, 2440, 'left', 15), (2250, 2420, 'right', 16), (2456, 2600, 'left', 5), (2456, 2575, 'right', 6), (12420, 12500, 'left', 7), (12524, 12556, 'left', 27), (12580, 12612, 'left', 28), (12634, 12780, 'left', 29), (12802, 12844, 'left', 30), (12470, 12502, 'right', 8), (12524, 12666, 'right', 9), (12688, 12728, 'right', 10), (12748, 12844, 'right', 26)): houses(S, W, a, b, sd, lat=7.3, seed=k, gap=(3, 15) if k in range(11, 17) else (.5, 9) if k in (1, 5, 7, 8) else (.5, 4))
    S['paving'] += [{'fromM': a, 'toM': b, 'reachM': 8, 'color': '#94886f', 'pattern': 'plain', 'mesh': False, 'town': False} for a, b in ((956, 1494), (1722, 2610), (12400, 12846))]
    I = kit(S); I += [{'asset': 'fanari', 'atM': m, 'side': sd, 'lat': 6.6} for m, sd in ((970, 'left'), (1006, 'right'), (1060, 'left'), (1130, 'left'), (1262, 'left'), (1345, 'right'), (1420, 'left'), (1480, 'right'), (1760, 'left'), (1850, 'right'), (1935, 'left'), (2040, 'right'), (2130, 'left'), (2290, 'right'), (2380, 'left'), (2470, 'right'), (2520, 'left'), (2580, 'right'), (2640, 'left'), (12440, 'left'), (12520, 'right'), (12600, 'left'), (12690, 'right'), (12780, 'left'))]
    I += [{'asset': 'vrysi', 'atM': 1212, 'side': 'left', 'lat': 9.5}, {'asset': 'vrysi', 'atM': 2628, 'side': 'left', 'lat': 9}, {'asset': 'pagkaki', 'atM': 1220, 'side': 'left', 'lat': 7.4}]
    people(S, (1214, 'left', [7.2, 8.6], 5, 4, 'talk', 'around'), (2628, 'left', [6.6, 7.6], 5, 3, 'talk', 'around'))
    S['streetPeople'] = {'seed': 17, 'oldTown': 1, 'smooth': 1, 'look': MONTH, 'zones': [{'fromM': 430, 'toM': 930, 'per100': 7, 'walk': [1., 2.2]}, {'fromM': 1510, 'toM': 1700, 'per100': 7, 'walk': [1., 2.2]}, {'fromM': 12860, 'toM': 12920, 'per100': 9, 'walk': [1., 2.2]}]}
    R = S['raceDay']; R['look'] = MONTH; R['trousers'] = True; R['mild'] = True; R['tops'] = MONTH['shirts']; R['settle'] = None; R.pop('settle'); R['tentSide'] = 'left'
    C = lambda a, b, per, rows, name: {**R['crowd'][0], 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'name': name}
    R['crowd'] = [C(0, 40, 1.2, 2, 'Kalambaka'), C(KAS - 80, KAS + 70, .4, 1, 'Kastraki'), C(3010, 3044, .5, 1, 'The gate'), C(6566, 6762, .55, 2, 'The high road'), C(END - 556, END - 200, .75, 2, 'Kalambaka'), C(END - 198, END, 1.15, 2, 'The square')]
    R['barriers'] = [{'fromM': 0, 'toM': 40}, {'fromM': END - 560, 'toM': END}]
    for z in S['road']['zones']:      # (through the village: narrower, no middle line, mended often)
        if 1716 <= z['fromM'] and z['toM'] <= 2470: z.update(surface='worn', tone=1.12, warm=.12, pavedM=5.6, centre=0, patches=.5)
    S['noStartGantryM'] = [2210]      # (the climb's gate says "summit": not at its foot)
    S['poles'] = {'side': 'left', 'spacingM': 42, 'lateralM': 6.2, 'toM': 1}
    # Kastraki, a village: gardens between the houses, old planes over the lane, people at their doors, the towers behind every roof
    S['treeRows'] += [{'fromM': a, 'toM': b, 'lateralM': 13, 'latToM': 24, 'everyM': 23, 'side': sd, 'species': ['platane1', 'roverella0'], 'gap': .2, 'scale': .72} for a, b, sd in ((1740, 1980, 'left'), (2020, 2190, 'right'), (2250, 2430, 'left'))]
    people(S, (1790, 'right', [5.4, 6.8], 6, 4, 'talk', 'around'), (1905, 'left', [5.4, 6.8], 5, 3, 'mixed', 'road'), (2068, 'right', [5.4, 6.8], 6, 4, 'talk', 'around'), (2330, 'left', [5.4, 6.8], 6, 4, 'mixed', 'road')); I += [{'asset': 'vrysi', 'atM': 2002, 'side': 'right', 'lat': 9}]
    I += [{'asset': f'xerolithia{i % 2}', 'atM': m, 'side': 'right', 'lat': 6.9, 'foot': False} for i, m in enumerate(range(1146, 1322, 4))]
    # early people: a baker's customers, someone at a cafe table; on the way in, the last kilometre's street is awake
    people(S, (246, 'left', [5, 6], 5, 3, 'talk', 'around'), (372, 'right', [5, 6], 5, 3, 'mixed', 'road'), (520, 'left', [5, 6], 5, 3, 'talk', 'around'))
    people(S, *((m, sd, [5.2, 6.8], 6, 4, p, 'around' if p == 'talk' else 'road') for m, sd, p in ((12440, 'left', 'talk'), (12486, 'right', 'mixed'), (12540, 'left', 'cheer'), (12592, 'right', 'talk'), (12650, 'left', 'mixed'), (12704, 'right', 'cheer'), (12760, 'left', 'talk'), (12816, 'right', 'mixed'))))
    I += [{'asset': 'kafe', 'atM': m, 'side': sd, 'lat': 8.6, 'rot': m} for m, sd in ((12512, 'right'), (12622, 'left'), (12738, 'right'))] + [{'asset': f'pagkos{i}', 'atM': m, 'side': sd, 'lat': 8.4} for i, (m, sd) in enumerate(((12566, 'left'), (12676, 'right'), (12790, 'left')))]
    S['treeRows'] += [{'fromM': a, 'toM': b, 'lateralM': 12.5, 'everyM': 31, 'side': sd, 'species': ['platane1'], 'gap': 0, 'scale': .7} for a, b, sd in ((12450, 12830, 'left'), (12480, 12830, 'right'))]
    S['roadKit']['items'] = [q for q in I if not (q['asset'].startswith('xero') and 2085 < q.get('atM', 0) < 2150)]      # (none standing alone on the bend)
