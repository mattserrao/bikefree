"""The valley: mossy walls that follow the road and the slope, granaries and farms on level ground, an old watermill in the oak wood, an orchard in fruit, cows; Viapará's meadow with its cider house and the first horses."""
import random
import numpy as np
from britain import walls as BW
from . import plan as P, way as W
from .base import adder, kit, people, putter
MOSS, LIME = ('an_mura', 'an_murb'), ('an_murc', 'an_murd')


def apply(S, api):
    it = adder(S); put = putter(S); T = kit(S); S['roadKit']['lie'].update({**BW.LIE, **{k: 4 for k in MOSS + LIME}}); put_ = api['put']
    # ---- walls: one unbroken line each, at the fields, none along the woods
    for a, b, sd, l, k in ((480, 770, 'left', 5.4, MOSS), (480, 770, 'right', 5.4, MOSS), (1080, 1300, 'right', 5.4, MOSS), (1700, 2010, 'left', 5.4, MOSS), (2690, 2910, 'right', 5.4, MOSS), (3200, 3700, 'left', 5.4, MOSS), (3200, 3700, 'right', 5.4, MOSS), (4180, 4340, 'left', 5.4, MOSS), (4640, 5060, 'right', 5.4, MOSS), (5330, 5450, 'left', 5.4, MOSS), (5700, 5980, 'right', 6.2, LIME), (6020, 6300, 'left', 6.2, LIME)): BW.beside(T, W, a, b, sd, l, kinds=k, gates=[(a + b) // 2 + 20], ruin=False, top=-.15)
    # ---- granaries and farms: S['place'], each on the most level spot near its metre
    S['place'] = [q for q in S['place'] if q['asset'] in ('es_capilla',) and q.get('atM', 0) < 1e9]
    def house(a, m, sd, l, r, most=2.4):
        q = W.level(m, sd, l, r, 70, most, 16)
        if not q: return print('no level ground for', a, m, sd)
        S['place'].append(put_(a, q[0], sd, q[1], clearM=r + 3, unlessBuilt=r)); return q
    for m, sd, l in ((620, 'right', 15), (1180, 'left', 14), (1860, 'left', 14), (2700, 'left', 14), (3040, 'left', 14), (3340, 'right', 14), (3600, 'left', 15), (4250, 'left', 14), (5380, 'left', 14), (5660, 'left', 17)): house('es_horreo', m, sd, l, 5, .7)
    for m, sd, l in ((700, 'left', 19), (1220, 'left', 20), (1560, 'left', 17), (1960, 'left', 20), (4790, 'right', 20)): house('es_caseria', m, sd, l, 7, 3.6)
    house('es_sidreria', P.VIAP - 20, 'left', 13, 7); S['place'].append(put_('es_fuente', 1700, 'right', 7.2, clearM=3)); S['place'].append(put_('es_fuente', P.VIAP + 96, 'left', 11, clearM=4))
    # ---- the mill in the oak wood, the woodcutters' stacks, the birch chapel
    B = P.brook(); S['streams'] = [{'name': 'Reguero de la Juncar', 'path': [[round(float(v), 7) for v in W.latlon(a[0], a[1])] for a in B[::2]], 'widthM': 4.2, 'minRoadM': 0, 'roadKeepM': 8, 'belowRoadM': 1.8, 'bedM': .5, 'color': '#4f7a72', 'bank': False, 'beck': .3}]
    it('tm_moulin', P.MILL, 'left', 24, y=round(W.ele(P.MILL) - 1.9, 2), face='road'); T.append({'asset': 'sv_wasserrad', 'atM': P.MILL + 3.6, 'side': 'left', 'lat': 18.1, 'face': 'road', 'foot': False, 'y': round(W.ele(P.MILL) - 1.3, 2), 'spin': {'rpm': 4.5, 'up': 0}}); people(S, (P.MILL - 16, 'left', [5.6, 7.4], 10, 4, 'cheer', 'road'))
    for m, l, k in ((4060, -15.6, 1), (4063, -18.4, 1), (4066, -16.6, 0)): it(f'an_roca{k}', m, 'left', -l, rot=m * 53 % 360, up=-.3, foot=False)      # (the brook comes out between these)
    R = random.Random(9)
    for i in range(16): m = 3800 + 23 * i + R.uniform(-8, 8); it(f'an_roca{R.choice((0, 0, 1))}', m, 'left', float(np.interp(m, [q[0] for q in P.BROOK], [-q[1] for q in P.BROOK])) + R.uniform(-3.4, 3.4), rot=R.randrange(360), scale=round(R.uniform(.55, .95), 2), up=-.35, foot=False)
    for m, sd in ((900, 'right'), (2480, 'right'), (3850, 'right'), (4480, 'left'), (7420, 'right')): put('tf_busteni', m, sd, 9, 3, 2.4, 50)
    put('tm_chapelle', 5140, 'right', 13, 6, 3.6, 60, 14)
    for m, sd in ((2120, 'right'), (2560, 'left'), (3060, 'right')): put('an_corripa', m, sd, 11, 3.6, 2.0, 60, 12, either=True)
    put('an_cruceru', 1450, 'left', 8.5, 2, 1.6, 40, either=True); put('an_cruceru', 6660, 'right', 8, 2, 1.6, 40, either=True); put('an_teito', 7120, 'right', 11, 4.5, 3., 70, 14, either=True)
    [it(a, m, sd, l, face='along', rot=r) for a, m, sd, l, r in (('br_shepherd', 6790, 'right', 6.2, 160), ('br_collie', 6787, 'right', 5.4, 200), ('br_walkers', 7740, 'left', 5.6, 180), ('br_walkers', 6330, 'right', 5.8, 0))]
    # ---- the orchard: carts, baskets, pickers
    for m, sd in ((3235, 'left'), (3280, 'right'), (3350, 'left'), (3420, 'right'), (3490, 'left'), (3560, 'right'), (3650, 'left')): put('an_carru', m, sd, 7.9, 1.6, 1.8, 20, 4); people(S, (m + 6, sd, [8, 11], 8, 3, 'mixed', 'around'))
    # ---- Viapará
    v = P.VIAP; [it('sv_tisch', v - 40 + 9 * i, 'right', 11 + 5 * (i % 3), rot=37 * i) for i in range(12)]; it('an_puestu0', v + 20, 'left', 9); it('an_puestu2', v + 27, 'left', 9); it('an_escanciador', v + 36, 'left', 8); it('an_bandera0', v + 12, 'left', 9, face='along'); it('an_bandera0', v - 30, 'right', 8, face='along')
    people(S, (v + 10, 'right', [9, 24], 80, 20, 'talk', 'around'), (v + 26, 'left', [6.5, 9], 24, 12, 'mixed', 'road'), (v - 34, 'left', [6, 8], 20, 8, 'cheer', 'road'), (740, 'right', [6.4, 8], 12, 4, 'cheer', 'road'), (2790, 'left', [6, 8], 10, 4, 'cheer', 'road'), (4870, 'left', [6, 8], 10, 4, 'cheer', 'road'))
    cows = ['brownSwiss', 'charolais', 'brownSwiss']; S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': s, 'walk': .2, 'scale': 1.15} for m, sd, l, k, n, s in ((660, 'left', 17, cows, 5, 9), (1900, 'left', 24, cows, 6, 11), (6480, 'left', 13, cows, 5, 8), (7400, 'left', 12, cows, 4, 7), (4290, 'right', 15, cows, 5, 9), (4720, 'right', 16, ['sheep'], 16, 9), (2880, 'left', 17, cows, 5, 10), (4960, 'right', 17, cows, 5, 10), (5780, 'left', 20, cows, 7, 13), (6220, 'right', 18, ['tolterBlack', 'tolterBlack', 'icehorse'], 6, 11))]
    S['herdRun'] = [{'fromM': 5990, 'toM': 6210, 'side': 'right', 'lat': 15, 'outLat': 60, 'kind': 'tolterBlack', 'count': 9, 'leadM': 14, 'spreadM': 9, 'scale': 1.1}]
