"""The road, its edges and what stands beside it: the old map's props sorted out (nothing in the lane, nothing sunk), Kanab's street closed off, ranches that have something close to the road, groves of juniper and cottonwoods by the washes."""
from . import plan as P, way as W


def apply(S, api):
    END, UT, row, pave = api['END'], api['UT'], api['row'], api['pave']; place = S['place']
    S['kits'].append('models/buttevalley/things.json')
    # ---- the old props: what stood in the lane, in the horses' way or sunk in the sand is gone; the carved rock had its back to the road
    def bad(q):
        m, l, a = q.get('atM', -1), q.get('lateralM', 0), q['asset']
        if a == 'ow_petroglyph' or (a == 'ow_corral' and 13700 < m < 13900) or (a == 'ow_fence' and (6560 < m < 6720 or l < 9.2)): return True
        if 10380 < m < 11440 and q.get('side') == 'right' and l < 34: return True
        if any(T[0][0] - 12 < m < T[-1][0] + 12 and (s == q.get('side')) and l < 40 for _, s, T, _ in P.WALLS): return True
        if a.startswith('vx_') and 11800 < m < 11900: return True
        return any(abs(m - b[0]) < 9 and (b[1] > 0) == (q.get('side') == 'right') for b in P.BLOCKS)
    place[:] = [q for q in place if not bad(q)]
    # ---- groves near the road, open sand between them; the wash in Johnson Canyon has cottonwoods
    J, C = ('oak0', 'oak1'), ('paloverde0', 'paloverde1'); g = lambda a, b, l, sd, sp=J, e=13, **o: row(a, b, l, sd, sp, e, **{'gap': .3, **o})
    S['treeRows'] = [row(500, P.US89 - 20, 10, 'both', C, 26), row(P.US89 + 20, 1440, 11, 'both', C, 47, gap=.25), row(P.US89 + 60, 1480, 17, 'right', J, 23, gap=.35), g(1580, 1660, 12, 'right'), g(1880, 1950, 13, 'left'), g(2300, 2390, 14, 'left', ('oak0', 'scots0')), g(2680, 2760, 12, 'right', C, 24), g(3080, 3150, 13, 'right'), g(3620, 3700, 12, 'left', ('oak0', 'scots0')), g(4180, 4240, 14, 'right'), g(4900, 4980, 12, 'right', ('oak0', 'scots0')), g(5380, 5460, 13, 'left'), g(5880, 5960, 12, 'left', C, 26), g(6420, 6500, 13, 'right'),
                     g(6880, 6930, 12, 'left'), g(8480, 8560, 13, 'right'), g(9180, 9240, 13, 'left'), g(9760, 9820, 12, 'right'), g(10480, 10560, 13, 'left', ('oak0', 'scots0')), g(10900, 10980, 14, 'left'), g(11300, 11360, 12, 'left'), g(12600, 12650, 12, 'right'), g(14220, 14300, 13, 'left', ('oak0', 'scots0')), g(14700, 14790, 12, 'left'), g(15180, 15260, 13, 'left', C, 24), g(15860, 15950, 12, 'left', ('oak0', 'scots0')), g(16240, 16320, 13, 'left'), g(16620, 16760, 12, 'left', C, 26),
                     g(18150, 18320, 11, 'left', C, 24), g(18240, 18420, 13, 'right', C, 26), g(18560, 18760, 12, 'right', C, 27), g(18980, 19080, 15, 'right', C, 24), g(19240, 19420, 17, 'right', ('oak0', 'scots0'), 19)]
    put = lambda a, m, sd, l, **o: place.append({'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'clearM': 9, **o}); put('by_post', 2110, 'right', 17); put('by_arrow', 2050, 'right', 11, clearM=3); put('by_motel', 1190, 'right', 19, clearM=12); put('by_screen', 5880, 'right', 27, clearM=14); put('ow_trailer', 19520, 'right', 20, rot=12); put('ow_trailer', 19552, 'right', 27, rot=-20); put('ow_trailer', 19590, 'right', 21, rot=5)
    # ---- Kanab's street: slabs to a clean end, no lots behind it
    S['paving'] = [q for q in S['paving'] if not 460 < q['fromM'] < 480 and q['toM'] < END - 300] + [q for q in S['paving'] if q['toM'] >= END - 300 and q['fromM'] < END - 40]
    S['poles']['gaps'] = [[0, 480], [4350, 4950], [P.GRAVEL, P.PAVED], [16900, 18250], [18600, END]]
    S['noGantryM'] = [P.FINISH, 19660]      # (the timed sprint ends under the race's own arch)
    S['raceDay']['flammeRouge'] = False
    for c in S['raceDay']['crowd']:      # (out in the desert a handful who drove there, not a wall of people)
        if c['name'] in ('The Mittens', 'Merrick Butte', 'The Three Sisters'): mid = (c['fromM'] + c['toM']) // 2; c.update(fromM=mid - 16, toM=mid + 16, perM=.34, rows=1)
    S['raceDay']['paint'] = [q for q in S['raceDay']['paint'] if q['fromM'] < 300 or q['fromM'] > 19000]
    S['noGantryM'] = [P.FINISH, 19660, {'start': 13560}, {'start': 19660}]
