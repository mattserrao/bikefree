"""Km 0–11.9: the village, the ranches, the gold avenue, the old fire country, El Arbolito, the Devil's Slope."""


def apply(S, api):
    put, row, things, up, dn = (api[k] for k in ('put', 'row', 'things', 'up', 'dn')); P = S['place']; R = api['R']
    # the bleached trunks the old fires left (the text has always promised them): lying in the pastures, standing on the slopes, thickest between km 4.5 and 8.4
    k = 0
    for p in P:
        if p['asset'] == 'pt_tronco': p['asset'] = 'cs_tronco'; k += 1
    P += [put('cs_tronco', 4560 + k * 118, ('left', 'right')[(k * 3 // 2) % 2], 15 + (k * 11) % 34, clearM=4, unlessBuilt=6, rot=(k * 67) % 360, scale=round(.9 + .22 * (k % 4), 2)) for k in range(33) if not 5950 < 4560 + k * 118 < 6950]
    P[:] = [p for p in P if not (p['asset'] == 'cs_tronco' and 5950 < p['atM'] < 6950)]      # (between the two scars the wood is whole)
    dead, gold, red, nire = ('lenga0',), ('lengaoro0', 'lengaoro1'), ('lengaroja0', 'lengaoro1', 'lengaroja1'), ('nire0',)
    old = [q for q in S['treeRows'] if q['species'][0].startswith('alamo')]      # (the ranches' poplars stay where they are, yellow now)
    S['treeRows'] = old + [
        row(3020, 4400, 8.6, 'right', gold, 6.5, latToM=11, gap=.04), row(3450, 4400, 8.6, 'left', gold, 6.5, latToM=11, gap=.04), row(3020, 4400, 16, 'right', gold, 7, latToM=44, gap=.06), row(3460, 4400, 16, 'left', gold, 11, latToM=40, gap=.08),      # (the avenue; its left side thin farther out: the castle stands there)
        row(4650, 5950, 12, 'both', dead, 17, latToM=90, gap=.1), row(6950, 8380, 12, 'both', dead, 12, latToM=80, gap=.1), row(860, 1260, 13, 'right', gold, 13, latToM=52, gap=.1), row(900, 1240, 16, 'left', nire, 30, latToM=50), row(4650, 5120, 13, 'both', nire, 44, latToM=60, gap=.15), row(5300, 8300, 13, 'both', nire, 44, latToM=60, gap=.15),
        row(9300, 9500, 10, 'right', red, 17, latToM=34, gap=.12), row(9500, 9850, 10, 'both', red, 17, latToM=34, gap=.12), row(9850, 9950, 10, 'right', red, 17, latToM=34), row(9950, 11000, 10, 'both', red, 17, latToM=34, gap=.12), row(11000, 11950, 11, 'both', ('lengaroja0', 'lengaoro1'), 24, latToM=42, gap=.2)]
    S['treeTileM'] = 1280
    # the two great scars of the old fires: silver snags, low regrowth, grass, and over them the castle
    from castillo import way
    W = way(); S['burns'] = []
    for m, length, wide in ((5000, 760, 560), (5640, 760, 520), (7250, 700, 520), (7900, 720, 560)): la, lo = W.at(m, -40); S['burns'].append({'name': f'Old fire {m}', 'lat': la, 'lon': lo, 'lengthM': length, 'widthM': wide, 'angle': round(90 - W.head(m))})
    Z = S['vegetation']['zones']; Z['roles'] = {**Z['roles'], 'snag': ['lenga0', 'lenga1'], 'regrowth': ['nire0', 'nire1'], 'fireweed': 'coironalto', 'krummholz': ['lenga0', 'lenga1']}; Z['alpine'] = {'lenga': 1}      # (nothing woody of its own accord above the last trees: red dots on every far slope; what grows there is planted, high.py)
    S['suite']['trees'] = {**S['suite']['trees'], 'lenga0': 'snag', 'lenga1': 'snag', 'nire0': 'maplered', 'bandera0': 'maplegold', 'bandera1': 'maplegold'}      # (the phones' version: silver dead trees, autumn colour there too)
    # fallen leaves along the avenue and through the red bends
    S['paving'] = S['paving'] + [{'fromM': a, 'toM': b, 'reachM': 8.4, 'color': c, 'pattern': 'gravel', 'mesh': False, 'town': False} for a, b, c in ((3060, 4380, '#8f6c2c'), (9360, 9840, '#86552a'), (10440, 10980, '#86552a'))]
    # one tree alone: El Arbolito, "the little tree" the place is named for (at 14.5 m: the game's rule keeps every second tree by its place, and drops one at 13)
    S['treeRows'].append(row(8584, 8590, 14.5, 'left', ('bandera1',), 30, gap=0, scale=1.45))
    # broken stone paving in open country: gone; a gravel lay-by at El Arbolito and at the top in its place
    F, E = api['FIN'], api['END']; S['paving'] = [q for q in S['paving'] if q['fromM'] < 100] + [{'fromM': a, 'toM': b, 'reachM': 8, 'color': '#8d8374', 'pattern': 'gravel', 'mesh': False, 'town': False} for a, b in ((8540, 8620), (F - 70, E))]
    S['mountainRoad']['guardwalls'] = [{**q, 'tidy': True, 'minRunM': 60} for q in S['mountainRoad']['guardwalls']]
    S['mountainRoad']['waterfalls'] = S['mountainRoad']['waterfalls'][2:3]      # (the two on the right were a white line up a smooth cone)
    P += [put('cs_carpintero', 9890, 'left', 10.5, clearM=5, scale=1.3, keep=True)]
    # the burnt country's own things, one by one: a chimney where a house stood, a sawmill at work on the dead wood
    P += [put('cs_chimenea', 5186, 'right', 16, clearM=9, keep=True), put('cs_aserradero', 6604, 'right', 20, clearM=14, keep=True), put('cs_chimenea', 7690, 'left', 16, clearM=9, keep=True, rot=150)]
    for b in S['boards']: b['front'] = True
    # the church on level ground at the far end of the village (its corner hung a metre in the air); the house that stood in the other leg's lane gone; the village's edge lived in
    P[:] = [p for p in P if not (p['asset'] == 'pt_iglesia' or (p['asset'] == 'pt_casa' and p['atM'] == 62) or (p['asset'] == 'pt_mirador' and 11000 < p['atM'] < 11400))]
    P += [put('cs_iglesia', 500, 'left', 27, clearM=15, unlessBuilt=9, keep=True), put('pt_mirador', 11186, 'left', 13, clearM=7, keep=True)]
    P += [put(a, m, sd, l, clearM=10, unlessBuilt=9) for a, m, sd, l in (('pt_casa', 388, 'right', 16), ('pt_almacen', 424, 'right', 17), ('pt_casac', 462, 'right', 16), ('pt_casab', 566, 'right', 15), ('pt_casac', 592, 'left', 15), ('pt_galpon', 660, 'left', 24), ('pt_casa', 1040, 'right', 16), ('pt_casab', 1180, 'left', 16))]
    P += [put('pt_lenas', m, sd, 10.5, clearM=4, unlessBuilt=4) for m, sd in ((438, 'left'), (552, 'left'), (612, 'right'), (1066, 'right'))] + [put('pt_camioneta', m, sd, 7.4, clearM=3, facing='along') for m, sd in ((548, 'right'), (1024, 'right'))] + [put('pt_ovejas', 760, 'right', 16, clearM=6), put('pt_gaucho', 1310, 'left', 12, clearM=5)]
    # the map's footpaths over the fields led nowhere; the lay-by's raised floor swallowed the crowd's feet
    S['places'] = {**S['places'], 'lanes': False}; S['lookouts'] = []
    # people at the sawmill; something of size on the long straight before El Arbolito
    P += [put('pt_asado', 6582, 'right', 14, clearM=5, keep=True), put('pt_camioneta', 6627, 'right', 11, clearM=4, keep=True, rot=35), put('pt_galpon', 7440, 'right', 25, clearM=16), put('pt_molino', 7560, 'right', 17, clearM=5), put('pt_gaucho', 7620, 'left', 13, clearM=5), put('pt_ovejas', 7960, 'left', 15, clearM=6), put('pt_estancia', 8080, 'right', 24, clearM=15)]
