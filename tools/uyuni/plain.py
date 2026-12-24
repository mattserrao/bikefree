"""Colchani and the brown plain between the village and the salt, km 0 to 4.6: ripe quinoa by the last houses, a house given up, salt ponds with their birds, a wind pump, the salt hotels, and more and more white in the ground."""


def apply(S, api):
    S['paving'] = [q for q in S['paving'] if q['toM'] <= 720]      # (bare trodden earth in the village; the plain has its own ground)
    put = api['put']; P = S['place']; keep = lambda *a, **o: P.append(put(*a, keep=True, **o))
    # quinoa, two fields a side, ripe
    for m, sd, l in ((1230, 'left', 13), (1253, 'left', 13.4), (1276, 'left', 13), (1241, 'left', 23.5), (1264, 'left', 23.5), (1290, 'right', 13), (1313, 'right', 13), (1336, 'right', 13.4), (1302, 'right', 23.5), (1325, 'right', 23.5)): keep('uy_quinua', m, sd, l)
    keep('uy_ruina', 1705, 'right', 17, rot=14)
    # the ponds
    for m, sd, l, k, r in ((2350, 'left', 19, 1.0, 4), (2400, 'right', 23, 1.25, -8), (2452, 'left', 24, 1.35, 10), (2505, 'right', 19, 1.0, 170), (2560, 'left', 18, .85, 188), (3560, 'right', 20, 1.1, 5), (3610, 'left', 22, 1.2, -6), (4180, 'left', 19, 1.1, 175), (4240, 'right', 21, 1.3, 6)): keep('uy_charco', m, sd, l, scale=k, rot=r)
    keep('uy_molino', 3075, 'left', 16, rot=-62); keep('an_llamas', 3090, 'left', 11, rot=70); keep('an_llamas', 3052, 'left', 13, rot=200)
