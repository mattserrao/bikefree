"""What stands where: the lookout moved to where the city shows, the painted wall of San Ignacio, the school's yard, El Saladito's chiva, the garden and the sloth in the cloud forest."""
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
    S['heroFronts']['assets'] = {k: v for k, v in S['heroFronts']['assets'].items() if k[-1] in '0346'}      # (four kinds between the streets, not eight: each kind costs up to six draws)
    # lighter to draw: the city's houses past 3.2 km are specks in the haze (the far city stays), fewer and larger pieces, larger tiles of trees
    S['buildingKit'].update(reachM=2600, chunkM=1000); S['buildings']['reachM'] = 3200; S['treeTileM'] = 900; S['life']['cows'] = [{**c, 'count': n} for c, n in zip(S['life']['cows'], (3, 2))]; S['vegetation']['forestDensity'] = .86
    # fewer kinds at one spot (each costs three draws along the whole view): the rare ones give their share to their neighbours
    Z = S['vegetation']['zones']; Z['bands'][1]['mix'] = {'guamo': .24, 'yarumo': .2, 'encenillo': .2, 'roble': .16, 'guadua': .2}; Z['town'] = {'mango': .32, 'platano': .24, 'palma': .16, 'guamo': .18, 'guayacan': .06, 'gualanday': .04}
    # the cloud forest: a garden for hummingbirds, a sloth
    P += [put('kv_colibri', 12620, 'left', 8.0, rot=-48, scale=1.45, clearM=14, roadYM=-.3, overRoad=True, keep=True), put('kv_perezoso', 14060, 'right', 8.0, rot=62, scale=1.5, clearM=6, overRoad=True, keep=True)]      # (overRoad: his bough may reach over the verge)
    P += [put('as_frutas', 8388, 'right', 6.6, clearM=23, roadYM=-.3, keep=True), put('as_mesas', 8396, 'right', 8.4, roadYM=-.4, keep=True)]      # (in place of a blank grey wall by the road)
    S['poles']['gaps'] = [[12010, 12190]]      # no wires across the waterfall
    # km 16.43: a blank white house stood in the crowd's back; a restaurant with its tables takes the place
    P += [put('as_restaurante', 16436, 'right', 15.5, clearM=15, keep=True)]
