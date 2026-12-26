"""What grows: rose gardens and orange trees under the tower, palms along the walls, the palm grove and the blue garden (km 2.3-3.0), olives behind the sunlit wall and round the pool (km 6.8), palms black against the sunset. Four kinds of tree, no more: each costs draws along the whole view."""
import math
import numpy as np
from . import HMA, KHE, NKO, ROY

PALM, ORANGE, OLIVE, CYP = ('dattier0', 'dattier1'), ('oranger0', 'oranger1'), ('olivo0', 'olivo1'), ('cipresso0', 'cipresso1')
VILLA = 2600      # the blue villa, left of the road


def apply(S, api):
    put, R, M, END = api['put'], api['R'], api['M'], api['END']; T = put.tree
    U = S['suite'] = {**S['suite']}; U['trees'] = {n: n[:-1] for n in (*PALM, *ORANGE, *OLIVE, *CYP)}; U['vergeCards'] = {**U.get('vergeCards', {}), 'density': 0}; S['vegetation'] = {**S['vegetation'], 'vergeDensity': 0, 'forestDensity': .12}
    S['life'] = {**S['life']}; S['herdSpots'] = []; S['treeTileM'] = 640
    def avenue(a, b, lat, kinds, step, k, sides=(-1, 1), jig=.8):
        for sd in sides:
            for i, m in enumerate(np.arange(a + (step / 2 if sd > 0 and len(sides) > 1 else 0), b, step)): T(m + R.uniform(-jig, jig), sd * lat, kinds[(i + (sd > 0)) % len(kinds)], k * R.uniform(.92, 1.1))
    def grove(a, b, l0, l1, sd, kinds, k, step, r=2.2, keep=lambda m, l: True, bank=False):
        for j, l in enumerate(np.arange(l0, l1, step)):
            for i, m in enumerate(np.arange(a + (j % 2) * step / 2, b, step)):
                m_, l_ = m + R.uniform(-1.4, 1.4), l + R.uniform(-1.4, 1.4)
                if keep(m_, sd * l_) and T(m_, sd * l_, kinds[(i * 3 + j) % len(kinds)], k * R.uniform(.88, 1.14), r) and bank and l < 34: put('mk_olivebank', m_, sd * l_, .01, force=True)
    # ---- one large thing for each wall: a water wheel and its aqueduct in the west, builders on their poles in the north (balloons in the south: life.py)
    p = np.array(M.off(1216, -20)); f = np.array(M.at(1216)) - np.array(M.at(1206)); f = f / np.hypot(*f); n_ = np.array([-f[1], f[0]]); yaw = math.degrees(math.atan2(f[0], f[1])); y = float(M.y(1216)) - .3
    put.at('mk_noriabase', p, yaw, 9.5, y); S['street'].setdefault('movers', []).append({'kind': 'spin', 'asset': 'mk_noria', 'at': [round(float(q), 7) for q in M.ll(*p)[:2]], 'y': round(y + 6.8, 2), 'yaw': round(yaw % 360, 1), 'rpm': 1.6}); noria = lambda m, l: 1156 < m < 1236 and l > -34 or 1200 < m < 1230 and l > -56
    for m, l in ((4560, 13.2), (3170, 15.2)): put('mk_builders', m, l, 9.5)
    for g in ROY:
        for d in (-4.4, -7.0): [T(g + d, sd * 17.6, CYP[0], .8, .5, force=True) for sd in (-1, 1)]      # (where wall and gate meet)
    # ---- km 0.25-0.83: the gardens under the tower. On the left roses, a channel of water, clipped hedges, a star fountain every hundred metres; on the right a strip before the arcades
    for c in (330, 440, 560, 690): put('mk_basin', c, -15.0, 3.8); [put('mk_bench', c + d, -9.6, 1.2) for d in (-4, 4)]; [T(c + d, -15 - e, CYP[0], .8, 1) for d in (-7, 7) for e in (-4.6, 4.6)]
    for m in np.arange(262, 826, 12.1): put('mk_roses', m, -10.8, 3.0) and put('mk_rill', m, -14.6, 3.0, rot=0); put('mk_hedge', m + 1, -18.8, 2.1); put('mk_hedge', m + 6, -18.8, 2.1)
    avenue(262, 826, 8.7, ORANGE, 12.1, 1.0); avenue(268, 826, 21.5, PALM, 17, 1.15, (-1,)); grove(262, 826, 27, 62, -1, (*OLIVE, PALM[0], CYP[1]), 1.1, 12.5)
    for m in np.arange(348, 760, 11): put('mk_roses' if int(m / 11) % 2 else 'mk_tub', m, 10.8, 2.9 if int(m / 11) % 2 else .8)
    # ---- km 0.9-1.5: palms along the west walls, roses at their feet, an olive garden on the other hand
    for a, b in ((918, 1530), (3040, 3280), (5134, 5660), (5830, 6396)):
        avenue(a, b, 12.4, PALM, 19, 1.12, (1,)); m = a + 4
        while m < b: k = int(m / 13) % 4; put(('mk_roses', 'mk_hedge', 'mk_agave', 'mk_hedge')[k], m, (10.0, 9.4, 9.6, 9.4)[k], (3.0, 2.1, 1.8, 2.1)[k]); m += 7.4
    avenue(918, 1150, 9.0, ORANGE, 11, 1.0, (-1,)); avenue(1240, 1530, 9.0, ORANGE, 11, 1.0, (-1,)); grove(918, 1530, 15, 52, -1, (*OLIVE, PALM[1], CYP[0]), 1.1, 13, bank=False, keep=lambda m, l: not noria(m, l))
    for m in np.arange(926, 1530, 15): put('mk_roses' if int(m / 15) % 2 else 'mk_agave', m, -11.6, 2.9)
    # ---- the corner after Bab Nkob: a garden of palms ahead of the bend, fountains and flower beds in it
    for m in np.arange(858, 916, 4.6):
        for l in np.arange(13, 92, 11.5): R.random() < .62 and T(m, -l - R.uniform(0, 5), PALM[int(l) % 2], 1.2 * R.uniform(.85, 1.12), 3.4)
    W_ = np.array(next(q for q in S['avenue']['streets'] if abs(q['s'] - 889) < 3)['way']); d_ = W_[-1] - W_[0]; d_ = d_ / np.hypot(*d_); n_ = np.array([-d_[1], d_[0]])
    for q in np.arange(8, 84, 9.5):      # the boulevard that leaves here: two rows of palms, roses between them
        for sd in (-1, 1): put.treeat(W_[0] + d_ * q + n_ * sd * 8.4, PALM[int(q) % 2], 1.25, 1.0); put.at('mk_roses', W_[0] + d_ * (q + 4.7) + n_ * sd * 8.4, math.degrees(math.atan2(n_[0], n_[1])), 1.6)
    for q in np.arange(10, 210, 11.0):
        for l in np.arange(-88, 89, 12.5): abs(l) > (14 if q < 88 else 0) and put.treeat(W_[0] + d_ * (q + R.uniform(-3, 3)) + n_ * (l + R.uniform(-3, 3)), (*OLIVE, PALM[0], ORANGE[1], CYP[0], PALM[1])[int(R.integers(6)) if hasattr(R, 'integers') else int(R.random() * 6)], 1.2, 3.0)
    e_ = W_[-1] + d_ * 13; put.at('mk_basin', e_, 0, 9, scale=3.4); [put.at('mk_flag', W_[0] + d_ * q + n_ * sd * 7.0, 0, .4) for q in (22, 40, 58, 76) for sd in (-1, 1)]
    for k, q in enumerate(np.arange(13, 82, 8.6)):
        for sd in (-1, 1): v_ = -n_ * sd; put.at(('mk_rugs', 'mk_juice', 'mk_lampsell', 'mk_oranges', 'mk_basketsell')[(k + (sd > 0) * 2) % 5], W_[0] + d_ * q + n_ * sd * 12.6, math.degrees(math.atan2(-v_[0], -v_[1])), 2.8)
    for m, l, a in ((858, 13.5, 'mk_food1'), (866, 19, 'mk_food2'), (858, 22, 'mk_band'), (872, 13, 'mk_lampsell')): put(a, m, l, 3.4)
    for m, l in ((854, 12), (862, 27), (870, 26), (876, 16)): T(m, l, PALM[m % 2], 1.2, 1.0)
    for k, m in enumerate(np.arange(1510, 1546, 5.4)): put(('mk_oranges', 'mk_hedge', 'mk_flowers', 'mk_basketsell')[k % 4], m, 11.4, 2.2); put('mk_hedge', m, 17.5, 2.0); T(m + 2, 24, PALM[k % 2], 1.15)
    for m, l in ((866, 24), (884, 40), (900, 26), (892, 66)): put('mk_basin', m, -l, 3.8)
    for m in np.arange(858, 916, 3.1): put('mk_roses', m, -11.6, 2.6); put(('mk_hedge', 'mk_roses')[int(m) % 2], m, -19 - 6 * (int(m) % 3), 2.4)
    # ---- where one floor ends and the next begins
    for l in np.arange(9, 44, 4.2): [put('mk_hedge', 2291.5, sd * l, 1.6, face='along') for sd in (-1, 1)]
    for l in (12, 19, 26): T(6402, l, PALM[l % 2], 1.1); T(4170, -l - 3, PALM[l % 2], 1.1); T(3585 + l, -l, PALM[l % 2], 1.1)
    # ---- km 1.7-2.3: the arcades, a tall palm at the kerb every seventeen metres
    avenue(1712, 2284, 5.9, PALM, 17, 1.2); avenue(1552, 1596, 6.2, ORANGE, 9, .95); avenue(1652, 1698, 6.2, ORANGE, 9, .95)
    # ---- km 2.3-3.0: the palm grove, and in its middle the blue garden
    blue = lambda m: 2446 < m < 2724
    for sd in (-1, 1):
        for a, b in ((2296, 2444), (2728, 3006)): grove(a, b, 9.4, 58, sd, PALM, 1.2, 11.5, 1.7, keep=lambda m, l: not (l > 0 and 2806 < m < 2842 and l < 26 or l < 0 and 2868 < m < 2912 and l > -30))
        for m in np.arange(2300, 3006, 13): blue(m) or put(('mk_agave', 'mk_cactus1')[int(m / 13) % 2], m, sd * 9.0, 1.7)
    for sd in (-1, 1):
        for m in np.arange(2450, 2722, 6.4):
            if sd < 0 and abs(m - VILLA) < 34: continue
            put(('mk_cactus0', 'mk_bluepots', 'mk_agave', 'mk_cactus1', 'mk_bluepots')[int(m / 6.4) % 5], m, sd * 9.0, 2.0); put('mk_bamboo', m, sd * 14.6, 2.0)
        grove(2450, 2722, 19, 56, sd, (PALM[0], PALM[1], CYP[0]), 1.15, 11.5, 1.7, keep=lambda m, l: not (l < 0 and abs(m - VILLA) < 32 and l > -52))
    put('mk_lily', VILLA - 8, -17.5, 4.6); put('mk_lily', VILLA + 8, -17.5, 4.6); put('mk_basin', VILLA, -24.5, 3.6)
    for d in (-28, -21, 21, 28): put('mk_cactus0', VILLA + d, -13, 2.6); put('mk_bluepots', VILLA + d * .9, -9.2, 1.8); put('mk_bamboo', VILLA + d, -26, 2.2)
    for d in (-14, -5, 5, 14): put('mk_bluepots', VILLA + d, -10.4, 1.8)
    # ---- km 3.0-3.3 and 3.56-4.17: olives outside the north walls; oleanders and palms along the dry river
    grove(3014, 3286, 11, 56, -1, (*OLIVE, PALM[0]), 1.1, 12.5, keep=lambda m, l: not (3120 < m < 3170 and l > -34))
    for m in np.arange(3650, 4150, 21): T(m, -11.6 - 2 * R.random(), PALM[int(m) % 2], 1.1)
    for m in np.arange(3640, 4150, 9.3): put(('mk_agave', 'mk_cactus1')[int(m / 9.3) % 2], m, -14.0 - R.random(), 1.6)
    grove(3600, 4160, 62, 96, -1, (*PALM, *OLIVE), 1.15, 15)
    # ---- km 4.2-5.0: the olive garden behind the sunlit wall; the strip under the ramparts
    grove(4182, 4948, 17.5, 60, -1, (*OLIVE, OLIVE[0], PALM[0]), 1.2, 11.5, bank=True); avenue(4178, 4952, 11.6, PALM, 23, 1.15, (1,)); avenue(4186, 4946, 9.4, CYP, 19, .75, (-1,))
    for m in np.arange(4180, 4950, 7.6): k = int(m / 7.6) % 5; put(('mk_roses', 'mk_hedge', 'mk_tub', 'mk_roses', 'mk_hedge')[k], m, (10.2, 9.8, 9.8, 10.2, 9.8)[k], (2.9, 2.0, .8, 2.9, 2.0)[k]); put('mk_hedge', m, -10.6, 2.0)
    # ---- km 5.1-6.4, left: gardens kept low so that the Atlas stands over them
    grove(5136, 5180, 11, 48, -1, OLIVE, 1.1, 11); grove(5345, 5388, 12, 50, -1, OLIVE, 1.1, 11); grove(5500, 5686, 11, 50, -1, ORANGE, 1.15, 7.5, 1.6); grove(5500, 5680, 54, 80, -1, PALM, 1.1, 15)
    grove(5806, 6404, 11.5, 48, -1, ORANGE, 1.15, 7.8, 1.6, keep=lambda m, l: int(m / 52) % 4 != 3)
    for m in np.arange(5806, 6404, 4.3): put('mk_hedge', m, -8.6, 2.0)
    for i in range(3): c = 5806 + 26 + 52 * (3 + 4 * i) - (5806 % 208); 5830 < c < 6380 and put('mk_basin', c, -18, 3.8)
    # ---- km 6.55-7.64: olive groves on red earth, each tree in its ring of soil; a window on the pool
    from .ground import POOL, pool
    c, u, v, wy = pool(); a0, w0 = POOL['long'] / 2, POOL['wide'] / 2
    def off_pool(m, l, pad=9.): p = np.array(M.off(m, l)) - c; return abs(p @ u) > a0 + 6 + pad + (26 if p @ u > 0 else 0) or abs(p @ v) > w0 + 6 + pad
    eye = np.array(M.at(POOL['m'])); lane = lambda m, l: (lambda p: not (-30 < p @ u < 40 and -130 < p @ v < 80))(np.array(M.off(m, l)) - eye)
    for sd in (-1, 1): grove(6562, 7560, 10.5, 58, sd, OLIVE, 1.25, 11.5, bank=True, keep=lambda m, l: off_pool(m, l) and (l > 0 or lane(m, l)) and not (l > 0 and 7178 < m < 7262 and l < 34) and not (l < 0 and 7300 < m < 7350 and l > -26) and not 7520 < m)
    avenue(6570, 7600, 7.9, PALM, 41, 1.15, jig=2)
    for q in np.arange(-a0 + 6, a0 + 2, 11.0):      # cypresses and palms by turns down both ends of the water
        for s_ in (-1, 1): put.treeat(c + u * q + v * s_ * (w0 + 16.5), CYP[int(q / 11) % 2] if int(q / 11) % 2 else PALM[0], .95, .8)
    # between the road and the quay: roses, low hedges
    for m in np.arange(6702, 6880, 6.2):
        for j, l in enumerate((8.8, 12.0)):
            p = np.array(M.off(m, -l)); w_ = (p - c) @ v
            if off_pool(m, -l, 9.5) and abs(w_) > 2.4: put(('mk_roses', 'mk_hedge', 'mk_agave', 'mk_hedge')[(int(m / 6.2) + j) % 4] if j % 2 == 0 else ('mk_hedge', 'mk_roses')[int(m / 6.2) % 2], m, -l, 2.0)
    for m in np.arange(6590, 6712, 5.2): put(('mk_roses', 'mk_hedge', 'mk_agave')[int(m / 5.2) % 3], m, -9.4, 2.0); put(('mk_hedge', 'mk_roses')[int(m / 5.2) % 2], m, -13.6, 2.0)
    for s_ in (-1, 1): put.at('mk_basin', c - u * (a0 + 8.5) + v * s_ * 42, 0, 3.8, wy + .62)
    for q in np.arange(-66, 67, 12): put.at('mk_tub', c - u * (a0 + 11.5) + v * q, 0, .6, wy + .62); q % 24 and put.at('mk_bench', c - u * (a0 + 10.6) + v * (q + 6), math.degrees(math.atan2(-u[0], -u[1])), 1.2, wy + .62)
    for q in np.arange(-a0 + 3, a0, 6.0): [put.at('mk_rim', c + u * q + v * s_ * w0, math.degrees(math.atan2(v[0] * s_, v[1] * s_)), 0, wy + .6) for s_ in (-1, 1)]
    for q in np.arange(-w0 - 12, w0 + 13, 6.0): [put.at('mk_rim', c + v * q + u * s_ * a0, math.degrees(math.atan2(u[0] * s_, u[1] * s_)), 0, wy + .6) for s_ in (-1, 1)]
    put.at('mk_pavilion', c + u * (a0 + 13) + v * 40, math.degrees(math.atan2(u[0], u[1])), 13, wy + .75, scale=1.5)
    for s_ in (-1, 1): [put.at('mk_lamp', c + u * q + v * s_ * (w0 + 3.2), 0, .5, wy + .62) for q in np.arange(-a0, a0 + 1, 23)]; [put.at('mk_lamp', c + v * q + u * s_ * (a0 + 3.2), 0, .5, wy + .62) for q in np.arange(-w0 + 15, w0, 24)]
    # ---- km 7.45-7.7: the fields before Bab Ahmar, palms black against the sun; km 6.4-6.56 kitchen gardens, green rows on red earth
    for sd in (-1, 1): grove(7566 if sd > 0 else 7540, 7706, 12, 70, sd, PALM, 1.25, 15, 1.7, keep=lambda m, l: not (l < 0 and m < 7600 and l > -26) and not (l > 0 and 7618 < m < 7668 and l < 34))
    for m in np.arange(7566, 7700, 7.4): put('mk_agave', m, 9.2, 1.7); put('mk_cactus1', m + 3, -9.4, 1.7)
    for j, l in enumerate(np.arange(11.5, 44, 3.6)):
        for m in np.arange(6412, 6556, 4.4): put('mk_hedge' if j % 3 else 'mk_agave', m, -l, 1.6)
    for m in np.arange(6420, 6560, 24): T(m, -9.3, ORANGE[int(m) % 2], 1.0); T(m + 9, -48, PALM[0], 1.15)
    for sd in (-1, 1):
        for a, b in ((2300, 2442), (2732, 3006)): [put(('mk_roses', 'mk_hedge', 'mk_flowers', 'mk_hedge')[k % 4], m, sd * (11.4 + 1.6 * (k % 3)), 1.9) for k, m in enumerate(np.arange(a, b, 6.4))]
    avenue(9452, 9532, 11.5, PALM, 14, 1.15, (-1,))
    # ---- km 7.7-8.4: palms by the royal walls, black against the sun
    avenue(7745, 8386, 11.4, PALM, 24, 1.3)
    for m in np.arange(7750, 8380, 8.2):
        if any(abs(m - g) < 9 for g in ROY): continue
        for sd in (-1, 1): k = int(m / 8.2) % 3; put(('mk_hedge', 'mk_roses', 'mk_hedge')[k], m, sd * 9.2, (2.0, 2.9, 2.0)[k])
    avenue(8528, 8614, 9.6, ORANGE, 9.5, 1.05)
    for m in (8548, 8592): [put('mk_basin', m, sd * 10.6, 2.8, force=False) for sd in (-1, 1)]
