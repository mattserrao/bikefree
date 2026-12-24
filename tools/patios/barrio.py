"""[patios treatment, 23 Dec 2026] San Luis, km 5–6.9: a hill barrio as a street. Rows of painted houses with shops below, side by side on the back of the pavement wherever the land lets them stand; walls, bars, hedges and gates before the
plots between; stairs up between houses; poles and their wires, stalls, motorbikes, a small bus; people all along."""
import random
from patios import lap
from patios.ground import rise
from patios.road import at

FROM, TO = 4992, 6872
KEEP = [(5118, 5150, -1), (5372, 5396, -1), (5372, 5396, 1), (5492, 5522, -1), (6022, 6058, -1), (6092, 6110, -1), (6560, 6584, -1), (5640, 5672, 1), (6236, 6262, 1), (6700, 6730, 1)]      # streams, the school's front, the chapel, small squares


def edge(m, sd): q = at(m); return q[2] + q[3] if sd < 0 else q[4] + q[5]


def runs(sd):
    """where a row can stand: [(from, to)]"""
    out, a = [], None
    for m in range(FROM, TO + 10, 6):
        ok = m < TO and -8 < rise(m, sd, 15) < 2.8 and -14 < rise(m, sd, 25) < 5.2 and not any(u - 2 < m < v + 2 for u, v, s in KEEP if s == sd)
        if ok and a is None: a = m
        if not ok and a is not None:
            if m - 6 - a >= 12: out.append((a, m - 6))
            a = None
    return out


