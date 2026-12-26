"""The gorge from Oberwald to Gletsch, each stretch with its own trees and the Rhône loud beside it; the open valley above, its boulders, herds and huts."""
import random
import numpy as np
import math
from . import water, way
from .things import beside, item, kit, people, stand


def apply(S, api):
    it = lambda *a, **o: item(S, *a, **o); P = S['place']; R = random.Random(2429); put = api.put
    water.apply(S, api); water.brooks(S); S['mountainRoad']['waterfalls'] = []      # (the old ones lay on the slopes as flat white strips)
    # boulders in the river and along it, footbridges over it
    Q = water.line(); road = [way.metre(*way.ll(x, y)) for x, y in Q[::3, :2]]
    for (m, r, right), q in zip(road, Q[::3]):
        if r > 75: continue
        for _ in range(R.choice((0, 1, 1, 2, 3))):
            x, y = q[0] + R.uniform(-8, 8), q[1] + R.uniform(-8, 8); mm, rr, sd = way.metre(*way.ll(x, y)); rr > 11 and it(f'sv_bachfels{R.choice((0, 0, 1, 1, 2))}', round(mm, 1), 'right' if sd > 0 else 'left', round(rr, 1), rot=R.randrange(360), scale=round(R.uniform(.7, 1.35), 2), up=-.3, foot=False)
    for m in (3960, 4580): lat = float(np.interp(m, [q[0] for q in sorted(road)], [q[2] for q in sorted(road)])); it('sv_steg', m, 'right', round(lat, 1), face='along', y=round(way.h(m) - 5.4, 2), foot=False)
    # the sawmill above the village, its wheel in the race; wood stacked at the road
    q = way.level(1130, 'left', 17, 8, 120, 5, 12); q and P.append(put('gk_saege', q[0], 'left', round(q[1], 1), clearM=13, unlessBuilt=0))
    for m, l in ((1700, 11), (2640, 11), (3300, 11), (5480, 11)):
        sd = way.uphill(m); q = way.level(m, sd, l, 3.5, 60, 3.2, 10); q and P.append(put('gk_stoss', q[0], sd, round(q[1], 1), clearM=5, unlessBuilt=2, rot=8))
    stand(S, 'al_kirche', -281, 171, 80, clearM=12)      # the village church, where the map has a white box
    for m in (1640, 2120, 2820, 4020, 5560): sd = way.uphill(m); q = way.level(m, sd, 6.4, .8, 60, 1.6, 5); q and it('fu_wegkreuz', q[0], sd, round(q[1], 1))      # wayside crosses on the old mule track
    turn = lambda m: (way.head(m + 14) - way.head(m - 14) + 540) % 360 - 180
    for k, b in enumerate(q for q in way.BENDS if 6880 < q < 8900 or 11080 < q < 14760):      # rock at the walls' ends, inside each bend
        for j, (d, l, s) in enumerate(((-13, 7.6, .52), (-9, 8.4, .3), (12, 7.4, .42), (15, 6.8, .24))): sg = 1 if turn(b) > 0 else -1; P.append({'asset': HEWN[(k + j) % 3][0], 'y': round(-.4 * s, 2), **dict(zip(('lat', 'lon'), way.at(b + d, l * sg))), 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': (k * 57 + j * 90) % 360, 'scale': s, 'clearM': 1})
    # farms, huts, hay: on level ground alone
    for a, m, sd, l, r in (('al_chalet', 560, 'right', 19, 6), ('al_chaletb', 740, 'left', 20, 6), ('al_stadel', 660, 'left', 17, 4), ('al_stadel', 880, 'right', 17, 4), ('gk_heu', 960, 'left', 13, 4), ('al_chalet', 1010, 'left', 18, 6), ('al_stadel', 1420, 'right', 16, 4), ('al_kapelle', 1500, 'right', 14, 4), ('gk_heu', 1880, 'right', 13, 4), ('al_stadel', 2060, 'right', 16, 4), ('al_chalet', 3230, 'right', 18, 6), ('al_stadel', 3290, 'left', 15, 4), ('gk_heu', 3190, 'left', 13, 4), ('gk_alm', 5760, 'left', 15, 5), ('gk_alm', 6060, 'left', 15, 5), ('gk_alm', 7560, 'right', 16, 5), ('gk_alm', 9640, 'right', 15, 5), ('gk_alm', 11020, 'right', 16, 5), ('gk_alm', 15080, 'left', 16, 5), ('gk_alm', 15820, 'right', 15, 5)):
        if a == 'al_kapelle': continue
        q = way.level(m, sd, l, r + 1.5, 120, 3.4, 16, wide=r + 2)
        if q: P.append(put(a, q[0], sd, round(q[1], 1), clearM=8, unlessBuilt=4, **({'facing': 'along', 'rot': 80, 'scale': 1.2} if a == 'gk_heu' else {})))
    # rock that comes down to the road: broken in the gorge, ground smooth by the ice above Gletsch
    for k, m in enumerate(range(1300, 6100, 130)):
        sd = way.uphill(m) if k % 3 else way.downhill(m); s = R.uniform(1.6, 2.7); q = way.level(m, sd, 8 + 1.6 * s, 1.3 * s, 60, 4.6, 12, wide=1.9 * s)
        if not q: continue
        it(f'sv_fels{k % 3}', q[0], sd, round(q[1], 1), rot=k * 47 % 360, scale=round(s, 2), up=-.35 * s, foot=False)
        for _ in range(4): a, l = q[0] + R.uniform(-9, 9), max(8.2, q[1] + R.uniform(-2, 5)); it(f'sv_fels{R.randrange(3)}', round(a, 1), sd, round(l, 1), rot=R.randrange(360), scale=round(R.uniform(.5, 1.3), 2), up=-.2)
    for k, m in enumerate((7060, 7420, 8480, 8960, 9240, 9520, 9860, 10180, 10440, 10700, 11300, 11560, 12020, 12460, 12700, 14760, 15000, 15120, 15260, 15380, 15500, 15620, 15740, 15880, 16040, 16240)):
        sd = way.uphill(m); s = R.uniform(.85, 1.35); q = way.level(m, sd, 11 + s, 3. * s, 70, 5.5, 14, wide=5.4 * s)
        if q: it(f'fu_buckel{k % 3}', q[0], sd, round(q[1], 1), face='along', rot=R.randrange(-25, 25), scale=round(s, 2), up=-.35, foot=False); [it(f'sv_fels{R.randrange(3)}', round(q[0] + R.uniform(-11, 11), 1), sd, round(q[1] + R.uniform(-2, 5), 1), rot=R.randrange(360), scale=round(R.uniform(.45, .85), 2)) for _ in range(3)]
    for a, b, sd, l in ((800, 1000, 'right', 5.8), (1340, 1470, 'right', 5.8), (1840, 1990, 'right', 5.6), (3180, 3330, 'right', 5.8)): [it('sv_zaun', m + 2, sd, l, foot=False) for m in range(a, b - 3, 4)]
    # ---- the woods: one kind of tree at a time
    Z = S['vegetation']['zones']; Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 150, 'share': .92, 'mix': m} for a, b, m in ((480, 1560, {'ash': .55, 'fieldmaple': .45}), (1600, 2700, {'aspruce': .9, 'afir': .1}), (2760, 3560, {'fieldmaple': .6, 'ash': .4}), (3620, 4880, {'aspruce': .7, 'alarch': .3}), (4960, 6150, {'alarch': .85, 'arolle': .15}), (6760, 8300, {'alarch': .6, 'arolle': .4}), (8320, 11000, {'arolle': .7, 'alarch': .3}))]
    S['treeRows'] = S.get('treeRows', []) + [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': sd, 'species': sp, 'scale': 1.05, 'gap': .15} for a, b, e, l, sd, sp in ((480, 640, 11, 9, 'left', ['ash0', 'ash1']), (900, 1240, 12, 9, 'right', ['ash0', 'fieldmaple0']), (3020, 3170, 12, 9, 'left', ['fieldmaple0', 'fieldmaple1']), (5760, 5960, 13, 9.5, 'left', ['alarch0', 'alarch1']), (1640, 2260, 15, 9.5, 'right', ['aspruce0', 'aspruce1']), (2380, 2700, 14, 9.5, 'left', ['aspruce1', 'aspruce2']), (3880, 4200, 19, 10, 'left', ['aspruce0', 'alarch0']), (4340, 4860, 21, 10, 'left', ['alarch1', 'aspruce0']), (5290, 5580, 17, 10, 'left', ['alarch0', 'alarch1']), (6960, 7780, 31, 10.5, 'right', ['arolle0', 'alarch0']), (8330, 9560, 37, 11, 'right', ['arolle0', 'arolle1']), (9600, 10680, 48, 12, 'right', ['arolle1', 'arolle0']))]
    S['viewLanes'] = [{'fromM': 3560, 'toM': 4260, 'widthM': 34}, {'fromM': 4380, 'toM': 4980, 'widthM': 34}, {'fromM': 5640, 'toM': 6120, 'widthM': 40}, {'fromM': 6120, 'toM': way.END, 'widthM': 60}]; S['vegetation']['windows']['at'] = [2200, 3000, 4000, 4700, 5400, 6400, 7300, 8000]
    # ---- the herds: this valley's brown cattle, black-nosed sheep's cousins on the high pasture, ibex near the ice
    S['noHerds'] = True; S['life'].update(cows=[], moments=[], marmots=[]); H = []
    for m, sd, l, k, n in ((620, 'right', 18, ['brownSwiss'], 6), (1040, 'left', 26, ['brownSwiss', 'jersey'], 7), (1960, 'right', 15, ['brownSwiss'], 6), (3240, 'left', 18, ['haflinger'], 5), (6560, 'left', 42, ['brownSwiss'], 8), (7180, 'right', 17, ['brownSwiss'], 7), (9330, 'right', 16, ['brownSwiss', 'jersey'], 8), (10960, 'right', 18, ['brownSwiss'], 8), (12680, 'left', 19, ['goatBrown', 'goatWhite'], 7)):
        q = way.level(m, sd, l, 7, 80, 6, 14) or (m, l); H.append({'atM': q[0], 'side': sd, 'lat': round(q[1], 1), 'kind': k, 'count': n, 'spreadM': 9, 'walk': .25, 'scale': 1.2})
    S['herdSpots'] = H
    for a, m, l, r, s in (('gk_steinbock', 12490, 9.4, 70, 1.5), ('gk_steinbockb', 12500, 11, -20, 1.4), ('gk_steinbock', 12512, 9, 120, 1.4), ('gk_steinbock', 15040, 8.6, 60, 1.5), ('gk_steinbockb', 15050, 9.6, 160, 1.4), ('al_steinmann', 15620, 12, 0, 1.4), ('al_steinmann', 16120, 11, 0, 1.5)):
        sd = way.uphill(m); q = way.level(m, sd, l, 1.6, 40, 1.1, 5); q and P.append(put(a, q[0], sd, round(q[1], 1), rot=r, scale=s, clearM=1, unlessBuilt=0))

    # the black-nosed sheep, some of them right at the road's edge; the mail coach standing out, its horses let off to graze
    for m, sd, n in ((11420, 'right', 9), (12640, 'right', 8), (14860, 'left', 11), (15240, 'left', 14), (15960, 'left', 12)):
        for k in range(n):
            l = 6.8 + (k % 3) * 2.6 + R.uniform(-.6, 1.4); a = m + (k - n / 2) * 2.7 + R.uniform(-1.4, 1.4); it(f'fu_schaf{k % 2}', round(a, 1), sd, round(l, 1), rot=R.randrange(360), scale=round(R.uniform(.98, 1.22) * (.62 if k % 6 == 5 else 1), 2))
    q = (12172, 7.6); sd = 'left'
    if q: it('fu_kutsche', q[0], sd, round(q[1], 1), face='along'); S['herdSpots'].append({'atM': q[0] - 13, 'side': sd, 'lat': round(q[1] + 1.5, 1), 'kind': ['ponyBay', 'haflinger'], 'count': 4, 'spreadM': 4, 'walk': .1, 'scale': 1.25}); people(S, (q[0] + 7, sd, [6.4, 8], 6, 4, 'cheer', 'road'))
    for m in (10250, 11660, 15420): sd = way.uphill(m); [it(f'fu_murmel{k % 2}', m + d, sd, l, face='road' if k % 2 == 0 else 'along', rot=r, scale=1.7) for k, (d, l, r) in enumerate(((0, 6.8, 20), (1.6, 7.6, 60), (3.4, 6.9, -30), (5.2, 8.2, 150)))]
    # what the gorge and the long pasture have to show between the great sights: a fountain, a hamlet of dark barns, goats; a hut with its people below the pass
    it('fu_rost', 298.8, 'right', 0, face='along', y=round(way.h(298.8) + .075, 3), foot=False)
    sd = way.uphill(2500); it('sv_brunnen', 2500, sd, 7.4); people(S, (2505, sd, [6.4, 7.6], 5, 3, 'talk', 'around'))
    for a, m, sd, l in (('al_stadel', 3650, 'left', 14), ('al_chaletb', 3722, 'left', 17), ('al_stadel', 3770, 'left', 14), ('al_stadel', 3812, 'left', 15), ('al_chalet', 3836, 'right', 22), ('al_stadel', 4038, 'left', 14)): q = way.level(m, sd, l, 5, 50, 4.2, 12, wide=5); q and P.append(put(a, q[0], sd, round(q[1], 1), clearM=8, unlessBuilt=0))
    people(S, (3742, 'left', [6.6, 8.6], 8, 4, 'cheer', 'road'), (15020, 'right', [6, 7.4], 7, 3, 'cheer', 'road'), (15585, 'left', [8, 12], 20, 9, 'talk', 'around'), (15600, 'left', [5.6, 6.6], 7, 4, 'cheer', 'road'), (15960, 'right', [5.8, 7], 6, 3, 'cheer', 'road'), (11880, 'left', [6.2, 7.4], 6, 3, 'cheer', 'road'))
    S['herdSpots'] += [{'atM': 4102, 'side': 'left', 'lat': 19, 'kind': ['goatBrown', 'goatWhite'], 'count': 7, 'spreadM': 7, 'walk': .25, 'scale': 1.2}]
    x, y = way.xy(15588, -18); stand(S, 'al_chaletb', x, y, way.head(15588) + 90, way.h(15588) - .2, clearM=10); [it('fu_schirm', 15572 + 7 * k, 'left', 9.5 + k % 2, y=round(way.h(15572 + 7 * k) - .1, 2), foot=False) for k in (0, 1, 4)]; it('fu_wegweiser', 15560, 'left', 6.4); S['snowPatches'] = []
    for m, top, foot, w in water.FALLS:      # broken rock at both sides of the brooks that leap down to the road
        for k in range(9):
            lat = foot + 2 + (top - foot) * k / 9; al = (w + 2.2 + 1.6 * R.random()) * (-1 if k % 2 else 1); x, y = way.xy(m + al, -lat); n, r = HEWN[k % 3]; stand(S, n, x, y, R.randrange(360), way.ground(*way.ll(x, y)) - .35, scale=round(R.uniform(.45, .8), 2), clearM=1)
    # old snow in the hollows, more of it the higher the road
    S['snowPatches'] = []
    for k, m in enumerate((11300, 11640, 12100, 12380, 12860, 13330, 13620, 14210, 14480, 14700, 14790, 14960, 15060, 15140, 15330, 15430, 15560, 15660, 15780, 15860, 16080, 16160, 16240)):
        up = min(1, (m - 11000) / 4500); sd = way.uphill(m) if k % 4 != 3 or m < 14700 else way.downhill(m); S['snowPatches'].append({'atM': m, 'side': sd, 'lat': round(7.4 + (4.5 + 5 * up + 2 * (k % 3)) / 2 + (1 - up) * 7 + 3 * (k % 2), 1), 'longM': round(9 + 17 * up + 7 * (k % 2)), 'wideM': round(4.5 + 5 * up + 2 * (k % 3)), 'deepM': round(.35 + .45 * up, 2), 'turn': (k * 37) % 40 - 20, 'seed': k, 'old': 1})

    # the roadmen's hut on the long upper leg, and rock fallen from the walls above
    P.append(put('gk_alm', 12358, 'right', 11, clearM=6, unlessBuilt=0))
    for k, (m, sd) in enumerate(((12454, 'right'), (12562, 'right'), (12716, 'right'), (12822, 'right'), (12894, 'right'), (13370, 'left'), (13402, 'left'), (13586, 'left'), (13686, 'right'))): n, r = HEWN[k % 3]; z = (1.0, 1.15, .8)[k % 3]; P.append({'asset': n, 'y': round(-.3 * z, 2), **dict(zip(('lat', 'lon'), way.at(m, (6 + r * z) * (1 if sd == 'right' else -1)))), 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': k * 73 % 360, 'scale': z, 'clearM': 2})


WIDE = {'sv_fels0': (1.16, 1.0), 'sv_fels1': (1.72, 1.59), 'sv_fels2': (2.56, 2.49), 'sv_bachfels0': (1.22, 1.13), 'sv_bachfels1': (1.99, 1.73), 'sv_bachfels2': (2.72, 2.4), 'fu_buckel0': (5.58, 1.91), 'fu_buckel1': (3.79, 1.5), 'fu_buckel2': (7.6, 2.5)}      # how far each boulder reaches from its middle, how high it stands
HEWN = (('hh_a_wornrock', 3.4), ('hh_b_wornrock', 4.3), ('hh_e_wornrock', 4.)); SLAB = (('hh_slabb_wornrock', 9.5), ('hh_slaba_wornrock', 13.))      # hewn granite with a skin of its own, and how far each reaches
def clear(S):
    """no boulder in the lane or on its edge, whichever leg of the road it lies beside; the great ones as hewn granite"""
    T = kit(S); keep = []; P = S['place']
    for k, q in enumerate(T):
        if q['asset'] in WIDE:
            s = q.get('scale', 1); reach = WIDE[q['asset']][0] * s; x, y = way.xy(q['atM'], q['lat'] * (1 if q['side'] == 'right' else -1)); la, lo = way.ll(x, y); near = way.metre(la, lo)[1]; slab = 'buckel' in q['asset']
            if near < 5.3 + reach: continue
            if slab and way.rise(q['atM'], q['lat'] * (1 if q['side'] == 'right' else -1), 5)[0] > 1.7: continue
            if slab or reach > 2.6 and 'bach' not in q['asset']:
                n, r = (SLAB if slab else HEWN)[k % (2 if slab else 3)]; z = max(.35, round(min(reach * (1.25 if slab else 1.15), near - 5.2) / r, 2)); g = way.ground(la, lo); R0 = r * z * .75; lows = [way.ground(*way.ll(x + R0 * math.cos(a), y + R0 * math.sin(a))) - g for a in (0, .8, 1.6, 2.4, 3.1, 3.9, 4.7, 5.5)]
                if max(lows) > 3.2 * z + .6: continue      # (it would lie inside the slope)
                P.append({'asset': n, 'y': round(min(0, min(lows) * .8 + .6 * z), 2), 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': k * 61 % 360, 'scale': z, 'clearM': 3}); continue
        keep.append(q)
    T[:] = keep


TRUE = {'hh_a_wornrock': (3.7, 2.4), 'hh_b_wornrock': (4.4, 2.2), 'hh_e_wornrock': (4.1, 2.8), 'hh_slabb_wornrock': (9.7, 2.6), 'hh_slaba_wornrock': (13.7, 2.5)}      # how far each reaches at most, how high it stands
def seat(S):
    """the last word on the great rocks: each clear of every leg of the road, none swallowed by the slope, none on top of another"""
    keep = []; done = []
    for q in S['place']:
        if q['asset'] in TRUE and 'yAbs' not in q:
            r, high = TRUE[q['asset']]; m, near = way.metre(q['lat'], q['lon'])[:2]; z = min(q['scale'], round((near - 5.9) / r, 2)); x, y = (q['lon'] - way.LO0) * way.KX, (q['lat'] - way.LA0) * way.K
            if z < .2 or any(abs(m - b) < 12 for b in (4420, 4812, 5221)) or any(math.hypot(x - a, y - b) < .55 * (r * z + c) for a, b, c in done): continue
            g = way.ground(q['lat'], q['lon']); rim = [way.ground(*way.ll(x + r * z * .85 * math.cos(a), y + r * z * .85 * math.sin(a))) - g for a in np.arange(0, 6.2, .7)]
            if max(rim) > .95 * high * z or min(rim) < -2.4 * z - .3: continue
            q = {**q, 'scale': z, 'y': round(min(0, min(rim) + .75 * z), 2)}; done.append((x, y, r * z))
        keep.append(q)
    S['place'] = keep
