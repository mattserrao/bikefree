"""Kalambaka before sunrise and Kastraki under its towers: the old street with its lamps on (scene "oldTown"), lanes left open towards each tower, closed edges of town, no blank blocks (houses.py), clothes for October."""
import json, os, sys
from meteora import houses, kit, people, MONTH
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    from old_town import old_town
    W, END, KAS = api['W'], api['END'], api['KAS']; S['places']['none'] = S['places'].get('none', []) + json.load(open(os.path.join(HERE, 'none.json')))
    out = ('gr_xenodochio', 'gr_spititown', 'gr_magazia', 'gr_taverna', 'gr_simaia', 'gr_pithoi', 'gr_poulman', 'gr_plateia', 'gr_proskynitari', 'gr_amaxi', 'gr_agrotiko', 'gr_pagkoi'); S['place'] = [p for p in S['place'] if not p['asset'].startswith(out)]
    # (a lane left open in the row, so that the tower behind it stands there from its foot)
    old_town(S, [(40, 950), (1500, 2450), (12850, 13506)], region='horio', seed=70, sun=(0, 0), baked='', colours={}, light=False, lit=.46, dressed=True, thinShadow=True, without=['vespa'])
    for z, g in zip(S['oldTown']['stretches'], ([[40, 112, 'right'], [438, 452, 'right'], [700, 714, 'left']], [[1622, 1650, 'right'], [1778, 1800, 'right'], [1900, 1916, 'left'], [2030, 2052, 'right'], [2246, 2268, 'right'], [2318, 2338, 'left']], [[13092, 13106, 'right'], [13300, 13314, 'left']])): z['gaps'] = g
    S['andenes']['zones'] = []
    S['paving'] = [q for q in S['paving'] if 40 <= q['fromM'] and not (950 <= q['fromM'] < 1500 or 12700 < q['fromM'] < 12850 or q['fromM'] >= 13500)]
    for a, b, sd, k in ((956, 1180, 'left', 1), (1010, 1130, 'right', 2), (1240, 1494, 'left', 3), (1330, 1494, 'right', 4), (2456, 2600, 'left', 5), (2456, 2575, 'right', 6), (12420, 12844, 'left', 7), (12470, 12844, 'right', 8)): houses(S, W, a, b, sd, lat=7.3, seed=k, gap=(.5, 9) if k in (1, 5, 7, 8) else (.5, 4))
    I = kit(S); I += [{'asset': 'fanari', 'atM': m, 'side': sd, 'lat': 6.6} for m, sd in ((970, 'left'), (1006, 'right'), (1060, 'left'), (1130, 'left'), (1262, 'left'), (1345, 'right'), (1420, 'left'), (1480, 'right'), (2470, 'right'), (2520, 'left'), (2580, 'right'), (2640, 'left'), (12440, 'left'), (12520, 'right'), (12600, 'left'), (12690, 'right'), (12780, 'left'))]
    I += [{'asset': 'vrysi', 'atM': 1212, 'side': 'left', 'lat': 9.5}, {'asset': 'vrysi', 'atM': 2628, 'side': 'left', 'lat': 9}, {'asset': 'pagkaki', 'atM': 1220, 'side': 'left', 'lat': 7.4}]
    people(S, (1214, 'left', [7.2, 8.6], 5, 4, 'talk', 'around'), (2628, 'left', [6.6, 7.6], 5, 3, 'talk', 'around'))
    S['streetPeople'] = {'seed': 17, 'oldTown': 1, 'smooth': 1, 'look': MONTH, 'zones': [{'fromM': 430, 'toM': 930, 'per100': 7, 'walk': [1., 2.2]}, {'fromM': 1600, 'toM': 2440, 'per100': 7, 'walk': [1., 2.2]}, {'fromM': 12860, 'toM': 12920, 'per100': 9, 'walk': [1., 2.2]}]}
    R = S['raceDay']; R['look'] = MONTH; R['trousers'] = True; R['tops'] = MONTH['shirts']; R['settle'] = None; R.pop('settle'); R['tentSide'] = 'left'
    C = lambda a, b, per, rows, name: {**R['crowd'][0], 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'name': name}
    R['crowd'] = [C(0, 40, 1.2, 2, 'Kalambaka'), C(118, 422, .7, 1, 'Kalambaka'), C(KAS - 80, KAS + 70, .4, 1, 'Kastraki'), C(3010, 3044, .5, 1, 'The gate'), C(6566, 6762, .55, 2, 'The high road'), C(END - 610, END - 200, .7, 1, 'Kalambaka'), C(END - 198, END, 1.15, 2, 'The square')]
    R['barriers'] = [{'fromM': 0, 'toM': 40}, {'fromM': 118, 'toM': 422}, {'fromM': END - 560, 'toM': END}]
    S['poles'] = {'side': 'left', 'spacingM': 42, 'lateralM': 6.2, 'toM': 1}
