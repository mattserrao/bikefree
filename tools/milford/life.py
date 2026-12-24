"""What lives there: keas at the tunnel and on the boulders, kiwis in the ferns; people only where people would be."""


def apply(S, api):
    put, up, dn, T0 = (api[k] for k in ('put', 'up', 'dn', 'T0')); P = S['place']
    P[:] = [q for q in P if q['asset'] != 'nz_kea']      # (the pack's own bird lay in pieces)
    P += [put('mf_kiwi', m, sd, 6.6, rot=o, clearM=2, scale=1.6, unlessBuilt=2, y=.3) for m, sd, o in ((2950, 'right', 90), (7880, 'left', 90), (10380, 'right', 270))]
    P += [put('mf_kea', m, sd, l, rot=o, unlessBuilt=2, scale=1.7, y=.25) for m, sd, l, o in ((13568, 'right', 6.4, 60), (15122, 'left', 6.4, 300), (16236, 'right', 6.4, 80), (T0 - 60, 'left', 6.4, 40))]
    S['noHerds'] = True      # no sheep in a rainforest
