"""Colchani and the brown plain between the village and the salt, km 0 to 4.6: ripe quinoa by the last houses, a house given up, salt ponds with their birds, a wind pump, the salt hotels, and more and more white in the ground."""


def apply(S, api):
    S['paving'] = [q for q in S['paving'] if q['toM'] <= 720]      # (bare trodden earth in the village; the plain has its own ground)
    put = api['put']; P = S['place']; keep = lambda *a, **o: P.append(put(*a, keep=True, **o))
    # quinoa, two fields a side, ripe
    for m, sd, l in ((1230, 'left', 13), (1253, 'left', 13.4), (1276, 'left', 13), (1241, 'left', 23.5), (1264, 'left', 23.5), (1290, 'right', 13), (1313, 'right', 13), (1336, 'right', 13.4), (1302, 'right', 23.5), (1325, 'right', 23.5)): keep('uy_quinua', m, sd, l)
    # behind Colchani's street: yards, workshops with their heaps, stalls, llamas home for the night
    for a, m, sd, l, r in (('an_patio', 300, 'right', 30, 0), ('an_taller', 332, 'right', 34, 8), ('an_patio', 362, 'right', 33, -6), ('an_tapial', 316, 'right', 24, 90), ('an_montones', 346, 'right', 23, 20), ('an_casasal', 316, 'right', 52, 170), ('an_casamural', 350, 'right', 54, 184), ('an_tapial', 230, 'left', 27, 0), ('an_patio', 206, 'left', 30, 5), ('an_casasal', 238, 'left', 34, 0), ('an_puesto', 128, 'right', 10, 0), ('an_puesto', 136, 'right', 10.2, 0), ('an_puesto', 144, 'left', 10, 0), ('an_adobes', 526, 'right', 13, 20), ('an_llamas', 520, 'right', 20, 60), ('an_patio', 610, 'right', 16, 0), ('an_taller', 646, 'left', 17, 0), ('an_tapial', 672, 'right', 11, 0), ('an_casasal', 700, 'right', 16, 0), ('an_montones', 724, 'left', 18, 0)): keep(a, m, sd, l, rot=r)
    # a herder's place half way over the plain: house, yard, corral, a crop of its own
    for a, m, sd, l, r in (('an_casasal', 2010, 'left', 20, 0), ('an_patio', 2038, 'left', 20, 0), ('an_tapial', 1986, 'left', 16, 0), ('an_corral', 2075, 'left', 34, 0), ('an_camioneta', 2024, 'left', 12, 80)): keep(a, m, sd, l, rot=r)
    for m, l in ((3405, 13), (3428, 13), (3451, 13.3), (3416, 23.5), (3439, 23.5)): keep('uy_quinua', m, 'right', l)
    keep('uy_ruina', 1695, 'right', 40, rot=14, scale=1.4)
    # the ponds
    for m, sd, l, k, r in ((2350, 'left', 40, 1.5, 4), (2400, 'right', 43, 1.8, -8), (2440, 'left', 41, 1.5, 10), (2505, 'right', 41, 1.5, 170), (2560, 'left', 39, 1.6, 188), (3590, 'right', 43, 1.8, 5), (3560, 'left', 45, 1.7, -6), (4120, 'left', 28, 1.1, 175), (4260, 'right', 20, 1.0, 6)): keep('uy_charco', m, sd, l, scale=k, rot=r)
    for m, sd, l, r in ((1890, 'right', 12, 40), (2210, 'left', 13, 120), (2720, 'right', 11, 70), (2790, 'left', 14, 210), (3240, 'right', 12, 20)): keep('an_llamas', m, sd, l, rot=r)
    keep('uy_bloques', 2830, 'left', 10, rot=12); keep('uy_ruina', 3190, 'right', 34, rot=-20, scale=1.3)
    keep('uy_molino', 3075, 'left', 16, rot=-62); keep('an_llamas', 3090, 'left', 11, rot=70); keep('an_llamas', 3052, 'left', 13, rot=200)
