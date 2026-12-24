"""Km 11.9–15.7: the last trees, bent, then flat; the leaf storm where they end; the bare pass."""


def apply(S, api):
    put, row, up, dn = (api[k] for k in ('put', 'row', 'up', 'dn')); P = S['place']; END = api['END']
    S['treeRows'] += [row(11750, 12950, 11, 'both', ('bandera0',), 15, latToM=52, gap=.12), row(12250, 13650, 9.5, 'both', ('nire1',), 6, latToM=40, gap=.15), row(11600, 12500, 12, 'both', ('nire0',), 22, latToM=44, gap=.15)]
    S['leafGust'] = {'zones': [{'fromM': 3000, 'toM': 4450, 'k': .10}, {'fromM': 9500, 'toM': 11500, 'k': .16}, {'fromM': 11650, 'toM': 13050, 'k': 1}], 'colors': ['#e0a63a', '#d9882a', '#c0641f', '#a83c1c', '#e8bd55'], 'windDeg': 135, 'mps': 11, 'count': 2600, 'sizeM': .105}
    P[:] = [p for p in P if not (p['asset'] == 'pt_piedras' and p['atM'] > 11600)]
    n = 0
    for m in range(12700, int(END) - 40, 34):
        n += 1; a = ('cs_piedra', 'cs_piedrab')[n % 2]; sd = ('left', 'right')[(n * 5 // 3) % 2]
        if m > api['FIN'] - 260 and n % 3: continue
        P.append(put(a, m, sd, 9.5 + (n * 13) % 30, clearM=4, unlessBuilt=5, rot=(n * 47) % 360, scale=round(.7 + .22 * ((n * 3) % 5), 2)))
    P += [put('cs_huemules', 13935, up(13935), 12.5, clearM=6, rot=200, scale=1.25)]
