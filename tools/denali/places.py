"""What stands beside Denali's road: the bridges where the survey has the rivers, no houses from the Alps, the park's own things."""
import os
from . import rivers


def apply(S, api):
    put, along, zones = api['put'], api['along'], api['zones']; P = S['place']; TEKB, IGLB, EFB = rivers.TEKB, rivers.IGLB, rivers.EFB; PRB = api['PRB']
    # the bridges stand where the water is: the Teklanika had none, Igloo Creek's and the East Fork's stood 1.6 km and 100 m off
    P[:] = [q for q in P if q['asset'] not in ('dn_girder', 'dn_plank')]
    P += [along('dn_girder', TEKB[0] + 6 + 12 * k) for k in range(12)] + [along('dn_girder', EFB[0] + 6 + 12 * k) for k in range(10)] + [along('dn_plank', sum(IGLB) / 2 + 9.3 * k) for k in (-1, 0, 1)]
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': n, 'style': 'placed', 'halfM': h} for (a, b), n, h in ((TEKB, 'Teklanika River', 5), (IGLB, 'Igloo Creek', 3.6), (EFB, 'East Fork', 5), (PRB, 'Pretty Rocks', 6))]
    for q in S['boards']:
        if q['title'] == 'Igloo Creek': q['atM'] = IGLB[0] - 70
        if q['title'] == 'East Fork Toklat River': q['atM'] = EFB[0] - 90
    S['boards'].append({**next(q for q in S['boards'] if q['title'] == 'Igloo Creek'), 'atM': TEKB[0] - 90, 'title': 'Teklanika River'}); S['boards'].sort(key=lambda q: q['atM'])
    for q in S['boards']: q['front'] = True
    S['noStartGantryM'] = [22700]      # (nothing across the road where the East Fork opens)
    S['homes']['map'] = False; S['places']['none'] = [[63.60, -149.70, 60000]]      # (the park's few huts are models of its own; the map's came out as chalets: python3 tools/drop_houses.py denali)
    # the park's own things in clean paint, cedar and grey stone (tools/denali/kit.py) for the first kit's leaf-green ones
    S['kits'] = S['kits'] + ['models/denali/park.json']; new = {'dn_bus': 'dk_coach', 'dn_rangertruck': 'dk_truck', 'dn_shelter': 'dk_shelter', 'dn_toilets': 'dk_toilets', 'dn_cabin': 'dk_cabin', 'dn_erratic': 'dk_stone', 'dn_erraticb': 'dk_crag'}
    for q in P: q['asset'] = new.get(q['asset'], q['asset'])
    for q in P:
        if q['asset'] == 'dk_cabin' and q['atM'] == 6480: q['atM'] = 7790
        if q['asset'] == 'dn_woodpile' and q['atM'] == 6496: q['atM'] = 7806
        if q['asset'] == 'dk_truck' and q['atM'] == 6455: q['atM'] = 7765
        if q['asset'] == 'dn_parksign' and q['atM'] == 6120: q['atM'] = 7720
        if q['asset'] == 'dn_parksign' and 22600 < q['atM'] < 22700: q['atM'] = EFB[0] - 130
    P[:] = [q for q in P if not (q['asset'] in ('dk_stone', 'dk_crag') and 17380 < q.get('atM', 0) < 17600)]      # (the herd's way)
    # nothing loose on the new bridges or in the water
    P[:] = [q for q in P if q['asset'] in ('dn_girder', 'dn_plank') or not any(a - 14 < q.get('atM', -1) < b + 14 for a, b in (TEKB, IGLB, EFB))]
    from .way import Way
    w = Way(); P.append(put('dk_lodge', rivers.POND[0] - 6, 'right', rivers.POND[1] + 9, clearM=4, keep=True))
    # what the first plan had half in the bank stands on the level side
    P[:] = [q for q in P if not (q['asset'] in ('dk_stone', 'dk_crag') and any(abs(q['atM'] - m) < 6 for m in (13900, 14150, 15500, 16230, 20100, 21050, 21500, 24430))) and not (q['asset'] in ('dk_cabin', 'dn_woodpile') and q['atM'] > 20000)]      # (the East Fork's hut really stands out of sight, by the water)
    for q in P:
        if q['asset'] == 'dk_cabin': q['lateralM'] = 21
    # a park bus stopped for the white sheep, a ranger's truck where the bears are, and room for them beside the road
    S['lookouts'] += [{'atM': m, 'side': 'inland', 'widthM': 8, 'lengthM': n, 'style': 'gravel'} for m, n in ((12600, 36), (14150, 26))]; S['lookouts'].sort(key=lambda q: q['atM'])
    P += [put('dk_coach', 12604, 'left', 7.6, facing='along', clearM=3, keep=True), put('dk_truck', 14146, 'left', 7.4, facing='along', clearM=3, keep=True), put('dn_wayside', 14158, 'left', 9.4, clearM=2)]
    P[:] = [q for q in P if not (q['asset'] == 'dn_antlers' and 7700 < q['atM'] < 7860)]
    P[:] = [q for q in P if not (q['asset'] == 'dk_shelter' and q['atM'] > 26000) and not (q['asset'] == 'dk_stone' and abs(q['atM'] - 2330) < 6)]
    # a lay-by's gravel lies 60 cm over the ground the models are stood on: without this the buses had no wheels
    if not os.environ.get('BIKEFREE_RAW'):
        for l in S['lookouts']:
            for q in P:
                if q.get('side') == ('right' if l['side'] == 'right' else 'left') and abs(q.get('atM', -9e9) - l['atM']) < l['lengthM'] / 2 - 1 and 4.2 < q['lateralM'] < 3.5 + l['widthM'] - .6: q['y'] = .57