def apply(S, api):
    R = random.Random(505); CB, T, A = S['cityBlocks'], S['street'], S['avenue']; items, every = T['items'], T['every']; name = {1: 'right', -1: 'left'}
    mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + 5 + pad for q in A['streets'])
    it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    rows, plots = [], []
    for sd in (-1, 1):
        for a, b in runs(sd):
            m = a
            while m < b - 11:      # (rows of 26–52 m, then a plot)
                e = min(b, m + R.choice((26, 34, 41, 52))); rows.append((m, e, sd)); m = e
                if m < b - 14: w = R.choice((7, 9, 12)); plots.append((m, m + w, sd)); m += w
    CB['infill'] += [{'fromM': a, 'toM': b, 'side': name[sd], 'lat': round(edge((a + b) / 2, sd) + .35, 2), 'kind': 'co-barrio-row', 'widths': [6.2, 5.2, 7.4, 5.6, 8.2, 6.0, 6.8]} for a, b, sd in rows]
    # what closes everything else: nothing where a house or a side street is (tokyo-street.js fences sees to it)
    kinds = ('reja', 'murobajo', 'seto', 'reja', 'seto', 'murobajo')
    for sd in (-1, 1):
        m, k = FROM - 4, 0
        while m < TO:
            e = m + 36
            T['fences'].append({'fromM': m, 'toM': e, 'side': name[sd], 'asset': kinds[(k + (sd > 0)) % 6] if rise(m + 18, sd, 9) < 2.4 else ('murobajo', 'seto')[k % 2], 'stepM': 3.0, 'back': .35, 'tight': 1, 'clearM': 2.4})
            m = e; k += 1
    S.setdefault('bankWalls', []).append({'fromM': FROM - 6, 'toM': TO + 4, 'minM': .65, 'maxM': 2.3, 'parapetM': 0, 'color': '#c49a82', 'cap': '#d8cfbf', 'bed': '#4a5f2e'})
    # plots: a stair up, a gate, a café's tables, washing and hens
    for k, (a, b, sd) in enumerate(plots):
        m, l = (a + b) / 2, edge((a + b) / 2, sd)
        if mouth(m, sd, 2): continue
        up = rise(m, sd, 15)
        if up > .8: it(f'escalera{k % 2}', m, sd, l + .3, keep=True, foot=False)
        elif k % 3 == 0: it('ropa', m, sd, l + 3.4); it('gallinas', m + 1, sd, l + 2.0)
        elif k % 3 == 1: it(f'mesas{k % 3}', m, sd, l + 2.2)
        else: it('portada', m, sd, l + .5, foot=False)
    # poles down one side, their wires from one to the next
    for m in range(FROM + 14, TO - 8, 30): it('poste', m + (0 if not mouth(m, -1, -2) else 5), -1, at(m)[2] + .45, foot=False, keep=True)
    LIFE = ['maceta0', 'motos', 'pizarra', 'frutas', 'maceta1', 'banca', 'arepas', 'bicisuelo', 'maceta2', 'pizarra', 'jugos']
    for a, b, sd in rows:
        k = 0; m = a + 4
        while m < b - 3:
            q = LIFE[R.randrange(len(LIFE))]; big = q in ('frutas', 'arepas', 'jugos', 'motos')
            if not mouth(m, sd, 3) and not (sd < 0 and big): it(q, m, sd, edge(m, sd) - (1.05 if big else .45), **({'scale': .86} if big else {}))
            m += R.uniform(7, 13); k += 1
    for m, sd in ((5082, 1), (5752, -1), (6386, 1), (6660, 1)): it('paradero', m, sd, edge(m, sd) + .6, keep=True)
    # bright walls on the banks, in turn
    S['streetPeople'] = {'seed': 57, 'smooth': 1, 'look': {'hairs': [0, 0, 0, 1, 1, 2], 'skin': ['#d9a47a', '#c98f5e', '#e2b48c', '#b87c50', '#8a5a3a'], 'jackets': .4, 'sleeves': .55, 'skirts': .14, 'caps': .18, 'packs': .16, 'shirts': ['#f2c230', '#c8322c', '#2458a6', '#f3efe6', '#2f8f6a', '#e2703a', '#7a3a5a', '#23262a', '#8fb0c0']},
                         'zones': [{'fromM': 20, 'toM': 755, 'per100': 6, 'walk': [1.2, 3.0]}, {'fromM': 770, 'toM': 1600, 'per100': 2.5, 'walk': [1.0, 2.3]}, {'fromM': 2655, 'toM': 2785, 'per100': 5, 'walk': [1.0, 2.6], 'side': 'left'}, {'fromM': 2866, 'toM': 3000, 'per100': 16, 'walk': [1.4, 5.0], 'side': 'left'}, {'fromM': 3226, 'toM': 3322, 'per100': 12, 'walk': [1.0, 2.5], 'side': 'left'}, {'fromM': 3336, 'toM': 3426, 'per100': 22, 'walk': [1.6, 7.6], 'side': 'left'},
                                   {'fromM': 4506, 'toM': 4594, 'per100': 7, 'walk': [1.2, 2.9], 'side': 'left'}, {'fromM': 5000, 'toM': 5400, 'per100': 6, 'walk': [.8, 1.9]}, {'fromM': 5400, 'toM': 6000, 'per100': 7, 'walk': [.8, 1.9]}, {'fromM': 6000, 'toM': 6350, 'per100': 11, 'walk': [.8, 1.9]}, {'fromM': 6350, 'toM': 6860, 'per100': 6, 'walk': [.8, 1.9]}, {'fromM': 6900, 'toM': 7140, 'per100': 10, 'walk': [.9, 2.7]}]}
    api['rows'] = rows
    # the few bare end walls that meet the rider: painted (walls.json, read off the drawn city; again when a row of houses moves)
    import json, os
    for k, (s, l, w, h, xz, yaw, y) in enumerate(json.load(open(os.path.join(api['ROOT'], 'tools/patios/walls.json')))['walls']):
        items.append({'asset': f'mural{k % 4}', 'atM': s, 'side': name[1 if l > 0 else -1], 'lat': abs(l), 'r': .1, 'xz': xz, 'yaw': yaw, 'y': round(y + .5, 2), 'scale': 1.15, 'foot': False, 'keep': True})
    # the chapel on its small green behind the wall
    from patios.city import lot
    CB['areas'].append(lot(lap(), 6040, -27, 40, 34))
    S['treeRows'].append({'fromM': 6012, 'toM': 6072, 'lateralM': 34, 'latToM': 46, 'everyM': 7, 'sides': 'left', 'species': ['guamo0', 'gualanday0', 'guamo1'], 'gap': 0, 'scale': .75})
    it('perro', 6034, -1, 8.2)
    CB['areas'] += [lot(lap(), 5386, 24, 44, 34)]      # (a shop half under the bank)
    it('capilla', 6040, -1, 15.5, keep=True, foot=False); it('banca', 6031, -1, 8.4); it('banca', 6049, -1, 8.4); it('sietecueros', 6028, -1, 12.5); it('sietecueros', 6053, -1, 13.0)
