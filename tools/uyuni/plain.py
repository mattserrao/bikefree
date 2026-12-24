"""Colchani and the brown plain between the village and the salt, km 0 to 4.6: ripe quinoa by the last houses, a house given up, salt ponds with their birds, a wind pump, the salt hotels, and more and more white in the ground."""


def apply(S, api):
    S['paving'] = [q for q in S['paving'] if q['toM'] <= 720]      # (bare trodden earth in the village; the plain has its own ground)
    put = api['put']; P = S['place']; keep = lambda *a, **o: P.append(put(*a, keep=True, **o))
    # quinoa, two fields a side, ripe
    for m, sd, l in ((1230, 'left', 13), (1253, 'left', 13.4), (1276, 'left', 13), (1241, 'left', 23.5), (1264, 'left', 23.5), (1290, 'right', 13), (1313, 'right', 13), (1336, 'right', 13.4), (1302, 'right', 23.5), (1325, 'right', 23.5)): keep('uy_quinua', m, sd, l)
    keep('uy_ruina', 1695, 'right', 40, rot=14, scale=1.4)
    # the ponds
    for m, sd, l, k, r in ((2350, 'left', 40, 1.5, 4), (2400, 'right', 43, 1.8, -8), (2440, 'left', 41, 1.5, 10), (2505, 'right', 41, 1.5, 170), (2560, 'left', 39, 1.6, 188), (3590, 'right', 43, 1.8, 5), (3560, 'left', 45, 1.7, -6), (4120, 'left', 28, 1.1, 175), (4260, 'right', 20, 1.0, 6)): keep('uy_charco', m, sd, l, scale=k, rot=r)
    for m, sd, l, r in ((1890, 'right', 12, 40), (2210, 'left', 13, 120), (2720, 'right', 11, 70), (2790, 'left', 14, 210), (3240, 'right', 12, 20), (3400, 'right', 13, 150)): keep('an_llamas', m, sd, l, rot=r)
    keep('uy_bloques', 2830, 'left', 10, rot=12); keep('uy_ruina', 3190, 'right', 34, rot=-20, scale=1.3)
    keep('uy_molino', 3075, 'left', 16, rot=-62); keep('an_llamas', 3090, 'left', 11, rot=70); keep('an_llamas', 3052, 'left', 13, rot=200)
