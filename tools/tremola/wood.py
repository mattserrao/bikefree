"""From the last house to Motto Bartola: hay barns, a mule bridge, larches; the fort and its barracks; then the gorge."""
import random
from . import plan, way
from .things import item, kit, people
from furka.valley import HEWN


def apply(S, api):
    R = random.Random(1779); it = lambda *a, **o: item(S, *a, **o); P = S['place']
    for m, sd, l in ((800, 'right', 12), (1010, 'left', 11), (1130, 'right', 12), (1420, 'right', 12), (1560, 'left', 12), (1880, 'right', 12), (2140, 'left', 12), (2260, 'right', 13), (2440, 'right', 12), (2640, 'left', 12), (3120, 'left', 12), (3560, 'right', 13), (3960, 'left', 12), (4400, 'right', 13)):
        q = way.level(m, sd, l, 5, 60, 4.6, 14, wide=5)
        if q and way.metre(*way.at(q[0], q[1] * (1 if sd == 'right' else -1)))[1] > 10.5: it('tr_fienile', q[0], sd, round(q[1], 1), rot=R.uniform(-14, 14), foot=False)
    for m, sd in ((760, 'left'), (930, 'right'), (1240, 'left'), (1640, 'right'), (2380, 'right'), (2830, 'left')):      # houses of the meadows, each in its own garden
        q = way.level(m, sd, 11, 6, 50, 5, 12, wide=6)
        if q:
            it(R.choice(('tr_casa5', 'tr_casa1', 'tr_casa4', 'tr_casa3')), q[0], sd, round(q[1], 1), foot=False); m != 930 and [it('tr_secco', round(q[0] + d, 1), sd, 5.9, up=-.12, foot=False) for d in (-7.5, -2.5, 5.5, 10.5)]
    for m in (2930, 3250, 3700, 4080, 4560, 4800, 5120, 6120, 6420): sd = way.uphill(m); q = way.level(m, sd, 8.5, 2.6, 60, 2.6, 7); q and it('tr_catasta', q[0], sd, round(q[1], 1), foot=False)
    for m in (1180, 2300, 3020, 4310, 4890, 6580): sd = way.uphill(m); q = way.level(m, sd, 7.6, 1, 40, 1.6, 6); q and it('tr_madonna', q[0], sd, round(q[1], 1), foot=False)
    # the steep banks are bare granite in long beds
    S['rockCuts'] = [{'fromM': a, 'toM': b, 'side': sd, 'color': '#6f6e69', 'color2': '#96948c', 'maxM': 8.5, 'minM': 1.6, 'footM': 6.4, 'backM': 9, 'bedM': 2.3, 'jointM': 7.5, 'deepM': .9, 'wet': .35, 'seed': k, 'phone': .3} for k, (a, b, sd) in enumerate(((1885, 1995, 'left'), (2205, 2292, 'right'), (2540, 2685, 'left'), (3205, 3310, 'right'), (3690, 3815, 'left'), (3975, 4090, 'right')))]
    # one thing of size in each wood, on ground levelled for it: chapel, saw yard, the alp's dairy, a hay barn
    put = lambda a, m, l, **o: it(a, m, 'left', l, y=round(way.h(m) - .1, 2), foot=False, **o)
    it('tr_fienile', 2984, 'right', 12.5, y=round(way.h(2984) - .1, 2), foot=False, rot=-8); put('tr_casa3', 2560, 12.4); put('tr_cappella', 3560, 13, rot=-50); put('tr_fienile', 4448, 12.5, rot=8); put('tr_catasta', 4462, 9.5); put('tr_catasta', 4467, 12.5); put('tr_casa1', 6306, 12.6); put('tr_catasta', 6319, 9.8); put('tr_fontana', 6296, 8.6); put('tr_fienile', 6641, 12.4, rot=-6); people(S, (6300, 'left', [6.8, 9], 9, 3, 'talk', 'around'))
    # hewn granite where the hill comes down to the road
    for k, m in enumerate(range(5590, 7420, 96)):
        if 5250 < m < 5560 or 6880 < m < 7120: continue
        sd = way.uphill(m); z = R.uniform(.5, 1.15); n, r = HEWN[k % 3]; q = way.level(m, sd, 6.8 + r * z, r * z * .6, 50, 4.4, 12, wide=r * z)
        if q and abs(way.beside(q[0], (q[1] + r * z * .7) * (1 if sd == 'right' else -1)) - way.beside(q[0], (q[1] - r * z * .7) * (1 if sd == 'right' else -1))) < r * z * 1.0: la, lo = way.at(q[0], q[1] * (1 if sd == 'right' else -1)); P.append({'asset': n, 'y': round(-.3 * z, 2), 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': k * 67 % 360, 'scale': round(z, 2), 'clearM': 2})
    # ---- Motto Bartola
    top = lambda m: round(way.h(m) + .09, 2)
    up, dn = way.uphill(5400), way.downhill(5400); lv = round(way.h(5405) - .12, 2)
    it('tr_forte', 5440, up, 15, y=lv, foot=False); it('tr_caserma', 5378, dn, 13, y=round(way.h(5378) - .12, 2), foot=False); [it('sv_trog', m, dn, 7.2, y=top(m), foot=False) for m in (5366, 5372, 5386, 5392)]; it('tr_fontana', 5410, dn, 8.0, y=top(5410), foot=False)
    S['paving'] += [{'fromM': 5354, 'toM': 5466, 'reachM': 12, 'color': '#8f8c84', 'pattern': 'slab', 'mesh': False, 'town': False}]
    people(S, (5404, dn, [6.5, 9], 14, 7, 'cheer', 'road'), (5450, up, [6.5, 10], 16, 8, 'cheer', 'road'))
    c = way.level(5398, up, 14, 6, 14, 3, 8, wide=8) or (5398, 14); it('tr_osteria', c[0], up, c[1], y=lv, foot=False); [it('sv_tisch', round(c[0] + d, 1), up, 7.4, y=top(c[0] + d), foot=False) for d in (-6, -2, 2, 6)]; [it('sv_kuebel', round(c[0] + d, 1), up, 5.7, y=top(c[0] + d), foot=False) for d in (-8.5, 8.5)]
    for k in range(6): it('tr_vessilli', 5350 + 22 * k, (up, dn)[k % 2], 6.2)
    # ---- the woods, one kind of tree at a time; none before the staircase
    Z = S['vegetation']['zones']; Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 150, 'share': .92, 'mix': m} for a, b, m in ((760, 1900, {'ash': .5, 'fieldmaple': .5}), (1940, 2760, {'beech': .7, 'aspruce': .3}), (2800, 4000, {'aspruce': .85, 'alarch': .15}), (4040, 5300, {'alarch': .9, 'aspruce': .1}), (5500, 6900, {'alarch': .6, 'arolle': .4}))]
    S['treeRows'] = [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': sd, 'species': sp, 'scale': 1.05, 'gap': .15} for a, b, e, l, sd, sp in ((716, 890, 12, 9.4, 'left', ['ash0', 'fieldmaple0']), (1340, 1480, 13, 9.4, 'left', ['fieldmaple0', 'fieldmaple1']), (2090, 2230, 12, 9.4, 'right', ['ash0', 'ash1']), (2800, 2925, 15, 12.5, 'right', ['aspruce0', 'aspruce1']), (3020, 3190, 15, 12.5, 'right', ['aspruce0', 'aspruce1']), (3590, 3720, 15, 9.8, 'left', ['aspruce1', 'aspruce2']), (4060, 4600, 15, 9.8, 'right', ['alarch0', 'alarch1']), (4700, 5280, 16, 9.8, 'left', ['alarch1', 'alarch0']), (5520, 5720, 18, 10, 'right', ['alarch0', 'arolle0']), (6180, 6860, 20, 10, 'left', ['arolle0', 'alarch0']))]
    S['viewLanes'] = [*({'fromM': m - 34, 'toM': m + 10, 'widthM': 40} for m in (2560, 2984, 3560, 4452, 6306, 6641)), {'fromM': 6940, 'toM': way.END, 'widthM': 90}]; S['vegetation']['windows']['at'] = [2000, 3600, 5200]; c = way.xy(9300); f = way.xy(7560)
    S['places']['none'].append([*[round(v, 6) for v in way.ll(*c)], 20])


REACH = {'hh_a_wornrock': 3.7, 'hh_b_wornrock': 4.4, 'hh_e_wornrock': 4.1, 'hh_slabb_wornrock': 9.7, 'hh_slaba_wornrock': 13.7}
def clear(S):
    """no rock in the lane, whichever leg of the road it lies beside"""
    keep = []
    for q in S['place']:
        if q['asset'] in REACH:
            near = way.metre(q['lat'], q['lon'])[1]; z = min(q['scale'], round((near - 6.6) / REACH[q['asset']], 2))
            if z < .2 or min(abs(way.metre(q['lat'], q['lon'])[0] - k) for k in (6010, 7120)) < 22: continue      # (there the bank falls away under them)
            q = {**q, 'scale': z}
        keep.append(q)
    S['place'] = keep
