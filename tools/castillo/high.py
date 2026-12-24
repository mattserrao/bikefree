"""Km 11.9–15.7: the last trees, bent, then flat; the leaf storm where they end; the bare pass."""


def apply(S, api):
    put, row, up, dn = (api[k] for k in ('put', 'row', 'up', 'dn')); P = S['place']; END = api['END']
    S['treeRows'] += [row(11750, 12950, 11, 'both', ('bandera0',), 7, latToM=50, gap=.08), row(12250, 13650, 9.5, 'both', ('nire1',), 17, latToM=40, gap=.15, scale=.85), row(11600, 12500, 12, 'both', ('nire0',), 22, latToM=44, gap=.15)]
    S['leafGust'] = {'zones': [{'fromM': 3000, 'toM': 4450, 'k': .10}, {'fromM': 9500, 'toM': 11500, 'k': .16}, {'fromM': 11650, 'toM': 13050, 'k': 1}], 'colors': ['#e0a63a', '#d9882a', '#c0641f', '#a83c1c', '#e8bd55'], 'windDeg': 135, 'mps': 11, 'count': 2600, 'sizeM': .105}
    P[:] = [p for p in P if not (p['asset'] == 'pt_piedras' and p['atM'] > 11600)]
    # what stands before the castle in the last picture: a camp on the plain, horses, great blocks the ice left
    P += [put(a, m, 'left', l, clearM=c, keep=True, **o) for a, m, l, c, o in (('pt_gaucho', 15606, 40, 6, {'scale': 1.15}), ('pt_gaucho', 15640, 60, 6, {'rot': 140}), ('cs_piedra', 15652, 30, 4, {'scale': 1.7}), ('cs_piedrab', 15590, 58, 4, {'scale': 2.2, 'rot': 70}), ('cs_piedra', 15560, 84, 4, {'scale': 2.4, 'rot': 200}), ('pt_asado', 15634, 46, 5, {}), ('pt_banderacl', 15622, 44, 2, {}))]
    n = 0
    for m in range(12700, int(END) - 40, 34):
        n += 1; a = ('cs_piedra', 'cs_piedrab')[n % 2]; sd = ('left', 'right')[(n * 5 // 3) % 2]
        if m > api['FIN'] - 260 and n % 3 or sd == 'right' and 14150 < m < 14290: continue
        P.append(put(a, m, sd, 9.5 + (n * 13) % 30, clearM=4, unlessBuilt=5, rot=(n * 47) % 360, scale=round(.7 + .22 * ((n * 3) % 5), 2)))
    P += [put('cs_huemules', 14524, 'left', 10.8, clearM=6, rot=20, scale=1.4, keep=True)]
    for b in S['boards']:
        if b['title'] == 'Huemules': b['atM'] = 14150
    # what the wind and the snow ask of a road: a windsock, poles for the ploughs
    P += [put('cs_manga', m, sd, 9, clearM=3, scale=1.25) for m, sd in ((13330, 'left'), (14700, 'right'))] + [put('cs_balizas', m, sd, 5.9, clearM=1, facing='along', rot=90) for k, m in enumerate(range(13100, 15080, 96)) for sd in ('left', 'right') if not (sd == 'right' and (13150 < m < 13720 or 14040 < m < 14520))]
    for q in S['raceDay']['barriers']:
        if q['fromM'] > 15000: q['fromM'] = 15396      # (no barriers without people behind them)
