"""Something every kilometre or so: farms, stalls, a flower house, a milk stand, mules, potatoes, falls, a slip, a shrine, look-outs, a refuge, a tarn. Metres ridden; sides written down (no height tiles needed)."""

import math

from . import SHELVES, FALLS, BROOK, way

HOUSE = lambda a, m, sd, off=9, **k: {'asset': a, 'atM': m, 'side': sd, 'offM': off, **k}


def apply(S, api):
    put, FIN, END = api['put'], api['FIN'], api['END']; P = S['place']; S['kits'] = S['kits'] + ['models/letras/road.json', 'models/falls/bush.json', 'models/colombia/cocora.json']
    # what stood without a reason, in the bank or in the air: the row of the first build (its farms, cows, cans and fences come back below on level ground)
    GONE = ('co_finca', 'co_fincab', 'co_fincac', 'co_elda', 'co_establo', 'co_vacas', 'co_cantinas', 'co_portadafinca', 'co_derrumbe', 'co_cercaviva', 'co_condor', 'co_antenas', 'as_moto')
    P[:] = [q for q in P if not (q['asset'] in GONE or q['asset'] in ('co_fonda', 'co_parador', 'co_paradorb', 'co_fruta', 'co_obleas', 'co_camion', 'co_renault', 'co_renaultb', 'co_camioneta', 'as_auto') and 700 < q.get('atM', 0) < FIN - 450 and not 18900 < q['atM'] < 19330)]
    K = lambda a, m, sd, l, **o: put(a, m, sd, l, keep=True, clearM=o.pop('clearM', 5), unlessBuilt=2, **o)
    along = lambda a, m, sd, l, **o: K(a, m, sd, l, facing='along', **o)
    gate = lambda m, sd: K('co_portadafinca', m, sd, 7.6, clearM=3)
    def fence(a, b, sd, l=7.4): return [put('co_cercaviva', round(m, 1), sd, l, facing='along', rot=90, lean=True, unlessBuilt=3) for m in [a + 6 * k for k in range(int((b - a) / 6))]]

    # 1 · coffee, km 0.5-6.3
    P += [K('co_finca', 1158, 'right', 21, clearM=11), K('co_elda', 1131, 'right', 26, clearM=8), gate(1108, 'right'), K('co_willys', 1183, 'right', 11, rot=40)]
    P += [K('lt_puesto', 2262, 'right', 9.5), along('lt_mulas', 2300, 'left', 6.6, rot=90), K('co_willysc', 2243, 'right', 8.6, rot=70)]
    P += [K('lt_patio', 3084, 'right', 13.5, clearM=9), K('co_fincac', 3108, 'right', 25, clearM=10), K('lt_campesinob', 3062, 'right', 6.6), gate(3056, 'right')]
    P += [K('co_guadual', 4424, 'right', 11, clearM=7), along('co_willysb', 4402, 'right', 7.4), K('lt_campesinoa', 4412, 'right', 7.0, rot=-30)]
    P += [K('co_fincab', 5516, 'right', 22, clearM=10), K('co_elda', 5540, 'right', 26, clearM=8), gate(5496, 'right'), K('lt_campesinoc', 5530, 'right', 8.4)]
    # 2 · down to the Santa Helena, km 6.4-10
    P += [K('co_truchera', 7500, 'right', 18, clearM=11), along('co_renaultb', 7478, 'right', 8.2), K('lt_campesinoa', 7514, 'right', 8.8)]
    P += [K('lt_campesinob', 8240, 'right', 6.8, rot=20)]
    P += [K('lt_hortensias', 9342, 'left', 14, clearM=10), K('lt_campesinoc', 9316, 'left', 6.8, rot=25), along('co_camioneta', 9372, 'left', 8)]
    S['bridges'] = [{'fromM': BROOK - 17, 'toM': BROOK + 17, 'name': 'Puente Santa Helena', 'joined': True, 'creek': {'name': 'Quebrada Santa Helena', 'widthM': 6}}]
    # 3 · the dairy ridge, km 10.4-19
    P += [K('co_fonda', 10592, 'left', 13.5, clearM=9), K('co_parador', 10632, 'right', 14, clearM=10), K('lt_cantinas', 10676, 'left', 6.7)]
    P += [K('lt_mirador', 11760, 'right', 9.2, clearM=9), along('co_renaultb', 11788, 'right', 7.2), K('co_obleas', 11736, 'right', 8)]
    P += [K('lt_cantinas', 12822, 'left', 7.0), K('co_establo', 12838, 'left', 15.5, clearM=9), along('co_camion', 12858, 'left', 8.2), K('lt_campesinoa', 12811, 'left', 6.6, rot=-40)] + fence(12700, 12796, 'left') + fence(12880, 12990, 'left')
    P += [along('lt_mulas', 13985, 'left', 7.4, rot=90), K('co_fincab', 13998, 'left', 20, clearM=9)]
    P += [K('co_parador', 14332, 'right', 14.5, clearM=10), along('co_camion', 14362, 'right', 8.6), along('co_renault', 14306, 'right', 8), K('co_fruta', 14348, 'right', 8.6)]
    P += [K('lt_puesto', 15074, 'left', 9.5), K('co_fincac', 15094, 'left', 21, clearM=10)] + fence(15110, 15200, 'left')
    P += [K('co_fonda', 15896, 'left', 13.5, clearM=9), K('co_caballos', 15918, 'left', 11), along('co_renaultb', 15874, 'left', 7.8)]
    P += [K('lt_campesinob', 17012, 'left', 7.2, rot=30), gate(17034, 'left')] + fence(16760, 17026, 'left') + fence(17042, 17380, 'left')
    P += [K('lt_papa', 18102, 'right', 18, clearM=13, lean=True), along('co_willysc', 18078, 'right', 7.8), K('lt_campesinoa', 18126, 'right', 7.4)]
    for a, b, sd in ((11040, 11480, 'right'), (11980, 12560, 'right'), (13060, 13480, 'left'), (14420, 14980, 'left'), (15260, 15760, 'right'), (15960, 16640, 'right'), (17440, 17960, 'right'), (18180, 18700, 'left')): P += fence(a, b, sd, 7.9 if sd == 'right' else 7.4)
    P += [K('co_vacas', m, sd, l, rot=r) for m, sd, l, r in ((11300, 'right', 15, 20), (12250, 'right', 14, 200), (14560, 'left', 12, 80), (16320, 'right', 14, 140), (17700, 'right', 13, 10))]
    hedge = lambda a, b, sd, l=6.9: [put('lt_seto', round(m, 1), sd, l, facing='along', rot=90, lean=True, unlessBuilt=3) for m in [a + 6 * k for k in range(int((b - a) / 6))]]
    for a, b, sd in ((880, 1100, 'right'), (5380, 5490, 'right'), (11560, 11720, 'left'), (15220, 15460, 'left'), (16420, 16700, 'left'), (17480, 17760, 'left'), (18720, 18830, 'right'), (20000, 20050, 'right'), (25600, 25700, 'right')): P += hedge(a, b, sd)
    P += [K('lt_paradero', m, sd, 7.6, clearM=4) for m, sd in ((6085, 'right'), (16235, 'right'), (27640, 'right'), (34060, 'right'))]
    # 4 · Delgaditas and La Albania
    P += [K('co_paradorb', 20078, 'right', 15, clearM=10), along('co_camion', 20104, 'right', 8.4), K('co_obleas', 20056, 'right', 8.4)]
    P += [K('co_vacas', 21044, 'left', 13), K('co_vacas', 21060, 'left', 21, rot=60), K('lt_campesinoc', 21030, 'left', 7.2), along('lt_mulas', 21100, 'left', 7.0, rot=90)] + fence(20880, 21016, 'left')
    # 5 · the cloud forest, km 21-30
    P += [K('lt_refugio', 23290, 'right', 14.5, scale=.82, clearM=9, y=.4), K('lt_campesinob', 23276, 'right', 6.8)]
    P += [K('co_parador', 25552, 'right', 14.5, clearM=10), along('co_camion', 25582, 'right', 8.2), K('co_fruta', 25530, 'right', 8.4), along('co_renault', 25520, 'right', 7.8), K('lt_campesinoa', 25541, 'right', 7.2)]
    P += [K('lt_derrumbe', 26082, 'right', 10.8, clearM=7)]
    P += [K('lt_oso', 28150, 'right', 8.2, clearM=3, rot=-25, scale=1.15)]
    for a, b, step in ((20900, 26000, 190), (26900, 30100, 210)):
        m, k = a, 0
        while m < b: sd = 'left' if k % 3 == 1 else 'right'; P.append(along('fc_log' if k % 2 else 'fc_mossrock', round(m), sd, 7.6 + 1.7 * (k % 3), rot=90 if k % 2 else 40 * k % 360, scale=round(.62 + .13 * (k % 4), 2), clearM=2, **({'lean': True} if k % 2 else {}))); m += step * (.7 + .15 * (k * 7 % 5)); k += 1
    # 6 · the shrine and out of the cloud, km 30.3-33.5
    P[:] = [q for q in P if q['asset'] != 'as_gruta']; P += [K('as_gruta', 30300, 'right', 7.6, clearM=3), K('lt_campesinoc', 30294, 'right', 6.9, rot=150), K('lt_campesinoa', 30307, 'right', 7.0, rot=200)]
    P += [K('lt_mirador', 31266, 'left', 9.2, clearM=9), along('co_renault', 31294, 'left', 7.2), K('co_obleas', 31242, 'left', 7.8)]
    P += [K('lt_refugio', 33074, 'right', 17, clearM=9, y=.4), K('co_caballos', 33052, 'right', 11.5), K('lt_campesinob', 33092, 'right', 7.2)]
    # 7 · the moor, km 33.5-38.8
    P += [K('lt_laguna', 35440, 'right', 20, clearM=9, y=.2), K('lt_venados', 35476, 'right', 12)]
    P += [K('lt_mirador', 36040, 'left', 9.0, clearM=9), along('co_renaultb', 36066, 'left', 7.2)]
    P += [K('co_vacas', 37326, 'left', 14, rot=30), K('co_vacas', 37346, 'left', 19, rot=200), K('lt_campesinoc', 37310, 'left', 7), along('co_willys', 37356, 'left', 7.6)]
    P += [K('lt_refugio', 38262, 'right', 15, clearM=9, y=.45), K('co_caballos', 38284, 'right', 11)]
    P += [K('lt_venados', m, sd, l) for m, sd, l in ((32210, 'right', 11), (34240, 'left', 13), (36700, 'right', 15), (38540, 'left', 12))]
    P += [K('fc_tor', m, sd, l, rot=r, scale=s, clearM=3) for m, sd, l, r, s in ((32440, 'left', 10, 40, .6), (33420, 'right', 13, 200, .8), (34420, 'right', 11, 90, .7), (35020, 'left', 12, 10, .6), (36420, 'right', 12, 300, .9), (37020, 'left', 10, 130, .6), (37900, 'right', 13, 220, .8), (38660, 'left', 12, 80, .7))]
    P += [put('lt_puesto', 39096, 'right', 13, clearM=5), put('co_caballos', 39126, 'right', 15, clearM=5), put('co_fonda', 39060, 'right', 19, clearM=9), K('co_vacas', 28620, 'left', 13), K('co_vacas', 28760, 'left', 16, rot=70), K('lt_campesinoc', 28600, 'left', 7.2)] + fence(28480, 28900, 'left')
    # beyond the line, where the rider looks in the last metres: the pass's own inn, its name in big letters, a chiva and cars that came up to watch
    def past(asset, on, lat, face, **o):      # on: metres past the road's end; face: degrees it is turned from looking back down the road
        x, y = way.xy(END - .1); fx, fy = way.heading(END - 1); la, lo = way.geo(x + fx * on + fy * lat, y + fy * on - fx * lat); return {'asset': asset, 'lat': round(la, 6), 'lon': round(lo, 6), 'rot': round((math.degrees(math.atan2(fx, -fy)) + face) % 360, 1), **o}
    P += [past('co_fonda', 66, -9, 14), past('lt_refugio', 50, 13, -20), past('co_chiva', 34, -10.5, 100), past('co_renault', 22, 8.5, 90), past('co_renaultb', 28, 8.5, 90), past('co_bandera', 48, -5.5, 0), past('co_bandera', 48, 5.5, 0), past('co_obleas', 24, -9, 30)]
    # Mesones is a village now, not a stop; a few farms of the map's own set where the ground is level
    S['homes'] = {**S.get('homes', {'set': 'coffee', 'map': True, 'seed': 651}), 'fields': [{'fromM': 5496, 'toM': 5545, 'side': 'right', 'offM': [8, 16], 'asset': ['fm_platanos']}],
                  'place': [HOUSE('cf_iglesia', 10618, 'left', 12), HOUSE('cf_tienda', 10646, 'left', 9), HOUSE('cf_balcon', 10656, 'left', 9), HOUSE('cf_casa', 10668, 'left', 17), HOUSE('cf_esquina', 10540, 'left', 9), HOUSE('cf_casa', 10528, 'left', 9.5), HOUSE('cf_bareque', 10572, 'right', 10), HOUSE('cf_casa', 10588, 'right', 10), HOUSE('cf_balcon', 10604, 'right', 9.5), HOUSE('cf_tienda', 10614, 'right', 9.5), HOUSE('cf_finca', 10552, 'right', 13), HOUSE('cf_casa', 10672, 'right', 11),
                            HOUSE('cf_secadero', 1172, 'right', 30), HOUSE('cf_secadero', 3102, 'right', 33), HOUSE('cf_casa', 4434, 'right', 20), HOUSE('cf_casa', 7520, 'right', 13), HOUSE('cf_bareque', 9362, 'left', 26), HOUSE('cf_finca', 15882, 'left', 24), HOUSE('cf_bareque', 25568, 'right', 24)]}
    P += [K('fc_falls', m, sd, 10.5, clearM=0, y=0, scale=.62) for m, sd in FALLS]      # (phones draw these; the engine has its own, moving: js/engine/routes.js, falls)
    # the rail in whole runs, its ends turned down, open at every shelf; the old veils of water give way to real falls (js/engine/routes.js)
    MR = S['mountainRoad']; gaps = [{'fromM': m - h - 6, 'toM': m + h + 6, 'side': 1 if sd == 'right' else -1} for m, sd, h, *_ in SHELVES] + [{'fromM': 8508, 'toM': 8572}, {'fromM': 13500, 'toM': 13645, 'side': 1}] + [{'fromM': m - 16, 'toM': m + 16, 'side': 1 if sd == 'right' else -1} for m, sd in FALLS]
    for g in MR['guardwalls']: g.update(tidy=True, dropM=3.4, gaps=gaps)
    MR['waterfalls'] = []; MR['chevrons']['chevronDeg'] = 70
    S['rocks'] = {'kind': 'granite', 'amount': .45, 'sizeM': 11, 'veg': 1, 'crags': .35, 'color': '#716b5c'}
    B = S['boards']; [b.update(atM=a) for t, a in (('Mesones', 10500), ('Puerto Brasil', 25480)) for b in B if b.get('title') == t]
    B += [api['info'](11700, 'Mirador El Alto', '2 430 m.s.n.m.'), api['info'](16690, 'Palma de cera', 'Árbol nacional'), api['info'](28090, 'Oso andino', 'Despacio'), api['info'](31190, 'Mirador', 'Mar de nubes')]
