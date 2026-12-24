"""What stands where: the lookout moved to where the city shows, the painted wall of San Ignacio, the school's yard, El Saladito's chiva, the garden and the sloth in the cloud forest."""
import random

MIRADOR, SECOND, SALADITO = 6450, 9380, 10371


def apply(S):
    from . import put
    P = S['place']; gone = lambda q: (q['asset'] == 'as_banca' and 8200 < (q.get('atM') or 0) < 8300) or (q['asset'] == 'as_cerca' and q['side'] == 'right' and SECOND - 40 < q['atM'] < SECOND + 40)
    P[:] = [q for q in P if not gone(q)]
    for q in P:      # the church and the school, modelled for this place
        if q['asset'] == 'as_iglesia': q.update(asset='kv_iglesia')
        if q['asset'] == 'as_escuela': q.update(asset='kv_escuela')
    S['kits'] = [*S['kits'], 'models/km18/valle.json']
    # the lookout had looked at a rock face; now it stands where the road leaves the cloud (style concrete: a poured pad and a balustrade)
    S['lookouts'] = [{'atM': MIRADOR, 'side': 'right', 'widthM': 6.2, 'lengthM': 56, 'style': 'concrete'}, {'atM': SECOND, 'side': 'right', 'widthM': 5.4, 'lengthM': 26, 'style': 'concrete'}]
    for b in S['boards']:
        b['front'] = True      # (every board had shown the rider its blank back)
        if b.get('title') == 'Mirador de Cali': b.update(atM=MIRADOR - 500)
    P += [put('as_banca', m, 'right', 8.2, rot=180, roadYM=.1, keep=True) for m in (MIRADOR - 14, MIRADOR + 3, SECOND - 5, SECOND + 5)]
    P += [put('kv_tinto', MIRADOR + 25, 'right', 6.7, rot=10, roadYM=.1, keep=True)]
    # what belongs where it is (the finish street, the race's things, the grottoes): not for settle.py to move
    for q in P:
        if q.get('atM', 0) > 16560 or q['asset'] in ('as_gruta', 'as_llantas', 'as_mulata', 'as_mirador', 'as_torre', 'as_torre_at'): q['keep'] = True
    P.append({**next(q for q in P if q['asset'] == 'as_puente'), 'asset': 'kv_talud', 'clearM': 21, 'keep': True})      # grass on the footbridge's bank
    # San Ignacio: the long wall painted from end to end
    w = S['roadWalls'][0]; w.update(graffiti=0); S['roadWalls'].append({'fromM': 62, 'toM': 116, 'side': 1, 'offM': 3.6, 'heightM': 2.9, 'graffiti': 0, 'seed': 4}); S['murals'] = [{'fromM': w['fromM'] + .4, 'toM': w['toM'] - .4, 'side': 'left', 'offM': 3.5 + w['offM'], 'heightM': w['heightM'] - .05, 'footM': .22, 'seed': 5, 'words': ['CALI', 'KM 18', '¡SUBE!']}, {'fromM': 62.4, 'toM': 115.6, 'side': 'right', 'offM': 7.1, 'heightM': 2.85, 'footM': .2, 'seed': 11, 'words': ['¡VAMOS!', 'SANTA RITA']}, {'ends': True, 'seed': 3}]      # (and one behind the crowd at the start, where a bare bank stood)
    # Vista Hermosa: a street pitch on the level ground by the road; higher up a fruit stand where the pastures begin, another at the last houses before the forest
    P += [put('kv_porteria', 4536, 'right', 9.0, facing='along', rot=0, keep=True), put('kv_porteria', 4558, 'right', 9.0, facing='along', rot=180, keep=True), put('as_frutas', 7560, 'right', 6.4, clearM=4, keep=True), put('as_moto', 7568, 'right', 6.4, facing='along', rot=8, keep=True), put('kv_arepas', 11360, 'right', 6.4, clearM=4, keep=True), put('as_moto', 11368, 'right', 6.6, facing='along', rot=-10, keep=True)]
    # El Saladito: a chiva stopped before the shops, a grill, the fruit stand that was there
    P += [put('kv_chiva', SALADITO + 84, 'right', 6.9, clearM=9, roadYM=-.2, keep=True), put('kv_arepas', SALADITO + 72, 'right', 6.2, clearM=4, roadYM=-.25, keep=True)]
    S['heroFronts']['assets'] = {k: v for k, v in S['heroFronts']['assets'].items() if k[-1] in '0257'}      # (four kinds between the streets, one brick and three painted, not eight: each kind costs up to six draws)
    S['cables']['power'] = False      # (the high-voltage lines: their wires stood black in the fog that hid their pylons, and one pylon's legs stood by the road at km 10.76)
    # no single-pitch roofs on the mapped houses: on a deep plot one climbed 12 m into the sky (km 4.0)
    for q in S['buildingKit']['styles']:
        if q['preset'] == 'cali-ladera': q.update(forms={'gable': .62, 'hip': .38}, roofs={'corrugated': .32, 'flat': .6, 'canal': .08}, walls={'brick': .34, 'render': .66})      # (no bare grey block: whole houses of it stood blank at km 3.95)
    # lighter to draw: the city's houses past 3.2 km are specks in the haze (the far city stays), fewer and larger pieces, larger tiles of trees
    S['buildingKit'].update(reachM=1400, chunkM=1000, detailM=90, detailReachM=260); S['buildings']['reachM'] = 1900; S['treeTileM'] = 1500; S['life']['cows'] = [{**S['life']['cows'][0], 'count': 3}]; S['vegetation']['forestDensity'] = .86
    # fewer kinds at one spot (each costs three draws along the whole view): the rare ones give their share to their neighbours
    Z = S['vegetation']['zones']; Z['bands'][0].update(mix={'guamo': .42, 'guadua': .24, 'yarumo': .22, 'palma': .12}, sunny={'guamo': .6, 'yarumo': .4}, wet={'guadua': .65, 'yarumo': .35}); Z['bands'][1].update(wet={'guadua': .6, 'yarumo': .4}, shady={'encenillo': .6, 'yarumo': .4}); Z['bands'][1]['mix'] = {'guamo': .28, 'yarumo': .24, 'encenillo': .24, 'guadua': .24}; Z['town'] = {'mango': .40, 'platano': .28, 'palma': .22, 'guayacan': .06, 'gualanday': .04}
    # the cloud forest: a garden for hummingbirds, a sloth
    P += [put('kv_colibri', 12620, 'left', 8.0, rot=-48, scale=1.45, clearM=14, roadYM=-.3, overRoad=True, keep=True), put('kv_perezoso', 14060, 'right', 8.0, rot=62, scale=1.5, clearM=6, overRoad=True, keep=True)]      # (overRoad: his bough may reach over the verge)
    P += [put('as_frutas', 8388, 'right', 6.6, clearM=23, roadYM=-.3, keep=True), put('as_mesas', 8396, 'right', 8.4, roadYM=-.4, keep=True)]      # (in place of a blank grey wall by the road)
    S['poles']['gaps'] = [[12010, 12190], [12930, 13100]]      # no wires across the waterfall nor through the guadua
    # km 12.95–13.07: a tunnel of guadua, the clumps of both sides bowing to each other; an orchid seller where it opens
    r = random.Random(12); P += [put('kv_guadua', round(12950 + i * 5.4 + (2.7 if sd == 'left' else 0), 1), sd, round(5.7 + r.random() * .7, 2), rot=round(r.uniform(-16, 16)), scale=round(r.uniform(.94, 1.12), 2), clearM=5, overRoad=True, keep=True) for i in range(23) for sd in ('left', 'right')]
    P += [put('kv_orquideas', 13190, 'right', 6.6, rot=20, clearM=6, roadYM=-.3, keep=True), put('as_moto', 13197, 'right', 6.8, facing='along', rot=9, keep=True)]
    # heliconias where a verge was bare: Vista Hermosa's right side, the shade below Los Pinos
    P += [put('kv_heliconia', m + r.randint(-4, 4), sd, round(r.uniform(6.4, 9.2), 1), rot=r.randint(0, 359), scale=round(r.uniform(.85, 1.2), 2), clearM=2, keep=True) for a, b, st, sds in ((3560, 4240, 38, ['right']), (4610, 4790, 16, ['right']), (5010, 5440, 36, ['right']), (10580, 11080, 34, ['left', 'right']), (13400, 13640, 24, ['left']), (14390, 14700, 15, ['left', 'right'])) for m in range(a, b, st) for sd in sds]
    # the white figure on its hill over Cali (toolbox/landmarks/far-city.js) four times its size, so that it stands on the skyline from the lookout
    next(q for q in S['farCity']['landmarks'] if q['kind'] == 'cristo')['heightM'] = 110
    # km 16.43: a blank white house stood in the crowd's back; a restaurant with its tables takes the place
    P += [put('as_restaurante', 16436, 'right', 15.5, clearM=15, keep=True)]
