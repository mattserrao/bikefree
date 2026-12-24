"""What lives there: keas at the tunnel and on the boulders, kiwis in the ferns; people only where people would be."""


def apply(S, api):
    put, up, dn, T0 = (api[k] for k in ('put', 'up', 'dn', 'T0')); P = S['place']
    P += [put('mf_kiwi', m, sd, 5.9, rot=o, clearM=2, scale=1.5, unlessBuilt=2) for m, sd, o in ((2950, 'right', 200), (7880, 'left', 150), (10380, 'right', 20))]
    P += [put('nz_kea', m, sd, l, unlessBuilt=2, scale=1.15) for m, sd, l in ((13565, 'right', 6.3), (15118, 'left', 6.3), (16230, 'right', 6.4))]
    S['noHerds'] = True      # no sheep in a rainforest
