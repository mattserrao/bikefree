"""[patios treatment, 23 Dec 2026] The top, km 6.9–7.5: the cafés where every rider stops. Rows of shops, juice and arepa stalls, bicycles against every rail, the toll's roof at the end of the road; and the avenue below, km 0–2.1: lamps, kiosks, flowers, a bus."""
import random
from patios.ground import rise
from patios.road import at


def apply(S, api):
    END, FIN = api['END'], api['FIN']; R = random.Random(77); T, CB, A = S['street'], S['cityBlocks'], S['avenue']; items = T['items']; name = {1: 'right', -1: 'left'}
    mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + 5 + pad for q in A['streets'])
    kerb = lambda m, sd: at(m)[2] if sd < 0 else at(m)[4]
    edge = lambda m, sd: (at(m)[2] + at(m)[3]) if sd < 0 else (at(m)[4] + at(m)[5])
    def it(a, m, sd, lat, **o):
        if not mouth(m, sd, 1): items.append({'asset': a, 'atM': round(m, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    # ---- the models of the first build that stood on the pavement or in the air
    S.pop('oldTown', None); gone = ('co_parador', 'as_mesas', 'as_iglesia', 'pk_arepas', 'pk_jugos', 'pk_bicis', 'as_moto', 'as_kiosko', 'co_mojon', 'pk_baranda', 'co_fruta', 'co_renault', 'co_camioneta', 'as_banca', 'co_obleas', 'as_galpon', 'co_letrero', 'co_muropiedra')
    S['place'] = [p for p in S['place'] if not p['asset'].startswith(gone)]
    S['company'] = 7      # (a Sunday: other riders on the road)
    # ---- rows at the top, open where the ground is not level
    for a, b, sd in ((6900, 6990, -1), (6904, 6968, 1), (7006, 7090, -1), (7000, 7060, 1), (7104, 7160, -1), (7092, 7150, 1), (7196, 7290, -1), (7300, 7376, -1), (7210, 7262, 1)):
        if abs(rise(a + 20, sd, 15)) < 9: CB['infill'].append({'fromM': a, 'toM': b, 'side': name[sd], 'lat': round(edge(a + 5, sd) + .35, 2), 'kind': 'co-barrio-row', 'widths': [7.2, 6.0, 8.4, 6.6, 7.8]})
    S['bankWalls'].append({'fromM': 6884, 'toM': END - 6, 'minM': .4, 'maxM': 2.6, 'parapetM': .8, 'color': '#c49a82', 'cap': '#d8cfbf', 'bed': '#4a5f2e'})
    seq = ['mesas0', 'pizarra', 'bicis', 'jugos', 'maceta0', 'mesas1', 'arepas', 'maceta1', 'bicis', 'mesas2', 'frutas', 'pizarra', 'maceta2', 'banca']
    crowd = [(z['fromM'] - 6, z['toM'] + 6) for z in S['raceDay']['crowd'] if z['fromM'] > 6600]
    for sd in (-1, 1):
        m, k = 6896 + (4 if sd > 0 else 0), 0
        while m < 7430:
            if not any(a < m < b for a, b in crowd): it(seq[(k + (sd > 0) * 5) % len(seq)], m, sd, edge(m, sd) - .95, scale=.9)
            m += 9.5; k += 1
    for m, sd, a in ((7178, -1, 'bicis'), (7184, 1, 'jugos'), (7170, 1, 'mesas1'), (7294, -1, 'arepas'), (7284, 1, 'bicis')): it(a, m, sd, edge(m, sd) + 1.3)
    for m in range(6900, 7340, 30): it('poste', m, -1, kerb(m, -1) + .45, foot=False)
    # ---- the avenue: lamps to both sides, a kiosk at the corners, flowers, the bus that goes up to San Luis
    for m in range(36, 2120, 34):
        sd = (-1, 1)[(m // 34) % 2]; it('farol', m, sd, kerb(m, sd) + .55, foot=False)
    for m, sd, a in ((230, 1, 'chaza'), (330, -1, 'paradero'), (384, 1, 'frutas'), (452, -1, 'chaza'), (520, 1, 'mesas1'), (560, -1, 'mesas0'), (610, 1, 'jugos'), (655, -1, 'bicis'), (690, 1, 'chaza'), (735, -1, 'frutas'), (970, 1, 'paradero'), (1010, -1, 'arepas'), (1385, -1, 'chaza'), (1890, -1, 'paradero')): it(a, m, sd, edge(m, sd) - (.5 if a == 'paradero' else .95))
    for m in range(240, 2100, 23):
        for sd in (-1, 1):
            if R.random() < .55: it(R.choice(('maceta0', 'maceta1', 'maceta2', 'banca', 'pizarra') if m < 760 else ('maceta0', 'maceta2', 'banca')), m + R.uniform(-5, 5), sd, edge(m, sd) - .5)
    # what closes the gardens between the houses: hedge, bars or a low wall
    for sd in (-1, 1):
        for k, m in enumerate(range(214, 2130, 48)): T['fences'].append({'fromM': m, 'toM': m + 48, 'side': name[sd], 'asset': ('seto', 'reja', 'seto', 'murobajo')[(k * 3 + (sd > 0)) % 4], 'stepM': 3.0, 'back': .4, 'tight': 1, 'clearM': 2.4})
    for b in S['boards']: b['front'] = True
    # ---- round the finish: trees behind the crowd, tables and bicycles on the grass
    S['treeRows'] += [{'fromM': 7378, 'toM': END - 24, 'lateralM': 15, 'latToM': 30, 'everyM': 17, 'species': ['gualanday0', 'guayacan0', 'guamo0'], 'gap': .1, 'scale': .5}]
    ev = lambda things, sd, lat, step: T['every'].append({'fromM': 7384, 'toM': 7470, 'assets': list(things), 'side': name[sd], 'lat': lat, 'everyM': step, 'r': 1.2, 'inCrowd': True, 'spread': 1.2})
    for sd in (-1, 1): ev(('mesas0', 'jugos', 'mesas1', 'bicis', 'mesas2', 'arepas'), sd, 11.6, 10); ev(('mata0', 'mata1', 'maceta0', 'mata2'), sd, 15.5, 6)
